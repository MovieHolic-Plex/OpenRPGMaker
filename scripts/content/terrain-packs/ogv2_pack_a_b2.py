#!/usr/bin/env python3
"""OGv2 Pack A Batch 2 — 5 Hazardous & Sci-Fi Liquid 8-Way 47-Blob Autotiles.

Genuine `objectgen_v2.terrain` 64x64 4x4 shared-seam pixel-art pipeline targeting
`harness/object-gen-v2/palettes/fable-city.json`:
  - 16 distinct 16x16 subcells (`b00..b15`) per 64x64 master sharing exact RGBA border
    pixels on `x in {0, 15}` and `y in {0, 15}` (`verify_shared_seam_64(..., is_liquid=True)`).
  - Ultra-calm, low-contrast, seamless 1-step tapered horizontal liquid undulations in `b00`
    wrapping smoothly across all 16px seams (zero focal `+` crosshairs, zero scalloped
    `╭─╮` roof-shingle arches, zero woven dash-pair/brick/speck grids, zero fish-scale noise).
  - Matched base hue, mean luminance, and calm fluid density across ALL `b00..b15` (`v_0..v_4`)
    with outer 3px seam cushions anchored to `b00` so shorelines and wide pools merge with
    ZERO `FRAME_SEAM`, ZERO clipped lines, and ZERO dark dropout tiles, while tasteful
    biome surface features live cleanly inside `v_1..v_3`.
  - 47 canonical masks (`m_000.png`..`m_255.png`) synthesized via `synthesize_basin_47`
    with biome-matched `BasinRimSpec` (zero wrong-biome meadow-grass halos).
  - 5 distinct interior variants (`v_0.png`..`v_4.png`, with `v_0 == b00 == m_255`)
    and calm `outer.png` (`make_outer_tex`).
  - Verified via `verify_terrain_pack_dir(..., kind="water")` (`pv=0, av=0, #000000=0px`,
    `luma_std <= 20.0, mean_grad <= 14.0` across `m_255` and all `v_0..v_4`, exact 53 PNGs).

Slugs remade in-place under `tiledata/modern-city/global2000/terrain_packs/pack_a_water/`:
  1. swamp-murk     (outerKind="marsh_grass",     style="natural", organic_pit_rim=True)
  2. toxic-sludge   (outerKind="overgrown_earth", style="stone",   recessed_collar=True)
  3. molten-lava    (outerKind="volcanic_ash",    style="natural", organic_pit_rim=True)
  4. sewer-runoff   (outerKind="wet_concrete",    style="stone",   recessed_collar=True)
  5. cyber-coolant  (outerKind="tech_deck",       style="stone",   recessed_collar=True)
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OGV2_PKG = ROOT / "harness" / "object-gen-v2"
if str(OGV2_PKG) not in sys.path:
    sys.path.insert(0, str(OGV2_PKG))

from objectgen_v2.palette import _rgb_to_oklab_l100, load_palette  # noqa: E402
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

PALETTE_PATH = OGV2_PKG / "palettes" / "fable-city.json"
PACK_DIR = ROOT / "tiledata" / "modern-city" / "global2000" / "terrain_packs" / "pack_a_water"
VQA_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/terrain_packs_vqa/carbon_pack_ae/pack_a"
)
CHARSET_PATH = ROOT / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"

T = 16
Grid16 = list[list[Color]]
Stroke = list[tuple[int, int, Color]]


def load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        cols: list[Color] = []
        for hx in hexes:
            s = hx.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append((*rgb, 255))
        out[name] = cols
    return out


def stamp_inner(cell: Grid16, ox: int, oy: int, stroke: Stroke) -> None:
    """Write strictly inside interior `2..13 x 2..13` so the shared seam cushion never clips."""
    for dx, dy, col in stroke:
        px, py = ox + dx, oy + dy
        if 2 <= px <= 13 and 2 <= py <= 13:
            cell[py][px] = col


@dataclass(frozen=True)
class HorizontalLiquidBand:
    """Torus-wrapped tapered horizontal liquid current/undulation with optional soft swell belly."""

    y: int
    x_start: int
    length: int
    col_core: Color
    col_shoulder: Color
    belly_offset: int | None = None
    belly_len: int = 0
    belly_dy: int = 1
    belly_col: Color | None = None


def paint_liquid_band(
    grid: Grid16,
    hb: HorizontalLiquidBand,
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
        bcol = hb.belly_col if hb.belly_col is not None else hb.col_shoulder
        for k in range(hb.belly_len):
            xb = (hb.x_start + hb.belly_offset + k) % T
            if clip_interior and not (3 <= xb <= 12 and 3 <= yb <= 12):
                continue
            is_bend = (hb.belly_len >= 4) and (k in (0, hb.belly_len - 1))
            grid[yb][xb] = hb.col_shoulder if is_bend else bcol


def compose_calm_liquid_subcells(
    c_base: Color,
    trough_bands: tuple[HorizontalLiquidBand, ...],
    swell_bands: tuple[HorizontalLiquidBand, ...],
    *,
    c_micro_shift: Color,
    seed: int = 0,
) -> list[Grid16]:
    """Build 16 16x16 shared-seam liquid subcells (`b00..b15`) with matched density & luminance.

    - `b00` (`j=0`) is ultra-calm (~70-78% `c_base`) with staggered torus-wrapped tapered
      horizontal liquid undulations so 1-tile channels flow continuously with zero 16px
      stamp landmarks.
    - `b01..b15` (`j=1..15`) preserve `b00` on the outer 3px perimeter (`0..2` and `13..15`)
      so every seam crossing continues smoothly with zero clipped lines and zero `FRAME_SEAM`,
      while shifting interior band phases inside `3..12 x 3..12` at identical density.
    """
    b00: Grid16 = [[c_base for _ in range(T)] for _ in range(T)]
    for hb in trough_bands:
        paint_liquid_band(b00, hb, clip_interior=False)
    for hb in swell_bands:
        paint_liquid_band(b00, hb, clip_interior=False)

    subcells: list[Grid16] = []
    for j in range(16):
        cell = [row[:] for row in b00]
        if j > 0:
            for y in range(3, 13):
                for x in range(3, 13):
                    cell[y][x] = c_base

            for r_i, hb in enumerate(trough_bands):
                dx = ((j * 3 + r_i * 2 + seed) % 3) - 1
                adj = HorizontalLiquidBand(
                    y=hb.y,
                    x_start=(hb.x_start + dx) % T,
                    length=hb.length,
                    col_core=hb.col_core,
                    col_shoulder=hb.col_shoulder,
                    belly_offset=hb.belly_offset,
                    belly_len=hb.belly_len,
                    belly_dy=hb.belly_dy,
                    belly_col=hb.belly_col,
                )
                paint_liquid_band(cell, adj, clip_interior=True)

            for r_i, hb in enumerate(swell_bands):
                dx = ((j * 5 + r_i * 3 + (seed >> 1)) % 3) - 1
                b_off = (
                    max(1, min(hb.length - hb.belly_len - 1, hb.belly_offset + ((j + r_i) % 3) - 1))
                    if hb.belly_offset is not None and hb.belly_len > 0
                    else None
                )
                adj = HorizontalLiquidBand(
                    y=hb.y,
                    x_start=(hb.x_start + dx) % T,
                    length=hb.length,
                    col_core=hb.col_core,
                    col_shoulder=hb.col_shoulder,
                    belly_offset=b_off,
                    belly_len=hb.belly_len,
                    belly_dy=hb.belly_dy,
                    belly_col=hb.belly_col,
                )
                paint_liquid_band(cell, adj, clip_interior=True)

            # Guarantee 16/16 byte-distinct subcells via a soft 2px 1-step micro-current
            mx = 3 + ((j * 5 + seed) % 9)
            my = 3 + ((j * 3 + (seed >> 2)) % 10)
            cell[my][mx] = c_micro_shift
            cell[my][min(12, mx + 1)] = c_micro_shift

        subcells.append(cell)

    return subcells


def assemble_master_64(subcells: list[Grid16]) -> Image.Image:
    """Pack 16 16x16 subcells (`b00..b15`) into a 64x64 RGBA master and lock exact border ring."""
    if len(subcells) != 16:
        raise ValueError(f"Expected 16 subcells, got {len(subcells)}")
    b0 = subcells[0]
    for j in range(1, 16):
        sj = subcells[j]
        for k in range(T):
            sj[0][k] = b0[0][k]
            sj[15][k] = b0[15][k]
            sj[k][0] = b0[k][0]
            sj[k][15] = b0[k][15]

    im = Image.new("RGBA", (64, 64))
    buf: list[Color] = []
    for y in range(64):
        ty, ly = divmod(y, T)
        row_cells = [subcells[ty * 4 + tx][ly] for tx in range(4)]
        for tx in range(4):
            buf.extend(row_cells[tx])
    im.putdata(buf)
    return im


# ---------------------------------------------------------------------------
# 1. swamp-murk — Deep serene bog water, soft mossy-peat undulations & lily pads
# ---------------------------------------------------------------------------

def build_swamp_murk_master(R: dict[str, list[Color]]) -> Image.Image:
    c_base = R["midori"][1]     # #1c3638 (L=31.3) deep serene bog water base
    c_bog = R["foliage"][1]     # #163428 (L=29.8) soft deep bog green-teal shoulder
    c_peat = R["moss"][0]       # #232a1c (L=27.4) submerged dark peat undulation
    c_moss = R["foliage"][2]    # #204c2c (L=37.6) soft diffused submerged bog-moss swell
    c_swel = R["midori"][2]     # #2a4e48 (L=39.5) soft murky emerald water sheen

    # Floating lily pad palette (strictly in interior variants v_1 / v_2 / v_3)
    c_pad_sh = R["foliage"][0]  # #0e2024 under-pad contact shadow
    c_pad_dk = R["lawn"][1]     # #2f6a36 lily pad shaded rim
    c_pad_md = R["lawn"][2]     # #3d7b39 lily pad body
    c_pad_hi = R["lawn"][3]     # #4b8c3c lily pad NW sunlit lobe

    troughs = (
        HorizontalLiquidBand(y=3,  x_start=5,  length=10, col_core=c_peat, col_shoulder=c_bog, belly_offset=3, belly_len=4, belly_dy=1),
        HorizontalLiquidBand(y=7,  x_start=13, length=10, col_core=c_bog,  col_shoulder=c_bog),
        HorizontalLiquidBand(y=11, x_start=10, length=10, col_core=c_peat, col_shoulder=c_bog, belly_offset=3, belly_len=4, belly_dy=-1),
        HorizontalLiquidBand(y=15, x_start=2,  length=10, col_core=c_bog,  col_shoulder=c_bog),
    )
    swells = (
        HorizontalLiquidBand(y=1,  x_start=0,  length=10, col_core=c_swel, col_shoulder=c_moss, belly_offset=3, belly_len=4, belly_dy=1),
        HorizontalLiquidBand(y=5,  x_start=9,  length=9,  col_core=c_moss, col_shoulder=c_bog),
        HorizontalLiquidBand(y=9,  x_start=4,  length=10, col_core=c_swel, col_shoulder=c_moss, belly_offset=3, belly_len=4, belly_dy=1),
        HorizontalLiquidBand(y=13, x_start=12, length=9,  col_core=c_moss, col_shoulder=c_bog),
    )

    subcells = compose_calm_liquid_subcells(
        c_base,
        troughs,
        swells,
        c_micro_shift=c_bog,
        seed=4041,
    )

    lily_pad_east_notch: Stroke = [
        (1, 0, c_pad_hi), (2, 0, c_pad_md), (3, 0, c_pad_md), (4, 0, c_pad_dk),
        (0, 1, c_pad_hi), (1, 1, c_pad_md), (2, 1, c_pad_md), (3, 1, c_pad_sh),
        (0, 2, c_pad_md), (1, 2, c_pad_dk), (2, 2, c_pad_dk), (3, 2, c_pad_dk), (4, 2, c_pad_md),
        (1, 3, c_pad_sh), (2, 3, c_pad_sh), (3, 3, c_pad_sh),
    ]
    lily_pad_west_notch: Stroke = [
        (1, 0, c_pad_hi), (2, 0, c_pad_md), (3, 0, c_pad_dk),
        (0, 1, c_pad_sh), (1, 1, c_pad_md), (2, 1, c_pad_md), (3, 1, c_pad_dk), (4, 1, c_pad_dk),
        (0, 2, c_pad_md), (1, 2, c_pad_dk), (2, 2, c_pad_dk), (3, 2, c_pad_sh),
        (1, 3, c_pad_sh), (2, 3, c_pad_sh),
    ]
    lily_sprout_pair: Stroke = [
        (1, 0, c_pad_hi), (2, 0, c_pad_md), (3, 0, c_pad_dk),
        (0, 1, c_pad_md), (1, 1, c_pad_dk), (2, 1, c_pad_sh), (3, 1, c_pad_dk),
        (1, 2, c_pad_sh), (2, 2, c_pad_sh),
        (5, 2, c_pad_md), (6, 2, c_pad_dk),
        (5, 3, c_pad_sh), (6, 3, c_pad_sh),
    ]

    # v_1 (b02) and v_2 (b05) carry the subtle floating lily pads (+ companion sprout in v_3=b10)
    stamp_inner(subcells[2], 4, 4, lily_pad_east_notch)
    stamp_inner(subcells[5], 5, 4, lily_pad_west_notch)
    stamp_inner(subcells[10], 4, 6, lily_sprout_pair)
    stamp_inner(subcells[12], 5, 6, lily_pad_east_notch)

    return assemble_master_64(subcells)


# ---------------------------------------------------------------------------
# 2. toxic-sludge — Smooth viscous chartreuse-olive ooze & subtle simmering rings
# ---------------------------------------------------------------------------

def build_toxic_sludge_master(R: dict[str, list[Color]]) -> Image.Image:
    c_base = R["moss"][2]       # #566432 (L=47.9) smooth viscous chartreuse-olive ooze base
    c_vir = R["lawn"][1]        # #2f6a36 (L=47.1) smooth viridian chemical fold
    c_deep = R["moss"][1]       # #3a4526 (L=37.2) soft deep olive fold / bubble hollow
    c_swel = R["lawn"][2]       # #3d7b39 (L=52.5) gentle glowing toxic-green swirl shoulder
    c_lush = R["lawn"][3]       # #4b8c3c (L=57.8) luminous chartreuse-lime swirl core
    c_curr = R["moss"][3]       # #768644 (L=59.2) soft chartreuse viscous crest
    c_acid = R["lawn"][4]       # #5c9c3d (L=62.8) subtle simmering bubble ring rim
    c_bub = R["lawn"][5]        # #73b83e (L=71.2) 1px bubble ring NW glint

    troughs = (
        HorizontalLiquidBand(y=3,  x_start=6,  length=10, col_core=c_vir, col_shoulder=c_vir, belly_offset=2, belly_len=5, belly_dy=1),
        HorizontalLiquidBand(y=7,  x_start=14, length=9,  col_core=c_deep, col_shoulder=c_vir),
        HorizontalLiquidBand(y=11, x_start=10, length=10, col_core=c_vir, col_shoulder=c_vir, belly_offset=3, belly_len=5, belly_dy=-1),
        HorizontalLiquidBand(y=15, x_start=2,  length=9,  col_core=c_vir, col_shoulder=c_base),
    )
    swells = (
        HorizontalLiquidBand(y=1,  x_start=0,  length=11, col_core=c_lush, col_shoulder=c_swel, belly_offset=3, belly_len=5, belly_dy=1, belly_col=c_swel),
        HorizontalLiquidBand(y=5,  x_start=9,  length=10, col_core=c_curr, col_shoulder=c_swel, belly_offset=2, belly_len=4, belly_dy=1, belly_col=c_swel),
        HorizontalLiquidBand(y=9,  x_start=4,  length=11, col_core=c_lush, col_shoulder=c_swel, belly_offset=3, belly_len=5, belly_dy=1, belly_col=c_swel),
        HorizontalLiquidBand(y=13, x_start=12, length=10, col_core=c_curr, col_shoulder=c_swel),
    )

    subcells = compose_calm_liquid_subcells(
        c_base,
        troughs,
        swells,
        c_micro_shift=c_swel,
        seed=6063,
    )

    bubble_ring_a: Stroke = [
        (1, 0, c_bub), (2, 0, c_acid),
        (0, 1, c_acid), (1, 1, c_deep), (2, 1, c_vir), (3, 1, c_curr),
        (1, 2, c_curr), (2, 2, c_lush),
        (5, 3, c_acid), (6, 3, c_curr), (5, 4, c_vir),
    ]
    bubble_ring_b: Stroke = [
        (1, 0, c_acid), (2, 0, c_bub), (3, 0, c_curr),
        (0, 1, c_curr), (1, 1, c_vir), (2, 1, c_deep), (3, 1, c_acid),
        (1, 2, c_lush), (2, 2, c_curr),
    ]
    bubble_micro: Stroke = [
        (1, 0, c_acid), (2, 0, c_curr),
        (0, 1, c_curr), (1, 1, c_vir), (2, 1, c_lush),
        (4, 2, c_bub), (5, 2, c_curr), (4, 3, c_vir),
    ]

    stamp_inner(subcells[1], 4, 4, bubble_ring_a)
    stamp_inner(subcells[5], 5, 4, bubble_ring_b)
    stamp_inner(subcells[10], 5, 6, bubble_micro)
    stamp_inner(subcells[13], 5, 5, bubble_ring_b)

    return assemble_master_64(subcells)


# ---------------------------------------------------------------------------
# 3. molten-lava — Rich crimson magma, soft orange convection swells & basalt plates
# ---------------------------------------------------------------------------

def build_molten_lava_master(R: dict[str, list[Color]]) -> Image.Image:
    c_bed = R["red"][2]         # #8e2a30 (L=44.0) rich deep crimson-red molten magma base
    c_deep = R["maple"][2]      # #701c2c (L=36.9) deep crimson subduction trough
    c_emb = R["orange"][1]      # #783420 (L=41.4) warm dark magma ember shoulder
    c_aka = R["aka"][3]         # #8e3c38 (L=46.6) soft warm crimson convection shoulder
    c_warm = R["red"][3]        # #b84434 (L=54.4) glowing molten red-orange convection swell
    c_org = R["orange"][2]      # #a85420 (L=54.0) glowing molten orange convection core
    c_rib = R["orange"][3]      # #d07a2c (L=66.1) incandescent orange crust-collar glow
    c_slag = R["orange"][0]     # #4a2028 (L=30.6) cooling dark maroon slag rim
    c_bas_dk = R["tarmac"][0]   # #2a2838 (L=28.6) charred basalt plate underside shadow
    c_bas_md = R["tarmac"][1]   # #3a3848 (L=34.9) cooled dark basalt crust body
    c_bas_hi = R["tarmac"][2]   # #434151 (L=38.4) ash-dusted basalt crust top plane

    troughs = (
        HorizontalLiquidBand(y=3,  x_start=6,  length=9,  col_core=c_deep, col_shoulder=c_emb, belly_offset=2, belly_len=4, belly_dy=1),
        HorizontalLiquidBand(y=7,  x_start=14, length=10, col_core=c_emb,  col_shoulder=c_bed),
        HorizontalLiquidBand(y=11, x_start=10, length=9,  col_core=c_deep, col_shoulder=c_emb, belly_offset=3, belly_len=4, belly_dy=-1),
        HorizontalLiquidBand(y=15, x_start=2,  length=10, col_core=c_emb,  col_shoulder=c_bed),
    )
    swells = (
        HorizontalLiquidBand(y=1,  x_start=0,  length=11, col_core=c_warm, col_shoulder=c_aka, belly_offset=2, belly_len=6, belly_dy=1, belly_col=c_org),
        HorizontalLiquidBand(y=5,  x_start=9,  length=10, col_core=c_org,  col_shoulder=c_aka, belly_offset=2, belly_len=4, belly_dy=1, belly_col=c_warm),
        HorizontalLiquidBand(y=9,  x_start=4,  length=11, col_core=c_warm, col_shoulder=c_aka, belly_offset=3, belly_len=6, belly_dy=1, belly_col=c_org),
        HorizontalLiquidBand(y=13, x_start=12, length=10, col_core=c_org,  col_shoulder=c_aka),
    )

    subcells = compose_calm_liquid_subcells(
        c_bed,
        troughs,
        swells,
        c_micro_shift=c_aka,
        seed=1017,
    )

    # Well-sculpted 6-8px cooled dark basalt crust plates floating naturally in molten collars
    basalt_plate_7px: Stroke = [
        (1, -1, c_warm), (2, -1, c_org), (3, -1, c_warm), (4, -1, c_warm),
        (1, 0, c_bas_md), (2, 0, c_bas_hi), (3, 0, c_bas_hi), (4, 0, c_bas_md), (5, 0, c_bas_md), (6, 0, c_warm),
        (0, 1, c_bas_md), (1, 1, c_bas_hi), (2, 1, c_bas_md), (3, 1, c_bas_md), (4, 1, c_bas_hi), (5, 1, c_bas_dk), (6, 1, c_slag),
        (0, 2, c_slag), (1, 2, c_bas_dk), (2, 2, c_bas_dk), (3, 2, c_bas_md), (4, 2, c_bas_dk), (5, 2, c_slag), (6, 2, c_org),
        (1, 3, c_warm), (2, 3, c_org), (3, 3, c_rib), (4, 3, c_org), (5, 3, c_warm),
    ]
    basalt_plate_6px: Stroke = [
        (1, -1, c_warm), (2, -1, c_org), (3, -1, c_warm),
        (1, 0, c_bas_hi), (2, 0, c_bas_hi), (3, 0, c_bas_md), (4, 0, c_bas_md), (5, 0, c_org),
        (0, 1, c_bas_md), (1, 1, c_bas_md), (2, 1, c_bas_hi), (3, 1, c_bas_md), (4, 1, c_bas_dk), (5, 1, c_slag),
        (0, 2, c_slag), (1, 2, c_bas_dk), (2, 2, c_bas_dk), (3, 2, c_bas_dk), (4, 2, c_slag), (5, 2, c_org),
        (1, 3, c_org), (2, 3, c_rib), (3, 3, c_org), (4, 3, c_warm),
    ]
    basalt_shard_5px: Stroke = [
        (1, 0, c_org), (2, 0, c_rib), (3, 0, c_org),
        (0, 1, c_warm), (1, 1, c_bas_hi), (2, 1, c_bas_md), (3, 1, c_bas_md), (4, 1, c_bas_dk), (5, 1, c_warm),
        (1, 2, c_slag), (2, 2, c_bas_dk), (3, 2, c_bas_dk), (4, 2, c_slag),
        (1, 3, c_warm), (2, 3, c_org), (3, 3, c_rib), (4, 3, c_warm),
    ]

    stamp_inner(subcells[1], 3, 4, basalt_plate_7px)
    stamp_inner(subcells[5], 4, 4, basalt_plate_6px)
    stamp_inner(subcells[10], 5, 5, basalt_shard_5px)
    stamp_inner(subcells[13], 4, 5, basalt_plate_6px)

    return assemble_master_64(subcells)


# ---------------------------------------------------------------------------
# 4. sewer-runoff — Calm dark murky emerald-slate runoff with soft flow streaks
# ---------------------------------------------------------------------------

def build_sewer_runoff_master(R: dict[str, list[Color]]) -> Image.Image:
    c_base = R["midori"][1]     # #1c3638 (L=31.3) calm dark murky emerald-slate water base
    c_murk = R["moss"][0]       # #232a1c (L=27.4) murky dark olive-slate undertone
    c_deep = R["midori"][0]     # #12222c (L=24.3) soft deep sewer flow trough
    c_teal = R["midori"][2]     # #2a4e48 (L=39.5) soft emerald-slate fluid flow streak
    c_scum_lo = R["midori"][3]  # #3d6a5a (L=48.7) subtle murky scum wisp (v_1..v_3 only)
    c_scum_hi = R["midori"][4]  # #588868 (L=58.3) 1px faint suds glint (v_1 / v_2 only)

    troughs = (
        HorizontalLiquidBand(y=3,  x_start=5,  length=9,  col_core=c_deep, col_shoulder=c_murk, belly_offset=3, belly_len=3, belly_dy=1),
        HorizontalLiquidBand(y=7,  x_start=13, length=10, col_core=c_murk, col_shoulder=c_murk),
        HorizontalLiquidBand(y=11, x_start=10, length=9,  col_core=c_deep, col_shoulder=c_murk, belly_offset=3, belly_len=3, belly_dy=-1),
        HorizontalLiquidBand(y=15, x_start=2,  length=10, col_core=c_murk, col_shoulder=c_murk),
    )
    swells = (
        HorizontalLiquidBand(y=1,  x_start=0,  length=10, col_core=c_teal, col_shoulder=c_base, belly_offset=3, belly_len=4, belly_dy=1, belly_col=c_teal),
        HorizontalLiquidBand(y=5,  x_start=9,  length=10, col_core=c_teal, col_shoulder=c_base),
        HorizontalLiquidBand(y=9,  x_start=4,  length=10, col_core=c_teal, col_shoulder=c_base, belly_offset=3, belly_len=4, belly_dy=1, belly_col=c_teal),
        HorizontalLiquidBand(y=13, x_start=12, length=10, col_core=c_teal, col_shoulder=c_base),
    )

    subcells = compose_calm_liquid_subcells(
        c_base,
        troughs,
        swells,
        c_micro_shift=c_murk,
        seed=5059,
    )

    curved_scum_a: Stroke = [
        (0, 1, c_teal), (1, 0, c_teal), (2, 0, c_scum_lo), (3, 0, c_scum_hi),
        (3, 1, c_scum_lo), (4, 1, c_teal),
    ]
    curved_scum_b: Stroke = [
        (0, 0, c_teal), (1, 0, c_scum_lo), (2, 1, c_scum_lo), (3, 1, c_scum_hi),
        (4, 2, c_teal), (2, 2, c_teal),
    ]
    curved_scum_c: Stroke = [
        (0, 1, c_teal), (1, 0, c_scum_lo), (2, 0, c_scum_lo), (3, 1, c_teal),
    ]

    stamp_inner(subcells[1], 4, 4, curved_scum_a)
    stamp_inner(subcells[5], 5, 4, curved_scum_b)
    stamp_inner(subcells[10], 5, 6, curved_scum_c)
    stamp_inner(subcells[14], 5, 5, curved_scum_a)

    return assemble_master_64(subcells)


# ---------------------------------------------------------------------------
# 5. cyber-coolant — Luminous deep-teal plasma coolant & soft submerged glow nodes
# ---------------------------------------------------------------------------

def build_cyber_coolant_master(R: dict[str, list[Color]]) -> Image.Image:
    c_base = R["teal"][1]       # #144a50 (L=37.7) luminous deep-teal plasma coolant base
    c_ceru = R["glass"][2]      # #224868 (L=39.0) sleek cyber-cerulean plasma lane
    c_deep = R["glass"][1]      # #162a4a (L=28.6) soft deep conduit plasma trough
    c_shim_t = R["teal"][2]     # #20706c (L=49.7) smooth soft horizontal teal energy shimmer
    c_shim_g = R["glass"][3]    # #346a86 (L=50.0) smooth soft holographic cyan-blue shimmer
    c_plas = R["teal"][3]       # #3c9888 (L=62.0) soft submerged glow node inner core
    c_pulse = R["glass"][4]     # #5490a8 (L=62.2) soft holographic node core

    troughs = (
        HorizontalLiquidBand(y=3,  x_start=6,  length=9,  col_core=c_deep, col_shoulder=c_ceru),
        HorizontalLiquidBand(y=7,  x_start=14, length=10, col_core=c_ceru, col_shoulder=c_ceru, belly_offset=3, belly_len=4, belly_dy=1),
        HorizontalLiquidBand(y=11, x_start=11, length=9,  col_core=c_deep, col_shoulder=c_ceru),
        HorizontalLiquidBand(y=15, x_start=3,  length=10, col_core=c_ceru, col_shoulder=c_ceru),
    )
    swells = (
        HorizontalLiquidBand(y=1,  x_start=0,  length=10, col_core=c_shim_t, col_shoulder=c_ceru, belly_offset=3, belly_len=4, belly_dy=1, belly_col=c_shim_g),
        HorizontalLiquidBand(y=5,  x_start=9,  length=10, col_core=c_shim_g, col_shoulder=c_ceru),
        HorizontalLiquidBand(y=9,  x_start=4,  length=10, col_core=c_shim_t, col_shoulder=c_ceru, belly_offset=3, belly_len=4, belly_dy=1, belly_col=c_shim_g),
        HorizontalLiquidBand(y=13, x_start=12, length=10, col_core=c_shim_g, col_shoulder=c_ceru),
    )

    subcells = compose_calm_liquid_subcells(
        c_base,
        troughs,
        swells,
        c_micro_shift=c_ceru,
        seed=8087,
    )

    submerged_node_a: Stroke = [
        (1, 0, c_shim_t), (2, 0, c_shim_g), (3, 0, c_shim_t),
        (0, 1, c_shim_t), (1, 1, c_plas), (2, 1, c_pulse), (3, 1, c_plas), (4, 1, c_shim_g),
        (1, 2, c_shim_g), (2, 2, c_shim_t), (3, 2, c_shim_t),
    ]
    submerged_node_b: Stroke = [
        (1, 0, c_shim_g), (2, 0, c_shim_t),
        (0, 1, c_shim_t), (1, 1, c_pulse), (2, 1, c_plas), (3, 1, c_shim_g),
        (1, 2, c_shim_t), (2, 2, c_shim_g),
    ]

    stamp_inner(subcells[1], 4, 4, submerged_node_a)
    stamp_inner(subcells[5], 5, 4, submerged_node_b)
    stamp_inner(subcells[10], 6, 6, submerged_node_b)
    stamp_inner(subcells[12], 5, 5, submerged_node_a)

    return assemble_master_64(subcells)


# ---------------------------------------------------------------------------
# Slug Specifications & Full Pipeline Execution
# ---------------------------------------------------------------------------

def get_batch2_specs(R: dict[str, list[Color]]) -> list[dict[str, Any]]:
    return [
        {
            "slug": "swamp-murk",
            "outerKind": "marsh_grass",
            "style": "natural",
            "organic_pit_rim": True,
            "recessed_collar": False,
            "seed": 404,
            "v_subcells": (0, 2, 5, 10, 15),
            "forbid_meadow_grass_all": False,
            "builder": lambda: build_swamp_murk_master(R),
            "rim": BasinRimSpec(
                lip_light=R["moss"][2],      # #566432 mossy mud North inner crown
                lip_mid=R["moss"][1],        # #3a4526 damp mossy peat outer bevel (blends into marsh_grass)
                lip_dark=R["soil"][1],       # #44282a wet mud rim shadow
                face_top=R["soil"][2],       # #604034 damp brown muddy 3/4 North bank
                face_mid=R["soil"][1],       # #44282a dark peat mud mid-bank
                face_dark=R["soil"][0],      # #2a1a24 deep bog undercut
                waterline=R["foliage"][0],   # #0e2024 submerged murky swamp collar
                foam=R["moss"][2],
                joint_period=6,
            ),
        },
        {
            "slug": "toxic-sludge",
            "outerKind": "overgrown_earth",
            "style": "stone",
            "organic_pit_rim": False,
            "recessed_collar": True,
            "seed": 606,
            "v_subcells": (0, 1, 5, 10, 15),
            "forbid_meadow_grass_all": False,
            "builder": lambda: build_toxic_sludge_master(R),
            "rim": BasinRimSpec(
                lip_light=R["tarmac"][5],    # #615f6e weathered concrete containment curb highlight
                lip_mid=R["tarmac"][3],      # #4c4a5a cracked asphalt/concrete outer bevel & joint
                lip_dark=R["asphalt"][1],    # #2a2838 dark asphalt shadow
                face_top=R["tarmac"][2],     # #434151 upper weathered concrete wall course
                face_mid=R["asphalt"][2],    # #3a3848 lower damp concrete wall course
                face_dark=R["asphalt"][0],   # #1c1a2c deep concrete crack/joint shadow
                waterline=R["foliage"][0],   # #0e2024 dark chemical stain at sludge waterline
                foam=R["lawn"][4],
                joint_period=8,
            ),
        },
        {
            "slug": "molten-lava",
            "outerKind": "volcanic_ash",
            "style": "natural",
            "organic_pit_rim": True,
            "recessed_collar": False,
            "seed": 101,
            "v_subcells": (0, 1, 5, 10, 15),
            "forbid_meadow_grass_all": True,
            "builder": lambda: build_molten_lava_master(R),
            "rim": BasinRimSpec(
                lip_light=R["pavement"][3],  # #767084 rugged charred basalt North inner crown
                lip_mid=R["asphalt"][2],     # #3a3848 dark basalt outer bevel (merges with volcanic_ash)
                lip_dark=R["asphalt"][1],    # #2a2838 dark basalt rim shadow
                face_top=R["pavement"][2],   # #5a546c rugged basalt 3/4 North cliff upper rock
                face_mid=R["asphalt"][2],    # #3a3848 charred basalt cliff mid
                face_dark=R["kuro"][1],      # #201e30 deep volcanic pit undercut
                waterline=R["orange"][0],    # #4a2028 dark cooling maroon slag collar
                foam=R["orange"][3],
                joint_period=6,
            ),
        },
        {
            "slug": "sewer-runoff",
            "outerKind": "wet_concrete",
            "style": "stone",
            "organic_pit_rim": False,
            "recessed_collar": True,
            "seed": 505,
            "v_subcells": (0, 1, 5, 10, 15),
            "forbid_meadow_grass_all": True,
            "builder": lambda: build_sewer_runoff_master(R),
            "rim": BasinRimSpec(
                lip_light=R["pavement"][3],  # #767084 wet concrete coping curb highlight
                lip_mid=R["tarmac"][3],      # #4c4a5a wet concrete outer bevel & joint
                lip_dark=R["asphalt"][1],    # #2a2838 wet concrete shadow
                face_top=R["stone"][2],      # #6d6363 damp weathered brick/masonry upper course
                face_mid=R["stone"][1],      # #4a3a52 dark wet brick-stone lower course
                face_dark=R["asphalt"][0],   # #1c1a2c dark wet mortar course & brick joints
                waterline=R["midori"][0],    # #12222c submerged dark sewer scum line
                foam=R["midori"][3],
                joint_period=6,
            ),
        },
        {
            "slug": "cyber-coolant",
            "outerKind": "tech_deck",
            "style": "stone",
            "organic_pit_rim": False,
            "recessed_collar": True,
            "seed": 808,
            "v_subcells": (0, 1, 5, 10, 15),
            "forbid_meadow_grass_all": True,
            "builder": lambda: build_cyber_coolant_master(R),
            "rim": BasinRimSpec(
                lip_light=R["steel"][4],     # #848a92 crisp beveled machined steel rim highlight
                lip_mid=R["steel"][2],       # #484a58 gunmetal steel outer bevel & panel seam
                lip_dark=R["steel"][0],      # #1c1c2c deep steel seam shadow
                face_top=R["steel"][3],      # #646874 brushed metallic steel upper trough plate
                face_mid=R["kawara"][2],     # #3b4263 anodized blue-steel lower trough plate
                face_dark=R["steel"][1],     # #30303f precision machined panel joint
                waterline=R["teal"][0],      # #0c2a34 deep reactor teal shadow under steel wall
                foam=R["glass"][4],
                joint_period=8,
            ),
        },
    ]


def assert_zero_meadow_grass(folder: Path, R: dict[str, list[Color]]) -> None:
    """Ensure zero meadow-grass (`lawn`, `green`, `foliage`) pixels exist in non-vegetated biomes."""
    grass_rgbs = {
        c[:3]
        for rname in ("lawn", "green", "foliage")
        for c in R[rname]
    }
    for png in sorted(folder.glob("*.png")):
        im = Image.open(png).convert("RGBA")
        raw = im.tobytes()
        for i in range(0, len(raw), 4):
            rgb = (raw[i], raw[i + 1], raw[i + 2])
            if rgb in grass_rgbs:
                raise AssertionError(f"{folder.name}/{png.name} contains forbidden green grass RGB {rgb}!")


def tile_mean_oklab_l(img_path: Path) -> float:
    im = Image.open(img_path).convert("RGBA")
    raw = im.tobytes()
    total = 0.0
    for i in range(0, len(raw), 4):
        total += _rgb_to_oklab_l100(raw[i], raw[i + 1], raw[i + 2])
    return total / (len(raw) // 4)


def main() -> int:
    R = load_ramps()
    allowed_rgb = load_palette(PALETTE_PATH)
    VQA_DIR.mkdir(parents=True, exist_ok=True)
    charset_png = CHARSET_PATH if CHARSET_PATH.is_file() else None

    specs = get_batch2_specs(R)
    print(f"=== OGv2 Pack A Batch 2 — Generating {len(specs)} 64x64 Shared-Seam Liquid Autotiles ===")

    for spec in specs:
        slug = spec["slug"]
        rdir = PACK_DIR / slug
        rdir.mkdir(parents=True, exist_ok=True)

        for old_png in rdir.glob("*.png"):
            old_png.unlink()

        # 1. Craft & save 64x64 shared-seam master
        master_64 = spec["builder"]()
        master_path = VQA_DIR / f"{slug}_master64.png"
        master_64.save(master_path)

        seam_rep = verify_shared_seam_64(master_path, allowed_rgb, is_liquid=True)
        if not seam_rep.ok:
            raise AssertionError(f"{slug} master64 failed verify_shared_seam_64: {seam_rep.errors}")
        assert seam_rep.distinct_subcells == 16, (
            f"{slug}: expected 16 distinct subcells, got {seam_rep.distinct_subcells}"
        )

        # 2. Synthesize 47 canonical masks via synthesize_basin_47
        cells, bodies = synthesize_basin_47(
            master_64,
            rim=spec["rim"],
            frame_idx=0,
            n_frames=8,
            seed=spec["seed"],
            foam_Animated=False,
            style=spec["style"],
            flow_mode="calm",
            recessed_collar=spec["recessed_collar"],
            organic_pit_rim=spec["organic_pit_rim"],
        )
        assert len(cells) == 47, f"{slug}: expected 47 canonical cells, got {len(cells)}"
        for m in CANON_47:
            cells[m].save(rdir / f"m_{m:03d}.png")

        # 3. Save v_0..v_4 directly from 5 distinct subcells of master_64 (v_0 == b00 == m_255)
        v_indices: tuple[int, ...] = spec["v_subcells"]
        assert len(v_indices) == 5 and v_indices[0] == 0 and len(set(v_indices)) == 5
        v_imgs = [bodies[idx] for idx in v_indices]
        assert v_imgs[0].tobytes() == bodies[0].tobytes() == cells[255].tobytes(), (
            f"{slug}: v_0 must equal b00 and m_255!"
        )
        assert len({im.tobytes() for im in v_imgs}) == 5, f"{slug}: v_0..v_4 must be 5 distinct subcells!"
        for vi, vim in enumerate(v_imgs):
            vim.save(rdir / f"v_{vi}.png")

        # 4. Save outer.png using make_outer_tex(spec["outerKind"])
        out_arr = make_outer_tex(spec["outerKind"])
        Image.fromarray(out_arr, "RGBA").save(rdir / "outer.png")

        # 5. Verify exact 53 PNGs + palette/alpha/pure-black/contrast budgets + v_0..v_4 parity
        ok, metrics, errs = verify_terrain_pack_dir(rdir, kind="water", palette_path=PALETTE_PATH)
        if not ok:
            raise AssertionError(f"{slug} failed verify_terrain_pack_dir: {errs}")
        assert metrics["tiles"] == 53, f"{slug}: expected 53 PNGs, got {metrics['tiles']}"

        v_metrics: list[tuple[float, float]] = []
        v_lumas: list[float] = []
        for vi in range(5):
            vp = rdir / f"v_{vi}.png"
            v_std, _v_rng, v_grad = tile_contrast_metrics(vp)
            assert v_std <= 20.0 and v_grad <= 14.0, (
                f"{slug}/v_{vi}.png contrast exceeded budget: std={v_std:.2f}, grad={v_grad:.2f}"
            )
            v_metrics.append((round(v_std, 1), round(v_grad, 1)))
            v_lumas.append(tile_mean_oklab_l(vp))

        max_v_dl = max(abs(vl - v_lumas[0]) for vl in v_lumas[1:])
        assert max_v_dl <= 1.5, (
            f"{slug}: v_1..v_4 luminance drifted from v_0 by {max_v_dl:.2f} Oklab L (risk of FRAME_SEAM!)"
        )

        if spec["forbid_meadow_grass_all"]:
            assert_zero_meadow_grass(rdir, R)

        # 6. Render 3x live autotile QA sheet with RPG characters
        sheet_path = VQA_DIR / f"{slug}_sheet.png"
        render_terrain_qa_sheet(
            rdir,
            sheet_path,
            topology="47-blob",
            charset_png=charset_png,
            scale=3,
        )

        max_v_std = max(s for s, _ in v_metrics)
        max_v_grad = max(g for _, g in v_metrics)
        print(
            f"[PASS] {slug:14s} | tiles={metrics['tiles']} | "
            f"seam_ratio={seam_rep.subcell_seam_ratio:.2f} b00_dL={seam_rep.b00_body_l_diff:.2f} "
            f"v_max_dL={max_v_dl:.2f} grad_ratio={seam_rep.b00_body_grad_ratio:.2f} "
            f"distinct={seam_rep.distinct_subcells}/16 | "
            f"m_255(std={metrics['in'][0]:.1f}, grad={metrics['in'][2]:.1f}) "
            f"v0..4_max(std={max_v_std:.1f}, grad={max_v_grad:.1f}) "
            f"outer(std={metrics['out'][0]:.1f}, grad={metrics['out'][2]:.1f}) | "
            f"sheet={sheet_path}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
