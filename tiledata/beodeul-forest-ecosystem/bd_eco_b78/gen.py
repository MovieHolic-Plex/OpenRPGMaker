#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b78 generator.

OPRN v5 + Derek Yu v3.1 craft mode (4 woodland craft/camp props):
  1. bd-eco-craft-berry-press-tub     (32x32, formClass=B)
  2. bd-eco-craft-stash-hollow-chest  (32x32, formClass=B)
  3. bd-eco-craft-ranger-notice-board (32x32, formClass=A)
  4. bd-eco-craft-splitting-maul-pile (32x16, formClass=B)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b78/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-5px notched leaf/moss pixel cluster (zero smooth circles, zero 1px noise)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def draw_root_limb(mc: MaterialCanvas, pts: list[tuple[float, float, float]], *, mat: str = "oak_bark", lit_bias: int = 0) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical oak root/trunk limb."""
    max_t = mc.ramp_len(mat) - 1
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.72)), int(math.ceil(cy + rad * 0.72))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(0.9, rad)) ** 2 + ((py - cy) / max(0.8, rad * 0.75)) ** 2 > 1.06:
                        continue
                    rel, vrel = (px - ix0) / span, (py - iy0) / max(1.0, float(iy1 - iy0))
                    plate = ((py // 3) + (px // 2)) % 3
                    if rel < 0.28 and vrel < 0.72:
                        tone = 4 + lit_bias
                    elif rel < 0.58 and vrel < 0.82:
                        tone = (3 if plate != 2 else 2) + lit_bias
                    elif rel < 0.82 and vrel < 0.88:
                        tone = 1 + min(0, lit_bias)
                    else:
                        tone = 0
                    mc.P(px, py, mat, max(0, min(max_t, tone)))


def clean_single_speckles(mc: MaterialCanvas, *, preserve_mats: set[str] | None = None) -> None:
    """Merge accidental isolated 1px single-tone confetti into cohesive >=2px clusters."""
    keep = preserve_mats or set()
    updates: list[tuple[int, int, str, int]] = []
    for y in range(mc.h):
        for x in range(mc.w):
            cur = mc.get(x, y)
            if cur is None or cur[0] in keep:
                continue
            opaque_nbs = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
            if len(opaque_nbs) == 4 and all(g != cur for g in opaque_nbs):
                same_mat = [g for g in opaque_nbs if g[0] == cur[0]]
                if same_mat:
                    best = max(set(same_mat), key=same_mat.count)
                    if abs(best[1] - cur[1]) <= 1:
                        updates.append((x, y, best[0], best[1]))
    for x, y, m, t in updates:
        mc.P(x, y, m, t)


def build_berry_press_tub(ramps: PaletteRamps) -> MaterialCanvas:
    """1. bd-eco-craft-berry-press-tub (32x32): 3/4 iron-hooped oak berry tub + masher + wicker basket."""
    mc = MaterialCanvas(32, 32, ramps)
    cx, cy, rx, ry, body_h = 11, 11, 8, 4, 13
    for dx in range(-rx, rx + 1):
        px, nx = cx + dx, dx / float(rx)
        top_front_y = cy + int(round(ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
        bot_y = cy + body_h + int(round(3.3 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        stave_id = (px - 3) // 3
        is_seam = ((px - 3) % 3 == 0) and (-rx + 1 < dx < rx)
        is_cedar = (stave_id % 2 == 1)
        mat = "red_cedar" if is_cedar else "oak_bark"
        off = 1 if is_cedar else 0
        base_t = (4 if nx < -0.45 else 3 if nx < 0.05 else 2 if nx < 0.48 else 1 if nx < 0.80 else 0) + off
        for py in range(cy, bot_y + 1):
            if dx == -rx:
                t = 2 + off
            elif dx == rx or py == bot_y:
                t = off
            elif is_seam or py == top_front_y + 1:
                t = max(0, base_t - 1)
            elif ((py + stave_id * 2) // 3) % 3 == 0 and abs(dx) < rx - 1:
                t = min(6 if is_cedar else 4, base_t + (1 if nx < 0 else 0))
            else:
                t = base_t
            mc.P(px, py, mat, t)

        for hoop_base in (cy + 5, cy + 10):
            hy = hoop_base + int(round(2.5 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            for dy_h in (0, 1):
                py = hy + dy_h
                if py <= bot_y:
                    ht = (1 if dx == -rx else 0) if abs(dx) == rx else (
                        (4 - dy_h) if nx < -0.30 else (3 - dy_h) if nx < 0.30 else (2 - dy_h) if nx < 0.72 else 0
                    )
                    mc.P(px, py, "slate_stone", ht)

    mc.R(8, 18, 2, 1, "slate_stone", 4)
    mc.R(8, 23, 2, 1, "slate_stone", 4)
    mc.R(6, 22, 2, 2, "birch_cream", 3)
    mc.P(6, 22, "birch_cream", 5)
    mc.R(6, 24, 2, 2, "maple_crimson", 2)

    # 3/4 Elliptical Oak Tub Rim & Recessed Crushed Berry Interior
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            px, py = cx + dx, cy + dy
            if (dx / float(rx)) ** 2 + (dy / float(ry)) ** 2 > 1.05:
                continue
            if (dx / 6.4) ** 2 + ((dy - 0.35) / 2.75) ** 2 > 1.0:
                if dy <= 0 and dx <= 1:
                    mc.P(px, py, "oak_bark", 4)
                elif dy > 0 and dx < 3:
                    mc.P(px, py, "birch_cream", 4 if dx < 0 else 3)
                elif dx >= rx - 1:
                    mc.P(px, py, "oak_bark", 1)
                else:
                    mc.P(px, py, "oak_bark", 3 if dy < 0 else 2)
            elif dy <= -2:
                mc.P(px, py, "oak_bark", 1 if dx > 0 else 2)
            else:
                mc.P(px, py, "maple_crimson", 1 if (dx + dy) < 2 else 0)

    for tx, ty, tw, th, m, tt, sh in (
        (8, 11, 4, 2, "cherry_pink", 1, 1),
        (11, 11, 5, 3, "maple_crimson", 3, 2),
        (14, 12, 4, 2, "terracotta", 1, 0),
        (9, 12, 4, 2, "cherry_pink", 2, 1),
    ):
        paint_tuft(mc, tx, ty, tw, th, m, tt, shape=sh)
    mc.R(7, 10, 3, 2, "maple_crimson", 4)
    mc.R(8, 10, 2, 1, "cherry_pink", 4)
    mc.R(11, 12, 2, 1, "cherry_pink", 3)
    mc.R(10, 15, 2, 2, "maple_crimson", 3)
    mc.R(10, 17, 2, 2, "maple_crimson", 1)

    # Continuous Angled Wooden Berry-Press Stamper Shaft + T-Grip
    for step, sy in enumerate(range(11, 3, -1)):
        sx = 13 + step // 2
        mc.P(sx - 1, sy, "birch_cream", 5)
        mc.P(sx, sy, "birch_cream", 3)
        mc.P(sx + 1, sy, "oak_bark", 2)
    mc.R(14, 2, 5, 2, "oak_bark", 3)
    mc.R(14, 2, 4, 1, "birch_cream", 5)
    mc.P(18, 3, "oak_bark", 1)
    mc.R(12, 11, 3, 1, "maple_crimson", 2)

    # Foreground-Right Natural Woven Wicker Basket (Y-staggered at cy=21)
    bcx, bcy, brx = 24, 21, 5
    for dx in range(-brx, brx + 1):
        px, nx = bcx + dx, dx / float(brx)
        bot_y = 27 + (1 if abs(dx) <= 3 else 0)
        for py in range(bcy, bot_y + 1):
            if abs(dx) == brx and py >= 26:
                continue
            weave = ((py - bcy) // 2 + (px // 2)) % 2
            if nx < -0.35:
                mc.P(px, py, "birch_cream" if weave == 0 else "oak_bark", 4)
            elif nx < 0.30:
                mc.P(px, py, "oak_bark", 4 if weave == 0 else 3)
            elif nx < 0.72:
                mc.P(px, py, "oak_bark", 2 if weave == 0 else 1)
            else:
                mc.P(px, py, "oak_bark", 0)
        mc.P(px, bcy - 1, "oak_bark", 3 if dx < 1 else 2)
        mc.P(px, bcy, "birch_cream" if dx < 0 else "oak_bark", 4 if dx < 2 else 2)

    paint_tuft(mc, 24, 19, 7, 3, "maple_crimson", 1, shape=1)
    paint_tuft(mc, 23, 19, 5, 2, "maple_crimson", 3, shape=2)
    mc.R(22, 18, 2, 2, "cherry_pink", 3)
    mc.R(25, 19, 2, 2, "cherry_pink", 2)
    mc.R(20, 19, 3, 2, "oak_foliage", 4)
    mc.R(20, 18, 2, 1, "oak_foliage", 5)

    mc.foot_shadow(4, 28, 15, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(19, 28, 10, h=2, mat="oak_foliage", t=0)
    clean_single_speckles(mc, preserve_mats={"cherry_pink", "slate_stone"})
    return mc


def build_stash_hollow_chest(ramps: PaletteRamps) -> MaterialCanvas:
    """2. bd-eco-craft-stash-hollow-chest (32x32): 3/4 mossy oak-root nook half-concealing explorer chest."""
    mc = MaterialCanvas(32, 32, ramps)
    for py in range(8, 27):
        for px in range(5, 27):
            if ((px - 15.5) / 10.8) ** 2 + ((py - 17.5) / 9.5) ** 2 <= 1.0:
                mc.P(px, py, "oak_foliage", 0)

    draw_root_limb(mc, [(15, 6, 4.2), (21, 8, 3.8), (25, 13, 3.2), (26, 19, 2.8), (28, 24, 2.2)], lit_bias=-1)
    draw_root_limb(mc, [(6, 6, 4.6), (13, 6, 4.2), (19, 8, 3.6)])

    # True 3/4 Weathered Brass-Bound Explorer Chest (x=9..25, top lid y=13..19, front y=20..27)
    cx0, cw = 9, 17
    for py in range(13, 20):
        for px in range(cx0, cx0 + cw):
            in_hollow = (py <= 14) or (px <= 14 and py <= 15)
            base = 1 if py == 13 else (2 if in_hollow else (4 if px < 20 else 3))
            base = max(1, base - 1) if py == 16 else ((5 if px < 22 else 4) if py == 19 else base)
            _, ct = tex_cluster(px, py, "red_cedar", base, s=31, scale=3, amt=0.22)
            mc.P(px, py, "red_cedar", max(1, min(6, ct)))
    for py in range(20, 28):
        for px in range(cx0, cx0 + cw):
            t = (1 if px < 19 else 0) if py == 20 else ((1 if px < 18 else 0) if py in (24, 27) else (3 if px < 15 else 2 if px < 21 else 1))
            mc.P(px, py, "red_cedar", t)

    for sx in (12, 21):
        for py in range(13, 20):
            bt = 1 if py == 13 else (2 if py <= 15 else (5 if py == 19 else 4))
            mc.R(sx, py, 2, 1, "ginkgo_gold", bt if sx == 12 else max(1, bt - 1))
        for py in range(20, 28):
            mc.R(sx, py, 2, 1, "ginkgo_gold", 1 if py in (20, 27) else (3 if sx == 12 else 2))
    for rx0, ry0, rw, rh, rt in ((9, 18, 2, 2, 4), (24, 18, 2, 2, 2), (9, 25, 2, 3, 2), (24, 25, 2, 3, 1), (16, 19, 3, 4, 3), (16, 19, 3, 1, 5)):
        mc.R(rx0, ry0, rw, rh, "ginkgo_gold", rt)
    mc.R(17, 21, 1, 2, "red_cedar", 0)
    mc.P(16, 21, "red_cedar", 0)

    # Embracing Oak Root Buttresses & Jagged Stepped 2-5px Moss Mantle
    draw_root_limb(mc, [(8, 7, 3.8), (5, 13, 3.5), (4, 20, 3.1), (3, 26, 2.6)])
    draw_root_limb(mc, [(4, 24, 2.5), (8, 26, 2.2), (11, 27, 1.6)])
    draw_root_limb(mc, [(9, 9, 2.8), (12, 12, 2.3), (15, 13, 1.8)])
    mc.R(9, 14, 8, 1, "red_cedar", 0)
    mc.R(15, 12, 8, 2, "oak_foliage", 0)

    moss_specs = (
        (8, 5, 7, 3, "moss_olive", 4, 0), (14, 5, 7, 3, "oak_foliage", 4, 1), (20, 7, 6, 3, "oak_foliage", 3, 2),
        (6, 7, 6, 3, "moss_olive", 3, 1), (12, 7, 6, 3, "oak_foliage", 3, 0), (23, 10, 5, 3, "oak_foliage", 2, 1),
        (7, 4, 5, 2, "moss_olive", 5, 1), (12, 4, 4, 2, "moss_olive", 5, 0), (10, 10, 5, 2, "moss_olive", 3, 2),
        (14, 10, 5, 2, "oak_foliage", 2, 1), (5, 24, 5, 3, "oak_foliage", 3, 0), (5, 23, 4, 2, "moss_olive", 4, 1),
        (26, 22, 5, 3, "oak_foliage", 2, 2),
    )
    for tx, ty, tw, th, mat, tt, sh in moss_specs:
        paint_tuft(mc, tx, ty, tw, th, mat, tt, shape=sh)

    mc.foot_shadow(3, 28, 25, h=2, mat="oak_foliage", t=0)
    clean_single_speckles(mc, preserve_mats={"ginkgo_gold"})
    return mc


def build_ranger_notice_board(ramps: PaletteRamps) -> MaterialCanvas:
    """3. bd-eco-craft-ranger-notice-board (32x32, formClass=A): 3/4 bark-roofed twin-post trail board."""
    mc = MaterialCanvas(32, 32, ramps)
    for px0 in (5, 23):
        for py in range(11, 29):
            grain = 1 if ((py + px0) // 3) % 4 == 0 else 0
            mc.P(px0, py, "oak_bark", 4)
            mc.P(px0 + 1, py, "oak_bark", min(4, 3 + grain))
            mc.P(px0 + 2, py, "oak_bark", 2)
            mc.P(px0 + 3, py, "oak_bark", 0 if py > 13 else 1)
    for dx, py, bt in ((9, 13, 2), (10, 12, 2), (21, 13, 1), (20, 12, 1)):
        mc.R(dx, py, 2, 2, "oak_bark", bt)

    for py in range(12, 22):
        for px in range(9, 23):
            mc.P(px, py, "red_cedar", 1 if py <= 13 else (2 if (py - 12) % 3 == 2 else (3 if px < 18 else 2)))
    mc.R(8, 22, 16, 1, "red_cedar", 5)
    mc.R(20, 22, 4, 1, "red_cedar", 4)
    mc.R(8, 23, 16, 1, "red_cedar", 1)

    # Pinned Left Parchment Trail Map & Right Ranger Notice Slip (cohesive >=2px blocks)
    for rx0, ry0, rw, rh, m, rt in (
        (10, 14, 7, 7, "birch_cream", 5), (10, 14, 5, 3, "birch_cream", 6), (15, 19, 2, 2, "birch_cream", 3),
        (12, 14, 2, 1, "maple_crimson", 4), (11, 16, 2, 2, "lush_green", 4), (14, 17, 2, 2, "spring_water", 4),
        (11, 19, 3, 1, "oak_bark", 2), (18, 15, 4, 6, "birch_cream", 4), (18, 15, 3, 2, "birch_cream", 5),
        (18, 20, 4, 1, "birch_cream", 2), (19, 15, 2, 1, "ginkgo_gold", 4), (19, 17, 2, 1, "red_cedar", 1),
        (19, 19, 2, 1, "red_cedar", 1),
    ):
        mc.R(rx0, ry0, rw, rh, m, rt)

    # True 3/4 Tapered Pitched Rustic Bark-Shingle Canopy Roof (y=2..11)
    mc.R(4, 2, 24, 1, "red_cedar", 6)
    mc.R(20, 2, 8, 1, "red_cedar", 5)
    mc.R(3, 3, 26, 1, "oak_bark", 3)
    mc.P(3, 3, "oak_bark", 4)
    mc.P(28, 3, "oak_bark", 1)
    for course_idx, (y0, y1, x_shift) in enumerate(((4, 7, 0), (7, 10, 2))):
        for py in range(y0, y1):
            inset = 1 if py <= 5 else 0
            x_min, x_max = 2 + inset, 30 - inset
            for px in range(x_min, x_max):
                use_cedar = (((px + x_shift) // 4) + course_idx) % 2 == 0
                mat = "red_cedar" if use_cedar else "oak_bark"
                t = (5 if use_cedar else 4) if px < 12 else ((4 if use_cedar else 3) if px < 22 else (3 if use_cedar else 2))
                if ((px + x_shift) % 4 == 3 and px < x_max - 1) or (py == y0 and course_idx == 1):
                    t = max(1, t - 2)
                elif px == x_max - 1:
                    t = 1
                mc.P(px, py, mat, t)

    for px in range(2, 30):
        mc.P(px, 10, "oak_bark", 3 if px < 16 else 2)
        if (((px + 1) // 3) % 2 == 0) or px in (2, 3, 28, 29):
            mc.P(px, 11, "oak_bark", 1 if px < 20 else 0)
    mc.R(5, 11, 4, 1, "oak_bark", 0)
    mc.R(23, 11, 4, 1, "oak_bark", 0)

    for tx, ty, tw, th, m, tt, sh in (
        (7, 5, 6, 3, "oak_foliage", 3, 0), (6, 4, 5, 2, "moss_olive", 5, 1), (9, 5, 4, 2, "moss_olive", 4, 2),
        (5, 27, 6, 3, "oak_foliage", 3, 1), (5, 26, 4, 2, "moss_olive", 4, 0), (23, 27, 4, 2, "moss_olive", 3, 2),
    ):
        paint_tuft(mc, tx, ty, tw, th, m, tt, shape=sh)
    mc.R(25, 27, 4, 2, "slate_stone", 2)
    mc.R(25, 26, 3, 1, "slate_stone", 4)
    mc.foot_shadow(3, 28, 7, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(22, 28, 7, h=2, mat="oak_foliage", t=0)
    return mc


def draw_upright_billet(mc: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, body_h: int, *, bark_mat: str = "oak_bark") -> None:
    """Sculpt a 3/4 upright freshly cut round log billet with pale heartwood elliptical top."""
    off = 1 if bark_mat == "red_cedar" else 0
    for dx in range(-rx, rx + 1):
        px, nx = cx + dx, dx / float(max(1, rx))
        bot_y = cy + body_h + int(round(1.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        for py in range(cy, bot_y + 1):
            t = (2 + off) if dx == -rx else (off if (dx == rx or py == bot_y) else (
                (4 + off) if nx < -0.30 else ((3 + off if ((py + px) // 2) % 3 != 0 else 2 + off) if nx < 0.22 else ((1 + off) if nx < 0.68 else off))
            ))
            mc.P(px, py, bark_mat, t)
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = (dx / float(max(1, rx))) ** 2 + (dy / float(max(1, ry))) ** 2
            if d <= 1.08:
                px, py = cx + dx, cy + dy
                if d >= 0.76:
                    mc.P(px, py, bark_mat, (3 + off) if (dx <= 0 and dy <= 0) else (1 + off))
                else:
                    mc.P(px, py, "birch_cream", 3 if d <= 0.18 else (6 if (dx <= 0 and dy <= 0) else (5 if (dy > 0 and dx < 2) else 4)))


def build_splitting_maul_pile(ramps: PaletteRamps) -> MaterialCanvas:
    """4. bd-eco-craft-splitting-maul-pile (32x16, formClass=B): 3/4 three pale-heartwood log billets & wedges."""
    mc = MaterialCanvas(32, 16, ramps)
    for wx, wy, ww, wh, wmat, wt in (
        (3, 12, 3, 1, "birch_cream", 5), (3, 13, 3, 1, "oak_bark", 2), (7, 13, 4, 1, "ginkgo_gold", 4),
        (8, 14, 3, 1, "birch_cream", 4), (19, 13, 4, 1, "birch_cream", 5), (20, 14, 3, 1, "oak_bark", 2),
        (24, 13, 4, 1, "birch_cream", 4), (26, 12, 3, 1, "ginkgo_gold", 4),
    ):
        mc.R(wx, wy, ww, wh, wmat, wt)

    draw_upright_billet(mc, 9, 4, 5, 2, 7, bark_mat="oak_bark")
    mc.R(7, 1, 3, 1, "slate_stone", 5)
    mc.R(7, 2, 3, 2, "slate_stone", 3)
    mc.VL(9, 2, 2, "slate_stone", 1)
    mc.P(8, 4, "slate_stone", 2)
    mc.VL(8, 5, 6, "oak_bark", 0)
    mc.VL(9, 5, 5, "birch_cream", 4)

    draw_upright_billet(mc, 22, 5, 5, 2, 6, bark_mat="red_cedar")
    mc.VL(10, 8, 5, "oak_bark", 0)
    mc.R(16, 7, 6, 1, "red_cedar", 1)

    for px in range(13, 23):
        y_top = 8 - (px - 13) // 6
        for dy, bt in enumerate((4 if px < 19 else 3, 3, 2, 1, 0)):
            mc.P(px, y_top + dy, "oak_bark", bt)
    mc.VL(22, 8, 4, "oak_bark", 1)
    mc.P(22, 11, "oak_bark", 0)

    for dy in range(6):
        for dx in range(5):
            if (dy in (0, 5)) and (dx in (0, 4)):
                continue
            px, py = 11 + dx, 8 + dy
            if dx == 4 or dy == 5:
                mc.P(px, py, "oak_bark", 2 if dy < 4 else 1)
            else:
                mc.P(px, py, "birch_cream", 3 if (1 <= dx <= 2 and 2 <= dy <= 3) else (6 if (dx <= 2 and dy <= 2) else 4))

    mc.R(25, 10, 3, 1, "slate_stone", 5)
    mc.R(25, 11, 4, 2, "slate_stone", 3)
    mc.R(27, 11, 2, 2, "slate_stone", 1)
    mc.R(24, 12, 2, 1, "slate_stone", 4)
    mc.foot_shadow(3, 13, 26, h=2, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "bd-eco-craft-berry-press-tub": build_berry_press_tub,
        "bd-eco-craft-stash-hollow-chest": build_stash_hollow_chest,
        "bd-eco-craft-ranger-notice-board": build_ranger_notice_board,
        "bd-eco-craft-splitting-maul-pile": build_splitting_maul_pile,
    }
    for piece_id, fn in builders.items():
        canvas = fn(ramps)
        out_path = canvas.save(OUT_DIR / f"{piece_id}.png")
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
