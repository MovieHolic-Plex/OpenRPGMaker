#!/usr/bin/env python3
"""HG05 Micro-Batch 08 generator — hg-w05-arch-crystal-canopy (96x80, 6x5 tiles).

Two massive 3/4 mana-veined trees arching together overhead to form a walkable
glowing crystal-framed woodland portal (Derek Yu v3.1 + OPRN v5 craft).
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b08/pieces"
TARGET_ID = "hg-w05-arch-crystal-canopy"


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
    light_bias: float = 0.0,
    seed: int = 1,
) -> None:
    """Sculpt a chunky 3/4 gnarled bark trunk/bough with bark plates & inner-vault soffit."""
    rmax = max(r_start, r_end) + 3.0
    x0 = max(0, int(min(p[0] for p in spine) - rmax))
    x1 = min(c.w - 1, int(max(p[0] for p in spine) + rmax))
    y0 = max(0, int(min(p[1] for p in spine) - rmax))
    y1 = min(c.h - 1, int(max(p[1] for p in spine) + rmax))
    n_seg = len(spine) - 1

    for py in range(y0, y1 + 1):
        for px in range(x0, x1 + 1):
            dist, best_t, bdx, bdy, btx, bty = _closest_on_spine(px, py, spine)
            rad = r_start + (r_end - r_start) * best_t + 0.50 * math.sin(best_t * 10.5 + seed * 1.7)
            if dist > rad:
                continue
            nx, ny = bdx / max(1.0, rad), bdy / max(1.0, rad)
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
            lit = (-0.66 * nx - 0.75 * ny) * 0.80 + nz * 0.34 + light_bias
            soffit = nx * soffit_dx + ny * soffit_dy
            if soffit > 0.18:
                lit -= (soffit - 0.18) * 0.88

            cross = bdx * (-bty) + bdy * btx
            plate = cross * 0.36 + 0.28 * math.sin(best_t * n_seg * 1.26 + seed)
            is_crevice = abs(((plate + 12.0) % 1.0) - 0.5) < 0.12 and dist < rad - 0.85

            if dist >= rad - 0.95:
                c.P(px, py, mat if lit > -0.10 else dark_mat, 3 if lit > 0.26 else 2 if lit > -0.10 else 1)
            elif is_crevice:
                c.P(px, py, mat if lit > 0.16 else dark_mat, 2 if lit > 0.16 else 1)
            else:
                delta = tex_cluster(px, py, mat, 3, s=seed + 5, scale=3, amt=0.22)[1] - 3
                if lit > 0.52:
                    c.P(px, py, "cedar", min(5, 4 + max(0, delta)))
                elif lit > 0.20:
                    c.P(px, py, mat, max(3, min(5, 4 + delta)))
                elif lit > -0.16:
                    c.P(px, py, mat, max(2, min(4, 3 + min(0, delta))))
                elif lit > -0.44:
                    c.P(px, py, dark_mat, 3)
                else:
                    c.P(px, py, dark_mat, 1 if soffit > 0.40 else 2)


def draw_mana_vein(c: MaterialCanvas, pts: list[tuple[float, float]], *, width: float = 1.15, seed: int = 1) -> None:
    """Carve an organic pulsing 2px glowing cyan mana-vein fissure into bark."""
    x0 = max(0, int(min(p[0] for p in pts) - width - 3))
    x1 = min(c.w - 1, int(max(p[0] for p in pts) + width + 3))
    y0 = max(0, int(min(p[1] for p in pts) - width - 3))
    y1 = min(c.h - 1, int(max(p[1] for p in pts) + width + 3))
    for py in range(y0, y1 + 1):
        for px in range(x0, x1 + 1):
            cur = c.get(px, py)
            if cur is None or cur[0] not in ("wood", "darkwood", "cedar"):
                continue
            d, best_t, *_ = _closest_on_spine(px, py, pts)
            pulse = 0.78 + 0.34 * math.sin(best_t * 17.0 + seed * 2.1)
            w_here = width * (1.06 - 0.24 * best_t) * pulse
            if w_here < 0.52:
                if d <= 0.75:
                    c.P(px, py, "glass", 3)
            elif d <= w_here * 0.55:
                c.P(px, py, "glass", 6 if pulse > 0.92 else 5)
            elif d <= w_here:
                c.P(px, py, "teal", 4 if pulse > 0.85 else 3)
            elif d <= w_here + 0.75:
                c.P(px, py, "glass" if cur[1] >= 4 else "wood", 3 if cur[1] >= 4 else 1)


def draw_boulder_34(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, seed: int = 7) -> None:
    """Chunky 3/4 root-locked mossy dungeon slate boulder with clear 40% lit top plane."""
    for py in range(cy - ry - 1, cy + ry + 2):
        for px in range(cx - rx - 1, cx + rx + 2):
            nx, ny = (px - cx) / float(max(1, rx)), (py - cy) / float(max(1, ry))
            d = nx * nx + ny * ny + 0.08 * math.cos(nx * 3.1 + seed) + 0.06 * math.sin(ny * 3.7 - seed)
            if d > 1.0:
                continue
            bevel = -0.06 + 0.12 * (1.0 - nx * nx)
            if d > 0.78:
                c.P(px, py, "moss" if (ny < bevel and nx < 0.35) else "stone", 3 if (ny < bevel and nx < 0.35) else 0 if (ny > 0.45 or nx > 0.55) else 1)
            elif ny < bevel - 0.12:
                if nx + ny < 0.45:
                    c.P(px, py, "moss", max(2, min(5, tex_cluster(px, py, "moss", 4 if nx < 0.1 else 3, s=seed, scale=3, amt=0.3)[1])))
                else:
                    c.P(px, py, "stone", 5 if nx < -0.1 else 4)
            elif ny <= bevel + 0.08:
                c.P(px, py, "moss" if nx < 0.25 else "stone", 5 if nx < -0.1 else 4)
            else:
                c.P(px, py, "stone", 1 if ny < bevel + 0.24 else 3 if nx < -0.15 else 2 if nx < 0.35 else 1)


def draw_crystal_prism(c: MaterialCanvas, bx: float, by: float, tx: float, ty: float, half_w: float, *, hue: str = "glass") -> None:
    """Sculpt a chunky (>=4-7px) faceted 3/4 hexagonal mana crystal shard with top bevel facet."""
    vx, vy = tx - bx, ty - by
    length = max(1.0, math.hypot(vx, vy))
    ux, uy = vx / length, vy / length
    px_ax, py_ax = (-uy, ux) if (-uy + ux >= 0) else (uy, -ux)
    pad = int(half_w + 3)
    sec = "blue" if hue == "glass" else "teal"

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
                c.P(x, y, "coolwhite" if across <= 0.15 else hue, 5 if across <= 0.15 else 6)
            elif abs(across) <= 0.60:
                c.P(x, y, "coolwhite" if t > 0.35 else hue, 5 if t > 0.35 else 6)
            elif across < 0:
                c.P(x, y, hue, 5 if t > 0.25 else 4)
            else:
                c.P(x, y, sec if across > half_w * 0.46 else hue, 2 if across > half_w * 0.46 else 3)


def draw_spore_cap(c: MaterialCanvas, cx: int, cy: int, rx: int) -> None:
    """Chunky 3/4 glowing bioluminescent dungeon mushroom with 2-3px stalk and 3/4 top cap."""
    for dy in range(1, 4):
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
                    c.P(px, py, "blue", 1 if nx >= 0 else 2)
                elif nx < -0.2 and ny < 0.1:
                    c.P(px, py, "glass", 6)
                elif ny < 0.25 and nx < 0.35:
                    c.P(px, py, "teal", 4)
                else:
                    c.P(px, py, "blue", 3 if nx < 0.35 else 2)


def draw_canopy_mass(c: MaterialCanvas, lobes: list[tuple[int, float, float, float, list[tuple[float, float, float]]]]) -> None:
    """Sculpt multi-lobed 3D clay canopy clusters with open sunlit sel-out & directional crevices."""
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
        cl_t = tex_cluster(px, py, "foliage", 3, s=lid * 17 + si * 5 + 3, scale=3, amt=0.28)[1]
        lit = (-0.64 * nx - 0.77 * ny) * 0.82 + nz * 0.36 + bias + (cl_t - 3) * 0.12
        if lit > 0.68:
            ut = (si + lid) % 3 == 0 and snx < -0.05
            c.P(px, py, "teal" if ut else "foliage", 5 if ut else 6)
        elif lit > 0.38:
            c.P(px, py, "foliage", 5)
        elif lit > 0.06:
            ut = (si + lid) % 4 == 1 and cl_t > 3
            c.P(px, py, "teal" if ut else "foliage", 3 if ut else 4)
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


def build_arch_crystal_canopy(ramps: PaletteRamps) -> MaterialCanvas:
    c = MaterialCanvas(96, 80, ramps)

    # 1. Deep back-layer canopy cushion behind upper trunks & arch bridge
    draw_canopy_mass(
        c,
        [
            (0, 23.0, 28.0, -0.32, [(15, 29, 9.0), (23, 25, 10.5), (32, 28, 8.5), (19, 34, 7.5)]),
            (1, 48.0, 23.0, -0.28, [(38, 25, 8.5), (48, 22, 9.5), (58, 25, 8.5)]),
            (2, 73.0, 29.0, -0.34, [(64, 29, 8.5), (73, 26, 10.5), (81, 30, 9.0), (77, 35, 7.5)]),
        ],
    )

    # 2. Root-locked 3/4 mossy dungeon slate boulders flanking the walkable portal
    for bx, by, rx, ry, sd in ((28, 69, 6, 5, 11), (68, 69, 6, 5, 19), (10, 70, 5, 4, 23), (86, 70, 5, 4, 31)):
        draw_boulder_34(c, bx, by, rx, ry, seed=sd)

    # 3. Inner tunnel 3/4 vault ribs + primary mana-veined arch trunks + upper bridge bough
    draw_gnarled_limb(c, _qbez((25.0, 71.0), (26.0, 42.0), (48.0, 31.0)), 5.0, 4.0, mat="darkwood", soffit_dx=1.0, soffit_dy=0.5, seed=3)
    draw_gnarled_limb(c, _qbez((71.0, 71.0), (70.0, 42.0), (48.0, 31.0)), 5.0, 4.0, mat="darkwood", soffit_dx=-1.0, soffit_dy=0.5, seed=4)
    draw_gnarled_limb(c, _qbez((19.5, 70.5), (17.0, 38.5), (48.5, 26.5), 56), 7.6, 5.0, soffit_dx=0.75, soffit_dy=0.65, light_bias=0.04, seed=11)
    draw_gnarled_limb(c, _qbez((76.5, 70.5), (79.0, 39.5), (47.5, 26.5), 56), 7.6, 5.0, soffit_dx=-0.75, soffit_dy=0.65, light_bias=-0.06, seed=17)
    draw_gnarled_limb(c, _qbez((27.0, 33.0), (48.0, 23.5), (69.0, 33.5)), 4.4, 4.2, soffit_dx=0.1, soffit_dy=0.9, seed=29)

    # 4. Flared 3/4 buttress roots terminating cleanly at y=74..75 above 2px foot_shadow (y=76..77)
    for r_pts, rs, re, lb, r_seed in (
        (_qbez((17.0, 61.5), (11.5, 68.0), (8.5, 73.8), 22), 4.0, 2.1, 0.04, 41),
        (_qbez((19.5, 63.0), (18.5, 69.0), (17.5, 73.5), 18), 4.2, 2.3, 0.02, 43),
        (_qbez((23.0, 61.5), (27.0, 68.5), (30.5, 73.8), 22), 3.8, 2.1, -0.04, 47),
        (_qbez((79.0, 61.5), (84.5, 68.0), (87.5, 73.8), 22), 4.0, 2.1, -0.06, 53),
        (_qbez((76.5, 63.0), (77.5, 69.0), (78.5, 73.5), 18), 4.2, 2.3, -0.04, 59),
        (_qbez((73.0, 61.5), (69.0, 68.5), (65.5, 73.8), 22), 3.8, 2.1, -0.02, 61),
    ):
        draw_gnarled_limb(c, r_pts, rs, re, soffit_dx=0.3, soffit_dy=0.6, light_bias=lb, seed=r_seed)

    draw_gnarled_limb(c, _qbez((19.0, 46.0), (13.0, 36.0), (11.0, 26.0), 20), 3.8, 2.4, seed=67)
    draw_gnarled_limb(c, _qbez((77.0, 46.0), (83.0, 36.0), (85.0, 27.0), 20), 3.8, 2.4, light_bias=-0.06, seed=71)

    # 5. Organic pulsing cyan mana-vein bark fissures snaking up both trunks
    for v_pts, vw, vs in (
        (_qbez((18.5, 72.0), (18.0, 42.0), (45.0, 28.5), 48), 1.25, 1),
        (_qbez((20.0, 58.0), (24.5, 49.0), (29.0, 45.0), 24), 1.05, 2),
        (_qbez((18.5, 65.5), (13.5, 69.5), (10.0, 73.2), 18), 1.00, 3),
        (_qbez((77.0, 72.0), (77.5, 42.5), (51.0, 28.5), 48), 1.22, 4),
        (_qbez((75.5, 57.0), (71.5, 48.5), (67.0, 45.0), 24), 1.05, 5),
        (_qbez((77.5, 65.5), (82.5, 69.5), (86.0, 73.2), 18), 1.00, 6),
    ):
        draw_mana_vein(c, v_pts, width=vw, seed=vs)

    # 6. Faceted 3/4 Mana Crystal Clusters framing the portal roots, arch jambs, & keystone
    for bx, by, tx, ty, hw, hue in (
        (13.0, 70.5, 5.5, 59.0, 3.1, "glass"),
        (15.0, 72.0, 9.5, 64.0, 2.5, "teal"),
        (26.5, 70.5, 33.5, 60.0, 2.9, "glass"),
        (24.5, 72.5, 29.5, 65.0, 2.3, "teal"),
        (83.0, 70.5, 90.5, 60.0, 3.0, "glass"),
        (81.0, 72.0, 86.0, 64.5, 2.4, "teal"),
        (69.5, 70.5, 62.5, 61.0, 2.8, "glass"),
        (71.5, 72.5, 66.5, 65.5, 2.3, "teal"),
        (25.5, 48.5, 34.5, 42.5, 2.7, "glass"),
        (24.5, 52.5, 32.0, 49.5, 2.2, "teal"),
        (70.5, 48.5, 61.5, 43.0, 2.7, "glass"),
        (71.5, 52.5, 64.0, 49.5, 2.2, "teal"),
        (45.0, 29.5, 40.0, 37.5, 2.4, "teal"),
        (51.0, 29.5, 56.0, 37.0, 2.4, "teal"),
        (48.0, 27.0, 48.0, 39.5, 3.3, "glass"),
    ):
        draw_crystal_prism(c, bx, by, tx, ty, hw, hue=hue)

    # 7. Multi-lobed 3/4 Emerald-Teal Canopy (9 overlapping 3D clay foliage masses)
    draw_canopy_mass(
        c,
        [
            (10, 14.0, 30.5, -0.04, [(7, 31, 6.8), (14, 28, 8.2), (20, 32, 7.2), (11, 35, 6.0), (18, 35, 5.8)]),
            (11, 82.0, 31.5, -0.14, [(76, 32, 7.2), (82, 29, 8.2), (89, 32, 6.6), (79, 36, 5.8), (85, 36, 6.0)]),
            (12, 25.5, 25.0, 0.06, [(19, 25, 6.8), (26, 22, 7.6), (31, 26, 6.5), (24, 28, 6.2)]),
            (13, 70.5, 25.5, -0.04, [(65, 26, 6.4), (70, 22, 7.5), (77, 26, 6.8), (72, 29, 6.2)]),
            (14, 16.0, 18.5, 0.14, [(9, 19, 7.2), (16, 14, 8.6), (23, 18, 7.6), (13, 23, 7.2), (20, 22, 6.8)]),
            (15, 80.0, 19.5, 0.00, [(73, 18, 7.6), (80, 15, 8.4), (87, 20, 7.0), (76, 23, 7.0), (83, 24, 7.0)]),
            (16, 31.5, 16.5, 0.12, [(24, 16, 7.6), (31, 12, 8.8), (38, 16, 7.8), (28, 21, 7.2), (35, 21, 7.2)]),
            (17, 64.5, 17.0, 0.04, [(58, 16, 7.8), (65, 12, 8.5), (72, 17, 7.5), (61, 21, 7.2), (68, 22, 7.0)]),
            (18, 47.5, 11.5, 0.18, [(39, 11, 7.6), (46, 7, 8.8), (54, 10, 8.2), (43, 16, 7.5), (52, 16, 7.5), (48, 12, 8.4)]),
        ],
    )

    # 8. Keystone crystal emerging from gnarled wooden clasp boughs under the canopy brow
    draw_crystal_prism(c, 48.0, 29.0, 48.0, 39.5, 3.1, hue="glass")
    draw_gnarled_limb(c, [(42.0, 28.5), (46.0, 29.5), (48.0, 30.5)], 2.3, 1.8, seed=81)
    draw_gnarled_limb(c, [(54.0, 28.5), (50.0, 29.5), (48.0, 30.5)], 2.3, 1.8, seed=83)

    # 9. Hanging 2px glowing mana-vine tendrils + base bioluminescent spore caps + 2px foot_shadow
    for vx, vy, vh, lean in ((12, 37, 6, -1), (26, 36, 8, -1), (34, 33, 6, 0), (41, 30, 5, 0), (54, 31, 6, 0), (63, 33, 7, 0), (70, 36, 8, 1), (84, 38, 6, 1)):
        for dy in range(vh):
            px, py = vx + (lean if dy > vh // 2 else 0), vy + dy
            c.P(px, py, "teal" if dy < vh - 2 else "glass", (4 if dy % 3 else 5) if dy < vh - 2 else (6 if dy == vh - 2 else 5))
            c.P(px + 1, py, "foliage" if dy < vh - 2 else "teal", (2 if dy < 3 else 3) if dy < vh - 2 else (4 if dy == vh - 2 else 3))

    for sx, sy, sr in ((22, 71, 3), (26, 72, 2), (74, 71, 3), (70, 72, 2)):
        draw_spore_cap(c, sx, sy, sr)

    c.foot_shadow(6, 74, 28, h=2, mat="ink", t=0)
    c.foot_shadow(7, 76, 26, h=2, mat="ink", t=0)
    c.foot_shadow(62, 74, 28, h=2, mat="ink", t=0)
    c.foot_shadow(63, 76, 26, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    out_png = OUT_DIR / f"{TARGET_ID}.png"
    canvas = build_arch_crystal_canopy(ramps)
    canvas.save(out_png)
    print(f"Generated {out_png} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
