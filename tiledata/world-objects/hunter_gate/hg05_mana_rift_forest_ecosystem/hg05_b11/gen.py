#!/usr/bin/env python3
"""HG05 Micro-Batch 11 generator — hg-w05-elder-hollow-gate (80x80, 5x5 tiles).

Colossal 3/4 ancient hollow mana tree with a dark glowing blue dimensional rift
opening inside its parted root arch (OPRN v5 + Derek Yu v3.1 craft mode).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b11/pieces"
TARGET_ID = "hg-w05-elder-hollow-gate"


def _qbez(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], steps: int = 44) -> list[tuple[float, float]]:
    return [
        (
            (1.0 - t) ** 2 * p0[0] + 2.0 * (1.0 - t) * t * p1[0] + t * t * p2[0],
            (1.0 - t) ** 2 * p0[1] + 2.0 * (1.0 - t) * t * p1[1] + t * t * p2[1],
        )
        for t in (i / float(steps) for i in range(steps + 1))
    ]


def _closest_on_spine(px: int, py: int, spine: list[tuple[float, float]]) -> tuple[float, float, float, float, float, float]:
    best_d2, best_t, bdx, bdy, btx, bty = 1e9, 0.0, 0.0, 0.0, 0.0, -1.0
    n_seg = len(spine) - 1
    for i in range(n_seg):
        ax, ay = spine[i]
        bx, by = spine[i + 1]
        vx, vy = bx - ax, by - ay
        l2 = vx * vx + vy * vy
        u = 0.0 if l2 < 1e-6 else max(0.0, min(1.0, ((px + 0.5 - ax) * vx + (py + 0.5 - ay) * vy) / l2))
        dx, dy = px + 0.5 - (ax + u * vx), py + 0.5 - (ay + u * vy)
        d2 = dx * dx + dy * dy
        if d2 < best_d2:
            best_d2, best_t, bdx, bdy = d2, (i + u) / float(max(1, n_seg)), dx, dy
            sl = max(1e-3, math.sqrt(l2))
            btx, bty = vx / sl, vy / sl
    return math.sqrt(best_d2), best_t, bdx, bdy, btx, bty


def draw_gnarled_limb(
    c: MaterialCanvas,
    spine: list[tuple[float, float]],
    r_start: float,
    r_end: float,
    *,
    mat: str = "wood",
    dark_mat: str = "darkwood",
    soffit_dx: float = 0.0,
    soffit_dy: float = 0.0,
    rim_glow_dx: float = 0.0,
    light_bias: float = 0.0,
    seed: int = 1,
) -> None:
    """Sculpt a chunky 3/4 gnarled ancient bark trunk/root/bough with contiguous bark slabs."""
    rmax = max(r_start, r_end) + 3.0
    x0 = max(0, int(min(p[0] for p in spine) - rmax))
    x1 = min(c.w - 1, int(max(p[0] for p in spine) + rmax))
    y0 = max(0, int(min(p[1] for p in spine) - rmax))
    y1 = min(c.h - 1, int(max(p[1] for p in spine) + rmax))
    n_seg = len(spine) - 1

    for py in range(y0, y1 + 1):
        for px in range(x0, x1 + 1):
            dist, best_t, bdx, bdy, btx, bty = _closest_on_spine(px, py, spine)
            rad = r_start + (r_end - r_start) * best_t + 0.55 * math.sin(best_t * 9.5 + seed * 1.7)
            if dist > rad:
                continue
            nx, ny = bdx / max(1.0, rad), bdy / max(1.0, rad)
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
            lit = (-0.66 * nx - 0.75 * ny) * 0.80 + nz * 0.34 + light_bias
            soffit = nx * soffit_dx + ny * soffit_dy
            if soffit > 0.16:
                lit -= (soffit - 0.16) * 0.90

            cross = bdx * (-bty) + bdy * btx
            plate = cross * 0.34 + 0.28 * math.sin(best_t * n_seg * 1.2 + seed)
            is_crevice = abs(((plate + 12.0) % 1.0) - 0.5) < 0.12 and dist < rad - 0.85
            portal_bounce = rim_glow_dx * nx > 0.52 and 46 <= py <= 71

            if dist >= rad - 0.95:
                if portal_bounce:
                    c.P(px, py, "blue", 3 if py < 62 else 2)
                else:
                    c.P(px, py, mat if lit > -0.08 else dark_mat, 3 if lit > 0.26 else 2 if lit > -0.08 else 1)
            elif is_crevice:
                c.P(px, py, mat if lit > 0.18 else dark_mat, 2 if lit > 0.18 else 1)
            else:
                delta = 1 if (h32(px // 3, py // 4, seed + 5) % 5 == 0) else -1 if (h32(px // 3, py // 4, seed + 11) % 6 == 0) else 0
                if portal_bounce and dist >= rad - 2.1:
                    c.P(px, py, "tile", 3 if lit > -0.2 else 2)
                elif lit > 0.50:
                    c.P(px, py, "cedar", min(5, 4 + max(0, delta)))
                elif lit > 0.18:
                    c.P(px, py, mat, max(3, min(5, 4 + delta)))
                elif lit > -0.16:
                    c.P(px, py, mat, max(2, min(4, 3 + min(0, delta))))
                elif lit > -0.44:
                    c.P(px, py, dark_mat, 3)
                else:
                    c.P(px, py, dark_mat, 1 if soffit > 0.38 else 2)


def draw_dimensional_rift(c: MaterialCanvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Sculpt the hollow cavity inner 3/4 bark wall + dark glowing blue dimensional rift vortex."""
    for py in range(int(cy - ry - 3), int(cy + ry + 2)):
        for px in range(int(cx - rx - 4), int(cx + rx + 4)):
            if py > 72:
                continue
            nx, ny = (px + 0.5 - cx) / rx, (py + 0.5 - cy) / ry
            taper = 1.0 - 0.22 * max(0.0, -ny)
            if (nx / max(0.35, taper)) ** 2 + ny * ny <= 1.18:
                c.P(px, py, "darkwood" if nx < -0.2 else "kuro", 2 if (nx < -0.55 and ny > -0.3) else 1 if nx < 0.0 else 0)

    rcx, rcy, rrx, rry = cx + 1.2, cy + 0.8, rx - 2.2, ry - 2.0
    for py in range(int(rcy - rry - 2), 72):
        for px in range(int(rcx - rrx - 2), int(rcx + rrx + 3)):
            nx, ny = (px + 0.5 - rcx) / rrx, (py + 0.5 - rcy) / rry
            arch_pinch = 1.0 - 0.28 * max(0.0, -ny) ** 1.3
            d = (nx / max(0.35, arch_pinch)) ** 2 + ny * ny + 0.06 * math.sin(py * 0.42 + px * 0.25)
            if d > 1.0:
                continue
            angle = math.atan2(ny * 1.1, nx + 0.10)
            spiral = math.sin(angle * 2.0 + math.sqrt(max(0.0, d)) * 4.2)
            tear_x = rcx - 0.6 + 2.2 * math.sin((py - 46) * 0.24) - 0.12 * (py - 58)
            tear_dist = abs((px + 0.5) - tear_x)

            if d > 0.80:
                c.P(px, py, "blue" if (spiral > 0.35 or py >= 69) else "navy", (2 if d < 0.91 else 1) if (spiral > 0.35 or py >= 69) else (1 if d < 0.90 else 0))
            elif tear_dist <= 1.25 and 48 <= py <= 68:
                c.P(px, py, "coolwhite" if (tear_dist <= 0.65 and 51 <= py <= 65) else "glass", 5 if tear_dist <= 0.65 else 6)
            elif tear_dist <= 2.7 and 46 <= py <= 70:
                c.P(px, py, "glass" if spiral > -0.15 else "blue", 5 if spiral > 0.15 else 4)
            elif d < 0.42:
                c.P(px, py, "blue" if spiral > 0.25 else "navy", 3 if spiral > 0.25 else 2 if spiral > -0.35 else 1)
            else:
                cl = 3 if (h32(px // 3, py // 3, 19) % 4 == 0) else 2
                if spiral > 0.42:
                    c.P(px, py, "blue", 4 if cl >= 3 else 3)
                elif spiral > -0.10:
                    c.P(px, py, "navy", cl)
                else:
                    c.P(px, py, "ink" if d > 0.62 else "navy", 0 if d > 0.62 else 1)

    # Grounded 3/4 rune-slate portal threshold step at base of hollow arch (y=69..74, clear 40% top plane)
    for py in range(69, 75):
        for px in range(27, 55):
            dx = abs(px - 40.5)
            if dx > 13.5 - (py - 69) * 0.4:
                continue
            if py <= 71:
                if dx < 5.5:
                    c.P(px, py, "glass" if py == 70 else "blue", 5 if dx < 2.8 else 4)
                elif dx < 9.5:
                    c.P(px, py, "blue" if py == 70 else "tile", 3 if py == 70 else 4)
                else:
                    c.P(px, py, "stone", 4 if px < 40 else 3)
            elif py == 72:
                c.P(px, py, "glass" if dx < 4.5 else "blue" if dx < 8.5 else "stone", 4 if dx < 4.5 else 3 if dx < 8.5 else 2)
            else:
                c.P(px, py, "navy" if dx < 6.5 else "kuro", 1 if py < 74 else 0)


def draw_mana_vein(c: MaterialCanvas, pts: list[tuple[float, float]], *, width: float = 1.2, seed: int = 1) -> None:
    """Carve a chunky 2px pulsing sapphire-cyan mana fissure along ancient bark."""
    x0, x1 = max(0, int(min(p[0] for p in pts) - width - 3)), min(c.w - 1, int(max(p[0] for p in pts) + width + 3))
    y0, y1 = max(0, int(min(p[1] for p in pts) - width - 3)), min(c.h - 1, int(max(p[1] for p in pts) + width + 3))
    for py in range(y0, y1 + 1):
        for px in range(x0, x1 + 1):
            cur = c.get(px, py)
            if cur is None or cur[0] not in ("wood", "darkwood", "cedar", "tile"):
                continue
            d, best_t, *_ = _closest_on_spine(px, py, pts)
            pulse = 0.80 + 0.32 * math.sin(best_t * 15.0 + seed * 2.3)
            w_here = width * (1.06 - 0.22 * best_t) * pulse
            if d <= w_here * 0.55:
                c.P(px, py, "glass", 6 if pulse > 0.92 else 5)
            elif d <= w_here:
                c.P(px, py, "blue" if (seed % 2 == 0) else "teal", 4 if pulse > 0.84 else 3)
            elif d <= w_here + 0.72:
                c.P(px, py, "navy" if cur[1] <= 2 else "blue", 2 if cur[1] <= 2 else 3)


def draw_boulder_34(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, seed: int = 7) -> None:
    """Chunky 3/4 mossy dungeon slate boulder with clear 40% sunlit top plane."""
    for py in range(cy - ry - 1, cy + ry + 2):
        for px in range(cx - rx - 1, cx + rx + 2):
            nx, ny = (px - cx) / float(max(1, rx)), (py - cy) / float(max(1, ry))
            d = nx * nx + ny * ny + 0.08 * math.cos(nx * 3.1 + seed) + 0.06 * math.sin(ny * 3.7 - seed)
            if d > 1.0:
                continue
            bevel = -0.05 + 0.12 * (1.0 - nx * nx)
            if d > 0.78:
                c.P(px, py, "moss" if (ny < bevel and nx < 0.35) else "stone", 3 if (ny < bevel and nx < 0.35) else 0 if (ny > 0.45 or nx > 0.55) else 1)
            elif ny < bevel - 0.10:
                c.P(px, py, "moss" if nx + ny < 0.45 else "stone", (4 if nx < 0.05 else 3) if nx + ny < 0.45 else (5 if nx < -0.1 else 4))
            elif ny <= bevel + 0.08:
                c.P(px, py, "moss" if nx < 0.25 else "stone", 5 if nx < -0.1 else 4)
            else:
                c.P(px, py, "stone", 1 if ny < bevel + 0.24 else 3 if nx < -0.15 else 2 if nx < 0.35 else 1)


def draw_crystal_prism(c: MaterialCanvas, bx: float, by: float, tx: float, ty: float, half_w: float, *, hue: str = "glass") -> None:
    """Sculpt a chunky (>=4-7px) faceted 3/4 mana crystal prism with lit top-left facet & shaded right facet."""
    vx, vy = tx - bx, ty - by
    length = max(1.0, math.hypot(vx, vy))
    ux, uy = vx / length, vy / length
    px_ax, py_ax = (-uy, ux) if (-uy + ux >= 0) else (uy, -ux)
    pad = int(half_w + 3)
    sec = "blue" if hue == "glass" else "navy"

    for y in range(max(0, int(min(by, ty) - pad)), min(c.h - 1, int(max(by, ty) + pad)) + 1):
        for x in range(max(0, int(min(bx, tx) - pad)), min(c.w - 1, int(max(bx, tx) + pad)) + 1):
            rx, ry = x + 0.5 - bx, y + 0.5 - by
            along, across = rx * ux + ry * uy, rx * px_ax + ry * py_ax
            if along < -0.8 or along > length + 0.5:
                continue
            t = along / length
            w_lim = half_w * (1.0 + t * 0.8) if t < 0.0 else half_w * (1.0 - 0.08 * t) if t <= 0.66 else half_w * 0.94 * max(0.0, 1.0 - (t - 0.66) / 0.36)
            if abs(across) > w_lim:
                continue
            on_edge = abs(across) >= w_lim - 0.85 or t >= 0.94 or t <= 0.03
            if on_edge:
                if across < -0.15 and t > 0.14:
                    c.P(x, y, hue, 4)
                elif t >= 0.64 and across <= 0.22:
                    c.P(x, y, "coolwhite", 4)
                else:
                    c.P(x, y, sec, 1 if (t <= 0.05 or across > 0.2) else 2)
            elif t >= 0.64:
                c.P(x, y, "coolwhite" if across <= 0.15 else hue, 5 if across <= 0.15 else (6 if hue == "glass" else 5))
            elif abs(across) <= 0.60:
                c.P(x, y, "coolwhite" if t > 0.35 else hue, 5 if t > 0.35 else (6 if hue == "glass" else 5))
            elif across < 0:
                c.P(x, y, hue, 5 if t > 0.25 else 4)
            else:
                c.P(x, y, sec if across > half_w * 0.46 else hue, 2 if across > half_w * 0.46 else 3)


def draw_spore_cap(c: MaterialCanvas, cx: int, cy: int, rx: int) -> None:
    """Chunky 3/4 glowing sapphire dungeon mushroom with 2-3px stalk and 3/4 top cap."""
    for dy in range(1, 3):
        c.P(cx - 1, cy + dy, "coolwhite", 4)
        c.P(cx, cy + dy, "coolwhite", 2)
        if rx >= 3:
            c.P(cx + 1, cy + dy, "tile", 2)
    ry = max(2, rx - 1)
    for py in range(cy - ry, cy + 2):
        for px in range(cx - rx, cx + rx + 1):
            nx, ny = (px - cx) / float(max(1, rx)), (py - (cy - 0.5)) / float(max(1, ry))
            if nx * nx + ny * ny <= 1.08:
                if py == cy + 1:
                    c.P(px, py, "navy", 1 if nx >= 0 else 2)
                elif nx < -0.2 and ny < 0.1:
                    c.P(px, py, "glass", 6)
                elif ny < 0.25 and nx < 0.35:
                    c.P(px, py, "blue", 5)
                else:
                    c.P(px, py, "blue", 3 if nx < 0.35 else 2)


def draw_canopy_mass(c: MaterialCanvas, lobes: list[tuple[int, float, float, float, list[tuple[float, float, float]]]]) -> None:
    """Sculpt multi-lobed 3D clay canopy clusters with open sunlit sel-out & zero 1px noise."""
    owner: dict[tuple[int, int], tuple[int, float, float, float, float, int]] = {}
    for lid, lcx, lcy, bias, subs in lobes:
        x0, x1 = max(0, int(min(s[0] - s[2] - 2 for s in subs))), min(c.w - 1, int(max(s[0] + s[2] + 2 for s in subs)))
        y0, y1 = max(0, int(min(s[1] - s[2] - 2 for s in subs))), min(c.h - 1, int(max(s[1] + s[2] + 2 for s in subs)))
        max_dx = max(abs(s[0] - lcx) + s[2] for s in subs) * 0.90
        max_dy = max(abs(s[1] - lcy) + s[2] for s in subs) * 0.90
        for py in range(y0, y1 + 1):
            for px in range(x0, x1 + 1):
                best_d, snx, sny, bsi = 9.0, 0.0, 0.0, 0
                for si, (sx, sy, sr) in enumerate(subs):
                    dx, dy = (px + 0.5 - sx) / sr, (py + 0.5 - sy) / sr
                    d = dx * dx + dy * dy
                    if d < best_d:
                        best_d, snx, sny, bsi = d, dx, dy, si
                if best_d <= 1.0:
                    nx = ((px + 0.5 - lcx) / max(1.0, max_dx)) * 0.66 + snx * 0.34
                    ny = ((py + 0.5 - lcy) / max(1.0, max_dy)) * 0.66 + sny * 0.34
                    owner[(px, py)] = (lid, nx, ny, snx, bias, bsi)

    for (px, py), (lid, nx, ny, snx, bias, si) in owner.items():
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
        # Strict 4x4 cell macro variation guarantees contiguous >=3-6px leaf clusters (zero 1px speckles)
        cell_h = h32(px // 4, py // 4, lid * 17 + si * 5 + 3) % 7
        macro = 0.11 if cell_h == 0 else -0.10 if cell_h == 1 else 0.0
        lit = (-0.64 * nx - 0.77 * ny) * 0.82 + nz * 0.36 + bias + macro
        if lit > 0.68:
            ut = (si + lid) % 3 == 0 and snx < -0.05
            c.P(px, py, "teal" if ut else "foliage", 5 if ut else 6)
        elif lit > 0.38:
            c.P(px, py, "foliage", 5)
        elif lit > 0.06:
            c.P(px, py, "teal" if ((si + lid) % 4 == 1 and cell_h == 0) else "foliage", 3 if ((si + lid) % 4 == 1 and cell_h == 0) else 4)
        elif lit > -0.24:
            c.P(px, py, "foliage", 3)
        elif lit > -0.50:
            c.P(px, py, "foliage", 2)
        else:
            c.P(px, py, "foliage", 1)

    for (px, py), (lid, nx, ny, _, _, _) in owner.items():
        for ox, oy in ((0, 1), (1, 0), (1, 1), (-1, 1)):
            nb = owner.get((px + ox, py + oy))
            if nb is not None and nb[0] < lid:
                g = c.get(px + ox, py + oy)
                if g and g[0] in ("foliage", "teal"):
                    c.P(px + ox, py + oy, "foliage", max(0, min(1, g[1] - 2)))
                if ny > 0.05:
                    c.P(px, py, "foliage", 1)
        for ox, oy in ((0, -1), (-1, 0)):
            nb = owner.get((px + ox, py + oy))
            if nb is not None and nb[0] < lid:
                gb = c.get(px + ox, py + oy)
                if gb and gb[0] in ("foliage", "teal"):
                    c.P(px + ox, py + oy, "foliage", max(1, min(2, gb[1] - 2)))

    for (px, py), (lid, nx, ny, _, bias, _) in owner.items():
        up_o, dn_o, lf_o, rt_o = (px, py - 1) not in owner, (px, py + 1) not in owner, (px - 1, py) not in owner, (px + 1, py) not in owner
        if not (up_o or dn_o or lf_o or rt_o):
            continue
        sun = -0.64 * nx - 0.77 * ny + bias
        if dn_o and ny > 0.14:
            c.P(px, py, "foliage", 0 if (ny > 0.44 or rt_o) else 1)
        elif rt_o and sun < 0.04:
            c.P(px, py, "foliage", 1)
        elif (up_o or lf_o) and sun > 0.16:
            cur = c.get(px, py)
            c.P(px, py, "foliage", max(3, min(5, (cur[1] if cur else 4) - 1)))
        else:
            c.P(px, py, "foliage", 2 if sun > -0.14 else 1)


def build_elder_hollow_gate(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-elder-hollow-gate (80x80): Ancient hollow mana tree cradling a dark glowing blue gate rift."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Deep back-cushion canopy behind upper trunk collar & primary spreading limbs
    draw_canopy_mass(
        c,
        [
            (0, 21.0, 29.0, -0.34, [(12, 30, 8.5), (21, 26, 10.0), (29, 29, 8.5), (17, 35, 7.2)]),
            (1, 40.0, 26.0, -0.30, [(32, 27, 9.0), (40, 24, 10.0), (48, 27, 9.0)]),
            (2, 59.0, 30.5, -0.36, [(51, 29, 8.5), (59, 26, 10.0), (68, 31, 8.5), (63, 36, 7.2)]),
        ],
    )

    # 2. Root-gripped 3/4 mossy dungeon slate boulders flanking the hollow portal arch
    for bx, by, rx, ry, sd in ((13, 69, 6, 4, 11), (67, 70, 5, 4, 19), (24, 71, 4, 3, 23), (56, 71, 4, 3, 29)):
        draw_boulder_34(c, bx, by, rx, ry, seed=sd)

    # 3. Upper spreading crown boughs + massive upper hollow trunk collar before parting
    draw_gnarled_limb(c, _qbez((28.0, 41.0), (17.5, 33.5), (10.5, 26.5), 24), 5.2, 3.0, light_bias=0.04, seed=7)
    draw_gnarled_limb(c, _qbez((52.0, 41.5), (62.5, 34.5), (69.5, 28.0), 24), 5.2, 3.0, light_bias=-0.08, seed=9)
    draw_gnarled_limb(c, _qbez((35.0, 37.0), (36.5, 27.0), (32.5, 19.0), 20), 6.2, 3.8, seed=12)
    draw_gnarled_limb(c, _qbez((45.5, 37.0), (44.5, 27.0), (48.5, 19.0), 20), 6.2, 3.8, light_bias=-0.06, seed=14)

    # 4. Dark glowing blue dimensional gate rift & 3/4 threshold step inside the hollow cavity
    draw_dimensional_rift(c, 40.0, 57.5, 13.5, 16.2)

    # 5. Colossal parted hollow trunk pillars, overarching gnarled brow & sweeping buttress roots (terminating cleanly <= y=74)
    draw_gnarled_limb(c, _qbez((21.5, 71.0), (22.5, 49.5), (39.5, 38.5), 48), 7.2, 5.8, soffit_dx=0.72, soffit_dy=0.55, rim_glow_dx=1.0, light_bias=0.06, seed=21)
    draw_gnarled_limb(c, _qbez((58.5, 71.0), (57.5, 50.0), (40.5, 38.5), 48), 7.2, 5.8, soffit_dx=-0.72, soffit_dy=0.55, rim_glow_dx=-1.0, light_bias=-0.08, seed=27)
    draw_gnarled_limb(c, _qbez((26.5, 44.5), (39.5, 35.0), (53.5, 45.5), 34), 4.9, 4.5, soffit_dx=0.0, soffit_dy=0.92, seed=33)

    for r_pts, rs, re, lb, r_seed in (
        (_qbez((20.0, 62.0), (13.0, 68.0), (8.0, 72.8), 24), 4.5, 2.0, 0.06, 41),
        (_qbez((22.0, 64.0), (19.0, 69.0), (16.5, 73.0), 20), 4.6, 2.1, 0.04, 43),
        (_qbez((25.0, 65.0), (25.5, 69.5), (25.0, 73.0), 18), 3.6, 2.0, 0.00, 47),
        (_qbez((60.0, 62.5), (66.5, 68.0), (71.5, 72.8), 24), 4.5, 2.0, -0.08, 53),
        (_qbez((58.0, 64.0), (60.8, 69.0), (63.0, 73.0), 20), 4.6, 2.1, -0.06, 59),
        (_qbez((55.0, 65.0), (54.5, 69.5), (55.0, 73.0), 18), 3.6, 2.0, -0.04, 61),
    ):
        draw_gnarled_limb(c, r_pts, rs, re, soffit_dx=0.25, soffit_dy=0.65, light_bias=lb, seed=r_seed)

    # 6. Pulsing cyan-sapphire mana-vein bark fissures feeding energy from the gate up the trunk
    for v_pts, vw, vs in (
        (_qbez((23.5, 71.5), (23.0, 51.5), (37.5, 39.5), 42), 1.25, 2),
        (_qbez((20.5, 64.5), (14.5, 68.5), (10.0, 72.2), 20), 1.05, 3),
        (_qbez((24.0, 54.0), (19.5, 48.0), (17.0, 42.0), 20), 1.05, 4),
        (_qbez((56.5, 71.5), (57.0, 52.0), (42.5, 39.5), 42), 1.22, 6),
        (_qbez((59.5, 64.5), (65.0, 68.5), (69.5, 72.2), 20), 1.05, 7),
        (_qbez((56.0, 54.5), (60.5, 48.5), (63.0, 42.5), 20), 1.05, 8),
    ):
        draw_mana_vein(c, v_pts, width=vw, seed=vs)

    # 7. Organic asymmetric faceted 3/4 mana crystal prisms erupting from root knuckles & hollow arch
    for bx, by, tx, ty, hw, hue in (
        (16.0, 70.0, 7.0, 58.5, 3.2, "glass"),
        (18.5, 71.5, 12.0, 64.0, 2.4, "blue"),
        (23.5, 51.5, 13.5, 44.5, 2.8, "glass"),
        (24.5, 55.5, 17.5, 51.5, 2.1, "blue"),
        (63.5, 70.5, 72.0, 61.0, 2.9, "glass"),
        (61.5, 71.5, 66.5, 65.5, 2.3, "blue"),
        (56.5, 54.0, 65.5, 48.0, 2.7, "glass"),
        (39.5, 38.5, 39.0, 46.5, 2.6, "glass"),
    ):
        draw_crystal_prism(c, bx, by, tx, ty, hw, hue=hue)

    # 8. Multi-lobed 3/4 Colossal Elder Canopy (9 overlapping asymmetric 3D clay foliage masses)
    draw_canopy_mass(
        c,
        [
            (10, 13.0, 29.5, 0.00, [(7, 30, 6.4), (13, 26, 8.2), (19, 30, 7.2), (11, 34, 5.8), (17, 34, 5.6)]),
            (11, 66.5, 31.5, -0.14, [(61, 31, 7.2), (67, 28, 8.0), (73, 32, 6.4), (63, 36, 5.8), (69, 36, 5.6)]),
            (12, 25.0, 26.0, 0.06, [(18, 25, 7.0), (25, 22, 7.8), (31, 26, 6.8), (24, 29, 6.4)]),
            (13, 55.0, 27.5, -0.05, [(49, 27, 6.8), (55, 23, 7.8), (61, 27, 7.0), (56, 30, 6.4)]),
            (14, 17.0, 18.0, 0.16, [(10, 18, 7.2), (17, 13, 8.6), (24, 17, 7.6), (14, 22, 7.0), (21, 21, 6.8)]),
            (15, 62.5, 19.5, -0.02, [(56, 18, 7.6), (63, 15, 8.4), (70, 20, 6.8), (59, 23, 6.8), (66, 24, 6.8)]),
            (16, 40.0, 23.5, 0.06, [(33, 23, 7.4), (40, 20, 8.4), (47, 23, 7.4), (36, 27, 6.6), (44, 27, 6.6)]),
            (17, 29.5, 12.5, 0.20, [(22, 12, 7.6), (29, 8, 8.8), (36, 12, 7.8), (26, 17, 7.2), (33, 16, 7.2)]),
            (18, 46.0, 11.5, 0.14, [(38, 10, 8.2), (45, 7, 8.8), (53, 11, 8.0), (42, 15, 7.4), (50, 16, 7.4)]),
        ],
    )

    # 9. Hanging 2px glowing mana-vine tendrils + root-nestled sapphire spore caps + 2px foot_shadow
    for vx, vy, vh, lean in ((11, 36, 6, -1), (22, 34, 7, 0), (31, 32, 5, 0), (49, 33, 6, 0), (59, 35, 7, 0), (69, 38, 5, 1)):
        for dy in range(vh):
            px, py = vx + (lean if dy > vh // 2 else 0), vy + dy
            c.P(px, py, "teal" if dy < vh - 2 else "glass", (4 if dy % 3 else 5) if dy < vh - 2 else (6 if dy == vh - 2 else 5))
            c.P(px + 1, py, "foliage" if dy < vh - 2 else "teal", (2 if dy < 3 else 3) if dy < vh - 2 else (4 if dy == vh - 2 else 3))

    for sx, sy, sr in ((21, 71, 3), (25, 72, 2), (58, 71, 3), (54, 72, 2)):
        draw_spore_cap(c, sx, sy, sr)

    c.foot_shadow(6, 74, 68, h=2, mat="ink", t=0)
    c.foot_shadow(8, 75, 64, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    out_png = OUT_DIR / f"{TARGET_ID}.png"
    canvas = build_elder_hollow_gate(ramps)
    canvas.save(out_png)
    print(f"Generated {out_png} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
