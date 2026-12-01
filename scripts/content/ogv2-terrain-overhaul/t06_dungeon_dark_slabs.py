#!/usr/bin/env python3
"""T06 Generator: 5 Dungeon Slabs, Abyss Basalt, Citadel Brick & Obsidian Floors.

Produces 64x64 shared-seam (4x4 16x16 sub-cells) masters, 47 canonical curb-synthesized
cells + 16 body sub-cells (inset=0, zero green grass halo), dual-context grass+stone QA
cards, and manifest.json under `tiledata/beodeul-terrain-overhaul/t06/`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OGV2_ROOT = ROOT / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import (  # noqa: E402
    _rgb_to_oklab_l100,
    load_palette,
    pixel_sha256,
    verify_sprite,
)
from objectgen_v2.terrain import (  # noqa: E402
    CANON_47,
    Color,
    CurbRimSpec,
    _h32,
    compute_terrain_cells_digest,
    render_dual_context_qa_card,
    synthesize_curb_47,
    verify_shared_seam_64,
)

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
ANCHOR_DIR = ROOT / "tiledata" / "beodeul-terrain-overhaul" / "anchors"
OUT_ROOT = ROOT / "tiledata" / "beodeul-terrain-overhaul" / "t06"


def load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[Color]] = {}
    for k, hexes in raw.items():
        out[k] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


def _put_subcell_grid(subcells: list[list[list[Color]]]) -> Image.Image:
    """Assemble 16 (16x16) sub-cells into a 64x64 RGBA master and lock the 1px seam ring to b00."""
    s0 = subcells[0]
    for j in range(1, 16):
        sj = subcells[j]
        for k in range(16):
            sj[0][k] = s0[0][k]
            sj[15][k] = s0[15][k]
            sj[k][0] = s0[k][0]
            sj[k][15] = s0[k][15]

    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    for idx, grid in enumerate(subcells):
        tx = idx % 4
        ty = idx // 4
        for ly in range(16):
            for lx in range(16):
                px[tx * 16 + lx, ty * 16 + ly] = grid[ly][lx]
    return im


# ---------------------------------------------------------------------------
# 1. beodeul_ter_labyrinth_moss_slab
#    Weathered underground dungeon flagstones (pavement/lane L ~ 48..64, <= 17.5 dL)
#    with 16x8 staggered ashlar courses (8px running-bond offset), landmark-free b00,
#    and sparse muted-moss joint wisps strictly inside b01..b15 (m == 255).
# ---------------------------------------------------------------------------
def build_labyrinth_moss_slab(ramps: dict[str, list[Color]]) -> tuple[Image.Image, CurbRimSpec, str]:
    mortar = ramps["tarmac"][5]     # #615f6e (L=49.27)
    moss_dk = ramps["moss"][2]      # #566432 (L=47.88)
    moss_ol = ramps["flagstone"][2] # #605f52 (L=48.24)
    low = ramps["lane"][0]          # #6f6a7c (L=53.52)
    mid_a = ramps["pavement"][3]    # #767084 (L=55.76)
    mid_b = ramps["lane"][1]        # #7c7786 (L=57.88)
    hi = ramps["lane"][2]           # #85808d (L=60.85)
    spec = ramps["lane"][3]         # #8d8894 (L=63.50)

    # Clean 16x8 running-bond flagstones:
    # Course 0 (ly=12..15, 0..2) has vertical joint at lx=4.
    # Course 1 (ly=4..10) has vertical joint at lx=12 in b00 (exact 8px running-bond stagger!),
    # with subtle per-cell joint/split variation inside b01..b15.
    c1_joints: list[tuple[int, ...]] = [
        (12,),     # b00: exact 8px stagger vs Course-0 lx=4, 100% landmark-free!
        (11,),
        (12,),
        (13,),
        (12,),
        (5, 12),
        (11,),
        (12,),
        (13,),
        (12,),
        (11,),
        (5, 13),
        (12,),
        (11,),
        (13,),
        (12,),
    ]

    subcells: list[list[list[Color]]] = []
    for idx in range(16):
        grid = [[mid_b for _ in range(16)] for _ in range(16)]
        j_c0 = (4,)
        j_c1 = c1_joints[idx]

        for ly in range(16):
            in_c1 = 4 <= ly <= 10
            v_joints = j_c1 if in_c1 else j_c0
            for lx in range(16):
                if ly in (3, 11):
                    if idx == 0:
                        grid[ly][lx] = mortar if (lx + (0 if ly == 3 else 4)) % 8 != 0 else low
                    else:
                        grid[ly][lx] = mortar if (lx + idx + ly) % 6 != 0 else low
                    continue

                if lx in v_joints:
                    grid[ly][lx] = mortar
                    continue

                if idx == 0:
                    # b00: completely landmark-free, balanced weathered stone slabs (zero dots/pits/moss)
                    base_tone = mid_b if ((lx >= 4 and not in_c1) or (lx < 12 and in_c1)) else mid_a
                else:
                    blk_id = sum(1 for jx in v_joints if lx > jx)
                    base_tone = mid_a if ((blk_id + idx + (1 if in_c1 else 0)) % 2 == 0) else mid_b

                col = base_tone
                top_row = 4 if in_c1 else 12
                bot_row = 10 if in_c1 else 2
                left_of_vj = (lx - 1) in v_joints
                right_of_vj = (lx + 1) in v_joints

                if ly == top_row:
                    if idx > 0 and left_of_vj and (idx + lx) % 3 == 0 and 2 <= lx <= 13:
                        col = spec
                    else:
                        col = hi
                elif ly == bot_row:
                    col = low
                elif left_of_vj:
                    col = hi
                elif right_of_vj:
                    col = low
                else:
                    # Broad horizontal 4px weathered slab band (never 1px pit dots!)
                    if idx == 0:
                        if ly in (6, 14) and ((lx // 4 + (1 if in_c1 else 0)) % 2 == 0):
                            col = mid_a if base_tone == mid_b else mid_b
                    else:
                        h = _h32(lx // 4, ly // 2, idx * 19 + 5) % 7
                        if h == 0:
                            col = mid_a if base_tone == mid_b else mid_b
                        elif h == 1 and 2 <= lx <= 13 and 2 <= ly <= 13:
                            col = hi if base_tone == mid_b else low

                grid[ly][lx] = col

        # Strictly inside b01..b15 (NEVER b00!): sparse muted-olive moss wisps in mortar joints
        # and subtle hairline corner wear.
        if idx > 0:
            if idx in (1, 3, 6, 8, 10, 11, 14, 15):
                mx = j_c1[-1] - 1
                if 3 <= mx <= 12:
                    grid[3][mx] = moss_ol
                    grid[3][mx + 1] = moss_dk
                    if idx in (3, 10, 14):
                        grid[3][mx + 2] = moss_ol
                        grid[4][mx + 1] = moss_ol
            if idx in (2, 4, 7, 9, 12, 14):
                mx2 = 4 + (idx % 3)
                grid[11][mx2] = moss_dk
                grid[11][mx2 + 1] = moss_ol
                if idx in (4, 12):
                    grid[10][mx2] = moss_ol
            # Subtle hairline corner wear on select b01..b15 blocks
            if idx in (2, 5, 8, 11, 13, 15):
                cx = j_c1[0] + 1
                if 2 <= cx <= 12:
                    grid[4][cx] = low
                    grid[5][cx] = low

        subcells.append(grid)

    master = _put_subcell_grid(subcells)
    rim = CurbRimSpec(
        lip_light=spec,
        lip_mid=mid_a,
        lip_dark=mortar,
        inner_shade=low,
    )
    return master, rim, "Labyrinth Moss Flagstone"


# ---------------------------------------------------------------------------
# 2. beodeul_ter_abyss_basalt_ledge
#    Interlocking polygonal/hexagonal dark volcanic basalt column-top tiles
#    (asphalt/tarmac L ~ 30..48, <= 18.0 dL) with crisp top-left slate bevels.
# ---------------------------------------------------------------------------
def _torus_delta(a: int, b: int, period: int = 16) -> int:
    d = (a - b) % period
    if d > period // 2:
        d -= period
    return d


def build_abyss_basalt_ledge(ramps: dict[str, list[Color]]) -> tuple[Image.Image, CurbRimSpec, str]:
    cleft_dk = ramps["steel"][1]   # #30303f (L=31.56) - deep triple-junction vertex
    cleft = ramps["tarmac"][1]     # #3a3848 (L=34.93) - 1px polygonal basalt joint
    mid_a = ramps["tarmac"][2]     # #434151 (L=38.36) - dark basalt column face
    mid_b = ramps["tarmac"][3]     # #4c4a5a (L=41.72) - mid basalt column face
    hi = ramps["tarmac"][4]        # #565464 (L=45.37) - crisp top-left slate bevel
    glint = ramps["tarmac"][5]     # #615f6e (L=49.27) - sparse apex slate glint

    def hex_metric(dx: int, dy: int) -> int:
        # Crisp 2:1 pixel-art hexagon norm (vertical E/W sides + hexagonal N/S shoulders)
        return max(abs(dx) * 2, abs(dy) * 2 + abs(dx))

    # Distinct per-subcell interior shifts & column tone permutations -> 16/16 distinct subcells
    c2_shifts = (0, 1, -1, 0, 1, -1, 0, 1, -1, 0, 1, -1, 0, 1, -1, 0)
    c3_shifts = (0, 0, 1, -1, -1, 1, 1, -1, 0, 1, 0, -1, 1, 0, 1, -1)

    subcells: list[list[list[Color]]] = []
    for idx in range(16):
        centers = [
            (6, 0),
            (14, 0),
            ((2 + c2_shifts[idx]) % 16, 8),
            ((10 + c3_shifts[idx]) % 16, 8),
        ]
        col_tones = [
            mid_b if ((idx + c_i) % 2 == 0) else mid_a
            for c_i in range(4)
        ]

        owner = [[0] * 16 for _ in range(16)]
        for ly in range(16):
            for lx in range(16):
                best = min(
                    (
                        hex_metric(_torus_delta(lx, cx, 16), _torus_delta(ly, cy, 16)),
                        c_i,
                    )
                    for c_i, (cx, cy) in enumerate(centers)
                )
                owner[ly][lx] = best[1]

        # Single-pixel thin polygonal joint along N/W ownership transitions
        is_joint = [[False] * 16 for _ in range(16)]
        is_vertex = [[False] * 16 for _ in range(16)]
        for ly in range(16):
            for lx in range(16):
                cur = owner[ly][lx]
                up = owner[(ly - 1) % 16][lx]
                lf = owner[ly][(lx - 1) % 16]
                ul = owner[(ly - 1) % 16][(lx - 1) % 16]
                if cur != up or cur != lf:
                    is_joint[ly][lx] = True
                    if len({cur, up, lf, ul}) >= 3:
                        is_vertex[ly][lx] = True

        grid = [[mid_a for _ in range(16)] for _ in range(16)]
        for ly in range(16):
            for lx in range(16):
                if is_joint[ly][lx]:
                    grid[ly][lx] = cleft_dk if is_vertex[ly][lx] else cleft
                    continue

                c0 = owner[ly][lx]
                base = col_tones[c0]
                col = base

                n_joint = is_joint[(ly - 1) % 16][lx]
                w_joint = is_joint[ly][(lx - 1) % 16]
                s_joint = is_joint[(ly + 1) % 16][lx]
                e_joint = is_joint[ly][(lx + 1) % 16]

                if n_joint and w_joint:
                    col = glint if (2 <= lx <= 13 and 2 <= ly <= 13 and (idx + c0) % 2 == 0) else hi
                elif n_joint:
                    col = hi
                elif w_joint:
                    col = hi if base == mid_b else mid_b
                elif s_joint and e_joint:
                    col = cleft
                elif s_joint or e_joint:
                    col = mid_a
                else:
                    col = base

                grid[ly][lx] = col

        # Distinct per-cell volcanic cooling chip / facet accent inside (3..12, 3..12)
        fx = 3 + ((idx * 3) % 9)
        fy = 4 + ((idx * 5) % 8)
        if not is_joint[fy][fx]:
            grid[fy][fx] = cleft if grid[fy][fx] == mid_a else mid_a
            if fx + 1 <= 12 and not is_joint[fy][fx + 1]:
                grid[fy][fx + 1] = hi if (idx % 2 == 0) else mid_b

        subcells.append(grid)

    master = _put_subcell_grid(subcells)
    rim = CurbRimSpec(
        lip_light=glint,
        lip_mid=mid_b,
        lip_dark=cleft_dk,
        inner_shade=cleft,
    )
    return master, rim, "Abyss Basalt Column Ledge"


# ---------------------------------------------------------------------------
# 3. beodeul_ter_citadel_ash_brick
#    Dark gothic citadel ash-stone coursed bricks (steel/asphalt/pavement
#    L ~ 38..55, <= 18.0 dL, tight fortress brick bond + chiselled curb,
#    100% landmark-free & balanced-course b00).
# ---------------------------------------------------------------------------
def build_citadel_ash_brick(ramps: dict[str, list[Color]]) -> tuple[Image.Image, CurbRimSpec, str]:
    mortar_dk = ramps["tarmac"][2]   # #434151 (L=38.36)
    low_cool = ramps["steel"][2]     # #484a58 (L=41.26)
    mortar = ramps["asphalt"][3]     # #4c4a5a (L=41.72)
    mid_plum = ramps["pavement"][2]  # #5a546c (L=46.08)
    mid_ash = ramps["asphalt"][4]    # #615f6e (L=49.27)
    hi_steel = ramps["steel"][3]     # #646874 (L=51.80)
    arris = ramps["pavement"][3]     # #767084 (L=55.76)

    # 3 tight gothic fortress courses per 16px tile (horizontal beds at ly = 2, 7, 12).
    # Course 0 (ly=13..15, 0..1) has fixed 8px stretcher joints at (2, 10).
    # Course 1 (ly=3..6) and Course 2 (ly=8..11) stagger cleanly (~4px offset).
    bond_table: list[tuple[tuple[int, ...], tuple[int, ...]]] = [
        ((6, 14), (2, 10)),   # b00: clean 8px half-staggered fortress brick, zero landmarks!
        ((6, 13), (3, 11)),
        ((5, 13), (2, 10)),
        ((7, 14), (3, 11)),
        ((6, 14), (2, 9)),
        ((5, 12), (3, 10)),
        ((6, 13), (2, 10)),
        ((7, 14), (4, 11)),
        ((6, 14), (3, 10)),
        ((5, 13), (2, 11)),
        ((6, 13), (3, 10)),
        ((7, 14), (2, 10)),
        ((6, 14), (3, 11)),
        ((5, 12), (2, 10)),
        ((6, 13), (4, 11)),
        ((7, 14), (3, 10)),
    ]

    subcells: list[list[list[Color]]] = []
    for idx in range(16):
        grid = [[mid_ash for _ in range(16)] for _ in range(16)]
        c1_j, c2_j = bond_table[idx]

        def joints_for_course(cid: int) -> tuple[int, ...]:
            if cid == 0:
                return (2, 10)
            if cid == 1:
                return c1_j
            return c2_j

        for ly in range(16):
            if ly in (2, 7, 12):
                upper_cid = {2: 0, 7: 1, 12: 2}[ly]
                lower_cid = (upper_cid + 1) % 3
                uj = joints_for_course(upper_cid)
                lj = joints_for_course(lower_cid)
                for lx in range(16):
                    if lx in uj or lx in lj:
                        grid[ly][lx] = low_cool if idx == 0 else (mortar_dk if (lx + ly + idx) % 3 == 0 else low_cool)
                    else:
                        grid[ly][lx] = mortar
                continue

            if ly in (13, 14, 15, 0, 1):
                cid, rel_y, ch = 0, {13: 0, 14: 1, 15: 2, 0: 3, 1: 4}[ly], 5
            elif 3 <= ly <= 6:
                cid, rel_y, ch = 1, ly - 3, 4
            else:
                cid, rel_y, ch = 2, ly - 8, 4

            vj = joints_for_course(cid)
            for lx in range(16):
                if lx in vj:
                    grid[ly][lx] = low_cool if rel_y == ch - 1 else mortar
                    continue

                left_edge = (lx - 1) in vj
                right_edge = (lx + 1) in vj

                if idx == 0:
                    # b00: completely uniform brick lightness across all 3 courses, zero dots/splits!
                    if rel_y == 0:
                        col = hi_steel
                    elif rel_y == ch - 1:
                        col = mid_plum
                    elif left_edge:
                        col = hi_steel
                    elif right_edge:
                        col = mid_plum
                    else:
                        col = mid_ash
                else:
                    blk = sum(1 for jx in vj if lx > jx) % len(vj)
                    is_plum_brick = ((blk + cid + idx) % 4 == 0) and (2 <= lx <= 13 and 2 <= ly <= 13)
                    body = mid_plum if is_plum_brick else mid_ash
                    if rel_y == 0:
                        if left_edge and (cid + blk + idx) % 5 == 0 and 3 <= lx <= 12 and 3 <= ly <= 12:
                            col = arris
                        else:
                            col = mid_ash if is_plum_brick else hi_steel
                    elif rel_y == ch - 1:
                        col = low_cool if (right_edge and is_plum_brick) else mid_plum
                    elif left_edge and not is_plum_brick:
                        col = hi_steel
                    elif right_edge:
                        col = mid_plum
                    else:
                        col = body

                grid[ly][lx] = col

        # Sparse 1px weathering chip strictly inside b01..b15 (NEVER b00!)
        if idx in (2, 5, 8, 11, 14):
            sx = 4 + ((idx * 3) % 7)
            sy = 4 if (idx % 2 == 0) else 9
            if grid[sy][sx] not in (mortar, mortar_dk, low_cool):
                grid[sy][sx] = mid_plum

        subcells.append(grid)

    master = _put_subcell_grid(subcells)
    rim = CurbRimSpec(
        lip_light=arris,
        lip_mid=mid_ash,
        lip_dark=mortar_dk,
        inner_shade=low_cool,
    )
    return master, rim, "Citadel Ash Fortress Brick"


# ---------------------------------------------------------------------------
# 4. beodeul_ter_obsidian_altar_tile
#    Sleek, calm 16x8 staggered running-bond polished dark-obsidian sanctum slabs
#    (ink/pavement/asphalt L ~ 24..41, <= 17.5 dL) with restrained bevel sheen,
#    100% landmark-free b00, and subtle muted plum joint sheen strictly in b01..b15.
# ---------------------------------------------------------------------------
def build_obsidian_altar_tile(ramps: dict[str, list[Color]]) -> tuple[Image.Image, CurbRimSpec, str]:
    abyss = ramps["kuro"][1]         # #201e30 (L=24.61)
    joint_plum = ramps["ink"][1]     # #2b203f (L=27.25)
    obs_low = ramps["pavement"][0]   # #2a2640 (L=28.58)
    obs_dark = ramps["asphalt"][1]   # #2a2838 (L=28.61)
    plum_trim = ramps["ink"][2]      # #3d2f52 (L=33.71)
    obs_mid = ramps["asphalt"][2]    # #3a3848 (L=34.93)
    plum_sheen = ramps["pavement"][1]# #403a56 (L=36.68)
    inlay_warm = ramps["stone"][1]   # #4a3a52 (L=37.54)
    bevel_hi = ramps["tarmac"][2]    # #434151 (L=38.36)
    spec_glint = ramps["asphalt"][3] # #4c4a5a (L=41.72)

    # Calm 16x8 staggered running-bond grand sanctum slabs:
    # Course 0 (ly=12..15, 0..2): 1 vertical joint at lx=4.
    # Course 1 (ly=4..10): 1 vertical joint at lx=12 in b00 (exact 8px running-bond stagger),
    # gently varied (11, 12, 13) across b01..b15.
    c1_vj_table = (12, 11, 12, 13, 12, 11, 13, 12, 11, 12, 13, 12, 11, 13, 12, 11)

    subcells: list[list[list[Color]]] = []
    for idx in range(16):
        grid = [[obs_mid for _ in range(16)] for _ in range(16)]
        c0_vj = 4
        c1_vj = c1_vj_table[idx]

        for ly in range(16):
            in_c1 = 4 <= ly <= 10
            vj = c1_vj if in_c1 else c0_vj
            for lx in range(16):
                h_joint = ly in (3, 11)
                v_joint = lx == vj

                if h_joint and v_joint:
                    grid[ly][lx] = abyss if idx > 0 else joint_plum
                    continue
                if h_joint:
                    grid[ly][lx] = joint_plum if (lx + (0 if ly == 3 else 4)) % 4 != 0 else obs_low
                    continue
                if v_joint:
                    grid[ly][lx] = joint_plum
                    continue

                ry = (ly - 4) if in_c1 else ((ly - 12) % 16)
                left_of_vj = lx == (vj + 1) % 16
                right_of_vj = lx == (vj - 1) % 16

                # Restrained, silky satin dark-obsidian sheen across the 15x7 slab
                if ry == 0:
                    col = bevel_hi if (left_of_vj and idx > 0 and idx % 2 == 0) else plum_sheen
                elif ry == 6:
                    col = obs_dark if right_of_vj else obs_low
                elif left_of_vj:
                    col = plum_sheen if ry <= 3 else obs_mid
                elif right_of_vj:
                    col = obs_low
                elif ry in (1, 2):
                    col = obs_mid
                elif ry in (3, 4):
                    col = plum_trim if (idx > 0 and (idx + ry + (lx // 4)) % 5 == 0 and 2 <= lx <= 13) else obs_mid
                else:
                    col = obs_low

                grid[ly][lx] = col

        # Strictly inside b01..b15 (NEVER b00!): subtle horizontal 3-5px muted plum/indigo
        # joint glint hugging the mortar bevel (ly=4 or ly=10) so slab centers stay mirror-smooth!
        if idx > 0:
            sx = 2 + ((idx * 3) % 8)
            span = 3 + (idx % 3)
            on_upper_bevel = (idx % 2 == 1)
            by = 4 if on_upper_bevel else 10
            for dx in range(span):
                tx = sx + dx
                if 2 <= tx <= 13 and tx != c1_vj and (tx - 1) != c1_vj and (tx + 1) != c1_vj:
                    if on_upper_bevel:
                        grid[by][tx] = bevel_hi if dx == 1 else inlay_warm
                    else:
                        grid[by][tx] = plum_trim

        subcells.append(grid)

    master = _put_subcell_grid(subcells)
    rim = CurbRimSpec(
        lip_light=spec_glint,
        lip_mid=plum_sheen,
        lip_dark=abyss,
        inner_shade=joint_plum,
    )
    return master, rim, "Obsidian Sanctum Altar Slab"


# ---------------------------------------------------------------------------
# 5. beodeul_ground_corrupt_miasma
#    Seamless irregular polygonal demon-realm dark slate plates (ink/asphalt/pavement
#    L ~ 24..42, <= 18.0 dL): 100% landmark-free b00 (zero S-crack, zero horizontal
#    ladder line, zero magenta dots) + subtle muted dark-plum miasma joint glow
#    strictly inside b01..b15 (FRAME_SEAM = 0).
# ---------------------------------------------------------------------------
def build_corrupt_miasma(ramps: dict[str, list[Color]]) -> tuple[Image.Image, CurbRimSpec, str]:
    fissure_dk = ramps["kuro"][1]      # #201e30 (L=24.61)
    miasma_core = ramps["ink"][1]      # #2b203f (L=27.25) - deep dark-plum miasma joint
    obs_low = ramps["pavement"][0]     # #2a2640 (L=28.58)
    slate_low = ramps["asphalt"][1]    # #2a2838 (L=28.61) - neutral dark slate crevice
    miasma_rim = ramps["ink"][2]       # #3d2f52 (L=33.71) - muted dark-violet miasma haze
    slate_vio = ramps["concrete"][0]   # #3a3452 (L=34.50) - dark demon-slate tone A
    slate_mid = ramps["asphalt"][2]    # #3a3848 (L=34.93) - dark demon-slate tone B
    slate_up = ramps["pavement"][1]    # #403a56 (L=36.68) - weathered top-left rim
    plum_glow = ramps["stone"][1]      # #4a3a52 (L=37.54) - subtle muted-plum joint lip
    ridge_mid = ramps["tarmac"][2]     # #434151 (L=38.36) - upper rock plate bevel
    ridge_hi = ramps["asphalt"][3]     # #4c4a5a (L=41.72) - curb light

    def slate_metric(dx: int, dy: int) -> int:
        # Broader horizontal-biased octilinear norm -> organic irregular 5/6-sided rock plates
        # (distinct from abyss_basalt_ledge's upright hexagons, zero sin/cos blobs).
        return abs(dx) * 2 + abs(dy) * 3 + max(abs(dx), abs(dy))

    p2_dx = (0, 1, -1, 0, 1, -1, 0, 1, -1, 0, 1, -1, 0, 1, -1, 0)
    p3_dx = (0, 0, 1, -1, -1, 1, 1, -1, 0, 1, 0, -1, 1, 0, 1, -1)
    p2_dy = (0, 0, 0, 1, 0, -1, 1, 0, 0, -1, 1, 0, -1, 1, 0, 0)

    subcells: list[list[list[Color]]] = []
    for idx in range(16):
        # 2x2 staggered asymmetric demon-slate polygon centers on the 16x16 torus
        centers = [
            (5, 1),
            (13, 2),
            ((1 + p2_dx[idx]) % 16, (9 + p2_dy[idx]) % 16),
            ((9 + p3_dx[idx]) % 16, 10),
        ]
        plate_tones = [
            slate_mid if ((idx + c_i) % 2 == 0) else slate_vio
            for c_i in range(4)
        ]

        owner = [[0] * 16 for _ in range(16)]
        for ly in range(16):
            for lx in range(16):
                best = min(
                    (
                        slate_metric(_torus_delta(lx, cx, 16), _torus_delta(ly, cy, 16)),
                        c_i,
                    )
                    for c_i, (cx, cy) in enumerate(centers)
                )
                owner[ly][lx] = best[1]

        is_joint = [[False] * 16 for _ in range(16)]
        is_vertex = [[False] * 16 for _ in range(16)]
        for ly in range(16):
            for lx in range(16):
                cur = owner[ly][lx]
                up = owner[(ly - 1) % 16][lx]
                lf = owner[ly][(lx - 1) % 16]
                ul = owner[(ly - 1) % 16][(lx - 1) % 16]
                if cur != up or cur != lf:
                    is_joint[ly][lx] = True
                    if len({cur, up, lf, ul}) >= 3:
                        is_vertex[ly][lx] = True

        grid = [[slate_mid for _ in range(16)] for _ in range(16)]
        for ly in range(16):
            for lx in range(16):
                if is_joint[ly][lx]:
                    if idx == 0:
                        # b00: calm neutral dark-slate crevices, zero glowing/magenta pixels!
                        grid[ly][lx] = obs_low if (lx + ly) % 2 == 0 else slate_low
                    else:
                        grid[ly][lx] = fissure_dk if (is_vertex[ly][lx] and 2 <= lx <= 13 and 2 <= ly <= 13) else slate_low
                    continue

                c0 = owner[ly][lx]
                base = plate_tones[c0]
                n_j = is_joint[(ly - 1) % 16][lx]
                w_j = is_joint[ly][(lx - 1) % 16]
                s_j = is_joint[(ly + 1) % 16][lx]
                e_j = is_joint[ly][(lx + 1) % 16]

                if n_j and w_j:
                    col = ridge_mid
                elif n_j:
                    col = slate_up if base == slate_vio else ridge_mid
                elif w_j:
                    col = slate_up
                elif s_j or e_j:
                    col = slate_vio if idx == 0 else (obs_low if (s_j and e_j) else slate_vio)
                else:
                    col = base

                grid[ly][lx] = col

        # Strictly inside b01..b15 (NEVER b00!): muted, low-contrast dark-plum/violet
        # miasma seepage along 1-2 recessed crevice segments inside (3..12, 3..12).
        if idx > 0:
            vx = 4 + ((idx * 3) % 6)
            vy = 4 + ((idx * 2) % 6)
            tinted = 0
            for ly in range(vy, min(13, vy + 5)):
                for lx in range(vx, min(13, vx + 6)):
                    if is_joint[ly][lx]:
                        grid[ly][lx] = miasma_core
                        if ly - 1 >= 2 and not is_joint[ly - 1][lx]:
                            grid[ly - 1][lx] = miasma_rim
                        if ly + 1 <= 13 and not is_joint[ly + 1][lx]:
                            grid[ly + 1][lx] = plum_glow if tinted == 1 else miasma_rim
                        tinted += 1
                        if tinted >= 4:
                            break
                if tinted >= 4:
                    break

        subcells.append(grid)

    master = _put_subcell_grid(subcells)
    rim = CurbRimSpec(
        lip_light=ridge_hi,
        lip_mid=slate_up,
        lip_dark=fissure_dk,
        inner_shade=obs_low,
    )
    return master, rim, "Corrupt Miasma Demon Slate"


def main() -> int:
    ramps = load_ramps()
    allowed_rgb = load_palette(PALETTE_PATH)
    grass_16 = Image.open(ANCHOR_DIR / "bg_grass_16.png").convert("RGBA")
    stone_16 = Image.open(ANCHOR_DIR / "bg_stone_16.png").convert("RGBA")

    masters_dir = OUT_ROOT / "masters"
    cells_root = OUT_ROOT / "cells"
    qa_dir = OUT_ROOT / "qa"
    masters_dir.mkdir(parents=True, exist_ok=True)
    cells_root.mkdir(parents=True, exist_ok=True)
    qa_dir.mkdir(parents=True, exist_ok=True)

    builders = [
        ("beodeul_ter_labyrinth_moss_slab", 17.5, build_labyrinth_moss_slab, 101),
        ("beodeul_ter_abyss_basalt_ledge", 18.0, build_abyss_basalt_ledge, 203),
        ("beodeul_ter_citadel_ash_brick", 18.0, build_citadel_ash_brick, 307),
        ("beodeul_ter_obsidian_altar_tile", 17.5, build_obsidian_altar_tile, 409),
        ("beodeul_ground_corrupt_miasma", 18.0, build_corrupt_miasma, 503),
    ]

    manifest_entries: list[dict[str, object]] = []
    errors_total = 0

    for item_id, max_dl_cap, fn, curb_seed in builders:
        master_im, rim, title = fn(ramps)
        master_path = masters_dir / f"{item_id}.png"
        master_im.save(master_path)

        rep = verify_shared_seam_64(
            master_path,
            allowed_rgb,
            is_liquid=False,
            max_oklab_dl=max_dl_cap,
            max_adj_dl=3.2,
            max_seam_ratio=1.35,
        )
        px = master_im.load()
        assert px is not None
        ls = [_rgb_to_oklab_l100(*px[x, y][:3]) for y in range(64) for x in range(64)]
        l_min, l_max = min(ls), max(ls)

        cells, bodies = synthesize_curb_47(master_im, rim, seed=curb_seed)
        item_cells_dir = cells_root / item_id
        item_cells_dir.mkdir(parents=True, exist_ok=True)

        cell_violations = 0
        for m in CANON_47:
            cp = item_cells_dir / f"m{m:03d}.png"
            cells[m].save(cp)
            crep = verify_sprite(cp, allowed_rgb, forbid_pure_black=True)
            if not crep.ok or crep.opaque_pixels != 256:
                cell_violations += 1
        for bi, b_im in enumerate(bodies):
            bp = item_cells_dir / f"b{bi:02d}.png"
            b_im.save(bp)
            brep = verify_sprite(bp, allowed_rgb, forbid_pure_black=True)
            if not brep.ok or brep.opaque_pixels != 256:
                cell_violations += 1

        qa_card = render_dual_context_qa_card(
            item_id,
            title,
            [(cells, bodies)],
            grass_16,
            stone_16,
        )
        qa_rel = f"qa/{item_id}.png"
        qa_path = OUT_ROOT / qa_rel
        qa_card.save(qa_path)

        ok = rep.ok and (cell_violations == 0)
        if not ok:
            errors_total += 1
        status = "PASS" if ok else "FAIL"
        print(
            f"[{status}] {item_id:35s} L={l_min:4.1f}..{l_max:4.1f} "
            f"dL={rep.oklab_dl_span:4.1f}/{max_dl_cap:4.1f} adj={rep.adj_oklab_dl:4.2f} "
            f"seam={rep.subcell_seam_ratio:4.2f} b00_dL={rep.b00_body_l_diff:4.2f} "
            f"gradR={rep.b00_body_grad_ratio:4.2f} sub={rep.distinct_subcells:2d} cv={cell_violations}"
        )
        if rep.errors:
            for e in rep.errors:
                print(f"   ERR: {e}")

        m_rel = f"masters/{item_id}.png"
        manifest_entries.append(
            {
                "id": item_id,
                "frames": 1,
                "fps": 0,
                "qaCard": qa_rel,
                "masterSha256": rep.pixel_sha256,
                "qaCardSha256": pixel_sha256(qa_path),
                "masters": [m_rel],
                "masterSha256s": {m_rel: rep.pixel_sha256},
                "cellsSha256": compute_terrain_cells_digest(OUT_ROOT / "cells", item_id, 1),
            }
        )

    manifest_path = OUT_ROOT / "manifest.json"
    manifest_path.write_text(
        json.dumps({"terrains": manifest_entries}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote manifest -> {manifest_path} (errors={errors_total})")
    return 1 if errors_total else 0


if __name__ == "__main__":
    raise SystemExit(main())
