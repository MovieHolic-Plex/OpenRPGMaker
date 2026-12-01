#!/usr/bin/env python3
"""Steampunk City v4 — Worker W02: Railway Viaduct, Undercroft Arches, Rowhouses & Pumpworks.

Pure 1-Pass deterministic pixel-art generator strictly locked to:
  tiledata/steampunk-city/steampunk-fable-master.json (via common.py R / ALLOWED_RGB)
  pv=0, binary alpha (0 or 255) av=0, pure_black (#000000) pb=0.

Generates items 17..33 (17 PNGs) in:
  tiledata/steampunk-city/ogv2-v4-viaduct-boiler/pieces/
"""
from __future__ import annotations

import math
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-steampunk-v2"))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from common import (  # noqa: E402
    ALLOWED_RGB,
    RGBA,
    TRANSPARENT,
    Canvas,
    R,
    darken_px,
    hash2d,
    verify_sprite,
    vnoise,
)

OUT_DIR = ROOT / "tiledata" / "steampunk-city" / "ogv2-v4-viaduct-boiler" / "pieces"


# =============================================================================
# Low-level Drawing & Architectural Primitives
# =============================================================================


def draw_line(c: Canvas, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        c.set(x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_disc(c: Canvas, cx: float, cy: float, r: float, col: RGBA) -> None:
    r2 = r * r
    for y in range(int(math.floor(cy - r - 1)), int(math.ceil(cy + r + 1)) + 1):
        for x in range(int(math.floor(cx - r - 1)), int(math.ceil(cx + r + 1)) + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                c.set(x, y, col)


def fill_ellipse(c: Canvas, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                c.set(x, y, col)


def fill_poly(c: Canvas, pts: list[tuple[float, float]], col: RGBA) -> None:
    ys = [p[1] for p in pts]
    ya = max(0, int(math.floor(min(ys))))
    yb = min(c.h - 1, int(math.ceil(max(ys))))
    n = len(pts)
    for y in range(ya, yb + 1):
        yc = y + 0.01
        xs: list[float] = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= yc < y2) or (y2 <= yc < y1):
                xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            xa = max(0, int(math.ceil(xs[i])))
            xb = min(c.w - 1, int(math.floor(xs[i + 1])))
            for x in range(xa, xb + 1):
                c.set(x, y, col)


def save_v4_png(c: Canvas, filename: str, urban_class: str | None = None) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    target = OUT_DIR / filename
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".png", dir=str(OUT_DIR))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        c.im.save(tmp_path, format="PNG")
        os.replace(tmp_path, target)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()
    rep = verify_sprite(target, ALLOWED_RGB, forbid_pure_black=True, urban_class=urban_class)
    if not rep.ok:
        raise RuntimeError(
            f"Verification failed for {filename}: pv={rep.palette_violations} "
            f"av={rep.alpha_violations} black={rep.pure_black_pixels} errors={rep.errors}"
        )
    return target


# =============================================================================
# Seamless Viaduct Wall & Arch Datum Engine (Items 18, 19, 20, 21)
# =============================================================================


def _brick_color(bx_id: int, course: int, cy_in: int, dark_bias: int = 0) -> RGBA:
    h = hash2d(bx_id, course, 107)
    fam = h % 5
    if fam in (0, 1):
        base = 3 + ((h >> 3) % 2) - dark_bias
        if cy_in == 1:
            base += 1
        elif cy_in == 3:
            base -= 1
        return R("brick", max(1, min(6, base)))
    if fam in (2, 3):
        base = 6 + ((h >> 4) % 3) - dark_bias * 2
        if cy_in == 1:
            base += 1
        elif cy_in == 3:
            base -= 1
        return R("oxblood_brick", max(1, min(10, base)))
    base = 4 + ((h >> 5) % 3) - dark_bias
    if cy_in == 1:
        base += 1
    elif cy_in == 3:
        base -= 1
    return R("warm_gas_brick", max(1, min(8, base)))


def fill_brick_region(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    y_origin: int = 18,
    seamless_w: int | None = None,
    dark_bias: int = 0,
) -> None:
    """Fills a Victorian coursed brick region; 100% seamless across 16px multiples if seamless_w set."""
    for y in range(max(0, y0), min(c.h - 1, y1) + 1):
        ry = y - y_origin
        course = ry // 4
        cy_in = ry % 4
        offset = 3 if (course % 2 == 0) else 11
        for x in range(max(0, x0), min(c.w - 1, x1) + 1):
            if cy_in == 0:
                m_h = hash2d(x % 16 if seamless_w else x, course, 53) % 4
                if dark_bias >= 1:
                    c.set(x, y, R("oxblood_brick", 1 if m_h else 2))
                else:
                    c.set(x, y, R("soot_mortar", 3 if m_h < 2 else 4) if m_h < 3 else R("brick", 1))
                continue
            bx_mod = (x + offset) % 16
            # Flemish bond within 16px period: 10px stretcher (0..9, mortar 10) + 4px header (11..14, mortar 15)
            if bx_mod in (10, 15):
                c.set(x, y, R("soot_mortar", 2 if dark_bias else 3))
                continue
            if seamless_w is not None and (x < 6 or x >= seamless_w - 6):
                # Periodic brick ID near edges so cross-module boundary bricks share exact hue
                sub = 0 if bx_mod < 10 else 1
                bx_id = sub + 200
            else:
                sub = 0 if bx_mod < 10 else 1
                bx_id = ((x + offset) // 16) * 2 + sub
            col = _brick_color(bx_id, course, cy_in, dark_bias=dark_bias)
            if bx_mod in (0, 11) and cy_in == 1 and dark_bias == 0:
                col = R("brick", 5) if (hash2d(bx_id, course, 19) & 1) else col
            c.set(x, y, col)


def draw_viaduct_datum_wall(c: Canvas) -> None:
    """Draws the mandatory seamless 128px-tall railway viaduct wall across x=0..w-1."""
    w = c.w
    # 1) y=0..13: Heavy dressed stone / soot_mortar railway viaduct top parapet coping
    for x in range(w):
        xm = x % 16
        c.p(x, 0, "stone", 1)
        c.p(x, 1, "stone", 6 if xm not in (7,) else 4)
        c.p(x, 2, "stone", 5 if xm not in (7,) else 3)
        c.p(x, 3, "stone", 4 if (xm % 4) else 5)
        c.p(x, 4, "stone", 2)
        # Course A: y=5..8 (joint at xm == 5)
        if xm == 5:
            for yy in range(5, 9):
                c.p(x, yy, "soot_mortar", 3)
        else:
            c.p(x, 5, "stone", 5 if xm != 4 else 4)
            n1 = hash2d(xm, 6, 91) % 3
            c.p(x, 6, "stone", 4 if n1 < 2 else 3)
            c.p(x, 7, "soot_mortar", 9 if n1 == 0 else 8)
            c.p(x, 8, "soot_mortar", 3)
        # Course B: y=9..12 (joint at xm == 13)
        if xm == 13:
            for yy in range(9, 13):
                c.p(x, yy, "soot_mortar", 3)
        else:
            c.p(x, 9, "stone", 5 if xm == 14 else 4)
            n2 = hash2d(xm, 10, 97) % 3
            c.p(x, 10, "stone", 3 if n2 == 0 else 4)
            c.p(x, 11, "soot_mortar", 8 if n2 < 2 else 7)
            c.p(x, 12, "stone", 2)
        c.p(x, 13, "stone", 1)

    # 2) y=14..17: Projecting stone cornice stringcourse (stone[5] top highlight, stone[1] underside shadow)
    for x in range(w):
        xm = x % 16
        c.p(x, 14, "stone", 6 if xm in (1, 2, 9, 10) else 5)
        c.p(x, 15, "stone", 3 if xm == 8 else 4)
        c.p(x, 16, "stone", 3 if (xm % 4 in (0, 1)) else 2)
        c.p(x, 17, "stone", 1)

    # 3) y=18..119: Rich Victorian brick / oxblood_brick retaining wall courses
    fill_brick_region(c, 0, 18, w - 1, 119, y_origin=18, seamless_w=w, dark_bias=0)
    # Cornice cast shadow at y=18..20 and lower dampness near plinth y=115..119
    c.shadow_rect(0, 18, w - 1, 18, steps=2)
    c.shadow_rect(0, 19, w - 1, 19, steps=1)
    c.shadow_rect(0, 117, w - 1, 119, steps=1)

    # 4) y=120..127: Heavy bevelled stone / pavement base plinth
    for x in range(w):
        xm = x % 16
        c.p(x, 120, "stone", 5)
        c.p(x, 121, "stone", 4 if xm != 9 else 3)
        if xm == 9:
            for yy in range(122, 126):
                c.p(x, yy, "pavement", 2)
        else:
            c.p(x, 122, "stone", 4 if xm == 10 else 3)
            c.p(x, 123, "pavement", 4 if (hash2d(xm, 123, 33) & 1) else 5)
            c.p(x, 124, "pavement", 3)
            c.p(x, 125, "pavement", 2)
        c.p(x, 126, "stone", 1)
        c.p(x, 127, "stone", 0)


def draw_stone_diamond_medallion(c: Canvas, cx: int, cy: int, r: int = 6) -> None:
    """Carved dressed-stone diamond spandrel medallion seen on the viaduct piers in Image 2."""
    for dy in range(-r - 1, r + 2):
        for dx in range(-r - 1, r + 2):
            md = abs(dx) + abs(dy)
            x, y = cx + dx, cy + dy
            if md == r + 1:
                if dy > 0 or dx > 0:
                    c.set(x, y, darken_px(c.get(x, y), 1))
            elif md == r:
                c.p(x, y, "stone", 6 if (dx + dy < 0) else 2)
            elif md == r - 1:
                c.p(x, y, "stone", 5 if (dx + dy <= 0) else 3)
            elif md == r - 2:
                c.p(x, y, "soot_mortar", 4 if (dx + dy < 0) else 6)
            elif md <= 1:
                c.p(x, y, "stone", 6 if (dx <= 0 and dy <= 0) else 4)
            else:
                c.p(x, y, "stone", 3)


def draw_pier_stone_base_bands(c: Canvas, x0: int, x1: int, y0: int = 92, y1: int = 119) -> None:
    """Dressed horizontal stone courses at the lower pier bases matching Image 2 viaduct piers."""
    c.hline(x0, x1, y0, R("stone", 5))
    c.hline(x0, x1, y0 + 1, R("stone", 4))
    c.hline(x0, x1, y0 + 2, R("stone", 2))
    for y in range(y0 + 3, y1 + 1):
        ry = y - (y0 + 3)
        course = ry // 6
        cy = ry % 6
        for x in range(x0, x1 + 1):
            if x == x0:
                c.p(x, y, "stone", 5 if cy < 5 else 2)
                continue
            if x == x1:
                c.p(x, y, "stone", 2 if cy < 5 else 1)
                continue
            if cy == 5:
                c.p(x, y, "soot_mortar", 3)
                continue
            jx = (x - x0 + (4 if course % 2 else 0)) % 9
            if jx == 0:
                c.p(x, y, "soot_mortar", 4)
            elif cy == 0:
                c.p(x, y, "stone", 5)
            else:
                n = hash2d(x, y, 211) % 3
                c.p(x, y, "stone", 4 if n == 0 else 3)


def draw_wall_lantern(c: Canvas, cx: int, cy: int, radiosity_rx: float = 18.0, radiosity_ry: float = 20.0) -> None:
    """Warm Victorian wrought-iron wall gaslamp with Oklab warm wall wash."""
    c.radiosity(cx, cy, radiosity_rx, radiosity_ry, color_mode="gaslight", power=1.05)
    # Iron wall bracket & finial
    c.fill_rect(cx - 2, cy - 8, 5, 2, R("boiler_soot", 2))
    c.p(cx, cy - 10, "boiler_soot", 3)
    c.p(cx, cy - 9, "pewter_zinc", 5)
    c.hline(cx - 4, cx + 4, cy - 6, R("boiler_soot", 2))
    c.hline(cx - 3, cx + 3, cy - 5, R("pewter_zinc", 4))
    # Glowing hexagonal amber glass body
    for dy in range(-4, 3):
        hw = 3 if dy < 1 else 2
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw:
                c.p(cx + dx, cy + dy, "boiler_soot", 2)
            else:
                dist = abs(dx) + abs(dy + 1)
                idx = 13 if dist == 0 else (11 if dist == 1 else (9 if dist == 2 else 7))
                c.p(cx + dx, cy + dy, "gaslight_amber", idx)
    c.hline(cx - 2, cx + 2, cy + 3, R("boiler_soot", 2))
    c.p(cx, cy + 4, "boiler_soot", 1)
    c.p(cx, cy + 5, "boiler_soot", 2)


def draw_ivy_vine(
    c: Canvas,
    cx: int,
    y_start: int,
    y_end: int,
    max_half_w: int = 7,
    seed: int = 1,
    rose_dots: bool = False,
) -> None:
    """Lush cascading 2x2-clustered English ivy & sunlit foliage vine."""
    y_lo, y_hi = min(y_start, y_end), max(y_start, y_end)
    span = max(1, y_hi - y_lo)
    # Stamp dark leaf shadow mass first, then midtones, then sunlit top-left clusters
    clusters: list[tuple[int, int, int]] = []
    for y in range(y_lo, y_hi + 1, 2):
        t = (y - y_lo) / span
        taper = (1.0 - 0.65 * t) if y_start < y_end else (0.35 + 0.65 * t)
        sway = math.sin(y * 0.22 + seed * 1.7) * 2.0
        hw = max(1, int(round(max_half_w * taper)))
        for dx in range(-hw, hw + 1, 2):
            n = hash2d(cx + dx, y, seed) % 10
            if abs(dx) == hw and n < 4:
                continue
            clusters.append((int(round(cx + sway + dx)), y, n))

    for lx, ly, _ in clusters:
        for oy in range(2):
            for ox in range(2):
                c.p(lx + ox + 1, ly + oy + 1, "english_ivy", 1)
    for lx, ly, n in clusters:
        shade = 4 + (n % 4)
        for oy in range(2):
            for ox in range(2):
                c.p(lx + ox, ly + oy, "english_ivy", shade if (ox + oy < 2) else max(2, shade - 2))
    for lx, ly, n in clusters:
        if n >= 5:
            c.p(lx, ly, "english_ivy", 10 if n < 8 else 12)
            c.p(lx + 1, ly, "foliage", 5 if n < 8 else 6)
        if rose_dots and n == 9:
            c.p(lx, ly, "rose_petal", 9)
            c.p(lx + 1, ly, "crimson_enamel", 7)


def draw_voussoir_arch(
    c: Canvas,
    cx: float,
    cy: float,
    outer_r: float,
    ring_thick: float,
    *,
    jamb_bottom_y: int | None = 119,
    keystone_top_y: int | None = None,
) -> None:
    """Draws a semicircular dressed-stone voussoir arch ring + keystone + optional stone jambs."""
    inner_r = outer_r - ring_thick
    r_out_sq = (outer_r + 0.5) ** 2
    r_in_sq = inner_r ** 2

    y_top = max(0, int(math.floor(cy - outer_r - 2)))
    y_bot = min(c.h - 1, int(math.ceil(cy)))
    x_lo = max(0, int(math.floor(cx - outer_r - 2)))
    x_hi = min(c.w - 1, int(math.ceil(cx + outer_r + 2)))

    num_wedges = 15
    for y in range(y_top, y_bot + 1):
        for x in range(x_lo, x_hi + 1):
            dx = x - cx
            dy = y - cy
            if dy > 0.5:
                continue
            d2 = dx * dx + dy * dy
            if d2 > (outer_r + 1.4) ** 2 or d2 < r_in_sq:
                continue
            dist = math.sqrt(d2)
            if dist > outer_r + 0.35:
                # Subtle dark mortar ring separating brick spandrel from stone arch
                c.p(x, y, "soot_mortar", 2)
                continue
            ang = math.atan2(-dy, dx)  # 0 .. pi
            wedge_f = (ang / math.pi) * num_wedges
            wedge_idx = int(wedge_f)
            frac = wedge_f - wedge_idx
            # Radial mortar line
            is_mortar = (frac < 0.08 or frac > 0.92) and (inner_r + 0.8 < dist < outer_r - 0.5)
            if dist < inner_r + 1.2:
                c.p(x, y, "stone", 1 if dx > 0 else 2)
            elif dist > outer_r - 1.1:
                c.p(x, y, "stone", 5 if dy < -outer_r * 0.25 else 4)
            elif is_mortar:
                c.p(x, y, "soot_mortar", 3)
            else:
                # Sunlit upper-left voussoirs, slightly cooler right voussoirs
                light = 5 if (dx < -6 and frac > 0.65) else (4 if dx < 14 else 3)
                if (wedge_idx % 2 == 1) and light > 3:
                    light -= 1
                c.p(x, y, "stone", light)

    # Projecting stone keystone at top apex
    ks_top = keystone_top_y if keystone_top_y is not None else int(round(cy - outer_r - 1))
    ks_bot = int(round(cy - inner_r + 1))
    for y in range(max(0, ks_top), min(c.h - 1, ks_bot) + 1):
        t = (y - ks_top) / max(1, ks_bot - ks_top)
        hw = int(round(5.2 - 1.6 * t))
        kx0 = int(round(cx - hw))
        kx1 = int(round(cx + hw))
        for x in range(kx0, kx1 + 1):
            if x == kx0 or y == ks_top:
                c.p(x, y, "stone", 6 if x < cx + 2 else 4)
            elif x == kx1 or y == ks_bot:
                c.p(x, y, "stone", 1)
            elif x in (kx0 + 1, kx1 - 1) or y in (ks_top + 1, ks_bot - 1):
                c.p(x, y, "stone", 5 if x <= cx else 3)
            else:
                c.p(x, y, "soot_mortar", 7 if y < (ks_top + ks_bot) // 2 else 6)

    # Vertical stone jambs & impost blocks if jamb_bottom_y given
    if jamb_bottom_y is not None:
        yi = int(round(cy))
        lx0 = int(round(cx - outer_r))
        lx1 = int(round(cx - inner_r))
        rx0 = int(round(cx + inner_r))
        rx1 = int(round(cx + outer_r))
        for jx0, jx1, inner_right in ((lx0, lx1, True), (rx0, rx1, False)):
            # Projecting impost cap at cy..cy+3
            c.fill_rect(jx0 - 1, yi, (jx1 - jx0 + 3), 1, R("stone", 6))
            c.fill_rect(jx0 - 1, yi + 1, (jx1 - jx0 + 3), 2, R("stone", 4))
            c.fill_rect(jx0 - 1, yi + 3, (jx1 - jx0 + 3), 1, R("stone", 1))
            # Coursed ashlar jamb blocks down to jamb_bottom_y
            for y in range(yi + 4, jamb_bottom_y + 1):
                cy_mod = (y - (yi + 4)) % 7
                for x in range(jx0, jx1 + 1):
                    if cy_mod == 6:
                        c.p(x, y, "soot_mortar", 3)
                    elif (inner_right and x == jx1) or (not inner_right and x == jx0):
                        c.p(x, y, "stone", 2 if inner_right else 5)
                    elif (inner_right and x == jx0) or (not inner_right and x == jx1):
                        c.p(x, y, "stone", 5 if inner_right else 2)
                    elif cy_mod == 0:
                        c.p(x, y, "stone", 5)
                    else:
                        c.p(x, y, "stone", 4 if ((y // 7 + x) % 3 == 0) else 3)


def draw_flanged_pipe_h(
    c: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    thick: int = 7,
    ramp: str = "verdigris_mint",
    flange_every: int = 20,
) -> None:
    """Horizontal cylindrical flanged pipe in verdigris_mint / cast_iron_olive / gunmetal_blue."""
    xa, xb = min(x0, x1), max(x0, x1)
    profile = [1, 5, 9, 7, 5, 3, 1] if thick == 7 else [1, 5, 9, 8, 6, 4, 2, 1][:thick]
    for dy, idx in enumerate(profile):
        c.hline(xa, xb, y_top + dy, R(ramp, idx))
    for fx in range(xa + 6, xb - 3, flange_every):
        for dy in range(-1, thick + 1):
            idx = 2 if dy in (-1, thick) else (10 if dy in (1, 2) else 4)
            c.p(fx, y_top + dy, ramp, idx)
            c.p(fx + 1, y_top + dy, ramp, max(1, idx - 2))


def draw_flanged_pipe_v(
    c: Canvas,
    x_left: int,
    y0: int,
    y1: int,
    thick: int = 7,
    ramp: str = "verdigris_mint",
    flange_every: int = 20,
) -> None:
    ya, yb = min(y0, y1), max(y0, y1)
    profile = [1, 5, 9, 7, 5, 3, 1] if thick == 7 else [1, 5, 9, 8, 6, 4, 2, 1][:thick]
    for dx, idx in enumerate(profile):
        c.vline(x_left + dx, ya, yb, R(ramp, idx))
    for fy in range(ya + 6, yb - 3, flange_every):
        for dx in range(-1, thick + 1):
            idx = 2 if dx in (-1, thick) else (10 if dx in (1, 2) else 4)
            c.p(x_left + dx, fy, ramp, idx)
            c.p(x_left + dx, fy + 1, ramp, max(1, idx - 2))


def draw_brass_gear(c: Canvas, cx: float, cy: float, r: float, spokes: int = 8) -> None:
    """Crisp 8-spoke gilded_brass gear wheel medallion (Pumpworks pediment & Iron Gear Gate)."""
    ri = int(math.ceil(r + 2))
    for dy in range(-ri, ri + 1):
        for dx in range(-ri, ri + 1):
            d = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Outer gear teeth
            tooth_wave = math.cos(ang * spokes)
            if r - 0.4 <= d <= r + 1.35:
                if tooth_wave > 0.25:
                    lit = 12 if (dx + dy < 0) else 6
                    c.p(int(round(cx + dx)), int(round(cy + dy)), "gilded_brass", lit)
            elif r - 2.3 <= d < r - 0.4:
                lit = 13 if (dx + dy < -r * 0.4) else (10 if (dx + dy < r * 0.3) else 5)
                c.p(int(round(cx + dx)), int(round(cy + dy)), "gilded_brass", lit)
            elif d <= 2.2:
                lit = 13 if (dx <= 0 and dy <= 0) else 7
                c.p(int(round(cx + dx)), int(round(cy + dy)), "gilded_brass", lit)
            elif d < r - 2.3:
                # 8 radial spokes
                spoke_w = abs(math.sin(ang * (spokes / 2.0))) * d
                if spoke_w < 0.95:
                    lit = 10 if (dx + dy <= 0) else 6
                    c.p(int(round(cx + dx)), int(round(cy + dy)), "gilded_brass", lit)
    c.p(int(round(cx)), int(round(cy)), "boiler_soot", 2)


# =============================================================================
# 17. sp-v4-viaduct-grand-stairs.png (5x8 = 80x128 px, 100% opaque)
# =============================================================================


def build_17_viaduct_grand_stairs() -> Path:
    c = Canvas(80, 128, R("stone", 2))
    # First lay viaduct wall texture on far outer margins so cheek-wall sides blend naturally
    draw_viaduct_datum_wall(c)

    # Center walkable granite staircase: x=16..63, y=0..127
    for y in range(128):
        if 58 <= y <= 70:
            # Flat mid-landing (y=58..70)
            ly = y - 58
            for x in range(16, 64):
                ao = 2 if (x < 19 or x > 60) else (1 if (x < 21 or x > 58) else 0)
                if ly == 0:
                    c.p(x, y, "stone", max(2, 6 - ao))
                elif ly == 12:
                    c.p(x, y, "tarmac", 1)
                elif ly == 6 and (x % 12 != 0):
                    c.p(x, y, "pavement", 3)
                elif (x + (6 if ly > 6 else 0)) % 12 == 0:
                    c.p(x, y, "pavement", 2)
                else:
                    base = 5 if (26 <= x <= 53 and (hash2d(x, y, 7) % 3 == 0)) else 4
                    c.p(x, y, "stone", max(2, base - ao))
        else:
            # Crisp 5px carved granite steps
            sy = y if y < 58 else (y - 71)
            dy = sy % 5
            step_idx = sy // 5
            for x in range(16, 64):
                ao = 2 if (x < 18 or x > 61) else (1 if (x < 21 or x > 58) else 0)
                joint = ((x + (step_idx % 2) * 7) % 14 == 0)
                if dy == 0:
                    # Front lip highlight
                    c.p(x, y, "stone", max(3, (6 if 24 <= x <= 55 else 5) - ao))
                elif dy in (1, 2):
                    # Tread surface
                    if joint:
                        c.p(x, y, "pavement", max(1, 3 - ao))
                    else:
                        v = 4 if (dy == 1 and 26 <= x <= 53) else 3
                        c.p(x, y, "stone", max(1, v - ao))
                elif dy == 3:
                    c.p(x, y, "pavement", max(1, 2 - (1 if ao else 0)))
                else:
                    # Riser shadow
                    c.p(x, y, "tarmac", 0 if ao else 1)

    # Stepped ashlar stone cheek-walls / balustrades on left (x=0..15) and right (x=64..79)
    tiers = [
        (0, 22),    # Top newel & railway coping pedestal
        (16, 40),   # Upper tier 1
        (34, 58),   # Upper tier 2
        (52, 76),   # Mid-landing pedestal
        (70, 96),   # Lower tier 1
        (90, 114),  # Lower tier 2
        (104, 127), # Heavy bottom street newel pedestal
    ]
    for bx0, bx1, is_left in ((0, 15, True), (64, 79, False)):
        # Fill full cheek column with coursed stone ashlar
        for y in range(128):
            cy = y % 6
            for x in range(bx0, bx1 + 1):
                if (is_left and x == 15) or (not is_left and x == 64):
                    c.p(x, y, "stone", 1)
                elif (is_left and x == 0) or (not is_left and x == 79):
                    # Match viaduct edge cleanly while grounding stone balustrade
                    c.p(x, y, "stone", 2 if cy == 5 else 4)
                elif cy == 5:
                    c.p(x, y, "soot_mortar", 3)
                elif (x + (4 if (y // 6) % 2 else 0)) % 8 == 0:
                    c.p(x, y, "soot_mortar", 4)
                else:
                    c.p(x, y, "stone", 5 if cy == 0 else (4 if x - bx0 < 9 else 3))

        # Carve crisp stepped coping caps & recessed ashlar panels on each tier
        for t_idx, (ty0, ty1) in enumerate(tiers):
            c.fill_rect(bx0, ty0, 16, 1, R("stone", 1))
            c.fill_rect(bx0, ty0 + 1, 16, 2, R("stone", 6))
            c.fill_rect(bx0 + 1, ty0 + 3, 14, 1, R("stone", 4))
            c.fill_rect(bx0, ty0 + 4, 16, 1, R("stone", 1))
            if t_idx in (0, 3, 6):
                # Recessed carved panel on top, mid, and bottom pedestals
                py0, py1 = ty0 + 7, min(124, ty1 - 3)
                if py1 > py0 + 3:
                    c.stroke_rect(bx0 + 3, py0, 10, py1 - py0 + 1, R("stone", 2))
                    c.fill_rect(bx0 + 4, py0 + 1, 8, py1 - py0 - 1, R("pavement", 4))
                    c.hline(bx0 + 4, bx0 + 11, py1 - 1, R("stone", 5))
        # Bottom grounding plinth
        c.fill_rect(bx0, 125, 16, 2, R("pavement", 1))
        c.hline(bx0, bx1, 127, R("stone", 0))

    # Four warm wrought-iron balustrade gaslamps at (7, 28), (7, 100), (72, 28), (72, 100)
    for lx in (7, 72):
        for ly in (28, 100):
            c.radiosity(lx, ly - 3, 17, 16, color_mode="gaslight", power=0.95)
            # Pedestal iron post
            c.fill_rect(lx - 2, ly + 2, 5, 3, R("boiler_soot", 2))
            c.fill_rect(lx - 1, ly - 1, 3, 4, R("pewter_zinc", 3))
            # Lantern cage
            c.hline(lx - 3, lx + 3, ly - 8, R("boiler_soot", 2))
            c.p(lx, ly - 10, "boiler_soot", 2)
            c.p(lx, ly - 9, "pewter_zinc", 5)
            for yy in range(ly - 7, ly - 1):
                c.p(lx - 3, yy, "boiler_soot", 2)
                c.p(lx + 3, yy, "boiler_soot", 2)
                for xx in range(lx - 2, lx + 3):
                    d = abs(xx - lx) + abs(yy - (ly - 4))
                    c.p(xx, yy, "gaslight_amber", 13 if d <= 1 else (11 if d == 2 else 8))
            c.hline(lx - 2, lx + 2, ly - 1, R("boiler_soot", 2))

    # Verify 100% opaque
    for y in range(128):
        for x in range(80):
            if c.get(x, y)[3] != 255:
                raise AssertionError(f"Transparent pixel at ({x},{y}) in viaduct-grand-stairs")
    return save_v4_png(c, "sp-v4-viaduct-grand-stairs.png")


# =============================================================================
# 18. sp-v4-viaduct-wall-ivy.png (3x8 = 48x128 px)
# =============================================================================


def build_18_viaduct_wall_ivy() -> Path:
    c = Canvas(48, 128, TRANSPARENT)
    draw_viaduct_datum_wall(c)

    # Raised vertical brick/stone pilaster strip at x=16..31
    # Projecting cornice corbel cap at x=14..33, y=14..20
    c.fill_rect(14, 14, 20, 1, R("stone", 6))
    c.fill_rect(14, 15, 20, 2, R("stone", 5))
    c.fill_rect(15, 17, 18, 2, R("stone", 3))
    c.fill_rect(15, 19, 18, 1, R("stone", 1))

    # Pilaster brick face x=16..31, y=20..91 + 2px right shadow
    fill_brick_region(c, 16, 20, 31, 91, y_origin=18, dark_bias=0)
    for y in range(20, 92):
        c.p(16, y, "brick", 5 if (y % 4 != 2) else 3)
        c.p(31, y, "oxblood_brick", 3)
    c.shadow_rect(32, 20, 33, 119, steps=1)

    # Banded dressed-stone pier base x=15..32, y=92..119
    draw_pier_stone_base_bands(c, 15, 32, 92, 119)

    # Carved stone diamond medallion at (24, 28)
    draw_stone_diamond_medallion(c, 24, 28, r=5)

    # Cascading english_ivy + foliage vines hanging from cornice (keep x=0 and x=47 datum-clean)
    draw_ivy_vine(c, 9, 16, 74, max_half_w=6, seed=14)
    draw_ivy_vine(c, 38, 16, 62, max_half_w=5, seed=29)
    # Creeping ivy rising from base
    draw_ivy_vine(c, 10, 121, 96, max_half_w=5, seed=41, rose_dots=True)
    draw_ivy_vine(c, 37, 121, 102, max_half_w=4, seed=53)

    # Restore exact x=0 and x=47 datum columns so side-by-side seam is 100% pristine
    ref = Canvas(48, 128, TRANSPARENT)
    draw_viaduct_datum_wall(ref)
    for y in range(128):
        c.set(0, y, ref.get(0, y))
        c.set(47, y, ref.get(47, y))

    # Warm iron wall lantern at (24, 52)
    draw_wall_lantern(c, 24, 52, radiosity_rx=16.0, radiosity_ry=18.0)

    return save_v4_png(c, "sp-v4-viaduct-wall-ivy.png")


# =============================================================================
# 19. sp-v4-viaduct-arch-workshop.png (9x8 = 144x128 px)
# =============================================================================


def build_19_viaduct_arch_workshop() -> Path:
    c = Canvas(144, 128, TRANSPARENT)
    draw_viaduct_datum_wall(c)

    cx, cy, outer_r, ring_thick = 72.0, 68.0, 56.0, 9.0
    inner_r = outer_r - ring_thick  # 47.0 -> x=25..119

    # 1) Recessed dark brick cavern vault inside arch (x=24..120, y=20..124)
    for y in range(20, 124):
        for x in range(24, 121):
            dx = x - cx
            dy = y - cy
            if dy < 0 and (dx * dx + dy * dy) > (inner_r + 1.0) ** 2:
                continue
            # Vaulted dark soot-brick interior
            course = y // 4
            cy_m = y % 4
            radial_band = math.hypot(dx, min(0.0, dy))
            is_soffit = dy < 0 and radial_band > inner_r - 7
            if is_soffit:
                c.p(x, y, "boiler_soot", 1 if (int(dx + y) % 5 == 0) else 2)
            elif cy_m == 0 or ((x + (course % 2) * 5) % 10 == 0):
                c.p(x, y, "boiler_soot", 0)
            else:
                v = 1 + (hash2d(x // 5, course, 301) % 2)
                if y > 78:
                    v += 1
                c.p(x, y, "boiler_soot", min(4, v))

    # 2) Workshop recessed steel/stone floor (y=117..127 inside x=24..120)
    for y in range(117, 128):
        for x in range(24, 121):
            if y == 117:
                c.p(x, y, "pewter_zinc", 4)
            elif y == 118:
                c.p(x, y, "boiler_soot", 2)
            elif 119 <= y <= 124:
                # Riveted iron floor grates matching Image 2 left arch apron
                gx = (x - 24) % 8
                if gx == 0 or y == 124:
                    c.p(x, y, "boiler_soot", 1)
                elif (gx in (2, 5)) and (y in (120, 122)):
                    c.p(x, y, "pewter_zinc", 4)
                else:
                    c.p(x, y, "gunmetal_blue", 2 if y > 121 else 3)
            elif y == 125:
                c.p(x, y, "pavement", 2)
            elif y == 126:
                c.p(x, y, "stone", 1)
            else:
                c.p(x, y, "stone", 0)

    # 3) Overhead & side steam pipes (verdigris_mint / cast_iron_olive) before boiler body
    draw_flanged_pipe_v(c, 33, 24, 58, thick=5, ramp="verdigris_mint", flange_every=14)
    draw_flanged_pipe_v(c, 41, 22, 58, thick=6, ramp="cast_iron_olive", flange_every=14)
    draw_flanged_pipe_v(c, 49, 28, 60, thick=4, ramp="pewter_zinc", flange_every=12)

    # 4) Left: Vertical riveted gunmetal_blue iron boiler cylinder (x=27..53, y=54..118)
    # Domed boiler crown y=52..59
    fill_ellipse(c, 40.0, 58.0, 13.0, 6.0, R("gunmetal_blue", 5))
    fill_ellipse(c, 38.0, 57.0, 8.0, 4.0, R("gunmetal_blue", 8))
    # Main cylindrical body x=27..53, y=58..117
    prof_b = [1, 3, 5, 7, 9, 10, 9, 8, 7, 7, 6, 6, 5, 5, 5, 4, 4, 4, 3, 3, 3, 2, 2, 2, 2, 1, 1]
    for y in range(58, 118):
        for dx, idx in enumerate(prof_b):
            c.p(27 + dx, y, "gunmetal_blue", idx)
    # Riveted horizontal boiler bands
    for by in (60, 74, 88, 113):
        c.hline(27, 53, by, R("boiler_soot", 2))
        c.hline(27, 53, by + 1, R("gunmetal_blue", 6))
        for rx in range(29, 53, 4):
            c.p(rx, by + 1, "pewter_zinc", 9)
    # Brass pressure gauge on upper boiler
    fill_disc(c, 40, 67, 3.2, R("gilded_brass", 9))
    fill_disc(c, 40, 67, 2.0, R("portland_ivory", 10))
    c.p(40, 67, "crimson_enamel", 7)
    c.p(41, 66, "boiler_soot", 1)

    # Glowing furnace_ember + gaslight_amber firebox grate (x=32..48, y=93..108)
    c.radiosity(40, 101, 22, 18, color_mode="furnace", power=1.15)
    c.fill_rect(31, 92, 19, 18, R("boiler_soot", 1))
    c.stroke_rect(32, 93, 17, 16, R("pewter_zinc", 4))
    for fy in range(95, 107):
        for fx in range(34, 47):
            d = math.hypot(fx - 40.0, fy - 102.0)
            if d < 2.6:
                c.p(fx, fy, "gaslight_amber", 13)
            elif d < 4.5:
                c.p(fx, fy, "gaslight_amber", 10)
            elif d < 6.5:
                c.p(fx, fy, "furnace_ember", 9)
            else:
                c.p(fx, fy, "furnace_ember", 6)
    # Vertical iron firebox grate bars across glowing coals
    for gx in (36, 39, 42, 45):
        c.vline(gx, 95, 106, R("boiler_soot", 1))
    c.hline(33, 47, 101, R("boiler_soot", 2))

    # 5) Center: Engineer's timber workbench (x=57..85, y=78..118) + gauges + hanging enamel lamp
    # Cord + white enamel shade lamp at (66, 42) with downward-only warm light cone
    c.vline(66, 22, 38, R("boiler_soot", 4))
    for wy in range(45, 80):
        half_cone = 4 + (wy - 45) * 0.42
        for wx in range(int(66 - half_cone), int(66 + half_cone) + 1):
            if (wx + wy) % 2 == 0 and wy < 72:
                c.p(wx, wy, "warm_gas_stone", 2 if wy < 58 else 1)
    fill_poly(c, [(60, 43), (72, 43), (69, 38), (63, 38)], R("portland_ivory", 9))
    c.hline(60, 72, 43, R("portland_ivory", 11))
    c.fill_rect(64, 44, 5, 2, R("gaslight_amber", 13))
    # Back pegboard & twin pressure gauges (y=80..99)
    c.fill_rect(58, 80, 26, 20, R("wood", 2))
    c.stroke_rect(58, 80, 26, 20, R("wood", 4))
    for gx in (63, 71):
        fill_disc(c, gx, 87, 3.0, R("gilded_brass", 8))
        fill_disc(c, gx, 87, 1.8, R("portland_ivory", 10))
        c.p(gx, 87, "boiler_soot", 1)
    # Hanging wrench & hammer silhouettes on board
    c.vline(77, 84, 92, R("pewter_zinc", 7))
    c.hline(76, 78, 84, R("pewter_zinc", 9))
    c.vline(80, 85, 93, R("cedar", 4))
    c.hline(79, 81, 85, R("pewter_zinc", 6))
    # Workbench tabletop & legs (y=99..117)
    c.fill_rect(56, 99, 30, 3, R("teak_varnish", 8))
    c.hline(56, 85, 99, R("teak_varnish", 10))
    c.fill_rect(57, 102, 28, 3, R("wood", 3))
    for lx in (58, 70, 82):
        c.fill_rect(lx, 105, 3, 12, R("wood", 4))
        c.vline(lx, 105, 116, R("teak_varnish", 7))
    c.hline(58, 84, 112, R("wood", 3))
    # Bench vice & brass part on benchtop
    c.fill_rect(60, 95, 5, 4, R("gunmetal_blue", 6))
    c.fill_rect(73, 96, 6, 3, R("gilded_brass", 10))

    # 6) Right: Compact antique_bronze / gilded_brass jib crane arm + chain hook + anvil + crate (x=88..119)
    # Crane mast x=90..94, y=62..117
    c.fill_rect(89, 113, 8, 4, R("gunmetal_blue", 4))
    for y in range(62, 114):
        c.p(90, y, "antique_bronze", 3)
        c.p(91, y, "gilded_brass", 10)
        c.p(92, y, "antique_bronze", 7)
        c.p(93, y, "antique_bronze", 4)
    # Angled jib boom from (92, 74) up-right to (113, 61) + horizontal tie rod from (92, 63)
    for step in range(24):
        bx = 91 + step
        by = int(round(75 - step * 0.62))
        c.p(bx, by - 1, "gilded_brass", 11)
        c.p(bx, by, "antique_bronze", 7)
        c.p(bx, by + 1, "antique_bronze", 3)
    draw_line(c, 93, 64, 111, 61, R("pewter_zinc", 6))
    # Pulley sheave at (113, 62) + iron chain + hook
    fill_disc(c, 113, 62, 2.5, R("gilded_brass", 9))
    for cy_ch in range(65, 86):
        c.p(113, cy_ch, "pewter_zinc", 8 if (cy_ch % 2 == 0) else 3)
    # Iron hook at y=86..91
    c.hline(112, 114, 86, R("pewter_zinc", 7))
    c.vline(115, 87, 90, R("pewter_zinc", 8))
    c.hline(112, 114, 91, R("pewter_zinc", 9))
    c.p(111, 89, "pewter_zinc", 7)

    # Blacksmith anvil (x=96..107, y=104..117) & braced wooden crate (x=109..118, y=103..117)
    c.fill_rect(97, 110, 9, 7, R("wood", 3))
    c.hline(97, 105, 110, R("wood", 5))
    c.fill_rect(95, 104, 12, 3, R("gunmetal_blue", 8))
    c.hline(94, 107, 104, R("pewter_zinc", 10))
    c.fill_rect(98, 107, 6, 3, R("gunmetal_blue", 5))

    c.fill_rect(109, 104, 10, 13, R("cedar", 3))
    c.stroke_rect(109, 104, 10, 13, R("wood", 5))
    draw_line(c, 110, 105, 117, 115, R("teak_varnish", 7))

    # 7) Grand semicircular dressed-stone voussoir arch ring (cx=72, cy=68, outer_r=56, ring_thick=9)
    draw_pier_stone_base_bands(c, 4, 16, 92, 119)
    draw_pier_stone_base_bands(c, 127, 139, 92, 119)
    draw_voussoir_arch(c, cx, cy, outer_r, ring_thick, jamb_bottom_y=119, keystone_top_y=12)

    # Exterior left pier pipe tie-in (x=9..31, y=46..121) matching Image 2 left of boiler arch
    draw_flanged_pipe_v(c, 10, 46, 104, thick=6, ramp="gunmetal_blue", flange_every=18)
    draw_flanged_pipe_h(c, 10, 29, 100, thick=6, ramp="gunmetal_blue", flange_every=12)
    draw_flanged_pipe_v(c, 24, 102, 121, thick=5, ramp="cast_iron_olive", flange_every=10)

    # Spandrel stone diamond medallions at (22, 26) and (121, 26)
    draw_stone_diamond_medallion(c, 22, 26, r=5)
    draw_stone_diamond_medallion(c, 121, 26, r=5)

    return save_v4_png(c, "sp-v4-viaduct-arch-workshop.png")


# =============================================================================
# 20. sp-v4-viaduct-arch-passage.png (8x8 = 128x128 px, walkable tunnel!)
# =============================================================================


def build_20_viaduct_arch_passage() -> Path:
    c = Canvas(128, 128, TRANSPARENT)
    draw_viaduct_datum_wall(c)

    cx, cy, outer_r, ring_thick = 63.5, 59.5, 40.5, 8.5
    inner_r = outer_r - ring_thick  # 32.0 -> spans x=23..104 outer, x=32..95 inner!

    # Banded stone pier bases on solid piers rx=0..1 (x=0..31) and rx=6..7 (x=96..127)
    draw_pier_stone_base_bands(c, 4, 23, 92, 119)
    draw_pier_stone_base_bands(c, 104, 123, 92, 119)

    # Draw stone voussoir arch ring + vertical jambs (jambs fall at x=23..31 and x=96..104!)
    draw_voussoir_arch(c, cx, cy, outer_r, ring_thick, jamb_bottom_y=119, keystone_top_y=18)

    # Carve out transparent tunnel opening strictly:
    # 1) Inside x=32..95, y=28..63: any pixel below inner arch curve MUST BE TRANSPARENT (alpha=0)
    # 2) ALL of x=32..95, y=64..127 (rx=2..5, ry=4..7) MUST BE 100% TRANSPARENT (alpha=0)
    for y in range(26, 64):
        for x in range(32, 96):
            dx = x - cx
            dy = y - cy
            # Above cy, inside inner_r -> clear! Below cy -> clear!
            if dy >= 0 or (dx * dx + dy * dy) < (inner_r ** 2):
                c.set(x, y, TRANSPARENT)
    for y in range(64, 128):
        for x in range(32, 96):
            c.set(x, y, TRANSPARENT)

    # Subtle 2px dark stone soffit lip along inner curve ONLY within arch ring (never extending below inner_r)
    # Stone diamond medallions on upper piers at y=26
    draw_stone_diamond_medallion(c, 14, 26, r=5)
    draw_stone_diamond_medallion(c, 113, 26, r=5)

    # Lush ivy touches on left/right brick piers (keeping x=0, x=127, and x=32..95 pristine)
    draw_ivy_vine(c, 5, 16, 46, max_half_w=3, seed=71)
    draw_ivy_vine(c, 122, 16, 44, max_half_w=3, seed=83)
    ref = Canvas(128, 128, TRANSPARENT)
    draw_viaduct_datum_wall(ref)
    for y in range(128):
        c.set(0, y, ref.get(0, y))
        c.set(127, y, ref.get(127, y))

    # Warm wrought-iron wall lamps on left/right piers at y=52
    draw_wall_lantern(c, 14, 52, radiosity_rx=13.0, radiosity_ry=16.0)
    draw_wall_lantern(c, 113, 52, radiosity_rx=13.0, radiosity_ry=16.0)

    # Re-enforce 100% transparency in walkable tunnel in case radiosity touched anything
    for y in range(26, 64):
        for x in range(32, 96):
            dx = x - cx
            dy = y - cy
            if dy >= 0 or (dx * dx + dy * dy) < (inner_r ** 2):
                c.set(x, y, TRANSPARENT)
    for y in range(64, 128):
        for x in range(32, 96):
            c.set(x, y, TRANSPARENT)

    # Assert strict transparency rule
    for y in range(64, 128):
        for x in range(32, 96):
            assert c.get(x, y)[3] == 0, f"Non-transparent tunnel pixel at ({x},{y})"

    return save_v4_png(c, "sp-v4-viaduct-arch-passage.png")


# =============================================================================
# 21. sp-v4-viaduct-arch-depot.png (9x8 = 144x128 px)
# =============================================================================


def draw_wooden_crate(c: Canvas, x0: int, y0: int, w: int, h: int, tone: str = "cedar") -> None:
    c.fill_rect(x0, y0, w, h, R(tone, 3))
    # Horizontal plank seams
    for py in range(y0 + 3, y0 + h - 2, 3):
        c.hline(x0 + 1, x0 + w - 2, py, R("wood", 2))
    # Outer frame + diagonal brace
    c.stroke_rect(x0, y0, w, h, R("wood", 1))
    c.hline(x0 + 1, x0 + w - 2, y0 + 1, R(tone, 5))
    c.vline(x0 + 1, y0 + 1, y0 + h - 2, R(tone, 5))
    c.hline(x0 + 1, x0 + w - 2, y0 + h - 2, R("wood", 3))
    c.vline(x0 + w - 2, y0 + 1, y0 + h - 2, R("wood", 3))
    draw_line(c, x0 + 2, y0 + h - 3, x0 + w - 3, y0 + 2, R(tone, 4))


def draw_coal_minecart(c: Canvas, x0: int, y_rail: int, w: int = 25) -> None:
    """Dark riveted iron minecart heaped with glistening anthracite coal on steel wheels."""
    # Heaped coal mound above rim (y_rail - 22 .. y_rail - 14)
    cx = x0 + w / 2.0
    for dy in range(-22, -13):
        hw = int(round((w * 0.44) * math.sqrt(max(0.0, 1.0 - ((dy + 13) / 9.5) ** 2))))
        for x in range(int(cx - hw), int(cx + hw) + 1):
            n = hash2d(x, y_rail + dy, 409) % 7
            if n == 0:
                c.p(x, y_rail + dy, "pewter_zinc", 5)
            elif n < 3:
                c.p(x, y_rail + dy, "boiler_soot", 3)
            elif n < 5:
                c.p(x, y_rail + dy, "cinder_clinker", 2)
            else:
                c.p(x, y_rail + dy, "boiler_soot", 1)
    # Tapered riveted iron tub (y_rail - 14 .. y_rail - 4)
    c.fill_rect(x0, y_rail - 15, w, 2, R("pewter_zinc", 6))
    c.hline(x0, x0 + w - 1, y_rail - 15, R("pewter_zinc", 9))
    for ry in range(9):
        inset = ry // 4
        xa, xb = x0 + inset, x0 + w - 1 - inset
        y = y_rail - 13 + ry
        for x in range(xa, xb + 1):
            if x in (xa, xb):
                c.p(x, y, "boiler_soot", 1)
            elif x in (xa + 7, xb - 7):
                c.p(x, y, "pewter_zinc", 5)
            else:
                c.p(x, y, "gunmetal_blue", 4 if x < cx else 3)
    c.fill_rect(x0 + 1, y_rail - 4, w - 2, 2, R("boiler_soot", 2))
    # Twin flanged steel rail wheels
    for wx in (x0 + 5, x0 + w - 6):
        fill_disc(c, wx, y_rail - 2, 2.6, R("boiler_soot", 1))
        fill_disc(c, wx, y_rail - 2, 1.7, R("pewter_zinc", 7))
        c.p(wx, y_rail - 2, "gilded_brass", 8)


def build_21_viaduct_arch_depot() -> Path:
    c = Canvas(144, 128, TRANSPARENT)
    draw_viaduct_datum_wall(c)

    cx, cy, outer_r, ring_thick = 72.0, 68.0, 56.0, 9.0
    inner_r = outer_r - ring_thick

    # 1) Recessed dark brick cavern vault inside arch
    for y in range(20, 124):
        for x in range(24, 121):
            dx = x - cx
            dy = y - cy
            if dy < 0 and (dx * dx + dy * dy) > (inner_r + 1.0) ** 2:
                continue
            course = y // 4
            cy_m = y % 4
            is_soffit = dy < 0 and math.hypot(dx, dy) > inner_r - 7
            if is_soffit:
                c.p(x, y, "boiler_soot", 1 if (int(dx + y) % 5 == 0) else 2)
            elif cy_m == 0 or ((x + (course % 2) * 5) % 10 == 0):
                c.p(x, y, "boiler_soot", 0)
            else:
                v = 1 + (hash2d(x // 5, course, 503) % 2)
                if y > 80:
                    v += 1
                c.p(x, y, "boiler_soot", min(4, v))

    # 2) Overhead timber gantry beam + right post + chain hoist + 2 hanging shade lamps (y=36..58)
    c.fill_rect(34, 38, 78, 4, R("wood", 4))
    c.hline(34, 111, 38, R("teak_varnish", 7))
    c.hline(34, 111, 41, R("wood", 2))
    # Right timber gantry post & diagonal knee brace
    c.fill_rect(104, 42, 4, 75, R("wood", 3))
    c.vline(104, 42, 116, R("teak_varnish", 6))
    for s in range(10):
        c.p(95 + s, 42 + s, "teak_varnish", 6)
        c.p(96 + s, 42 + s, "wood", 3)

    # Two hanging white enamel lamps at cx=54, cy=48 and cx=78, cy=48 (downward-only light cones)
    for lx in (54, 78):
        c.vline(lx, 24, 45, R("boiler_soot", 4))
        for wy in range(51, 78):
            half_cone = 3 + (wy - 51) * 0.38
            for wx in range(int(lx - half_cone), int(lx + half_cone) + 1):
                if (wx + wy) % 2 == 0 and wy < 73:
                    c.p(wx, wy, "warm_gas_stone", 2 if wy < 62 else 1)
        fill_poly(c, [(lx - 5, 49), (lx + 5, 49), (lx + 3, 45), (lx - 3, 45)], R("portland_ivory", 9))
        c.hline(lx - 5, lx + 5, 49, R("portland_ivory", 11))
        c.fill_rect(lx - 2, 50, 5, 2, R("gaslight_amber", 13))

    # Chain hoist suspending a mid-air cargo crate at x=87..97, y=64..74
    for ch_y in range(42, 62):
        c.p(92, ch_y, "pewter_zinc", 7 if (ch_y % 2 == 0) else 3)
    draw_line(c, 92, 61, 88, 64, R("pewter_zinc", 6))
    draw_line(c, 92, 61, 96, 64, R("pewter_zinc", 6))
    draw_wooden_crate(c, 87, 64, 11, 11, tone="teak_varnish")

    # 3) Horizontal steel rail track & sleepers at y=116..126 inside arch
    for y in range(118, 128):
        for x in range(24, 121):
            if y == 118:
                c.p(x, y, "pewter_zinc", 8)  # Bright steel rail head
            elif y == 119:
                c.p(x, y, "boiler_soot", 1)
            elif 120 <= y <= 122:
                # Wooden sleepers every 6px over dark ballast
                if (x % 6) in (1, 2, 3):
                    c.p(x, y, "wood", 4 if y == 120 else 2)
                else:
                    c.p(x, y, "boiler_soot", 2)
            elif y <= 125:
                c.p(x, y, "pavement", 2)
            elif y == 126:
                c.p(x, y, "stone", 1)
            else:
                c.p(x, y, "stone", 0)

    # 4) Left stacked wooden cargo crates (x=26..55, y=76..118) + background crate behind carts
    draw_wooden_crate(c, 62, 76, 15, 13, tone="cedar")
    draw_wooden_crate(c, 26, 102, 14, 16, tone="wood")
    draw_wooden_crate(c, 40, 102, 15, 16, tone="cedar")
    draw_wooden_crate(c, 27, 88, 13, 14, tone="teak_varnish")
    draw_wooden_crate(c, 41, 90, 12, 12, tone="cedar")
    draw_wooden_crate(c, 28, 76, 11, 12, tone="cedar")
    # Right side stacked crates (x=110..120, y=82..118)
    draw_wooden_crate(c, 110, 104, 10, 14, tone="wood")
    draw_wooden_crate(c, 110, 91, 10, 13, tone="cedar")
    draw_wooden_crate(c, 111, 80, 9, 11, tone="teak_varnish")

    # 5) Twin dark-iron coal minecarts on the rail track (x=57..81 and x=84..108)
    draw_coal_minecart(c, 57, 118, w=25)
    draw_coal_minecart(c, 84, 118, w=25)

    # 6) Grand stone voussoir arch & pier stone bases
    draw_pier_stone_base_bands(c, 4, 16, 92, 119)
    draw_pier_stone_base_bands(c, 127, 139, 92, 119)
    draw_voussoir_arch(c, cx, cy, outer_r, ring_thick, jamb_bottom_y=119, keystone_top_y=12)

    # 7) Far right (x=122..143, y=92..114): cast_iron_olive / verdigris_mint flanged water pipe emerging eastward
    c.fill_rect(121, 98, 4, 14, R("boiler_soot", 2))
    draw_flanged_pipe_h(c, 122, 143, 101, thick=7, ramp="verdigris_mint", flange_every=12)
    # Iron support bracket down to plinth at x=134..137
    c.fill_rect(134, 108, 4, 12, R("cast_iron_olive", 3))
    c.vline(135, 108, 119, R("cast_iron_olive", 7))

    # Spandrel stone diamond medallions at (22, 26) and (121, 26)
    draw_stone_diamond_medallion(c, 22, 26, r=5)
    draw_stone_diamond_medallion(c, 121, 26, r=5)

    return save_v4_png(c, "sp-v4-viaduct-arch-depot.png")


# =============================================================================
# Shared Roof, Window, Door & Chimney Helpers for Victorian Buildings
# =============================================================================


def fill_slate_roof(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    taper_px: int = 0,
    scallop_h: int = 4,
) -> None:
    """Pitched welsh_blue_slate Victorian roof with crisp slate courses & ridge cap."""
    span = max(1, y1 - y0)
    for y in range(y0, y1 + 1):
        t = (y - y0) / span
        ins = int(round(taper_px * (1.0 - t)))
        xa, xb = x0 + ins, x1 - ins
        row = (y - y0) // scallop_h
        ry = (y - y0) % scallop_h
        # Slight roof gradient: brighter near upper sunlit slope, richer midtone below
        grad = 1 if t < 0.35 else (0 if t < 0.8 else -1)
        for x in range(xa, xb + 1):
            if x in (xa, xb):
                c.p(x, y, "welsh_blue_slate", 2)
                continue
            sx = (x + (4 if row % 2 else 0)) % 8
            if ry == scallop_h - 1:
                c.p(x, y, "welsh_blue_slate", 2 if sx not in (3, 4) else 3)
            elif sx == 0:
                c.p(x, y, "welsh_blue_slate", 3)
            elif ry == 0:
                c.p(x, y, "welsh_blue_slate", max(3, min(11, 8 + grad)))
            else:
                n = hash2d(x // 8, row, 613) % 3
                c.p(x, y, "welsh_blue_slate", max(3, min(10, 6 + (1 if n == 0 else (0 if n == 1 else -1)) + grad)))
    # Ridge cap highlight at top
    ins_top = taper_px
    c.hline(x0 + ins_top, x1 - ins_top, y0, R("welsh_blue_slate", 2))
    c.hline(x0 + ins_top, x1 - ins_top, y0 + 1, R("pewter_zinc", 9))
    c.hline(x0 + ins_top, x1 - ins_top, y0 + 2, R("welsh_blue_slate", 9))


def fill_verdigris_mansard(c: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Oxidized verdigris_mint standing-seam copper mansard roof (Image 2 rowhouse right)."""
    span = max(1, y1 - y0)
    for y in range(y0, y1 + 1):
        t = (y - y0) / span
        for x in range(x0, x1 + 1):
            rx = (x - x0) % 10
            if rx == 0:
                c.p(x, y, "verdigris_mint", 2)
            elif rx == 1:
                c.p(x, y, "verdigris_mint", 10 if t < 0.6 else 8)
            elif (y - y0) % 11 == 0 and y > y0 + 3:
                c.p(x, y, "verdigris_mint", 4)
            else:
                base = 8 if t < 0.3 else (7 if t < 0.75 else 5)
                if hash2d(x // 10, y // 6, 709) % 4 == 0:
                    base -= 1
                c.p(x, y, "verdigris_mint", base)
    c.hline(x0, x1, y0, R("verdigris_mint", 2))
    c.hline(x0, x1, y0 + 1, R("verdigris_mint", 11))
    c.hline(x0, x1, y0 + 2, R("verdigris_mint", 8))
    c.hline(x0, x1, y1, R("verdigris_mint", 2))


def draw_brick_chimney(c: Canvas, x0: int, y0: int, w: int, h: int, smoke: bool = True) -> None:
    """Victorian red-brick chimney stack with stone cornice collar, terracotta pots & optional steam puff."""
    fill_brick_region(c, x0 + 1, y0 + 5, x0 + w - 2, y0 + h - 1, y_origin=y0)
    for y in range(y0 + 5, y0 + h):
        c.p(x0 + 1, y, "brick", 5)
        c.p(x0 + w - 2, y, "oxblood_brick", 2)
    # Stone oversailing cap
    c.fill_rect(x0, y0 + 3, w, 1, R("stone", 6))
    c.fill_rect(x0, y0 + 4, w, 1, R("stone", 4))
    c.hline(x0, x0 + w - 1, y0 + 5, R("stone", 1))
    # Terracotta chimney pots
    for px in range(x0 + 2, x0 + w - 2, 4):
        c.fill_rect(px, y0 + 1, 2, 2, R("chimney_terracotta", 8))
        c.p(px + 1, y0 + 1, "chimney_terracotta", 5)
    if smoke:
        # Crisp binary-alpha pixel smoke puffs drifting upper-right
        puffs = [(x0 + w // 2 + 1, y0 - 1, 2.2), (x0 + w // 2 + 5, y0 - 3, 2.8), (x0 + w // 2 + 10, y0 - 5, 2.2)]
        for sx, sy, sr in puffs:
            fill_disc(c, sx, sy, sr, R("coal_smoke_haze", 10))
            fill_disc(c, sx - 0.6, sy - 0.6, sr * 0.65, R("portland_ivory", 11))


def draw_sash_window(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    flowerbox: bool = False,
    warm_lit: bool = False,
) -> None:
    """Victorian stone-lintel multi-pane sash window + optional blooming rose windowbox."""
    # Stone lintel above
    c.fill_rect(x0 - 1, y0 - 2, w + 2, 2, R("stone", 5))
    c.hline(x0 - 1, x0 + w, y0 - 3, R("stone", 2))
    # Frame
    c.fill_rect(x0, y0, w, h, R("portland_ivory", 9))
    c.stroke_rect(x0, y0, w, h, R("boiler_soot", 2))
    # Glass panes
    for y in range(y0 + 2, y0 + h - 2):
        for x in range(x0 + 2, x0 + w - 2):
            if warm_lit:
                d = abs(x - (x0 + w // 2)) + abs(y - (y0 + h // 2))
                c.p(x, y, "gaslight_amber", 12 if d < 3 else (9 if d < 6 else 7))
            else:
                # Cool sky-reflective blue glass with diagonal specular highlight
                diag = (x - x0) + (y - y0)
                if diag in (4, 5):
                    c.p(x, y, "glass", 6)
                elif y < y0 + h // 2:
                    c.p(x, y, "glass", 3)
                else:
                    c.p(x, y, "glass", 2)
    # White sash muntins
    c.hline(x0 + 1, x0 + w - 2, y0 + h // 2, R("portland_ivory", 10))
    c.vline(x0 + w // 2, y0 + 1, y0 + h - 2, R("portland_ivory", 9))

    if flowerbox:
        c.fill_rect(x0 - 1, y0 + h, w + 2, 4, R("teak_varnish", 5))
        c.stroke_rect(x0 - 1, y0 + h, w + 2, 4, R("wood", 2))
        c.hline(x0, x0 + w - 1, y0 + h + 1, R("cedar", 5))
        # Foliage & roses spilling over windowbox top
        for fx in range(x0 - 1, x0 + w + 1):
            n = hash2d(fx, y0, 811) % 5
            c.p(fx, y0 + h - 1, "english_ivy", 8 if (fx % 2 == 0) else 5)
            c.p(fx, y0 + h, "english_ivy", 4)
            if n == 0:
                c.p(fx, y0 + h - 2, "rose_petal", 10)
                c.p(fx, y0 + h - 1, "rose_petal", 7)
            elif n == 1:
                c.p(fx, y0 + h - 2, "crimson_enamel", 8)
            elif n == 2:
                c.p(fx, y0 + h - 2, "foliage", 5)
    else:
        c.fill_rect(x0 - 1, y0 + h, w + 2, 2, R("stone", 5))
        c.hline(x0 - 1, x0 + w, y0 + h + 2, R("stone", 1))


def draw_gable_dormer(c: Canvas, cx: int, y_top: int, warm_lit: bool = True) -> None:
    """Small pitched roof dormer window for Victorian rowhouses."""
    # Triangular gable roof
    for dy in range(7):
        hw = dy + 1
        c.hline(cx - hw - 1, cx + hw + 1, y_top + dy, R("welsh_blue_slate", 3))
        c.hline(cx - hw, cx + hw, y_top + dy, R("portland_ivory", 9 if dy < 2 else 7))
    # Dormer cheeks & window
    c.fill_rect(cx - 5, y_top + 6, 11, 11, R("portland_ivory", 8))
    c.stroke_rect(cx - 5, y_top + 6, 11, 11, R("stone", 2))
    for y in range(y_top + 8, y_top + 15):
        for x in range(cx - 3, cx + 4):
            if x == cx or y == y_top + 11:
                c.p(x, y, "portland_ivory", 10)
            elif warm_lit:
                c.p(x, y, "gaslight_amber", 11 if y < y_top + 11 else 9)
            else:
                c.p(x, y, "glass", 5 if (x + y) % 4 == 0 else 3)
    c.hline(cx - 6, cx + 6, y_top + 16, R("stone", 5))


# =============================================================================
# 22. sp-v4-viaduct-station.png (10x6 = 160x96 px)
# =============================================================================


def build_22_viaduct_station() -> Path:
    c = Canvas(160, 96, TRANSPARENT)

    # 1) Raised skylit monitor ridge (x=18..141, y=10..21) + main pitched welsh_blue_slate roof (x=4..155, y=20..42)
    fill_slate_roof(c, 18, 10, 141, 15, taper_px=2, scallop_h=3)
    # Clerestory blue skylight band y=15..19
    c.fill_rect(20, 15, 120, 5, R("boiler_soot", 2))
    for sx in range(22, 138, 5):
        c.fill_rect(sx, 16, 3, 3, R("stained_sapphire", 9))
        c.p(sx, 16, "aether_cyan", 10)
    fill_slate_roof(c, 4, 20, 155, 42, taper_px=8, scallop_h=4)
    # Twin tall brick chimneys rising proudly through roof at x=25..35 and x=124..134 (y=0..25)
    draw_brick_chimney(c, 25, 0, 11, 25, smoke=False)
    draw_brick_chimney(c, 124, 0, 11, 25, smoke=False)
    # Eaves fascia & gutter
    c.fill_rect(3, 42, 154, 2, R("portland_ivory", 9))
    c.hline(3, 156, 44, R("stone", 2))

    # 3) Red brick station facade (x=8..151, y=45..87)
    fill_brick_region(c, 8, 45, 151, 87, y_origin=45)
    c.shadow_rect(8, 45, 151, 47, steps=1)
    # Stone quoins at outer wall edges
    for y in range(45, 88):
        w_q = 4 if ((y // 4) % 2 == 0) else 3
        c.hline(8, 8 + w_q - 1, y, R("stone", 4 if (y % 4 != 3) else 2))
        c.hline(151 - w_q + 1, 151, y, R("stone", 3 if (y % 4 != 3) else 1))

    # 4) Central triangular brick/stone gable pediment (x=58..101, y=16..46) with sapphire roundel emblem!
    for dy in range(29):
        hw = int(round(dy * 0.76))
        y = 16 + dy
        c.hline(80 - hw - 2, 80 + hw + 2, y, R("stone", 2))
        c.hline(80 - hw - 1, 80 + hw + 1, y, R("portland_ivory", 10 if dy < 4 else 8))
        if hw >= 3:
            fill_brick_region(c, 80 - hw + 2, y, 80 + hw - 2, y, y_origin=16)
    c.hline(57, 102, 44, R("portland_ivory", 10))
    c.hline(57, 102, 45, R("stone", 2))
    # Sapphire-blue roundel emblem at (80, 33) with crisp white cross
    fill_disc(c, 80, 33, 5.4, R("portland_ivory", 10))
    fill_disc(c, 80, 33, 3.8, R("stained_sapphire", 8))
    c.hline(77, 83, 33, R("portland_ivory", 11))
    c.vline(80, 30, 36, R("portland_ivory", 11))

    # 5) Four arched station windows (x=20..32, 44..56, 103..115, 127..139, y=52..72)
    for wx in (20, 44, 103, 127):
        wcx = wx + 6
        # Brick/stone arch lintel
        fill_disc(c, wcx, 57, 7.2, R("stone", 5))
        c.fill_rect(wx, 57, 13, 15, R("portland_ivory", 9))
        fill_disc(c, wcx, 57, 5.2, R("glass", 4))
        c.fill_rect(wx + 2, 57, 9, 13, R("glass", 3))
        c.vline(wcx, 52, 70, R("portland_ivory", 10))
        c.hline(wx + 1, wx + 11, 61, R("portland_ivory", 10))
        c.hline(wx + 1, wx + 11, 66, R("portland_ivory", 9))
        c.fill_rect(wx - 1, 71, 15, 2, R("stone", 5))

    # 6) Central arched double entrance (dx=4..5 -> x=64..95, y=50..88)
    fill_ellipse(c, 79.5, 62.0, 16.0, 12.0, R("stone", 5))
    c.fill_rect(64, 62, 32, 26, R("stone", 4))
    fill_ellipse(c, 79.5, 62.0, 13.5, 9.5, R("wood", 3))
    c.fill_rect(66, 62, 28, 26, R("teak_varnish", 5))
    # Glazed fanlight & door upper panes
    for y in range(54, 63):
        for x in range(68, 92):
            if ((x - 79.5) / 12.0) ** 2 + ((y - 62.0) / 8.0) ** 2 <= 1.0:
                c.p(x, y, "glass", 5 if (x + y) % 5 == 0 else 3)
    c.hline(66, 93, 62, R("portland_ivory", 9))
    c.vline(79, 54, 87, R("wood", 2))
    c.vline(80, 54, 87, R("wood", 2))
    # Left & right double door glass + lower wood panels
    for dx0 in (68, 81):
        c.fill_rect(dx0, 65, 10, 10, R("glass", 4))
        c.vline(dx0 + 5, 65, 74, R("portland_ivory", 9))
        c.hline(dx0, dx0 + 9, 70, R("portland_ivory", 9))
        c.fill_rect(dx0, 77, 10, 9, R("teak_varnish", 6))
        c.stroke_rect(dx0, 77, 10, 9, R("wood", 2))
    c.p(77, 78, "gilded_brass", 11)
    c.p(82, 78, "gilded_brass", 11)

    # 7) Two wooden platform benches (x=17..35 and x=124..142, y=76..87)
    for bx in (17, 124):
        c.fill_rect(bx, 76, 18, 4, R("teak_varnish", 7))
        c.hline(bx, bx + 17, 76, R("teak_varnish", 9))
        c.fill_rect(bx - 1, 80, 20, 3, R("teak_varnish", 8))
        c.fill_rect(bx, 83, 2, 5, R("boiler_soot", 2))
        c.fill_rect(bx + 16, 83, 2, 5, R("boiler_soot", 2))

    # 8) Colonnaded platform verandah columns (white / portland_ivory at x=12, 38, 62, 97, 121, 147)
    for col_x in (12, 38, 62, 97, 121, 147):
        # Bracket scroll at top y=45..50
        c.fill_rect(col_x - 3, 45, 7, 2, R("portland_ivory", 10))
        c.p(col_x - 2, 47, "portland_ivory", 8)
        c.p(col_x + 2, 47, "portland_ivory", 8)
        for y in range(46, 86):
            c.p(col_x - 1, y, "portland_ivory", 11)
            c.p(col_x, y, "portland_ivory", 9)
            c.p(col_x + 1, y, "stone", 3)
        # Molded pedestal base
        c.fill_rect(col_x - 2, 85, 5, 3, R("stone", 5))
        c.hline(col_x - 2, col_x + 2, 87, R("stone", 2))

    # 9) Raised stone platform apron (y=88..95) with crisp yellow platform safety line!
    for x in range(2, 158):
        c.p(x, 88, "stone", 5)
        c.p(x, 89, "gaslight_amber", 9 if (x % 8 != 0) else 6)
        c.p(x, 90, "stone", 6)
        if x % 12 == 0:
            for yy in range(91, 95):
                c.p(x, yy, "pavement", 2)
        else:
            c.p(x, 91, "stone", 4)
            c.p(x, 92, "pavement", 4)
            c.p(x, 93, "pavement", 3)
            c.p(x, 94, "pavement", 1)
        c.p(x, 95, "stone", 0)

    return save_v4_png(c, "sp-v4-viaduct-station.png")


# =============================================================================
# 23. sp-v4-platform-stairs.png (3x2 = 48x32 px)
# =============================================================================


def build_23_platform_stairs() -> Path:
    c = Canvas(48, 32, TRANSPARENT)

    # Center granite steps x=16..31, y=0..31 (6 crisp 5px steps + bottom lip)
    for y in range(32):
        dy = y % 5
        step = y // 5
        for x in range(16, 32):
            ao = 1 if (x in (16, 17, 30, 31)) else 0
            if y == 31:
                c.p(x, y, "stone", 0)
            elif dy == 0:
                c.p(x, y, "stone", 6 - ao)
            elif dy in (1, 2):
                if (x + step * 5) % 10 == 0:
                    c.p(x, y, "pavement", 3 - ao)
                else:
                    c.p(x, y, "stone", 4 - ao)
            elif dy == 3:
                c.p(x, y, "pavement", 2)
            else:
                c.p(x, y, "tarmac", 1)

    # Left (x=2..15) and right (x=32..45) carved stone cheek piers in 2 stepped tiers
    for bx0, bx1, is_l in ((2, 15, True), (32, 45, False)):
        # Upper tier y=0..18, lower tier y=12..31
        c.fill_rect(bx0, 0, 14, 32, R("stone", 3))
        for y in range(2, 31):
            if y % 6 == 0:
                c.hline(bx0 + 1, bx1 - 1, y, R("soot_mortar", 3))
            c.p(bx0, y, "stone", 5 if is_l else 2)
            c.p(bx1, y, "stone", 2 if is_l else 2)
        # Upper coping cap y=0..3
        c.fill_rect(bx0 - 1, 0, 16, 1, R("stone", 1))
        c.fill_rect(bx0 - 1, 1, 16, 2, R("stone", 6))
        c.fill_rect(bx0, 3, 14, 1, R("stone", 2))
        # Stepped front newel cap y=13..16
        c.fill_rect(bx0 - 1, 13, 16, 1, R("stone", 1))
        c.fill_rect(bx0 - 1, 14, 16, 2, R("stone", 6))
        c.fill_rect(bx0, 16, 14, 1, R("stone", 2))
        # Carved panel & plinth
        c.stroke_rect(bx0 + 3, 19, 8, 9, R("stone", 2))
        c.fill_rect(bx0 + 4, 20, 6, 7, R("pavement", 4))
        c.fill_rect(bx0 - 1, 29, 16, 2, R("pavement", 2))
        c.hline(bx0 - 1, bx1 + 1, 31, R("stone", 0))

    return save_v4_png(c, "sp-v4-platform-stairs.png")


# =============================================================================
# 24. sp-v4-rail-semaphore.png (2x3 = 32x48 px)
# =============================================================================


def build_24_rail_semaphore() -> Path:
    c = Canvas(32, 48, TRANSPARENT)

    # Bolted cast-iron flanged base (x=9..21, y=40..47)
    c.fill_rect(8, 45, 15, 2, R("stone", 4))
    c.hline(8, 22, 47, R("stone", 0))
    c.fill_rect(10, 41, 11, 4, R("gunmetal_blue", 4))
    c.hline(10, 20, 41, R("pewter_zinc", 8))
    c.p(11, 43, "pewter_zinc", 9)
    c.p(19, 43, "pewter_zinc", 9)

    # Steel railway semaphore post (x=13..17, y=5..41) + side ladder rungs
    for y in range(6, 41):
        c.p(13, y, "boiler_soot", 1)
        c.p(14, y, "pewter_zinc", 9)
        c.p(15, y, "gunmetal_blue", 6)
        c.p(16, y, "gunmetal_blue", 4)
        c.p(17, y, "boiler_soot", 1)
        # Side iron maintenance ladder at x=11..12
        c.p(11, y, "boiler_soot", 3)
        if y % 4 == 0 and y > 16:
            c.p(12, y, "pewter_zinc", 6)
    # Finial spike at top (y=2..6)
    c.fill_rect(13, 5, 5, 2, R("gilded_brass", 10))
    c.fill_rect(14, 3, 3, 2, R("gilded_brass", 12))
    c.p(15, 2, "gilded_brass", 13)

    # Angled crimson_enamel + portland_ivory striped signal blade (x=4..28, y=9..23)
    # Tilted from lower-left (4, 21) up to upper-right (27, 9) just like Image 2 top-right!
    for bx in range(4, 28):
        yc = 21.0 - (bx - 4) * (12.0 / 23.0)
        y0 = int(round(yc - 2.3))
        y1 = int(round(yc + 2.3))
        is_white_stripe = 18 <= bx <= 22
        for y in range(y0, y1 + 1):
            if y in (y0, y1) or bx in (4, 27):
                c.p(bx, y, "boiler_soot", 1)
            elif is_white_stripe:
                c.p(bx, y, "portland_ivory", 11 if y == y0 + 1 else 9)
            else:
                c.p(bx, y, "crimson_enamel", 9 if y == y0 + 1 else 6)

    # Central pivot boss & glowing aether_cyan + gaslight_amber spectacle signal lamps
    fill_disc(c, 15, 16, 3.0, R("boiler_soot", 2))
    c.p(15, 16, "gilded_brass", 11)
    # Upper spectacle lens: glowing aether_cyan
    fill_disc(c, 19, 18, 2.2, R("boiler_soot", 1))
    c.fill_rect(18, 17, 3, 3, R("aether_cyan", 10))
    c.p(19, 18, "aether_cyan", 11)
    # Side lantern box: glowing gaslight_amber
    c.fill_rect(12, 18, 4, 5, R("boiler_soot", 2))
    c.fill_rect(13, 19, 2, 3, R("gaslight_amber", 12))

    return save_v4_png(c, "sp-v4-rail-semaphore.png")


# =============================================================================
# 25 & 26. Zero-Gap Connected Victorian Rowhouses Terrace A & B (8x7 = 128x112 px)
# =============================================================================


def draw_racing_green_door(c: Canvas, x0: int, y0: int = 81, w: int = 14, h: int = 27) -> None:
    """Victorian british_racing_green 4-panel door with white architrave, transom & granite steps."""
    # White stone architrave + cornice hood
    c.fill_rect(x0 - 2, y0 - 4, w + 4, 2, R("stone", 6))
    c.hline(x0 - 2, x0 + w + 1, y0 - 2, R("stone", 3))
    c.fill_rect(x0 - 1, y0 - 1, w + 2, h + 1, R("portland_ivory", 9))
    # Door leaf
    c.fill_rect(x0 + 1, y0 + 1, w - 2, h - 1, R("british_racing_green", 5))
    c.stroke_rect(x0 + 1, y0 + 1, w - 2, h - 1, R("british_racing_green", 1))
    # Glazed transom at top
    c.fill_rect(x0 + 2, y0 + 2, w - 4, 4, R("glass", 4))
    c.vline(x0 + w // 2, y0 + 2, y0 + 5, R("portland_ivory", 10))
    c.hline(x0 + 1, x0 + w - 2, y0 + 6, R("british_racing_green", 2))
    # Four recessed panels
    pw = (w - 6) // 2
    for py, ph in ((y0 + 8, 8), (y0 + 18, 7)):
        for px in (x0 + 2, x0 + 3 + pw):
            c.stroke_rect(px, py, pw, ph, R("british_racing_green", 2))
            c.hline(px + 1, px + pw - 2, py + ph - 1, R("british_racing_green", 8))
    # Brass doorknob & letterplate
    c.p(x0 + w - 4, y0 + 17, "gilded_brass", 12)
    c.hline(x0 + w // 2 - 1, x0 + w // 2 + 1, y0 + 16, R("gilded_brass", 10))
    # Clean 2-step white stone doorstep (y=107..111)
    c.fill_rect(x0 - 2, y0 + h - 1, w + 4, 2, R("stone", 6))
    c.fill_rect(x0 - 3, y0 + h + 1, w + 6, 2, R("stone", 4))
    c.hline(x0 - 3, x0 + w + 2, 111, R("stone", 0))


def _draw_rowhouse_common_moldings(c: Canvas, x0: int, x1: int) -> None:
    """Shared cornice (y=48..51), mid-belt stringcourse (y=75..77), and plinth (y=106..111) for zero-gap join."""
    c.fill_rect(x0, 48, x1 - x0 + 1, 1, R("stone", 6))
    c.fill_rect(x0, 49, x1 - x0 + 1, 2, R("portland_ivory", 9))
    c.fill_rect(x0, 51, x1 - x0 + 1, 1, R("stone", 1))
    # Belt course between stories
    c.hline(x0, x1, 75, R("stone", 5))
    c.hline(x0, x1, 76, R("stone", 3))
    # Plinth at bottom
    for x in range(x0, x1 + 1):
        c.p(x, 106, "stone", 5)
        c.p(x, 107, "stone", 4)
        c.p(x, 108, "pavement", 4 if (x % 10 != 0) else 2)
        c.p(x, 109, "pavement", 3)
        c.p(x, 110, "pavement", 1)
        c.p(x, 111, "stone", 0)


def build_25_rowhouse_terrace_a() -> Path:
    c = Canvas(128, 112, TRANSPARENT)

    # Smoking brick chimneys on left party wall (x=3..12) and center party wall (x=59..68)
    draw_brick_chimney(c, 3, 6, 10, 18, smoke=True)
    draw_brick_chimney(c, 59, 5, 10, 19, smoke=True)

    # Left house (x=0..63): Steep welsh_blue_slate roof (y=13..48) + single central dormer
    fill_slate_roof(c, 0, 13, 63, 48, taper_px=0, scallop_h=4)
    draw_gable_dormer(c, 32, 24, warm_lit=True)

    # Right house (x=64..127): Oxidized verdigris_mint standing-seam copper mansard roof (y=14..48) + twin dormers
    fill_verdigris_mansard(c, 64, 14, 127, 48)
    draw_gable_dormer(c, 81, 25, warm_lit=False)
    draw_gable_dormer(c, 109, 25, warm_lit=False)

    # 2-story brick walls across FULL width x=0..127 (zero-gap!)
    fill_brick_region(c, 0, 52, 63, 106, y_origin=52, seamless_w=128)
    fill_brick_region(c, 64, 52, 127, 106, y_origin=52, seamless_w=128)
    c.shadow_rect(0, 52, 127, 53, steps=1)
    _draw_rowhouse_common_moldings(c, 0, 127)

    # Raised party-wall brick pilaster at x=62..65
    for y in range(48, 107):
        c.p(62, y, "stone", 4 if y < 52 else 3)
        c.p(63, y, "brick", 5)
        c.p(64, y, "oxblood_brick", 4)
        c.p(65, y, "oxblood_brick", 1)

    # Left house windows & door (door at dx=1 -> x=16..31)
    draw_sash_window(c, 11, 57, 13, 15, flowerbox=False)
    draw_sash_window(c, 40, 57, 13, 15, flowerbox=False)
    draw_racing_green_door(c, 17, 81, w=14, h=27)
    draw_sash_window(c, 39, 81, 15, 16, flowerbox=True)

    # Right house windows & door (x=76..90)
    draw_sash_window(c, 75, 57, 13, 15, flowerbox=False)
    draw_sash_window(c, 103, 57, 13, 15, flowerbox=False)
    draw_racing_green_door(c, 76, 81, w=14, h=27)
    draw_sash_window(c, 101, 81, 16, 16, flowerbox=True)

    # Small wooden barrel beside party wall (x=56..61, y=99..109)
    c.fill_rect(56, 100, 6, 9, R("teak_varnish", 6))
    c.stroke_rect(56, 100, 6, 9, R("wood", 2))
    c.hline(56, 61, 102, R("boiler_soot", 3))
    c.hline(56, 61, 106, R("boiler_soot", 3))

    return save_v4_png(c, "sp-v4-rowhouse-terrace-a.png")


def build_26_rowhouse_terrace_b() -> Path:
    c = Canvas(128, 112, TRANSPARENT)

    # Left 6 tiles (x=0..95): Tall 2-story welsh_blue_slate townhouse flush at x=0 with terrace-a!
    draw_brick_chimney(c, 2, 5, 10, 19, smoke=True)
    draw_brick_chimney(c, 85, 7, 9, 17, smoke=False)
    fill_slate_roof(c, 0, 12, 95, 48, taper_px=0, scallop_h=4)
    draw_gable_dormer(c, 26, 24, warm_lit=True)
    draw_gable_dormer(c, 68, 24, warm_lit=True)

    fill_brick_region(c, 0, 52, 95, 106, y_origin=52, seamless_w=128)
    c.shadow_rect(0, 52, 95, 53, steps=1)
    _draw_rowhouse_common_moldings(c, 0, 95)

    # Right end stone quoins of main 2-story block at x=92..95
    for y in range(52, 106):
        w_q = 4 if ((y // 4) % 2 == 0) else 2
        c.hline(95 - w_q + 1, 95, y, R("stone", 3 if (y % 4 != 3) else 1))

    # Three upper sash windows + central door at dx=3 (x=48..63) + two ground flowerbox windows
    draw_sash_window(c, 13, 57, 13, 15, flowerbox=False)
    draw_sash_window(c, 42, 57, 13, 15, flowerbox=False)
    draw_sash_window(c, 70, 57, 13, 15, flowerbox=False)

    draw_sash_window(c, 12, 81, 16, 16, flowerbox=True)
    draw_racing_green_door(c, 49, 81, w=14, h=27)
    draw_sash_window(c, 69, 81, 16, 16, flowerbox=True)

    # Stepped-down 1.5-story brick + welsh_blue_slate side annex shed at x=96..126, y=42..111
    draw_brick_chimney(c, 103, 30, 8, 15, smoke=False)
    fill_slate_roof(c, 96, 42, 126, 66, taper_px=0, scallop_h=4)
    c.fill_rect(96, 66, 31, 2, R("portland_ivory", 9))
    c.hline(96, 126, 68, R("stone", 2))
    fill_brick_region(c, 96, 69, 125, 106, y_origin=52)
    c.shadow_rect(96, 69, 98, 106, steps=1)
    for x in range(96, 126):
        c.p(x, 106, "stone", 5)
        c.p(x, 107, "stone", 4)
        c.p(x, 108, "pavement", 4)
        c.p(x, 109, "pavement", 3)
        c.p(x, 110, "pavement", 1)
        c.p(x, 111, "stone", 0)
    draw_sash_window(c, 105, 76, 13, 15, flowerbox=False)
    # Rain barrel & creeping ivy at annex base
    draw_ivy_vine(c, 122, 69, 98, max_half_w=3, seed=97)
    c.fill_rect(97, 98, 8, 11, R("teak_varnish", 6))
    c.stroke_rect(97, 98, 8, 11, R("wood", 2))
    c.hline(97, 104, 101, R("boiler_soot", 3))
    c.hline(97, 104, 105, R("boiler_soot", 3))

    return save_v4_png(c, "sp-v4-rowhouse-terrace-b.png")


# =============================================================================
# 27. sp-v4-steam-pumpworks.png (10x8 = 160x128 px)
# =============================================================================


def build_27_steam_pumpworks() -> Path:
    c = Canvas(160, 128, TRANSPARENT)

    # 1) Overhead cast_iron_olive / verdigris_mint pipe header wrapping roof & extending right to x=159
    # Roof header at y=18..24 steps via elbow at x=142 to y=24..30 at x=142..159 so when bottom-aligned
    # with 7-tile-tall sp-v4-verdigris-tank-rig (+16px), y=24..30 mates dead-center with tank-rig y=8..14!
    draw_flanged_pipe_h(c, 34, 145, 18, thick=7, ramp="verdigris_mint", flange_every=18)
    draw_flanged_pipe_v(c, 140, 18, 30, thick=7, ramp="verdigris_mint", flange_every=10)
    draw_flanged_pipe_h(c, 140, 159, 24, thick=7, ramp="verdigris_mint", flange_every=10)
    draw_flanged_pipe_v(c, 34, 18, 34, thick=7, ramp="verdigris_mint", flange_every=12)
    draw_flanged_pipe_v(c, 128, 18, 34, thick=7, ramp="verdigris_mint", flange_every=12)

    # 2) Twin steaming brick chimneys (x=52..62 and x=96..106, y=6..28)
    draw_brick_chimney(c, 52, 6, 11, 22, smoke=True)
    draw_brick_chimney(c, 96, 6, 11, 22, smoke=True)

    # 3) Upper roof monitor & clerestory louver band (x=36..140, y=24..40) + pitched slate roof (x=22..156, y=36..58)
    fill_slate_roof(c, 36, 24, 140, 31, taper_px=3, scallop_h=3)
    c.fill_rect(38, 31, 100, 7, R("boiler_soot", 2))
    for lx in range(41, 136, 6):
        c.fill_rect(lx, 32, 4, 5, R("glass", 4))
        c.p(lx, 32, "glass", 6)
    fill_slate_roof(c, 22, 38, 156, 57, taper_px=9, scallop_h=4)
    c.fill_rect(21, 57, 137, 2, R("stone", 5))
    c.hline(21, 157, 59, R("stone", 1))

    # 4) Main brick hall facade (x=24..155, y=60..124)
    fill_brick_region(c, 24, 60, 155, 119, y_origin=60)
    c.shadow_rect(24, 60, 155, 62, steps=1)
    # Heavy stone corner quoins & base plinth
    for y in range(60, 120):
        wq = 5 if ((y // 5) % 2 == 0) else 3
        c.hline(24, 24 + wq - 1, y, R("stone", 4 if (y % 5 != 4) else 2))
        c.hline(155 - wq + 1, 155, y, R("stone", 3 if (y % 5 != 4) else 1))
    for x in range(23, 157):
        c.p(x, 120, "stone", 5)
        c.p(x, 121, "stone", 4)
        c.p(x, 122, "pavement", 4 if (x % 12 != 0) else 2)
        c.p(x, 123, "pavement", 3)
        c.p(x, 124, "pavement", 2)
        c.p(x, 125, "stone", 1)
        c.p(x, 126, "stone", 0)

    # 5) Grand central brick gable pediment (x=56..104, y=34..62) emblazoned with 8-spoke gilded_brass gear!
    for dy in range(28):
        hw = int(round(dy * 0.88))
        y = 34 + dy
        c.hline(80 - hw - 2, 80 + hw + 2, y, R("stone", 1))
        c.hline(80 - hw - 1, 80 + hw + 1, y, R("stone", 6 if dy < 4 else 5))
        if hw >= 3:
            fill_brick_region(c, 80 - hw + 2, y, 80 + hw - 2, y, y_origin=34)
    c.hline(55, 105, 61, R("stone", 5))
    c.hline(55, 105, 62, R("stone", 1))
    # Dark recessed circular medallion backing + 8-spoke brass gear wheel (cx=80, cy=50, r=9)
    fill_disc(c, 80, 50, 9.5, R("oxblood_brick", 2))
    draw_brass_gear(c, 80.0, 50.0, r=8.5, spokes=8)

    # 6) Two giant arched multi-pane industrial windows (x=34..54 and x=106..126, y=74..108)
    for wx0 in (34, 106):
        wcx = wx0 + 10
        # Brick/stone voussoir arch crown
        fill_disc(c, wcx, 84, 12.0, R("oxblood_brick", 7))
        c.p(wcx, 72, "stone", 5)
        c.fill_rect(wcx - 1, 72, 3, 3, R("stone", 5))
        fill_disc(c, wcx, 84, 9.8, R("boiler_soot", 2))
        c.fill_rect(wx0 + 1, 84, 19, 24, R("boiler_soot", 2))
        # Glass panes
        for y in range(76, 107):
            for x in range(wx0 + 2, wx0 + 19):
                if y < 84 and ((x - wcx) ** 2 + (y - 84) ** 2) > 8.5 ** 2:
                    continue
                if x in (wcx - 3, wcx + 3) or y in (84, 91, 98):
                    c.p(x, y, "boiler_soot", 2)
                else:
                    diag = (x - wx0 + y - 76) % 9
                    c.p(x, y, "glass", 5 if diag in (0, 1) else (4 if y < 92 else 3))
        c.fill_rect(wx0, 108, 21, 3, R("stone", 5))
        c.hline(wx0, wx0 + 20, 111, R("stone", 1))

    # 7) Central stone-quoined arched double iron doors (dx=4..5 -> x=64..95, y=76..126)
    fill_ellipse(c, 79.5, 90.0, 17.5, 15.0, R("stone", 4))
    c.fill_rect(62, 90, 36, 32, R("stone", 4))
    # Flanking dark cast-iron columns (x=63..67 and x=92..96, y=90..123)
    for px in (63, 92):
        c.fill_rect(px, 89, 5, 2, R("stone", 6))
        for y in range(91, 122):
            c.p(px, y, "boiler_soot", 1)
            c.p(px + 1, y, "pewter_zinc", 7)
            c.p(px + 2, y, "gunmetal_blue", 5)
            c.p(px + 3, y, "gunmetal_blue", 3)
            c.p(px + 4, y, "boiler_soot", 1)
        c.fill_rect(px - 1, 121, 7, 3, R("stone", 5))

    # Arched recessed iron double doors (x=69..90, y=81..123)
    fill_ellipse(c, 79.5, 91.0, 11.0, 10.0, R("boiler_soot", 2))
    c.fill_rect(69, 91, 22, 32, R("gunmetal_blue", 3))
    # Glazed fanlight & door windows
    for y in range(83, 91):
        for x in range(71, 89):
            if ((x - 79.5) / 9.2) ** 2 + ((y - 91.0) / 8.2) ** 2 <= 1.0:
                c.p(x, y, "glass", 5 if (x + y) % 4 == 0 else 3)
    c.hline(69, 90, 91, R("pewter_zinc", 6))
    c.vline(79, 83, 122, R("boiler_soot", 1))
    c.vline(80, 83, 122, R("boiler_soot", 1))
    for dx0 in (71, 81):
        c.fill_rect(dx0, 94, 8, 10, R("glass", 4))
        c.stroke_rect(dx0, 94, 8, 10, R("pewter_zinc", 6))
        c.fill_rect(dx0, 106, 8, 14, R("gunmetal_blue", 4))
        c.stroke_rect(dx0, 106, 8, 14, R("boiler_soot", 1))
    c.p(77, 108, "gilded_brass", 12)
    c.p(82, 108, "gilded_brass", 12)
    # Warm glowing keystone arch lamp at (80, 77)
    c.radiosity(80, 80, 16, 14, color_mode="gaslight", power=0.9)
    c.fill_rect(77, 74, 6, 6, R("boiler_soot", 2))
    c.fill_rect(78, 75, 4, 4, R("gaslight_amber", 13))
    # Stone entrance threshold
    c.fill_rect(64, 123, 32, 2, R("stone", 5))
    c.fill_rect(63, 125, 34, 2, R("pavement", 3))
    c.hline(63, 96, 127, R("stone", 0))

    # 8) Left-side auxiliary vertical iron/copper steam cylinder + warm furnace lantern (x=4..24, y=50..125)
    draw_flanged_pipe_h(c, 5, 24, 50, thick=6, ramp="verdigris_mint", flange_every=12)
    draw_flanged_pipe_v(c, 5, 50, 122, thick=6, ramp="verdigris_mint", flange_every=18)
    # Auxiliary pressure cylinder + glowing amber glass chamber (x=11..22, y=62..123)
    c.radiosity(17, 86, 16, 16, color_mode="gaslight", power=1.05)
    # Tapered riveted iron/brass dome & riser neck y=62..77
    c.fill_rect(15, 62, 4, 5, R("gunmetal_blue", 6))
    c.vline(16, 62, 66, R("pewter_zinc", 9))
    fill_ellipse(c, 16.5, 70.0, 4.5, 4.0, R("gunmetal_blue", 7))
    for y in range(70, 78):
        c.p(12, y, "boiler_soot", 2)
        c.p(13, y, "pewter_zinc", 9)
        c.p(14, y, "gunmetal_blue", 8)
        c.p(15, y, "gunmetal_blue", 6)
        c.p(16, y, "gunmetal_blue", 5)
        c.p(17, y, "gunmetal_blue", 4)
        c.p(18, y, "gunmetal_blue", 3)
        c.p(19, y, "boiler_soot", 2)
    c.hline(12, 19, 73, R("gilded_brass", 9))
    # Glowing lantern sight-glass chamber y=78..92
    c.fill_rect(11, 78, 12, 2, R("burnished_copper", 7))
    c.fill_rect(12, 80, 10, 11, R("boiler_soot", 2))
    for fy in range(81, 90):
        for fx in range(13, 21):
            d = abs(fx - 16) + abs(fy - 85)
            c.p(fx, fy, "gaslight_amber", 13 if d <= 2 else (11 if d <= 4 else 8))
    c.vline(16, 80, 90, R("boiler_soot", 2))
    c.fill_rect(11, 91, 12, 2, R("burnished_copper", 6))
    # Lower iron column & stone pedestal y=93..125
    for y in range(93, 118):
        c.p(14, y, "boiler_soot", 2)
        c.p(15, y, "pewter_zinc", 8)
        c.p(16, y, "gunmetal_blue", 6)
        c.p(17, y, "gunmetal_blue", 4)
        c.p(18, y, "boiler_soot", 2)
    c.fill_rect(12, 118, 10, 7, R("stone", 4))
    c.hline(12, 21, 118, R("stone", 6))
    c.hline(4, 23, 125, R("stone", 1))
    c.hline(4, 23, 126, R("stone", 0))

    # Wooden barrels at right corner (x=133..149, y=111..124) matching Image 2
    for bx in (133, 142):
        c.fill_rect(bx, 112, 8, 12, R("teak_varnish", 6))
        c.stroke_rect(bx, 112, 8, 12, R("wood", 2))
        c.vline(bx + 2, 113, 122, R("teak_varnish", 9))
        c.hline(bx, bx + 7, 115, R("boiler_soot", 3))
        c.hline(bx, bx + 7, 120, R("boiler_soot", 3))

    return save_v4_png(c, "sp-v4-steam-pumpworks.png")


# =============================================================================
# 28. sp-v4-verdigris-tank-rig.png (6x7 = 96x112 px)
# =============================================================================


def _draw_verdigris_tank(c: Canvas, x0: int, x1: int, y_cone: int, y_bot: int) -> None:
    w = x1 - x0 + 1
    cx = (x0 + x1) / 2.0
    # Conical riveted cap (y_cone .. y_cone + 9)
    y_cyl = y_cone + 9
    for y in range(y_cone, y_cyl):
        t = (y - y_cone) / 9.0
        hw = max(3, int(round((w / 2.0) * t)))
        xa, xb = int(round(cx - hw)), int(round(cx + hw))
        for x in range(xa, xb + 1):
            rel = (x - xa) / max(1, xb - xa)
            if x in (xa, xb):
                c.p(x, y, "verdigris_mint", 1)
            elif rel < 0.35:
                c.p(x, y, "verdigris_mint", 10 if rel > 0.15 else 7)
            elif rel < 0.7:
                c.p(x, y, "verdigris_mint", 7)
            else:
                c.p(x, y, "cast_iron_olive", 4)
    # Cylindrical body (y_cyl .. y_bot)
    for y in range(y_cyl, y_bot + 1):
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, w - 1)
            if x in (x0, x1) or y == y_bot:
                c.p(x, y, "verdigris_mint", 1)
            elif rel < 0.12:
                c.p(x, y, "verdigris_mint", 5)
            elif rel < 0.34:
                c.p(x, y, "verdigris_mint", 10 if rel < 0.25 else 9)
            elif rel < 0.62:
                c.p(x, y, "verdigris_mint", 7 if ((x + y) % 7 != 0) else 6)
            elif rel < 0.84:
                c.p(x, y, "verdigris_mint", 4)
            else:
                c.p(x, y, "cast_iron_olive", 3)
    # Riveted horizontal bands
    for by in (y_cyl, y_cyl + 16, y_cyl + 32, y_bot - 2):
        c.hline(x0, x1, by, R("cast_iron_olive", 2))
        c.hline(x0 + 1, x1 - 1, by + 1, R("verdigris_mint", 8))
        for rx in range(x0 + 3, x1 - 1, 4):
            c.p(rx, by + 1, "verdigris_mint", 11)
    # Vertical rivet seam + pressure gauge
    for ry in range(y_cyl + 2, y_bot - 2, 3):
        c.p(int(cx) - 4, ry, "cast_iron_olive", 3)
    fill_disc(c, int(cx) + 2, y_cyl + 10, 2.3, R("gilded_brass", 9))
    c.p(int(cx) + 2, y_cyl + 10, "portland_ivory", 11)


def build_28_verdigris_tank_rig() -> Path:
    c = Canvas(96, 112, TRANSPARENT)

    # 1) Thick flanged green/steel overhead pipe header (x=0..71, y=8..25) connecting dead-center at x=0, y=8..14
    # to bottom-aligned sp-v4-steam-pumpworks (x=159, y=24..30 -> 24-16 = 8)!
    draw_flanged_pipe_h(c, 0, 71, 8, thick=7, ramp="verdigris_mint", flange_every=18)
    # Drop-pipes into tank 1 (cx=36) and tank 2 (cx=68)
    draw_flanged_pipe_v(c, 33, 14, 24, thick=7, ramp="verdigris_mint", flange_every=8)
    draw_flanged_pipe_v(c, 65, 14, 24, thick=7, ramp="verdigris_mint", flange_every=8)
    # Secondary lower side return pipe loop (x=8..23, y=44..74) matching Image 2 right!
    draw_flanged_pipe_h(c, 8, 23, 44, thick=6, ramp="cast_iron_olive", flange_every=10)
    draw_flanged_pipe_v(c, 8, 44, 74, thick=6, ramp="cast_iron_olive", flange_every=14)

    # 2) Twin vertical cylindrical riveted verdigris_mint tanks (x=22..50 and x=54..82, y=19..73)
    _draw_verdigris_tank(c, 22, 50, 19, 73)
    _draw_verdigris_tank(c, 54, 82, 19, 73)

    # 3) Cross-braced structural gunmetal_blue steel trestle platform & legs (x=15..89, y=72..109)
    # Upper safety handrail (y=66..72)
    c.hline(16, 88, 66, R("pewter_zinc", 8))
    c.hline(16, 88, 69, R("gunmetal_blue", 5))
    for rx in (16, 34, 52, 70, 88):
        c.vline(rx, 66, 72, R("gunmetal_blue", 7))
    # Horizontal steel I-beam deck (y=72..77)
    c.fill_rect(15, 72, 75, 6, R("gunmetal_blue", 4))
    c.hline(15, 89, 72, R("pewter_zinc", 9))
    c.hline(15, 89, 77, R("boiler_soot", 1))
    for rx in range(18, 88, 6):
        c.p(rx, 74, "pewter_zinc", 8)

    # Diagonal X-bracing in two bays (x=21..51 and x=53..83, y=78..104)
    for xa, xb in ((22, 50), (54, 82)):
        for step in range(27):
            x_l = xa + step
            x_r = xb - step
            yb = int(round(78 + step * (25.0 / 26.0)))
            c.p(x_l, yb, "gunmetal_blue", 7)
            c.p(x_l, yb + 1, "boiler_soot", 2)
            c.p(x_r, yb, "gunmetal_blue", 6)
            c.p(x_r, yb + 1, "boiler_soot", 2)

    # Vertical steel H-columns at x=18..22, 50..54, 82..86 + concrete footing blocks (y=104..110)
    for lx in (18, 50, 82):
        for y in range(78, 105):
            c.p(lx, y, "boiler_soot", 1)
            c.p(lx + 1, y, "pewter_zinc", 8)
            c.p(lx + 2, y, "gunmetal_blue", 5)
            c.p(lx + 3, y, "gunmetal_blue", 3)
            c.p(lx + 4, y, "boiler_soot", 1)
        c.fill_rect(lx - 2, 104, 9, 6, R("stone", 4))
        c.hline(lx - 2, lx + 6, 104, R("stone", 6))
        c.hline(lx - 2, lx + 6, 109, R("stone", 1))
        c.hline(lx - 2, lx + 6, 110, R("stone", 0))

    # Horizontal lower steel tie beam at y=102..104
    c.fill_rect(22, 101, 61, 3, R("gunmetal_blue", 5))
    c.hline(22, 82, 101, R("pewter_zinc", 8))

    return save_v4_png(c, "sp-v4-verdigris-tank-rig.png")


# =============================================================================
# 29. sp-v4-compound-wall-4w.png (4x3 = 64x48 px, horizontally tileable!)
# =============================================================================


def build_29_compound_wall_4w() -> Path:
    c = Canvas(64, 48, TRANSPARENT)

    # 1) Right span x=14..63: Wooden/iron picket rail (y=11..21) + stone coping (y=21..24) + coursed stone wall (y=25..47)
    # Dark timber/iron rails & pickets matching Image 2 front retaining fence
    c.fill_rect(14, 14, 50, 2, R("teak_varnish", 6))
    c.hline(14, 63, 14, R("teak_varnish", 8))
    c.fill_rect(14, 18, 50, 2, R("wood", 4))
    for px in range(16, 64, 4):
        c.p(px, 11, "cedar", 5)
        c.fill_rect(px, 12, 2, 9, R("teak_varnish", 7))
        c.vline(px + 1, 12, 20, R("wood", 3))

    # Projecting dressed-stone coping ledge (y=21..24)
    c.fill_rect(14, 21, 50, 1, R("stone", 6))
    c.fill_rect(14, 22, 50, 2, R("stone", 4))
    c.fill_rect(14, 24, 50, 1, R("stone", 1))

    # Coursed ashlar stone retaining wall (y=25..47, x=14..63)
    for y in range(25, 48):
        ry = y - 25
        course = ry // 5
        cy = ry % 5
        for x in range(14, 64):
            if y == 47:
                c.p(x, y, "stone", 0)
            elif y == 46:
                c.p(x, y, "pavement", 1)
            elif cy == 4:
                c.p(x, y, "soot_mortar", 3)
            elif (x + (5 if course % 2 else 0)) % 10 == 0:
                c.p(x, y, "soot_mortar", 4)
            elif cy == 0:
                c.p(x, y, "stone", 5 if y > 26 else 3)
            else:
                n = hash2d(x // 10, course, 907) % 3
                c.p(x, y, "stone", 4 if n == 0 else (3 if n == 1 else 2))

    # 2) Left pier x=0..13: Brick + stone-capped pier (y=8..47)
    # Finial stone cap (y=8..15)
    c.fill_rect(4, 8, 6, 2, R("stone", 6))
    c.fill_rect(2, 10, 10, 2, R("stone", 5))
    c.fill_rect(0, 12, 14, 1, R("stone", 6))
    c.fill_rect(0, 13, 14, 2, R("stone", 4))
    c.fill_rect(0, 15, 14, 1, R("stone", 1))
    # Brick pier shaft (y=16..39) with stone mid-band
    fill_brick_region(c, 1, 16, 12, 39, y_origin=16)
    for y in range(16, 40):
        c.p(0, y, "stone", 4 if (y % 4 != 0) else 2)
        c.p(13, y, "oxblood_brick", 2)
    c.fill_rect(0, 22, 14, 2, R("stone", 5))
    c.hline(0, 13, 24, R("stone", 2))
    # Heavy stone pier base (y=40..47)
    c.fill_rect(0, 40, 14, 2, R("stone", 5))
    c.fill_rect(0, 42, 14, 4, R("pavement", 4))
    c.hline(0, 13, 46, R("pavement", 1))
    c.hline(0, 13, 47, R("stone", 0))
    # Pier cast shadow onto stone wall x=14..15
    c.shadow_rect(14, 25, 15, 45, steps=1)

    # 3) Lush english_ivy draping down the stones (x=28..48, y=22..44) keeping x=0 and x=63 tileable!
    draw_ivy_vine(c, 38, 22, 43, max_half_w=6, seed=112)

    return save_v4_png(c, "sp-v4-compound-wall-4w.png")


# =============================================================================
# 30. sp-v4-iron-gear-gate.png (4x4 = 64x64 px, center walkable!)
# =============================================================================


def build_30_iron_gear_gate() -> Path:
    c = Canvas(64, 64, TRANSPARENT)

    # 1) Left (rx=0: x=0..15) and Right (rx=3: x=48..63) sturdy brick gate piers + stone caps + pillar lanterns!
    for px0, px1, lcx in ((0, 15, 7), (48, 63, 56)):
        # Brick pier shaft y=20..56
        fill_brick_region(c, px0 + 1, 20, px1 - 1, 56, y_origin=20)
        for y in range(20, 57):
            c.p(px0, y, "brick", 5 if px0 == 0 else 4)
            c.p(px1, y, "oxblood_brick", 2)
        c.shadow_rect(px0 + 1, 20, px1 - 1, 21, steps=1)
        # Decorative stone belt band at y=37..39 (64-37=27px from bottom -> aligns pixel-flush with compound-wall-4w y=21!)
        c.fill_rect(px0, 37, 16, 2, R("stone", 5))
        c.hline(px0, px1, 39, R("stone", 2))
        # Stone pier cap y=16..20
        c.fill_rect(px0, 16, 16, 1, R("stone", 1))
        c.fill_rect(px0, 17, 16, 2, R("stone", 6))
        c.fill_rect(px0, 19, 16, 1, R("stone", 3))
        # Heavy stone base plinth y=57..63
        c.fill_rect(px0, 57, 16, 2, R("stone", 5))
        c.fill_rect(px0, 59, 16, 3, R("pavement", 4))
        c.hline(px0, px1, 62, R("pavement", 1))
        c.hline(px0, px1, 63, R("stone", 0))

        # Glowing gaslight_amber pillar lantern (y=2..16)
        c.radiosity(lcx, 9, 12, 12, color_mode="gaslight", power=0.95)
        c.p(lcx, 2, "gilded_brass", 12)
        c.fill_rect(lcx - 1, 3, 3, 1, R("boiler_soot", 2))
        c.hline(lcx - 4, lcx + 4, 4, R("boiler_soot", 2))
        c.hline(lcx - 3, lcx + 3, 5, R("pewter_zinc", 5))
        for ly in range(6, 13):
            c.p(lcx - 3, ly, "boiler_soot", 2)
            c.p(lcx + 3, ly, "boiler_soot", 2)
            for lx in range(lcx - 2, lcx + 3):
                d = abs(lx - lcx) + abs(ly - 9)
                c.p(lx, ly, "gaslight_amber", 13 if d <= 1 else (11 if d <= 3 else 8))
        c.fill_rect(lcx - 2, 13, 5, 2, R("boiler_soot", 2))
        c.fill_rect(lcx - 3, 15, 7, 1, R("pewter_zinc", 4))

    # 2) Center rx=1..2 (x=16..47): Overhead arched wrought-iron gate transom (y=12..31)
    for x in range(16, 48):
        nx = (x - 31.5) / 16.5
        ya = int(round(12.0 + 7.5 * (nx * nx)))
        # Curved wrought-iron arch top bar
        c.p(x, ya, "pewter_zinc", 8)
        c.p(x, ya + 1, "boiler_soot", 1)
        c.p(x, ya + 2, "gunmetal_blue", 4)
        # Spear finials along arch crest every 4px
        if x % 4 == 2 and 18 <= x <= 45:
            c.p(x, ya - 2, "gilded_brass", 11)
            c.p(x, ya - 1, "pewter_zinc", 7)
        # Vertical wrought-iron bars down to transom rail y=31
        if x % 3 == 1:
            c.vline(x, ya + 3, 29, R("boiler_soot", 2))
    # Horizontal wrought-iron transom rails at y=28..31
    c.hline(16, 47, 28, R("pewter_zinc", 6))
    c.hline(16, 47, 29, R("boiler_soot", 1))
    c.hline(16, 47, 31, R("boiler_soot", 2))

    # Central gilded_brass 8-spoke gear wheel medallion at (31.5, 21.5, r=7)
    fill_disc(c, 31.5, 21.5, 7.2, R("boiler_soot", 1))
    draw_brass_gear(c, 31.5, 21.5, r=6.6, spokes=8)

    # 3) Swung-open wrought-iron gate leaves hugging x=16..19 and x=44..47 (y=32..62)
    for gx0, gx1, is_l in ((16, 19, True), (44, 47, False)):
        c.fill_rect(gx0, 32, 4, 30, R("boiler_soot", 2))
        c.vline(gx0 + (2 if is_l else 1), 32, 61, R("pewter_zinc", 6))
        c.hline(gx0, gx1, 35, R("gilded_brass", 8))
        c.hline(gx0, gx1, 48, R("pewter_zinc", 7))
        c.hline(gx0, gx1, 58, R("gilded_brass", 8))
        c.p(gx1 if is_l else gx0, 46, "gilded_brass", 12)

    # Strictly enforce transparent walkable doorway x=20..43, y=32..63
    for y in range(32, 64):
        for x in range(20, 44):
            c.set(x, y, TRANSPARENT)
            assert c.get(x, y)[3] == 0

    return save_v4_png(c, "sp-v4-iron-gear-gate.png")


# =============================================================================
# 31. sp-v4-rose-tree-planter.png (4x5 = 64x80 px)
# =============================================================================


def build_31_rose_tree_planter() -> Path:
    c = Canvas(64, 80, TRANSPARENT)

    # 1) Raised rectangular dressed-stone planter curb (x=4..59, y=52..77)
    # Back & side stone curb rim (3/4 top-down perspective!)
    c.fill_rect(6, 52, 52, 4, R("stone", 4))
    c.hline(6, 57, 52, R("stone", 2))
    c.hline(6, 57, 53, R("stone", 5))
    # Dark soil bed inside curb (x=8..55, y=55..69)
    for y in range(55, 70):
        for x in range(8, 56):
            n = hash2d(x, y, 1009) % 4
            c.p(x, y, "soil", 1 if n < 2 else (2 if n == 2 else 0))

    # Left & right side curb walls stepping forward (x=4..8 and x=55..59, y=53..71)
    for sx0, sx1 in ((4, 8), (55, 59)):
        c.fill_rect(sx0, 54, 5, 17, R("stone", 5))
        c.vline(sx0, 54, 70, R("stone", 2))
        c.vline(sx1, 54, 70, R("stone", 2))

    # Lush low shrub border + bright rose_petal & crimson_enamel blooming roses inside planter (x=8..55, y=55..68)
    for by in range(55, 69, 2):
        for bx in range(8, 55, 2):
            # Keep center root zone slightly visible behind trunk
            if 27 <= bx <= 35 and 56 <= by <= 61:
                continue
            n = hash2d(bx, by, 1103) % 9
            c.p(bx, by + 1, "english_ivy", 2)
            c.p(bx + 1, by + 1, "english_ivy", 3)
            c.p(bx, by, "english_ivy", 8 if n < 4 else 6)
            c.p(bx + 1, by, "lawn", 4 if n < 5 else 2)
            if n in (6, 7):
                # Pink rose bloom
                c.p(bx, by - 1, "rose_petal", 11)
                c.p(bx + 1, by - 1, "rose_petal", 8)
                c.p(bx, by, "rose_petal", 6)
            elif n == 8:
                # Crimson rose bloom
                c.p(bx, by - 1, "crimson_enamel", 9)
                c.p(bx + 1, by - 1, "rose_petal", 9)

    # Front dressed-stone planter wall (x=4..59, y=69..77)
    c.fill_rect(4, 69, 56, 1, R("stone", 6))
    c.fill_rect(4, 70, 56, 1, R("stone", 5))
    for y in range(71, 76):
        for x in range(4, 60):
            if x in (4, 59):
                c.p(x, y, "stone", 2)
            elif y == 73 and (x % 10 != 0):
                c.p(x, y, "soot_mortar", 4)
            elif (x + (5 if y > 73 else 0)) % 10 == 0:
                c.p(x, y, "soot_mortar", 3)
            else:
                c.p(x, y, "stone", 4 if y < 74 else 3)
    c.hline(4, 59, 76, R("pavement", 1))
    c.hline(5, 58, 77, R("stone", 0))

    # 2) Gnarled boulevard tree trunk & root flare (x=26..37, y=36..62)
    for y in range(38, 62):
        flare = max(0, (y - 55) // 2)
        xa, xb = 28 - flare, 35 + flare
        for x in range(xa, xb + 1):
            rel = (x - xa) / max(1, xb - xa)
            if x in (xa, xb):
                c.p(x, y, "wood", 1)
            elif rel < 0.35:
                c.p(x, y, "cedar", 4 if (y % 4 != 0) else 3)
            elif rel < 0.68:
                c.p(x, y, "wood", 3 if ((x + y) % 3 != 0) else 2)
            else:
                c.p(x, y, "wood", 1)
    # Upper boughs forking into dark canopy underside
    draw_line(c, 29, 41, 21, 34, R("wood", 2))
    draw_line(c, 30, 41, 22, 34, R("wood", 3))
    draw_line(c, 34, 41, 42, 35, R("wood", 1))

    # 3) Layered multi-lobed Victorian boulevard tree crown (x=6..57, y=3..46)
    # 7 distinct sculpted bough lobes from back/bottom to sunlit upper-left apex!
    lobes = [
        # (cx, cy, rx, ry, light_bias)
        (19.0, 32.0, 12.5, 10.5, -1),  # Lower-left bough
        (44.0, 33.0, 12.5, 10.5, -2),  # Lower-right shaded bough
        (31.5, 35.0, 13.5, 10.0, -1),  # Lower-center front bough
        (17.5, 21.0, 11.5, 10.0, +1),  # Mid-left sunlit bough
        (45.5, 22.0, 11.0, 10.0, -1),  # Mid-right bough
        (31.0, 14.0, 14.0, 10.5, +1),  # Upper crown dome
        (26.5, 11.0, 10.0, 7.5, +2),   # Sunlit top-left apex
    ]
    # Base deep underside canopy volume first
    for lcx, lcy, lrx, lry, _ in lobes:
        fill_ellipse(c, lcx, lcy + 1.5, lrx, lry, R("foliage", 0))

    # Sculpted 2x2 / 3x2 broadleaf cluster tufts per lobe so every bough reads with crisp pixel-art volume!
    tuft_shapes = [
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1)],
        [(1, 0), (0, 1), (1, 1), (2, 1)],
        [(0, 0), (1, 0), (1, 1), (0, 2)],
    ]
    for l_idx, (lcx, lcy, lrx, lry, bias) in enumerate(lobes):
        # Dark lower crevice ring under each upper lobe so lobes separate cleanly in 3D
        if l_idx >= 2:
            for ty in range(int(lcy - lry), int(lcy + lry) + 1):
                for tx in range(int(lcx - lrx), int(lcx + lrx) + 1):
                    nx = (tx - lcx) / lrx
                    ny = (ty - lcy) / lry
                    if 0.72 <= nx * nx + ny * ny <= 1.02 and ny > 0.25:
                        c.p(tx, ty, "english_ivy", 1)

        for ty in range(int(lcy - lry + 1), int(lcy + lry - 1), 2):
            for tx in range(int(lcx - lrx + 1), int(lcx + lrx - 1), 2):
                nx = (tx - lcx) / lrx
                ny = (ty - lcy) / lry
                r2 = nx * nx + ny * ny
                if r2 > 0.92:
                    continue
                h = hash2d(tx, ty, 1201 + l_idx * 37)
                shape = tuft_shapes[h % len(tuft_shapes)]
                # Directional sunlight from upper-left (-0.55, -0.75)
                sun = (-0.55 * nx - 0.78 * ny) + bias * 0.22 + ((h % 5) - 2) * 0.06
                if sun > 0.48:
                    col_hi, col_lo = R("foliage", 6), R("foliage", 5)
                elif sun > 0.20:
                    col_hi, col_lo = R("english_ivy", 11), R("foliage", 4)
                elif sun > -0.08:
                    col_hi, col_lo = R("lawn", 4), R("english_ivy", 6)
                elif sun > -0.35:
                    col_hi, col_lo = R("english_ivy", 5), R("foliage", 2)
                else:
                    col_hi, col_lo = R("foliage", 2), R("english_ivy", 1)
                for ox, oy in shape:
                    px_x, px_y = tx + ox, ty + oy
                    if 4 <= px_x <= 59 and 2 <= px_y <= 46:
                        c.set(px_x, px_y, col_hi if (ox + oy == 0) else col_lo)

    return save_v4_png(c, "sp-v4-rose-tree-planter.png", urban_class=None)


# =============================================================================
# 32. sp-v4-banner-gaslamp.png (1x3 = 16x48 px)
# =============================================================================


def build_32_banner_gaslamp() -> Path:
    c = Canvas(16, 48, TRANSPARENT)

    # Stepped cast-iron octagonal base (x=4..11, y=41..47)
    c.hline(4, 11, 47, R("stone", 0))
    c.fill_rect(4, 45, 8, 2, R("boiler_soot", 2))
    c.hline(4, 11, 45, R("pewter_zinc", 6))
    c.fill_rect(5, 42, 6, 3, R("boiler_soot", 3))
    c.vline(6, 42, 44, R("pewter_zinc", 7))

    # Cast-iron fluted post (x=6..9, y=12..41)
    for y in range(12, 42):
        c.p(6, y, "boiler_soot", 1)
        c.p(7, y, "pewter_zinc", 7 if (y % 6 != 0) else 9)
        c.p(8, y, "boiler_soot", 4)
        c.p(9, y, "boiler_soot", 1)

    # Warm glowing gaslight_amber glass lantern at top (x=4..11, y=1..12)
    c.p(7, 1, "gilded_brass", 12)
    c.p(8, 1, "gilded_brass", 9)
    c.fill_rect(6, 2, 4, 1, R("boiler_soot", 2))
    c.hline(4, 11, 3, R("boiler_soot", 2))
    c.hline(4, 11, 4, R("pewter_zinc", 6))
    for y in range(5, 11):
        c.p(4, y, "boiler_soot", 2)
        c.p(11, y, "boiler_soot", 2)
        for x in range(5, 11):
            d = abs(x - 7.5) + abs(y - 7.5)
            c.p(x, y, "gaslight_amber", 13 if d < 2.0 else (11 if d < 3.2 else 8))
    c.fill_rect(5, 11, 6, 2, R("boiler_soot", 2))
    c.hline(5, 10, 11, R("gilded_brass", 9))

    # Brass crossbar (x=3..12, y=15) + vertical crimson_enamel pennant banner (x=4..11, y=16..31)
    c.hline(3, 12, 15, R("gilded_brass", 11))
    c.p(3, 15, "gilded_brass", 13)
    c.p(12, 15, "gilded_brass", 8)
    for y in range(16, 32):
        # Swallowtail V-notch at y=29..31 matching Image 2 avenue banners!
        for x in range(4, 12):
            if y == 31 and x not in (4, 5, 10, 11):
                continue
            if y == 30 and x in (7, 8):
                continue
            if x in (4, 11):
                c.p(x, y, "gilded_brass", 11 if x == 4 else 7)
            elif y >= 29:
                c.p(x, y, "gilded_brass", 10)
            elif x in (7, 8) and 19 <= y <= 25:
                # Golden vertical crest line in center of crimson banner
                c.p(x, y, "gilded_brass", 12 if x == 7 else 9)
            else:
                c.p(x, y, "crimson_enamel", 8 if x < 8 else 5)

    return save_v4_png(c, "sp-v4-banner-gaslamp.png")


# =============================================================================
# 33. sp-v4-laundry-picket.png (4x2 = 64x32 px)
# =============================================================================


def build_33_laundry_picket() -> Path:
    c = Canvas(64, 32, TRANSPARENT)

    # 1) Low wood/cedar picket fence along bottom (x=1..62, y=18..30) + grass tufts
    c.fill_rect(2, 21, 60, 2, R("wood", 3))
    c.hline(2, 61, 21, R("cedar", 5))
    c.fill_rect(2, 26, 60, 2, R("wood", 2))
    for px in range(2, 62, 4):
        c.p(px, 18, "cedar", 6)
        c.p(px + 1, 18, "cedar", 4)
        for y in range(19, 30):
            c.p(px, y, "cedar", 5 if y < 27 else 3)
            c.p(px + 1, y, "wood", 3 if y < 27 else 2)
    # Corner thicker fence posts at x=1..3 and x=60..62
    for fx in (1, 60):
        c.fill_rect(fx, 16, 3, 15, R("wood", 4))
        c.vline(fx, 16, 30, R("cedar", 6))
        c.hline(fx, fx + 2, 16, R("cedar", 6))
    # Small green grass & stone curb contact along bottom y=29..31
    for x in range(1, 63):
        n = hash2d(x, 30, 1307) % 5
        if n < 2:
            c.p(x, 29, "lawn", 4)
            c.p(x, 30, "english_ivy", 3)
        c.p(x, 31, "wood", 0)

    # 2) Two tall wooden clothesline posts at x=6..8 and x=55..57 (y=2..29)
    for lx in (6, 55):
        c.hline(lx - 1, lx + 3, 4, R("cedar", 5))
        for y in range(2, 30):
            c.p(lx, y, "cedar", 6)
            c.p(lx + 1, y, "teak_varnish", 6)
            c.p(lx + 2, y, "wood", 2)

    # 3) Sagging clothesline rope from (8, 5) to (55, 5)
    def rope_y(x: int) -> int:
        nx = (x - 31.5) / 23.5
        return int(round(7.0 - 2.0 * (nx * nx)))

    for x in range(8, 56):
        ry = rope_y(x)
        c.p(x, ry, "parchment_linen", 10)

    # Hanging Item 1 (x=12..23): Flapping portland_ivory white sheet
    for x in range(12, 24):
        top = rope_y(x) + 1
        bot = 19 + (1 if x in (15, 16, 20, 21) else 0)
        for y in range(top, bot + 1):
            if x in (12, 23) or y == bot:
                c.p(x, y, "coolwhite", 2)
            elif x in (16, 20):
                c.p(x, y, "portland_ivory", 8)
            else:
                c.p(x, y, "portland_ivory", 11 if x < 19 else 10)
    c.p(13, rope_y(13), "teak_varnish", 9)
    c.p(22, rope_y(22), "teak_varnish", 9)

    # Hanging Item 2 (x=27..38): Cobalt_enamel blue worker's shirt (with sleeves!)
    for x in range(27, 39):
        top = rope_y(x) + 1
        is_sleeve = x in (27, 28, 37, 38)
        bot = (top + 5) if is_sleeve else 18
        for y in range(top, bot + 1):
            if is_sleeve and y == bot:
                c.p(x, y, "cobalt_enamel", 2)
            elif not is_sleeve and (x in (29, 36) or y == bot):
                c.p(x, y, "cobalt_enamel", 3)
            elif x in (32, 33) and y < top + 3:
                # Collar V-neck
                c.p(x, y, "portland_ivory", 9)
            else:
                c.p(x, y, "cobalt_enamel", 8 if x < 34 else 6)
    c.p(29, rope_y(29), "teak_varnish", 9)
    c.p(36, rope_y(36), "teak_varnish", 9)

    # Hanging Item 3 (x=42..51): Crimson_enamel red cloth with white hem stripe
    for x in range(42, 52):
        top = rope_y(x) + 1
        bot = 17 + (1 if x > 46 else 0)
        for y in range(top, bot + 1):
            if x in (42, 51) or y == bot:
                c.p(x, y, "crimson_enamel", 3)
            elif y == bot - 2:
                c.p(x, y, "portland_ivory", 10)
            else:
                c.p(x, y, "crimson_enamel", 8 if x < 47 else 6)
    c.p(43, rope_y(43), "teak_varnish", 9)
    c.p(50, rope_y(50), "teak_varnish", 9)

    return save_v4_png(c, "sp-v4-laundry-picket.png")


# =============================================================================
# Main Entrypoint
# =============================================================================


BUILDERS = [
    build_17_viaduct_grand_stairs,
    build_18_viaduct_wall_ivy,
    build_19_viaduct_arch_workshop,
    build_20_viaduct_arch_passage,
    build_21_viaduct_arch_depot,
    build_22_viaduct_station,
    build_23_platform_stairs,
    build_24_rail_semaphore,
    build_25_rowhouse_terrace_a,
    build_26_rowhouse_terrace_b,
    build_27_steam_pumpworks,
    build_28_verdigris_tank_rig,
    build_29_compound_wall_4w,
    build_30_iron_gear_gate,
    build_31_rose_tree_planter,
    build_32_banner_gaslamp,
    build_33_laundry_picket,
]


def main() -> None:
    print(f"Generating 17 Steampunk v4 W02 sprites -> {OUT_DIR}")
    for fn in BUILDERS:
        p = fn()
        im = Image.open(p)
        print(f"  [OK] {p.name:36s} ({im.width:3d}x{im.height:<3d})")
    print("All 17 W02 sprites generated and verified cleanly.")


if __name__ == "__main__":
    main()
