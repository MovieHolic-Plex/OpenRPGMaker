"""Shared locked Beodeul-City palette ramps & 3/4 top-down pixel-art primitives.

Every single hex stop in `BEODEUL_RAMPS` is an exact color from
`harness/building-gen/palettes/beodeul-city.json` (pv=0, av=0, #000000=0px).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette  # noqa: E402
from objectgen_v2.primitives import (  # noqa: E402
    MaterialCanvas,
    PaletteRamps,
    h32,
    rnd,
    tex_brick,
    tex_cluster,
    tex_plank,
)

PALETTE_PATH = ROOT / "harness" / "building-gen" / "palettes" / "beodeul-city.json"
ALLOWED_RGB = load_palette(PALETTE_PATH)

# 16 monotonic 4..7-stop material ramps built 100% from exact colors in beodeul-city.json
BEODEUL_RAMPS_HEX: dict[str, list[str]] = {
    "ink": ["#071528", "#130d06", "#201e45", "#262729"],
    "stone": ["#262729", "#4b4b52", "#777579", "#929391", "#a8aaa7", "#c5c7c4", "#dee0dd"],
    "warmstone": ["#37383c", "#595b58", "#867972", "#9a8c81", "#bcaaa0", "#d9d2be", "#ebd5c5"],
    "iron": ["#071528", "#212d42", "#37383c", "#4b4b52", "#5a5b62", "#797a84", "#aaaba9"],
    "oak": ["#130d06", "#23160c", "#452a17", "#5e3a1c", "#744c2a", "#9b5d2b", "#c69250"],
    "pine": ["#22150c", "#452a17", "#6f4725", "#885a26", "#ad793e", "#c69250", "#e5d4c3"],
    "brick": ["#22150c", "#502120", "#6b2c2b", "#863736", "#9a5d39", "#b85530", "#c87937"],
    "crimson": ["#341826", "#502120", "#6b2c2b", "#7f3433", "#923b3a", "#b85530", "#e0cbcb"],
    "plum": ["#2b203f", "#4d2338", "#582840", "#6b3356", "#703f57", "#c4b1b1", "#e8d2d2"],
    "royal": ["#071528", "#201e45", "#2e2b66", "#524cb1", "#5650b5", "#cbc6e5", "#f7fdff"],
    "water": ["#071528", "#212d42", "#374243", "#5b6667", "#3fa2ae", "#cbc6e5", "#f7fdff"],
    "linen": ["#595b58", "#867972", "#9a8c81", "#bcaaa0", "#d9d2be", "#ebd5c5", "#f7fdff"],
    "straw": ["#23160c", "#452a17", "#694b05", "#885a26", "#ad793e", "#fbc10d", "#f0df97"],
    "copper": ["#22150c", "#3c1700", "#633712", "#9b5d2b", "#c97a33", "#fbc10d", "#f0df97"],
    "fire": ["#3c1700", "#6b2c2b", "#a40100", "#b85530", "#c97a33", "#fbc10d", "#f0df97"],
    "foliage": ["#212d42", "#374243", "#3f723e", "#618c3b", "#729c44", "#84ab52", "#8bb14e"],
    "petal": ["#4d2338", "#6b3356", "#928484", "#c4b1b1", "#e0cbcb", "#e8d2d2", "#f4ddcc"],
}

RAMPS = PaletteRamps(BEODEUL_RAMPS_HEX, ALLOWED_RGB)

# Verify at import time that every single ramp color belongs strictly to beodeul-city.json
for _rname, _cols in RAMPS.ramps.items():
    for _c in _cols:
        assert _c in ALLOWED_RGB, f"Ramp {_rname} color {_c} not in beodeul-city.json!"


def new_canvas(tw: int, th: int) -> MaterialCanvas:
    return MaterialCanvas(tw * 16, th * 16, RAMPS)


def selective_outline(cv: MaterialCanvas, *, skip_mats: Sequence[str] = ("ink", "fire", "water")) -> None:
    """Derek Yu selective outlining:
    - Top & upper-left sunlit silhouette edges drop gently (at most -1 step, keeping lit top planes open).
    - Right & bottom shaded silhouette edges drop to material sel-out step 0/1.
    """
    skip = set(skip_mats)
    snap_m = [row[:] for row in cv.m_grid]
    snap_t = [row[:] for row in cv.t_grid]
    for y in range(cv.h):
        for x in range(cv.w):
            mi = snap_m[y][x]
            if mi < 0:
                continue
            mat = cv.mats[mi]
            if mat in skip:
                continue
            t0 = snap_t[y][x]
            up = y == 0 or snap_m[y - 1][x] < 0
            dn = y == cv.h - 1 or snap_m[y + 1][x] < 0
            lf = x == 0 or snap_m[y][x - 1] < 0
            rt = x == cv.w - 1 or snap_m[y][x + 1] < 0
            if dn or rt:
                cv.P(x, y, mat, min(t0, 1))
            elif up or lf:
                cv.P(x, y, mat, max(1, min(t0, t0 - 1)))


def ashlar_box(
    cv: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    mat: str = "stone",
    course: int = 4,
    blen: int = 7,
    seed: int = 1,
) -> None:
    """3/4 masonry stone block with lit top slab, 1px bright bevel, 1px lip shadow, and coursed ashlar front."""
    cv.box3(x, y, w, top_h, front_h, mat, tt=5, ft=3, seed=seed)
    if front_h >= 4 and w >= 6:
        cv.F(
            x + 1,
            y + top_h + 1,
            w - 2,
            front_h - 1,
            lambda wx, wy, lx, ly: tex_brick(wx, wy, mat, 3, course=course, blen=blen, s=seed),
        )
        cv.VL(x + 1, y + top_h + 1, front_h - 1, mat, 4)
        cv.VL(x + w - 2, y + top_h + 1, front_h - 1, mat, 1)


def plank_box(
    cv: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    mat: str = "oak",
    top_t: int = 5,
    front_t: int = 3,
    pitch: int = 3,
    vertical_front: bool = False,
    seed: int = 3,
) -> None:
    """3/4 planked timber box/counter with visible wood slats, 1px bevel, and iron/wood corner trim."""
    cv.box3(x, y, w, top_h, front_h, mat, tt=top_t, ft=front_t, seed=seed)
    if top_h >= 4 and w >= 5:
        cv.F(
            x + 1,
            y + 1,
            w - 2,
            top_h - 2,
            lambda wx, wy, lx, ly: tex_plank(wx, wy, mat, top_t, pitch=pitch, s=seed),
        )
    if front_h >= 4 and w >= 5:
        cv.F(
            x + 1,
            y + top_h + 1,
            w - 2,
            front_h - 1,
            lambda wx, wy, lx, ly: tex_plank(wx, wy, mat, front_t, pitch=pitch, s=seed + 9, vertical=vertical_front),
        )
        cv.HL(x + 1, y + top_h, w - 2, mat, max(1, front_t - 2))


def wooden_barrel(
    cv: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    body_h: int,
    *,
    mat: str = "oak",
    hoop_mat: str = "iron",
    seed: int = 7,
) -> None:
    """Authentic 3/4 upright hooped barrel (elliptical planked lid + curved staves + 2 riveted iron hoops)."""
    cv.cyl3(cx, cy, rx, ry, body_h, mat, top_t=5, seed=seed)
    # Vertical stave seams on front body
    for sx in range(-rx + 2, rx - 1, 3):
        for dy in range(ry + 1, body_h + ry - 1):
            if cv.on(cx + sx, cy + dy):
                cv.shift(cx + sx, cy + dy, -1)
    # Top lid plank seam & dark rim recess
    for dx in range(-rx + 2, rx - 1):
        if cv.on(cx + dx, cy):
            cv.P(cx + dx, cy, mat, 3)
    # Upper & lower riveted iron hoops following cylinder curvature
    for hy_base in (cy + ry + 2, cy + body_h - 1):
        for dx in range(-rx, rx + 1):
            nx = dx / float(max(1, rx))
            curve_y = hy_base + int(round((ry * 0.55) * math.sqrt(max(0.0, 1.0 - nx * nx)))) - int(ry * 0.3)
            if abs(dx) == rx:
                t = 1
            elif nx < -0.3:
                t = 5
            elif nx < 0.3:
                t = 4
            else:
                t = 2
            cv.P(cx + dx, curve_y, hoop_mat, t)
        if rx >= 4:
            cv.P(cx - 2, hy_base + 1, hoop_mat, 6)
            cv.P(cx + 2, hy_base + 1, hoop_mat, 3)


def wooden_crate(
    cv: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    mat: str = "pine",
    brace: bool = True,
    iron_corners: bool = True,
    seed: int = 11,
) -> None:
    """3/4 shipping crate with thick top plane, recessed front panel, diagonal brace, and corner brackets."""
    plank_box(cv, x, y, w, top_h, front_h, mat=mat, top_t=5, front_t=3, pitch=3, seed=seed)
    # Outer frame battens on front face
    fy = y + top_h
    if front_h >= 5 and w >= 7:
        cv.R(x + 1, fy + 1, w - 2, 1, mat, 4)
        cv.R(x + 1, fy + front_h - 2, w - 2, 1, mat, 2)
        cv.VL(x + 1, fy + 1, front_h - 2, mat, 4)
        cv.VL(x + w - 2, fy + 1, front_h - 2, mat, 2)
        if brace:
            cv.line(x + 2, fy + front_h - 3, x + w - 3, fy + 2, mat, 4)
            cv.line(x + 2, fy + front_h - 2, x + w - 3, fy + 3, mat, 2)
    if iron_corners:
        for cx in (x, x + w - 2):
            for cy in (y, fy, fy + front_h - 2):
                cv.R(cx, cy, 2, 2, "iron", 4 if cx == x else 2)


def burlap_sack(cv: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, mat: str = "linen", tie_mat: str = "crimson", seed: int = 5) -> None:
    """Plump 3/4 tied grain/spice sack with neck cinch & top ear folds."""
    cv.blob([(cx, cy + 1, rx), (cx - 1, cy, rx - 1)], mat, base=4, s=seed, rim=1)
    # Cinched neck & flared top ears
    cv.HL(cx - 2, cy - ry + 1, 5, tie_mat, 4)
    cv.P(cx - 2, cy - ry, mat, 5)
    cv.P(cx - 1, cy - ry - 1, mat, 6)
    cv.P(cx, cy - ry, mat, 4)
    cv.P(cx + 1, cy - ry - 1, mat, 5)
    cv.P(cx + 2, cy - ry, mat, 3)


def draw_flame(cv: MaterialCanvas, cx: int, base_y: int, width: int, height: int, frame: int, *, sparks: bool = True) -> None:
    """4-frame crisp pixel-art roaring fire & ember bed (frame in 0..3)."""
    sway = (-1, 0, 1, 0)[frame % 4]
    tall_dt = (0, 1, 0, -1)[frame % 4]
    hw = max(2, width // 2)
    # Glowing coal base
    for dx in range(-hw, hw + 1):
        pulse = ((dx + frame) % 3 == 0)
        cv.P(cx + dx, base_y, "fire", 4 if pulse else 2)
        if abs(dx) < hw:
            cv.P(cx + dx, base_y - 1, "fire", 5 if not pulse else 3)
    # Layered flame tongues (outer crimson/orange -> inner bright gold/cream)
    eff_h = max(3, height + tall_dt)
    for dy in range(1, eff_h + 1):
        frac = dy / float(eff_h)
        span = max(1, int(round(hw * (1.0 - frac * 0.78))))
        ox = int(round(sway * frac))
        for dx in range(-span, span + 1):
            adx = abs(dx)
            if frac > 0.75:
                t = 5 if adx == 0 else 3
            elif adx == 0:
                t = 6 if dy <= 2 else 5
            elif adx < span:
                t = 5 if dy <= 2 else 4
            else:
                t = 3 if dy <= 2 else 2
            cv.P(cx + ox + dx, base_y - dy, "fire", t)
    # Twin side licks alternating phase
    lick_x = cx + (-hw + 1 if frame in (0, 1) else hw - 1)
    cv.P(lick_x, base_y - max(2, eff_h - 1), "fire", 4)
    if sparks:
        sx = cx + (-1, 1, 0, -2)[frame % 4]
        sy = base_y - eff_h - 1 - (frame % 2)
        cv.P(sx, sy, "fire", 6 if frame % 2 == 0 else 4)


def draw_smoke_puff(cv: MaterialCanvas, cx: int, top_y: int, frame: int, *, mat: str = "linen") -> None:
    """4-frame rising chimney/kiln smoke puffs (2-4px chunky clusters, zero single-pixel dust)."""
    offsets = [
        [(0, -1, 5), (-1, -4, 6), (1, -7, 4)],
        [(1, -2, 5), (0, -5, 6), (2, -8, 4)],
        [(0, -3, 6), (1, -6, 5), (-1, -2, 4)],
        [(-1, -2, 5), (1, -4, 6), (0, -7, 4)],
    ][frame % 4]
    for ox, oy, tone in offsets:
        px, py = cx + ox, top_y + oy
        cv.R(px, py, 2, 2, mat, tone)
        cv.P(px + 1, py + 1, mat, max(2, tone - 1))


def draw_water_ellipse(
    cv: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    frame: int,
    *,
    rim_rings: bool = True,
) -> None:
    """4-frame rippling 3/4 water patch / basin interior using Beodeul teal-blue-foam water ramp."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = (dx / float(max(1, rx))) ** 2 + (dy / float(max(1, ry))) ** 2
            if d > 1.0:
                continue
            if d > 0.82:
                cv.P(cx + dx, cy + dy, "water", 2 if dy < 0 else 3)
            else:
                # Traveling concentric / horizontal ripple glints
                r_dist = int(round(math.sqrt(d) * 5.5))
                t = 4 if ((dx // 3 + dy + frame) % 3 != 0) else 3
                if rim_rings and ((r_dist - frame) % 3 == 0) and abs(dy) <= ry - 1 and (dx + dy) % 2 == 0:
                    t = 5
                if dy < 0 and dx < 0 and d < 0.30 and ((dx + frame) % 3 == 0):
                    t = 6
                cv.P(cx + dx, cy + dy, "water", t)


def draw_striped_awning(
    cv: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    slope_h: int,
    fringe_h: int,
    frame: int,
    *,
    mat_a: str = "crimson",
    mat_b: str = "linen",
    stripe_w: int = 4,
) -> None:
    """3/4 pitched striped market cloth sunshade with 4-frame breezy scalloped fringe."""
    for dy in range(slope_h):
        lit_boost = 1 if dy < slope_h - 1 else 0
        for dx in range(w):
            stripe = (dx // stripe_w) % 2
            m = mat_a if stripe == 0 else mat_b
            base_t = 4 + lit_boost
            if dy == 0:
                base_t = 3
            elif dy == slope_h - 1:
                base_t = 5
            if dx in (0, w - 1):
                base_t = max(1, base_t - 2)
            cv.P(x + dx, y + dy, m, min(6, base_t))
    # Scalloped fluttering valance fringe below front edge
    fy = y + slope_h
    for dx in range(w):
        stripe = (dx // stripe_w) % 2
        m = mat_a if stripe == 0 else mat_b
        wave = ((dx // 2) + frame) % 4
        drop = fringe_h if wave in (0, 1) else max(1, fringe_h - 1)
        for ky in range(drop):
            t = 2 if ky == 0 else (4 if ky < drop - 1 else 1)
            cv.P(x + dx, fy + ky, m, t)


def draw_cart_wheel(cv: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, wood_mat: str = "oak") -> None:
    """3/4 foreshortened iron-rimmed spoked wooden wheel."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = (dx / float(max(1, rx))) ** 2 + (dy / float(max(1, ry))) ** 2
            if 0.68 <= d <= 1.05:
                cv.P(cx + dx, cy + dy, "iron", 4 if (dx < 0 and dy < 0) else 2)
            elif 0.42 <= d < 0.68:
                cv.P(cx + dx, cy + dy, wood_mat, 5 if dx <= 0 else 3)
    # Spokes + iron hub
    cv.HL(cx - rx + 1, cy, 2 * rx - 1, wood_mat, 4)
    cv.VL(cx, cy - ry + 1, 2 * ry - 1, wood_mat, 4)
    cv.R(cx - 1, cy - 1, 2, 2, "iron", 5)


def occupied_cells(im: Image.Image) -> set[tuple[int, int]]:
    arr = np.asarray(im.convert("RGBA"))
    th, tw = arr.shape[0] // 16, arr.shape[1] // 16
    occ: set[tuple[int, int]] = set()
    for ry in range(th):
        for rx in range(tw):
            if int(arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, 3].max()) > 0:
                occ.add((rx, ry))
    return occ


def clip_to_cells(im: Image.Image, allowed_cells: set[tuple[int, int]]) -> Image.Image:
    arr = np.asarray(im.convert("RGBA")).copy()
    th, tw = arr.shape[0] // 16, arr.shape[1] // 16
    for ry in range(th):
        for rx in range(tw):
            if (rx, ry) not in allowed_cells:
                arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, :] = 0
    return Image.fromarray(arr, "RGBA")
