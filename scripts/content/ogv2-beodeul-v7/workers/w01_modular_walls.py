#!/usr/bin/env python3
"""Worker W01: 10 Tile-Modular Building Wall Material Sheets + 6 Structural Bands/Parapets/Arcades
for `beodeul-ogv2-v7` (`modular` bucket).

Locked strictly to `fable-city.json` (`pv=0, av=0, #000000=0`).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ogv2_craft_v7 import (  # noqa: E402
    Color,
    Canvas,
    R,
    TRANSPARENT,
    hash2d,
    rc,
    save_v7_piece,
)

CONTRACT_PATH = SCRIPT_DIR.parent / "modular_contract.json"

_RAMP_SEARCH_ORDER: tuple[str, ...] = (
    "stone",
    "cream",
    "kinari",
    "white",
    "coolwhite",
    "brick",
    "aka",
    "cha",
    "wood",
    "cedar",
    "darkwood",
    "floorwood",
    "pavement",
    "kuro",
    "kawara",
    "ibushi",
    "flagstone",
    "concrete",
    "steel",
    "yellow",
    "orange",
    "straw",
    "glass",
    "teal",
    "midori",
    "foliage",
    "moss",
    "ink",
)

_COLOR_TO_RAMP_IDX: dict[Color, tuple[str, int]] = {}
for _rname in _RAMP_SEARCH_ORDER:
    if _rname in R:
        for _idx, _col in enumerate(R[_rname]):
            if _col not in _COLOR_TO_RAMP_IDX:
                _COLOR_TO_RAMP_IDX[_col] = (_rname, _idx)


def step_color(c: Color, delta: int, fallback_ramp: str = "ink") -> Color:
    """Shift a locked palette color along its material ramp by `delta` steps."""
    if c[3] == 0:
        return TRANSPARENT
    hit = _COLOR_TO_RAMP_IDX.get(c)
    if hit is not None:
        rname, idx = hit
        return rc(rname, idx + delta)
    return rc(fallback_ramp, 0 if delta < 0 else 2)


def apply_eave_shadow(
    cv: Canvas,
    edge_col: Color,
    row_steps: tuple[int, ...] = (-3, -2, -1),
) -> None:
    """Cast top roof-eave shadow band across row 0 (`y=0..len(row_steps)-1`)."""
    for y, delta in enumerate(row_steps):
        for x in range(cv.w):
            if x in (0, cv.w - 1):
                cv.px(x, y, edge_col)
            else:
                cv.px(x, y, step_color(cv.get(x, y), delta))


def paint_stone_quoins(
    cv: Canvas,
    y_end: int,
    *,
    ramp_hi: str,
    idx_hi: int,
    ramp_mid: str,
    idx_mid: int,
    ramp_sh: str,
    idx_sh: int,
    ramp_joint: str,
    idx_joint: int,
    edge_col: Color,
    seed: int,
    alt_ramp: str | None = None,
    alt_idx_hi: int = 5,
    alt_idx_mid: int = 4,
) -> None:
    """Paint dressed alternating long-and-short corner quoins on col 0 (`x=0..4`) and col 3 (`x=59..63`)."""
    for y in range(y_end):
        ty = y % 16
        if ty < 8:
            qy, qh, qw = ty, 8, 4
            is_alt = False
        elif ty < 12:
            qy, qh, qw = ty - 8, 4, 3
            is_alt = True
        else:
            qy, qh, qw = ty - 12, 4, 3
            is_alt = False

        use_alt = is_alt and (alt_ramp is not None)
        r_hi = alt_ramp if use_alt else ramp_hi
        i_hi = alt_idx_hi if use_alt else idx_hi
        r_mid = alt_ramp if use_alt else ramp_mid
        i_mid = alt_idx_mid if use_alt else idx_mid
        assert r_hi is not None and r_mid is not None

        # Left building corner (col 0)
        cv.px(0, y, edge_col)
        for dx in range(qw):
            px_x = 1 + dx
            gh = hash2d(px_x, y, seed)
            if qy == qh - 1:
                qcol = rc(ramp_joint, idx_joint)
            elif dx == qw - 1:
                qcol = rc(ramp_sh, idx_sh if qy > 0 else idx_sh + 1)
            elif qy == 0 or dx == 0:
                qcol = rc(r_hi, i_hi)
            else:
                qcol = rc(r_mid, i_mid if (gh % 3 != 0) else max(0, i_mid - 1))
            cv.px(px_x, y, qcol)

        # Right building corner (col 3)
        cv.px(cv.w - 1, y, edge_col)
        for dx in range(qw):
            px_x = cv.w - 1 - qw + dx
            gh = hash2d(px_x, y, seed + 19)
            if qy == qh - 1:
                qcol = rc(ramp_joint, idx_joint)
            elif dx == 0:
                qcol = rc(ramp_sh, idx_sh + 1 if qy == 0 else idx_sh)
            elif qy == 0 and dx < qw - 1:
                qcol = rc(r_hi, max(1, i_hi - 1))
            elif dx == qw - 1:
                qcol = rc(ramp_sh, idx_sh)
            else:
                qcol = rc(r_mid, max(1, i_mid - (1 if gh % 2 == 0 else 0)))
            cv.px(px_x, y, qcol)


def paint_coursed_plinth(
    cv: Canvas,
    y_ledge: int,
    *,
    ledge_hi: Color,
    ledge_mid: Color,
    ledge_joint: Color,
    ramp: str,
    idx_top: int,
    idx_mid: int,
    idx_bot: int,
    idx_joint: int,
    edge_col: Color,
    base_col: Color,
    pilaster_pier: bool = True,
    seed: int = 701,
) -> None:
    """Grounded water-table ledge (`y_ledge`), coursed foundation (`y_ledge+1..46`), and dark base (`47`)."""
    h = cv.h
    for x in range(cv.w):
        tx = x % 16
        if x in (0, cv.w - 1):
            cv.px(x, y_ledge, edge_col)
        elif tx in (7, 15):
            cv.px(x, y_ledge, ledge_joint)
        else:
            cv.px(x, y_ledge, ledge_hi if (tx % 8 in (0, 1, 2, 3)) else ledge_mid)

    for y in range(y_ledge + 1, h - 1):
        py = y - (y_ledge + 1)
        pcourse = py // 3
        pcy = py % 3
        pshift = 2 if (pcourse % 2 == 0) else 6
        for x in range(cv.w):
            if x in (0, cv.w - 1):
                cv.px(x, y, edge_col)
                continue
            tx = x % 16
            u = (tx - pshift) % 16
            bx = u % 8
            gh = hash2d(tx, y, seed)
            if y == y_ledge + 1:
                cv.px(x, y, rc(ramp, idx_joint) if bx != 7 else edge_col)
            elif (pcy == 2 and y < h - 2) or bx == 7:
                cv.px(x, y, rc(ramp, idx_joint))
            else:
                if pcy == 0:
                    cv.px(x, y, rc(ramp, idx_top if bx < 5 else idx_mid))
                elif pcy == 1:
                    cv.px(x, y, rc(ramp, idx_mid if gh % 2 == 0 else max(0, idx_mid - 1)))
                else:
                    cv.px(x, y, rc(ramp, idx_bot))

    if pilaster_pier:
        for x in range(37, 43):
            cv.px(x, y_ledge, ledge_hi if x in (37, 38, 39) else (ledge_mid if x < 41 else ledge_joint))
        for y in range(y_ledge + 1, h - 1):
            cv.px(37, y, rc(ramp, idx_top if y % 3 == 0 else idx_mid))
            cv.px(38, y, rc(ramp, idx_top if y > y_ledge + 1 else idx_joint))
            cv.px(39, y, rc(ramp, idx_mid))
            cv.px(40, y, rc(ramp, idx_bot))
            cv.px(41, y, rc(ramp, idx_joint))
            cv.px(42, y, edge_col)

    for x in range(cv.w):
        cv.px(x, h - 1, base_col)


# ==============================================================================
# 1. bd-v7-wall-halftimber-plaster (4x3 = 64x48px)
# ==============================================================================
def build_wall_halftimber_plaster() -> Canvas:
    cv = Canvas(64, 48)

    # 16x16-periodic hand-troweled warm lime plaster across y=0..39
    for y in range(40):
        ty = y % 16
        for x in range(64):
            tx = x % 16
            gh = hash2d(tx, ty, 111)
            patch = hash2d(tx // 2, ty // 2, 113)
            if y == 38:
                cv.px(x, y, rc("cedar", 4) if gh % 3 == 0 else rc("wood", 4))
            elif y == 39:
                cv.px(x, y, rc("darkwood", 2) if gh % 2 == 0 else rc("wood", 2))
            else:
                v = patch % 5
                if v == 0:
                    c = rc("cream", 6) if gh % 3 != 0 else rc("cream", 5)
                elif v == 1:
                    c = rc("kinari", 5) if gh % 2 == 0 else rc("cream", 5)
                elif v == 2:
                    c = rc("cream", 4) if gh % 3 == 0 else rc("cream", 5)
                elif v == 3:
                    c = rc("kinari", 4) if gh % 4 == 0 else rc("cream", 5)
                else:
                    c = rc("cream", 5)
                cv.px(x, y, c)

    # Top oak wall-plate beam under eaves (y=0..3)
    for x in range(64):
        gh = hash2d(x % 16, 1, 127)
        cv.px(x, 0, rc("darkwood", 0))
        cv.px(x, 1, rc("darkwood", 1) if gh % 2 == 0 else rc("darkwood", 2))
        cv.px(x, 2, rc("wood", 2) if gh % 3 == 0 else rc("darkwood", 2))
        cv.px(x, 3, rc("cream", 3) if gh % 2 == 0 else rc("kinari", 2))

    # Corner vertical oak posts on col 0 (x=0..3) & col 3 (x=60..63) + top knee braces
    for y in range(40):
        gh = hash2d(2, y, 131)
        is_peg = (y % 16) in (5, 13) and y >= 4

        # Left corner oak post
        cv.px(0, y, rc("darkwood", 0))
        if y >= 2:
            cv.px(1, y, rc("cedar", 4) if gh % 4 == 0 else rc("wood", 4))
            cv.px(2, y, rc("cedar", 5) if is_peg else (rc("wood", 3) if gh % 2 == 0 else rc("darkwood", 4)))
            cv.px(3, y, rc("darkwood", 2) if gh % 3 != 0 else rc("darkwood", 1))
            if 3 < y < 38:
                cv.px(4, y, rc("cream", 3))

        # Right corner oak post
        cv.px(63, y, rc("darkwood", 0))
        if y >= 2:
            cv.px(60, y, rc("wood", 4) if gh % 3 != 0 else rc("darkwood", 4))
            cv.px(61, y, rc("cedar", 5) if is_peg else (rc("darkwood", 3) if gh % 2 == 0 else rc("wood", 3)))
            cv.px(62, y, rc("darkwood", 1) if gh % 2 == 0 else rc("darkwood", 2))

    # Curved oak knee-braces under top eave beam at corners (y=3..7)
    for dy in range(5):
        y = 3 + dy
        lx = 4 + (4 - dy)
        cv.px(lx - 1, y, rc("wood", 4))
        cv.px(lx, y, rc("darkwood", 2))
        if lx + 1 < 12:
            cv.px(lx + 1, y, rc("cream", 3))
        rx = 59 - (4 - dy)
        cv.px(rx, y, rc("wood", 3))
        cv.px(rx + 1, y, rc("darkwood", 1))

    # Col 2 (x=32..47): Vertical oak timber stud at x=38..41 + top eave braces
    for y in range(2, 40):
        gh = hash2d(39, y, 139)
        is_peg = (y % 16) in (5, 13) and y >= 4
        if 3 < y < 38:
            cv.px(37, y, rc("cream", 4))
            cv.px(42, y, rc("cream", 2))
        cv.px(38, y, rc("wood", 4) if gh % 3 != 0 else rc("cedar", 4))
        cv.px(39, y, rc("cedar", 5) if is_peg else rc("wood", 3))
        cv.px(40, y, rc("darkwood", 3) if gh % 2 == 0 else rc("wood", 2))
        cv.px(41, y, rc("darkwood", 1))

    for dy in range(4):
        y = 3 + dy
        lx = 37 - (3 - dy)
        cv.px(lx, y, rc("wood", 4))
        cv.px(lx + 1, y, rc("darkwood", 2))
        rx = 42 + (3 - dy)
        cv.px(rx - 1, y, rc("wood", 3))
        cv.px(rx, y, rc("darkwood", 1))

    paint_coursed_plinth(
        cv,
        40,
        ledge_hi=rc("stone", 5),
        ledge_mid=rc("stone", 4),
        ledge_joint=rc("stone", 2),
        ramp="stone",
        idx_top=4,
        idx_mid=3,
        idx_bot=2,
        idx_joint=1,
        edge_col=rc("stone", 0),
        base_col=rc("ink", 0),
        pilaster_pier=True,
        seed=149,
    )
    return cv


# ==============================================================================
# 2. bd-v7-wall-log-cabin (4x3 = 64x48px)
# ==============================================================================
def build_wall_log_cabin() -> Canvas:
    cv = Canvas(64, 48)

    # 4px-tall horizontal round cedar/pine logs (16 % 4 == 0 -> seamless vertical story repeat)
    for y in range(40):
        ty = y % 16
        log_idx = ty // 4
        ly = ty % 4
        for x in range(64):
            tx = x % 16
            gh = hash2d(tx, ty, 211)
            knot = (tx == (5 if log_idx % 2 == 0 else 12)) and ly in (1, 2)
            if y == 39:
                # Heavy squared sill-beam shadow groove above stone plinth
                cv.px(x, y, rc("darkwood", 1))
            elif ly == 0:
                # Sunlit upper curvature of peeled round log
                cv.px(x, y, rc("cedar", 5) if gh % 3 != 0 else rc("cedar", 6))
            elif ly == 1:
                if knot:
                    cv.px(x, y, rc("wood", 2))
                else:
                    cv.px(x, y, rc("cedar", 4) if gh % 4 != 0 else rc("cha", 5))
            elif ly == 2:
                if knot:
                    cv.px(x, y, rc("darkwood", 3))
                else:
                    cv.px(x, y, rc("wood", 4) if gh % 3 != 0 else rc("cha", 4))
            else:
                # Deep chinked mortar/moss seam between stacked logs
                if gh % 3 == 0:
                    cv.px(x, y, rc("cream", 2))
                else:
                    cv.px(x, y, rc("darkwood", 1) if gh % 2 == 0 else rc("wood", 2))

    # Interlocking saddle-notched round log end-grain butts at col 0 (x=0..4) & col 3 (x=59..63)
    for y in range(40):
        ty = y % 16
        log_idx = ty // 4
        ly = ty % 4
        even_log = (log_idx % 2 == 0)

        # Left saddle-notch corner
        cv.px(0, y, rc("darkwood", 0))
        if even_log:
            # Protruding circular end-grain log butt (x=1..4, y within 4px course)
            if ly in (0, 3):
                cv.px(1, y, rc("wood", 2))
                cv.px(2, y, rc("cedar", 4) if ly == 0 else rc("wood", 2))
                cv.px(3, y, rc("cedar", 4) if ly == 0 else rc("wood", 2))
                cv.px(4, y, rc("darkwood", 1))
            else:
                cv.px(1, y, rc("cedar", 4))
                cv.px(2, y, rc("cream", 4) if ly == 1 else rc("cedar", 5))
                cv.px(3, y, rc("cedar", 6) if ly == 1 else rc("cedar", 4))
                cv.px(4, y, rc("darkwood", 2))
            cv.px(5, y, rc("darkwood", 1) if ly > 0 else rc("wood", 3))
        else:
            # Recessed cross-log neck locked behind notch
            cv.px(1, y, rc("wood", 3) if ly < 2 else rc("darkwood", 2))
            cv.px(2, y, rc("cedar", 4) if ly == 0 else (rc("wood", 3) if ly == 1 else rc("darkwood", 2)))
            cv.px(3, y, rc("darkwood", 1))

        # Right saddle-notch corner
        cv.px(63, y, rc("darkwood", 0))
        if not even_log:
            if ly in (0, 3):
                cv.px(59, y, rc("darkwood", 2))
                cv.px(60, y, rc("cedar", 4) if ly == 0 else rc("wood", 2))
                cv.px(61, y, rc("cedar", 4) if ly == 0 else rc("wood", 2))
                cv.px(62, y, rc("darkwood", 1))
            else:
                cv.px(59, y, rc("darkwood", 2))
                cv.px(60, y, rc("cedar", 5) if ly == 1 else rc("cedar", 4))
                cv.px(61, y, rc("cream", 3) if ly == 1 else rc("cedar", 4))
                cv.px(62, y, rc("wood", 2))
            cv.px(58, y, rc("darkwood", 2))
        else:
            cv.px(60, y, rc("darkwood", 2))
            cv.px(61, y, rc("wood", 3) if ly < 2 else rc("darkwood", 2))
            cv.px(62, y, rc("darkwood", 1))

    # Col 2 (x=38..41): Heavy vertical hewn timber tie-post with wrought-iron bolts
    for y in range(40):
        ty = y % 16
        gh = hash2d(39, y, 229)
        bolt = ty in (2, 10)
        cv.px(37, y, step_color(cv.get(37, y), -1))
        cv.px(42, y, step_color(cv.get(42, y), -2))
        cv.px(38, y, rc("cedar", 5) if gh % 3 == 0 else rc("wood", 5))
        if bolt:
            cv.px(39, y, rc("steel", 4))
            cv.px(40, y, rc("steel", 1))
        else:
            cv.px(39, y, rc("wood", 4) if gh % 2 == 0 else rc("cedar", 4))
            cv.px(40, y, rc("wood", 3) if gh % 3 != 0 else rc("darkwood", 3))
        cv.px(41, y, rc("darkwood", 1))

    apply_eave_shadow(cv, rc("darkwood", 0), (-3, -2, -1))

    # River-cobble / fieldstone foundation plinth (y=40..47)
    paint_coursed_plinth(
        cv,
        40,
        ledge_hi=rc("flagstone", 5),
        ledge_mid=rc("flagstone", 4),
        ledge_joint=rc("flagstone", 1),
        ramp="flagstone",
        idx_top=4,
        idx_mid=3,
        idx_bot=1,
        idx_joint=0,
        edge_col=rc("darkwood", 0),
        base_col=rc("kuro", 0),
        pilaster_pier=True,
        seed=241,
    )
    return cv


# ==============================================================================
# 3. bd-v7-wall-cream-limestone (4x3 = 64x48px)
# ==============================================================================
def build_wall_cream_limestone() -> Canvas:
    cv = Canvas(64, 48)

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
            bhash = hash2d(bidx + col_salt * 7, course, 307)
            ghash = hash2d(tx + col_salt * 3, ty, 311)

            if cy == 3 or bx == 7:
                if cy == 3 and bx == 7:
                    c = rc("cream", 1)
                elif cy == 3:
                    c = rc("cream", 2) if ghash % 3 != 0 else rc("stone", 3)
                else:
                    c = rc("cream", 2) if cy > 0 else rc("cream", 3)
            else:
                tone = bhash % 5
                if tone == 0:
                    c = rc("cream", 6 if cy == 0 and bx < 5 else (5 if cy < 2 else 4))
                elif tone == 1:
                    c = rc("stone", 6 if cy == 0 and bx < 5 else (5 if cy == 1 else 4))
                else:
                    if cy == 0:
                        c = rc("cream", 6 if bx == 0 else 5)
                    elif cy == 1:
                        c = rc("cream", 4 if ghash % 4 != 0 else 5)
                    else:
                        c = rc("cream", 3 if bx >= 5 else 4)
            cv.px(x, y, c)

    paint_stone_quoins(
        cv,
        40,
        ramp_hi="cream",
        idx_hi=6,
        ramp_mid="cream",
        idx_mid=5,
        ramp_sh="cream",
        idx_sh=2,
        ramp_joint="stone",
        idx_joint=2,
        edge_col=rc("stone", 0),
        seed=331,
        alt_ramp="stone",
        alt_idx_hi=6,
        alt_idx_mid=5,
    )

    # Col 2 (x=38..41): Carved warm limestone pilaster column
    for y in range(40):
        ty = y % 16
        gh = hash2d(39, y, 347)
        cv.px(37, y, step_color(cv.get(37, y), -1))
        cv.px(42, y, step_color(cv.get(42, y), -2))
        if y in (4, 5):
            cv.px(37, y, rc("cream", 5 if y == 4 else 3))
            cv.px(38, y, rc("cream", 6 if y == 4 else 5))
            cv.px(39, y, rc("cream", 5 if y == 4 else 4))
            cv.px(40, y, rc("stone", 5 if y == 4 else 3))
            cv.px(41, y, rc("cream", 2))
        elif ty in (7, 15):
            cv.px(38, y, rc("cream", 4))
            cv.px(39, y, rc("cream", 3))
            cv.px(40, y, rc("stone", 3))
            cv.px(41, y, rc("stone", 2))
        else:
            cv.px(38, y, rc("cream", 6))
            cv.px(39, y, rc("cream", 5 if gh % 3 != 0 else 4))
            cv.px(40, y, rc("cream", 4 if gh % 2 == 0 else 3))
            cv.px(41, y, rc("stone", 2))

    apply_eave_shadow(cv, rc("stone", 0), (-3, -2, -1))

    paint_coursed_plinth(
        cv,
        40,
        ledge_hi=rc("cream", 6),
        ledge_mid=rc("stone", 5),
        ledge_joint=rc("stone", 3),
        ramp="stone",
        idx_top=5,
        idx_mid=4,
        idx_bot=2,
        idx_joint=1,
        edge_col=rc("stone", 0),
        base_col=rc("ink", 0),
        pilaster_pier=True,
        seed=359,
    )
    return cv


# ==============================================================================
# 4. bd-v7-wall-red-shop-brick (4x3 = 64x48px)
# ==============================================================================
def build_wall_red_shop_brick() -> Canvas:
    cv = Canvas(64, 48)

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
            bhash = hash2d(bidx + col_salt * 11, course, 401)
            ghash = hash2d(tx + col_salt * 5, ty, 409)

            if cy == 3 or bx == 7:
                # Warm pale lime mortar lines contrasting with red merchant brick
                if cy == 3 and bx == 7:
                    c = rc("stone", 2)
                elif cy == 3:
                    c = rc("cream", 2) if ghash % 3 == 0 else rc("stone", 3)
                else:
                    c = rc("stone", 3) if cy == 0 else rc("stone", 2)
            else:
                pick = bhash % 8
                if pick == 0:
                    # Warm ochre-fired brick
                    c = rc("cha", 5 if cy == 0 and bx < 5 else (4 if cy == 1 else 3))
                elif pick in (1, 2, 3):
                    # Rich crimson-red brick
                    c = rc("aka", 6 if cy == 0 and bx < 4 else (5 if cy == 0 else (4 if cy == 1 else 3)))
                else:
                    # Classic terracotta-red shop brick
                    c = rc("brick", 6 if cy == 0 and bx < 4 else (5 if cy == 0 else (4 if cy == 1 else 3)))
                    if cy == 2 and bx >= 5:
                        c = rc("brick", 2)
            cv.px(x, y, c)

    # Contrasting dressed cream-limestone corner quoins
    paint_stone_quoins(
        cv,
        40,
        ramp_hi="cream",
        idx_hi=6,
        ramp_mid="cream",
        idx_mid=4,
        ramp_sh="stone",
        idx_sh=3,
        ramp_joint="brick",
        idx_joint=2,
        edge_col=rc("brick", 0),
        seed=421,
        alt_ramp="stone",
        alt_idx_hi=6,
        alt_idx_mid=5,
    )

    # Col 2 (x=38..41): Projecting red-brick pier with pale limestone binder blocks
    for y in range(40):
        ty = y % 16
        cy = ty % 4
        gh = hash2d(39, y, 433)
        cv.px(37, y, step_color(cv.get(37, y), -1))
        cv.px(42, y, step_color(cv.get(42, y), -2))
        if y in (4, 5) or ty in (8, 9):
            top_b = (y == 4) or (ty == 8)
            cv.px(38, y, rc("cream", 6 if top_b else 5))
            cv.px(39, y, rc("stone", 6 if top_b else 5))
            cv.px(40, y, rc("stone", 4 if top_b else 3))
            cv.px(41, y, rc("stone", 2))
        elif cy == 3:
            cv.px(38, y, rc("stone", 3))
            cv.px(39, y, rc("stone", 2))
            cv.px(40, y, rc("brick", 2))
            cv.px(41, y, rc("brick", 1))
        else:
            cv.px(38, y, rc("aka", 6 if cy == 0 else 5))
            cv.px(39, y, rc("brick", 5 if cy == 0 else (4 if gh % 2 == 0 else 5)))
            cv.px(40, y, rc("aka", 4 if cy == 0 else 3))
            cv.px(41, y, rc("brick", 2 if cy == 0 else 1))

    apply_eave_shadow(cv, rc("brick", 0), (-3, -2, -1))

    paint_coursed_plinth(
        cv,
        40,
        ledge_hi=rc("stone", 6),
        ledge_mid=rc("pavement", 5),
        ledge_joint=rc("pavement", 2),
        ramp="pavement",
        idx_top=4,
        idx_mid=3,
        idx_bot=1,
        idx_joint=0,
        edge_col=rc("brick", 0),
        base_col=rc("kuro", 0),
        pilaster_pier=True,
        seed=449,
    )
    return cv


# ==============================================================================
# 5. bd-v7-wall-gothic-blackstone (4x3 = 64x48px)
# ==============================================================================
def build_wall_gothic_blackstone() -> Canvas:
    cv = Canvas(64, 48)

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
            bhash = hash2d(bidx + col_salt * 13, course, 503)
            ghash = hash2d(tx + col_salt * 7, ty, 509)

            if cy == 3 or bx == 7:
                c = rc("ink", 0) if (cy == 3 and bx == 7) else rc("pavement", 0)
            else:
                pick = bhash % 5
                if pick == 0:
                    # Deep violet-slate block
                    c = rc("pavement", 4 if cy == 0 and bx < 5 else (3 if cy == 1 else 2))
                elif pick == 1:
                    # Blue-obsidian block
                    c = rc("kawara", 4 if cy == 0 and bx < 4 else (3 if cy == 1 else 2))
                else:
                    # Dark obsidian-slate ashlar
                    if cy == 0:
                        c = rc("kuro", 5 if bx < 4 else 4)
                    elif cy == 1:
                        c = rc("kuro", 3 if ghash % 3 != 0 else 4)
                    else:
                        c = rc("kuro", 2 if bx >= 4 else 3)
            cv.px(x, y, c)

    paint_stone_quoins(
        cv,
        40,
        ramp_hi="kawara",
        idx_hi=5,
        ramp_mid="kuro",
        idx_mid=4,
        ramp_sh="pavement",
        idx_sh=1,
        ramp_joint="ink",
        idx_joint=0,
        edge_col=rc("kuro", 0),
        seed=521,
        alt_ramp="pavement",
        alt_idx_hi=5,
        alt_idx_mid=3,
    )

    # Col 2 (x=37..42): Stepped gothic buttress pier with sloped stone weatherings
    for y in range(40):
        ty = y % 16
        gh = hash2d(39, y, 541)
        cv.px(36, y, step_color(cv.get(36, y), -1))
        cv.px(43, y, step_color(cv.get(43, y), -2))
        if ty in (0, 1):
            # Sloped gothic buttress weathering cap every 16px story
            cv.px(37, y, rc("kawara", 5 if ty == 0 else 4))
            cv.px(38, y, rc("kawara", 6 if ty == 0 else 5))
            cv.px(39, y, rc("pavement", 5 if ty == 0 else 4))
            cv.px(40, y, rc("kuro", 4 if ty == 0 else 3))
            cv.px(41, y, rc("kuro", 2))
            cv.px(42, y, rc("ink", 0))
        elif ty == 8:
            cv.px(37, y, rc("pavement", 2))
            cv.px(38, y, rc("kuro", 3))
            cv.px(39, y, rc("kuro", 2))
            cv.px(40, y, rc("pavement", 1))
            cv.px(41, y, rc("ink", 1))
            cv.px(42, y, rc("ink", 0))
        else:
            cv.px(37, y, rc("kawara", 4 if gh % 3 == 0 else 3))
            cv.px(38, y, rc("pavement", 4))
            # Narrow recessed blind gothic flute along center (x=39)
            cv.px(39, y, rc("ink", 1) if ty not in (2, 15) else rc("kuro", 4))
            cv.px(40, y, rc("kuro", 3))
            cv.px(41, y, rc("pavement", 1))
            cv.px(42, y, rc("ink", 0))

    apply_eave_shadow(cv, rc("kuro", 0), (-3, -2, -1))

    paint_coursed_plinth(
        cv,
        40,
        ledge_hi=rc("kawara", 5),
        ledge_mid=rc("pavement", 4),
        ledge_joint=rc("ink", 1),
        ramp="kuro",
        idx_top=3,
        idx_mid=2,
        idx_bot=1,
        idx_joint=0,
        edge_col=rc("kuro", 0),
        base_col=rc("kuro", 0),
        pilaster_pier=True,
        seed=557,
    )
    return cv


# ==============================================================================
# 6. bd-v7-wall-fortress-rubble (4x3 = 64x48px)
# ==============================================================================
_RUBBLE_CELLS: tuple[tuple[float, float, str, int], ...] = (
    (2.2, 2.0, "flagstone", 4),
    (8.1, 1.6, "ibushi", 4),
    (13.4, 2.8, "stone", 4),
    (5.0, 6.2, "ibushi", 3),
    (11.2, 6.9, "flagstone", 4),
    (1.4, 9.4, "stone", 3),
    (7.3, 10.8, "flagstone", 3),
    (13.6, 11.5, "ibushi", 4),
    (3.3, 14.1, "flagstone", 4),
    (10.1, 14.6, "stone", 4),
)


def build_wall_fortress_rubble() -> Canvas:
    cv = Canvas(64, 48)

    # Toroidally 16x16-periodic polygonal mountain-fortress boulders across y=0..39
    for y in range(40):
        ty = y % 16
        for x in range(64):
            tx = x % 16
            best_d1 = 999.0
            best_d2 = 999.0
            best_cell = _RUBBLE_CELLS[0]
            best_dx = 0.0
            best_dy = 0.0

            for cx, cy, rname, b_idx in _RUBBLE_CELLS:
                # Shortest signed toroidal delta on 16x16 torus
                dx = (tx - cx + 8.0) % 16.0 - 8.0
                dy = (ty - cy + 8.0) % 16.0 - 8.0
                dist = math.hypot(dx, dy * 1.22)
                if dist < best_d1:
                    best_d2 = best_d1
                    best_d1 = dist
                    best_cell = (cx, cy, rname, b_idx)
                    best_dx = dx
                    best_dy = dy
                elif dist < best_d2:
                    best_d2 = dist

            gh = hash2d(tx, ty, 607)
            _, _, rname, b_idx = best_cell
            if best_d2 - best_d1 < 0.78:
                # Deep recessed mortar crevice (+ damp moss near lower courses)
                if y >= 33 and gh % 3 == 0:
                    c = rc("moss", 2 if y >= 36 else 1)
                else:
                    c = rc("flagstone", 0 if gh % 3 == 0 else 1)
            else:
                light = -best_dx * 0.62 - best_dy * 0.88
                if light > 1.15:
                    c = rc(rname, b_idx + 1)
                elif light < -1.15:
                    c = rc(rname, max(1, b_idx - 1))
                else:
                    c = rc(rname, b_idx if gh % 4 != 0 else max(1, b_idx - 1))
            cv.px(x, y, c)

    # Megalithic dressed corner fortress blocks on col 0 & col 3
    paint_stone_quoins(
        cv,
        40,
        ramp_hi="flagstone",
        idx_hi=5,
        ramp_mid="flagstone",
        idx_mid=4,
        ramp_sh="flagstone",
        idx_sh=1,
        ramp_joint="flagstone",
        idx_joint=0,
        edge_col=rc("flagstone", 0),
        seed=619,
        alt_ramp="ibushi",
        alt_idx_hi=5,
        alt_idx_mid=4,
    )

    # Col 2 (x=37..42): Heavy battered stone fortress pier + iron tie-plate
    for y in range(40):
        ty = y % 16
        gh = hash2d(39, y, 631)
        cv.px(36, y, step_color(cv.get(36, y), -1))
        cv.px(43, y, step_color(cv.get(43, y), -2))
        if ty in (6, 7) and y >= 6:
            # Wrought-iron wall anchor plate
            cv.px(37, y, rc("flagstone", 4))
            cv.px(38, y, rc("steel", 4 if ty == 6 else 3))
            cv.px(39, y, rc("steel", 5 if ty == 6 else 2))
            cv.px(40, y, rc("steel", 2))
            cv.px(41, y, rc("flagstone", 2))
            cv.px(42, y, rc("flagstone", 0))
        elif ty in (0, 11):
            cv.px(37, y, rc("flagstone", 3))
            cv.px(38, y, rc("flagstone", 2))
            cv.px(39, y, rc("flagstone", 1))
            cv.px(40, y, rc("ibushi", 1))
            cv.px(41, y, rc("flagstone", 0))
            cv.px(42, y, rc("flagstone", 0))
        else:
            cv.px(37, y, rc("flagstone", 5 if ty in (1, 12) else 4))
            cv.px(38, y, rc("ibushi", 5 if gh % 2 == 0 else 4))
            cv.px(39, y, rc("flagstone", 4 if gh % 3 != 0 else 3))
            cv.px(40, y, rc("ibushi", 3))
            cv.px(41, y, rc("flagstone", 1))
            cv.px(42, y, rc("flagstone", 0))

    apply_eave_shadow(cv, rc("flagstone", 0), (-3, -2, -1))

    # Battered moss-flecked fortress foundation plinth
    paint_coursed_plinth(
        cv,
        40,
        ledge_hi=rc("flagstone", 5),
        ledge_mid=rc("ibushi", 4),
        ledge_joint=rc("moss", 2),
        ramp="flagstone",
        idx_top=4,
        idx_mid=2,
        idx_bot=1,
        idx_joint=0,
        edge_col=rc("flagstone", 0),
        base_col=rc("flagstone", 0),
        pilaster_pier=True,
        seed=647,
    )
    for y in range(42, 47):
        for x in range(2, 62):
            if hash2d(x % 16, y, 653) % 7 == 0:
                cv.px(x, y, rc("moss", 2 if y < 45 else 1))
    return cv


# ==============================================================================
# 7. bd-v7-wall-golden-relief (4x3 = 64x48px)
# ==============================================================================
def build_wall_golden_relief() -> Canvas:
    cv = Canvas(64, 48)

    # Ivory-cream dressed stone inlaid with 16x16-periodic gilded relief panels & frieze bands
    for y in range(40):
        ty = y % 16
        for x in range(64):
            tx = x % 16
            sub_x = tx % 8
            gh = hash2d(tx, ty, 709)

            if ty in (0, 1):
                # Gilded horizontal string-frieze band every 16px course
                if ty == 0:
                    c = rc("yellow", 5 if sub_x in (1, 2, 3, 5, 6) else 3)
                else:
                    c = rc("yellow", 3 if sub_x % 2 == 0 else 2)
            elif ty in (2, 15):
                # Crisp ivory ashlar margin above/below relief panel
                c = rc("cream", 6 if ty == 2 else 3)
            elif sub_x in (0, 7):
                # Dressed ivory stone stile between 6px gilded relief coffers
                c = rc("white", 5) if sub_x == 0 else rc("cream", 3)
            elif ty in (3, 14) or sub_x in (1, 6):
                # Recessed gilded frame molding around relief panel
                if ty == 3 or sub_x == 1:
                    c = rc("yellow", 2) if (ty == 3 and sub_x == 6) else rc("yellow", 3)
                else:
                    c = rc("yellow", 5)
            else:
                # Sculpted relief panel field (sub_x=2..5, ty=4..13) with central sun-lozenge boss
                dx = abs(sub_x - 3.5)
                dy = abs(ty - 8.5)
                dist = dx + dy * 0.65
                if dist <= 1.6:
                    c = rc("yellow", 5 if (sub_x <= 3 and ty <= 8) else 4)
                elif dist <= 2.6:
                    c = rc("orange", 4 if sub_x <= 3 else 3)
                else:
                    c = rc("cream", 5 if gh % 3 != 0 else 4)
            cv.px(x, y, c)

    # Gilded corner pilasters on col 0 (x=0..4) & col 3 (x=59..63)
    for y in range(40):
        ty = y % 16
        ring = ty in (0, 1, 15)
        # Left gilded corner pier
        cv.px(0, y, rc("yellow", 0))
        cv.px(1, y, rc("white", 6) if ring else rc("yellow", 5))
        cv.px(2, y, rc("yellow", 5) if ring else rc("yellow", 4))
        cv.px(3, y, rc("yellow", 4) if ring else rc("orange", 3))
        cv.px(4, y, rc("yellow", 2))

        # Right gilded corner pier
        cv.px(63, y, rc("yellow", 0))
        cv.px(59, y, rc("yellow", 4) if ring else rc("yellow", 3))
        cv.px(60, y, rc("yellow", 5) if ring else rc("yellow", 4))
        cv.px(61, y, rc("yellow", 3) if ring else rc("orange", 3))
        cv.px(62, y, rc("yellow", 1))

    # Col 2 (x=37..42): Ornate fluted solid-gold engaged pilaster
    for y in range(40):
        ty = y % 16
        cv.px(36, y, step_color(cv.get(36, y), -1))
        cv.px(43, y, step_color(cv.get(43, y), -2))
        if y in (4, 5) or ty in (0, 15):
            # Sculpted gilded capital / collar ring
            cv.px(37, y, rc("white", 6 if y == 4 or ty == 0 else 5))
            cv.px(38, y, rc("yellow", 5))
            cv.px(39, y, rc("yellow", 5 if y == 4 else 4))
            cv.px(40, y, rc("orange", 4))
            cv.px(41, y, rc("yellow", 2))
            cv.px(42, y, rc("yellow", 1))
        else:
            cv.px(37, y, rc("yellow", 5))
            cv.px(38, y, rc("yellow", 3))
            cv.px(39, y, rc("yellow", 5))
            cv.px(40, y, rc("orange", 3))
            cv.px(41, y, rc("yellow", 2))
            cv.px(42, y, rc("yellow", 1))

    apply_eave_shadow(cv, rc("yellow", 0), (-3, -2, -1))

    paint_coursed_plinth(
        cv,
        40,
        ledge_hi=rc("yellow", 5),
        ledge_mid=rc("yellow", 4),
        ledge_joint=rc("orange", 2),
        ramp="cream",
        idx_top=5,
        idx_mid=4,
        idx_bot=2,
        idx_joint=1,
        edge_col=rc("yellow", 0),
        base_col=rc("yellow", 0),
        pilaster_pier=True,
        seed=733,
    )
    # Gilded base trim line at y=46
    for x in range(1, 63):
        cv.px(x, 46, rc("yellow", 3 if x % 8 < 5 else 2))
    return cv


# ==============================================================================
# 8. bd-v7-wall-sanctuary-marble (4x3 = 64x48px)
# ==============================================================================
def build_wall_sanctuary_marble() -> Canvas:
    cv = Canvas(64, 48)

    # Monumental 8px-tall polished white sanctuary marble ashlar with soft diagonal veining
    for y in range(40):
        ty = y % 16
        course = ty // 8
        cy = ty % 8
        shift = 0 if (course % 2 == 0) else 8
        for x in range(64):
            tx = x % 16
            u = (tx - shift) % 16
            bx = u % 16
            gh = hash2d(tx, ty, 809)

            if cy == 7 or bx == 15:
                # Fine silver-lavender marble joint
                c = rc("coolwhite", 2 if (cy == 7 and bx == 15) else 3)
            elif cy == 0:
                c = rc("white", 6)
            else:
                # Subtle 16px-periodic diagonal marble vein
                vein_d = (tx + ty * 2) % 16
                if vein_d == 5 and gh % 2 == 0:
                    c = rc("coolwhite", 3)
                elif vein_d == 6 and gh % 3 != 0:
                    c = rc("coolwhite", 4)
                elif cy == 6 and bx >= 10:
                    c = rc("white", 4)
                else:
                    c = rc("white", 6 if (cy <= 2 and bx < 8 and gh % 2 == 0) else 5)
            cv.px(x, y, c)

    # Fluted classical white marble corner piers on col 0 (x=0..4) & col 3 (x=59..63)
    for y in range(40):
        ty = y % 16
        ring = ty in (0, 15)
        cv.px(0, y, rc("coolwhite", 0))
        cv.px(1, y, rc("white", 6))
        cv.px(2, y, rc("white", 6) if ring else rc("coolwhite", 3))
        cv.px(3, y, rc("white", 5))
        cv.px(4, y, rc("coolwhite", 2))

        cv.px(63, y, rc("coolwhite", 0))
        cv.px(59, y, rc("coolwhite", 3))
        cv.px(60, y, rc("white", 5))
        cv.px(61, y, rc("white", 5) if ring else rc("coolwhite", 2))
        cv.px(62, y, rc("coolwhite", 1))

    # Col 2 (x=37..42): Classical fluted white marble pilaster with pale-gold astragal ring
    for y in range(40):
        ty = y % 16
        cv.px(36, y, rc("coolwhite", 3))
        cv.px(43, y, rc("coolwhite", 1))
        if y == 4:
            # Sanctuary gold astragal collar under capital
            for dx, g_i in enumerate((5, 5, 4, 4, 3, 2)):
                cv.px(37 + dx, y, rc("yellow", g_i))
        elif y == 5 or ty in (0, 15):
            cv.px(37, y, rc("white", 6))
            cv.px(38, y, rc("white", 6))
            cv.px(39, y, rc("white", 5))
            cv.px(40, y, rc("coolwhite", 4))
            cv.px(41, y, rc("coolwhite", 3))
            cv.px(42, y, rc("coolwhite", 1))
        else:
            cv.px(37, y, rc("white", 6))
            cv.px(38, y, rc("coolwhite", 3))
            cv.px(39, y, rc("white", 6))
            cv.px(40, y, rc("coolwhite", 3))
            cv.px(41, y, rc("white", 4))
            cv.px(42, y, rc("coolwhite", 1))

    apply_eave_shadow(cv, rc("coolwhite", 0), (-3, -2, -1))

    paint_coursed_plinth(
        cv,
        40,
        ledge_hi=rc("white", 6),
        ledge_mid=rc("coolwhite", 5),
        ledge_joint=rc("coolwhite", 3),
        ramp="coolwhite",
        idx_top=4,
        idx_mid=3,
        idx_bot=1,
        idx_joint=0,
        edge_col=rc("coolwhite", 0),
        base_col=rc("concrete", 0),
        pilaster_pier=True,
        seed=827,
    )
    return cv


# ==============================================================================
# 9. bd-v7-wall-imperial-bicolor (4x3 = 64x48px)
# ==============================================================================
def build_wall_imperial_bicolor() -> Canvas:
    cv = Canvas(64, 48)

    # Alternating 4px horizontal courses of polished alabaster-white & obsidian-slate marble
    for y in range(40):
        ty = y % 16
        course = ty // 4  # 0,2 = white marble; 1,3 = dark obsidian marble
        cy = ty % 4
        is_light = (course % 2 == 0)
        shift = 0 if is_light else 4

        for x in range(64):
            tx = x % 16
            col = x // 16
            u = (tx - shift) % 16
            bidx = u // 8
            bx = u % 8
            wraps_seam = (not is_light) and (bidx == 1)
            col_salt = 0 if wraps_seam else col
            gh = hash2d(tx + col_salt * 5, ty, 907)

            if is_light:
                if cy == 3 or bx == 7:
                    c = rc("stone", 2 if cy == 3 else 3)
                elif cy == 0:
                    c = rc("white", 6 if bx < 5 else 5)
                elif cy == 1:
                    c = rc("white", 5 if gh % 3 != 0 else 4)
                else:
                    c = rc("cream", 5 if gh % 2 == 0 else 4)
            else:
                if cy == 3 or bx == 7:
                    c = rc("kuro", 0 if cy == 3 else 1)
                elif cy == 0:
                    c = rc("kuro", 5 if bx < 4 else 4)
                elif cy == 1:
                    c = rc("pavement", 2 if gh % 3 == 0 else 3)
                else:
                    c = rc("kuro", 2 if bx < 5 else 1)
            cv.px(x, y, c)

    # Alternating black-and-white dressed corner quoins
    paint_stone_quoins(
        cv,
        40,
        ramp_hi="white",
        idx_hi=6,
        ramp_mid="white",
        idx_mid=5,
        ramp_sh="stone",
        idx_sh=3,
        ramp_joint="kuro",
        idx_joint=1,
        edge_col=rc("kuro", 0),
        seed=919,
        alt_ramp="kuro",
        alt_idx_hi=5,
        alt_idx_mid=3,
    )

    # Col 2 (x=37..42): Banded imperial engaged pilaster with bronze-gold collar
    for y in range(40):
        ty = y % 16
        course = ty // 4
        cy = ty % 4
        is_light = (course % 2 == 0)
        cv.px(36, y, step_color(cv.get(36, y), -1))
        cv.px(43, y, step_color(cv.get(43, y), -2))
        if y == 4:
            for dx, yi in enumerate((5, 5, 4, 3, 2, 1)):
                cv.px(37 + dx, y, rc("yellow", yi))
        elif cy == 3:
            cv.px(37, y, rc("stone", 3) if is_light else rc("kuro", 2))
            cv.px(38, y, rc("stone", 2) if is_light else rc("kuro", 1))
            cv.px(39, y, rc("stone", 2) if is_light else rc("kuro", 1))
            cv.px(40, y, rc("kuro", 1))
            cv.px(41, y, rc("kuro", 0))
            cv.px(42, y, rc("kuro", 0))
        elif is_light:
            cv.px(37, y, rc("white", 6))
            cv.px(38, y, rc("white", 6 if cy == 0 else 5))
            cv.px(39, y, rc("white", 5))
            cv.px(40, y, rc("cream", 4))
            cv.px(41, y, rc("stone", 3))
            cv.px(42, y, rc("kuro", 1))
        else:
            cv.px(37, y, rc("kuro", 5 if cy == 0 else 4))
            cv.px(38, y, rc("pavement", 4 if cy == 0 else 3))
            cv.px(39, y, rc("kuro", 3))
            cv.px(40, y, rc("kuro", 2))
            cv.px(41, y, rc("kuro", 1))
            cv.px(42, y, rc("kuro", 0))

    apply_eave_shadow(cv, rc("kuro", 0), (-3, -2, -1))

    paint_coursed_plinth(
        cv,
        40,
        ledge_hi=rc("white", 6),
        ledge_mid=rc("white", 5),
        ledge_joint=rc("stone", 3),
        ramp="kuro",
        idx_top=4,
        idx_mid=3,
        idx_bot=1,
        idx_joint=0,
        edge_col=rc("kuro", 0),
        base_col=rc("kuro", 0),
        pilaster_pier=True,
        seed=937,
    )
    return cv


# ==============================================================================
# 10. bd-v7-wall-glass-atelier (4x2 = 64x32px)
# ==============================================================================
def build_wall_glass_atelier() -> Canvas:
    cv = Canvas(64, 32)

    # y=0..1: Cast-bronze & verdigris eave cornice rail
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            cv.px(x, 0, rc("cha", 0))
            cv.px(x, 1, rc("cha", 0))
        else:
            cv.px(x, 0, rc("midori", 4) if tx % 8 in (2, 3) else rc("cha", 2))
            cv.px(x, 1, rc("yellow", 4) if tx % 8 == 3 else rc("cha", 4))

    # y=2..22: Tall bronze-framed conservatory glass panes + sky glints + lush indoor foliage
    for y in range(2, 23):
        for x in range(64):
            tx = x % 16
            sub_x = tx % 8
            gh = hash2d(tx, y, 1009)

            # Luminous sky-to-botanical glass gradient
            if y < 7:
                gcol = rc("glass", 4 if gh % 3 != 0 else 3)
            elif y < 12:
                gcol = rc("glass", 5 if gh % 2 == 0 else 4)
            elif y < 17:
                gcol = rc("teal", 4 if gh % 2 == 0 else 3)
            else:
                gcol = rc("teal", 3 if gh % 3 != 0 else 2)

            # Lush interior botanical fronds & warm golden atelier glow behind glass (16px-periodic)
            frond_a = ((tx - 3) ** 2) // 4 + max(0, 12 - y)
            frond_b = ((tx - 11) ** 2) // 4 + max(0, 10 - y)
            wrap_leaf = (tx in (1, 14)) and y >= 13 and ((tx + y) % 2 == 0)

            if y >= 14 and (frond_a <= 4 or frond_b <= 5 or wrap_leaf):
                if (tx == 3 and y == 15) or (tx == 11 and y == 14):
                    gcol = rc("foliage", 6)
                elif y < 18:
                    gcol = rc("foliage", 5 if (tx + y) % 2 == 0 else 4)
                else:
                    gcol = rc("foliage", 3 if gh % 2 == 0 else 2)
            elif y >= 9 and (frond_a <= 3 or frond_b <= 3):
                gcol = rc("midori", 5 if sub_x in (2, 3, 4) else 4)

            # Crisp diagonal sky reflection streaks across glass panes
            d1 = (tx + y) % 16
            d2 = (tx + y - 5) % 16
            if d1 == 4 and 4 <= y <= 20:
                gcol = rc("coolwhite", 5 if y < 14 else 4)
            elif d1 == 5 and 4 <= y <= 20:
                gcol = rc("glass", 6 if y < 15 else 5)
            elif d2 == 11 and 5 <= y <= 17:
                gcol = rc("glass", 6)

            # Arched bronze transom tracery at top of each 8px sub-bay (y=2..4)
            if y == 2:
                gcol = rc("cha", 5 if sub_x in (2, 3, 4) else 3)
            elif y == 3 and sub_x in (1, 6):
                gcol = rc("cha", 4 if sub_x == 1 else 2)
            elif y == 4 and sub_x in (1, 6):
                gcol = rc("cha", 3)

            # Horizontal bronze transom muntins at y=11 and y=17, sill bed at y=22
            if y == 11:
                gcol = rc("yellow", 4) if sub_x in (2, 3) else rc("cha", 4)
            elif y == 17:
                gcol = rc("cha", 4 if sub_x < 4 else 3)
            elif y == 22:
                gcol = rc("cha", 1)

            # Vertical 2px bronze muntin bar at sub_x in (0, 7) (seamless across x=15->16!)
            if sub_x in (0, 7):
                if y in (6, 11, 17):
                    gcol = rc("yellow", 4 if sub_x == 0 else 3)
                else:
                    gcol = rc("cha", 5 if sub_x == 0 else 2)

            cv.px(x, y, gcol)

    # Ornate stone-and-bronze dado kickplate plinth (y=23..30) + grounded base (y=31)
    for x in range(64):
        tx = x % 16
        sub_x = tx % 8
        cv.px(x, 23, rc("yellow", 5 if sub_x in (1, 2, 3) else 4))
        cv.px(x, 24, rc("cha", 3 if sub_x != 7 else 1))
        for y in range(25, 31):
            if sub_x in (0, 7) or y in (25, 30):
                c = rc("cha", 4 if (sub_x == 0 or y == 25) else 2)
            elif sub_x in (1, 6) or y == 29:
                c = rc("cream", 4 if sub_x == 1 else 3)
            else:
                # Recessed bronze-and-verdigris relief kickplate coffer
                c = rc("midori", 3 if (y == 26 and sub_x in (2, 3)) else 2)
            cv.px(x, y, c)
        cv.px(x, 31, rc("cha", 0))

    # Left & right heavy cast-bronze corner piers (x=0..3 and x=60..63)
    for y in range(31):
        rivet = y in (5, 11, 17, 26)
        cv.px(0, y, rc("cha", 0))
        cv.px(1, y, rc("yellow", 5) if rivet else rc("cha", 6))
        cv.px(2, y, rc("midori", 4) if y in (8, 14, 20) else rc("cha", 4))
        cv.px(3, y, rc("cha", 2))

        cv.px(63, y, rc("cha", 0))
        cv.px(60, y, rc("cha", 5) if rivet else rc("cha", 4))
        cv.px(61, y, rc("midori", 3) if y in (8, 14, 20) else rc("cha", 3))
        cv.px(62, y, rc("cha", 1))

    # Col 2 (x=38..41): Interior ornate cast-bronze mullion pilaster + capital + stepped plinth
    for y in range(0, 31):
        rivet = y in (5, 11, 17)
        if y <= 1:
            cv.px(37, y, rc("cha", 4))
            cv.px(38, y, rc("yellow", 5 if y == 1 else 4))
            cv.px(39, y, rc("yellow", 4))
            cv.px(40, y, rc("midori", 4 if y == 0 else 3))
            cv.px(41, y, rc("cha", 2))
            cv.px(42, y, rc("cha", 1))
        elif y >= 23:
            cv.px(37, y, rc("yellow", 5 if y == 23 else 4))
            cv.px(38, y, rc("cha", 5))
            cv.px(39, y, rc("midori", 4 if y in (26, 27) else 3))
            cv.px(40, y, rc("cha", 3))
            cv.px(41, y, rc("cha", 2))
            cv.px(42, y, rc("cha", 1))
        else:
            cv.px(38, y, rc("yellow", 5) if rivet else rc("cha", 6))
            cv.px(39, y, rc("yellow", 4) if rivet else rc("cha", 5))
            cv.px(40, y, rc("midori", 3) if y % 6 == 3 else rc("cha", 3))
            cv.px(41, y, rc("cha", 1))

    return cv


# ==============================================================================
# 11. bd-v7-band-jetty-oak (3x1 = 48x16px, 100% opaque)
# ==============================================================================
def build_band_jetty_oak() -> Canvas:
    cv = Canvas(48, 16)

    # y=0..2: Sunlit overhanging 2nd-story oak sill beam
    for x in range(48):
        bx = x % 8
        gh = hash2d(x % 16, 1, 1103)
        if x in (0, 47):
            for y in range(3):
                cv.px(x, y, rc("darkwood", 0))
        else:
            cv.px(x, 0, rc("cedar", 5 if bx == 3 else 4) if gh % 2 == 0 else rc("wood", 5))
            cv.px(x, 1, rc("wood", 4 if gh % 2 == 0 else 3))
            cv.px(x, 2, rc("darkwood", 3 if bx in (2, 3, 4) else 2))

    # y=3..9: Carved oak corbel brackets every 8px + recessed shadowed plaster soffit coffers
    for y in range(3, 10):
        for x in range(48):
            if x in (0, 47):
                cv.px(x, y, rc("darkwood", 0))
                continue
            if x in (1, 2):
                cv.px(x, y, rc("cedar", 4) if (x == 1 and y in (4, 5)) else rc("wood", 3 if x == 1 else 2))
                continue
            if x in (45, 46):
                cv.px(x, y, rc("wood", 3 if x == 45 and y < 6 else 2) if x == 45 else rc("darkwood", 1))
                continue

            bx = x % 8
            gh = hash2d(x % 16, y, 1117)
            if bx in (2, 3, 4):
                if y in (4, 5):
                    c = rc("cedar", 4) if bx == 2 else (rc("wood", 4) if bx == 3 else rc("darkwood", 3))
                elif y in (7, 8):
                    c = rc("wood", 4) if bx == 2 else (rc("wood", 3) if bx == 3 else rc("darkwood", 2))
                else:
                    c = rc("wood", 3) if bx == 2 else (rc("darkwood", 2) if bx == 3 else rc("darkwood", 1))
            else:
                if y == 3 or bx == 5:
                    c = rc("darkwood", 0 if y < 6 else 1)
                elif y == 9:
                    c = rc("stone", 1)
                else:
                    c = rc("cream", 3 if (bx in (6, 7) and y in (5, 6)) else 2) if gh % 3 != 0 else rc("stone", 2)
            cv.px(x, y, c)

    # y=10..12: Molded lower oak fascia rail
    for x in range(48):
        bx = x % 8
        if x in (0, 47):
            for y in range(10, 13):
                cv.px(x, y, rc("darkwood", 0))
        else:
            cv.px(x, 10, rc("cedar", 4 if bx in (2, 3) else 3))
            cv.px(x, 11, rc("wood", 3 if bx < 5 else 2))
            cv.px(x, 12, rc("darkwood", 1))

    # y=13..15: Deep warm overhang cast shadow onto lower wall
    for y in range(13, 16):
        for x in range(48):
            if x in (0, 47):
                cv.px(x, y, rc("ink", 0))
                continue
            bx = x % 8
            if y == 13:
                cv.px(x, y, rc("ink", 0 if bx in (2, 3, 4, 5) else 1))
            elif y == 14:
                cv.px(x, y, rc("stone", 0 if bx in (3, 4, 5) else 1))
            else:
                cv.px(x, y, rc("ink", 1) if bx in (3, 4) else rc("stone", 1))

    return cv


# ==============================================================================
# 12. bd-v7-band-stone-cornice (3x1 = 48x16px, 100% opaque)
# ==============================================================================
def build_band_stone_cornice() -> Canvas:
    cv = Canvas(48, 16)

    # y=0..4: 3/4 sunlit carved limestone top ledge + corona catchlight
    for x in range(48):
        tx = x % 8
        if x in (0, 47):
            for y in range(5):
                cv.px(x, y, rc("stone", 0))
            continue
        cv.px(x, 0, rc("stone", 3 if tx == 7 else 5))
        cv.px(x, 1, rc("white", 6) if x < 44 and tx < 6 else rc("cream", 5))
        cv.px(x, 2, rc("cream", 5 if tx != 7 else 3))
        cv.px(x, 3, rc("white", 6) if x < 45 else rc("cream", 5))
        cv.px(x, 4, rc("stone", 3 if tx != 7 else 2))

    # y=5..9: Carved classical dentil / modillion block frieze (4px-periodic)
    for y in range(5, 10):
        for x in range(48):
            if x in (0, 47):
                cv.px(x, y, rc("stone", 0))
                continue
            if x in (1, 2, 3):
                # Left mitered corner return block
                c = rc("white", 6) if (x == 1 and y < 8) else rc("cream", 5 if y < 8 else 3)
                cv.px(x, y, c)
                continue
            if x in (44, 45, 46):
                # Right shaded mitered corner return block
                c = rc("cream", 4) if (x == 44 and y < 8) else rc("stone", 4 if x < 46 else 2)
                cv.px(x, y, c)
                continue

            dx = x % 4  # 1,2 = carved projecting dentil; 3 = shaded side; 0 = deep pocket
            if y == 5:
                c = rc("stone", 1 if dx == 0 else 2)
            elif y == 9:
                c = rc("stone", 2 if dx in (1, 2) else 1)
            elif dx == 1:
                c = rc("white", 6 if y == 6 else 5)
            elif dx == 2:
                c = rc("cream", 5 if y == 6 else 4)
            elif dx == 3:
                c = rc("stone", 3 if y == 6 else 2)
            else:
                c = rc("stone", 1)
            cv.px(x, y, c)

    # y=10..12: Lower torus bed-molding rail
    for x in range(48):
        tx = x % 8
        if x in (0, 47):
            for y in range(10, 13):
                cv.px(x, y, rc("stone", 0))
        else:
            cv.px(x, 10, rc("cream", 6 if tx < 5 else 5))
            cv.px(x, 11, rc("stone", 4 if x < 45 else 3))
            cv.px(x, 12, rc("stone", 2))

    # y=13..15: Cast cornice shadow onto lower wall
    for y in range(13, 16):
        for x in range(48):
            if x in (0, 47):
                cv.px(x, y, rc("stone", 0))
            elif y == 13:
                cv.px(x, y, rc("stone", 0 if x % 4 in (2, 3) else 1))
            elif y == 14:
                cv.px(x, y, rc("stone", 1))
            else:
                cv.px(x, y, rc("pavement", 1 if x % 2 == 0 else 2))

    return cv


# ==============================================================================
# 13. bd-v7-parapet-crenel-dark (3x1 = 48x16px, top embrasures transparent!)
# ==============================================================================
def build_parapet_crenel_dark() -> Canvas:
    cv = Canvas(48, 16)

    # Merlon x-spans:
    #   col 0: [0..12] (13px corner merlon), [13..15] (3px half-embrasure)
    #   col 1: [16..18] (3px half-embrasure), [19..28] (10px mid merlon), [29..31] (3px half-embrasure)
    #   col 2: [32..34] (3px half-embrasure), [35..47] (13px corner merlon)
    # Tiling [0, 1, 1, ..., 2] produces exact 6px transparent embrasures between every merlon!
    merlons = ((0, 12), (19, 28), (35, 47))

    def in_merlon(x: int) -> tuple[bool, int, int]:
        for xa, xb in merlons:
            if xa <= x <= xb:
                return True, xa, xb
        return False, -1, -1

    # Bottom 10px (y=6..15): 100% opaque dark castle stone parapet
    for y in range(6, 16):
        for x in range(48):
            is_m, xa, xb = in_merlon(x)
            gh = hash2d(x % 16, y, 1301)

            if x in (0, 47):
                cv.px(x, y, rc("kuro", 0))
                continue

            if not is_m and y <= 8:
                # 3/4 horizontal top bevel stone sill inside crenel embrasures!
                if y == 6:
                    cv.px(x, y, rc("kuro", 1))
                elif y == 7:
                    cv.px(x, y, rc("kawara", 5))
                else:
                    cv.px(x, y, rc("kawara", 6))
                continue

            if y == 13:
                # Projecting machicolation corbel lip
                cv.px(x, y, rc("kawara", 4 if (x % 4 in (1, 2)) else 2))
            elif y in (14, 15):
                cv.px(x, y, rc("kuro", 0 if y == 14 else 1))
            elif y in (9, 12):
                cv.px(x, y, rc("pavement", 1 if (x + y) % 8 == 0 else 2))
            else:
                # Coursed dark violet-slate parapet body
                bx = (x + (4 if y >= 10 else 0)) % 8
                if bx == 7:
                    cv.px(x, y, rc("kuro", 1))
                elif is_m and y <= 8 and x == (xa + xb) // 2:
                    # Narrow recessed arrow-slit base inside merlon
                    cv.px(x, y, rc("ink", 0))
                else:
                    cv.px(x, y, rc("kawara", 4 if (y in (6, 10) and bx < 5) else 3) if gh % 2 == 0 else rc("kuro", 3))

    # Top 6px (y=0..5): Merlons (embrasures stay TRANSPARENT!)
    for xa, xb in merlons:
        mid_x = (xa + xb) // 2
        for y in range(0, 6):
            for x in range(xa, xb + 1):
                if x in (xa, xb) or y == 0:
                    if y == 0:
                        cv.px(x, y, rc("kuro", 0))
                    elif x == xa:
                        cv.px(x, y, rc("kuro", 0) if xa == 0 else rc("kuro", 1))
                    else:
                        cv.px(x, y, rc("kuro", 0))
                elif y == 1:
                    # Bright 3/4 horizontal merlon coping top plane
                    cv.px(x, y, rc("kawara", 6 if x < xb - 2 else 5))
                elif y == 2:
                    # Crisp front coping catchlight
                    cv.px(x, y, rc("pavement", 6 if x < mid_x + 2 else 5))
                elif y == 3:
                    # Under-coping shadow step
                    cv.px(x, y, rc("kuro", 2 if x < xb - 2 else 1))
                else:
                    # Vertical merlon stone face (y=4..5) + narrow central arrow loop
                    if x == mid_x and y == 5:
                        cv.px(x, y, rc("ink", 0))
                    elif x == xa + 1:
                        cv.px(x, y, rc("kawara", 5))
                    elif x >= xb - 2:
                        cv.px(x, y, rc("kuro", 2))
                    else:
                        cv.px(x, y, rc("kawara", 4 if y == 4 else 3))

    return cv


# ==============================================================================
# 14. bd-v7-parapet-balustrade-white (3x1 = 48x16px, open slots between balusters!)
# ==============================================================================
def build_parapet_balustrade_white() -> Canvas:
    cv = Canvas(48, 16)

    def is_pier(x: int) -> bool:
        return x <= 6 or x >= 41

    # y=0..1: Corner pier sculpted marble finials (x=1..5 and x=42..46); mid sky stays TRANSPARENT
    for px0 in (0, 41):
        for x in range(px0 + 1, px0 + 6):
            cv.px(x, 0, rc("coolwhite", 1) if x in (px0 + 1, px0 + 5) else rc("white", 6))
        for x in range(px0, px0 + 7):
            if x in (px0, px0 + 6):
                cv.px(x, 1, rc("coolwhite", 0))
            elif x == px0 + 1:
                cv.px(x, 1, rc("white", 6))
            elif x <= px0 + 4:
                cv.px(x, 1, rc("white", 5))
            else:
                cv.px(x, 1, rc("coolwhite", 2))

    # y=2..4: Continuous 3/4 sunlit white marble top handrail + pier caps
    for x in range(48):
        if x in (0, 47):
            for y in range(2, 5):
                cv.px(x, y, rc("coolwhite", 0))
            continue
        cv.px(x, 2, rc("coolwhite", 1) if not is_pier(x) else rc("white", 6 if x % 8 < 5 else 4))
        cv.px(x, 3, rc("white", 6 if x % 8 != 7 else 5))
        cv.px(x, 4, rc("white", 5 if x < 44 else 4))

    # y=5..11: Corner marble pedestals (x=0..6, 41..47) + 4px-periodic turned vase balusters (x=7..40)
    for y in range(5, 12):
        # Left corner pedestal (x=0..6)
        cv.px(0, y, rc("coolwhite", 0))
        cv.px(1, y, rc("white", 6))
        for x in range(2, 5):
            if y in (5, 11):
                cv.px(x, y, rc("white", 5))
            else:
                cv.px(x, y, rc("coolwhite", 4 if (x == 2 or y == 6) else 3))
        cv.px(5, y, rc("coolwhite", 2))
        cv.px(6, y, rc("coolwhite", 1))

        # Right corner pedestal (x=41..47)
        cv.px(41, y, rc("coolwhite", 2))
        cv.px(42, y, rc("white", 5))
        for x in range(43, 46):
            if y in (5, 11):
                cv.px(x, y, rc("white", 4))
            else:
                cv.px(x, y, rc("coolwhite", 3 if x == 43 else 2))
        cv.px(46, y, rc("coolwhite", 1))
        cv.px(47, y, rc("coolwhite", 0))

        # Mid balusters across x=7..40 (exact x % 4 phase across col0->col1->col2!)
        for x in range(7, 41):
            m = x % 4  # 0 = open slot; 1 = sunlit left; 2 = center belly; 3 = shaded right
            if y == 5:
                cv.px(x, y, rc("coolwhite", 1) if m == 0 else rc("white", 5 if m < 3 else 3))
            elif y == 11:
                cv.px(x, y, rc("coolwhite", 2) if m == 0 else rc("white", 6 if m == 1 else (4 if m == 2 else 2)))
            elif y in (6, 10):
                # Narrow turned baluster neck (m in (0, 3) stays TRANSPARENT!)
                if m == 1:
                    cv.px(x, y, rc("white", 6 if y == 6 else 5))
                elif m == 2:
                    cv.px(x, y, rc("coolwhite", 1))
            elif y == 7:
                # Upper shoulder (m == 0 stays TRANSPARENT!)
                if m == 1:
                    cv.px(x, y, rc("white", 6))
                elif m == 2:
                    cv.px(x, y, rc("white", 4))
                elif m == 3:
                    cv.px(x, y, rc("coolwhite", 1))
            else:
                # Swelling vase belly at y=8..9 (m == 0 stays TRANSPARENT!)
                if m == 1:
                    cv.px(x, y, rc("white", 6))
                elif m == 2:
                    cv.px(x, y, rc("white", 5))
                elif m == 3:
                    cv.px(x, y, rc("coolwhite", 1 if y == 8 else 0))

    # y=12..15: Solid 100% opaque lower marble plinth cornice
    for x in range(48):
        if x in (0, 47):
            for y in range(12, 16):
                cv.px(x, y, rc("coolwhite", 0))
            continue
        cv.px(x, 12, rc("white", 6 if x % 8 != 7 else 5))
        cv.px(x, 13, rc("white", 5 if x < 44 else 4))
        cv.px(x, 14, rc("coolwhite", 3 if x % 4 != 3 else 2))
        cv.px(x, 15, rc("coolwhite", 0 if x % 2 == 0 else 1))

    return cv


# ==============================================================================
# 15. bd-v7-arcade-stone (4x2 = 64x32px, 100% opaque)
# ==============================================================================
def _paint_stone_arch_bay(
    cv: Canvas,
    x_open_a: int,
    x_open_b: int,
) -> None:
    """Carve a recessed stone archway with radiating voussoirs, keystone & deep vaulted walkway."""
    cx = (x_open_a + x_open_b) / 2.0
    rx_in = (x_open_b - x_open_a + 1) / 2.0
    cy = 14.0
    ry_in = 8.0
    rx_out = rx_in + 2.0
    ry_out = ry_in + 2.5

    for y in range(4, 31):
        for x in range(max(1, x_open_a - 2), min(cv.w - 2, x_open_b + 3)):
            if x_open_a <= x <= x_open_b and y >= 14:
                in_open = True
            elif y <= 14:
                d_in = ((x - cx) / rx_in) ** 2 + ((y - cy) / ry_in) ** 2
                in_open = d_in < 1.0
            else:
                in_open = False

            if in_open:
                if y >= 27:
                    diag_lit = (x - x_open_a) > (30 - y) + 2
                    if y == 27:
                        cv.px(x, y, rc("pavement", 0))
                    elif diag_lit:
                        cv.px(x, y, rc("pavement", 3 if (x + y) % 4 != 0 else 2))
                    else:
                        cv.px(x, y, rc("pavement", 1 if y == 28 else 2))
                else:
                    # Crisp sunlit right-inner arch soffit thickness + deep vaulted interior
                    if x == x_open_b and y >= 14:
                        cv.px(x, y, rc("stone", 2))
                    elif x in (x_open_a, x_open_a + 1) or y <= 9:
                        cv.px(x, y, rc("ink", 0))
                    elif y % 4 == 3 or (x + (4 if (y // 4) % 2 else 0)) % 8 == 7:
                        cv.px(x, y, rc("ink", 1))
                    else:
                        cv.px(x, y, rc("pavement", 1 if y > 18 else 0))
            elif y <= 13:
                d_out = ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
                if d_out <= 1.0:
                    ang = math.atan2(cy - y, x - cx)
                    sector = int(round(ang / (math.pi / 7.0)))
                    if abs(x - cx) <= 1.1 and y <= cy - ry_in + 1.5:
                        cv.px(x, y, rc("white", 6) if x <= cx else rc("cream", 5))
                    elif sector % 2 == 0:
                        cv.px(x, y, rc("cream", 6 if x < cx else 4))
                    else:
                        cv.px(x, y, rc("stone", 5 if x < cx else 3))


def build_arcade_stone() -> Canvas:
    cv = Canvas(64, 32)

    # Base warm limestone ashlar across full 64x32 spandrels & piers
    for y in range(31):
        course = y // 4
        cy = y % 4
        shift = 0 if course % 2 == 0 else 4
        for x in range(64):
            tx = x % 16
            u = (tx - shift) % 16
            bx = u % 8
            if cy == 3 or bx == 7:
                cv.px(x, y, rc("stone", 2))
            elif cy == 0:
                cv.px(x, y, rc("cream", 5 if bx < 5 else 4))
            else:
                cv.px(x, y, rc("stone", 5 if cy == 1 else 4))

    # Molded upper impost/cornice band at y=0..3
    for x in range(64):
        tx = x % 8
        cv.px(x, 0, rc("stone", 3 if tx == 7 else 5))
        cv.px(x, 1, rc("white", 6 if tx < 6 else 5))
        cv.px(x, 2, rc("cream", 4))
        cv.px(x, 3, rc("stone", 2))

    # Carve arch openings:
    #   col 0 (x=0..15):  pier x=0..3, arch opening x=4..13, half-column x=14..15
    #   col 1 (x=16..31): half-column x=16..17, arch opening x=18..29, half-column x=30..31
    #   col 3 (x=48..63): half-column x=48..49, arch opening x=50..59, pier x=60..63
    _paint_stone_arch_bay(cv, 4, 13)
    _paint_stone_arch_bay(cv, 18, 29)
    _paint_stone_arch_bay(cv, 50, 59)

    # Universal 4px arcade columns spanning tile seams (14..15 | 16..17, 30..31 | 32..33, 46..47 | 48..49)
    # with 6px wide molded impost capitals (y=13..14) & plinth bases (y=28..30)
    left_halves = (14, 30, 46)
    right_halves = (16, 32, 48)
    for lx in left_halves:
        cv.px(lx - 1, 13, rc("white", 6))
        cv.px(lx - 1, 14, rc("stone", 4))
        cv.px(lx - 1, 28, rc("cream", 5))
        cv.px(lx - 1, 29, rc("stone", 4))
        cv.px(lx - 1, 30, rc("stone", 3))
        for y in range(13, 31):
            if y in (13, 14):
                cv.px(lx, y, rc("white", 6 if y == 13 else 5))
                cv.px(lx + 1, y, rc("cream", 5 if y == 13 else 4))
            elif y in (28, 29, 30):
                cv.px(lx, y, rc("cream", 5 if y == 28 else 4))
                cv.px(lx + 1, y, rc("stone", 4 if y < 30 else 3))
            else:
                cv.px(lx, y, rc("cream", 6))
                cv.px(lx + 1, y, rc("cream", 5))

    for rx_p in right_halves:
        cv.px(rx_p + 2, 13, rc("stone", 3))
        cv.px(rx_p + 2, 14, rc("stone", 1))
        cv.px(rx_p + 2, 28, rc("stone", 3))
        cv.px(rx_p + 2, 29, rc("stone", 2))
        cv.px(rx_p + 2, 30, rc("stone", 1))
        for y in range(13, 31):
            if y in (13, 14):
                cv.px(rx_p, y, rc("stone", 4))
                cv.px(rx_p + 1, y, rc("stone", 2))
            elif y in (28, 29, 30):
                cv.px(rx_p, y, rc("stone", 3))
                cv.px(rx_p + 1, y, rc("stone", 2 if y == 28 else 1))
            else:
                cv.px(rx_p, y, rc("stone", 4))
                cv.px(rx_p + 1, y, rc("stone", 2))

    # Col 2 (x=32..47): Coursed limestone buttress bay with central projecting pilaster (x=38..41)
    # seamlessly continuing into upper-story wall col 2 pilaster!
    for y in range(4, 28):
        cy = y % 4
        for x in range(34, 46):
            if cy == 3 or x in (37, 42):
                cv.px(x, y, rc("stone", 2))
            elif cy == 0:
                cv.px(x, y, rc("cream", 5 if x < 42 else 4))
            else:
                cv.px(x, y, rc("stone", 4 if cy == 1 else 3))
    for x in range(32, 48):
        cv.px(x, 28, rc("cream", 5 if x < 41 else 4))
        cv.px(x, 29, rc("stone", 4 if x < 41 else 3))
        cv.px(x, 30, rc("stone", 2 if x < 41 else 1))

    for y in range(4, 31):
        if y in (4, 5, 13, 14, 28):
            cv.px(37, y, rc("stone", 3))
            cv.px(38, y, rc("white", 6))
            cv.px(39, y, rc("cream", 6))
            cv.px(40, y, rc("cream", 4))
            cv.px(41, y, rc("stone", 3))
            cv.px(42, y, rc("stone", 1))
        else:
            cv.px(37, y, rc("stone", 3))
            cv.px(38, y, rc("cream", 6))
            cv.px(39, y, rc("cream", 5))
            cv.px(40, y, rc("stone", 4))
            cv.px(41, y, rc("stone", 2))
            cv.px(42, y, rc("stone", 1))

    # Left & right outer building corner piers (x=0..3 and x=60..63) + imposts
    paint_stone_quoins(
        cv,
        31,
        ramp_hi="cream",
        idx_hi=6,
        ramp_mid="cream",
        idx_mid=5,
        ramp_sh="stone",
        idx_sh=2,
        ramp_joint="stone",
        idx_joint=2,
        edge_col=rc("stone", 0),
        seed=1511,
        alt_ramp="stone",
        alt_idx_hi=6,
        alt_idx_mid=4,
    )
    cv.px(4, 13, rc("stone", 3))
    cv.px(4, 14, rc("stone", 1))
    cv.px(59, 13, rc("white", 6))
    cv.px(59, 14, rc("stone", 4))

    for x in range(64):
        cv.px(x, 31, rc("ink", 0))
    return cv


# ==============================================================================
# 16. bd-v7-arcade-timber (4x2 = 64x32px, 100% opaque)
# ==============================================================================
def _paint_timber_porch_bay(cv: Canvas, x_open_a: int, x_open_b: int) -> None:
    """Paint a shaded timber market/inn porch bay with diagonal oak knee-braces & plank deck."""
    for y in range(4, 31):
        for x in range(x_open_a, x_open_b + 1):
            if y >= 27:
                # Timber/flagstone porch floor
                lit = (x - x_open_a) > (30 - y) + 1
                if y == 27:
                    cv.px(x, y, rc("darkwood", 0))
                elif lit:
                    cv.px(x, y, rc("wood", 3 if (x % 4 != 0) else 2))
                else:
                    cv.px(x, y, rc("darkwood", 2 if y == 29 else 1))
            else:
                # Deep shaded porch ceiling soffit & warm shadowed plaster back wall
                if y <= 6 or x == x_open_a:
                    cv.px(x, y, rc("darkwood", 0))
                elif y % 6 == 0:
                    cv.px(x, y, rc("darkwood", 1))
                else:
                    cv.px(x, y, rc("ink", 1 if y < 16 else 2))

    # Diagonal carved oak knee-braces at top-left & top-right of porch bay (y=4..8)
    for dy in range(5):
        y = 4 + dy
        span = 4 - dy
        # Left knee-brace
        for dx in range(span + 1):
            px_x = x_open_a + dx
            if dx == span:
                cv.px(px_x, y, rc("cedar", 4 if dy < 3 else 3))
            elif dx == span - 1:
                cv.px(px_x, y, rc("wood", 4))
            else:
                cv.px(px_x, y, rc("darkwood", 2))
        # Right knee-brace
        for dx in range(span + 1):
            px_x = x_open_b - dx
            if dx == span:
                cv.px(px_x, y, rc("wood", 4 if dy < 3 else 3))
            elif dx == span - 1:
                cv.px(px_x, y, rc("darkwood", 3))
            else:
                cv.px(px_x, y, rc("darkwood", 1))


def build_arcade_timber() -> Canvas:
    cv = Canvas(64, 32)

    # Warm plaster & timber base for col 2 & edges
    for y in range(31):
        for x in range(64):
            cv.px(x, y, rc("cream", 4 if (x + y) % 3 != 0 else 3))

    # y=0..3: Heavy horizontal oak bressummer header beam with cedar pegs
    for x in range(64):
        tx = x % 8
        if x in (0, 63):
            for y in range(4):
                cv.px(x, y, rc("darkwood", 0))
            continue
        cv.px(x, 0, rc("cedar", 4 if tx != 7 else 3))
        cv.px(x, 1, rc("cedar", 5) if tx in (2, 6) else rc("wood", 4))
        cv.px(x, 2, rc("wood", 3 if tx < 6 else 2))
        cv.px(x, 3, rc("darkwood", 1))

    # Carve porch openings in col 0 (4..13), col 1 (18..29), col 3 (50..59)
    _paint_timber_porch_bay(cv, 4, 13)
    _paint_timber_porch_bay(cv, 18, 29)
    _paint_timber_porch_bay(cv, 50, 59)

    # Universal 4px squared oak posts across tile boundaries (14..15 | 16..17, 30..31 | 32..33, 46..47 | 48..49)
    for lx in (14, 30, 46):
        for y in range(4, 31):
            if y >= 26:
                # Dressed stone post-base plinth block
                cv.px(lx, y, rc("stone", 5 if y == 26 else 4))
                cv.px(lx + 1, y, rc("stone", 4 if y == 26 else 3))
            else:
                peg = y in (6, 15)
                cv.px(lx, y, rc("cedar", 5 if peg else 4))
                cv.px(lx + 1, y, rc("cedar", 5) if peg else rc("wood", 4))

    for rx_p in (16, 32, 48):
        for y in range(4, 31):
            if y >= 26:
                cv.px(rx_p, y, rc("stone", 3))
                cv.px(rx_p + 1, y, rc("stone", 1))
            else:
                cv.px(rx_p, y, rc("wood", 3))
                cv.px(rx_p + 1, y, rc("darkwood", 1))

    # Col 2 (x=32..47): Shaded porch bay divided by heavy central squared oak post (x=38..41)
    # so col 2 aligns 1:1 with upper-story timber stud while keeping continuous porch depth!
    _paint_timber_porch_bay(cv, 34, 45)
    for y in range(4, 31):
        if y >= 26:
            cv.px(37, y, rc("stone", 3))
            cv.px(38, y, rc("stone", 5 if y == 26 else 4))
            cv.px(39, y, rc("stone", 4 if y == 26 else 3))
            cv.px(40, y, rc("stone", 3 if y == 26 else 2))
            cv.px(41, y, rc("stone", 1))
            cv.px(42, y, rc("darkwood", 0))
        else:
            peg = y in (6, 18)
            ring = y in (11, 12)
            cv.px(37, y, rc("darkwood", 1))
            cv.px(38, y, rc("cedar", 5 if peg else 4))
            if ring:
                cv.px(39, y, rc("steel", 4 if y == 11 else 2))
                cv.px(40, y, rc("steel", 2 if y == 11 else 4))
            else:
                cv.px(39, y, rc("wood", 4))
                cv.px(40, y, rc("wood", 3))
            cv.px(41, y, rc("darkwood", 1))
            cv.px(42, y, rc("darkwood", 0))

    # Left & right outer corner oak posts (x=0..3 and x=60..63) + stone bases
    for y in range(4, 31):
        peg = y in (6, 16)
        cv.px(0, y, rc("darkwood", 0))
        cv.px(63, y, rc("darkwood", 0))
        if y >= 26:
            cv.px(1, y, rc("stone", 5 if y == 26 else 4))
            cv.px(2, y, rc("stone", 4 if y == 26 else 3))
            cv.px(3, y, rc("stone", 2))
            cv.px(60, y, rc("stone", 4 if y == 26 else 3))
            cv.px(61, y, rc("stone", 3 if y == 26 else 2))
            cv.px(62, y, rc("stone", 1))
        else:
            cv.px(1, y, rc("cedar", 5 if peg else 4))
            cv.px(2, y, rc("wood", 4))
            cv.px(3, y, rc("darkwood", 2))
            cv.px(60, y, rc("wood", 4))
            cv.px(61, y, rc("cedar", 5) if peg else rc("wood", 3))
            cv.px(62, y, rc("darkwood", 1))

    for x in range(64):
        cv.px(x, 31, rc("darkwood", 0))
    return cv


# ==============================================================================
# Verification & Main Runner
# ==============================================================================
def assert_fully_opaque(cv: Canvas, piece_id: str) -> None:
    for y in range(cv.h):
        for x in range(cv.w):
            r, g, b, a = cv.get(x, y)
            if a != 255:
                raise AssertionError(f"{piece_id}: pixel ({x},{y}) expected alpha=255, got {a}")
            if (r, g, b) == (0, 0, 0):
                raise AssertionError(f"{piece_id}: pure black pixel at ({x},{y})")


def assert_parapet_opacity(cv: Canvas, piece_id: str, solid_y_start: int) -> None:
    has_transparent_top = False
    for y in range(cv.h):
        for x in range(cv.w):
            r, g, b, a = cv.get(x, y)
            if a not in (0, 255):
                raise AssertionError(f"{piece_id}: binary alpha violation at ({x},{y}) a={a}")
            if a == 255 and (r, g, b) == (0, 0, 0):
                raise AssertionError(f"{piece_id}: pure black pixel at ({x},{y})")
            if y < solid_y_start and a == 0:
                has_transparent_top = True
            if y >= solid_y_start and a != 255:
                raise AssertionError(f"{piece_id}: lower parapet ({x},{y}) must be opaque, got a={a}")
    if not has_transparent_top:
        raise AssertionError(f"{piece_id}: expected transparent rooftop openings in upper rows")


WALL_BUILDERS = {
    "halftimber-plaster": build_wall_halftimber_plaster,
    "log-cabin": build_wall_log_cabin,
    "cream-limestone": build_wall_cream_limestone,
    "red-shop-brick": build_wall_red_shop_brick,
    "gothic-blackstone": build_wall_gothic_blackstone,
    "fortress-rubble": build_wall_fortress_rubble,
    "golden-relief": build_wall_golden_relief,
    "sanctuary-marble": build_wall_sanctuary_marble,
    "imperial-bicolor": build_wall_imperial_bicolor,
    "glass-atelier": build_wall_glass_atelier,
}

BAND_BUILDERS = {
    "band-jetty-oak": build_band_jetty_oak,
    "band-stone-cornice": build_band_stone_cornice,
    "parapet-crenel-dark": build_parapet_crenel_dark,
    "parapet-balustrade-white": build_parapet_balustrade_white,
    "arcade-stone": build_arcade_stone,
    "arcade-timber": build_arcade_timber,
}


def main() -> None:
    contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
    total = 0

    for spec in contract["walls"]:
        wid = spec["id"]
        w_tiles = int(spec["w"])
        h_tiles = int(spec["h"])
        piece_id = f"bd-v7-wall-{wid}"
        cv = WALL_BUILDERS[wid]()
        assert_fully_opaque(cv, piece_id)
        save_v7_piece(piece_id, [cv], w_tiles, h_tiles, bucket="modular")
        total += 1

    for spec in contract["bands"]:
        bid = spec["id"]
        w_tiles = int(spec["w"])
        h_tiles = int(spec["h"])
        piece_id = f"bd-v7-{bid}"
        cv = BAND_BUILDERS[bid]()
        if bid == "parapet-crenel-dark":
            assert_parapet_opacity(cv, piece_id, solid_y_start=6)
        elif bid == "parapet-balustrade-white":
            assert_parapet_opacity(cv, piece_id, solid_y_start=12)
        else:
            assert_fully_opaque(cv, piece_id)
        save_v7_piece(piece_id, [cv], w_tiles, h_tiles, bucket="modular")
        total += 1

    print(f"[w01-done] Verified and saved {total} modular wall & band pieces.")


if __name__ == "__main__":
    main()
