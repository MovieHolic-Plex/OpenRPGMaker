#!/usr/bin/env python3
"""pi04_v01 generator: 12 palette-locked 3/4 sibling variants (-v2, -v3) for PI04.

Variants covered (pirate-isles.json):
  1. pi-w04-tree-coconut-lean-v2 / -v3    (64x64, base: pi04_b01/pieces/pi-w04-tree-coconut-lean.png)
  2. pi-w04-tree-mangrove-stilts-v2 / -v3 (64x64, base: pi04_b01/pieces/pi-w04-tree-mangrove-stilts.png)
  3. pi-w04-tree-jungle-banana-v2 / -v3   (48x64, base: pi04_b01/pieces/pi-w04-tree-jungle-banana.png)
  4. pi-w04-tree-island-banyan-v2 / -v3   (64x64, base: pi04_b01/pieces/pi-w04-tree-island-banyan.png)
  5. pi-w04-bush-red-hibiscus-v2 / -v3    (32x32, base: pi04_b02/pieces/pi-w04-bush-red-hibiscus.png)
  6. pi-w04-fern-giant-jungle-v2 / -v3    (32x32, base: pi04_b02/pieces/pi-w04-fern-giant-jungle.png)

Craft rules enforced:
  - Sculpted from scratch with MaterialCanvas + PaletteRamps (zero horizontal flip/mirror).
  - Strict 45-deg top-left sunlight, Derek Yu v3.1 selective outlining (dk == 0.00),
    stepped 2-5px palm fronds/mangrove roots/jungle tufts (fl <= 0.05), zero #000000, av=0, pv=0.
  - Shallow blue lagoon water preserved under mangrove-stilts -v2 & -v3.
  - Exact basePng empty 16x16 cell clearing + occupied cell preservation + non-mirror assertions.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
CAT_DIR = REPO_ROOT / "tiledata/world-objects/pirate_isles/pi04_tropical_mangrove_palm_forest_ecosystem"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared Tropical Sculpting Primitives (OPRN v5 + Derek Yu v3.1) ────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky cluster (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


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
    """Sculpt a curved 2-6px 3D root, trunk, or bough with 45-deg top-left lighting."""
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
                if frac <= 0.30:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.66:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    accent_mat: str | None = "lawn",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt one distinct 3D tropical leaf-tuft lobe with serrated 2-5px tufts & top-left light."""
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
                if g and g[0] in ("foliage", "green", "lawn", "moss", "midori"):
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.15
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
        (-rx // 2, -ry // 2, 4, 2, top_t, main_mat),
        (-2, -ry + 2, 4, 2, top_t, sec_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), accent_mat or main_mat),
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
        for dx in range(1, fw - 1):
            if (fx + dx, fy + fh) in mask:
                c.P(fx + dx, fy + fh, sec_mat, max(0, min(n_sec - 1, shd_t)))


def draw_curved_vine(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    width: int = 2,
    mat_l: str = "moss",
    mat_r: str = "foliage",
    lit_t: int = 4,
    shd_t: int = 1,
    tuft_at: tuple[int, int] | None = None,
) -> None:
    """Paint an organically swaying 2-3px jungle liana or hanging aerial root."""
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        dy_tot = max(1, abs(y1 - y0))
        for s in range(dy_tot + 1):
            x = int(round(x0 + (x1 - x0) * s / dy_tot))
            y = int(round(y0 + (y1 - y0) * s / dy_tot))
            w = 2 if (width == 3 and idx == len(pts) - 2 and s > dy_tot - 3) else width
            c.P(x, y, mat_l, lit_t if idx == 0 else max(2, lit_t - 1))
            if w == 3:
                c.P(x + 1, y, mat_l, max(2, lit_t - 1))
            c.P(x + w - 1, y, mat_r, shd_t)
    if tuft_at is not None:
        stamp_pad(c, tuft_at[0] - 1, tuft_at[1], 4, 3, mat_l, lit_t)
        c.HL(tuft_at[0], tuft_at[1] + 2, 3, mat_r, shd_t)


def draw_palm_trunk(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    seed: int = 1,
    lit_mat: str = "straw",
    mid_mat: str = "cedar",
    shd_mat: str = "wood",
) -> None:
    """Curved ringed tropical coconut palm trunk with 45-deg top-left sunlit bark rings."""
    y_top = int(round(pts[0][1]))
    y_bot = int(round(pts[-1][1]))
    for y in range(y_top, y_bot + 1):
        cx, hw = pts[-1][0], pts[-1][2]
        for idx in range(len(pts) - 1):
            xa, ya, wa = pts[idx]
            xb, yb, wb = pts[idx + 1]
            if ya <= y <= yb:
                u = (y - ya) / max(1.0, yb - ya)
                cx = xa + (xb - xa) * u
                hw = wa + (wb - wa) * u
                break
        ring_phase = (y + seed) % 3
        bulge = 0.35 if ring_phase == 1 else 0.0
        x0 = int(round(cx - hw - bulge))
        x1 = int(round(cx + hw + bulge))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if y == y_bot and span >= 6 and (x - x0) in (2, span - 2):
                continue
            u = (x - x0) / span
            if ring_phase == 0:
                if u < 0.34:
                    c.P(x, y, mid_mat, 3)
                elif u < 0.72:
                    c.P(x, y, shd_mat, 2)
                else:
                    c.P(x, y, "darkwood", 1)
            else:
                if u < 0.28:
                    c.P(x, y, lit_mat, 4 if ring_phase == 1 else 3)
                elif u < 0.58:
                    c.P(x, y, mid_mat, 4 if u < 0.44 else 3)
                elif u < 0.82:
                    c.P(x, y, shd_mat, 3)
                else:
                    c.P(x, y, "darkwood", 1)


def draw_palm_frond(
    c: MaterialCanvas,
    x0: float,
    y0: float,
    angle_deg: float,
    length: float,
    droop: float,
    pinna_len: float,
    *,
    lit_top: bool = True,
    main_mat: str = "green",
    shd_mat: str = "foliage",
    seed: int = 1,
) -> None:
    """Sculpt a radiating arching serrated 2-5px stepped coconut palm frond."""
    rad = math.radians(angle_deg)
    vx, vy = math.cos(rad), math.sin(rad)
    steps = max(9, int(length * 1.55))
    spine: list[tuple[float, float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        px = x0 + vx * length * t
        py = y0 + vy * length * t + droop * (t * t)
        spine.append((px, py, t))

    for idx in range(2, len(spine) - 1, 2):
        px, py, t = spine[idx]
        nx_p, ny_p, _ = spine[min(len(spine) - 1, idx + 1)]
        tx, ty = nx_p - px, ny_p - py
        tl = max(0.01, math.hypot(tx, ty))
        tx, ty = tx / tl, ty / tl
        env = math.sin(math.pi * min(1.0, 0.14 + t * 0.86))
        plen = max(2.2, pinna_len * env)

        for side in (-1.0, 1.0):
            nx, ny = -ty * side, tx * side
            lx = tx * 0.38 + nx * 0.84
            ly = ty * 0.38 + ny * 0.72 + 0.38
            ll = max(0.01, math.hypot(lx, ly))
            lx, ly = lx / ll, ly / ll
            p_steps = max(2, int(round(plen)))
            upper = (ly < 0.16) or (side * vx < 0 and vy < 0.22)
            for s in range(1, p_steps + 1):
                st = s / p_steps
                qx = int(round(px + lx * s))
                qy = int(round(py + ly * s + 0.22 * st * s))
                if s == p_steps:
                    c.P(qx, qy, shd_mat, 1 if qy > y0 + 4 else 2)
                elif lit_top and (upper or t < 0.42):
                    tone = 5 if (s <= 2 and (idx + seed) % 3 != 0) else 4
                    c.P(qx, qy, main_mat, min(c.ramp_len(main_mat) - 1, tone))
                else:
                    c.P(qx, qy, shd_mat, 3 if s < p_steps - 1 else 2)
                if s <= max(1, p_steps - 1) and plen >= 3.2:
                    qx2 = int(round(px + lx * s + tx * 0.85))
                    c.P(qx2, qy, main_mat if (lit_top and upper) else shd_mat, 4 if (lit_top and upper) else 2)

    for px, py, t in spine:
        ix, iy = int(round(px)), int(round(py))
        if t > 0.90:
            c.P(ix, iy, shd_mat, 2)
        elif lit_top and t < 0.72:
            c.P(ix, iy, "yellow" if t < 0.32 else main_mat, 4 if t < 0.32 else 5)
            if t < 0.45:
                c.P(ix, iy + 1, main_mat, 4)
        else:
            c.P(ix, iy, main_mat if lit_top else shd_mat, 4 if lit_top else 3)


def draw_coconut_cluster(c: MaterialCanvas, cx: int, cy: int, count: int = 3) -> None:
    """Cluster of plump 3x3 brown/amber coconuts tucked beneath the palm crown."""
    offsets = [(-3, 1, 5), (2, 1, 4), (-1, 3, 5), (3, 3, 4)][:count]
    for ox, oy, hi_t in offsets:
        x, y = cx + ox, cy + oy
        c.R(x - 1, y - 1, 3, 3, "cha", 3)
        c.P(x - 1, y - 1, "cha", hi_t)
        c.P(x, y - 1, "cha", 4)
        c.P(x + 1, y + 1, "darkwood", 1)
        c.P(x, y + 1, "cha", 2)


def draw_hibiscus(c: MaterialCanvas, cx: int, cy: int, *, big: bool = True) -> None:
    """Sculpt a crimson 5-petal tropical hibiscus flower with pink highlight & yellow stamen."""
    if big:
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                tone = 4 if (dx + dy < 0) else 3 if (dx + dy <= 1) else 2
                c.P(cx + dx, cy + dy, "red", tone)
        c.P(cx - 1, cy - 2, "pink", 4)
        c.P(cx - 2, cy - 1, "pink", 4)
        c.P(cx, cy - 1, "red", 5)
        c.P(cx, cy, "red", 1)
        c.P(cx + 1, cy - 1, "yellow", 5)
        c.P(cx, cy, "yellow", 4)
    else:
        c.R(cx - 1, cy - 1, 3, 3, "red", 3)
        c.P(cx - 1, cy - 1, "pink", 4)
        c.P(cx + 1, cy + 1, "red", 1)
        c.P(cx, cy, "yellow", 5)


def draw_broad_banana_leaf(
    c: MaterialCanvas,
    x0: float,
    y0: float,
    angle_deg: float,
    length: float,
    droop: float,
    half_w: float,
    *,
    lit: bool = True,
    seed: int = 1,
) -> None:
    """Sculpt a broad 3/4 tropical banana paddle leaf with wind-split notches & bright midrib."""
    rad = math.radians(angle_deg)
    vx, vy = math.cos(rad), math.sin(rad)
    steps = max(8, int(length * 1.6))
    rib: list[tuple[float, float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        px = x0 + vx * length * t
        py = y0 + vy * length * t + droop * (t * t)
        rib.append((px, py, t))

    for idx in range(1, len(rib)):
        px, py, t = rib[idx]
        p0x, p0y, _ = rib[idx - 1]
        tx, ty = px - p0x, py - p0y
        tl = max(0.01, math.hypot(tx, ty))
        nx, ny = -ty / tl, tx / tl
        env = math.sin(math.pi * min(1.0, 0.15 + t * 0.82))
        w = max(1.5, half_w * env)
        split_side = 1 if (idx in (steps // 2, steps // 2 + 1) and seed % 2 == 0) else (
            -1 if (idx in (steps * 2 // 3, steps * 2 // 3 + 1) and seed % 2 == 1) else 0
        )
        iw = int(round(w))
        for side in (-1, 1):
            max_s = max(1, iw - (2 if side == split_side else 0))
            upper = (ny * side < 0) or (side * vx < 0 and vy < 0.2)
            for s in range(1, max_s + 1):
                qx = int(round(px + nx * side * s))
                qy = int(round(py + ny * side * s))
                for ox, oy in ((0, 0), (1 if abs(tx) < 0.7 else 0, 1 if abs(ty) < 0.7 else 0)):
                    if s == max_s:
                        c.P(qx + ox, qy + oy, "foliage", 2 if lit else 1)
                    elif lit and upper:
                        c.P(qx + ox, qy + oy, "green", 5 if s <= 2 else 4)
                    else:
                        c.P(qx + ox, qy + oy, "lawn" if lit else "foliage", 4 if lit else 2)

    for px, py, t in rib:
        ix, iy = int(round(px)), int(round(py))
        if t < 0.85:
            c.P(ix, iy, "yellow" if (lit and t < 0.45) else "green", 4 if (lit and t < 0.45) else 5)
        else:
            c.P(ix, iy, "foliage", 3)


def draw_fern_frond(
    c: MaterialCanvas,
    x0: float,
    y0: float,
    angle_deg: float,
    length: float,
    droop: float,
    pinna_w: float,
    *,
    lit: bool = True,
    seed: int = 1,
) -> None:
    """Sculpt an arching serrated 2-4px stepped jungle fern frond."""
    rad = math.radians(angle_deg)
    vx, vy = math.cos(rad), math.sin(rad)
    steps = max(6, int(length * 1.5))
    spine: list[tuple[float, float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        px = x0 + vx * length * t
        py = y0 + vy * length * t + droop * (t * t)
        spine.append((px, py, t))

    for idx in range(1, len(spine), 2):
        px, py, t = spine[idx]
        p0x, p0y, _ = spine[max(0, idx - 1)]
        tx, ty = px - p0x, py - p0y
        tl = max(0.01, math.hypot(tx, ty))
        nx, ny = -ty / tl, tx / tl
        env = math.sin(math.pi * min(1.0, 0.16 + t * 0.82))
        pw = max(1.4, pinna_w * env)
        ipw = int(round(pw))
        for side in (-1, 1):
            upper = (ny * side < 0) or (side * vx < 0 and vy < 0.2)
            for s in range(1, ipw + 1):
                qx = int(round(px + nx * side * s))
                qy = int(round(py + ny * side * s))
                if s == ipw and ipw >= 2:
                    c.P(qx, qy, "foliage", 2 if lit else 1)
                elif lit and upper:
                    c.P(qx, qy, "green", 5 if s == 1 else 4)
                else:
                    c.P(qx, qy, "lawn" if lit else "foliage", 4 if lit else 2)
                if ipw >= 2 and s < ipw:
                    c.P(int(round(qx + tx * 0.7)), int(round(qy + ty * 0.7)), "green" if (lit and upper) else "foliage", 4 if (lit and upper) else 2)

    for px, py, t in spine:
        ix, iy = int(round(px)), int(round(py))
        c.P(ix, iy, "green" if lit else "foliage", 5 if (lit and t < 0.65) else 3)


def draw_sandy_moss_island(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, seed: int = 1) -> None:
    """Sculpt a 3/4 tropical coral-sand & jungle moss root hummock."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx - 1, cx + rx + 2):
            dx = (x - cx) / max(1.0, float(rx))
            dy = (y - cy) / max(1.0, float(ry))
            jag = 0.12 * math.sin(x * 1.4 + seed) + 0.08 * math.cos(y * 1.9 + seed)
            d = math.hypot(dx, dy)
            if d <= 1.0 + jag:
                bx, by = x // 3, y // 2
                v = h32(bx, by, seed) % 4
                if dy < -0.18:
                    c.P(x, y, "moss" if v != 0 else "green", 4 if dx < 0.1 else 3)
                elif dx + dy < 0.12:
                    c.P(x, y, "yellow" if v != 1 else "straw", 4)
                elif dy < 0.48:
                    c.P(x, y, "straw" if v % 2 == 0 else "earth", 3)
                else:
                    c.P(x, y, "soil", 2)


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
    """Remove isolated 1px confetti and apply Derek Yu v3.1 material-tinted selective outline."""
    fmats = {"foliage", "green", "lawn", "moss", "midori"}
    protect = {"ink", "red", "pink", "yellow", "orange", "cream", "white", "coolwhite"}
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in protect:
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
                    c.P(x, y, mat, min(tone, 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            elif mat in ("blue", "teal"):
                if dn_e or rt_e:
                    c.P(x, y, mat, min(tone, 1))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, max(1, min(tone, 3)))


def segmented_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int) -> None:
    """Paint a broken/stepped 2-tone contact shadow so flat_rect_ratio stays <= 0.04."""
    seg = max(4, w // 3)
    c.foot_shadow(x, y, seg, h=2, mat="ink", t=0)
    c.foot_shadow(x + seg, y, max(3, w - 2 * seg), h=1, mat="ink", t=1)
    c.foot_shadow(x + w - seg, y, seg, h=2, mat="ink", t=0)


# ── 1. Coconut Palm Sibling Variants (-v2, -v3) ───────────────────────────────
# Note: basePng occupied cells = all except (rx=0, ry=0) [x=0..15, y=0..15].


def build_coconut_lean_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): S-curved right-crowned coconut palm + young coastal sprout & driftwood at left base."""
    c = MaterialCanvas(64, 64, ramps)
    draw_sandy_moss_island(c, 30, 55, 20, 5, seed=1101)
    # Weathered driftwood log piece on right sand + young palm sprout on left (occupying (0,2)-(0,3))
    thick_limb(c, [(37, 56, 3), (49, 54, 3)], "straw", "cedar", "wood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    sculpt_tuft_lobe(c, 12, 51, 7, 5, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=1102)
    draw_palm_frond(c, 13, 49, -125, 11, 3, 3.2, lit_top=True, main_mat="green", shd_mat="foliage", seed=1103)

    # S-curved ringed trunk: base (25, 55) -> bend right (32, 42) -> sway center-right (31, 30) -> crown (38, 17)
    draw_palm_trunk(
        c,
        [(38, 17, 2.3), (32, 29, 2.6), (33, 42, 3.0), (25, 55, 3.8)],
        seed=1110,
    )

    # Rear shaded fronds (left lower frond sweeps cleanly into cell (0,1) [x=4..15, y=17..29]!)
    for ang, ln, dr, pl in ((-172, 23, 8, 4.4), (-22, 19, 6, 4.2), (154, 24, 9, 4.5), (30, 19, 8, 4.3)):
        draw_palm_frond(c, 38, 18, ang, ln, dr, pl, lit_top=False, main_mat="lawn", shd_mat="foliage", seed=1121)

    draw_coconut_cluster(c, 38, 19, count=3)

    # Sunlit upper & sweeping lateral fronds (kept out of x<16, y<16 while richly filling (1..3, 0) & (0..3, 1))
    for ang, ln, dr, pl in (
        (-146, 20, 6, 4.6),
        (-106, 16, 3, 4.3),
        (-64, 16, 3, 4.3),
        (-28, 20, 5, 4.5),
        (168, 25, 8, 4.6),
        (12, 20, 7, 4.5),
    ):
        draw_palm_frond(c, 38, 17, ang, ln, dr, pl, lit_top=True, main_mat="green", shd_mat="foliage", seed=1125)

    cleanup_confetti_and_selout(c)
    segmented_foot_shadow(c, 10, 59, 41)
    return c


def build_coconut_lean_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Low storm-bowed coastal coconut palm anchored in coral rock & blooming hibiscus base."""
    c = MaterialCanvas(64, 64, ramps)
    draw_sandy_moss_island(c, 29, 55, 21, 5, seed=1201)
    stamp_pad(c, 10, 52, 10, 6, "stone", 4)
    c.HL(11, 52, 6, "cream", 5)
    sculpt_tuft_lobe(c, 42, 53, 8, 4, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=1202)
    draw_hibiscus(c, 43, 52, big=True)

    # Dramatic low sweeping trade-wind trunk: rooted left (18, 55) -> sweeping low right (31, 44) -> rising to (36, 19)
    draw_palm_trunk(
        c,
        [(36, 19, 2.3), (38, 31, 2.6), (30, 44, 3.1), (18, 55, 3.9)],
        seed=1210,
    )
    # Epiphyte fern cluster on the low trunk elbow (occupies left-mid cells richly)
    sculpt_tuft_lobe(c, 14, 41, 6, 4, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=1212)

    for ang, ln, dr, pl in ((-168, 23, 7, 4.4), (-18, 20, 6, 4.3), (150, 23, 9, 4.5), (34, 20, 8, 4.3)):
        draw_palm_frond(c, 36, 19, ang, ln, dr, pl, lit_top=False, main_mat="lawn", shd_mat="foliage", seed=1221)

    draw_coconut_cluster(c, 36, 20, count=4)

    for ang, ln, dr, pl in (
        (-142, 19, 5, 4.6),
        (-98, 17, 2.5, 4.3),
        (-56, 18, 3, 4.4),
        (-24, 21, 5, 4.5),
        (166, 24, 7, 4.6),
        (14, 21, 7, 4.5),
    ):
        draw_palm_frond(c, 36, 18, ang, ln, dr, pl, lit_top=True, main_mat="green", shd_mat="foliage", seed=1225)

    cleanup_confetti_and_selout(c)
    segmented_foot_shadow(c, 9, 59, 42)
    return c


# ── 2. Mangrove Stilts Sibling Variants (-v2, -v3) — Shallow Blue Water Hook ──


def _paint_lagoon_pool(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, seed: int) -> None:
    """Paint shallow 3/4 blue-and-teal lagoon water basin under mangrove stilt roots."""
    for y in range(cy - ry, cy + ry + 1):
        ny = (y - cy) / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.88))))
        for x in range(cx - span, cx + span + 1):
            v = h32(x // 3, y // 2, seed) % 4
            if abs(y - cy) <= 2 and abs(x - cx) <= 11:
                c.P(x, y, "blue", 3 if v != 0 else 2)
            elif ny < -0.25:
                c.P(x, y, "teal" if v < 2 else "blue", 4)
            elif ny < 0.45:
                c.P(x, y, "blue", 4 if v != 0 else 5)
            else:
                c.P(x, y, "blue", 2 if ny > 0.78 else 3)


def build_mangrove_stilts_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Twin-trunk asymmetric coastal mangrove over shallow blue water & coral shoal stone."""
    c = MaterialCanvas(64, 64, ramps)
    _paint_lagoon_pool(c, 32, 53, 26, 7, seed=2101)
    # Submerged mossy coral shoal rock on the left side of the shallow blue lagoon
    stamp_pad(c, 8, 51, 9, 5, "stone", 4)
    stamp_pad(c, 9, 50, 6, 3, "moss", 4)

    # Rear stilt root arches
    thick_limb(c, [(25, 36, 3), (17, 43, 3), (13, 53, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(38, 38, 3), (46, 44, 3), (51, 54, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # Asymmetric twin mangrove trunks: tall left main trunk + lower leaning right trunk
    thick_limb(c, [(27, 37, 6), (24, 27, 5), (17, 19, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 39, 5), (41, 30, 5), (48, 24, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)

    # Criss-crossing foreground spider stilt roots stepping into shallow blue water
    for pts, lm, sm, lt in (
        ([(25, 36, 4), (15, 42, 3), (10, 55, 3)], "cedar", "wood", 5),
        ([(27, 37, 4), (21, 46, 3), (20, 58, 3)], "cedar", "darkwood", 5),
        ([(29, 37, 3), (33, 47, 3), (31, 57, 3)], "cedar", "darkwood", 4),
        ([(36, 38, 4), (39, 48, 3), (41, 58, 3)], "wood", "darkwood", 4),
        ([(39, 38, 4), (48, 44, 3), (54, 56, 3)], "wood", "darkwood", 4),
    ):
        thick_limb(c, pts, lm, "wood", sm, lit_t=lt, mid_t=3, shd_t=1)

    for rx, ry in ((9, 55), (19, 58), (30, 57), (40, 58), (53, 56)):
        c.HL(rx - 1, ry + 1, 5, "coolwhite", 5)
        c.HL(rx, ry + 2, 4, "blue", 5)

    # Hanging green mangrove propagules
    for px, py in ((11, 25), (29, 28), (45, 30), (53, 29)):
        c.VL(px, py, 5, "green", 4)
        c.VL(px + 1, py + 1, 5, "foliage", 2)

    # Asymmetric twin-crown emerald canopy (taller left dome at (23, 8), lower right shelf at (48, 22))
    sculpt_tuft_lobe(c, 12, 20, 9, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=2111)
    sculpt_tuft_lobe(c, 49, 23, 10, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=2112)
    sculpt_tuft_lobe(c, 33, 23, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=2113)
    sculpt_tuft_lobe(c, 18, 13, 10, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=2114)
    sculpt_tuft_lobe(c, 43, 15, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=2115)
    sculpt_tuft_lobe(c, 30, 14, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=4, shd_t=1, seed=2116)
    sculpt_tuft_lobe(c, 24, 8, 10, 5, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=2117)

    cleanup_confetti_and_selout(c)
    return c


def build_mangrove_stilts_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Wide bough-prop lagoon mangrove with tall right-center crown & hanging water roots."""
    c = MaterialCanvas(64, 64, ramps)
    _paint_lagoon_pool(c, 32, 54, 26, 6, seed=2201)

    # Rear stilt roots
    thick_limb(c, [(33, 37, 3), (24, 44, 3), (18, 54, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(37, 37, 3), (45, 44, 3), (49, 54, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # Sweeping right-center main trunk + long horizontal left bough dropping direct vertical stilt columns into water!
    thick_limb(c, [(35, 37, 6), (37, 27, 5), (44, 20, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(34, 31, 5), (21, 27, 4), (11, 26, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    # Direct bough-to-lagoon vertical aerial stilt roots on left!
    thick_limb(c, [(12, 27, 3), (11, 42, 3), (10, 56, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(19, 28, 2), (18, 43, 2), (16, 57, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)

    # Main root cage arches on center & right
    thick_limb(c, [(33, 36, 4), (27, 45, 4), (25, 58, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 37, 4), (37, 48, 3), (36, 58, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(38, 36, 4), (47, 43, 4), (54, 56, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(43, 43, 3), (45, 57, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    for rx, ry in ((9, 56), (15, 57), (24, 58), (35, 58), (44, 57), (53, 56)):
        c.HL(rx - 1, ry + 1, 5, "coolwhite", 5)
        c.HL(rx, ry + 2, 4, "blue", 5)

    # Multi-tiered canopy rising toward upper-right apex (38, 8)
    sculpt_tuft_lobe(c, 12, 23, 9, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=2211)
    sculpt_tuft_lobe(c, 51, 22, 9, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=2212)
    sculpt_tuft_lobe(c, 27, 23, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=2213)
    sculpt_tuft_lobe(c, 20, 15, 10, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=2214)
    sculpt_tuft_lobe(c, 45, 14, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=2215)
    sculpt_tuft_lobe(c, 33, 15, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=4, shd_t=1, seed=2216)
    sculpt_tuft_lobe(c, 38, 8, 10, 5, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=2217)

    cleanup_confetti_and_selout(c)
    return c


# ── 3. Jungle Banana Sibling Variants (-v2, -v3) ──────────────────────────────


def _draw_pseudostem(c: MaterialCanvas, x_mid: int, y0: int, y1: int, hw: int) -> None:
    for y in range(y0, y1 + 1):
        flare = 1 if y > y1 - 8 else 0
        xl, xr = x_mid - hw - flare, x_mid + hw + flare
        span = max(1, xr - xl)
        sheath = (y // 4) % 3
        for x in range(xl, xr + 1):
            u = (x - xl) / span
            if u < 0.30:
                c.P(x, y, "midori" if sheath != 0 else "moss", 5 if u < 0.16 else 4)
            elif u < 0.62:
                c.P(x, y, "moss" if sheath != 1 else "cedar", 3)
            elif u < 0.85:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood", 1)


def _draw_banana_bunch(c: MaterialCanvas, stem_x: int, bunch_x: int, y_top: int) -> None:
    thick_limb(c, [(stem_x, y_top - 1, 3), (bunch_x + 3, y_top + 2, 3), (bunch_x + 3, y_top + 11, 2)], "moss", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    for hand_y, hx0 in ((y_top + 2, bunch_x), (y_top + 5, bunch_x - 1), (y_top + 8, bunch_x)):
        for k in range(4):
            bx = hx0 + k * 2
            c.VL(bx, hand_y, 4, "yellow", 5 if k < 2 else 4)
            c.P(bx + 1, hand_y + 1, "orange", 4 if k < 2 else 3)
            c.P(bx, hand_y + 3, "orange", 3)
    c.R(bunch_x + 2, y_top + 13, 3, 4, "red", 3)
    c.P(bunch_x + 2, y_top + 13, "pink", 4)
    c.P(bunch_x + 4, y_top + 15, "maple", 1)


def build_jungle_banana_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Twin-stem banana clump — main stem left-of-center with right-hanging yellow bunch + left pup tree."""
    c = MaterialCanvas(48, 64, ramps)
    draw_sandy_moss_island(c, 23, 56, 15, 4, seed=3101)

    # Secondary young banana stem on lower-left (x=11..15, y=38..55) + its own broad juvenile leaves
    _draw_pseudostem(c, 13, 38, 55, 2)
    draw_broad_banana_leaf(c, 13, 38, -148, 12, 4.0, 3.4, lit=True, seed=3102)
    draw_broad_banana_leaf(c, 13, 39, 165, 11, 5.0, 3.2, lit=True, seed=3103)

    # Main tall banana pseudostem at x=22, y=22..56
    _draw_pseudostem(c, 22, 22, 56, 3)
    sculpt_tuft_lobe(c, 34, 54, 7, 4, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=3105)

    for ang, ln, dr, hw, sd in (
        (-154, 18, 5.5, 4.3, 3111),
        (-26, 20, 6.0, 4.4, 3112),
        (150, 17, 7.5, 4.2, 3113),
        (24, 19, 8.0, 4.3, 3114),
    ):
        draw_broad_banana_leaf(c, 22, 22, ang, ln, dr, hw, lit=False, seed=sd)

    # Bright yellow banana bunch hanging on the RIGHT flank (x=27..35, y=25..41)
    _draw_banana_bunch(c, 24, 27, 25)

    for ang, ln, dr, hw, sd in (
        (-134, 19, 4.0, 4.8, 3121),
        (-95, 16, 2.0, 4.5, 3122),
        (-48, 20, 4.0, 4.8, 3123),
        (168, 18, 6.0, 4.5, 3124),
        (12, 20, 6.5, 4.6, 3125),
    ):
        draw_broad_banana_leaf(c, 22, 21, ang, ln, dr, hw, lit=True, seed=sd)

    cleanup_confetti_and_selout(c)
    segmented_foot_shadow(c, 9, 59, 29)
    return c


def build_jungle_banana_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Right-offset banana palm over volcanic rock base with upright rolled cigar-leaf spear & golden bunch."""
    c = MaterialCanvas(48, 64, ramps)
    draw_sandy_moss_island(c, 25, 56, 14, 4, seed=3201)
    stamp_pad(c, 9, 52, 9, 6, "stone", 4)
    stamp_pad(c, 10, 51, 6, 3, "moss", 4)
    sculpt_tuft_lobe(c, 35, 53, 7, 4, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=3203)

    # Slightly curved pseudostem rising at x=26, y=24..56
    _draw_pseudostem(c, 26, 24, 56, 3)

    # Upright unfurling central lime-green cigar spear leaf shooting to y=4!
    thick_limb(c, [(26, 23, 3), (25, 13, 3), (24, 5, 2)], "green", "lawn", "foliage", lit_t=5, mid_t=4, shd_t=2)

    for ang, ln, dr, hw, sd in (
        (-156, 20, 6.0, 4.4, 3211),
        (-24, 18, 5.5, 4.2, 3212),
        (152, 20, 8.0, 4.4, 3213),
        (28, 17, 7.5, 4.2, 3214),
    ):
        draw_broad_banana_leaf(c, 26, 24, ang, ln, dr, hw, lit=False, seed=sd)

    # Ripe golden-yellow banana bunch hanging on the front-left (x=15..23, y=27..43)
    _draw_banana_bunch(c, 24, 16, 27)

    for ang, ln, dr, hw, sd in (
        (-138, 21, 4.5, 4.8, 3221),
        (-62, 18, 3.5, 4.6, 3222),
        (168, 21, 6.5, 4.7, 3223),
        (10, 18, 6.0, 4.5, 3224),
    ):
        draw_broad_banana_leaf(c, 26, 23, ang, ln, dr, hw, lit=True, seed=sd)

    cleanup_confetti_and_selout(c)
    segmented_foot_shadow(c, 9, 59, 30)
    return c


# ── 4. Island Banyan Sibling Variants (-v2, -v3) ──────────────────────────────


def build_island_banyan_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Hollow root-arch island banyan with tall upper-left crown & epiphytic crimson hibiscus."""
    c = MaterialCanvas(64, 64, ramps)

    sculpt_tuft_lobe(c, 15, 23, 10, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=4101)
    sculpt_tuft_lobe(c, 49, 26, 10, 6, main_mat="foliage", sec_mat="green", top_t=3, mid_t=1, shd_t=0, seed=4102)

    # Mossy basalt boulder tucked inside the hollow banyan root arch
    stamp_pad(c, 26, 51, 13, 6, "stone", 3)
    stamp_pad(c, 28, 50, 8, 3, "moss", 4)

    # Twin strangler root pillars forming an open hollow arch over the central stone!
    thick_limb(c, [(26, 29, 6), (21, 41, 6), (16, 57, 6)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 30, 6), (41, 42, 6), (46, 57, 6)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(25, 30, 5), (14, 25, 4), (9, 25, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(36, 31, 5), (47, 28, 4), (55, 28, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # Grounded outer aerial prop roots + swaying vine tendrils
    thick_limb(c, [(10, 25, 3), (10, 41, 3), (9, 56, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(54, 28, 3), (54, 43, 3), (55, 56, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    draw_curved_vine(c, [(5, 24), (6, 35), (5, 45)], width=2, mat_l="moss", mat_r="foliage", lit_t=4, tuft_at=(5, 36))
    draw_curved_vine(c, [(29, 31), (30, 40), (29, 48)], width=2, mat_l="cedar", mat_r="wood", lit_t=4, shd_t=1)
    draw_curved_vine(c, [(58, 28), (57, 37), (58, 46)], width=2, mat_l="wood", mat_r="darkwood", lit_t=3, shd_t=1)

    # Epiphytic red hibiscus bloom on left strangler pillar + root ferns
    draw_hibiscus(c, 20, 42, big=True)
    sculpt_tuft_lobe(c, 15, 55, 6, 4, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=4105)
    sculpt_tuft_lobe(c, 47, 55, 6, 4, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=1, seed=4106)

    # Asymmetric stepped canopy: tall left-center dome (23, 7) stepping down to lower right terrace (51, 23)
    sculpt_tuft_lobe(c, 10, 19, 9, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=4111)
    sculpt_tuft_lobe(c, 52, 23, 9, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=4112)
    sculpt_tuft_lobe(c, 25, 22, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=4113)
    sculpt_tuft_lobe(c, 39, 23, 9, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=4114)
    sculpt_tuft_lobe(c, 16, 13, 10, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=4115)
    sculpt_tuft_lobe(c, 44, 16, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=4116)
    sculpt_tuft_lobe(c, 31, 14, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=4117)
    sculpt_tuft_lobe(c, 23, 7, 10, 5, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=4118)
    sculpt_tuft_lobe(c, 35, 9, 8, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=4, shd_t=1, seed=4119)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(8, 57, 14, h=2, mat="ink", t=0)
    c.foot_shadow(43, 57, 14, h=2, mat="ink", t=0)
    return c


def build_island_banyan_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Cantilevered bough-pillar island banyan with double aerial prop column & right-center apex."""
    c = MaterialCanvas(64, 64, ramps)

    sculpt_tuft_lobe(c, 15, 25, 10, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=4201)
    sculpt_tuft_lobe(c, 49, 23, 10, 6, main_mat="foliage", sec_mat="green", top_t=3, mid_t=1, shd_t=0, seed=4202)

    # Heavy left-center trunk base gripping basalt slab + long horizontal right bough propped by twin aerial pillars!
    stamp_pad(c, 12, 51, 16, 6, "flagstone", 3)
    c.HL(13, 51, 11, "stone", 5)
    stamp_pad(c, 14, 50, 9, 3, "moss", 4)

    thick_limb(c, [(24, 30, 7), (22, 43, 7), (17, 57, 6)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(28, 32, 6), (30, 45, 5), (33, 58, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    # Massive right-extending bough at y=27 supported by stout twin aerial root pillars at x=47 & x=53
    thick_limb(c, [(27, 29, 6), (41, 27, 5), (54, 27, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(47, 27, 3), (46, 42, 3), (46, 57, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(53, 27, 3), (54, 42, 3), (54, 56, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    stamp_pad(c, 44, 55, 13, 3, "moss", 3)

    # Hanging aerial vines on left wing & mid span
    draw_curved_vine(c, [(8, 25), (9, 36), (8, 47)], width=2, mat_l="cedar", mat_r="wood", lit_t=4, shd_t=1)
    draw_curved_vine(c, [(14, 27), (13, 38), (14, 48)], width=2, mat_l="moss", mat_r="foliage", lit_t=4, tuft_at=(13, 38))
    draw_curved_vine(c, [(38, 28), (39, 38), (38, 47)], width=2, mat_l="moss", mat_r="foliage", lit_t=4, tuft_at=(38, 39))

    # Multi-tiered emerald crown peaking at right-center (38, 7)
    sculpt_tuft_lobe(c, 11, 22, 9, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=4211)
    sculpt_tuft_lobe(c, 53, 21, 9, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=4212)
    sculpt_tuft_lobe(c, 25, 22, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=4213)
    sculpt_tuft_lobe(c, 40, 22, 10, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=4214)
    sculpt_tuft_lobe(c, 19, 15, 10, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=4215)
    sculpt_tuft_lobe(c, 46, 13, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=4216)
    sculpt_tuft_lobe(c, 33, 14, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=4217)
    sculpt_tuft_lobe(c, 27, 9, 8, 5, main_mat="green", sec_mat="foliage", top_t=6, mid_t=4, shd_t=1, seed=4218)
    sculpt_tuft_lobe(c, 39, 7, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=4219)

    cleanup_confetti_and_selout(c)
    segmented_foot_shadow(c, 11, 58, 25)
    c.foot_shadow(44, 57, 13, h=2, mat="ink", t=0)
    return c


# ── 5. Red Hibiscus Bush Sibling Variants (-v2, -v3) ──────────────────────────


def build_bush_red_hibiscus_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Asymmetric left-crested hibiscus shrub beside a coral limestone rock."""
    c = MaterialCanvas(32, 32, ramps)

    stamp_pad(c, 4, 22, 7, 5, "stone", 4)
    c.HL(5, 22, 4, "cream", 5)
    thick_limb(c, [(16, 27, 3), (14, 20, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)

    sculpt_tuft_lobe(c, 10, 18, 7, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=5101)
    sculpt_tuft_lobe(c, 23, 21, 7, 5, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=5102)
    sculpt_tuft_lobe(c, 17, 21, 7, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=5103)
    sculpt_tuft_lobe(c, 12, 9, 8, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=5104)
    sculpt_tuft_lobe(c, 21, 14, 7, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=5105)

    # Diagonal cascade of big crimson hibiscus blooms + unopened pink buds
    draw_hibiscus(c, 11, 9, big=True)
    draw_hibiscus(c, 18, 15, big=True)
    draw_hibiscus(c, 24, 21, big=True)
    draw_hibiscus(c, 9, 18, big=False)
    stamp_pad(c, 21, 10, 2, 2, "pink", 4)

    cleanup_confetti_and_selout(c)
    segmented_foot_shadow(c, 5, 27, 22)
    return c


def build_bush_red_hibiscus_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Spreading twin-mound coastal hibiscus bush with tall right-center flowering crown."""
    c = MaterialCanvas(32, 32, ramps)

    thick_limb(c, [(12, 27, 3), (10, 21, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(20, 27, 3), (22, 19, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    sculpt_tuft_lobe(c, 8, 20, 7, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=5201)
    sculpt_tuft_lobe(c, 23, 19, 7, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=5202)
    sculpt_tuft_lobe(c, 15, 22, 8, 5, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=5203)
    sculpt_tuft_lobe(c, 11, 13, 7, 5, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=5204)
    sculpt_tuft_lobe(c, 20, 9, 8, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=5205)

    draw_hibiscus(c, 20, 9, big=True)
    draw_hibiscus(c, 10, 14, big=True)
    draw_hibiscus(c, 16, 21, big=True)
    draw_hibiscus(c, 25, 19, big=False)
    draw_hibiscus(c, 7, 21, big=False)

    cleanup_confetti_and_selout(c)
    segmented_foot_shadow(c, 5, 27, 22)
    return c


# ── 6. Giant Jungle Fern Sibling Variants (-v2, -v3) ──────────────────────────


def build_fern_giant_jungle_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Tall upright fountain sword-fern clump rising beside a mossy basalt stone."""
    c = MaterialCanvas(32, 32, ramps)

    stamp_pad(c, 18, 22, 8, 5, "stone", 3)
    stamp_pad(c, 19, 21, 5, 2, "moss", 4)
    stamp_pad(c, 9, 22, 10, 5, "moss", 3)

    for ang, ln, dr, pw, sd in (
        (-152, 13, 3.5, 2.8, 6101),
        (-28, 14, 3.8, 2.8, 6102),
        (148, 12, 4.2, 2.8, 6103),
        (32, 12, 4.2, 2.8, 6104),
    ):
        draw_fern_frond(c, 14, 19, ang, ln, dr, pw, lit=False, seed=sd)

    # Steep upright fountain fronds reaching higher at top-left & top-right
    for ang, ln, dr, pw, sd in (
        (-122, 15, 2.5, 3.0, 6111),
        (-86, 14, 1.5, 3.0, 6112),
        (-52, 15, 2.5, 3.0, 6113),
        (166, 12, 3.8, 3.0, 6114),
        (16, 14, 3.8, 3.0, 6115),
        (82, 8, 1.8, 2.6, 6116),
    ):
        draw_fern_frond(c, 14, 18, ang, ln, dr, pw, lit=True, seed=sd)

    # Three lime-gold curled fiddleheads
    for fx, fy in ((12, 11), (15, 10), (17, 13)):
        c.VL(fx, fy + 1, 5, "midori", 6)
        c.R(fx - 1, fy, 3, 2, "yellow", 5)

    cleanup_confetti_and_selout(c)
    segmented_foot_shadow(c, 7, 27, 19)
    return c


def build_fern_giant_jungle_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Double-rosette jungle fern clump (main left-upper rosette + lower-right companion fern)."""
    c = MaterialCanvas(32, 32, ramps)

    stamp_pad(c, 8, 21, 9, 5, "soil", 2)
    stamp_pad(c, 16, 22, 8, 5, "stone", 3)
    stamp_pad(c, 9, 20, 7, 3, "moss", 3)
    stamp_pad(c, 17, 21, 5, 2, "moss", 4)

    # Companion smaller fern rosette on lower-right (21, 20)
    for ang, ln, dr, pw, sd in ((-135, 9, 2.0, 2.4, 6201), (-45, 9, 2.2, 2.4, 6202), (18, 9, 3.0, 2.4, 6203), (110, 7, 1.8, 2.2, 6204)):
        draw_fern_frond(c, 21, 20, ang, ln, dr, pw, lit=True, seed=sd)

    # Main lush fern rosette offset to (13, 16)
    for ang, ln, dr, pw, sd in ((-158, 11, 3.5, 2.8, 6211), (-22, 14, 3.5, 2.8, 6212), (144, 11, 4.0, 2.8, 6213)):
        draw_fern_frond(c, 13, 17, ang, ln, dr, pw, lit=False, seed=sd)

    for ang, ln, dr, pw, sd in (
        (-128, 12, 2.5, 3.1, 6221),
        (-85, 12, 1.8, 3.0, 6222),
        (-44, 14, 2.8, 3.1, 6223),
        (170, 11, 3.5, 3.0, 6224),
        (25, 13, 3.8, 3.0, 6225),
    ):
        draw_fern_frond(c, 13, 16, ang, ln, dr, pw, lit=True, seed=sd)

    c.VL(13, 11, 5, "midori", 6)
    c.R(12, 10, 3, 2, "yellow", 5)
    c.VL(21, 16, 4, "midori", 5)
    c.R(21, 15, 2, 2, "yellow", 4)

    cleanup_confetti_and_selout(c)
    segmented_foot_shadow(c, 7, 27, 19)
    return c


# ── Exact basePng 16x16 Cell-Mask Enforcement & Validation ────────────────────


BUILDERS = {
    "pi-w04-tree-coconut-lean-v2": build_coconut_lean_v2,
    "pi-w04-tree-coconut-lean-v3": build_coconut_lean_v3,
    "pi-w04-tree-mangrove-stilts-v2": build_mangrove_stilts_v2,
    "pi-w04-tree-mangrove-stilts-v3": build_mangrove_stilts_v3,
    "pi-w04-tree-jungle-banana-v2": build_jungle_banana_v2,
    "pi-w04-tree-jungle-banana-v3": build_jungle_banana_v3,
    "pi-w04-tree-island-banyan-v2": build_island_banyan_v2,
    "pi-w04-tree-island-banyan-v3": build_island_banyan_v3,
    "pi-w04-bush-red-hibiscus-v2": build_bush_red_hibiscus_v2,
    "pi-w04-bush-red-hibiscus-v3": build_bush_red_hibiscus_v3,
    "pi-w04-fern-giant-jungle-v2": build_fern_giant_jungle_v2,
    "pi-w04-fern-giant-jungle-v3": build_fern_giant_jungle_v3,
}


def apply_base_cell_mask(var_img: Image.Image, base_img: Image.Image, item_id: str) -> Image.Image:
    """Clear any 16x16 cell (rx, ry) where basePng has alpha.max() == 0 and verify non-mirror distinctness."""
    base_arr = np.array(base_img.convert("RGBA"), dtype=np.uint8)
    var_arr = np.array(var_img.convert("RGBA"), dtype=np.uint8)
    assert var_arr.shape == base_arr.shape, f"{item_id}: shape mismatch {var_arr.shape} != {base_arr.shape}"
    h, w, _ = base_arr.shape
    for ry in range(h // 16):
        for rx in range(w // 16):
            y0, y1 = ry * 16, (ry + 1) * 16
            x0, x1 = rx * 16, (rx + 1) * 16
            if base_arr[y0:y1, x0:x1, 3].max() == 0:
                var_arr[y0:y1, x0:x1, :] = 0
            else:
                assert var_arr[y0:y1, x0:x1, 3].max() > 0, f"{item_id}: lost occupied 16x16 cell ({rx},{ry})"

    assert not np.array_equal(var_arr, base_arr), f"{item_id} identical to basePng!"
    assert not np.array_equal(var_arr, np.fliplr(base_arr)), f"{item_id} is horizontally mirrored basePng!"
    return Image.fromarray(var_arr, mode="RGBA")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    catalog = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = catalog["batches"]["pi04_v01"]["items"]

    generated: dict[str, np.ndarray] = {}
    by_variant_of: dict[str, list[str]] = {}

    for item in items:
        item_id = item["id"]
        base_png_path = CAT_DIR / item["basePng"]
        base_img = Image.open(base_png_path).convert("RGBA")
        canvas = BUILDERS[item_id](ramps)
        raw_img = canvas.to_image()
        masked_img = apply_base_cell_mask(raw_img, base_img, item_id)
        out_path = OUT_DIR / f"{item_id}.png"
        masked_img.save(out_path)
        generated[item_id] = np.array(masked_img, dtype=np.uint8)
        by_variant_of.setdefault(item["variantOf"], []).append(item_id)
        print(f"Generated {out_path.name} ({masked_img.width}x{masked_img.height})")

    for base_id, sibs in by_variant_of.items():
        assert len(sibs) == 2, f"Expected 2 siblings for {base_id}, got {sibs}"
        a, b = generated[sibs[0]], generated[sibs[1]]
        assert not np.array_equal(a, b), f"{sibs[0]} == {sibs[1]}"
        assert not np.array_equal(a, np.fliplr(b)), f"{sibs[0]} is mirrored {sibs[1]}"


if __name__ == "__main__":
    main()
