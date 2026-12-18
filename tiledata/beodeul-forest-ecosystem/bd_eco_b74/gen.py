#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b74 (4 sprites, 48x32).

OPRN v5 + Derek Yu v3.1 craft mode (<= 520 lines):
- Locked 115-color Beodeul v2 master palette (zero #000000, binary alpha).
- True 3/4 top planes (30-45% visible top surfaces) & Y-depth staggering.
- Stepped 2-5px tuft clusters, cylindrical 45-deg top-left bark, selective outlining.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b74/pieces"


def paint_tuft(mc: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 0) -> None:
    """Paint a crisp 2-5px stepped leaf/moss/straw tuft shelf (zero smooth circles, zero 1px noise)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 3 and h >= 2:
                if dy == 0 and dx == 0 and notch % 2 == 0:
                    continue
                if dy == 0 and dx == w - 1 and notch % 3 == 1:
                    continue
                if dy == h - 1 and dx == w - 1 and h >= 3:
                    continue
            mc.P(x + dx, y + dy, mat, t)


def apply_selout(mc: MaterialCanvas) -> None:
    """Derek Yu selective outlining: shade right/bottom silhouette rims; keep top-left sunlit edges bright."""
    snap = [[mc.get(x, y) for x in range(mc.w)] for y in range(mc.h)]
    for y in range(mc.h):
        for x in range(mc.w):
            cur = snap[y][x]
            if cur is None:
                continue
            mat, t = cur
            n = mc.ramp_len(mat)
            up_empty = y == 0 or snap[y - 1][x] is None
            lf_empty = x == 0 or snap[y][x - 1] is None
            dn_empty = y == mc.h - 1 or snap[y + 1][x] is None
            rt_empty = x == mc.w - 1 or snap[y][x + 1] is None
            if dn_empty and not up_empty:
                mc.P(x, y, mat, 0 if n <= 6 else 1)
            elif rt_empty and not lf_empty and not up_empty:
                mc.P(x, y, mat, min(t, 1 if n >= 6 else 0))


def ground_shadow_span(mc: MaterialCanvas, x0: int, x1: int, y: int, mat: str = "oak_foliage") -> None:
    """Grounded 2px dark forest-floor contact shadow directly under solid props."""
    for dy in range(2):
        pad = dy
        for px in range(x0 + pad, x1 - pad + 1):
            py = y + dy
            if 0 <= px < mc.w and 0 <= py < mc.h and not mc.on(px, py):
                mc.P(px, py, mat, 0)


def draw_crosscut_saw_log(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-craft-crosscut-saw-log (48x32): 3/4 felled oak trunk on chocks, 2-man crosscut saw & sawdust."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Grounded wooden wedge chocks firmly seated on y=28 (zero floating gap)
    for cx, y0 in ((12, 23), (35, 24)):
        h = 29 - y0
        mc.R(cx - 4, y0, 8, h, "red_cedar", 3)
        mc.R(cx - 4, y0, 4, 2, "red_cedar", 5)
        mc.R(cx + 1, y0 + 1, 3, h - 1, "red_cedar", 1)
        mc.HL(cx - 5, 28, 10, "red_cedar", 1)

    # 2. Thick 3/4 horizontal felled oak trunk (x=6..43, broad sunlit 3/4 upper bark plane)
    for x in range(6, 44):
        sy = 1 if x >= 27 else 0
        y_top, y_bot = 11 + sy, 23 + sy
        for y in range(y_top, y_bot + 1):
            if x in (23, 24) and y <= 18:
                mc.P(x, y, "birch_cream", 5 if y < 15 else 3)
                continue
            rel = (y - y_top) / float(y_bot - y_top)
            ridge = ((x // 4) + (y // 2)) % 3
            if rel < 0.18:
                t = 4 if ridge != 2 else 3
            elif rel < 0.44:
                t = 4 if ridge == 0 else 3
            elif rel < 0.70:
                t = 2 if ridge != 0 else 3
            elif rel < 0.86:
                t = 1
            else:
                t = 0
            if ((x + 2) // 4) % 3 == 1 and y in (y_top + 4, y_top + 8) and x not in (22, 25):
                t = max(0, t - 1)
            mc.P(x, y, "oak_bark", t)
        if x == 43:
            mc.P(43, y_top, None)
            mc.P(43, y_bot, None)
            mc.VL(43, y_top + 1, y_bot - y_top - 1, "oak_bark", 0)

    # 3. Foreshortened 3/4 oval cut end-grain cross-section on left end (heartwood rings)
    for y in range(11, 24):
        for x in range(3, 11):
            dx, dy = (x - 6.5) / 3.4, (y - 17.0) / 6.2
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d > 0.74:
                    mc.P(x, y, "oak_bark", 4 if (dx < 0 and dy < 0.1) else (2 if dy < 0.3 else 0))
                elif d > 0.38:
                    mc.P(x, y, "birch_cream", 5 if (dx <= 0 and dy <= 0) else 4)
                elif d > 0.12:
                    mc.P(x, y, "ginkgo_gold", 3 if dx > 0 else 4)
                else:
                    mc.P(x, y, "oak_bark", 2)

    # Stepped 2-5px moss tuft on upper-right bark cylinder
    paint_tuft(mc, 34, 10, 5, 3, "oak_foliage", 5, notch=0)
    paint_tuft(mc, 37, 11, 5, 3, "oak_foliage", 4, notch=1)
    paint_tuft(mc, 35, 12, 6, 2, "oak_foliage", 3, notch=2)
    paint_tuft(mc, 38, 13, 4, 2, "oak_foliage", 2, notch=1)

    # 4. Golden sawdust mound & chunky wood chips seated firmly on y=24..28
    for sx, sy, sw, sh, smat, st in (
        (16, 26, 15, 3, "ginkgo_gold", 2),
        (17, 25, 13, 3, "birch_cream", 3),
        (19, 24, 9, 3, "birch_cream", 4),
        (20, 23, 6, 2, "birch_cream", 5),
        (22, 22, 3, 2, "birch_cream", 6),
    ):
        paint_tuft(mc, sx, sy, sw, sh, smat, st, notch=sx)
    mc.R(14, 27, 2, 2, "birch_cream", 4)
    mc.R(31, 27, 2, 2, "ginkgo_gold", 3)

    # 5. Two-man forged steel crosscut saw embedded mid-cut in 3/4 diagonal perspective
    for sx in range(16, 33):
        u = (sx - 16) / 16.0
        top_y = int(round(8 + u * 9.5))
        belly_h = 5 if 19 <= sx <= 29 else 4
        for dy in range(belly_h):
            py = top_y + dy
            if 20 <= sx <= 23 and py >= 16:
                continue
            if dy == 0:
                mc.P(sx, py, "slate_stone", 5)
            elif dy == belly_h - 1:
                if (sx // 2) % 2 == 0 or (22 <= sx <= 25):
                    mc.P(sx, py, "slate_stone", 2)
            elif dy == 1:
                mc.P(sx, py, "spring_water" if sx in (18, 19, 26, 27) else "slate_stone", 5 if sx < 26 else 4)
            else:
                mc.P(sx, py, "slate_stone", 3)

    # Upright turned wooden handles at back-left (x=14..16) and front-right (x=32..34)
    mc.R(14, 3, 3, 6, "autumn_amber", 4)
    mc.VL(14, 3, 6, "autumn_amber", 5)
    mc.VL(16, 4, 5, "autumn_amber", 2)
    mc.R(15, 8, 2, 2, "slate_stone", 2)

    mc.R(32, 13, 3, 7, "autumn_amber", 4)
    mc.VL(32, 13, 7, "autumn_amber", 5)
    mc.HL(32, 13, 2, "autumn_amber", 5)
    mc.VL(34, 14, 6, "autumn_amber", 1)
    mc.R(31, 18, 2, 3, "slate_stone", 2)

    apply_selout(mc)
    ground_shadow_span(mc, 6, 42, 29, "oak_foliage")
    return mc


def draw_split_log_end(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, variant: int) -> None:
    """Draw a chunky 4x4 or 5x4 split golden-tan end-grain firewood face with bark rind."""
    mat_face = "birch_cream" if variant % 2 == 0 else "ginkgo_gold"
    hi = 5 if mat_face == "birch_cream" else 4
    mid = 4 if mat_face == "birch_cream" else 3
    for dy in range(h):
        for dx in range(w):
            px, py = cx + dx, cy + dy
            if dy == 0 and (dx == 0 or dx == w - 1) and variant % 3 != 1:
                mc.P(px, py, "oak_bark", 1)
            elif dy == h - 1:
                mc.P(px, py, "oak_bark", 0 if dx >= w // 2 else 1)
            elif dx == w - 1:
                mc.P(px, py, "oak_bark", 1)
            elif dy == 0 or (dy == 1 and dx <= w // 2):
                mc.P(px, py, mat_face, hi)
            elif dx == w // 2 and dy == h // 2:
                mc.P(px, py, "autumn_amber", 3)
            else:
                mc.P(px, py, mat_face, mid)


def draw_firewood_stack(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-craft-firewood-stack (48x32): True 3/4 oblique split firewood stack topped with bark slabs & moss."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Grounded 3/4 timber skid rails (front & receding left skid)
    mc.box3(10, 26, 33, 2, 2, "oak_bark", tt=3, ft=1, grain=False)
    mc.poly([(4, 22), (11, 26), (11, 28), (4, 24)], lambda x, y: ("oak_bark", 2 if y < 25 else 0))

    # 2. Receding 3/4 cylindrical bark sides of stacked logs along the left flank (x=4..15, y=10..26)
    for tier, (x0, y0, x1, y1) in enumerate(((4, 19, 11, 23), (6, 15, 13, 19), (9, 11, 16, 15))):
        for step in range(8):
            lx = x0 + (x1 - x0) * step // 7
            ly = y0 + (y1 - y0) * step // 7
            mc.R(lx, ly, 3, 4, "oak_bark", 3 if tier % 2 == 0 else 2)
            mc.HL(lx, ly, 3, "oak_bark", 4)
            mc.HL(lx, ly + 3, 3, "oak_bark", 1)

    # Dark interior stack cavity behind end-grain faces (seals any 1px gap between side logs & front stack)
    mc.poly([(10, 12), (40, 12), (42, 22), (42, 27), (9, 27), (9, 15)], lambda x, y: ("oak_bark", 0))

    # 3. Staggered pyramid/trapezoid rows of split golden-tan end-grain firewood logs (x=11..42, y=12..27)
    for i, lx in enumerate((11, 16, 21, 27, 32, 37)):
        draw_split_log_end(mc, lx, 23, 5, 4, i)
    for i, lx in enumerate((13, 18, 24, 29, 35)):
        draw_split_log_end(mc, lx, 19, 5, 4, i + 2)
    for i, lx in enumerate((16, 21, 27, 32)):
        draw_split_log_end(mc, lx, 15, 5, 4, i + 1)

    # Diagonal wooden brace stakes holding both ends of the firewood row
    for k in range(16):
        mc.R(9 + k // 5, 13 + k, 2, 1, "red_cedar", 5 if k < 9 else 3)
        mc.R(41 - k // 6, 13 + k, 2, 1, "red_cedar", 3 if k < 9 else 1)

    # 4. Broad 3/4 Overlapping Bark-Slab Rain Roof Plane (38% visible top plane receding up-left!)
    # Front eaves line: x=14..41 at y=14; Back ridge line: x=7..34 at y=6 (8px deep 3/4 top surface!)
    for dy in range(9):
        shx = (8 - dy) * 7 // 8
        y = 6 + dy
        x_start = 7 + shx
        for dx in range(28):
            px = x_start + dx
            slab_idx = dx // 7
            is_seam = dx in (7, 14, 21)
            if dy == 8:
                mc.P(px, y, "oak_bark", 1 if dx < 20 else 0)  # thick bark front overhang rim
                if mc.on(px, y + 1):
                    mc.shift(px, y + 1, -1)
            elif dy == 7:
                mc.P(px, y, "red_cedar", 6 if not is_seam else 3)  # sunlit 1px front bevel
            elif is_seam:
                mc.P(px, y, "oak_bark", 1)  # overlapping bark slab seam
            else:
                base_t = 5 if (dy <= 4 and slab_idx % 2 == 0) else 4
                if dx > 20:
                    base_t -= 1
                _, ct = tex_cluster(px, y, "red_cedar", base_t, s=23 + slab_idx, scale=3, amt=0.28)
                mc.P(px, y, "red_cedar", max(2, min(6, ct)))

    # 5. Stepped 2-5px woodland moss tuft perched on upper-left bark slabs (zero radial blobs)
    paint_tuft(mc, 14, 5, 5, 3, "moss_olive", 5, notch=0)
    paint_tuft(mc, 18, 6, 5, 3, "oak_foliage", 5, notch=1)
    paint_tuft(mc, 12, 7, 6, 3, "oak_foliage", 4, notch=2)
    paint_tuft(mc, 17, 8, 6, 2, "moss_olive", 4, notch=0)
    paint_tuft(mc, 14, 9, 6, 2, "oak_foliage", 2, notch=1)

    apply_selout(mc)
    ground_shadow_span(mc, 5, 11, 25, "oak_foliage")
    ground_shadow_span(mc, 9, 43, 28, "oak_foliage")
    return mc


def draw_single_log_hive(
    mc: MaterialCanvas, cx: int, top_y: int, bot_y: int, rx: int, wood_mat: str, cap_kind: str, drip: int
) -> None:
    """Sculpt one 3/4 upright hollowed-log beehive with straw/stone lid, bee slot & honey drip."""
    nw = mc.ramp_len(wood_mat)
    for y in range(top_y + 3, bot_y + 1):
        arch = 1 if y == bot_y else 0
        for dx in range(-rx + arch, rx - arch + 1):
            px = cx + dx
            rel = (dx + rx) / float(max(1, 2 * rx))
            rib = ((y // 3) + ((dx + rx) // 2) + drip) % 3
            t = (nw - 1) if rel < 0.24 else ((nw - 2 if rib != 2 else nw - 3) if rel < 0.56 else (max(1, nw - 3) if rel < 0.80 else 0))
            if y <= top_y + 4:
                t = max(0, t - 1)
            mc.P(px, y, wood_mat, t)

    slot_y = bot_y - 3
    mc.R(cx - 2, slot_y, 4, 2, "oak_bark", 0)
    mc.HL(cx - 2, slot_y + 2, 4, "birch_cream", 4)

    if cap_kind == "stone":
        srx = rx + 2
        for dy in range(-2, 4):
            trim = 2 if dy == -2 else (1 if dy == 3 else 0)
            for dx in range(-srx + trim, srx - trim + 1):
                px, py = cx + dx, top_y + 1 + dy
                if dy == 3:
                    mc.P(px, py, "slate_stone", 1 if dx > 0 else 2)
                elif dy == 2:
                    mc.P(px, py, "slate_stone", 5 if dx < 2 else 3)
                else:
                    _, ct = tex_cluster(px, py, "slate_stone", 5 if (dx <= 1 and dy <= 0) else 4, s=17, scale=3)
                    mc.P(px, py, "slate_stone", max(3, min(5, ct)))
        paint_tuft(mc, cx - srx + 1, top_y, 3, 2, "moss_olive", 4, notch=1)
    else:
        for lrx, oy, lh, base_t in ((rx + 2, 2, 2, 3), (rx + 1, 0, 3, 4), (rx - 1, -2, 3, 5)):
            for dy in range(lh):
                for dx in range(-lrx, lrx + 1):
                    if dy == 0 and abs(dx) == lrx:
                        continue
                    rib = (dx + rx) % 3
                    tone = base_t + (1 if dx < -1 and dy == 0 else (0 if dx <= 2 else -1))
                    if dy == lh - 1 and oy == 2:
                        tone = 2 if rib == 0 else 3
                    mc.P(cx + dx, top_y + oy + dy, "ginkgo_gold", max(1, min(5, tone)))
        mc.R(cx - 2, top_y - 3, 5, 2, "slate_stone", 4)
        mc.HL(cx - 2, top_y - 3, 3, "slate_stone", 5)
        mc.HL(cx - 2, top_y - 1, 5, "slate_stone", 2)

    # Varied golden honey drip per hive
    if drip == 1:
        mc.R(cx + 1, top_y + 4, 2, 3, "ginkgo_gold", 5)
        mc.R(cx - 1, slot_y + 2, 2, 2, "ginkgo_gold", 4)
    elif drip == 2:
        mc.R(cx - 2, top_y + 4, 3, 2, "ginkgo_gold", 5)
        mc.R(cx - 1, top_y + 6, 2, 3, "autumn_amber", 4)
    else:
        mc.R(cx - 3, top_y + 4, 4, 3, "ginkgo_gold", 5)
        mc.P(cx - 3, top_y + 4, "birch_cream", 6)
        mc.R(cx - 2, top_y + 7, 2, 4, "autumn_amber", 4)
        mc.R(cx - 1, slot_y + 2, 3, 2, "ginkgo_gold", 5)


def draw_log_apiary_trio(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-craft-log-apiary-trio (48x32): Y-staggered trio of 3/4 upright log beehives on timber stand."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Grounded slate support blocks & two-tier 3/4 timber plank bench (shaded under-bench recess, zero gap)
    mc.R(6, 25, 17, 2, "oak_foliage", 0)
    mc.R(5, 25, 7, 2, "slate_stone", 3)
    mc.R(17, 25, 6, 2, "slate_stone", 2)
    mc.box3(3, 19, 29, 5, 2, "red_cedar", tt=5, ft=2, seed=7)

    mc.R(25, 28, 18, 2, "oak_foliage", 0)
    mc.R(25, 28, 6, 2, "slate_stone", 3)
    mc.R(37, 28, 6, 2, "slate_stone", 2)
    mc.box3(23, 22, 22, 5, 2, "red_cedar", tt=5, ft=2, seed=13)

    # 2. Y-depth staggered trio (back-center bot_y=20 -> mid-left bot_y=22 -> front-right bot_y=25)
    draw_single_log_hive(mc, 21, 5, 20, 5, "oak_bark", "straw", drip=2)
    mc.HL(16, 21, 11, "red_cedar", 2)

    draw_single_log_hive(mc, 10, 8, 22, 5, "red_cedar", "stone", drip=1)
    mc.HL(5, 23, 11, "red_cedar", 2)

    draw_single_log_hive(mc, 33, 9, 25, 5, "oak_bark", "straw", drip=3)
    mc.HL(28, 26, 11, "red_cedar", 2)

    # Dripped golden honey puddle + small terracotta honey pot on foreground plank corner
    mc.R(30, 25, 4, 2, "ginkgo_gold", 4)
    mc.HL(30, 25, 2, "ginkgo_gold", 5)
    mc.cyl3(42, 21, 2, 1, 4, "terracotta", top_t=4, seed=9)
    mc.R(41, 20, 3, 2, "ginkgo_gold", 5)

    apply_selout(mc)
    ground_shadow_span(mc, 4, 23, 27, "oak_foliage")
    ground_shadow_span(mc, 23, 44, 30, "oak_foliage")
    return mc


def draw_herb_drying_rack(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-craft-herb-drying-rack (48x32): 3/4 A-frame timber rack with herbs, lavender, berries & mushrooms."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Back A-frame timber legs firmly grounded at y=25 & upper back drying pole (y=4..5)
    for k in range(22):
        bx_l = 10 + (k * 4) // 21
        mc.R(bx_l, 4 + k, 2, 1, "oak_bark", 3)
        mc.P(bx_l + 2, 4 + k, "oak_bark", 1)
        bx_r = 38 + (k * 5) // 21
        mc.R(bx_r, 4 + k, 2, 1, "oak_bark", 2)
        mc.P(bx_r + 2, 4 + k, "oak_bark", 0)
    mc.R(10, 4, 31, 2, "oak_bark", 3)
    mc.HL(10, 4, 31, "oak_bark", 4)

    # 2. Lower 3/4 sunlit woven birch drying tray spanning between A-frames (y=19..26)
    for dy in range(6):
        x0 = 8 + (5 - dy) * 4 // 5
        y = 19 + dy
        for dx in range(29):
            px = x0 + dx
            if dy == 0:
                mc.P(px, y, "red_cedar", 3)
            elif dy == 5:
                mc.P(px, y, "birch_cream", 5)
            else:
                mc.P(px, y, "birch_cream", 4 if (dx // 3 + dy // 2) % 2 == 0 else 3)
    mc.R(8, 25, 29, 2, "red_cedar", 2)
    mc.HL(8, 26, 29, "red_cedar", 1)

    # Sliced mushrooms & dried herbs spread across the sunlit 3/4 lower tray top plane
    for mx, my in ((13, 20), (18, 21), (23, 20), (28, 21), (32, 20)):
        mc.R(mx, my, 4, 2, "birch_cream", 6)
        mc.HL(mx, my, 3, "fungi_berry", 4)
        mc.R(mx + 1, my + 2, 2, 2, "birch_cream", 5)
    mc.R(10, 22, 3, 2, "maple_crimson", 5)
    mc.R(33, 22, 3, 2, "lush_green", 5)

    # 3. Upper 3/4 cross-slats & front horizontal drying pole (x=7..39, y=7..8)
    for bx in (11, 18, 25, 32, 39):
        for dy in range(4):
            mc.R(bx - dy // 2, 4 + dy, 2, 1, "red_cedar", 5)
    mc.R(7, 7, 32, 2, "red_cedar", 4)
    mc.HL(7, 7, 32, "red_cedar", 6)

    # 4. Four distinct hanging botanical bundles (green herbs, lavender, red berries, dried mushrooms)
    mc.R(13, 7, 2, 2, "birch_cream", 5)
    paint_tuft(mc, 12, 9, 4, 3, "lush_green", 5, notch=0)
    paint_tuft(mc, 11, 11, 5, 4, "lush_green", 6, notch=1)
    paint_tuft(mc, 12, 13, 5, 3, "lush_green", 4, notch=2)
    paint_tuft(mc, 11, 15, 3, 3, "lush_green", 5, notch=0)
    paint_tuft(mc, 14, 15, 3, 2, "lush_green", 2, notch=1)

    mc.R(20, 6, 2, 2, "birch_cream", 5)
    mc.R(19, 8, 4, 3, "moss_olive", 4)
    mc.VL(19, 8, 3, "moss_olive", 5)
    paint_tuft(mc, 18, 11, 5, 3, "wisteria_violet", 6, notch=1)
    paint_tuft(mc, 18, 13, 6, 3, "wisteria_violet", 4, notch=0)
    paint_tuft(mc, 19, 15, 4, 3, "wisteria_violet", 3, notch=2)

    mc.R(27, 7, 2, 2, "birch_cream", 5)
    paint_tuft(mc, 26, 9, 5, 3, "oak_foliage", 4, notch=0)
    mc.R(25, 11, 3, 3, "maple_crimson", 5)
    mc.P(25, 11, "maple_crimson", 6)
    mc.R(28, 12, 3, 3, "maple_crimson", 4)
    mc.R(26, 14, 3, 3, "fungi_berry", 3)
    mc.P(26, 14, "maple_crimson", 5)

    mc.R(33, 7, 2, 2, "birch_cream", 5)
    paint_tuft(mc, 31, 9, 5, 3, "fungi_berry", 4, notch=1)
    mc.HL(32, 9, 3, "fungi_berry", 5)
    mc.R(32, 12, 3, 2, "birch_cream", 5)
    paint_tuft(mc, 32, 14, 5, 3, "autumn_amber", 4, notch=0)
    mc.HL(32, 14, 3, "ginkgo_gold", 5)
    mc.R(33, 17, 3, 2, "birch_cream", 5)

    # 5. Foreground A-frame timber legs firmly grounded at y=28 + 3/4 side tie bars
    for k in range(22):
        lx = 8 - (k * 4) // 21
        mc.R(lx, 7 + k, 2, 1, "red_cedar", 5 if k < 14 else 4)
        mc.P(lx + 2, 7 + k, "oak_bark", 1)
        rx_leg = 37 - (k * 3) // 21
        mc.R(rx_leg, 7 + k, 2, 1, "red_cedar", 4 if k < 14 else 3)
        mc.P(rx_leg + 2, 7 + k, "oak_bark", 0)
    mc.line(6, 18, 12, 15, "red_cedar", 4)
    mc.line(6, 19, 12, 16, "oak_bark", 1)
    mc.line(36, 19, 41, 16, "red_cedar", 3)
    mc.line(36, 20, 41, 17, "oak_bark", 0)

    apply_selout(mc)
    ground_shadow_span(mc, 3, 9, 29, "oak_foliage")
    ground_shadow_span(mc, 33, 39, 29, "oak_foliage")
    ground_shadow_span(mc, 42, 46, 26, "oak_foliage")
    return mc


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for piece_id, fn in (
        ("bd-eco-craft-crosscut-saw-log", draw_crosscut_saw_log),
        ("bd-eco-craft-firewood-stack", draw_firewood_stack),
        ("bd-eco-craft-log-apiary-trio", draw_log_apiary_trio),
        ("bd-eco-craft-herb-drying-rack", draw_herb_drying_rack),
    ):
        fn(ramps).save(OUT_DIR / f"{piece_id}.png")


if __name__ == "__main__":
    main()
