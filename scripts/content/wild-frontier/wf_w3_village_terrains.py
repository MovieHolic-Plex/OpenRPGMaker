#!/usr/bin/env python3
"""Wild-Frontier Wave 3 — Batch 4: 4 Village & Interior 64x64 Shared-Seam Terrains + 2 16-Mask Village Fences.

Genuine `object-gen-v2` Carbon 4 Medium pixel craft locked 100% to `fable-city.json`
(`pv=0, av=0, #000000=0px`, binary alpha 0|255, ZERO green grass halo on all 4 terrains):

  4 x 64x64 Shared-Seam Masters + 47-Blob Autotiles (`synthesize_curb_47`):
    1. `village-cobble-road`: warm Hateno/Kakariko village rounded cobblestone street
       (`lane`/`stone`/`concrete`/`pavement` warm-grey low-contrast range, irregular rounded paving stones).
    2. `coastal-sand-beach`: warm sun-bleached Lurelin beach sand with subtle wind-blown
       ripples & tiny pale shell flecks (`cream`/`kinari`/`cedar` calm low-contrast range).
    3. `village-wood-floor`: cozy Hateno/Lurelin interior oak plank floorboards
       (`darkwood`/`wood`/`cedar` staggered 8px-high warm planks, `dL <= 18`).
    4. `tatami-floor`: Kakariko woven straw tatami mats with subtle muted olive-slate cloth
       border seams (`straw`/`cream`/`flagstone`/`midori`/`kawara`/`tile` calm low-contrast range).

  2 x 16-Mask Cardinal Autotile Fences (`N=1, E=2, S=4, W=8`, `m_00.png..m_15.png`):
    5. `bamboo-village-fence`: Kakariko tied golden-green vertical bamboo stalks & horizontal
       rope-lashed crossbars (seamless 4-way connections, crisp 3/4 top rim + floor drop shadow).
    6. `white-picket-stone-wall`: Hateno low stone-base & painted-timber village garden fence
       with neat corner posts (seamless 4-way connections, 3/4 top rail + floor drop shadow).

Outputs:
  - Masters:  `tiledata/wild-frontier/masters64/<slug>_master64.png`
  - Terrains: `tiledata/wild-frontier/terrain/<slug>/m_000.png..m_255.png` (+ `v_0..v_4.png`, `outer.png`)
  - Fences:   `tiledata/wild-frontier/fences/<slug>/m_00.png..m_15.png`
  - QA Sheet: `w3_b4_village_terrains_3x.png`
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Callable

import numpy as np
from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OGV2_ROOT = WORKSPACE / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import _rgb_to_oklab_l100, load_palette, verify_sprite  # noqa: E402
from objectgen_v2.terrain import (  # noqa: E402
    CANON_47,
    DIRS,
    Color,
    CurbRimSpec,
    canon_mask,
    synthesize_curb_47,
    verify_shared_seam_64,
)
from objectgen_v2.terrain_packs import (  # noqa: E402
    MASKS_16,
    make_outer_tex,
    tile_contrast_metrics,
    verify_terrain_pack_dir,
)

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"

TILEDATA_WF = WORKSPACE / "tiledata" / "wild-frontier"
MASTERS_DIR = TILEDATA_WF / "masters64"
TERRAIN_DIR = TILEDATA_WF / "terrain"
FENCES_DIR = TILEDATA_WF / "fences"

QA_SHEET_OUT = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w3_vqa/w3_b4_village_terrains_3x.png"
)

T = 16


# ===========================================================================
# Core Helpers & Strict Metric Evaluators
# ===========================================================================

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


def h2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def spx(arr: np.ndarray, x: int, y: int, col: Color) -> None:
    if 0 <= x < T and 0 <= y < T:
        arr[y, x] = col


def fpx(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
    cx0, cy0 = max(0, x0), max(0, y0)
    cx1, cy1 = min(T, x1), min(T, y1)
    if cx0 < cx1 and cy0 < cy1:
        arr[cy0:cy1, cx0:cx1] = col


def array_contrast_metrics(arr: np.ndarray) -> tuple[float, float, float]:
    rgba = arr.astype(np.float32)
    luma = 0.299 * rgba[:, :, 0] + 0.587 * rgba[:, :, 1] + 0.114 * rgba[:, :, 2]
    opaque = rgba[:, :, 3] >= 128
    if not np.any(opaque):
        return 0.0, 0.0, 0.0
    vals = luma[opaque]
    std = float(np.std(vals))
    rng = float(np.max(vals) - np.min(vals))
    gx_mask = opaque[:, 1:] & opaque[:, :-1]
    gy_mask = opaque[1:, :] & opaque[:-1, :]
    gx = np.abs(luma[:, 1:] - luma[:, :-1])[gx_mask]
    gy = np.abs(luma[1:, :] - luma[:-1, :])[gy_mask]
    denom = gx.size + gy.size
    grad = float((gx.sum() + gy.sum()) / denom) if denom > 0 else 0.0
    return std, rng, grad


def tile_mean_oklab_l_arr(arr: np.ndarray) -> float:
    tot = 0.0
    h, w, _ = arr.shape
    for y in range(h):
        for x in range(w):
            r, g, b, _ = arr[y, x]
            tot += _rgb_to_oklab_l100(int(r), int(g), int(b))
    return tot / (w * h)


def assemble_master_64(subcells: list[np.ndarray]) -> Image.Image:
    """Pack 16 16x16 subcells into a 64x64 master enforcing exact shared-seam 2px outer collar."""
    assert len(subcells) == 16
    b00 = subcells[0]
    master = np.zeros((64, 64, 4), dtype=np.uint8)
    for j in range(16):
        cell = subcells[j].copy()
        if j > 0:
            cell[0:2, :] = b00[0:2, :]
            cell[14:16, :] = b00[14:16, :]
            cell[:, 0:2] = b00[:, 0:2]
            cell[:, 14:16] = b00[:, 14:16]
        tx, ty = j % 4, j // 4
        master[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16] = cell
    return Image.fromarray(master, "RGBA")


def assert_no_green_grass_halo(
    slug: str,
    folder: Path,
    master_path: Path,
    R: dict[str, list[Color]],
    *,
    allow_interior_olive: bool = False,
) -> None:
    """Forbid green meadow/grass halo pixels across master + all 47-blob outputs.

    - `lawn`, `green`, `foliage` grass ramps are strictly forbidden on ALL 4 terrains (0px).
    - On non-tatami terrains (`village-cobble-road`, `coastal-sand-beach`, `village-wood-floor`),
      `moss` and `midori` are also 100% forbidden (0px).
    - On `tatami-floor`, `lawn`, `green`, `foliage` are 0px everywhere, AND outer rim border pixels
      of non-interior curb blobs carry zero green grass halo.
    """
    grass_rgbs = {
        c[:3]
        for rname in ("lawn", "green", "foliage")
        for c in R[rname]
    }
    extra_olive_rgbs = {
        c[:3]
        for rname in ("moss", "midori")
        for c in R[rname]
    }
    forbidden = grass_rgbs if allow_interior_olive else (grass_rgbs | extra_olive_rgbs)

    for p in [master_path, *sorted(folder.glob("*.png"))]:
        im = Image.open(p).convert("RGBA")
        raw = im.tobytes()
        for i in range(0, len(raw), 4):
            if raw[i + 3] == 0:
                continue
            rgb = (raw[i], raw[i + 1], raw[i + 2])
            if rgb in forbidden:
                raise AssertionError(f"{slug}/{p.name} contains forbidden green grass pixel {rgb}!")


# ===========================================================================
# 1. VILLAGE-COBBLE-ROAD — Warm Hateno/Kakariko Rounded Cobblestone Street
# ===========================================================================

def _stamp_rounded_cobble(
    arr: np.ndarray,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    c_body: Color,
    c_crown: Color,
    c_hi: Color,
    c_shade: Color,
    wrap: bool = False,
) -> None:
    """Stamp an irregular rounded cobblestone with chipped corners, NW chamfer, and SE curvature."""
    for dy in range(h):
        for dx in range(w):
            # Rounded stone silhouette: skip all 4 sharp corners so mortar surrounds oval stone
            if (dx == 0 or dx == w - 1) and (dy == 0 or dy == h - 1):
                continue
            # Slight extra organic corner rounding on wider stones (w >= 5 and h >= 4)
            if w >= 5 and h >= 4 and dx == w - 1 and dy == 1:
                continue

            if dy == 0:
                col = c_hi if dx <= max(1, w // 2) else c_crown
            elif dy == h - 1:
                col = c_shade
            elif dx == 0:
                col = c_crown if dy == 1 else c_body
            elif dx == w - 1:
                col = c_shade
            else:
                col = c_crown if (dy == 1 and dx <= w // 2) else c_body

            px = (x0 + dx) % T if wrap else (x0 + dx)
            py = (y0 + dy) % T if wrap else (y0 + dy)
            if 0 <= px < T and 0 <= py < T:
                arr[py, px] = col


def build_village_cobble_road_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam warm Hateno/Kakariko rounded cobblestone village street.

    - Palette window (`lane[0..4]`, `pavement[3..4]`, `stone[3..4]`, `concrete[3]`):
      Oklab L span = 53.5 .. 69.8 (16.3 <= 20.0), calm warm-grey low-contrast range.
    - Irregular rounded paving stones wrapping seamlessly across 16px subcell borders
      with warm taupe-stone & village-slate mineral variety across all 16 subcells.
    """
    c_pocket = R["lane"][0]       # #6f6a7c (L=53.5, Y=110) deep cobble mortar pocket
    c_mortar = R["pavement"][3]   # #767084 (L=55.8, Y=116) packed village mortar bed
    c_shade  = R["lane"][1]       # #7c7786 (L=57.9, Y=122) lower-right rounded stone shade
    c_grey1  = R["lane"][2]       # #85808d (L=60.9, Y=131) village grey cobble body
    c_warm1  = R["stone"][3]      # #928484 (L=62.6, Y=136) warm Hateno rose-taupe cobble body
    c_grey2  = R["lane"][3]       # #8d8894 (L=63.5, Y=139) weathered cool-grey cobble crown
    c_warm2  = R["concrete"][3]   # #908a94 (L=64.2, Y=141) warm-neutral village cobble crown
    c_pav4   = R["pavement"][4]   # #948e98 (L=65.5, Y=145) pale warm-slate cobble highlight
    c_hi_c   = R["lane"][4]       # #969199 (L=66.3, Y=147) rounded NW cobble bevel
    c_hi_w   = R["stone"][4]      # #aa9a94 (L=69.8, Y=158) sun-warmed Hateno cobble catchlight

    # 3 distinct stone tone families (cool village grey, warm Hateno taupe, neutral limestone)
    tones = (
        (c_grey1, c_grey2, c_hi_c),
        (c_warm1, c_warm2, c_pav4),
        (c_grey2, c_warm2, c_hi_c),
    )

    # 16 hand-arranged interior cobble clusters inside x=2..13, y=2..13:
    # Each item is a list of (x0, y0, w, h, tone_idx) + 2x2 filler pebble (px, py)
    interior_clusters: list[tuple[list[tuple[int, int, int, int, int]], tuple[int, int]]] = [
        ([(2, 3, 5, 4, 1), (8, 3, 5, 4, 0), (3, 8, 5, 4, 0), (9, 8, 4, 4, 2)], (7, 7)),    # b00
        ([(2, 3, 6, 4, 0), (9, 3, 4, 4, 1), (2, 8, 5, 4, 2), (8, 8, 5, 4, 1)], (8, 7)),    # b01
        ([(3, 3, 4, 4, 2), (8, 3, 5, 4, 1), (2, 8, 6, 4, 0), (9, 8, 4, 4, 1)], (7, 6)),    # b02
        ([(2, 3, 5, 3, 1), (8, 3, 5, 4, 2), (2, 7, 5, 5, 0), (8, 8, 5, 4, 1)], (7, 7)),    # b03
        ([(2, 3, 4, 4, 0), (7, 3, 6, 4, 1), (3, 8, 5, 4, 1), (9, 8, 4, 4, 0)], (6, 7)),    # b04
        ([(3, 3, 5, 4, 1), (9, 3, 4, 4, 0), (2, 8, 5, 4, 2), (8, 8, 5, 4, 0)], (8, 7)),    # b05
        ([(2, 3, 5, 4, 2), (8, 3, 5, 3, 1), (3, 8, 4, 4, 0), (8, 7, 5, 5, 1)], (7, 7)),    # b06
        ([(2, 3, 6, 4, 1), (9, 3, 4, 4, 2), (2, 8, 5, 4, 0), (8, 8, 5, 4, 2)], (8, 6)),    # b07
        ([(3, 3, 5, 4, 0), (9, 3, 4, 4, 1), (2, 8, 6, 4, 1), (9, 8, 4, 4, 0)], (8, 7)),    # b08
        ([(2, 3, 5, 4, 1), (8, 3, 5, 4, 0), (2, 8, 4, 4, 2), (7, 8, 6, 4, 1)], (6, 7)),    # b09
        ([(2, 3, 4, 4, 2), (7, 3, 6, 4, 0), (3, 8, 5, 4, 1), (9, 8, 4, 4, 2)], (7, 7)),    # b10
        ([(3, 3, 5, 3, 1), (9, 3, 4, 4, 0), (2, 7, 5, 5, 1), (8, 8, 5, 4, 0)], (7, 7)),    # b11
        ([(2, 3, 6, 4, 0), (9, 3, 4, 4, 2), (3, 8, 5, 4, 1), (9, 8, 4, 4, 0)], (8, 7)),    # b12
        ([(2, 3, 5, 4, 1), (8, 3, 5, 4, 2), (2, 8, 5, 4, 0), (8, 8, 5, 4, 1)], (7, 6)),    # b13
        ([(3, 3, 4, 4, 0), (8, 3, 5, 4, 1), (2, 8, 6, 4, 2), (9, 8, 4, 4, 1)], (7, 8)),    # b14
        ([(2, 3, 5, 4, 2), (8, 3, 5, 4, 1), (3, 8, 4, 4, 1), (8, 8, 5, 4, 0)], (7, 7)),    # b15
    ]

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        # 1. Calm warm-slate village mortar bed with subtle 2x2 pocket variation
        for y in range(T):
            for x in range(T):
                is_collar = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
                hv = h2(x // 2, y // 2, 503 + (0 if is_collar else j * 19))
                arr[y, x] = c_pocket if hv < 52 else c_mortar

        # 2. Shared border-wrapping rounded cobblestones (identical across all 16 subcells!)
        # Top/Bottom wrapping course (y=14,15,0,1 -> 4px tall rounded stones)
        _stamp_rounded_cobble(
            arr, 1, 14, 5, 4,
            c_body=c_grey1, c_crown=c_grey2, c_hi=c_hi_c, c_shade=c_shade, wrap=True,
        )
        _stamp_rounded_cobble(
            arr, 7, 14, 5, 4,
            c_body=c_warm1, c_crown=c_warm2, c_hi=c_pav4, c_shade=c_shade, wrap=True,
        )
        _stamp_rounded_cobble(
            arr, 13, 14, 4, 4,
            c_body=c_grey2, c_crown=c_warm2, c_hi=c_hi_c, c_shade=c_shade, wrap=True,
        )
        # Left/Right wrapping course (x=14,15,0,1 -> two 4x4 rounded side stones at y=3..6 & y=9..12)
        _stamp_rounded_cobble(
            arr, 14, 3, 4, 4,
            c_body=c_warm1, c_crown=c_warm2, c_hi=c_pav4, c_shade=c_shade, wrap=True,
        )
        _stamp_rounded_cobble(
            arr, 14, 9, 4, 4,
            c_body=c_grey1, c_crown=c_grey2, c_hi=c_hi_c, c_shade=c_shade, wrap=True,
        )

        # 3. Interior irregular rounded cobblestones (x=2..13, y=2..13)
        stones, (px_p, py_p) = interior_clusters[j]
        for sx, sy, sw, sh, tidx in stones:
            cb, cc, ch = tones[tidx]
            _stamp_rounded_cobble(
                arr, sx, sy, sw, sh,
                c_body=cb, c_crown=cc, c_hi=ch, c_shade=c_shade, wrap=False,
            )

        # 4. Small rounded 2x2 wedged filler cobble in central mortar interstitial + warm stone catchlight
        if 3 <= px_p <= 11 and 3 <= py_p <= 11:
            arr[py_p, px_p] = c_pav4
            arr[py_p, px_p + 1] = c_warm1
            arr[py_p + 1, px_p] = c_grey1
            arr[py_p + 1, px_p + 1] = c_shade

        # 1px sun-warmed Hateno catchlight on one interior cobble crown (ensures 16/16 distinct)
        sx0, sy0, _sw0, _sh0, _t0 = stones[j % len(stones)]
        gx = min(12, max(3, sx0 + 1 + (j % 2)))
        gy = min(12, max(3, sy0 + 1))
        arr[gy, gx] = c_hi_w

        return arr

    subcells = [paint_subcell(j) for j in range(16)]
    return assemble_master_64(subcells)


# ===========================================================================
# 2. COASTAL-SAND-BEACH — Sun-Bleached Lurelin Beach Sand, Ripples & Shells
# ===========================================================================

def build_coastal_sand_beach_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam sun-bleached Lurelin beach sand with wind ripples & shell flecks.

    - Palette window (`cream[3..6]`, `kinari[3..5]`, `cedar[6]`):
      Oklab L span = 80.1 .. 96.4 (16.3 <= 20.0), calm coastal low-contrast range.
    - Hand-crafted wind-blown horizontal sand ripples crossing shared borders seamlessly
      plus tiny pale sun-bleached shell flecks across all 16 subcells (zero green pixels).
    """
    c_trough = R["cream"][3]   # #cdbd92 (L=80.1, Y=189) gentle ripple trough / shell nestle
    c_warm   = R["kinari"][3]  # #d6c4b4 (L=83.1, Y=200) warm coral-sand drift undertone
    c_gold   = R["cedar"][6]   # #e6c898 (L=84.7, Y=203) golden warm Lurelin sand cluster
    c_base   = R["cream"][4]   # #e4d6a8 (L=87.6, Y=213) primary sun-bleached beach sand
    c_blush  = R["kinari"][4]  # #ecd6c6 (L=89.0, Y=219) pale pink conch shell tint
    c_crest  = R["cream"][5]   # #f2e8c4 (L=93.0, Y=231) wind-blown sand ripple crest
    c_shell1 = R["kinari"][5]  # #f6ead8 (L=94.2, Y=236) pale seashell body
    c_shell2 = R["cream"][6]   # #faf3dc (L=96.4, Y=242) gleaming white-cream shell fleck

    # Per-subcell layout:
    # (r1_dy_mid, r2_dy_mid, gap_x1, gap_x2, shell_xy, shell_kind)
    # Ripples enter/exit every subcell at y=4 and y=11 on x in {0,1,14,15}
    sand_layouts: list[tuple[int, int, int, int, tuple[int, int], int]] = [
        (0,  0,  7,  10, (10, 7), 0),   # b00: gentle Lurelin ripples + tiny cockle shell
        (1,  0,  6,  9,  (5, 8),  1),   # b01: soft southward upper ripple + pink conch fleck
        (0, -1,  8,  5,  (9, 6),  0),   # b02
        (-1, 0,  9,  7,  (4, 7),  1),   # b03
        (0,  1,  5,  10, (10, 6), 0),   # b04
        (1, -1,  7,  6,  (5, 7),  0),   # b05
        (-1, 1,  6,  8,  (9, 8),  1),   # b06
        (0,  0,  9,  5,  (4, 6),  0),   # b07
        (1,  0,  8,  10, (11, 7), 1),   # b08
        (0, -1,  5,  7,  (6, 6),  0),   # b09
        (-1, 0,  7,  9,  (10, 8), 0),   # b10
        (0,  1,  8,  6,  (4, 8),  1),   # b11
        (1,  1,  6,  9,  (9, 7),  0),   # b12
        (-1, -1, 9,  6,  (5, 6),  1),   # b13
        (0,  0,  5,  8,  (8, 7),  0),   # b14
        (1, -1,  10, 7,  (4, 9),  1),   # b15
    ]

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        dy1, dy2, gx1, gx2, (sx, sy), skind = sand_layouts[j]

        # 1. Calm clustered sun-bleached sand base (3x2 soft warm grain patches, zero 1px static)
        for y in range(T):
            for x in range(T):
                is_collar = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
                hv = h2(x // 3, y // 2, 613 + (0 if is_collar else j * 29))
                if hv < 36:
                    col = c_gold
                elif hv < 58 and not is_collar:
                    col = c_warm
                elif hv > 234:
                    col = c_blush
                else:
                    col = c_base
                arr[y, x] = col

        # 2. Two wind-blown sand ripple waves (locked at y=4 and y=11 on x in 0..2, 13..15)
        for x in range(T):
            in_mid = 4 <= x <= 11
            yr1 = 4 + (dy1 if in_mid else 0)
            yr2 = 11 + (dy2 if in_mid else 0)

            # Wind-tapered break of 2px inside interior so ripples look wind-sculpted, not ruled lines
            if not (gx1 <= x <= gx1 + 1):
                spx(arr, x, yr1 - 1, c_trough if (x % 3 == 0) else c_warm)
                spx(arr, x, yr1, c_crest)
                if x % 2 == 0 and 2 <= x <= 13:
                    spx(arr, x, yr1 + 1, c_blush)

            if not (gx2 <= x <= gx2 + 1):
                spx(arr, x, yr2 - 1, c_trough if ((x + 1) % 3 == 0) else c_warm)
                spx(arr, x, yr2, c_crest)
                if (x + 1) % 2 == 0 and 2 <= x <= 13:
                    spx(arr, x, yr2 + 1, c_blush)

        # 3. Tiny pale sun-bleached shell fleck (2x2 miniature cockle or blush-conch shell)
        if 3 <= sx <= 11 and 3 <= sy <= 11:
            arr[sy, sx] = c_shell2
            arr[sy, sx + 1] = c_blush if skind == 1 else c_shell1
            arr[sy + 1, sx] = c_shell1 if skind == 1 else c_crest
            arr[sy + 1, sx + 1] = c_trough

        # Guarantee 16/16 byte-distinct subcells via tiny 1px pale shell grain fleck
        ux = 3 + ((j * 5) % 9)
        uy = 3 + ((j * 3) % 9)
        arr[uy, ux] = c_shell2

        return arr

    subcells = [paint_subcell(j) for j in range(16)]
    return assemble_master_64(subcells)


# ===========================================================================
# 3. VILLAGE-WOOD-FLOOR — Cozy Hateno/Lurelin Staggered 8px Oak Floorboards
# ===========================================================================

def build_village_wood_floor_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam cozy Hateno/Lurelin interior oak plank floorboards.

    - Palette window (`darkwood[3..5]` + `wood[2..4]` + `cedar[1..2]`, per SKILL.md line 76):
      `#462a28` (L=31.9) .. `#7e5536` (L=48.7) -> Oklab dL span = 16.8 <= 18.0!
    - Two staggered 8px-high warm oak planks per 16px tile (`y=0..7` and `y=8..15`),
      with tongue-and-groove horizontal seams, staggered vertical plank butt-joints &
      wooden treenail dowels, and warm longitudinal cathedral oak woodgrain.
    """
    c_seam  = R["darkwood"][3]  # #462a28 (L=31.9, Y=50) plank groove / butt-joint / dowel
    c_furr  = R["wood"][2]      # #4a2e2c (L=33.5, Y=54) deep oak grain furrow
    c_oak_d = R["darkwood"][4]  # #5c3a30 (L=38.6, Y=67) rich dark-warm oak heartwood
    c_ced_d = R["cedar"][1]     # #5a3b38 (L=38.7, Y=68) aged warm Hateno timber undertone
    c_oak_m = R["wood"][3]      # #633f2e (L=40.5, Y=72) primary cozy warm oak plank body
    c_oak_l = R["darkwood"][5]  # #744e3c (L=46.1, Y=87) planed warm mid-light oak plank
    c_ced_l = R["cedar"][2]     # #7a543e (L=48.1, Y=93) warm cedar-oak grain highlight
    c_bevel = R["wood"][4]      # #7e5536 (L=48.7, Y=94) sunlit upper plank bevel

    # Per-subcell staggered butt-joint x-positions for Course A (y=0..7) and Course B (y=8..15),
    # plus optional small 2x1 oak woodgrain knot (kx, ky):
    # Keeping joints strictly inside x in 3..11 guarantees 2px seam collar has uninterrupted plank flow!
    plank_layouts: list[tuple[int | None, int | None, tuple[int, int]]] = [
        (5,    11,   (8, 3)),    # b00: clean staggered Hateno oak planks
        (9,    4,    (5, 11)),   # b01
        (None, 8,    (6, 4)),    # b02: full-length upper board + jointed lower board
        (6,    11,   (10, 3)),   # b03
        (10,   5,    (5, 4)),    # b04
        (4,    9,    (8, 11)),   # b05
        (8,    None, (4, 11)),   # b06: jointed upper board + full-length lower board
        (5,    10,   (9, 4)),    # b07
        (11,   5,    (6, 3)),    # b08
        (4,    10,   (7, 12)),   # b09
        (9,    4,    (4, 3)),    # b10
        (6,    11,   (9, 11)),   # b11
        (None, 7,    (10, 4)),   # b12
        (10,   4,    (5, 3)),    # b13
        (5,    9,    (11, 11)),  # b14
        (8,    3,    (4, 4)),    # b15
    ]

    def paint_plank_course(
        arr: np.ndarray,
        y0: int,
        joint_x: int | None,
        seed_row: int,
        invert_sides: bool,
    ) -> None:
        # y0..y0+7 (8px-high warm oak plank):
        # y0     = sunlit top bevel (c_oak_l / c_bevel)
        # y0+1..5= warm oak plank face + longitudinal cathedral woodgrain waves
        # y0+6   = subtle lower plank chamfer (c_oak_d / c_ced_d)
        # y0+7   = horizontal tongue-and-groove seam (c_seam / c_furr)
        for dy in range(8):
            y = y0 + dy
            for x in range(T):
                is_collar = x in (0, 1, 14, 15)
                if dy == 7:
                    # Calm recessed tongue-and-groove horizontal plank seam
                    arr[y, x] = c_seam if (x % 5 == 0) else c_furr
                    continue
                if dy == 0:
                    # Crisp 1px sunlit upper plank bevel
                    arr[y, x] = c_oak_l
                    continue
                if dy == 6:
                    # Subtle lower plank chamfer cushioning into groove
                    arr[y, x] = c_oak_d if ((x // 4) % 2 == 0) else c_ced_d
                    continue

                # Neighboring boards across butt-joint vary subtly in warm oak hue (c_oak_m vs c_ced_d)
                if is_collar or joint_x is None:
                    alt_board = False
                else:
                    right_side = x > joint_x
                    alt_board = (not right_side) if invert_sides else right_side

                base = c_ced_d if (alt_board and 3 <= x <= 12) else c_oak_m
                # Smooth 4px-wide x 2px-tall longitudinal cathedral woodgrain streaks
                gh = h2(x // 4, dy // 2, seed_row)
                if gh < 36:
                    col = c_oak_d
                elif gh > 214 and not is_collar:
                    col = c_oak_l
                else:
                    col = base
                arr[y, x] = col

        # Vertical plank butt-joint + sunlit board-end bevel + twin wooden treenail pegs
        if joint_x is not None and 3 <= joint_x <= 11:
            for dy in range(0, 7):
                arr[y0 + dy, joint_x] = c_seam if dy in (0, 6) else c_furr
                if joint_x + 1 <= 12 and dy in (1, 2, 3, 4, 5):
                    arr[y0 + dy, joint_x + 1] = c_bevel if dy == 1 else c_oak_l
            # Tiny wooden treenail pegs flanking the butt-joint
            if joint_x - 1 >= 2:
                arr[y0 + 2, joint_x - 1] = c_furr
                arr[y0 + 5, joint_x - 1] = c_oak_d
            if joint_x + 2 <= 13:
                arr[y0 + 2, joint_x + 2] = c_oak_d
                arr[y0 + 5, joint_x + 2] = c_oak_d

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        ja, jb, (kx, ky) = plank_layouts[j]
        paint_plank_course(arr, 0, ja, 701 + j * 17, invert_sides=(j % 2 == 1))
        paint_plank_course(arr, 8, jb, 809 + j * 23, invert_sides=(j % 2 == 0))

        # Subtle oval oak heartwood knot (2x1 core + warm grain cushion) away from joints
        if 3 <= kx <= 11 and ky in (3, 4, 11, 12):
            if (ja is None or abs(kx - ja) >= 2) and (jb is None or abs(kx - jb) >= 2):
                arr[ky, kx] = c_furr
                arr[ky, kx + 1] = c_oak_d
                if ky - 1 >= 2:
                    arr[ky - 1, kx] = c_ced_l

        # Guarantee 16/16 byte-distinct subcells
        ux = 3 + ((j * 5) % 9)
        uy = 2 if (j % 2 == 0) else 10
        if tuple(arr[uy, ux]) != c_seam and tuple(arr[uy, ux]) != c_furr:
            arr[uy, ux] = c_ced_l

        return arr

    subcells = [paint_subcell(j) for j in range(16)]
    return assemble_master_64(subcells)


# ===========================================================================
# 4. TATAMI-FLOOR — Kakariko Woven Straw Tatami Mats & Olive-Slate Cloth Seams
# ===========================================================================

def build_tatami_floor_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam Kakariko woven straw tatami mats with olive-slate cloth seams.

    - Palette window (`tile[4]`, `kawara[5]`, `flagstone[4..5]`, `midori[5..6]`, `moss[4]`,
      `straw[3..4]`, `cream[2..3]`):
      Oklab L span = 61.7 .. 80.1 (18.4 <= 20.0), calm warm-straw / muted-olive-slate range.
    - Running-bond 2:1 (16x8) woven `igusa` rush tatami mats:
      * Course A (`y=0..7`): 16x8 horizontal mat with woven straw ribs, folded short-end seam
        near `x=0/15`, and subtle muted olive-slate brocade cloth border (`tatami-beri`) at `y=6..7`.
      * Course B (`y=8..15`): half-offset 16x8 horizontal mat bridging cleanly across the 16px
        tile seam (`x=14..15 -> x=0..1`) with staggered short-end seam at `x=8` and long
        olive-slate cloth border (`tatami-beri`) at `y=14..15`.
    """
    c_heri_ol = R["midori"][5]     # #7ea67e (L=68.5, Y=149) muted olive-sage cloth border stitch
    c_heri_tp = R["flagstone"][4]  # #9c9a82 (L=68.1, Y=152) muted olive-taupe cloth weave
    c_heri_sl = R["kuro"][6]       # #949aa2 (L=68.4, Y=153) muted slate cloth border body
    c_heri_br = R["tile"][5]       # #92a8b8 (L=72.0, Y=163) soft slate-blue brocade thread
    c_heri_lt = R["kawara"][6]     # #adb3ba (L=76.4, Y=178) pale slate cloth fold highlight
    c_fold_st = R["straw"][3]      # #aa9c5c (L=69.0, Y=153) folded woven straw short-end crease
    c_fold_wm = R["cream"][2]      # #ab9a78 (L=69.2, Y=155) warm straw end-fold cushion
    c_rush_ol = R["moss"][4]       # #98a85e (L=70.2, Y=155) fresh Kakariko olive-rush accent
    c_straw_w = R["cedar"][5]      # #d2ac78 (L=76.6, Y=177) warm sun-aged straw undertone
    c_straw_p = R["flagstone"][5]  # #bab8a0 (L=77.8, Y=182) pale olive-straw igusa rib
    c_rush_lt = R["midori"][6]     # #a8c49a (L=78.8, Y=183) subtle pale green-straw sheen
    c_straw_g = R["straw"][4]      # #cabe7c (L=79.6, Y=186) warm golden woven tatami straw
    c_straw_h = R["cream"][3]      # #cdbd92 (L=80.1, Y=189) sunlit woven tatami crest

    # Subtle mat-age & weave variations across b00..b15:
    # (course_a_fresh, course_b_left_fresh, course_b_right_fresh, mid_end_x)
    tatami_variants: list[tuple[bool, bool, bool, int]] = [
        (False, True,  False, 8),   # b00: warm golden straw + fresh olive-tinted companion mat
        (True,  False, False, 8),   # b01
        (False, False, True,  7),   # b02
        (False, True,  True,  8),   # b03
        (True,  False, True,  9),   # b04
        (False, False, False, 8),   # b05
        (True,  True,  False, 7),   # b06
        (False, True,  False, 9),   # b07
        (False, False, True,  8),   # b08
        (True,  False, False, 7),   # b09
        (False, True,  True,  9),   # b10
        (True,  True,  False, 8),   # b11
        (False, False, False, 7),   # b12
        (True,  False, True,  8),   # b13
        (False, True,  False, 7),   # b14
        (True,  False, False, 9),   # b15
    ]

    def paint_woven_mat_row(
        arr: np.ndarray,
        y: int,
        dy_in_mat: int,
        x0: int,
        x1: int,
        fresh_tint: bool,
        seed_v: int,
    ) -> None:
        # Fine horizontal igusa rush weave with 2px warp rhythm (calm 1-2 dL internal texture)
        for x in range(x0, x1):
            is_collar = x in (0, 1, 14, 15)
            fresh = False if is_collar else fresh_tint
            if dy_in_mat == 0:
                # Crisp sunlit straw fold immediately below the cloth heri border
                col = c_straw_g if (x % 2 == 0) else c_straw_p
            else:
                rib = (x // 2 + dy_in_mat) % 3
                hv = h2(x // 2, y, seed_v)
                if rib == 0:
                    col = c_rush_lt if (fresh and hv < 140) else c_straw_g
                elif rib == 1:
                    col = c_straw_p if (hv > 60) else c_straw_w
                else:
                    col = c_straw_h if (not fresh and hv > 155) else c_straw_g
            arr[y, x] = col

    def paint_cloth_heri(arr: np.ndarray, y_hem: int, y_seam: int, seed_h: int) -> None:
        """Paint 2px muted olive-slate Kakariko tatami-beri cloth border along long mat edge."""
        for x in range(T):
            is_collar = x in (0, 1, 14, 15)
            # Upper cloth fold shoulder (y_hem) with subtle slate-olive brocade diamond dots
            pat = (x + (0 if is_collar else seed_h)) % 3
            if pat == 0:
                arr[y_hem, x] = c_heri_br
            elif pat == 1:
                arr[y_hem, x] = c_heri_lt
            else:
                arr[y_hem, x] = c_straw_p

            # Recessed muted olive-slate cloth border seam row (y_seam)
            if (x + (0 if is_collar else seed_h)) % 4 == 0:
                arr[y_seam, x] = c_heri_br
            elif pat == 0:
                arr[y_seam, x] = c_heri_ol
            elif pat == 1:
                arr[y_seam, x] = c_heri_sl
            else:
                arr[y_seam, x] = c_heri_tp

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        fa, fbl, fbr, mid_x = tatami_variants[j]

        # Course A (y=0..7): full 16x8 horizontal tatami mat
        for dy in range(0, 6):
            paint_woven_mat_row(arr, dy, dy, 0, T, fa, 911 + j * 13)
        paint_cloth_heri(arr, 6, 7, j)

        # Subtle folded-straw short-end seam of Course A at x=0 (shared across all 16 subcells!)
        for y in range(1, 6):
            arr[y, 0] = c_fold_st if (y % 2 == 1) else c_straw_w
            arr[y, 1] = c_straw_g

        # Course B (y=8..15): half-staggered 16x8 tatami mats bridging across x=15->0 seam!
        for dy in range(0, 6):
            y = 8 + dy
            paint_woven_mat_row(arr, y, dy, 0, mid_x, fbl, 953 + j * 17)
            paint_woven_mat_row(arr, y, dy, mid_x, T, fbr, 977 + j * 19)
        paint_cloth_heri(arr, 14, 15, j + 1)

        # Short-end folded straw seam between the two half-offset mats in Course B at x=mid_x
        for y in range(9, 14):
            arr[y, mid_x] = c_fold_st if (y % 2 == 0) else c_straw_w
            if mid_x + 1 <= 13:
                arr[y, mid_x + 1] = c_straw_h
            if mid_x - 1 >= 2:
                arr[y, mid_x - 1] = c_straw_p

        # Guarantee 16/16 byte-distinct subcells via 1px woven rush highlight inside interior
        ux = 3 + ((j * 3) % 9)
        uy = 2 + (j % 4)
        arr[uy, ux] = c_rush_lt if (j % 2 == 0) else c_straw_h

        return arr

    subcells = [paint_subcell(j) for j in range(16)]
    return assemble_master_64(subcells)


# ===========================================================================
# 5. FENCE 1: BAMBOO-VILLAGE-FENCE (16-Mask Cardinal Autotile, N=1,E=2,S=4,W=8)
# ===========================================================================

def draw_bamboo_village_fence(mask: int, R: dict[str, list[Color]]) -> np.ndarray:
    """Kakariko tied golden-green vertical bamboo stalks & horizontal rope-lashed crossbars.

    - Crisp 3/4 top rim: rounded 2px elliptical bamboo culm top cuts (`y=2..3`) + thick 3/4
      horizontal upper split-bamboo crossbar (`y=4..5`) & lower crossbar (`y=10..11`) tied with
      dark palm-hemp X-lashings (`darkwood[1]`/`wood[2..4]`), grounded by `asphalt[0]` drop shadow!
    - Exact 4-way seam profiles:
      * E-W (`x=0` when W=1, `x=15` when E=1): `y=4..14` opaque (`y=0..3, 15` alpha=0).
      * S-N (`y=0` when N=1, `y=15` when S=1): `x=5..11` opaque (`x=0..4, 12..15` alpha=0).
    """
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_d   = R["asphalt"][0]   # #1c1a2c crisp floor drop shadow
    bm_out = R["moss"][0]      # #232a1c deep bamboo culm contour
    bm_gro = R["foliage"][1]   # #163428 dark jade inter-stalk groove

    # Golden-green Kakariko bamboo stalks
    g_shd  = R["moss"][1]      # #3a4526 shaded green culm edge
    g_mid  = R["moss"][3]      # #768644 olive-green bamboo cylinder body
    g_jd   = R["midori"][4]    # #588868 fresh jade bamboo mid
    g_lit  = R["moss"][4]      # #98a85e sunlit green bamboo highlight
    g_cap  = R["moss"][5]      # #bcc884 bright 3/4 bamboo culm top rim

    # Sun-seasoned golden bamboo stalks & split horizontal crossbars
    s_shd  = R["straw"][1]     # #5f5230 shaded golden culm / rail underside
    s_low  = R["straw"][2]     # #857644 split-bamboo crossbar lower front face
    s_mid  = R["straw"][3]     # #aa9c5c golden bamboo body
    s_lit  = R["straw"][4]     # #cabe7c sunlit golden crossbar / culm highlight
    s_cap  = R["straw"][5]     # #e4dca4 bright 3/4 top rim / split rail top plane

    # Dark braided hemp rope X-lashings (shuro-nawa)
    rp_0   = R["darkwood"][1]  # #22141c dark tarred hemp cord
    rp_1   = R["wood"][2]      # #4a2e2c braided hemp strand mid
    rp_2   = R["wood"][4]      # #7e5536 sunlit rope knot strand

    def paint_ew_col(x: int) -> None:
        cid = (x % 16) // 4   # 4 vertical stalks across 16px (4px per stalk)
        dx = x % 4            # 0=groove, 1=sunlit left, 2=mid cylinder, 3=shaded right
        green = cid in (0, 2)

        # 1) 3/4 elliptical bamboo stalk top cuts on interior stalk columns (dx in 1,2) at y=2..3
        #    while keeping x=0 and x=15 transparent on y=0..3 for exact E-W seam lock!
        if dx in (1, 2):
            spx(arr, x, 2, g_lit if green else s_lit)
            spx(arr, x, 3, g_cap if (dx == 1 and green) else (s_cap if not green else g_lit))
        elif x not in (0, 15):
            spx(arr, x, 3, bm_gro if green else bm_out)

        # 2) Vertical cylindrical bamboo culm body (y=4..13) with staggered growth nodes
        node_y = {0: 7, 1: 8, 2: 7, 3: 8}[cid]
        for y in range(4, 14):
            if dx == 0:
                col = bm_gro if green else bm_out
            elif dx == 1:
                col = g_lit if green else s_lit
            elif dx == 2:
                col = (g_mid if cid == 0 else g_jd) if green else s_mid
            else:
                col = g_shd if green else s_shd

            if dx in (1, 2) and y == node_y:
                col = g_cap if green else s_cap
            elif dx in (1, 2) and y == node_y - 1:
                col = g_shd if green else s_shd

            if y == 13:
                col = bm_out if dx in (0, 3) else (g_shd if green else s_shd)
            spx(arr, x, y, col)

        # 3) Upper 3/4 horizontal split-bamboo crossbar (y=4..5) & lower crossbar (y=10..11)
        #    with crisp criss-cross hemp rope lashings!
        for bi, by in enumerate((4, 10)):
            lashed = (cid in (0, 2)) if bi == 0 else (cid in (1, 3))
            if lashed and dx in (1, 2):
                spx(arr, x, by, rp_0 if dx == 1 else rp_2)
                spx(arr, x, by + 1, rp_2 if dx == 1 else rp_0)
                if by + 2 < 13:
                    spx(arr, x, by + 2, g_shd if green else s_shd)
            else:
                # 3/4 crossbar top plane (by) + shaded front bevel (by+1) + 1px under-rail shadow
                spx(arr, x, by, s_cap if dx in (1, 2) else s_lit)
                spx(arr, x, by + 1, s_mid if dx == 1 else s_low)
                if dx in (1, 2) and by + 2 < 13:
                    spx(arr, x, by + 2, g_shd if green else s_shd)

        # 4) Grounded floor drop shadow at y=14
        spx(arr, x, 14, sh_d)

    def paint_ns_row(y: int, *, east_arm: bool = False) -> None:
        # 6px-thick 3/4 top-down bamboo fence spine (x=5..10) + east floor shadow (x=11)
        lashed = (y % 4 == 2)
        cap_div = (y % 4 == 0)
        spx(arr, 5, y, bm_out)
        if lashed:
            spx(arr, 6, y, rp_2)
            spx(arr, 7, y, rp_0)
            spx(arr, 8, y, rp_1)
            spx(arr, 9, y, rp_0)
        elif cap_div:
            spx(arr, 6, y, s_cap)
            spx(arr, 7, y, g_cap)
            spx(arr, 8, y, g_lit)
            spx(arr, 9, y, g_shd)
        else:
            spx(arr, 6, y, s_lit)
            spx(arr, 7, y, g_lit)
            spx(arr, 8, y, g_mid)
            spx(arr, 9, y, g_shd)
        spx(arr, 10, y, bm_out)
        if east_arm and 4 <= y <= 13:
            # Cast soft bamboo contact shade onto recessed East crossbar/stalk instead of ground shadow
            spx(arr, 11, y, s_low if y in (4, 5, 10, 11) else g_shd)
        else:
            spx(arr, 11, y, sh_d)

    def paint_corner_post(y_bot: int) -> None:
        # Bundled Kakariko corner/end bamboo post at x=5..10, y=2..y_bot
        # 3/4 elliptical golden bamboo node crown (y=2..4)
        fpx(arr, 6, 2, 10, 3, bm_out)
        spx(arr, 5, 3, bm_out)
        spx(arr, 6, 3, s_cap)
        spx(arr, 7, 3, s_cap)
        spx(arr, 8, 3, g_cap)
        spx(arr, 9, 3, g_lit)
        spx(arr, 10, 3, bm_out)

        spx(arr, 5, 4, bm_out)
        spx(arr, 6, 4, s_lit)
        spx(arr, 7, 4, s_mid)
        spx(arr, 8, 4, g_mid)
        spx(arr, 9, 4, g_shd)
        spx(arr, 10, 4, bm_out)

        for y in range(5, y_bot):
            spx(arr, 5, y, bm_out)
            spx(arr, 10, y, bm_out)
            if y in (5, 6, 10, 11):
                odd = (y % 2 == 1)
                spx(arr, 6, y, rp_2 if odd else rp_0)
                spx(arr, 7, y, rp_0 if odd else rp_1)
                spx(arr, 8, y, rp_1 if odd else rp_0)
                spx(arr, 9, y, rp_0)
            elif y == 8:
                spx(arr, 6, y, s_cap)
                spx(arr, 7, y, g_cap)
                spx(arr, 8, y, s_lit)
                spx(arr, 9, y, s_low)
            else:
                spx(arr, 6, y, s_lit)
                spx(arr, 7, y, g_lit)
                spx(arr, 8, y, g_mid)
                spx(arr, 9, y, g_shd if y < 13 else bm_out)

        if not s:
            fpx(arr, 5, 14, 12, 15, sh_d)
            if not e:
                for y in range(5, 15):
                    spx(arr, 11, y, sh_d)

    if w and e and not n and not s:
        for x in range(T):
            paint_ew_col(x)
        return arr

    if n and s and not w and not e:
        for y in range(T):
            paint_ns_row(y)
        return arr

    if w:
        for x in range(0, 8):
            paint_ew_col(x)
    if e:
        for x in range(8, 16):
            paint_ew_col(x)
    if n:
        for y in range(0, 4):
            paint_ns_row(y, east_arm=e)

    paint_corner_post(y_bot=12 if s else 14)

    if s:
        for y in range(5, 16):
            paint_ns_row(y, east_arm=e)
        if not n and not w and not e:
            # Crisp 3/4 elliptical cap on north-end of south-only post
            fpx(arr, 6, 2, 10, 3, bm_out)
            spx(arr, 5, 3, bm_out)
            spx(arr, 6, 3, s_cap)
            spx(arr, 7, 3, s_cap)
            spx(arr, 8, 3, g_cap)
            spx(arr, 9, 3, g_lit)
            spx(arr, 10, 3, bm_out)

    return arr


# ===========================================================================
# 6. FENCE 2: WHITE-PICKET-STONE-WALL (16-Mask Cardinal Autotile, N=1..W=8)
# ===========================================================================

def draw_white_picket_stone_wall(mask: int, R: dict[str, list[Color]]) -> np.ndarray:
    """Hateno low fieldstone-base & cream-white painted-timber garden fence with neat corner posts.

    - Crisp 3/4 top rail (`y=3..5` white/cream beveled timber top plane + picket finial tips at
      `y=2`), vertical painted timber pickets (`y=6..9` with recessed gaps), low dressed Hateno
      fieldstone plinth base (`y=10..13`), neat square 3/4 capped corner posts (`x=4..10`), and
      opaque floor drop shadow (`asphalt[0]`)!
    - Exact 4-way seam profiles:
      * E-W (`x=0` when W=1, `x=15` when E=1): `y=3..14` opaque (`y=0..2, 15` alpha=0).
      * S-N (`y=0` when N=1, `y=15` when S=1): `x=5..11` opaque (`x=0..4, 12..15` alpha=0).
    """
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_d   = R["asphalt"][0]    # #1c1a2c grounded floor drop shadow
    sh_s   = R["asphalt"][1]    # #2a2838 soft corner shadow

    # Painted cream-white Hateno timber rail & pickets
    wt_out = R["stone"][1]      # #4a3a52 warm dark slate timber contour
    wt_shd = R["white"][1]      # #9490a4 shaded picket side / under-rail shadow
    wt_mid = R["kinari"][3]     # #d6c4b4 warm Hateno whitewash front face
    wt_lit = R["cream"][5]      # #f2e8c4 sunlit cream-white 3/4 rail top & picket face
    wt_hi  = R["white"][6]      # #fcfaf4 crisp 3/4 top-left highlight bevel
    wd_acc = R["cedar"][2]      # #7a543e warm cedar mortise / lower collar accent

    # Low Hateno fieldstone masonry base
    st_out = R["stone"][0]      # #2b203f deep stone plinth contour / mortar shadow
    st_drk = R["stone"][2]      # #6d6363 shaded fieldstone & vertical mortar joint
    st_olv = R["flagstone"][3]  # #7e7c68 olive-grey village stone block
    st_mid = R["stone"][3]      # #928484 warm taupe fieldstone block
    st_cap = R["stone"][5]      # #c4b8ac 3/4 stone plinth coping ledge

    def paint_ew_col(x: int) -> None:
        # Picket rhythm: 4px pitch, with 1px recessed picket gap at x in {3, 7, 11}
        # Notice x=0 and x=15 are solid picket/rail columns -> y=3..14 100% opaque on both ends!
        is_gap = x in (3, 7, 11)
        is_tip = x in (1, 5, 9, 13)

        # 1) Pointed picket finial cap poking 1px above top rail at y=2 (strictly interior x)
        if is_tip:
            spx(arr, x, 2, wt_hi)
            spx(arr, x + 1, 2, wt_lit)

        # 2) 3/4 Painted-Timber Top Rail (y=3..5)
        spx(arr, x, 3, wt_out if not is_tip else wt_hi)
        spx(arr, x, 4, wt_hi if (not is_gap) else wt_lit)
        spx(arr, x, 5, wt_mid if (not is_gap) else wt_shd)

        # 3) Painted Vertical Pickets & Recessed Slats (y=6..9)
        for y in range(6, 10):
            if is_gap:
                # Recessed shadow slot between pickets (still backed by low inner rail / post shadow)
                if y == 8:
                    spx(arr, x, y, wd_acc)  # warm cedar lower backing rail visible through gap!
                elif x not in (0, 15) and y in (6, 7):
                    arr[y, x] = (0, 0, 0, 0)  # genuine see-through picket gap!
                else:
                    spx(arr, x, y, wt_out)
            else:
                dx_p = (x - (0 if x < 3 else (4 if x < 7 else (8 if x < 11 else 12))))
                if y == 6:
                    col = wt_shd
                elif dx_p == 0:
                    col = wt_lit
                elif dx_p == 1:
                    col = wt_hi if y == 7 else wt_lit
                else:
                    col = wt_mid
                spx(arr, x, y, col)

        # 4) Low Hateno Fieldstone Masonry Plinth Base (y=10..13)
        stone_joint = (x % 4 == 2)
        spx(arr, x, 10, st_drk if stone_joint else st_cap)
        if stone_joint:
            spx(arr, x, 11, st_drk)
            spx(arr, x, 12, st_out)
        else:
            warm_blk = ((x // 4) % 2 == 0)
            spx(arr, x, 11, st_mid if warm_blk else st_olv)
            spx(arr, x, 12, st_olv if warm_blk else st_drk)
        spx(arr, x, 13, st_out)

        # 5) Grounded floor drop shadow at y=14
        spx(arr, x, 14, sh_d)

    def paint_ns_row(y: int, *, east_arm: bool = False) -> None:
        # 6px-wide N-S painted rail + stone base spine (x=5..10) + east floor shadow (x=11)
        notch = (y % 4 == 2)
        sjoint = (y % 4 == 0)
        spx(arr, 5, y, wt_out)
        if notch:
            spx(arr, 6, y, wt_lit)
            spx(arr, 7, y, wt_mid)
            spx(arr, 8, y, wt_shd)
        else:
            spx(arr, 6, y, wt_hi)
            spx(arr, 7, y, wt_lit)
            spx(arr, 8, y, wt_mid)
        # Projecting 3/4 stone plinth east shoulder at x=9
        spx(arr, 9, y, st_drk if sjoint else st_mid)
        spx(arr, 10, y, st_out)

        if east_arm and 3 <= y <= 13:
            # Miter/join East 3/4 white top rail, pickets & low stone plinth seamlessly!
            if y == 3:
                spx(arr, 9, y, wt_out)
                spx(arr, 10, y, wt_out)
                spx(arr, 11, y, wt_out)
            elif y == 4:
                spx(arr, 9, y, wt_lit)
                spx(arr, 10, y, wt_hi)
                spx(arr, 11, y, wt_lit)
            elif y == 5:
                spx(arr, 9, y, wt_mid)
                spx(arr, 10, y, wt_mid)
                spx(arr, 11, y, wt_shd)
            elif 6 <= y <= 9:
                # Subtle post contact shade on recessed East picket slot without ground shadow stripe
                spx(arr, 11, y, wd_acc if y == 8 else wt_shd)
            elif y == 10:
                spx(arr, 9, y, st_cap)
                spx(arr, 10, y, st_drk)
                spx(arr, 11, y, st_cap)
            elif y in (11, 12):
                spx(arr, 10, y, st_drk)
                spx(arr, 11, y, st_olv if y == 11 else st_drk)
            else:  # y == 13
                spx(arr, 11, y, st_out)
        else:
            spx(arr, 11, y, sh_d)

    def paint_neat_corner_post() -> None:
        # Neat Hateno square capped garden post aligned to x=5..10 (or x=4..10 when not n or not s)
        cy0 = 2 if n else 1
        cx0 = 5 if (n and s and not w) else 4
        # 1) 3/4 beveled square white timber cap (3px top plane + 1px front lip)
        fpx(arr, cx0, cy0, 11, 5, wt_out)
        fpx(arr, cx0 + 1, cy0 + 1, 10, 4, wt_lit)
        fpx(arr, cx0 + 1, cy0 + 1, 9, cy0 + 2, wt_hi)
        spx(arr, cx0 + 1, cy0 + 2, wt_hi)
        fpx(arr, cx0 + 1, 4, 10, 5, wt_mid)
        spx(arr, 9, 4, wt_shd)

        # Seamless top-rail joins into N/W/E/S neighbors
        if n:
            for x in range(6, 9):
                spx(arr, x, 2, wt_hi if x == 6 else wt_lit)
        if w:
            spx(arr, cx0, 4, wt_hi)
            spx(arr, cx0, 5, wt_mid)
        if e:
            spx(arr, 9, 4, wt_lit)
            spx(arr, 10, 4, wt_hi)
            spx(arr, 10, 5, wt_mid)

        # 2) Painted white square timber post shaft (y=5..8) + cedar collar (y=9)
        if not s:
            for y in range(5, 9):
                spx(arr, 4, y, wt_out)
                spx(arr, 5, y, wt_hi if y < 7 else wt_lit)
                spx(arr, 6, y, wt_lit)
                spx(arr, 7, y, wt_lit if y == 5 else wt_mid)
                spx(arr, 8, y, wt_mid)
                spx(arr, 9, y, wt_shd)
                spx(arr, 10, y, wt_out)
            spx(arr, 4, 9, wt_out)
            fpx(arr, 5, 9, 10, 10, wd_acc)
            spx(arr, 9, 9, wt_out)
            spx(arr, 10, 9, wt_out)

            # 3) Sturdy Hateno stone post plinth base (y=10..13) + floor drop shadow (y=14)
            spx(arr, 4, 10, st_out)
            fpx(arr, 5, 10, 10, 11, st_cap)
            spx(arr, 9, 10, st_mid)
            spx(arr, 10, 10, st_out if not e else st_drk)

            for y in (11, 12):
                spx(arr, 4, y, st_out)
                spx(arr, 5, y, st_mid if y == 11 else st_olv)
                spx(arr, 6, y, st_mid)
                spx(arr, 7, y, st_drk if y == 12 else st_olv)
                spx(arr, 8, y, st_olv if y == 11 else st_drk)
                spx(arr, 9, y, st_drk)
                spx(arr, 10, y, st_out if not e else st_drk)
            fpx(arr, 4, 13, 11, 14, st_out)
            fpx(arr, 4, 14, 12, 15, sh_d)
            spx(arr, 4, 14, sh_s)
            if not e:
                for y in range(4, 15):
                    spx(arr, 11, y, sh_d if y >= 7 else sh_s)

    if w and e and not n and not s:
        for x in range(T):
            paint_ew_col(x)
        return arr

    if n and s and not w and not e:
        for y in range(T):
            paint_ns_row(y)
        return arr

    if w:
        for x in range(0, 6):
            paint_ew_col(x)
    if e:
        for x in range(9, 16):
            paint_ew_col(x)
    if n:
        for y in range(0, 4):
            paint_ns_row(y, east_arm=e)
    if s:
        for y in range(5, 16):
            paint_ns_row(y, east_arm=e)

    paint_neat_corner_post()

    if s:
        # Blend south top rail cleanly out of the neat corner post cap
        spx(arr, 6, 4, wt_hi)
        spx(arr, 7, 4, wt_lit)
        spx(arr, 8, 4, wt_mid)

    return arr


# ===========================================================================
# Verification Gates for Terrains & 16-Mask Fences
# ===========================================================================

def verify_four_way_seams(slug: str, tiles: dict[int, np.ndarray]) -> list[str]:
    """Verify clean boundary margins when disconnected and exact alpha seam match when connected."""
    errs: list[str] = []
    for m, arr in tiles.items():
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        if not n and np.any(arr[0, :, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: N=0 but row y=0 has opaque pixels")
        if not s and np.any(arr[15, :, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: S=0 but row y=15 has opaque pixels")
        if not w and np.any(arr[:, 0, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: W=0 but col x=0 has opaque pixels")
        if not e and np.any(arr[:, 15, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: E=0 but col x=15 has opaque pixels")

    e_masks = [m for m in MASKS_16 if (m & 2)]
    w_masks = [m for m in MASKS_16 if (m & 8)]
    for ma in e_masks:
        pa = tiles[ma][:, 15, 3] > 0
        for mb in w_masks:
            pb = tiles[mb][:, 0, 3] > 0
            if not np.array_equal(pa, pb):
                errs.append(f"{slug}: E-W seam alpha mismatch m_{ma:02d}[:,15] vs m_{mb:02d}[:,0]")
                break

    s_masks = [m for m in MASKS_16 if (m & 4)]
    n_masks = [m for m in MASKS_16 if (m & 1)]
    for ma in s_masks:
        pa = tiles[ma][15, :, 3] > 0
        for mb in n_masks:
            pb = tiles[mb][0, :, 3] > 0
            if not np.array_equal(pa, pb):
                errs.append(f"{slug}: S-N seam alpha mismatch m_{ma:02d}[15,:] vs m_{mb:02d}[0,:]")
                break
    return errs


def bake_and_verify_village_terrain(
    *,
    slug: str,
    title: str,
    master_64: Image.Image,
    max_oklab_dl: float,
    max_std: float,
    max_grad: float,
    outer_kind: str,
    v_indices: tuple[int, int, int, int, int],
    seed: int,
    rim_curb: CurbRimSpec,
    allow_interior_olive: bool,
    allowed_rgb: set[tuple[int, int, int]],
    R: dict[str, list[Color]],
) -> dict[str, Any]:
    MASTERS_DIR.mkdir(parents=True, exist_ok=True)
    rdir = TERRAIN_DIR / slug
    rdir.mkdir(parents=True, exist_ok=True)
    for old in rdir.glob("*.png"):
        old.unlink()

    master_path = MASTERS_DIR / f"{slug}_master64.png"
    master_64.save(master_path)

    # 1. Verify 64x64 shared-seam master (is_liquid=False, 16/16 distinct, low-contrast dL/adj_dL)
    seam_rep = verify_shared_seam_64(
        master_path,
        allowed_rgb,
        is_liquid=False,
        max_oklab_dl=max_oklab_dl,
        max_adj_dl=3.2,
    )
    if not seam_rep.ok:
        raise AssertionError(f"{slug}_master64 failed verify_shared_seam_64: {seam_rep.errors}")
    if seam_rep.distinct_subcells != 16:
        raise AssertionError(
            f"{slug}_master64 expected 16 distinct subcells, got {seam_rep.distinct_subcells}"
        )

    # 2. Verify std, grad & Oklab L parity across ALL 16 subcells b00..b15
    m_arr = np.asarray(master_64)
    b_stds: list[float] = []
    b_grads: list[float] = []
    b_lumas: list[float] = []
    for j in range(16):
        tx, ty = j % 4, j // 4
        sub = m_arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16]
        s_std, _s_rng, s_grad = array_contrast_metrics(sub)
        if s_std > max_std or s_grad > max_grad:
            raise AssertionError(
                f"{slug} subcell b{j:02d} exceeded contrast budget: "
                f"std={s_std:.2f} (max {max_std}), grad={s_grad:.2f} (max {max_grad})"
            )
        b_stds.append(s_std)
        b_grads.append(s_grad)
        b_lumas.append(tile_mean_oklab_l_arr(sub))

    max_b_dl = max(abs(bl - b_lumas[0]) for bl in b_lumas[1:])
    if max_b_dl > 1.6:
        raise AssertionError(f"{slug} b01..b15 Oklab L drifted from b00 by {max_b_dl:.2f} > 1.6")

    # 3. Synthesize 47 canonical curb/bevel blob masks (ZERO green grass halo!)
    cells, bodies = synthesize_curb_47(master_64, rim=rim_curb, seed=seed)
    for m in CANON_47:
        cells[m].save(rdir / f"m_{m:03d}.png")
    for vi, sub_idx in enumerate(v_indices):
        bodies[sub_idx].save(rdir / f"v_{vi}.png")

    out_arr = make_outer_tex(outer_kind)
    Image.fromarray(out_arr, "RGBA").save(rdir / "outer.png")

    # 4. Verify EVERY single PNG with verify_sprite + verify_terrain_pack_dir
    for png_p in [master_path, *sorted(rdir.glob("*.png"))]:
        rep = verify_sprite(png_p, allowed_rgb, forbid_pure_black=True)
        if not rep.ok:
            raise AssertionError(f"{slug}/{png_p.name} failed verify_sprite: {rep.errors}")
        if rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise AssertionError(f"{slug}/{png_p.name} had palette/alpha/#000000 violations")

    ok, pack_metrics, errs = verify_terrain_pack_dir(rdir, kind="biome", palette_path=PALETTE_PATH)
    if not ok:
        raise AssertionError(f"{slug} failed verify_terrain_pack_dir: {errs}")
    assert pack_metrics["tiles"] == 53

    # 5. Strictly forbid green grass halo pixels across master + all 53 output tiles
    assert_no_green_grass_halo(
        slug,
        rdir,
        master_path,
        R,
        allow_interior_olive=allow_interior_olive,
    )

    m255_std, _m255_rng, m255_grad = tile_contrast_metrics(rdir / "m_255.png")
    b_max_std = max(b_stds)
    b_max_grad = max(b_grads)
    metrics_str = (
        f"pv=0 av=0 #000=0 grass=0 | distinct={seam_rep.distinct_subcells}/16 "
        f"seam={seam_rep.subcell_seam_ratio:.2f} b00_dL={seam_rep.b00_body_l_diff:.2f} "
        f"dL_span={seam_rep.oklab_dl_span:.1f}<={max_oklab_dl:.0f} adj_dL={seam_rep.adj_oklab_dl:.2f}<=3.2 | "
        f"m_255(std={m255_std:.2f}, grad={m255_grad:.2f}) "
        f"b00..15 max(std={b_max_std:.2f}, grad={b_max_grad:.2f})"
    )
    print(f"[TERRAIN PASS] {slug:22s} | {metrics_str}")

    return {
        "slug": slug,
        "title": title,
        "master_64": master_64,
        "cells": cells,
        "bodies": bodies,
        "metrics_str": metrics_str,
    }


def bake_and_verify_village_fence(
    *,
    slug: str,
    title: str,
    builder: Callable[[int, dict[str, list[Color]]], np.ndarray],
    allowed_rgb: set[tuple[int, int, int]],
    R: dict[str, list[Color]],
) -> dict[str, Any]:
    fdir = FENCES_DIR / slug
    fdir.mkdir(parents=True, exist_ok=True)
    for old in fdir.glob("*.png"):
        old.unlink()

    tiles_arr: dict[int, np.ndarray] = {}
    tiles_im: dict[int, Image.Image] = {}
    unique_cols: set[tuple[int, int, int]] = set()

    for m in MASKS_16:
        arr = builder(m, R)
        tiles_arr[m] = arr
        im = Image.fromarray(arr, "RGBA")
        tiles_im[m] = im
        out_p = fdir / f"m_{m:02d}.png"
        im.save(out_p)

        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise AssertionError(f"{slug}/m_{m:02d}.png failed verify_sprite: {rep.errors}")

        opaque_rgb = arr[arr[:, :, 3] == 255][:, :3]
        for r, g, b in opaque_rgb:
            unique_cols.add((int(r), int(g), int(b)))

    seam_errs = verify_four_way_seams(slug, tiles_arr)
    if seam_errs:
        raise AssertionError(f"{slug} failed verify_four_way_seams: {seam_errs}")

    ok, pack_metrics, errs = verify_terrain_pack_dir(fdir, kind="fence", palette_path=PALETTE_PATH)
    if not ok:
        raise AssertionError(f"{slug} failed verify_terrain_pack_dir: {errs}")
    assert pack_metrics["tiles"] == 16

    m10_rep = verify_sprite(fdir / "m_10.png", allowed_rgb, forbid_pure_black=True)
    m15_rep = verify_sprite(fdir / "m_15.png", allowed_rgb, forbid_pure_black=True)
    metrics_str = (
        f"16/16 masks PASS | pv=0 av=0 #000=0 | 4-way E-W & S-N seams=0 errs | "
        f"unique_colors={len(unique_cols)} (m_10={m10_rep.unique_colors}, m_15={m15_rep.unique_colors})"
    )
    print(f"[FENCE PASS]   {slug:22s} | {metrics_str}")

    return {
        "slug": slug,
        "title": title,
        "tiles": tiles_im,
        "metrics_str": metrics_str,
    }


# ===========================================================================
# Dual-Context 3x Zoomed QA Sheet Renderer (4 Terrains + 2 Fence Loops + Hero)
# ===========================================================================

def _load_rpg_actors(charset_png: Path) -> tuple[Image.Image, Image.Image]:
    sheet = Image.open(charset_png).convert("RGBA")
    actor_a = sheet.crop((24, 64, 48, 96))
    actor_b = sheet.crop((96, 64, 120, 96))
    return actor_a, actor_b


def _make_pale_stone_interior_bg(R: dict[str, list[Color]]) -> Image.Image:
    """Calm 16x16 neutral interior/courtyard stone context tile (zero green) for halo check."""
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    arr[:, :] = R["pavement"][4]  # #948e98 (L=65.5)
    for tx, ty in ((2, 3), (10, 6), (5, 12), (13, 14)):
        arr[ty, tx] = R["pavement"][3]
        arr[ty, (tx + 1) % T] = R["pavement"][3]
    for tx, ty in ((7, 2), (14, 9), (3, 14)):
        arr[ty, tx] = R["pavement"][5]
    return Image.fromarray(arr, "RGBA")


def _render_terrain_test_scene(
    cells: dict[int, Image.Image],
    bodies_16: list[Image.Image],
    bg_16: Image.Image,
    actor_a: Image.Image,
    actor_b: Image.Image,
) -> Image.Image:
    """Render a 13x6 1x scene: 5x4 wide room/plaza + 2-tile road/corridor + L-bend + 1x1 + 24x32 Heroes."""
    w, h = 13, 6
    grid = [[False] * w for _ in range(h)]

    for y in range(1, 5):
        for x in range(1, 6):
            grid[y][x] = True
    for y in (2, 3):
        for x in (6, 7):
            grid[y][x] = True
    for y in range(0, 5):
        for x in (8, 9):
            grid[y][x] = True
    for y in (3, 4):
        for x in (10, 11):
            grid[y][x] = True
    grid[1][11] = True

    im = Image.new("RGBA", (w * T, h * T))
    for y in range(h):
        for x in range(w):
            im.paste(bg_16, (x * T, y * T))
            if not grid[y][x]:
                continue
            m = 0
            for name, (dx, dy) in (
                ("N", (0, -1)),
                ("E", (1, 0)),
                ("S", (0, 1)),
                ("W", (-1, 0)),
                ("NE", (1, -1)),
                ("SE", (1, 1)),
                ("SW", (-1, 1)),
                ("NW", (-1, -1)),
            ):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h):
                    if ny < 0 and x in (8, 9):
                        m |= DIRS[name]
                elif grid[ny][nx]:
                    m |= DIRS[name]
            cm = canon_mask(m)
            tile = bodies_16[(y % 4) * 4 + (x % 4)] if cm == 255 else cells[cm]
            im.alpha_composite(tile, (x * T, y * T))

    im.alpha_composite(actor_a, (3 * T - 4, 2 * T - 8))
    im.alpha_composite(actor_b, (8 * T + 4, 2 * T - 4))
    return im


def _render_fence_loop_scene(
    fence_tiles: dict[int, Image.Image],
    ground_bodies: list[Image.Image],
    path_cells: dict[int, Image.Image],
    path_bodies: list[Image.Image],
    actor_a: Image.Image,
    actor_b: Image.Image,
) -> Image.Image:
    """Render a 13x6 courtyard loop exercising connected rectangular enclosure, T/cross joints, gates & m_00 post."""
    w, h = 13, 6
    im = Image.new("RGBA", (w * T, h * T))

    # Ground base + central village path through south gate
    path_grid = [[False] * w for _ in range(h)]
    for y in range(2, 6):
        for x in (3, 4):
            path_grid[y][x] = True

    for y in range(h):
        for x in range(w):
            g_tile = ground_bodies[(y % 4) * 4 + (x % 4)]
            im.paste(g_tile, (x * T, y * T))
            if path_grid[y][x]:
                m = 0
                for name, (dx, dy) in (
                    ("N", (0, -1)), ("E", (1, 0)), ("S", (0, 1)), ("W", (-1, 0)),
                    ("NE", (1, -1)), ("SE", (1, 1)), ("SW", (-1, 1)), ("NW", (-1, -1)),
                ):
                    nx, ny = x + dx, y + dy
                    if ny >= h or (0 <= nx < w and 0 <= ny < h and path_grid[ny][nx]):
                        m |= DIRS[name]
                cm = canon_mask(m)
                ptile = path_bodies[(y % 4) * 4 + (x % 4)] if cm == 255 else path_cells[cm]
                im.alpha_composite(ptile, (x * T, y * T))

    # Fence occupancy grid exercising closed loop, south gate opening, internal divider + 4-way cross + isolated post
    fgrid = [[False] * w for _ in range(h)]
    # Outer courtyard loop x=1..9, y=1..4 with south gate gap at (3, 4) & (4, 4)
    for x in range(1, 10):
        fgrid[1][x] = True
        if x not in (3, 4):
            fgrid[4][x] = True
    for y in range(1, 5):
        fgrid[y][1] = True
        fgrid[y][9] = True
    # Internal N-S divider at x=6 (y=1..4 -> T-junctions m_14, m_11) + E-W cross-arm at y=2 (x=5..10 -> cross m_15!)
    for y in range(1, 5):
        fgrid[y][6] = True
    for x in (5, 7, 8, 10):
        fgrid[2][x] = True
    # Isolated pillar m_00 at (11, 1) and short N-S stub (11, 3..4 -> m_04, m_01)
    fgrid[1][11] = True
    fgrid[3][11] = True
    fgrid[4][11] = True

    for y in range(h):
        for x in range(w):
            if not fgrid[y][x]:
                continue
            fm = 0
            if y - 1 >= 0 and fgrid[y - 1][x]:
                fm |= 1
            if x + 1 < w and fgrid[y][x + 1]:
                fm |= 2
            if y + 1 < h and fgrid[y + 1][x]:
                fm |= 4
            if x - 1 >= 0 and fgrid[y][x - 1]:
                fm |= 8
            im.alpha_composite(fence_tiles[fm], (x * T, y * T))

    # Stamp 24x32 Heroes walking through courtyard gate & beside inner garden fence
    im.alpha_composite(actor_a, (3 * T + 4, 3 * T - 6))
    im.alpha_composite(actor_b, (7 * T + 4, 3 * T - 10))
    return im


def _render_16_mask_atlas_3x(fence_tiles: dict[int, Image.Image], scale: int = 3) -> Image.Image:
    """Render all 16 masks m_00..m_15 at 3x in a neat 4x4 labeled inspection panel."""
    cell_px = T * scale
    step_x = cell_px + 10
    step_y = cell_px + 18
    pw = 4 * step_x + 6
    ph = 4 * step_y + 4
    panel = Image.new("RGBA", (pw, ph), (32, 36, 48, 255))
    draw = ImageDraw.Draw(panel)
    for m in range(16):
        gx, gy = m % 4, m // 4
        ox = 6 + gx * step_x
        oy = 2 + gy * step_y
        draw.text((ox + 2, oy), f"m_{m:02d}", fill=(195, 206, 226, 255))
        # Subtle 2-tone slate tile box so binary alpha & drop shadow read crisply
        draw.rectangle([ox - 1, oy + 12, ox + cell_px, oy + 13 + cell_px], fill=(56, 62, 78, 255), outline=(86, 96, 120, 255))
        up = fence_tiles[m].resize((cell_px, cell_px), Image.Resampling.NEAREST)
        panel.alpha_composite(up, (ox, oy + 13))
    return panel


def render_w3_b4_qa_sheet_3x(
    terrain_results: list[dict[str, Any]],
    fence_results: list[dict[str, Any]],
    R: dict[str, list[Color]],
    out_png: Path,
) -> Path:
    scale = 3
    actor_a, actor_b = _load_rpg_actors(CHARSET_PATH)
    grass_bg_16 = Image.fromarray(make_outer_tex("grass_lawn"), "RGBA")
    stone_bg_16 = _make_pale_stone_interior_bg(R)

    by_slug = {item["slug"]: item for item in terrain_results}
    grass_bodies = [grass_bg_16] * 16

    row_cards: list[Image.Image] = []
    pad = 12
    head_h = 44

    # 1) 4 Terrain Dual-Context Rows
    for item in terrain_results:
        slug = item["slug"]
        title = item["title"]
        metrics_str = item["metrics_str"]
        cells = item["cells"]
        bodies = item["bodies"]
        master_64 = item["master_64"]

        scene_a = _render_terrain_test_scene(cells, bodies, grass_bg_16, actor_a, actor_b)
        scene_b = _render_terrain_test_scene(cells, bodies, stone_bg_16, actor_a, actor_b)

        up_a = scene_a.resize((scene_a.width * scale, scene_a.height * scale), Image.Resampling.NEAREST)
        up_b = scene_b.resize((scene_b.width * scale, scene_b.height * scale), Image.Resampling.NEAREST)
        up_m64 = master_64.resize((64 * scale, 64 * scale), Image.Resampling.NEAREST)

        key_blobs = [("m_000", cells[0]), ("m_014(N)", cells[14]), ("m_255", cells[255])]
        side_w = up_m64.width + 16 + 62
        row_w = pad + up_a.width + pad + up_b.width + pad + side_w + pad
        row_h = head_h + max(up_a.height, up_m64.height + 18) + pad

        rcard = Image.new("RGBA", (row_w, row_h), (24, 27, 36, 255))
        draw = ImageDraw.Draw(rcard)
        draw.rectangle([0, 0, row_w - 1, row_h - 1], outline=(62, 70, 90, 255))
        draw.text(
            (pad, 6),
            f"[TERRAIN] {slug} - {title}  (3x Dual-Context: Village Grass vs Pale Stone/Interior + 24x32 Hero)",
            fill=(238, 243, 252, 255),
        )
        draw.text((pad, 23), metrics_str, fill=(164, 218, 238, 255))

        x_cur = pad
        rcard.paste(up_a, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + up_a.width, head_h + up_a.height], outline=(78, 86, 108, 255))
        draw.text((x_cur + 4, head_h + 3), "Ctx A: Village Grass Bg", fill=(242, 248, 240, 255))

        x_cur += up_a.width + pad
        rcard.paste(up_b, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + up_b.width, head_h + up_b.height], outline=(78, 86, 108, 255))
        draw.text((x_cur + 4, head_h + 3), "Ctx B: Pale Stone/Interior Bg (0 Halo!)", fill=(28, 30, 42, 255))

        x_cur += up_b.width + pad
        draw.text((x_cur, head_h - 14), "64x64 Master (3x):", fill=(210, 218, 235, 255))
        rcard.paste(up_m64, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + up_m64.width, head_h + up_m64.height], outline=(92, 102, 128, 255))

        bx = x_cur + up_m64.width + 12
        for idx_b, (blbl, bim) in enumerate(key_blobs):
            by = head_h + idx_b * 66
            b_up = bim.resize((16 * scale, 16 * scale), Image.Resampling.NEAREST)
            draw.text((bx, by), blbl, fill=(195, 205, 225, 255))
            rcard.paste(b_up, (bx, by + 13))
            draw.rectangle([bx - 1, by + 12, bx + 48, by + 13 + 48], outline=(78, 86, 108, 255))

        row_cards.append(rcard)

    # 2) 2 Fence Dual-Context Courtyard Loop + 16-Mask Atlas Rows
    cobble = by_slug["village-cobble-road"]
    sand = by_slug["coastal-sand-beach"]
    tatami = by_slug["tatami-floor"]

    for idx_f, fitem in enumerate(fence_results):
        fslug = fitem["slug"]
        ftitle = fitem["title"]
        fmetrics = fitem["metrics_str"]
        ftiles = fitem["tiles"]

        # Context A: Outdoor village grass courtyard + village-cobble-road gate path
        fscene_a = _render_fence_loop_scene(
            ftiles, grass_bodies, cobble["cells"], cobble["bodies"], actor_a, actor_b
        )
        # Context B: Tatami courtyard (for Kakariko bamboo) or Coastal Sand courtyard (for Hateno/Lurelin picket wall)
        alt_ground = tatami["bodies"] if idx_f == 0 else sand["bodies"]
        alt_lbl = "Ctx B: Kakariko Tatami/Cobble Courtyard" if idx_f == 0 else "Ctx B: Coastal Sand/Cobble Courtyard"
        fscene_b = _render_fence_loop_scene(
            ftiles, alt_ground, cobble["cells"], cobble["bodies"], actor_a, actor_b
        )

        fup_a = fscene_a.resize((fscene_a.width * scale, fscene_a.height * scale), Image.Resampling.NEAREST)
        fup_b = fscene_b.resize((fscene_b.width * scale, fscene_b.height * scale), Image.Resampling.NEAREST)
        atlas_3x = _render_16_mask_atlas_3x(ftiles, scale=scale)

        row_w = pad + fup_a.width + pad + fup_b.width + pad + atlas_3x.width + pad
        row_h = head_h + max(fup_a.height, atlas_3x.height) + pad

        rcard = Image.new("RGBA", (row_w, row_h), (24, 27, 36, 255))
        draw = ImageDraw.Draw(rcard)
        draw.rectangle([0, 0, row_w - 1, row_h - 1], outline=(62, 70, 90, 255))
        draw.text(
            (pad, 6),
            f"[16-MASK FENCE] {fslug} - {ftitle}  (3x Connected Loops + Gates + Cross/T + 24x32 Hero)",
            fill=(248, 238, 210, 255),
        )
        draw.text((pad, 23), fmetrics, fill=(172, 232, 198, 255))

        x_cur = pad
        rcard.paste(fup_a, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + fup_a.width, head_h + fup_a.height], outline=(78, 86, 108, 255))
        draw.text((x_cur + 4, head_h + 3), "Ctx A: Village Grass + Cobble Gate", fill=(242, 248, 240, 255))

        x_cur += fup_a.width + pad
        rcard.paste(fup_b, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + fup_b.width, head_h + fup_b.height], outline=(78, 86, 108, 255))
        draw.text((x_cur + 4, head_h + 3), alt_lbl, fill=(28, 30, 42, 255))

        x_cur += fup_b.width + pad
        rcard.paste(atlas_3x, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + atlas_3x.width, head_h + atlas_3x.height], outline=(92, 102, 128, 255))

        row_cards.append(rcard)

    banner_h = 46
    gap = 10
    total_w = max(c.width for c in row_cards) + 20
    total_h = banner_h + sum(c.height for c in row_cards) + gap * (len(row_cards) + 1)

    sheet = Image.new("RGBA", (total_w, total_h), (16, 18, 26, 255))
    sdraw = ImageDraw.Draw(sheet)
    sdraw.text(
        (12, 8),
        "Wild-Frontier Wave 3 Batch 4 - 4 Village/Interior 64x64 Shared-Seam Terrains + 2 16-Mask Village Fences (3x QA)",
        fill=(245, 248, 255, 255),
    )
    sdraw.text(
        (12, 26),
        "100% fable-city.json locked (pv=0, av=0, #000000=0px, ZERO green grass halo) | synthesize_curb_47 + 4-Way Fence Loops + 24x32 Heroes",
        fill=(172, 224, 198, 255),
    )

    y_off = banner_h + gap
    for c in row_cards:
        sheet.paste(c, (10, y_off))
        y_off += c.height + gap

    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)
    return out_png


# ===========================================================================
# Main Entry Point
# ===========================================================================

def main() -> int:
    R = load_ramps()
    allowed_rgb = load_palette(PALETTE_PATH)

    terrain_specs: list[dict[str, Any]] = [
        {
            "slug": "village-cobble-road",
            "title": "Warm Hateno/Kakariko Rounded Village Cobblestone Street",
            "master_64": build_village_cobble_road_master(R),
            "max_oklab_dl": 20.0,
            "max_std": 12.5,
            "max_grad": 10.5,
            "outer_kind": "badlands_dust",
            "v_indices": (0, 1, 4, 8, 13),
            "seed": 809,
            "allow_interior_olive": False,
            "rim_curb": CurbRimSpec(
                lip_light=R["stone"][4],      # #aa9a94 warm Hateno stone curb chamfer
                lip_mid=R["lane"][2],         # #85808d dressed village cobble curb
                lip_dark=R["pavement"][2],    # #5a546c calm grounded curb edge shadow
                inner_shade=R["lane"][0],     # #6f6a7c cobble curb joint tick
            ),
        },
        {
            "slug": "coastal-sand-beach",
            "title": "Warm Sun-Bleached Lurelin Beach Sand, Wind Ripples & Shell Flecks",
            "master_64": build_coastal_sand_beach_master(R),
            "max_oklab_dl": 20.0,
            "max_std": 12.5,
            "max_grad": 10.5,
            "outer_kind": "desert_sand",
            "v_indices": (0, 2, 5, 9, 14),
            "seed": 821,
            "allow_interior_olive": False,
            "rim_curb": CurbRimSpec(
                lip_light=R["cream"][5],      # #f2e8c4 sun-bleached sand bank crest
                lip_mid=R["cream"][3],        # #cdbd92 compacted warm beach sand bevel
                lip_dark=R["cream"][2],       # #ab9a78 calm wet-sand edge trim
                inner_shade=R["kinari"][3],   # #d6c4b4 subtle coral-sand dimple
            ),
        },
        {
            "slug": "village-wood-floor",
            "title": "Cozy Hateno/Lurelin Staggered 8px Warm Oak Plank Floorboards",
            "master_64": build_village_wood_floor_master(R),
            "max_oklab_dl": 18.0,
            "max_std": 12.5,
            "max_grad": 10.5,
            "outer_kind": "badlands_dust",
            "v_indices": (0, 1, 3, 7, 11),
            "seed": 829,
            "allow_interior_olive": False,
            "rim_curb": CurbRimSpec(
                lip_light=R["wood"][5],       # #9b6f44 planed oak threshold top chamfer
                lip_mid=R["darkwood"][5],     # #744e3c fitted warm oak threshold trim
                lip_dark=R["darkwood"][2],    # #331e22 recessed floorboard skirting shadow
                inner_shade=R["darkwood"][3], # #462a28 mitered oak threshold joint
            ),
        },
        {
            "slug": "tatami-floor",
            "title": "Kakariko Woven Straw Tatami Mats & Muted Olive-Slate Cloth Seams",
            "master_64": build_tatami_floor_master(R),
            "max_oklab_dl": 20.0,
            "max_std": 12.5,
            "max_grad": 10.5,
            "outer_kind": "desert_sand",
            "v_indices": (0, 2, 6, 10, 15),
            "seed": 839,
            "allow_interior_olive": True,
            "rim_curb": CurbRimSpec(
                lip_light=R["cream"][3],      # #cdbd92 woven straw mat edge fold
                lip_mid=R["flagstone"][4],    # #9c9a82 muted olive-taupe cloth threshold
                lip_dark=R["flagstone"][2],   # #605f52 calm olive-slate tatami frame edge
                inner_shade=R["tile"][4],     # #7088a0 slate brocade stitch tick
            ),
        },
    ]

    fence_specs: list[dict[str, Any]] = [
        {
            "slug": "bamboo-village-fence",
            "title": "Kakariko Tied Golden-Green Bamboo Stalks & Rope-Lashed Crossbars",
            "builder": draw_bamboo_village_fence,
        },
        {
            "slug": "white-picket-stone-wall",
            "title": "Hateno Low Fieldstone-Base & Painted-Timber Village Garden Fence",
            "builder": draw_white_picket_stone_wall,
        },
    ]

    terrain_results: list[dict[str, Any]] = []
    for sp in terrain_specs:
        terrain_results.append(
            bake_and_verify_village_terrain(
                **sp,
                allowed_rgb=allowed_rgb,
                R=R,
            )
        )

    fence_results: list[dict[str, Any]] = []
    for fsp in fence_specs:
        fence_results.append(
            bake_and_verify_village_fence(
                **fsp,
                allowed_rgb=allowed_rgb,
                R=R,
            )
        )

    qa_out = render_w3_b4_qa_sheet_3x(terrain_results, fence_results, R, QA_SHEET_OUT)
    print(f"[QA SHEET]     {qa_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
