#!/usr/bin/env python3
"""ph05_v01 generator: 12 palette-locked 3/4 sibling variant sprites (-v2, -v3) for PH05.

Species covered (prehistoric.json):
  1. ph-w05-tree-giant-treefern-v2 / -v3   (64x64, 4x4) -> base ph05_b01
  2. ph-w05-tree-king-cycad-v2 / -v3       (48x64, 3x4) -> base ph05_b01
  3. ph-w05-tree-araucaria-monkey-v2 / -v3 (64x80, 4x5) -> base ph05_b01
  4. ph-w05-tree-swamp-cypress-v2 / -v3    (64x64, 4x4) -> base ph05_b02 (shallow blue marsh water!)
  5. ph-w05-bush-giant-horsetail-v2 / -v3  (32x48, 2x3) -> base ph05_b02
  6. ph-w05-fern-jurassic-fronds-v2 / -v3  (48x32, 3x2) -> base ph05_b02

Craft & variant laws enforced:
  - Sculpted from scratch with MaterialCanvas + PaletteRamps (zero horizontal mirror/flip).
  - Strict 3/4 view + 45-deg top-left sunlight, Derek Yu v3.1 selective outlining (dk == 0.00),
    stepped 2-5px fronds/tufts (fl <= 0.05), zero #000000, binary alpha (av=0), pv=0.
  - Exact basePng 16x16 empty-cell clearing + occupied-cell preservation + distinctness assertions.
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

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/prehistoric.json"
CAT_DIR = REPO_ROOT / "tiledata/world-objects/prehistoric/ph05_jurassic_cycad_fern_forest_ecosystem"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared Sculpting Primitives (Derek Yu v3.1 + OPRN v5) ────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky leaf, moss, or bark cluster (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def draw_tuft(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    mat: str,
    top_t: int,
    bot_t: int | None = None,
    *,
    crest_dx: int = 0,
) -> None:
    """Paint one chunky 3-5px stepped leaf/moss tuft (lit top crest + shaded belly)."""
    bt = max(0, top_t - 1) if bot_t is None else bot_t
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        trim_l = 1 if (dy in (0, h - 1) and w >= 4) else 0
        trim_r = 1 if (dy in (0, h - 1) and w >= 4) else 0
        if dy == 0 and crest_dx < 0 and w >= 5:
            trim_r = 2
        elif dy == 0 and crest_dx > 0 and w >= 5:
            trim_l = 2
        tone = top_t if dy < max(1, (h + 1) // 2) else bt
        for dx in range(trim_l, max(trim_l + 2, w - trim_r)):
            c.P(x0 + dx, y0 + dy, mat, tone)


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
    accent_mat: str | None = None,
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt one distinct 3D Keyaki leaf-tuft lobe with serrated 2-5px tufts & top-left light."""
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

    cast_mats = ("foliage", "green", "moss", "midori", "lawn")
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in cast_mats:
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
        for dx in range(1, fw - 1):
            if (fx + dx, fy + fh) in mask:
                c.P(fx + dx, fy + fh, sec_mat, max(0, min(n_sec - 1, shd_t)))


def draw_pinnate_frond(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    *,
    pinna_len: int = 4,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    rib_mat: str = "green",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    stiff: bool = False,
    seed: int = 7,
) -> None:
    """Sculpt a 3/4 Jurassic tree-fern or cycad pinnate frond with stepped 2-5px leaflet clusters."""
    sampled: list[tuple[float, float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dx, dy = x1 - x0, y1 - y0
        ln = max(1.0, math.hypot(dx, dy))
        n = max(1, int(round(ln)))
        for k in range(n + (1 if i == len(pts) - 2 else 0)):
            u = k / n
            sampled.append((x0 + dx * u, y0 + dy * u, dx / ln, dy / ln))

    total = max(1, len(sampled) - 1)
    step_stride = 2 if stiff else 3
    for idx in range(1, len(sampled), step_stride):
        px, py, tx, ty = sampled[idx]
        u = idx / total
        taper = math.sin(min(1.0, u * 1.12) * math.pi * 0.88)
        plen = max(2, int(round(pinna_len * (0.45 + 0.65 * taper))))
        nx, ny = -ty, tx
        for side in (-1, 1):
            ang_push = 0.55 if stiff else 0.35
            vx = nx * side + tx * ang_push
            vy = ny * side + ty * (0.25 if stiff else 0.42)
            vlen = max(0.01, math.hypot(vx, vy))
            vx, vy = vx / vlen, vy / vlen
            sun = -0.58 * vx - 0.78 * vy - 0.25 * u
            mat = main_mat if (side > 0 or h32(idx, side + 3, seed) % 3 != 0) else sec_mat
            rmax = c.ramp_len(mat) - 1
            if sun > 0.18:
                lt = min(rmax, top_t)
            elif sun > -0.18:
                lt = min(rmax, mid_t + 1 if top_t >= 5 else mid_t)
            elif sun > -0.48:
                lt = min(rmax, mid_t)
            else:
                lt = min(rmax, shd_t)
            for s in range(1, plen + 1):
                lx = int(round(px + vx * s))
                ly = int(round(py + vy * s))
                bw = 2 if (stiff or s >= plen) else 3
                for oy in range(2):
                    for ox in range(bw):
                        tone = max(0, lt - (1 if (oy == 1 and ox == bw - 1) else 0))
                        c.P(lx + ox - bw // 2, ly + oy, mat, tone)

    rmax_rib = c.ramp_len(rib_mat) - 1
    rmax_shd = c.ramp_len(main_mat) - 1
    for idx, (px, py, _, _) in enumerate(sampled):
        u = idx / total
        ix, iy = int(round(px)), int(round(py))
        c.P(ix, iy, rib_mat, min(rmax_rib, max(2, top_t - (1 if u > 0.62 else 0))))
        if u < 0.82:
            c.P(ix, iy + 1, main_mat, min(rmax_shd, max(1, mid_t - 1)))


def draw_fiddlehead(c: MaterialCanvas, cx: int, cy: int, lean: int = -1) -> None:
    """Paint a coiled golden-green Jurassic fern fiddlehead crozier."""
    c.R(cx, cy + 2, 2, 4, "green", 3)
    c.VL(cx, cy + 2, 4, "green", 4)
    bx = cx + lean
    stamp_pad(c, bx - 1, cy - 2, 4, 4, "green", 4)
    c.R(bx, cy - 2, 2, 2, "yellow", 4)
    c.P(bx + 1, cy - 1, "orange", 4)
    c.P(bx + 1, cy + 1, "foliage", 2)


def draw_scaly_fern_trunk(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    *,
    seed: int = 1,
) -> None:
    """Sculpt a fibrous diamond-scaled Jurassic tree-fern trunk."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        dy_tot = max(1, abs(int(round(y1 - y0))))
        for s in range(dy_tot + 1):
            u = s / dy_tot
            cx = x0 + (x1 - x0) * u
            y = int(round(y0 + (y1 - y0) * u))
            w = max(4, int(round(w0 + (w1 - w0) * u)))
            xl = int(round(cx - w / 2))
            row_band = y // 3
            stag = (row_band % 2) * 2
            for dx in range(w):
                x = xl + dx
                fx = dx / max(1, w - 1)
                cell = (dx + stag) % 4
                is_notch = (y % 3 == 2) and (cell in (1, 2))
                if fx < 0.24:
                    mat, t = ("cha", 5) if not is_notch else ("wood", 3)
                elif fx < 0.56:
                    mat, t = ("cha", 4) if cell == 0 else (("wood", 2) if is_notch else ("wood", 4))
                elif fx < 0.82:
                    mat, t = ("wood", 2) if not is_notch else ("darkwood", 1)
                else:
                    mat, t = ("darkwood", 1 if fx < 0.93 else 0)
                if h32(x // 2, row_band, seed) % 7 == 0 and 0.2 < fx < 0.7:
                    mat, t = "moss", 3 if fx < 0.45 else 2
                c.P(x, y, mat, t)


def draw_cycad_caudex(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    *,
    seed: int = 1,
) -> None:
    """Sculpt a chunky pineapple-scaled cycad caudex trunk along curved centerline points."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        dy_tot = max(1, abs(int(round(y1 - y0))))
        for s in range(dy_tot + 1):
            u = s / dy_tot
            cx = x0 + (x1 - x0) * u
            y = int(round(y0 + (y1 - y0) * u))
            w = max(5, int(round(w0 + (w1 - w0) * u)))
            xl = int(round(cx - w / 2))
            row_b = (y + seed) // 4
            stag = (row_b % 2) * 3
            for dx in range(w):
                x = xl + dx
                fx = dx / max(1, w - 1)
                lx = (dx + stag) % 5
                ly = (y + seed) % 4
                is_crevice = (ly == 3) or (lx == 4)
                is_crest = (ly == 0 and lx in (1, 2)) or (lx == 0 and ly in (1, 2))
                if is_crevice:
                    c.P(x, y, "darkwood" if fx > 0.35 else "wood", 0 if fx > 0.6 else 1)
                elif fx < 0.28:
                    c.P(x, y, "floorwood" if is_crest else "cha", 5 if is_crest else 4)
                elif fx < 0.62:
                    c.P(x, y, "cha" if is_crest else "wood", 4 if is_crest else 3)
                elif fx < 0.84:
                    c.P(x, y, "wood", 3 if is_crest else 2)
                else:
                    c.P(x, y, "darkwood", 1)


def draw_cycad_cone(c: MaterialCanvas, cx: int, y_top: int, h: int, rx: float) -> None:
    """Sculpt a glowing golden-orange reproductive cycad strobilus cone."""
    cy_mid = y_top + h / 2.0
    for cy in range(y_top, y_top + h):
        ny = (cy - cy_mid) / max(1.0, h / 2.0)
        hw = max(2, int(round(rx * math.sqrt(max(0.18, 1.0 - ny * ny * 0.85)))))
        for dx in range(-hw, hw + 1):
            px = cx + dx
            fx = (dx + hw) / max(1, 2 * hw)
            sr = (cy - y_top) % 3
            sc = (dx + hw + (cy // 3) % 2) % 3
            if sr == 2 and sc == 2:
                c.P(px, cy, "orange", 2)
            elif fx < 0.36:
                c.P(px, cy, "yellow", 5 if cy < cy_mid + 2 else 4)
            elif fx < 0.72:
                c.P(px, cy, "orange", 4 if sr == 0 else 3)
            else:
                c.P(px, cy, "orange", 2 if cy < cy_mid + 3 else 1)


def draw_araucaria_bough(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    is_left: bool,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    has_cone: bool = False,
) -> None:
    """Sculpt a spiky imbricate Jurassic monkey-puzzle (Araucaria) upturned bough arm."""
    thick_limb(
        c,
        [(x, y, 3) for x, y in pts],
        "cedar" if is_left else "wood",
        "wood",
        "darkwood",
        lit_t=4 if is_left else 3,
        mid_t=2,
        shd_t=1,
        horiz=True,
    )
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(1, int(math.hypot(x1 - x0, y1 - y0)) // 3)
        for s in range(steps + 1):
            u = s / max(1, steps)
            bx = int(round(x0 + (x1 - x0) * u))
            by = int(round(y0 + (y1 - y0) * u))
            is_tip = i == len(pts) - 2 and s >= steps - 1
            tw, th = (5, 4) if is_tip else (4, 4)
            draw_tuft(
                c,
                bx,
                by - (1 if is_tip else 0),
                tw,
                th,
                "foliage" if (i + s) % 2 == 0 else "green",
                lit_t if is_left or is_tip else max(mid_t, lit_t - 1),
                shd_t if not is_tip else mid_t,
                crest_dx=-1 if is_left else 1,
            )
            c.R(bx - 1, by - 3, 2, 2, "lawn" if is_left else "green", min(5, lit_t))
    if has_cone:
        tx, ty = pts[-1]
        cx_cone = tx + (2 if is_left else -4)
        stamp_pad(c, cx_cone, ty - 5, 4, 4, "cha", 5)
        c.R(cx_cone + 1, ty - 5, 2, 2, "yellow", 4)
        c.P(cx_cone + 2, ty - 3, "orange", 3)


def draw_hanging_moss(
    c: MaterialCanvas,
    x: int,
    y_top: int,
    width: int,
    length: int,
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    sway: int = 0,
) -> None:
    """Paint a stepped 2-3px hanging swamp-moss curtain with organic leaf nodes."""
    for dy in range(length):
        sx = sway if dy >= (length * 3) // 5 else 0
        w = max(2, width - (1 if dy >= length - 3 else 0))
        bulge = 1 if (2 <= dy <= length - 4 and dy % 5 in (0, 1)) else 0
        py = y_top + dy
        for dx in range(-bulge if sway <= 0 else 0, w + (bulge if sway > 0 else 0)):
            px = x + sx + dx
            is_left = dx <= 0
            if dy < 2:
                c.P(px, py, "moss", lit_t if is_left else mid_t)
            elif dy < length - 3:
                c.P(px, py, "moss" if is_left else "midori", (lit_t if bulge else mid_t) if is_left else shd_t + 1)
            else:
                c.P(px, py, "midori", mid_t if is_left else shd_t)


def draw_volcanic_rock(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    mossy: bool = True,
    seed: int = 5,
) -> None:
    """Sculpt a 3/4 faceted dark basalt boulder with lit top plane, bevel, and shaded front."""
    top_h = max(3, int(round(h * 0.44)))
    for dy in range(h):
        trim = 2 if dy in (0, h - 1) and w >= 8 else (1 if dy in (0, 1, h - 1) else 0)
        for dx in range(trim, w - trim):
            px, py = x + dx, y + dy
            fx = dx / max(1, w - 1)
            cl = (h32(px // 3, py // 2, seed) % 3) - 1
            if dy < top_h - 1:
                t = 4 + (1 if fx < 0.38 else 0) + (0 if cl >= 0 else -1)
                c.P(px, py, "kuro", max(2, min(6, t)))
            elif dy == top_h - 1:
                c.P(px, py, "stone" if fx < 0.55 else "kuro", 4 if fx < 0.55 else 3)
            elif dy == top_h:
                c.P(px, py, "asphalt", 1)
            else:
                t = 3 if fx < 0.30 else (2 if fx < 0.68 else 1)
                if cl < 0 and fx > 0.4:
                    t = max(0, t - 1)
                c.P(px, py, "kuro" if fx < 0.75 else "asphalt", t)
    if mossy and w >= 7:
        stamp_pad(c, x + 1, y, max(3, w // 2 - 1), 3, "moss", 4)
        c.HL(x + 2, y + 2, max(2, w // 2 - 2), "foliage", 2)


def organic_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int) -> None:
    """Paint a grounded 2px 3/4 contact shadow broken into stepped 4-6px ink clusters (fl <= 0.03)."""
    for dx in range(w):
        if dx in (0, w - 1):
            c.P(x + dx, y, "ink", 1)
            continue
        band = (dx // 5) % 2
        c.P(x + dx, y, "ink", 0 if band == 0 else 1)
        if 1 < dx < w - 2:
            c.P(x + dx, y + 1, "ink", 1 if band == 0 else 0)


def cleanup_confetti_and_selout(
    c: MaterialCanvas,
    *,
    protect_mats: set[str] | None = None,
) -> None:
    """Remove isolated 1px single-tone confetti, then apply Derek Yu v3.1 selective outline."""
    prot = {"ink"} | (protect_mats or set())
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in prot:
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
    foliage_mats = {"foliage", "green", "moss", "midori", "lawn"}
    water_mats = {"blue", "teal", "coolwhite", "white"}
    glow_mats = {"yellow", "orange", "red"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink" or cell[0] in water_mats or cell[0] in glow_mats:
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in foliage_mats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.46) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, 2)))


# ── 1. ph-w05-tree-giant-treefern (-v2, -v3) [64x64] ────────────────────────


def build_giant_treefern_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): S-leaning main tree fern + young right-side basal offshoot pup fern."""
    c = MaterialCanvas(64, 64, ramps)

    draw_volcanic_rock(c, 8, 50, 14, 9, mossy=True, seed=2101)
    # Gracefully S-curved main scaly trunk leaning upper-left (crown cx=27, base cx=31)
    draw_scaly_fern_trunk(c, [(27, 21, 7), (29, 36, 8), (31, 49, 10), (31, 59, 13)], seed=2102)
    # Secondary young pup tree-fern stem rising on lower-right (cx=46, y=38..58)
    draw_scaly_fern_trunk(c, [(46, 38, 5), (45, 50, 6), (44, 58, 8)], seed=2103)
    stamp_pad(c, 22, 54, 8, 4, "moss", 4)
    stamp_pad(c, 35, 55, 8, 4, "moss", 3)
    draw_pinnate_frond(c, [(21, 56), (13, 50), (6, 51)], pinna_len=3, top_t=5, mid_t=3, shd_t=1, seed=2105)

    # Mini pup frond rosette on lower-right (occupying (3,2) and (3,3) naturally!)
    for idx, pts in enumerate([
        [(45, 37), (39, 32), (34, 33)],
        [(47, 37), (53, 33), (59, 36)],
        [(46, 39), (52, 45), (57, 52)],
        [(45, 39), (40, 45), (37, 51)],
    ]):
        draw_pinnate_frond(c, pts, pinna_len=3, top_t=5 if idx % 2 == 0 else 4, mid_t=3, shd_t=1, seed=2110 + idx)
    draw_fiddlehead(c, 46, 35, lean=1)

    # Main upper-left S-leaning wide rosette (cx=27, cy=20; spans all 4 top/mid columns!)
    for idx, pts in enumerate([
        [(25, 19), (16, 10), (7, 7)],
        [(29, 19), (41, 10), (53, 8)],
        [(26, 18), (21, 9), (17, 4)],
        [(28, 18), (35, 9), (42, 5)],
    ]):
        draw_pinnate_frond(c, pts, pinna_len=4, main_mat="green", sec_mat="foliage", top_t=5 if idx != 1 else 4, mid_t=3, shd_t=0, seed=2120 + idx)

    draw_fiddlehead(c, 25, 16, lean=-1)
    draw_fiddlehead(c, 29, 17, lean=1)

    for idx, pts in enumerate([
        [(25, 20), (14, 17), (4, 23)],
        [(30, 20), (44, 17), (56, 23)],
        [(25, 22), (15, 27), (6, 36)],
        [(29, 22), (40, 26), (50, 31)],
        [(27, 23), (22, 31), (19, 40)],
    ]):
        is_left = idx in (0, 2, 4)
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=5 if idx < 3 else 4,
            main_mat="foliage",
            sec_mat="lawn" if is_left else "green",
            top_t=6 if is_left else 5,
            mid_t=4 if is_left else 3,
            shd_t=1,
            seed=2130 + idx * 7,
        )

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    organic_foot_shadow(c, 9, 59, 45)
    return c


def build_giant_treefern_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-crowned Y-forked elder tree fern with dry ochre frond skirts."""
    c = MaterialCanvas(64, 64, ramps)

    draw_volcanic_rock(c, 9, 51, 13, 8, mossy=True, seed=2201)
    draw_volcanic_rock(c, 42, 51, 13, 8, mossy=True, seed=2202)
    # Shared thick scaly base splitting at y=40 into taller right-center trunk & shorter left-center trunk
    draw_scaly_fern_trunk(c, [(32, 40, 10), (32, 51, 12), (32, 59, 15)], seed=2203)
    draw_scaly_fern_trunk(c, [(21, 25, 6), (25, 34, 7), (29, 42, 7)], seed=2204)
    draw_scaly_fern_trunk(c, [(41, 19, 7), (38, 31, 7), (35, 42, 8)], seed=2205)

    # Shaggy dried ochre-straw dead frond skirts hanging under each crown
    stamp_pad(c, 16, 27, 10, 5, "straw", 3)
    c.R(18, 29, 6, 4, "cha", 3)
    stamp_pad(c, 36, 21, 10, 5, "cha", 3)
    c.R(38, 23, 6, 4, "wood", 2)

    draw_pinnate_frond(c, [(24, 57), (16, 51), (8, 53)], pinna_len=3, top_t=5, mid_t=3, shd_t=1, seed=2206)
    draw_pinnate_frond(c, [(40, 57), (48, 51), (55, 53)], pinna_len=3, top_t=4, mid_t=3, shd_t=1, seed=2207)

    # Left Lower Crown (cx=21, cy=24)
    for idx, pts in enumerate([
        [(19, 23), (12, 14), (6, 10)],
        [(22, 22), (17, 12), (13, 6)],
        [(19, 25), (11, 24), (4, 29)],
        [(20, 26), (13, 33), (7, 41)],
        [(22, 26), (24, 33), (25, 40)],
    ]):
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=4,
            main_mat="foliage" if idx >= 2 else "green",
            sec_mat="lawn" if idx >= 2 else "foliage",
            top_t=6 if idx >= 2 else 5,
            mid_t=4 if idx >= 2 else 3,
            shd_t=1,
            seed=2210 + idx * 5,
        )
    draw_fiddlehead(c, 21, 21, lean=-1)

    # Right Taller Dominant Crown (cx=41, cy=18)
    for idx, pts in enumerate([
        [(39, 17), (32, 9), (26, 5)],
        [(43, 17), (50, 9), (57, 7)],
        [(42, 16), (45, 9), (48, 4)],
        [(43, 19), (51, 18), (59, 23)],
        [(43, 20), (50, 27), (57, 36)],
        [(39, 20), (34, 27), (31, 35)],
    ]):
        is_lit = idx in (0, 5)
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=4,
            main_mat="foliage" if idx >= 3 else "green",
            sec_mat="green" if is_lit else "foliage",
            top_t=5 if is_lit else 4,
            mid_t=3,
            shd_t=1 if idx >= 3 else 0,
            seed=2230 + idx * 7,
        )
    draw_fiddlehead(c, 40, 15, lean=-1)
    draw_fiddlehead(c, 43, 15, lean=1)

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    organic_foot_shadow(c, 10, 59, 44)
    return c


# ── 2. ph-w05-tree-king-cycad (-v2, -v3) [48x64] ────────────────────────────


def build_king_cycad_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Curved stout elder cycad with triple golden cones + basal left pup rosette."""
    c = MaterialCanvas(48, 64, ramps)

    draw_volcanic_rock(c, 30, 51, 13, 8, mossy=True, seed=2301)
    # Curved stout pineapple caudex leaning slightly upper-right (crown cx=26, base cx=23)
    draw_cycad_caudex(c, [(26, 27, 13), (25, 40, 16), (23, 52, 15), (23, 58, 16)], seed=2302)
    # Small offset pup cycad bulb on lower-left (x=7..16, y=48..58)
    draw_cycad_caudex(c, [(11, 48, 7), (12, 58, 8)], seed=2303)
    stamp_pad(c, 17, 55, 11, 4, "moss", 4)

    # Mini spiky fronds & bright orange seed cone on lower-left basal pup!
    for idx, pts in enumerate([
        [(10, 47), (6, 42), (3, 41)],
        [(13, 47), (17, 43), (20, 44)],
        [(10, 49), (6, 53), (3, 56)],
    ]):
        draw_pinnate_frond(c, pts, pinna_len=2, top_t=5, mid_t=3, shd_t=1, stiff=True, seed=2310 + idx)
    draw_cycad_cone(c, 11, 42, 6, 2.2)

    # Rear stiff dark-green fronds on main elder crown (cx=26, cy=25)
    for idx, pts in enumerate([
        [(23, 24), (13, 14), (4, 9)],
        [(29, 24), (37, 14), (44, 10)],
        [(24, 23), (18, 12), (12, 5)],
        [(28, 23), (33, 12), (37, 6)],
    ]):
        draw_pinnate_frond(c, pts, pinna_len=4, main_mat="midori", sec_mat="foliage", top_t=5 if idx % 2 == 0 else 4, mid_t=3, shd_t=0, stiff=True, seed=2320 + idx)

    # Triple Cluster of Golden-Orange Reproductive Cones!
    draw_cycad_cone(c, 21, 13, 12, 3.0)
    draw_cycad_cone(c, 30, 14, 11, 2.8)
    draw_cycad_cone(c, 26, 9, 15, 3.6)
    stamp_pad(c, 19, 23, 14, 4, "cha", 4)

    # Front & lateral stiff spiky emerald cycad fronds
    for idx, pts in enumerate([
        [(22, 25), (12, 23), (3, 26)],
        [(30, 25), (38, 24), (45, 28)],
        [(22, 27), (14, 32), (7, 38)],
        [(30, 27), (37, 33), (43, 41)],
        [(26, 28), (27, 35), (29, 42)],
    ]):
        is_left = idx in (0, 2)
        draw_pinnate_frond(c, pts, pinna_len=4, main_mat="foliage", sec_mat="green" if is_left else "midori", top_t=6 if is_left else 5, mid_t=3, shd_t=1, stiff=True, seed=2330 + idx)

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    organic_foot_shadow(c, 6, 59, 36)
    return c


def build_king_cycad_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Bifurcated Y-headed ancient king cycad with two distinct cone-bearing crowns."""
    c = MaterialCanvas(48, 64, ramps)

    draw_volcanic_rock(c, 5, 51, 12, 8, mossy=True, seed=2401)
    draw_volcanic_rock(c, 32, 52, 11, 7, mossy=True, seed=2402)

    # Shared thick pineapple base branching into taller left head (cx=17, y=24) & lower right head (cx=32, y=29)
    draw_cycad_caudex(c, [(24, 41, 15), (24, 51, 17), (24, 58, 18)], seed=2403)
    draw_cycad_caudex(c, [(17, 25, 10), (20, 34, 11), (22, 43, 11)], seed=2404)
    draw_cycad_caudex(c, [(32, 30, 10), (29, 37, 11), (27, 43, 11)], seed=2405)
    stamp_pad(c, 18, 55, 12, 4, "moss", 4)

    # Left Taller Head (cx=17, cy=24) + its own golden cone & spiky frond whorl
    for idx, pts in enumerate([
        [(15, 22), (8, 13), (3, 8)],
        [(16, 21), (13, 11), (10, 5)],
        [(19, 22), (24, 13), (28, 7)],
    ]):
        draw_pinnate_frond(c, pts, pinna_len=3, main_mat="midori", sec_mat="foliage", top_t=5, mid_t=3, shd_t=0, stiff=True, seed=2410 + idx)
    draw_cycad_cone(c, 17, 10, 13, 3.2)
    for idx, pts in enumerate([
        [(14, 24), (7, 23), (2, 27)],
        [(15, 25), (9, 32), (4, 39)],
        [(18, 25), (20, 32), (21, 39)],
    ]):
        draw_pinnate_frond(c, pts, pinna_len=3, main_mat="foliage", sec_mat="green", top_t=6, mid_t=3, shd_t=1, stiff=True, seed=2420 + idx)

    # Right Secondary Head (cx=32, cy=29) + its own golden cone & spiky frond whorl
    for idx, pts in enumerate([
        [(33, 27), (38, 17), (43, 11)],
        [(31, 27), (34, 17), (37, 9)],
    ]):
        draw_pinnate_frond(c, pts, pinna_len=3, main_mat="midori", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, stiff=True, seed=2430 + idx)
    draw_cycad_cone(c, 32, 16, 12, 3.0)
    for idx, pts in enumerate([
        [(34, 29), (40, 27), (45, 30)],
        [(34, 30), (39, 36), (44, 42)],
        [(30, 30), (28, 36), (27, 42)],
    ]):
        draw_pinnate_frond(c, pts, pinna_len=3, main_mat="foliage", sec_mat="midori", top_t=5, mid_t=3, shd_t=1, stiff=True, seed=2440 + idx)

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    organic_foot_shadow(c, 6, 59, 36)
    return c


# ── 3. ph-w05-tree-araucaria-monkey (-v2, -v3) [64x80] ──────────────────────


def _paint_ringed_bole(c: MaterialCanvas, pts: list[tuple[float, float, int]]) -> None:
    """Paint a curved or angled hoop-ringed Jurassic Araucaria conifer trunk."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        dy_tot = max(1, abs(int(round(y1 - y0))))
        for s in range(dy_tot + 1):
            u = s / dy_tot
            cx = x0 + (x1 - x0) * u
            y = int(round(y0 + (y1 - y0) * u))
            w = max(4, int(round(w0 + (w1 - w0) * u)))
            xl = int(round(cx - w / 2))
            is_hoop = y % 5 == 0
            for dx in range(w):
                fx = dx / max(1, w - 1)
                if is_hoop:
                    c.P(xl + dx, y, "cedar" if fx < 0.35 else ("soil" if fx < 0.7 else "darkwood"), 4 if fx < 0.35 else 1)
                elif fx < 0.28:
                    c.P(xl + dx, y, "cedar", 5 if y < 52 else 4)
                elif fx < 0.60:
                    c.P(xl + dx, y, "wood", 4 if (y // 5) % 2 == 0 else 3)
                elif fx < 0.82:
                    c.P(xl + dx, y, "wood", 2)
                else:
                    c.P(xl + dx, y, "darkwood", 1 if fx < 0.92 else 0)


def build_araucaria_monkey_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Wind-swept asymmetric S-curved Araucaria with alternating staggered bough shelves."""
    c = MaterialCanvas(64, 80, ramps)

    draw_volcanic_rock(c, 39, 64, 17, 11, mossy=True, seed=2501)
    draw_volcanic_rock(c, 8, 67, 12, 8, mossy=True, seed=2502)
    draw_pinnate_frond(c, [(22, 73), (14, 67), (6, 69)], pinna_len=3, top_t=5, mid_t=3, shd_t=1, seed=2503)
    draw_pinnate_frond(c, [(45, 73), (52, 68), (58, 70)], pinna_len=2, top_t=4, mid_t=3, shd_t=1, seed=2504)

    # Gently wind-curved ringed Araucaria trunk (base cx=34 -> mid cx=29 -> top cx=30)
    _paint_ringed_bole(c, [(30, 17, 7), (29, 38, 8), (32, 58, 9), (34, 75, 12)])
    thick_limb(c, [(30, 65, 5), (24, 72, 5), (18, 76, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 65, 5), (42, 72, 5), (46, 76, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Staggered Alternating Spiky Monkey-Puzzle Boughs (occupying all 4 cols across ry=1,2,3!)
    draw_araucaria_bough(c, [(33, 56), (45, 58), (56, 55)], is_left=False, lit_t=4, mid_t=2, shd_t=0)
    draw_araucaria_bough(c, [(29, 50), (17, 53), (6, 49)], is_left=True, lit_t=5, mid_t=3, shd_t=1, has_cone=True)
    draw_araucaria_bough(c, [(31, 42), (44, 45), (57, 42)], is_left=False, lit_t=4, mid_t=3, shd_t=1, has_cone=True)
    draw_araucaria_bough(c, [(28, 34), (16, 37), (5, 33)], is_left=True, lit_t=6, mid_t=4, shd_t=1)
    draw_araucaria_bough(c, [(31, 27), (44, 30), (55, 26)], is_left=False, lit_t=5, mid_t=3, shd_t=1)
    draw_tuft(c, 30, 47, 8, 4, "foliage", 5, 1)
    draw_tuft(c, 29, 31, 9, 4, "foliage", 5, 2)

    # Wide Left-Swept Umbrella Apex Dome (occupying all 4 top cells ry=0!)
    draw_araucaria_bough(c, [(28, 18), (16, 19), (6, 14)], is_left=True, lit_t=6, mid_t=4, shd_t=1, has_cone=True)
    draw_araucaria_bough(c, [(32, 18), (44, 19), (53, 15)], is_left=False, lit_t=5, mid_t=3, shd_t=1)
    sculpt_tuft_lobe(c, 18, 11, 12, 5, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=2511)
    sculpt_tuft_lobe(c, 42, 12, 11, 5, main_mat="foliage", sec_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=2512)
    sculpt_tuft_lobe(c, 29, 7, 12, 5, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=2, seed=2513)

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    organic_foot_shadow(c, 8, 75, 48)
    return c


def build_araucaria_monkey_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-leader Y-forked Jurassic Araucaria with two staggered umbrella spires."""
    c = MaterialCanvas(64, 80, ramps)

    draw_volcanic_rock(c, 8, 66, 14, 9, mossy=True, seed=2601)
    draw_volcanic_rock(c, 43, 66, 13, 9, mossy=True, seed=2602)
    draw_pinnate_frond(c, [(22, 73), (14, 67), (7, 69)], pinna_len=3, top_t=5, mid_t=3, shd_t=1, seed=2603)
    draw_pinnate_frond(c, [(41, 73), (49, 67), (57, 69)], pinna_len=3, top_t=4, mid_t=3, shd_t=1, seed=2604)

    # Lower trunk splitting at y=44 into taller left spire (cx=22, y=14) & lower right spire (cx=43, y=22)
    _paint_ringed_bole(c, [(32, 43, 9), (32, 60, 10), (32, 75, 13)])
    _paint_ringed_bole(c, [(22, 15, 6), (25, 30, 7), (30, 45, 7)])
    _paint_ringed_bole(c, [(43, 23, 6), (39, 34, 7), (35, 45, 7)])

    thick_limb(c, [(28, 65, 5), (22, 72, 5), (17, 76, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 65, 5), (42, 72, 5), (47, 76, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    stamp_pad(c, 25, 72, 4, 4, "orange", 4)
    c.R(26, 72, 2, 2, "yellow", 5)

    # Lower & Mid Whorl Skirt Boughs (occupying ry=2 and ry=3 across all 4 columns!)
    draw_araucaria_bough(c, [(29, 53), (17, 56), (6, 52)], is_left=True, lit_t=5, mid_t=3, shd_t=1)
    draw_araucaria_bough(c, [(35, 53), (47, 56), (57, 53)], is_left=False, lit_t=4, mid_t=2, shd_t=0)
    draw_tuft(c, 32, 55, 9, 4, "foliage", 4, 1)

    draw_araucaria_bough(c, [(24, 37), (14, 40), (5, 36)], is_left=True, lit_t=6, mid_t=4, shd_t=1, has_cone=True)
    draw_araucaria_bough(c, [(40, 39), (50, 42), (58, 38)], is_left=False, lit_t=4, mid_t=3, shd_t=1)

    # Right Secondary Umbrella Crown (cx=43, y=13..29 -> occupies (2,0), (3,0), (2,1), (3,1)!)
    draw_araucaria_bough(c, [(41, 25), (34, 27), (29, 24)], is_left=True, lit_t=5, mid_t=3, shd_t=1)
    draw_araucaria_bough(c, [(45, 25), (53, 26), (59, 22)], is_left=False, lit_t=5, mid_t=3, shd_t=1, has_cone=True)
    sculpt_tuft_lobe(c, 44, 17, 12, 5, main_mat="foliage", sec_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=2611)
    sculpt_tuft_lobe(c, 48, 12, 8, 4, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=2612)

    # Left Taller Primary Umbrella Crown (cx=21, y=4..22 -> occupies (0,0), (1,0), (0,1), (1,1)!)
    draw_araucaria_bough(c, [(19, 18), (11, 19), (5, 15)], is_left=True, lit_t=6, mid_t=4, shd_t=1, has_cone=True)
    draw_araucaria_bough(c, [(24, 18), (32, 19), (37, 15)], is_left=False, lit_t=5, mid_t=3, shd_t=1)
    sculpt_tuft_lobe(c, 15, 11, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=2613)
    sculpt_tuft_lobe(c, 23, 7, 11, 5, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=2, seed=2614)

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    organic_foot_shadow(c, 8, 75, 48)
    return c


# ── 4. ph-w05-tree-swamp-cypress (-v2, -v3) [64x64] ──────────────────────────


def _paint_marsh_water_base(c: MaterialCanvas, seed: int = 1) -> None:
    """Paint the shallow blue marsh water pool across all 4 bottom cells (x=4..59, y=49..62)."""
    for py in range(49, 63):
        ny = (py - 55.5) / 7.0
        span = int(round(27 * math.sqrt(max(0.0, 1.0 - ny * ny * 0.85))))
        if span < 5:
            continue
        for px in range(32 - span, 32 + span):
            dx = (px - 32) / max(1.0, float(span))
            edge = py in (49, 62) or abs(px - 32) >= span - 2
            wave = (px // 4 + py + seed) % 4
            if edge:
                c.P(px, py, "blue", 1 if (py >= 57 or dx > 0.3) else 2)
            elif wave == 0 and py < 60:
                c.P(px, py, "blue", 4 if dx < 0.25 else 3)
            elif wave == 2 and dx < 0.35:
                c.P(px, py, "teal", 3)
            else:
                c.P(px, py, "blue", 3 if dx < 0.35 else 2)


def build_swamp_cypress_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Leaning gnarled swamp cypress with arched water-tunnel root & tall right knees."""
    c = MaterialCanvas(64, 64, ramps)
    _paint_marsh_water_base(c, seed=2)

    sculpt_tuft_lobe(c, 15, 25, 10, 6, main_mat="midori", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=2701)
    sculpt_tuft_lobe(c, 48, 28, 10, 6, main_mat="midori", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=2702)
    draw_hanging_moss(c, 7, 25, 3, 20, lit_t=4, mid_t=3, shd_t=1, sway=-1)

    # Leaning swamp-cypress trunk (upper-left cx=28 -> mid cx=31 -> arched stilt buttresses over blue water!)
    thick_limb(c, [(26, 30, 5), (15, 25, 4), (8, 24, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(34, 32, 5), (45, 28, 4), (54, 27, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(28, 25, 9), (30, 36, 10), (31, 45, 11)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)

    # High-arched stilt buttress roots framing a visible blue marsh-water root tunnel at x=26..34, y=50..55!
    thick_limb(c, [(27, 43, 6), (20, 50, 5), (14, 56, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(29, 45, 4), (24, 53, 4), (22, 58, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 44, 6), (40, 51, 5), (44, 57, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    c.R(26, 48, 9, 2, "darkwood", 0)  # arch soffit shadow above blue water tunnel!
    c.R(26, 50, 8, 5, "blue", 1)      # dark blue marsh water visible right through the root arch!
    c.HL(27, 54, 6, "blue", 4)

    # Trio of tall emergent cypress knees on the right marsh flat + floating lilypad on left
    for kx, ky, kh in ((48, 46, 9), (53, 48, 7), (10, 49, 6)):
        for dy in range(kh):
            kw = 2 if dy < 2 else (3 if dy < 5 else 4)
            for dx in range(kw):
                c.P(kx + dx - kw // 2, ky + dy, "cedar" if dx == 0 else "wood", 4 if dx == 0 else (2 if dx < kw - 1 else 1))
        c.HL(kx - 3, ky + kh, 6, "blue", 5)

    c.HL(12, 57, 9, "blue", 5)
    c.HL(39, 58, 9, "blue", 5)
    stamp_pad(c, 15, 59, 6, 3, "green", 4)

    # Asymmetric Left-Cantilevered Bayou Canopy + Long Weeping Moss Curtains
    sculpt_tuft_lobe(c, 11, 21, 10, 6, main_mat="foliage", sec_mat="midori", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=2711)
    sculpt_tuft_lobe(c, 52, 24, 9, 6, main_mat="midori", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=2712)
    sculpt_tuft_lobe(c, 26, 23, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=2713)
    sculpt_tuft_lobe(c, 41, 25, 10, 6, main_mat="foliage", sec_mat="midori", top_t=4, mid_t=3, shd_t=1, seed=2714)

    sculpt_tuft_lobe(c, 15, 13, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=2715)
    sculpt_tuft_lobe(c, 45, 16, 11, 6, main_mat="foliage", sec_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=2716)
    sculpt_tuft_lobe(c, 29, 14, 11, 6, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=2717)

    sculpt_tuft_lobe(c, 21, 7, 10, 5, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=2718)
    sculpt_tuft_lobe(c, 37, 9, 9, 5, main_mat="foliage", sec_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=2719)

    draw_hanging_moss(c, 12, 26, 3, 18, lit_t=5, mid_t=4, shd_t=2, sway=-1)
    draw_hanging_moss(c, 19, 28, 3, 15, lit_t=5, mid_t=3, shd_t=1, sway=0)
    draw_hanging_moss(c, 45, 30, 2, 12, lit_t=4, mid_t=3, shd_t=1, sway=1)
    draw_hanging_moss(c, 52, 29, 3, 14, lit_t=4, mid_t=2, shd_t=1, sway=1)

    cleanup_confetti_and_selout(c)
    return c


def build_swamp_cypress_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-bole swamp cypress in shallow blue water + mossy half-submerged nurse log."""
    c = MaterialCanvas(64, 64, ramps)
    _paint_marsh_water_base(c, seed=5)

    sculpt_tuft_lobe(c, 15, 27, 10, 6, main_mat="midori", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=2801)
    sculpt_tuft_lobe(c, 49, 26, 10, 6, main_mat="midori", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=2802)

    # Twin-bole swamp cypress trunks rising out of shared fluted marsh base (left cx=25, right cx=39)
    thick_limb(c, [(24, 24, 7), (25, 38, 8), (27, 51, 9)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(41, 27, 7), (39, 39, 8), (36, 51, 9)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    c.R(29, 44, 6, 9, "darkwood", 1)
    thick_limb(c, [(24, 46, 5), (18, 53, 5), (14, 57, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(32, 48, 5), (32, 57, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(39, 46, 5), (45, 53, 5), (50, 56, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Half-submerged mossy nurse log floating in left blue water (x=7..19, y=53..57) + ripples!
    thick_limb(c, [(8, 55, 4), (17, 56, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    stamp_pad(c, 9, 53, 6, 3, "moss", 4)
    c.HL(7, 58, 13, "blue", 5)
    c.HL(27, 58, 10, "blue", 5)
    c.HL(44, 57, 9, "blue", 4)
    stamp_pad(c, 47, 59, 6, 3, "green", 4)

    # Staggered Twin-Crown Bayou Canopy Shelves + Hanging Moss
    sculpt_tuft_lobe(c, 11, 23, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=2811)
    sculpt_tuft_lobe(c, 52, 22, 10, 6, main_mat="midori", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=2812)
    sculpt_tuft_lobe(c, 23, 21, 10, 6, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=2813)
    sculpt_tuft_lobe(c, 41, 22, 10, 6, main_mat="foliage", sec_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=2814)

    sculpt_tuft_lobe(c, 18, 12, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=2815)
    sculpt_tuft_lobe(c, 45, 14, 11, 6, main_mat="foliage", sec_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=2816)
    sculpt_tuft_lobe(c, 22, 7, 10, 5, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=2817)
    sculpt_tuft_lobe(c, 42, 9, 9, 5, main_mat="foliage", sec_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=2818)

    draw_hanging_moss(c, 9, 28, 3, 15, lit_t=5, mid_t=3, shd_t=1, sway=-1)
    draw_hanging_moss(c, 31, 26, 3, 14, lit_t=4, mid_t=3, shd_t=1, sway=0)
    draw_hanging_moss(c, 49, 27, 3, 16, lit_t=4, mid_t=3, shd_t=1, sway=1)
    draw_hanging_moss(c, 55, 27, 2, 13, lit_t=3, mid_t=2, shd_t=1, sway=1)

    cleanup_confetti_and_selout(c)
    return c


# ── 5. ph-w05-bush-giant-horsetail (-v2, -v3) [32x48] ────────────────────────


def _draw_horsetail_stalk(
    c: MaterialCanvas,
    cx_top: int,
    cx_bot: int,
    y_top: int,
    y_bot: int,
    width: int,
    *,
    is_lit: bool = True,
    whorl_span: int = 3,
) -> None:
    """Sculpt an upright or angled jointed Calamites horsetail stalk + radial whorls + golden cone."""
    cone_h = 5
    dy_body = max(1, y_bot - (y_top + cone_h))
    for y in range(y_top + cone_h, y_bot + 1):
        u = (y - (y_top + cone_h)) / dy_body
        cx = int(round(cx_top + (cx_bot - cx_top) * u))
        is_node = (y - (y_top + cone_h)) % 6 == 0
        for dx in range(width):
            px = cx - width // 2 + dx
            if is_node:
                c.P(px, y, "darkwood" if dx >= width - 1 else "foliage", 1 if dx > 0 else 2)
            elif dx == 0:
                c.P(px, y, "lawn" if is_lit else "green", 5 if is_lit else 4)
            elif dx < width - 1:
                c.P(px, y, "green" if is_lit else "foliage", 3)
            else:
                c.P(px, y, "foliage", 1)

        if is_node and y < y_bot - 3:
            c.HL(cx - width // 2 - whorl_span, y - 1, whorl_span, "green" if is_lit else "foliage", 5 if is_lit else 4)
            c.HL(cx - width // 2 - (whorl_span - 1), y, whorl_span - 1, "foliage", 3)
            c.HL(cx + (width + 1) // 2, y - 1, whorl_span, "green", 4 if is_lit else 3)
            c.HL(cx + (width + 1) // 2, y, whorl_span - 1, "foliage", 1)
            c.P(cx, y - 1, "lawn", 5)

    for dy in range(cone_h):
        cw = 2 if dy == 0 else (4 if dy in (2, 3) else 3)
        for dx in range(cw):
            px = cx_top - cw // 2 + dx
            py = y_top + dy
            if dx == 0:
                c.P(px, py, "yellow", 5 if dy < 3 else 4)
            elif dx < cw - 1:
                c.P(px, py, "orange", 4 if dy % 2 == 0 else 3)
            else:
                c.P(px, py, "cha", 2)


def build_giant_horsetail_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Right-dominant twin Calamites spires + leaning left stalk + blue marsh puddle."""
    c = MaterialCanvas(32, 48, ramps)

    stamp_pad(c, 3, 36, 26, 8, "soil", 2)
    stamp_pad(c, 4, 35, 13, 6, "moss", 4)
    stamp_pad(c, 16, 35, 12, 6, "foliage", 3)
    # Shallow blue-teal marsh water pocket at front-left base
    c.R(6, 41, 12, 3, "blue", 3)
    c.HL(7, 41, 7, "teal", 5)

    # Angled left Calamites stalk (occupies (0,0) and (0,1)!) + tall twin right spires (occupies (1,0)!)
    _draw_horsetail_stalk(c, 7, 11, 10, 38, 3, is_lit=True)
    _draw_horsetail_stalk(c, 13, 14, 15, 39, 3, is_lit=True)
    _draw_horsetail_stalk(c, 19, 19, 3, 39, 4, is_lit=True)
    _draw_horsetail_stalk(c, 25, 24, 8, 40, 3, is_lit=False)
    # Young foreground horsetail sprout on left
    _draw_horsetail_stalk(c, 6, 7, 25, 40, 2, is_lit=True, whorl_span=2)

    draw_tuft(c, 19, 41, 8, 3, "moss", 4, 2, crest_dx=-1)
    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange", "teal", "blue"})
    organic_foot_shadow(c, 4, 44, 24)
    return c


def build_giant_horsetail_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): V-splayed feathery Calamites clump rooted around a mossy basalt rock."""
    c = MaterialCanvas(32, 48, ramps)

    draw_volcanic_rock(c, 11, 35, 11, 9, mossy=True, seed=2901)
    stamp_pad(c, 3, 37, 11, 7, "moss", 4)
    stamp_pad(c, 19, 37, 10, 7, "foliage", 3)

    # V-splayed primary feathery Calamites stalks flanking the central mossy basalt stone!
    _draw_horsetail_stalk(c, 8, 11, 4, 38, 4, is_lit=True, whorl_span=4)
    _draw_horsetail_stalk(c, 23, 20, 5, 39, 4, is_lit=False, whorl_span=4)
    # Shorter central & outer young spore-cone shoots
    _draw_horsetail_stalk(c, 15, 16, 13, 36, 3, is_lit=True, whorl_span=3)
    _draw_horsetail_stalk(c, 5, 6, 20, 40, 2, is_lit=True, whorl_span=2)
    _draw_horsetail_stalk(c, 27, 26, 21, 40, 2, is_lit=False, whorl_span=2)

    draw_tuft(c, 8, 41, 6, 3, "moss", 5, 3, crest_dx=-1)
    draw_tuft(c, 23, 41, 6, 3, "moss", 4, 2, crest_dx=1)
    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    organic_foot_shadow(c, 4, 44, 24)
    return c


# ── 6. ph-w05-fern-jurassic-fronds (-v2, -v3) [48x32] ────────────────────────


def build_fern_jurassic_fronds_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Dual-crown fern drift (tall left-center rosette + young golden-green right clump)."""
    c = MaterialCanvas(48, 32, ramps)

    draw_volcanic_rock(c, 22, 20, 11, 8, mossy=True, seed=3001)
    stamp_pad(c, 8, 22, 16, 6, "moss", 3)
    stamp_pad(c, 31, 23, 12, 5, "moss", 3)

    # Primary Left-Center Fern Rosette (cx=17, cy=18 -> covers cols 0 & 1 across ry=0,1!)
    for idx, pts in enumerate([
        [(15, 17), (9, 9), (3, 5)],
        [(17, 16), (15, 8), (13, 3)],
        [(19, 17), (25, 9), (30, 5)],
        [(15, 19), (8, 17), (2, 20)],
        [(16, 20), (10, 24), (4, 27)],
        [(19, 20), (23, 24), (26, 27)],
    ]):
        is_lit = idx in (0, 1, 3, 4)
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=4 if idx >= 3 else 3,
            main_mat="foliage" if idx >= 3 else "green",
            sec_mat="lawn" if is_lit else "foliage",
            top_t=6 if is_lit else 5,
            mid_t=4 if is_lit else 3,
            shd_t=1,
            seed=3010 + idx * 7,
        )
    draw_fiddlehead(c, 17, 14, lean=-1)

    # Secondary Young Golden-Green Fern Clump on Right (cx=35, cy=19 -> covers col 2 across ry=0,1!)
    for idx, pts in enumerate([
        [(35, 18), (39, 10), (44, 6)],
        [(34, 18), (32, 11), (34, 5)],
        [(36, 19), (41, 18), (45, 21)],
        [(36, 21), (40, 24), (44, 27)],
        [(33, 21), (31, 25), (30, 28)],
    ]):
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=3,
            main_mat="green",
            sec_mat="yellow" if idx in (0, 2) else "foliage",
            rib_mat="yellow" if idx == 0 else "green",
            top_t=5,
            mid_t=3,
            shd_t=1,
            seed=3030 + idx * 5,
        )
    draw_fiddlehead(c, 35, 16, lean=1)

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    organic_foot_shadow(c, 6, 28, 36)
    return c


def build_fern_jurassic_fronds_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Wind-arched Marattia fern thicket rooted right-center with 3 tall croziers."""
    c = MaterialCanvas(48, 32, ramps)

    stamp_pad(c, 16, 21, 22, 7, "moss", 3)
    stamp_pad(c, 24, 18, 11, 7, "cha", 4)
    c.R(27, 19, 6, 5, "wood", 2)

    # Sweeping wind-arched rear & upper fronds spanning all 3 top cells (ry=0)
    for idx, pts in enumerate([
        [(26, 17), (16, 10), (4, 7)],
        [(28, 16), (20, 8), (12, 4)],
        [(30, 16), (27, 8), (24, 3)],
        [(32, 17), (38, 10), (44, 7)],
    ]):
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=4 if idx == 0 else 3,
            main_mat="green",
            sec_mat="foliage",
            top_t=5 if idx < 3 else 4,
            mid_t=3 if idx < 3 else 2,
            shd_t=0,
            seed=3101 + idx * 7,
        )

    # Trio of tall unfurling golden-orange fiddlehead croziers on right-center crown
    draw_fiddlehead(c, 28, 12, lean=-1)
    draw_fiddlehead(c, 33, 13, lean=-1)
    draw_fiddlehead(c, 37, 15, lean=1)

    # Long sweeping foreground emerald fronds cascading left & right across ry=1
    for idx, pts in enumerate([
        [(25, 18), (14, 16), (3, 20)],
        [(26, 20), (15, 23), (5, 27)],
        [(29, 21), (22, 25), (16, 28)],
        [(33, 19), (40, 18), (45, 22)],
        [(32, 21), (38, 24), (43, 27)],
    ]):
        is_left = idx < 3
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=4,
            main_mat="foliage",
            sec_mat="lawn" if is_left else "green",
            top_t=6 if is_left else 5,
            mid_t=4 if is_left else 3,
            shd_t=1,
            seed=3120 + idx * 9,
        )

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    organic_foot_shadow(c, 6, 28, 36)
    return c


# ── fitsWhereBaseFits Cell-Mask Enforcement & Validation ──────────────────────


BUILDERS = {
    "ph-w05-tree-giant-treefern-v2": build_giant_treefern_v2,
    "ph-w05-tree-giant-treefern-v3": build_giant_treefern_v3,
    "ph-w05-tree-king-cycad-v2": build_king_cycad_v2,
    "ph-w05-tree-king-cycad-v3": build_king_cycad_v3,
    "ph-w05-tree-araucaria-monkey-v2": build_araucaria_monkey_v2,
    "ph-w05-tree-araucaria-monkey-v3": build_araucaria_monkey_v3,
    "ph-w05-tree-swamp-cypress-v2": build_swamp_cypress_v2,
    "ph-w05-tree-swamp-cypress-v3": build_swamp_cypress_v3,
    "ph-w05-bush-giant-horsetail-v2": build_giant_horsetail_v2,
    "ph-w05-bush-giant-horsetail-v3": build_giant_horsetail_v3,
    "ph-w05-fern-jurassic-fronds-v2": build_fern_jurassic_fronds_v2,
    "ph-w05-fern-jurassic-fronds-v3": build_fern_jurassic_fronds_v3,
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
    items = catalog["batches"]["ph05_v01"]["items"]

    generated: dict[str, np.ndarray] = {}
    by_variant_of: dict[str, list[str]] = {}

    for item in items:
        item_id = item["id"]
        base_png_path = CAT_DIR / item["basePng"]
        base_img = Image.open(base_png_path).convert("RGBA")
        canvas = BUILDERS[item_id](ramps)
        raw_img = canvas.to_image() if hasattr(canvas, "to_image") else None
        if raw_img is None:
            out_path = OUT_DIR / f"{item_id}.png"
            canvas.save(out_path)
            raw_img = Image.open(out_path).convert("RGBA")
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
