#!/usr/bin/env python3
"""BoTW 2D Open-World Pilot — Batch 3 Terrain & Wild Ground Decals Generator.

Crafts genuine `object-gen-v2` Carbon 4 Medium pixel art strictly locked to `fable-city.json`
(`pv=0, av=0, #000000=0px`, binary alpha 0|255):
  1. `hyrule-steppe`  — 64x64 shared-seam sunlit highland meadow + `v_0..v_15` (`std <= 9.0, grad <= 5.5`)
  2. `hyrule-trail`   — 64x64 shared-seam sun-warmed highland dirt road + 47-blob autotile (`std <= 10.5, grad <= 6.5`)
  3. `crystal-brook`  — 64x64 shared-seam translucent teal-azure brook + natural organic basin 47-blob (`std <= 11.0, grad <= 6.0`)
  4. 6 Transparent Open-World Decals (`b3_terrain/decals/`):
       - `decal-wildflowers-a.png` (32x16)
       - `decal-tall-grass.png`    (32x16)
       - `decal-pebbles.png`       (16x16)
       - `decal-moss-stone.png`    (32x16)
       - `decal-ruin-flagstones.png` (32x32)
       - `decal-korok-ring.png`    (48x48)
  5. 3x Visual QA Sheets:
       - `_qa_trail_3x.png`
       - `_qa_brook_3x.png`
       - `_qa_steppe_decals_3x.png`
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OGV2_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.terrain import (  # noqa: E402
    CANON_47,
    BasinRimSpec,
    Color,
    CurbRimSpec,
    _h32,
    synthesize_basin_47,
    synthesize_natural_ground_47,
    verify_shared_seam_64,
)
from objectgen_v2.terrain_packs import (  # noqa: E402
    DEFAULT_PALETTE_PATH,
    rc,
    render_terrain_qa_sheet,
    tile_contrast_metrics,
    verify_terrain_pack_dir,
)

OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/botw_pilot/b3_terrain"
)
CHARSET_PATH = REPO_ROOT / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"

T = 16
TRANSPARENT: Color = (0, 0, 0, 0)
Grid = list[list[Color]]
VARIANT_5_INDICES: tuple[int, ...] = (0, 5, 10, 15, 7)


# ---------------------------------------------------------------------------
# Shared-Seam 64x64 Field & Grid Helpers
# ---------------------------------------------------------------------------

def _u01(ix: int, iy: int, seed: int) -> float:
    return (_h32(ix, iy, seed) & 0xFFFFFF) / float(0x1000000)


def _smooth(t: float) -> float:
    return t * t * (3.0 - 2.0 * t)


def grid_to_image(g: Grid) -> Image.Image:
    h = len(g)
    w = len(g[0])
    im = Image.new("RGBA", (w, h))
    im.putdata([g[y][x] for y in range(h) for x in range(w)])
    return im


def _assemble_shared_seam_64(sub_grids: list[Grid]) -> Grid:
    """Assemble 16 16x16 subcells into a 64x64 master locking border pixels (x in {0,15}, y in {0,15}) to b00."""
    assert len(sub_grids) == 16
    b00 = sub_grids[0]
    g64: Grid = [[b00[0][0] for _ in range(64)] for _ in range(64)]
    for idx in range(16):
        tx, ty = idx % 4, idx // 4
        sg = sub_grids[idx]
        for ly in range(16):
            for lx in range(16):
                col = b00[ly][lx] if (lx in (0, 15) or ly in (0, 15)) else sg[ly][lx]
                g64[ty * 16 + ly][tx * 16 + lx] = col
    return g64


def _eval_shared_lattice_16(
    cells_x: int,
    cells_y: int,
    s_seam: int,
    s_inner: int,
) -> list[list[float]]:
    """Evaluate a 16x16 two-octave scalar field whose border lattice nodes are shared across all 16 subcells."""
    def _g1(ix: int, iy: int) -> float:
        mx, my = ix % cells_x, iy % cells_y
        seed = s_seam if (mx == 0 or my == 0) else s_inner
        return _u01(mx, my, seed)

    cx2, cy2 = cells_x * 2, cells_y * 2

    def _g2(ix: int, iy: int) -> float:
        mx, my = ix % cx2, iy % cy2
        seed = (s_seam if (mx == 0 or my == 0) else s_inner) + 7919
        return _u01(mx, my, seed)

    out = [[0.0] * 16 for _ in range(16)]
    for ly in range(16):
        for lx in range(16):
            gx = ((lx + 0.5) / 16.0) * cells_x
            gy = ((ly + 0.5) / 16.0) * cells_y
            x0, y0 = int(math.floor(gx)), int(math.floor(gy))
            fx, fy = _smooth(gx - x0), _smooth(gy - y0)
            a = _g1(x0, y0) * (1.0 - fx) + _g1(x0 + 1, y0) * fx
            b = _g1(x0, y0 + 1) * (1.0 - fx) + _g1(x0 + 1, y0 + 1) * fx
            v_main = a * (1.0 - fy) + b * fy

            hx = ((lx + 0.5) / 16.0) * cx2
            hy = ((ly + 0.5) / 16.0) * cy2
            hx0, hy0 = int(math.floor(hx)), int(math.floor(hy))
            hfx, hfy = _smooth(hx - hx0), _smooth(hy - hy0)
            ha = _g2(hx0, hy0) * (1.0 - hfx) + _g2(hx0 + 1, hy0) * hfx
            hb = _g2(hx0, hy0 + 1) * (1.0 - hfx) + _g2(hx0 + 1, hy0 + 1) * hfx
            v_fine = ha * (1.0 - hfy) + hb * hfy
            out[ly][lx] = 0.72 * v_main + 0.28 * v_fine
    return out


def _quantile_norm_16(field: list[list[float]]) -> list[list[float]]:
    flat = sorted((field[y][x], y, x) for y in range(16) for x in range(16))
    out = [[0.0] * 16 for _ in range(16)]
    for rank, (_, y, x) in enumerate(flat):
        out[y][x] = (rank + 0.5) / 256.0
    return out


# ---------------------------------------------------------------------------
# 1. `hyrule-steppe` — 64x64 Shared-Seam Sunlit Highland Meadow
#    Budget: luma_std <= 9.0, mean_grad <= 5.5 across ALL 16 subcells!
#    Zero 16px blob/diamond grid repeat even when v_0 (outer.png) tiles solo!
# ---------------------------------------------------------------------------

def build_hyrule_steppe_master() -> Image.Image:
    """Lush sunlit BotW highland meadow (lawn[3] base, golden-green lawn[4]/moss[3] wisps & soft lawn[2] troughs)."""
    c_base = rc("lawn", 3)   # #4b8c3c (Y=111.4) lush sunlit highland grass base
    c_sun  = rc("lawn", 4)   # #5c9c3d (Y=125.9) wind-swept sunlit emerald grass blade
    c_gold = rc("moss", 3)   # #768644 (Y=121.8) warm sunlit golden-olive BotW meadow wisp
    c_sh   = rc("lawn", 2)   # #3d7b39 (Y=96.6)  whisper-soft grass trough shadow

    # Build ultra-calm, non-stamping b00 (~78% c_base, 4 staggered small wind-swept horizontal wisps
    # distributed evenly across all 4 quadrants and wrapping smoothly across x=15->0, zero big blobs!)
    b00: Grid = [[c_base for _ in range(T)] for _ in range(T)]
    b00_wisps: tuple[tuple[int, int, tuple[Color, ...]], ...] = (
        # (x_start, y, horizontal color run)
        (1,  1,  (c_gold, c_sun, c_sun)),
        (10, 2,  (c_sh, c_sh)),
        (6,  5,  (c_sh, c_gold, c_sun, c_sun)),
        (14, 6,  (c_gold, c_sun, c_gold)),      # wraps seamlessly across x=14,15,0
        (2,  9,  (c_sh, c_sh, c_gold)),
        (11, 10, (c_sun, c_sun, c_gold)),
        (5,  13, (c_gold, c_sun, c_sun)),
        (13, 14, (c_sh, c_sh)),
        (8,  0,  (c_gold, c_sun)),              # wraps smoothly with y=15 calm c_base
    )
    for xs, wy, cols in b00_wisps:
        for k, col in enumerate(cols):
            b00[wy % T][(xs + k) % T] = col
    # Two subtle upper-right wind-bent blade tips on b00
    b00[4][9] = c_sun
    b00[12][7] = c_sun

    sub_grids: list[Grid] = [b00]
    for idx in range(1, 16):
        tx, ty = idx % 4, idx // 4
        s = 4111 + idx * 173
        g: Grid = [row[:] for row in b00]
        # Reset interior 2..13 x 2..13 to calm c_base while preserving b00's 2px continuity collar
        for ly in range(2, 14):
            for lx in range(2, 14):
                g[ly][lx] = c_base

        # Macro 64x64 highland breeze phase shifts the golden-green vs emerald balance across the 4x4 meadow
        breeze_gold = ((tx + ty * 2 + idx) % 3 == 0)

        # 6 staggered, varied-length (2..5px) wind-swept grass wisps per interior subcell (matching b00 density!)
        row_slots = (2, 4, 6, 8, 10, 12)
        for ri, base_y in enumerate(row_slots):
            wy = base_y + (_h32(idx, ri, s) % 2)
            wx = 2 + ((_h32(idx, ri + 11, s) + ri * 5 + idx * 3) % 9)
            wlen = 2 + ((_h32(idx, ri + 23, s) + ri) % 3)  # 2..4 px
            if ri in (1, 4):
                # Soft grass shadow trough wisp
                for k in range(min(3, wlen)):
                    if wx + k <= 13:
                        g[wy][wx + k] = c_sh
                if wx + min(3, wlen) <= 13 and (ri + idx) % 2 == 0:
                    g[wy][wx + min(3, wlen)] = c_gold
            else:
                # Sunlit wind-swept emerald/golden grass wave wisp
                lead = c_gold if (breeze_gold or (ri + idx) % 2 == 0) else c_sun
                tail = c_sun if lead == c_gold else c_gold
                for k in range(wlen):
                    if wx + k <= 13:
                        g[wy][wx + k] = lead if k == 0 else (c_sun if k < wlen - 1 else tail)
                # Subtle 1px wind-leaning tip rising 1px up-right on 2 wisps per subcell
                if ri in (2, 5) and wy - 1 >= 2 and wx + wlen <= 13:
                    g[wy - 1][wx + wlen - 1] = c_sun

        sub_grids.append(g)

    return grid_to_image(_assemble_shared_seam_64(sub_grids))


# ---------------------------------------------------------------------------
# 2. `hyrule-trail` — 64x64 Shared-Seam Sun-Warmed Highland Dirt Road
#    Budget: std <= 10.5, grad <= 6.5 across ALL b00..b15, ZERO 16px stamp repeat!
# ---------------------------------------------------------------------------

def build_hyrule_trail_master() -> tuple[Image.Image, CurbRimSpec]:
    """Sun-warmed packed highland dirt road (earth[2..3] + earth[4]/straw[3] worn wheel-track drifts, zero stamp repeat)."""
    c_rut   = rc("earth", 1)  # #7e5c44 (Y=99.0)  soft damp earth rim bevel
    c_loam  = rc("earth", 2)  # #8d6b4f (Y=114.1) warm packed highland loam shallow rut
    c_sun   = rc("earth", 3)  # #9c7a5a (Y=129.0) sun-warmed packed trail body
    c_dust  = rc("earth", 4)  # #a98866 (Y=142.3) dry sun-baked sandy track drift
    c_track = rc("straw", 3)  # #aa9c5c (Y=152.9) worn golden-ochre wheel-track highlight
    c_peb   = rc("stone", 3)  # #928484 (Y=135.9) subtle embedded smooth limestone grit

    # Ultra-calm seamless b00: balanced horizontal/gently-undulating packed earth & worn dust bands
    # across all 4 quadrants so 1-2 tile roads & borders have ZERO 16px oval stamp repeat!
    b00: Grid = [[c_sun for _ in range(T)] for _ in range(T)]
    b00_drifts: tuple[tuple[int, int, tuple[Color, ...]], ...] = (
        (0,  1,  (c_dust, c_dust, c_track, c_dust)),
        (8,  2,  (c_loam, c_loam, c_loam)),
        (3,  5,  (c_loam, c_loam, c_loam, c_loam)),
        (11, 6,  (c_dust, c_track, c_dust, c_dust)),   # wraps smoothly toward right edge
        (1,  9,  (c_dust, c_dust, c_track, c_dust)),
        (9,  10, (c_loam, c_loam, c_loam)),
        (5,  13, (c_loam, c_loam, c_loam)),
        (13, 14, (c_dust, c_dust, c_track, c_dust)),   # wraps x=13,14,15,0
    )
    for xs, wy, cols in b00_drifts:
        for k, col in enumerate(cols):
            b00[wy % T][(xs + k) % T] = col
    # Soft 2px secondary shoulder touches so bands feel gently worn rather than ruled lines
    for sx, sy, col in ((1, 2, c_dust), (4, 6, c_loam), (12, 7, c_dust), (2, 10, c_dust), (14, 15, c_dust)):
        b00[sy][sx] = col

    sub_grids: list[Grid] = [b00]
    for idx in range(1, 16):
        s = 6217 + idx * 191
        g: Grid = [row[:] for row in b00]
        for ly in range(2, 14):
            for lx in range(2, 14):
                g[ly][lx] = c_sun

        # Meandering horizontal worn wheel-track & packed loam drifts inside 2..13 x 2..13
        row_slots = (2, 4, 6, 8, 10, 12)
        for ri, base_y in enumerate(row_slots):
            wy = base_y + (_h32(idx, ri, s) % 2)
            wx = 2 + ((_h32(idx, ri + 13, s) + ri * 4 + idx * 3) % 8)
            wlen = 3 + ((_h32(idx, ri + 29, s) + idx) % 3)  # 3..5 px
            if ri in (0, 3):
                # Shallow packed-loam wheel rut
                for k in range(wlen):
                    if wx + k <= 13:
                        g[wy][wx + k] = c_loam
                if wy + 1 <= 13 and wx + 1 <= 12:
                    g[wy + 1][wx + 1] = c_loam
            else:
                # Sun-warmed worn sandy wheel-track drift (earth[4] shoulder + straw[3] core)
                for k in range(wlen):
                    if wx + k <= 13:
                        is_core = (1 <= k <= wlen - 2) and ((ri + idx) % 2 == 0 or k == 1)
                        g[wy][wx + k] = c_track if is_core else c_dust
                if wy + 1 <= 13 and wx + 1 <= 12 and (ri + idx) % 2 == 1:
                    g[wy + 1][wx + 1] = c_dust

        # Sparse 2px embedded smooth grit pebble in select interior subcells
        if idx in (2, 5, 7, 10, 13, 15):
            px_i = 4 + (_h32(idx, 11, s) % 7)
            py_i = 4 + (_h32(idx, 17, s) % 7)
            g[py_i][px_i] = c_peb
            g[py_i][px_i + 1] = c_loam

        sub_grids.append(g)

    rim = CurbRimSpec(
        lip_light=c_dust,   # #a98866 sunlit warm sandy-earth crown
        lip_mid=c_loam,     # #8d6b4f packed highland loam shoulder
        lip_dark=c_rut,     # #7e5c44 soft damp earth verge (zero dark cartoon outline, zero green halo)
    )
    return grid_to_image(_assemble_shared_seam_64(sub_grids)), rim


# ---------------------------------------------------------------------------
# 3. `crystal-brook` — 64x64 Shared-Seam Translucent Teal-Azure Brook
#    Budget: v_max std <= 11.0, grad <= 6.0, ULTRA-CALM b00 matched to b01..b15!
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class HorizontalWaveBand:
    y: int
    x_start: int
    length: int
    col_core: Color
    col_shoulder: Color
    belly_offset: int | None = None
    belly_len: int = 0
    belly_dy: int = 1


def _paint_horizontal_band(
    grid: Grid,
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


def build_crystal_brook_master() -> tuple[Image.Image, BasinRimSpec]:
    """Translucent shallow-to-mid teal-azure highland brook with calm horizontal ripples & subtle riverbed pebbles."""
    c_base = rc("glass", 3)   # #346a86 (Y=93.0)  clear cerulean-teal brook body
    c_deep = rc("teal", 2)    # #20706c (Y=87.6)  cool emerald-teal current trough
    c_mid  = rc("tile", 3)    # #546a88 (Y=102.8) soft azure ripple shoulder
    c_aqua = rc("teal", 3)    # #3c9888 (Y=122.7) translucent shallow highland turquoise swell
    c_shim = rc("glass", 4)   # #5490a8 (Y=128.8) gentle sky-azure surface reflection

    # Underwater refracted riverbed pebble tones (close-luma so they read as submerged stones, not surface debris!)
    c_peb_halo = rc("midori", 3)  # #3d6a5a (Y=91.3)  water-refracted olive-teal stone rim
    c_peb_warm = rc("straw", 2)   # #857644 (Y=116.4) warm golden-ochre submerged pebble glint
    c_peb_buff = rc("earth", 2)   # #8d6b4f (Y=114.1) warm terracotta-buff river stone

    troughs = (
        HorizontalWaveBand(y=2,  x_start=6,  length=10, col_core=c_deep, col_shoulder=c_base),
        HorizontalWaveBand(y=6,  x_start=14, length=10, col_core=c_deep, col_shoulder=c_base),
        HorizontalWaveBand(y=10, x_start=11, length=10, col_core=c_deep, col_shoulder=c_base),
        HorizontalWaveBand(y=14, x_start=3,  length=10, col_core=c_deep, col_shoulder=c_base),
    )
    sheens = (
        HorizontalWaveBand(y=0,  x_start=0,  length=10, col_core=c_aqua, col_shoulder=c_mid, belly_offset=3, belly_len=4, belly_dy=1),
        HorizontalWaveBand(y=4,  x_start=9,  length=10, col_core=c_shim, col_shoulder=c_mid),
        HorizontalWaveBand(y=8,  x_start=4,  length=10, col_core=c_aqua, col_shoulder=c_mid, belly_offset=3, belly_len=4, belly_dy=1),
        HorizontalWaveBand(y=12, x_start=12, length=10, col_core=c_shim, col_shoulder=c_mid),
    )

    b00: Grid = [[c_base for _ in range(T)] for _ in range(T)]
    for hb in troughs:
        _paint_horizontal_band(b00, hb, clip_interior=False)
    for hb in sheens:
        _paint_horizontal_band(b00, hb, clip_interior=False)

    # Subtle submerged riverbed pebble glints in 2 interior subcells (b05 -> v_1, b10 -> v_2)
    pebble_accents: dict[int, tuple[tuple[int, int, Color], ...]] = {
        5: (
            # Small refracted warm river pebble cluster at (6..8, 6..7) + tiny companion glint at (10, 10)
            (5, 6, c_peb_halo), (6, 6, c_peb_warm), (7, 6, c_peb_buff), (8, 6, c_peb_halo),
            (6, 7, c_peb_halo), (7, 7, c_peb_halo),
            (10, 10, c_peb_warm), (11, 10, c_peb_halo),
        ),
        10: (
            # Subtle warm pebble pair seen through clear brook water at (5..7, 9..10)
            (4, 9, c_peb_halo), (5, 9, c_peb_warm), (6, 9, c_peb_buff), (7, 9, c_peb_halo),
            (5, 10, c_peb_halo), (6, 10, c_peb_halo),
        ),
        7: (
            # Soft crystal ripple shimmer on v_4
            (5, 5, c_aqua), (6, 5, c_shim), (7, 5, c_shim), (8, 5, c_aqua),
        ),
    }

    master = Image.new("RGBA", (64, 64))
    m_px = master.load()
    assert m_px is not None
    seed = 3187

    for j in range(16):
        cell = [row[:] for row in b00]
        if j > 0:
            for y in range(3, 13):
                for x in range(3, 13):
                    cell[y][x] = c_base

            for r_i, hb in enumerate(troughs):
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

            for r_i, hb in enumerate(sheens):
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

            # Guarantee 16/16 byte-distinct subcells with a soft 2px horizontal ripple shift
            mx = 3 + ((j * 5 + seed) % 9)
            my = 3 + ((j * 3 + (seed >> 2)) % 10)
            cell[my][mx] = c_mid
            cell[my][min(12, mx + 1)] = c_mid

            if j in pebble_accents:
                for px, py, pcol in pebble_accents[j]:
                    cell[py][px] = pcol

        ox, oy = (j % 4) * T, (j // 4) * T
        for ly in range(T):
            for lx in range(T):
                m_px[ox + lx, oy + ly] = cell[ly][lx]

    # Rounded organic mossy-earth bank spec
    rim = BasinRimSpec(
        lip_light=rc("moss", 3),     # #768644 sunlit golden-moss crown along North bank
        lip_mid=rc("moss", 2),       # #566432 lush olive-moss outer bevel blending into hyrule-steppe
        lip_dark=rc("foliage", 3),   # #2f6a36 soft shaded grassy-moss rim on W/E/S
        face_top=rc("earth", 3),     # #9c7a5a sunlit 3/4 warm highland earth bank slope
        face_mid=rc("earth", 1),     # #7e5c44 damp mossy-earth bank mottle
        face_dark=rc("soil", 2),     # #604034 wet dark river-earth bank toe
        waterline=rc("teal", 1),     # #144a50 cool translucent shallow-brook bank shadow
        foam=rc("glass", 5),         # #86b8c8 crystal water glint
        joint_period=7,
    )
    return master, rim


# ---------------------------------------------------------------------------
# 4. Six Transparent Open-World Decals (binary alpha 0|255, pv=0, av=0, #000000=0px)
# ---------------------------------------------------------------------------

def _canvas_from_ascii(rows: tuple[str, ...], legend: dict[str, Color]) -> Image.Image:
    h = len(rows)
    w = len(rows[0])
    im = Image.new("RGBA", (w, h), TRANSPARENT)
    px = im.load()
    assert px is not None
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Row {y} width {len(row)} != expected {w}")
        for x, ch in enumerate(row):
            if ch == ".":
                px[x, y] = TRANSPARENT
            else:
                px[x, y] = legend[ch]
    return im


def build_decal_wildflowers_a() -> Image.Image:
    """`decal-wildflowers-a.png` (32x16): Golden dandelions, white blossoms & blue Hyrule nightshade in soft grass."""
    legend: dict[str, Color] = {
        "g": rc("lawn", 1),     # #2f6a36 deep nestled grass root shadow
        "m": rc("lawn", 2),     # #3d7b39 mid shaded grass blade
        "l": rc("lawn", 3),     # #4b8c3c meadow grass blade
        "s": rc("lawn", 4),     # #5c9c3d sunlit emerald grass blade
        "t": rc("foliage", 5),  # #73b83e bright grass tip
        "Y": rc("yellow", 5),   # #f8eca0 bright golden dandelion center
        "y": rc("yellow", 4),   # #ecd060 golden dandelion petal
        "d": rc("yellow", 3),   # #d4ac38 warm dandelion lower petal
        "o": rc("orange", 3),   # #d07a2c dandelion amber cup
        "W": rc("white", 6),    # #fcfaf4 crisp white blossom petal
        "w": rc("cream", 5),    # #f2e8c4 warm cream blossom underside
        "C": rc("glass", 6),    # #c4e0e4 luminous pale-cyan Silent/Nightshade tip
        "B": rc("blue", 5),     # #a0c0e0 sky-blue nightshade upper petal
        "b": rc("blue", 4),     # #6c98cc azure nightshade petal
        "n": rc("blue", 3),     # #4470b0 deep cobalt nightshade throat
    }
    rows = (
        "................................",
        "...........C........t...........",
        ".....yY...CBC.....st.yY.........",
        "....yYYy..bnb....sl.yYYy........",
        "...t.do...ml..W..ml..do....t....",
        "..st.ml..slm.WYW.mg..ml...stC...",
        "..slmml.slmg..wl.slm.ml..slCBC..",
        "..lmgmg.mgg..yYmlmgg.mg..mlbnb..",
        "...gg....W...ydmg.gg..W...mlm...",
        "..st....WYW.smlml...sWYW..slmg..",
        ".slml...lwl.slmgm..slmwl.slmgg..",
        "..mgg..smlm.mggg.yYmgml..mggg...",
        "........mgg......ydg.gg.........",
        ".........s...W..sml.............",
        "........slm.WYW.mgg.............",
        ".........mg..w..................",
    )
    return _canvas_from_ascii(rows, legend)


def build_decal_tall_grass() -> Image.Image:
    """`decal-tall-grass.png` (32x16): Lush wind-swept knee-high emerald-gold BotW tall grass leaning softly right."""
    legend: dict[str, Color] = {
        "d": rc("lawn", 1),     # #2f6a36 rich emerald root tuck (no harsh near-black dots!)
        "m": rc("lawn", 2),     # #3d7b39 shaded lower grass clump
        "l": rc("lawn", 3),     # #4b8c3c mid emerald grass body
        "s": rc("lawn", 4),     # #5c9c3d sunlit emerald upper sweep
        "t": rc("lawn", 5),     # #73b83e bright sunlit blade crest
        "f": rc("foliage", 6),  # #a4d468 luminous yellow-green breeze tip
        "a": rc("moss", 4),     # #98a85e warm golden-green wind plume
        "p": rc("straw", 4),    # #cabe7c BotW sunlit golden seed plume tip
    }
    rows = (
        "........ap..........ap..........",
        ".......tfa...fp....tfa.....ap...",
        "......stf...tfa...stf.....tfa...",
        ".....stl...stf.apstl.....stf.fp.",
        "....stlm..stlm.tfstl..fp.stltfa.",
        "...mslm..mslm.stmslm.tfa.mslstf.",
        "...mlmd..mlmd.slmlmd.stl.mlmslm.",
        "..mmlmd.mmlmdmlmmlmdmslmmmlmlmd.",
        "..dmmmlstfmddmlstfddmlmstfmmdd..",
        "...ddstlmlmddstlmlmddstlmlmdd...",
        "....mslmmlmdmslmmlmdmslmmlmd....",
        "....mmlmddmdmmlmddmdmmlmddmd....",
        "....dmmddd..dmmddd..dmmddd......",
        ".....ddd.....ddd.....ddd........",
        "................................",
        "................................",
    )
    return _canvas_from_ascii(rows, legend)


def build_decal_pebbles() -> Image.Image:
    """`decal-pebbles.png` (16x16): Natural scattered smooth river/trail pebbles & dirt fleck."""
    legend: dict[str, Color] = {
        "H": rc("stone", 6),      # #dcd4c4 bright sun glint on main river pebble
        "h": rc("stone", 5),      # #c4b8ac smooth sunlit top
        "m": rc("stone", 4),      # #aa9a94 warm grey-buff pebble body
        "f": rc("flagstone", 4),  # #9c9a82 olive-grey smooth stone
        "s": rc("stone", 3),      # #928484 mid stone slope
        "d": rc("stone", 2),      # #6d6363 shaded 3/4 pebble underside
        "k": rc("flagstone", 2),  # #605f52 deep stone base bevel
        "e": rc("earth", 2),      # #8d6b4f warm trail dirt fleck
        "g": rc("lawn", 2),       # #3d7b39 soft turf contact shadow
    }
    rows = (
        "................",
        "................",
        ".........hhm....",
        "...HHhm..fmsd...",
        "..hhmmsd..gg....",
        "..mmsddk........",
        "...ggke...ee....",
        "................",
        "......hhf.......",
        ".....hmmsd.hhm..",
        "......dgk..msd..",
        "..hhm.......g...",
        "..msd....ee.....",
        "...gg...........",
        "................",
        "................",
    )
    return _canvas_from_ascii(rows, legend)


def build_decal_moss_stone() -> Image.Image:
    """`decal-moss-stone.png` (32x16): Low flat weathered highland limestone rock cluster with moss cushion."""
    legend: dict[str, Color] = {
        "L": rc("stone", 6),      # #dcd4c4 bright sunlit limestone top bevel
        "l": rc("stone", 5),      # #c4b8ac weathered pale limestone table
        "b": rc("flagstone", 5),  # #bab8a0 warm buff-grey limestone top
        "m": rc("stone", 4),      # #aa9a94 mid limestone plane
        "f": rc("flagstone", 3),  # #7e7c68 weathered 3/4 rock face
        "s": rc("stone", 3),      # #928484 shaded limestone face
        "d": rc("stone", 2),      # #6d6363 vertical rock fissure & lower bevel
        "k": rc("stone", 1),      # #4a3a52 deep basal rock shadow
        "M": rc("moss", 4),       # #98a85e sunlit velvet moss crown
        "v": rc("moss", 3),       # #768644 plush moss cushion body
        "c": rc("lawn", 3),       # #4b8c3c emerald moss/grass tuft
        "o": rc("moss", 2),       # #566432 shaded moss overhang
        "g": rc("lawn", 1),       # #2f6a36 deep grass root tuck around rock base
    }
    rows = (
        "................................",
        ".........MMMvvv.................",
        ".......MMMvvvvvooLLll...........",
        "......MMvvvvvooLLlllllbb........",
        ".....MMvvvoooLLlllllbbbbmm......",
        ".....oovooLLllllbbbmmmfssddMMv..",
        ".....ddfsslllbbmmmffssdddkMvvvl.",
        "...llldffssmmmffsssdddkkkoovllbm",
        "..llbmkkddffssddfffddkkkddfsbmfd",
        "..mfsddgkkddddkddddkkkggkddffdkk",
        "..dkkgg.ccgggkkkkkkggcc.gkkddkkg",
        "...ggg...gcgggggggggcg...gccggg.",
        "................................",
        "................................",
        "................................",
        "................................",
    )
    return _canvas_from_ascii(rows, legend)


def build_decal_ruin_flagstones() -> Image.Image:
    """`decal-ruin-flagstones.png` (32x32): Broken overgrown ancient Hyrule paved flagstones half-sunk in meadow grass."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    px = im.load()
    assert px is not None

    c_hi   = rc("stone", 6)      # #dcd4c4 sun-bleached ancient stone top-left bevel
    c_top  = rc("stone", 5)      # #c4b8ac pale weathered temple limestone top
    c_buff = rc("flagstone", 5)  # #bab8a0 warm buff limestone top variation
    c_mid  = rc("flagstone", 4)  # #9c9a82 worn ancient flagstone body
    c_worn = rc("stone", 4)      # #aa9a94 warm worn ashlar tone
    c_carv = rc("flagstone", 3)  # #7e7c68 faint sunken carved relief & hairline crack
    c_face = rc("stone", 2)      # #6d6363 2px 3/4 south vertical slab thickness
    c_deep = rc("flagstone", 1)  # #44443e deep joint/undercut shadow

    c_m_hi = rc("moss", 4)       # #98a85e sunlit moss cushion
    c_moss = rc("moss", 3)       # #768644 creeping ruin moss
    c_m_sh = rc("moss", 2)       # #566432 shaded joint moss
    c_gr_hi = rc("lawn", 4)      # #5c9c3d sunlit grass blade encroaching over stone
    c_gr   = rc("lawn", 3)       # #4b8c3c meadow grass tuft
    c_gr_sh = rc("lawn", 1)      # #2f6a36 grass root tuck
    c_flw  = rc("yellow", 4)     # #ecd060 tiny golden dandelion thriving in ruin crack

    def paint_slab(
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        *,
        tone: Color,
        alt_tone: Color,
        chip_mask: set[tuple[int, int]] | None = None,
        carved_inset: bool = False,
    ) -> None:
        chips = chip_mask or set()
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x, y) in chips or not (0 <= x < 32 and 0 <= y < 32):
                    continue
                # Corner chamfer for weathered ancient stone
                if (x in (x0, x1) and y in (y0, y1)):
                    continue
                is_n = (y == y0) or ((x, y - 1) in chips)
                is_w = (x == x0) or ((x - 1, y) in chips)
                is_s = (y == y1) or ((x, y + 1) in chips)
                is_e = (x == x1) or ((x + 1, y) in chips)
                if is_s:
                    col = c_face
                elif is_n or is_w:
                    col = c_hi if (x + y) % 4 != 0 else c_top
                elif is_e:
                    col = c_carv
                else:
                    h = _h32(x, y, 911) % 7
                    col = alt_tone if h in (0, 1) else tone
                    if carved_inset and (
                        (y in (y0 + 2, y1 - 2) and x0 + 2 <= x <= x1 - 2)
                        or (x in (x0 + 2, x1 - 2) and y0 + 2 <= y <= y1 - 2)
                    ):
                        col = c_carv if (y == y0 + 2 or x == x0 + 2) else c_top
                px[x, y] = col
                # 1px 3/4 south undercut shadow below slab bottom
                if is_s and y + 1 < 32 and px[x, y + 1][3] == 0:
                    px[x, y + 1] = c_deep if (x % 3 != 0) else c_m_sh

    # 1. Upper-left weathered temple slab (chipped NE corner)
    paint_slab(
        3, 3, 13, 10,
        tone=c_top,
        alt_tone=c_buff,
        chip_mask={(12, 3), (13, 3), (13, 4), (3, 10)},
    )
    # 2. Upper-right broken half-sunk slab fragment
    paint_slab(
        16, 4, 26, 9,
        tone=c_mid,
        alt_tone=c_worn,
        chip_mask={(25, 4), (26, 4), (26, 5), (24, 9), (25, 9), (26, 9)},
    )
    # 3. Grand central ancient carved Hyrule flagstone (with faint relief border & diagonal fracture!)
    paint_slab(
        7, 12, 23, 21,
        tone=c_buff,
        alt_tone=c_top,
        chip_mask={(7, 20), (7, 21), (8, 21), (23, 12), (23, 13)},
        carved_inset=True,
    )
    # Diagonal fracture across the grand central slab
    for fx, fy in ((12, 13), (13, 14), (13, 15), (14, 16), (15, 17), (15, 18), (16, 19), (17, 20)):
        px[fx, fy] = c_face
        if fx + 1 <= 22:
            px[fx + 1, fy] = c_hi if fy % 2 == 0 else c_top

    # 4. Lower-left small broken paving stone
    paint_slab(
        4, 23, 12, 28,
        tone=c_worn,
        alt_tone=c_mid,
        chip_mask={(4, 27), (4, 28), (5, 28)},
    )
    # 5. Lower-right detached corner stone fragment
    paint_slab(
        16, 23, 25, 27,
        tone=c_top,
        alt_tone=c_mid,
        chip_mask={(23, 26), (24, 26), (25, 26), (22, 27), (23, 27), (24, 27), (25, 27)},
    )
    # Tiny broken spall chip off to the east
    paint_slab(27, 15, 29, 17, tone=c_mid, alt_tone=c_worn)

    # Lush encroaching moss cushions & grass tufts growing between joints and broken edges
    tuft_pixels: tuple[tuple[int, int, Color], ...] = (
        # Joint between slab 1 & 2
        (14, 6, c_m_sh), (14, 7, c_moss), (15, 7, c_m_hi), (15, 8, c_moss), (14, 9, c_gr), (15, 9, c_gr_sh),
        # Grass spilling over NW of central slab
        (5, 11, c_gr_sh), (6, 11, c_gr), (6, 10, c_gr_hi), (7, 11, c_moss), (8, 11, c_m_hi),
        # Moss & tiny golden dandelion blooming out of the central fracture & east gap!
        (14, 15, c_moss), (15, 16, c_m_hi),
        (24, 15, c_gr_sh), (24, 14, c_gr), (25, 14, c_gr_hi), (25, 15, c_flw), (25, 16, c_gr),
        # Overgrown seam between central slab and lower slabs
        (11, 22, c_m_sh), (12, 22, c_moss), (13, 22, c_m_hi), (13, 23, c_gr), (14, 23, c_gr_hi),
        (14, 24, c_gr_sh), (15, 24, c_moss), (15, 25, c_m_sh),
        # South-east grass blades swallowing the sunken slab corner
        (22, 26, c_gr_sh), (23, 26, c_gr), (24, 25, c_gr_hi), (21, 27, c_moss), (22, 27, c_m_hi),
        # Soft outer perimeter grass blades so the ruin melts into the meadow
        (2, 6, c_gr_sh), (2, 5, c_gr), (3, 25, c_gr_sh), (3, 24, c_gr),
    )
    for tx, ty, col in tuft_pixels:
        if 0 <= tx < 32 and 0 <= ty < 32:
            px[tx, ty] = col

    return im


def _paint_korok_boulder(
    px,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    seed: int,
    mossy: bool = True,
) -> None:
    """Sculpt a rounded 3/4 highland mossy grey-buff boulder centered at (cx, cy) inside 48x48."""
    c_glint = rc("stone", 6)      # #dcd4c4 bright sunlit crown glint
    c_top   = rc("stone", 5)      # #c4b8ac pale sunlit limestone dome
    c_buff  = rc("flagstone", 5)  # #bab8a0 warm grey-buff boulder mid-top
    c_body  = rc("stone", 4)      # #aa9a94 mid stone slope
    c_shade = rc("flagstone", 3)  # #7e7c68 3/4 lower stone face
    c_face  = rc("stone", 2)      # #6d6363 shaded south rock belly
    c_base  = rc("stone", 1)      # #4a3a52 deep ground contact shadow

    c_m_hi  = rc("moss", 4)       # #98a85e sunlit moss cap
    c_moss  = rc("moss", 3)       # #768644 velvet moss patch
    c_gr    = rc("lawn", 2)       # #3d7b39 nestled grass blade at boulder base
    c_gr_dk = rc("lawn", 1)       # #2f6a36 deep turf contact shadow

    x0 = max(0, int(math.floor(cx - rx - 1.5)))
    x1 = min(47, int(math.ceil(cx + rx + 1.5)))
    y0 = max(0, int(math.floor(cy - ry - 1.5)))
    y1 = min(47, int(math.ceil(cy + ry + 2.0)))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x + 0.5 - cx) / rx
            ny = (y + 0.5 - cy) / ry
            # Slight organic rock asymmetry
            wob = 0.08 * math.sin(2.3 * nx + seed) + 0.07 * math.cos(2.1 * ny + seed * 1.7)
            r2 = nx * nx + ny * ny + wob
            if r2 <= 1.0:
                # 3/4 top-left sunlight vector (-0.45, -0.75)
                light = -0.42 * nx - 0.78 * ny
                if mossy and ny < -0.15 and nx < 0.45 and (r2 < 0.78):
                    col = c_m_hi if light > 0.36 else c_moss
                elif light > 0.46 and r2 < 0.62:
                    col = c_glint
                elif light > 0.16:
                    col = c_top if ((x + y + seed) % 3 != 0) else c_buff
                elif light > -0.22:
                    col = c_buff if ny < 0.1 else c_body
                elif light > -0.54:
                    col = c_shade
                else:
                    col = c_face if r2 < 0.86 else c_base
                px[x, y] = col
            elif r2 <= 1.30 and ny >= 0.55 and abs(nx) <= 0.85:
                # Ground-hugging grass/turf contact shadow under south face
                if px[x, y][3] == 0:
                    px[x, y] = c_gr_dk if abs(nx) < 0.45 else c_gr


def build_decal_korok_ring() -> Image.Image:
    """`decal-korok-ring.png` (48x48): Iconic 7-stone Korok Circle with empty East socket + loose 8th stone apart!"""
    im = Image.new("RGBA", (48, 48), TRANSPARENT)
    px = im.load()
    assert px is not None

    # Ring center slightly west so the ring + East gap + displaced 8th loose boulder fit naturally inside 48x48
    cx_ring, cy_ring = 19.0, 24.0
    rx_ring, ry_ring = 13.0, 12.2

    # 1. Subtle central fairy-ring clover/blossom hints & worn dirt socket at the EMPTY East slot (0 rad)
    c_sock_dk = rc("earth", 1)   # #7e5c44 shallow dirt socket shadow where the missing stone belongs
    c_sock_md = rc("earth", 2)   # #8d6b4f worn earth depression
    c_sock_hi = rc("earth", 3)   # #9c7a5a sunlit socket rim
    c_turf_sh = rc("lawn", 2)    # #3d7b39 soft trampled grass ring whisper
    c_clover  = rc("lawn", 4)    # #5c9c3d bright clover leaf inside circle
    c_flw_w   = rc("cream", 5)   # #f2e8c4 tiny white fairy-ring floret
    c_flw_y   = rc("yellow", 4)  # #ecd060 golden floret center

    # Empty East slot depression at angle = 0° -> (cx_ring + rx_ring, cy_ring) = (32.0, 24.0)
    gx_e, gy_e = cx_ring + rx_ring, cy_ring
    for y in range(int(gy_e - 3), int(gy_e + 4)):
        for x in range(int(gx_e - 3), int(gx_e + 4)):
            dx = (x + 0.5 - gx_e) / 3.1
            dy = (y + 0.5 - gy_e) / 2.4
            d2 = dx * dx + dy * dy
            if d2 <= 0.55:
                px[x, y] = c_sock_dk if dy < 0.0 else c_sock_md
            elif d2 <= 1.0:
                px[x, y] = c_sock_hi if dy > 0.2 else c_turf_sh

    # Tiny subtle clover & 2 miniature fairy-ring florets near the center of the stone circle
    center_accents: tuple[tuple[int, int, Color], ...] = (
        (18, 23, c_turf_sh), (19, 23, c_clover), (19, 24, c_flw_y), (18, 24, c_flw_w), (20, 24, c_flw_w),
        (16, 26, c_turf_sh), (17, 26, c_clover),
        (21, 21, c_clover), (22, 21, c_turf_sh),
    )
    for ax, ay, col in center_accents:
        px[ax, ay] = col

    # 2. Paint the 7 stones in the 8-slot circle (skipping slot 0 = East!)
    #    Draw back-to-front (sorted by sy ascending) for crisp 3/4 depth ordering.
    stone_slots: list[tuple[float, float, int]] = []
    for k in range(1, 8):  # k=0 (0° East) intentionally omitted!
        ang = k * (math.tau / 8.0)
        sx = cx_ring + rx_ring * math.cos(ang)
        sy = cy_ring + ry_ring * math.sin(ang)
        stone_slots.append((sy, sx, k))
    stone_slots.sort(key=lambda t: t[0])

    for sy, sx, k in stone_slots:
        b_rx = 3.35 + (0.20 if (k % 2 == 0) else -0.10)
        b_ry = 2.85 + (0.15 if (k % 3 == 0) else 0.0)
        _paint_korok_boulder(
            px,
            sx,
            sy,
            b_rx,
            b_ry,
            seed=100 + k * 37,
            mossy=(k in (1, 3, 5, 6)),
        )

    # 3. Loose 8th Missing Stone resting noticeably apart to the East-Southeast at (42.5, 29.5)
    #    with a faint 2-dot scuff trail hinting it rolled/sat out of the East socket!
    for tx, ty, col in ((36, 26, c_turf_sh), (38, 27, c_sock_md)):
        px[tx, ty] = col
    _paint_korok_boulder(px, 42.5, 29.5, 3.45, 2.95, seed=977, mossy=True)

    return im


# ---------------------------------------------------------------------------
# 5. Scene QA Renderer (`_qa_steppe_decals_3x.png` — 12x8 Steppe + 6 Decals + Characters)
# ---------------------------------------------------------------------------

def _load_preview_chars(charset_png: Path) -> list[Image.Image]:
    if not charset_png.is_file():
        return []
    sheet = Image.open(charset_png).convert("RGBA")
    if sheet.width < 288 or sheet.height < 256:
        return []
    return [
        sheet.crop(((i % 4) * 72 + 24, (i // 4) * 128 + 64, (i % 4) * 72 + 48, (i // 4) * 128 + 96))
        for i in range(6)
    ]


def render_steppe_decals_qa_sheet(
    steppe_dir: Path,
    decals_dir: Path,
    out_png: Path,
    *,
    charset_png: Path,
    scale: int = 3,
) -> Path:
    """Render a 12x8 tiled `hyrule-steppe` meadow (using all 16 subcells v_0..v_15) + all 6 decals + RPG characters."""
    W, H = 12, 8
    v_tiles = [Image.open(steppe_dir / f"v_{i}.png").convert("RGBA") for i in range(16)]
    canvas = Image.new("RGBA", (W * T, H * T))

    # Tile the 4x4 non-repeating shared-seam meadow 3x horizontally and 2x vertically
    for gy in range(H):
        for gx in range(W):
            v_idx = (gy % 4) * 4 + (gx % 4)
            canvas.paste(v_tiles[v_idx], (gx * T, gy * T))

    # Stamp all 6 decals at natural open-world positions across the 192x128 meadow
    stamps: tuple[tuple[str, int, int], ...] = (
        ("decal-ruin-flagstones.png", 1 * T, 1 * T),       # (16, 16)  32x32 ancient ruin flagstones (NW)
        ("decal-tall-grass.png",      1 * T, 5 * T + 4),   # (16, 84)  32x16 wind-swept BotW tall grass (SW)
        ("decal-wildflowers-a.png",   4 * T + 4, 2 * T),   # (68, 32)  32x16 golden/white/blue wildflowers
        ("decal-moss-stone.png",      4 * T, 6 * T),       # (64, 96)  32x16 weathered highland moss limestone
        ("decal-pebbles.png",         6 * T, 4 * T),       # (96, 64)  16x16 scattered smooth pebbles
        ("decal-korok-ring.png",      8 * T, 2 * T),       # (128, 32) 48x48 Korok Stone Circle Puzzle (East)
    )
    for fname, px_x, px_y in stamps:
        dec = Image.open(decals_dir / fname).convert("RGBA")
        canvas.alpha_composite(dec, (px_x, px_y))

    # Stamp 24x32 RPG characters testing figure-ground pop right beside the decals!
    chars = _load_preview_chars(charset_png)
    if chars:
        char_spots = (
            (0, 3 * T + 2, 3 * T - 8),    # Hero standing between ruin flagstones & wildflowers
            (1, 7 * T - 4, 3 * T + 4),    # Explorer inspecting the Korok Stone Circle puzzle!
            (3, 6 * T + 8, 5 * T + 8),    # Traveler walking east of moss stone (zero overlap!)
        )
        for ci, cx, cy in char_spots:
            canvas.alpha_composite(chars[ci % len(chars)], (cx, cy))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.resize((canvas.width * scale, canvas.height * scale), Image.Resampling.NEAREST).save(out_png)
    return out_png


# ---------------------------------------------------------------------------
# Main Execution & Strict Mechanical Gate Assertions
# ---------------------------------------------------------------------------

def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(DEFAULT_PALETTE_PATH)

    print("=== BoTW 2D Open-World Pilot — Batch 3 Terrain & Decals ===")

    # ── 1. hyrule-steppe ────────────────────────────────────────────────────
    steppe_master = build_hyrule_steppe_master()
    steppe_master_path = OUT_DIR / "hyrule-steppe_master64.png"
    steppe_master.save(steppe_master_path)

    steppe_seam = verify_shared_seam_64(steppe_master_path, allowed_rgb, is_liquid=False)
    assert steppe_seam.ok, f"hyrule-steppe verify_shared_seam_64 FAILED: {steppe_seam.errors}"
    assert steppe_seam.distinct_subcells == 16, f"hyrule-steppe distinct={steppe_seam.distinct_subcells} != 16"

    steppe_dir = OUT_DIR / "hyrule-steppe"
    steppe_dir.mkdir(parents=True, exist_ok=True)
    steppe_std_max = 0.0
    steppe_grad_max = 0.0
    for idx in range(16):
        tx, ty = idx % 4, idx // 4
        sub = steppe_master.crop((tx * T, ty * T, (tx + 1) * T, (ty + 1) * T))
        vp = steppe_dir / f"v_{idx}.png"
        sub.save(vp)
        rep = verify_sprite(vp, allowed_rgb, forbid_pure_black=True)
        assert rep.ok, f"hyrule-steppe/v_{idx}.png verify_sprite FAILED: {rep.errors}"
        s_std, _s_rng, s_grad = tile_contrast_metrics(vp)
        assert s_std <= 9.0, f"hyrule-steppe/v_{idx}.png luma_std={s_std:.2f} > 9.0"
        assert s_grad <= 5.5, f"hyrule-steppe/v_{idx}.png mean_grad={s_grad:.2f} > 5.5"
        steppe_std_max = max(steppe_std_max, s_std)
        steppe_grad_max = max(steppe_grad_max, s_grad)

    ok_st, st_metrics, st_errs = verify_terrain_pack_dir(steppe_dir, kind="biome")
    assert ok_st, f"hyrule-steppe verify_terrain_pack_dir FAILED: {st_errs}"
    steppe_v0 = Image.open(steppe_dir / "v_0.png").convert("RGBA")

    print(
        f"[PASS] hyrule-steppe | master64: distinct={steppe_seam.distinct_subcells}/16 "
        f"seamR={steppe_seam.subcell_seam_ratio:.2f} b00_dL={steppe_seam.b00_body_l_diff:.2f} "
        f"gradR={steppe_seam.b00_body_grad_ratio:.2f} okL_span={steppe_seam.oklab_dl_span:.2f} "
        f"adj_dL={steppe_seam.adj_oklab_dl:.2f} | v0..v15 max=(std={steppe_std_max:.2f}, grad={steppe_grad_max:.2f})"
    )

    # ── 2. hyrule-trail ─────────────────────────────────────────────────────
    trail_master, trail_rim = build_hyrule_trail_master()
    trail_master_path = OUT_DIR / "hyrule-trail_master64.png"
    trail_master.save(trail_master_path)

    trail_seam = verify_shared_seam_64(trail_master_path, allowed_rgb, is_liquid=False)
    assert trail_seam.ok, f"hyrule-trail verify_shared_seam_64 FAILED: {trail_seam.errors}"
    assert trail_seam.distinct_subcells == 16, f"hyrule-trail distinct={trail_seam.distinct_subcells} != 16"

    trail_cells, trail_bodies = synthesize_natural_ground_47(trail_master, rim=trail_rim, seed=307)
    trail_dir = OUT_DIR / "hyrule-trail"
    trail_dir.mkdir(parents=True, exist_ok=True)
    for m in CANON_47:
        trail_cells[m].save(trail_dir / f"m_{m:03d}.png")
    for vi, b_idx in enumerate(VARIANT_5_INDICES):
        trail_bodies[b_idx].save(trail_dir / f"v_{vi}.png")
    steppe_v0.save(trail_dir / "outer.png")

    assert (
        Image.open(trail_dir / "v_0.png").tobytes()
        == trail_bodies[0].tobytes()
        == Image.open(trail_dir / "m_255.png").tobytes()
    ), "hyrule-trail: v_0 == b00 == m_255 failed!"
    assert len({Image.open(trail_dir / f"v_{i}.png").tobytes() for i in range(5)}) == 5

    trail_std_max = 0.0
    trail_grad_max = 0.0
    for bi, bim in enumerate(trail_bodies):
        tmp_p = OUT_DIR / f"_tmp_trail_b{bi:02d}.png"
        bim.save(tmp_p)
        b_std, _b_rng, b_grad = tile_contrast_metrics(tmp_p)
        tmp_p.unlink(missing_ok=True)
        assert b_std <= 10.5, f"hyrule-trail b{bi:02d} luma_std={b_std:.2f} > 10.5"
        assert b_grad <= 6.5, f"hyrule-trail b{bi:02d} mean_grad={b_grad:.2f} > 6.5"
        trail_std_max = max(trail_std_max, b_std)
        trail_grad_max = max(trail_grad_max, b_grad)

    ok_tr, tr_metrics, tr_errs = verify_terrain_pack_dir(trail_dir, kind="biome")
    assert ok_tr, f"hyrule-trail verify_terrain_pack_dir FAILED: {tr_errs}"
    assert tr_metrics["tiles"] == 53, f"hyrule-trail expected 53 PNGs, got {tr_metrics['tiles']}"

    print(
        f"[PASS] hyrule-trail  | master64: distinct={trail_seam.distinct_subcells}/16 "
        f"seamR={trail_seam.subcell_seam_ratio:.2f} b00_dL={trail_seam.b00_body_l_diff:.2f} "
        f"gradR={trail_seam.b00_body_grad_ratio:.2f} okL_span={trail_seam.oklab_dl_span:.2f} "
        f"adj_dL={trail_seam.adj_oklab_dl:.2f} | pack53: in={tr_metrics['in']} out={tr_metrics['out']} "
        f"b00..15 max=(std={trail_std_max:.2f}, grad={trail_grad_max:.2f})"
    )

    # ── 3. crystal-brook ────────────────────────────────────────────────────
    brook_master, brook_rim = build_crystal_brook_master()
    brook_master_path = OUT_DIR / "crystal-brook_master64.png"
    brook_master.save(brook_master_path)

    brook_seam = verify_shared_seam_64(brook_master_path, allowed_rgb, is_liquid=True)
    assert brook_seam.ok, f"crystal-brook verify_shared_seam_64 FAILED: {brook_seam.errors}"
    assert brook_seam.distinct_subcells == 16, f"crystal-brook distinct={brook_seam.distinct_subcells} != 16"

    brook_cells, brook_bodies = synthesize_basin_47(
        brook_master,
        rim=brook_rim,
        frame_idx=0,
        n_frames=8,
        seed=409,
        foam_Animated=True,
        style="natural",
        flow_mode="calm",
        recessed_collar=False,
        organic_pit_rim=True,
    )
    brook_dir = OUT_DIR / "crystal-brook"
    brook_dir.mkdir(parents=True, exist_ok=True)
    for m in CANON_47:
        brook_cells[m].save(brook_dir / f"m_{m:03d}.png")
    for vi, b_idx in enumerate((0, 5, 10, 7, 13)):
        brook_bodies[b_idx].save(brook_dir / f"v_{vi}.png")
    steppe_v0.save(brook_dir / "outer.png")

    assert (
        Image.open(brook_dir / "v_0.png").tobytes()
        == brook_bodies[0].tobytes()
        == Image.open(brook_dir / "m_255.png").tobytes()
    ), "crystal-brook: v_0 == b00 == m_255 failed!"
    assert len({Image.open(brook_dir / f"v_{i}.png").tobytes() for i in range(5)}) == 5

    brook_v_std_max = 0.0
    brook_v_grad_max = 0.0
    for bi, bim in enumerate(brook_bodies):
        tmp_p = OUT_DIR / f"_tmp_brook_b{bi:02d}.png"
        bim.save(tmp_p)
        b_std, _b_rng, b_grad = tile_contrast_metrics(tmp_p)
        tmp_p.unlink(missing_ok=True)
        assert b_std <= 11.0, f"crystal-brook b{bi:02d} luma_std={b_std:.2f} > 11.0"
        assert b_grad <= 6.0, f"crystal-brook b{bi:02d} mean_grad={b_grad:.2f} > 6.0"
        brook_v_std_max = max(brook_v_std_max, b_std)
        brook_v_grad_max = max(brook_v_grad_max, b_grad)

    ok_br, br_metrics, br_errs = verify_terrain_pack_dir(brook_dir, kind="water")
    assert ok_br, f"crystal-brook verify_terrain_pack_dir FAILED: {br_errs}"
    assert br_metrics["tiles"] == 53, f"crystal-brook expected 53 PNGs, got {br_metrics['tiles']}"

    print(
        f"[PASS] crystal-brook | master64: distinct={brook_seam.distinct_subcells}/16 "
        f"seamR={brook_seam.subcell_seam_ratio:.2f} b00_dL={brook_seam.b00_body_l_diff:.2f} "
        f"gradR={brook_seam.b00_body_grad_ratio:.2f} okL_span={brook_seam.oklab_dl_span:.2f} | "
        f"pack53: in={br_metrics['in']} out={br_metrics['out']} "
        f"v_max=(std={brook_v_std_max:.2f}, grad={brook_v_grad_max:.2f})"
    )

    # ── 4. Six Transparent Open-World Decals ────────────────────────────────
    decals_dir = OUT_DIR / "decals"
    decals_dir.mkdir(parents=True, exist_ok=True)
    decal_specs: tuple[tuple[str, tuple[int, int], Image.Image], ...] = (
        ("decal-wildflowers-a.png",   (32, 16), build_decal_wildflowers_a()),
        ("decal-tall-grass.png",      (32, 16), build_decal_tall_grass()),
        ("decal-pebbles.png",         (16, 16), build_decal_pebbles()),
        ("decal-moss-stone.png",      (32, 16), build_decal_moss_stone()),
        ("decal-ruin-flagstones.png", (32, 32), build_decal_ruin_flagstones()),
        ("decal-korok-ring.png",      (48, 48), build_decal_korok_ring()),
    )
    for fname, expected_sz, im in decal_specs:
        assert im.size == expected_sz, f"{fname}: size {im.size} != {expected_sz}"
        dp = decals_dir / fname
        im.save(dp)
        rep = verify_sprite(dp, allowed_rgb, forbid_pure_black=True)
        assert rep.ok, f"{fname} verify_sprite FAILED: {rep.errors}"
        assert 0 < rep.opaque_pixels < (expected_sz[0] * expected_sz[1]), (
            f"{fname} must be transparent decal, opaque={rep.opaque_pixels}/{expected_sz[0]*expected_sz[1]}"
        )
        print(
            f"[PASS] {fname:26s} | size={im.width}x{im.height} opaque={rep.opaque_pixels:4d}px "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels}"
        )

    # ── 5. Render 3x Visual QA Sheets ───────────────────────────────────────
    qa_trail = render_terrain_qa_sheet(
        trail_dir,
        OUT_DIR / "_qa_trail_3x.png",
        topology="47-blob",
        charset_png=CHARSET_PATH,
        scale=3,
    )
    qa_brook = render_terrain_qa_sheet(
        brook_dir,
        OUT_DIR / "_qa_brook_3x.png",
        topology="47-blob",
        charset_png=CHARSET_PATH,
        scale=3,
    )
    qa_steppe = render_steppe_decals_qa_sheet(
        steppe_dir,
        decals_dir,
        OUT_DIR / "_qa_steppe_decals_3x.png",
        charset_png=CHARSET_PATH,
        scale=3,
    )
    print(f"[QA] Rendered 3x sheets:\n  - {qa_trail}\n  - {qa_brook}\n  - {qa_steppe}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
