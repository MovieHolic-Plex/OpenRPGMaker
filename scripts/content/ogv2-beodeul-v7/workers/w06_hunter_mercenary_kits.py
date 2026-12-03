#!/usr/bin/env python3
"""Worker W06 — Dark Monster-Hunter Order + Frontier Ash-Witch & Mercenary Corps (`beodeul-ogv2-v7`).

Authors 22 crisp 3/4 dark-fantasy world kits (`bd-v7-kit-*`, bucket="kits") strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (`pv=0`, `av=0`, `#000000=0px`, material-native
dark contours, top-left directional sunlight, `base.clone()` static frame invariance), and writes
`tiledata/beodeul-ogv2-v7/kits/w06_manifest.json`.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

WORKER_DIR = Path(__file__).resolve().parent
if str(WORKER_DIR) not in sys.path:
    sys.path.insert(0, str(WORKER_DIR))

from ogv2_craft_v7 import (  # noqa: E402
    BATCH_DIR,
    Canvas,
    Color,
    contour_opaque,
    draw_flame,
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


# ==============================================================================
# Shared Dark-Fantasy 3/4 Craftsmanship Helpers
# ==============================================================================


def _draw_timber_post(cv: Canvas, x0: int, y0: int, x1: int, y1: int, *, ramp: str = "wood", seed: int = 11) -> None:
    """Vertical 3/4 squared timber post with bright top end-grain cap & dark wood contour."""
    xa, xb = min(x0, x1), max(x0, x1)
    ya, yb = min(y0, y1), max(y0, y1)
    fill_wood_planks(cv, xa, ya, xb, yb, ramp=ramp, base=3, plank_size=max(3, xb - xa + 1), vertical=True, seed=seed)
    # Sunlit left bevel + shaded right edge
    if xb - xa >= 2:
        cv.vline(xa + 1, ya + 1, yb - 1, rc(ramp, 5))
        if xb - xa >= 3:
            cv.vline(xb - 1, ya + 1, yb - 1, rc(ramp, 2))
    # Bright end-grain top cap
    if yb - ya >= 3:
        cv.rect(xa + 1, ya + 1, xb - 1, min(yb - 1, ya + 2), rc("cedar", 5))
        cv.hline(xa, xb, ya, rc(ramp, 0))


def _draw_timber_beam_h(cv: Canvas, x0: int, y0: int, x1: int, y1: int, *, ramp: str = "wood", seed: int = 23) -> None:
    """Horizontal 3/4 timber beam showing bright top face and shaded front face."""
    xa, xb = min(x0, x1), max(x0, x1)
    ya, yb = min(y0, y1), max(y0, y1)
    h = yb - ya + 1
    top_h = max(1, h // 2)
    cv.frame(xa, ya, xb, yb, rc(ramp, 0))
    for y in range(ya + 1, yb):
        is_top = (y - ya) <= top_h
        for x in range(xa + 1, xb):
            gh = hash2d(x, y, seed)
            idx = (5 if is_top else 3) + (1 if (gh & 7) == 0 else (-1 if (gh & 11) == 0 else 0))
            cv.px(x, y, rc(ramp, idx))


def _draw_iron_bracket(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Forged dark-steel strap with bright rivet stud."""
    cv.rect(x0, y0, x1, y1, rc("steel", 1))
    cv.hline(x0, x1, y0, rc("steel", 4))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    cv.px(cx, cy, rc("steel", 5))


def _draw_barrel_3q(cv: Canvas, cx: int, top_y: int, rx: int, h: int, *, ramp: str = "wood") -> None:
    """Crisp 3/4 upright wooden cask with visible circular top head & iron hoops."""
    for dy in range(h):
        y = top_y + dy
        bulge = 1 if (2 <= dy <= h - 3) else 0
        w = rx + bulge
        is_hoop = dy in (3, h - 4)
        for dx in range(-w, w + 1):
            x = cx + dx
            if abs(dx) == w or dy == h - 1:
                cv.px(x, y, rc("steel" if is_hoop else ramp, 0))
            elif is_hoop:
                shade = 5 if dx < -1 else (3 if dx <= 2 else 1)
                cv.px(x, y, rc("steel", shade))
            else:
                stave = (dx + w) % 3 == 0
                shade = 2 if stave else (5 if dx < 0 else (4 if dx <= 2 else 2))
                cv.px(x, y, rc(ramp, shade))
    # 3/4 top lid ellipse
    cv.ellipse(cx, top_y + 2, rx, 2.3, rc(ramp, 0))
    cv.ellipse(cx, top_y + 2, max(1, rx - 1), 1.5, rc("cedar", 5))
    cv.hline(cx - max(1, rx - 2), cx + max(1, rx - 2), top_y + 2, rc("cedar", 4))


def _draw_skull_tiny(cv: Canvas, cx: int, cy: int, *, horned: bool = False) -> None:
    """Weathered bone skull prop (`cream`/`white` with `stone[0]` eye sockets)."""
    cv.ellipse(cx, cy, 3.2, 2.6, rc("stone", 0))
    cv.ellipse(cx, cy - 0.3, 2.3, 1.9, rc("cream", 5))
    cv.px(cx - 1, cy - 1, rc("white", 6))
    cv.px(cx - 1, cy, rc("stone", 0))
    cv.px(cx + 1, cy, rc("stone", 0))
    cv.hline(cx - 1, cx + 1, cy + 2, rc("cream", 4))
    if horned:
        cv.line(cx - 3, cy - 1, cx - 5, cy - 3, rc("cream", 4))
        cv.px(cx - 5, cy - 4, rc("cream", 6))
        cv.line(cx + 3, cy - 1, cx + 5, cy - 3, rc("cream", 3))
        cv.px(cx + 5, cy - 4, rc("cream", 5))


def _count_static_cells(frames: list[Canvas]) -> tuple[int, int]:
    tw, th = frames[0].w // 16, frames[0].h // 16
    if len(frames) <= 1:
        return tw * th, tw * th
    st = 0
    for cy in range(th):
        for cx in range(tw):
            ref = [row[cx * 16 : (cx + 1) * 16] for row in frames[0].buf[cy * 16 : (cy + 1) * 16]]
            if all([row[cx * 16 : (cx + 1) * 16] for row in f.buf[cy * 16 : (cy + 1) * 16]] == ref for f in frames[1:]):
                st += 1
    return st, tw * th


# ==============================================================================
# 1. bd-v7-kit-mutagen-alchemy-table (3x2 = 48x32, 12f)
# ==============================================================================


def build_mutagen_alchemy_table() -> dict:
    w, h, nf = 3, 2, 12
    base = Canvas(w * 16, h * 16)
    draw_ground_shadow(base, 24, 28, 21, 3.5)

    # Heavy oak hunter workbench: legs, stretcher rail, front apron, planked 3/4 tabletop
    for lx in (4, 40):
        _draw_timber_post(base, lx, 18, lx + 3, 29, ramp="darkwood", seed=lx)
    for lx in (8, 36):
        _draw_timber_post(base, lx, 18, lx + 2, 26, ramp="darkwood", seed=lx + 5)
    _draw_timber_beam_h(base, 6, 24, 41, 26, ramp="darkwood", seed=31)
    # Lower shelf holding spare clay jars
    fill_wood_planks(base, 9, 23, 38, 25, ramp="wood", base=2, plank_size=3, seed=19)
    base.rect(13, 20, 16, 23, rc("brick", 3))
    base.hline(13, 16, 20, rc("cream", 4))
    base.rect(30, 20, 33, 23, rc("ibushi", 3))

    # Front apron & forged iron corner brackets
    fill_wood_planks(base, 3, 18, 44, 21, ramp="wood", base=3, plank_size=4, seed=41)
    _draw_iron_bracket(base, 3, 18, 6, 21)
    _draw_iron_bracket(base, 41, 18, 44, 21)
    _draw_iron_bracket(base, 22, 18, 25, 21)

    # Bright 3/4 tabletop plane (y=9..18)
    fill_wood_planks(base, 2, 9, 45, 18, ramp="cedar", base=4, plank_size=3, seed=53)
    base.hline(3, 44, 10, rc("cedar", 6))
    base.hline(3, 44, 17, rc("wood", 5))
    # Dark stain under apparatus
    base.ellipse(24, 14, 6, 2.2, rc("wood", 2))

    # Left (x=5..16): Open anatomical monster codex on angled book-lectern
    base.poly([(5, 16), (16, 16), (15, 10), (6, 10)], rc("maple", 1))
    base.rect(6, 11, 10, 15, rc("cream", 5))
    base.rect(11, 11, 15, 15, rc("cream", 4))
    base.vline(10, 11, 15, rc("wood", 1))
    # Crimson & ink beast anatomy sketch + bookmark ribbon
    base.px(7, 12, rc("red", 3))
    base.px(8, 12, rc("red", 2))
    base.px(8, 13, rc("ink", 1))
    base.px(7, 14, rc("ink", 2))
    base.hline(12, 14, 12, rc("ink", 1))
    base.hline(12, 14, 14, rc("ink", 2))
    base.vline(9, 15, 18, rc("red", 3))

    # Center (x=18..31): Brass burner + glass boiling retort + silver helical condenser coil
    base.rect(18, 13, 22, 16, rc("yellow", 2))
    base.hline(18, 22, 13, rc("yellow", 4))
    # Boiling green flask on stand
    base.vline(17, 6, 15, rc("steel", 2))
    base.hline(17, 23, 8, rc("steel", 4))
    base.ellipse(20, 9, 3.0, 3.2, rc("glass", 1))
    base.ellipse(20, 9.5, 2.1, 2.1, rc("green", 3))
    base.px(19, 8, rc("white", 6))
    # Silver distillation coil arch & stand (x=22..31, y=4..15)
    base.vline(27, 6, 15, rc("steel", 2))
    coil_pts = [(21, 6), (23, 4), (25, 4), (27, 5), (27, 7), (26, 8), (28, 9), (27, 11), (29, 12)]
    for i in range(len(coil_pts) - 1):
        base.line(coil_pts[i][0], coil_pts[i][1], coil_pts[i + 1][0], coil_pts[i + 1][1], rc("steel", 5))
    for cx_p, cy_p in ((23, 4), (27, 5), (26, 8), (28, 9)):
        base.px(cx_p, cy_p, rc("white", 6))
        base.px_if_empty(cx_p, cy_p + 1, rc("steel", 1))
    # Receiving vial at (29..31, 12..16)
    base.rect(28, 12, 31, 16, rc("steel", 1))
    base.rect(29, 13, 30, 15, rc("foliage", 5))

    # Right (x=33..43): Wooden rack with glowing emerald & amber mutagen flasks
    base.frame(33, 8, 43, 15, rc("darkwood", 1))
    base.hline(33, 43, 11, rc("wood", 4))
    # Large amber mutagen globe flask (x=34..38, y=5..14)
    base.ellipse(36, 11, 2.8, 3.0, rc("orange", 1))
    base.ellipse(36, 11, 2.0, 2.1, rc("orange", 4))
    base.rect(35, 6, 37, 8, rc("glass", 4))
    base.hline(35, 37, 5, rc("wood", 5))
    base.px(35, 10, rc("yellow", 5))
    # Tall emerald mutagen phial (x=39..42, y=6..14)
    base.rect(39, 7, 42, 14, rc("green", 1))
    base.rect(40, 8, 41, 13, rc("green", 4))
    base.hline(40, 41, 6, rc("wood", 5))

    frames: list[Canvas] = []
    coil_track = [(23, 4), (25, 4), (27, 5), (27, 7), (26, 8), (28, 9), (27, 11), (29, 12), (29, 13)]
    for f in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * f / nf
        # Spirit burner micro-flame under retort
        flick = 1 if (f % 3 == 0) else 0
        cv.px(20, 12, rc("orange", 4))
        cv.px(20, 11 + flick, rc("yellow", 5))
        if f % 2 == 0:
            cv.px(19, 12, rc("blue", 4))

        # Rising bubble in green retort
        by_g = 11 - (f % 4)
        bx_g = 20 + ((f // 2) % 2 - 1)
        cv.px(bx_g, by_g, rc("foliage", 6))
        cv.px(20, 8, rc("green", 5 if math.sin(phase) > 0 else 3))

        # Glowing condensate droplet traveling along silver coil
        d_idx = (f * len(coil_track)) // nf
        dx, dy = coil_track[d_idx]
        cv.px(dx, dy, rc("foliage", 6))
        if d_idx == len(coil_track) - 1:
            cv.px(30, 14, rc("white", 6))

        # Amber & emerald right-rack flasks pulsing + rising vapour wisp
        amb_hi = 5 if (f in (2, 3, 4, 8, 9)) else 4
        cv.px(36, 11 - (f % 3 == 0), rc("yellow", amb_hi))
        cv.px(40 + (f % 2), 12 - (f % 4), rc("green", 5))
        if f in (1, 7):
            draw_sparkle(cv, 25, 4, 1, core=rc("white", 6), arm=rc("glass", 5))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-mutagen-alchemy-table", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-mutagen-alchemy-table",
        "kit_id": "bd-v7-kit-mutagen-alchemy-table",
        "ko_name": "사냥꾼 교단 변이 영약 실험대 3×2",
        "short_label": "변이 영약 실험대",
        "axis": "axis2_hunter_order",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 8,
        "passable": False,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["prop", "alchemy", "hunter", "연금술", "변이영약", "실험대", "교단"],
        "themes": ["castle", "dungeon", "interior", "성채", "실내"],
        "description": "해부 도감과 은제 나선 증류 코일, 초록·호박빛 변이 영약 플라스크가 끓어오르는 사냥꾼 교단 연금 실험대.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 2. bd-v7-kit-pendulum-training-gauntlet (3x3 = 48x48, 12f)
# ==============================================================================


def build_pendulum_training_gauntlet() -> dict:
    w, h, nf = 3, 3, 12
    base = Canvas(w * 16, h * 16)

    # Trampled dirt & gravel training pit shadow
    draw_ground_shadow(base, 24, 40, 21, 5.5)

    # Stepped balance log posts across the gauntlet floor (5 peeled vertical logs + balance rail)
    log_xs = [8, 16, 24, 32, 40]
    _draw_timber_beam_h(base, 7, 37, 41, 40, ramp="darkwood", seed=14)
    for i, lx in enumerate(log_xs):
        top_y = 33 + (i % 2) * 2
        draw_ground_shadow(base, lx, 44, 4.0, 1.8)
        for y in range(top_y + 2, 45):
            for dx in range(-3, 4):
                c_idx = 0 if abs(dx) == 3 or y == 44 else (4 if dx < 0 else (3 if dx <= 1 else 1))
                base.px(lx + dx, y, rc("wood", c_idx))
        # Bright 3/4 peeled log end-grain top
        base.ellipse(lx, top_y + 1, 3.2, 1.9, rc("wood", 0))
        base.ellipse(lx, top_y + 1, 2.3, 1.2, rc("cedar", 5))
        base.px(lx, top_y + 1, rc("wood", 3))

    # Left & right heavy timber A-frame gantry uprights (kept safely in outer columns & top beam)
    for side_x in (3, 41):
        # Diagonal rear brace
        brace_dx = 3 if side_x < 24 else -3
        base.line(side_x + 1, 10, side_x + 1 + brace_dx, 39, rc("darkwood", 0))
        base.line(side_x + 2, 10, side_x + 2 + brace_dx, 39, rc("darkwood", 3))
        _draw_timber_post(base, side_x, 6, side_x + 3, 42, ramp="wood", seed=side_x)
        # Stone footing block
        fill_ashlar(base, side_x - 1, 40, side_x + 4, 44, ramp="stone", base=3, course_h=3, block_w=5)

    # Overhead heavy crossbeam (y=4..9) with iron reinforcement & central swivel shackle
    _draw_timber_beam_h(base, 2, 4, 45, 9, ramp="wood", seed=77)
    _draw_iron_bracket(base, 3, 4, 7, 9)
    _draw_iron_bracket(base, 40, 4, 44, 9)
    # Central iron axle housing at (21..26, 4..10)
    base.rect(21, 4, 26, 10, rc("steel", 1))
    base.rect(22, 5, 25, 9, rc("steel", 3))
    base.hline(22, 25, 5, rc("steel", 5))
    base.px(23, 7, rc("white", 5))

    frames: list[Canvas] = []
    pivot_x, pivot_y = 23.5, 10.0
    arm_len = 19.5
    for f in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * f / nf
        ang = math.sin(phase) * 0.56  # Smooth left-right pendulum arc
        bx = pivot_x + math.sin(ang) * arm_len
        by = pivot_y + math.cos(ang) * arm_len
        ibx, iby = int(round(bx)), int(round(by))

        # Dynamic shadow cast on the balance logs below
        sh_x = int(round(24 + math.sin(ang) * 11))
        cv.ellipse(sh_x, 38, 2.6, 1.2, rc("ink", 0))

        # Taut forged chain from pivot to pendulum weight
        steps = 14
        for s in range(1, steps):
            t = s / steps
            cx_s = int(round(pivot_x + (bx - pivot_x) * t))
            cy_s = int(round(pivot_y + (by - pivot_y) * t))
            link_c = rc("steel", 5 if (s % 2 == 0) else 2)
            cv.px(cx_s, cy_s, link_c)
            cv.px_if_empty(cx_s + 1, cy_s, rc("steel", 0))

        # Heavy crescent-axe / spiked iron pendulum weight (radius ~4.5px)
        cv.disc(ibx, iby, 4.4, rc("steel", 0))
        cv.disc(ibx, iby, 3.4, rc("ibushi", 2))
        cv.disc(ibx - 0.8, iby - 0.8, 2.1, rc("steel", 4))
        cv.px(ibx - 1, iby - 2, rc("steel", 6))
        # Honed crescent lower blade rim & side spikes
        for dx in range(-4, 5):
            cv.px(ibx + dx, iby + 3 - (abs(dx) // 3), rc("steel", 5 if dx <= 0 else 3))
            cv.px(ibx + dx, iby + 4 - (abs(dx) // 3), rc("steel", 0))
        cv.px(ibx - 5, iby, rc("steel", 5))
        cv.px(ibx + 5, iby, rc("steel", 3))
        cv.px(ibx, iby, rc("yellow", 4))  # Brass boss rivet
        if f in (3, 9):
            draw_sparkle(cv, ibx - 2 if f == 3 else ibx + 2, iby + 2, 1, core=rc("white", 6), arm=rc("steel", 5))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-pendulum-training-gauntlet", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-pendulum-training-gauntlet",
        "kit_id": "bd-v7-kit-pendulum-training-gauntlet",
        "ko_name": "교단 검술 추 흔들림 수련틀 3×3",
        "short_label": "검술 추 수련틀",
        "axis": "axis2_hunter_order",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 10,
        "passable": False,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0], [2, 0]],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["structure", "training", "pendulum", "hunter", "수련틀", "검술", "진자추"],
        "themes": ["mountain", "castle", "fortress", "산성", "훈련장"],
        "description": "통나무 징검발판 위로 묵직한 강철 초승달 진자 추가 사슬에 매달려 좌우 왕복하는 사냥꾼 교단 야외 검술 수련틀.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 3. bd-v7-kit-silver-sword-field-forge (3x2 = 48x32, 8f)
# ==============================================================================


def build_silver_sword_field_forge() -> dict:
    w, h, nf = 3, 2, 8
    base = Canvas(w * 16, h * 16)
    draw_ground_shadow(base, 14, 28, 12, 3.2)
    draw_ground_shadow(base, 35, 28, 11, 3.2)

    # Left (x=9..24, y=9..28): Portable stone-and-iron field forge hearth on iron-rimmed skids
    fill_ashlar(base, 9, 15, 24, 27, ramp="stone", base=2, course_h=4, block_w=6, seed=29)
    fill_stone_top(base, 8, 10, 25, 16, ramp="ibushi", base=4, slab_w=6, slab_h=3, seed=31)
    # Recessed coal pit (x=11..22, y=11..15)
    base.rect(11, 11, 22, 15, rc("kuro", 0))
    for y in range(12, 15):
        for x in range(12, 22):
            h_c = hash2d(x, y, 7)
            base.px(x, y, rc("red" if h_c % 2 == 0 else "maple", 2 + (h_c % 2)))
    # Iron chimney back-hood lip
    base.rect(12, 7, 21, 10, rc("ibushi", 2))
    base.frame(12, 7, 21, 10, rc("ibushi", 0))
    base.hline(13, 20, 8, rc("steel", 4))

    # Far-left bellows support frame (x=2..9, y=14..26)
    _draw_timber_post(base, 3, 18, 5, 27, ramp="darkwood", seed=9)
    base.rect(8, 16, 10, 18, rc("steel", 3))  # Tuyere nozzle pipe

    # Center-right (x=27..38, y=14..29): Oak anvil stump + horned steel anvil + silver sword blade
    for y in range(20, 29):
        for x in range(28, 37):
            c_i = 0 if (x in (28, 36) or y == 28) else (4 if x < 32 else 2)
            base.px(x, y, rc("wood", c_i))
    base.hline(28, 36, 23, rc("steel", 2))  # Iron stump hoop
    # Horned blacksmith anvil (x=25..39, y=14..20)
    base.poly([(25, 16), (29, 14), (38, 14), (39, 16), (36, 17), (35, 20), (30, 20), (29, 17)], rc("steel", 0))
    base.rect(29, 15, 37, 16, rc("steel", 5))
    base.hline(26, 29, 16, rc("steel", 4))  # Horn highlight
    base.rect(30, 17, 35, 19, rc("steel", 2))
    # Forged silver hunter sword laid diagonally across anvil face + tongs
    base.line(26, 13, 37, 16, rc("white", 6))
    base.line(26, 14, 37, 17, rc("coolwhite", 3))
    base.line(24, 12, 26, 14, rc("yellow", 4))  # Crossguard & pommel

    # Far-right (x=39..46): Water quench bucket + stacked meteorite-silver ingots
    _draw_barrel_3q(base, 42, 18, 3, 10, ramp="darkwood")
    base.ellipse(42, 19, 2.2, 1.0, rc("glass", 4))
    # Meteorite silver ingots at front-center (x=21..27, y=24..29)
    for ix, iy in ((21, 26), (24, 26), (22, 24)):
        base.rect(ix, iy, ix + 3, iy + 2, rc("steel", 0))
        base.hline(ix + 1, ix + 2, iy, rc("coolwhite", 5))
        base.hline(ix + 1, ix + 2, iy + 1, rc("glass", 4))

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        # Pumping leather bellows on left (x=1..8, y=13..20)
        squeeze = 1 if f in (2, 3, 4) else (2 if f == 3 else 0)
        top_b = 13 + squeeze
        cv.poly([(2, top_b + 2), (8, 16), (8, 19), (2, 20)], rc("wood", 0))
        cv.poly([(3, top_b + 2), (7, 16), (7, 18), (3, 19)], rc("cha", 3))
        cv.line(2, top_b + 1, 8, 16, rc("cedar", 5))
        cv.line(1, top_b + 1, 3, top_b + 2, rc("steel", 4))  # Bellows handle

        # Glowing coal bed & roaring forge flame
        for x in range(13, 21):
            if (x + f) % 2 == 0:
                cv.px(x, 13 + (x % 2), rc("orange" if f % 2 == 0 else "yellow", 4))
        draw_flame(cv, 16, 13, 7, 10, f, nf, style="fire", seed=303)

        # Hot-orange temper glow on silver blade + flying anvil sparks
        glow_c = rc("yellow", 5) if f % 2 == 0 else rc("orange", 4)
        cv.px(32, 15, glow_c)
        cv.px(33, 15, rc("orange", 4))
        if f in (2, 5):
            cv.px(31, 12, rc("yellow", 5))
            cv.px(35, 11, rc("orange", 4))
        if f == 0 or f == 4:
            draw_sparkle(cv, 29, 14, 1, core=rc("white", 6), arm=rc("coolwhite", 4))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-silver-sword-field-forge", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-silver-sword-field-forge",
        "kit_id": "bd-v7-kit-silver-sword-field-forge",
        "ko_name": "은검 벼리는 야전 화덕과 모루 3×2",
        "short_label": "은검 야전 대장간",
        "axis": "axis2_hunter_order",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 8,
        "passable": False,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["prop", "forge", "anvil", "silver", "야전화덕", "야전 모루", "은검", "대장간"],
        "themes": ["camp", "fortress", "mountain", "야영지", "성채"],
        "description": "가죽 풀무 불꽃이 타오르는 이동식 석조 화덕과 모루 위 은검, 운석은 괴와 담금질 통을 갖춘 야전 대장간.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 4. bd-v7-kit-siege-heavy-ballista (3x3 = 48x48, 8f)
# ==============================================================================


def build_siege_heavy_ballista() -> dict:
    w, h, nf = 3, 3, 8
    base = Canvas(w * 16, h * 16)
    draw_ground_shadow(base, 24, 36, 20, 9.5)

    # Rotating 3/4 circular oak-and-iron siege turntable (cx=24, cy=35, rx=18, ry=8.5)
    base.ellipse(24, 36, 18.5, 8.5, rc("darkwood", 0))
    base.ellipse(24, 35.5, 17.5, 7.8, rc("steel", 2))  # Iron outer tire ring
    base.ellipse(24, 34.5, 16.5, 7.0, rc("wood", 4))
    for x in range(9, 40, 4):
        base.line(x, 29, x, 40, rc("wood", 2))
    base.ring_ellipse(24, 34.5, 16.5, 7.0, 1.2, rc("steel", 4))
    # Corner iron ground-stakes pinning the base
    for sx, sy in ((7, 36), (41, 36), (14, 42), (34, 42)):
        base.vline(sx, sy - 3, sy + 2, rc("steel", 1))
        base.px(sx, sy - 3, rc("steel", 5))

    # Central Pintle Mount & Trestle (x=19..28, y=22..36)
    _draw_timber_post(base, 20, 23, 27, 36, ramp="darkwood", seed=61)
    _draw_iron_bracket(base, 19, 28, 28, 31)

    # Inclined Ballista Tiller / Stock aiming toward upper-left (from rear (34,34) to prow (12,12))
    for d in range(-2, 3):
        c_stock = rc("wood", 0 if abs(d) == 2 else (5 if d < 0 else 3))
        base.line(35 + d, 33 - d // 2, 12 + d, 12 - d // 2, c_stock)
    # Rear ratchet winch drum at (31..38, 30..36)
    base.rect(32, 29, 38, 34, rc("steel", 1))
    base.rect(33, 30, 37, 33, rc("steel", 4))
    base.line(38, 28, 41, 25, rc("wood", 5))  # Winch crank handle

    # Torsion Headbox & Twin Skein Cylinders perpendicular to stock near (18, 18)
    # Left-lower skein drum (x=8..14, y=20..28) & Right-upper skein drum (x=22..28, y=8..16)
    for sx, sy in ((9, 21), (23, 9)):
        base.rect(sx, sy, sx + 5, sy + 7, rc("darkwood", 0))
        base.rect(sx + 1, sy + 1, sx + 4, sy + 6, rc("straw", 4))  # Twisted sinew skein
        base.hline(sx, sx + 5, sy, rc("steel", 5))
        base.hline(sx, sx + 5, sy + 7, rc("steel", 2))
    # Cross-frame iron header uniting skeins & stock
    base.line(11, 22, 25, 10, rc("steel", 0))
    base.line(11, 21, 25, 9, rc("steel", 4))

    # Twin curved Forged-Steel Bow Arms sweeping back from skeins to wingtips (6, 33) and (39, 18)
    arm_l = [(10, 25), (7, 28), (6, 31), (7, 34)]
    arm_r = [(26, 11), (31, 12), (36, 15), (39, 19)]
    for pts in (arm_l, arm_r):
        for i in range(len(pts) - 1):
            base.line(pts[i][0], pts[i][1] + 1, pts[i + 1][0], pts[i + 1][1] + 1, rc("steel", 0))
            base.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], rc("steel", 5))
    # Taut drawn bowstring from both wingtips to trigger nut at (31, 29)
    base.line(7, 34, 31, 29, rc("cream", 5))
    base.line(39, 19, 31, 29, rc("cream", 5))

    # Heavy Siege Bolt seated in groove from (30, 28) out to runic broadhead tip at (8, 8)
    base.line(30, 28, 10, 10, rc("cedar", 5))
    base.line(30, 29, 10, 11, rc("wood", 1))
    # Steel fletching fins at rear
    base.line(29, 27, 32, 25, rc("steel", 5))
    base.line(28, 29, 26, 32, rc("steel", 4))
    # Barbed mana-steel broadhead at (6..12, 6..12)
    base.poly([(6, 6), (13, 8), (10, 10), (8, 13)], rc("steel", 0))
    base.poly([(7, 7), (12, 8), (9, 10), (8, 12)], rc("glass", 5))

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        # Pulsing azure-mana runic core along the siege bolt broadhead & channel
        bright = 6 if (f % 4 in (1, 2)) else 4
        cv.px(8, 8, rc("white", 6) if f % 2 == 0 else rc("glass", 6))
        cv.px(9, 9, rc("glass", bright))
        cv.px(11, 11, rc("blue", 4 if f % 2 == 0 else 5))
        cv.px(14, 14, rc("glass", 5 if f in (2, 3, 6, 7) else 3))

        # Crackling mana arcs jumping off the broadhead barbs
        arc_offsets = [(-2, 1), (1, -2), (-1, -2), (2, 0), (-2, -1), (0, 2), (2, -1), (-1, 2)]
        ax, ay = arc_offsets[f]
        cv.px(8 + ax, 8 + ay, rc("glass", 6))
        cv.px(7 - ax, 7 + ay, rc("blue", 4))
        if f in (2, 6):
            draw_sparkle(cv, 7, 7, 2, core=rc("white", 6), arm=rc("glass", 5))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-siege-heavy-ballista", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-siege-heavy-ballista",
        "kit_id": "bd-v7-kit-siege-heavy-ballista",
        "ko_name": "변경 공성 대형 발리스타 3×3",
        "short_label": "공성 대형 발리스타",
        "axis": "axis3_witch_mercenary",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 8,
        "passable": False,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0], [2, 0]],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["siege", "ballista", "weapon", "mercenary", "발리스타", "공성병기", "노포"],
        "themes": ["fortress", "castle", "battlefield", "성채", "전장"],
        "description": "강철 판스프링 활시위와 푸른 마력 화살촉이 장전된 회전 원판식 변경 공성 대형 발리스타.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 5. bd-v7-kit-siege-counterweight-trebuchet (3x4 = 48x64, 8f)
# ==============================================================================


def build_siege_counterweight_trebuchet() -> dict:
    w, h, nf = 3, 4, 8
    base = Canvas(w * 16, h * 16)
    draw_ground_shadow(base, 24, 57, 21, 5.5)

    # Heavy Timber Sill Frame on ground (x=4..43, y=49..60)
    _draw_timber_beam_h(base, 4, 55, 43, 59, ramp="wood", seed=101)
    _draw_timber_beam_h(base, 7, 48, 40, 51, ramp="darkwood", seed=103)
    base.line(5, 55, 8, 49, rc("darkwood", 3))
    base.line(42, 55, 39, 49, rc("darkwood", 3))
    _draw_iron_bracket(base, 5, 55, 9, 59)
    _draw_iron_bracket(base, 38, 55, 42, 59)

    # Stacked spare pitch-coated stone shot on front-left (x=5..13, y=50..56)
    for sx, sy in ((7, 53), (11, 53), (9, 50)):
        base.disc(sx, sy, 2.2, rc("stone", 0))
        base.disc(sx - 0.4, sy - 0.4, 1.4, rc("stone", 4))

    # Rear/Left & Front/Right Towering A-Frame Trestles converging to main iron axle at (22, 22)
    # Rear trestle legs
    for d in range(3):
        c_r = rc("darkwood", 0 if d in (0, 2) else 3)
        base.line(10 + d, 49, 20 + d, 21, c_r)
        base.line(33 + d, 49, 22 + d, 21, c_r)
    # Counterweight Box suspended at upper-left (x=9..19, y=25..38) on iron hanger bars from (15, 25)
    base.vline(13, 24, 28, rc("steel", 2))
    base.vline(15, 24, 28, rc("steel", 4))
    base.poly([(9, 28), (19, 28), (18, 38), (10, 38)], rc("wood", 0))
    fill_wood_planks(base, 10, 29, 18, 37, ramp="wood", base=3, plank_size=3, contour=False, seed=88)
    _draw_iron_bracket(base, 9, 28, 19, 30)
    _draw_iron_bracket(base, 10, 36, 18, 38)
    # Stone ballast peeking atop counterweight hopper
    base.hline(11, 17, 27, rc("stone", 4))
    base.hline(12, 16, 26, rc("stone", 5))

    # Long Tapered Throwing Arm slanting from counterweight end (11, 26) through axle (22, 21) to tip (39, 9)
    for dy in range(-2, 2):
        c_arm = rc("wood", 0 if dy in (-2, 1) else (5 if dy == -1 else 3))
        base.line(11, 26 + dy, 39, 9 + dy, c_arm)
    # Iron bindings along throwing arm
    for t_s in (0.2, 0.55, 0.85):
        ix = int(round(11 + 28 * t_s))
        iy = int(round(25 - 16 * t_s))
        base.vline(ix, iy - 1, iy + 2, rc("steel", 4))

    # Foreground A-frame trestle legs & diagonal struts (drawn over axle for true 3/4 occlusion)
    for d in range(3):
        c_f = rc("wood", 0 if d in (0, 2) else 4)
        base.line(8 + d, 55, 20 + d, 21, c_f)
        base.line(35 + d, 55, 22 + d, 21, c_f)
    _draw_timber_beam_h(base, 13, 39, 31, 42, ramp="wood", seed=109)
    # Main Iron Axle Hub at (19..25, 19..24)
    base.rect(19, 19, 25, 24, rc("steel", 0))
    base.rect(20, 20, 24, 23, rc("steel", 4))
    base.px(21, 21, rc("white", 6))

    # Tip iron hook at (39, 9)
    base.rect(38, 8, 41, 11, rc("steel", 3))
    base.px(39, 8, rc("steel", 6))

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * f / nf
        sway = int(round(math.sin(phase) * 1.2))
        bx = 39 + sway
        by = 23

        # Twin iron sling chains from arm tip (39, 11) down to blazing pitch-fire basket
        cv.line(39, 11, bx - 3, by, rc("steel", 3))
        cv.line(40, 11, bx + 3, by, rc("steel", 4))

        # Blazing iron pitch-basket & tar bomb at (bx, by..by+6)
        cv.poly([(bx - 4, by), (bx + 4, by), (bx + 3, by + 5), (bx - 3, by + 5)], rc("ibushi", 0))
        cv.hline(bx - 3, bx + 3, by + 1, rc("steel", 4))
        cv.hline(bx - 2, bx + 2, by + 3, rc("orange", 4))
        cv.px(bx, by + 2, rc("yellow", 5))
        draw_flame(cv, bx, by, 7, 10, f, nf, style="fire", seed=509)

        # Dripping burning pitch spark below basket
        drip_y = by + 6 + (f % 5) * 2
        if drip_y < 46:
            cv.px(bx + (f % 2), drip_y, rc("orange", 4 if f % 2 else 5))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-siege-counterweight-trebuchet", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-siege-counterweight-trebuchet",
        "kit_id": "bd-v7-kit-siege-counterweight-trebuchet",
        "ko_name": "공성 평형추 투석기 3×4",
        "short_label": "평형추 투석기",
        "axis": "axis3_witch_mercenary",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 8,
        "passable": False,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0], [2, 0], [0, 1], [2, 1]],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["siege", "trebuchet", "catapult", "fire", "투석기", "평형추", "공성기"],
        "themes": ["fortress", "battlefield", "castle", "전장", "공성"],
        "description": "묵직한 석재 평형추 상자와 불붙은 역청 화염탄 바구니가 쇠사슬에 매달려 일렁이는 대형 목조 투석기.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 6. bd-v7-kit-bounty-gallows-notice (3x3 = 48x48, 8f)
# ==============================================================================


def build_bounty_gallows_notice() -> dict:
    w, h, nf = 3, 3, 8
    base = Canvas(w * 16, h * 16)
    draw_ground_shadow(base, 15, 42, 12, 4.0)
    draw_ground_shadow(base, 34, 42, 11, 3.8)

    # Crossroads cobble & dirt mound under gallows post
    fill_ashlar(base, 5, 38, 22, 44, ramp="stone", base=2, course_h=3, block_w=5, seed=71)
    scatter_moss(base, 5, 38, 22, 44, density=5, seed=73)
    _draw_skull_tiny(base, 18, 42)

    # Tall Weathered Gallows Frame (left/center: upright x=7..11, y=5..40; top arm x=6..25, y=6..10)
    # Diagonal knee-brace
    for d in range(3):
        base.line(11, 18 + d, 19 - d, 10, rc("darkwood", 0 if d != 1 else 3))
    _draw_timber_post(base, 7, 5, 11, 40, ramp="darkwood", seed=17)
    _draw_timber_beam_h(base, 5, 6, 25, 10, ramp="darkwood", seed=19)
    _draw_iron_bracket(base, 7, 6, 12, 10)
    # Rope binding collar on beam at x=20..22
    base.rect(20, 6, 22, 10, rc("straw", 3))
    base.hline(20, 22, 6, rc("straw", 5))

    # Right (x=25..44, y=18..43): Roofed Crossroads Bounty Noticeboard
    _draw_timber_post(base, 27, 22, 29, 43, ramp="wood", seed=81)
    _draw_timber_post(base, 40, 22, 42, 43, ramp="wood", seed=83)
    # Plank bulletin board (x=26..43, y=22..36)
    fill_wood_planks(base, 26, 22, 43, 36, ramp="wood", base=3, plank_size=4, seed=89)
    # Pitched shingle hood roof (x=24..45, y=17..23)
    base.poly([(24, 22), (34, 17), (45, 22)], rc("darkwood", 0))
    base.poly([(25, 21), (34, 18), (44, 21)], rc("cedar", 4))
    base.line(25, 21, 34, 17, rc("cedar", 6))

    # Static upper half of pinned wanted bills + red wax seals
    # Bill 1 (x=28..33, y=24..30)
    base.rect(28, 24, 33, 29, rc("cream", 5))
    base.px(30, 24, rc("red", 3))  # Tack/wax seal
    base.rect(29, 26, 32, 27, rc("ink", 1))  # Monster sketch
    # Bill 2 (x=35..41, y=25..32)
    base.rect(35, 25, 41, 31, rc("kinari", 4))
    base.px(38, 25, rc("red", 4))
    base.hline(36, 40, 27, rc("ink", 1))
    base.hline(36, 39, 29, rc("ink", 2))
    # Small lower notice (x=29..33, y=31..34)
    base.rect(29, 31, 33, 34, rc("straw", 5))
    base.px(31, 31, rc("steel", 5))

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * f / nf
        sway = int(round(math.sin(phase)))

        # Perched black crow atop gallows post (x=8..13, y=1..6)
        head_dy = 1 if f in (3, 4) else 0
        cv.ellipse(10, 4, 2.2, 1.8, rc("kuro", 1))
        cv.px(9, 3, rc("kuro", 3))  # Wing sheen
        cv.disc(12, 2 + head_dy, 1.3, rc("kuro", 0))
        cv.px(14, 2 + head_dy, rc("yellow", 3))  # Beak
        if f != 5:
            cv.px(12, 2 + head_dy, rc("yellow", 5))  # Blinking golden crow eye
        cv.line(7, 5, 9, 4, rc("kuro", 0))  # Tail feathers

        # Swaying coiled gallows rope loop under beam (x=21 + sway, y=11..24)
        rx = 21 + sway
        cv.line(21, 11, rx, 17, rc("straw", 4))
        cv.rect(rx - 1, 16, rx + 1, 18, rc("straw", 3))  # Hangman's knot coil
        cv.ring_ellipse(rx, 21, 2.3, 3.0, 1.1, rc("straw", 4))
        cv.px(rx + 2, 21, rc("straw", 1))

        # Wind-fluttering bottom corners of wanted parchment bills
        lift1 = 1 if f in (1, 2, 3) else 0
        cv.hline(28, 33 - lift1, 30 - lift1, rc("cream", 6 if lift1 else 4))
        if lift1:
            cv.px(33, 29, rc("wood", 2))  # Shadow under curled corner
        lift2 = 1 if f in (2, 3, 4, 5) else 0
        cv.hline(35, 41 - lift2, 32 - lift2, rc("kinari", 5 if lift2 else 3))

        # Drifting dark crow feather in the wind
        prog = (f / nf)
        fx = int(round(14 + prog * 12))
        fy = int(round(9 + prog * 18 + math.sin(phase * 2) * 1.2))
        cv.px(fx, fy, rc("kuro", 1))
        cv.px(fx + 1, fy, rc("kuro", 3))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-bounty-gallows-notice", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-bounty-gallows-notice",
        "kit_id": "bd-v7-kit-bounty-gallows-notice",
        "ko_name": "전장 갈림길 교수대와 수배판 3×3",
        "short_label": "갈림길 수배 게시판",
        "axis": "axis3_witch_mercenary",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 7,
        "passable": False,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0]],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["prop", "bounty", "noticeboard", "gallows", "crow", "수배판", "갈림길", "까마귀"],
        "themes": ["road", "village", "battlefield", "가도", "전장"],
        "description": "까마귀가 내려앉은 낡은 갈림길 목재 구조물과 바람에 현상수배 전단이 펄럭이는 지붕 달린 게시판.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 7. bd-v7-kit-griffin-bone-eyrie (3x3 = 48x48, 1f)
# ==============================================================================


def build_griffin_bone_eyrie() -> dict:
    w, h = 3, 3
    cv = Canvas(w * 16, h * 16)
    draw_ground_shadow(cv, 24, 35, 21, 10)

    # Craggy high-altitude cliff rock shelf under nest (y=24..44)
    cv.ellipse(24, 33, 21, 10.5, rc("stone", 0))
    for y in range(23, 44):
        for x in range(4, 45):
            if ((x - 24) / 20.2) ** 2 + ((y - 33) / 9.8) ** 2 <= 1.0:
                bh = hash2d(x // 3, y // 2, 19)
                light = 4 if (x + y < 56) else (3 if x < 30 else 1)
                cv.px(x, y, rc("concrete", light + (bh % 2)))
    scatter_moss(cv, 5, 28, 43, 43, density=7, seed=41)

    # Thick Woven Deadwood & Brushwood Eyrie Ring (cx=24, cy=25, rx=19, ry=11)
    for y in range(13, 37):
        for x in range(5, 44):
            d = ((x - 24) / 18.8) ** 2 + ((y - 25) / 11.2) ** 2
            if d > 1.04:
                continue
            if d > 0.90:
                cv.px(x, y, rc("wood", 0))
            elif d > 0.36:
                # Interwoven twigs texture
                th = hash2d(x, y, 97)
                ang_streak = ((x * 2 + y * 3) % 5 == 0) or ((x * 3 - y * 2) % 6 == 0)
                ramp_n = "straw" if (th % 3 == 0) else ("cedar" if ang_streak else "wood")
                idx = (5 if (y < 23 and x < 30) else 3) + (1 if ang_streak else -1)
                cv.px(x, y, rc(ramp_n, idx))
            else:
                # Deep shadowy down-lined nest bowl
                bh = hash2d(x, y, 105)
                cv.px(x, y, rc("darkwood" if bh % 2 == 0 else "soil", 1 + (bh % 2)))

    # Jutting deadwood branches around outer rim
    for x0, y0, x1, y1 in ((8, 22, 3, 19), (12, 16, 8, 12), (36, 16, 41, 13), (39, 27, 45, 29), (14, 34, 9, 38)):
        cv.line(x0, y0, x1, y1, rc("wood", 0))
        cv.line(x0, y0 - 1, x1, y1 - 1, rc("cedar", 4))

    # Two Large Speckled Monster Eggs nestled in the center bowl
    for ecx, ecy, erx, ery in ((21, 22, 3.8, 4.8), (28, 24, 3.4, 4.3)):
        cv.ellipse(ecx, ecy, erx + 0.8, ery + 0.8, rc("stone", 0))
        for ey in range(ecy - 5, ecy + 6):
            for ex in range(ecx - 4, ecx + 5):
                if ((ex - ecx) / erx) ** 2 + ((ey - ecy) / ery) ** 2 <= 1.0:
                    light = -(ex - ecx) * 0.7 - (ey - ecy) * 0.8
                    c_egg = rc("white", 6) if light > 1.8 else (rc("cream", 5) if light > -0.8 else rc("cream", 3))
                    # Russet-brown speckles
                    if hash2d(ex, ey, ecx * 7) % 6 == 0 and light <= 2.2:
                        c_egg = rc("rooftile", 3 if light > 0 else 2)
                    cv.px(ex, ey, c_egg)

    # Bleached Horned Beast Skull & Rib Bones on left rim (x=9..18, y=24..33)
    _draw_skull_tiny(cv, 13, 27, horned=True)
    for rx_i in range(3):
        cv.line(16 + rx_i * 2, 30, 15 + rx_i * 2, 33, rc("cream", 5))
        cv.px(16 + rx_i * 2, 34, rc("stone", 0))

    # Shattered Knight's Heater Shield wedged into right twigs (x=32..41, y=24..34)
    cv.poly([(33, 25), (40, 26), (39, 33), (35, 34), (32, 30)], rc("steel", 0))
    cv.poly([(34, 26), (39, 27), (38, 32), (35, 33), (33, 30)], rc("red", 3))
    cv.line(34, 26, 39, 27, rc("steel", 5))  # Iron shield rim
    cv.line(35, 28, 38, 31, rc("wood", 1))   # Jagged claw gash across shield
    cv.px(36, 29, rc("yellow", 4))

    # Scattered white-grey primary feathers
    for fx, fy in ((18, 16), (31, 18), (24, 31)):
        cv.line(fx, fy, fx + 2, fy - 1, rc("coolwhite", 5))
        cv.px(fx, fy + 1, rc("ibushi", 2))

    save_v7_piece("bd-v7-kit-griffin-bone-eyrie", [cv], w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-griffin-bone-eyrie",
        "kit_id": "bd-v7-kit-griffin-bone-eyrie",
        "ko_name": "절벽 괴조 해골 둥지 3×3",
        "short_label": "절벽 괴조 둥지",
        "axis": "axis2_hunter_order",
        "width": w,
        "height": h,
        "frames": 1,
        "fps": 8,
        "passable": False,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["prop", "nest", "monster", "griffin", "bones", "괴조둥지", "절벽", "해골", "알"],
        "themes": ["mountain", "cliff", "wilderness", "절벽", "산악"],
        "description": "험준한 바위 절벽 위 엮은 마른 가지 속에 거대 반점 알 두 개와 부러진 기사 방패·짐승 뼈가 흩어진 괴조 둥지.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 8. bd-v7-kit-swamp-willow-lantern-altar (3x3 = 48x48, 12f)
# ==============================================================================


def build_swamp_willow_lantern_altar() -> dict:
    w, h, nf = 3, 3, 12
    base = Canvas(w * 16, h * 16)

    # Stagnant dark swamp pool at base (cx=24, cy=37, rx=21, ry=9.5)
    for y in range(27, 47):
        for x in range(3, 45):
            d = ((x - 24) / 20.8) ** 2 + ((y - 37) / 9.4) ** 2
            if d <= 1.0:
                wh = hash2d(x, y, 33)
                if d > 0.88:
                    base.px(x, y, rc("midori", 0))
                else:
                    base.px(x, y, rc("midori" if wh % 3 else "teal", 1 + (1 if d < 0.5 and wh % 4 == 0 else 0)))
    # Floating duckweed / moss pads on pool
    for px_c, py_c in ((10, 39), (37, 40), (16, 43), (31, 43)):
        base.ellipse(px_c, py_c, 2.4, 1.1, rc("moss", 2))
        base.px(px_c - 1, py_c, rc("moss", 4))

    # Gnarled Hollow Swamp-Willow Trunk & Root Buttresses (x=12..35, y=7..38)
    roots = [((17, 29), (9, 37)), ((19, 31), (14, 40)), ((29, 31), (34, 40)), ((31, 29), (39, 37))]
    for (x0, y0), (x1, y1) in roots:
        for dx in (-1, 0, 1):
            base.line(x0 + dx, y0, x1 + dx, y1, rc("darkwood", 0 if abs(dx) == 1 else 3))

    # Trunk body with vertical bark ridges
    for y in range(9, 35):
        half = 6 + max(0, (y - 22) // 3)
        for x in range(24 - half, 24 + half + 1):
            if abs(x - 24) == half:
                base.px(x, y, rc("darkwood", 0))
            else:
                ridge = (x + (y // 4)) % 3 == 0
                shade = 4 if (x < 23 and not ridge) else (2 if ridge else 3)
                base.px(x, y, rc("wood" if x < 25 else "darkwood", shade))
    scatter_moss(base, 16, 12, 32, 34, density=5, seed=119)

    # Hollow Altar Niche carved inside trunk (x=20..28, y=22..33) + mossy stone offering slab
    base.ellipse(24, 27, 4.2, 5.5, rc("ink", 0))
    fill_stone_top(base, 19, 31, 29, 34, ramp="stone", base=4, slab_w=5, slab_h=2)
    # Bone talismans hung above hollow
    base.vline(22, 20, 23, rc("cream", 5))
    base.vline(26, 20, 23, rc("cream", 4))

    # Spreading Dead Willow Boughs (x=5..43, y=3..18) + cascading moss curtains
    boughs = [((22, 12), (12, 7)), ((12, 7), (6, 10)), ((26, 12), (36, 7)), ((36, 7), (42, 11)), ((24, 10), (24, 4))]
    for (x0, y0), (x1, y1) in boughs:
        base.line(x0, y0 + 1, x1, y1 + 1, rc("darkwood", 0))
        base.line(x0, y0, x1, y1, rc("wood", 4))
    # Hanging weeping-willow moss strands across top canopy
    strand_xs = [6, 9, 12, 15, 18, 21, 27, 30, 33, 36, 39, 42]
    for sx in strand_xs:
        top_sy = 5 + (abs(sx - 24) // 5)
        len_s = 6 + (hash2d(sx, 0, 51) % 6)
        for dy in range(len_s):
            c_m = rc("moss" if dy % 2 == 0 else "midori", 4 if dy < 3 else (3 if dy < len_s - 2 else 1))
            base.px(sx, top_sy + dy, c_m)

    # Twin rusted iron cage lanterns hanging at (9, 18) and (39, 19)
    for lx, ly in ((9, 18), (39, 19)):
        base.vline(lx, ly - 7, ly - 2, rc("steel", 2))
        base.frame(lx - 2, ly - 2, lx + 2, ly + 3, rc("ibushi", 0))
        base.hline(lx - 2, lx + 2, ly - 2, rc("ibushi", 4))

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * f / nf

        # Ghost-cyan lantern flames & hollow altar shrine flame
        for lx, ly, ph_off in ((9, 18, 0.0), (39, 19, 2.1), (24, 29, 1.0)):
            flick = 1 if math.sin(phase + ph_off) > 0.25 else 0
            cv.rect(lx - 1, ly - 1, lx + 1, ly + 2, rc("teal", 4))
            cv.px(lx, ly, rc("white", 6))
            cv.px(lx, ly - 1 - flick, rc("glass", 6))

        # Three orbiting pale cyan-emerald will-o'-wisps drifting above the swamp
        wisps = [
            (14.0, 25.0, 2.2, 0.0),
            (34.0, 26.0, 2.4, 2.1),
            (24.0, 16.0, 1.8, 4.2),
        ]
        for wx0, wy0, rad, w_off in wisps:
            wx = int(round(wx0 + math.cos(phase + w_off) * rad))
            wy = int(round(wy0 + math.sin(phase + w_off) * (rad * 0.6)))
            cv.disc(wx, wy, 1.5, rc("teal", 3))
            cv.px(wx, wy, rc("white", 6))
            cv.px(wx, wy - 2, rc("teal", 5))
            # Soft reflection speck on swamp water directly below left/right wisps
            if wy > 20:
                cv.px(wx, 38 + (wx % 3), rc("teal", 4))

        # Expanding bog ripple ring around center-front water (24, 41)
        rip_r = 2.0 + ((f % 6) / 5.0) * 5.5
        if f % 6 < 5:
            cv.ring_ellipse(24, 41, rip_r, rip_r * 0.38, 0.9, rc("teal", 3 if (f % 6) < 3 else 2))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-swamp-willow-lantern-altar", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-swamp-willow-lantern-altar",
        "kit_id": "bd-v7-kit-swamp-willow-lantern-altar",
        "ko_name": "안개 늪지 도깨비불 고목 제단 3×3",
        "short_label": "늪지 도깨비불 제단",
        "axis": "axis3_witch_mercenary",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 8,
        "passable": False,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0], [2, 0]],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["shrine", "altar", "swamp", "willow", "wisp", "늪지", "도깨비불", "고목제단"],
        "themes": ["swamp", "forest", "ruins", "늪지", "숲"],
        "description": "이끼 늘어진 고목 구멍 제단과 녹슨 철등불 주변으로 창백한 청록 귀화가 떠다니는 안개 늪지 성소.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 9. bd-v7-kit-witch-crystal-crucible (2x2 = 32x32, 12f)
# ==============================================================================


def build_witch_crystal_crucible() -> dict:
    w, h, nf = 2, 2, 12
    base = Canvas(w * 16, h * 16)
    draw_ground_shadow(base, 16, 27, 12, 3.8)

    # Ash-strewn cracked stone hearth pad (cx=16, cy=26, rx=11, ry=4)
    base.ellipse(16, 26, 11, 4.0, rc("pavement", 0))
    base.ellipse(16, 25.5, 9.8, 3.2, rc("concrete", 2))
    for ax, ay in ((9, 26), (22, 26), (15, 28)):
        base.px(ax, ay, rc("white", 3))  # Pale wood-ash flecks

    # Wrought-Iron Tripod Legs (left, right, front-center claw feet)
    for lx0, ly0, lx1, ly1 in ((9, 17, 5, 27), (22, 17, 26, 27), (16, 21, 16, 29)):
        base.line(lx0, ly0, lx1, ly1, rc("kuro", 0))
        base.line(lx0 + 1, ly0, lx1 + 1, ly1, rc("ibushi", 3))
        base.px(lx1, ly1, rc("steel", 4))

    # Heavy Riveted Cast-Iron Crucible Bowl (cx=16, cy=18, rx=9.5, ry=6.5)
    for y in range(12, 25):
        for x in range(6, 27):
            d = ((x - 16) / 9.5) ** 2 + ((y - 17.5) / 6.2) ** 2
            if d <= 1.0:
                if d > 0.84 or y == 24:
                    base.px(x, y, rc("kuro", 0))
                else:
                    light = -(x - 16) * 0.6 - (y - 17) * 0.4
                    idx = 4 if light > 2.2 else (2 if light > -1.5 else 1)
                    base.px(x, y, rc("ibushi", idx))
    # Iron carry-ring handles on left & right sides
    base.ring_ellipse(6, 17, 2.0, 2.2, 1.0, rc("steel", 3))
    base.ring_ellipse(26, 17, 2.0, 2.2, 1.0, rc("steel", 2))

    # Wide 3/4 Rim Lip & Molten Violet-Ash Mana Crystal Slag Pool (cx=16, cy=13.5, rx=8.8, ry=3.3)
    base.ellipse(16, 13.5, 9.2, 3.6, rc("kuro", 0))
    base.ring_ellipse(16, 13.5, 8.6, 3.1, 1.1, rc("steel", 4))
    base.ellipse(16, 13.5, 7.2, 2.2, rc("pink", 2))
    # Unmelted jagged mana crystal shards jutting from bath
    base.poly([(11, 14), (13, 10), (15, 14)], rc("pink", 4))
    base.px(13, 11, rc("white", 6))
    base.poly([(18, 14), (20, 11), (21, 14)], rc("navy", 4))
    base.px(20, 12, rc("pink", 5))

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * f / nf

        # Glowing carved runes pulsing on the iron crucible belly
        rune_c = rc("pink", 5 if (f % 6 in (2, 3, 4)) else 3)
        for rx_p in (12, 16, 20):
            cv.px(rx_p, 19, rune_c)
            cv.px(rx_p, 20, rc("pink", 2))

        # Molten crystal bath swirl
        sx_m = int(round(16 + math.cos(phase) * 3.5))
        cv.hline(sx_m - 1, sx_m + 1, 13, rc("pink", 5))
        cv.px(sx_m, 13, rc("white", 6))

        # Swirling Violet & Ash Mana Flame Vortex (custom helical flame tongues y=2..13)
        draw_flame(cv, 16, 13, 9, 11, f, nf, style="miasma", seed=909)
        for dy in range(1, 11):
            t = dy / 10.0
            vx = int(round(16 + math.sin(phase * 1.0 - t * 3.8) * (3.2 * (1.0 - t * 0.45))))
            vy = 13 - dy
            cv.px(vx, vy, rc("pink", 5 if dy < 6 else 4))
            if dy < 5:
                cv.px(vx + 1, vy, rc("coolwhite", 5))
            # Orbiting grey-ash & violet spark motes
            ax = int(round(16 - math.sin(phase + t * 3.2) * 4.2))
            if (dy + f) % 4 == 0 and vy >= 2:
                cv.px(ax, vy, rc("concrete", 5) if dy % 2 else rc("pink", 4))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-witch-crystal-crucible", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-witch-crystal-crucible",
        "kit_id": "bd-v7-kit-witch-crystal-crucible",
        "ko_name": "잿빛 마녀의 마석 용해 도가니 2×2",
        "short_label": "마석 용해 도가니",
        "axis": "axis3_witch_mercenary",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 10,
        "passable": False,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["prop", "witch", "crucible", "cauldron", "crystal", "마녀", "도가니", "마석"],
        "themes": ["swamp", "camp", "ruins", "interior", "마녀숲", "실내"],
        "description": "보랏빛·잿빛 마력 불꽃이 소용돌이치며 마석 결정이 녹아내리는 삼각대 주철 용해 화로.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 10. bd-v7-kit-mercenary-spear-cheval (3x2 = 48x32, 1f)
# ==============================================================================


def build_mercenary_spear_cheval() -> dict:
    w, h = 3, 2
    cv = Canvas(w * 16, h * 16)
    draw_ground_shadow(cv, 24, 26, 21, 4.2)

    # Trench sandbags / earth anchors under left & right ends
    for bx in (9, 38):
        cv.ellipse(bx, 25, 5.5, 2.6, rc("soil", 0))
        cv.ellipse(bx, 24.5, 4.6, 2.0, rc("straw", 3))
        cv.hline(bx - 2, bx + 2, 24, rc("straw", 5))

    # Rear-pointing sharpened oak stakes & iron-shod pikes (drawn behind central spine)
    spike_xs = [8, 15, 22, 29, 36, 41]
    for i, sx in enumerate(spike_xs):
        # Upward-back slanting stake + downward-front brace leg
        tx, ty = sx - 3 + (i % 2), 4 + (i % 2) * 2
        bx_f, by_f = sx + 3, 28
        for d in (-1, 0, 1):
            c_st = rc("darkwood", 0 if abs(d) == 1 else 4)
            cv.line(sx + d, 19, tx + d, ty + 3, c_st)
            cv.line(sx + d, 19, bx_f + d, by_f, rc("wood", 0 if abs(d) == 1 else 3))
        # Forged steel pike-head or whittled oak point at upper tip
        if i % 2 == 0:
            cv.poly([(tx - 1, ty + 3), (tx, ty - 1), (tx + 2, ty + 3)], rc("steel", 0))
            cv.line(tx, ty, tx, ty + 2, rc("steel", 6))
        else:
            cv.poly([(tx - 1, ty + 3), (tx, ty), (tx + 1, ty + 3)], rc("cedar", 6))

    # Heavy Squared Central Oak Spine Beam (x=4..43, y=16..21)
    _draw_timber_beam_h(cv, 4, 16, 43, 21, ramp="wood", seed=141)
    _draw_iron_bracket(cv, 5, 16, 8, 21)
    _draw_iron_bracket(cv, 39, 16, 42, 21)

    # Forward-jutting sharpened oak stakes crossing over the spine (3/4 front depth!)
    for i, sx in enumerate([11, 19, 27, 35]):
        fx, fy = sx - 2, 27
        rx, ry = sx + 3, 6 + (i % 2)
        for d in (-1, 0, 1):
            cv.line(rx + d, ry + 2, fx + d, fy - 2, rc("wood", 0 if abs(d) == 1 else 5))
        # Bright whittled wooden cone tip in front + steel tip at rear-top
        cv.poly([(fx - 1, fy - 3), (fx, fy), (fx + 2, fy - 2)], rc("cedar", 6))
        cv.poly([(rx - 1, ry + 2), (rx + 1, ry - 1), (rx + 2, ry + 2)], rc("steel", 5))
        # Rope lashing X-knot at spine intersection
        cv.rect(sx - 1, 17, sx + 1, 20, rc("straw", 4))

    # Heavy Forged Iron Chain swags draping across the barricade
    for cx_s in (14, 30):
        for dx in range(-5, 6):
            cy_s = 20 + int(round(2.4 * (1.0 - (dx / 5.5) ** 2)))
            cv.px(cx_s + dx, cy_s, rc("steel", 5 if dx % 2 == 0 else 1))
            cv.px_if_empty(cx_s + dx, cy_s + 1, rc("steel", 0))

    # Dented mercenary round buckler hung at center (x=23, y=19)
    cv.disc(23, 19, 3.2, rc("steel", 0))
    cv.disc(23, 19, 2.3, rc("red", 3))
    cv.px(23, 19, rc("steel", 6))

    save_v7_piece("bd-v7-kit-mercenary-spear-cheval", [cv], w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-mercenary-spear-cheval",
        "kit_id": "bd-v7-kit-mercenary-spear-cheval",
        "ko_name": "참호 목책 바리케이드(거마창) 3×2",
        "short_label": "참호 거마창 목책",
        "axis": "axis3_witch_mercenary",
        "width": w,
        "height": h,
        "frames": 1,
        "fps": 8,
        "passable": False,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["barricade", "defense", "cheval", "spear", "mercenary", "목책", "바리케이드", "거마창"],
        "themes": ["battlefield", "fortress", "camp", "전장", "참호"],
        "description": "날카롭게 깎은 참나무 말뚝과 강철 창날을 쇠사슬·밧줄로 엮어 세운 용병단 참호 방어 거마창.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 11. bd-v7-kit-armored-war-wagon (4x2 = 64x32, 8f)
# ==============================================================================


def build_armored_war_wagon() -> dict:
    w, h, nf = 4, 2, 8
    base = Canvas(w * 16, h * 16)
    draw_ground_shadow(base, 30, 28, 26, 3.6)

    # Far-side wheels peeking slightly behind chassis
    for wx in (20, 46):
        base.disc(wx, 24, 4.5, rc("darkwood", 0))
        base.disc(wx, 24, 3.4, rc("darkwood", 2))

    # Draft tongue & iron yoke hitch extending right (x=51..62, y=20..25)
    base.line(51, 21, 61, 23, rc("wood", 0))
    base.line(51, 20, 61, 22, rc("wood", 4))
    base.vline(60, 19, 25, rc("steel", 4))
    base.ring_ellipse(61, 22, 1.5, 1.5, 0.9, rc("steel", 5))

    # Heavy Armored Timber & Iron-Plate Wagon Hull (x=7..53, y=6..24)
    # Sloped riveted iron roof deck (y=6..13)
    base.poly([(9, 6), (51, 6), (53, 13), (7, 13)], rc("ibushi", 0))
    for y in range(7, 13):
        for x in range(9, 52):
            plate_seam = (x - 9) % 8 == 0
            idx = 2 if plate_seam else (5 if y <= 8 else (4 if y <= 10 else 3))
            base.px(x, y, rc("ibushi", idx))
            if y in (8, 12) and (x % 4 == 0):
                base.px(x, y, rc("steel", 6))  # Roof rivets

    # Lashed canvas supply roll & spare spears strapped atop roof (x=16..44, y=4..9)
    base.rect(18, 4, 35, 8, rc("straw", 0))
    base.rect(19, 5, 34, 7, rc("straw", 4))
    base.hline(19, 34, 5, rc("cream", 5))
    for rx_s in (22, 28, 32):
        base.vline(rx_s, 4, 8, rc("wood", 2))  # Leather tie straps
    # Spare polearms strapped along roof ridge
    base.hline(14, 46, 8, rc("wood", 4))
    base.poly([(46, 7), (49, 8), (46, 9)], rc("steel", 6))

    # Front hull side-wall (x=7..53, y=13..24) with arrow loops & overlapping pavise shields
    fill_wood_planks(base, 7, 13, 53, 24, ramp="darkwood", base=3, plank_size=3, seed=171)
    _draw_iron_bracket(base, 7, 13, 53, 14)
    _draw_iron_bracket(base, 7, 22, 53, 24)
    # Narrow horizontal crossbow firing slits
    for sx in (15, 29, 43):
        base.hline(sx - 2, sx + 2, 15, rc("ink", 0))
        base.hline(sx - 2, sx + 2, 14, rc("steel", 4))

    # Overlapping mercenary pavise shields bolted along hull (alternating crimson & steel)
    shield_xs = [12, 20, 28, 36, 44]
    for i, shx in enumerate(shield_xs):
        ramp_s = "red" if (i % 2 == 0) else "steel"
        base.poly([(shx - 3, 16), (shx + 3, 16), (shx + 3, 21), (shx, 23), (shx - 3, 21)], rc("kuro", 0))
        base.poly([(shx - 2, 17), (shx + 2, 17), (shx + 2, 21), (shx, 22), (shx - 2, 21)], rc(ramp_s, 3))
        base.hline(shx - 2, shx + 2, 17, rc(ramp_s, 5))
        base.px(shx, 19, rc("yellow", 4))  # Brass shield boss

    # Foreground Iron-Rimmed Spoked Wheels at cx=16, cy=25 and cx=43, cy=25
    for wx in (16, 43):
        base.disc(wx, 25, 5.4, rc("steel", 0))
        base.ring_ellipse(wx, 25, 5.0, 5.0, 1.2, rc("steel", 4))
        base.disc(wx, 25, 3.6, rc("darkwood", 1))
        for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2), (-2, 2), (2, -2)):
            base.line(wx, 25, wx + dx, 25 + dy, rc("wood", 4))
        base.disc(wx, 25, 1.5, rc("steel", 5))
        base.px(wx, 25, rc("yellow", 4))

    # Twin iron cresset torch brackets at front-left (x=5, y=13) and front-right (x=55, y=13)
    for tx, arm_dx in ((5, 2), (55, -2)):
        base.line(tx, 13, tx + arm_dx, 15, rc("steel", 3))
        base.rect(tx - 1, 11, tx + 1, 13, rc("ibushi", 1))
        base.hline(tx - 1, tx + 1, 11, rc("steel", 4))

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        draw_flame(cv, 5, 10, 4, 6, f, nf, style="fire", seed=611)
        draw_flame(cv, 55, 10, 4, 6, (f + 3) % nf, nf, style="fire", seed=617)
        # Warm torchlight glint dancing on outer shield rims
        glint_c = rc("yellow", 5 if f % 2 == 0 else 4)
        cv.px(9, 17, glint_c)
        cv.px(47, 17, rc("orange", 4 if f % 2 == 0 else 5))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-armored-war-wagon", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-armored-war-wagon",
        "kit_id": "bd-v7-kit-armored-war-wagon",
        "ko_name": "용병단 철갑 보급 마차 4×2",
        "short_label": "철갑 보급 마차",
        "axis": "axis3_witch_mercenary",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 8,
        "passable": False,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["vehicle", "wagon", "armored", "mercenary", "철갑마차", "보급마차", "용병단"],
        "themes": ["road", "battlefield", "camp", "가도", "전장", "야영지"],
        "description": "징 박힌 철갑 지붕과 방패 장갑판, 총안구, 양옆 횃불 등불을 갖춘 중장갑 용병단 보급 마차.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 12. bd-v7-kit-monster-bait-brazier (2x2 = 32x32, 8f)
# ==============================================================================


def build_monster_bait_brazier() -> dict:
    w, h, nf = 2, 2, 8
    base = Canvas(w * 16, h * 16)
    draw_ground_shadow(base, 16, 28, 10, 3.2)

    # Ring of rough field stones & dark stained earth around stake base
    for sx, sy in ((9, 27), (13, 29), (19, 29), (23, 27), (11, 25), (21, 25)):
        base.ellipse(sx, sy, 2.3, 1.5, rc("stone", 0))
        base.ellipse(sx, sy - 0.3, 1.5, 1.0, rc("stone", 3))

    # Central Driven Oak Stake & Diagonal Tripod Braces (y=17..29)
    base.line(15, 20, 9, 28, rc("darkwood", 0))
    base.line(15, 19, 9, 27, rc("wood", 3))
    base.line(17, 20, 23, 28, rc("darkwood", 0))
    base.line(17, 19, 23, 27, rc("wood", 2))
    _draw_timber_post(base, 14, 17, 17, 29, ramp="darkwood", seed=91)

    # Hung bone fangs & crimson hunter bait cloth talismans under basket
    base.vline(11, 20, 23, rc("cream", 5))
    base.vline(21, 20, 23, rc("cream", 4))
    base.vline(13, 20, 24, rc("red", 3))

    # Spiked Wrought-Iron Censer Basket (cx=16, y=12..19)
    base.poly([(8, 13), (24, 13), (21, 19), (11, 19)], rc("kuro", 0))
    for bx in range(10, 23, 3):
        base.line(bx, 13, 12 + (bx - 10) * 8 // 12, 19, rc("steel", 3))
    base.hline(8, 24, 13, rc("steel", 4))
    # Iron rim spikes
    for spx in (8, 12, 16, 20, 24):
        base.px(spx, 11, rc("steel", 5))
        base.px(spx, 12, rc("steel", 2))
    # Packed crimson bait-herbs & charred meat chunks inside basket
    for x in range(10, 23):
        base.px(x, 14, rc("maple" if x % 2 == 0 else "red", 2))
        base.px(x, 15, rc("red" if x % 3 == 0 else "aka", 3))

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * f / nf

        # Pulsing crimson herb embers inside basket
        for ex in (11, 14, 17, 20):
            glow = 5 if ((ex + f) % 3 == 0) else 3
            cv.px(ex, 14, rc("orange" if glow == 5 else "red", glow))
            if glow == 5:
                cv.px(ex, 13, rc("yellow", 4))

        # Thick Dark-Crimson Scented Bait Smoke Plume curling upward (y=1..12)
        for dy in range(1, 12):
            t = dy / 11.0
            cx_s = 16.0 + math.sin(phase - t * 3.0) * (2.4 * t)
            r_s = 1.6 + t * 2.2 + 0.3 * math.cos(phase * 2 + dy)
            y = 12 - dy
            for x in range(int(cx_s - r_s - 1), int(cx_s + r_s + 2)):
                dist = abs(x - cx_s)
                if dist <= r_s:
                    if dist > r_s - 0.8:
                        c_sm = rc("maple", 0 if dy > 5 else 1)
                    elif dy < 4 and dist < 1.1:
                        c_sm = rc("red", 4)
                    else:
                        c_sm = rc("maple" if (x + dy + f) % 2 == 0 else "pink", 2 if dy < 7 else 1)
                    cv.px(x, y, c_sm)

        # Rising crimson ember sparks & fluttering cloth fetish
        sp_y = 11 - ((f * 2) % 9)
        sp_x = 16 + int(round(math.cos(phase) * 3))
        cv.px(sp_x, sp_y, rc("orange", 5))
        if f in (2, 3, 4):
            cv.px(14, 24, rc("red", 4))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-monster-bait-brazier", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-monster-bait-brazier",
        "kit_id": "bd-v7-kit-monster-bait-brazier",
        "ko_name": "마수 유인 향로 말뚝 2×2",
        "short_label": "마수 유인 향로",
        "axis": "axis2_hunter_order",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 8,
        "passable": False,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["prop", "brazier", "bait", "hunter", "incense", "향로", "마수유인", "사냥미끼"],
        "themes": ["forest", "mountain", "swamp", "숲", "사냥터"],
        "description": "짐승 송곳니 부적이 매달린 말뚝 위 철망 화로에서 검붉은 유인 연기와 약초 불씨가 피어오르는 사냥 미끼 향로.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 13. bd-v7-kit-silver-chain-coffin (2x2 = 32x32, 12f)
# ==============================================================================


def build_silver_chain_coffin() -> dict:
    w, h, nf = 2, 2, 12
    base = Canvas(w * 16, h * 16)
    draw_ground_shadow(base, 16, 27, 13, 3.8)

    # Stepped ancient stone plinth (x=2..29, y=22..29)
    fill_ashlar(base, 2, 23, 29, 28, ramp="stone", base=2, course_h=3, block_w=6, seed=211)
    fill_stone_top(base, 3, 21, 28, 24, ramp="stone", base=4, slab_w=6, slab_h=2, seed=213)
    scatter_moss(base, 2, 24, 29, 28, density=6, seed=217)

    # Heavy Carved Stone Sarcophagus Trough (x=4..27, y=14..23)
    fill_ashlar(base, 4, 15, 27, 23, ramp="stone", base=2, course_h=4, block_w=5, seed=223)
    # Dark 2px ajar fissure under shifted heavy lid (y=13..15) where crimson curse seeps out!
    base.rect(5, 13, 26, 15, rc("ink", 0))
    base.hline(6, 25, 14, rc("maple", 2))

    # Beveled 3/4 Dark-Stone Sarcophagus Lid (shifted 1px right: x=5..27, y=7..13)
    fill_stone_top(base, 5, 7, 27, 13, ramp="stone", base=3, slab_w=7, slab_h=3, seed=227)
    # Sculpted hunter-warding cross relief on lid top
    base.hline(9, 23, 10, rc("stone", 5))
    base.vline(15, 8, 12, rc("stone", 5))
    base.hline(9, 23, 11, rc("stone", 1))

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * f / nf
        tremor = 1 if f in (3, 9) else (-1 if f in (4, 10) else 0)

        # Crimson curse mist seeping out from the ajar lid seam (y=13..15) and curling upward
        for sx, ph_o in ((7, 0.0), (13, 1.4), (19, 2.8), (24, 4.1)):
            glow = 5 if math.sin(phase + ph_o) > 0.1 else 3
            cv.px(sx, 14, rc("red", glow))
            cv.px(sx + 1, 14, rc("pink", 4 if glow == 5 else 2))
            wy = 13 - ((f + sx) % 6)
            wx = sx + int(round(math.sin(phase + sx) * 1.3))
            cv.px(wx, wy, rc("red" if wy >= 11 else "pink", 4 if wy >= 10 else 3))
            if wy >= 10:
                cv.px_if_empty(wx, wy - 1, rc("maple", 2))

        # Three Crisscrossing Blessed Silver Chains & Front Silver Padlock (trembling on tremor frames!)
        for cx_b in (9, 16, 23):
            sh = tremor if (cx_b == 16 or tremor != 0) else 0
            # Chain across top lid
            for y_c in range(7, 14):
                cv.px(cx_b + sh, y_c, rc("white" if y_c % 2 == 0 else "coolwhite", 6 if y_c < 10 else 4))
                cv.px_if_empty(cx_b + sh + 1, y_c, rc("steel", 1))
            # Chain down front trough
            for y_c in range(14, 24):
                cv.px(cx_b + sh, y_c, rc("coolwhite", 5 if y_c % 2 == 0 else 3))
                cv.px(cx_b + sh + 1, y_c, rc("steel", 1))
        # Diagonal binding chain across front face
        cv.line(6, 15, 25, 22, rc("coolwhite", 4))
        # Central silver ward padlock at (15..17, 15..19)
        px_l = 16 + tremor
        cv.rect(px_l - 1, 16, px_l + 1, 19, rc("steel", 0))
        cv.rect(px_l - 1, 16, px_l, 18, rc("white", 6))
        cv.px(px_l, 17, rc("glass", 5))

        # Silver ward flash suppressing the curse on peak tremor frames
        if f in (4, 10):
            draw_sparkle(cv, px_l, 16, 2, core=rc("white", 6), arm=rc("glass", 5))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-silver-chain-coffin", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-silver-chain-coffin",
        "kit_id": "bd-v7-kit-silver-chain-coffin",
        "ko_name": "은사슬 봉인 석관 2×2",
        "short_label": "은사슬 봉인 석관",
        "axis": "axis2_hunter_order",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 9,
        "passable": False,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["prop", "coffin", "sarcophagus", "silver", "curse", "석관", "은사슬", "봉인"],
        "themes": ["crypt", "dungeon", "ruins", "지하묘지", "유적"],
        "description": "어긋난 석관 뚜껑 틈새로 붉은 저주 안개가 새어나오며 축성된 은사슬과 자물쇠가 미세하게 떨리는 고대 봉인 석관.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 14. bd-v7-kit-frontier-toll-boom (3x2 = 48x32, 1f)
# ==============================================================================


def build_frontier_toll_boom() -> dict:
    w, h = 3, 2
    cv = Canvas(w * 16, h * 16)
    draw_ground_shadow(cv, 10, 28, 9, 3.2)
    draw_ground_shadow(cv, 30, 28, 16, 2.8)

    # Left (x=2..15, y=4..29): Compact Border Guardhouse Hood & Halberd Rack
    fill_ashlar(cv, 2, 20, 14, 28, ramp="stone", base=3, course_h=4, block_w=5, seed=301)
    fill_wood_planks(cv, 3, 10, 13, 20, ramp="wood", base=3, plank_size=3, vertical=True, seed=303)
    # Dark sentry window slit & hanging iron lantern
    cv.rect(6, 12, 10, 16, rc("ink", 0))
    cv.hline(6, 10, 16, rc("cedar", 5))
    cv.rect(14, 12, 16, 15, rc("yellow", 4))
    cv.frame(14, 11, 16, 15, rc("steel", 1))
    # Pitched slate-and-timber sentry roof (x=1..15, y=4..10)
    cv.poly([(1, 10), (8, 4), (15, 10)], rc("kawara", 0))
    cv.poly([(2, 9), (8, 5), (14, 9)], rc("kawara", 4))
    cv.line(2, 9, 8, 5, rc("kawara", 6))

    # Upright Spear / Halberd Rack in front-left of sentry post (x=3..11, y=9..28)
    for sx in (4, 7, 10):
        cv.vline(sx, 8, 27, rc("cedar", 4))
        cv.poly([(sx - 1, 9), (sx, 5), (sx + 1, 9)], rc("steel", 5))
    cv.hline(3, 11, 21, rc("darkwood", 2))

    # Pivot Fulcrum Post (x=16..20, y=14..28) & Right Forked Catch-Post (x=41..45, y=15..28)
    _draw_timber_post(cv, 16, 14, 20, 28, ramp="darkwood", seed=307)
    _draw_timber_post(cv, 41, 15, 44, 28, ramp="darkwood", seed=311)
    _draw_iron_bracket(cv, 16, 16, 20, 20)

    # Stone Counterweight Box on left tail of boom (x=9..15, y=17..23)
    cv.rect(9, 17, 15, 23, rc("darkwood", 0))
    fill_ashlar(cv, 10, 18, 14, 22, ramp="stone", base=4, course_h=2, block_w=3, contour=False)

    # Red-and-White Diagonal-Striped Wooden Toll Boom Bar (x=12..46, y=16..20)
    cv.frame(12, 16, 46, 20, rc("wood", 0))
    for y in range(17, 20):
        for x in range(13, 46):
            stripe = ((x + y) // 4) % 2 == 0
            ramp_b = "red" if stripe else "white"
            shade = (4 if y == 17 else 3) if stripe else (6 if y == 17 else 4)
            cv.px(x, y, rc(ramp_b, shade))
    # Iron pivot bolt at x=18, y=18
    cv.disc(18, 18, 1.5, rc("steel", 5))
    cv.px(18, 18, rc("white", 6))

    save_v7_piece("bd-v7-kit-frontier-toll-boom", [cv], w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-frontier-toll-boom",
        "kit_id": "bd-v7-kit-frontier-toll-boom",
        "ko_name": "변경 검문소 차단봉과 초소 3×2",
        "short_label": "변경 검문 차단봉",
        "axis": "axis3_witch_mercenary",
        "width": w,
        "height": h,
        "frames": 1,
        "fps": 8,
        "passable": False,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["structure", "checkpoint", "toll", "barrier", "검문소", "차단봉", "초소", "변경"],
        "themes": ["road", "fortress", "town", "가도", "국경"],
        "description": "창 거치대가 딸린 소형 경비 초소와 붉은·흰 줄무늬 평형추 나무 차단봉이 놓인 변경 가도 검문소.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 15. bd-v7-kit-battlefield-crow-banners (3x3 = 48x48, 8f)
# ==============================================================================


def build_battlefield_crow_banners() -> dict:
    w, h, nf = 3, 3, 8
    base = Canvas(w * 16, h * 16)
    draw_ground_shadow(base, 24, 41, 20, 5.5)

    # Battlefield Cairn Mound of Mud, Stones, Splintered Shields & Fallen Helmets (y=32..45)
    for y in range(33, 45):
        for x in range(6, 43):
            if ((x - 24) / 18.5) ** 2 + ((y - 40) / 6.5) ** 2 <= 1.0:
                mh = hash2d(x, y, 401)
                base.px(x, y, rc("soil" if mh % 2 == 0 else "stone", 1 + (mh % 3)))
    contour_opaque(base, 5, 32, 44, 45, rc("soil", 0))

    # Broken round shield half buried on left (x=9..17, y=34..42)
    base.poly([(9, 39), (13, 34), (18, 36), (16, 42)], rc("wood", 0))
    base.poly([(10, 39), (13, 35), (17, 37), (15, 41)], rc("maple", 3))
    base.px(13, 38, rc("steel", 5))

    # Broken spears & swordgrave with dented steel kettle/sallet helmets
    # Left broken spear shaft
    base.line(12, 37, 6, 19, rc("darkwood", 0))
    base.line(13, 37, 7, 19, rc("wood", 4))
    # Sword planted upright at x=23, y=25..38 topped with steel sallet helmet
    base.vline(23, 27, 38, rc("steel", 4))
    base.hline(20, 26, 29, rc("yellow", 3))  # Crossguard
    base.ellipse(23, 26, 3.4, 2.5, rc("steel", 0))
    base.ellipse(23, 25.6, 2.6, 1.8, rc("steel", 4))
    base.px(22, 25, rc("white", 6))
    base.hline(21, 25, 26, rc("ink", 0))  # Visor slit

    # Second fallen helm at bottom-right (x=34, y=39)
    base.ellipse(34, 39, 3.0, 2.2, rc("steel", 0))
    base.ellipse(34, 38.6, 2.2, 1.4, rc("ibushi", 4))

    # Two Tall Standard Poles planted into the cairn:
    # Pole A (Main crimson mercenary banner): x=17, y=4..38
    base.vline(16, 5, 38, rc("darkwood", 0))
    base.vline(17, 5, 38, rc("wood", 4))
    base.poly([(15, 6), (17, 2), (18, 6)], rc("steel", 5))
    # Pole B (Secondary navy/ash company pennant): slanted from (29, 38) to (31, 10)
    base.line(29, 38, 31, 10, rc("darkwood", 0))
    base.line(30, 38, 32, 10, rc("wood", 3))
    base.poly([(30, 11), (32, 7), (33, 11)], rc("steel", 4))

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * f / nf

        # Tattered Crimson & Gold Swallowtail War Banner streaming right from Pole A (x=18..35, y=6..21)
        for dx in range(0, 18):
            x = 18 + dx
            wave = int(round(math.sin(phase - dx * 0.42) * (0.4 + dx * 0.09)))
            top_y = 6 + wave + (dx // 10)
            bot_y = 19 + wave - (dx // 7)
            # Ragged swallowtail notch & torn holes near right end
            for y in range(top_y, bot_y + 1):
                rel_y = y - top_y
                if dx > 11 and (bot_y - top_y) // 2 - 1 <= rel_y <= (bot_y - top_y) // 2 + 1:
                    continue
                if dx > 14 and hash2d(dx, rel_y, 17) % 3 == 0:
                    continue
                is_edge = (y == top_y or y == bot_y or dx == 17)
                if is_edge:
                    cv.px(x, y, rc("maple", 0))
                elif rel_y in (2, bot_y - top_y - 2) and dx < 13:
                    cv.px(x, y, rc("yellow", 4 if (dx + f) % 3 else 5))  # Gold border trim
                elif 4 <= dx <= 8 and 4 <= rel_y <= 8:
                    # Golden crow/blade emblem on cloth
                    cv.px(x, y, rc("yellow", 4) if (dx + rel_y) % 2 == 0 else rc("red", 3))
                else:
                    shade = 4 if math.cos(phase - dx * 0.42) > 0.2 else 2
                    cv.px(x, y, rc("red", shade))

        # Secondary Torn Dark-Navy Pennant streaming from Pole B (x=32..45, y=11..20)
        for dx in range(0, 13):
            x = 32 + dx
            wave2 = int(round(math.sin(phase + 1.2 - dx * 0.48) * (0.3 + dx * 0.09)))
            ty2 = 11 + wave2 + (dx // 5)
            by2 = 19 + wave2 - (dx // 4)
            for y in range(ty2, by2 + 1):
                if y == ty2 or y == by2:
                    cv.px(x, y, rc("navy", 0))
                elif y == ty2 + 2 and dx < 9:
                    cv.px(x, y, rc("coolwhite", 4))
                else:
                    cv.px(x, y, rc("navy", 4 if math.cos(phase + 1.2 - dx * 0.48) > 0 else 2))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-battlefield-crow-banners", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-battlefield-crow-banners",
        "kit_id": "bd-v7-kit-battlefield-crow-banners",
        "ko_name": "찢어진 군기와 부러진 창 무더기 3×3",
        "short_label": "전장 군기와 투구무덤",
        "axis": "axis3_witch_mercenary",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 8,
        "passable": False,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0], [2, 0]],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["prop", "banner", "battlefield", "grave", "mercenary", "군기", "전장", "투구무덤"],
        "themes": ["battlefield", "ruins", "mountain", "전장", "폐허"],
        "description": "진흙 언덕에 꽂힌 부러진 창칼과 찌그러진 투구 무덤 위로 해진 용병단 군기가 바람에 펄럭이는 전장 표식.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 16. bd-v7-kit-alchemical-herb-planter (2x2 = 32x32, 8f)
# ==============================================================================


def build_alchemical_herb_planter() -> dict:
    w, h, nf = 2, 2, 8
    base = Canvas(w * 16, h * 16)
    draw_ground_shadow(base, 16, 28, 14, 3.2)

    # Raised Monastery Ashlar Stone Planter Box (x=2..29, y=10..29)
    fill_ashlar(base, 2, 20, 29, 29, ramp="stone", base=3, course_h=4, block_w=6, seed=501)
    scatter_moss(base, 3, 23, 28, 28, density=5, seed=503)
    # Stone coping rim surrounding dark loam soil bed (y=10..20)
    fill_stone_top(base, 2, 10, 29, 20, ramp="stone", base=5, slab_w=6, slab_h=4, seed=509)
    # Recessed dark fertile soil interior (x=5..26, y=12..18)
    base.frame(4, 11, 27, 18, rc("stone", 1))
    for y in range(12, 18):
        for x in range(5, 27):
            sh = hash2d(x, y, 511)
            base.px(x, y, rc("soil", 1 + (sh % 3)))

    # Three Distinct Alchemical Herbs planted across the bed:
    # 1) Left (x=6..11, y=7..16): Silver-leaf Moonwort rosette
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 1), (-2, -2), (2, -2), (-1, -1), (1, -1)):
        base.px(8 + dx, 14 + dy, rc("teal", 2))
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (-1, -2), (1, -2)):
        base.px(8 + dx, 13 + dy, rc("coolwhite", 4))

    # 2) Center (x=13..18, y=4..16): Tall Bell-Blossom Nightshade stalk
    base.vline(15, 6, 16, rc("foliage", 2))
    base.line(15, 13, 13, 11, rc("foliage", 4))
    base.line(15, 12, 18, 10, rc("foliage", 3))
    # Hanging bell blossoms at (13, 8) and (17, 7)
    base.rect(12, 7, 14, 9, rc("pink", 3))
    base.px(13, 6, rc("foliage", 3))
    base.rect(16, 6, 18, 8, rc("pink", 4))
    base.px(17, 5, rc("foliage", 4))

    # 3) Right (x=20..26, y=6..16): Luminous Azure Ghost-Frond / Thorn-Herb
    for sx, top_y in ((21, 9), (23, 6), (25, 10)):
        base.vline(sx, top_y, 15, rc("midori", 2))
        base.disc(sx, top_y, 1.3, rc("glass", 4))

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * f / nf

        # Staggered bioluminescent silver-moonlight & azure glow across the 3 herbs
        p1 = math.sin(phase)
        p2 = math.sin(phase + 2.1)
        p3 = math.sin(phase + 4.2)

        # Left silver moonwort pulse
        cv.px(8, 12, rc("white", 6 if p1 > 0.2 else 4))
        cv.px(7, 11, rc("coolwhite", 5 if p1 > 0 else 3))
        cv.px(9, 11, rc("teal", 5 if p1 > 0 else 3))

        # Center nightshade bell glow
        cv.px(13, 8, rc("white", 6) if p2 > 0.3 else rc("pink", 5))
        cv.px(17, 7, rc("white", 6) if p2 < -0.2 else rc("pink", 5))

        # Right azure ghost-herb pulse + rising spore mote
        cv.px(23, 6, rc("white", 6) if p3 > 0.2 else rc("glass", 5))
        cv.px(21, 9, rc("glass", 6 if p3 > 0 else 4))
        cv.px(25, 10, rc("teal", 5 if p3 < 0 else 3))

        mote_y = 9 - (f % 5)
        cv.px(15 + (f % 2), mote_y, rc("coolwhite", 5))
        if f == 2:
            draw_sparkle(cv, 23, 5, 1, core=rc("white", 6), arm=rc("glass", 5))
        elif f == 6:
            draw_sparkle(cv, 8, 11, 1, core=rc("white", 6), arm=rc("teal", 4))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-alchemical-herb-planter", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-alchemical-herb-planter",
        "kit_id": "bd-v7-kit-alchemical-herb-planter",
        "ko_name": "독초·영초 석조 재배 화단 2×2",
        "short_label": "영초 석조 화단",
        "axis": "axis2_hunter_order",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 7,
        "passable": False,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["prop", "planter", "herb", "alchemy", "garden", "약초화단", "독초", "영초"],
        "themes": ["castle", "garden", "monastery", "수도원", "성채", "정원"],
        "description": "은빛 달풀·초롱 독초·청록 영초 세 종류가 심겨 밤마다 은은히 발광하는 수도원풍 석조 재배 화단.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 17. bd-v7-kit-harbor-crane-winch (3x3 = 48x48, 8f)
# ==============================================================================


def build_harbor_crane_winch() -> dict:
    w, h, nf = 3, 3, 8
    base = Canvas(w * 16, h * 16)
    draw_ground_shadow(base, 14, 42, 12, 4.0)

    # Heavy Bolted Stone-and-Oak Slewing Crane Base on Left (x=3..24, y=34..45) — 100% static left 2 cols!
    fill_ashlar(base, 3, 37, 24, 45, ramp="stone", base=3, course_h=4, block_w=6, seed=701)
    fill_wood_planks(base, 4, 34, 23, 37, ramp="wood", base=4, plank_size=3, seed=703)
    _draw_iron_bracket(base, 4, 34, 8, 37)
    _draw_iron_bracket(base, 19, 34, 23, 37)

    # Massive Vertical Mast & Diagonal Timber Struts (x=11..16, y=5..36)
    for d in range(3):
        base.line(6 + d, 34, 11 + d, 21, rc("darkwood", 0 if d != 1 else 3))
        base.line(21 - d, 34, 15 - d, 21, rc("darkwood", 0 if d != 1 else 3))
    _draw_timber_post(base, 11, 5, 16, 36, ramp="wood", seed=709)
    _draw_iron_bracket(base, 11, 8, 16, 11)
    _draw_iron_bracket(base, 11, 22, 16, 24)

    # Hand-Crank Iron Gear & Hemp Rope Winch Drum (x=15..24, y=26..33)
    base.rect(15, 27, 22, 32, rc("darkwood", 0))
    for rx_w in range(16, 22):
        base.vline(rx_w, 28, 31, rc("straw", 4 if rx_w % 2 == 0 else 2))
    # Iron gear wheel & wooden crank handle
    base.disc(22, 29, 3.0, rc("steel", 1))
    base.ring_ellipse(22, 29, 2.8, 2.8, 1.0, rc("steel", 4))
    base.line(22, 29, 25, 26, rc("wood", 5))

    # Diagonal Upper Jib Boom extending up-right from (15, 18) to Pulley Head at (38, 7)
    for dy in range(-2, 2):
        c_b = rc("wood", 0 if dy in (-2, 1) else (5 if dy == -1 else 3))
        base.line(15, 19 + dy, 38, 7 + dy, c_b)
    # Top iron tie-chain from mast peak (15, 6) to jib tip (36, 8)
    base.line(15, 6, 36, 8, rc("steel", 3))
    base.line(19, 27, 36, 8, rc("straw", 3))  # Hoist cable along boom

    # Iron Pulley Block Housing at (36..40, 7..12)
    base.rect(36, 7, 40, 12, rc("steel", 0))
    base.rect(37, 8, 39, 11, rc("steel", 4))

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * f / nf
        sway = int(round(math.sin(phase) * 1.4))
        cx_n = 38 + sway

        # Pulley sheave glint
        cv.px(38, 9 + (f % 2), rc("white", 6))
        # Subtle ground shadow directly beneath swaying cargo net
        draw_ground_shadow(cv, cx_n, 41, 4.8, 1.6, outer=rc("pavement", 2), inner=rc("pavement", 0))

        # Hanging Hoist Rope & Forged Cargo Hook (y=12..24)
        cv.line(38, 12, cx_n, 22, rc("straw", 4))
        cv.px(cx_n, 22, rc("steel", 5))
        cv.px(cx_n - 1, 23, rc("steel", 4))

        # Swaying Knotted Cargo Net holding an Ale Cask & Silver North-Sea Fish (cx_n, y=24..38)
        # Rum/ale barrel inside net
        _draw_barrel_3q(cv, cx_n - 1, 26, 4, 11, ramp="wood")
        # Silver fish tail & wooden crate corner peeking out of right side of net
        cv.poly([(cx_n + 2, 28), (cx_n + 5, 26), (cx_n + 5, 31)], rc("coolwhite", 5))
        cv.px(cx_n + 3, 28, rc("tile", 4))
        # Crisscrossing hemp net cords over cargo
        for ny in range(25, 37, 3):
            cv.line(cx_n - 5, ny, cx_n + 4, ny + 2, rc("straw", 4))
            cv.line(cx_n + 4, ny, cx_n - 5, ny + 2, rc("straw", 3))
        cv.line(cx_n, 23, cx_n - 4, 27, rc("straw", 4))
        cv.line(cx_n, 23, cx_n + 4, 27, rc("straw", 4))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-harbor-crane-winch", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-harbor-crane-winch",
        "kit_id": "bd-v7-kit-harbor-crane-winch",
        "ko_name": "북해 해안 도르래 화물 기중기 3×3",
        "short_label": "해안 화물 기중기",
        "axis": "axis3_witch_mercenary",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 8,
        "passable": False,
        "passable_cells": [],
        "star_cells": [[1, 0], [2, 0]],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["structure", "harbor", "crane", "winch", "cargo", "기중기", "크레인", "항구", "도르래"],
        "themes": ["harbor", "port", "town", "항구", "해안"],
        "description": "톱니 윈치와 도르래 밧줄 끝에 술통·어획물 그물이 매달려 바닷바람에 흔들리는 북해 목조 화물 기중기.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 18. bd-v7-kit-witch-familiar-owl-cage (1x2 = 16x32, 8f)
# ==============================================================================


def build_witch_familiar_owl_cage() -> dict:
    w, h, nf = 1, 2, 8
    base = Canvas(w * 16, h * 16)
    draw_ground_shadow(base, 8, 29, 6.2, 2.2)

    # Wrought-Iron Tripod Stand & Scrying Crystal Orb Pedestal (y=20..30)
    base.line(7, 21, 3, 29, rc("kuro", 0))
    base.line(8, 21, 12, 29, rc("kuro", 0))
    base.vline(8, 19, 30, rc("ibushi", 2))
    base.hline(2, 4, 29, rc("steel", 3))
    base.hline(11, 13, 29, rc("steel", 3))
    # Crystal orb cradled in iron claws at (5..10, 22..27)
    base.disc(7.5, 24.5, 3.0, rc("navy", 0))
    base.disc(7.5, 24.5, 2.2, rc("glass", 3))
    base.px(6, 23, rc("white", 6))

    # Domed Gothic Wrought-Iron Birdcage (x=2..13, y=2..20)
    # Suspension hook ring at top (7..8, 1..3)
    base.rect(7, 1, 8, 2, rc("steel", 4))
    # Cage dome & vertical bars
    base.ellipse(7.5, 8, 5.5, 5.5, rc("ibushi", 0))
    base.ellipse(7.5, 8, 4.5, 4.5, rc("ink", 0))
    base.rect(2, 8, 13, 19, rc("ibushi", 0))
    base.rect(3, 8, 12, 18, rc("ink", 0))
    # Interior vertical cage bars behind/around perch
    for bx in (4, 11):
        base.vline(bx, 6, 18, rc("ibushi", 2))
    # Brass perch bar at y=16 & cage pan rim at y=18..19
    base.hline(3, 12, 16, rc("yellow", 3))
    base.hline(2, 13, 18, rc("steel", 4))
    base.hline(2, 13, 19, rc("ibushi", 1))

    # Dark Plumed Familiar Owl perched inside cage (x=5..10, y=9..16)
    base.ellipse(7.5, 13, 2.8, 3.0, rc("kuro", 1))
    base.ellipse(7.5, 10.2, 2.5, 2.0, rc("kuro", 1))
    # Ear tufts & folded wing highlight
    base.px(5, 8, rc("kuro", 2))
    base.px(10, 8, rc("kuro", 2))
    base.vline(6, 12, 14, rc("kuro", 3))
    base.px(7, 16, rc("yellow", 3))  # Talons on perch
    base.px(8, 16, rc("yellow", 3))
    # Front central cage wire subtle top/bottom join
    base.vline(7, 3, 7, rc("steel", 3))
    base.vline(8, 17, 18, rc("steel", 3))

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        # Familiar owl piercing golden eyes: blink on f==5, shift gaze 1px on f in (2, 3)
        gaze = 1 if f in (2, 3) else 0
        if f == 5:
            cv.px(6 + gaze, 10, rc("kuro", 3))
            cv.px(9, 10, rc("kuro", 3))
        else:
            cv.px(6 + gaze, 10, rc("yellow", 5))
            cv.px(9, 10, rc("yellow", 5))
        cv.px(7 + gaze, 11, rc("orange", 3))  # Hooked beak

        # Swirling violet-azure scrying mist inside lower crystal orb
        orb_cols = [rc("glass", 5), rc("pink", 4), rc("glass", 6), rc("pink", 5)]
        oc = orb_cols[f % 4]
        cv.px(7 + (f % 2), 24, oc)
        cv.px(8 - (f % 2), 25, rc("pink" if f % 2 == 0 else "glass", 4))
        cv.px(6, 23, rc("white", 6))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-witch-familiar-owl-cage", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-witch-familiar-owl-cage",
        "kit_id": "bd-v7-kit-witch-familiar-owl-cage",
        "ko_name": "마녀의 사역마 철제 새장 스탠드 1×2",
        "short_label": "사역마 새장 스탠드",
        "axis": "axis3_witch_mercenary",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 7,
        "passable": False,
        "passable_cells": [],
        "star_cells": [[0, 0]],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["prop", "witch", "owl", "cage", "familiar", "사역마", "새장", "마녀", "부엉이"],
        "themes": ["interior", "camp", "swamp", "실내", "마녀오두막"],
        "description": "점술 수정구슬 받침대 위 철제 새장 속에서 검은 사역마 부엉이의 황금 눈빛이 깜빡이는 스탠드.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 19. bd-v7-kit-mercenary-dice-campfire (3x2 = 48x32, 8f)
# ==============================================================================


def build_mercenary_dice_campfire() -> dict:
    w, h, nf = 3, 2, 8
    base = Canvas(w * 16, h * 16)
    draw_ground_shadow(base, 13, 27, 11, 3.4)
    draw_ground_shadow(base, 35, 25, 10, 4.2)

    # Far-left 3-legged wooden camp stool (x=2..8, y=19..27)
    base.vline(3, 22, 27, rc("darkwood", 1))
    base.vline(7, 22, 27, rc("darkwood", 2))
    base.vline(5, 23, 28, rc("darkwood", 0))
    base.ellipse(5, 21, 3.2, 1.7, rc("wood", 0))
    base.ellipse(5, 21, 2.3, 1.1, rc("cedar", 5))

    # Upright Oak Ale Barrel Gambling Table (cx=15, top_y=12, rx=6, h=16)
    _draw_barrel_3q(base, 15, 12, 5, 16, ramp="wood")
    # Green/crimson felt dice cloth draped on barrelhead
    base.poly([(11, 14), (18, 13), (19, 15), (12, 16)], rc("maple", 2))
    # Two bone dice with dark pips + gold coins + pewter tankard on barrel top
    base.rect(13, 13, 14, 14, rc("white", 6))
    base.px(13, 13, rc("ink", 0))
    base.rect(16, 14, 17, 15, rc("cream", 6))
    base.px(17, 14, rc("ink", 0))
    base.px(11, 15, rc("yellow", 5))  # Gold coin stack
    base.px(12, 15, rc("yellow", 4))
    # Pewter ale mug at right edge of barrelhead (x=18..20, y=10..14) & second mug on ground (x=21..23, y=23..27)
    for mx, my in ((18, 10), (21, 23)):
        base.rect(mx, my, mx + 2, my + 3, rc("steel", 0))
        base.vline(mx + 1, my + 1, my + 2, rc("steel", 5))
        base.hline(mx, mx + 2, my, rc("white", 6))  # Ale foam
        base.px(mx + 3, my + 1, rc("steel", 3))     # Handle

    # Right (cx=35, cy=23): Stone-Ringed Mercenary Campfire & Crossed Split Logs
    base.ellipse(35, 24, 9.0, 4.5, rc("soil", 1))
    ring_stones = [(27, 24), (29, 21), (34, 20), (39, 21), (42, 24), (40, 27), (35, 28), (30, 27)]
    for sx, sy in ring_stones:
        base.ellipse(sx, sy, 2.3, 1.5, rc("stone", 0))
        base.ellipse(sx, sy - 0.3, 1.5, 1.0, rc("stone", 4))
    # Crossed split firewood logs inside stone ring
    base.line(30, 25, 40, 22, rc("darkwood", 0))
    base.line(30, 24, 40, 21, rc("wood", 4))
    base.line(31, 21, 39, 25, rc("darkwood", 0))
    base.line(31, 22, 39, 26, rc("cedar", 4))

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        # Glowing charcoal bed & multi-layered campfire flames
        for gx in range(32, 39):
            if (gx + f) % 2 == 0:
                cv.px(gx, 23 + (gx % 2), rc("red" if f % 2 else "orange", 4))
        draw_flame(cv, 35, 23, 8, 12, f, nf, style="fire", seed=1907)

        # Warm flickering firelight reflected on stone cobbles & pewter tankard
        warm = rc("orange", 4 if f % 2 == 0 else 5)
        cv.px(29, 24, warm)
        cv.px(40, 24, rc("orange", 3 + (f % 2)))
        cv.px(22, 24, rc("yellow", 5) if f in (1, 2, 5, 6) else rc("steel", 5))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-mercenary-dice-campfire", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-mercenary-dice-campfire",
        "kit_id": "bd-v7-kit-mercenary-dice-campfire",
        "ko_name": "용병 야영 주사위 술통 모닥불 3×2",
        "short_label": "주사위 술통 모닥불",
        "axis": "axis3_witch_mercenary",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 8,
        "passable": False,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["prop", "campfire", "barrel", "dice", "mercenary", "모닥불", "술통", "주사위", "야영"],
        "themes": ["camp", "forest", "battlefield", "야영지", "전장"],
        "description": "주사위와 동전, 거품 넘치는 주석 술잔이 놓인 참나무 술통 옆으로 장작 모닥불이 타오르는 용병 야영터.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 20. bd-v7-kit-drowned-ship-figurehead (3x2 = 48x32, 8f)
# ==============================================================================


def build_drowned_ship_figurehead() -> dict:
    w, h, nf = 3, 2, 8
    base = Canvas(w * 16, h * 16)

    # Wet Tidal Mudflat & Shallow Sea Pool around sunken prow (x=2..45, y=20..30)
    for y in range(20, 31):
        for x in range(2, 46):
            d = ((x - 24) / 21.5) ** 2 + ((y - 25.5) / 5.2) ** 2
            if d <= 1.0:
                mh = hash2d(x, y, 811)
                if d > 0.86:
                    base.px(x, y, rc("midori", 0))
                elif x < 28:
                    base.px(x, y, rc("teal" if mh % 2 == 0 else "midori", 1 + (mh % 2)))
                else:
                    base.px(x, y, rc("soil" if mh % 2 == 0 else "pavement", 1 + (mh % 2)))

    # Shattered Ancient Warship Prow Strakes & Ribs jutting up-left out of the mud (x=12..43, y=9..26)
    base.poly([(13, 14), (37, 11), (43, 22), (16, 26)], rc("darkwood", 0))
    for y in range(12, 26):
        plank = (y - 12) // 3
        for x in range(14, 42):
            # Jagged broken aft edge on the right
            max_x = 39 + ((plank * 5) % 4) - (1 if y < 15 else 0)
            min_x = 14 + max(0, (y - 16) // 2)
            if min_x <= x <= max_x and y <= 25 - (x - 14) // 9:
                seam = (y - 12) % 3 == 0
                gh = hash2d(x, y, 821)
                idx = 1 if seam else (4 if y < 17 and x < 30 else 2 + (gh % 2))
                base.px(x, y, rc("wood" if idx >= 3 else "darkwood", idx))
    # Broken oak hull ribs jutting along top deck break (x=26..38, y=8..13)
    for rx_r in (26, 31, 36):
        base.line(rx_r, 13, rx_r + 1, 8 + (rx_r % 3), rc("darkwood", 1))
        base.px(rx_r + 1, 8 + (rx_r % 3), rc("wood", 4))
    # Verdigris bronze bolts & creeping sea-moss on hull
    for bx_v in (20, 25, 30, 35):
        base.px(bx_v, 16, rc("teal", 4))
    scatter_moss(base, 16, 15, 38, 25, density=5, seed=827)

    # Ornate Carved Wooden Sea-Serpent Figurehead at the prow (x=5..20, y=2..23)
    # S-curved scaly serpent neck & open fanged jaws facing left-forward
    neck_pts = [(17, 21), (14, 17), (13, 12), (14, 7), (10, 5), (7, 7)]
    for i in range(len(neck_pts) - 1):
        for dx in range(-2, 3):
            c_n = rc("darkwood", 0) if abs(dx) == 2 else rc("cedar" if dx < 0 else "wood", 5 if dx == -1 else 3)
            base.line(neck_pts[i][0] + dx, neck_pts[i][1], neck_pts[i + 1][0] + dx, neck_pts[i + 1][1], c_n)
    # Carved dorsal fin crest (weathered gilt & verdigris)
    for cy_f in (7, 10, 13, 16):
        base.line(15, cy_f, 18, cy_f - 1, rc("yellow", 3))
        base.px(18, cy_f - 1, rc("moss", 4))
    # Snarling serpent head & jaws (x=5..12, y=3..10)
    base.poly([(5, 6), (11, 3), (13, 7), (6, 8)], rc("wood", 0))
    base.poly([(6, 6), (11, 4), (12, 6), (7, 7)], rc("cedar", 5))
    base.line(6, 9, 11, 8, rc("wood", 4))  # Lower jaw
    base.px(7, 7, rc("white", 6))          # Carved ivory fang
    base.px(9, 5, rc("yellow", 4))         # Tarnished brass eye
    # Hanging dark kelp strands under jaw & prow
    base.vline(9, 9, 15, rc("moss", 1))
    base.vline(10, 10, 14, rc("midori", 2))

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * f / nf
        surge = math.sin(phase)  # -1..+1 tide lapping in and out

        # Animated foaming tidal wavelets lapping around the sunken prow base (y=21..29)
        foam_shift = int(round(surge * 2.0))
        for x in range(6, 36):
            wy = 24 + int(round(math.sin(x * 0.35 + phase) * 1.2)) - (1 if x < 20 else 0)
            wy_s = min(29, max(21, wy + (foam_shift // 2)))
            if (x + f) % 3 != 0:
                cv.px(x, wy_s, rc("teal", 4))
            if (x + f * 2) % 5 in (0, 1) and x < 30:
                cv.px(x, wy_s, rc("coolwhite", 5))
                cv.px(x, min(30, wy_s + 1), rc("teal", 3))

        # Water droplet falling from kelp under serpent's jaw
        drop_y = 15 + (f % 6)
        if drop_y < 23:
            cv.px(9, drop_y, rc("glass", 6))
        elif drop_y == 23:
            cv.hline(8, 10, 23, rc("coolwhite", 5))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-drowned-ship-figurehead", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-drowned-ship-figurehead",
        "kit_id": "bd-v7-kit-drowned-ship-figurehead",
        "ko_name": "갯벌에 박힌 고대 전함 선수상 3×2",
        "short_label": "난파선 바다뱀 선수상",
        "axis": "axis3_witch_mercenary",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 7,
        "passable": False,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["prop", "shipwreck", "figurehead", "coast", "난파선", "선수상", "갯벌", "바다뱀"],
        "themes": ["coast", "harbor", "swamp", "ruins", "해안", "갯벌"],
        "description": "해초와 이끼가 엉긴 고대 전함의 바다뱀 목조 선수상이 갯벌에 비스듬히 박혀 잔물결에 젖어드는 해안 잔해.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 21. bd-v7-kit-warding-salt-ring (3x3 = 48x48, 12f, passable: true)
# ==============================================================================


def build_warding_salt_ring() -> dict:
    w, h, nf = 3, 3, 12
    base = Canvas(w * 16, h * 16)
    cx, cy = 24.0, 25.0
    rx_out, ry_out = 19.5, 16.5

    # 8 Octagon vertices in crisp 3/4 ground foreshortening
    verts: list[tuple[int, int]] = []
    for i in range(8):
        ang = (2.0 * math.pi * i / 8.0) - math.pi / 8.0
        vx = int(round(cx + math.cos(ang) * rx_out))
        vy = int(round(cy + math.sin(ang) * ry_out))
        verts.append((vx, vy))

    # Dark ritual charcoal/ash backing lines first so crystalline white-silver salt pops on any terrain!
    for i in range(8):
        x0, y0 = verts[i]
        x1, y1 = verts[(i + 1) % 8]
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            base.line(x0 + dx, y0 + dy, x1 + dx, y1 + dy, rc("pavement", 0))
    # Intersecting octagram / inner ward salt chord backing
    for i in range(8):
        x0, y0 = verts[i]
        x1, y1 = verts[(i + 3) % 8]
        base.line(x0, y0 + 1, x1, y1 + 1, rc("pavement", 1))
    base.ring_ellipse(cx, cy, 12.2, 10.2, 2.4, rc("pavement", 0))

    # Pour gleaming silver-white exorcism salt lines on top
    for i in range(8):
        x0, y0 = verts[i]
        x1, y1 = verts[(i + 1) % 8]
        base.line(x0, y0, x1, y1, rc("coolwhite", 4))
    for i in range(8):
        x0, y0 = verts[i]
        x1, y1 = verts[(i + 3) % 8]
        base.line(x0, y0, x1, y1, rc("coolwhite", 5))
    base.ring_ellipse(cx, cy, 11.5, 9.5, 1.2, rc("white", 6))
    # Central small hunter exorcism sigil diamond (leaves center walkable visually)
    base.poly([(24, 22), (27, 25), (24, 28), (21, 25)], rc("pavement", 0))
    base.line(24, 22, 27, 25, rc("white", 6))
    base.line(27, 25, 24, 28, rc("coolwhite", 5))
    base.line(24, 28, 21, 25, rc("coolwhite", 5))
    base.line(21, 25, 24, 22, rc("white", 6))

    #Scattered salt crystal grains around octagon
    for i in range(24):
        ang = 2.0 * math.pi * i / 24.0
        gx = int(round(cx + math.cos(ang) * (rx_out + 1.8 * ((i % 2) * 2 - 1))))
        gy = int(round(cy + math.sin(ang) * (ry_out + 1.5 * ((i % 2) * 2 - 1))))
        if i % 3 == 0:
            base.px(gx, gy, rc("coolwhite", 4))

    # Eight Stubby Ritual Wax Candles seated cleanly on the 8 octagon vertices
    candle_tops: list[tuple[int, int]] = []
    for vx, vy in verts:
        base.ellipse(vx, vy + 1, 2.4, 1.3, rc("stone", 0))
        base.rect(vx - 1, vy - 3, vx + 1, vy + 1, rc("cream", 5))
        base.vline(vx + 1, vy - 3, vy + 1, rc("cream", 3))
        base.px(vx - 1, vy - 3, rc("white", 6))
        candle_tops.append((vx, vy - 4))

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * f / nf

        # Clockwise traveling silver-azure exorcism pulse around the inner salt ring
        for p_i in range(4):
            ang_p = phase + p_i * (math.pi * 0.5)
            px_r = int(round(cx + math.cos(ang_p) * 11.5))
            py_r = int(round(cy + math.sin(ang_p) * 9.5))
            cv.px(px_r, py_r, rc("glass", 6))
            cv.px(px_r + 1, py_r, rc("white", 6))

        # 8 flickering ritual candle flames
        for i, (wx, wy) in enumerate(candle_tops):
            fl = math.sin(phase * 2.0 + i * 0.9)
            sway_x = 1 if fl > 0.65 else (-1 if fl < -0.65 else 0)
            cv.px(wx, wy, rc("orange", 4))
            cv.px(wx + sway_x, wy - 1, rc("yellow", 5))
            if fl > 0.1:
                cv.px(wx, wy, rc("white", 6))
                cv.px(wx + sway_x, wy - 2, rc("orange", 4))

        # Center sigil subtle heartbeat glint
        if f % 6 in (2, 3):
            cv.px(24, 25, rc("glass", 6))
        frames.append(cv)

    all_cells = [[cx_t, cy_t] for cy_t in range(h) for cx_t in range(w)]
    save_v7_piece("bd-v7-kit-warding-salt-ring", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-warding-salt-ring",
        "kit_id": "bd-v7-kit-warding-salt-ring",
        "ko_name": "퇴마 은소금·양초 결계진 3×3",
        "short_label": "퇴마 은소금 결계진",
        "axis": "axis2_hunter_order",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 9,
        "passable": True,
        "passable_cells": all_cells,
        "star_cells": [],
        "lower_cells": all_cells,
        "surface": "land",
        "entrances": [],
        "tags": ["floor", "ward", "ritual", "salt", "candles", "hunter", "결계진", "퇴마", "은소금"],
        "themes": ["ruins", "crypt", "forest", "interior", "유적", "지하묘지", "실내"],
        "description": "바닥에 은소금으로 그린 팔각 성진과 여덟 자루 봉인 양초가 흔들리며 캐릭터가 그 위로 걸어 들어갈 수 있는 퇴마 결계진.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# 22. bd-v7-kit-stone-wolf-medallion-pillar (2x3 = 32x48, 12f)
# ==============================================================================


def build_stone_wolf_medallion_pillar() -> dict:
    w, h, nf = 2, 3, 12
    base = Canvas(w * 16, h * 16)
    draw_ground_shadow(base, 16, 42, 13, 4.2)

    # Stepped Trailside Stone Plinth & Mossy Cairn Rocks (x=3..28, y=35..45)
    fill_ashlar(base, 3, 38, 28, 44, ramp="stone", base=2, course_h=3, block_w=6, seed=901)
    fill_stone_top(base, 5, 35, 26, 38, ramp="stone", base=4, slab_w=6, slab_h=2, seed=903)
    # Trailside cairn cobbles at bottom-left & right
    for rx_c, ry_c in ((5, 43), (26, 43), (8, 44)):
        base.ellipse(rx_c, ry_c, 2.5, 1.6, rc("flagstone", 0))
        base.ellipse(rx_c, ry_c - 0.3, 1.7, 1.0, rc("flagstone", 3))

    # Tall Chamfered Dark-Granite Pillar Shaft (x=8..23, y=5..36)
    # Pointed weathered obelisk cap (y=4..10)
    base.poly([(8, 10), (15, 4), (16, 4), (23, 10)], rc("concrete", 0))
    base.poly([(9, 10), (15, 5), (16, 10)], rc("concrete", 5))
    base.poly([(16, 10), (16, 5), (22, 10)], rc("concrete", 3))

    # Main 3/4 stone shaft (sunlit left chamfer x=9..10, front face x=11..20, shaded right side x=21..22)
    fill_ashlar(base, 8, 10, 23, 36, ramp="concrete", base=3, course_h=5, block_w=7, seed=907)
    base.vline(9, 11, 35, rc("concrete", 5))
    base.vline(10, 11, 35, rc("concrete", 4))
    base.vline(21, 11, 35, rc("concrete", 1))
    base.vline(22, 11, 35, rc("concrete", 0))

    # Carved Recessed Circular Medallion at (cx=15.5, cy=18, r=6.5) — Wolf & Hawk Hunter Crest!
    base.disc(15.5, 18, 6.6, rc("kuro", 0))
    base.ring_ellipse(15.5, 18, 6.2, 6.2, 1.2, rc("concrete", 5))
    base.disc(15.5, 18, 4.8, rc("ibushi", 1))
    # Upper-right spread hawk wing relief + lower-left snarling wolf head relief
    # Hawk wings sweeping across upper medallion (y=14..17)
    base.line(11, 16, 15, 14, rc("white", 5))
    base.line(16, 14, 20, 16, rc("coolwhite", 4))
    base.px(17, 15, rc("white", 6))  # Hawk head crest
    # Snarling wolf muzzle & ears in high relief (x=11..18, y=16..22)
    base.poly([(12, 16), (14, 14), (15, 17)], rc("concrete", 6))  # Left ear
    base.poly([(16, 17), (18, 15), (18, 18)], rc("concrete", 5))  # Right ear
    base.rect(12, 17, 18, 20, rc("concrete", 5))
    base.hline(13, 17, 21, rc("white", 6))  # Fangs / snout bridge
    base.px(15, 22, rc("kuro", 0))

    # Ancient hunter guide runes chiselled vertically down lower shaft (y=26..33)
    for ry_r in (26, 29, 32):
        base.hline(14, 17, ry_r, rc("ibushi", 1))
        base.px(15, ry_r + 1, rc("ibushi", 1))

    scatter_moss(base, 6, 31, 25, 43, density=5, seed=919)

    frames: list[Canvas] = []
    for f in range(nf):
        cv = base.clone()
        # Smooth 12-frame amber gemstone pulsation in wolf eyes (13,18 & 17,18) + hawk eye (17,15)
        pulse = 0.5 - 0.5 * math.cos(2.0 * math.pi * f / nf)  # 0.0 -> 1.0 -> 0.0
        if pulse < 0.25:
            eye_c = rc("orange", 2)
            rune_c = rc("orange", 1)
        elif pulse < 0.55:
            eye_c = rc("orange", 4)
            rune_c = rc("orange", 2)
        elif pulse < 0.82:
            eye_c = rc("yellow", 4)
            rune_c = rc("orange", 4)
        else:
            eye_c = rc("yellow", 5)
            rune_c = rc("yellow", 4)

        # Wolf eyes & hawk crest amber gem
        cv.px(13, 18, eye_c)
        cv.px(17, 18, eye_c)
        cv.px(17, 15, eye_c)

        # Answering faint amber glow in the lower waystone runes
        if pulse >= 0.4:
            for ry_r in (26, 29, 32):
                cv.px(15, ry_r, rune_c)
                cv.px(16, ry_r, rune_c)
        if f == 6:
            draw_sparkle(cv, 13, 18, 1, core=rc("white", 6), arm=rc("yellow", 4))
        frames.append(cv)

    save_v7_piece("bd-v7-kit-stone-wolf-medallion-pillar", frames, w, h, bucket="kits")
    return {
        "id": "bd-v7-kit-stone-wolf-medallion-pillar",
        "kit_id": "bd-v7-kit-stone-wolf-medallion-pillar",
        "ko_name": "사냥꾼 교단 늑대·매 부조 비석 2×3",
        "short_label": "늑대·매 부조 비석",
        "axis": "axis2_hunter_order",
        "width": w,
        "height": h,
        "frames": nf,
        "fps": 8,
        "passable": False,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0]],
        "lower_cells": [],
        "surface": "land",
        "entrances": [],
        "tags": ["monument", "pillar", "hunter", "wolf", "medallion", "비석", "부조", "표지석", "교단"],
        "themes": ["mountain", "road", "forest", "ruins", "산길", "가도"],
        "description": "산길 이끼 낀 화강암 비석 중앙에 새겨진 늑대·매 메달리온 부조의 호박석 눈동자가 맥동하는 교단 표지석.",
        "worker": "w06_hunter_mercenary_kits.py",
    }


# ==============================================================================
# Build Runner & Manifest Writer
# ==============================================================================


BUILDERS = [
    build_mutagen_alchemy_table,
    build_pendulum_training_gauntlet,
    build_silver_sword_field_forge,
    build_siege_heavy_ballista,
    build_siege_counterweight_trebuchet,
    build_bounty_gallows_notice,
    build_griffin_bone_eyrie,
    build_swamp_willow_lantern_altar,
    build_witch_crystal_crucible,
    build_mercenary_spear_cheval,
    build_armored_war_wagon,
    build_monster_bait_brazier,
    build_silver_chain_coffin,
    build_frontier_toll_boom,
    build_battlefield_crow_banners,
    build_alchemical_herb_planter,
    build_harbor_crane_winch,
    build_witch_familiar_owl_cage,
    build_mercenary_dice_campfire,
    build_drowned_ship_figurehead,
    build_warding_salt_ring,
    build_stone_wolf_medallion_pillar,
]


def main() -> None:
    kits_meta: list[dict] = []
    for fn in BUILDERS:
        entry = fn()
        kits_meta.append(entry)

    manifest_path = BATCH_DIR / "kits" / "w06_manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "worker": "w06_hunter_mercenary_kits.py",
        "bucket": "kits",
        "count": len(kits_meta),
        "kits": kits_meta,
    }
    manifest_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[w06-done] wrote {len(kits_meta)} kits -> {manifest_path}")


if __name__ == "__main__":
    main()
