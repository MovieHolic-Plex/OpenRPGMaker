#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b38 generator.

OPRN v5 + Derek Yu v3.1 craft mode (4 conifer sprites, locked 115-color v2 palette):
  - bd-eco-tree-redpine-cliff (64x48)
  - bd-eco-tree-fir-deep      (48x80)
  - bd-eco-tree-cedar-mossy   (48x80)
  - bd-eco-tree-yew-ancient   (48x64)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b38/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px stepped organic needle/moss cluster (zero 1px noise, zero circles)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 2:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if h >= 3 and dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def draw_cyl_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat: str,
    *,
    lit_bias: int = 0,
    dark_right: bool = True,
    twist_period: int = 0,
    max_t: int | None = None,
) -> None:
    """Sculpt a cohesive 3D 45-deg top-left lit cylindrical trunk, bough, or root buttress."""
    n = mc.ramp_len(mat)
    hi = (n - 2) if max_t is None else min(n - 1, max_t)
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.65)), int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(0.9, rad)
                    ny = (py - cy) / max(0.75, rad * 0.7)
                    if nx * nx + ny * ny > 1.06:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py // 4) + (px // 2)) % 3
                    if rel < 0.28:
                        tone = hi + lit_bias
                    elif rel < 0.60:
                        tone = (hi if (plate == 0 and rel < 0.45) else max(1, hi - 1)) + lit_bias
                    elif rel < 0.83:
                        tone = max(1, hi - 2 + min(0, lit_bias))
                    else:
                        tone = 0 if dark_right else 1
                    if twist_period > 0 and (((py + int(rel * 6)) // 2 + idx) % twist_period == 0) and 0.25 < rel < 0.80:
                        tone = max(1, tone - 2)
                    mc.P(px, py, mat, max(0, min(n - 1, tone)))


def sculpt_rock_ledge(
    mc: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *, seed: int = 0, moss: bool = True
) -> None:
    """Sculpt a 3/4 stepped granite outcrop (35-45% top plane + fractured front cliff + moss cushions)."""
    for dy in range(top_h):
        in_l = 2 if dy == 0 else (1 if dy in (1, top_h - 1) else 0)
        in_r = 3 if dy == 0 else (1 if dy == 1 else (2 if dy == top_h - 1 else 0))
        for dx in range(in_l, max(in_l, w - in_r)):
            px, py = x + dx, y + dy
            bt = 5 if (dx < w * 0.52 and dy > 0) else 4
            _, ct = tex_cluster(px, py, "slate_stone", bt, s=seed + 11, scale=3, amt=0.28)
            if dy == 0 and dx > w // 3:
                ct = min(ct, 3)
            elif dy == top_h - 1 and dx < w - in_r - 2:
                ct = 5
            mc.P(px, py, "slate_stone", max(2, min(5, ct)))

    c1, c2 = max(3, w // 3), max(8, (w * 2) // 3)
    for dy in range(front_h):
        py = y + top_h + dy
        in_l = 1 if dy >= front_h - 2 else 0
        in_r = 2 if dy >= front_h - 2 else (1 if dy >= front_h // 2 else 0)
        for dx in range(in_l, max(in_l, w - in_r)):
            px = x + dx
            rel = dx / max(1.0, float(w))
            bt = 3 if rel < 0.35 else (2 if rel < 0.72 else 1)
            if dy == 0:
                bt = max(1, bt - 1)
            _, ct = tex_cluster(px, py, "slate_stone", bt, s=seed + 29, scale=3, amt=0.30)
            sh = dy // 3
            if c1 + sh <= dx <= c1 + sh + 1 or (w >= 16 and c2 - sh <= dx <= c2 - sh + 1):
                ct = 0 if rel > 0.45 else 1
            if dy == front_h - 1 or dx >= w - in_r - 2:
                ct = min(ct, 1 if rel < 0.5 else 0)
            mc.P(px, py, "slate_stone", max(0, min(4, ct)))

    if moss and w >= 10:
        paint_tuft(mc, x + w // 3, y + top_h // 2, min(7, w // 2), 3, "moss_olive", 4, shape=seed)
        paint_tuft(mc, x + w // 3 - 1, y + top_h // 2 - 1, min(5, w // 3), 2, "moss_olive", 5, shape=seed + 1)


def sculpt_conifer_bough(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    mat: str,
    *,
    droop: int = 2,
    arch_top: int = 2,
    notches: int = 5,
    seed: int = 0,
    tone_bias: int = 0,
    sun_top: bool = True,
    max_cap: int | None = None,
    shadow_mat: str | None = None,
) -> None:
    """Sculpt an arched/stepped 3/4 conifer bough plate with jagged 2-5px serrated needle tufts.

    Zero flat horizontal pancake bars, zero smooth cones, zero circular radial blobs, and zero
    dark outline wrapping sunlit top-left crowns.
    """
    n = mc.ramp_len(mat)
    hi_cap = (n - 1) if max_cap is None else min(n - 1, max_cap)
    sh_n = mc.ramp_len(shadow_mat) if shadow_mat else n
    pts: set[tuple[int, int]] = set()

    # Staggered serrated front/side needle fingers along a 3/4 drooping curve
    fc = max(3, notches)
    for k in range(fc):
        u = (k / max(1, fc - 1)) * 2.0 - 1.0
        drop_y = int(round(droop * (1.0 - 0.55 * u * u) - arch_top * (u * u) * 0.35))
        jag_y = ((seed + k * 5) % 3) - 1
        fx = int(round(cx + u * (rx - 2.5)))
        fy = cy + drop_y + jag_y
        fw = max(4, int(round((rx * 2.15) / fc)) + 2)
        fh = max(4, ry + 2 + (1 if abs(u) < 0.5 else 0))
        bx, by = fx - fw // 2, fy - fh // 2
        for dy in range(fh):
            for dx in range(fw):
                if (dy == 0 or dy == fh - 1) and (dx == 0 or dx == fw - 1):
                    continue
                if (dy == 0 or dy == fh - 1) and fw >= 6 and (dx == 1 or dx == fw - 2) and (k + dy + seed) % 2 == 0:
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 2:
                    pts.add((px, py))

    # Stepped dome-arched 3/4 upper crown mounds (eliminates straight 1px flat horizontal shelf tops!)
    crest_blocks = [
        (0, -arch_top, max(5, rx), max(3, ry)),
        (-rx // 3, -arch_top + 1, max(5, rx - 1), max(3, ry)),
        (rx // 3, -arch_top + 1, max(5, rx - 2), max(3, ry)),
        (-1, -arch_top - 1, max(4, rx // 2 + 1), 3),
    ]
    for idx, (ox, oy, bw, bh) in enumerate(crest_blocks):
        jx = ((seed + idx * 3) % 3) - 1
        bx, by = cx + ox + jx - bw // 2, cy + oy - bh // 2
        for dy in range(bh):
            for dx in range(bw):
                if (dy == 0 or dy == bh - 1) and (dx == 0 or dx == bw - 1):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 2:
                    pts.add((px, py))

    if not pts:
        return

    # Cast deep 3/4 overhang shadow onto older foliage tiers beneath this bough
    for (px, py) in pts:
        for sy in (py + 1, py + 2):
            if (px, sy) not in pts and mc.on(px, sy):
                g = mc.get(px, sy)
                if g and g[0] in (mat, shadow_mat, "pine_teal", "oak_foliage", "lush_green", "glow_cyan"):
                    mc.P(px, sy, g[0], max(0, g[1] - (2 if sy == py + 1 else 1)))

    span_y = max(2.0, float(ry + droop + arch_top))
    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx = (qx - cx) / max(1.0, float(rx))
        ny = (qy - cy) / span_y
        jag = (((px + seed) // 3) * 2 + (py // 2)) % 3
        score = -0.55 * nx - 0.82 * ny + (jag - 1) * 0.16
        if score > 0.48:
            bt = hi_cap if sun_top else max(1, hi_cap - 1)
        elif score > 0.12:
            bt = max(1, hi_cap - 1)
        elif score > -0.22:
            bt = max(1, hi_cap - 2)
        elif score > -0.54:
            bt = max(1, hi_cap - 3)
        else:
            bt = max(0, hi_cap - 4)
        _, ct = tex_cluster(px, py, mat, bt + tone_bias, s=seed + 19, scale=3, amt=0.25)
        tone = max(1, min(hi_cap, ct))

        is_bot = (px, py + 1) not in pts
        is_rt = (px + 1, py) not in pts
        is_top = (px, py - 1) not in pts
        is_lf = (px - 1, py) not in pts
        if (is_bot and ny > 0.18) or (is_rt and nx > 0.40 and ny > -0.05):
            tone = 0 if (ny > 0.52 or (nx > 0.62 and ny > 0.18)) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.28 and ny <= 0.16:
            tone = max(tone, (hi_cap - 1) if sun_top else max(2, hi_cap - 2))

        if shadow_mat and tone <= 2 and ((px // 3 + py // 2 + seed) % 2 == 0):
            mc.P(px, py, shadow_mat, max(0, min(sh_n - 1, tone)))
        else:
            mc.P(px, py, mat, tone)

    tufts = [
        (-rx // 3, -arch_top, 5, 2, hi_cap if sun_top else max(2, hi_cap - 1)),
        (0, -arch_top + 1, 6, 2, max(2, hi_cap - (0 if sun_top else 1))),
        (-rx // 2 + 2, 0, 5, 2, max(2, hi_cap - 1)),
        (rx // 3, 1, 5, 2, max(1, hi_cap - 2)),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in pts:
            paint_tuft(mc, tx, ty, tw, th, mat, min(hi_cap, max(1, tt + tone_bias)), shape=seed + idx)


def paint_berry_cluster(mc: MaterialCanvas, x: int, y: int, shape: int = 0) -> None:
    """Paint a chunky 2x2 or 3x2 bright crimson yew berry cluster (zero 1px noise)."""
    mc.P(x, y, "maple_crimson", 6 if shape % 2 == 0 else 5)
    mc.P(x + 1, y, "maple_crimson", 4)
    mc.P(x, y + 1, "maple_crimson", 4)
    mc.P(x + 1, y + 1, "maple_crimson", 3)
    if shape % 2 == 0:
        mc.P(x + 2, y + 1, "maple_crimson", 2)


def finalize_clean(mc: MaterialCanvas, max_y: int) -> None:
    """Close accidental 1px pinholes and remove isolated 1px speckles while preserving berries."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(mc.h - 1, max_y)):
            for x in range(1, mc.w - 1):
                if mc.on(x, y):
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                if len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            mc.P(x, y, mat, t)

    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None or cur[0] == "maple_crimson":
                    continue
                nbs = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                if len(nbs) >= 3 and cur not in nbs:
                    best = max(set(nbs), key=nbs.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def build_redpine_cliff(ramps: PaletteRamps) -> MaterialCanvas:
    """64x48 wind-bent 3/4 ancient red-bark pine gripping a stepped mossy granite outcrop."""
    mc = MaterialCanvas(64, 48, ramps)

    # 1. Stepped 3/4 mossy granite cliff outcrop (30-45% lit top planes + fractured front faces)
    sculpt_rock_ledge(mc, 4, 22, 20, top_h=6, front_h=11, seed=7, moss=True)
    sculpt_rock_ledge(mc, 10, 29, 24, top_h=6, front_h=10, seed=19, moss=True)
    sculpt_rock_ledge(mc, 24, 36, 15, top_h=4, front_h=5, seed=31, moss=True)

    # 2. Shaded rear needle pad behind wind-bent bough
    sculpt_conifer_bough(mc, 36, 16, 10, 3, "pine_teal", droop=1, arch_top=2, notches=4, seed=5, tone_bias=-1, sun_top=False)

    # 3. Cohesive reddish-bark pine roots & wind-swept S-curve bonsai trunk (terracotta 0..5)
    draw_cyl_limb(mc, [(19, 31, 2.3), (14, 34, 1.8), (11, 39, 1.4)], "terracotta", max_t=5)
    draw_cyl_limb(mc, [(22, 31, 2.4), (27, 34, 1.9), (31, 39, 1.5)], "terracotta", lit_bias=-1, max_t=5)
    draw_cyl_limb(mc, [(20, 32, 2.2), (21, 37, 1.7), (21, 41, 1.3)], "terracotta", max_t=5)
    draw_cyl_limb(
        mc,
        [(20, 31, 3.6), (16, 25, 3.2), (17, 19, 2.9), (25, 15, 2.6), (37, 17, 2.3), (47, 20, 1.9)],
        "terracotta",
        twist_period=5,
        max_t=5,
    )
    draw_cyl_limb(mc, [(23, 16, 2.3), (27, 11, 1.9), (30, 9, 1.5)], "terracotta", max_t=5)
    draw_cyl_limb(mc, [(17, 20, 2.2), (12, 17, 1.7)], "terracotta", max_t=5)
    draw_cyl_limb(mc, [(37, 18, 2.1), (44, 24, 1.8), (52, 28, 1.5)], "terracotta", lit_bias=-1, max_t=5)

    paint_tuft(mc, 18, 31, 5, 2, "moss_olive", 4, shape=3)
    paint_tuft(mc, 24, 32, 4, 2, "moss_olive", 3, shape=4)

    # 4. Sweeping horizontal 3/4 bonsai needle shelves with organic stepped crests
    sculpt_conifer_bough(mc, 13, 17, 9, 3, "pine_teal", droop=1, arch_top=2, notches=4, seed=13, sun_top=True)
    sculpt_conifer_bough(mc, 28, 10, 11, 4, "pine_teal", droop=1, arch_top=2, notches=5, seed=23, sun_top=True)
    sculpt_conifer_bough(mc, 45, 19, 11, 4, "pine_teal", droop=1, arch_top=2, notches=5, seed=37, sun_top=True)
    sculpt_conifer_bough(mc, 51, 28, 10, 3, "pine_teal", droop=1, arch_top=2, notches=4, seed=47, tone_bias=-1, sun_top=True)

    finalize_clean(mc, max_y=43)
    mc.foot_shadow(5, 39, 8, h=2, mat="pine_teal", t=0)
    mc.foot_shadow(11, 44, 27, h=2, mat="pine_teal", t=0)
    return mc


def build_fir_deep(ramps: PaletteRamps) -> MaterialCanvas:
    """48x80 towering 3/4 deep blue-green mountain fir with heavy scalloped conifer bough tiers."""
    mc = MaterialCanvas(48, 80, ramps)

    # 1. Root-flared base & central trunk (oak_bark 0..4)
    draw_cyl_limb(mc, [(26, 69, 2.8), (31, 74, 2.2), (35, 75, 1.5)], "oak_bark", lit_bias=-1)
    draw_cyl_limb(mc, [(22, 68, 3.0), (17, 74, 2.3), (13, 75, 1.6)], "oak_bark")
    draw_cyl_limb(mc, [(24, 75, 4.8), (24, 65, 4.2), (24, 42, 3.2), (24, 16, 2.0)], "oak_bark")
    draw_cyl_limb(mc, [(23, 70, 2.8), (21, 76, 2.2)], "oak_bark")
    draw_cyl_limb(mc, [(25, 70, 2.6), (27, 76, 2.0)], "oak_bark", lit_bias=-1)
    paint_tuft(mc, 18, 74, 5, 2, "moss_olive", 4, shape=1)
    paint_tuft(mc, 28, 75, 4, 2, "moss_olive", 2, shape=2)

    # 2. Seven overlapping scalloped 3/4 mountain-fir bough tiers (zero floating gaps, deep blue-teal shadows)
    tiers = [
        (24, 60, 19, 5, 3, 2, 6, 11, -1),
        (24, 50, 17, 5, 3, 2, 6, 21, 0),
        (24, 41, 15, 5, 3, 2, 5, 31, 0),
        (24, 32, 13, 4, 2, 2, 5, 41, 0),
        (24, 23, 11, 4, 2, 2, 4, 51, 0),
        (24, 15, 8, 4, 2, 2, 4, 61, 0),
        (24, 9, 5, 3, 1, 2, 3, 71, 0),
    ]
    for cx, cy, rx, ry, drp, arch, nch, sd, bias in tiers:
        sculpt_conifer_bough(
            mc, cx, cy, rx, ry, "pine_teal", droop=drp, arch_top=arch, notches=nch, seed=sd, tone_bias=bias, shadow_mat="glow_cyan"
        )

    # Jagged stepped mountain-fir spire apex (y=3..8)
    paint_tuft(mc, 24, 6, 5, 3, "pine_teal", 5, shape=1)
    paint_tuft(mc, 23, 4, 3, 2, "pine_teal", 6, shape=0)
    mc.R(25, 6, 2, 2, "glow_cyan", 1)
    mc.R(23, 55, 2, 2, "oak_bark", 1)

    finalize_clean(mc, max_y=75)
    mc.foot_shadow(13, 76, 23, h=2, mat="pine_teal", t=0)
    return mc


def build_cedar_mossy(ramps: PaletteRamps) -> MaterialCanvas:
    """48x80 straight 3/4 reddish-bark cedar tree with dense tiered dark-emerald shelves & mossy root buttresses."""
    mc = MaterialCanvas(48, 80, ramps)

    # 1. Cohesive reddish-bark straight cedar trunk & wide buttress roots (red_cedar 0..6, zero mismatched patches)
    draw_cyl_limb(mc, [(26, 64, 3.2), (32, 72, 2.5), (36, 75, 1.7)], "red_cedar", lit_bias=-1)
    draw_cyl_limb(mc, [(24, 75, 5.2), (24, 60, 4.4), (24, 40, 3.5), (24, 16, 2.4)], "red_cedar")
    draw_cyl_limb(mc, [(21, 63, 3.4), (15, 72, 2.6), (11, 75, 1.8)], "red_cedar")
    draw_cyl_limb(mc, [(23, 66, 3.0), (20, 75, 2.3)], "red_cedar")
    draw_cyl_limb(mc, [(25, 67, 2.8), (28, 76, 2.1)], "red_cedar", lit_bias=-1)

    # Lush mossy cushions climbing the flared cedar root buttresses
    for mx, my, mw, mh, mmat, mt in (
        (15, 72, 6, 3, "moss_olive", 4),
        (14, 71, 4, 2, "moss_olive", 5),
        (20, 70, 5, 3, "lush_green", 4),
        (22, 65, 5, 3, "moss_olive", 4),
        (28, 73, 6, 3, "moss_olive", 3),
        (33, 74, 5, 2, "moss_olive", 2),
    ):
        paint_tuft(mc, mx, my, mw, mh, mmat, mt, shape=mx + my)

    # 2. Dense Y-staggered dark-emerald cedar foliage shelves (oak_foliage + deep lush_green 0..4)
    shelves = [
        # (cx, cy, rx, ry, mat, max_cap, bias, sun, seed)
        (31, 56, 12, 4, "oak_foliage", 4, -1, False, 11),
        (16, 54, 12, 4, "oak_foliage", 5, 0, True, 13),
        (24, 57, 10, 4, "lush_green", 4, 0, True, 15),
        (16, 44, 12, 4, "oak_foliage", 5, 0, True, 21),
        (31, 45, 12, 4, "oak_foliage", 4, -1, True, 23),
        (23, 47, 10, 4, "lush_green", 4, 0, True, 25),
        (30, 34, 11, 4, "oak_foliage", 4, -1, True, 31),
        (17, 33, 11, 4, "oak_foliage", 5, 0, True, 33),
        (24, 36, 9, 4, "lush_green", 4, 0, True, 35),
        (18, 23, 10, 4, "oak_foliage", 5, 0, True, 41),
        (29, 24, 10, 4, "oak_foliage", 4, -1, True, 43),
        (23, 25, 8, 3, "lush_green", 4, 0, True, 45),
        (24, 15, 10, 4, "oak_foliage", 5, 0, True, 51),
        (23, 9, 7, 3, "oak_foliage", 5, 0, True, 55),
    ]
    for cx, cy, rx, ry, mat, cap, bias, sun, sd in shelves:
        sculpt_conifer_bough(
            mc, cx, cy, rx, ry, mat, droop=1, arch_top=2, notches=4, seed=sd, tone_bias=bias, max_cap=cap, sun_top=sun, shadow_mat="oak_foliage"
        )

    # Peek-through straight reddish-bark cedar trunk glimpses inside shaded tier pockets
    mc.R(23, 50, 2, 2, "red_cedar", 4)
    mc.R(25, 50, 2, 2, "red_cedar", 1)
    mc.R(23, 39, 2, 2, "red_cedar", 4)
    mc.R(25, 39, 2, 2, "red_cedar", 1)

    finalize_clean(mc, max_y=75)
    mc.foot_shadow(11, 76, 26, h=2, mat="oak_foliage", t=0)
    return mc


def build_yew_ancient(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 twisted 3/4 reddish-brown yew trunk with dense dark-teal needles & bright crimson berries."""
    mc = MaterialCanvas(48, 64, ramps)

    # 1. Deep shaded interior dark-teal back canopy masses (eliminates horizontal slice gaps!)
    sculpt_conifer_bough(mc, 24, 24, 14, 6, "pine_teal", droop=2, arch_top=2, notches=5, seed=7, tone_bias=-1, max_cap=3, sun_top=False)

    # 2. Twisted ancient reddish-brown yew trunk & gnarled root claws (cohesive terracotta 0..5)
    draw_cyl_limb(mc, [(26, 52, 2.8), (32, 56, 2.2), (36, 58, 1.5)], "terracotta", lit_bias=-1, max_t=5)
    draw_cyl_limb(mc, [(21, 52, 3.0), (15, 56, 2.3), (11, 58, 1.6)], "terracotta", max_t=5)
    draw_cyl_limb(
        mc,
        [(23, 57, 5.0), (21, 49, 4.4), (25, 41, 4.0), (23, 33, 3.5)],
        "terracotta",
        twist_period=4,
        max_t=5,
    )
    draw_cyl_limb(mc, [(22, 54, 2.8), (19, 59, 2.1)], "terracotta", max_t=5)
    draw_cyl_limb(mc, [(25, 54, 2.6), (28, 59, 2.0)], "terracotta", lit_bias=-1, max_t=5)
    draw_cyl_limb(mc, [(21, 37, 2.8), (14, 31, 2.2), (10, 28, 1.8)], "terracotta", max_t=5)
    draw_cyl_limb(mc, [(26, 37, 2.7), (34, 31, 2.2), (38, 28, 1.7)], "terracotta", lit_bias=-1, max_t=5)
    draw_cyl_limb(mc, [(23, 34, 2.6), (22, 22, 2.0)], "terracotta", max_t=5)
    mc.R(23, 44, 2, 5, "terracotta", 0)
    paint_tuft(mc, 16, 56, 5, 2, "moss_olive", 4, shape=2)
    paint_tuft(mc, 30, 57, 4, 2, "moss_olive", 2, shape=3)

    # 3. Fused multi-lobed dark-teal ancient yew needle clusters (pine_teal 0..5 + oak_foliage shadows)
    lobes = [
        (35, 31, 10, 4, -1, 4, False, 21),
        (12, 30, 10, 4, 0, 5, True, 25),
        (23, 32, 9, 4, 0, 4, True, 29),
        (33, 22, 11, 5, -1, 4, True, 35),
        (14, 21, 11, 5, 0, 5, True, 39),
        (24, 22, 10, 5, 0, 5, True, 43),
        (26, 13, 11, 4, 0, 5, True, 49),
        (18, 11, 9, 4, 0, 5, True, 53),
    ]
    for cx, cy, rx, ry, bias, cap, sun, sd in lobes:
        sculpt_conifer_bough(
            mc, cx, cy, rx, ry, "pine_teal", droop=2, arch_top=2, notches=4, seed=sd, tone_bias=bias, max_cap=cap, sun_top=sun, shadow_mat="oak_foliage"
        )

    mc.R(18, 28, 2, 2, "terracotta", 3)
    mc.R(28, 28, 2, 2, "terracotta", 1)

    finalize_clean(mc, max_y=58)

    # 4. Bright crimson yew berry clusters (chunky 2x2 / 3x2 clusters nestled in dark-teal needle pockets)
    for bx, by, bshape in (
        (16, 10, 0),
        (26, 12, 1),
        (10, 19, 0),
        (21, 18, 1),
        (31, 20, 0),
        (38, 23, 1),
        (9, 29, 1),
        (22, 30, 0),
        (34, 30, 1),
    ):
        paint_berry_cluster(mc, bx, by, shape=bshape)

    mc.foot_shadow(11, 59, 26, h=2, mat="pine_teal", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-tree-redpine-cliff": build_redpine_cliff,
        "bd-eco-tree-fir-deep": build_fir_deep,
        "bd-eco-tree-cedar-mossy": build_cedar_mossy,
        "bd-eco-tree-yew-ancient": build_yew_ancient,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        builder(ramps).save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
