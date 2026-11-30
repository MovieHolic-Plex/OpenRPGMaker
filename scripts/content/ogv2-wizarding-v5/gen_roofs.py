#!/usr/bin/env python3
"""Track 2: Modular Roofs, Front Gables, Wing Valleys, Snow Variants, and Glass Conservatory Arch Roof.

Generates 8 strict fable-city palette modular roof sheets into tiledata/wizarding-ogv2-v5/pieces/:
  - wz-v5-roof-slate.png (96x48)
  - wz-v5-roof-amethyst.png (96x48)
  - wz-v5-roof-verdigris.png (96x48)
  - wz-v5-roof-crimson.png (96x48)
  - wz-v5-roof-mint.png (96x48)
  - wz-v5-roof-snow-slate.png (96x48)
  - wz-v5-roof-snow-timber.png (96x48)
  - wz-v5-roof-glass-arch.png (48x48)
Also renders a 2x contact + assembly verification sheet to /tmp/wz_v5_roofs_preview.png.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from PIL import Image, ImageDraw

import common as _common
from common import Canvas, R, RGBA, TRANSPARENT, hash2d, hx, save_png

_orig_verify = _common.verify_sprite


def _compat_verify_sprite(path, allowed_rgb=None, **kwargs):
    if "check_pure_black" in kwargs and "forbid_pure_black" not in kwargs:
        kwargs["forbid_pure_black"] = kwargs.pop("check_pure_black")
    return _orig_verify(path, allowed_rgb, **kwargs)


_common.verify_sprite = _compat_verify_sprite


STEMS = (
    "wz-v5-roof-slate",
    "wz-v5-roof-amethyst",
    "wz-v5-roof-verdigris",
    "wz-v5-roof-crimson",
    "wz-v5-roof-mint",
    "wz-v5-roof-snow-slate",
    "wz-v5-roof-snow-timber",
    "wz-v5-roof-glass-arch",
)


@dataclass(frozen=True)
class RoofStyle:
    stem: str
    seed: int
    scallop: bool
    # 8-step shingle palette: [0]=outline, [1]=deep, [2]=dark, [3]=mid_dark, [4]=mid, [5]=light, [6]=hi, [7]=spec
    shingle: tuple[RGBA, RGBA, RGBA, RGBA, RGBA, RGBA, RGBA, RGBA]
    # Harmonious secondary ramp for per-shingle variation: [dark, mid_dark, mid, light, hi]
    alt: tuple[RGBA, RGBA, RGBA, RGBA, RGBA]
    # Verge / ridge / eave / valley trim: [0]=outline, [1]=shadow, [2]=mid_dark, [3]=mid, [4]=light, [5]=hi
    trim: tuple[RGBA, RGBA, RGBA, RGBA, RGBA, RGBA]
    # Bargeboard & gable framing: [0]=outline, [1]=dark, [2]=mid, [3]=light, [4]=hi
    frame: tuple[RGBA, RGBA, RGBA, RGBA, RGBA]
    # Gable tympanum wall: [0]=deep_shadow, [1]=cast_shadow, [2]=mortar, [3]=base, [4]=light, [5]=hi
    wall: tuple[RGBA, RGBA, RGBA, RGBA, RGBA, RGBA]
    tudor_gable: bool = False
    snow: bool = False


def build_styles() -> list[RoofStyle]:
    slate_shingle = (
        R("kuro", 0),
        R("kawara", 1),
        R("kawara", 2),
        R("kawara", 3),
        R("kawara", 4),
        R("kawara", 5),
        R("kawara", 6),
        R("kawara", 7),
    )
    slate_alt = (
        R("kuro", 2),
        R("kuro", 3),
        R("kuro", 4),
        R("kuro", 5),
        R("kawara", 6),
    )
    stone_trim = (
        R("kuro", 0),
        R("stone", 1),
        R("stone", 2),
        R("stone", 3),
        R("stone", 5),
        R("stone", 6),
    )
    stone_wall = (
        R("stone", 1),
        R("stone", 2),
        R("stone", 3),
        R("stone", 4),
        R("stone", 5),
        R("stone", 6),
    )
    cream_wall = (
        R("stone", 1),
        R("cream", 1),
        R("cream", 3),
        R("cream", 4),
        R("cream", 5),
        R("cream", 6),
    )
    tudor_frame = (
        R("darkwood", 0),
        R("darkwood", 2),
        R("darkwood", 4),
        R("wood", 4),
        R("wood", 6),
    )
    stone_frame = (
        R("kuro", 0),
        R("stone", 1),
        R("stone", 3),
        R("stone", 5),
        R("stone", 6),
    )

    return [
        RoofStyle(
            stem="wz-v5-roof-slate",
            seed=101,
            scallop=False,
            shingle=slate_shingle,
            alt=slate_alt,
            trim=stone_trim,
            frame=stone_frame,
            wall=stone_wall,
            tudor_gable=False,
            snow=False,
        ),
        RoofStyle(
            stem="wz-v5-roof-amethyst",
            seed=202,
            scallop=True,
            # Cohesive wizard plum-amethyst ramp (ink 0..2 + pavement 1..5 + pink 1..3 + stone 2..4)
            shingle=(
                R("ink", 0),
                R("ink", 1),
                R("ink", 2),
                R("pavement", 1),
                R("pavement", 2),
                R("pavement", 3),
                R("pavement", 4),
                R("pavement", 5),
            ),
            alt=(
                R("ink", 2),
                R("pink", 1),
                R("stone", 2),
                R("pink", 2),
                R("stone", 4),
            ),
            trim=(
                R("ink", 0),
                R("darkwood", 1),
                R("darkwood", 3),
                R("stone", 2),
                R("stone", 4),
                R("pink", 3),
            ),
            frame=tudor_frame,
            wall=cream_wall,
            tudor_gable=True,
            snow=False,
        ),
        RoofStyle(
            stem="wz-v5-roof-verdigris",
            seed=303,
            scallop=False,
            shingle=(
                R("kuro", 0),
                R("teal", 0),
                R("teal", 1),
                R("midori", 2),
                R("teal", 2),
                R("teal", 3),
                R("teal", 4),
                R("teal", 5),
            ),
            alt=(
                R("midori", 1),
                R("midori", 2),
                R("midori", 3),
                R("midori", 4),
                R("midori", 5),
            ),
            trim=stone_trim,
            frame=stone_frame,
            wall=stone_wall,
            tudor_gable=False,
            snow=False,
        ),
        RoofStyle(
            stem="wz-v5-roof-crimson",
            seed=404,
            scallop=True,
            shingle=(
                R("maple", 0),
                R("maple", 1),
                R("maple", 2),
                R("brick", 3),
                R("maple", 4),
                R("brick", 5),
                R("maple", 5),
                R("brick", 6),
            ),
            alt=(
                R("brick", 2),
                R("rooftile", 2),
                R("rooftile", 3),
                R("rooftile", 4),
                R("rooftile", 5),
            ),
            trim=(
                R("maple", 0),
                R("darkwood", 2),
                R("wood", 3),
                R("wood", 4),
                R("rooftile", 4),
                R("rooftile", 5),
            ),
            frame=tudor_frame,
            wall=cream_wall,
            tudor_gable=True,
            snow=False,
        ),
        RoofStyle(
            stem="wz-v5-roof-mint",
            seed=505,
            scallop=True,
            shingle=(
                R("midori", 0),
                R("midori", 1),
                R("midori", 2),
                R("midori", 3),
                R("midori", 4),
                R("midori", 5),
                R("midori", 6),
                R("midori", 7),
            ),
            alt=(
                R("midori", 2),
                R("moss", 2),
                R("moss", 3),
                R("moss", 4),
                R("moss", 5),
            ),
            trim=(
                R("midori", 0),
                R("wood", 1),
                R("wood", 3),
                R("wood", 4),
                R("cream", 4),
                R("cream", 5),
            ),
            frame=(
                R("darkwood", 0),
                R("wood", 2),
                R("wood", 4),
                R("wood", 5),
                R("cream", 5),
            ),
            wall=cream_wall,
            tudor_gable=True,
            snow=False,
        ),
        RoofStyle(
            stem="wz-v5-roof-snow-slate",
            seed=606,
            scallop=False,
            shingle=slate_shingle,
            alt=slate_alt,
            trim=stone_trim,
            frame=stone_frame,
            wall=stone_wall,
            tudor_gable=False,
            snow=True,
        ),
        RoofStyle(
            stem="wz-v5-roof-snow-timber",
            seed=707,
            scallop=False,
            shingle=(
                R("darkwood", 0),
                R("cedar", 1),
                R("rooftile", 1),
                R("cedar", 2),
                R("cedar", 3),
                R("cedar", 4),
                R("cedar", 5),
                R("cedar", 6),
            ),
            alt=(
                R("rooftile", 1),
                R("rooftile", 2),
                R("rooftile", 3),
                R("rooftile", 4),
                R("rooftile", 5),
            ),
            trim=(
                R("darkwood", 0),
                R("darkwood", 2),
                R("cedar", 2),
                R("cedar", 3),
                R("cedar", 5),
                R("cedar", 6),
            ),
            frame=tudor_frame,
            wall=cream_wall,
            tudor_gable=True,
            snow=True,
        ),
    ]


def shingle_pixel(x: int, y: int, st: RoofStyle, shade_bias: int = 0) -> RGBA:
    """16x16-periodic shingle pixel (4px course height -> 4 courses per 16px tile).

    Uses 3 staggered [5, 6, 5] shingles per 16px width so horizontal & vertical repeats are 100% seamless
    while giving broad, readable Beodeul-grade slates or rounded beaver-tail scallops.
    """
    py = (y % 16) // 4
    ly = y % 4
    s = st.shingle
    a = st.alt

    shift = 8 if (py % 2 == 1) else 0
    u = (x + shift) % 16
    if u < 5:
        si, lx, sw = 0, u, 5
    elif u < 11:
        si, lx, sw = 1, u - 5, 6
    else:
        si, lx, sw = 2, u - 11, 5

    h = hash2d(si, py, st.seed)
    use_alt = (h % 4) == 0
    tone_shift = ((h >> 3) % 3) - 1 + shade_bias  # -1, 0, +1
    grain = hash2d(u, y % 16, st.seed + 77) % 7

    def pick(idx: int) -> RGBA:
        k = max(1, min(7, idx + tone_shift))
        if use_alt and 2 <= k <= 6:
            return a[k - 2]
        return s[k]

    if not st.scallop:
        # Rectangular / chamfered cut slate & cedar timber shakes
        if ly == 3:
            if lx == 0:
                return s[0]
            if (h & 3) == 0 and lx == sw - 1:
                return pick(2)
            return s[1] if (lx < sw - 1) else s[2]
        if lx == 0:
            return s[1] if ly == 0 else s[2]
        if ly == 0:
            return pick(3 if lx > 1 else 4)
        if ly == 1:
            if lx == 1:
                return pick(6 if (h % 4 != 0) else 5)
            if lx == sw - 1:
                return pick(4)
            return pick(5 if grain != 0 else 6)
        # ly == 2
        if lx == 1:
            return pick(5)
        if lx == sw - 1:
            return pick(3)
        return pick(4 if grain != 1 else 5)

    # Rounded beaver-tail scalloped wizard shingles ([5, 6, 5] widths)
    if ly == 3:
        # Outer corners step up to reveal tucked shadow of course below; center forms curved dark tab lip
        if lx == 0 or lx == sw - 1:
            return pick(3) if lx == sw - 1 else s[2]
        return s[0] if (lx == sw // 2 and (h % 3 == 0)) else s[1]
    if ly == 2:
        # Diagonal corner shadow steps curve the bottom corners of each scallop tab
        if lx == 0 or lx == sw - 1:
            return s[1]
        if lx == 1:
            return pick(5)
        if lx == sw - 2:
            return pick(4)
        return pick(5 if grain != 0 else 6)
    if ly == 1:
        if lx == 0:
            return s[2]
        if lx == 1:
            return pick(6 if (h % 3 != 0) else 5)
        if lx == sw - 1:
            return pick(3)
        return pick(5)
    # ly == 0: tucked top under upper staggered scallop curve
    if lx == 0:
        return s[2]
    if lx in (2, 3):
        return pick(4)
    return pick(3)


def wing_slope_pixel(lx_local: int, y: int, st: RoofStyle, is_right_slope: bool) -> RGBA:
    """Horizontal-ribbed N-S wing slope pixel, periodic every 16px in y."""
    s = st.shingle
    a = st.alt
    py = (y % 16) // 4
    ly = y % 4
    bias = -1 if is_right_slope else 0
    stag = 2 if (py % 2 == 1) else 0
    col_band = (lx_local + stag) // 3
    h = hash2d(col_band, py, st.seed + (91 if is_right_slope else 37))
    use_alt = (h % 4) == 0

    def pick(idx: int) -> RGBA:
        k = max(1, min(7, idx + bias))
        if use_alt and 2 <= k <= 6:
            return a[k - 2]
        return s[k]

    if ly == 3:
        return s[1] if is_right_slope else s[2]
    if ((lx_local + stag) % 4) == 0 and ly in (1, 2):
        return pick(3)
    if ly == 0:
        return pick(3 if is_right_slope else 4)
    if ly == 1:
        return pick(5 if not is_right_slope else 4)
    return pick(4 if not is_right_slope else 3)


def draw_ridge_band(c: Canvas, x0: int, x1: int, st: RoofStyle, left_cap: bool, right_cap: bool) -> None:
    """Draws north ridge cap across [x0..x1] at y=2..7 (y=0..1 left transparent)."""
    t = st.trim
    s = st.shingle
    for x in range(x0, x1 + 1):
        in_left_step = left_cap and (x - x0 < 2)
        in_right_step = right_cap and (x1 - x < 2)
        seg = (x % 8)
        is_joint = (seg == 0)

        if not (in_left_step or in_right_step):
            c.set(x, 2, t[0])
            c.set(x, 3, t[3] if is_joint else (t[5] if seg in (1, 2, 3) else t[4]))

        if in_left_step or in_right_step:
            c.set(x, 4, t[0])
            c.set(x, 5, t[4] if in_left_step else t[3])
            c.set(x, 6, t[1])
        else:
            c.set(x, 4, t[2] if is_joint else (t[5] if seg in (1, 2) else t[4]))
            c.set(x, 5, t[1] if is_joint else t[3])
            c.set(x, 6, s[0] if is_joint else t[1])

        c.set(x, 7, s[1] if (seg in (0, 7)) else s[2])

    if left_cap:
        c.set(x0 + 2, 2, t[0])
        c.set(x0 + 3, 2, t[0])
        c.set(x0 + 2, 3, t[5])
        c.set(x0 + 3, 3, t[5])
        c.set(x0 + 4, 3, t[2])
        c.set(x0 + 2, 4, t[4])
        c.set(x0 + 3, 4, t[3])
    if right_cap:
        c.set(x1 - 3, 2, t[0])
        c.set(x1 - 2, 2, t[0])
        c.set(x1 - 4, 3, t[2])
        c.set(x1 - 3, 3, t[5])
        c.set(x1 - 2, 3, t[3])
        c.set(x1 - 3, 4, t[4])
        c.set(x1 - 2, 4, t[2])


def draw_verges(c: Canvas, st: RoofStyle) -> None:
    """Draws left verge (x=0..4) and right verge (x=43..47) on y=4..41."""
    t = st.trim
    s = st.shingle
    for y in range(4, 42):
        joint = (y % 8 == 0)
        c.set(0, y, t[0])
        c.set(1, y, t[3] if joint else t[5])
        c.set(2, y, t[2] if joint else t[4])
        c.set(3, y, t[1] if joint else t[2])
        if y >= 7:
            c.set(4, y, s[1] if (y % 4 == 3) else s[2])

        c.set(44, y, t[3] if joint else t[4])
        c.set(45, y, t[2] if joint else t[3])
        c.set(46, y, t[1])
        c.set(47, y, t[0])


def draw_south_eave(c: Canvas, x0: int, x1: int, st: RoofStyle, left_end: bool, right_end: bool) -> None:
    """Draws south eave overhang molding at y=42..47 across [x0..x1] (100% opaque)."""
    t = st.trim
    s = st.shingle
    for x in range(x0, x1 + 1):
        c.set(x, 41, s[0] if (x % 4 == 0) else s[1])
        dentil = (x % 8 in (1, 2))
        c.set(x, 42, t[5] if (x % 8 != 0) else t[4])
        c.set(x, 43, t[4] if dentil else t[3])
        c.set(x, 44, t[1])
        c.set(x, 45, t[3] if dentil else t[2])
        c.set(x, 46, t[2] if dentil else t[1])
        c.set(x, 47, t[0])

    if left_end:
        for y in range(41, 48):
            c.set(x0, y, t[0])
        c.set(x0 + 1, 41, t[5])
        c.set(x0 + 2, 41, t[4])
        c.set(x0 + 3, 41, t[2])
        c.set(x0 + 1, 43, t[5])
        c.set(x0 + 1, 44, t[3])
        c.set(x0 + 2, 44, t[2])
    if right_end:
        for y in range(41, 48):
            c.set(x1, y, t[0])
        c.set(x1 - 3, 41, t[4])
        c.set(x1 - 2, 41, t[3])
        c.set(x1 - 1, 41, t[1])
        c.set(x1 - 2, 44, t[2])
        c.set(x1 - 1, 44, t[1])


def draw_front_gable(c: Canvas, st: RoofStyle) -> None:
    """Draws 48x32 South-Facing Triangular Gable Roof & Pediment Cap in cols 3..5, rows 0..1 (x=48..95, y=0..31)."""
    for y in range(8, 32):
        for x in range(48, 96):
            c.set(x, y, shingle_pixel(x, y, st))
    draw_ridge_band(c, 48, 95, st, left_cap=False, right_cap=False)

    f = st.frame
    w = st.wall
    t = st.trim

    for x in range(49, 95):
        is_left = x <= 71
        d = (71 - x) if is_left else (x - 72)
        y_top = 2 + (d * 26 + 11) // 22  # 2..28

        if y_top - 1 >= 2:
            c.set(x, y_top - 1, f[0])

        c.set(x, y_top, f[4] if is_left else f[3])
        if y_top + 1 <= 31:
            c.set(x, y_top + 1, f[3] if is_left else f[2])
        if y_top + 2 <= 31:
            c.set(x, y_top + 2, f[0] if (d % 4 == 0) else f[1])

        y_inner_start = y_top + 3
        for y in range(y_inner_start, 29):
            if y < y_inner_start + 2:
                c.set(x, y, w[0] if y == y_inner_start else w[1])
                continue
            gh = hash2d(x, y, st.seed + 555)
            if not st.tudor_gable:
                mortar = (y % 4 == 0) or ((x + (3 if (y // 4) % 2 else 0)) % 6 == 0)
                if mortar:
                    c.set(x, y, w[2])
                else:
                    c.set(x, y, w[5] if (gh % 5 == 0 and is_left) else (w[4] if gh % 3 != 0 else w[3]))
            else:
                c.set(x, y, w[5] if (gh % 4 == 0 and is_left) else (w[4] if gh % 5 != 0 else w[3]))

    for x in range(53, 91):
        is_left = x <= 71
        d = (71 - x) if is_left else (x - 72)
        y_inner = 2 + (d * 26 + 11) // 22 + 5
        for y in (13, 14):
            if y >= y_inner:
                c.set(x, y, f[3] if y == 13 else f[1])
        if x in (61, 62, 81, 82):
            for y in range(max(y_inner, 15), 29):
                c.set(x, y, f[3] if x in (61, 81) else f[1])
        if x in (71, 72):
            for y in range(max(y_inner, 7), 14):
                c.set(x, y, f[3] if x == 71 else f[1])
            for y in range(24, 29):
                c.set(x, y, f[3] if x == 71 else f[1])

    # Pointed/circular attic louver bullseye window at x=69..74, y=15..22
    for y in range(14, 24):
        for x in range(68, 76):
            dx = min(abs(x - 71), abs(x - 72))
            dy = min(abs(y - 18), abs(y - 19))
            dist = dx + dy
            if dist > 5:
                continue
            if dist >= 4 or y in (14, 23) or x in (68, 75):
                if y == 23:
                    c.set(x, y, t[5] if x <= 72 else t[4])
                elif x <= 71 and y <= 18:
                    c.set(x, y, f[4] if not st.tudor_gable else t[5])
                else:
                    c.set(x, y, f[1] if st.tudor_gable else t[2])
            else:
                if y % 2 == 0:
                    c.set(x, y, R("kuro", 0))
                else:
                    c.set(x, y, R("glass", 4) if x in (70, 71) else R("glass", 2))
    c.set(71, 14, t[5])
    c.set(72, 14, t[4])

    # Crisp horizontal tie-beam molding along y=29..31
    for x in range(49, 95):
        peg = (x % 6 == 2)
        c.set(x, 29, f[4] if x < 88 else f[3])
        c.set(x, 30, f[3] if peg else f[2])
        c.set(x, 31, f[0])
    c.set(49, 29, f[0])
    c.set(94, 29, f[0])
    c.set(49, 30, f[1])
    c.set(94, 30, f[1])

    # Finial ornament at peak (col 4: x=70..73, y=0..3)
    c.set(71, 0, f[0])
    c.set(72, 0, f[0])
    c.set(70, 1, f[0])
    c.set(71, 1, t[5])
    c.set(72, 1, t[4])
    c.set(73, 1, f[0])
    c.set(70, 2, f[4])
    c.set(71, 2, t[5])
    c.set(72, 2, t[3])
    c.set(73, 2, f[1])
    c.set(71, 3, f[4])
    c.set(72, 3, f[2])


def draw_wing_joins(c: Canvas, st: RoofStyle) -> None:
    """Draws the three 16x16 100% opaque Wing-Join Tiles in cols 3..5, row 2 (x=48..95, y=32..47)."""
    t = st.trim
    s = st.shingle

    # --- Col 4, Row 2 (x=64..79, y=32..47): North-South Wing Ridge Tile ---
    for y in range(32, 48):
        ly = y - 32
        joint = (ly % 8 == 0)
        for x in range(64, 70):
            c.set(x, y, wing_slope_pixel(x - 64, y, st, is_right_slope=False))
        c.set(69, y, s[2] if ly % 4 != 3 else s[1])

        c.set(70, y, t[3] if joint else t[5])
        c.set(71, y, t[2] if joint else (t[5] if ly % 8 in (1, 2) else t[4]))
        c.set(72, y, t[1] if joint else t[3])
        c.set(73, y, s[0] if joint else t[1])

        for x in range(74, 80):
            c.set(x, y, wing_slope_pixel(x - 74, y, st, is_right_slope=True))
        c.set(74, y, s[1] if ly % 4 == 3 else s[2])

    # --- Col 3, Row 2 (x=48..63, y=32..47): Left Roof Valley Tile ---
    for y in range(32, 48):
        ly = y - 32
        for lx in range(16):
            x = 48 + lx
            diag = (lx + ly) - 15  # <0: main roof (upper-left); 0: valley seam; >0: wing left slope
            if diag < -1:
                if y <= 40:
                    c.set(x, y, shingle_pixel(x, y, st))
                elif y == 41:
                    c.set(x, y, s[0] if (x % 4 == 0) else s[1])
                elif y == 42:
                    c.set(x, y, t[5])
                elif y == 43:
                    c.set(x, y, t[4])
                elif y == 44:
                    c.set(x, y, t[1])
                elif y in (45, 46):
                    c.set(x, y, t[2])
                else:
                    c.set(x, y, t[0])
            elif diag == -1:
                c.set(x, y, t[4] if (ly % 4 != 0) else t[3])
            elif diag == 0:
                c.set(x, y, s[0])
            elif diag == 1:
                c.set(x, y, t[2] if (ly % 4 != 3) else s[1])
            else:
                # Miter bottom-left corner (lx=0..3, ly>=13) into wing's left verge!
                if lx == 0 and ly >= 14:
                    c.set(x, y, t[0])
                elif lx in (1, 2, 3) and ly >= 15:
                    c.set(x, y, t[5] if lx == 1 else (t[4] if lx == 2 else t[2]))
                else:
                    c.set(x, y, wing_slope_pixel(lx, y, st, is_right_slope=False))

    # --- Col 5, Row 2 (x=80..95, y=32..47): Right Roof Valley Tile ---
    for y in range(32, 48):
        ly = y - 32
        for lx in range(16):
            x = 80 + lx
            diag = lx - ly  # >0: main roof (upper-right); 0: valley seam; <0: wing right slope
            if diag > 1:
                if y <= 40:
                    c.set(x, y, shingle_pixel(x, y, st))
                elif y == 41:
                    c.set(x, y, s[0] if (x % 4 == 0) else s[1])
                elif y == 42:
                    c.set(x, y, t[5])
                elif y == 43:
                    c.set(x, y, t[4])
                elif y == 44:
                    c.set(x, y, t[1])
                elif y in (45, 46):
                    c.set(x, y, t[2])
                else:
                    c.set(x, y, t[0])
            elif diag == 1:
                c.set(x, y, t[5] if (ly % 4 != 0) else t[3])
            elif diag == 0:
                c.set(x, y, s[0])
            elif diag == -1:
                c.set(x, y, t[1])
            else:
                if lx == 15 and ly >= 14:
                    c.set(x, y, t[0])
                elif lx in (12, 13, 14) and ly >= 15:
                    c.set(x, y, t[4] if lx == 12 else (t[3] if lx == 13 else t[1]))
                else:
                    c.set(x, y, wing_slope_pixel(lx + 6, y, st, is_right_slope=True))


def apply_winter_snow(c: Canvas, st: RoofStyle) -> None:
    """Applies sculpted 3D pillowed winter snow drifts (coolwhite 1..5 + white 5..6)."""
    sn_hi = R("white", 6)
    sn_bright = R("white", 5)
    sn_light = R("coolwhite", 5)
    sn_mid = R("coolwhite", 4)
    sn_shade = R("coolwhite", 3)
    sn_deep = R("coolwhite", 2)
    sn_rim = R("coolwhite", 1)
    s_out = st.shingle[0]

    ridge_drop = (9, 10, 10, 11, 10, 9, 8, 9, 10, 11, 11, 10, 9, 8, 8, 9)
    eave_top = (37, 36, 36, 35, 36, 37, 38, 37, 36, 35, 35, 36, 37, 38, 37, 37)
    eave_bot = (43, 44, 44, 43, 43, 44, 44, 43, 43, 44, 44, 43, 43, 44, 44, 43)

    # 1. Sculpted North Ridge Snow Blanket across cols 0..2 (x=1..46, y=2..11)
    for x in range(1, 47):
        in_step = (x < 2) or (x > 45)
        y_start = 4 if in_step else 2
        y_end = ridge_drop[x % 16]
        for y in range(y_start, y_end + 1):
            if y == y_start:
                c.set(x, y, s_out)
            elif y == y_start + 1:
                c.set(x, y, sn_hi)
            elif y == y_start + 2:
                c.set(x, y, sn_hi if (x % 8 in (1, 2, 3, 4)) else sn_bright)
            elif y < y_end - 2:
                c.set(x, y, sn_bright if ((x + y) % 4 != 0) else sn_light)
            elif y == y_end - 2:
                c.set(x, y, sn_mid)
            elif y == y_end - 1:
                c.set(x, y, sn_shade)
            else:
                c.set(x, y, sn_rim)

    # 2. Mid-Slope Snow Clumps inside row 1 (y=18..29, 16px periodic & clear of y=16/31!)
    clumps = (
        (4, 21, 3, 2),
        (12, 26, 3, 2),
    )
    for y in range(18, 30):
        for x in range(3, 45):
            u = x % 16
            for uc, yc, rx, ry in clumps:
                du = min(abs(u - uc), 16 - abs(u - uc))
                dy = y - yc
                if (du * du) * (ry * ry) + (dy * dy) * (rx * rx) <= (rx * rx) * (ry * ry):
                    if dy < 0:
                        c.set(x, y, sn_hi if du <= 1 else sn_bright)
                    elif dy == 0:
                        c.set(x, y, sn_light if du <= 1 else sn_mid)
                    elif dy == 1:
                        c.set(x, y, sn_shade)
                    else:
                        c.set(x, y, sn_rim)

    # 3. Overhanging South Eave Snow Cornice (y=35..44 across x=1..46)
    for x in range(1, 47):
        yt = eave_top[x % 16]
        yb = eave_bot[x % 16]
        for y in range(yt, yb + 1):
            if y == yt:
                c.set(x, y, sn_shade if (x % 4 == 0) else sn_mid)
            elif y == yt + 1:
                c.set(x, y, sn_hi if (x % 8 in (1, 2, 3, 5, 6)) else sn_bright)
            elif y == yt + 2:
                c.set(x, y, sn_bright if (x % 5 != 0) else sn_light)
            elif y < yb - 1:
                c.set(x, y, sn_mid)
            elif y == yb - 1:
                c.set(x, y, sn_deep)
            else:
                c.set(x, y, sn_rim)

    # 4. Snow on Cols 3..5: Background Ridge + Gable Bargeboards + Tie-Beam + Sill
    for x in range(48, 96):
        is_left = x <= 71
        d = (71 - x) if is_left else (x - 72)
        y_barge = 2 + (d * 26 + 11) // 22 if (49 <= x <= 94) else 99

        y_end = ridge_drop[x % 16]
        for y in range(2, min(y_end + 1, y_barge - 1)):
            if y == 2:
                c.set(x, y, s_out)
            elif y <= 4:
                c.set(x, y, sn_hi if y == 3 else sn_bright)
            elif y < y_end - 2:
                c.set(x, y, sn_bright)
            elif y == y_end - 2:
                c.set(x, y, sn_mid)
            elif y == y_end - 1:
                c.set(x, y, sn_shade)
            else:
                c.set(x, y, sn_rim)

        if 49 <= x <= 94 and d >= 2:
            y_sn_top = max(2, y_barge - 2)
            c.set(x, y_sn_top, sn_hi if is_left else sn_bright)
            c.set(x, y_sn_top + 1, sn_bright if is_left else sn_mid)
            c.set(x, y_barge, sn_deep if not is_left else sn_shade)

    for x in range(52, 92):
        if (x % 5) != 0:
            c.set(x, 28, sn_bright if (x % 3 != 0) else sn_mid)
            c.set(x, 29, sn_shade)
    for x in range(69, 75):
        c.set(x, 22, sn_hi if x <= 72 else sn_light)
        c.set(x, 23, sn_shade)

    # 5. Snow on Wing-Join Row (cols 3..5, row 2: x=48..95, y=32..47)
    ns_w_l = (2, 2, 1, 1, 2, 2, 2, 1, 1, 2, 2, 1, 1, 2, 2, 2)
    ns_w_r = (2, 1, 1, 2, 2, 1, 1, 1, 2, 2, 1, 1, 2, 2, 1, 2)
    for y in range(32, 48):
        ly = y - 32
        wl = ns_w_l[ly]
        wr = ns_w_r[ly]
        for x in range(70 - wl, 74 + wr):
            if x == 70 - wl:
                c.set(x, y, sn_mid)
            elif x == 70:
                c.set(x, y, sn_hi)
            elif x == 71:
                c.set(x, y, sn_bright)
            elif x == 72:
                c.set(x, y, sn_mid)
            elif x < 73 + wr:
                c.set(x, y, sn_deep)
            else:
                c.set(x, y, sn_rim)

    # Valley snow drift & outer eave cornice continuity
    for x in range(48, 64):
        lx = x - 48
        yt = eave_top[x % 16]
        yb = eave_bot[x % 16]
        for y in range(yt, yb + 1):
            ly = y - 32
            if (lx + ly) < 14:
                c.set(x, y, sn_hi if y == yt + 1 else (sn_deep if y >= yb - 1 else sn_mid))
        # Small snow pocket in the lower-right wing slope of Left Valley
        for y in range(39, 44):
            ly = y - 32
            if 10 <= lx <= 13 and (lx + ly) > 17:
                c.set(x, y, sn_bright if y <= 40 else (sn_mid if y <= 42 else sn_rim))

    for x in range(80, 96):
        lx = x - 80
        yt = eave_top[x % 16]
        yb = eave_bot[x % 16]
        for y in range(yt, yb + 1):
            ly = y - 32
            if lx - ly > 1:
                c.set(x, y, sn_hi if y == yt + 1 else (sn_deep if y >= yb - 1 else sn_mid))
        for y in range(39, 44):
            ly = y - 32
            if 2 <= lx <= 5 and (lx - ly) < -2:
                c.set(x, y, sn_light if y <= 40 else (sn_shade if y <= 42 else sn_rim))


def generate_pitched_roof(st: RoofStyle) -> Canvas:
    c = Canvas(96, 48, TRANSPARENT)

    for y in range(8, 42):
        for x in range(0, 48):
            c.set(x, y, shingle_pixel(x, y, st))

    draw_ridge_band(c, 0, 47, st, left_cap=True, right_cap=True)
    draw_verges(c, st)
    draw_south_eave(c, 0, 47, st, left_end=True, right_end=True)
    draw_front_gable(c, st)
    draw_wing_joins(c, st)

    if st.snow:
        apply_winter_snow(c, st)

    return c


def generate_glass_arch() -> Canvas:
    """Generates wz-v5-roof-glass-arch.png (48x48 = 3x3 tiles) with barrel-vault glass curvature."""
    c = Canvas(48, 48, TRANSPARENT)

    ir0 = R("kuro", 0)
    ir1 = R("kuro", 1)
    ir2 = R("kuro", 2)
    ir3 = R("kuro", 3)
    ir4 = R("kuro", 4)

    gl1 = R("glass", 1)
    gl2 = R("glass", 2)
    gl3 = R("glass", 3)
    gl4 = R("glass", 4)
    gl5 = R("glass", 5)
    gl6 = R("glass", 6)
    tl3 = R("teal", 3)
    tl4 = R("teal", 4)
    tl5 = R("teal", 5)
    cw4 = R("coolwhite", 4)
    cw5 = R("coolwhite", 5)

    # 1. y=0..2: Ornate Victorian wrought-iron cresting finials (sky gaps at y=0..1; y=3..47 100% opaque!)
    for x in range(2, 46):
        m = x % 8
        c.set(x, 2, ir0 if m in (0, 7) else ir3)
        if m in (3, 4):
            c.set(x, 0, cw4 if m == 3 else ir0)
            c.set(x, 1, ir4 if m == 3 else ir1)
        elif m in (2, 5):
            c.set(x, 1, ir2 if m == 2 else ir0)
        elif m == 0 and 6 <= x <= 40:
            c.set(x, 1, ir2)
    for fx in (3, 44):
        c.set(fx, 0, cw5)
        c.set(fx, 1, ir4)

    # 2. y=3..5: Sculpted wrought-iron ridge lantern spine (100% opaque across x=0..47)
    for x in range(0, 48):
        if x in (0, 47):
            c.set(x, 3, ir0)
            c.set(x, 4, ir0)
            c.set(x, 5, ir0)
            continue
        rib = (x % 8 in (0, 7))
        c.set(x, 3, ir2 if rib else ir4)
        c.set(x, 4, ir3 if rib else (cw4 if x % 8 in (1, 2, 3) else ir3))
        c.set(x, 5, ir0 if rib else ir1)

    # Foreshortened barrel-vault purlins:
    # Near flat crest (y=9), mid-slope 8px-periodic (y=16, 24), steep compressed lower curve (y=32, 37, 41)
    purlin_rows = {9, 16, 24, 32, 37, 41}

    for y in range(6, 43):
        is_purlin = y in purlin_rows
        is_under_purlin = (y - 1) in purlin_rows or (y == 6)

        for x in range(0, 48):
            # Cast-iron end arch girders at col 0 (x=0..4) and col 2 (x=43..47)
            if x in (0, 47):
                c.set(x, y, ir0)
                continue
            if x in (1, 2, 3):
                rivet = (y % 8 == 4) and (x == 2)
                c.set(x, y, cw4 if rivet else (ir4 if x == 1 else (ir2 if x == 2 else ir0)))
                continue
            if x in (44, 45, 46):
                rivet = (y % 8 == 4) and (x == 45)
                c.set(x, y, cw4 if rivet else (ir0 if x == 44 else (ir3 if x == 45 else ir1)))
                continue

            # Arched iron ribs every 8px (x % 8 == 0 and 7 -> col 1 x=16..31 has two full bays)
            bx = x % 8
            if bx == 0:
                c.set(x, y, cw4 if (is_purlin or y < 14) else ir3)
                continue
            if bx == 7:
                c.set(x, y, ir2 if is_purlin else ir0)
                continue
            if is_purlin:
                # Curved segment highlight across the 6px pane width
                c.set(x, y, cw4 if (y <= 16 and bx in (2, 3)) else (ir4 if bx in (2, 3, 4) else ir2))
                continue

            # Continuous 16px-periodic sweeping conservatory specular reflection + barrel depth gradient!
            ux = (x - 16) % 16
            sweep = (ux + (y % 16)) % 16

            if is_under_purlin or bx == 1:
                c.set(x, y, gl2 if y < 20 else gl1)
                continue

            if y < 16:
                # Upper sky-facing vault curve: luminous sky-glass + white-cyan sheen
                if sweep in (4, 5, 6):
                    c.set(x, y, cw5 if sweep == 5 else cw4)
                elif sweep in (3, 7, 12):
                    c.set(x, y, gl6)
                else:
                    c.set(x, y, gl5 if y < 11 else tl4)
            elif y < 32:
                # Mid vault (16px periodic vertically & horizontally!): rich botanical teal-glass + crisp specular ribbon
                if sweep in (5, 6):
                    c.set(x, y, cw4 if sweep == 5 else gl6)
                elif sweep in (4, 7):
                    c.set(x, y, gl5)
                elif sweep in (11, 12):
                    c.set(x, y, tl5)
                elif (ux + y) % 5 == 0:
                    c.set(x, y, tl3)
                else:
                    c.set(x, y, tl4 if (y % 8) < 4 else gl4)
            else:
                # Steep lower barrel curve approaching iron gutter: deep shaded conservatory glass + rim glint
                if sweep == 6 and y < 40:
                    c.set(x, y, gl5)
                elif sweep in (5, 7) and y < 39:
                    c.set(x, y, gl4)
                elif y >= 39:
                    c.set(x, y, gl1 if (bx >= 4) else gl2)
                else:
                    c.set(x, y, tl3 if (bx in (2, 3) and y < 36) else (gl3 if y < 37 else gl2))

    # 3. y=43..47: Molded Victorian wrought-iron gutter eave (100% opaque across x=0..47)
    for x in range(0, 48):
        if x in (0, 47):
            for y in range(43, 48):
                c.set(x, y, ir0)
            continue
        boss = (x % 8 in (0, 7))
        c.set(x, 43, cw4 if (x % 8 in (1, 2, 3)) else ir4)
        c.set(x, 44, ir3 if boss else ir2)
        c.set(x, 45, cw4 if (x % 8 == 0) else (ir3 if boss else ir1))
        c.set(x, 46, ir1)
        c.set(x, 47, ir0)

    return c


def verify_sheet_invariants(im: Image.Image, stem: str, is_glass: bool) -> None:
    px = im.load()
    assert px is not None
    if is_glass:
        assert im.size == (48, 48), f"{stem}: bad size {im.size}"
        for y in range(3, 48):
            for x in range(48):
                assert px[x, y][3] == 255, f"{stem}: unexpected alpha at ({x},{y})"
        alphas = {px[x, y][3] for y in (0, 1) for x in range(48)}
        assert alphas == {0, 255}, f"{stem}: y=0..1 expected {0,255}, got {alphas}"
        return

    assert im.size == (96, 48), f"{stem}: bad size {im.size}"
    for y in (0, 1):
        for x in range(48):
            assert px[x, y][3] == 0, f"{stem}: expected transparent sky at ({x},{y})"
    for y in (2, 3):
        for x in (0, 1, 46, 47):
            assert px[x, y][3] == 0, f"{stem}: expected corner step transparency at ({x},{y})"
        for x in range(2, 46):
            assert px[x, y][3] == 255, f"{stem}: expected opaque ridge at ({x},{y})"
    for y in range(4, 48):
        for x in range(96):
            assert px[x, y][3] == 255, f"{stem}: expected 100% opaque at ({x},{y})"


def crop_tile(im: Image.Image, col: int, row: int) -> Image.Image:
    return im.crop((col * 16, row * 16, (col + 1) * 16, (row + 1) * 16))


def paste_tile(dst: Image.Image, src: Image.Image, col: int, row: int, ox: int, oy: int, gx: int, gy: int) -> None:
    t = crop_tile(src, col, row)
    dst.alpha_composite(t, (ox + gx * 16, oy + gy * 16))


def render_preview(sheets: dict[str, Image.Image], out_path: Path) -> None:
    """Renders a 2x contact + assembled-roof test sheet to /tmp/wz_v5_roofs_preview.png."""
    w_1x, h_1x = 560, 430
    board = Image.new("RGBA", (w_1x, h_1x), (34, 32, 46, 255))
    bpx = board.load()
    assert bpx is not None
    for y in range(h_1x):
        for x in range(w_1x):
            if ((x // 8) + (y // 8)) % 2 == 1:
                bpx[x, y] = (42, 40, 56, 255)

    positions = [
        ("wz-v5-roof-slate", 12, 16),
        ("wz-v5-roof-amethyst", 124, 16),
        ("wz-v5-roof-verdigris", 236, 16),
        ("wz-v5-roof-crimson", 348, 16),
        ("wz-v5-roof-mint", 12, 84),
        ("wz-v5-roof-snow-slate", 124, 84),
        ("wz-v5-roof-snow-timber", 236, 84),
        ("wz-v5-roof-glass-arch", 348, 84),
    ]
    for stem, x0, y0 in positions:
        board.alpha_composite(sheets[stem], (x0, y0))

    # Test 1: 5x4 Rectangular Pitched Roof (amethyst)
    am = sheets["wz-v5-roof-amethyst"]
    ox, oy = 12, 156
    for gy, r_idx in enumerate((0, 1, 1, 2)):
        for gx, c_idx in enumerate((0, 1, 1, 1, 2)):
            paste_tile(board, am, c_idx, r_idx, ox, oy, gx, gy)

    # Test 2: 5x3 Front-Gable Roof (crimson)
    cr = sheets["wz-v5-roof-crimson"]
    ox, oy = 108, 156
    for gx, c_idx in enumerate((0, 3, 4, 5, 2)):
        paste_tile(board, cr, c_idx, 0, ox, oy, gx, 0)
        paste_tile(board, cr, c_idx, 1, ox, oy, gx, 1)
    paste_tile(board, cr, 0, 2, ox, oy, 0, 2)
    paste_tile(board, cr, 2, 2, ox, oy, 4, 2)
    wall_patch = Image.new("RGBA", (48, 16), R("cream", 4))
    board.alpha_composite(wall_patch, (ox + 16, oy + 32))

    # Test 3: 7x7 T-Wing / L-Wing Intersecting Roof (slate)
    sl = sheets["wz-v5-roof-slate"]
    ox, oy = 204, 156
    for gx, c_idx in enumerate((0, 1, 1, 1, 1, 1, 2)):
        paste_tile(board, sl, c_idx, 0, ox, oy, gx, 0)
        paste_tile(board, sl, c_idx, 1, ox, oy, gx, 1)
    for gx, c_idx in enumerate((0, 1, 3, 4, 5, 1, 2)):
        paste_tile(board, sl, c_idx, 2, ox, oy, gx, 2)
    for wy in (3, 4):
        paste_tile(board, sl, 0, 1, ox, oy, 2, wy)
        paste_tile(board, sl, 4, 2, ox, oy, 3, wy)
        paste_tile(board, sl, 2, 1, ox, oy, 4, wy)
    for gx, c_idx in enumerate((3, 4, 5)):
        paste_tile(board, sl, c_idx, 0, ox, oy, 2 + gx, 5)
        paste_tile(board, sl, c_idx, 1, ox, oy, 2 + gx, 6)

    # Test 4: 5x4 Conservatory Glass Arch Roof
    gl = sheets["wz-v5-roof-glass-arch"]
    ox, oy = 332, 156
    for gy, r_idx in enumerate((0, 1, 1, 2)):
        for gx, c_idx in enumerate((0, 1, 1, 1, 2)):
            paste_tile(board, gl, c_idx, r_idx, ox, oy, gx, gy)

    # Test 5: Snow-Slate Wing Join + Verdigris 4x3 + Mint Gable + Snow-Timber Gable
    sn = sheets["wz-v5-roof-snow-slate"]
    ox, oy = 12, 240
    for gx, c_idx in enumerate((0, 1, 3, 4, 5, 1, 2)):
        paste_tile(board, sn, c_idx, 0, ox, oy, gx, 0)
        paste_tile(board, sn, c_idx, 1, ox, oy, gx, 1)
    for gx, c_idx in enumerate((0, 1, 3, 4, 5, 1, 2)):
        paste_tile(board, sn, c_idx, 2, ox, oy, gx, 2)
    for wy in (3, 4):
        paste_tile(board, sn, 0, 1, ox, oy, 2, wy)
        paste_tile(board, sn, 4, 2, ox, oy, 3, wy)
        paste_tile(board, sn, 2, 1, ox, oy, 4, wy)

    vd = sheets["wz-v5-roof-verdigris"]
    ox, oy = 140, 284
    for gy, r_idx in enumerate((0, 1, 2)):
        for gx, c_idx in enumerate((0, 1, 1, 2)):
            paste_tile(board, vd, c_idx, r_idx, ox, oy, gx, gy)

    mn = sheets["wz-v5-roof-mint"]
    ox, oy = 332, 240
    for gx, c_idx in enumerate((0, 3, 4, 5, 2)):
        paste_tile(board, mn, c_idx, 0, ox, oy, gx, 0)
        paste_tile(board, mn, c_idx, 1, ox, oy, gx, 1)
    for gx, c_idx in enumerate((0, 1, 1, 1, 2)):
        paste_tile(board, mn, c_idx, 2, ox, oy, gx, 2)

    st_tm = sheets["wz-v5-roof-snow-timber"]
    ox, oy = 332, 310
    for gx, c_idx in enumerate((0, 3, 4, 5, 2)):
        paste_tile(board, st_tm, c_idx, 0, ox, oy, gx, 0)
        paste_tile(board, st_tm, c_idx, 1, ox, oy, gx, 1)
    for gx, c_idx in enumerate((0, 1, 1, 1, 2)):
        paste_tile(board, st_tm, c_idx, 2, ox, oy, gx, 2)

    scaled = board.resize((w_1x * 2, h_1x * 2), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(scaled)
    labels = [
        ("slate (96x48)", 24, 8),
        ("amethyst (96x48)", 248, 8),
        ("verdigris (96x48)", 472, 8),
        ("crimson (96x48)", 696, 8),
        ("mint (96x48)", 24, 144),
        ("snow-slate (96x48)", 248, 144),
        ("snow-timber (96x48)", 472, 144),
        ("glass-arch (48x48)", 696, 144),
        ("5x4 Rect (amethyst)", 24, 292),
        ("5x3 Gable (crimson)", 216, 292),
        ("7x7 T-Wing + South Gable (slate)", 408, 292),
        ("5x4 Glass Arch", 664, 292),
        ("Snow-Slate Wing Join", 24, 460),
        ("Verdigris 4x3", 280, 548),
        ("Mint Gable 5x3", 664, 460),
        ("Snow-Timber Gable 5x3", 664, 600),
    ]
    for txt, lx, ly in labels:
        draw.text((lx, ly), txt, fill=(238, 242, 242, 255))

    scaled.save(out_path, format="PNG")


def main() -> None:
    sheets: dict[str, Image.Image] = {}

    for st in build_styles():
        canvas = generate_pitched_roof(st)
        verify_sheet_invariants(canvas.im, st.stem, is_glass=False)
        out = save_png(canvas.im, f"{st.stem}.png")
        sheets[st.stem] = canvas.im
        print(f"OK {out.name} ({canvas.im.size[0]}x{canvas.im.size[1]})")

    glass_canvas = generate_glass_arch()
    verify_sheet_invariants(glass_canvas.im, "wz-v5-roof-glass-arch", is_glass=True)
    glass_out = save_png(glass_canvas.im, "wz-v5-roof-glass-arch.png")
    sheets["wz-v5-roof-glass-arch"] = glass_canvas.im
    print(f"OK {glass_out.name} ({glass_canvas.im.size[0]}x{glass_canvas.im.size[1]})")

    assert tuple(sheets.keys()) == STEMS
    preview_path = Path("/tmp/wz_v5_roofs_preview.png")
    render_preview(sheets, preview_path)
    print(f"PREVIEW {preview_path}")


if __name__ == "__main__":
    main()
