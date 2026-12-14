#!/usr/bin/env python3
"""Generator for beodeul_city forest ecosystem micro-batch bd_eco_b25 (4 sprites).

Targets (Derek Yu v3.1 + OPRN v5 craft mode):
  1. bd-eco-rock-standing-moss (32x48 px = 2x3 tiles, formClass=A, decal=False)
  2. bd-eco-rock-fern-cluster  (32x32 px = 2x2 tiles, formClass=B, decal=False)
  3. bd-eco-rock-root-grip-sm  (32x32 px = 2x2 tiles, formClass=B, decal=False)
  4. bd-eco-rock-lichen-slab   (32x32 px = 2x2 tiles, formClass=B, decal=False)
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def _moss_lobe(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, cast: bool = True) -> None:
    """Crisp stepped Keyaki-style 3/4 moss tuft sub-lobe (zero radial blob rings, sel-out top-left)."""
    for dy in range(h):
        in_l = 1 if (dy in (0, h - 1) and w >= 5) else 0
        in_r = 1 if (dy == 0 and w >= 4) or (dy == h - 1 and w >= 5) else 0
        for dx in range(in_l, w - in_r):
            if dx + dy <= (w + h) // 4:
                t = 5
            elif dx < (w * 3) // 5 and dy < h - 2:
                t = 4
            elif dx < w - 2 and dy < h - 1:
                t = 3
            elif dx == w - 1 - in_r and dy >= h - 2:
                t = 1
            else:
                t = 2 if dy < h - 1 else 1
            mc.P(x + dx, y + dy, "moss", t)
    if w >= 5 and h >= 4:
        mc.R(x + 1, y, 2, 2, "moss", 5)
        mc.R(x, y + 1, 2, 2, "moss", 5)
        mc.R(x + 2, y + 1, 2, 2, "moss", 4)
    if cast:
        for dx in range(1, w):
            cur = mc.get(x + dx, y + h)
            if cur is not None and cur[0] == "stone":
                mc.P(x + dx, y + h, "stone", 0 if dx >= w // 2 else 1)
            elif cur is not None and cur[0] == "bark":
                mc.P(x + dx, y + h, "bark", 0)
            elif cur is not None and cur[0] == "moss" and cur[1] >= 3:
                mc.P(x + dx, y + h, "moss", 1)


def _moss_cluster(mc: MaterialCanvas, lobes: list[tuple[int, int, int, int]]) -> None:
    """Overlapping stepped 3D moss tuft lobes painted back-to-front with inter-lobe crevices."""
    for idx, (lx, ly, lw, lh) in enumerate(lobes):
        _moss_lobe(mc, lx, ly, lw, lh, cast=True)
        if idx > 0:
            for dx in range(1, lw - 1):
                below = mc.get(lx + dx, ly + lh)
                if below is not None and below[0] == "moss":
                    mc.P(lx + dx, ly + lh, "moss", 1)


def _sculpt_boulder(
    mc: MaterialCanvas,
    top_rows: list[tuple[int, int, int]],
    front_rows: list[tuple[int, int, int]],
    *,
    split_x: int,
    seed: int = 1,
    top_bright: int = 4,
) -> None:
    """Faceted 3/4 angular-organic slate volume with 35-45% top plane, bright bevel & sel-out."""
    n_top = len(top_rows)
    for idx, (y, x0, x1) in enumerate(top_rows):
        w = x1 - x0 + 1
        for x in range(x0, x1 + 1):
            dx = x - x0
            if idx == 0:
                t = max(2, top_bright - 1) if x <= split_x else 2
            elif idx == n_top - 1:
                t = top_bright if x <= split_x + 2 else max(2, top_bright - 1)
            elif x <= split_x and dx < (w * 3) // 5:
                _, t = tex_cluster(x, y, "stone", top_bright, s=seed, scale=3, amt=0.30)
                t = max(top_bright - 1, min(4, t))
            elif x <= split_x + 3:
                t = max(2, top_bright - 1)
            else:
                t = 2 if dx < w - 2 else 1
            mc.P(x, y, "stone", t)

    n_front = len(front_rows)
    for idx, (y, x0, x1) in enumerate(front_rows):
        for x in range(x0, x1 + 1):
            if idx == 0:
                t = 2 if x < x0 + 2 else (1 if x <= split_x + 1 else 0)
            elif idx == n_front - 1:
                t = 1 if x < split_x - 2 else 0
            elif x <= x0 + 2:
                t = 3 if idx < n_front // 2 else 2
            elif x <= split_x:
                _, t = tex_cluster(x, y, "stone", 2, s=seed + 5, scale=3, amt=0.32)
                t = max(1, min(3, t))
            elif x < x1 - 2:
                _, t = tex_cluster(x, y, "stone", 1, s=seed + 9, scale=3, amt=0.28)
                t = max(0, min(2, t))
            else:
                t = 0
            mc.P(x, y, "stone", t)


def build_standing_moss(ramps: PaletteRamps) -> MaterialCanvas:
    """1. bd-eco-rock-standing-moss (32x48 px = 2x3 tiles, formClass=A, decal=False)."""
    mc = MaterialCanvas(32, 48, ramps)

    # Back-left wedged anchor stone (higher Y-depth: y=32..40)
    _sculpt_boulder(
        mc,
        [(32, 3, 9), (33, 2, 10), (34, 2, 10), (35, 2, 10)],
        [(36, 2, 10), (37, 2, 10), (38, 2, 10), (39, 3, 10), (40, 3, 9)],
        split_x=6, seed=11,
    )

    # Tall upright 3/4 monolith: 12px beveled 3/4 top plane (y=4..15) + 27px faceted body (y=16..42)
    top_rows = [
        (4, 11, 20), (5, 9, 22), (6, 8, 23), (7, 8, 24), (8, 7, 24), (9, 7, 24),
        (10, 7, 24), (11, 7, 24), (12, 7, 23), (13, 8, 23), (14, 8, 22), (15, 9, 21),
    ]
    front_rows = (
        [(y, 7, 24) for y in range(16, 20)]
        + [(20, 7, 25), (21, 7, 25)]
        + [(y, 6, 25) for y in range(22, 37)]
        + [(37, 7, 24), (38, 7, 24), (39, 7, 24), (40, 8, 23), (41, 8, 23), (42, 9, 22)]
    )
    _sculpt_boulder(mc, top_rows, front_rows, split_x=16, seed=23, top_bright=4)

    # Chiseled 3/4 top facets, crisp 2px bright front bevel & sunlit left vertical arris
    mc.R(10, 6, 7, 4, "stone", 4)
    mc.R(9, 10, 8, 3, "stone", 4)
    mc.R(17, 7, 5, 4, "stone", 3)
    mc.R(9, 14, 9, 2, "stone", 4)
    mc.R(18, 14, 4, 1, "stone", 3)
    mc.R(8, 17, 3, 10, "stone", 3)
    mc.R(8, 29, 2, 8, "stone", 3)

    # Weathered diagonal strata cleft + lower catchlight lip & right vertical fissures
    mc.R(12, 23, 4, 2, "stone", 1)
    mc.R(16, 24, 5, 2, "stone", 0)
    mc.R(21, 25, 4, 2, "stone", 0)
    mc.R(12, 25, 5, 1, "stone", 3)
    mc.R(17, 26, 4, 1, "stone", 2)
    mc.R(20, 17, 2, 7, "stone", 0)
    mc.R(19, 31, 2, 8, "stone", 0)

    # Foreground-right anchor boulder (lower Y-depth: y=35..44)
    _sculpt_boulder(
        mc,
        [(35, 20, 28), (36, 19, 29), (37, 19, 29), (38, 19, 29)],
        [(39, 19, 29), (40, 19, 29), (41, 19, 29), (42, 19, 29), (43, 20, 28), (44, 21, 27)],
        split_x=24, seed=37,
    )

    # Stepped multi-lobed 3D moss cushions (draping crown + right cleft + base anchors)
    _moss_cluster(mc, [(6, 11, 6, 6), (5, 7, 7, 6), (9, 3, 7, 5), (7, 5, 6, 5)])
    _moss_cluster(mc, [(17, 26, 7, 5), (15, 25, 5, 4)])
    _moss_cluster(mc, [(5, 38, 7, 5), (3, 36, 6, 4)])
    _moss_cluster(mc, [(17, 40, 6, 4)])

    mc.foot_shadow(3, 41, 6, h=2, mat="moss", t=0)
    mc.foot_shadow(8, 43, 12, h=2, mat="moss", t=0)
    mc.foot_shadow(20, 44, 8, h=2, mat="moss", t=0)
    return mc


def _fern_blade(mc: MaterialCanvas, rows: list[tuple[int, int, int, int, int]]) -> None:
    """Contiguous arching 3-5px 3/4 fern frond row-by-row: (y, x, w, t_lit, t_shade) — zero gaps!"""
    for y, x, w, t_hi, t_lo in rows:
        half = max(1, (w + 1) // 2)
        mc.R(x, y, half, 1, "foliage", t_hi)
        if w > half:
            mc.R(x + half, y, w - half, 1, "foliage", t_lo)


def build_rock_fern_cluster(ramps: PaletteRamps) -> MaterialCanvas:
    """2. bd-eco-rock-fern-cluster (32x32 px = 2x2 tiles, formClass=B, decal=False)."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Back-right larger 3/4 mossy boulder (higher Y-depth: y=4..22)
    _sculpt_boulder(
        mc,
        [
            (4, 17, 26), (5, 15, 28), (6, 14, 29), (7, 13, 30),
            (8, 13, 30), (9, 13, 30), (10, 14, 29), (11, 14, 28),
        ],
        [
            (12, 13, 30), (13, 13, 30), (14, 13, 30), (15, 13, 30), (16, 13, 30),
            (17, 14, 30), (18, 14, 29), (19, 14, 29), (20, 15, 28), (21, 16, 27), (22, 17, 26),
        ],
        split_x=23, seed=41,
    )
    mc.R(16, 6, 8, 4, "stone", 4)
    mc.R(15, 11, 9, 1, "stone", 4)
    _moss_cluster(mc, [(23, 5, 6, 5), (20, 3, 6, 4)])

    # Damp shaded inter-boulder cleft pocket
    mc.R(11, 13, 6, 6, "moss", 0)
    mc.R(12, 11, 5, 3, "moss", 1)

    # 2. Five contiguous arching 3-5px fern fronds fanning out of the cleft (zero internal holes!)
    # Frond 1: Tall central-left crown frond arching up to y=2..13
    _fern_blade(mc, [
        (2, 9, 3, 5, 4), (3, 8, 5, 5, 4), (4, 9, 5, 5, 4), (5, 9, 6, 5, 3),
        (6, 10, 5, 4, 3), (7, 10, 6, 5, 3), (8, 11, 5, 4, 3), (9, 11, 5, 4, 2),
        (10, 12, 4, 3, 2), (11, 12, 4, 3, 2), (12, 12, 4, 2, 1),
    ])
    # Frond 2: Upper-left wide arching frond (y=7..15, x=2..12)
    _fern_blade(mc, [
        (7, 3, 4, 5, 4), (8, 2, 6, 5, 4), (9, 3, 7, 5, 3), (10, 4, 7, 4, 3),
        (11, 6, 6, 4, 3), (12, 7, 6, 4, 2), (13, 9, 4, 3, 2), (14, 10, 4, 2, 1),
    ])
    # Frond 3: Lower-left cascading frond behind front boulder shoulder (y=12..16, x=1..10)
    _fern_blade(mc, [
        (12, 2, 4, 5, 4), (13, 1, 6, 4, 3), (14, 2, 7, 4, 3), (15, 4, 6, 3, 2),
    ])
    # Frond 4: Upper-right frond arching across back boulder front face + cast shadow
    mc.R(18, 14, 8, 2, "stone", 0)
    _fern_blade(mc, [
        (9, 20, 4, 5, 4), (10, 18, 7, 5, 4), (11, 17, 9, 4, 3),
        (12, 16, 10, 4, 2), (13, 15, 8, 3, 2), (14, 15, 4, 2, 1),
    ])

    # 3. Foreground-left 3/4 mossy boulder (lower Y-depth: y=15..28, overlaps fern stalks!)
    _sculpt_boulder(
        mc,
        [(15, 5, 15), (16, 3, 17), (17, 2, 18), (18, 2, 18), (19, 3, 18), (20, 3, 17)],
        [
            (21, 2, 18), (22, 2, 18), (23, 2, 19), (24, 2, 19),
            (25, 3, 18), (26, 3, 18), (27, 4, 17), (28, 5, 15),
        ],
        split_x=11, seed=53,
    )
    mc.R(4, 16, 8, 3, "stone", 4)
    mc.R(4, 20, 9, 1, "stone", 4)
    _moss_cluster(mc, [(4, 14, 6, 4), (2, 15, 5, 4)])

    # Frond 5: Foreground lower-right frond emerging forward through the boulder gap
    mc.R(19, 22, 7, 2, "stone", 0)
    _fern_blade(mc, [
        (17, 17, 4, 3, 2), (18, 18, 6, 4, 3), (19, 19, 7, 5, 3),
        (20, 20, 7, 5, 3), (21, 22, 6, 4, 2), (22, 24, 5, 4, 2), (23, 26, 3, 3, 2),
    ])

    mc.foot_shadow(18, 23, 9, h=2, mat="moss", t=0)
    mc.foot_shadow(4, 28, 13, h=2, mat="moss", t=0)
    return mc


def _paint_root_claw(
    mc: MaterialCanvas,
    rows: list[tuple[int, int, int]],
    *,
    cast_right: bool = True,
) -> None:
    """Contiguous 3-4px 3/4 gnarly oak root gripping stone (lit top-left, 1px cast shadow)."""
    n = len(rows)
    for idx, (rx, ry, rw) in enumerate(rows):
        if cast_right:
            cur = mc.get(rx + rw, ry)
            if cur is not None and cur[0] == "stone":
                mc.P(rx + rw, ry, "stone", 0 if cur[1] <= 2 else 1)
        for dx in range(rw):
            if dx == 0:
                t = 3 if idx < n - 2 else 2
            elif dx == 1 and rw >= 4:
                t = 3 if idx < n // 2 else 2
            elif dx < rw - 1:
                t = 2 if dx <= rw // 2 else 1
            else:
                t = 0
            mc.P(rx + dx, ry, "bark", t)
        if idx == n - 1:
            for dx in range(1, rw):
                mc.P(rx + dx, ry, "bark", 0)


def build_rock_root_grip_sm(ramps: PaletteRamps) -> MaterialCanvas:
    """3. bd-eco-rock-root-grip-sm (32x32 px = 2x2 tiles, formClass=B, decal=False)."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Core 3/4 slate boulder with broad 43% top plane (y=5..14 top, y=15..27 front)
    _sculpt_boulder(
        mc,
        [
            (5, 11, 23), (6, 8, 26), (7, 7, 27), (8, 6, 28), (9, 5, 28),
            (10, 5, 29), (11, 5, 29), (12, 6, 28), (13, 6, 28), (14, 7, 27),
        ],
        [
            (15, 5, 29), (16, 5, 29), (17, 5, 29), (18, 5, 29), (19, 5, 29),
            (20, 5, 28), (21, 5, 28), (22, 6, 28), (23, 6, 27), (24, 6, 27),
            (25, 7, 26), (26, 8, 25), (27, 10, 23),
        ],
        split_x=21, seed=67, top_bright=4,
    )
    # Crisp exposed slate belly & sunlit upper-right dome (matching eco-root-boulder-3x3!)
    mc.R(15, 6, 9, 4, "stone", 4)
    mc.R(13, 10, 12, 4, "stone", 4)
    mc.R(24, 8, 4, 5, "stone", 3)
    mc.R(6, 15, 4, 8, "stone", 2)
    mc.R(12, 16, 6, 6, "stone", 2)
    mc.R(21, 16, 4, 6, "stone", 1)
    # Compact shaded root-hollow pocket at very base (x=12..17, y=23..27)
    mc.R(12, 23, 5, 4, "stone", 0)

    # 2. Gnarly brown oak root saddle & 4 gripping surface root claws (3-4px thick)
    mc.R(7, 6, 8, 3, "bark", 3)
    mc.R(8, 8, 9, 2, "bark", 2)

    _paint_root_claw(mc, [
        (6, 9, 4), (5, 10, 4), (4, 11, 4), (4, 12, 4), (3, 13, 4), (3, 14, 4),
        (3, 15, 3), (3, 16, 3), (3, 17, 3), (3, 18, 3), (3, 19, 3), (3, 20, 3),
        (3, 21, 3), (3, 22, 3), (2, 23, 4), (2, 24, 4), (2, 25, 4), (2, 26, 4), (2, 27, 3),
    ])
    _paint_root_claw(mc, [
        (10, 9, 4), (10, 10, 4), (10, 11, 4), (9, 12, 4), (9, 13, 4), (9, 14, 4),
        (9, 15, 4), (9, 16, 4), (9, 17, 4), (9, 18, 4), (8, 19, 4), (8, 20, 4),
        (8, 21, 4), (8, 22, 4), (8, 23, 4), (8, 24, 4), (8, 25, 4), (7, 26, 4),
        (7, 27, 4), (7, 28, 3),
    ])
    _paint_root_claw(mc, [
        (14, 9, 4), (15, 10, 4), (16, 11, 4), (16, 12, 4), (17, 13, 4), (17, 14, 4),
        (18, 15, 4), (18, 16, 4), (18, 17, 4), (18, 18, 4), (18, 19, 4), (18, 20, 4),
        (17, 21, 4), (17, 22, 4), (17, 23, 4), (17, 24, 4), (17, 25, 4), (18, 26, 4),
        (18, 27, 4), (18, 28, 3),
    ])
    _paint_root_claw(mc, [
        (17, 8, 4), (19, 9, 4), (21, 10, 3), (22, 11, 3), (23, 12, 3), (24, 13, 3),
        (25, 14, 3), (25, 15, 3), (26, 16, 3), (26, 17, 3), (26, 18, 3), (26, 19, 3),
        (26, 20, 3), (25, 21, 3), (25, 22, 3), (25, 23, 3),
    ], cast_right=False)

    # 3. Stepped Keyaki moss saddle + base moss tuft + tiny root-pocket toadstool
    _moss_cluster(mc, [(9, 4, 7, 5), (5, 4, 6, 5), (7, 2, 6, 4)])
    _moss_cluster(mc, [(22, 23, 6, 4)])
    mc.R(13, 24, 3, 1, "fungi", 3)
    mc.P(16, 24, "fungi", 2)
    mc.R(13, 25, 2, 1, "fungi", 2)
    mc.R(15, 25, 2, 1, "fungi", 1)
    mc.R(14, 26, 2, 2, "fungi", 3)

    mc.foot_shadow(3, 28, 24, h=2, mat="moss", t=0)
    return mc


def _lichen_patch(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, sage_core: bool = True) -> None:
    """Organic stepped 3-6px pale sage crustose/foliose lichen cluster (#b4c8b0 / #94b353 / #587937)."""
    mc.R(x, y + 1, w, max(2, h - 1), "stone", 3)
    mc.R(x + 1, y, max(2, w - 2), h, "stone", 3)
    mc.R(x + 1, y, max(2, w - 2), 1, "stone", 4)
    if sage_core and w >= 4 and h >= 3:
        mc.R(x + 1, y + 1, max(2, w - 3), 2, "moss", 5)
        mc.R(x + w - 2, y + h - 2, 2, 2, "moss", 4)
    else:
        mc.R(x + w - 2, y + 1, 2, 2, "moss", 4)


def build_rock_lichen_slab(ramps: PaletteRamps) -> MaterialCanvas:
    """4. bd-eco-rock-lichen-slab (32x32 px = 2x2 tiles, formClass=B, decal=False)."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Low wide base sedimentary plinth slab (y=17..27)
    _sculpt_boulder(
        mc,
        [(17, 4, 28), (18, 2, 30), (19, 1, 30), (20, 1, 30), (21, 2, 29), (22, 3, 28)],
        [(23, 1, 30), (24, 2, 30), (25, 3, 29), (26, 4, 28), (27, 6, 26)],
        split_x=17, seed=71, top_bright=2,
    )
    mc.R(3, 22, 13, 1, "stone", 3)
    mc.R(5, 25, 11, 1, "stone", 1)
    mc.R(16, 25, 11, 1, "stone", 0)

    # 2. Broad flat 3/4 middle slate table slab (y=9..18 = 10px flat top plane, y=19..22 layered riser)
    _sculpt_boulder(
        mc,
        [
            (9, 8, 25), (10, 6, 27), (11, 4, 28), (12, 3, 29), (13, 3, 29),
            (14, 3, 29), (15, 4, 28), (16, 5, 27), (17, 6, 26), (18, 7, 25),
        ],
        [(19, 3, 29), (20, 4, 28), (21, 5, 27), (22, 7, 25)],
        split_x=17, seed=83, top_bright=2,
    )
    mc.R(7, 23, 18, 1, "stone", 0)   # overhang shadow onto lower plinth terrace
    mc.R(7, 18, 13, 1, "stone", 4)   # crisp 1px sunlit front bevel rim of flat slab
    mc.R(20, 18, 5, 1, "stone", 3)
    mc.R(3, 12, 2, 5, "stone", 3)
    mc.R(14, 13, 5, 2, "stone", 1)   # weathered bedding fracture seam

    # 3. Low upper-left overlapping cap stratum plate (y=7..11 top, y=12 riser)
    _sculpt_boulder(
        mc,
        [(7, 8, 17), (8, 6, 19), (9, 6, 19), (10, 6, 18), (11, 7, 17)],
        [(12, 6, 18)],
        split_x=13, seed=97, top_bright=2,
    )
    mc.R(7, 11, 8, 1, "stone", 4)
    mc.R(7, 13, 10, 1, "stone", 1)

    # 4. Contiguous 3-6px pale sage crustose/foliose lichen clusters across flat slab tiers
    _lichen_patch(mc, 9, 8, 5, 3, sage_core=True)
    _lichen_patch(mc, 5, 14, 6, 3, sage_core=True)
    _lichen_patch(mc, 19, 10, 5, 3, sage_core=False)
    _lichen_patch(mc, 20, 14, 6, 3, sage_core=True)
    _lichen_patch(mc, 2, 19, 5, 3, sage_core=False)
    _lichen_patch(mc, 14, 15, 4, 3, sage_core=False)

    # Small damp-crevice moss tufts tucked at lower-right & back-right slab steps
    _moss_cluster(mc, [(21, 8, 5, 3)])
    _moss_cluster(mc, [(23, 22, 6, 4)])

    mc.foot_shadow(4, 27, 24, h=2, mat="moss", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = [
        ("bd-eco-rock-standing-moss", build_standing_moss),
        ("bd-eco-rock-fern-cluster", build_rock_fern_cluster),
        ("bd-eco-rock-root-grip-sm", build_rock_root_grip_sm),
        ("bd-eco-rock-lichen-slab", build_rock_lichen_slab),
    ]
    for piece_id, builder in targets:
        out_path = OUT_DIR / f"{piece_id}.png"
        mc = builder(ramps)
        mc.save(out_path)
        print(f"Generated {out_path} ({mc.w}x{mc.h})")


if __name__ == "__main__":
    main()
