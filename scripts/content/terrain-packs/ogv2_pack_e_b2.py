#!/usr/bin/env python3
"""1-Pass object-gen-v2 Carbon Medium remake for Pack E Batch 2 (6 Indoor Floor 8-Way 47-Blob Autotiles).

Uses the genuine `objectgen_v2.terrain` 64x64 4x4 shared-seam master pipeline (`b00..b15`,
16 distinct 16x16 subcells sharing exact RGBA border pixels at `x in {0, 15}` and `y in {0, 15}`)
and `synthesize_curb_47(..., CurbRimSpec(...))` (`inset=0`, crisp indoor trim borders with ZERO green grass).

Targets (overwrite in-place under `tiledata/modern-city/global2000/terrain_packs/pack_e_biomes/<slug>/`):
  1. wood-parquet     — Warm oak/cedar running-bond hardwood floorboards (`outerKind="dark_overgrown"`)
  2. tatami-mat       — Japanese 2:1 staggered igusa rush tatami mats & dark brocade heri (`outerKind="overgrown_earth"`)
  3. marble-floor     — Large honed pale Carrara marble flagstones & delicate mineral veins (`outerKind="tech_deck"`)
  4. checker-tile     — Classic muted cafe/diner warm-ivory & cool-slate 8x8 ceramic tiles (`outerKind="tech_deck"`)
  5. red-carpet       — Plush crimson palace damask velvet carpet with warm gold-braid border (`outerKind="tech_deck"`)
  6. factory-concrete — Smooth troweled industrial epoxy concrete slabs, faint joints & subtle oil wear (`outerKind="tech_deck"`)

Outputs:
  - 64x64 shared-seam masters: `<VQA_OUT_DIR>/<slug>_master64.png`
  - 53 PNGs per slug folder:   `m_000.png..m_255.png` (47) + `v_0.png..v_4.png` (5) + `outer.png` (1)
  - 3x live QA sheets:         `<VQA_OUT_DIR>/<slug>_sheet.png`
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
OGV2_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import load_palette  # noqa: E402
from objectgen_v2.terrain import (  # noqa: E402
    CANON_47,
    DIRS,
    CurbRimSpec,
    synthesize_curb_47,
    verify_shared_seam_64,
)
from objectgen_v2.terrain_packs import (  # noqa: E402
    make_outer_tex,
    rc,
    render_terrain_qa_sheet,
    tile_contrast_metrics,
    verify_terrain_pack_dir,
)

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
PACK_E_DIR = (
    REPO_ROOT
    / "tiledata"
    / "modern-city"
    / "global2000"
    / "terrain_packs"
    / "pack_e_biomes"
)
VQA_OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/terrain_packs_vqa/carbon_pack_ae/pack_e"
)
CHARSET_PATH = REPO_ROOT / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"

T = 16
RGBA = tuple[int, int, int, int]

INDOOR_SPECS: tuple[dict[str, Any], ...] = (
    {
        "slug": "wood-parquet",
        "outerKind": "dark_overgrown",
        "seed": 101,
        "variant_indices": (0, 1, 6, 11, 14),
    },
    {
        "slug": "tatami-mat",
        "outerKind": "overgrown_earth",
        "seed": 203,
        "variant_indices": (0, 1, 5, 10, 14),
    },
    {
        "slug": "marble-floor",
        "outerKind": "tech_deck",
        "seed": 307,
        "variant_indices": (0, 1, 5, 10, 14),
    },
    {
        "slug": "checker-tile",
        "outerKind": "tech_deck",
        "seed": 409,
        "variant_indices": (0, 1, 5, 10, 14),
    },
    {
        "slug": "red-carpet",
        "outerKind": "tech_deck",
        "seed": 503,
        # b00 is plush diagonal velvet lattice; odd-parity (1, 4, 6, 3) carry staggered 32px damask medallions!
        "variant_indices": (0, 1, 4, 6, 3),
    },
    {
        "slug": "factory-concrete",
        "outerKind": "tech_deck",
        "seed": 607,
        "variant_indices": (0, 1, 5, 10, 14),
    },
)


def h2(x: int, y: int, seed: int = 0) -> int:
    """Deterministic non-periodic 2D hash returning 0..255."""
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def _stamp_shared_border(subcells: list[np.ndarray]) -> Image.Image:
    """Enforce exact RGBA border ring parity (`b01..b15` match `b00` on `x in {0,15}`, `y in {0,15}`)
    and assemble the 16 subcells into a 64x64 RGBA master."""
    assert len(subcells) == 16
    b00 = subcells[0]
    master = np.zeros((64, 64, 4), dtype=np.uint8)
    for j in range(16):
        cell = subcells[j].copy()
        if j > 0:
            cell[0, :] = b00[0, :]
            cell[15, :] = b00[15, :]
            cell[:, 0] = b00[:, 0]
            cell[:, 15] = b00[:, 15]
        tx, ty = j % 4, j // 4
        master[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16] = cell
    return Image.fromarray(master, "RGBA")


def _curb_rim_for_slug(slug: str) -> CurbRimSpec:
    if slug == "wood-parquet":
        return CurbRimSpec(
            lip_light=rc("cedar", 4),
            lip_mid=rc("cedar", 3),
            lip_dark=rc("wood", 3),
            inner_shade=rc("cedar", 2),
        )
    if slug == "tatami-mat":
        return CurbRimSpec(
            lip_light=rc("cedar", 4),
            lip_mid=rc("cedar", 3),
            lip_dark=rc("wood", 3),
            inner_shade=rc("cedar", 2),
        )
    if slug == "marble-floor":
        return CurbRimSpec(
            lip_light=rc("coolwhite", 5),
            lip_mid=rc("coolwhite", 3),
            lip_dark=rc("coolwhite", 1),
            inner_shade=rc("coolwhite", 2),
        )
    if slug == "checker-tile":
        return CurbRimSpec(
            lip_light=rc("concrete", 5),
            lip_mid=rc("concrete", 3),
            lip_dark=rc("pavement", 2),
            inner_shade=rc("pavement", 3),
        )
    if slug == "red-carpet":
        # Ornate warm gold-braid perimeter border with rich crimson velvet binding
        return CurbRimSpec(
            lip_light=rc("yellow", 3),
            lip_mid=rc("red", 2),
            lip_dark=rc("aka", 1),
            inner_shade=rc("yellow", 2),
        )
    if slug == "factory-concrete":
        return CurbRimSpec(
            lip_light=rc("ibushi", 6),
            lip_mid=rc("concrete", 3),
            lip_dark=rc("pavement", 2),
            inner_shade=rc("concrete", 2),
        )
    raise ValueError(f"Unknown slug: {slug}")


# ---------------------------------------------------------------------------
# 1. wood-parquet — Staggered Running-Bond Warm Oak/Cedar Hardwood Floorboards
# ---------------------------------------------------------------------------

def _build_wood_parquet_master() -> Image.Image:
    # Cohesive warm oak/cedar chord (zero loud orange bricks!): L in [50.4 .. 64.9], span = 14.5 <= 20.0
    c_groove_deep = rc("earth", 1)      # #7e5c44 L=50.4 Y=99 (mitered joint pocket)
    c_groove = rc("cha", 4)             # #95593f L=52.6 Y=104 (fitted warm plank groove)
    c_oak_earth = rc("earth", 2)        # #8d6b4f L=55.5 Y=114 (muted heartwood plank)
    c_oak_mid = rc("cedar", 3)          # #9a7048 L=57.9 Y=120 (main warm oak plank body)
    c_oak_soft = rc("earth", 3)         # #9c7a5a L=60.4 Y=129 (honed oak plank body B)
    c_sheen = rc("cha", 5)              # #b47a4c L=62.9 Y=134 (warm natural wood-grain sheen)
    c_glint = rc("earth", 4)            # #a98866 L=64.9 Y=142 (subtle chamfer glint)

    # 16 distinct staggered running-bond vertical butt-joint tuples (all strictly in 3..12
    # so floorboards span across x=15 -> x=0 tile boundaries at variable 12..24px lengths!)
    course_joints: tuple[tuple[int, int, int, int], ...] = (
        (5, 12, 3, 10),
        (9, 4, 11, 6),
        (4, 10, 6, 12),
        (11, 5, 9, 3),
        (6, 12, 4, 10),
        (10, 3, 8, 4),
        (3, 9, 5, 11),
        (12, 6, 10, 5),
        (7, 12, 4, 9),
        (4, 9, 11, 5),
        (11, 5, 3, 9),
        (5, 10, 12, 6),
        (8, 3, 10, 4),
        (6, 11, 4, 10),
        (10, 5, 11, 3),
        (7, 3, 9, 12),
    )

    edge_course_tones = (c_oak_mid, c_oak_earth, c_oak_mid, c_oak_soft)
    alt_plank_tones = (c_oak_soft, c_oak_mid, c_oak_earth, c_oak_mid)

    subcells: list[np.ndarray] = []
    for j in range(16):
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        jts = course_joints[j]

        for y in range(T):
            course = y // 4
            ly = y % 4
            jx = jts[course]
            edge_tone = edge_course_tones[course]
            inner_alt = alt_plank_tones[(course + j) % 4]

            if ly == 0:
                # Soft warm tongue-and-groove horizontal plank seam
                for x in range(T):
                    if x not in (0, 15) and x == jx:
                        arr[y, x] = c_groove_deep
                    elif (x + course * 3) % 4 == 1:
                        arr[y, x] = c_oak_earth
                    else:
                        arr[y, x] = c_groove
                continue

            for x in range(T):
                if x in (0, 15):
                    if y == 15:
                        arr[y, x] = c_oak_earth
                    elif ly == 1:
                        arr[y, x] = c_oak_soft if course in (0, 3) else c_oak_mid
                    else:
                        arr[y, x] = edge_tone
                    continue

                if x == jx:
                    # Clean mitered vertical board butt-joint
                    arr[y, x] = c_groove_deep if ly == 3 else c_groove
                    continue

                # Gentle 1-step plank tone variation between left & right boards
                if x <= 1 or x >= 14:
                    body = edge_tone
                else:
                    is_right = x > jx
                    body = inner_alt if (is_right ^ (j % 2 == 1)) else edge_tone

                # Long horizontal wood-grain fibers (5-7px smooth streaks, zero patchy blocks)
                grain_phase = (x + j * 3 + course * 5) % 8
                if ly == 1:
                    if x == jx + 1:
                        arr[y, x] = c_glint
                    elif grain_phase in (1, 2, 3):
                        arr[y, x] = c_sheen if body == c_oak_soft else c_oak_soft
                    else:
                        arr[y, x] = body
                elif ly == 2:
                    if grain_phase in (4, 5, 6):
                        arr[y, x] = c_sheen if body != c_oak_earth else c_oak_mid
                    elif grain_phase == 0 and 3 <= x <= 12:
                        arr[y, x] = c_oak_earth
                    else:
                        arr[y, x] = body
                else:  # ly == 3
                    if x == jx - 1 and 2 <= x <= 13:
                        arr[y, x] = c_groove
                    elif grain_phase in (2, 3):
                        arr[y, x] = c_oak_earth
                    else:
                        arr[y, x] = body

        # Subtle natural heartwood grain eye on select interior planks (unique per subcell j)
        knot_x = 3 + ((j * 5 + 2) % 9)
        knot_c = (j * 3 + 1) % 4
        if abs(knot_x - jts[knot_c]) >= 2:
            ky = knot_c * 4 + 2
            arr[ky, knot_x] = c_groove
            if knot_x + 1 <= 13 and knot_x + 1 != jts[knot_c]:
                arr[ky, knot_x + 1] = c_sheen

        subcells.append(arr)

    return _stamp_shared_border(subcells)


# ---------------------------------------------------------------------------
# 2. tatami-mat — Continuous Horizontal Igusa Rush Weave & Indigo Brocade Heri
# ---------------------------------------------------------------------------

def _build_tatami_mat_master() -> Image.Image:
    # Rush weave uses straw[3]/straw[2]/moss[3] ONLY (ZERO pink/red/cream speckles!).
    # Continuous horizontal dark-indigo heri cloth binding strips along y=0 and y=15
    # across ALL b00..b15 (ZERO dead-end vertical heri lines!).
    # Oklab L window: [51.9 .. 69.0] -> span = 17.1 <= 20.0
    c_rush_gold = rc("straw", 3)        # #aa9c5c L=69.0 (golden woven igusa straw)
    c_rush_olive = rc("moss", 3)        # #768644 L=59.2 (olive igusa reed course)
    c_rush_warp = rc("straw", 2)        # #857644 L=56.8 (shaded reed warp stitch)
    c_heri_deep = rc("kawara", 4)       # #6a7592 L=56.4 (deep indigo-slate brocade cloth)
    c_heri_mid = rc("tile", 4)          # #7088a0 L=61.7 (woven indigo brocade weave)
    c_heri_hi = rc("kawara", 5)         # #8a94a8 L=66.5 (subtle kikko brocade thread)

    subcells: list[np.ndarray] = []
    for j in range(16):
        arr = np.zeros((T, T, 4), dtype=np.uint8)

        for y in range(T):
            for x in range(T):
                if y == 0:
                    # Lower half of continuous 2px horizontal woven dark-indigo heri cloth strip
                    if x % 4 == 2:
                        arr[y, x] = c_heri_hi
                    elif x % 4 == 0:
                        arr[y, x] = c_heri_deep
                    else:
                        arr[y, x] = c_heri_mid
                    continue

                if y == 15:
                    # Upper half of continuous 2px horizontal woven dark-indigo heri cloth strip
                    if x % 4 == 0:
                        arr[y, x] = c_heri_hi
                    elif x % 4 == 2:
                        arr[y, x] = c_heri_deep
                    else:
                        arr[y, x] = c_heri_mid
                    continue

                # Shared vertical tile seams (x=0, x=15): clean continuous horizontal rush courses!
                if x in (0, 15):
                    arr[y, x] = c_rush_olive if (y in (5, 10) and x == 0) else c_rush_gold
                    continue

                # Interior y in 1..14, x in 1..14: smooth horizontal igusa rush-straw reed courses
                # using straw[3]/straw[2]/moss[3] ONLY (3-px horizontal reed strokes, ZERO 1px dots or pink speckles!)
                if y in (3, 7, 11):
                    # Smooth 3px horizontal olive reed strokes drifting organically across b00..b15
                    phase = (x + j * 3 + (y // 4) * 5) % 10
                    if phase in (1, 2, 3):
                        arr[y, x] = c_rush_warp if (phase == 2 and y == 7) else c_rush_olive
                    else:
                        arr[y, x] = c_rush_gold
                else:
                    arr[y, x] = c_rush_gold

        # Guaranteed distinctness across all 16 subcells via subtle 2px horizontal reed stroke
        nx = 2 + ((j * 3 + 1) % 10)
        ny = 2 + ((j % 4) * 3)  # y in {2, 5, 8, 11}, well clear of heri
        arr[ny, nx] = c_rush_olive
        arr[ny, nx + 1] = c_rush_warp if (j % 2 == 0) else c_rush_olive

        subcells.append(arr)

    return _stamp_shared_border(subcells)


# ---------------------------------------------------------------------------
# 3. marble-floor — Unified 16x16 Honed Cool-Pearl Carrara Marble Slabs
# ---------------------------------------------------------------------------

def _build_marble_floor_master() -> Image.Image:
    # Unified cool-white / pale-pearl honed marble chord across ALL b00..b15
    # (ZERO warm beige rectangular patches, ZERO vertical split panels, ZERO 45-deg dotted lines!).
    # Oklab L window: [83.8 .. 95.8] -> span = 12.0 <= 20.0; calmness std <= 8.0, grad <= 5.5
    c_grout = rc("coolwhite", 3)        # #c4cad6 L=83.8 Y=202 (recessed grout & deepest vein wisp)
    c_vein_soft = rc("white", 3)        # #d0ccd4 L=85.1 Y=206 (delicate grey-pearl mineral vein)
    c_body_cool = rc("coolwhite", 4)    # #dde2e8 L=91.1 Y=225 (primary honed cool-white slab)
    c_body_pearl = rc("white", 4)       # #e4e0e2 L=91.0 Y=225 (pale-pearl calcite clouding)
    c_sheen = rc("white", 5)            # #f2eeea L=95.1 Y=239 (soft honed marble sheen)
    c_glint = rc("coolwhite", 5)        # #eef2f2 L=95.8 Y=241 (whisper-soft top/left bevel highlight)

    # 16 organic curving & gently branching mineral vein pixel paths (all recessed in 2..13,
    # shallow meandering curves & delicate Y-forks — never straight 45-deg diagonal dotted lines!)
    vein_specs: tuple[tuple[tuple[tuple[int, int], ...], tuple[tuple[int, int], ...]], ...] = (
        # b00: ultra-calm shallow curving drift so border/corridor tiles never diagonal-stripe
        (((3, 6), (4, 6), (5, 7), (6, 7), (7, 8)), ((10, 10), (11, 10), (12, 11))),
        # b01: gentle S-curve + short upper fork
        (((2, 5), (3, 5), (4, 6), (5, 6), (6, 7), (7, 8), (8, 8), (9, 9)), ((6, 7), (7, 6), (8, 5))),
        # b02: high shallow arch + lower drift
        (((3, 4), (4, 4), (5, 3), (6, 3), (7, 4), (8, 4), (9, 5)), ((8, 11), (9, 11), (10, 12), (11, 12))),
        # b03: lower meandering curve + fork
        (((2, 10), (3, 10), (4, 9), (5, 9), (6, 10), (7, 11), (8, 11)), ((5, 9), (6, 8), (7, 8))),
        # b04: soft horizontal-leaning wave across mid-slab
        (((3, 7), (4, 7), (5, 8), (6, 8), (7, 7), (8, 7), (9, 6), (10, 6)), ((8, 7), (9, 8), (10, 9))),
        # b05: upper-right curving wisp + lower-left wisp
        (((7, 3), (8, 4), (9, 4), (10, 5), (11, 5), (12, 6)), ((3, 11), (4, 11), (5, 12), (6, 12))),
        # b06: gentle C-curve fork
        (((4, 4), (5, 5), (6, 5), (7, 6), (8, 6), (9, 6), (10, 7)), ((7, 6), (6, 7), (5, 8))),
        # b07: low sweeping mineral ribbon
        (((3, 11), (4, 10), (5, 10), (6, 9), (7, 9), (8, 10), (9, 10), (10, 11)), ((7, 9), (8, 8))),
        # b08: twin soft horizontal wisps
        (((2, 4), (3, 4), (4, 5), (5, 5), (6, 5)), ((8, 9), (9, 9), (10, 10), (11, 10), (12, 10))),
        # b09: gentle meandering fork from left
        (((2, 8), (3, 8), (4, 7), (5, 7), (6, 6), (7, 6), (8, 5)), ((5, 7), (6, 8), (7, 9), (8, 9))),
        # b10: mid-right Y-vein
        (((5, 5), (6, 5), (7, 6), (8, 7), (9, 7), (10, 8), (11, 8)), ((8, 7), (9, 6), (10, 5))),
        # b11: soft upper drift + lower-right hook
        (((3, 3), (4, 4), (5, 4), (6, 4), (7, 5)), ((9, 10), (10, 11), (11, 11), (12, 10), (13, 10))),
        # b12: calm central S-wisp
        (((3, 9), (4, 9), (5, 8), (6, 8), (7, 8), (8, 7), (9, 7), (10, 8)), ((6, 8), (7, 9), (8, 10))),
        # b13: delicate forked wisp upper-left to mid
        (((2, 6), (3, 6), (4, 5), (5, 5), (6, 6), (7, 6)), ((5, 5), (6, 4), (7, 4), (8, 3))),
        # b14: broad shallow curve lower-mid
        (((4, 11), (5, 11), (6, 10), (7, 10), (8, 9), (9, 9), (10, 9), (11, 10)), ((8, 9), (7, 8))),
        # b15: soft counter-curve
        (((4, 5), (5, 6), (6, 6), (7, 6), (8, 5), (9, 5), (10, 4)), ((7, 6), (8, 7), (9, 8))),
    )

    subcells: list[np.ndarray] = []
    for j in range(16):
        arr = np.zeros((T, T, 4), dtype=np.uint8)

        # 1. Unified honed cool-white / pale-pearl slab body (smooth flat honed stone, ZERO corner triangles!)
        cx_cloud = 4.5 + ((j * 3) % 7)
        cy_cloud = 4.5 + ((j * 5) % 7)
        for y in range(T):
            for x in range(T):
                dist2 = (x - cx_cloud) ** 2 + (y - cy_cloud) ** 2 * 1.3
                if dist2 <= 18.0:
                    arr[y, x] = c_body_pearl
                else:
                    arr[y, x] = c_body_cool

        # 2. Shared 16x16 ashlar marble tile grid across ALL b00..b15:
        #    - y=0 and x=0: whisper-soft recessed grey-pearl grout joint
        #    - y=1 and x=1: whisper-soft honed top-left specular bevel
        #    - y=15 and x=15: clean honed cool-white slab margin
        for k in range(T):
            arr[15, k] = c_body_cool if (k % 4 != 2) else c_body_pearl
            arr[k, 15] = c_body_cool if (k % 4 != 1) else c_body_pearl

        for k in range(1, T):
            if k % 3 == 2:
                arr[0, k] = c_body_cool
                arr[k, 0] = c_body_cool
            else:
                arr[0, k] = c_vein_soft
                arr[k, 0] = c_vein_soft
        arr[0, 0] = c_grout

        for k in range(1, 15):
            arr[1, k] = c_sheen if (k % 3 != 2) else c_body_cool
            arr[k, 1] = c_sheen if (k % 3 != 2) else c_body_cool
        arr[1, 1] = c_glint

        # 3. Delicate organic curving & branching grey-pearl mineral veins recessed inside [2..13]
        main_vein, branch_vein = vein_specs[j]
        mid_i = len(main_vein) // 2
        for idx, (vx, vy) in enumerate(main_vein):
            is_core = (idx == mid_i) and len(main_vein) >= 6
            arr[vy, vx] = c_grout if is_core else c_vein_soft
            if vy + 1 <= 13 and tuple(arr[vy + 1, vx]) not in (c_vein_soft, c_grout):
                arr[vy + 1, vx] = c_sheen if (idx == mid_i) else c_body_pearl
        for vx, vy in branch_vein:
            if tuple(arr[vy, vx]) != c_grout:
                arr[vy, vx] = c_vein_soft

        subcells.append(arr)

    return _stamp_shared_border(subcells)


# ---------------------------------------------------------------------------
# 4. checker-tile — Classic Muted Warm-Ivory & Cool-Slate 8x8 Ceramic Checker
# ---------------------------------------------------------------------------

def _build_checker_tile_master() -> Image.Image:
    # Low-contrast chromatic checker chord: L in [66.5 .. 78.9] -> span = 12.4 <= 20.0
    # Sleek uniform glazed warm-stone vs cool-slate 8x8 ceramic tiles (zero blotchy pink speckles!)
    c_warm_hi = rc("stone", 5)          # #c4b8ac L=78.9 Y=186 (micro-specular ceramic glaze glint)
    c_warm_alt = rc("flagstone", 5)     # #bab8a0 L=77.8 Y=182 (warm ivory sheen)
    c_warm_body = rc("pavement", 5)     # #b2aca8 L=74.8 Y=173 (warm cafe ceramic body)
    c_warm_bevel = rc("concrete", 4)    # #b0aaa6 L=74.2 Y=171 (warm check lower-right bevel)

    c_grout_lt = rc("lane", 5)          # #a09ba1 L=69.6 Y=157 (soft neutral mortar)
    c_grout_dk = rc("ibushi", 5)        # #9c9ca0 L=69.4 Y=156 (soft mortar intersection)

    c_cool_hi = rc("tile", 5)           # #92a8b8 L=72.0 Y=163 (cool slate glaze specular glint)
    c_cool_body = rc("kuro", 6)         # #949aa2 L=68.4 Y=153 (cool pewter-slate ceramic body)
    c_cool_bevel = rc("kawara", 5)      # #8a94a8 L=66.5 Y=147 (cool slate lower-right bevel)

    subcells: list[np.ndarray] = []
    for j in range(16):
        arr = np.zeros((T, T, 4), dtype=np.uint8)

        for y in range(T):
            for x in range(T):
                qx, qy = x // 8, y // 8
                lx, ly = x % 8, y % 8
                is_warm = ((qx + qy) % 2) == 0

                # Soft 1px ceramic grout lines at lx == 0 and ly == 0
                if lx == 0 or ly == 0:
                    if lx == 0 and ly == 0:
                        arr[y, x] = c_grout_dk
                    else:
                        arr[y, x] = c_grout_lt if ((x + y) % 2 == 0) else c_grout_dk
                    continue

                if is_warm:
                    if (lx == 1 and ly in (1, 2, 3)) or (ly == 1 and lx in (1, 2, 3)):
                        arr[y, x] = c_warm_hi if (lx + ly <= 3) else c_warm_alt
                    elif x == 15 or y == 15:
                        arr[y, x] = c_warm_bevel if ((x + y) % 2 == 0) else c_warm_body
                    elif lx == 7 or ly == 7:
                        arr[y, x] = c_warm_bevel if ((lx + ly + j) % 2 == 0) else c_warm_body
                    elif lx in (2, 3) and ly in (2, 3) and ((qx + qy + j) % 2 == 0):
                        arr[y, x] = c_warm_alt
                    else:
                        arr[y, x] = c_warm_body
                else:
                    if (lx == 1 and ly in (1, 2, 3)) or (ly == 1 and lx in (1, 2)):
                        arr[y, x] = c_cool_hi
                    elif x == 15 or y == 15:
                        arr[y, x] = c_cool_bevel if ((x + y) % 2 == 1) else c_cool_body
                    elif lx == 7 or ly == 7:
                        arr[y, x] = c_cool_bevel if ((lx + ly + j) % 2 == 1) else c_cool_body
                    elif lx == 2 and ly == 2 and ((qx + j) % 2 == 1):
                        arr[y, x] = c_cool_hi
                    else:
                        arr[y, x] = c_cool_body

        # Subtle unique glaze glint position per subcell j (16 unique bijective positions!)
        qx_u = j % 2
        qy_u = (j // 2) % 2
        slot_u = j // 4  # 0..3
        ux = qx_u * 8 + 2 + slot_u
        uy = qy_u * 8 + 3 + ((slot_u + qx_u + qy_u * 2) % 3)
        is_w_cell = ((qx_u + qy_u) % 2) == 0
        arr[uy, ux] = c_warm_hi if is_w_cell else c_cool_hi
        arr[uy, ux + 1] = c_warm_bevel if is_w_cell else c_cool_bevel

        subcells.append(arr)

    return _stamp_shared_border(subcells)


# ---------------------------------------------------------------------------
# 5. red-carpet — Plush Crimson Palace Damask Velvet Carpet
# ---------------------------------------------------------------------------

def _build_red_carpet_master() -> Image.Image:
    # Royal crimson velvet chord: L in [30.4 .. 46.6] -> span = 16.2 <= 20.0
    # b00 (and even subcells) = plush diagonal velvet trellis weave (so corridors & borders look sleek, not dotted!)
    # Odd subcells (v_1..v_4 in INTERIOR_4X4_PATTERN!) = woven royal damask medallion -> staggered 32px diamond array!
    c_deep = rc("aka", 1)               # #4a1c34 L=30.4 Y=44
    c_wine = rc("brick", 1)             # #4a2236 L=31.5 Y=48
    c_crimson_sh = rc("red", 1)         # #641a30 L=34.6 Y=51
    c_velvet_a = rc("maple", 2)         # #701c2c L=36.9 Y=55
    c_velvet_b = rc("brick", 2)         # #6b2c2b L=38.2 Y=63
    c_velvet_c = rc("aka", 2)           # #6e2a36 L=38.6 Y=64
    c_damask_mid = rc("rooftile", 2)    # #7a3440 L=42.4 Y=74
    c_damask_hi = rc("red", 2)          # #8e2a30 L=44.0 Y=73
    c_sheen = rc("maple", 3)            # #942c30 L=45.3 Y=76
    c_crest = rc("aka", 3)              # #8e3c38 L=46.6 Y=84

    rosette_hi = {
        (8, 4),
        (7, 5), (8, 5), (9, 5),
        (6, 7), (8, 6), (10, 7),
        (5, 8), (7, 8), (9, 8), (11, 8),
        (6, 9), (8, 10), (10, 9),
        (7, 11), (8, 11), (9, 11),
        (8, 12),
    }
    rosette_sh = {
        (8, 3), (6, 6), (10, 6), (4, 8), (12, 8), (6, 10), (10, 10), (8, 13),
    }

    subcells: list[np.ndarray] = []
    for j in range(16):
        tx, ty = j % 4, j // 4
        has_medallion = ((tx + ty) % 2) == 1
        arr = np.zeros((T, T, 4), dtype=np.uint8)

        for y in range(T):
            for x in range(T):
                # Plush 2px-wide diagonal velvet twill nap
                twill = ((x + y) // 2) % 4
                if x in (0, 15) or y in (0, 15):
                    if (x in (7, 8) and y in (0, 15)) or (y in (7, 8) and x in (0, 15)):
                        arr[y, x] = c_velvet_c
                    elif twill == 0:
                        arr[y, x] = c_velvet_c
                    elif twill == 2:
                        arr[y, x] = c_crimson_sh
                    else:
                        arr[y, x] = c_velvet_a
                    continue

                hv = h2(x, y, 1800 + j * 47)
                # Soft large diamond damask trellis connecting midpoints (8,0)-(15,8)-(8,15)-(0,8)
                d_diamond = abs(x - 7.5) + abs(y - 7.5)
                if 6.8 <= d_diamond <= 8.2:
                    arr[y, x] = c_damask_mid if ((x + y + j) % 2 == 0) else c_velvet_c
                elif twill == 0:
                    arr[y, x] = c_velvet_c if hv < 190 else c_velvet_b
                elif twill == 2:
                    arr[y, x] = c_crimson_sh if hv < 195 else c_velvet_a
                else:
                    arr[y, x] = c_velvet_a if hv < 185 else c_velvet_b

        if has_medallion:
            # Ornate royal damask fleur-de-lis rosette on staggered odd-parity interior tiles!
            for px_i, py_i in rosette_sh:
                arr[py_i, px_i] = c_wine if ((px_i + py_i + j) % 2 == 0) else c_crimson_sh
            for px_i, py_i in rosette_hi:
                arr[py_i, px_i] = c_damask_hi if (py_i <= 7 or (px_i + j) % 2 == 0) else c_damask_mid
            arr[8, 8] = c_crest if (j % 3 != 2) else c_sheen
            arr[9, 8] = c_deep
        else:
            # Subtle small velvet diamond knot at center of even lattice cells
            arr[7, 8] = c_damask_mid
            arr[8, 7] = c_damask_mid
            arr[8, 8] = c_velvet_c if j == 0 else c_damask_hi
            arr[9, 8] = c_wine

        # Guaranteed distinctness across all 16 subcells
        vx = 3 + ((j * 3 + 1) % 9)
        vy = 3 + ((j * 5 + 2) % 9)
        if (vx, vy) not in rosette_hi and (vx, vy) not in rosette_sh and abs(vx - 8) + abs(vy - 8) > 2:
            arr[vy, vx] = c_damask_mid if (j % 2 == 0) else c_wine

        subcells.append(arr)

    return _stamp_shared_border(subcells)


def _synthesize_red_carpet_47(
    master_64: Image.Image,
    *,
    seed: int = 0,
) -> tuple[dict[int, Image.Image], list[Image.Image]]:
    """Custom 4-sided plush palace carpet 47-blob synthesizer for `red-carpet`.

    Paints a continuous, symmetrical 4-sided perimeter border on ALL 4 outer edges (N, S, E, W)
    AND all 4 concave inner corners (NW, NE, SW, SE):
      - d == 0: 1px plush dark-crimson outer binding edge (top-lit N/W, deeper shaded S/E)
      - d == 1: 1px continuous warm gold-braid trim on ALL 4 sides (bright warm gold on N/W,
                slightly shaded antique gold on S/E for subtle 3/4 depth while 100% unmistakably GOLD!)
    """
    _ = seed
    im64 = master_64.convert("RGBA")
    bodies_16 = [
        im64.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
        for ty in range(4)
        for tx in range(4)
    ]
    b00 = bodies_16[0]
    b00_px = b00.load()
    assert b00_px is not None

    c_bind_nw = rc("red", 1)        # #641a30 L=34.6 (top/left crimson velvet binding)
    c_bind_nw_alt = rc("maple", 2)  # #701c2c L=36.9 (subtle woven binding sheen)
    c_bind_se = rc("aka", 1)        # #4a1c34 L=30.4 (bottom/right shaded dark crimson binding)
    c_bind_se_alt = rc("maple", 1)  # #4c1428 L=29.1 (deep crimson corner binding)

    c_gold_hi = rc("yellow", 4)     # #ecd060 L=86.0 (specular gold braid crest)
    c_gold_nw = rc("yellow", 3)     # #d4ac38 L=76.1 (bright warm gold braid on N/W)
    c_gold_se = rc("yellow", 2)     # #aa8024 L=62.5 (shaded 3/4 warm gold braid on S/E)

    cells: dict[int, Image.Image] = {}
    for m in CANON_47:
        if m == 255:
            cells[m] = b00.copy()
            continue
        has_n = bool(m & DIRS["N"])
        has_e = bool(m & DIRS["E"])
        has_s = bool(m & DIRS["S"])
        has_w = bool(m & DIRS["W"])
        has_ne = bool(m & DIRS["NE"])
        has_se = bool(m & DIRS["SE"])
        has_sw = bool(m & DIRS["SW"])
        has_nw = bool(m & DIRS["NW"])

        buf: list[RGBA] = []
        for y in range(T):
            for x in range(T):
                dn = y if not has_n else 99
                ds = (15 - y) if not has_s else 99
                dw = x if not has_w else 99
                de = (15 - x) if not has_e else 99
                dnw = max(x, y) if (has_n and has_w and not has_nw) else 99
                dne = max(15 - x, y) if (has_n and has_e and not has_ne) else 99
                dsw = max(x, 15 - y) if (has_s and has_w and not has_sw) else 99
                dse = max(15 - x, 15 - y) if (has_s and has_e and not has_se) else 99

                d = min(dn, ds, dw, de, dnw, dne, dsw, dse)
                col: RGBA = b00_px[x, y]

                if d == 0:
                    if ds == 0 or de == 0 or dse == 0 or dne == 0 or dsw == 0:
                        col = c_bind_se_alt if ((x + y) % 4 == 0) else c_bind_se
                    else:
                        col = c_bind_nw_alt if ((x + y) % 4 == 2) else c_bind_nw
                elif d == 1:
                    twist = (x + y) % 4
                    # Concave inner corners first so tile seams match neighboring straight gold braids 1:1
                    if dnw == 1 and min(dn, ds, dw, de) > 1:
                        col = c_gold_hi if (x == 1 and y == 1) else c_gold_nw
                    elif dse == 1 and min(dn, ds, dw, de) > 1:
                        col = c_gold_nw if (x == 14 and y == 14) else c_gold_se
                    elif dne == 1 and min(dn, ds, dw, de) > 1:
                        # (14,0) meets E-side shaded gold above; (15,1) meets N-side bright gold right
                        col = c_gold_se if (x == 14 and y == 0) else c_gold_nw
                    elif dsw == 1 and min(dn, ds, dw, de) > 1:
                        # (1,15) meets W-side bright gold below; (0,14) meets S-side shaded gold left
                        col = c_gold_se if (x == 0 and y == 14) else c_gold_nw
                    elif ds == 1 or de == 1:
                        # Continuous shaded warm gold braid along ALL S and E edges
                        if (dn == 1 and de == 1) or (dw == 1 and ds == 1):
                            col = c_gold_nw
                        else:
                            col = c_gold_nw if (twist == 1) else c_gold_se
                    else:
                        # Continuous top-lit warm gold braid along ALL N and W edges
                        if dn == 1 and dw == 1:
                            col = c_gold_hi
                        elif twist == 0:
                            col = c_gold_hi
                        elif twist == 2:
                            col = c_gold_se
                        else:
                            col = c_gold_nw

                buf.append(col)

        cell = Image.new("RGBA", (T, T))
        cell.putdata(buf)
        cells[m] = cell

    return cells, bodies_16


# ---------------------------------------------------------------------------
# 6. factory-concrete — Continuous 16x16 Expansion-Joint Troweled Concrete Slabs
# ---------------------------------------------------------------------------

def _build_factory_concrete_master() -> Image.Image:
    # Continuous 16x16 poured-concrete expansion-joint slab grid across ALL b00..b15 and m != 255
    # (ZERO dead-end vertical lines at x=8, ZERO clipped hairline cracks, ZERO yellow stains!).
    # Oklab L window: [53.5 .. 69.6] -> span = 16.1 <= 20.0
    c_joint_deep = rc("lane", 0)        # #6f6a7c L=53.5 (joint intersection & recessed anchor bolt)
    c_joint_soft = rc("lane", 1)        # #7c7786 L=57.9 (continuous 1px saw-cut expansion joint)
    c_scuff = rc("ibushi", 4)           # #7c7d88 L=59.3 (faint darker aggregate pocket & edge bevel)
    c_slab_base = rc("lane", 2)         # #85808d L=60.9 (main poured concrete body)
    c_epoxy_cool = rc("steel", 4)       # #848a92 L=63.1 (cool epoxy resin trowel sheen)
    c_slab_mid = rc("lane", 3)          # #8d8894 L=63.5 (troweled slab body B)
    c_trowel_lt = rc("concrete", 3)     # #908a94 L=64.2 (smooth power-trowel sheen)
    c_sheen = rc("lane", 4)             # #969199 L=66.3 (1px expansion-joint chamfer highlight)
    c_glint = rc("lane", 5)             # #a09ba1 L=69.6 (anchor bolt specular rim)

    subcells: list[np.ndarray] = []
    for j in range(16):
        arr = np.zeros((T, T, 4), dtype=np.uint8)

        # 1. Interior smooth power-trowel epoxy concrete sweeps (organic & low-contrast)
        for y in range(T):
            for x in range(T):
                sweep = (x + y * 2 + j * 3) % 12
                hv = h2(x, y, 2100 + j * 53)
                if sweep in (2, 3, 4):
                    arr[y, x] = c_epoxy_cool if (hv < 135) else c_slab_mid
                elif sweep in (5, 6):
                    arr[y, x] = c_trowel_lt if (hv < 115) else c_slab_mid
                elif sweep == 9 and hv < 75 and 3 <= x <= 12 and 3 <= y <= 12:
                    arr[y, x] = c_scuff
                else:
                    arr[y, x] = c_slab_base if (hv < 155) else c_slab_mid

        # 2. 100% continuous 16x16 saw-cut concrete expansion-joint grid shared by ALL b00..b15:
        #    - x=0 and y=0: recessed 1px saw-cut joint
        #    - x=1 and y=1: subtle 1px troweled slab bevel lip
        #    - x=15 and y=15: smooth lower-right slab margin just before the next joint
        for k in range(1, T):
            arr[15, k] = c_scuff if (k % 3 == 1) else c_slab_base
            arr[k, 15] = c_scuff if (k % 3 == 2) else c_slab_base

        for k in range(1, T):
            arr[0, k] = c_scuff if k in (5, 11) else c_joint_soft
            arr[k, 0] = c_scuff if k in (5, 11) else c_joint_soft
        arr[0, 0] = c_joint_deep

        for k in range(1, 15):
            arr[1, k] = c_sheen if (k % 3 != 0) else c_trowel_lt
            arr[k, 1] = c_sheen if (k % 3 != 1) else c_trowel_lt
        arr[1, 1] = c_sheen

        # 3. Ultra-subtle interior-only industrial slab variations (NEVER touching tile edges!):
        if j in (1, 8):
            # Tiny recessed corner anchor-bolt dimples inside the slab
            bolts = ((3, 3), (12, 3), (3, 12), (12, 12)) if j == 1 else ((4, 4), (12, 12))
            for bx, by in bolts:
                arr[by, bx] = c_joint_deep
                arr[by + 1, bx + 1] = c_sheen
        elif j in (5, 11):
            # Faint darker concrete aggregate pocket well inside slab interior
            px0, py0 = (6, 8) if j == 5 else (9, 6)
            for dx, dy, col in (
                (0, 0, c_joint_soft), (1, 0, c_scuff), (0, 1, c_scuff), (-1, 0, c_scuff), (1, 1, c_slab_base),
            ):
                arr[py0 + dy, px0 + dx] = col
        elif j in (10, 14):
            # Soft interior power-trowel arc sheen + tiny anchor dimple
            ax, ay = (11, 11) if j == 10 else (4, 11)
            arr[ay, ax] = c_joint_soft
            arr[ay, ax + 1] = c_glint
            for dx in range(3):
                arr[6, 6 + dx] = c_trowel_lt
                arr[7, 7 + dx] = c_epoxy_cool
        else:
            # Unique interior trowel pinpoint glint per remaining subcell j
            ux = 3 + ((j * 3 + 2) % 9)
            uy = 3 + ((j * 5 + 1) % 9)
            arr[uy, ux] = c_glint if (j % 3 == 1) else c_sheen

        subcells.append(arr)

    return _stamp_shared_border(subcells)


MASTER_BUILDERS = {
    "wood-parquet": _build_wood_parquet_master,
    "tatami-mat": _build_tatami_mat_master,
    "marble-floor": _build_marble_floor_master,
    "checker-tile": _build_checker_tile_master,
    "red-carpet": _build_red_carpet_master,
    "factory-concrete": _build_factory_concrete_master,
}


def build_and_verify_all() -> None:
    allowed_rgb = load_palette(PALETTE_PATH)
    VQA_OUT_DIR.mkdir(parents=True, exist_ok=True)
    charset_png = CHARSET_PATH if CHARSET_PATH.is_file() else None

    print("=== Pack E Batch 2 (6 Indoor Floor 47-Blob Autotiles) ===")
    for spec in INDOOR_SPECS:
        slug = spec["slug"]
        outer_kind = spec["outerKind"]
        seed = int(spec["seed"])
        v_indices: tuple[int, ...] = spec["variant_indices"]

        # 1. Build & save 64x64 shared-seam floor master
        master_64 = MASTER_BUILDERS[slug]()
        master_path = VQA_OUT_DIR / f"{slug}_master64.png"
        master_64.save(master_path)

        # 2. Verify 64x64 shared-seam master
        seam_rep = verify_shared_seam_64(master_path, allowed_rgb, is_liquid=False)
        if not seam_rep.ok:
            raise AssertionError(f"{slug} master64 failed verify_shared_seam_64: {seam_rep.errors}")
        if seam_rep.distinct_subcells != 16:
            raise AssertionError(
                f"{slug} master64 expected 16 distinct subcells, got {seam_rep.distinct_subcells}"
            )

        # 3. Synthesize 47 canonical masks (custom 4-sided gold braid for red-carpet, CurbRimSpec otherwise)
        if slug == "red-carpet":
            cells_47, bodies_16 = _synthesize_red_carpet_47(master_64, seed=seed)
        else:
            rim = _curb_rim_for_slug(slug)
            cells_47, bodies_16 = synthesize_curb_47(master_64, rim=rim, seed=seed)
        if len(cells_47) != 47 or set(cells_47.keys()) != set(CANON_47):
            raise AssertionError(f"{slug}: expected 47 canonical cells, got {len(cells_47)}")

        rdir = PACK_E_DIR / slug
        rdir.mkdir(parents=True, exist_ok=True)

        for m in CANON_47:
            cells_47[m].save(rdir / f"m_{m:03d}.png")

        # 4. Save v_0..v_4 directly from 5 distinct subcells of master_64 (v_0 == b00 == m_255)
        assert v_indices[0] == 0, f"{slug}: v_0 must come from b00"
        v_imgs = [bodies_16[idx] for idx in v_indices]
        if len({im.tobytes() for im in v_imgs}) != 5:
            raise AssertionError(f"{slug}: v_0..v_4 are not 5 distinct subcells")
        if v_imgs[0].tobytes() != cells_47[255].tobytes():
            raise AssertionError(f"{slug}: v_0 != m_255")
        for vi, vim in enumerate(v_imgs):
            vim.save(rdir / f"v_{vi}.png")

        # Extra marble-floor calmness gate across ALL b00..b15 (std <= 8.0, grad <= 5.5)
        if slug == "marble-floor":
            for bi, bim in enumerate(bodies_16):
                tmp_rgba = np.asarray(bim.convert("RGBA"), dtype=np.float32)
                luma = 0.299 * tmp_rgba[:, :, 0] + 0.587 * tmp_rgba[:, :, 1] + 0.114 * tmp_rgba[:, :, 2]
                b_std = float(np.std(luma))
                gx = np.abs(luma[:, 1:] - luma[:, :-1])
                gy = np.abs(luma[1:, :] - luma[:-1, :])
                b_grad = float((gx.sum() + gy.sum()) / (gx.size + gy.size))
                if b_std > 8.0 or b_grad > 5.5:
                    raise AssertionError(
                        f"marble-floor b{bi:02d} exceeded strict calmness: std={b_std:.2f} (<=8.0), grad={b_grad:.2f} (<=5.5)"
                    )

        # 5. Save outer.png using make_outer_tex(spec["outerKind"])
        outer_arr = make_outer_tex(outer_kind)
        Image.fromarray(outer_arr, "RGBA").save(rdir / "outer.png")

        # 6. Verify terrain pack dir (exact 53 PNGs, pv=0, av=0, black=0, calmness budget)
        ok_dir, metrics, errs = verify_terrain_pack_dir(rdir, kind="biome", palette_path=PALETTE_PATH)
        if not ok_dir:
            raise AssertionError(f"{slug} failed verify_terrain_pack_dir: {errs}")
        if metrics.get("tiles") != 53:
            raise AssertionError(f"{slug}: expected 53 PNGs in {rdir}, got {metrics.get('tiles')}")

        # 7. Verify EVERY v_0..v_4 obeys luma_std <= 12.5 and mean_grad <= 10.5
        v_stats: list[str] = []
        for vi in range(5):
            vp = rdir / f"v_{vi}.png"
            v_std, _v_rng, v_grad = tile_contrast_metrics(vp)
            if v_std > 12.5 or v_grad > 10.5:
                raise AssertionError(
                    f"{slug} v_{vi}.png calmness exceeded: std={v_std:.2f} (<=12.5), grad={v_grad:.2f} (<=10.5)"
                )
            v_stats.append(f"v{vi}({v_std:.1f}/{v_grad:.1f})")

        # 8. Render 3x live autotile QA sheet with RPG characters
        sheet_path = VQA_OUT_DIR / f"{slug}_sheet.png"
        render_terrain_qa_sheet(
            rdir,
            sheet_path,
            topology="47-blob",
            charset_png=charset_png,
            scale=3,
        )

        print(
            f"[PASS] {slug:16s} | master64: dL={seam_rep.oklab_dl_span:5.2f} adj={seam_rep.adj_oklab_dl:4.2f} "
            f"seam={seam_rep.subcell_seam_ratio:4.2f} b00dL={seam_rep.b00_body_l_diff:4.2f} "
            f"gRat={seam_rep.b00_body_grad_ratio:4.2f} sub={seam_rep.distinct_subcells} | "
            f"tiles={metrics['tiles']} in={metrics['in']} out={metrics['out']} | "
            + " ".join(v_stats)
        )


if __name__ == "__main__":
    build_and_verify_all()
