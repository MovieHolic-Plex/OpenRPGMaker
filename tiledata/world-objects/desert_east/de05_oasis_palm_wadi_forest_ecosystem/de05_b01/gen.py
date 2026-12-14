#!/usr/bin/env python3
"""de05_b01 generator: 8 palette-locked 3/4 desert oasis ecosystem landmarks & trees (DE05).

Items:
  1. de-w05-elder-wadi-waterfall-palm (80x80, 5x5) — cascading blue/teal waterfall (>=8px vertical run)
  2. de-w05-elder-golden-frankincense (80x64, 5x4) — ancient frankincense + amber resin + sandstone shrine
  3. de-w05-grove-oasis-date-palms    (80x64, 5x4) — 4 overlapping curving 3/4 date palms + dates
  4. de-w05-arch-palm-bougainvillea   (80x64, 5x4) — walkable twin palm & bougainvillea arch (open x=24..55, y>=28)
  5. de-w05-tree-royal-date-palm      (64x64, 4x4) — tall curved diamond-ring date palm + golden dates
  6. de-w05-tree-twin-oasis-palm      (64x64, 4x4) — asymmetric diverging twin palms on mossy sandstone
  7. de-w05-tree-desert-acacia        (64x64, 4x4) — flat-topped tiered golden-green savanna acacia
  8. de-w05-tree-pomegranate-ripe     (48x64, 3x4) — lush oasis fruit tree with glossy crimson pomegranates
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared OPRN v5 + Derek Yu v3.1 Desert Oasis Primitives ───────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-6px chunky leaf, moss, blossom, or sandstone cluster (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def paint_rows(c: MaterialCanvas, cx: int, cy: int, rows: list[tuple[int, int, int, str, int]]) -> None:
    """Paint stepped horizontal pixel spans (dx, dy, w, mat, tone) around (cx, cy)."""
    for dx, dy, w, mat, tone in rows:
        c.HL(cx + dx, cy + dy, w, mat, tone)


def thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str,
    mat_mid: str,
    mat_shd: str,
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    horiz: bool = False,
) -> None:
    """Sculpt a curved 3-7px 3D root or bough with 45-deg top-left lighting."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            for o in range(-half, -half + w):
                px = int(round(cx)) + (0 if horiz else o)
                py = int(round(cy)) + (o if horiz else 0)
                frac = (o + half) / max(1, w - 1)
                if frac <= 0.32:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def draw_sandstone_outcrop(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    top_mat: str = "straw",
    front_mat: str = "rooftile",
    shd_mat: str = "soil",
    seed: int = 11,
) -> None:
    """Sculpt a layered 3/4 warm desert sandstone ledge with eroded strata & sunlit top plane."""
    for dy in range(top_h):
        inset = 2 if dy == 0 else (1 if dy in (1, top_h - 1) else 0)
        jl = h32(dy, 1, seed) % 2
        jr = h32(dy, 2, seed) % 2
        x0 = x + inset + jl
        x1 = x + w - inset - jr
        for px in range(x0, max(x0 + 2, x1)):
            nx = (px - x) / max(1.0, float(w - 1))
            mat, base_t = tex_cluster(px, y + dy, top_mat, 5 if nx < 0.55 else 4, s=seed, scale=3, amt=0.32)
            if dy == top_h - 1 and nx < 0.72:
                base_t = min(c.ramp_len(mat) - 1, 5)
            elif dy == 0:
                base_t = max(2, base_t - 1)
            c.P(px, y + dy, mat, base_t)

    for dy in range(front_h):
        py = y + top_h + dy
        inset = 1 if dy >= front_h - 2 else 0
        jl = h32(dy + 19, 3, seed) % 2
        jr = h32(dy + 23, 4, seed) % 2
        x0 = x + inset + jl
        x1 = x + w - inset - jr
        band = dy // 3
        for px in range(x0, max(x0 + 2, x1)):
            nx = (px - x) / max(1.0, float(w - 1))
            if dy == 0:
                # Overhang lip shadow under sunlit top slab
                c.P(px, py, shd_mat, 2 if nx < 0.5 else 1)
                continue
            if nx < 0.25:
                mat = "cedar" if band % 2 == 0 else front_mat
                t = 4
            elif nx < 0.64:
                mat = front_mat if band % 2 == 0 else "cedar"
                t = 3 if (px // 3 + band) % 3 != 0 else 4
            elif nx < 0.84:
                mat = shd_mat
                t = 2
            else:
                mat = shd_mat
                t = 1
            if dy % 4 == 3:
                # Horizontal sedimentary bedding seam
                mat, t = shd_mat, max(1, t - 1)
            c.P(px, py, mat, t)


def draw_date_palm_trunk(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    ring_period: int = 3,
    ring_phase: int = 0,
    cast_shadow_y_max: int = 0,
    shade_bias: int = 0,
) -> None:
    """Sculpt a curving 3/4 desert date palm trunk with diamond leaf-base scales & 45-deg sunlight."""
    steps = 64
    samples: list[tuple[float, float, float]] = []
    n_seg = len(pts) - 1
    for i in range(steps + 1):
        u = (i / steps) * n_seg
        k = min(n_seg - 1, int(u))
        t = u - k
        x0, y0, w0 = pts[k]
        x1, y1, w1 = pts[k + 1]
        samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w0 + (w1 - w0) * t))

    trunk_px: dict[tuple[int, int], tuple[float, float]] = {}
    arc = 0.0
    prev_x, prev_y, _ = samples[0]
    for sx, sy, hw in samples:
        arc += math.hypot(sx - prev_x, sy - prev_y)
        prev_x, prev_y = sx, sy
        r = max(1.6, hw)
        for py in range(int(math.floor(sy - 1.2)), int(math.ceil(sy + 1.2)) + 1):
            for px in range(int(math.floor(sx - r - 0.5)), int(math.ceil(sx + r + 0.5)) + 1):
                dx = (px + 0.5) - sx
                dy = (py + 0.5) - sy
                if abs(dx) <= r and abs(dy) <= 1.15:
                    nx = dx / max(1.0, r)
                    cur = trunk_px.get((px, py))
                    if cur is None or abs(dy) < 0.65:
                        trunk_px[(px, py)] = (nx, arc)

    for (px, py), (nx, s_arc) in trunk_px.items():
        row_idx = int(round(s_arc + ring_phase))
        # Staggered diamond-scale bark pattern characteristic of Phoenix dactylifera
        diamond = ((px + (row_idx // 2) * 2) % 4 in (0, 1)) and (row_idx % ring_period == 0)
        under_canopy = py <= cast_shadow_y_max

        if under_canopy:
            if nx < -0.20:
                mat, tone = "wood", max(1, 3 + shade_bias)
            elif nx < 0.35:
                mat, tone = "wood", max(1, 2 + shade_bias)
            else:
                mat, tone = "darkwood", 1
        elif diamond:
            if nx < -0.25:
                mat, tone = "cedar", max(2, 3 + shade_bias)
            elif nx < 0.35:
                mat, tone = "wood", max(1, 2 + shade_bias)
            else:
                mat, tone = "darkwood", 1
        else:
            if nx < -0.52:
                mat, tone = "cedar", max(3, 4 + shade_bias)
            elif nx < -0.10:
                mat, tone = ("straw" if (row_idx // 2) % 3 == 0 and shade_bias >= 0 else "cedar"), max(3, 5 + shade_bias)
            elif nx < 0.32:
                mat, tone = "cedar", max(2, 3 + shade_bias)
            elif nx < 0.70:
                mat, tone = "wood", max(1, 2 + shade_bias)
            else:
                mat, tone = "wood", 1
        c.P(px, py, mat, tone)


def draw_palm_frond(
    c: MaterialCanvas,
    hx: float,
    hy: float,
    tx: float,
    ty: float,
    *,
    arch_lift: float,
    width_mid: float,
    droop_pinnae: int = 3,
    lit_bias: int = 0,
    is_back: bool = False,
    dry_mat: str | None = None,
) -> None:
    """Sculpt a 3D arching pinnate date-palm frond out of stepped 2-4px leaflet tufts."""
    steps = 18
    spine: list[tuple[float, float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        arc_y = -4.0 * arch_lift * t * (1.0 - t)
        sx = hx + (tx - hx) * t
        sy = hy + (ty - hy) * t + arc_y
        profile = math.sin(math.pi * min(1.0, 0.12 + 0.88 * t))
        hw = max(1.4, width_mid * profile)
        spine.append((sx, sy, hw))

    vx, vy = tx - hx, ty - hy
    vlen = max(1.0, math.hypot(vx, vy))
    nx_perp, ny_perp = -vy / vlen, vx / vlen
    if nx_perp * (-0.7) + ny_perp * (-0.7) < 0:
        nx_perp, ny_perp = -nx_perp, -ny_perp

    base_mat = dry_mat or "foliage"
    sec_mat = "straw" if dry_mat else "green"

    # 1. Stepped 2-4px hanging pinnae teeth beneath the frond spine
    for idx in range(2, steps, 3):
        t = idx / steps
        sx, sy, hw = spine[idx]
        px = int(round(sx - nx_perp * (hw * 0.55)))
        py = int(round(sy + max(1.2, hw * 0.52)))
        drop = max(2, min(4, int(round(droop_pinnae * (0.65 + 0.5 * math.sin(math.pi * t))))))
        w_tuft = 3 if idx < steps - 3 else 2
        if is_back:
            c.R(px, py, w_tuft, drop, sec_mat, 1)
            c.HL(px, py, w_tuft, base_mat, 2)
        else:
            c.R(px, py, w_tuft, drop, base_mat, max(1, 2 + lit_bias))
            c.HL(px, py + drop - 1, w_tuft, sec_mat, 1)

    # 2. Main 3/4 arched leaf-plane mass with stepped directional value bands
    blade_px: dict[tuple[int, int], tuple[float, float]] = {}
    for idx, (sx, sy, hw) in enumerate(spine):
        t = idx / steps
        rx = int(math.ceil(hw + 1))
        for dy in range(-rx, rx + 1):
            for dx in range(-rx, rx + 1):
                along = (dx * vx + dy * vy) / vlen
                across = dx * nx_perp + dy * ny_perp
                if abs(along) <= 1.35 and -hw * 0.95 <= across <= hw * 0.85:
                    px, py = int(round(sx)) + dx, int(round(sy)) + dy
                    prev = blade_px.get((px, py))
                    if prev is None or across > prev[0]:
                        blade_px[(px, py)] = (across / max(1.0, hw), t)

    rmax = c.ramp_len(base_mat) - 1
    for (px, py), (na, t) in blade_px.items():
        if is_back:
            if na > 0.30 and t < 0.78:
                mat, tone = base_mat, min(rmax - 1, 3 + max(0, lit_bias))
            elif na > -0.22:
                mat, tone = sec_mat, 2 + max(0, lit_bias)
            else:
                mat, tone = sec_mat, 1
        else:
            if -0.15 <= na <= 0.25 and 0.08 <= t <= 0.82:
                mat, tone = base_mat, min(rmax, 5 + max(0, lit_bias))
                if t < 0.50 and lit_bias >= 0:
                    tone = rmax
            elif na > 0.25:
                mat = "moss" if (not dry_mat and int(t * 9) % 3 == 0) else base_mat
                tone = min(c.ramp_len(mat) - 1, 5 if (t < 0.65 and lit_bias >= 0) else 4)
            elif na > -0.45:
                mat, tone = base_mat, max(2, 3 + lit_bias)
            else:
                mat, tone = sec_mat, max(1, 2 + min(0, lit_bias))
        c.P(px, py, mat, tone)

    if not is_back and lit_bias >= 0:
        for idx in (4, 8, 11):
            sx, sy, hw = spine[idx]
            hx_c = int(round(sx + nx_perp * (hw * 0.22)))
            hy_c = int(round(sy + ny_perp * (hw * 0.22)))
            c.R(hx_c, hy_c, 3, 2, base_mat, min(rmax, 6 if idx <= 8 else 5))


def draw_date_bunch(c: MaterialCanvas, hx: int, hy: int, dx: int, drop: int = 7) -> None:
    """Sculpt a pendulous golden-orange date fruit bunch hanging from an orange spadix stalk."""
    # Arching golden-orange fruit stalk from crown heart
    sx = hx + dx
    c.line(hx, hy + 1, sx, hy + 3, "orange", 4)
    c.P(sx, hy + 2, "yellow", 4)
    # Chunky 3D tear-shaped cluster of golden-amber & ripe orange dates
    for ry in range(drop):
        py = hy + 3 + ry
        w = 4 if 1 <= ry <= drop - 2 else 2
        x0 = sx - w // 2
        for ox in range(w):
            px = x0 + ox
            is_left = ox < w // 2
            if ry <= 1:
                c.P(px, py, "yellow", 5 if is_left else 4)
            elif ry < drop - 2:
                mat = "yellow" if (is_left and ry % 2 == 0) else "orange"
                tone = 4 if is_left else (3 if ox < w - 1 else 2)
                c.P(px, py, mat, tone)
            else:
                c.P(px, py, "orange" if is_left else "red", 3 if is_left else 2)


def draw_date_palm_crown(
    c: MaterialCanvas,
    hx: int,
    hy: int,
    *,
    scale: float = 1.0,
    lean_x: int = 0,
    dates: list[tuple[int, int]] | None = None,
) -> None:
    """Assemble a lush 9-frond 3/4 desert date palm crown with hanging golden date bunches."""
    s = scale
    c.R(hx - int(6 * s), hy - int(3 * s), max(4, int(12 * s)), max(3, int(6 * s)), "foliage", 1)
    c.R(hx - int(4 * s), hy - int(4 * s), max(3, int(9 * s)), max(2, int(4 * s)), "green", 2)

    # Back-row 3/4 foreshortened fronds
    draw_palm_frond(c, hx - 1, hy - 1, hx - round(13 * s) + lean_x, hy - round(9 * s), arch_lift=3.4 * s, width_mid=3.1 * s, droop_pinnae=3, lit_bias=1, is_back=True)
    draw_palm_frond(c, hx, hy - 2, hx + round(2 * s) + lean_x, hy - round(11 * s), arch_lift=2.5 * s, width_mid=3.4 * s, droop_pinnae=2, lit_bias=1, is_back=True)
    draw_palm_frond(c, hx + 1, hy - 1, hx + round(13 * s) + lean_x, hy - round(8 * s), arch_lift=3.3 * s, width_mid=3.1 * s, droop_pinnae=3, lit_bias=0, is_back=True)

    # Wide lateral arching fronds
    draw_palm_frond(c, hx - 1, hy, hx - round(17 * s) + lean_x, hy + round(2 * s), arch_lift=5.0 * s, width_mid=3.7 * s, droop_pinnae=4, lit_bias=1)
    draw_palm_frond(c, hx + 1, hy, hx + round(17 * s) + lean_x, hy + round(3 * s), arch_lift=4.8 * s, width_mid=3.6 * s, droop_pinnae=4, lit_bias=-1)

    # Lower-side graceful drooping fronds
    draw_palm_frond(c, hx - 1, hy + 1, hx - round(13 * s) + lean_x, hy + round(10 * s), arch_lift=3.2 * s, width_mid=3.2 * s, droop_pinnae=3, lit_bias=0)
    draw_palm_frond(c, hx + 2, hy + 1, hx + round(13 * s) + lean_x, hy + round(11 * s), arch_lift=3.0 * s, width_mid=3.2 * s, droop_pinnae=4, lit_bias=-1)

    # Hanging golden date bunches tucked under front fronds
    if dates:
        for d_dx, d_drop in dates:
            draw_date_bunch(c, hx, hy + 1, d_dx, drop=d_drop)

    # Front-top 3/4 sunlit fronds overlapping crown center
    draw_palm_frond(c, hx, hy - 1, hx - round(8 * s) + lean_x, hy - round(5 * s), arch_lift=2.8 * s, width_mid=3.5 * s, droop_pinnae=2, lit_bias=1)
    draw_palm_frond(c, hx + 1, hy, hx + round(9 * s) + lean_x, hy + round(4 * s), arch_lift=2.7 * s, width_mid=3.1 * s, droop_pinnae=2, lit_bias=0)

    paint_rows(
        c,
        hx,
        hy - 1,
        [
            (-2, -1, 4, "foliage", 6),
            (-3, 0, 6, "foliage", 5),
            (-2, 1, 4, "moss", 4),
        ],
    )


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    accent_mat: str | None = None,
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt one distinct 3D serrated leaf/blossom lobe with own 45-deg top-left lighting."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry + 1, ry):
        ny = row / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.90))))
        if span < 2:
            continue
        band = (row + ry) // 2
        jl = (h32(band, 1, seed) % 3) - 1
        jr = (h32(band, 2, seed) % 3) - 1
        for x in range(cx - span + jl, cx + span + jr + 1):
            mask.add((x, cy + row))

    n_tabs = max(7, (rx + ry) // 2 + 1)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx = int(round(cx + math.cos(ang) * (rx - 0.5)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.5)))
        tw, th = 3 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))

    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in ("foliage", "green", "moss", "midori", "straw", "pink", "red"):
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.14
        lit = -0.52 * nx - 0.80 * ny + cj
        use_sec = h32(bx, by, seed + 31) % 3 == 0
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.52 or lit < -0.45:
            t = min(rmax, shd_t)
        elif lit < -0.08:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    fan_offsets = [
        (-rx // 2, -ry // 2, 4, 2, top_t, accent_mat or main_mat),
        (-2, -ry + 2, 4, 2, top_t, accent_mat or main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), main_mat),
        (-rx // 2 + 1, 0, 4, 3, mid_t + (1 if top_t >= 5 else 0), main_mat),
        (1, 1, 4, 2, mid_t, sec_mat),
    ]
    for ox, oy, fw, fh, ft, fmat in fan_offsets:
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if (dx in (0, fw - 1) and dy == fh - 1) or (fx + dx, fy + dy) not in mask:
                    continue
                c.P(fx + dx, fy + dy, fmat, tone)


def draw_bougainvillea_cluster(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, seed: int = 7) -> None:
    """Paint vivid stepped crimson-magenta-pink bougainvillea blossom clusters with tiny gold centers."""
    sculpt_tuft_lobe(
        c,
        cx,
        cy,
        rx,
        ry,
        main_mat="pink",
        sec_mat="red",
        accent_mat="pink",
        top_t=5,
        mid_t=3,
        shd_t=1,
        seed=seed,
    )
    # Crisp 2x2 / 3x2 petal bract highlights & tiny cream/yellow floral star pips (paired 2px so zero confetti)
    stamp_pad(c, cx - rx // 2, cy - ry // 2, 3, 2, "pink", 5)
    stamp_pad(c, cx + 1, cy - 1, 3, 2, "red", 4)
    c.HL(cx - 1, cy - 1, 2, "yellow", 5)


def cleanup_confetti_and_selout(
    c: MaterialCanvas,
    *,
    foliage_mats: set[str] | None = None,
) -> None:
    """Remove isolated 1px confetti and apply Derek Yu v3.1 45-deg top-left selective outline."""
    fmats = foliage_mats or {"foliage", "green", "moss", "midori", "pink", "yellow"}
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] == "ink":
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink":
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in fmats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.48) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            elif mat in ("teal", "blue", "coolwhite", "white"):
                # Keep cascading waterfall & pool crests bright!
                if dn_e and y >= c.h - 6:
                    c.P(x, y, mat, min(tone, 1))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, max(tone, 2))


# ── Item Builders (de05_b01) ──────────────────────────────────────────────────


def build_elder_wadi_waterfall_palm(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-elder-wadi-waterfall-palm (80x80): Grand sandstone cliff oasis + waterfall + date palms."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Tiered 3/4 Desert Sandstone Cliff Massif (left high terrace + right stepped canyon shoulder)
    draw_sandstone_outcrop(c, 5, 29, 34, 10, 26, top_mat="straw", front_mat="rooftile", shd_mat="soil", seed=101)
    draw_sandstone_outcrop(c, 45, 32, 29, 9, 25, top_mat="cream", front_mat="cedar", shd_mat="soil", seed=102)
    # Upper recessed wadi notch bridging the cliff lip at x=33..50, y=31..44
    draw_sandstone_outcrop(c, 32, 31, 18, 6, 16, top_mat="straw", front_mat="soil", shd_mat="darkwood", seed=103)

    # Lower stepped sandstone basin rim framing the emerald oasis pool (y=56..75)
    draw_sandstone_outcrop(c, 7, 56, 66, 7, 12, top_mat="cream", front_mat="rooftile", shd_mat="soil", seed=104)

    # 2. Emerald-Turquoise Oasis Plunge Pool (x=15..64, y=58..71 — rich 3/4 horizontal water plane)
    pool_pts = [(17, 59), (39, 57), (61, 59), (64, 65), (59, 71), (39, 72), (19, 71), (14, 65)]
    c.poly(
        pool_pts,
        lambda px, py: (
            ("teal", 2)
            if py <= 60
            else ("teal", 4 if (px + py) % 5 in (0, 1) else 3)
            if py <= 67
            else ("blue", 3 if px > 42 else 4)
        ),
    )
    # Wet dark stone inner wall above waterline + sparkling ripples
    c.HL(18, 58, 43, "soil", 1)
    stamp_pad(c, 21, 63, 6, 2, "teal", 5)
    stamp_pad(c, 49, 65, 6, 2, "teal", 5)
    stamp_pad(c, 30, 68, 7, 2, "blue", 5)

    # 3. Cascading Turquoise-Blue Wadi Waterfall (x=34..47, y=33..65 -> 32px continuous vertical water run!)
    # Upper feeder stream over wadi notch (y=32..36)
    for py in range(32, 37):
        for px in range(35, 46):
            c.P(px, py, "teal" if (px + py) % 2 == 0 else "blue", 4 if px < 41 else 3)
    c.HL(35, 36, 11, "teal", 5)  # foaming waterfall crest lip

    # Main vertical cascading water curtain (y=37..63, 27px unbroken blue/teal vertical run!)
    for py in range(37, 64):
        w_extra = 1 if py >= 50 else 0
        for px in range(34 - w_extra, 47 + w_extra):
            col_band = (px - 34) % 4
            streak = (py // 3 + col_band) % 4
            if px <= 35:
                mat, tone = "teal", 5 if streak != 0 else 4
            elif col_band in (0, 1):
                mat = "teal" if streak in (0, 1, 2) else "blue"
                tone = 5 if streak == 0 else 4
            else:
                mat = "blue" if streak in (0, 1) else "teal"
                tone = 4 if streak == 1 else 3
            # Mid-cliff rock step shelf splash at y=48..49
            if py in (48, 49) and 36 <= px <= 44:
                mat, tone = "teal", 5
            c.P(px, py, mat, tone)

    # Frothy plunge-pool foam collar & concentric turquoise ripples (y=61..66)
    stamp_pad(c, 32, 61, 16, 4, "teal", 5)
    stamp_pad(c, 35, 62, 10, 3, "coolwhite", 5)
    c.HL(28, 65, 24, "teal", 5)

    # 4. Lush Oasis Cliff Ferns, Moss Cushions & Waterside Reeds
    stamp_pad(c, 11, 28, 9, 4, "moss", 4)
    stamp_pad(c, 26, 36, 7, 4, "foliage", 4)
    stamp_pad(c, 48, 35, 7, 4, "foliage", 4)
    stamp_pad(c, 11, 56, 8, 4, "foliage", 5)
    stamp_pad(c, 60, 57, 8, 4, "green", 4)
    stamp_pad(c, 23, 71, 8, 4, "moss", 4)
    stamp_pad(c, 50, 71, 8, 4, "foliage", 3)

    # 5. Towering Elder Date Palm on Left Sandstone Cliff + Companion Palm on Right Terrace
    draw_date_palm_trunk(
        c,
        [(19.0, 32.0, 3.8), (17.5, 25.0, 3.2), (18.5, 18.0, 2.7), (22.0, 13.0, 2.4)],
        ring_period=3,
        cast_shadow_y_max=16,
    )
    draw_date_palm_trunk(
        c,
        [(59.0, 35.0, 3.5), (60.5, 28.0, 3.0), (59.5, 21.0, 2.5), (56.5, 16.0, 2.2)],
        ring_period=3,
        ring_phase=1,
        cast_shadow_y_max=19,
    )
    # Young leaning waterside palm at lower-left pool bank (y=58 -> hub (13, 40))
    draw_date_palm_trunk(
        c,
        [(16.5, 57.0, 2.8), (14.5, 50.0, 2.4), (13.0, 43.0, 2.1)],
        ring_period=3,
        ring_phase=2,
        cast_shadow_y_max=45,
    )

    draw_date_palm_crown(c, 22, 13, scale=1.08, lean_x=1, dates=[(-4, 7), (4, 8)])
    draw_date_palm_crown(c, 56, 16, scale=0.98, lean_x=-1, dates=[(-4, 7), (3, 6)])
    draw_date_palm_crown(c, 13, 42, scale=0.68, lean_x=-1, dates=[(2, 5)])

    cleanup_confetti_and_selout(c)
    c.foot_shadow(8, 75, 64, h=2, mat="ink", t=0)
    return c


def build_elder_golden_frankincense(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-elder-golden-frankincense (80x64): Ancient gnarled frankincense tree + amber resin + shrine."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Rear shaded golden-emerald umbrella foliage shelves
    sculpt_tuft_lobe(c, 20, 22, 13, 6, main_mat="foliage", sec_mat="moss", top_t=3, mid_t=2, shd_t=0, seed=201)
    sculpt_tuft_lobe(c, 58, 23, 13, 6, main_mat="foliage", sec_mat="green", top_t=3, mid_t=2, shd_t=0, seed=202)

    # 2. Warm Sandstone Terrace Plinth & Carved Oasis Incense Shrine (right-front x=48..69, y=38..58)
    draw_sandstone_outcrop(c, 12, 49, 56, 5, 6, top_mat="straw", front_mat="rooftile", shd_mat="soil", seed=205)
    # Miniature 3/4 carved sandstone desert shrine tucked beside the sacred roots
    c.box3(50, 37, 16, 5, 14, "cream", tt=5, ft=3, seed=207)
    c.HL(49, 37, 18, "straw", 5)
    c.HL(49, 42, 18, "rooftile", 2)
    # Arched shrine niche with glowing teal sacred tile & golden frankincense burner
    c.R(54, 44, 8, 9, "soil", 1)
    c.HL(55, 43, 6, "soil", 1)
    c.R(56, 45, 4, 3, "teal", 4)
    c.R(55, 49, 6, 3, "yellow", 4)
    c.HL(56, 48, 4, "orange", 5)

    # 3. Ancient Gnarled Multi-Stem Pale-Bark Frankincense Trunk & Sweeping Boughs
    thick_limb(c, [(33, 35, 6), (20, 27, 5), (10, 22, 4)], "cream", "cedar", "wood", lit_t=5, mid_t=4, shd_t=2, horiz=True)
    thick_limb(c, [(41, 35, 6), (54, 28, 5), (66, 23, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(36, 32, 5), (38, 21, 5)], "cream", "cedar", "wood", lit_t=5, mid_t=3, shd_t=1)

    # Bulbous twisted desert trunk base (x=24..47, y=31..57) with papery cream/cedar peeling bark
    for py in range(31, 58):
        tf = max(0.0, (py - 40) / 17.0)
        sway = int(round(math.sin((py - 31) * 0.22) * 2.0))
        xl = int(round(28 - 6 * tf)) + sway
        xr = int(round(44 + 5 * tf)) + sway
        w = max(5, xr - xl + 1)
        for px in range(xl, xr + 1):
            fx = (px - xl) / max(1, w - 1)
            peel = (py // 4 + px // 3) % 3
            if fx < 0.26:
                c.P(px, py, "cream" if peel == 0 else "cedar", 5)
            elif fx < 0.56:
                c.P(px, py, "cedar", 4 if peel != 2 else 3)
            elif fx < 0.80:
                c.P(px, py, "wood", 2)
            else:
                c.P(px, py, "darkwood", 1)

    # Sweeping root claws gripping the sandstone terrace
    thick_limb(c, [(27, 48, 5), (20, 54, 5), (15, 58, 4)], "cream", "cedar", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 49, 5), (35, 56, 5), (34, 59, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(43, 48, 5), (48, 54, 4), (51, 58, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # 4. Glowing Golden Amber Frankincense Resin Tears Oozing on Trunk & Limbs!
    for rx, ry in ((30, 38), (35, 44), (40, 40), (23, 27), (50, 28)):
        c.R(rx, ry, 3, 4, "orange", 4)
        c.R(rx, ry, 2, 2, "yellow", 5)
        c.P(rx + 1, ry + 3, "yellow", 4)

    # 5. Wide Emerald-and-Gold Umbrella Canopy (sunlit golden-straw & chartreuse plates over lush green!)
    sculpt_tuft_lobe(c, 12, 20, 10, 5, main_mat="foliage", sec_mat="moss", accent_mat="straw", top_t=5, mid_t=3, shd_t=1, seed=211)
    sculpt_tuft_lobe(c, 67, 21, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=4, mid_t=3, shd_t=1, seed=212)
    sculpt_tuft_lobe(c, 28, 22, 12, 6, main_mat="foliage", sec_mat="moss", accent_mat="straw", top_t=5, mid_t=3, shd_t=1, seed=213)
    sculpt_tuft_lobe(c, 50, 22, 12, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=214)

    sculpt_tuft_lobe(c, 19, 13, 12, 5, main_mat="moss", sec_mat="foliage", accent_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=215)
    sculpt_tuft_lobe(c, 40, 14, 14, 6, main_mat="foliage", sec_mat="moss", accent_mat="yellow", top_t=6, mid_t=4, shd_t=1, seed=216)
    sculpt_tuft_lobe(c, 60, 14, 12, 5, main_mat="moss", sec_mat="foliage", accent_mat="straw", top_t=5, mid_t=3, shd_t=1, seed=217)

    sculpt_tuft_lobe(c, 29, 8, 12, 5, main_mat="moss", sec_mat="straw", accent_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=218)
    sculpt_tuft_lobe(c, 49, 8, 12, 5, main_mat="foliage", sec_mat="moss", accent_mat="yellow", top_t=6, mid_t=4, shd_t=1, seed=219)

    # Desert herbs & golden resin offerings around base
    stamp_pad(c, 14, 48, 6, 3, "moss", 4)
    stamp_pad(c, 25, 56, 7, 3, "foliage", 4)
    stamp_pad(c, 43, 56, 6, 3, "moss", 3)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(13, 59, 55, h=2, mat="ink", t=0)
    return c


def build_grove_oasis_date_palms(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-grove-oasis-date-palms (80x64): Cluster of 4 overlapping 3/4 curving date palms."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Shared 3/4 Sandstone & Oasis Turf Hummock (x=15..65, y=49..59)
    draw_sandstone_outcrop(c, 16, 50, 48, 4, 6, top_mat="straw", front_mat="cedar", shd_mat="soil", seed=301)
    stamp_pad(c, 18, 49, 10, 3, "moss", 4)
    stamp_pad(c, 50, 49, 10, 3, "foliage", 3)

    # 2. Four Y-Staggered Diverging Date Palm Trunks (back-to-front depth order!)
    # Palm 1 (Back-center-left patriarch, base y=51 -> hub (31, 13))
    draw_date_palm_trunk(
        c,
        [(35.0, 51.0, 3.3), (34.0, 40.0, 2.8), (32.5, 27.0, 2.4), (31.0, 14.0, 2.1)],
        ring_period=3,
        ring_phase=0,
        cast_shadow_y_max=19,
        shade_bias=-1,
    )
    # Palm 2 (Back-right sweeping palm, base y=52 -> hub (57, 17))
    draw_date_palm_trunk(
        c,
        [(46.0, 52.0, 3.3), (49.0, 41.0, 2.8), (53.5, 29.0, 2.4), (57.0, 17.5, 2.1)],
        ring_period=3,
        ring_phase=1,
        cast_shadow_y_max=22,
    )
    # Palm 3 (Front-left graceful curving palm, base y=56 -> hub (17, 23))
    draw_date_palm_trunk(
        c,
        [(27.0, 56.0, 3.5), (23.5, 45.0, 2.9), (19.5, 34.0, 2.5), (17.5, 23.5, 2.2)],
        ring_period=3,
        ring_phase=2,
        cast_shadow_y_max=28,
    )
    # Palm 4 (Front-right shorter young oasis palm, base y=57 -> hub (47, 30))
    draw_date_palm_trunk(
        c,
        [(42.0, 57.0, 3.1), (44.0, 48.0, 2.6), (46.0, 39.0, 2.3), (47.0, 30.5, 2.0)],
        ring_period=3,
        ring_phase=0,
        cast_shadow_y_max=34,
    )

    # Lush oasis fern & grass tufts around the 4-trunk root collar
    stamp_pad(c, 20, 55, 8, 4, "foliage", 4)
    stamp_pad(c, 32, 55, 9, 4, "moss", 4)
    stamp_pad(c, 47, 56, 8, 4, "green", 3)

    # 3. Four Overlapping Layered Palm Crowns & Golden Date Bunches (painted back-to-front!)
    draw_date_palm_crown(c, 31, 13, scale=0.98, lean_x=0, dates=[(-4, 7), (4, 7)])
    draw_date_palm_crown(c, 57, 17, scale=0.96, lean_x=1, dates=[(-4, 7), (3, 6)])
    draw_date_palm_crown(c, 17, 23, scale=0.88, lean_x=-1, dates=[(-3, 6), (4, 7)])
    draw_date_palm_crown(c, 47, 30, scale=0.76, lean_x=1, dates=[(-3, 6), (3, 5)])

    cleanup_confetti_and_selout(c)
    c.foot_shadow(16, 59, 48, h=2, mat="ink", t=0)
    return c


def build_arch_palm_bougainvillea(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-arch-palm-bougainvillea (80x64): Walkable twin-palm & bougainvillea arch (open x=24..55, y>=28)."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Left & Right Carved Sandstone Oasis Pier Plinths (strictly outside x=24..55!)
    # Left pier plinth: x=3..22, y=49..59
    draw_sandstone_outcrop(c, 3, 49, 19, 4, 7, top_mat="straw", front_mat="rooftile", shd_mat="soil", seed=401)
    # Right pier plinth (staggered 2px higher for 3/4 depth): x=58..77, y=47..57
    draw_sandstone_outcrop(c, 58, 47, 19, 4, 7, top_mat="cream", front_mat="cedar", shd_mat="soil", seed=402)

    # 2. Twin Inward-Arching Date Palm Trunks Forming Living Oasis Gateway
    # Left trunk: rooted at x=12..19, y=54 -> rises along x=13..20 up to y=26, then arches into crown at (24, 15)
    draw_date_palm_trunk(
        c,
        [(14.0, 53.0, 3.6), (14.5, 42.0, 3.1), (16.5, 30.0, 2.7), (22.0, 17.0, 2.4)],
        ring_period=3,
        ring_phase=0,
        cast_shadow_y_max=21,
    )
    # Right trunk: rooted at x=61..68, y=51 -> rises along x=60..67 up to y=26, then arches into crown at (56, 15)
    draw_date_palm_trunk(
        c,
        [(65.5, 51.0, 3.6), (65.0, 40.0, 3.1), (63.0, 29.0, 2.7), (57.5, 17.0, 2.4)],
        ring_period=3,
        ring_phase=1,
        cast_shadow_y_max=21,
    )

    # Braided woody bougainvillea lianas climbing both palm piers & spanning overhead arch (y=11..24)
    thick_limb(c, [(17, 48, 3), (18, 35, 3), (22, 23, 4), (33, 16, 5), (47, 16, 5), (58, 23, 4), (62, 35, 3), (63, 47, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(24, 21, 4), (35, 14, 4), (45, 14, 4), (56, 21, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)

    # 3. Twin Arching Palm Crowns & Overhead Emerald Canopy Bridge (all center fronds stay y <= 26!)
    draw_date_palm_crown(c, 21, 15, scale=0.88, lean_x=-2, dates=[(-4, 6)])
    draw_date_palm_crown(c, 58, 15, scale=0.88, lean_x=2, dates=[(4, 6)])
    # Center spanning emerald foliage cushions above the arch keystone (y=6..23)
    sculpt_tuft_lobe(c, 33, 14, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=411)
    sculpt_tuft_lobe(c, 47, 14, 9, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=412)
    sculpt_tuft_lobe(c, 40, 10, 10, 5, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=413)

    # 4. Vivid Magenta-Pink & Crimson Bougainvillea Blossom Garlands (overhead arch + pier bases!)
    draw_bougainvillea_cluster(c, 28, 17, 7, 5, seed=421)
    draw_bougainvillea_cluster(c, 40, 15, 8, 5, seed=422)
    draw_bougainvillea_cluster(c, 52, 17, 7, 5, seed=423)
    draw_bougainvillea_cluster(c, 18, 25, 5, 5, seed=424)
    draw_bougainvillea_cluster(c, 61, 25, 5, 5, seed=425)
    # Lush flowering pier shrubs framing left & right entrance stones
    sculpt_tuft_lobe(c, 11, 48, 6, 4, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=426)
    draw_bougainvillea_cluster(c, 10, 45, 5, 4, seed=427)
    sculpt_tuft_lobe(c, 68, 46, 6, 4, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=428)
    draw_bougainvillea_cluster(c, 69, 43, 5, 4, seed=429)

    # Strictly clear the walkable 2-tile center corridor (x=24..55, y>=28) BEFORE sel-out so arch soffit gets clean rim!
    c.R(24, 28, 32, 36, None)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(4, 59, 18, h=2, mat="ink", t=0)
    c.foot_shadow(58, 57, 18, h=2, mat="ink", t=0)
    c.R(24, 28, 32, 36, None)
    return c


def build_tree_royal_date_palm(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-tree-royal-date-palm (64x64): Tall curved 3/4 desert date palm + golden dates."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Warm Sandstone & Oasis Turf Root Mound (occupying bottom middle & flanking root toes cleanly)
    draw_sandstone_outcrop(c, 14, 51, 36, 4, 5, top_mat="straw", front_mat="cedar", shd_mat="soil", seed=501)
    stamp_pad(c, 10, 54, 8, 4, "foliage", 4)
    stamp_pad(c, 46, 54, 8, 4, "moss", 3)
    stamp_pad(c, 20, 50, 8, 3, "moss", 4)

    # 2. Graceful S-Curved Diamond-Ring Date Palm Trunk (y=54 -> crown hub (33, 18))
    draw_date_palm_trunk(
        c,
        [
            (30.0, 54.0, 3.8),
            (27.5, 45.0, 3.2),
            (28.0, 35.0, 2.8),
            (30.8, 26.0, 2.4),
            (33.0, 18.0, 2.2),
        ],
        ring_period=3,
        ring_phase=0,
        cast_shadow_y_max=23,
    )
    # Flared woody root collar spurs
    paint_rows(
        c,
        30,
        54,
        [
            (-5, 0, 10, "cedar", 4),
            (-6, 1, 12, "wood", 3),
            (-5, 2, 11, "wood", 2),
        ],
    )

    # 3. Layered Emerald Pinnate Frond Crown (spanning all 4 columns x=6..58) + Hanging Orange-Gold Dates
    draw_date_palm_crown(
        c,
        33,
        18,
        scale=1.18,
        lean_x=0,
        dates=[(-6, 8), (5, 8), (0, 6)],
    )
    # Extra lower-outer sweeping frond tips reaching into y=32..36 of outer columns for full 4x4 canopy presence
    draw_palm_frond(c, 31, 20, 9, 36, arch_lift=3.0, width_mid=3.2, droop_pinnae=3, lit_bias=0)
    draw_palm_frond(c, 35, 20, 55, 37, arch_lift=2.8, width_mid=3.2, droop_pinnae=3, lit_bias=-1)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(11, 59, 42, h=2, mat="ink", t=0)
    return c


def build_tree_twin_oasis_palm(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-tree-twin-oasis-palm (64x64): Two asymmetric diverging 3/4 palms on mossy sandstone."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Mossy Layered Sandstone Root Boulder Cluster (x=15..49, y=49..59)
    draw_sandstone_outcrop(c, 16, 49, 32, 5, 6, top_mat="cream", front_mat="rooftile", shd_mat="soil", seed=601)
    stamp_pad(c, 18, 48, 10, 4, "moss", 5)
    stamp_pad(c, 37, 49, 9, 4, "foliage", 4)
    stamp_pad(c, 26, 56, 10, 3, "moss", 3)

    # 2. Back Taller Right-Diverging Palm (base y=51 -> hub (43, 17))
    draw_date_palm_trunk(
        c,
        [(35.0, 51.0, 3.4), (37.0, 42.0, 2.9), (40.0, 30.0, 2.5), (43.0, 17.5, 2.1)],
        ring_period=3,
        ring_phase=1,
        cast_shadow_y_max=22,
    )

    # 3. Front Shorter Left-Diverging Palm (staggered forward at y=55 -> hub (19, 27))
    draw_date_palm_trunk(
        c,
        [(28.0, 55.0, 3.6), (25.0, 46.0, 3.0), (21.5, 36.5, 2.5), (19.0, 27.0, 2.2)],
        ring_period=3,
        ring_phase=2,
        cast_shadow_y_max=31,
    )

    # 4. Twin Asymmetric Crowns & Golden Dates
    draw_date_palm_crown(c, 43, 17, scale=1.02, lean_x=1, dates=[(-4, 7), (4, 7)])
    draw_date_palm_crown(c, 19, 27, scale=0.90, lean_x=-1, dates=[(-3, 6), (4, 6)])

    cleanup_confetti_and_selout(c)
    c.foot_shadow(15, 59, 34, h=2, mat="ink", t=0)
    return c


def build_tree_desert_acacia(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-tree-desert-acacia (64x64): Broad flat-topped 3/4 golden-green savanna acacia."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Dry Sandstone & Savanna Grass Root Base (x=12..52, y=52..59)
    draw_sandstone_outcrop(c, 15, 52, 34, 4, 4, top_mat="straw", front_mat="cedar", shd_mat="soil", seed=701)
    stamp_pad(c, 10, 53, 8, 4, "straw", 4)
    stamp_pad(c, 46, 53, 8, 4, "moss", 3)

    # 2. Forked Darkwood Savanna Trunk & Diagonal Structural Umbrella Boughs
    # Wide upper-lateral boughs reaching outer columns x=8..56 at y=22..35
    thick_limb(c, [(29, 39, 5), (20, 31, 4), (10, 24, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(34, 39, 5), (44, 32, 4), (54, 26, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(31, 37, 5), (27, 25, 4), (24, 17, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(33, 37, 5), (38, 25, 4), (41, 18, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # Main forked darkwood trunk (y=36..56)
    thick_limb(c, [(31, 36, 7), (32, 46, 7), (31, 55, 8)], "wood", "darkwood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(28, 51, 4), (22, 56, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 51, 4), (41, 56, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 3. Sunlit Flat-Topped Tiered Savanna Leaf Plates (wide horizontal 3/4 umbrella shelves!)
    # Lower lateral savanna shelves (x=3..28 and x=36..61, y=19..30)
    sculpt_tuft_lobe(c, 14, 23, 11, 5, main_mat="foliage", sec_mat="moss", accent_mat="straw", top_t=5, mid_t=3, shd_t=1, seed=711)
    sculpt_tuft_lobe(c, 50, 25, 11, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=4, mid_t=3, shd_t=1, seed=712)

    # Mid-wide umbrella bridge plate (x=10..54, y=13..23)
    sculpt_tuft_lobe(c, 22, 17, 13, 5, main_mat="moss", sec_mat="foliage", accent_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=713)
    sculpt_tuft_lobe(c, 42, 18, 13, 5, main_mat="foliage", sec_mat="moss", accent_mat="straw", top_t=5, mid_t=3, shd_t=1, seed=714)

    # Upper flat-topped golden-chartreuse crown table (x=13..51, y=6..15)
    sculpt_tuft_lobe(c, 26, 10, 13, 4, main_mat="moss", sec_mat="straw", accent_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=715)
    sculpt_tuft_lobe(c, 39, 11, 12, 4, main_mat="moss", sec_mat="foliage", accent_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=716)
    # Crisp flat-top sunlit golden-yellow savanna crest pads
    stamp_pad(c, 18, 7, 9, 2, "yellow", 4)
    stamp_pad(c, 29, 7, 10, 2, "straw", 5)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(13, 58, 38, h=2, mat="ink", t=0)
    return c


def draw_pomegranate_fruit(c: MaterialCanvas, cx: int, cy: int, *, ripe_t: int = 4) -> None:
    """Paint a chunky 4x4 3D glossy crimson pomegranate with specular pip & tiny crown calyx."""
    c.R(cx, cy, 4, 3, "red", ripe_t - 1)
    c.HL(cx + 1, cy + 3, 2, "maple", 2)  # calyx crown at bottom
    c.VL(cx + 3, cy, 3, "maple", 2)      # shaded right curve
    c.R(cx, cy, 2, 2, "red", ripe_t)
    c.P(cx, cy, "pink", 4)               # glossy sunlit pip (paired with red[4])


def build_tree_pomegranate_ripe(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-tree-pomegranate-ripe (48x64): 3/4 lush oasis fruit tree dotted with crimson pomegranates."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Rear deep emerald orchard foliage pockets
    sculpt_tuft_lobe(c, 13, 26, 9, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=801)
    sculpt_tuft_lobe(c, 35, 27, 9, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=802)

    # 2. Oasis Sandstone Border & Mossy Orchard Root Mound (x=8..40, y=51..59)
    draw_sandstone_outcrop(c, 10, 52, 28, 3, 4, top_mat="straw", front_mat="cedar", shd_mat="soil", seed=803)
    stamp_pad(c, 6, 54, 7, 3, "moss", 4)
    stamp_pad(c, 35, 54, 7, 3, "foliage", 3)

    # 3. Twisted Multi-Stem Warm Orchard Trunk (y=33..56)
    thick_limb(c, [(22, 41, 4), (14, 32, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(26, 41, 4), (34, 33, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(23, 35, 6), (22, 46, 6), (20, 55, 5)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 37, 5), (27, 47, 5), (29, 55, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # 4. Lush Multi-Lobed Oasis Emerald Crown (x=3..44, y=6..36)
    sculpt_tuft_lobe(c, 11, 25, 8, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=811)
    sculpt_tuft_lobe(c, 37, 26, 8, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=812)
    sculpt_tuft_lobe(c, 24, 27, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=813)

    sculpt_tuft_lobe(c, 15, 17, 9, 6, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=814)
    sculpt_tuft_lobe(c, 33, 18, 9, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=815)
    sculpt_tuft_lobe(c, 24, 18, 10, 6, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=816)

    sculpt_tuft_lobe(c, 20, 10, 8, 5, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=817)
    sculpt_tuft_lobe(c, 29, 11, 8, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=4, shd_t=1, seed=818)

    # 5. Chunky Glossy Crimson Pomegranates Hanging Across Boughs (+ 1 fallen fruit at base!)
    for fx, fy, rt in (
        (8, 25, 5),
        (17, 21, 5),
        (27, 15, 5),
        (22, 27, 4),
        (33, 22, 4),
        (38, 27, 4),
        (14, 12, 5),
        (13, 52, 4),
    ):
        draw_pomegranate_fruit(c, fx, fy, ripe_t=rt)

    cleanup_confetti_and_selout(c, foliage_mats={"foliage", "green", "moss"})
    c.foot_shadow(9, 58, 30, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "de-w05-elder-wadi-waterfall-palm": build_elder_wadi_waterfall_palm,
    "de-w05-elder-golden-frankincense": build_elder_golden_frankincense,
    "de-w05-grove-oasis-date-palms": build_grove_oasis_date_palms,
    "de-w05-arch-palm-bougainvillea": build_arch_palm_bougainvillea,
    "de-w05-tree-royal-date-palm": build_tree_royal_date_palm,
    "de-w05-tree-twin-oasis-palm": build_tree_twin_oasis_palm,
    "de-w05-tree-desert-acacia": build_tree_desert_acacia,
    "de-w05-tree-pomegranate-ripe": build_tree_pomegranate_ripe,
}


def _assert_hooks(ramps: PaletteRamps, images: dict[str, np.ndarray]) -> None:
    # Hook 1: cascading blue/teal waterfall (>= 8px vertical water run) on de-w05-elder-wadi-waterfall-palm
    water_rgbs = set(ramps["blue"]) | set(ramps["teal"])
    wf = images["de-w05-elder-wadi-waterfall-palm"]
    max_run = 0
    for x in range(wf.shape[1]):
        run = 0
        for y in range(wf.shape[0]):
            r, g, b, a = (int(v) for v in wf[y, x])
            if a == 255 and (r, g, b) in water_rgbs:
                run += 1
                max_run = max(max_run, run)
            else:
                run = 0
    assert max_run >= 8, f"Waterfall vertical blue/teal run too short: {max_run}px (< 8px)"

    # Hook 2: open 2-tile center path (x=24..55, y>=28) on de-w05-arch-palm-bougainvillea
    arch = images["de-w05-arch-palm-bougainvillea"]
    assert arch[28:, 24:56, 3].max() == 0, "Arch center path (x=24..55, y>=28) is not 100% open!"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    images: dict[str, np.ndarray] = {}
    for sprite_id, builder in BUILDERS.items():
        canvas = builder(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        im = canvas.to_image()
        im.save(out_path)
        images[sprite_id] = np.array(im, dtype=np.uint8)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")
    _assert_hooks(ramps, images)
    print("Verified de05_b01 special hooks (waterfall vertical run & arch open 2-tile walkway).")


if __name__ == "__main__":
    main()
