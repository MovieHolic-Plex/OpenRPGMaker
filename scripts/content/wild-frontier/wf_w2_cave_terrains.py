#!/usr/bin/env python3
"""Wild-Frontier Wave 2 — Batch 3: 5 Cave & Underground 64x64 Shared-Seam Masters + 47-Blob Autotiles.

Genuine `object-gen-v2` Carbon 4 Medium pixel craft locked 100% to `fable-city.json`
(`pv=0, av=0, #000000=0px`, binary alpha 0|255, ZERO green grass halo pixels):

  1. `limestone-cave-floor`: cool-warm cavern flagstone / packed limestone floor
     (`tarmac`/`lane` + subtle warm `flagstone`/`stone` calcite-tinted slabs, `synthesize_curb_47`).
  2. `volcanic-cave-floor`: dark charcoal basalt polygonal volcanic cave floor
     (`tarmac`/`kuro` 120-degree hexagonal/pentagonal basalt columns with faint warm ash seams,
     `synthesize_curb_47`).
  3. `lava-flow`: molten subterranean lava river (`synthesize_basin_47` with dark volcanic
     basalt 3/4 north rim + cracked dark obsidian crust rafts floating over glowing
     crimson-orange-amber magma fissures; `is_liquid=True`).
  4. `ice-cavern-floor`: smooth pale frost-blue cavern ice sheet with subtle diagonal
     specular cracks & packed snow seams (`coolwhite`/`tile`/`glass`/`blue` calm low-contrast
     range, `synthesize_curb_47`).
  5. `mine-stone-floor`: packed earthy-brown tunnel floor with scattered smooth taupe
     gravel pebbles and faint timber-dust streaks (`earth`/`cream`/`stone`/`cedar` calm
     low-contrast range, `synthesize_curb_47`).

Outputs:
  - Masters:  `tiledata/wild-frontier/masters64/<slug>_master64.png`
  - Blobs:    `tiledata/wild-frontier/terrain/<slug>/m_000.png..m_255.png` (+ `v_0..v_4.png`, `outer.png`)
  - QA Sheet: `w2_b3_cave_terrains_3x.png` (dual-context 3x zoomed rooms + 2-tile corridors + L-bends + 24x32 actors)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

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
    BasinRimSpec,
    Color,
    CurbRimSpec,
    canon_mask,
    synthesize_basin_47,
    synthesize_curb_47,
    verify_shared_seam_64,
)
from objectgen_v2.terrain_packs import (  # noqa: E402
    make_outer_tex,
    tile_contrast_metrics,
    verify_terrain_pack_dir,
)

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"

TILEDATA_WF = WORKSPACE / "tiledata" / "wild-frontier"
MASTERS_DIR = TILEDATA_WF / "masters64"
TERRAIN_DIR = TILEDATA_WF / "terrain"

QA_SHEET_OUT = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w2_vqa/w2_b3_cave_terrains_3x.png"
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


def _set_px(arr: np.ndarray, x: int, y: int, col: Color) -> None:
    if 0 <= x < T and 0 <= y < T:
        arr[y, x] = col


def _draw_line(
    arr: np.ndarray,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    col: Color,
) -> list[tuple[int, int]]:
    """Draw a discrete pixel line from (x0, y0) to (x1, y1) and return plotted coords."""
    pts: list[tuple[int, int]] = []
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = int(round(x0 + (x1 - x0) * (s / steps)))
        y = int(round(y0 + (y1 - y0) * (s / steps)))
        if 0 <= x < T and 0 <= y < T:
            arr[y, x] = col
            if not pts or pts[-1] != (x, y):
                pts.append((x, y))
    return pts


def _dist_seg(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    c1 = vx * wx + vy * wy
    if c1 <= 0.0:
        return math.hypot(px - ax, py - ay)
    c2 = vx * vx + vy * vy
    if c2 <= c1:
        return math.hypot(px - bx, py - by)
    t = c1 / c2
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def _dist_polyline(px: float, py: float, pts: list[tuple[float, float]]) -> float:
    best = 999.0
    for i in range(len(pts) - 1):
        d = _dist_seg(px, py, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
        if d < best:
            best = d
    return best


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
    """Pack 16 16x16 subcells into a 64x64 master enforcing exact shared-seam outer collar."""
    assert len(subcells) == 16
    b00 = subcells[0]
    master = np.zeros((64, 64, 4), dtype=np.uint8)
    for j in range(16):
        cell = subcells[j].copy()
        if j > 0:
            # Lock 2px outer collar to b00 so cross-cell transitions have 0 border mismatch & 0 cliff
            cell[0:2, :] = b00[0:2, :]
            cell[14:16, :] = b00[14:16, :]
            cell[:, 0:2] = b00[:, 0:2]
            cell[:, 14:16] = b00[:, 14:16]
        tx, ty = j % 4, j // 4
        master[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16] = cell
    return Image.fromarray(master, "RGBA")


def assert_zero_green_pixels(folder: Path, master_path: Path, R: dict[str, list[Color]]) -> None:
    """Strictly forbid green/foliage/lawn/moss/midori pixels on cave & underground autotiles."""
    green_rgbs = {
        c[:3]
        for rname in ("lawn", "green", "foliage", "moss", "midori")
        for c in R[rname]
    }
    paths = [master_path, *sorted(folder.glob("*.png"))]
    for p in paths:
        im = Image.open(p).convert("RGBA")
        raw = im.tobytes()
        for i in range(0, len(raw), 4):
            if raw[i + 3] == 0:
                continue
            rgb = (raw[i], raw[i + 1], raw[i + 2])
            if rgb in green_rgbs:
                raise AssertionError(f"{p.name} contains forbidden green pixel {rgb}!")


# ===========================================================================
# 1. LIMESTONE-CAVE-FLOOR — Cool-Warm Cavern Flagstone / Packed Limestone
# ===========================================================================

def build_limestone_cave_floor_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam cool-warm cavern flagstone / packed limestone floor.

    - Palette window (`tarmac[5]` + `lane[0..4]` + warm calcite `flagstone[3]`/`stone[3]`):
      Oklab L span = 49.3 .. 66.3 (17.0 <= 20.0), calm cavern readability.
    - Beodeul 2-course (~8px tall) hand-dressed irregular cavern limestone flagstones with
      stepped/chamfered joints crossing borders at `y in {4, 12}` and `x in {5, 11}`, worn
      bridged mortar gaps, and tiny karst drip-pebbles.
    """
    c_pocket = R["tarmac"][5]     # #615f6e (L=49.3, Y=97)  deep karst crevice junction
    c_seam   = R["lane"][0]       # #6f6a7c (L=53.5, Y=110) worn limestone joint groove
    c_cool_a = R["lane"][1]       # #7c7786 (L=57.9, Y=122) cool packed limestone slab A
    c_warm_a = R["pavement"][3]   # #767084 (L=55.8, Y=116) cool-taupe cavern limestone
    c_cool_b = R["lane"][2]       # #85808d (L=60.9, Y=131) cool-neutral cavern slab B
    c_warm_b = R["concrete"][3]   # #908a94 (L=64.2, Y=141) warm-neutral calcite limestone
    c_warm_c = R["stone"][3]      # #928484 (L=62.6, Y=136) subtle warm mineral limestone
    c_bevel  = R["lane"][3]       # #8d8894 (L=63.5, Y=139) upper-left worn stone chamfer
    c_glint  = R["lane"][4]       # #969199 (L=66.3, Y=147) subtle calcite mineral highlight

    # Per-subcell course step configs:
    # (y_top_mid_step, y_bot_mid_step, mid_joint_x_top, mid_joint_x_bot, split_x2, pebble_xy)
    configs: list[tuple[int, int, int, int, int | None, tuple[int, int]]] = [
        (4, 12, 9,  9,  None, (4, 8)),    # b00: clean calm staggered cavern limestone slabs
        (5, 12, 8,  9,  None, (11, 8)),   # b01: gentle downward bedding step + warm slab
        (4, 11, 10, 10, None, (5, 7)),    # b02: gentle upward lower course step
        (4, 12, 6,  7,  12,   (9, 8)),    # b03: twin fitted middle flagstones
        (3, 12, 9,  8,  None, (4, 9)),    # b04: arched upper bedding plane
        (4, 13, 7,  8,  None, (11, 7)),   # b05: deep middle cavern slab
        (5, 11, 10, 9,  None, (5, 8)),    # b06: tapered keystone cavern slab
        (4, 12, 5,  6,  11,   (8, 8)),    # b07: 3-stone fitted limestone course
        (4, 12, 11, 10, None, (6, 7)),    # b08: wide left limestone slab
        (5, 12, 7,  7,  None, (10, 9)),   # b09: stepped joint with calcite pebble
        (4, 11, 8,  9,  None, (4, 7)),    # b10: oblique middle cleavage
        (3, 12, 10, 11, 5,    (8, 7)),    # b11: twin unequal karst slabs
        (4, 13, 9,  10, None, (5, 9)),    # b12: broad cavern flagstone
        (5, 12, 6,  7,  None, (10, 8)),   # b13: offset left joint
        (4, 11, 11, 10, None, (6, 8)),    # b14: chamfered wide slab
        (4, 12, 8,  7,  12,   (4, 8)),    # b15: interlocking karst flagstones
    ]

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        yt_mid, yb_mid, jx0, jx1, split2, (px_p, py_p) = configs[j]

        # Compute horizontal bedding y(x) curves locked at y=4 (top) and y=12 (bottom) on x in {0..2, 13..15}
        y_top = [4 if (x <= 2 or x >= 13) else yt_mid for x in range(T)]
        y_bot = [12 if (x <= 2 or x >= 13) else yb_mid for x in range(T)]
        # Smooth 1px transition ramps at x=3 and x=12
        if yt_mid != 4:
            y_top[3] = 4
            y_top[12] = 4
        if yb_mid != 12:
            y_bot[3] = 12
            y_bot[12] = 12

        # Assign slab surface tone by stone unit (border-spanning slabs keep consistent tone across seam!)
        for y in range(T):
            for x in range(T):
                in_outer_collar = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
                if y < y_top[x]:
                    # Top course (wraps across top/bottom/sides -> lock slab tone across seam)
                    base = c_cool_b if x > 5 else c_cool_a
                elif y < y_bot[x]:
                    # Middle course: left/right border-wrapping slabs keep consistent cool-limestone tones,
                    # while fully enclosed center slabs (when split2 is present) or interior mineral grain
                    # carry subtle warm-calcite tones with zero collar hue cutoff!
                    jx_here = jx0 if y <= 8 else jx1
                    if split2 is not None:
                        lo_j, hi_j = min(jx_here, split2), max(jx_here, split2)
                        if lo_j < x <= hi_j:
                            base = c_warm_c if (j % 2 == 0) else c_warm_b
                        elif x > hi_j:
                            base = c_cool_b
                        else:
                            base = c_cool_a
                    else:
                        base = c_cool_b if x > jx_here else c_cool_a
                else:
                    # Bottom course (wraps across bottom/top -> matches top course seam tones)
                    base = c_cool_a if x > 11 else c_cool_b
                arr[y, x] = base

                # Subtle 2px horizontal mineral bedding grain inside stone face
                if not in_outer_collar:
                    hv = h2(x // 2, y, 101 + j * 19)
                    if hv < 30:
                        arr[y, x] = c_warm_a if base == c_cool_a else c_cool_a
                    elif hv > 224:
                        arr[y, x] = c_warm_b if (j + y) % 2 == 0 else c_warm_c

        # Draw horizontal bedding seams (with occasional worn limestone bridge so seams feel packed/natural)
        for x in range(T):
            yt = y_top[x]
            yb = y_bot[x]
            # Worn packed bridge gap on 2 pixels inside interior so grooves aren't mechanical wires
            if not (4 <= x <= 11 and x == 7 + (j % 3)):
                arr[yt, x] = c_seam
                if yt + 1 < T and 2 <= x <= 13:
                    arr[yt + 1, x] = c_bevel if (x % 3 != 0) else c_cool_b
            if not (4 <= x <= 11 and x == 6 + ((j * 2) % 4)):
                arr[yb, x] = c_seam
                if yb + 1 < T and 2 <= x <= 13:
                    arr[yb + 1, x] = c_bevel if ((x + 1) % 3 != 0) else c_cool_b

        # Top vertical joint entering from (5, 0) down to y_top[5]
        for y in range(0, y_top[5] + 1):
            arr[y, 5] = c_seam
            if 1 <= y < y_top[5]:
                arr[y, 6] = c_bevel
        arr[y_top[5], 5] = c_pocket  # 1px karst T-junction pocket

        # Bottom vertical joint from y_bot[11] down to (11, 15)
        for y in range(y_bot[11], T):
            arr[y, 11] = c_seam
            if y > y_bot[11] and y <= 14:
                arr[y, 12] = c_bevel
        arr[y_bot[11], 11] = c_pocket

        # Middle course vertical/angled joint(s) strictly inside 3..13
        _draw_line(arr, jx0, y_top[jx0], jx1, y_bot[jx1], c_seam)
        for y in range(y_top[jx0] + 1, y_bot[jx1]):
            xh = jx0 if y <= 8 else jx1
            if xh + 1 <= 13:
                arr[y, xh + 1] = c_bevel
        arr[y_top[jx0], jx0] = c_pocket
        arr[y_bot[jx1], jx1] = c_pocket

        if split2 is not None:
            _draw_line(arr, split2, y_top[split2], split2, y_bot[split2], c_seam)
            for y in range(y_top[split2] + 1, y_bot[split2]):
                if split2 + 1 <= 13:
                    arr[y, split2 + 1] = c_bevel
            arr[y_top[split2], split2] = c_pocket

        # Packed karst pebble / calcite nodule (2x2 soft low-contrast detail inside 3..12 x 3..12)
        if 3 <= px_p <= 11 and 3 <= py_p <= 11:
            arr[py_p, px_p] = c_glint if (j % 2 == 0) else c_bevel
            arr[py_p, px_p + 1] = c_warm_b
            arr[py_p + 1, px_p] = c_cool_a
            arr[py_p + 1, px_p + 1] = c_seam

        # Ensure 16/16 byte-distinct subcells via 1px calcite micro-glint
        ux = 3 + ((j * 3) % 9)
        uy = 6 + (j % 5)
        if tuple(arr[uy, ux]) in (c_cool_b, c_warm_b, c_bevel):
            arr[uy, ux] = c_glint

        return arr

    subcells = [paint_subcell(j) for j in range(16)]
    return assemble_master_64(subcells)


# ===========================================================================
# 2. VOLCANIC-CAVE-FLOOR — Dark Charcoal Basalt Polygonal Volcanic Floor
# ===========================================================================

def build_volcanic_cave_floor_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam dark charcoal basalt polygonal volcanic cave floor.

    - Hand-crafted 120-degree Y-junction hexagonal/pentagonal columnar basalt plates
      locked across 8 shared seam anchors (`T1=(5,1)`, `T2=(13,1)`, `B1=(5,14)`, `B2=(13,14)`,
      `L1=(1,4)`, `L2=(1,12)`, `R1=(14,4)`, `R2=(14,12)`).
    - Muted dark charcoal/slate basalt range (`tarmac[0..4]`, `kuro[2..3]`, `ibushi[2]`)
      with faint warm volcanic ash dust (`soil[1]`, `cha[2]`, `stone[1]`) settled in fissures.
    - Oklab L span = 28.6 .. 45.4 (16.8 <= 20.0), zero green pixels.
    """
    c_crev   = R["tarmac"][0]  # #2a2838 (L=28.6, Y=42) deep basalt cooling fissure
    c_seam   = R["kuro"][2]    # #2f2e42 (L=31.1, Y=49) dark charcoal polygonal crack
    c_ash_dk = R["soil"][1]    # #44282a (L=31.3, Y=49) dark warm iron-ash in fissure
    c_ash_wm = R["cha"][2]     # #5a2e33 (L=36.0, Y=60) faint warm volcanic ash seam dust
    c_ash_st = R["stone"][1]   # #4a3a52 (L=37.5, Y=66) warm volcanic tephra shoulder
    c_bas_a  = R["tarmac"][1]  # #3a3848 (L=34.9, Y=58) dark charcoal basalt polygon A
    c_bas_b  = R["tarmac"][2]  # #434151 (L=38.4, Y=67) charcoal-slate basalt polygon B
    c_bas_c  = R["kuro"][3]    # #414257 (L=38.7, Y=68) cool slate basalt polygon C
    c_bevel  = R["tarmac"][3]  # #4c4a5a (L=41.7, Y=76) NW sunlit basalt facet bevel
    c_ridge  = R["tarmac"][4]  # #565464 (L=45.4, Y=86) subtle cooled basalt corner glint

    # 16 sets of interior Y-junction vertices (V_ul, V_ml, V_ll, V_ur, V_mr, V_lr)
    # creating organic non-repeating hexagonal/pentagonal basalt columns across 64x64!
    vertex_sets: list[tuple[tuple[int, int], ...]] = [
        ((4, 3), (6, 7), (4, 11), (12, 3), (10, 8), (12, 11)),  # b00
        ((4, 4), (7, 7), (4, 10), (11, 3), (10, 7), (12, 11)),  # b01
        ((3, 3), (5, 8), (4, 11), (12, 4), (9, 8),  (11, 11)),  # b02
        ((4, 3), (6, 6), (3, 10), (11, 4), (10, 9), (12, 12)),  # b03
        ((4, 4), (6, 8), (5, 11), (12, 3), (9, 7),  (11, 11)),  # b04
        ((3, 4), (7, 7), (4, 11), (11, 3), (10, 8), (12, 10)),  # b05
        ((4, 3), (5, 7), (4, 10), (12, 4), (10, 8), (11, 12)),  # b06
        ((4, 3), (7, 8), (5, 11), (11, 4), (9, 8),  (12, 11)),  # b07
        ((3, 3), (6, 7), (4, 10), (12, 3), (11, 8), (12, 11)),  # b08
        ((4, 4), (6, 6), (4, 11), (11, 4), (9, 9),  (11, 11)),  # b09
        ((4, 3), (5, 8), (3, 11), (12, 3), (10, 7), (12, 10)),  # b10
        ((3, 4), (6, 7), (5, 10), (12, 4), (10, 9), (11, 12)),  # b11
        ((4, 3), (7, 6), (4, 11), (11, 3), (10, 8), (12, 11)),  # b12
        ((4, 4), (5, 7), (4, 11), (12, 4), (9, 7),  (12, 10)),  # b13
        ((3, 3), (6, 8), (5, 11), (11, 4), (10, 8), (11, 11)),  # b14
        ((4, 3), (6, 7), (3, 10), (12, 3), (9, 8),  (12, 12)),  # b15
    ]

    # Polygon approximate centroids used solely to assign calm flat facet base colors per column
    poly_Palette = (c_bas_a, c_bas_b, c_bas_c, R["ibushi"][2])

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        v_ul, v_ml, v_ll, v_ur, v_mr, v_lr = vertex_sets[j]

        # 5 basalt column centroids (center honeycomb cell + 4 corner-wrapping cells)
        centers = [
            (8.0, 7.5, poly_Palette[(j + 1) % 4]),       # central hexagon
            (8.5, 1.5, c_bas_b),                         # top-spanning hexagon (locked tone for seam)
            (8.5, 14.5, c_bas_b),                        # bottom-spanning hexagon (matches top!)
            (1.5, 8.0, c_bas_a),                         # left-spanning hexagon (locked tone for seam)
            (14.5, 8.0, c_bas_a),                        # right-spanning hexagon (matches left!)
        ]

        for y in range(T):
            for x in range(T):
                best_d = 999.0
                col = c_bas_b
                for cx, cy, pcol in centers:
                    d = math.hypot(x - cx, y - cy)
                    if d < best_d:
                        best_d = d
                        col = pcol
                # Subtle 2x2 cooled basalt mineral texture inside interior
                if 2 <= x <= 13 and 2 <= y <= 13:
                    hv = h2(x // 2, y // 2, 211 + j * 23)
                    if hv < 28:
                        col = c_bas_a
                    elif hv > 235:
                        col = c_bas_c
                arr[y, x] = col

        # Fixed outer-collar anchor stubs (identical across all 16 subcells!)
        t1, t2 = (5, 1), (13, 1)
        b1, b2 = (5, 14), (13, 14)
        l1, l2 = (1, 4), (1, 12)
        r1, r2 = (14, 4), (14, 12)

        _set_px(arr, 5, 0, c_seam)
        _set_px(arr, 13, 0, c_seam)
        _set_px(arr, 5, 15, c_seam)
        _set_px(arr, 13, 15, c_seam)
        _set_px(arr, 0, 4, c_seam)
        _set_px(arr, 0, 12, c_seam)
        _set_px(arr, 15, 4, c_seam)
        _set_px(arr, 15, 12, c_seam)

        # Draw 120-degree hexagonal basalt fissure network
        edges = [
            (t1, v_ul), (v_ul, l1),
            (v_ul, v_ml),
            (l2, v_ll), (v_ll, v_ml), (v_ll, b1),
            (v_ml, v_mr),
            (t2, v_ur), (v_ur, r1), (v_ur, v_mr),
            (v_mr, v_lr), (v_lr, r2), (v_lr, b2),
        ]
        crack_pixels: set[tuple[int, int]] = {
            (5, 0), (13, 0), (5, 15), (13, 15), (0, 4), (0, 12), (15, 4), (15, 12)
        }
        for (ax, ay), (bx, by) in edges:
            pts = _draw_line(arr, ax, ay, bx, by, c_seam)
            crack_pixels.update(pts)

        # Deepen Y-junction triple vertices & infuse faint warm volcanic ash into crevices
        for vx, vy in (v_ul, v_ml, v_ll, v_ur, v_mr, v_lr):
            _set_px(arr, vx, vy, c_crev)

        for cx, cy in sorted(crack_pixels):
            # Subtle NW top-left basalt bevel on pixel SE of crack
            bx, by = cx + 1, cy + 1
            if 2 <= bx <= 13 and 2 <= by <= 13 and (bx, by) not in crack_pixels:
                arr[by, bx] = c_bevel
            # Faint warm volcanic ash settled inside ~30% of basalt fissures
            if 2 <= cx <= 13 and 2 <= cy <= 13:
                ah = h2(cx, cy, 307 + j * 13)
                if ah < 42:
                    arr[cy, cx] = c_ash_wm
                elif ah < 78:
                    arr[cy, cx] = c_ash_dk
                    if cx - 1 >= 2 and (cx - 1, cy) not in crack_pixels:
                        arr[cy, cx - 1] = c_ash_st

        # Crisp 1px basalt facet glint ensuring 16/16 byte-distinct subcells
        gx = 6 + (j % 4)
        gy = 5 + ((j * 2) % 4)
        if (gx, gy) not in crack_pixels:
            arr[gy, gx] = c_ridge
        else:
            arr[min(12, gy + 1), min(12, gx + 1)] = c_ridge

        return arr

    subcells = [paint_subcell(j) for j in range(16)]
    return assemble_master_64(subcells)


# ===========================================================================
# 3. LAVA-FLOW — Molten Subterranean Lava River with Cracked Obsidian Crust
# ===========================================================================

def build_lava_flow_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam molten subterranean lava river (`is_liquid=True`).

    - ~60% dark cooled polygonal obsidian/basalt crust rafts (`kuro[1..2]`, `tarmac[0..2]`)
      floating over glowing crimson-orange-amber magma channels (`orange[0..4]`, `red[1..3]`)
      so foreground 24x32 RPG characters remain high-contrast and clearly readable!
    - Piecewise-linear polygonal fissure networks anchored cleanly across shared borders
      (`(0,9)..(1.6,9)`, `(14.4,9)..(16,9)`, `(7,0)..(7,1.6)`, `(7,14.4)..(7,16)`) with
      16 distinct raft breakup geometries across `b00..b15`.
    """
    c_obs_crz = R["tarmac"][0]  # #2a2838 (Y=42) hairline obsidian cooling craze
    c_obs_dk  = R["kuro"][2]    # #2f2e42 (Y=49) dark obsidian raft shadow
    c_obs_mid = R["tarmac"][1]  # #3a3848 (Y=58) glassy charcoal obsidian raft body
    c_obs_top = R["tarmac"][2]  # #434151 (Y=67) ash-dusted basalt crust plane
    c_obs_bev = R["tarmac"][3]  # #4c4a5a (Y=76) NW crust plate rim catchlight

    c_slag_dk = R["orange"][0]  # #4a2028 (Y=45) cooling maroon-obsidian slag rim
    c_slag_rd = R["red"][1]     # #641a30 (Y=51) dark claret-ember crust margin
    c_mag_emb = R["orange"][1]  # #783420 (Y=70) smoldering dark orange ember
    c_mag_red = R["red"][2]     # #8e2a30 (Y=73) molten crimson magma shoulder
    c_mag_aka = R["red"][3]     # #b84434 (Y=101) bright molten red-orange vein
    c_mag_org = R["orange"][2]  # #a85420 (Y=103) rich molten orange magma channel
    c_mag_amb = R["orange"][3]  # #d07a2c (Y=139) glowing amber-orange magma hotspot core

    # 16 distinct polygonal magma-fissure networks + Y-junction hotspot coordinates
    configs: list[tuple[list[list[tuple[float, float]]], list[tuple[int, int]]]] = [
        # b00: sinuous horizontal magma channel + offset Y-cracks splitting 3 dark obsidian rafts
        (
            [
                [(-0.5, 9.0), (1.6, 9.0), (5.2, 8.0), (9.8, 10.0), (14.4, 9.0), (16.5, 9.0)],
                [(7.0, -0.5), (7.0, 1.6), (5.2, 5.0), (5.2, 8.0)],
                [(9.8, 10.0), (8.2, 12.6), (7.0, 14.4), (7.0, 16.5)],
            ],
            [(5, 8), (10, 10)],
        ),
        # b01: sweeping NE magma bend + SW counter-fissure framing wide central obsidian raft
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (10.2, 4.8), (12.6, 7.8), (14.4, 9.0), (16.5, 9.0)],
                [(-0.5, 9.0), (1.6, 9.0), (4.6, 10.8), (6.6, 12.8), (7.0, 14.4), (7.0, 16.5)],
                [(6.2, 9.8), (8.4, 7.4)],
            ],
            [(10, 5), (5, 11)],
        ),
        # b02: NW fissure + SE magma surge + central ember spur
        (
            [
                [(-0.5, 9.0), (1.6, 9.0), (4.4, 6.2), (6.6, 3.4), (7.0, 1.6), (7.0, -0.5)],
                [(7.0, 16.5), (7.0, 14.4), (9.8, 11.6), (12.6, 9.6), (14.4, 9.0), (16.5, 9.0)],
                [(5.6, 7.0), (8.6, 9.8)],
            ],
            [(5, 6), (10, 11)],
        ),
        # b03: polygonal floating obsidian plates split by forked Y-channel
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (9.8, 4.8), (10.4, 8.4), (8.0, 11.6), (7.0, 14.4), (7.0, 16.5)],
                [(-0.5, 9.0), (1.6, 9.0), (5.2, 7.2), (9.8, 4.8)],
                [(10.4, 8.4), (14.4, 9.0), (16.5, 9.0)],
            ],
            [(10, 5), (11, 9)],
        ),
        # b04: southern magma river bend + upper forked crust crack
        (
            [
                [(-0.5, 9.0), (1.6, 9.0), (5.6, 11.2), (10.6, 10.6), (14.4, 9.0), (16.5, 9.0)],
                [(7.0, -0.5), (7.0, 1.6), (8.8, 5.2), (10.6, 10.6)],
                [(5.6, 11.2), (7.0, 14.4), (7.0, 16.5)],
            ],
            [(6, 11), (10, 10)],
        ),
        # b05: western magma spine + broad eastern obsidian slab
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (4.8, 5.2), (5.0, 10.2), (7.0, 14.4), (7.0, 16.5)],
                [(-0.5, 9.0), (1.6, 9.0), (4.9, 8.8)],
                [(4.8, 6.4), (10.4, 8.0), (14.4, 9.0), (16.5, 9.0)],
            ],
            [(5, 7), (10, 8)],
        ),
        # b06: high northern magma arch + southern crust split
        (
            [
                [(-0.5, 9.0), (1.6, 9.0), (5.0, 5.4), (10.4, 5.8), (14.4, 9.0), (16.5, 9.0)],
                [(7.0, -0.5), (7.0, 1.6), (6.4, 5.5)],
                [(9.6, 6.0), (7.8, 11.2), (7.0, 14.4), (7.0, 16.5)],
            ],
            [(6, 6), (10, 6)],
        ),
        # b07: angular Z-fracture across dark basalt crust
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (10.6, 4.8), (5.4, 9.8), (7.0, 14.4), (7.0, 16.5)],
                [(-0.5, 9.0), (1.6, 9.0), (5.4, 9.8)],
                [(10.6, 4.8), (12.6, 7.6), (14.4, 9.0), (16.5, 9.0)],
            ],
            [(10, 5), (6, 10)],
        ),
        # b08: twin corner channels + diagonal glowing fissure
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (5.0, 5.4), (1.6, 9.0), (-0.5, 9.0)],
                [(16.5, 9.0), (14.4, 9.0), (10.8, 10.6), (7.0, 14.4), (7.0, 16.5)],
                [(5.0, 5.4), (10.8, 10.6)],
            ],
            [(5, 5), (11, 11)],
        ),
        # b09: eastern magma loop around large western obsidian raft
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (11.0, 4.4), (12.0, 8.6), (9.2, 11.8), (7.0, 14.4), (7.0, 16.5)],
                [(-0.5, 9.0), (1.6, 9.0), (6.2, 9.6), (9.2, 11.8)],
                [(12.0, 8.6), (14.4, 9.0), (16.5, 9.0)],
            ],
            [(11, 5), (12, 9)],
        ),
        # b10: Y-forked magma surge
        (
            [
                [(-0.5, 9.0), (1.6, 9.0), (6.4, 8.2), (10.8, 6.2), (14.4, 9.0), (16.5, 9.0)],
                [(7.0, -0.5), (7.0, 1.6), (8.4, 4.4), (10.8, 6.2)],
                [(6.4, 8.2), (6.8, 11.8), (7.0, 14.4), (7.0, 16.5)],
            ],
            [(6, 8), (11, 6)],
        ),
        # b11: stepped obsidian fracture
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (5.4, 5.6), (9.6, 8.8), (7.0, 14.4), (7.0, 16.5)],
                [(-0.5, 9.0), (1.6, 9.0), (5.2, 9.8), (8.0, 11.8)],
                [(9.6, 8.8), (14.4, 9.0), (16.5, 9.0)],
            ],
            [(6, 6), (10, 9)],
        ),
        # b12: twin diagonal magma channels
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (9.8, 5.2), (14.4, 9.0), (16.5, 9.0)],
                [(-0.5, 9.0), (1.6, 9.0), (5.4, 11.0), (7.0, 14.4), (7.0, 16.5)],
                [(5.4, 11.0), (7.6, 8.0), (9.8, 5.2)],
            ],
            [(10, 5), (5, 11)],
        ),
        # b13: low magma pool + north tributary fissure
        (
            [
                [(-0.5, 9.0), (1.6, 9.0), (5.2, 11.6), (10.0, 11.2), (14.4, 9.0), (16.5, 9.0)],
                [(7.0, -0.5), (7.0, 1.6), (7.6, 6.4), (10.0, 11.2)],
                [(7.8, 11.4), (7.0, 14.4), (7.0, 16.5)],
            ],
            [(5, 11), (10, 11)],
        ),
        # b14: S-curved magma channel
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (9.8, 5.4), (5.8, 10.4), (7.0, 14.4), (7.0, 16.5)],
                [(-0.5, 9.0), (1.6, 9.0), (5.8, 10.4)],
                [(9.8, 5.4), (12.6, 7.8), (14.4, 9.0), (16.5, 9.0)],
            ],
            [(10, 5), (6, 10)],
        ),
        # b15: split obsidian delta plates
        (
            [
                [(-0.5, 9.0), (1.6, 9.0), (6.0, 7.0), (10.8, 9.8), (14.4, 9.0), (16.5, 9.0)],
                [(7.0, -0.5), (7.0, 1.6), (6.0, 7.0)],
                [(8.6, 8.5), (7.0, 14.4), (7.0, 16.5)],
            ],
            [(6, 7), (11, 10)],
        ),
    ]

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        paths, hotspots = configs[j]

        # Precompute distance field to magma fissures (pure piecewise-linear polygon metric, zero sin/cos camo!)
        d_grid = [[0.0] * T for _ in range(T)]
        for y in range(T):
            for x in range(T):
                d_grid[y][x] = min(_dist_polyline(float(x), float(y), pts) for pts in paths)

        for y in range(T):
            for x in range(T):
                d = d_grid[y][x]
                is_collar = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
                # Use 2x2 clustered stone grain so obsidian plates are smooth volcanic glass, zero 1px static
                hv = h2(x // 2, y // 2, 409 + (0 if is_collar else j * 17))

                if d <= 0.48:
                    # Glowing molten orange-crimson magma core
                    col = c_mag_org if ((x // 2 + y) % 2 == 0) else c_mag_aka
                elif d <= 1.30:
                    # Smoldering warm orange / crimson magma vein shoulder
                    col = c_mag_emb if (hv < 130) else c_mag_red
                elif d <= 1.95:
                    # Dark cooling maroon-obsidian slag rim around the floating crust raft
                    col = c_slag_rd if (hv < 140) else c_slag_dk
                elif d <= 2.45:
                    # Smooth dark obsidian outer lip (prevents harsh bevel jump next to slag)
                    col = c_obs_mid if (hv > 95) else c_obs_dk
                else:
                    # Floating dark cracked obsidian / basalt crust plate!
                    d_nw = d_grid[max(0, y - 1)][max(0, x - 1)]
                    if d <= 3.30 and d_nw < d - 0.35:
                        # Crisp NW top-left bevel on the obsidian plate
                        col = c_obs_top
                    elif hv < 60:
                        col = c_obs_dk
                    elif hv > 210:
                        col = c_obs_top
                    else:
                        col = c_obs_mid
                arr[y, x] = col

        # Cushioned glowing amber-orange Y-junction magma hotspot strictly inside 3..12 x 3..12
        for idx_h, (px_h, py_h) in enumerate(hotspots[:1]):
            if 3 <= px_h <= 12 and 3 <= py_h <= 12 and d_grid[py_h][px_h] <= 0.85:
                arr[py_h, px_h] = c_mag_amb
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = px_h + dx, py_h + dy
                    if d_grid[ny][nx] <= 1.35 and tuple(arr[ny, nx]) not in (c_mag_amb, c_mag_org, c_mag_aka):
                        arr[ny, nx] = c_mag_org

        return arr

    subcells = [paint_subcell(j) for j in range(16)]
    return assemble_master_64(subcells)


# ===========================================================================
# 4. ICE-CAVERN-FLOOR — Pale Frost-Blue Cavern Ice Sheet & Specular Cracks
# ===========================================================================

def build_ice_cavern_floor_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam smooth pale frost-blue cavern ice sheet.

    - Palette window (`coolwhite[2..4]`, `glass[5..6]`, `blue[5]`, `tile[6]`):
      Oklab L span = 74.4 .. 91.1 (16.7 <= 20.0), ultra-calm frost-blue figure-ground plane.
    - Hand-crafted 45-degree glacial sheen bands + crisp diagonal specular pressure cracks
      (`glass[5]` hairline + 1px SE `glass[6]` refraction glint) & packed snow drift pockets
      (`coolwhite[4]` cushioned by `coolwhite[3]`).
    """
    c_deep  = R["coolwhite"][2]  # #a4acbe (L=74.4, Y=172) deep frost-slate fracture node
    c_crack = R["glass"][5]      # #86b8c8 (L=75.3, Y=171) translucent ice-cyan crack line
    c_sky   = R["blue"][5]       # #a0c0e0 (L=79.5, Y=186) pale sky-blue glacial ice band
    c_ice   = R["tile"][6]       # #b8c8d0 (L=82.3, Y=196) smooth pale frost-blue ice base
    c_frost = R["coolwhite"][3]  # #c4cad6 (L=83.8, Y=202) pale frost-silver smooth ice
    c_spec  = R["glass"][6]      # #c4e0e4 (L=88.7, Y=216) crisp diagonal specular ice glint
    c_snow  = R["coolwhite"][4]  # #dde2e8 (L=91.1, Y=225) packed snow seam / drift pocket

    # Shared border crack crossings:
    # Top/Bottom diagonal ice fracture crossing at (4, 0)->(5, 1) and (3, 14)->(4, 15)
    # Interior crack branches & packed snow pockets vary cleanly across all 16 subcells!
    crack_configs: list[tuple[list[tuple[tuple[int, int], tuple[int, int]]], tuple[int, int]]] = [
        ([((5, 1), (7, 5)), ((6, 10), (3, 14)), ((9, 7), (12, 9))], (10, 4)),    # b00: delicate tapered corridor cracks
        ([((5, 1), (6, 8)), ((6, 8), (3, 14)), ((6, 8), (11, 5))], (10, 10)),    # b01
        ([((5, 1), (9, 5)), ((7, 10), (3, 14)), ((9, 5), (12, 7))], (4, 6)),     # b02
        ([((5, 1), (7, 7)), ((7, 7), (3, 14)), ((7, 7), (12, 11))], (10, 4)),    # b03
        ([((5, 1), (9, 5)), ((6, 10), (3, 14)), ((6, 4), (3, 7))], (11, 10)),    # b04
        ([((5, 1), (5, 7)), ((5, 7), (3, 14)), ((5, 7), (11, 10))], (9, 4)),     # b05
        ([((5, 1), (8, 5)), ((9, 10), (3, 14)), ((8, 5), (9, 8))], (4, 8)),      # b06
        ([((5, 1), (7, 6)), ((7, 6), (3, 14)), ((7, 6), (12, 4))], (10, 9)),     # b07
        ([((5, 1), (8, 6)), ((6, 10), (3, 14)), ((5, 9), (9, 7))], (11, 4)),     # b08
        ([((5, 1), (6, 6)), ((6, 6), (8, 11)), ((8, 11), (3, 14))], (11, 6)),    # b09
        ([((5, 1), (10, 5)), ((6, 10), (3, 14)), ((10, 5), (8, 8))], (4, 5)),    # b10
        ([((5, 1), (7, 8)), ((7, 8), (3, 14)), ((7, 8), (12, 7))], (9, 11)),     # b11
        ([((5, 1), (8, 4)), ((5, 10), (3, 14)), ((8, 4), (6, 8))], (10, 8)),     # b12
        ([((5, 1), (6, 7)), ((6, 7), (3, 14)), ((6, 7), (11, 12))], (10, 5)),    # b13
        ([((5, 1), (9, 6)), ((6, 11), (3, 14)), ((9, 6), (7, 9))], (4, 7)),      # b14
        ([((5, 1), (7, 5)), ((7, 5), (8, 10)), ((8, 10), (3, 14))], (11, 8)),    # b15
    ]

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        segs, (sx, sy) = crack_configs[j]

        # 1. Smooth 16px-periodic 45-degree glacial ice refraction bands (1-step Oklab transitions)
        for y in range(T):
            for x in range(T):
                diag = (x + y) % 16
                if diag in (2, 3, 4):
                    col = c_sky
                elif diag in (9, 10, 11):
                    col = c_frost
                else:
                    col = c_ice
                arr[y, x] = col

        # 2. Packed snow seam / frost drift pocket inside 3..12 x 3..12
        snow_footprint = (
            (0, 0, c_snow), (1, 0, c_snow), (2, 0, c_frost),
            (-1, 1, c_frost), (0, 1, c_snow), (1, 1, c_frost),
            (0, -1, c_frost), (1, -1, c_frost),
        )
        for dx, dy, scol in snow_footprint:
            px, py = sx + dx, sy + dy
            if 2 <= px <= 13 and 2 <= py <= 13:
                arr[py, px] = scol

        # 3. Shared border fracture anchors + interior diagonal specular cracks
        _set_px(arr, 4, 0, c_crack)
        _set_px(arr, 5, 0, c_spec)
        _set_px(arr, 5, 1, c_crack)
        _set_px(arr, 6, 1, c_spec)
        _set_px(arr, 3, 14, c_crack)
        _set_px(arr, 4, 14, c_spec)
        _set_px(arr, 4, 15, c_crack)
        _set_px(arr, 5, 15, c_spec)

        crack_pts: list[tuple[int, int]] = []
        for (ax, ay), (bx, by) in segs:
            pts = _draw_line(arr, ax, ay, bx, by, c_crack)
            crack_pts.extend(pts)

        # Pair diagonal crack pixels with crisp 1px specular ice glint on SE/E side
        crack_set = set(crack_pts) | {(4, 0), (5, 1), (3, 14), (4, 15)}
        for cx, cy in crack_pts:
            if 2 <= cx + 1 <= 13 and 2 <= cy <= 13 and (cx + 1, cy) not in crack_set:
                if (cx + cy + j) % 2 == 0:
                    arr[cy, cx + 1] = c_spec
            elif 2 <= cx <= 13 and 2 <= cy + 1 <= 13 and (cx, cy + 1) not in crack_set:
                arr[cy + 1, cx] = c_spec

        # Subtle subsurface frost pocket at primary crack fork
        fx, fy = segs[0][1]
        if 2 <= fx <= 13 and 2 <= fy <= 13:
            arr[fy, fx] = c_deep

        # Guarantee 16/16 byte-distinct subcells via 1px specular ice pinpoint
        ux = 3 + ((j * 5) % 9)
        uy = 3 + ((j * 3) % 9)
        if (ux, uy) not in crack_set:
            arr[uy, ux] = c_spec

        return arr

    subcells = [paint_subcell(j) for j in range(16)]
    return assemble_master_64(subcells)


# ===========================================================================
# 5. MINE-STONE-FLOOR — Packed Earthy-Brown Tunnel Floor, Gravel & Timber Dust
# ===========================================================================

def build_mine_stone_floor_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam packed earthy-brown mine tunnel floor.

    - Palette window (`earth[1..4]`, `cream[1]`, `stone[2..3]`, `flagstone[3..4]`, `cedar[3..4]`):
      Oklab L span = 50.4 .. 68.1 (17.7 <= 20.0), calm warm earth/taupe low-contrast range.
    - Hand-crafted compacted tunnel earth/taupe patches, tapered horizontal timber-sawdust
      streaks, and scattered 2x2 / 3x2 smooth rounded taupe gravel pebbles (zero 1px noise).
    """
    c_shd_e   = R["earth"][1]      # #7e5c44 (L=50.4, Y=99)  pebble contact shadow / rut crease
    c_shd_t   = R["stone"][2]      # #6d6363 (L=50.9, Y=102) dark taupe stone shadow
    c_earth_a = R["earth"][2]      # #8d6b4f (L=55.5, Y=114) packed earthy-brown tunnel floor base
    c_taupe_a = R["cream"][1]      # #857466 (L=57.1, Y=119) compacted warm taupe tunnel floor
    c_cedar_d = R["cedar"][3]      # #9a7048 (L=57.9, Y=120) warm timber-dust undertone
    c_flag_t  = R["flagstone"][3]  # #7e7c68 (L=58.2, Y=122) muted taupe-stone pebble base
    c_earth_b = R["earth"][3]      # #9c7a5a (L=60.4, Y=129) compacted haul-path tread
    c_peb_mid = R["stone"][3]      # #928484 (L=62.6, Y=136) smooth taupe gravel pebble body
    c_dust_lo = R["earth"][4]      # #a98866 (L=64.9, Y=142) faint timber-dust streak
    c_dust_hi = R["cedar"][4]      # #b88e5c (L=67.5, Y=149) faint sawdust highlight speck
    c_peb_hi  = R["flagstone"][4]  # #9c9a82 (L=68.1, Y=152) smooth pebble NW catchlight

    # Per-subcell layout: (dust_streak_x, dust_streak_y, dust_len, pebbles_list[(x, y, wide)])
    mine_layouts: list[tuple[int, int, int, list[tuple[int, int, bool]]]] = [
        (4, 7,  6, [(9, 3, False), (4, 11, True)]),                      # b00: calm corridor base
        (3, 10, 7, [(4, 4, True), (10, 5, False), (10, 11, False)]),     # b01
        (5, 5,  6, [(3, 9, False), (9, 10, True)]),                      # b02
        (3, 8,  6, [(8, 3, True), (4, 11, False), (11, 11, False)]),     # b03
        (6, 4,  6, [(3, 6, False), (8, 10, True)]),                      # b04
        (4, 11, 7, [(4, 4, False), (9, 5, True), (11, 8, False)]),       # b05
        (3, 6,  7, [(10, 3, False), (5, 10, True)]),                     # b06
        (5, 9,  6, [(3, 4, True), (10, 5, False), (4, 11, False)]),      # b07
        (4, 5,  7, [(9, 9, True), (4, 10, False)]),                      # b08
        (3, 11, 6, [(5, 3, True), (10, 7, False), (3, 7, False)]),       # b09
        (6, 7,  6, [(3, 4, False), (8, 11, True)]),                      # b10
        (4, 4,  6, [(10, 6, True), (4, 9, False), (9, 11, False)]),      # b11
        (3, 9,  7, [(6, 4, True), (11, 10, False)]),                     # b12
        (5, 6,  6, [(3, 4, False), (9, 10, True), (4, 11, False)]),      # b13
        (4, 10, 6, [(8, 4, True), (3, 7, False)]),                       # b14
        (5, 8,  7, [(4, 3, False), (10, 4, True), (8, 11, False)]),      # b15
    ]

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        dx0, dy0, dlen, pebbles = mine_layouts[j]

        # 1. Shared-seam compacted earthy-brown & warm taupe tunnel tread bands
        #    Rows y in {0,1,14,15} and cols x in {0,1,14,15} use identical periodic bands
        for y in range(T):
            for x in range(T):
                is_collar = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
                # Broad horizontal compacted earth/taupe patches (3-5px wide clusters)
                patch = ((x // 3) + (y // 2) + (0 if is_collar else j)) % 5
                if y in (2, 3, 12, 13) and ((x + (0 if is_collar else j * 2)) % 8 in (1, 2, 3, 4)):
                    col = c_taupe_a
                elif patch in (0, 1):
                    col = c_earth_a
                elif patch == 2:
                    col = c_taupe_a
                elif patch == 3:
                    col = c_earth_b if (3 <= y <= 11) else c_earth_a
                else:
                    col = c_cedar_d if (not is_collar and (x + y) % 2 == 0) else c_earth_a
                arr[y, x] = col

        # Seamless border-crossing compacted cart-path / boot-tread band along y=6..8
        for x in (0, 1, 14, 15):
            arr[6, x] = c_taupe_a
            arr[7, x] = c_earth_b
            arr[8, x] = c_earth_a

        # 2. Faint tapered timber-sawdust streak inside 2..13 x 2..13
        for k in range(dlen):
            sx = dx0 + k
            sy = dy0 + (1 if k >= dlen // 2 and dy0 < 12 else 0)
            if 2 <= sx <= 13 and 2 <= sy <= 13:
                if k in (0, dlen - 1):
                    arr[sy, sx] = c_earth_b
                elif k == dlen // 2:
                    arr[sy, sx] = c_dust_hi
                    if sy - 1 >= 2:
                        arr[sy - 1, sx] = c_cedar_d
                else:
                    arr[sy, sx] = c_dust_lo

        # 3. Scattered smooth rounded taupe-stone gravel pebbles (2x2 or 3x2, NW lit + SE contact shadow)
        for px, py, wide in pebbles:
            if wide and 2 <= px <= 10 and 2 <= py <= 11:
                arr[py, px] = c_peb_hi
                arr[py, px + 1] = c_peb_mid
                arr[py, px + 2] = c_flag_t
                arr[py + 1, px] = c_flag_t
                arr[py + 1, px + 1] = c_shd_t
                arr[py + 1, px + 2] = c_shd_e
            elif 2 <= px <= 11 and 2 <= py <= 11:
                arr[py, px] = c_peb_hi if ((px + j) % 2 == 0) else c_peb_mid
                arr[py, px + 1] = c_peb_mid
                arr[py + 1, px] = c_flag_t
                arr[py + 1, px + 1] = c_shd_e

        # Guarantee 16/16 byte-distinct subcells
        ux = 3 + ((j * 3) % 9)
        uy = 3 + ((j * 5) % 9)
        arr[uy, ux] = c_dust_lo

        return arr

    subcells = [paint_subcell(j) for j in range(16)]
    return assemble_master_64(subcells)


# ===========================================================================
# Dual-Context 3x Zoomed QA Sheet Renderer
# ===========================================================================

def _load_rpg_actors(charset_png: Path) -> tuple[Image.Image, Image.Image]:
    sheet = Image.open(charset_png).convert("RGBA")
    # Two distinct 24x32 front-facing standing characters from FantasyPeople1.png
    actor_a = sheet.crop((24, 64, 48, 96))
    actor_b = sheet.crop((96, 64, 120, 96))
    return actor_a, actor_b


def _make_pale_cavern_stone_bg(R: dict[str, list[Color]]) -> Image.Image:
    """Build a calm 16x16 pale cavern stone context tile (zero green!) for Context B contrast check."""
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    arr[:, :] = R["pavement"][4]  # #948e98 (L=65.5)
    for tx, ty in ((2, 3), (10, 6), (5, 12), (13, 14)):
        arr[ty, tx] = R["pavement"][3]
        arr[ty, (tx + 1) % T] = R["pavement"][3]
    for tx, ty in ((7, 2), (14, 9), (3, 14)):
        arr[ty, tx] = R["pavement"][5]
    return Image.fromarray(arr, "RGBA")


def _render_dungeon_test_scene(
    cells: dict[int, Image.Image],
    bodies_16: list[Image.Image],
    bg_16: Image.Image,
    actor_a: Image.Image,
    actor_b: Image.Image,
) -> Image.Image:
    """Render a 13x6 1x test scene: 5x4 wide room/pool + 2-tile corridor + L-bend + 1x1 island + 24x32 actors."""
    w, h = 13, 6
    grid = [[False] * w for _ in range(h)]

    # 1) 5x4 wide room / pool (x=1..5, y=1..4) -> exercises 3x2 interior m=255 subcells + all 8 edges
    for y in range(1, 5):
        for x in range(1, 6):
            grid[y][x] = True

    # 2) 2-tile narrow horizontal connector (x=6..7, y=2..3) into 2-tile vertical corridor + L-bend
    for y in (2, 3):
        for x in (6, 7):
            grid[y][x] = True
    for y in range(0, 5):
        for x in (8, 9):
            grid[y][x] = True
    for y in (3, 4):
        for x in (10, 11):
            grid[y][x] = True

    # 3) 1x1 isolated pillar / pool cell (m=0) at (11, 1)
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

    # Stamp 24x32 RPG characters on wide room/pool center & 2-tile L-bend corridor for figure-ground QA
    im.alpha_composite(actor_a, (3 * T - 4, 2 * T - 8))
    im.alpha_composite(actor_b, (8 * T + 4, 2 * T - 4))
    return im


def render_batch_dual_context_qa_3x(
    results: list[dict[str, Any]],
    R: dict[str, list[Color]],
    out_png: Path,
) -> Path:
    """Render all 5 cave/underground terrains into a single dual-context 3x zoomed QA sheet."""
    scale = 3
    actor_a, actor_b = _load_rpg_actors(CHARSET_PATH)
    dark_bg_16 = Image.fromarray(make_outer_tex("volcanic_ash"), "RGBA")
    pale_bg_16 = _make_pale_cavern_stone_bg(R)

    row_cards: list[Image.Image] = []
    for item in results:
        slug = item["slug"]
        title = item["title"]
        metrics_str = item["metrics_str"]
        cells = item["cells"]
        bodies = item["bodies"]
        master_64 = item["master_64"]

        scene_dark = _render_dungeon_test_scene(cells, bodies, dark_bg_16, actor_a, actor_b)
        scene_pale = _render_dungeon_test_scene(cells, bodies, pale_bg_16, actor_a, actor_b)

        up_dark = scene_dark.resize((scene_dark.width * scale, scene_dark.height * scale), Image.Resampling.NEAREST)
        up_pale = scene_pale.resize((scene_pale.width * scale, scene_pale.height * scale), Image.Resampling.NEAREST)
        up_m64 = master_64.resize((64 * scale, 64 * scale), Image.Resampling.NEAREST)

        # Row layout: [Dark Basalt Context 3x] | [Pale Stone Context 3x] | [64x64 Master 3x + Key Blobs 3x]
        pad = 12
        head_h = 44
        key_blobs = [("m_000", cells[0]), ("m_014(N)", cells[14]), ("m_255", cells[255])]
        side_w = up_m64.width + 16 + 62
        row_w = pad + up_dark.width + pad + up_pale.width + pad + side_w + pad
        row_h = head_h + max(up_dark.height, up_m64.height + 18) + pad

        rcard = Image.new("RGBA", (row_w, row_h), (24, 27, 36, 255))
        draw = ImageDraw.Draw(rcard)
        draw.rectangle([0, 0, row_w - 1, row_h - 1], outline=(62, 70, 90, 255))
        draw.text(
            (pad, 6),
            f"{slug} - {title}  [3x Dual-Context: Dark Basalt Cavern vs Pale Cavern Stone + 24x32 Character]",
            fill=(238, 243, 252, 255),
        )
        draw.text((pad, 23), metrics_str, fill=(164, 218, 238, 255))

        x_cur = pad
        rcard.paste(up_dark, (x_cur, head_h))
        draw.rectangle(
            [x_cur - 1, head_h - 1, x_cur + up_dark.width, head_h + up_dark.height],
            outline=(78, 86, 108, 255),
        )
        draw.text((x_cur + 4, head_h + 3), "Ctx A: Dark Basalt Bg", fill=(220, 226, 240, 255))

        x_cur += up_dark.width + pad
        rcard.paste(up_pale, (x_cur, head_h))
        draw.rectangle(
            [x_cur - 1, head_h - 1, x_cur + up_pale.width, head_h + up_pale.height],
            outline=(78, 86, 108, 255),
        )
        draw.text((x_cur + 4, head_h + 3), "Ctx B: Pale Stone Bg", fill=(32, 34, 46, 255))

        x_cur += up_pale.width + pad
        draw.text((x_cur, head_h - 14), "64x64 Master (3x):", fill=(210, 218, 235, 255))
        rcard.paste(up_m64, (x_cur, head_h))
        draw.rectangle(
            [x_cur - 1, head_h - 1, x_cur + up_m64.width, head_h + up_m64.height],
            outline=(92, 102, 128, 255),
        )

        bx = x_cur + up_m64.width + 12
        for idx_b, (blbl, bim) in enumerate(key_blobs):
            by = head_h + idx_b * 66
            b_up = bim.resize((16 * scale, 16 * scale), Image.Resampling.NEAREST)
            draw.text((bx, by), blbl, fill=(195, 205, 225, 255))
            rcard.paste(b_up, (bx, by + 13))
            draw.rectangle([bx - 1, by + 12, bx + 48, by + 13 + 48], outline=(78, 86, 108, 255))

        row_cards.append(rcard)

    banner_h = 44
    gap = 10
    total_w = max(c.width for c in row_cards) + 20
    total_h = banner_h + sum(c.height for c in row_cards) + gap * (len(row_cards) + 1)

    sheet = Image.new("RGBA", (total_w, total_h), (16, 18, 26, 255))
    sdraw = ImageDraw.Draw(sheet)
    sdraw.text(
        (12, 8),
        "Wild-Frontier Wave 2 Batch 3 - 5 Cave & Underground Shared-Seam Masters + 47-Blob Autotiles (3x Nearest QA)",
        fill=(245, 248, 255, 255),
    )
    sdraw.text(
        (12, 25),
        "100% fable-city.json locked (pv=0, av=0, #000000=0px, green=0px) | Wide Rooms + 2-Tile Corridors + L-Bends + 24x32 Actors",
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
# Bake & Verification Gate Pipeline
# ===========================================================================

def bake_and_verify_cave_terrain(
    *,
    slug: str,
    title: str,
    master_64: Image.Image,
    is_liquid: bool,
    max_std: float,
    max_grad: float,
    outer_kind: str,
    v_indices: tuple[int, int, int, int, int],
    seed: int,
    rim_basin: BasinRimSpec | None = None,
    rim_curb: CurbRimSpec | None = None,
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

    # 1. Verify 64x64 shared-seam master (0 seam violations, 16 distinct subcells, low-contrast dL/adj_dL)
    seam_rep = verify_shared_seam_64(master_path, allowed_rgb, is_liquid=is_liquid)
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
    max_drift = 2.2 if is_liquid else 1.6
    if max_b_dl > max_drift:
        raise AssertionError(f"{slug} b01..b15 Oklab L drifted from b00 by {max_b_dl:.2f} > {max_drift}")

    # 3. Synthesize 47 canonical blob masks (`synthesize_basin_47` for lava, `synthesize_curb_47` for floors)
    if is_liquid:
        assert rim_basin is not None
        cells, bodies = synthesize_basin_47(
            master_64,
            rim=rim_basin,
            frame_idx=0,
            n_frames=8,
            seed=seed,
            foam_Animated=False,
            style="natural",
            flow_mode="calm",
            recessed_collar=False,
            organic_pit_rim=True,
        )
    else:
        assert rim_curb is not None
        cells, bodies = synthesize_curb_47(master_64, rim=rim_curb, seed=seed)

    for m in CANON_47:
        cells[m].save(rdir / f"m_{m:03d}.png")

    for vi, sub_idx in enumerate(v_indices):
        bodies[sub_idx].save(rdir / f"v_{vi}.png")

    out_arr = make_outer_tex(outer_kind)
    Image.fromarray(out_arr, "RGBA").save(rdir / "outer.png")

    # 4. Verify EVERY single PNG with verify_sprite (pv=0, av=0, #000000=0px) + verify_terrain_pack_dir
    for png_p in [master_path, *sorted(rdir.glob("*.png"))]:
        rep = verify_sprite(png_p, allowed_rgb, forbid_pure_black=True)
        if not rep.ok:
            raise AssertionError(f"{slug}/{png_p.name} failed verify_sprite: {rep.errors}")
        if rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise AssertionError(f"{slug}/{png_p.name} had palette/alpha/#000000 violations")

    pack_kind = "water" if is_liquid else "biome"
    ok, pack_metrics, errs = verify_terrain_pack_dir(rdir, kind=pack_kind, palette_path=PALETTE_PATH)
    if not ok:
        raise AssertionError(f"{slug} failed verify_terrain_pack_dir: {errs}")
    assert pack_metrics["tiles"] == 53

    # 5. Strictly forbid ANY green pixel across master + all 53 output tiles!
    assert_zero_green_pixels(rdir, master_path, R)

    m255_std, _m255_rng, m255_grad = tile_contrast_metrics(rdir / "m_255.png")
    b_max_std = max(b_stds)
    b_max_grad = max(b_grads)
    metrics_str = (
        f"pv=0 av=0 #000=0 green=0 | distinct={seam_rep.distinct_subcells}/16 "
        f"seam={seam_rep.subcell_seam_ratio:.2f} b00_dL={seam_rep.b00_body_l_diff:.2f} "
        f"dL_span={seam_rep.oklab_dl_span:.1f} adj_dL={seam_rep.adj_oklab_dl:.2f} | "
        f"m_255(std={m255_std:.2f}, grad={m255_grad:.2f}) "
        f"b00..15 max(std={b_max_std:.2f}<={max_std}, grad={b_max_grad:.2f}<={max_grad})"
    )
    print(f"[CAVE PASS] {slug:21s} | {metrics_str}")

    return {
        "slug": slug,
        "title": title,
        "master_path": master_path,
        "terrain_dir": rdir,
        "master_64": master_64,
        "cells": cells,
        "bodies": bodies,
        "metrics_str": metrics_str,
        "distinct": seam_rep.distinct_subcells,
        "seam_ratio": round(seam_rep.subcell_seam_ratio, 3),
        "b00_l_diff": round(seam_rep.b00_body_l_diff, 3),
        "grad_ratio": round(seam_rep.b00_body_grad_ratio, 3),
        "oklab_dl_span": round(seam_rep.oklab_dl_span, 2),
        "adj_oklab_dl": round(seam_rep.adj_oklab_dl, 2),
        "m255_std": round(m255_std, 2),
        "m255_grad": round(m255_grad, 2),
        "b_max_std": round(b_max_std, 2),
        "b_max_grad": round(b_max_grad, 2),
    }


def main() -> int:
    R = load_ramps()
    allowed_rgb = load_palette(PALETTE_PATH)

    specs: list[dict[str, Any]] = [
        {
            "slug": "limestone-cave-floor",
            "title": "Cool-Warm Cavern Limestone Flagstone Floor",
            "master_64": build_limestone_cave_floor_master(R),
            "is_liquid": False,
            "max_std": 12.5,
            "max_grad": 10.5,
            "outer_kind": "wet_concrete",
            "v_indices": (0, 1, 3, 6, 11),
            "seed": 701,
            "rim_curb": CurbRimSpec(
                lip_light=R["lane"][4],       # #969199 cool-warm limestone top chamfer
                lip_mid=R["lane"][1],         # #7c7786 packed cavern limestone curb bevel
                lip_dark=R["tarmac"][3],      # #4c4a5a deep cavern edge shadow
                inner_shade=R["tarmac"][5],   # #615f6e karst joint tick
            ),
        },
        {
            "slug": "volcanic-cave-floor",
            "title": "Dark Charcoal Basalt Polygonal Volcanic Floor",
            "master_64": build_volcanic_cave_floor_master(R),
            "is_liquid": False,
            "max_std": 12.5,
            "max_grad": 10.5,
            "outer_kind": "volcanic_ash",
            "v_indices": (0, 1, 4, 8, 13),
            "seed": 709,
            "rim_curb": CurbRimSpec(
                lip_light=R["tarmac"][4],     # #565464 cooled basalt top chamfer
                lip_mid=R["tarmac"][2],       # #434151 dark charcoal basalt bevel
                lip_dark=R["asphalt"][0],     # #1c1a2c deep volcanic trench shadow
                inner_shade=R["cha"][2],      # #5a2e33 faint warm ash joint accent
            ),
        },
        {
            "slug": "lava-flow",
            "title": "Molten Subterranean Lava River & Cracked Obsidian Crust",
            "master_64": build_lava_flow_master(R),
            "is_liquid": True,
            "max_std": 18.5,
            "max_grad": 12.0,
            "outer_kind": "volcanic_ash",
            "v_indices": (0, 1, 3, 8, 12),
            "seed": 719,
            "rim_basin": BasinRimSpec(
                lip_light=R["tarmac"][4],     # #565464 rugged charred basalt north crown
                lip_mid=R["tarmac"][1],       # #3a3848 dark volcanic basalt outer bevel
                lip_dark=R["tarmac"][0],      # #2a2838 deep basalt rim shadow
                face_top=R["tarmac"][3],      # #4c4a5a 3/4 north basalt pit upper wall
                face_mid=R["kuro"][2],        # #2f2e42 dark basalt lower pit cliff
                face_dark=R["kuro"][0],       # #14121f abyssal volcanic pit undercut
                waterline=R["orange"][0],     # #4a2028 cooling dark maroon-obsidian slag collar
                foam=R["orange"][2],          # #a85420 molten magma rim glow
                joint_period=6,
            ),
        },
        {
            "slug": "ice-cavern-floor",
            "title": "Pale Frost-Blue Cavern Ice Sheet & Specular Cracks",
            "master_64": build_ice_cavern_floor_master(R),
            "is_liquid": False,
            "max_std": 12.5,
            "max_grad": 10.5,
            "outer_kind": "snow_ground",
            "v_indices": (0, 2, 5, 9, 14),
            "seed": 727,
            "rim_curb": CurbRimSpec(
                lip_light=R["coolwhite"][5],  # #eef2f2 crisp frost-snow north bevel
                lip_mid=R["tile"][5],         # #92a8b8 glacier-blue ice curb bevel
                lip_dark=R["tile"][3],        # #546a88 deep glacial ice edge shadow
                inner_shade=R["glass"][5],    # #86b8c8 translucent ice-cyan joint glint
            ),
        },
        {
            "slug": "mine-stone-floor",
            "title": "Packed Earthy-Brown Mine Tunnel Floor & Smooth Gravel",
            "master_64": build_mine_stone_floor_master(R),
            "is_liquid": False,
            "max_std": 12.5,
            "max_grad": 10.5,
            "outer_kind": "badlands_dust",
            "v_indices": (0, 1, 5, 9, 13),
            "seed": 733,
            "rim_curb": CurbRimSpec(
                lip_light=R["earth"][5],      # #b89a78 compacted mine-earth top chamfer
                lip_mid=R["cream"][1],        # #857466 warm taupe-stone tunnel curb
                lip_dark=R["earth"][0],       # #604034 deep tunnel trench edge shadow
                inner_shade=R["earth"][1],    # #7e5c44 subtle timber-cribbing joint tick
            ),
        },
    ]

    results: list[dict[str, Any]] = []
    for sp in specs:
        res = bake_and_verify_cave_terrain(
            **sp,
            allowed_rgb=allowed_rgb,
            R=R,
        )
        results.append(res)

    qa_out = render_batch_dual_context_qa_3x(results, R, QA_SHEET_OUT)
    print(f"[QA SHEET]  {qa_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
