#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b72 (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b72/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, notch: int = 0) -> None:
    """Paint a jagged stepped 2-5px organic leaf/moss cluster (zero 1px noise or smooth circles)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 3 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and notch % 2 == 0)):
                    continue
                if dy == h - 1 and (dx == w - 1 or (dx == 0 and notch % 3 == 1)):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def paint_moss_shelf(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    tufts: list[tuple[int, int, int, int, int]],
    mat: str = "oak_foliage",
    accent_mat: str = "moss_olive",
) -> None:
    """Build a multi-step jagged leaf/moss cluster from overlapping 2-5px tuft shelves."""
    for idx, (ox, oy, w, h, _) in enumerate(tufts):
        paint_tuft(mc, cx + ox, cy + oy + 1, w, h, mat, 1, idx)
    for idx, (ox, oy, w, h, tone) in enumerate(tufts):
        use_mat = accent_mat if (tone >= 4 and idx % 2 == 1) else mat
        paint_tuft(mc, cx + ox, cy + oy, w, h, use_mat, min(mc.ramp_len(use_mat) - 1, tone), idx + 1)


def paint_fern_spray(
    mc: MaterialCanvas, ox: int, oy: int, fronds: list[tuple[int, int, int]], mat: str = "lush_green"
) -> None:
    """Paint serrated 3/4 fern fronds radiating from (ox, oy) using 2-3px stepped pinnae."""
    for idx, (dx, dy, length) in enumerate(fronds):
        for step in range(1, length + 1):
            u = step / max(1, length)
            px, py = round(ox + dx * u), round(oy + dy * u + u * u * 1.4)
            bt = min(6, (5 if (dx <= 0 and dy <= 0) else 4 if dy <= 0 else 3) + (1 if step == length else 0))
            mc.P(px, py, mat, bt)
            if abs(dx) >= abs(dy):
                mc.P(px, py - 1, mat, min(6, bt + (1 if step % 2 == 0 else 0)))
                if step % 2 == 1 and step < length:
                    mc.P(px, py + 1, "oak_foliage", max(1, bt - 2))
            else:
                mc.P(px - 1, py, mat, min(6, bt + 1))
                if step % 2 == 1 and step < length:
                    mc.P(px + 1, py, "oak_foliage", max(1, bt - 2))
        mc.P(ox, oy, "oak_foliage", 1 + (idx % 2))


def paint_redcap_mushroom(mc: MaterialCanvas, cx: int, base_y: int, cap_w: int, cap_h: int) -> None:
    """Sculpt a stepped polygonal redcap mushroom with cylindrical stalk & 2px cream spots."""
    stalk_w = 3 if cap_w >= 7 else 2
    stalk_h = 3 if cap_w >= 7 else 2
    sx0 = cx - stalk_w // 2
    for dy in range(stalk_h):
        for dx in range(stalk_w):
            t = 5 if dx == 0 else (4 if dx < stalk_w - 1 else 2)
            mc.P(sx0 + dx, base_y - dy, "birch_cream", max(1, t - 2) if dy == stalk_h - 1 else t)

    cy_top, x0 = base_y - stalk_h - cap_h + 1, cx - cap_w // 2
    for dy in range(cap_h):
        inset = 2 if (dy == 0 and cap_w >= 7) else (1 if dy == 0 else 0)
        row_w, rx0 = cap_w - inset * 2, x0 + inset
        for dx in range(row_w):
            if dy == 0 and dx < row_w - 1:
                tone = 3
            elif dy == 1 and dx < row_w // 2:
                tone = 3
            elif dy < cap_h - 1 and dx < row_w - 1:
                tone = 1
            else:
                tone = 0
            mc.P(rx0 + dx, cy_top + dy, "fungi_berry", tone)

    mc.HL(x0 + 1, cy_top + 1, 2, "fungi_berry", 5)
    if cap_w >= 7:
        mc.HL(x0 + cap_w - 3, cy_top + 2, 2, "birch_cream", 5)


def paint_clover_bloom(mc: MaterialCanvas, cx: int, cy: int, mat: str = "cherry_pink") -> None:
    """Paint a cohesive 2-3px tiny clover blossom head nestled on 2-3px trifoliate green pads."""
    mc.HL(cx - 2, cy + 1, 2, "lush_green", 4)
    mc.HL(cx + 1, cy + 1, 2, "oak_foliage", 3)
    mc.HL(cx - 1, cy + 2, 2, "oak_foliage", 2)
    hi = mc.ramp_len(mat) - 1
    mc.HL(cx - 1, cy - 1, 2, mat, hi)
    mc.P(cx - 1, cy, mat, hi - 1)
    mc.P(cx, cy, mat, max(2, hi - 2))
    mc.P(cx + 1, cy, mat, max(1, hi - 3))


def gen_paved_flagstones(ramps: PaletteRamps) -> None:
    """bd-eco-ruin-paved-flagstones (48x32, formClass=C, decal=True)."""
    mc = MaterialCanvas(48, 32, ramps)

    def draw_flagstone(
        pts: list[tuple[float, float]], mat: str, base_t: int, seed: int, cracks: list[tuple[int, int, int, int]] = ()
    ) -> None:
        slab: set[tuple[int, int]] = set()
        mc.poly(pts, lambda x, y: (slab.add((x, y)) and None))
        xs = [p[0] for p in pts]
        mid_x = (min(xs) + max(xs)) * 0.5
        max_t = mc.ramp_len(mat) - 1
        for (x, y) in slab:
            _, ct = tex_cluster(x, y, mat, base_t, s=seed, scale=3, amt=0.34)
            t = max(2, min(max_t - 1, ct))
            up_out, lf_out = (x, y - 1) not in slab, (x - 1, y) not in slab
            dn_out, rt_out = (x, y + 1) not in slab, (x + 1, y) not in slab
            # Flat 2:1 sunlit top plane: bright top-left bevel, soft mid-tone upper-right, 1px dark south rim
            if (up_out and x <= mid_x and not dn_out) or (lf_out and not dn_out):
                t = min(max_t, base_t + 1)
            elif up_out and x > mid_x:
                t = max(2, base_t - 1)
            if dn_out:
                t = 1
            elif rt_out:
                t = max(1, base_t - 2)
            mc.P(x, y, mat, t)
        for (x0, y0, x1, y1) in cracks:
            mc.line(x0, y0, x1, y1, mat, max(1, base_t - 2))

    for idx, (cx, cy, w, h, t) in enumerate(
        [(17, 13, 7, 4, 3), (25, 16, 8, 4, 2), (16, 20, 8, 4, 2), (29, 20, 7, 4, 3), (22, 11, 6, 3, 3)]
    ):
        paint_tuft(mc, cx, cy, w, h, "oak_foliage", t, idx)

    slabs = [
        ([(9, 6), (19, 5), (21, 9), (17, 11), (8, 10)], "slate_stone", 4, 11, [(13, 7, 15, 9)]),
        ([(22, 6), (34, 6), (36, 10), (31, 13), (21, 11)], "roman_marble", 5, 23, [(27, 8, 30, 10)]),
        ([(5, 12), (16, 11), (18, 16), (13, 19), (4, 17)], "roman_marble", 5, 37, [(9, 14, 12, 16)]),
        ([(19, 12), (30, 13), (32, 17), (26, 20), (18, 18)], "roman_marble", 4, 51, [(23, 15, 26, 16)]),
        ([(33, 12), (43, 13), (44, 18), (39, 20), (32, 18)], "slate_stone", 4, 67, []),
        ([(10, 20), (23, 20), (24, 25), (18, 27), (9, 25)], "roman_marble", 5, 83, [(15, 22, 18, 24)]),
        ([(26, 21), (38, 21), (40, 25), (34, 28), (25, 26)], "roman_marble", 4, 97, [(31, 23, 34, 25)]),
    ]
    for pts, mat, bt, seed, cracks in slabs:
        draw_flagstone(pts, mat, bt, seed, cracks)

    seams = [
        (7, 10, [(0, 0, 4, 2, 4), (2, 1, 3, 2, 3), (-2, 1, 3, 2, 5)]),
        (20, 11, [(0, 0, 4, 2, 4), (-2, 1, 3, 2, 5), (2, 1, 3, 2, 3)]),
        (32, 12, [(0, 0, 4, 3, 4), (2, 1, 3, 2, 3), (-1, -1, 3, 2, 5)]),
        (17, 19, [(0, 0, 5, 3, 4), (-2, 0, 3, 2, 5), (2, 1, 3, 2, 3)]),
        (25, 20, [(0, 0, 4, 3, 4), (-1, -1, 3, 2, 5), (2, 1, 3, 2, 2)]),
        (39, 20, [(0, 0, 5, 3, 4), (-2, 0, 3, 2, 5), (2, 1, 4, 2, 3)]),
        (8, 25, [(0, 0, 4, 2, 4), (-2, -1, 3, 2, 5)]),
        (24, 26, [(0, 0, 4, 2, 4), (2, 0, 3, 2, 3)]),
    ]
    for cx, cy, tufts in seams:
        paint_moss_shelf(mc, cx, cy, tufts, "oak_foliage", "lush_green")

    for cx, cy, mat in [(17, 18, "cherry_pink"), (32, 11, "birch_cream"), (39, 19, "cherry_pink"), (8, 10, "birch_cream")]:
        paint_clover_bloom(mc, cx, cy, mat)

    mc.save(OUT_DIR / "bd-eco-ruin-paved-flagstones.png")


def gen_aqueduct_pier(ramps: PaletteRamps) -> None:
    """bd-eco-ruin-aqueduct-pier (48x64, formClass=A, decal=False)."""
    mc = MaterialCanvas(48, 64, ramps)

    # 1. Stepped wide 3/4 ashlar plinth base (y=46..59, x=8..38)
    mc.box3(8, 46, 30, top=5, front=9, mat="slate_stone", tt=4, ft=2, back=False, seed=19)
    mc.F(32, 47, 6, 12, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "slate_stone", 1 if ly >= 4 else 2, s=41, scale=2, amt=0.25))
    mc.HL(9, 54, 23, "slate_stone", 1)
    mc.VL(16, 51, 4, "slate_stone", 1)
    mc.VL(25, 55, 4, "slate_stone", 1)

    # 2. Towering central Roman opus mixtum pier shaft (x=11..35, y=19..48)
    w, right_w = 24, 6
    front_w = w - right_w
    for dy in range(29):
        py, band = 19 + dy, dy % 9
        is_brick = band in (5, 6, 7)
        for dx in range(w):
            px, in_right = 11 + dx, dx >= front_w
            if is_brick:
                br = band - 5
                joint = (br == 1 and (dx + py) % 5 == 0) or dy == 0
                if in_right:
                    t = 1 if not joint else 0
                elif dx <= 2:
                    t = 5 if br == 0 else 4
                else:
                    _, ct = tex_cluster(px, py, "terracotta", 4 if br == 0 else 3, s=20, scale=3, amt=0.30)
                    t = max(1, min(5, ct) - (1 if joint else 0))
                mc.P(px, py, "terracotta", t)
            else:
                cy_idx = dy // 9
                mortar = band in (0, 4) or ((dx + (4 if cy_idx % 2 else 0)) % 8 == 0 and dx not in (0, front_w - 1, w - 1))
                if in_right:
                    mc.P(px, py, "roman_marble", 1 if (band in (0, 4) or dx == w - 1) else 2)
                else:
                    base = 5 if dx <= 3 else 4 if dx < front_w - 3 else 3
                    _, ct = tex_cluster(px, py, "roman_marble", base, s=36, scale=3, amt=0.28)
                    t = max(1, min(5, ct) - 2) if mortar else min(6, max(2, min(5, ct)) + (1 if band == 1 and dx < front_w - 2 else 0))
                    mc.P(px, py, "roman_marble", t)

    # 3. Broken arched spandrel springers Left & Right
    mc.box3(5, 21, 7, top=4, front=6, mat="terracotta", tt=4, ft=3, back=False, seed=31)
    mc.R(7, 29, 4, 3, "terracotta", 2)
    mc.R(9, 31, 2, 2, "terracotta", 1)
    mc.box3(34, 22, 6, top=4, front=8, mat="roman_marble", tt=4, ft=2, back=False, seed=47)
    mc.box3(38, 25, 5, top=3, front=6, mat="terracotta", tt=4, ft=2, back=False, seed=53)
    mc.R(35, 31, 4, 3, "terracotta", 1)

    # 4. Molded Roman impost cornice & 3/4 Open Specus Water-Channel Top (y=7..20)
    mc.box3(8, 16, 29, top=3, front=3, mat="roman_marble", tt=5, ft=3, back=False, seed=61)
    mc.R(31, 17, 6, 4, "roman_marble", 1)
    mc.HL(10, 21, 20, "roman_marble", 1)

    mc.box3(9, 7, 28, top=8, front=3, mat="roman_marble", tt=5, ft=3, back=False, seed=73)
    mc.R(31, 8, 6, 9, "roman_marble", 2)
    mc.F(13, 9, 19, 5, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "slate_stone", 1 if ly <= 1 else 2, s=79, scale=2, amt=0.30))
    mc.HL(13, 9, 19, "terracotta", 2)
    mc.HL(14, 10, 17, "terracotta", 3)
    mc.R(16, 11, 9, 2, "spring_water", 3)
    mc.HL(17, 11, 5, "spring_water", 5)
    mc.HL(18, 12, 3, "spring_water", 6)
    mc.R(33, 7, 5, 2, None)
    mc.R(35, 9, 3, 2, None)
    mc.HL(31, 9, 3, "terracotta", 4)
    mc.HL(9, 7, 14, "roman_marble", 6)
    mc.VL(9, 7, 7, "roman_marble", 6)

    # 5. Fallen foreground terracotta block staggered forward-right
    mc.box3(33, 52, 10, top=4, front=4, mat="terracotta", tt=4, ft=2, back=False, seed=89)
    mc.R(40, 53, 3, 7, "terracotta", 1)

    # 6. Woven twig nest & crisp perched woodland birds crowning the upper-left parapet
    mc.R(15, 7, 9, 3, "oak_bark", 2)
    mc.HL(14, 7, 10, "oak_bark", 3)
    mc.HL(15, 6, 8, "oak_bark", 4)
    mc.HL(16, 7, 6, "oak_bark", 1)
    mc.HL(16, 9, 7, "oak_bark", 1)
    # Parent bird perched on left rim facing right (rich slate/bark plumage for crisp sky contrast)
    mc.R(12, 4, 4, 3, "slate_stone", 3)
    mc.HL(12, 4, 3, "slate_stone", 4)
    mc.R(14, 3, 3, 2, "slate_stone", 3)
    mc.P(15, 3, "slate_stone", 0)  # dark eye
    mc.HL(17, 4, 2, "ginkgo_gold", 4)  # 2px golden beak
    mc.HL(14, 6, 2, "terracotta", 4)  # robin breast
    mc.HL(10, 5, 2, "slate_stone", 2)  # tail feathers
    # Second nestling bird peeking inside nest
    mc.R(20, 5, 3, 2, "slate_stone", 3)
    mc.P(20, 5, "slate_stone", 0)
    mc.HL(18, 5, 2, "ginkgo_gold", 5)

    # 7. Cascading stepped vines & reclaiming base moss
    mc.line(28, 15, 30, 39, "oak_bark", 2)
    mc.line(29, 24, 33, 35, "oak_bark", 1)
    vines = [
        (29, 16, [(-2, -1, 5, 3, 5), (2, 0, 5, 3, 4), (0, 2, 4, 3, 3), (3, 3, 4, 3, 3)], "lush_green"),
        (30, 24, [(-1, -2, 4, 3, 5), (1, 0, 5, 3, 4), (-1, 3, 4, 3, 3), (2, 5, 4, 3, 3)], "lush_green"),
        (31, 34, [(0, -1, 4, 3, 4), (2, 2, 4, 3, 3), (0, 5, 3, 3, 4), (1, 8, 3, 2, 3)], "moss_olive"),
        (10, 19, [(-2, -1, 5, 3, 5), (1, 1, 4, 3, 4), (-2, 3, 4, 3, 4), (-1, 6, 3, 3, 3)], "lush_green"),
        (11, 57, [(-3, 0, 5, 3, 5), (1, 1, 5, 3, 4), (5, 2, 4, 2, 3)], "moss_olive"),
        (32, 58, [(-2, 0, 5, 3, 4), (2, 1, 4, 2, 3), (8, 1, 4, 2, 3)], "lush_green"),
    ]
    for cx, cy, tufts, acc in vines:
        paint_moss_shelf(mc, cx, cy, tufts, "oak_foliage", acc)

    mc.foot_shadow(7, 59, 37, h=2, mat="oak_foliage", t=0)
    mc.save(OUT_DIR / "bd-eco-ruin-aqueduct-pier.png")


def gen_owl_totem_stone(ramps: PaletteRamps) -> None:
    """bd-eco-ruin-owl-totem-stone (32x32, formClass=A, decal=False)."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Grounded 3/4 plinth pedestal (x=5..26, y=23..29)
    mc.box3(5, 23, 22, top=3, front=4, mat="slate_stone", tt=4, ft=2, back=False, seed=17)
    mc.R(23, 24, 4, 5, "slate_stone", 1)

    # 2. Chunky 3/4 carved boundary stele block with 6px deep 3/4 top cap (x=7..25, y=4..24)
    mc.box3(7, 4, 18, top=6, front=15, mat="roman_marble", tt=5, ft=3, back=False, seed=29)
    mc.P(7, 4, None)
    mc.P(24, 4, None)
    mc.HL(8, 4, 9, "roman_marble", 6)  # sunlit top-left marble bevel
    mc.HL(17, 4, 7, "roman_marble", 3)  # shaded back-right rim contrast
    mc.VL(7, 5, 5, "roman_marble", 6)
    mc.R(11, 6, 9, 2, "roman_marble", 4)
    mc.HL(11, 6, 9, "roman_marble", 3)
    mc.VL(21, 5, 5, "roman_marble", 3)
    mc.R(22, 5, 3, 5, "roman_marble", 2)
    mc.R(21, 10, 4, 14, "roman_marble", 1)
    mc.VL(21, 10, 14, "roman_marble", 2)

    # 3. Recessed arched niche & High-Relief Perched Woodland Owl (x=9..19, y=9..23)
    mc.R(9, 11, 11, 12, "slate_stone", 1)
    mc.HL(10, 10, 9, "slate_stone", 0)
    mc.VL(9, 11, 11, "slate_stone", 0)

    mc.R(10, 9, 2, 2, "birch_cream", 6)  # left ear tuft
    mc.R(17, 9, 2, 2, "roman_marble", 4)  # right ear tuft
    mc.R(10, 10, 9, 5, "roman_marble", 5)  # facial disc
    mc.HL(11, 10, 5, "birch_cream", 6)
    mc.VL(18, 11, 4, "roman_marble", 3)
    mc.R(11, 12, 2, 2, "ginkgo_gold", 4)  # 2x2 amber stone eyes
    mc.P(12, 13, "oak_bark", 0)
    mc.R(16, 12, 2, 2, "ginkgo_gold", 3)
    mc.P(17, 13, "oak_bark", 0)
    mc.R(14, 13, 2, 2, "birch_cream", 5)  # 2x2 diamond beak
    mc.P(14, 15, "roman_marble", 2)

    mc.R(9, 15, 3, 6, "birch_cream", 5)  # sunlit left wing
    mc.VL(9, 15, 5, "birch_cream", 6)
    mc.VL(11, 16, 5, "roman_marble", 3)
    mc.R(12, 15, 5, 6, "roman_marble", 4)  # feathered breast
    mc.HL(12, 16, 3, "roman_marble", 5)
    mc.HL(13, 18, 3, "roman_marble", 5)
    mc.HL(12, 17, 2, "roman_marble", 2)
    mc.HL(14, 19, 2, "roman_marble", 2)
    mc.R(17, 15, 3, 6, "roman_marble", 3)  # shaded right wing
    mc.VL(19, 15, 6, "roman_marble", 2)
    mc.HL(9, 22, 11, "roman_marble", 4)  # perch bar & 2px talons
    mc.R(11, 21, 2, 2, "birch_cream", 5)
    mc.R(16, 21, 2, 2, "roman_marble", 4)
    mc.HL(9, 23, 11, "slate_stone", 1)

    # 4. Stepped moss caps & base tufts
    paint_moss_shelf(mc, 9, 5, [(-2, 0, 4, 2, 5), (1, -1, 4, 2, 5), (0, 1, 4, 2, 4)], "moss_olive", "lush_green")
    paint_moss_shelf(mc, 22, 8, [(-1, -1, 4, 2, 4), (1, 1, 4, 3, 3), (0, 3, 3, 2, 2)], "oak_foliage", "moss_olive")
    paint_moss_shelf(mc, 7, 26, [(-2, 0, 5, 3, 5), (1, 1, 4, 3, 4), (4, 2, 4, 2, 3)], "oak_foliage", "lush_green")
    paint_moss_shelf(mc, 24, 27, [(-1, 0, 4, 3, 4), (2, 1, 4, 2, 3)], "oak_foliage", "moss_olive")

    mc.foot_shadow(5, 29, 23, h=2, mat="oak_foliage", t=0)
    mc.save(OUT_DIR / "bd-eco-ruin-owl-totem-stone.png")


def gen_broken_architrave(ramps: PaletteRamps) -> None:
    """bd-eco-ruin-broken-architrave (48x32, formClass=B, decal=False)."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Rear-left fern spray
    paint_fern_spray(mc, 7, 19, [(-5, -6, 6), (-4, -2, 5), (-2, -8, 6), (-4, 2, 4)], "lush_green")

    # 2. REAR-LEFT Beveled Carved Marble Architrave Block (x=6..30, y=5..21)
    mc.box3(6, 5, 24, top=7, front=10, mat="roman_marble", tt=5, ft=3, back=False, seed=31)
    mc.HL(6, 5, 18, "roman_marble", 6)
    mc.VL(6, 5, 7, "roman_marble", 6)
    mc.R(9, 7, 15, 3, "roman_marble", 4)
    mc.HL(9, 7, 15, "roman_marble", 3)
    mc.HL(9, 9, 15, "roman_marble", 5)
    mc.R(28, 5, 2, 2, None)
    mc.R(29, 7, 1, 3, None)
    mc.R(26, 7, 3, 14, "roman_marble", 2)
    mc.R(28, 10, 3, 11, "roman_marble", 1)
    mc.HL(7, 12, 18, "roman_marble", 1)
    for dx in range(8, 24, 4):
        mc.R(dx, 13, 2, 2, "roman_marble", 5)
        mc.R(dx + 2, 13, 2, 2, "roman_marble", 2)
    mc.HL(7, 16, 18, "roman_marble", 5)
    mc.HL(7, 17, 18, "roman_marble", 2)
    mc.HL(7, 21, 13, "roman_marble", 1)

    # Cast contact shadow from overlapping foreground lintel onto rear lintel
    mc.R(18, 13, 3, 9, "roman_marble", 1)
    mc.VL(19, 13, 9, "roman_marble", 0)

    # 3. FOREGROUND-RIGHT Beveled Carved Marble Lintel Block staggered +8px lower in Y (x=20..43, y=13..27)
    mc.box3(20, 13, 23, top=6, front=8, mat="roman_marble", tt=5, ft=3, back=False, seed=57)
    mc.P(20, 13, None)
    mc.VL(20, 14, 5, "roman_marble", 6)
    mc.HL(21, 13, 17, "roman_marble", 6)
    mc.R(25, 15, 12, 2, "roman_marble", 4)
    mc.R(29, 15, 3, 2, "slate_stone", 2)  # swallowtail clamp socket on 3/4 top plane
    mc.R(39, 14, 4, 5, "roman_marble", 2)
    mc.R(39, 19, 4, 8, "roman_marble", 1)
    mc.HL(21, 19, 18, "roman_marble", 1)
    for gx in (23, 28, 33):
        mc.R(gx, 21, 2, 4, "roman_marble", 2)
        mc.VL(gx + 2, 21, 4, "roman_marble", 5)
    mc.HL(21, 26, 18, "roman_marble", 1)

    # 4. Moss shelves, overlap-cleft ferns, and staggered polygonal redcap mushrooms
    paint_moss_shelf(mc, 12, 6, [(-2, 0, 5, 2, 5), (2, 1, 4, 2, 4), (0, 2, 4, 2, 3)], "moss_olive", "lush_green")
    paint_fern_spray(mc, 18, 24, [(-5, -4, 5), (-2, -6, 5), (2, -4, 4), (-4, 0, 4)], "lush_green")
    paint_fern_spray(mc, 42, 25, [(4, -5, 5), (2, -7, 5), (4, -1, 4)], "oak_foliage")

    paint_redcap_mushroom(mc, 12, 26, cap_w=7, cap_h=4)
    paint_redcap_mushroom(mc, 17, 27, cap_w=5, cap_h=3)
    paint_redcap_mushroom(mc, 38, 27, cap_w=6, cap_h=3)

    mc.foot_shadow(5, 21, 13, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(9, 27, 35, h=2, mat="oak_foliage", t=0)
    mc.save(OUT_DIR / "bd-eco-ruin-broken-architrave.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    gen_paved_flagstones(ramps)
    gen_aqueduct_pier(ramps)
    gen_owl_totem_stone(ramps)
    gen_broken_architrave(ramps)
    print(f"Generated 4 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
