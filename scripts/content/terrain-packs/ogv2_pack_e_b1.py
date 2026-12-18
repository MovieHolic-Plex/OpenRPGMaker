#!/usr/bin/env python3
"""Stage 3 Batch 3 — Pack E Batch 1: 6 Outdoor Biome 47-Blob Autotiles (Carbon 4 Medium Remake).

Crafts genuine 64x64 4x4 shared-seam terrain masters (`b00..b15`) and synthesizes all 47
canonical 8-way blob masks (`m_000..m_255`), 5 subcell interior variants (`v_0..v_4` with
`v_0 == b00 == m_255`), and `outer.png` via `objectgen_v2.terrain` & `objectgen_v2.terrain_packs`.

Biomes remade in-place under `tiledata/modern-city/global2000/terrain_packs/pack_e_biomes/<slug>/`:
  1. autumn-leaves   (outerKind="overgrown_earth")
  2. forest-moss     (outerKind="dark_overgrown")
  3. farmland-soil   (outerKind="grass_lawn")
  4. beach-sand      (outerKind="desert_sand")      [ZERO green pixels]
  5. volcanic-crater (outerKind="volcanic_ash")     [ZERO green pixels]
  6. snow-turf       (outerKind="snow_ground")      [ZERO green pixels]
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "harness/object-gen-v2") not in sys.path:
    sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.terrain import (  # noqa: E402
    CANON_47,
    DIRS,
    Color,
    CurbRimSpec,
    _h32,
    synthesize_natural_ground_47,
    verify_shared_seam_64,
)
from objectgen_v2.terrain_packs import (  # noqa: E402
    DEFAULT_PALETTE_PATH,
    make_outer_tex,
    rc,
    render_terrain_qa_sheet,
    tile_contrast_metrics,
    verify_terrain_pack_dir,
)

PACK_E_OUT_ROOT = ROOT / "tiledata/modern-city/global2000/terrain_packs/pack_e_biomes"
VQA_SCRATCH_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/terrain_packs_vqa/carbon_pack_ae/pack_e"
)
CHARSET_PATH = ROOT / "public/assets/generated/charsets/FantasyPeople1.png"

Grid = list[list[Color]]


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
            out[ly][lx] = 0.68 * v_main + 0.32 * v_fine
    return out


def _quantile_norm_16(field: list[list[float]]) -> list[list[float]]:
    flat = sorted((field[y][x], y, x) for y in range(16) for x in range(16))
    out = [[0.0] * 16 for _ in range(16)]
    for rank, (_, y, x) in enumerate(flat):
        out[y][x] = (rank + 0.5) / 256.0
    return out


def _synthesize_organic_biome_47(
    master_64: Image.Image,
    outer_im: Image.Image,
    *,
    slug: str,
    seed: int = 0,
) -> tuple[dict[int, Image.Image], list[Image.Image]]:
    """Synthesize 47 canonical cells with smooth C1-filleted rounded/scalloped natural borders over `outer_im`."""
    im64 = master_64.convert("RGBA")
    bodies_16 = [
        im64.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
        for ty in range(4)
        for tx in range(4)
    ]
    b00 = bodies_16[0]
    b00_px = b00.load()
    out_px = outer_im.convert("RGBA").load()
    assert b00_px is not None and out_px is not None

    tau16 = math.tau / 16.0
    if slug in ("beach-sand", "snow-turf"):
        a1, a2, fillet_r = 0.62, 0.20, 3.55
    elif slug == "volcanic-crater":
        a1, a2, fillet_r = 0.48, 0.34, 3.30
    else:
        # Soft organic scalloped lobes for autumn-leaves & forest-moss (gentle plump scallops, zero C-dent)
        a1, a2, fillet_r = 0.44, 0.34, 3.35

    def _edge_prof(k: int, ph1: float, ph2: float) -> float:
        t = (k + 0.5) / 16.0
        # Smoothly locks to 2.0 at k in {0, 15} so adjacent border/concave tiles join with 0px step
        env = math.sin(math.pi * t) ** 2
        return 2.0 + env * (
            a1 * math.sin(tau16 * (k + 0.5) + ph1)
            + a2 * math.sin(2.0 * tau16 * (k + 0.5) + ph2)
        )

    prof_n = tuple(_edge_prof(x, seed * 0.7 + 0.4, seed * 1.3 + 1.1) for x in range(16))
    prof_s = tuple(_edge_prof(x, seed * 1.1 + 2.3, seed * 0.9 + 0.5) for x in range(16))
    prof_w = tuple(_edge_prof(y, seed * 0.9 + 1.7, seed * 1.5 + 2.0) for y in range(16))
    prof_e = tuple(_edge_prof(y, seed * 1.3 + 0.8, seed * 0.7 + 2.7) for y in range(16))

    # Biome-specific soft 3/4 rim materials (ZERO random 1px comb-teeth!)
    c_al_sh_out = rc("foliage", 1)
    c_al_dark = rc("cedar", 2)
    c_al_cedar = rc("cedar", 3)
    c_al_russet = rc("aka", 4)
    c_al_amber = rc("cha", 5)

    c_fm_sh_out = rc("foliage", 0)
    c_fm_mid_out = rc("foliage", 2)
    c_fm_crev = rc("foliage", 3)
    c_fm_base = rc("lawn", 2)
    c_fm_plush = rc("lawn", 3)
    c_fm_velvet = rc("moss", 3)

    c_bs_toe = rc("cream", 3)
    c_bs_slope = rc("cedar", 6)
    c_bs_body = rc("cream", 4)
    c_bs_crest = rc("cream", 5)

    c_vc_sh_out = rc("kuro", 0)
    c_vc_edge = rc("tarmac", 0)
    c_vc_crev = rc("kuro", 2)
    c_vc_mid = rc("tarmac", 2)
    c_vc_hi = rc("tarmac", 3)

    c_st_lee_sh = rc("coolwhite", 3)
    c_st_frost = rc("glass", 6)
    c_st_powder = rc("coolwhite", 4)
    c_st_snow = rc("coolwhite", 5)
    c_st_crest = rc("white", 6)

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

        buf: list[Color] = []
        for y in range(16):
            for x in range(16):
                dn = (y + 0.5) - prof_n[x] if not has_n else 99.0
                ds = (15.5 - y) - prof_s[x] if not has_s else 99.0
                dw = (x + 0.5) - prof_w[y] if not has_w else 99.0
                de = (15.5 - x) - prof_e[y] if not has_e else 99.0

                dy = min(dn, ds)
                dx = min(dw, de)
                if dx < fillet_r and dy < fillet_r:
                    d = fillet_r - math.hypot(fillet_r - dx, fillet_r - dy)
                else:
                    d = min(dx, dy)

                sunlit = min(dn, dw) <= min(ds, de) + 0.25

                if has_n and has_w and (not has_nw):
                    din = math.hypot(x + 0.5, y + 0.5) - 2.05
                    if din < d:
                        d = din
                        sunlit = True
                if has_n and has_e and (not has_ne):
                    din = math.hypot(15.5 - x, y + 0.5) - 2.05
                    if din < d:
                        d = din
                        sunlit = (y >= 15 - x)
                if has_s and has_w and (not has_sw):
                    din = math.hypot(x + 0.5, 15.5 - y) - 2.05
                    if din < d:
                        d = din
                        sunlit = (x >= 15 - y)
                if has_s and has_e and (not has_se):
                    din = math.hypot(15.5 - x, 15.5 - y) - 2.05
                    if din < d:
                        d = din
                        sunlit = False

                b_col: Color = b00_px[x, y]
                o_col: Color = out_px[x, y]
                band_sel = ((x // 3) + (y // 3) + seed) % 3

                if slug == "beach-sand":
                    if d < 0.0:
                        col = o_col
                    elif d < 0.95:
                        col = c_bs_toe
                    elif d < 1.85:
                        col = (c_bs_crest if band_sel != 0 else c_bs_body) if sunlit else c_bs_slope
                    else:
                        col = b_col
                elif slug == "snow-turf":
                    if d < -0.85:
                        col = o_col
                    elif d < 0.0:
                        col = o_col if sunlit else c_st_lee_sh
                    elif d < 0.95:
                        col = c_st_snow if sunlit else c_st_frost
                    elif d < 1.85:
                        col = (c_st_crest if band_sel == 0 else c_st_snow) if sunlit else c_st_powder
                    else:
                        col = b_col
                elif slug == "autumn-leaves":
                    if d < -0.85:
                        col = o_col
                    elif d < 0.0:
                        col = o_col if sunlit else c_al_sh_out
                    elif d < 0.95:
                        if sunlit:
                            col = c_al_russet if band_sel == 0 else c_al_cedar
                        else:
                            col = c_al_dark
                    elif d < 1.75:
                        col = (c_al_amber if band_sel == 1 else b_col) if sunlit else b_col
                    else:
                        col = b_col
                elif slug == "forest-moss":
                    if d < -0.85:
                        col = o_col
                    elif d < 0.0:
                        col = c_fm_mid_out if sunlit else c_fm_sh_out
                    elif d < 0.95:
                        col = c_fm_base if sunlit else c_fm_crev
                    elif d < 1.75:
                        col = (c_fm_velvet if band_sel == 0 else c_fm_plush) if sunlit else b_col
                    else:
                        col = b_col
                else:
                    # volcanic-crater
                    if d < -0.85:
                        col = o_col
                    elif d < 0.0:
                        col = o_col if sunlit else c_vc_sh_out
                    elif d < 0.95:
                        col = c_vc_mid if sunlit else c_vc_edge
                    elif d < 1.75:
                        col = c_vc_hi if sunlit else c_vc_crev
                    else:
                        col = b_col

                buf.append(col)

        cell = Image.new("RGBA", (16, 16))
        cell.putdata(buf)
        cells[m] = cell

    return cells, bodies_16


# ---------------------------------------------------------------------------
# 1. autumn-leaves — Autumn Fallen Leaves Forest Floor
# ---------------------------------------------------------------------------
def _stamp_fallen_leaf(
    g: Grid,
    lx: int,
    ly: int,
    shape: int,
    top_c: Color,
    mid_c: Color,
    sh_c: Color,
    *,
    wrap: bool,
) -> None:
    """Stamp a crisp 2x2 or 3x2 overlapping fallen leaf blade with a soft 1px tuck shadow."""
    if shape == 0:
        # 3x2 horizontal oval maple/oak leaf
        pts = ((0, 0, top_c), (1, 0, mid_c), (2, 0, mid_c), (0, 1, mid_c), (1, 1, sh_c))
    elif shape == 1:
        # 2x2 crisp diagonal fallen leaf
        pts = ((0, 0, top_c), (1, 0, mid_c), (0, 1, mid_c), (1, 1, sh_c))
    elif shape == 2:
        # 2x3 vertical-tilted beech leaf
        pts = ((0, 0, top_c), (1, 0, mid_c), (0, 1, mid_c), (1, 1, mid_c), (1, 2, sh_c))
    else:
        # 3x2 reverse-tilted fallen leaf
        pts = ((1, 0, top_c), (2, 0, top_c), (0, 1, mid_c), (1, 1, mid_c), (2, 1, sh_c))

    for dx, dy, col in pts:
        px, py = lx + dx, ly + dy
        if wrap:
            g[py % 16][px % 16] = col
        elif 1 <= px <= 14 and 1 <= py <= 14:
            g[py][px] = col


def build_autumn_leaves() -> tuple[Image.Image, CurbRimSpec]:
    """Calm warm earthen humus evenly blanketed in crisp 2x2/3x2 russet, cedar, amber & crimson leaves."""
    c_humus_sh = rc("cedar", 2)     # #7a543e okL=48.1 Y=93
    c_humus = rc("earth", 1)        # #7e5c44 okL=50.4 Y=99
    c_loam = rc("earth", 2)         # #8d6b4f okL=55.5 Y=114
    c_cedar = rc("cedar", 3)        # #9a7048 okL=57.9 Y=120
    c_russet = rc("aka", 4)         # #ac5640 okL=55.3 Y=109
    c_crimson = rc("rooftile", 3)   # #a04a38 okL=51.5 Y=98
    c_ochre = rc("yellow", 2)       # #aa8024 okL=62.5 Y=130
    c_amber = rc("cha", 5)          # #b47a4c okL=62.9 Y=134

    leaf_families: tuple[tuple[Color, Color, Color], ...] = (
        (c_russet, c_crimson, c_humus_sh),  # 0: Crimson-russet maple leaf
        (c_amber, c_russet, c_humus),       # 1: Warm amber-russet leaf
        (c_ochre, c_cedar, c_humus),        # 2: Golden-ochre leaf
        (c_cedar, c_loam, c_humus_sh),      # 3: Cedar-chestnut leaf
    )

    # Shared toroidal seam-crossing leaves at staggered offsets (bridges every 16px seam unbroken!)
    seam_leaves: tuple[tuple[int, int, int, int], ...] = (
        (2, 15, 0, 1),   # Amber-russet leaf bridging y=15..0 at x=2..4
        (7, 15, 1, 0),   # Crimson-russet leaf bridging y=15..0 at x=7..8
        (12, 15, 3, 3),  # Cedar leaf bridging y=15..0 at x=12..14
        (15, 3, 3, 0),   # Crimson-russet leaf bridging x=15..1 at y=3..4
        (15, 8, 1, 2),   # Golden-ochre leaf bridging x=15..0 at y=8..9
        (15, 12, 0, 3),  # Cedar leaf bridging x=15..1 at y=12..13
    )

    # 9 evenly dispersed 3x3 sub-grid interior leaf anchors inside 2..12 (~4.5px spacing -> ZERO 16px focal grid!)
    slot_anchors: tuple[tuple[int, int], ...] = (
        (2, 2),  (6, 2),  (10, 3),
        (3, 6),  (7, 6),  (11, 7),
        (2, 10), (6, 11), (10, 11),
    )
    # Fixed balanced 9-leaf color bag per subcell: 3 crimson-russet, 2 amber-russet, 2 golden-ochre, 2 cedar
    family_bag: tuple[int, ...] = (0, 2, 3, 1, 0, 3, 2, 0, 1)

    sub_grids: list[Grid] = []
    for idx in range(16):
        # Quiet, ultra-calm warm humus soil bed (NO camo contour blotches!)
        qn = _quantile_norm_16(_eval_shared_lattice_16(3, 3, 8117, 8300 + idx * 137))
        g: Grid = [[c_humus for _ in range(16)] for _ in range(16)]
        for ly in range(16):
            for lx in range(16):
                v = qn[ly][lx]
                if v < 0.14:
                    g[ly][lx] = c_humus_sh
                elif v < 0.66:
                    g[ly][lx] = c_humus
                else:
                    g[ly][lx] = c_loam

        # 1) Stamp 6 shared seam-crossing leaves
        for sx, sy, shape, fam_id in seam_leaves:
            top_c, mid_c, sh_c = leaf_families[fam_id]
            _stamp_fallen_leaf(g, sx, sy, shape, top_c, mid_c, sh_c, wrap=True)

        # 2) Stamp 9 balanced crisp interior leaves (IDENTICAL count & family mix on b00 and b01..b15!)
        s_leaf = 9109 + idx * 131
        perm_shift = (idx * 4) % 9
        for si, (ax, ay) in enumerate(slot_anchors):
            jx = min(11, max(2, ax + (_h32(si, idx, s_leaf) % 2)))
            jy = min(11, max(2, ay + (_h32(si + 11, idx, s_leaf) % 2)))
            fam_id = family_bag[(si + perm_shift) % 9]
            shape = (_h32(si, idx, s_leaf + 53) + si) % 4
            top_c, mid_c, sh_c = leaf_families[fam_id]
            _stamp_fallen_leaf(g, jx, jy, shape, top_c, mid_c, sh_c, wrap=False)

        sub_grids.append(g)

    g64 = _assemble_shared_seam_64(sub_grids)
    rim = CurbRimSpec(
        lip_light=c_amber,
        lip_mid=c_cedar,
        lip_dark=c_humus_sh,
    )
    return grid_to_image(g64), rim


# ---------------------------------------------------------------------------
# 2. forest-moss — Deep Woodland Moss Carpet
# ---------------------------------------------------------------------------
def _stamp_moss_pillow(
    g: Grid,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    fam: int,
    c_crev: Color,
    c_olive_sh: Color,
    c_cool_sh: Color,
    c_base: Color,
    c_plush: Color,
    c_velvet: Color,
    c_lichen: Color,
    *,
    wrap: bool,
) -> None:
    """Stamp a soft, radially rounded 3/4 woodland moss pillow (top dome + curved bottom tuck, ZERO diagonal ribs)."""
    x0 = int(math.floor(cx - rx - 1.0))
    x1 = int(math.ceil(cx + rx + 1.0))
    y0 = int(math.floor(cy - ry - 1.0))
    y1 = int(math.ceil(cy + ry + 1.4))

    crown_c = c_velvet if fam == 0 else (c_lichen if fam == 2 else c_plush)
    sh_c = c_olive_sh if fam == 0 else (c_cool_sh if fam == 2 else c_crev)

    for py in range(y0, y1 + 1):
        for px in range(x0, x1 + 1):
            if not wrap and not (1 <= px <= 14 and 1 <= py <= 14):
                continue
            dx = (px + 0.5 - cx) / rx
            dy = (py + 0.5 - cy) / ry
            r2 = dx * dx + dy * dy
            tx, ty = px % 16, py % 16
            if r2 <= 1.0:
                # Top-centered rounded dome shading (depends on r2 and vertical dy, NEVER diagonal dx+dy!)
                if r2 <= 0.26 and dy <= 0.12:
                    g[ty][tx] = crown_c
                elif r2 <= 0.72 and dy <= 0.44:
                    g[ty][tx] = c_plush
                else:
                    g[ty][tx] = c_base
            elif r2 <= 1.24 and dy >= 0.72 and abs(dx) <= 0.36:
                # Whisper-soft 1-2px under-pillow crevice tuck (never forms horizontal dark bars!)
                g[ty][tx] = c_cool_sh if fam == 2 else c_olive_sh


def build_forest_moss() -> tuple[Image.Image, CurbRimSpec]:
    """Soft rounded organic moss pillows/cushions of varying sizes (3-6px) with zero diagonal periodicity."""
    c_crev = rc("foliage", 3)       # #2f6a36 okL=47.1 Y=82
    c_cool_sh = rc("midori", 3)     # #3d6a5a okL=48.7 Y=91
    c_olive_sh = rc("moss", 2)      # #566432 okL=47.9 Y=90
    c_base = rc("lawn", 2)          # #3d7b39 okL=52.5 Y=97
    c_plush = rc("lawn", 3)         # #4b8c3c okL=57.8 Y=111
    c_velvet = rc("moss", 3)        # #768644 okL=59.2 Y=122
    c_lichen = rc("midori", 4)      # #588868 okL=58.3 Y=118
    c_clover = rc("lawn", 4)        # #5c9c3d okL=62.8 Y=126

    # Staggered toroidal seam-crossing moss pillows (NO two share the same x or y offset!)
    seam_pillows: tuple[tuple[float, float, float, float, int], ...] = (
        (3.8, 15.2, 2.6, 1.8, 0),   # Wide 5-6px olive-moss cushion bridging y=14..1
        (11.3, 0.9, 2.0, 1.7, 1),   # Round 4px emerald cushion bridging y=15..2
        (15.3, 4.4, 2.2, 1.9, 2),   # Sage-moss cushion bridging x=14..1
        (0.8, 11.2, 2.5, 1.7, 0),   # Wide pillow bridging x=15..2
    )

    # Non-collinear, non-diagonal interior anchor clusters with varied (rx, ry) pillow sizes (3px..6px)
    pillow_templates: tuple[tuple[float, float, float, float, int], ...] = (
        (4.3, 4.4, 2.8, 1.85, 0),   # Large 6x4 horizontal pillow
        (10.8, 4.1, 2.1, 1.95, 1),  # Medium 4x4 round pillow
        (7.6, 7.9, 2.6, 1.80, 2),   # Wide 5x4 sage-moss cushion
        (4.1, 10.9, 1.85, 1.70, 1), # Small 3-4px round tuft
        (11.2, 10.6, 2.5, 1.85, 0), # Plush 5x4 olive-moss pillow
        (7.9, 3.8, 1.65, 1.55, 1),  # Nestled 3px moss hummock
    )

    sub_grids: list[Grid] = []
    for idx in range(16):
        s = 5309 + idx * 149
        qn = _quantile_norm_16(_eval_shared_lattice_16(3, 3, 5107, s))
        g: Grid = [[c_base for _ in range(16)] for _ in range(16)]
        for ly in range(16):
            for lx in range(16):
                v = qn[ly][lx]
                if v < 0.14:
                    g[ly][lx] = c_cool_sh
                elif v < 0.26:
                    g[ly][lx] = c_olive_sh
                elif v > 0.84:
                    g[ly][lx] = c_plush
                else:
                    g[ly][lx] = c_base

        # 1) Shared seam-crossing cushions
        for cx, cy, rx, ry, fam in seam_pillows:
            _stamp_moss_pillow(
                g, cx, cy, rx, ry, fam,
                c_crev, c_olive_sh, c_cool_sh, c_base, c_plush, c_velvet, c_lichen,
                wrap=True,
            )

        # 2) Varied-size interior cushions (IDENTICAL density & palette across b00 and b01..b15!)
        order_shift = (idx * 3) % len(pillow_templates)
        for pi in range(len(pillow_templates)):
            ax, ay, rx, ry, fam = pillow_templates[(pi + order_shift) % len(pillow_templates)]
            jx = ax + (_u01(pi, idx, s) - 0.5) * 1.3
            jy = ay + (_u01(pi + 13, idx, s) - 0.5) * 1.3
            jx = min(12.2, max(3.6, jx))
            jy = min(12.2, max(3.6, jy))
            fam_var = (fam + pi + idx) % 3
            _stamp_moss_pillow(
                g, jx, jy, rx, ry, fam_var,
                c_crev, c_olive_sh, c_cool_sh, c_base, c_plush, c_velvet, c_lichen,
                wrap=False,
            )

        # 3) Occasional 2px bright moss/clover tip accents evenly matched on BOTH b00 and b01..b15!
        tx1 = 4 + (_h32(idx, 1, s + 41) % 4)
        ty1 = 4 + (_h32(idx, 2, s + 59) % 3)
        tx2 = 9 + (_h32(idx, 3, s + 73) % 4)
        ty2 = 9 + (_h32(idx, 4, s + 89) % 3)
        g[ty1][tx1] = c_clover
        g[ty1][tx1 + 1] = c_velvet
        g[ty2][tx2] = c_velvet if (idx % 2 == 0) else c_clover
        g[ty2][tx2 + 1] = c_plush

        sub_grids.append(g)

    g64 = _assemble_shared_seam_64(sub_grids)
    rim = CurbRimSpec(
        lip_light=c_velvet,
        lip_mid=c_olive_sh,
        lip_dark=rc("moss", 1),
    )
    return grid_to_image(g64), rim


# ---------------------------------------------------------------------------
# 3. farmland-soil — Plowed Farmland Soil Furrows
# ---------------------------------------------------------------------------
def build_farmland_soil() -> tuple[Image.Image, CurbRimSpec]:
    """Authentic soft-beveled horizontal earth furrows with warm ridge highlights, shaded troughs & clods."""
    c_trough_deep = rc("cedar", 2)  # #7a543e okL=48.1 Y=93  deepest damp furrow shadow
    c_trough = rc("earth", 1)       # #7e5c44 okL=50.4 Y=99  shaded furrow trough
    c_furrow = rc("earth", 2)       # #8d6b4f okL=55.5 Y=114 main warm tilled soil body
    c_warm = rc("cedar", 3)         # #9a7048 okL=57.9 Y=120 warm sunlit soil crown
    c_ridge = rc("earth", 3)        # #9c7a5a okL=60.4 Y=129 sunlit ridge crest
    c_clod_hi = rc("cha", 5)        # #b47a4c okL=62.9 Y=134 dry soil clod highlight
    c_sprout = rc("moss", 3)        # #768644 okL=59.2 Y=122 tiny seedling sprout
    c_sprout_sh = rc("moss", 2)     # #566432 okL=47.9 Y=90  seedling stem base

    # Two plump 8px-pitch 3/4 horizontal soil ridges per 16px tile (rows 0..7 and 8..15).
    # Border columns lx in {0, 1, 14, 15} have zero vertical phase offset so ridges align
    # seamlessly across every subcell seam; interior columns lx in 2..13 have subtle +/-0.42px
    # hand-hoed organic undulation and soft 2px soil clods.
    sub_grids: list[Grid] = []
    for idx in range(16):
        s = 6401 + idx * 163
        qn = _quantile_norm_16(_eval_shared_lattice_16(5, 4, 6101, s))
        g: Grid = [[c_furrow for _ in range(16)] for _ in range(16)]

        phase = (_h32(idx, 1, s) % 100) / 100.0 * math.tau
        for ly in range(16):
            for lx in range(16):
                env = math.sin(math.pi * lx / 15.0) ** 2 if (2 <= lx <= 13 and idx > 0) else 0.0
                wob = 0.42 * env * math.sin(math.tau * lx / 10.0 + phase + (ly // 8) * 1.7)
                ry = (ly + wob) % 8.0
                grain = qn[ly][lx]

                if ry < 1.05:
                    col = c_trough_deep if grain < 0.35 else c_trough
                elif ry < 2.15:
                    col = c_furrow if grain < 0.55 else c_warm
                elif ry < 3.45:
                    if grain > 0.88 and 2 <= lx <= 13:
                        col = c_clod_hi
                    elif grain > 0.32:
                        col = c_ridge
                    else:
                        col = c_warm
                elif ry < 5.55:
                    if grain < 0.18:
                        col = c_trough
                    elif grain > 0.74:
                        col = c_warm
                    else:
                        col = c_furrow
                elif ry < 6.85:
                    col = c_furrow if grain > 0.48 else c_trough
                else:
                    col = c_trough if grain > 0.32 else c_trough_deep
                g[ly][lx] = col

        # Add 2 small soft earthen clods (2x2 bevelled soil crumbles) on interior subcells
        if idx > 0:
            for ci in range(2):
                cx = 3 + (_h32(idx, ci * 3, s + 71) % 9)
                ridge_base = 0 if ci == 0 else 8
                cy = ridge_base + 2 + (_h32(idx, ci * 3 + 1, s + 97) % 2)
                if 2 <= cx <= 12 and 2 <= cy <= 13:
                    g[cy][cx] = c_clod_hi if (ci + idx) % 3 == 0 else c_ridge
                    g[cy][cx + 1] = c_warm
                    g[cy + 1][cx + 1] = c_trough

        sub_grids.append(g)

    # Occasional tiny green sprout flecks nestled on ridge crowns in 4 interior subcells
    for idx, sx, sy in ((3, 6, 3), (6, 10, 11), (11, 5, 11), (14, 9, 3)):
        g = sub_grids[idx]
        g[sy][sx] = c_sprout
        g[sy + 1][sx] = c_sprout_sh

    g64 = _assemble_shared_seam_64(sub_grids)
    rim = CurbRimSpec(
        lip_light=c_ridge,          # #9c7a5a warm sunlit tilled earth rim
        lip_mid=c_furrow,           # #8d6b4f soft soil bank
        lip_dark=rc("darkwood", 5), # #744e3c damp banked field edge
    )
    return grid_to_image(g64), rim


# ---------------------------------------------------------------------------
# 4. beach-sand — Warm Coastal Beach Sand (ZERO green pixels!)
# ---------------------------------------------------------------------------
def build_beach_sand() -> tuple[Image.Image, CurbRimSpec]:
    """Serene, smooth, sunlit golden-cream wind-rippled beach sand (wide continuous horizontal S-waves)."""
    c_hollow = rc("cedar", 6)       # #e6c898 okL=84.7 Y=203.5 soft golden wind-ripple hollow
    c_sand = rc("cream", 4)         # #e4d6a8 okL=87.6 Y=213.0 main warm golden-cream sand body
    c_warm = rc("rooftile", 6)      # #ecdb95 okL=88.9 Y=216.1 sunlit golden sand swell
    c_crest = rc("cream", 5)        # #f2e8c4 okL=93.0 Y=230.9 smooth sunlit wind-ripple crest

    sub_grids: list[Grid] = []
    for idx in range(16):
        g: Grid = [[c_sand for _ in range(16)] for _ in range(16)]
        # Wide, gently undulating horizontal S-wave wind ripples flowing continuously across tile seams!
        sub_phase = ((idx * 67 + 19) % 16) / 16.0 * math.tau
        swell_shift = (((idx * 43 + 7) % 16) / 16.0 - 0.5) * 2.0
        for ly in range(16):
            env_y = math.sin(math.pi * ly / 15.0)
            band_idx = ly // 8
            for lx in range(16):
                env = math.sin(math.pi * lx / 15.0) * env_y
                # Gentle +/-0.95px continuous horizontal S-wave ripple (flows unbroken across tiles!)
                base_wave = 0.92 * math.sin(math.tau * lx / 16.0 + 0.45 + band_idx * 2.2)
                inner_wave = 0.55 * env * math.sin(math.tau * lx / 16.0 + sub_phase)
                ry = (ly + base_wave + inner_wave) % 8.0

                # Smooth continuous thickness modulation (no brick-like gaps!)
                swell = 0.5 + 0.5 * math.cos(
                    math.tau * lx / 16.0 + band_idx * math.pi + 0.5 + env * swell_shift
                )

                if 2.00 <= ry < 2.95:
                    col = c_crest if swell > 0.22 else c_warm
                elif 1.10 <= ry < 2.00:
                    col = c_hollow if swell > 0.18 else c_sand
                elif 2.95 <= ry < 4.55:
                    col = c_warm if swell > 0.15 else c_sand
                else:
                    col = c_sand
                g[ly][lx] = col

        sub_grids.append(g)

    g64 = _assemble_shared_seam_64(sub_grids)
    rim = CurbRimSpec(
        lip_light=c_crest,
        lip_mid=c_hollow,
        lip_dark=rc("cream", 3),
    )
    return grid_to_image(g64), rim


# ---------------------------------------------------------------------------
# 5. volcanic-crater — Volcanic Basalt Crater Floor (ZERO green pixels!)
# ---------------------------------------------------------------------------
def _stamp_basalt_crack(
    g: Grid,
    pts: tuple[tuple[int, int], ...],
    c_crev: Color,
    c_dk: Color,
    c_lip: Color,
    *,
    wrap: bool,
) -> None:
    """Stamp a short, crooked 4-6px polygonal cooling fissure that tapers out naturally (ZERO box grids!)."""
    n = len(pts)
    for i, (px, py) in enumerate(pts):
        if not wrap and not (1 <= px <= 14 and 1 <= py <= 14):
            continue
        tx, ty = px % 16, py % 16
        # Taper tips to c_dk so cracks emerge and vanish organically into the basalt crust
        is_tip = i in (0, n - 1) and n >= 4
        g[ty][tx] = c_dk if is_tip else c_crev
        if wrap:
            g[(ty + 1) % 16][tx] = c_lip if g[(ty + 1) % 16][tx] != c_crev else c_crev
        elif 1 <= ty + 1 <= 14 and g[ty + 1][tx] != c_crev:
            g[ty + 1][tx] = c_lip


def build_volcanic_crater() -> tuple[Image.Image, CurbRimSpec]:
    """Calm dark obsidian/charcoal cooled basalt crust with short irregular cooling fissures & subtle rust warmth."""
    c_fissure = rc("tarmac", 0)     # #2a2838 okL=28.6 Y=42 rare deep crevice shadow
    c_crev = rc("kuro", 2)          # #2f2e42 okL=31.1 Y=49 subtle polygonal cooling crack
    c_crust_dk = rc("tarmac", 1)    # #3a3848 okL=34.9 Y=58 dark obsidian basalt crust
    c_crust_ash = rc("tarmac", 2)   # #434151 okL=38.4 Y=67 charcoal basalt tone
    c_crust_mid = rc("kuro", 3)     # #414257 okL=38.7 Y=68 cool slate-basalt crust
    c_ash_dust = rc("tarmac", 3)    # #4c4a5a okL=41.7 Y=76 soft volcanic ash-dusted hollow
    c_rust_dk = rc("cha", 2)        # #5a2e33 okL=36.0 Y=60 dark oxidized rust-ember crevice warmth
    c_ember = rc("cha", 3)          # #77423a okL=44.1 Y=81 faint muted-ember crevice core

    # 3 short oblique seam-bridging cooling cracks (4-5px each, staggered at completely different x & y,
    # tapering out 1-2px inside each tile so they NEVER form through-going horizontal/vertical boxes!)
    seam_cracks: tuple[tuple[tuple[int, int], ...], ...] = (
        ((4, 14), (5, 15), (5, 0), (6, 1)),
        ((12, 15), (13, 0), (14, 1)),
        ((14, 7), (15, 8), (0, 8), (1, 9)),
    )

    # 6 short crooked Y/dogleg cooling fissure templates (4-6px long, non-horizontal, non-vertical)
    crack_shapes: tuple[tuple[tuple[int, int], ...], ...] = (
        ((0, 0), (1, 0), (2, 1), (3, 1), (2, 2)),
        ((0, 1), (1, 1), (2, 0), (3, 0), (2, 2)),
        ((0, 0), (1, 1), (1, 2), (2, 3), (0, 2)),
        ((2, 0), (1, 1), (1, 2), (0, 3), (2, 2)),
        ((0, 1), (1, 0), (2, 1), (3, 2), (4, 2)),
        ((0, 2), (1, 1), (2, 1), (3, 0), (2, 2)),
    )

    sub_grids: list[Grid] = []
    for idx in range(16):
        s = 8819 + idx * 179
        # Broad calm obsidian/charcoal basalt crust bed + soft ash-dusted hollows
        qn = _quantile_norm_16(_eval_shared_lattice_16(3, 3, 8609, s))
        g: Grid = [[c_crust_mid for _ in range(16)] for _ in range(16)]
        for ly in range(16):
            for lx in range(16):
                v = qn[ly][lx]
                if v < 0.30:
                    g[ly][lx] = c_crust_dk
                elif v < 0.66:
                    g[ly][lx] = c_crust_mid
                elif v < 0.88:
                    g[ly][lx] = c_crust_ash
                else:
                    g[ly][lx] = c_ash_dust

        # 1) Shared oblique seam-bridging basalt cracks
        for sc in seam_cracks:
            _stamp_basalt_crack(g, sc, c_crev, c_crust_dk, c_crust_ash, wrap=True)

        # 2) Three staggered short crooked interior polygonal fissures at varied (x, y) offsets per subcell
        anchors = (
            (2 + (_h32(idx, 1, s) % 3), 2 + (_h32(idx, 2, s) % 3)),
            (8 + (_h32(idx, 3, s) % 3), 3 + (_h32(idx, 4, s) % 4)),
            (3 + (_h32(idx, 5, s) % 5), 9 + (_h32(idx, 6, s) % 3)),
        )
        for ci, (ax, ay) in enumerate(anchors):
            shp = crack_shapes[(_h32(idx, ci + 9, s) + ci * 2) % len(crack_shapes)]
            pts = tuple((ax + dx, ay + dy) for dx, dy in shp)
            _stamp_basalt_crack(g, pts, c_crev, c_crust_dk, c_ash_dust if ci == 1 else c_crust_ash, wrap=False)
            # 1px deep junction point
            mx, my = pts[2]
            if 2 <= mx <= 13 and 2 <= my <= 13 and ci == 0:
                g[my][mx] = c_fissure

        # 3) Subtle dark-rust / muted-ember warmth nestled sparingly in 2 staggered crevices on BOTH b00 & b01..b15
        #    (close-luma cha[2] #5a2e33 Y=60 + occasional cha[3] #77423a so it warms crevices without LED blinking!)
        for ri, (ax, ay) in enumerate((anchors[0], anchors[2])):
            rx_p = min(13, max(2, ax + 1))
            ry_p = min(13, max(2, ay + 1))
            g[ry_p][rx_p] = c_rust_dk
            g[ry_p][min(13, rx_p + 1)] = c_ember if (ri == 1 and (idx % 2 == 1)) else c_rust_dk
            if idx == 0 and ri == 1:
                # Subtle warm ember-rust fleck in b00 matched to b01..b15 without high-contrast dot repeat
                g[min(13, ry_p + 1)][rx_p] = c_crust_dk

        sub_grids.append(g)

    g64 = _assemble_shared_seam_64(sub_grids)
    rim = CurbRimSpec(
        lip_light=c_ash_dust,
        lip_mid=c_crust_ash,
        lip_dark=rc("kuro", 0),
    )
    return grid_to_image(g64), rim


# ---------------------------------------------------------------------------
# 6. snow-turf — Winter Snowdrift Turf (ZERO green pixels!)
# ---------------------------------------------------------------------------
def build_snow_turf() -> tuple[Image.Image, CurbRimSpec]:
    """Serene, powdery sunlit snowfield with wide continuous pale-blue wind-drift undulations (std<=7.5, grad<=4.5)."""
    c_drift_sh = rc("coolwhite", 3) # #c4cad6 okL=83.8 Y=201.6 whisper-soft leeward drift crease
    c_frost = rc("glass", 6)        # #c4e0e4 okL=88.7 Y=216.1 gentle pale-blue drift hollow
    c_powder = rc("coolwhite", 4)   # #dde2e8 okL=91.1 Y=225.2 soft pale-ice snowfield undulation
    c_snow = rc("coolwhite", 5)     # #eef2f2 okL=95.8 Y=240.8 serene sunlit white snowfield base
    c_crest = rc("white", 6)        # #fcfaf4 okL=98.5 Y=250.3 sunlit snowdrift crest

    sub_grids: list[Grid] = []
    for idx in range(16):
        g: Grid = [[c_snow for _ in range(16)] for _ in range(16)]
        # Wide, silky horizontal wind-drift undulations flowing continuously across b00 AND b01..b15!
        sub_phase = ((idx * 59 + 11) % 16) / 16.0 * math.tau
        swell_shift = (((idx * 37 + 5) % 16) / 16.0 - 0.5) * 2.0
        for ly in range(16):
            env_y = math.sin(math.pi * ly / 15.0)
            band_idx = ly // 8
            for lx in range(16):
                env = math.sin(math.pi * lx / 15.0) * env_y
                base_wave = 0.95 * math.sin(math.tau * lx / 16.0 + 0.85 + band_idx * 2.3)
                inner_wave = 0.58 * env * math.sin(math.tau * lx / 16.0 + sub_phase)
                ry = (ly + base_wave + inner_wave) % 8.0

                swell = 0.5 + 0.5 * math.cos(
                    math.tau * lx / 16.0 + band_idx * math.pi + 0.9 + env * swell_shift
                )

                if 0.95 <= ry < 1.65 and swell > 0.62:
                    col = c_frost
                elif 1.65 <= ry < 2.75:
                    col = c_powder if swell > 0.16 else c_snow
                elif 2.75 <= ry < 3.60 and swell > 0.48:
                    col = c_crest
                else:
                    col = c_snow
                g[ly][lx] = col

        sub_grids.append(g)

    g64 = _assemble_shared_seam_64(sub_grids)
    rim = CurbRimSpec(
        lip_light=c_crest,
        lip_mid=c_frost,
        lip_dark=c_drift_sh,
    )
    return grid_to_image(g64), rim


# ---------------------------------------------------------------------------
# Batch Runner & Comprehensive Verification Gates
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class BiomeBatchTarget:
    slug: str
    outer_kind: str
    seed: int
    forbid_green: bool
    max_std: float
    max_grad: float
    builder: Callable[[], tuple[Image.Image, CurbRimSpec]]


TARGETS: tuple[BiomeBatchTarget, ...] = (
    BiomeBatchTarget("autumn-leaves", "overgrown_earth", 501, False, 11.0, 8.5, build_autumn_leaves),
    BiomeBatchTarget("forest-moss", "dark_overgrown", 502, False, 9.5, 7.5, build_forest_moss),
    BiomeBatchTarget("farmland-soil", "grass_lawn", 503, False, 12.5, 10.5, build_farmland_soil),
    BiomeBatchTarget("beach-sand", "desert_sand", 504, True, 7.5, 4.5, build_beach_sand),
    BiomeBatchTarget("volcanic-crater", "volcanic_ash", 505, True, 10.5, 7.5, build_volcanic_crater),
    BiomeBatchTarget("snow-turf", "snow_ground", 506, True, 7.5, 4.5, build_snow_turf),
)

# 5 distinct subcell indices from the 4x4 master_64 (`v_0` MUST equal `b00 == m_255`)
VARIANT_SUBCELL_INDICES: tuple[int, ...] = (0, 5, 10, 15, 7)

# Green-family RGBs in fable-city.json (foliage, lawn, moss, green, midori) forbidden on sand/volcanic/snow
GREEN_RAMPS = ("foliage", "lawn", "moss", "green", "midori")


def _collect_green_rgbs() -> set[tuple[int, int, int]]:
    from objectgen_v2.terrain_packs import ramp

    out: set[tuple[int, int, int]] = set()
    for rname in GREEN_RAMPS:
        for rgba in ramp(rname):
            out.add((rgba[0], rgba[1], rgba[2]))
    return out


def _count_green_pixels(img_path: Path, green_rgbs: set[tuple[int, int, int]]) -> int:
    im = Image.open(img_path).convert("RGBA")
    raw = im.tobytes()
    cnt = 0
    for i in range(0, len(raw), 4):
        if raw[i + 3] > 0 and (raw[i], raw[i + 1], raw[i + 2]) in green_rgbs:
            cnt += 1
    return cnt


def main() -> int:
    allowed_rgb = load_palette(DEFAULT_PALETTE_PATH)
    green_rgbs = _collect_green_rgbs()
    VQA_SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    charset = CHARSET_PATH if CHARSET_PATH.is_file() else None

    print("=== Pack E Batch 1 (6 Outdoor Biomes) — 64x64 Shared-Seam Generation & Verification ===")
    for t in TARGETS:
        master_im, rim = t.builder()
        master_path = VQA_SCRATCH_DIR / f"{t.slug}_master64.png"
        master_im.save(master_path)

        # Gate 1: Verify 64x64 shared-seam master
        seam_rep = verify_shared_seam_64(master_path, allowed_rgb, is_liquid=False)
        assert seam_rep.ok, f"{t.slug} verify_shared_seam_64 FAILED: {seam_rep.errors}"
        assert seam_rep.distinct_subcells == 16, (
            f"{t.slug} expected 16 distinct subcells, got {seam_rep.distinct_subcells}"
        )

        # Prepare outer.png via make_outer_tex(spec["outerKind"])
        outer_arr = make_outer_tex(t.outer_kind)
        outer_im = Image.fromarray(outer_arr, "RGBA")

        # Gate 2: Synthesize 47 canonical blob masks (keep farmland-soil 100% unchanged!)
        if t.slug == "farmland-soil":
            cells, bodies = synthesize_natural_ground_47(master_im, rim=rim, seed=t.seed)
        else:
            cells, bodies = _synthesize_organic_biome_47(
                master_im, outer_im, slug=t.slug, seed=t.seed
            )
        rdir = PACK_E_OUT_ROOT / t.slug
        rdir.mkdir(parents=True, exist_ok=True)

        for m in CANON_47:
            cells[m].save(rdir / f"m_{m:03d}.png")

        # Save v_0..v_4 directly from 5 distinct subcells of master_64 (v_0 == b00 == m_255)
        v_imgs = [bodies[sub_idx] for sub_idx in VARIANT_SUBCELL_INDICES]
        assert len({im.tobytes() for im in v_imgs}) == 5, f"{t.slug} v_0..v_4 must be 5 distinct subcells!"
        assert v_imgs[0].tobytes() == cells[255].tobytes(), f"{t.slug} v_0 must equal b00 == m_255!"
        for vi, vim in enumerate(v_imgs):
            vim.save(rdir / f"v_{vi}.png")

        outer_im.save(rdir / "outer.png")

        # Gate 3: Run verify_terrain_pack_dir(rdir, kind="biome") & check exact 53 PNGs
        ok, metrics, errs = verify_terrain_pack_dir(rdir, kind="biome")
        assert ok, f"{t.slug} verify_terrain_pack_dir FAILED: {errs}"
        assert metrics["tiles"] == 53, f"{t.slug} expected 53 PNGs, got {metrics['tiles']}"

        # Gate 4: Verify EVERY subcell b00..b15 and v_0..v_4 obeys per-slug calmness budgets
        v_stats: list[tuple[float, float]] = []
        for vi in range(5):
            vp = rdir / f"v_{vi}.png"
            vrep = verify_sprite(vp, allowed_rgb, forbid_pure_black=True)
            assert vrep.ok, f"{t.slug} v_{vi}.png sprite verify failed: {vrep.errors}"
            v_std, _v_rng, v_grad = tile_contrast_metrics(vp)
            assert v_std <= t.max_std, f"{t.slug} v_{vi}.png luma_std={v_std:.2f} > {t.max_std}"
            assert v_grad <= t.max_grad, f"{t.slug} v_{vi}.png mean_grad={v_grad:.2f} > {t.max_grad}"
            v_stats.append((v_std, v_grad))

        for bi, bim in enumerate(bodies):
            tmp_p = VQA_SCRATCH_DIR / f"_{t.slug}_b{bi:02d}_chk.png"
            bim.save(tmp_p)
            b_std, _b_rng, b_grad = tile_contrast_metrics(tmp_p)
            tmp_p.unlink(missing_ok=True)
            assert b_std <= t.max_std, f"{t.slug} b{bi:02d} luma_std={b_std:.2f} > {t.max_std}"
            assert b_grad <= t.max_grad, f"{t.slug} b{bi:02d} mean_grad={b_grad:.2f} > {t.max_grad}"

        # Gate 5: Zero green grass pixels check on beach-sand, volcanic-crater, snow-turf
        if t.forbid_green:
            g_master = _count_green_pixels(master_path, green_rgbs)
            assert g_master == 0, f"{t.slug} master64 has {g_master} green-ramp pixels!"
            for p in sorted(rdir.glob("*.png")):
                gp = _count_green_pixels(p, green_rgbs)
                assert gp == 0, f"{t.slug}/{p.name} has {gp} green-ramp pixels!"

        # Gate 6: Render 3x live autotile QA sheet with RPG characters
        sheet_path = VQA_SCRATCH_DIR / f"{t.slug}_sheet.png"
        render_terrain_qa_sheet(
            rdir,
            sheet_path,
            topology="47-blob",
            charset_png=charset,
            scale=3,
        )

        max_v_std = max(s for s, _ in v_stats)
        max_v_grad = max(g for _, g in v_stats)
        print(
            f"[PASS] {t.slug:15s} | master64: dL={seam_rep.oklab_dl_span:5.2f} adj={seam_rep.adj_oklab_dl:4.2f} "
            f"seamR={seam_rep.subcell_seam_ratio:4.2f} b00dL={seam_rep.b00_body_l_diff:4.2f} "
            f"gradR={seam_rep.b00_body_grad_ratio:4.2f} sub={seam_rep.distinct_subcells} | "
            f"pack53: in={metrics['in']} out={metrics['out']} v_max=({max_v_std:.1f},{max_v_grad:.1f}) | "
            f"sheet={sheet_path.name}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
