#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b76 generator (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b76/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-5px stepped leaf/moss/needle tuft cluster (zero smooth blobs, zero 1px noise)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 3 and h >= 3:
                if dy == 0 and ((dx == 0 and shape % 2 == 0) or (dx == w - 1 and shape % 2 == 1)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 1) or (dx == w - 1 and shape % 3 != 1)):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def paint_fern_spray(mc: MaterialCanvas, ox: int, oy: int, mat: str = "lush_green", *, flip: bool = False, bright: int = 5) -> None:
    """Paint serrated 3/4 fern fronds with 2-4px stepped pinnae shelves."""
    s = -1 if flip else 1
    n = mc.ramp_len(mat) - 1
    paint_tuft(mc, ox + s * 2, oy + 1, 4, 2, mat, max(1, bright - 3), shape=1)
    paint_tuft(mc, ox - s * 2, oy + 1, 3, 2, mat, max(1, bright - 4), shape=2)
    for step, (dx, dy, t) in enumerate(
        [(0, 0, bright - 2), (s * 2, -1, bright - 1), (s * 4, -2, bright), (-s * 2, -1, bright - 1), (-s * 3, -2, bright), (0, -2, bright)]
    ):
        mc.R(ox + dx - 1, oy + dy, 2, 2, mat, max(1, min(n, t)))
        if step % 2 == 0:
            mc.P(ox + dx + s, oy + dy, mat, max(1, min(n, t - 1)))


def draw_timber_pole(
    mc: MaterialCanvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    mat: str = "oak_bark",
    thick: int = 3,
    lit_top_left: bool = True,
    warm_side: int = 0,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical timber pole (sunlit upper-left ridge, shaded lower-right)."""
    n = mc.ramp_len(mat)
    dx_total, dy_total = x1 - x0, y1 - y0
    steps = max(int(math.hypot(dx_total, dy_total) * 2.4), 2)
    length = max(0.01, math.hypot(dx_total, dy_total))
    nx, ny = -dy_total / length, dx_total / length
    if nx + ny > 0:
        nx, ny = -nx, -ny  # (nx, ny) strictly points toward top-left (-X, -Y)
    half = (thick - 1) / 2.0
    for s in range(steps + 1):
        u = s / steps
        cx, cy = x0 + dx_total * u, y0 + dy_total * u
        for k in range(thick):
            off = half - k  # k=0 -> +half*(top-left) sunlit; k=thick-1 -> -half*(bottom-right) shaded
            px, py = int(round(cx + nx * off)), int(round(cy + ny * off))
            grain = ((px + py) // 4) % 3
            if k == 0 and lit_top_left:
                t = min(n - 1, n - 1 if grain != 2 else n - 2)
            elif k == thick - 1:
                t = max(0, (1 + warm_side) if warm_side > 0 else (0 if thick >= 3 else 1))
            else:
                t = max(1, min(n - 2, (n - 2 if grain == 0 else n - 3) + warm_side))
            mc.P(px, py, mat, t)


def draw_cobble_34(
    mc: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *, mat: str = "slate_stone", top_t: int = 3, warm_inner: str | None = None
) -> None:
    """Sculpt a chunky 3/4 fieldstone cobble with sunlit top plane and shaded front face."""
    n = mc.ramp_len(mat)
    tt = min(n - 1, top_t)
    ft = max(1, tt - 2)
    for dy in range(top_h):
        for dx in range(w):
            if (dy == 0 or dy == top_h - 1) and (dx == 0 or dx == w - 1) and w >= 4:
                continue
            tone = tt + (1 if (dy == top_h - 1 and 0 < dx < w - 1) else 0)
            if dx == w - 1:
                tone = tt - 1
            mc.P(x + dx, y + dy, mat, max(1, min(n - 1, tone)))
    for dy in range(front_h):
        for dx in range(w):
            if dy == front_h - 1 and (dx == 0 or dx == w - 1) and w >= 4:
                continue
            tone = ft if dx < w - 1 else max(0, ft - 1)
            if dy == front_h - 1:
                tone = max(0, ft - 2)
            mc.P(x + dx, y + top_h + dy, mat, tone)
    if warm_inner is not None:
        mc.HL(x + 1, y, max(1, w - 2), warm_inner, 3)


def build_tripod_kettle(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32: 3/4 wooden tripod suspending a dark steel stew pot over a glowing stone campfire ring."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Grounded contact shadows for fire ring & tripod feet
    mc.foot_shadow(7, 28, 18, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(1, 28, 4, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(27, 28, 4, h=2, mat="oak_foliage", t=0)

    # 2. Back half of 3/4 stone campfire ring + rear tripod pole
    draw_cobble_34(mc, 10, 19, 5, 2, 2, top_t=3)
    draw_cobble_34(mc, 17, 19, 5, 2, 2, top_t=3)
    draw_cobble_34(mc, 7, 21, 4, 2, 2, top_t=3)
    draw_cobble_34(mc, 21, 21, 4, 2, 2, top_t=2)
    draw_timber_pole(mc, 16, 4, 17, 20, mat="red_cedar", thick=2)

    # 3. Charred hearth bed, crossed split firewood & stepped 2-3px campfire flames
    mc.R(9, 22, 14, 5, "red_cedar", 0)
    mc.R(10, 23, 12, 3, "maple_crimson", 2)
    draw_timber_pole(mc, 10, 25, 21, 22, mat="oak_bark", thick=2)
    draw_timber_pole(mc, 11, 22, 22, 25, mat="red_cedar", thick=2, warm_side=1)
    mc.R(12, 23, 8, 3, "maple_crimson", 4)
    mc.R(13, 21, 6, 4, "autumn_amber", 4)
    mc.R(14, 20, 4, 4, "ginkgo_gold", 4)
    mc.R(15, 20, 2, 3, "fungi_berry", 5)
    mc.R(12, 21, 2, 2, "autumn_amber", 5)
    mc.R(18, 21, 2, 2, "ginkgo_gold", 5)

    # 4. Foreground 3/4 fieldstone ring (sunlit 3/4 top planes + dark shaded front faces)
    draw_cobble_34(mc, 6, 23, 5, 2, 3, top_t=3)
    draw_cobble_34(mc, 21, 23, 5, 2, 3, top_t=2)
    draw_cobble_34(mc, 9, 25, 5, 2, 3, top_t=3, warm_inner="autumn_amber")
    draw_cobble_34(mc, 14, 26, 4, 2, 3, top_t=3, warm_inner="autumn_amber")
    draw_cobble_34(mc, 18, 25, 5, 2, 3, top_t=2, warm_inner="maple_crimson")

    # 5. Suspended dark steel stew pot (compact X=10..21, Y=12..19 with clean air gap inside tripod)
    mc.R(15, 6, 2, 4, "slate_stone", 2)
    mc.VL(15, 6, 4, "slate_stone", 3)
    mc.HL(12, 10, 8, "slate_stone", 2)
    mc.VL(11, 11, 2, "slate_stone", 2)
    mc.VL(20, 11, 2, "slate_stone", 1)

    for py in range(13, 20):
        inset = 1 if py in (13, 19) else 0
        x0, x1 = 10 + inset, 21 - inset
        for px in range(x0, x1 + 1):
            rel = (px - x0) / max(1.0, float(x1 - x0))
            if px == x0 or px == x1:
                mc.P(px, py, "slate_stone", 0)
            elif py == 19:
                mc.P(px, py, "maple_crimson" if rel > 0.55 else "autumn_amber", 3)
            elif py == 18 and 12 <= px <= 19:
                mc.P(px, py, "terracotta", 2 if rel > 0.5 else 3)
            else:
                t = 2 if (rel < 0.34 and py < 17) else (1 if rel < 0.72 else 0)
                mc.P(px, py, "slate_stone", t)

    # 3/4 Open dark-steel rim & bubbling golden stew surface (35%+ visible top plane)
    mc.HL(11, 12, 10, "slate_stone", 1)
    mc.R(11, 13, 10, 2, "autumn_amber", 4)
    mc.R(12, 13, 5, 2, "ginkgo_gold", 4)
    mc.R(14, 13, 2, 2, "ginkgo_gold", 5)
    mc.R(17, 13, 2, 2, "moss_olive", 4)
    mc.HL(11, 15, 10, "slate_stone", 2)
    mc.HL(12, 15, 5, "slate_stone", 3)

    # 6. Wide-stance front-left & front-right 3/4 wooden tripod poles + hemp rope apex lashing
    draw_timber_pole(mc, 15, 3, 2, 28, mat="oak_bark", thick=3)
    draw_timber_pole(mc, 17, 3, 29, 28, mat="oak_bark", thick=3)
    draw_timber_pole(mc, 14, 1, 18, 5, mat="oak_bark", thick=2)
    draw_timber_pole(mc, 18, 1, 14, 5, mat="red_cedar", thick=2)
    mc.R(14, 3, 4, 3, "birch_cream", 4)
    mc.HL(14, 3, 4, "birch_cream", 5)
    mc.HL(14, 5, 4, "birch_cream", 2)

    return mc


def build_bivouac_lean_to(ramps: PaletteRamps) -> MaterialCanvas:
    """48x32: Small 3/4 rustic lean-to shelter built from lashed poles & layered pine-bough/straw thatch."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Grounded organic camp shadows
    mc.foot_shadow(7, 27, 23, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(25, 22, 17, h=2, mat="oak_foliage", t=0)

    # 2. Shaded shelter cavity, back Y-post, dry straw floor & hunter's rolled crimson/cream bedroll
    draw_timber_pole(mc, 21, 5, 21, 20, mat="red_cedar", thick=3)
    mc.poly([(9, 11), (21, 5), (27, 20), (26, 27), (9, 26)], lambda x, y: ("red_cedar", 0 if y < 19 else 1))
    mc.poly([(10, 23), (22, 18), (26, 25), (12, 27)], lambda x, y: tex_cluster(x, y, "birch_cream", 2, s=5, scale=3, amt=0.35))
    mc.box3(13, 20, 10, 3, 3, "maple_crimson", tt=4, ft=2, seed=7)
    mc.R(12, 20, 3, 5, "birch_cream", 4)
    mc.VL(12, 20, 5, "birch_cream", 5)
    mc.HL(12, 24, 3, "birch_cream", 2)

    # 3. Sloping 3/4 lean-to roof plane: ridge (9,10)->(22,4) down-right to ground eave (27,27)->(41,20)
    roof_quad = [(9, 10), (22, 4), (41, 20), (27, 27)]

    def shade_straw(x: int, y: int) -> tuple[str, int]:
        bundle = ((x - y) // 3) % 3
        rel_down = (x + y - 19) / 30.0
        base_t = 5 if rel_down < 0.30 else (4 if rel_down < 0.62 else 3)
        if bundle == 2:
            base_t -= 1
        mat = "birch_cream" if (bundle != 1 or rel_down < 0.45) else "ginkgo_gold"
        return (mat, max(1, min(mc.ramp_len(mat) - 1, base_t)))

    mc.poly(roof_quad, shade_straw)

    # Protruding lashed rafter pole tips along ridge & lower-right ground eave
    for u in (0.10, 0.38, 0.66, 0.92):
        rx0, ry0 = int(round(9 + 13 * u)), int(round(10 - 6 * u))
        rx1, ry1 = int(round(27 + 14 * u)), int(round(27 - 7 * u))
        draw_timber_pole(mc, rx0 - 1, ry0 - 1, rx0 + 2, ry0 + 2, mat="oak_bark", thick=2)
        draw_timber_pole(mc, rx1 - 2, ry1 - 2, rx1 + 2, ry1 + 2, mat="oak_bark", thick=2)

    # 4. Layered serrated 3/4 pine-bough shingle courses aligned strictly along roof slope (zero stray floating tufts!)
    for row_idx, (s_slope, hi_t, lo_t) in enumerate([(0.60, 4, 2), (0.34, 5, 3), (0.10, 6, 4)]):
        bx0, by0 = 9 + 18 * s_slope, 10 + 17 * s_slope
        for k in range(6):
            v = (k + 0.4) / 6.0
            cx = int(round(bx0 + 13.5 * v))
            cy = int(round(by0 - 6.5 * v)) + ((k + row_idx) % 2)
            mc.R(cx - 1, cy + 1, 4, 2, "pine_teal", max(1, lo_t - 1))
            paint_tuft(mc, cx, cy, 5, 3, "pine_teal", lo_t if k >= 4 else hi_t - 1, shape=k + row_idx)
            paint_tuft(mc, cx - 1, cy - 1, 3, 2, "moss_olive" if (row_idx == 1 and k % 2 == 0) else "pine_teal", min(5 if (row_idx == 1 and k % 2 == 0) else 6, hi_t), shape=k)

    # 5. Exposed front-left framing: sturdy Y-fork upright post, ridgepole, front rafter & hemp lashings
    draw_timber_pole(mc, 8, 11, 22, 4, mat="oak_bark", thick=2)
    draw_timber_pole(mc, 9, 10, 27, 27, mat="oak_bark", thick=3)
    draw_timber_pole(mc, 9, 10, 9, 27, mat="oak_bark", thick=3)
    mc.R(7, 9, 2, 2, "oak_bark", 4)
    mc.R(8, 10, 4, 3, "birch_cream", 4)
    mc.HL(8, 10, 4, "birch_cream", 6)
    mc.HL(8, 12, 4, "birch_cream", 2)
    mc.R(21, 4, 3, 2, "birch_cream", 5)

    # 6. Anchor cobble + fern spray on right, firewood sticks on left
    draw_cobble_34(mc, 39, 20, 5, 2, 2, top_t=3)
    paint_fern_spray(mc, 36, 24, mat="lush_green", bright=5)
    draw_timber_pole(mc, 4, 26, 8, 28, mat="red_cedar", thick=2)
    draw_timber_pole(mc, 5, 25, 9, 27, mat="oak_bark", thick=2)

    return mc


def draw_spoked_wheel_34(mc: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, broken_sector: bool = False, fill_bg: bool = False) -> None:
    """Sculpt a 3/4 foreshortened wooden spoked cartwheel with iron tire & lit top wood plane."""
    if fill_bg:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if broken_sector and dx >= 2 and dy <= -1:
                    continue
                if (dx / max(1.0, float(rx))) ** 2 + (dy / max(1.0, float(ry))) ** 2 <= 0.85:
                    mc.P(cx + dx, cy + dy, "oak_foliage", 0)
    if not broken_sector:
        mc.HL(cx - rx + 2, cy, rx * 2 - 3, "oak_bark", 2)
        mc.line(cx - rx + 2, cy + ry - 2, cx + rx - 2, cy - ry + 2, "oak_bark", 2)
    else:
        mc.HL(cx - rx + 2, cy, rx - 1, "oak_bark", 3)
        mc.HL(cx + 1, cy + 1, rx - 2, "oak_bark", 2)
    mc.VL(cx, cy - ry + 1, ry * 2 - 1, "oak_bark", 3)
    mc.line(cx - rx + 2, cy - ry + 2, cx + rx - 2, cy + ry - 2, "oak_bark", 2)
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx - 1, rx + 2):
            if broken_sector and dx >= 2 and dy <= -1:
                continue
            d = (dx / max(1.0, float(rx))) ** 2 + (dy / max(1.0, float(ry))) ** 2
            if 0.52 <= d <= 1.18:
                if d >= 0.92:
                    mc.P(cx + dx, cy + dy, "slate_stone", 3 if (dx < 0 and dy < 0) else (2 if dy < 0 else 0))
                else:
                    mc.P(cx + dx, cy + dy, "oak_bark", 4 if dy < 0 and dx <= 1 else (3 if dy <= 0 else 1))
    mc.R(cx - 2, cy - 1, 4, 3, "red_cedar", 3)
    mc.HL(cx - 2, cy - 1, 4, "oak_bark", 4)
    mc.R(cx - 1, cy, 2, 2, "slate_stone", 3)


def build_broken_wood_cart(ramps: PaletteRamps) -> MaterialCanvas:
    """48x32: Abandoned 3/4 wooden handcart wreck with one spoked wheel tilted off, overgrown by ferns & flowers."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Grounded contact shadow beneath cart wreck, shafts & fallen wheel
    mc.foot_shadow(5, 25, 38, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(20, 27, 16, h=2, mat="oak_foliage", t=0)

    # 2. Rear-right upright wheel + two rustic left pull-shafts staggered in 3/4 Y-depth
    draw_spoked_wheel_34(mc, 37, 17, 5, 6, broken_sector=False)
    draw_timber_pole(mc, 15, 14, 3, 19, mat="red_cedar", thick=2)
    draw_timber_pole(mc, 14, 19, 4, 25, mat="oak_bark", thick=3)

    # 3. Tilted 3/4 wooden cart bed (sunlit back rail + wide visible 3/4 plank floor + right tailboard)
    draw_timber_pole(mc, 15, 9, 37, 7, mat="oak_bark", thick=3)
    mc.poly([(15, 10), (37, 8), (37, 13), (15, 15)], lambda x, y: ("red_cedar", 2 if (x // 3) % 2 == 0 else 1))

    def shade_cart_bed(x: int, y: int) -> tuple[str, int]:
        plank = (y - (37 - x) // 8) % 3
        if plank == 0:
            return ("red_cedar", 1)
        t = (3 if x < 27 else 2) + (1 if (x // 4 + y // 2) % 3 == 0 else 0)
        return ("oak_bark", min(4, t))

    mc.poly([(14, 14), (37, 12), (35, 18), (12, 20)], shade_cart_bed)
    mc.poly([(35, 11), (38, 8), (38, 17), (35, 21)], lambda x, y: ("red_cedar", 2 if y < 15 else 1))
    mc.VL(35, 11, 10, "oak_bark", 3)

    # 4. Lush ferns, moss & 2x2 wildflower clusters bursting up through cracked floorboards
    paint_fern_spray(mc, 23, 12, mat="lush_green", bright=6)
    paint_tuft(mc, 18, 12, 5, 3, "moss_olive", 4, shape=1)
    paint_tuft(mc, 19, 11, 4, 2, "moss_olive", 5, shape=2)
    mc.R(22, 9, 2, 2, "cherry_pink", 5)
    mc.R(26, 11, 2, 2, "ginkgo_gold", 5)

    # 5. Front-facing 3/4 slatted plank wall with splintered V-notch break
    for py in range(16, 24):
        for px in range(12, 36):
            local_y = py - (17 - (px - 12) // 10)
            if local_y < 0 or local_y > 6 or (21 <= px <= 24 and local_y <= (2 - abs(px - 22))):
                continue
            if local_y == 0:
                mc.P(px, py, "oak_bark", 4 if px < 28 else 3)
            elif local_y == 3:
                mc.P(px, py, "red_cedar", 0)
            elif local_y == 6:
                mc.P(px, py, "oak_bark", 0)
            else:
                mc.P(px, py, "oak_bark", 2 if px < 26 else 1)

    mc.post(12, 15, 24, "oak_bark", w=2, t=3)
    mc.post(34, 13, 22, "red_cedar", w=2, t=3)
    mc.R(12, 18, 2, 2, "slate_stone", 2)
    mc.R(34, 16, 2, 2, "slate_stone", 2)
    paint_tuft(mc, 15, 16, 5, 3, "moss_olive", 3, shape=0)
    paint_tuft(mc, 14, 15, 4, 2, "moss_olive", 5, shape=2)

    # 6. Detached broken spoked wheel tilted flat in 3/4 foreground + reclaiming ferns & flowers
    draw_spoked_wheel_34(mc, 27, 24, 7, 4, broken_sector=True, fill_bg=True)
    paint_fern_spray(mc, 9, 24, mat="oak_foliage", bright=5)
    paint_fern_spray(mc, 39, 23, mat="lush_green", flip=True, bright=5)
    mc.R(8, 22, 2, 2, "ginkgo_gold", 5)
    mc.R(40, 21, 2, 2, "cherry_pink", 4)
    mc.R(41, 20, 2, 2, "cherry_pink", 5)

    return mc


def build_trail_lantern_post(ramps: PaletteRamps) -> MaterialCanvas:
    """16x48: 3/4 curved rustic timber post with a hanging warm-amber iron lantern."""
    mc = MaterialCanvas(16, 48, ramps)

    # 1. Grounded contact shadow at base
    mc.foot_shadow(2, 45, 12, h=2, mat="oak_foliage", t=0)

    # 2. Vertical 3/4 cylindrical timber post (X=3..7, Y=9..44, lit 45-deg top-left + warm lantern bounce)
    for py in range(9, 45):
        x0 = 4 if py < 13 else 3
        for dx in range(5):
            px = x0 + dx
            grain = ((py // 5) + dx) % 3
            t = 4 if dx == 0 else ((4 if grain == 0 else 3) if dx == 1 else ((2 if grain != 2 else 3) if dx == 2 else (1 if dx == 3 else 0)))
            if 16 <= py <= 25 and dx >= 3:
                mc.P(px, py, "autumn_amber" if dx == 4 else "oak_bark", 3 if dx == 4 else 4)
            else:
                mc.P(px, py, "oak_bark", t)

    mc.R(2, 28, 2, 2, "oak_bark", 3)
    mc.P(2, 28, "oak_bark", 4)

    # 3. Diagonal knee brace + arched 3/4 top crook arm + sunlit moss cap & rope lashing
    draw_timber_pole(mc, 6, 16, 10, 9, mat="red_cedar", thick=2)
    draw_timber_pole(mc, 5, 10, 8, 7, mat="oak_bark", thick=3)
    draw_timber_pole(mc, 8, 7, 13, 8, mat="oak_bark", thick=3)
    paint_tuft(mc, 7, 6, 5, 2, "moss_olive", 4, shape=1)
    mc.HL(6, 5, 4, "moss_olive", 5)
    mc.R(10, 7, 2, 3, "birch_cream", 4)
    mc.P(10, 7, "birch_cream", 6)

    # 4. Hanging warm-amber wrought-iron trail lantern (X=8..14, Y=10..26 — clean 1px right margin!)
    mc.R(11, 10, 2, 4, "slate_stone", 2)
    mc.P(11, 11, "slate_stone", 4)
    mc.HL(10, 14, 3, "slate_stone", 4)
    mc.HL(9, 15, 5, "slate_stone", 3)
    mc.P(13, 15, "slate_stone", 1)
    mc.HL(8, 16, 7, "slate_stone", 2)
    mc.HL(8, 16, 4, "slate_stone", 4)
    mc.P(14, 16, "slate_stone", 0)

    mc.R(9, 17, 5, 6, "autumn_amber", 3)
    mc.R(10, 17, 3, 6, "autumn_amber", 5)
    mc.R(10, 18, 3, 4, "ginkgo_gold", 5)
    mc.R(11, 19, 2, 2, "fungi_berry", 5)
    mc.VL(9, 17, 6, "slate_stone", 1)
    mc.VL(13, 17, 6, "slate_stone", 0)

    mc.HL(8, 23, 7, "slate_stone", 3)
    mc.P(13, 23, "slate_stone", 1)
    mc.P(14, 23, "slate_stone", 0)
    mc.HL(9, 24, 5, "slate_stone", 1)
    mc.R(10, 25, 2, 2, "slate_stone", 0)

    # 5. Base grounding: 3/4 fieldstone cairn collar + lush fern tuft + warm flower accent
    draw_cobble_34(mc, 1, 40, 5, 2, 3, top_t=3)
    draw_cobble_34(mc, 5, 41, 6, 2, 3, top_t=3)
    paint_tuft(mc, 11, 41, 5, 3, "lush_green", 3, shape=0)
    paint_tuft(mc, 11, 39, 4, 3, "lush_green", 5, shape=2)
    mc.R(12, 38, 2, 2, "ginkgo_gold", 5)

    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-craft-tripod-kettle": build_tripod_kettle(ramps),
        "bd-eco-craft-bivouac-lean-to": build_bivouac_lean_to(ramps),
        "bd-eco-craft-broken-wood-cart": build_broken_wood_cart(ramps),
        "bd-eco-craft-trail-lantern-post": build_trail_lantern_post(ramps),
    }
    for slug, canvas in targets.items():
        out_path = OUT_DIR / f"{slug}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
