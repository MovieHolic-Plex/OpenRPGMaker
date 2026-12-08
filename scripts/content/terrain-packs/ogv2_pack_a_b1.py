#!/usr/bin/env python3
"""Stage 3 Batch 1 — object-gen-v2 Carbon Medium remake for Pack A Water (5 Natural & Urban Water 47-Blob Autotiles).

Uses the genuine `objectgen_v2.terrain` 64x64 4x4 shared-seam pipeline (`verify_shared_seam_64`,
`BasinRimSpec`, `synthesize_basin_47`) + `objectgen_v2.terrain_packs` (`make_outer_tex`,
`verify_terrain_pack_dir`, `render_terrain_qa_sheet`).

Target slugs (overwritten in-place under `tiledata/modern-city/global2000/terrain_packs/pack_a_water/<slug>/`):
  1. canal-water  — Urban stone-quay canal/lake water (`outerKind="grass_lawn"`, `style="stone"`, `recessed_collar=True`)
  2. clear-river  — Clear flowing countryside river/stream (`outerKind="grass_lawn"`, `style="natural"`, `organic_pit_rim=True`)
  3. ocean-surf   — Coastal ocean & surf (`outerKind="desert_sand"`, `style="natural"`, `organic_pit_rim=True`, sand rim, 0 grass px)
  4. frozen-lake  — Glacial frozen ice lake (`outerKind="snow_ground"`, `style="natural"`, `organic_pit_rim=True`, snow/ice rim, 0 grass px)
  5. flood-puddle — Rain-slicked urban floodwater (`outerKind="wet_concrete"`, `style="natural"`, `organic_pit_rim=True`, tarmac rim, 0 grass px)
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
OGV2_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import load_palette  # noqa: E402
from objectgen_v2.terrain import (  # noqa: E402
    CANON_47,
    BasinRimSpec,
    Color,
    synthesize_basin_47,
    verify_shared_seam_64,
)
from objectgen_v2.terrain_packs import (  # noqa: E402
    make_outer_tex,
    render_terrain_qa_sheet,
    tile_contrast_metrics,
    verify_terrain_pack_dir,
)

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
PACK_A_DIR = (
    REPO_ROOT
    / "tiledata"
    / "modern-city"
    / "global2000"
    / "terrain_packs"
    / "pack_a_water"
)
VQA_OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/terrain_packs_vqa/carbon_pack_ae/pack_a"
)
CHARSET_PATH = REPO_ROOT / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"

T = 16
VARIANT_SUBCELL_INDICES: tuple[int, ...] = (0, 5, 10, 7, 13)
PixelStroke = tuple[tuple[int, int, Color], ...]

# Strict calmness targets across m_255 and all v_0..v_4 variants
MAX_CALM_LUMA_STD = 11.0
MAX_CALM_MEAN_GRAD = 6.5


def _hex_rgba(hx: str) -> Color:
    s = hx.strip().lstrip("#")
    r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        raise ValueError(f"Pure black forbidden: {hx}")
    return (r, g, b, 255)


def load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {name: [_hex_rgba(c) for c in cols] for name, cols in raw.items()}


# ---------------------------------------------------------------------------
# Ultra-Calm Seamless 64x64 Liquid & Glacial Ice Master Composers
#   - b00 has ZERO focal landmarks (no rings, hooks, twin whitecaps, ~ arches,
#     or dark+bright stamp pairs) and ZERO diagonal slant hatching — only level,
#     softly tapered 1-step-adjacent horizontal water wave bands (or broad
#     translucent ice glaze sheets for frozen-lake) wrapping invisibly across 16px.
#   - b01..b15 preserve b00's exact outer 2-3px continuity collar + identical base
#     hue, luminance, and ripple density (zero dropout patches, zero FRAME_SEAM).
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class HorizontalWaveBand:
    """Level torus-wrapped horizontal tapered wave band with optional soft swell belly."""

    y: int
    x_start: int
    length: int
    col_core: Color
    col_shoulder: Color
    belly_offset: int | None = None
    belly_len: int = 0
    belly_dy: int = 1


def _paint_horizontal_band(
    grid: list[list[Color]],
    hb: HorizontalWaveBand,
    *,
    clip_interior: bool = False,
) -> None:
    y = hb.y % T
    for i in range(hb.length):
        x = (hb.x_start + i) % T
        if clip_interior and not (3 <= x <= 12 and 3 <= y <= 12):
            continue
        is_end = i in (0, hb.length - 1)
        is_sh = (hb.length >= 8) and (i in (1, hb.length - 2))
        grid[y][x] = hb.col_shoulder if (is_end or is_sh) else hb.col_core

    if hb.belly_offset is not None and hb.belly_len > 0:
        yb = (hb.y + hb.belly_dy) % T
        for k in range(hb.belly_len):
            xb = (hb.x_start + hb.belly_offset + k) % T
            if clip_interior and not (3 <= xb <= 12 and 3 <= yb <= 12):
                continue
            grid[yb][xb] = hb.col_shoulder


def compose_serene_water_master64(
    c_base: Color,
    trough_bands: tuple[HorizontalWaveBand, ...],
    sheen_bands: tuple[HorizontalWaveBand, ...],
    *,
    c_micro_shift: Color,
    variant_accents: dict[int, PixelStroke] | None = None,
    seed: int = 0,
) -> Image.Image:
    """Build a 64x64 4x4 shared-seam water master with level horizontal ripples & matched density."""
    b00 = [[c_base for _ in range(T)] for _ in range(T)]
    for hb in trough_bands:
        _paint_horizontal_band(b00, hb, clip_interior=False)
    for hb in sheen_bands:
        _paint_horizontal_band(b00, hb, clip_interior=False)

    accents = variant_accents or {}
    master = Image.new("RGBA", (64, 64))
    m_px = master.load()
    assert m_px is not None

    for j in range(16):
        cell = [row[:] for row in b00]
        if j > 0:
            # Keep x in {0,1,2,13,14,15} and y in {0,1,2,13,14,15} anchored to b00 for
            # 0px border mismatch and smooth cross-seam ribbon continuation; gently vary
            # horizontal taper phases strictly inside 3..12 x 3..12 with identical density.
            for y in range(3, 13):
                for x in range(3, 13):
                    cell[y][x] = c_base

            for r_i, hb in enumerate(trough_bands):
                dx = ((j * 3 + r_i * 2 + seed) % 3) - 1
                adj = HorizontalWaveBand(
                    y=hb.y,
                    x_start=(hb.x_start + dx) % T,
                    length=hb.length,
                    col_core=hb.col_core,
                    col_shoulder=hb.col_shoulder,
                    belly_offset=hb.belly_offset,
                    belly_len=hb.belly_len,
                    belly_dy=hb.belly_dy,
                )
                _paint_horizontal_band(cell, adj, clip_interior=True)

            for r_i, hb in enumerate(sheen_bands):
                dx = ((j * 5 + r_i * 3 + (seed >> 1)) % 3) - 1
                b_off = (
                    max(2, min(hb.length - hb.belly_len - 1, hb.belly_offset + ((j + r_i) % 3) - 1))
                    if hb.belly_offset is not None and hb.belly_len > 0
                    else None
                )
                adj = HorizontalWaveBand(
                    y=hb.y,
                    x_start=(hb.x_start + dx) % T,
                    length=hb.length,
                    col_core=hb.col_core,
                    col_shoulder=hb.col_shoulder,
                    belly_offset=b_off,
                    belly_len=hb.belly_len,
                    belly_dy=hb.belly_dy,
                )
                _paint_horizontal_band(cell, adj, clip_interior=True)

            # Guarantee 16/16 byte-distinct subcells via a 2px 1-step horizontal micro-ripple
            mx = 3 + ((j * 5 + seed) % 9)
            my = 3 + ((j * 3 + (seed >> 2)) % 10)
            cell[my][mx] = c_micro_shift
            cell[my][min(12, mx + 1)] = c_micro_shift

            if j in accents:
                for px, py, pcol in accents[j]:
                    if not (2 <= px <= 13 and 2 <= py <= 13):
                        raise ValueError(f"Variant accent ({px}, {py}) must stay inside 2..13")
                    cell[py][px] = pcol

        ox, oy = (j % 4) * T, (j // 4) * T
        for ly in range(T):
            for lx in range(T):
                m_px[ox + lx, oy + ly] = cell[ly][lx]

    return master


# ---------------------------------------------------------------------------
# 5 Slug-Specific 64x64 Master & BasinRimSpec Builders
# ---------------------------------------------------------------------------

def build_canal_water_master(R: dict[str, list[Color]]) -> Image.Image:
    """1. canal-water: Serene deep-teal/azure urban canal surface with whisper-soft horizontal wave bands."""
    c_base = R["glass"][3]   # #346a86 (luma 93.0) serene deep-teal/azure canal body
    c_teal = R["teal"][2]    # #20706c (luma 87.6) subtle deep-teal current undertone
    c_curr = R["tile"][2]    # #3e5070 (luma 78.3) soft slate-azure trough swell
    c_shim = R["tile"][3]    # #546a88 (luma 102.8) whisper-soft 1-step horizontal wave sheen
    c_acc  = R["glass"][4]   # #5490a8 (luma 128.8) gentle sunlit ripple accent (v_1..v_3 only)

    troughs = (
        HorizontalWaveBand(y=3,  x_start=5,  length=9,  col_core=c_curr, col_shoulder=c_teal, belly_offset=3, belly_len=3, belly_dy=1),
        HorizontalWaveBand(y=7,  x_start=13, length=10, col_core=c_teal, col_shoulder=c_teal),
        HorizontalWaveBand(y=11, x_start=10, length=9,  col_core=c_curr, col_shoulder=c_teal, belly_offset=3, belly_len=3, belly_dy=-1),
        HorizontalWaveBand(y=15, x_start=2,  length=10, col_core=c_teal, col_shoulder=c_teal),
    )
    sheens = (
        HorizontalWaveBand(y=1,  x_start=0,  length=10, col_core=c_shim, col_shoulder=c_teal, belly_offset=3, belly_len=4, belly_dy=1),
        HorizontalWaveBand(y=5,  x_start=9,  length=10, col_core=c_shim, col_shoulder=c_base),
        HorizontalWaveBand(y=9,  x_start=4,  length=10, col_core=c_shim, col_shoulder=c_teal, belly_offset=3, belly_len=4, belly_dy=-1),
        HorizontalWaveBand(y=13, x_start=12, length=10, col_core=c_shim, col_shoulder=c_base),
    )

    accents: dict[int, PixelStroke] = {
        5:  ((5, 5, c_shim), (6, 5, c_acc), (7, 5, c_acc), (8, 5, c_shim)),
        10: ((6, 9, c_shim), (7, 9, c_acc), (8, 9, c_acc), (9, 9, c_shim)),
        7:  ((4, 9, c_shim), (5, 9, c_acc), (6, 9, c_shim)),
    }

    return compose_serene_water_master64(
        c_base,
        troughs,
        sheens,
        c_micro_shift=c_teal,
        variant_accents=accents,
        seed=1047,
    )


def build_clear_river_master(R: dict[str, list[Color]]) -> Image.Image:
    """2. clear-river: Flowing cerulean-teal river with smooth gentle horizontal current streaks across b00..b15."""
    c_base = R["glass"][3]   # #346a86 (luma 93.0) clear cerulean-teal river body
    c_teal = R["teal"][2]    # #20706c (luma 87.6) cool jade-teal stream lane
    c_mid  = R["tile"][3]    # #546a88 (luma 102.8) soft cerulean current shoulder
    c_flow = R["teal"][3]    # #3c9888 (luma 122.7) gentle horizontal turquoise current streak
    c_wav  = R["glass"][4]   # #5490a8 (luma 128.8) smooth laminar cerulean glint (v_1..v_3 only)

    # All 4 rows carry smooth balanced horizontal laminar current streaks (zero `~` arches, zero dropouts!)
    troughs = (
        HorizontalWaveBand(y=2,  x_start=6,  length=10, col_core=c_teal, col_shoulder=c_base),
        HorizontalWaveBand(y=6,  x_start=14, length=10, col_core=c_teal, col_shoulder=c_base),
        HorizontalWaveBand(y=10, x_start=11, length=10, col_core=c_teal, col_shoulder=c_base),
        HorizontalWaveBand(y=14, x_start=3,  length=10, col_core=c_teal, col_shoulder=c_base),
    )
    sheens = (
        HorizontalWaveBand(y=0,  x_start=0,  length=10, col_core=c_flow, col_shoulder=c_mid, belly_offset=3, belly_len=4, belly_dy=1),
        HorizontalWaveBand(y=4,  x_start=9,  length=10, col_core=c_flow, col_shoulder=c_mid),
        HorizontalWaveBand(y=8,  x_start=4,  length=10, col_core=c_flow, col_shoulder=c_mid, belly_offset=3, belly_len=4, belly_dy=1),
        HorizontalWaveBand(y=12, x_start=12, length=10, col_core=c_flow, col_shoulder=c_mid),
    )

    accents: dict[int, PixelStroke] = {
        5:  ((5, 4, c_flow), (6, 4, c_wav), (7, 4, c_wav), (8, 4, c_flow)),
        10: ((4, 4, c_flow), (5, 4, c_wav), (6, 4, c_flow)),
        7:  ((6, 8, c_flow), (7, 8, c_wav), (8, 8, c_wav), (9, 8, c_flow)),
    }

    return compose_serene_water_master64(
        c_base,
        troughs,
        sheens,
        c_micro_shift=c_mid,
        variant_accents=accents,
        seed=2089,
    )


def build_ocean_surf_master(R: dict[str, list[Color]]) -> Image.Image:
    """3. ocean-surf: Rich deep coastal azure water with soft subtle wave sheen matched across b00..b15."""
    c_base  = R["glass"][3]  # #346a86 (luma 93.0) rich coastal azure water body
    c_deep  = R["blue"][2]   # #2c4c90 (luma 74.2) deep cobalt-azure ocean swell trough
    c_slat  = R["tile"][2]   # #3e5070 (luma 78.3) soft azure trough shoulder
    c_mid   = R["tile"][3]   # #546a88 (luma 102.8) soft azure wave shoulder
    c_azur  = R["blue"][3]   # #4470b0 (luma 106.1) sapphire-azure rolling wave sheen
    c_sheen = R["glass"][4]  # #5490a8 (luma 128.8) gentle coastal wave sheen accent

    troughs = (
        HorizontalWaveBand(y=3,  x_start=5,  length=9, col_core=c_deep, col_shoulder=c_slat),
        HorizontalWaveBand(y=7,  x_start=13, length=9, col_core=c_slat, col_shoulder=c_base),
        HorizontalWaveBand(y=11, x_start=10, length=9, col_core=c_deep, col_shoulder=c_slat),
        HorizontalWaveBand(y=15, x_start=2,  length=9, col_core=c_slat, col_shoulder=c_base),
    )
    sheens = (
        HorizontalWaveBand(y=1,  x_start=0,  length=10, col_core=c_azur, col_shoulder=c_mid, belly_offset=3, belly_len=4, belly_dy=1),
        HorizontalWaveBand(y=5,  x_start=9,  length=10, col_core=c_azur, col_shoulder=c_mid),
        HorizontalWaveBand(y=9,  x_start=4,  length=10, col_core=c_azur, col_shoulder=c_mid, belly_offset=3, belly_len=4, belly_dy=-1),
        HorizontalWaveBand(y=13, x_start=12, length=10, col_core=c_azur, col_shoulder=c_mid),
    )

    accents: dict[int, PixelStroke] = {
        5:  ((5, 5, c_azur), (6, 5, c_sheen), (7, 5, c_sheen), (8, 5, c_azur)),
        10: ((4, 5, c_azur), (5, 5, c_sheen), (6, 5, c_azur)),
        7:  ((6, 9, c_azur), (7, 9, c_sheen), (8, 9, c_sheen), (9, 9, c_azur)),
    }

    return compose_serene_water_master64(
        c_base,
        troughs,
        sheens,
        c_micro_shift=c_azur,
        variant_accents=accents,
        seed=3119,
    )


def build_frozen_lake_master(R: dict[str, list[Color]]) -> Image.Image:
    """4. frozen-lake: Smooth translucent glacial pale-ice blue surface (coolwhite[3..4] + glass[5])
    with whisper-soft broad ice sheen in b00 (ZERO chunky frost-hook blob, ZERO choppy water ripples!)
    and delicate thin diagonal ice reflection / subtle hairline crack in 1-2 interior variants."""
    c_ice   = R["tile"][6]       # #b8c8d0 (luma 196.1) pale translucent glacial ice-blue
    c_pale  = R["coolwhite"][3]  # #c4cad6 (luma 201.6) smooth frosted pale-ice surface
    c_cyan  = R["glass"][5]      # #86b8c8 (luma 170.9) soft subsurface glacial blue glaze
    c_sheen = R["glass"][6]      # #c4e0e4 (luma 216.1) whisper-soft broad pale cyan-ice sheen
    c_frost = R["coolwhite"][4]  # #dde2e8 (luma 225.2) whisper-soft broad frost glaze
    c_crk   = R["coolwhite"][5]  # #eef2f2 (luma 240.8) thin hairline ice crack / diagonal reflection

    # Broad, multi-row smooth glassy glacial glaze zones on the 16x16 torus (zero choppy dashes!)
    b00 = [[c_ice for _ in range(T)] for _ in range(T)]

    # Broad frosted pale-ice glaze sheets (coolwhite[3] #c4cad6)
    for y, xs, ln in (
        (0, 6, 12), (1, 5, 13), (2, 7, 10),
        (5, 0, 12), (6, 1, 12), (7, 2, 10),
        (10, 8, 11), (11, 6, 12), (12, 5, 12),
        (15, 7, 10),
    ):
        for i in range(ln):
            b00[y % T][(xs + i) % T] = c_pale

    # Whisper-soft broad specular ice sheen (glass[6] #c4e0e4 + soft center of coolwhite[4] #dde2e8)
    for y, xs, ln, use_frost in (
        (1, 8, 7, False),
        (5, 2, 8, True),
        (6, 3, 7, False),
        (11, 8, 8, True),
        (12, 7, 7, False),
    ):
        for i in range(ln):
            x = (xs + i) % T
            b00[y % T][x] = c_frost if (use_frost and 2 <= i <= ln - 3) else c_sheen

    master = Image.new("RGBA", (64, 64))
    m_px = master.load()
    assert m_px is not None

    # Delicate thin diagonal ice reflection in v_1 (b05) and subtle hairline crack in v_3 (b07) / v_2 (b10)
    accents: dict[int, PixelStroke] = {
        # v_1 (b05): delicate thin 1px diagonal ice reflection
        5: (
            (4, 10, c_sheen),
            (5, 9,  c_frost),
            (6, 8,  c_crk),
            (7, 7,  c_frost),
            (8, 6,  c_crk),
            (9, 5,  c_frost),
            (10, 4, c_sheen),
        ),
        # v_3 (b07): subtle thin hairline glacial ice crack with soft subsurface ice-blue shadow
        7: (
            (4, 8, c_sheen),
            (5, 7, c_frost),
            (6, 7, c_crk),
            (7, 6, c_crk),
            (8, 6, c_frost),
            (9, 5, c_crk),
            (10, 5, c_sheen),
            (6, 8, c_cyan),
            (8, 7, c_cyan),
        ),
        # v_2 (b10): whisper-soft short diagonal frost glint in upper-left quadrant
        10: (
            (3, 5, c_sheen),
            (4, 4, c_frost),
            (5, 3, c_crk),
            (6, 3, c_sheen),
        ),
    }

    for j in range(16):
        cell = [row[:] for row in b00]
        if j > 0:
            # Smoothly vary interior glaze contours strictly inside 3..12 x 3..12
            dx = ((j * 3) % 3) - 1
            for y in range(3, 13):
                for x in range(3, 13):
                    cell[y][x] = b00[y][(x - dx) if 3 <= (x - dx) <= 12 else x]
            mx = 3 + ((j * 5 + 7) % 9)
            my = 3 + ((j * 3 + 2) % 10)
            cell[my][mx] = c_pale
            cell[my][min(12, mx + 1)] = c_sheen

            if j in accents:
                for px, py, pcol in accents[j]:
                    cell[py][px] = pcol

        ox, oy = (j % 4) * T, (j // 4) * T
        for ly in range(T):
            for lx in range(T):
                m_px[ox + lx, oy + ly] = cell[ly][lx]

    return master


def build_flood_puddle_master(R: dict[str, list[Color]]) -> Image.Image:
    """5. flood-puddle: Calm dark reflective rain-slicked slate-blue puddle surface in b00
    (ZERO repeating `o` circle in b00; 1 single delicate raindrop ring in v_2 only)."""
    c_base   = R["tile"][1]    # #2c3858 (luma 56.1) calm dark reflective slate-blue puddle body
    c_trough = R["kawara"][1]  # #2a2c4a (luma 46.8) soft wet-asphalt reflection trough
    c_soft   = R["kawara"][2]  # #3b4263 (luma 67.7) whisper-soft mirrored overcast reflection
    c_cloud  = R["tile"][2]    # #3e5070 (luma 78.3) gentle slate sky-sheen band
    c_wisp   = R["kawara"][3]  # #51597c (luma 90.6) subtle sky reflection glint (v_1, v_3)
    c_ring   = R["tile"][3]    # #546a88 (luma 102.8) delicate single raindrop ring arc (v_2 only)

    troughs = (
        HorizontalWaveBand(y=3,  x_start=5,  length=9,  col_core=c_trough, col_shoulder=c_base),
        HorizontalWaveBand(y=7,  x_start=13, length=10, col_core=c_trough, col_shoulder=c_base),
        HorizontalWaveBand(y=11, x_start=10, length=9,  col_core=c_trough, col_shoulder=c_base),
        HorizontalWaveBand(y=15, x_start=2,  length=10, col_core=c_trough, col_shoulder=c_base),
    )
    sheens = (
        HorizontalWaveBand(y=1,  x_start=0,  length=10, col_core=c_soft,  col_shoulder=c_base, belly_offset=3, belly_len=4, belly_dy=1),
        HorizontalWaveBand(y=5,  x_start=9,  length=10, col_core=c_cloud, col_shoulder=c_soft),
        HorizontalWaveBand(y=9,  x_start=4,  length=10, col_core=c_soft,  col_shoulder=c_base, belly_offset=3, belly_len=4, belly_dy=-1),
        HorizontalWaveBand(y=13, x_start=12, length=10, col_core=c_cloud, col_shoulder=c_soft),
    )

    # Strictly 1 delicate subtle 3/4 oval raindrop ring in a single interior variant v_2 (b10)!
    accents: dict[int, PixelStroke] = {
        5:  ((5, 5, c_cloud), (6, 5, c_wisp), (7, 5, c_cloud)),
        10: (
            (4, 3, c_cloud), (5, 3, c_ring),  (6, 3, c_cloud),
            (3, 4, c_cloud), (4, 4, c_trough),(5, 4, c_soft), (6, 4, c_trough), (7, 4, c_cloud),
            (4, 5, c_soft),  (5, 5, c_cloud), (6, 5, c_soft),
        ),
        7:  ((7, 9, c_cloud), (8, 9, c_wisp), (9, 9, c_cloud)),
    }

    return compose_serene_water_master64(
        c_base,
        troughs,
        sheens,
        c_micro_shift=c_soft,
        variant_accents=accents,
        seed=5303,
    )


@dataclass(frozen=True)
class WaterRemakeTarget:
    slug: str
    outer_kind: str
    style: str
    recessed_collar: bool
    organic_pit_rim: bool
    seed: int
    rim: BasinRimSpec
    forbid_green: bool


def build_targets(R: dict[str, list[Color]]) -> list[tuple[WaterRemakeTarget, Image.Image]]:
    return [
        (
            WaterRemakeTarget(
                slug="canal-water",
                outer_kind="grass_lawn",
                style="stone",
                recessed_collar=True,
                organic_pit_rim=False,
                seed=101,
                rim=BasinRimSpec(
                    lip_light=R["concrete"][5],   # #cdc8ba beveled concrete quay coping highlight
                    lip_mid=R["pavement"][4],     # #948e98 concrete coping mid & joint
                    lip_dark=R["pavement"][2],    # #5a546c coping shadow
                    face_top=R["pavement"][3],    # #767084 upper ashlar course top
                    face_mid=R["pavement"][2],    # #5a546c dressed ashlar stone face
                    face_dark=R["pavement"][1],   # #403a56 staggered ashlar mortar bed & vertical joints
                    waterline=R["glass"][1],      # #162a4a damp dark azure waterline & sunken shadow collar
                    foam=R["glass"][4],           # #5490a8 subtle canal shimmer
                    joint_period=8,
                ),
                forbid_green=False,
            ),
            build_canal_water_master(R),
        ),
        (
            WaterRemakeTarget(
                slug="clear-river",
                outer_kind="grass_lawn",
                style="natural",
                recessed_collar=False,
                organic_pit_rim=True,
                seed=203,
                rim=BasinRimSpec(
                    lip_light=R["earth"][4],      # #a98866 sunlit rounded riverbank crown
                    lip_mid=R["earth"][2],        # #8d6b4f warm organic earth bank outer bevel
                    lip_dark=R["soil"][2],        # #604034 shaded damp riverbank rim
                    face_top=R["earth"][3],       # #9c7a5a 3/4 earthy-stone riverbank slope
                    face_mid=R["earth"][1],       # #7e5c44 dappled river-earth/stone mottle
                    face_dark=R["soil"][1],       # #44282a wet river-stone & dark earth base
                    waterline=R["teal"][1],       # #144a50 cool shaded shallow river edge
                    foam=R["glass"][4],           # #5490a8 sunlit river ripple
                    joint_period=6,
                ),
                forbid_green=False,
            ),
            build_clear_river_master(R),
        ),
        (
            WaterRemakeTarget(
                slug="ocean-surf",
                outer_kind="desert_sand",
                style="natural",
                recessed_collar=False,
                organic_pit_rim=True,
                seed=307,
                rim=BasinRimSpec(
                    lip_light=R["cream"][5],      # #f2e8c4 sunlit dry coastal sand crest
                    lip_mid=R["straw"][4],        # #cabe7c warm beach sand matching desert_sand outer
                    lip_dark=R["earth"][5],       # #b89a78 warm damp sand bevel on W/E/S
                    face_top=R["cream"][3],       # #cdbd92 sloping damp golden beach sand on N
                    face_mid=R["earth"][5],       # #b89a78 wet coastal sand slope
                    face_dark=R["glass"][5],      # #86b8c8 gentle foamy wet-sand surf transition (no glaring cyan frame!)
                    waterline=R["glass"][3],      # #346a86 seamless coastal azure water contact
                    foam=R["glass"][5],           # #86b8c8 soft seafoam wash
                    joint_period=7,
                ),
                forbid_green=True,
            ),
            build_ocean_surf_master(R),
        ),
        (
            WaterRemakeTarget(
                slug="frozen-lake",
                outer_kind="snow_ground",
                style="natural",
                recessed_collar=False,
                organic_pit_rim=True,
                seed=409,
                rim=BasinRimSpec(
                    lip_light=R["white"][6],      # #fcfaf4 sunlit packed snowdrift crown
                    lip_mid=R["coolwhite"][4],    # #dde2e8 packed snow matching snow_ground outer
                    lip_dark=R["coolwhite"][2],   # #a4acbe soft powder-blue snowbank rim shadow
                    face_top=R["coolwhite"][3],   # #c4cad6 shaded 3/4 packed snowbank slope
                    face_mid=R["coolwhite"][2],   # #a4acbe snowbank shadow mottle
                    face_dark=R["tile"][5],       # #92a8b8 compressed glacial frost base at ice edge
                    waterline=R["glass"][5],      # #86b8c8 soft translucent glacial ice-blue edge
                    foam=R["coolwhite"][5],       # #eef2f2 frost glint
                    joint_period=8,
                ),
                forbid_green=True,
            ),
            build_frozen_lake_master(R),
        ),
        (
            WaterRemakeTarget(
                slug="flood-puddle",
                outer_kind="wet_concrete",
                style="natural",
                recessed_collar=False,
                organic_pit_rim=True,
                seed=509,
                rim=BasinRimSpec(
                    lip_light=R["tarmac"][3],     # #4c4a5a soft wet-asphalt sheen bevel (shallow street flood!)
                    lip_mid=R["tarmac"][1],       # #3a3848 wet tarmac matching wet_concrete outer
                    lip_dark=R["tarmac"][0],      # #2a2838 damp wet-asphalt perimeter film
                    face_top=R["tarmac"][2],      # #434151 shallow wet tarmac margin slope
                    face_mid=R["tarmac"][1],      # #3a3848 rain-soaked tarmac edge
                    face_dark=R["tarmac"][0],     # #2a2838 shallow soaked asphalt waterline (not a deep trench!)
                    waterline=R["kawara"][1],     # #2a2c4a subtle dark slate puddle edge
                    foam=R["tile"][2],            # #3e5070 muted rainwater shimmer
                    joint_period=8,
                ),
                forbid_green=True,
            ),
            build_flood_puddle_master(R),
        ),
    ]


def _assert_zero_green_grass_pixels(folder: Path, R: dict[str, list[Color]], slug: str) -> None:
    green_ramps = ("lawn", "foliage", "moss", "green", "midori")
    green_rgbs = {col[:3] for rname in green_ramps for col in R[rname]}
    for png in sorted(folder.glob("*.png")):
        im = Image.open(png).convert("RGBA")
        raw = im.tobytes()
        for i in range(0, len(raw), 4):
            rgb = (raw[i], raw[i + 1], raw[i + 2])
            if rgb in green_rgbs:
                raise AssertionError(f"{slug}/{png.name} contains forbidden green grass RGB {rgb}!")


def main() -> int:
    R = load_ramps()
    allowed_rgb = load_palette(PALETTE_PATH)
    VQA_OUT_DIR.mkdir(parents=True, exist_ok=True)

    targets = build_targets(R)
    charset = CHARSET_PATH if CHARSET_PATH.is_file() else None

    print(f"=== Pack A Batch 1 (1-Cycle Adversarial VQA Fix, {len(targets)} slugs) ===")
    for cfg, master_64 in targets:
        slug = cfg.slug
        master_path = VQA_OUT_DIR / f"{slug}_master64.png"
        master_64.save(master_path)

        # 1. Verify 64x64 shared-seam master
        seam_rep = verify_shared_seam_64(master_path, allowed_rgb, is_liquid=True)
        if not seam_rep.ok:
            raise RuntimeError(f"{slug}: verify_shared_seam_64 FAILED: {seam_rep.errors}")
        if seam_rep.distinct_subcells != 16:
            raise RuntimeError(f"{slug}: expected 16 distinct subcells, got {seam_rep.distinct_subcells}")

        # 2. Synthesize 47 canonical blob masks + 16 body subcells
        cells_47, bodies_16 = synthesize_basin_47(
            master_64,
            rim=cfg.rim,
            frame_idx=0,
            n_frames=8,
            seed=cfg.seed,
            foam_Animated=True,
            style=cfg.style,
            flow_mode="calm",
            recessed_collar=cfg.recessed_collar,
            organic_pit_rim=cfg.organic_pit_rim,
        )
        assert len(cells_47) == 47, f"{slug}: expected 47 cells, got {len(cells_47)}"

        # 3. Write 47 m_XXX.png + 5 v_0..v_4.png + 1 outer.png = 53 PNGs
        rdir = PACK_A_DIR / slug
        rdir.mkdir(parents=True, exist_ok=True)
        for m in CANON_47:
            cells_47[m].save(rdir / f"m_{m:03d}.png")

        for v_i, b_idx in enumerate(VARIANT_SUBCELL_INDICES):
            bodies_16[b_idx].save(rdir / f"v_{v_i}.png")

        # Verify v_0 == b00 == m_255 byte-identically
        assert (
            Image.open(rdir / "v_0.png").tobytes()
            == bodies_16[0].tobytes()
            == Image.open(rdir / "m_255.png").tobytes()
        ), f"{slug}: v_0, b00, and m_255 must be identical!"

        # Verify 5 distinct variants v_0..v_4
        v_bytes = {Image.open(rdir / f"v_{i}.png").tobytes() for i in range(5)}
        assert len(v_bytes) == 5, f"{slug}: expected 5 distinct v_0..v_4 variants, got {len(v_bytes)}"

        out_arr = make_outer_tex(cfg.outer_kind)
        Image.fromarray(out_arr, "RGBA").save(rdir / "outer.png")

        # 4. Verify non-grass biomes contain ZERO green grass pixels
        if cfg.forbid_green:
            _assert_zero_green_grass_pixels(rdir, R, slug)

        # 5. Run official verify_terrain_pack_dir(rdir, kind="water") + check exact 53 PNGs + strict v_0..v_4 calmness
        ok, metrics, errs = verify_terrain_pack_dir(rdir, kind="water", palette_path=PALETTE_PATH)
        if not ok:
            raise RuntimeError(f"{slug}: verify_terrain_pack_dir FAILED: {errs}")
        if metrics.get("tiles") != 53:
            raise RuntimeError(f"{slug}: expected exact 53 PNGs in {rdir}, got {metrics.get('tiles')}")

        v_metrics: list[tuple[float, float]] = []
        for v_i in range(5):
            vp = rdir / f"v_{v_i}.png"
            v_std, _v_rng, v_grad = tile_contrast_metrics(vp)
            if v_std > MAX_CALM_LUMA_STD or v_grad > MAX_CALM_MEAN_GRAD:
                raise RuntimeError(
                    f"{slug}/v_{v_i}.png calmness exceeded strict budget "
                    f"(std={v_std:.2f} > {MAX_CALM_LUMA_STD}, grad={v_grad:.2f} > {MAX_CALM_MEAN_GRAD})"
                )
            v_metrics.append((round(v_std, 2), round(v_grad, 2)))

        # 6. Render 3x live autotile QA sheet with 24x32 RPG characters
        sheet_path = VQA_OUT_DIR / f"{slug}_sheet.png"
        render_terrain_qa_sheet(
            rdir,
            sheet_path,
            topology="47-blob",
            charset_png=charset,
            scale=3,
        )

        print(
            f"[PASS] {slug:13s} | master64: distinct={seam_rep.distinct_subcells}/16 "
            f"seam={seam_rep.subcell_seam_ratio:.2f} b00_dL={seam_rep.b00_body_l_diff:.2f} "
            f"gradR={seam_rep.b00_body_grad_ratio:.2f} dL_span={seam_rep.oklab_dl_span:.1f} | "
            f"dir: tiles={metrics['tiles']} in={metrics['in']} out={metrics['out']} "
            f"v_max=({max(s for s, _ in v_metrics):.2f}, {max(g for _, g in v_metrics):.2f}) | "
            f"v0..v4={v_metrics}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
