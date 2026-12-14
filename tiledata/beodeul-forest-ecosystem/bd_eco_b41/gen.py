#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b41 generator (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b41/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px stepped pixel leaf/moss/wood cluster (zero 1px noise, zero smooth circles)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def draw_cyl_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str,
    tones: tuple[int, int, int, int],
    lit_mat: str | None = None,
    lit_tone: int | None = None,
    groove_seed: int = 0,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk/bough/root with bark plates."""
    t_lit, t_mid, t_shd, t_drk = tones
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.6), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.62)), int(math.ceil(cy + rad * 0.62))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(0.85, rad)
                    ny = (py - cy) / max(0.75, rad * 0.68)
                    if nx * nx + ny * ny > 1.06:
                        continue
                    rel = (px - ix0) / span
                    plate = (((py + groove_seed) // 4) + (px // 2)) % 3
                    use_m = mat
                    if rel < 0.27:
                        if lit_mat is not None and lit_tone is not None and plate != 2:
                            use_m, t = lit_mat, lit_tone
                        else:
                            t = t_lit
                    elif rel < 0.58:
                        t = t_lit if (plate == 0 and rel < 0.43) else t_mid
                    elif rel < 0.82:
                        t = t_mid if (plate == 1 and rel < 0.68) else t_shd
                    else:
                        t = t_drk
                    mc.P(px, py, use_m, t)


def draw_wood_top_disc(
    mc: MaterialCanvas, cx: int, cy: int, rx: int, ry: int,
    *, rim_mat: str, rim_tone: int, core_mat: str, core_hi: int, core_lo: int,
) -> None:
    """Paint a 3/4 foreshortened broken wood cross-section top plane (30-45% visible top surface)."""
    for py in range(cy - ry, cy + ry + 1):
        for px in range(cx - rx, cx + rx + 1):
            nx, ny = (px - cx) / max(1.0, float(rx)), (py - cy) / max(1.0, float(ry))
            d2 = nx * nx + ny * ny
            if d2 > 1.02:
                continue
            if d2 > 0.58:
                mc.P(px, py, rim_mat, rim_tone if (ny > 0.15 or nx > 0.35) else min(mc.ramp_len(rim_mat) - 1, rim_tone + 1))
            else:
                mc.P(px, py, core_mat, core_hi if (nx + ny < 0.10) else core_lo)


def draw_bracket_conk(
    mc: MaterialCanvas, cx: int, cy: int, rx: int, ry: int,
    *, attach_dir: int, thickness: int = 2, warm_shift: int = 0,
) -> None:
    """Sculpt an oversized 3/4 woody bracket conk shelf with top growth rings & shaded pore underside."""
    for py in range(cy + 1, cy + ry + thickness + 2):
        for px in range(cx - rx + 1, cx + rx):
            if mc.on(px, py):
                nx, ny = (px - cx) / max(1.0, float(rx)), (py - (cy + 1)) / max(1.0, float(ry + thickness))
                if nx * nx + ny * ny <= 0.96:
                    cur = mc.get(px, py)
                    if cur and cur[0] in ("oak_bark", "red_cedar"):
                        mc.P(px, py, cur[0], 0)

    for dy_u in range(thickness, 0, -1):
        for py in range(cy - ry + dy_u, cy + ry + 1 + dy_u):
            for px in range(cx - rx, cx + rx + 1):
                nx, ny = (px - cx) / max(1.0, float(rx)), (py - (cy + dy_u)) / max(1.0, float(ry))
                jag = 0.08 if ((px // 2 + py) % 3 == 0) else 0.0
                if nx * nx + ny * ny > 1.02 + jag or ny < -0.15:
                    continue
                mc.P(px, py, "birch_cream", 2 if (nx < -0.15 and dy_u == 1) else (1 if nx < 0.35 else 0))

    ax, ay = cx - attach_dir * max(2, rx // 2), cy - max(1, ry // 3)
    max_span = max(2.5, float(rx) * 1.35)
    for py in range(cy - ry, cy + ry + 1):
        for px in range(cx - rx, cx + rx + 1):
            nx, ny = (px - cx) / max(1.0, float(rx)), (py - cy) / max(1.0, float(ry))
            notch = -0.10 if (abs(px - cx) == 1 and ny > 0.55 and rx >= 6) else 0.0
            if nx * nx + ny * ny > 1.02 + notch:
                continue
            dist = math.hypot((px - ax) * 0.85, (py - ay) * 1.45) / max_span
            is_outer = (
                ((px - 1 - cx) / max(1.0, float(rx))) ** 2 + ny * ny > 1.02
                or ((px + 1 - cx) / max(1.0, float(rx))) ** 2 + ny * ny > 1.02
                or nx * nx + ((py + 1 - cy) / max(1.0, float(ry))) ** 2 > 1.02
            )
            if is_outer and not (attach_dir == 1 and nx < -0.55) and not (attach_dir == -1 and nx > 0.55):
                mc.P(px, py, "birch_cream", 6 if (nx + ny < 0.25) else (5 if nx < 0.55 else 4))
            elif dist < 0.34:
                mc.P(px, py, "autumn_amber", min(5, 2 + warm_shift))
            elif dist < 0.62:
                mc.P(px, py, "autumn_amber", min(5, 3 + warm_shift))
            elif dist < 0.84:
                mc.P(px, py, "autumn_amber", min(5, 4 + warm_shift))
            else:
                mc.P(px, py, "fungi_berry", 5 if (nx < 0.35) else 4)


def sculpt_stepped_lobe(
    mc: MaterialCanvas, cx: int, cy: int, rx: int, ry: int,
    *, mat: str, seed: int, tone_shift: int = 0, crevice_top: bool = True,
    sun_crown: bool = True, silver_tips: bool = False,
) -> None:
    """Sculpt a jagged stepped 2-5px Keyaki leaf-tuft canopy lobe (zero smooth ellipses/blobs)."""
    hi = mc.ramp_len(mat) - 1
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 3),
        (-2, 0, rx * 2 - 4, ry * 2 - 1),
        (-rx // 2 + 1, -ry // 2 + 1, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (rx // 2 - 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (-rx + 2, -1, 5, max(3, ry - 1)),
        (rx - 2, 1, 5, max(3, ry - 1)),
        (-2, -ry + 1, max(4, rx), 4),
    ]
    lobe_pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 5) % 3) - 1 if idx >= 2 else 0
        bx, by = cx + ox + jx - bw // 2, cy + oy - bh // 2
        for dy in range(max(3, bh)):
            for dx in range(max(3, bw)):
                if (dy == 0 or dy == bh - 1) and (dx == 0 or dx == bw - 1):
                    continue
                if bw >= 7 and (dy == 0 or dy == bh - 1) and (dx == 1 or dx == bw - 2):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 1:
                    lobe_pts.add((px, py))
    if not lobe_pts:
        return

    if crevice_top:
        for px, py in lobe_pts:
            if (px, py - 1) not in lobe_pts and mc.on(px, py - 1):
                g = mc.get(px, py - 1)
                if g and g[0] in (mat, "pine_teal", "slate_stone"):
                    mc.P(px, py - 1, mat, max(1, min(hi - 2, g[1] - 2)))
            if (px - 1, py) not in lobe_pts and mc.on(px - 1, py) and py > cy - 1:
                g = mc.get(px - 1, py)
                if g and g[0] in (mat, "pine_teal", "slate_stone"):
                    mc.P(px - 1, py, mat, max(1, min(hi - 2, g[1] - 1)))

    for px, py in lobe_pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.17
        score = -0.58 * nx - 0.80 * ny + shelf
        t = (
            (hi if sun_crown else hi - 1) if score > 0.54
            else (hi - 1) if score > 0.16
            else max(2, hi - 2) if score > -0.20
            else max(1, hi - 3) if score > -0.56
            else 1
        )
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 13, scale=3, amt=0.22)
        tone = max(1, min(hi, ct))

        is_bot, is_rt = (px, py + 1) not in lobe_pts, (px + 1, py) not in lobe_pts
        is_top, is_lf = (px, py - 1) not in lobe_pts, (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.34) or (is_rt and nx > 0.42 and ny > 0.0):
            tone = 0 if (ny > 0.66 or (nx > 0.66 and ny > 0.30)) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.24 and ny <= 0.22:
            tone = max(tone, (hi - 1) if sun_crown else max(2, hi - 2))
        mc.P(px, py, mat, tone)

    tuft_specs = [
        (-rx // 2 + 2, -ry // 2 + 1, 5, 3, min(hi, hi + tone_shift)),
        (0, -ry // 2 + 1, 5, 2, min(hi, hi + tone_shift)),
        (-rx // 2 + 1, 0, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (2, -1, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (-1, 2, 5, 2, max(1, min(hi - 1, hi - 2 + tone_shift))),
        (rx // 2 - 1, 2, 4, 2, max(1, min(hi - 2, hi - 3 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tuft_specs):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in lobe_pts:
            if silver_tips and idx in (0, 1) and sun_crown and tone_shift >= 0:
                paint_tuft(mc, tx, ty, 4, 2, "pine_teal", 6, shape=seed + idx)
            else:
                paint_tuft(mc, tx, ty, tw, th, mat, tt, shape=seed + idx)


def fill_tiny_pinholes(mc: MaterialCanvas, y_limit: int) -> None:
    """Close accidental 1px interior transparent pinholes surrounded by >=3 opaque pixels."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(mc.h - 1, y_limit)):
            for x in range(1, mc.w - 1):
                if not mc.on(x, y):
                    valid = [g for g in (mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))) if g]
                    if len(valid) >= 3:
                        best = max(set(valid), key=valid.count)
                        fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            mc.P(x, y, mat, t)


def clean_isolated_speckles(mc: MaterialCanvas) -> None:
    """Eliminate accidental 1px single-tone speckles while keeping >=2px chunky details."""
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is not None:
                    nbs = [g for g in (mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))) if g]
                    if cur not in nbs and len(nbs) >= 3:
                        best = max(set(nbs), key=nbs.count)
                        updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def build_conk_deadwood(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 twisted 3/4 dark deadwood trunk tiered with oversized cream-and-amber woody bracket conks."""
    mc = MaterialCanvas(48, 64, ramps)
    draw_cyl_limb(mc, [(26, 54, 3.0), (33, 57, 2.3), (39, 58, 1.5)], mat="oak_bark", tones=(2, 1, 1, 0), groove_seed=3)
    draw_cyl_limb(mc, [(25, 24, 3.2), (32, 18, 2.5), (38, 13, 1.9)], mat="oak_bark", tones=(3, 2, 1, 0), groove_seed=5)
    draw_wood_top_disc(mc, 38, 12, 2, 1, rim_mat="oak_bark", rim_tone=2, core_mat="birch_cream", core_hi=4, core_lo=3)

    trunk_pts = [(23, 57, 6.2), (25, 47, 5.5), (21, 37, 5.1), (24, 26, 4.6), (21, 16, 4.1), (19, 8, 3.5)]
    draw_cyl_limb(mc, trunk_pts, mat="oak_bark", tones=(3, 2, 1, 0), lit_mat="oak_bark", lit_tone=4, groove_seed=1)
    draw_cyl_limb(mc, [(20, 54, 3.5), (13, 58, 2.6), (8, 59, 1.8)], mat="oak_bark", tones=(4, 3, 1, 0), groove_seed=2)
    draw_cyl_limb(mc, [(24, 56, 3.3), (26, 60, 2.4), (30, 61, 1.6)], mat="oak_bark", tones=(2, 2, 1, 0), groove_seed=4)
    draw_cyl_limb(mc, [(19, 21, 2.9), (13, 16, 2.3), (8, 13, 1.7)], mat="oak_bark", tones=(4, 3, 2, 1), groove_seed=7)
    draw_wood_top_disc(mc, 8, 12, 2, 1, rim_mat="oak_bark", rim_tone=2, core_mat="birch_cream", core_hi=5, core_lo=3)

    # 3/4 Foreshortened splintered heartwood cross-section & jagged broken snag crown
    draw_wood_top_disc(mc, 19, 8, 3, 2, rim_mat="oak_bark", rim_tone=2, core_mat="birch_cream", core_hi=5, core_lo=3)
    mc.R(16, 4, 2, 4, "birch_cream", 4)
    mc.R(18, 5, 2, 3, "oak_bark", 3)

    # Diagonal twisted bark clefts along the deadwood cylinder
    for dy in range(7):
        mc.R(21 + dy // 3, 26 + dy, 2, 2, "red_cedar", 0)
        mc.R(20 + dy // 3, 40 + dy, 2, 2, "red_cedar", 0)

    for tx, ty, tw, th, tt, sh in ((14, 56, 6, 3, 3, 1), (13, 55, 5, 2, 5, 2), (19, 58, 5, 2, 4, 0), (31, 56, 5, 2, 2, 3)):
        paint_tuft(mc, tx, ty, tw, th, "moss_olive", tt, shape=sh)

    # Tiered oversized 3/4 woody bracket conk shelves spiraling down the twisted deadwood
    draw_bracket_conk(mc, 29, 22, 7, 3, attach_dir=1, thickness=2, warm_shift=0)
    draw_bracket_conk(mc, 15, 28, 8, 4, attach_dir=-1, thickness=2, warm_shift=1)
    draw_bracket_conk(mc, 31, 36, 9, 4, attach_dir=1, thickness=2, warm_shift=0)
    draw_bracket_conk(mc, 28, 33, 6, 3, attach_dir=1, thickness=2, warm_shift=1)
    draw_bracket_conk(mc, 15, 44, 9, 4, attach_dir=-1, thickness=3, warm_shift=1)
    draw_bracket_conk(mc, 25, 51, 7, 3, attach_dir=0, thickness=2, warm_shift=1)

    fill_tiny_pinholes(mc, 58)
    clean_isolated_speckles(mc)
    mc.foot_shadow(9, 60, 29, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(15, 61, 18, h=2, mat="oak_foliage", t=0)
    return mc


def build_charred_sprout(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 weathered 3/4 lightning-charred trunk sending forth bright lime-green young shoots."""
    mc = MaterialCanvas(48, 64, ramps)
    draw_cyl_limb(mc, [(26, 54, 3.0), (33, 57, 2.3), (38, 58, 1.5)], mat="red_cedar", tones=(2, 1, 0, 0), groove_seed=2)
    draw_cyl_limb(
        mc, [(24, 21, 3.1), (30, 14, 2.4), (35, 9, 1.7)],
        mat="red_cedar", tones=(2, 1, 1, 0), lit_mat="slate_stone", lit_tone=2, groove_seed=6,
    )
    mc.R(34, 7, 2, 2, "oak_bark", 3)

    # Curved lightning-struck ash-and-charcoal 3/4 trunk cylinder
    char_pts = [(22, 57, 6.4), (24, 47, 5.7), (21, 36, 5.2), (22, 24, 4.8), (19, 13, 4.3)]
    draw_cyl_limb(mc, char_pts, mat="red_cedar", tones=(2, 1, 0, 0), lit_mat="slate_stone", lit_tone=3, groove_seed=4)
    draw_cyl_limb(mc, [(19, 54, 3.6), (12, 58, 2.6), (7, 59, 1.7)], mat="slate_stone", tones=(3, 2, 1, 0), groove_seed=1)
    draw_cyl_limb(mc, [(24, 56, 3.2), (27, 60, 2.3), (31, 61, 1.6)], mat="red_cedar", tones=(2, 1, 0, 0), groove_seed=5)

    # Shattered 3/4 hollow burnt crown rim + continuous diagonal lightning-split fissure (no dashed dots!)
    draw_wood_top_disc(mc, 19, 12, 4, 2, rim_mat="slate_stone", rim_tone=3, core_mat="red_cedar", core_hi=1, core_lo=0)
    mc.R(15, 6, 2, 6, "slate_stone", 3)
    mc.R(16, 5, 2, 3, "oak_bark", 4)
    mc.R(22, 8, 2, 4, "red_cedar", 1)
    for step in range(14):
        sy = 13 + step * 2
        sx = 18 + (step * 5) // 13
        mc.R(sx, sy, 3, 2, "red_cedar", 0)
        mc.R(sx - 2, sy, 2, 2, "oak_bark", 3 if step < 9 else 2)

    # Living lower-left bough & mid-right sprout branch bursting with bright lime-green Keyaki leaf tufts
    draw_cyl_limb(mc, [(19, 43, 3.0), (13, 38, 2.4), (9, 34, 2.0)], mat="oak_bark", tones=(4, 3, 2, 1), groove_seed=3)
    draw_cyl_limb(mc, [(24, 35, 2.4), (31, 32, 2.0), (36, 29, 1.6)], mat="oak_bark", tones=(3, 2, 1, 0), groove_seed=8)

    sculpt_stepped_lobe(mc, 14, 34, 7, 5, mat="lush_green", seed=11, tone_shift=0, crevice_top=False, sun_crown=True)
    sculpt_stepped_lobe(mc, 8, 31, 6, 5, mat="lush_green", seed=17, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_stepped_lobe(mc, 13, 27, 7, 5, mat="lush_green", seed=23, tone_shift=1, crevice_top=True, sun_crown=True)
    for tx, ty in ((10, 24), (15, 25), (6, 29)):
        paint_tuft(mc, tx, ty, 5, 2, "lush_green", 6, shape=tx)

    sculpt_stepped_lobe(mc, 36, 29, 6, 4, mat="lush_green", seed=31, tone_shift=0, crevice_top=False, sun_crown=True)
    sculpt_stepped_lobe(mc, 33, 25, 6, 4, mat="lush_green", seed=37, tone_shift=1, crevice_top=True, sun_crown=True)
    paint_tuft(mc, 32, 23, 5, 2, "lush_green", 6, shape=2)

    paint_tuft(mc, 28, 56, 6, 3, "lush_green", 4, shape=1)
    paint_tuft(mc, 27, 55, 5, 2, "lush_green", 6, shape=0)
    paint_tuft(mc, 14, 57, 5, 2, "lush_green", 5, shape=2)

    fill_tiny_pinholes(mc, 58)
    clean_isolated_speckles(mc)
    mc.foot_shadow(8, 60, 29, h=2, mat="lush_green", t=0)
    mc.foot_shadow(15, 61, 18, h=2, mat="lush_green", t=0)
    return mc


def draw_cypress_spire(
    mc: MaterialCanvas, cx: int, y_top: int, y_bot: int, max_rx: int,
    *, tone_shift: int = 0, seed: int = 0, cast_crevice_right: bool = False,
) -> None:
    """Sculpt a flame-tapered Mediterranean cypress spire from overlapping V-cupped 3/4 needle-tuft clusters."""
    span_y = max(14, y_bot - y_top)
    if cast_crevice_right:
        for py in range(y_top + 3, y_bot + 1):
            v = (py - y_top) / float(span_y)
            rx = max(2, int(round(max_rx * math.sin(min(0.95, 0.14 + 0.80 * (v ** 0.78)) * math.pi))))
            for px in range(cx + rx - 1, cx + rx + 3):
                if mc.on(px, py):
                    g = mc.get(px, py)
                    if g and g[0] == "pine_teal":
                        mc.P(px, py, "pine_teal", max(0, min(2, g[1] - 2)))

    # Spindle envelope + staggered V-cupped flame tufts (crisp serrated outer silhouette, zero horizontal bars)
    num_tiers = 10
    for tier in range(num_tiers - 1, -1, -1):
        v = (tier + 0.45) / num_tiers
        ty = y_top + int(round(v * (span_y - 3)))
        env = math.sin(min(0.94, 0.12 + 0.80 * (v ** 0.76)) * math.pi)
        rx = max(2, int(round(max_rx * env)))
        # Alternating left/right flame-tuft shoulder notches
        out_l = 1 if (tier % 2 == 0 and 2 <= tier <= 7) else 0
        out_r = 1 if (tier % 2 == 1 and 2 <= tier <= 7) else 0
        th = 6
        for dy in range(th):
            py = ty - 2 + dy
            if not (1 <= py < mc.h - 2):
                continue
            pinch = 2 if dy == 0 else (1 if dy in (1, th - 1) else 0)
            x0 = max(1, cx - rx - out_l + pinch)
            x1 = min(mc.w - 2, cx + rx + out_r - pinch)
            if x0 > x1:
                continue
            w_row = max(1, x1 - x0)
            for px in range(x0, x1 + 1):
                rel_x = (px - x0) / float(w_row)
                # V-cupped 3/4 bough curvature: center dips lower than sides, creating upward flame plumes
                v_cup = abs(px - cx) * 0.35
                plume = (((px + seed) // 2 + tier) % 3 - 1) * 0.16
                row_local = (dy - v_cup * 0.45) / float(th - 1)
                score = (0.60 - rel_x) * 1.35 + (0.46 - row_local) * 0.70 + plume
                t = (
                    6 if score > 0.58 else 5 if score > 0.26 else 4 if score > -0.04
                    else 3 if score > -0.34 else 2 if score > -0.62 else 1
                )
                t = max(0, min(6, t + tone_shift))
                # Staggered under-tuft shadow pockets (broken by center/side flame ribs, never a flat bar!)
                if dy == th - 1 and tier < num_tiers - 1 and abs(px - cx) != 1:
                    t = min(t, 2 if rel_x < 0.42 else 1)
                if px == x1 and rel_x > 0.72 and v > 0.20:
                    t = 0 if (v > 0.52 or dy >= th - 2) else min(t, 1)
                elif px == x0 and dy <= 3:
                    t = max(t, max(3, 5 + tone_shift))
                mc.P(px, py, "pine_teal", t)

    # Crisp 2-3px tapered flame apex
    mc.R(cx - 1, y_top, 2, 3, "pine_teal", max(4, 6 + tone_shift))
    mc.R(cx - 1, y_top + 2, 3, 2, "pine_teal", max(3, 5 + tone_shift))


def build_cypress_pair(ramps: PaletteRamps) -> MaterialCanvas:
    """32x64 staggered 3/4 pair of tall slender Roman-port Mediterranean cypress spires."""
    mc = MaterialCanvas(32, 64, ramps)
    # 1. Back-right taller spire grounded directly in mossy earth at y=55 (staggered higher in Y)
    draw_cyl_limb(mc, [(20, 55, 2.5), (20, 46, 2.1)], mat="red_cedar", tones=(3, 2, 1, 0), groove_seed=2)
    draw_cyl_limb(mc, [(19, 54, 1.8), (16, 56, 1.4)], mat="red_cedar", tones=(3, 2, 1, 0), groove_seed=4)
    draw_cyl_limb(mc, [(21, 54, 1.8), (25, 56, 1.4)], mat="red_cedar", tones=(2, 1, 1, 0), groove_seed=5)
    draw_cypress_spire(mc, 20, 3, 47, 6, tone_shift=-1, seed=7, cast_crevice_right=False)

    # Small weathered 3/4 Roman port limestone border block beside the right root (3/4 top + shaded front)
    mc.R(22, 54, 6, 2, "roman_marble", 5)
    mc.R(22, 56, 6, 2, "roman_marble", 2)
    mc.P(27, 56, "roman_marble", 1)

    # 2. Foreground-left partner spire staggered lower in Y (y=12..60) overlapping back spire
    draw_cyl_limb(mc, [(11, 59, 2.7), (11, 50, 2.3)], mat="red_cedar", tones=(4, 3, 2, 0), groove_seed=1)
    draw_cyl_limb(mc, [(9, 58, 2.0), (5, 60, 1.4)], mat="red_cedar", tones=(4, 3, 1, 0), groove_seed=3)
    draw_cyl_limb(mc, [(12, 58, 1.9), (16, 60, 1.4)], mat="red_cedar", tones=(3, 2, 1, 0), groove_seed=4)
    draw_cypress_spire(mc, 11, 12, 52, 6, tone_shift=0, seed=3, cast_crevice_right=True)

    paint_tuft(mc, 7, 58, 4, 2, "moss_olive", 4, shape=1)
    paint_tuft(mc, 16, 57, 5, 2, "moss_olive", 3, shape=2)
    paint_tuft(mc, 22, 54, 4, 2, "moss_olive", 3, shape=0)

    fill_tiny_pinholes(mc, 59)
    clean_isolated_speckles(mc)
    mc.foot_shadow(17, 57, 11, h=2, mat="pine_teal", t=0)
    mc.foot_shadow(5, 60, 14, h=2, mat="pine_teal", t=0)
    return mc


def build_olive_gnarled(ramps: PaletteRamps) -> MaterialCanvas:
    """48x48 twisted 3/4 ancient Roman-coast olive tree with gnarled pale bark & silvery sage tufts."""
    mc = MaterialCanvas(48, 48, ramps)
    sculpt_stepped_lobe(mc, 25, 16, 9, 5, mat="moss_olive", seed=5, tone_shift=-1, crevice_top=False, sun_crown=False)
    sculpt_stepped_lobe(mc, 36, 18, 8, 5, mat="moss_olive", seed=9, tone_shift=-1, crevice_top=True, sun_crown=False)

    # Ancient braided pale-grey/taupe olivewood cords (organic S-twisted twin cords, zero square door-holes!)
    draw_cyl_limb(mc, [(27, 39, 2.6), (33, 42, 2.0), (38, 43, 1.4)], mat="birch_cream", tones=(2, 1, 1, 0), groove_seed=4)
    draw_cyl_limb(mc, [(25, 42, 4.2), (26, 35, 3.8), (24, 28, 3.5)], mat="birch_cream", tones=(3, 2, 1, 0), groove_seed=6)
    draw_cyl_limb(mc, [(20, 42, 4.4), (19, 35, 3.9), (22, 28, 3.5)], mat="birch_cream", tones=(4, 3, 2, 0), groove_seed=2)
    # Diagonal braided bark furrow curving naturally between the twisted olivewood cords
    for step in range(9):
        mc.R(22 + (step // 3), 31 + step, 2, 2, "birch_cream", 0 if step % 2 == 0 else 1)

    draw_cyl_limb(mc, [(18, 39, 3.1), (13, 43, 2.3), (9, 44, 1.6)], mat="birch_cream", tones=(4, 3, 2, 1), groove_seed=1)
    draw_cyl_limb(mc, [(23, 41, 2.8), (25, 44, 2.1), (28, 45, 1.5)], mat="birch_cream", tones=(3, 2, 1, 0), groove_seed=3)
    draw_cyl_limb(mc, [(20, 29, 3.0), (14, 24, 2.5), (9, 20, 1.9)], mat="birch_cream", tones=(4, 3, 2, 1), groove_seed=5)
    draw_cyl_limb(mc, [(23, 27, 2.8), (21, 19, 2.3), (19, 14, 1.8)], mat="birch_cream", tones=(4, 3, 1, 0), groove_seed=6)
    draw_cyl_limb(mc, [(25, 29, 2.9), (32, 25, 2.4), (38, 21, 1.9)], mat="birch_cream", tones=(3, 2, 1, 0), groove_seed=7)

    paint_tuft(mc, 15, 42, 5, 2, "moss_olive", 4, shape=1)
    paint_tuft(mc, 31, 42, 4, 2, "moss_olive", 2, shape=2)

    sculpt_stepped_lobe(mc, 21, 10, 11, 5, mat="moss_olive", seed=41, tone_shift=0, sun_crown=True, silver_tips=True)
    sculpt_stepped_lobe(mc, 11, 16, 8, 5, mat="moss_olive", seed=47, tone_shift=0, sun_crown=True, silver_tips=True)
    sculpt_stepped_lobe(mc, 35, 14, 9, 5, mat="moss_olive", seed=53, tone_shift=0, sun_crown=True, silver_tips=True)
    sculpt_stepped_lobe(mc, 39, 21, 7, 5, mat="moss_olive", seed=59, tone_shift=-1, sun_crown=False)
    sculpt_stepped_lobe(mc, 16, 20, 8, 5, mat="moss_olive", seed=67, tone_shift=0, sun_crown=True)

    paint_tuft(mc, 16, 7, 5, 2, "pine_teal", 6, shape=1)
    paint_tuft(mc, 23, 7, 5, 2, "moss_olive", 5, shape=2)
    paint_tuft(mc, 8, 13, 5, 2, "pine_teal", 6, shape=0)
    paint_tuft(mc, 32, 11, 5, 2, "moss_olive", 5, shape=3)

    for ox, oy in ((11, 21), (19, 22), (33, 18), (38, 23)):
        mc.R(ox, oy, 2, 2, "terracotta", 0)
        mc.P(ox, oy, "terracotta", 1)

    fill_tiny_pinholes(mc, 43)
    clean_isolated_speckles(mc)
    mc.foot_shadow(10, 44, 27, h=2, mat="moss_olive", t=0)
    mc.foot_shadow(16, 45, 16, h=2, mat="moss_olive", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-tree-conk-deadwood": build_conk_deadwood,
        "bd-eco-tree-charred-sprout": build_charred_sprout,
        "bd-eco-tree-cypress-pair": build_cypress_pair,
        "bd-eco-tree-olive-gnarled": build_olive_gnarled,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
