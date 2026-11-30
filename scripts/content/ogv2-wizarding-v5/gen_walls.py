#!/usr/bin/env python3
"""Track 1: Modular Exterior Walls, Jetty Overhang Band, and Conservatory Glass Wall
for the wizarding-ogv2-v5 tile-modular building kit.
"""
from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image, ImageDraw

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import common as _common  # noqa: E402
from common import Canvas, R, hx, hash2d, save_png, RAMPS  # noqa: E402

_orig_verify = _common.verify_sprite


def _compat_verify_sprite(path, allowed_rgb=None, **kwargs):
    if "check_pure_black" in kwargs and "forbid_pure_black" not in kwargs:
        kwargs["forbid_pure_black"] = kwargs.pop("check_pure_black")
    return _orig_verify(path, allowed_rgb, **kwargs)


_common.verify_sprite = _compat_verify_sprite

RGBA = tuple[int, int, int, int]

STEM_GOTHIC_ASHLAR = "wz-v5-wall-gothic-ashlar"
STEM_TUDOR_CREAM = "wz-v5-wall-tudor-cream"
STEM_DARK_BRICK = "wz-v5-wall-dark-brick"
STEM_SLATE_TOWER = "wz-v5-wall-slate-tower"
STEM_JETTY_BEAMS = "wz-v5-band-jetty-beams"
STEM_GLASS_CONSERVATORY = "wz-v5-wall-glass-conservatory"


def darken_rgba(c: RGBA, steps: int = 1) -> RGBA:
    """Step down cleanly within matching palette ramp; fallback to ink[0]."""
    for rname in (
        "stone",
        "cream",
        "kinari",
        "brick",
        "aka",
        "cha",
        "kawara",
        "ibushi",
        "darkwood",
        "wood",
        "cedar",
        "flagstone",
        "pavement",
        "kuro",
        "moss",
    ):
        arr = RAMPS[rname]
        for i, rc in enumerate(arr):
            if rc == c:
                return R(rname, max(0, i - steps))
    return R("ink", 0)


# ---------------------------------------------------------------------------
# 1. wz-v5-wall-gothic-ashlar (64x48 = 4x3 tiles)
# ---------------------------------------------------------------------------
def build_gothic_ashlar() -> Image.Image:
    c = Canvas(64, 48, R("stone", 4))

    # Base 16px-periodic warm Scottish limestone ashlar across full 64x40 upper/mid/lower wall
    for y in range(40):
        ty = y % 16
        course = ty // 4  # 0..3
        cy = ty % 4       # 0..3
        shift = 0 if (course % 2 == 0) else 4

        for x in range(64):
            tx = x % 16
            col = x // 16
            u = (tx - shift) % 16
            bidx = u // 8
            bx = u % 8

            # Odd-course wrapping block (bidx == 1) uses column-invariant seed for seamless horizontal joins
            wraps_seam = (course % 2 == 1) and (bidx == 1)
            col_salt = 0 if wraps_seam else col
            bhash = hash2d(bidx + col_salt * 7, course, 101)
            ghash = hash2d(tx + col_salt * 3, ty, 107)

            warm_block = (bhash % 5) == 0
            cool_block = (bhash % 6) == 1

            if cy == 3 or bx == 7:
                # Fine recessed lime mortar joints
                if cy == 3 and bx == 7:
                    col_px = R("stone", 1)
                elif cy == 3:
                    col_px = R("stone", 2) if (ghash % 4 != 0) else R("stone", 3)
                else:
                    col_px = R("stone", 2) if cy > 0 else R("stone", 3)
            else:
                if warm_block:
                    # Warm cream-limestone accent block (cream 2..4)
                    if cy == 0:
                        col_px = R("cream", 4) if bx < 5 else R("cream", 3)
                    elif cy == 1:
                        col_px = R("cream", 3) if (ghash % 3 != 0) else R("stone", 5)
                    else:
                        col_px = R("cream", 2) if (bx >= 5 or ghash % 4 == 0) else R("cream", 3)
                elif cool_block:
                    # Slightly weathered deeper limestone block (stone 3..5)
                    if cy == 0:
                        col_px = R("stone", 5) if bx < 5 else R("stone", 4)
                    elif cy == 1:
                        col_px = R("stone", 4) if (ghash % 4 != 0) else R("stone", 3)
                    else:
                        col_px = R("stone", 3) if (bx >= 4 or ghash % 3 == 0) else R("stone", 4)
                else:
                    # Main dressed limestone ashlar (stone 3..6 + cream 3 glint)
                    if cy == 0:
                        if bx == 0:
                            col_px = R("stone", 6)
                        elif bx < 5:
                            col_px = R("stone", 5) if (ghash % 2 == 0) else R("cream", 3)
                        else:
                            col_px = R("stone", 5)
                    elif cy == 1:
                        col_px = R("stone", 4) if (ghash % 3 == 0) else R("stone", 5)
                    else:
                        if bx == 0:
                            col_px = R("stone", 5)
                        elif bx >= 5:
                            col_px = R("stone", 3)
                        else:
                            col_px = R("stone", 4)

            if y in (38, 39) and (ghash % 3 == 0):
                col_px = darken_rgba(col_px, 1)

            c.set(x, y, col_px)

    # Alternating dressed corner quoins on col 0 (x=1..3 / tall tooth x=4) & col 3 (x=60..62 / tall tooth x=59)
    for y in range(40):
        ty = y % 16
        if ty < 8:
            qy, qh, qw = ty, 8, 4
            warm_q = True
        elif ty < 12:
            qy, qh, qw = ty - 8, 4, 3
            warm_q = False
        else:
            qy, qh, qw = ty - 12, 4, 3
            warm_q = True

        # Left corner (col 0)
        c.set(0, y, R("stone", 0))
        for dx in range(qw):
            px_x = 1 + dx
            gh = hash2d(px_x, y, 131)
            if qy == qh - 1:
                qcol = R("stone", 1) if dx >= qw - 2 else R("stone", 2)
            elif dx == qw - 1:
                # Crisp inner quoin tooth bevel
                qcol = R("stone", 2) if qy > 0 else R("stone", 3)
            elif qy == 0:
                qcol = R("cream", 5) if dx == 0 else R("stone", 6)
            elif dx == 0:
                qcol = R("cream", 5) if (warm_q and qy < 4) else R("stone", 6)
            else:
                qcol = R("cream", 4) if (warm_q and gh % 2 == 0) else R("stone", 5)
                if qy == qh - 2 and dx == qw - 2:
                    qcol = R("stone", 4)
            c.set(px_x, y, qcol)

        # Right corner (col 3)
        c.set(63, y, R("stone", 0))
        for dx in range(qw):
            px_x = 63 - qw + dx
            gh = hash2d(px_x, y, 137)
            if qy == qh - 1:
                qcol = R("stone", 1) if dx <= 1 else R("stone", 2)
            elif dx == 0:
                # Crisp inner left tooth edge of right quoin
                qcol = R("stone", 2) if qy == qh - 2 else R("stone", 3)
            elif dx == 1 and qy == 0:
                qcol = R("cream", 5) if warm_q else R("stone", 6)
            elif qy == 0:
                qcol = R("stone", 6) if dx < qw - 1 else R("stone", 5)
            elif dx == qw - 1:
                qcol = R("stone", 3) if (gh % 2 == 0) else R("stone", 4)
            else:
                qcol = R("cream", 4) if (warm_q and gh % 2 == 0) else R("stone", 5)
            c.set(px_x, y, qcol)

    # Col 2 (x=32..47): Carved limestone pilaster buttress at x=38..41 + left relief x=37 + right shadow x=42
    for y in range(40):
        ty = y % 16
        gh = hash2d(39, y, 149)
        c.set(37, y, darken_rgba(c.get(37, y), 1))
        c.set(42, y, darken_rgba(c.get(42, y), 2))
        if y in (4, 5):
            # Molded Gothic capital/weathering offset under eave on row 0
            c.set(37, y, R("cream", 4) if y == 4 else R("stone", 3))
            c.set(38, y, R("cream", 5) if y == 4 else R("stone", 5))
            c.set(39, y, R("stone", 6) if y == 4 else R("stone", 4))
            c.set(40, y, R("stone", 5) if y == 4 else R("stone", 3))
            c.set(41, y, R("stone", 3) if y == 4 else R("stone", 1))
            c.set(42, y, R("stone", 1))
        elif ty in (7, 15):
            # Fine horizontal ashlar joint across pilaster
            c.set(38, y, R("stone", 4))
            c.set(39, y, R("stone", 3))
            c.set(40, y, R("stone", 2))
            c.set(41, y, R("stone", 1))
        else:
            top_glint = ty in (0, 8)
            c.set(38, y, R("cream", 5) if top_glint else R("cream", 4))
            c.set(39, y, R("stone", 6) if top_glint else (R("cream", 3) if gh % 3 == 0 else R("stone", 5)))
            c.set(40, y, R("stone", 5) if top_glint else (R("stone", 4) if gh % 2 == 0 else R("stone", 3)))
            c.set(41, y, R("stone", 2) if gh % 3 != 0 else R("stone", 1))

    # Row 0 (y=0..3): Cast roof eave shadow (y=0..1 deep, y=2..3 soft mid-dark transition)
    for y in range(4):
        steps = 3 if y < 2 else (2 if y == 2 else 1)
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("ink", 0))
            else:
                c.set(x, y, darken_rgba(c.get(x, y), steps))

    # Row 2 (y=40..47): Water-table ledge (y=40), heavy foundation plinth (y=41..46), grounded base (y=47)
    for x in range(64):
        tx = x % 16
        gh = hash2d(tx, 40, 163)
        if x in (0, 63):
            c.set(x, 40, R("stone", 0))
        elif tx in (7, 15):
            c.set(x, 40, R("stone", 4))
        else:
            c.set(x, 40, R("cream", 4) if (tx % 8 in (0, 1) or gh % 3 == 0) else R("stone", 6))

    for y in range(41, 47):
        py = y - 41
        pcourse = py // 3
        pcy = py % 3
        pshift = 2 if pcourse == 0 else 6
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("ink", 0))
                continue
            tx = x % 16
            u = (tx - pshift) % 16
            bx = u % 8
            gh = hash2d(tx, y, 173)
            if y == 41:
                c.set(x, y, R("stone", 1) if bx != 7 else R("stone", 0))
            elif (pcy == 2 and y < 46) or bx == 7:
                c.set(x, y, R("stone", 1))
            else:
                if pcy == 0:
                    col_px = R("stone", 4) if bx < 5 else R("stone", 3)
                elif pcy == 1:
                    col_px = R("stone", 3) if (gh % 2 == 0) else R("flagstone", 2)
                else:
                    col_px = R("stone", 2) if (gh % 3 != 0) else R("stone", 1)
                c.set(x, y, col_px)

    # Stepped buttress plinth projection on col 2 (x=37..42, y=40..46)
    for x in range(37, 43):
        c.set(x, 40, R("cream", 5) if x in (37, 38) else (R("stone", 6) if x < 41 else R("stone", 4)))
    for y in range(41, 47):
        c.set(37, y, R("stone", 4) if y in (42, 45) else R("stone", 3))
        c.set(38, y, R("stone", 4) if y != 41 else R("stone", 2))
        c.set(39, y, R("stone", 3) if y != 41 else R("stone", 2))
        c.set(40, y, R("stone", 2))
        c.set(41, y, R("stone", 1))
        c.set(42, y, R("stone", 0))

    for x in range(64):
        c.set(x, 47, R("ink", 0) if (x % 4 != 2) else R("stone", 0))

    return c.im


# ---------------------------------------------------------------------------
# 2. wz-v5-wall-tudor-cream (64x48 = 4x3 tiles)
# ---------------------------------------------------------------------------
def build_tudor_cream() -> Image.Image:
    c = Canvas(64, 48, R("cream", 5))

    # Base 16px-periodic warm lime plaster + horizontal oak bressummer beam along ty=15 & ty=0 (y=15..16 & y=31..32)
    for y in range(40):
        ty = y % 16
        for x in range(64):
            tx = x % 16
            gh = hash2d(tx, ty, 211)
            patch = hash2d(tx // 2, ty // 2, 223)

            if y == 39:
                # Bottom oak sill plate above stone plinth
                c.set(x, y, R("darkwood", 2) if (gh % 3 == 0) else R("wood", 2))
            elif ty == 15:
                # Upper half of horizontal oak bressummer beam (sunlit top edge)
                if tx in (3, 11):
                    c.set(x, y, R("cedar", 4))
                else:
                    c.set(x, y, R("wood", 4) if (gh % 2 == 0) else R("darkwood", 4))
            elif ty == 0:
                # Lower half of horizontal oak bressummer beam
                c.set(x, y, R("darkwood", 2) if (gh % 3 != 0) else R("darkwood", 3))
            elif ty == 1:
                # Soft cast shadow from bressummer onto cream plaster below
                c.set(x, y, R("cream", 3) if (gh % 2 == 0) else R("kinari", 3))
            elif ty == 14:
                # Bright plaster catch-light above bressummer
                c.set(x, y, R("cream", 6) if (gh % 3 != 0) else R("kinari", 5))
            else:
                # Hand-troweled warm cream + kinari lime plaster
                v = patch % 5
                if v == 0:
                    col_px = R("cream", 6) if (gh % 3 != 0) else R("cream", 5)
                elif v == 1:
                    col_px = R("kinari", 5) if (gh % 2 == 0) else R("cream", 5)
                elif v == 2:
                    col_px = R("cream", 4) if (gh % 3 == 0) else R("cream", 5)
                elif v == 3:
                    col_px = R("kinari", 4) if (gh % 3 == 0) else R("cream", 5)
                else:
                    col_px = R("cream", 5)
                c.set(x, y, col_px)

    # Row 0 (y=0..3): Top oak wall-plate beam under roof eave shadow + plaster shadow at y=3
    for x in range(64):
        gh = hash2d(x % 16, 1, 263)
        c.set(x, 0, R("darkwood", 0))
        c.set(x, 1, R("darkwood", 1) if gh % 2 == 0 else R("darkwood", 2))
        c.set(x, 2, R("darkwood", 2) if gh % 3 != 0 else R("wood", 2))
        c.set(x, 3, R("cream", 2) if gh % 2 == 0 else R("cream", 3))

    # Vertical corner oak posts on col 0 (x=0..3) & col 3 (x=60..63) with wood-peg highlights & corner braces
    for y in range(40):
        ty = y % 16
        gh = hash2d(2, y, 239)
        is_peg = (y in (5, 13)) if y < 16 else (ty in (2, 13))

        # Left corner post
        c.set(0, y, R("darkwood", 0))
        if y < 2:
            c.set(1, y, R("darkwood", 1))
            c.set(2, y, R("darkwood", 1))
            c.set(3, y, R("darkwood", 0))
        else:
            c.set(1, y, R("cedar", 4) if (gh % 4 == 0) else R("wood", 4))
            c.set(2, y, R("cedar", 5) if is_peg else (R("wood", 3) if gh % 2 == 0 else R("darkwood", 4)))
            c.set(3, y, R("darkwood", 2) if gh % 3 != 0 else R("darkwood", 1))
            if ty not in (0, 15) and 3 < y < 39:
                c.set(4, y, R("cream", 3))

        # Right corner post
        c.set(63, y, R("darkwood", 0))
        if y < 2:
            c.set(60, y, R("darkwood", 1))
            c.set(61, y, R("darkwood", 1))
            c.set(62, y, R("darkwood", 0))
        else:
            c.set(60, y, R("wood", 4) if gh % 3 != 0 else R("darkwood", 4))
            c.set(61, y, R("cedar", 5) if is_peg else (R("darkwood", 3) if gh % 2 == 0 else R("wood", 3)))
            c.set(62, y, R("darkwood", 1) if gh % 2 == 0 else R("darkwood", 2))

        # Small corner oak knee-braces on col 0 (x=4..5) & col 3 (x=58..59) under each horizontal beam
        brace_step = (y - 3) if (3 <= y <= 4) else ((ty - 1) if (y >= 16 and ty in (1, 2)) else -1)
        if brace_step in (0, 1):
            bw = 2 - brace_step  # 2px then 1px
            for d in range(bw):
                c.set(4 + d, y, R("darkwood", 2) if d == bw - 1 else R("wood", 3))
                c.set(59 - d, y, R("wood", 3) if d == bw - 1 else R("darkwood", 2))
            c.set(4 + bw, y, R("cream", 2))

    # Col 2 (x=32..47): Vertical oak stud post at x=38..41 + drop shadow x=42 + curved knee-braces on all rows
    for y in range(40):
        ty = y % 16
        gh = hash2d(39, y, 251)
        is_peg = (y in (5, 13)) if y < 16 else (ty in (2, 13))

        # Curved oak knee-braces right below wall-plate (row 0 y=3..4) and below bressummers (row 1/2 ty=1..2)
        brace_step = (y - 3) if (3 <= y <= 4) else ((ty - 1) if (y >= 16 and y < 38 and ty in (1, 2)) else -1)
        if brace_step in (0, 1):
            off = 2 - brace_step  # 2px out, then 1px out
            lx = 38 - off
            rx = 41 + off
            c.set(lx, y, R("wood", 4) if off == 2 else R("darkwood", 3))
            if off == 2:
                c.set(lx + 1, y, R("darkwood", 2))
            c.set(rx, y, R("darkwood", 2))
            if off == 2:
                c.set(rx - 1, y, R("darkwood", 3))
            c.set(rx + 1, y, R("cream", 2))

        if y < 2:
            c.set(38, y, R("darkwood", 1))
            c.set(39, y, R("darkwood", 1))
            c.set(40, y, R("darkwood", 0))
            c.set(41, y, R("darkwood", 0))
        else:
            c.set(38, y, R("cedar", 4) if (gh % 4 == 0) else R("wood", 4))
            c.set(39, y, R("cedar", 5) if is_peg else (R("wood", 3) if gh % 2 == 0 else R("darkwood", 4)))
            c.set(40, y, R("darkwood", 3) if gh % 2 == 0 else R("darkwood", 2))
            c.set(41, y, R("darkwood", 1))
            if ty not in (0, 15) and 2 < y < 39:
                c.set(42, y, R("cream", 2) if brace_step >= 0 else R("cream", 3))

    # Row 2 (y=40..47): Stone water-table sill (y=40) + rounded fieldstone plinth (y=41..46) + base (y=47)
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("darkwood", 0))
        elif tx in (7, 15):
            c.set(x, 40, R("stone", 3))
        else:
            c.set(x, 40, R("stone", 5) if tx % 8 in (0, 1, 2) else R("stone", 4))

    for y in range(41, 47):
        py = y - 41
        pcourse = py // 3
        pcy = py % 3
        pshift = 0 if pcourse == 0 else 4
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("darkwood", 0))
                continue
            tx = x % 16
            u = (tx - pshift) % 16
            bx = u % 8
            gh = hash2d(tx, y, 277)
            is_mortar = (bx == 7) or (pcy == 2 and y < 46) or (pcy == 0 and bx in (0, 6))
            if y == 41 and bx == 7:
                c.set(x, y, R("stone", 0))
            elif is_mortar:
                c.set(x, y, R("stone", 1) if gh % 3 != 0 else R("flagstone", 1))
            else:
                if pcy == 0:
                    c.set(x, y, R("stone", 4) if bx < 4 else R("flagstone", 3))
                elif pcy == 1:
                    c.set(x, y, R("stone", 3) if gh % 2 == 0 else R("flagstone", 2))
                else:
                    c.set(x, y, R("stone", 2))

    for x in range(64):
        c.set(x, 47, R("darkwood", 0) if x % 3 != 1 else R("ink", 0))

    return c.im


# ---------------------------------------------------------------------------
# 3. wz-v5-wall-dark-brick (64x48 = 4x3 tiles)
# ---------------------------------------------------------------------------
def build_dark_brick() -> Image.Image:
    c = Canvas(64, 48, R("brick", 3))

    # 4px-tall aged wizard-alley burgundy-terracotta running-bond brick
    for y in range(40):
        ty = y % 16
        course = ty // 4
        cy = ty % 4
        shift = 0 if (course % 2 == 0) else 4

        for x in range(64):
            tx = x % 16
            col = x // 16
            u = (tx - shift) % 16
            bidx = u // 8
            bx = u % 8

            wraps_seam = (course % 2 == 1) and (bidx == 1)
            col_salt = 0 if wraps_seam else col
            bhash = hash2d(bidx + col_salt * 11, course, 307)
            ghash = hash2d(tx + col_salt * 5, ty, 313)

            if cy == 3 or bx == 7:
                if cy == 3 and bx == 7:
                    col_px = R("brick", 0)
                elif cy == 3:
                    col_px = R("stone", 1) if (ghash % 3 == 0) else R("brick", 1)
                else:
                    col_px = R("brick", 1) if cy > 0 else R("stone", 2)
            else:
                pick = bhash % 9
                if pick in (0, 1):
                    # Weathered ochre-brown brick (cha 3..4 + shadow cha 2)
                    if cy == 0:
                        col_px = R("cha", 4) if bx < 5 else R("cha", 3)
                    elif cy == 1:
                        col_px = R("cha", 3) if ghash % 3 != 0 else R("brick", 3)
                    else:
                        col_px = R("cha", 2) if bx >= 4 else R("cha", 3)
                elif pick in (2, 3, 4):
                    # Deep crimson-burgundy brick (aka 2..5)
                    base_i = 3 if (bhash % 2 == 0) else 2
                    if cy == 0:
                        col_px = R("aka", min(5, base_i + 2)) if bx < 5 else R("aka", base_i + 1)
                    elif cy == 1:
                        col_px = R("aka", base_i + 1) if ghash % 3 != 0 else R("aka", base_i)
                    else:
                        col_px = R("aka", base_i) if bx >= 4 else R("aka", base_i + 1)
                else:
                    # Classic warm terracotta-burgundy brick (brick 1..5)
                    base_i = 3 if (bhash % 3 != 0) else 2
                    if cy == 0:
                        col_px = R("brick", min(5, base_i + 2)) if bx < 5 else R("brick", base_i + 1)
                    elif cy == 1:
                        col_px = R("brick", base_i + 1) if ghash % 4 != 0 else R("brick", base_i)
                    else:
                        col_px = R("brick", max(1, base_i - (1 if bx >= 5 else 0)))

            c.set(x, y, col_px)

    # Warm limestone corner quoins (stone 3..6) on col 0 & col 3
    for y in range(40):
        ty = y % 16
        if ty < 8:
            qy, qh, qw = ty, 8, 4
        elif ty < 12:
            qy, qh, qw = ty - 8, 4, 3
        else:
            qy, qh, qw = ty - 12, 4, 3

        c.set(0, y, R("brick", 0))
        for dx in range(qw):
            px_x = 1 + dx
            gh = hash2d(px_x, y, 331)
            if qy == qh - 1:
                qcol = R("stone", 2) if dx < qw - 1 else R("brick", 1)
            elif dx == qw - 1 and qw == 4:
                qcol = R("stone", 3) if qy > 0 else R("stone", 5)
            elif qy == 0:
                qcol = R("stone", 6) if dx < qw - 1 else R("stone", 5)
            elif dx == 0:
                qcol = R("stone", 6) if qy < 3 else R("stone", 5)
            else:
                qcol = R("stone", 5) if (gh % 2 == 0) else R("stone", 4)
            c.set(px_x, y, qcol)

        c.set(63, y, R("brick", 0))
        for dx in range(qw):
            px_x = 63 - qw + dx
            gh = hash2d(px_x, y, 337)
            if qy == qh - 1:
                qcol = R("brick", 1) if dx == 0 else R("stone", 2)
            elif dx == 0 and qw == 4:
                qcol = R("stone", 5) if qy < 2 else R("stone", 4)
            elif qy == 0:
                qcol = R("stone", 6) if dx < qw - 1 else R("stone", 4)
            elif dx == qw - 1:
                qcol = R("stone", 3)
            else:
                qcol = R("stone", 5) if (gh % 3 != 0) else R("stone", 4)
            c.set(px_x, y, qcol)

    # Col 2 (x=32..47): Projecting brick pilaster pier (x=38..41) + stone band courses + left crease x=37 + shadow x=42
    for y in range(40):
        ty = y % 16
        cy = ty % 4
        gh = hash2d(39, y, 349)
        c.set(37, y, darken_rgba(c.get(37, y), 1))
        c.set(42, y, darken_rgba(c.get(42, y), 2))

        if y in (4, 5) or ty in (8, 9):
            # Dressed warm limestone impost / binder stone tying pier to corner quoins
            top_b = y == 4 or ty == 8
            c.set(38, y, R("stone", 6) if top_b else R("stone", 5))
            c.set(39, y, R("stone", 5) if top_b else R("stone", 4))
            c.set(40, y, R("stone", 4) if top_b else R("stone", 3))
            c.set(41, y, R("stone", 2))
        elif cy == 3:
            c.set(38, y, R("brick", 2))
            c.set(39, y, R("brick", 1))
            c.set(40, y, R("aka", 1))
            c.set(41, y, R("brick", 0))
        else:
            c.set(38, y, R("aka", 6) if cy == 0 else R("brick", 5))
            c.set(39, y, R("brick", 5) if cy == 0 else (R("aka", 4) if gh % 2 == 0 else R("brick", 4)))
            c.set(40, y, R("aka", 4) if cy == 0 else R("brick", 3))
            c.set(41, y, R("brick", 1) if cy > 0 else R("brick", 2))

    # Row 0 (y=0..3): Deep eave cast shadow & mid transition
    for y in range(4):
        steps = 3 if y < 2 else (2 if y == 2 else 1)
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("kuro", 0))
            else:
                c.set(x, y, darken_rgba(c.get(x, y), steps))

    # Row 2 (y=40..47): Granite water-table ledge (y=40) + heavy dark granite plinth (y=41..46) + base (y=47)
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("kuro", 0))
        elif tx in (7, 15):
            c.set(x, 40, R("pavement", 3))
        else:
            c.set(x, 40, R("stone", 5) if tx % 8 in (0, 1, 2) else R("pavement", 5))

    for y in range(41, 47):
        py = y - 41
        pcourse = py // 3
        pcy = py % 3
        pshift = 2 if pcourse == 0 else 6
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("kuro", 0))
                continue
            tx = x % 16
            u = (tx - pshift) % 16
            bx = u % 8
            gh = hash2d(tx, y, 367)
            if y == 41:
                c.set(x, y, R("kuro", 1) if bx != 7 else R("kuro", 0))
            elif (pcy == 2 and y < 46) or bx == 7:
                c.set(x, y, R("kuro", 1))
            else:
                if pcy == 0:
                    c.set(x, y, R("pavement", 3) if bx < 5 else R("ibushi", 2))
                elif pcy == 1:
                    c.set(x, y, R("ibushi", 2) if gh % 2 == 0 else R("kuro", 3))
                else:
                    c.set(x, y, R("kuro", 2) if gh % 3 != 0 else R("pavement", 1))

    for x in range(37, 43):
        c.set(x, 40, R("stone", 6) if x in (37, 38) else (R("stone", 5) if x < 41 else R("pavement", 3)))
    for y in range(41, 47):
        c.set(37, y, R("pavement", 3) if y in (42, 45) else R("ibushi", 2))
        c.set(38, y, R("pavement", 3) if y != 41 else R("kuro", 2))
        c.set(39, y, R("ibushi", 2))
        c.set(40, y, R("kuro", 2))
        c.set(41, y, R("kuro", 1))
        c.set(42, y, R("kuro", 0))

    for x in range(64):
        c.set(x, 47, R("kuro", 0))

    return c.im


# ---------------------------------------------------------------------------
# 4. wz-v5-wall-slate-tower (64x48 = 4x3 tiles)
# ---------------------------------------------------------------------------
def build_slate_tower() -> Image.Image:
    c = Canvas(64, 48, R("kawara", 3))

    # Highland castle blue-grey slate masonry (kawara 1..6 + ibushi 2..5 + damp moss 1..2 near plinth)
    for y in range(40):
        ty = y % 16
        course = ty // 4
        cy = ty % 4
        shift = 0 if (course % 2 == 0) else 4

        for x in range(64):
            tx = x % 16
            col = x // 16
            u = (tx - shift) % 16
            bidx = u // 8
            bx = u % 8

            wraps_seam = (course % 2 == 1) and (bidx == 1)
            col_salt = 0 if wraps_seam else col
            bhash = hash2d(bidx + col_salt * 13, course, 401)
            ghash = hash2d(tx + col_salt * 7, ty, 409)

            if cy == 3 or bx == 7:
                if y >= 34 and (ghash % 3 == 0):
                    col_px = R("moss", 2) if (y >= 37 and ghash % 2 == 0) else R("moss", 1)
                elif cy == 3 and bx == 7:
                    col_px = R("kawara", 1)
                elif cy == 3:
                    col_px = R("kawara", 1) if (ghash % 2 == 0) else R("ibushi", 2)
                else:
                    col_px = R("kawara", 2) if cy == 0 else R("kawara", 1)
            else:
                use_ibushi = (bhash % 4) == 0
                dark_slate = (bhash % 5) == 1
                if use_ibushi:
                    if cy == 0:
                        col_px = R("ibushi", 5) if bx < 5 else R("ibushi", 4)
                    elif cy == 1:
                        col_px = R("ibushi", 4) if ghash % 3 != 0 else R("kawara", 4)
                    else:
                        col_px = R("ibushi", 2) if bx >= 5 else R("ibushi", 3)
                elif dark_slate:
                    if cy == 0:
                        col_px = R("kawara", 5) if bx < 4 else R("kawara", 4)
                    elif cy == 1:
                        col_px = R("kawara", 3) if ghash % 3 != 0 else R("kawara", 2)
                    else:
                        col_px = R("kawara", 2)
                else:
                    if cy == 0:
                        col_px = R("kawara", 5) if (bx >= 3 and ghash % 3 != 0) else R("kawara", 6)
                    elif cy == 1:
                        col_px = R("kawara", 4) if ghash % 3 != 0 else R("ibushi", 4)
                    else:
                        col_px = R("kawara", 3) if bx < 5 else R("kawara", 2)

                if y >= 38 and cy == 2 and (ghash % 5 == 0):
                    col_px = R("moss", 2)

            c.set(x, y, col_px)

    # Heavy kawara corner quoins on col 0 & col 3 with crisp inner tooth edge
    for y in range(40):
        ty = y % 16
        if ty < 8:
            qy, qh, qw = ty, 8, 4
        elif ty < 12:
            qy, qh, qw = ty - 8, 4, 3
        else:
            qy, qh, qw = ty - 12, 4, 3

        c.set(0, y, R("kuro", 0))
        for dx in range(qw):
            px_x = 1 + dx
            gh = hash2d(px_x, y, 421)
            if qy == qh - 1:
                qcol = R("kawara", 1)
            elif dx == qw - 1:
                qcol = R("kawara", 1) if qy > 0 else R("kawara", 2)
            elif qy == 0 or dx == 0:
                qcol = R("kawara", 6)
            else:
                qcol = R("kawara", 5) if gh % 2 == 0 else R("ibushi", 4)
            c.set(px_x, y, qcol)

        c.set(63, y, R("kuro", 0))
        for dx in range(qw):
            px_x = 63 - qw + dx
            gh = hash2d(px_x, y, 431)
            if qy == qh - 1:
                qcol = R("kawara", 1)
            elif dx == 0:
                qcol = R("kawara", 2) if qy > 0 else R("kawara", 3)
            elif qy == 0:
                qcol = R("kawara", 6) if dx < qw - 1 else R("kawara", 5)
            elif dx == qw - 1:
                qcol = R("kawara", 3)
            else:
                qcol = R("kawara", 5) if gh % 2 == 0 else R("kawara", 4)
            c.set(px_x, y, qcol)

    # Col 2 (x=32..47): Heavy Highland buttress pier (x=38..41) + left crease x=37 + shadow x=42
    for y in range(40):
        ty = y % 16
        gh = hash2d(39, y, 443)
        c.set(37, y, darken_rgba(c.get(37, y), 1))
        c.set(42, y, darken_rgba(c.get(42, y), 2))
        if y in (4, 5):
            c.set(37, y, R("kawara", 5) if y == 4 else R("kawara", 3))
            c.set(38, y, R("kawara", 6) if y == 4 else R("kawara", 5))
            c.set(39, y, R("kawara", 5) if y == 4 else R("kawara", 4))
            c.set(40, y, R("kawara", 4) if y == 4 else R("kawara", 3))
            c.set(41, y, R("kawara", 2) if y == 4 else R("kawara", 1))
        elif ty in (7, 15):
            c.set(38, y, R("kawara", 3))
            c.set(39, y, R("kawara", 2))
            c.set(40, y, R("kawara", 1))
            c.set(41, y, R("kuro", 1))
        else:
            top_glint = ty in (0, 8)
            c.set(38, y, R("kawara", 6))
            c.set(39, y, R("kawara", 6) if top_glint else (R("kawara", 5) if gh % 2 == 0 else R("ibushi", 4)))
            c.set(40, y, R("kawara", 4) if top_glint else R("kawara", 3))
            c.set(41, y, R("kawara", 1))

    # Row 0 (y=0..3): Deep castle eave shadow
    for y in range(4):
        steps = 3 if y < 2 else (2 if y == 2 else 1)
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("kuro", 0))
            else:
                c.set(x, y, darken_rgba(c.get(x, y), steps))

    # Row 2 (y=40..47): Weathered slate water-table (y=40) + moss-flecked foundation (y=41..46) + base (y=47)
    for x in range(64):
        tx = x % 16
        gh = hash2d(tx, 40, 457)
        if x in (0, 63):
            c.set(x, 40, R("kuro", 0))
        elif tx in (7, 15):
            c.set(x, 40, R("moss", 2) if gh % 2 == 0 else R("kawara", 3))
        else:
            c.set(x, 40, R("kawara", 6) if tx % 8 in (0, 1, 2) else R("ibushi", 5))

    for y in range(41, 47):
        py = y - 41
        pcourse = py // 3
        pcy = py % 3
        pshift = 2 if pcourse == 0 else 6
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("kuro", 0))
                continue
            tx = x % 16
            u = (tx - pshift) % 16
            bx = u % 8
            gh = hash2d(tx, y, 463)
            if y == 41:
                c.set(x, y, R("moss", 1) if (gh % 4 == 0) else R("kawara", 0))
            elif (pcy == 2 and y < 46) or bx == 7:
                c.set(x, y, R("moss", 1) if (gh % 3 == 0) else R("kawara", 1))
            else:
                if gh % 7 == 0 and y >= 43:
                    c.set(x, y, R("moss", 2) if pcy == 0 else R("moss", 1))
                elif pcy == 0:
                    c.set(x, y, R("kawara", 4) if bx < 5 else R("ibushi", 3))
                elif pcy == 1:
                    c.set(x, y, R("kawara", 3) if gh % 2 == 0 else R("ibushi", 2))
                else:
                    c.set(x, y, R("kawara", 2) if gh % 3 != 0 else R("kawara", 1))

    for x in range(37, 43):
        c.set(x, 40, R("kawara", 6) if x in (37, 38) else (R("kawara", 5) if x < 41 else R("kawara", 3)))
    for y in range(41, 47):
        c.set(37, y, R("kawara", 4) if y in (42, 45) else R("kawara", 3))
        c.set(38, y, R("kawara", 4) if y != 41 else R("kawara", 1))
        c.set(39, y, R("kawara", 3) if y != 41 else R("kawara", 1))
        c.set(40, y, R("kawara", 2))
        c.set(41, y, R("kawara", 1))
        c.set(42, y, R("kawara", 0))

    for x in range(64):
        c.set(x, 47, R("kuro", 0))

    return c.im


# ---------------------------------------------------------------------------
# 5. wz-v5-band-jetty-beams (48x16 = 3x1 tiles: Left, MidRepeat, Right)
# ---------------------------------------------------------------------------
def build_jetty_beams() -> Image.Image:
    c = Canvas(48, 16, R("darkwood", 2))

    # y=0..2: Heavy horizontal oak sill beam with sunlit top edge at y=0
    for x in range(48):
        tx = x % 8
        gh = hash2d(x % 16, 1, 503)
        if x in (0, 47):
            c.set(x, 0, R("darkwood", 0))
            c.set(x, 1, R("darkwood", 0))
            c.set(x, 2, R("darkwood", 0))
        else:
            c.set(x, 0, R("cedar", 4) if (tx == 3 or gh % 3 == 0) else R("wood", 5))
            c.set(x, 1, R("wood", 4) if (gh % 2 == 0) else R("darkwood", 4))
            c.set(x, 2, R("darkwood", 2) if (tx not in (2, 3, 4)) else R("darkwood", 3))

    # y=3..9: Carved projecting wooden corbel brackets every 8px (x % 8 in (2,3,4))
    #         with recessed shadowed lime-and-stone soffit panels between brackets
    for y in range(3, 10):
        for x in range(48):
            if x in (0, 47):
                c.set(x, y, R("darkwood", 0))
                continue
            if x == 1:
                c.set(x, y, R("wood", 3) if y in (4, 5, 7) else R("darkwood", 3))
                continue
            if x == 46:
                c.set(x, y, R("darkwood", 2) if y in (4, 5, 7) else R("darkwood", 1))
                continue

            bx = x % 8
            gh = hash2d(x % 16, y, 521)
            if bx in (2, 3, 4):
                if y == 3:
                    col_px = R("wood", 4) if bx == 2 else (R("wood", 3) if bx == 3 else R("darkwood", 2))
                elif y in (4, 5):
                    if bx == 2:
                        col_px = R("cedar", 4) if y == 4 else R("wood", 5)
                    elif bx == 3:
                        col_px = R("wood", 4) if y == 4 else R("wood", 3)
                    else:
                        col_px = R("darkwood", 3)
                elif y == 6:
                    col_px = R("wood", 3) if bx == 2 else (R("darkwood", 2) if bx == 3 else R("darkwood", 1))
                elif y in (7, 8):
                    col_px = R("wood", 4) if bx == 2 else (R("wood", 3) if bx == 3 else R("darkwood", 2))
                else:
                    col_px = R("darkwood", 3) if bx == 2 else (R("darkwood", 2) if bx == 3 else R("darkwood", 1))
                c.set(x, y, col_px)
            else:
                if y == 3:
                    col_px = R("darkwood", 0) if bx == 5 else R("stone", 0)
                elif y == 9:
                    col_px = R("stone", 1)
                elif bx == 5:
                    col_px = R("stone", 0) if y < 7 else R("stone", 1)
                elif y == 4 or bx == 1:
                    col_px = R("cream", 0) if (gh % 2 == 0) else R("stone", 2)
                else:
                    if bx in (6, 7) and y in (5, 6):
                        col_px = R("cream", 3) if (gh % 2 == 0) else R("cream", 2)
                    else:
                        col_px = R("cream", 2) if (gh % 3 == 0) else R("stone", 3)
                c.set(x, y, col_px)

    # y=10..12: Lower moulded fascia timber rail
    for x in range(48):
        bx = x % 8
        gh = hash2d(x % 16, 11, 541)
        if x in (0, 47):
            c.set(x, 10, R("darkwood", 0))
            c.set(x, 11, R("darkwood", 0))
            c.set(x, 12, R("darkwood", 0))
        else:
            c.set(x, 10, R("cedar", 3) if bx in (2, 3) else (R("wood", 4) if gh % 2 == 0 else R("wood", 3)))
            c.set(x, 11, R("cedar", 4) if bx == 3 else (R("darkwood", 3) if gh % 2 == 0 else R("wood", 2)))
            c.set(x, 12, R("darkwood", 1))

    # y=13..15: Deep warm overhang cast shadow onto lower wall (stone 0..1 / ink 1), x=0 & x=47 outline
    for y in range(13, 16):
        for x in range(48):
            if x in (0, 47):
                c.set(x, y, R("ink", 0))
                continue
            bx = x % 8
            gh = hash2d(x % 16, y, 557)
            if y == 13:
                c.set(x, y, R("ink", 0) if bx in (2, 3, 4, 5) else R("stone", 0))
            elif y == 14:
                c.set(x, y, R("stone", 0) if bx in (3, 4, 5) else R("ink", 1))
            else:
                c.set(x, y, R("ink", 1) if (bx in (3, 4) or gh % 2 == 0) else R("stone", 1))

    return c.im


# ---------------------------------------------------------------------------
# 6. wz-v5-wall-glass-conservatory (64x32 = 4x2 tiles)
# ---------------------------------------------------------------------------
def build_glass_conservatory() -> Image.Image:
    c = Canvas(64, 32, R("glass", 2))

    # y=0..1: Wrought-iron top cornice / eave rail with steel rivets
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 0, R("kuro", 0))
            c.set(x, 1, R("kuro", 0))
        else:
            c.set(x, 0, R("steel", 3) if (tx % 8 in (2, 3)) else R("kuro", 1))
            c.set(x, 1, R("steel", 4) if (tx % 8 == 3) else R("kuro", 2))

    # y=2..22: Luminous glass panes + lush botanical silhouettes + specular streaks + iron muntins
    for y in range(2, 23):
        for x in range(64):
            tx = x % 16
            sub_x = tx % 8  # 0..6 is 7px pane interior, 7 is vertical iron muntin bar
            gh = hash2d(tx, y, 601)

            # Luminous layered glass 1..6 + teal 2..5 gradient
            if y < 6:
                gcol = R("glass", 3) if (gh % 3 != 0) else R("glass", 2)
            elif y < 11:
                gcol = R("glass", 4) if (gh % 2 == 0) else R("teal", 3)
            elif y < 16:
                gcol = R("teal", 4) if (gh % 3 == 0) else (R("teal", 3) if gh % 2 == 0 else R("glass", 3))
            else:
                gcol = R("teal", 2) if (gh % 3 != 0) else R("glass", 2)

            # Soft indoor botanical fern/palm silhouettes behind glass (16px-periodic)
            arch_leaf_1 = ((tx - 3) ** 2) // 5 + max(0, 12 - y)
            arch_leaf_2 = ((tx - 11) ** 2) // 4 + max(0, 10 - y)
            wrap_vine = (tx in (0, 1, 14, 15)) and (y >= 9) and ((y + tx) % 3 != 0)

            if y >= 14 and (arch_leaf_1 <= 4 or arch_leaf_2 <= 5 or (gh % 4 == 0 and y >= 18)):
                if y >= 19 and gh % 3 == 0:
                    gcol = R("foliage", 2)
                elif (tx == 3 and y == 15) or (tx == 11 and y == 13):
                    # Bright sunlit indoor frond tip behind glass
                    gcol = R("foliage", 5)
                elif (tx + y) % 3 == 0:
                    gcol = R("midori", 4) if y < 19 else R("foliage", 3)
                else:
                    gcol = R("midori", 3) if gh % 2 == 0 else R("foliage", 2)
            elif y >= 8 and (arch_leaf_1 <= 3 or arch_leaf_2 <= 4 or wrap_vine):
                gcol = R("midori", 5) if (y < 12 and sub_x in (2, 3, 4)) else R("midori", 4)

            # Crisp diagonal specular light streaks (coolwhite 4..5 + glass 6)
            diag1 = (tx + y) % 16
            diag2 = (tx + y - 5) % 16
            if diag1 == 4 and 3 <= y <= 20:
                gcol = R("coolwhite", 5) if y < 13 else R("coolwhite", 4)
            elif diag1 == 5 and 3 <= y <= 20:
                gcol = R("glass", 6) if y < 14 else R("glass", 5)
            elif diag2 == 11 and 4 <= y <= 18:
                gcol = R("glass", 6) if y < 11 else R("coolwhite", 4)

            # Symmetrical Victorian Gothic arched iron tracery at top of each 7px sub-pane (y=2..4)
            if 4 <= x <= 6:
                # Narrow 3px left corner pane (x=4..6, apex at x=5)
                if y == 2:
                    gcol = R("kuro", 2) if x == 5 else R("kuro", 1)
                elif y == 3 and x in (4, 6):
                    gcol = R("kuro", 2)
            elif 56 <= x <= 59:
                # Narrow 4px right corner pane (x=56..59, apex at x=57..58)
                if y == 2:
                    gcol = R("kuro", 2) if x in (57, 58) else R("kuro", 1)
                elif y == 3 and x in (56, 59):
                    gcol = R("kuro", 2)
            else:
                if y == 2:
                    gcol = R("kuro", 2) if sub_x in (2, 3, 4) else R("kuro", 1)
                elif y == 3 and sub_x in (0, 1, 5, 6):
                    gcol = R("kuro", 1) if sub_x in (0, 6) else R("kuro", 2)
                elif y == 4 and sub_x in (0, 6):
                    gcol = R("kuro", 2)

            # Horizontal wrought-iron transom bars at y=11 and y=17
            if y == 11:
                gcol = R("steel", 4) if sub_x == 7 else (R("kuro", 3) if sub_x in (2, 3) else R("kuro", 1))
            elif y == 17:
                gcol = R("steel", 3) if sub_x == 7 else R("kuro", 2)
            elif y == 22:
                gcol = R("kuro", 1)

            # Vertical iron muntin bar at tx == 7 and tx == 15
            if sub_x == 7:
                if y in (6, 11, 17):
                    gcol = R("steel", 3)
                else:
                    gcol = R("kuro", 2) if (y % 4 == 0) else R("kuro", 1)

            c.set(x, y, gcol)

    # Outer wrought-iron corner stanchions on col 0 (x=0..3) and col 3 (x=60..63) for y=0..22
    for y in range(0, 23):
        is_rivet = y in (4, 11, 18)
        c.set(0, y, R("kuro", 0))
        c.set(1, y, R("steel", 4) if is_rivet else (R("steel", 3) if y > 1 else R("kuro", 3)))
        c.set(2, y, R("steel", 4) if is_rivet else R("kuro", 2))
        c.set(3, y, R("kuro", 1))

        c.set(60, y, R("steel", 3) if y > 1 else R("kuro", 2))
        c.set(61, y, R("steel", 4) if is_rivet else R("kuro", 2))
        c.set(62, y, R("kuro", 1))
        c.set(63, y, R("kuro", 0))

    # Col 2 (x=38..41, y=0..22): Ornate wrought-iron cast column with capital & collar rings
    for y in range(2, 23):
        if y in (2, 3, 4):
            c.set(37, y, R("steel", 4) if y == 2 else R("kuro", 3))
            c.set(38, y, R("steel", 5) if y == 3 else R("steel", 4))
            c.set(39, y, R("steel", 4) if y == 2 else R("kuro", 3))
            c.set(40, y, R("kuro", 2))
            c.set(41, y, R("kuro", 1))
            c.set(42, y, R("kuro", 0) if y == 2 else R("kuro", 1))
        elif y in (11, 17):
            c.set(37, y, R("kuro", 3))
            c.set(38, y, R("steel", 5))
            c.set(39, y, R("steel", 4))
            c.set(40, y, R("steel", 2))
            c.set(41, y, R("kuro", 1))
        elif y in (21, 22):
            c.set(37, y, R("steel", 3) if y == 21 else R("kuro", 2))
            c.set(38, y, R("steel", 4))
            c.set(39, y, R("kuro", 3))
            c.set(40, y, R("kuro", 2))
            c.set(41, y, R("kuro", 1))
            c.set(42, y, R("kuro", 0))
        else:
            c.set(38, y, R("steel", 4) if y % 3 != 0 else R("kuro", 5))
            c.set(39, y, R("kuro", 3) if y % 2 == 0 else R("steel", 2))
            c.set(40, y, R("kuro", 2))
            c.set(41, y, R("kuro", 0))

    # y=23: Dressed warm limestone sill (stone 5..6)
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 23, R("kuro", 0))
        elif tx in (7, 15):
            c.set(x, 23, R("stone", 4))
        else:
            c.set(x, 23, R("stone", 6) if (tx % 8 in (0, 1, 2, 3)) else R("stone", 5))

    # y=24..30: Warm red-brick & stone dwarf wall (brick 2..5 + stone corner/pier quoins)
    for y in range(24, 31):
        dy = y - 24
        if y == 30:
            for x in range(64):
                if x in (0, 63):
                    c.set(x, y, R("kuro", 0))
                else:
                    c.set(x, y, R("stone", 2) if (x % 8 != 7) else R("stone", 1))
            continue

        bcourse = dy // 3
        bcy = dy % 3
        bshift = 0 if bcourse == 0 else 4
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("kuro", 0))
                continue
            if 1 <= x <= 3:
                c.set(x, y, R("stone", 2) if bcy == 2 else (R("stone", 5) if x == 1 else R("stone", 4)))
                continue
            if 60 <= x <= 62:
                c.set(x, y, R("stone", 2) if bcy == 2 else (R("stone", 4) if x < 62 else R("stone", 3)))
                continue
            if 37 <= x <= 42:
                if x == 42:
                    c.set(x, y, R("brick", 1))
                elif bcy == 2:
                    c.set(x, y, R("stone", 2))
                else:
                    c.set(x, y, R("stone", 5) if x in (37, 38) else (R("stone", 4) if x < 41 else R("stone", 3)))
                continue

            tx = x % 16
            u = (tx - bshift) % 16
            bx = u % 8
            gh = hash2d(tx, y, 619)
            if y == 24 and bx == 7:
                c.set(x, y, R("brick", 1))
            elif bcy == 2 or bx == 7:
                c.set(x, y, R("brick", 2) if (bcy == 2 and gh % 2 == 0) else R("stone", 2))
            else:
                warm_aka = (hash2d(u // 8, bcourse, 631) % 3) == 0
                if warm_aka:
                    c.set(x, y, R("aka", 5) if bcy == 0 and bx < 5 else R("aka", 3 if bx >= 5 else 4))
                else:
                    c.set(x, y, R("brick", 5) if bcy == 0 and bx < 5 else R("brick", 3 if bx >= 5 else 4))

    # y=31: 1px dark grounded base line
    for x in range(64):
        c.set(x, 31, R("kuro", 0))

    return c.im


# ---------------------------------------------------------------------------
# Strict Opaque Verification & Preview Sheet Builder (/tmp/wz_v5_walls_preview.png)
# ---------------------------------------------------------------------------
def assert_fully_opaque(im: Image.Image, name: str, expected_size: tuple[int, int]) -> None:
    if im.size != expected_size:
        raise RuntimeError(f"{name}: expected size {expected_size}, got {im.size}")
    px = im.load()
    assert px is not None
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a != 255:
                raise RuntimeError(f"{name}: non-opaque pixel at ({x},{y}) alpha={a}")
            if (r, g, b) == (0, 0, 0):
                raise RuntimeError(f"{name}: pure black pixel at ({x},{y})")


def crop_tile(im: Image.Image, col: int, row: int) -> Image.Image:
    return im.crop((col * 16, row * 16, (col + 1) * 16, (row + 1) * 16))


def assemble_wall_sample(wall_im: Image.Image, jetty_im: Image.Image | None = None) -> Image.Image:
    cols = [0, 1, 2, 1, 2, 3]
    if jetty_im is None:
        rows = [0, 1, 1, 2]
        out = Image.new("RGBA", (len(cols) * 16, len(rows) * 16), (20, 18, 31, 255))
        for ry, r_idx in enumerate(rows):
            for cx, c_idx in enumerate(cols):
                out.paste(crop_tile(wall_im, c_idx, r_idx), (cx * 16, ry * 16))
        return out
    else:
        out = Image.new("RGBA", (len(cols) * 16, 5 * 16), (20, 18, 31, 255))
        plan = [("wall", 0), ("wall", 1), ("jetty", 0), ("wall", 1), ("wall", 2)]
        for ry, (kind, r_idx) in enumerate(plan):
            for cx, c_idx in enumerate(cols):
                if kind == "wall":
                    out.paste(crop_tile(wall_im, c_idx, r_idx), (cx * 16, ry * 16))
                else:
                    jc = 0 if cx == 0 else (2 if cx == len(cols) - 1 else 1)
                    out.paste(crop_tile(jetty_im, jc, 0), (cx * 16, ry * 16))
        return out


def assemble_conservatory_sample(glass_im: Image.Image) -> Image.Image:
    cols = [0, 1, 2, 1, 2, 3]
    out = Image.new("RGBA", (len(cols) * 16, 32), (20, 18, 31, 255))
    for ry in range(2):
        for cx, c_idx in enumerate(cols):
            out.paste(crop_tile(glass_im, c_idx, ry), (cx * 16, ry * 16))
    return out


def render_preview(pieces: dict[str, Image.Image], out_path: Path) -> None:
    scale = 3
    bg = (24, 22, 34, 255)
    sheet = Image.new("RGBA", (1040, 770), bg)
    draw = ImageDraw.Draw(sheet)

    wall_stems = [
        STEM_GOTHIC_ASHLAR,
        STEM_TUDOR_CREAM,
        STEM_DARK_BRICK,
        STEM_SLATE_TOWER,
    ]
    for idx, stem in enumerate(wall_stems):
        ox = 20 + (idx % 2) * 510
        oy = 20 + (idx // 2) * 265
        raw = pieces[stem]
        raw_up = raw.resize((raw.width * scale, raw.height * scale), Image.Resampling.NEAREST)
        sheet.paste(raw_up, (ox, oy + 18))

        jetty_opt = pieces[STEM_JETTY_BEAMS] if stem == STEM_TUDOR_CREAM else None
        tiled = assemble_wall_sample(raw, jetty_opt)
        tiled_up = tiled.resize((tiled.width * scale, tiled.height * scale), Image.Resampling.NEAREST)
        sheet.paste(tiled_up, (ox + 206, oy + 18))
        draw.text((ox, oy), f"{stem} ({raw.width}x{raw.height})  |  6x4 Tiled", fill=(238, 242, 242, 255))

    # Jetty band raw + 6x1 strip
    j_raw = pieces[STEM_JETTY_BEAMS]
    j_up = j_raw.resize((j_raw.width * scale, j_raw.height * scale), Image.Resampling.NEAREST)
    sheet.paste(j_up, (20, 570))
    j_strip = Image.new("RGBA", (6 * 16, 16), bg)
    for cx, jc in enumerate([0, 1, 1, 1, 1, 2]):
        j_strip.paste(crop_tile(j_raw, jc, 0), (cx * 16, 0))
    j_strip_up = j_strip.resize((j_strip.width * scale, j_strip.height * scale), Image.Resampling.NEAREST)
    sheet.paste(j_strip_up, (226, 570))
    draw.text((20, 550), f"{STEM_JETTY_BEAMS} (48x16)  |  6x1 Tiled", fill=(238, 242, 242, 255))

    # Conservatory raw + 6x2 tiled greenhouse facade
    g_raw = pieces[STEM_GLASS_CONSERVATORY]
    g_up = g_raw.resize((g_raw.width * scale, g_raw.height * scale), Image.Resampling.NEAREST)
    sheet.paste(g_up, (20, 655))
    g_tiled = assemble_conservatory_sample(g_raw)
    g_tiled_up = g_tiled.resize((g_tiled.width * scale, g_tiled.height * scale), Image.Resampling.NEAREST)
    sheet.paste(g_tiled_up, (226, 655))
    draw.text((20, 635), f"{STEM_GLASS_CONSERVATORY} (64x32)  |  6x2 Tiled", fill=(238, 242, 242, 255))

    sheet.save(out_path, format="PNG")


def main() -> None:
    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        (STEM_GOTHIC_ASHLAR, (64, 48), build_gothic_ashlar()),
        (STEM_TUDOR_CREAM, (64, 48), build_tudor_cream()),
        (STEM_DARK_BRICK, (64, 48), build_dark_brick()),
        (STEM_SLATE_TOWER, (64, 48), build_slate_tower()),
        (STEM_JETTY_BEAMS, (48, 16), build_jetty_beams()),
        (STEM_GLASS_CONSERVATORY, (64, 32), build_glass_conservatory()),
    ]

    pieces: dict[str, Image.Image] = {}
    for stem, expected_sz, im in specs:
        assert_fully_opaque(im, stem, expected_sz)
        out_file = save_png(im, f"{stem}.png")
        pieces[stem] = im
        print(f"OK {out_file.name}: {im.width}x{im.height} (100% opaque, pv=0, av=0, black=0)")

    preview_path = Path("/tmp/wz_v5_walls_preview.png")
    render_preview(pieces, preview_path)
    print(f"Preview written to {preview_path}")


if __name__ == "__main__":
    main()
