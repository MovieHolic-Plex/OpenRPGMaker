#!/usr/bin/env python3
"""Wild-Frontier Wave 4 — Batch 5: 4 Regional 64x64 Shared-Seam Terrains + 4 Regional 16-Mask Fences.

Genuine `object-gen-v2` Carbon 4 Medium pixel craft locked 100% to `fable-city.json`
(`pv=0, av=0, #000000=0px`, binary alpha 0|255, ZERO green grass halo on all 4 terrains):

  4 x 64x64 Shared-Seam Masters + 47-Blob Autotiles (`synthesize_curb_47`):
    1. `zora-silver-stone`: Zora's Domain luminous silver-blue & pale pearl carved plaza
       paving slabs with delicate turquoise inlay seams (`std <= 11.5`, `grad <= 9.5`, `dL <= 18`).
    2. `goron-ash-road`: Goron City compacted dark volcanic ash & warm basalt-gravel
       mountain road with subtle cinder pebbles (`std <= 11.5`, `grad <= 9.5`, `dL <= 18`).
    3. `gerudo-desert-sand`: Gerudo desert wind-swept golden ochre sand dunes with gentle
       horizontal breeze ripples & warm terracotta shadow troughs (`std <= 11.0`, `grad <= 8.5`, `dL <= 17`).
    4. `rito-alpine-snow`: Hebra / Rito crisp sunlit alpine snowfield with subtle
       blue-lavender wind drifts & gentle compacted snow texture (`std <= 11.0`, `grad <= 8.5`, `dL <= 17`).

  4 x 16-Mask Cardinal Autotile Fences / Balustrades (`N=1, E=2, S=4, W=8`, `m_00..m_15`):
    1. `zora-crystal-rail`: Sculpted silver-blue Zora palace balustrade with luminous
       turquoise crystal post caps and sleek curved 3/4 top rail.
    2. `goron-iron-chain-rail`: Heavy bolted volcanic basalt bollards linked by forged
       dark-iron double chains / steel bars with warm rivets.
    3. `gerudo-sandstone-wall`: Low sun-baked Gerudo carved sandstone oasis courtyard
       wall with crenelated 3/4 cap rim and turquoise tile inset frieze.
    4. `rito-wood-deck-rail`: Warm alpine cedar timber cliff-deck railing with
       rope-lashed posts and carved feather-motif top beam.

Outputs (280 PNGs total = 4 masters + 4*53 terrain blobs + 4*16 fence masks, plus 3x QA sheet):
  - Masters:  `tiledata/wild-frontier/masters64/<slug>_master64.png`
  - Terrains: `tiledata/wild-frontier/terrain/<slug>/m_000.png..m_255.png` (+ `v_0..v_4.png`, `outer.png`)
  - Fences:   `tiledata/wild-frontier/fences/<slug>/m_00.png..m_15.png`
  - QA Sheet: `w4_b5_regional_terrains_3x.png`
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
    "scratch/wild_frontier_w4_vqa/w4_b5_regional_terrains_3x.png"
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


def draw_line(
    arr: np.ndarray,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    col: Color,
) -> list[tuple[int, int]]:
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


def count_green_grass_pixels(
    paths: list[Path],
    R: dict[str, list[Color]],
) -> tuple[int, str | None]:
    """Count any pixel belonging to green grass/foliage/moss/midori ramps across `paths`."""
    forbidden = {
        c[:3]
        for rname in ("lawn", "green", "foliage", "moss", "midori")
        for c in R[rname]
    }
    total = 0
    first_hit: str | None = None
    for p in paths:
        im = Image.open(p).convert("RGBA")
        raw = im.tobytes()
        for i in range(0, len(raw), 4):
            if raw[i + 3] == 0:
                continue
            rgb = (raw[i], raw[i + 1], raw[i + 2])
            if rgb in forbidden:
                total += 1
                if first_hit is None:
                    first_hit = f"{p.name}:{rgb}"
    return total, first_hit


# ===========================================================================
# 1. ZORA-SILVER-STONE — Luminous Silver-Blue & Pearl Carved Plaza + Turquoise Inlay
# ===========================================================================

def build_zora_silver_stone_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam Zora's Domain luminous silver-blue & pale pearl carved plaza slabs.

    - Palette window (`teal[4..5]`, `coolwhite[2..4]`, `glass[5..6]`, `kawara[6]`, `blue[5]`, `tile[6]`):
      Oklab L = 73.6 (`#6cbca0`) .. 91.1 (`#dde2e8`) -> dL = 17.5 <= 18.0!
    - Carved curvilinear/chamfered Zora silver-pearl paving slabs with delicate inlaid
      turquoise & cyan filigree channels (`teal[4]`, `glass[5]`, `teal[5]` diamond nodes),
      zero green pixels, `seam_ratio <= 1.0`, `std <= 11.5`, `grad <= 9.5`, distinct 16/16.
    """
    c_turq_in = R["teal"][4]       # #6cbca0 (L=73.6, Y=161) luminous turquoise filigree inlay
    c_groove  = R["coolwhite"][2]  # #a4acbe (L=74.4, Y=172) carved silver-blue slab joint
    c_cyan_in = R["glass"][5]      # #86b8c8 (L=75.3, Y=171) cyan water-stone inlay channel
    c_silv_d  = R["kawara"][6]     # #adb3ba (L=76.4, Y=178) cool silver chamfer cushion
    c_slab_a  = R["blue"][5]       # #a0c0e0 (L=79.5, Y=186) Zora sky-silver stone slab A
    c_slab_b  = R["tile"][6]       # #b8c8d0 (L=82.3, Y=196) polished silver-blue plaza slab B
    c_slab_c  = R["coolwhite"][3]  # #c4cad6 (L=83.8, Y=202) pale silver-pearl plaza slab C
    c_turq_hi = R["teal"][5]       # #a4dcc0 (L=84.8, Y=200) delicate pale seafoam inlay jewel
    c_aqua_hi = R["glass"][6]      # #c4e0e4 (L=88.7, Y=216) luminous pearl-aqua bevel highlight
    c_pearl   = R["coolwhite"][4]  # #dde2e8 (L=91.1, Y=225) pale pearl specular catchlight

    # Per-subcell Zora slab & turquoise inlay configs:
    # (yt_mid, yb_mid, jx_mid, split2_x, jewel_xy, pearl_tone_mode)
    configs: list[tuple[int, int, int, int | None, tuple[int, int], int]] = [
        (4, 12, 8,  None, (8, 8),  0),  # b00: balanced Zora silver-pearl slabs + central inlay node
        (5, 12, 9,  None, (9, 8),  1),  # b01: gentle wave-stepped upper course
        (4, 11, 7,  None, (7, 7),  2),  # b02: arched lower course
        (4, 12, 6,  11,   (8, 8),  0),  # b03: twin inlaid Zora keystone slabs
        (3, 12, 9,  None, (6, 8),  1),  # b04: sweeping upper pearl arch
        (4, 13, 8,  None, (10, 8), 2),  # b05: deep central silver-blue slab
        (5, 11, 10, None, (7, 8),  0),  # b06: tapered Zora diamond course
        (4, 12, 5,  10,   (8, 7),  1),  # b07: 3-panel palace plaza course
        (4, 12, 10, None, (6, 7),  2),  # b08: broad silver-pearl slab
        (5, 12, 7,  None, (10, 9), 0),  # b09: wave-chamfered joint
        (4, 11, 9,  None, (5, 7),  1),  # b10: curved Zora inlay rib
        (3, 12, 6,  11,   (8, 7),  2),  # b11: paired silver-aqua panels
        (4, 13, 9,  None, (6, 9),  0),  # b12: wide pearl-blue flagstone
        (5, 12, 8,  None, (11, 8), 1),  # b13: offset turquoise filigree joint
        (4, 11, 10, None, (6, 8),  2),  # b14: chamfered pearl plaza slab
        (4, 12, 7,  11,   (9, 8),  0),  # b15: interlocking Zora palace slabs
    ]

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        yt_mid, yb_mid, jx_m, split2, (jx_w, jy_w), tmode = configs[j]

        # Curved/chamfered horizontal courses locked at y=4 and y=12 across x in {0..2, 13..15}
        y_top = [4 if (x <= 2 or x >= 13) else yt_mid for x in range(T)]
        y_bot = [12 if (x <= 2 or x >= 13) else yb_mid for x in range(T)]
        if yt_mid != 4:
            y_top[3] = 4
            y_top[12] = 4
        if yb_mid != 12:
            y_bot[3] = 12
            y_bot[12] = 12

        # 1. Smooth luminous silver-blue & pale pearl slab faces
        # Notice top/bottom & left/right border slabs match seamlessly across x=15->0 and y=15->0!
        for y in range(T):
            for x in range(T):
                is_collar = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
                if y < y_top[x] or y >= y_bot[x]:
                    # Top/bottom wrapping course: smooth silver-blue <-> silver-pearl slab continuity
                    in_mid_span = 5 < x <= 11
                    base = c_slab_c if in_mid_span else c_slab_b
                else:
                    # Central course: left & right border-wrapping slabs use c_slab_b so x=15->0 has 0 step!
                    if split2 is not None:
                        lo_x, hi_x = min(jx_m, split2), max(jx_m, split2)
                        if lo_x < x <= hi_x:
                            base = c_slab_c if (tmode != 1) else c_slab_a
                        else:
                            base = c_slab_b
                    else:
                        if 3 <= x <= jx_m and tmode == 1:
                            base = c_slab_a
                        elif jx_m < x <= 12 and tmode == 0:
                            base = c_slab_c
                        else:
                            base = c_slab_b

                # Gentle 3x2 pearl-aqua mineral sheen inside interior slabs (zero 1px noise)
                if not is_collar:
                    hv = h2(x // 3, y // 2, 1103 + j * 17)
                    if hv < 28:
                        base = c_slab_a if base == c_slab_b else c_slab_b
                    elif hv > 232:
                        base = c_slab_c
                arr[y, x] = base

        # 2. Delicate turquoise & cyan inlay seams along horizontal courses
        for x in range(T):
            yt = y_top[x]
            yb = y_bot[x]
            # Alternating pale seafoam-turquoise & silver-cyan filigree inlay seam + soft pearl bevel below
            arr[yt, x] = c_turq_hi if (x % 2 == 1) else (c_cyan_in if (x % 4 == 0) else c_silv_d)
            if yt + 1 < T and 2 <= x <= 13:
                arr[yt + 1, x] = c_aqua_hi if (x == 6) else c_slab_c

            arr[yb, x] = c_turq_hi if (x % 2 == 0) else (c_cyan_in if (x % 4 == 1) else c_silv_d)
            if yb + 1 < T and 2 <= x <= 13:
                arr[yb + 1, x] = c_aqua_hi if (x == 9) else c_slab_c

        # 3. Top & bottom vertical carved joints at x=5 (y=0..y_top[5]) and x=11 (y=y_bot[11]..15)
        for y in range(0, y_top[5] + 1):
            arr[y, 5] = c_turq_hi if (y % 2 == 1) else c_silv_d
            if 1 <= y < y_top[5]:
                arr[y, 6] = c_slab_c
        arr[y_top[5], 5] = c_cyan_in

        for y in range(y_bot[11], T):
            arr[y, 11] = c_turq_hi if (y % 2 == 0) else c_silv_d
            if y_bot[11] < y <= 14:
                arr[y, 12] = c_slab_c
        arr[y_bot[11], 11] = c_cyan_in

        # 4. Central vertical/chamfered Zora inlay joint(s) strictly inside x=3..12
        for y in range(y_top[jx_m], y_bot[jx_m] + 1):
            arr[y, jx_m] = c_turq_in if (y == 8) else (c_turq_hi if (y % 2 == 1) else c_cyan_in)
            if y_top[jx_m] < y < y_bot[jx_m] and jx_m + 1 <= 12:
                arr[y, jx_m + 1] = c_slab_c

        if split2 is not None:
            for y in range(y_top[split2], y_bot[split2] + 1):
                arr[y, split2] = c_turq_hi if (y % 2 == 0) else c_silv_d
                if y_top[split2] < y < y_bot[split2] and split2 + 1 <= 12:
                    arr[y, split2 + 1] = c_slab_c

        # 5. Signature Zora carved turquoise-and-pearl diamond rosette inlay inside 4..11 x 6..10
        cx = min(11, max(4, jx_w))
        cy = min(10, max(6, jy_w))
        arr[cy, cx] = c_turq_in
        arr[cy, cx - 1] = c_turq_hi
        arr[cy, cx + 1] = c_turq_hi
        arr[cy - 1, cx] = c_aqua_hi
        arr[cy + 1, cx] = c_cyan_in

        # 1px pale pearl catchlight ensuring 16/16 byte-distinct subcells
        px_u = 3 + ((j * 5) % 9)
        py_u = 5 + (j % 6)
        if (px_u, py_u) != (cx, cy):
            arr[py_u, px_u] = c_pearl

        return arr

    subcells = [paint_subcell(j) for j in range(16)]
    return assemble_master_64(subcells)


# ===========================================================================
# 2. GORON-ASH-ROAD — Compacted Dark Volcanic Ash & Warm Basalt-Gravel Road
# ===========================================================================

def build_goron_ash_road_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam Goron City compacted dark volcanic ash & warm basalt-gravel road.

    - Palette window (`tarmac[0..4]`, `kuro[2]`, `soil[1..2]`, `cha[2..3]`, `stone[1]`):
      Oklab L = 28.6 (`#2a2838`) .. 45.4 (`#565464`) -> dL = 16.8 <= 18.0!
    - Compacted charcoal volcanic ash roadbed with warm oxidized basalt-gravel drifts
      and subtle cinder pebbles (`std <= 11.5`, `grad <= 9.5`, `seam_ratio <= 1.0`, distinct 16/16).
    """
    c_rut     = R["tarmac"][0]  # #2a2838 (L=28.6, Y=42) compacted ash crevice / pebble pocket
    c_ash_d   = R["kuro"][2]    # #2f2e42 (L=31.1, Y=49) dark volcanic ash shadow
    c_cind_d  = R["soil"][1]    # #44282a (L=31.3, Y=49) dark warm iron-cinder pocket
    c_ash_a   = R["tarmac"][1]  # #3a3848 (L=34.9, Y=58) primary compacted dark volcanic ash A
    c_rust    = R["cha"][2]     # #5a2e33 (L=36.0, Y=60) warm oxidized rust-cinder grit
    c_tephra  = R["stone"][1]   # #4a3a52 (L=37.5, Y=66) warm basalt-slate road gravel
    c_ash_b   = R["tarmac"][2]  # #434151 (L=38.4, Y=67) compacted charcoal-basalt ash B
    c_grav_w  = R["soil"][2]    # #604034 (L=40.5, Y=72) warm brown-basalt mountain gravel
    c_peb_m   = R["tarmac"][3]  # #4c4a5a (L=41.7, Y=76) smooth grey basalt pebble crown
    c_cind_hi = R["cha"][3]     # #77423a (L=44.1, Y=81) warm terracotta-cinder pebble crown
    c_peb_hi  = R["tarmac"][4]  # #565464 (L=45.4, Y=86) sunlit basalt pebble catchlight

    # Per-subcell configs:
    # (rut1_dy, rut2_dy, pebbles_list[(x, y, warm_cinder)])
    ash_configs: list[tuple[int, int, list[tuple[int, int, bool]]]] = [
        (0,  0,  [(4, 6, True),  (10, 5, False), (7, 12, True)]),   # b00
        (1,  0,  [(5, 7, False), (10, 6, True),  (4, 12, False)]),  # b01
        (0, -1,  [(3, 5, True),  (9, 7, False),  (11, 12, True)]),  # b02
        (-1, 0,  [(6, 6, False), (11, 5, True),  (5, 12, True)]),   # b03
        (0,  1,  [(4, 5, False), (9, 8, True),   (10, 12, False)]), # b04
        (1, -1,  [(5, 7, True),  (11, 6, False), (6, 12, False)]),  # b05
        (-1, 1,  [(3, 6, False), (8, 5, True),   (10, 8, True)]),   # b06
        (0,  0,  [(6, 5, True),  (11, 7, False), (4, 9, True)]),    # b07
        (1,  0,  [(4, 7, True),  (9, 6, False),  (8, 12, True)]),   # b08
        (0, -1,  [(5, 5, False), (10, 7, True),  (4, 11, False)]),  # b09
        (-1, 0,  [(3, 6, True),  (9, 5, False),  (11, 9, True)]),   # b10
        (0,  1,  [(6, 7, False), (11, 6, True),  (5, 8, False)]),   # b11
        (1,  1,  [(4, 6, False), (10, 7, True),  (7, 9, True)]),    # b12
        (-1, -1, [(5, 5, True),  (9, 8, False),  (11, 12, False)]), # b13
        (0,  0,  [(3, 7, True),  (8, 6, False),  (10, 12, True)]),  # b14
        (1, -1,  [(6, 6, True),  (11, 5, False), (4, 12, True)]),   # b15
    ]

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        dy1, dy2, pebbles = ash_configs[j]

        # 1. Compacted dark volcanic ash & warm basalt-gravel base (3x2 clustered patches)
        #    Periodic mod index on collar guarantees seamless wrap across x=15->0 and y=15->0!
        for y in range(T):
            for x in range(T):
                is_collar = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
                gx = (x // 2) % 7 if is_collar else (x // 2)
                gy = (y // 2) % 7 if is_collar else (y // 2)
                hv = h2(gx, gy, 1217 + (0 if is_collar else j * 23))
                if hv < 38:
                    col = c_ash_d
                elif hv < 68:
                    col = c_cind_d if ((x + y) % 2 == 0) else c_rust
                elif hv < 148:
                    col = c_ash_a
                elif hv < 196:
                    col = c_tephra
                elif hv < 234:
                    col = c_ash_b
                else:
                    col = c_grav_w
                arr[y, x] = col

        # 2. Two compacted Goron cart/foot tread bands entering/exiting cleanly at y=4 and y=10
        for x in range(T):
            in_mid = 4 <= x <= 11
            yr1 = 4 + (dy1 if in_mid else 0)
            yr2 = 10 + (dy2 if in_mid else 0)

            # Upper compacted ash rut + warm basalt-gravel ridge below
            if not (6 + (j % 3) <= x <= 7 + (j % 3)):
                spx(arr, x, yr1 - 1, c_rut if (x % 3 == 1) else c_ash_d)
                spx(arr, x, yr1, c_ash_a if (x % 2 == 0) else c_rust)
                spx(arr, x, yr1 + 1, c_grav_w if (x % 3 == 0) else c_ash_b)

            # Lower compacted ash rut + warm tephra shoulder
            if not (5 + ((j * 2) % 4) <= x <= 6 + ((j * 2) % 4)):
                spx(arr, x, yr2 - 1, c_cind_d if (x % 3 == 0) else c_ash_d)
                spx(arr, x, yr2, c_tephra if (x % 2 == 0) else c_ash_b)
                spx(arr, x, yr2 + 1, c_grav_w if ((x + 1) % 3 == 0) else c_tephra)

        # 3. Subtle 2x2 rounded cinder & grey basalt pebbles strictly inside x=3..11, y=3..12
        for px_p, py_p, is_cinder in pebbles:
            if 3 <= px_p <= 11 and 3 <= py_p <= 11:
                arr[py_p, px_p] = c_cind_hi if is_cinder else c_peb_m
                arr[py_p, px_p + 1] = c_grav_w if is_cinder else c_ash_b
                arr[py_p + 1, px_p] = c_rust if is_cinder else c_tephra
                arr[py_p + 1, px_p + 1] = c_cind_d if is_cinder else c_rut

        # 1px sunlit basalt glint ensuring 16/16 distinct subcells
        ux = 3 + ((j * 5) % 9)
        uy = 3 + ((j * 3) % 9)
        arr[uy, ux] = c_peb_hi

        return arr

    subcells = [paint_subcell(j) for j in range(16)]
    return assemble_master_64(subcells)


# ===========================================================================
# 3. GERUDO-DESERT-SAND — Golden Ochre Dunes & Warm Terracotta Shadow Troughs
# ===========================================================================

def build_gerudo_desert_sand_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam Gerudo desert wind-swept golden ochre sand dunes.

    - Palette window (`cha[6..7]`, `brick[6]`, `rooftile[5..6]`, `aka[6..7]`, `cedar[5..6]`,
      `floorwood[5]`, `cream[3]`, `yellow[4]`, `orange[5]`):
      Oklab L = 73.8 (`#d0a068`) .. 88.9 (`#ecdb95`) -> dL = 15.1 <= 17.0!
    - Gentle horizontal breeze ripples with warm terracotta shadow troughs (`brick[6]`/`cha[6]`/`aka[6]`)
      cushioned smoothly into sunlit golden-ochre dune crests (`std <= 11.0`, `grad <= 8.5`, `dL <= 17`).
    """
    c_trough_d = R["cha"][6]        # #d0a068 (L=73.8, Y=168) deep warm ochre-terracotta trough
    c_terra    = R["brick"][6]      # #dc9c74 (L=74.6, Y=171) warm Gerudo terracotta shadow trough
    c_amber    = R["rooftile"][5]   # #e0a04c (L=75.2, Y=170) rich golden-amber desert sand
    c_apricot  = R["aka"][6]        # #e0a070 (L=75.7, Y=174) warm terracotta-apricot sand drift
    c_ochre    = R["cedar"][5]      # #d2ac78 (L=76.6, Y=177) warm tan-ochre leeward slope
    c_gold_m   = R["floorwood"][5]  # #dcb070 (L=78.3, Y=182) warm golden-ochre transition slope
    c_buff     = R["cream"][3]      # #cdbd92 (L=80.1, Y=189) soft sunlit desert buff bridge
    c_dune_a   = R["cha"][7]        # #e8c890 (L=84.7, Y=203) primary golden-ochre dune body
    c_dune_b   = R["cedar"][6]      # #e6c898 (L=84.7, Y=203) warm sun-baked rose-ochre sand
    c_sun_g    = R["yellow"][4]     # #ecd060 (L=86.0, Y=204) sunlit golden desert windward slope
    c_crest_a  = R["orange"][5]     # #f6cc7c (L=86.5, Y=207) luminous golden-amber ripple crest
    c_crest_b  = R["aka"][7]        # #f0cc9c (L=86.5, Y=209) warm sunlit peach-gold ripple crest
    c_gleam    = R["rooftile"][6]   # #ecdb95 (L=88.9, Y=216) wind-swept golden sand highlight

    # Per-subcell breeze ripple geometry:
    # (dy1_mid, dy2_mid, break_x1, break_x2, drift_xy)
    dune_layouts: list[tuple[int, int, int, int, tuple[int, int]]] = [
        (0,  0,  7,  10, (5, 7)),    # b00: calm Gerudo breeze ripples
        (1,  0,  6,  9,  (10, 7)),   # b01
        (0, -1,  8,  5,  (4, 6)),    # b02
        (-1, 0,  9,  7,  (9, 8)),    # b03
        (0,  1,  5,  10, (10, 6)),   # b04
        (1, -1,  7,  6,  (5, 8)),    # b05
        (-1, 1,  6,  8,  (9, 7)),    # b06
        (0,  0,  9,  5,  (4, 7)),    # b07
        (1,  0,  8,  10, (11, 7)),   # b08
        (0, -1,  5,  7,  (6, 6)),    # b09
        (-1, 0,  7,  9,  (10, 8)),   # b10
        (0,  1,  8,  6,  (4, 8)),    # b11
        (1,  1,  6,  9,  (8, 7)),    # b12
        (-1, -1, 9,  6,  (5, 6)),    # b13
        (0,  0,  5,  8,  (9, 6)),    # b14
        (1, -1,  10, 7,  (4, 9)),    # b15
    ]

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        dy1, dy2, gx1, gx2, (dx_p, dy_p) = dune_layouts[j]

        # 1. Calm wind-swept golden ochre sand base (4x2 soft horizontal wind-grain bands)
        for y in range(T):
            for x in range(T):
                is_collar = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
                kx = 0 if is_collar else (x // 4)
                ky = (y // 2) % 7 if is_collar else (y // 2)
                hv = h2(kx, ky, 1301 + (0 if is_collar else j * 29))
                if hv < 55:
                    col = c_dune_b
                elif hv < 95 and not is_collar:
                    col = c_sun_g
                elif hv > 226 and not is_collar:
                    col = c_gold_m
                else:
                    col = c_dune_a
                arr[y, x] = col

        # 2. Two gentle horizontal breeze ripples with warm terracotta shadow troughs
        #    Locked at y=4 and y=11 on x in {0..2, 13..15} so cross-seam delta is ~0!
        for x in range(T):
            in_mid = 4 <= x <= 11
            yr1 = 4 + (dy1 if in_mid else 0)
            yr2 = 11 + (dy2 if in_mid else 0)

            # Upper breeze ripple: subtle terracotta trough (yr1-1) -> cushion (yr1) -> golden crest (yr1+1)
            if not (gx1 <= x <= gx1 + 1):
                trough_c = c_terra if (x in (3, 9)) else (c_ochre if (x % 3 == 0) else c_gold_m)
                spx(arr, x, yr1 - 1, trough_c)
                spx(arr, x, yr1, c_buff if (x % 2 == 0) else c_dune_b)
                spx(arr, x, yr1 + 1, c_crest_a if (x % 2 == 0) else c_sun_g)
                if x == 5:
                    spx(arr, x, yr1 + 1, c_gleam)

            # Lower breeze ripple: warm terracotta shadow trough -> sunlit golden-ochre crest
            if not (gx2 <= x <= gx2 + 1):
                trough2_c = c_apricot if (x in (4, 11)) else (c_gold_m if (x % 2 == 0) else c_buff)
                spx(arr, x, yr2 - 1, trough2_c)
                spx(arr, x, yr2, c_dune_b if (x % 2 == 1) else c_buff)
                spx(arr, x, yr2 + 1, c_crest_b if (x % 2 == 1) else c_crest_a)

        # 3. Subtle 2x1 wind-blown terracotta-ochre pebble/grain pocket + sunlit gleam
        if 3 <= dx_p <= 11 and 5 <= dy_p <= 9:
            arr[dy_p, dx_p] = c_ochre
            arr[dy_p, dx_p + 1] = c_terra
            arr[dy_p + 1, dx_p] = c_crest_a

        # Guarantee 16/16 distinct subcells
        ux = 3 + ((j * 5) % 9)
        uy = 3 + ((j * 3) % 9)
        arr[uy, ux] = c_gleam

        return arr

    subcells = [paint_subcell(j) for j in range(16)]
    return assemble_master_64(subcells)


# ===========================================================================
# 4. RITO-ALPINE-SNOW — Crisp Sunlit Alpine Snowfield & Blue-Lavender Wind Drifts
# ===========================================================================

def build_rito_alpine_snow_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam Hebra / Rito crisp sunlit alpine snowfield.

    - Palette window (`tile[6]`, `coolwhite[3..5]`, `white[3..6]`, `glass[6]`):
      Oklab L = 82.3 (`#b8c8d0`) .. 98.5 (`#fcfaf4`) -> dL = 16.2 <= 17.0!
    - Subtle blue-lavender wind drifts (`white[3]` `#d0ccd4`, `coolwhite[3]` `#c4cad6`, `tile[6]`)
      cushioned gently into crisp sunlit compacted snow (`coolwhite[4..5]`, `white[4..6]`),
      `std <= 11.0`, `grad <= 8.5`, `dL <= 17.0`, `seam_ratio <= 1.0`, distinct 16/16.
    """
    c_frost_b = R["tile"][6]       # #b8c8d0 (L=82.3, Y=196) cool alpine blue drift hollow
    c_drift_b = R["coolwhite"][3]  # #c4cad6 (L=83.8, Y=202) silver-blue snowdrift shade
    c_lav_shd = R["white"][3]      # #d0ccd4 (L=85.1, Y=206) blue-lavender alpine wind-drift shadow
    c_ice_gl  = R["glass"][6]      # #c4e0e4 (L=88.7, Y=216) crisp icy alpine frost sheen
    c_lav_mid = R["white"][4]      # #e4e0e2 (L=91.0, Y=225) soft pale lavender compacted snow
    c_snow_m  = R["coolwhite"][4]  # #dde2e8 (L=91.1, Y=225) primary compacted alpine snow body
    c_snow_w  = R["white"][5]      # #f2eeea (L=95.1, Y=239) warm sunlit snowfield slope
    c_snow_hi = R["coolwhite"][5]  # #eef2f2 (L=95.8, Y=241) crisp sunlit alpine snow crest
    c_powder  = R["white"][6]      # #fcfaf4 (L=98.5, Y=250) gleaming sunlit snow powder highlight

    # Per-subcell snowdrift layouts:
    # (dy1_mid, dy2_mid, gap1_x, gap2_x, pocket_xy, lav_bias)
    snow_layouts: list[tuple[int, int, int, int, tuple[int, int], bool]] = [
        (0,  0,  8,  5,  (5, 7),  True),   # b00
        (1,  0,  6,  9,  (10, 7), False),  # b01
        (0, -1,  9,  6,  (4, 6),  True),   # b02
        (-1, 0,  7,  10, (9, 8),  False),  # b03
        (0,  1,  5,  8,  (10, 6), True),   # b04
        (1, -1,  8,  6,  (5, 8),  False),  # b05
        (-1, 1,  6,  9,  (9, 7),  True),   # b06
        (0,  0,  10, 5,  (4, 7),  False),  # b07
        (1,  0,  7,  9,  (11, 7), True),   # b08
        (0, -1,  5,  8,  (6, 6),  False),  # b09
        (-1, 0,  8,  10, (10, 8), True),   # b10
        (0,  1,  9,  6,  (4, 8),  False),  # b11
        (1,  1,  6,  8,  (8, 7),  True),   # b12
        (-1, -1, 9,  5,  (5, 6),  False),  # b13
        (0,  0,  5,  9,  (9, 6),  True),   # b14
        (1, -1,  10, 7,  (4, 9),  False),  # b15
    ]

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        dy1, dy2, gx1, gx2, (px_s, py_s), lav_bias = snow_layouts[j]

        # 1. Gentle compacted sunlit alpine snowfield base (4x2 soft wind-packed clusters)
        for y in range(T):
            for x in range(T):
                is_collar = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
                kx = 0 if is_collar else (x // 4)
                ky = (y // 2) % 7 if is_collar else (y // 2)
                hv = h2(kx, ky, 1409 + (0 if is_collar else j * 31))
                if hv < 120:
                    col = c_snow_m
                elif hv < 195:
                    col = c_lav_mid if (lav_bias and not is_collar) else c_snow_m
                elif hv < 238:
                    col = c_snow_w
                else:
                    col = c_snow_hi
                arr[y, x] = col

        # 2. Two subtle blue-lavender wind drifts locked at y=4 and y=11 on x in {0..2, 13..15}
        for x in range(T):
            in_mid = 4 <= x <= 11
            yr1 = 4 + (dy1 if in_mid else 0)
            yr2 = 11 + (dy2 if in_mid else 0)

            if not (gx1 <= x <= gx1 + 1):
                shd1 = c_lav_shd if (x % 2 == 0) else (c_drift_b if x == 5 else c_ice_gl)
                spx(arr, x, yr1 - 1, shd1)
                spx(arr, x, yr1, c_lav_mid if (x % 2 == 1) else c_snow_m)
                spx(arr, x, yr1 + 1, c_snow_w if (x % 3 == 0) else c_snow_m)

            if not (gx2 <= x <= gx2 + 1):
                shd2 = c_lav_shd if ((x + 1) % 2 == 0) else c_ice_gl
                spx(arr, x, yr2 - 1, shd2)
                spx(arr, x, yr2, c_snow_m if (x % 2 == 0) else c_lav_mid)
                spx(arr, x, yr2 + 1, c_snow_hi if (x == 7) else (c_snow_w if (x % 2 == 0) else c_snow_m))

        # 3. Compacted alpine frost-crust dimple (2x2 soft snow hollow) strictly inside 3..11 x 5..9
        if 3 <= px_s <= 11 and 5 <= py_s <= 9:
            arr[py_s, px_s] = c_ice_gl
            arr[py_s, px_s + 1] = c_lav_shd
            arr[py_s + 1, px_s] = c_snow_hi
            arr[py_s + 1, px_s + 1] = c_powder

        # Guarantee 16/16 byte-distinct subcells
        ux = 3 + ((j * 5) % 9)
        uy = 3 + ((j * 3) % 9)
        arr[uy, ux] = c_powder

        return arr

    subcells = [paint_subcell(j) for j in range(16)]
    return assemble_master_64(subcells)


# ===========================================================================
# 5. FENCE 1: ZORA-CRYSTAL-RAIL (16-Mask Cardinal Autotile, N=1,E=2,S=4,W=8)
# ===========================================================================

def draw_zora_crystal_rail(mask: int, R: dict[str, list[Color]]) -> np.ndarray:
    """Sculpted silver-blue Zora palace balustrade with luminous turquoise crystal post caps
    and sleek curved 3/4 top rail.

    - Crisp 3/4 top rail plane (`y=3..5`, 3px tall!) + open aquatic lyre balusters (`y=6..10`)
      + carved silver-turquoise plinth (`y=11..13`) + soft blue-slate drop shadow (`y=14`).
    - Exact 4-way seam profiles:
      * E-W (`x=0` when W=1, `x=15` when E=1): `y=3..14` opaque (`y=0..2, 15` alpha=0).
      * S-N (`y=0` when N=1, `y=15` when S=1): `x=5..11` opaque (`x=0..4, 12..15` alpha=0).
    """
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_d   = R["tile"][1]       # #2c3858 soft Zora blue-slate floor drop shadow
    sh_s   = R["tile"][2]       # #3e5070 softer corner penumbra
    sv_out = R["tile"][2]       # #3e5070 sculpted dark silver-blue contour
    sv_drk = R["tile"][4]       # #7088a0 shaded silver-blue bevel
    sv_mid = R["tile"][5]       # #92a8b8 polished silver-blue body
    sv_lit = R["tile"][6]       # #b8c8d0 bright silver-blue rail plane
    sv_prl = R["coolwhite"][4]  # #dde2e8 luminous pearl-silver top highlight
    sv_gle = R["coolwhite"][5]  # #eef2f2 apex pearl gleam

    cr_out = R["teal"][1]       # #144a50 deep crystal setting contour
    cr_drk = R["teal"][2]       # #20706c dark turquoise crystal facet
    cr_mid = R["teal"][3]       # #3c9888 rich Zora turquoise crystal body
    cr_lit = R["teal"][4]       # #6cbca0 glowing turquoise crystal highlight
    cr_hi  = R["teal"][5]       # #a4dcc0 bright seafoam crystal facet
    aq_hi  = R["glass"][6]      # #c4e0e4 aqua crystal catchlight

    def paint_ew_col(x: int) -> None:
        # Open aquatic arch windows at x in {2,3, 7,8, 12,13}; solid curved balusters at {0,1, 4,5,6, 9,10,11, 14,15}
        is_arch = x in (2, 3, 7, 8, 12, 13)
        wave_crest = x in (4, 5, 10, 11)

        # 1) Sleek curved 3/4 Silver-Pearl Top Rail (y=3..5, 3px tall, + subtle 1px wave crest at y=2 interior)
        if wave_crest:
            spx(arr, x, 2, aq_hi if x in (4, 10) else sv_lit)
        spx(arr, x, 3, sv_prl if wave_crest else sv_out)
        spx(arr, x, 4, sv_gle if wave_crest else (cr_lit if x in (1, 8, 14) else sv_prl))
        spx(arr, x, 5, sv_lit if not is_arch else sv_mid)

        # 2) Sculpted Zora Lyre/Fin Balusters & Curved Arch Spandrels (y=6..10)
        if is_arch:
            spx(arr, x, 6, sv_drk)  # upper curved arch spandrel
            # y=7..9 genuine open palace balustrade window (alpha=0)
            spx(arr, x, 10, sv_lit)  # lower 3/4 plinth coping top
        else:
            left_edge = x in (0, 4, 9, 14)
            center_fin = x in (5, 10)
            spx(arr, x, 6, sv_drk)
            spx(arr, x, 7, aq_hi if left_edge else (cr_lit if center_fin else sv_mid))
            spx(arr, x, 8, sv_prl if left_edge else (cr_hi if center_fin else sv_drk))
            spx(arr, x, 9, sv_lit if left_edge else (cr_mid if center_fin else sv_drk))
            spx(arr, x, 10, sv_prl if left_edge else sv_lit)

        # 3) Carved Silver-Turquoise Plinth Base (y=11..13) + Soft Drop Shadow (y=14)
        spx(arr, x, 11, sv_mid if not is_arch else sv_lit)
        spx(arr, x, 12, cr_mid if (x % 4 in (1, 2)) else sv_drk)
        spx(arr, x, 13, sv_out)
        spx(arr, x, 14, sh_d)

    def paint_ns_row(y: int, *, east_arm: bool = False) -> None:
        # 6px-wide sculpted 3/4 silver-blue balustrade spine (x=5..10) + east shadow (x=11)
        gem_row = (y % 5 == 2)
        arch_dip = (y % 5 == 4)
        spx(arr, 5, y, sv_out)
        if gem_row:
            spx(arr, 6, y, aq_hi)
            spx(arr, 7, y, cr_hi)
            spx(arr, 8, y, cr_mid)
        elif arch_dip:
            spx(arr, 6, y, sv_lit)
            spx(arr, 7, y, sv_mid)
            spx(arr, 8, y, sv_drk)
        else:
            spx(arr, 6, y, sv_gle)
            spx(arr, 7, y, sv_prl)
            spx(arr, 8, y, sv_lit)
        spx(arr, 9, y, cr_mid if gem_row else sv_drk)
        spx(arr, 10, y, sv_out)

        if east_arm and 3 <= y <= 13:
            if y == 3:
                spx(arr, 9, y, sv_out)
                spx(arr, 10, y, sv_out)
                spx(arr, 11, y, sv_prl)
            elif y == 4:
                spx(arr, 9, y, sv_prl)
                spx(arr, 10, y, aq_hi)
                spx(arr, 11, y, sv_gle)
            elif y == 5:
                spx(arr, 9, y, sv_lit)
                spx(arr, 10, y, sv_mid)
                spx(arr, 11, y, sv_lit)
            elif 6 <= y <= 9:
                spx(arr, 11, y, sv_drk if y == 6 else cr_mid)
            elif y in (10, 11):
                spx(arr, 10, y, sv_lit)
                spx(arr, 11, y, sv_prl if y == 10 else sv_mid)
            elif y == 12:
                spx(arr, 10, y, cr_mid)
                spx(arr, 11, y, sv_drk)
            else:
                spx(arr, 11, y, sv_out)
        else:
            spx(arr, 11, y, sh_d)

    def paint_crystal_post() -> None:
        # Sculpted Zora pedestal post with faceted luminous turquoise crystal finial cap!
        cy0 = 2 if n else 1
        cx0 = 5 if (n and s and not w) else 4

        # 1) Glowing faceted turquoise crystal post cap (y=cy0..4)
        fpx(arr, cx0 + 1, cy0, 10, cy0 + 1, cr_out)
        if not n:
            spx(arr, 6, 1, aq_hi)
            spx(arr, 7, 1, cr_hi)
            spx(arr, 8, 1, cr_mid)
        fpx(arr, cx0, 2, 11, 5, cr_out)
        # 3/4 faceted turquoise jewel top plane (3px tall: y=2..4)
        spx(arr, cx0 + 1, 2, sv_gle)
        spx(arr, cx0 + 2, 2, aq_hi)
        spx(arr, 7, 2, cr_hi)
        spx(arr, 8, 2, cr_lit)
        spx(arr, 9, 2, cr_mid)

        spx(arr, cx0 + 1, 3, aq_hi)
        spx(arr, cx0 + 2, 3, cr_hi)
        spx(arr, 7, 3, cr_lit)
        spx(arr, 8, 3, cr_mid)
        spx(arr, 9, 3, cr_drk)

        # Silver-pearl collar ring cradling the crystal at y=4
        spx(arr, cx0, 4, sv_out)
        spx(arr, cx0 + 1, 4, sv_gle)
        spx(arr, cx0 + 2, 4, sv_prl)
        spx(arr, 7, 4, sv_lit)
        spx(arr, 8, 4, sv_mid)
        spx(arr, 9, 4, sv_drk)
        spx(arr, 10, 4, sv_out)

        if w:
            spx(arr, cx0, 4, sv_prl)
            spx(arr, cx0, 5, sv_lit)
        if e:
            spx(arr, 9, 4, sv_prl)
            spx(arr, 10, 4, aq_hi)
            spx(arr, 10, 5, sv_mid)

        # 2) Sculpted silver-blue pedestal shaft & plinth when not continuing south
        if not s:
            for y in range(5, 11):
                spx(arr, 4, y, sv_out)
                spx(arr, 5, y, sv_prl if y < 9 else sv_lit)
                spx(arr, 6, y, aq_hi if y in (6, 7) else sv_prl)
                spx(arr, 7, y, cr_lit if y in (7, 8) else sv_lit)
                spx(arr, 8, y, cr_mid if y in (7, 8) else sv_mid)
                spx(arr, 9, y, sv_drk)
                spx(arr, 10, y, sv_out)
            for y in (11, 12):
                spx(arr, 4, y, sv_out)
                spx(arr, 5, y, sv_prl if y == 11 else sv_mid)
                spx(arr, 6, y, sv_lit if y == 11 else cr_lit)
                spx(arr, 7, y, sv_lit if y == 11 else cr_mid)
                spx(arr, 8, y, sv_mid if y == 11 else cr_drk)
                spx(arr, 9, y, sv_drk)
                spx(arr, 10, y, sv_out if not e else sv_drk)
            fpx(arr, 4, 13, 11, 14, sv_out)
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

    paint_crystal_post()

    if s:
        spx(arr, 6, 5, sv_gle)
        spx(arr, 7, 5, sv_prl)
        spx(arr, 8, 5, sv_lit)

    return arr


# ===========================================================================
# 6. FENCE 2: GORON-IRON-CHAIN-RAIL (16-Mask Cardinal Autotile, N=1..W=8)
# ===========================================================================

def draw_goron_iron_chain_rail(mask: int, R: dict[str, list[Color]]) -> np.ndarray:
    """Heavy bolted volcanic basalt bollards linked by forged dark-iron double chains /
    steel bars with warm rivets.

    - Crisp 3/4 forged steel top bar (`y=3..5`, 3px tall!) studded with warm Goron bronze-amber
      rivets + sagging heavy forged dark-iron chains (`y=7..12`) between bolted volcanic basalt
      half-stanchions (`x=0..1`, `x=14..15`) and massive corner/end basalt bollards (`x=4..10`).
    - Exact 4-way seam profiles:
      * E-W (`x=0` when W=1, `x=15` when E=1): `y=3..14` opaque (`y=0..2, 15` alpha=0).
      * S-N (`y=0` when N=1, `y=15` when S=1): `x=5..11` opaque (`x=0..4, 12..15` alpha=0).
    """
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_d   = R["kuro"][1]      # #201e30 grounded volcanic floor drop shadow
    sh_s   = R["tarmac"][0]    # #2a2838 soft corner ash shadow

    # Forged dark-iron & brushed steel bars/chains
    ir_out = R["kuro"][0]      # #14121f forged dark-iron contour (non-black!)
    ir_drk = R["steel"][1]     # #30303f dark forged iron underside
    ir_mid = R["steel"][2]     # #484a58 gunmetal iron bar face
    ir_lit = R["steel"][4]     # #848a92 sunlit brushed steel 3/4 top plane
    ir_hi  = R["steel"][5]     # #a8aeb0 bright steel edge bevel

    # Heavy volcanic basalt bollard stone
    bs_drk = R["tarmac"][1]    # #3a3848 shaded basalt face
    bs_mid = R["tarmac"][2]    # #434151 dressed volcanic basalt block
    bs_lit = R["tarmac"][3]    # #4c4a5a NW sunlit basalt bevel
    bs_cap = R["tarmac"][4]    # #565464 3/4 basalt bollard top plane

    # Warm forged copper/amber Goron rivets & collars
    rv_drk = R["orange"][1]    # #783420 warm bronze rivet seat
    rv_mid = R["orange"][3]    # #d07a2c warm glowing copper-amber rivet
    rv_hi  = R["orange"][4]    # #e8a448 bright warm rivet head catchlight

    # Sagging chain y-curve across x=2..13 (catenary dip)
    upper_chain_y = {2: 7, 3: 7, 4: 8, 5: 8, 6: 9, 7: 9, 8: 9, 9: 9, 10: 8, 11: 8, 12: 7, 13: 7}
    lower_chain_y = {2: 10, 3: 10, 4: 11, 5: 11, 6: 12, 7: 12, 8: 12, 9: 12, 10: 11, 11: 11, 12: 10, 13: 10}

    def paint_ew_col(x: int) -> None:
        in_stanchion = x in (0, 1, 14, 15)
        is_rivet = x in (1, 5, 10, 14)

        # 1) Crisp 3/4 Forged Steel Top Bar (y=3..5, 3px tall!)
        spx(arr, x, 3, rv_mid if is_rivet else ir_out)
        spx(arr, x, 4, rv_hi if is_rivet else (ir_hi if (x % 3 == 0) else ir_lit))
        spx(arr, x, 5, rv_drk if is_rivet else ir_mid)

        # 2) Heavy basalt-and-iron boundary stanchions at x=0..1, 14..15 (solid y=3..14 for 4-way seam!)
        #    + double sagging forged iron chains across open span x=2..13!
        if in_stanchion:
            left_lit = x in (0, 14)
            for y in range(6, 13):
                if y in (7, 10):
                    # Forged iron chain-ring collar + warm rivet
                    spx(arr, x, y, rv_hi if (y == 7 and x in (1, 14)) else (ir_lit if left_lit else ir_drk))
                else:
                    spx(arr, x, y, bs_lit if left_lit else bs_drk)
            spx(arr, x, 13, ir_out)
            spx(arr, x, 14, sh_d)
        else:
            # Open gap with upper & lower heavy forged iron chain links!
            cy1 = upper_chain_y[x]
            cy2 = lower_chain_y[x]
            link_hi = (x % 2 == 0)
            spx(arr, x, cy1, ir_hi if link_hi else ir_mid)
            spx(arr, x, cy1 + 1, ir_drk if link_hi else ir_out)

            spx(arr, x, cy2, ir_lit if not link_hi else ir_mid)
            spx(arr, x, cy2 + 1, ir_out)

            # Soft drop shadow along the volcanic ash road beneath top bar & chains
            spx(arr, x, 14, sh_d if (x % 2 == 0) else sh_s)

    def paint_ns_row(y: int, *, east_arm: bool = False) -> None:
        # 6px-wide N-S forged steel top bar & basalt bollard spine (x=5..10) + east shadow (x=11)
        bollard_band = (y % 6 in (0, 1))
        rivet_row = (y % 6 == 3)
        spx(arr, 5, y, ir_out)
        if bollard_band:
            spx(arr, 6, y, bs_cap)
            spx(arr, 7, y, bs_lit)
            spx(arr, 8, y, bs_mid)
            spx(arr, 9, y, bs_drk)
        elif rivet_row:
            spx(arr, 6, y, ir_hi)
            spx(arr, 7, y, rv_hi)
            spx(arr, 8, y, rv_mid)
            spx(arr, 9, y, ir_drk)
        else:
            spx(arr, 6, y, ir_hi)
            spx(arr, 7, y, ir_lit)
            spx(arr, 8, y, ir_mid)
            spx(arr, 9, y, ir_drk)
        spx(arr, 10, y, ir_out)

        if east_arm and 3 <= y <= 13:
            if y == 3:
                spx(arr, 9, y, ir_out)
                spx(arr, 10, y, ir_out)
                spx(arr, 11, y, ir_out)
            elif y == 4:
                spx(arr, 9, y, ir_lit)
                spx(arr, 10, y, rv_hi)
                spx(arr, 11, y, ir_lit)
            elif y == 5:
                spx(arr, 9, y, ir_mid)
                spx(arr, 10, y, rv_drk)
                spx(arr, 11, y, ir_mid)
            elif y in (7, 8, 10, 11):
                spx(arr, 11, y, ir_mid if y in (7, 10) else ir_out)
            else:
                spx(arr, 11, y, sh_s)
        else:
            spx(arr, 11, y, sh_d)

    def paint_basalt_bollard() -> None:
        # Heavy bolted volcanic basalt bollard with 3/4 iron-strapped cap & glowing warm rivets!
        cy0 = 2 if n else 1
        cx0 = 5 if (n and s and not w) else 4

        # 1) 3/4 Octagonal Basalt & Forged-Iron Bollard Cap (y=cy0..4, >=3px top plane!)
        fpx(arr, cx0, cy0, 11, 5, ir_out)
        fpx(arr, cx0 + 1, cy0 + 1, 10, 4, bs_cap)
        spx(arr, cx0 + 1, cy0 + 1, ir_hi)
        spx(arr, cx0 + 2, cy0 + 1, ir_lit)
        # Warm central Goron bronze rivet boss on top cap
        spx(arr, 7, cy0 + 1, rv_hi)
        spx(arr, 8, cy0 + 1, rv_mid)
        spx(arr, 9, cy0 + 2, bs_mid)

        # Heavy riveted iron collar strap at y=4
        spx(arr, cx0 + 1, 4, ir_lit)
        spx(arr, 6, 4, rv_hi)
        spx(arr, 7, 4, ir_mid)
        spx(arr, 8, 4, rv_mid)
        spx(arr, 9, 4, ir_drk)

        if w:
            spx(arr, cx0, 4, ir_lit)
            spx(arr, cx0, 5, ir_mid)
        if e:
            spx(arr, 10, 4, ir_lit)
            spx(arr, 10, 5, ir_mid)

        # 2) Massive basalt bollard body + lower riveted iron chain-anchor band when not s
        if not s:
            for y in range(5, 13):
                spx(arr, 4, y, ir_out)
                spx(arr, 10, y, ir_out)
                if y in (8, 9):
                    # Lower forged iron strap + warm copper-amber rivets
                    spx(arr, 5, y, ir_lit if y == 8 else ir_mid)
                    spx(arr, 6, y, rv_hi if y == 8 else rv_drk)
                    spx(arr, 7, y, ir_mid)
                    spx(arr, 8, y, rv_mid if y == 8 else rv_drk)
                    spx(arr, 9, y, ir_drk)
                else:
                    spx(arr, 5, y, bs_cap if y < 8 else bs_lit)
                    spx(arr, 6, y, bs_lit)
                    spx(arr, 7, y, bs_mid)
                    spx(arr, 8, y, bs_mid if y < 10 else bs_drk)
                    spx(arr, 9, y, bs_drk)
            fpx(arr, 4, 13, 11, 14, ir_out)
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

    paint_basalt_bollard()

    if s:
        spx(arr, 6, 5, ir_hi)
        spx(arr, 7, 5, ir_lit)
        spx(arr, 8, 5, ir_mid)

    return arr


# ===========================================================================
# 7. FENCE 3: GERUDO-SANDSTONE-WALL (16-Mask Cardinal Autotile, N=1..W=8)
# ===========================================================================

def draw_gerudo_sandstone_wall(mask: int, R: dict[str, list[Color]]) -> np.ndarray:
    """Low sun-baked Gerudo carved sandstone oasis courtyard wall with crenelated 3/4 cap rim
    and turquoise tile inset frieze.

    - Crisp crenelated 3/4 sandstone coping rim (`y=2..5`, >=3px top plane!) + recessed
      turquoise-and-gold glazed geometric tile frieze (`y=6..9`) + sun-baked sandstone ashlar
      plinth (`y=10..13`) + warm desert drop shadow (`y=14`).
    - Exact 4-way seam profiles:
      * E-W (`x=0` when W=1, `x=15` when E=1): `y=3..14` opaque (`y=0..2, 15` alpha=0).
      * S-N (`y=0` when N=1, `y=15` when S=1): `x=5..11` opaque (`x=0..4, 12..15` alpha=0).
    """
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_d   = R["soil"][2]       # #604034 warm sun-baked desert drop shadow
    sh_s   = R["soil"][3]       # #7e5c44 softer warm sand penumbra

    # Sun-baked Gerudo carved sandstone
    ss_out = R["cha"][2]        # #5a2e33 deep warm terracotta-sandstone contour
    ss_jnt = R["cha"][3]        # #77423a carved ashlar mortar / under-coping shadow
    ss_drk = R["cha"][4]        # #95593f shaded sandstone face
    ss_mid = R["cha"][5]        # #b47a4c warm sun-baked Gerudo sandstone block
    ss_lit = R["cha"][6]        # #d0a068 sunlit ochre sandstone coping front
    ss_top = R["cha"][7]        # #e8c890 broad 3/4 sandstone cap plane
    ss_hi  = R["cream"][5]      # #f2e8c4 gleaming sun-bleached merlon crest
    gd_acc = R["yellow"][3]     # #d4ac38 Gerudo desert gold frieze divider

    # Turquoise oasis glazed tile frieze
    tq_drk = R["teal"][2]       # #20706c shaded glazed turquoise tile
    tq_mid = R["teal"][3]       # #3c9888 rich oasis turquoise tile body
    tq_lit = R["teal"][4]       # #6cbca0 bright turquoise diamond tile
    tq_hi  = R["teal"][5]       # #a4dcc0 sunlit turquoise glaze catchlight

    def paint_ew_col(x: int) -> None:
        # Crenelated Gerudo stepped merlons at x in {2..5, 10..13} (strictly interior so x=0,15 lock at y=3..14!)
        in_merlon = x in (2, 3, 4, 5, 10, 11, 12, 13)
        merlon_l = x in (2, 10)
        merlon_r = x in (5, 13)

        # 1) Crenelated 3/4 Sandstone Cap Rim (y=2..5, >= 3px top plane!)
        if in_merlon:
            spx(arr, x, 2, ss_drk if merlon_r else ss_hi)
            spx(arr, x, 3, ss_hi if merlon_l else ss_top)
        else:
            spx(arr, x, 3, ss_drk)
        spx(arr, x, 4, ss_hi if (in_merlon and not merlon_r) else ss_top)
        spx(arr, x, 5, ss_lit if (x % 4 != 3) else ss_mid)

        # 2) Recessed Turquoise & Gold Glazed Tile Inset Frieze (y=6..9)
        spx(arr, x, 6, ss_jnt)  # crisp overhang shadow under 3/4 sandstone coping
        frieze_mod = x % 4
        if frieze_mod == 0:
            # Carved golden-sandstone vertical frieze divider
            spx(arr, x, 7, gd_acc)
            spx(arr, x, 8, ss_lit)
            spx(arr, x, 9, ss_drk)
        elif frieze_mod == 1:
            spx(arr, x, 7, tq_hi)
            spx(arr, x, 8, tq_lit)
            spx(arr, x, 9, tq_mid)
        elif frieze_mod == 2:
            spx(arr, x, 7, tq_lit)
            spx(arr, x, 8, gd_acc)  # tiny golden Gerudo diamond boss inside turquoise frieze!
            spx(arr, x, 9, tq_mid)
        else:
            spx(arr, x, 7, tq_mid)
            spx(arr, x, 8, tq_drk)
            spx(arr, x, 9, tq_drk)

        # 3) Carved Sun-Baked Sandstone Ashlar Base (y=10..13) + Warm Drop Shadow (y=14)
        ashlar_joint = (x % 6 == 4)
        spx(arr, x, 10, ss_mid if ashlar_joint else ss_top)
        spx(arr, x, 11, ss_jnt if ashlar_joint else ss_lit)
        spx(arr, x, 12, ss_jnt if ashlar_joint else ss_mid)
        spx(arr, x, 13, ss_out)
        spx(arr, x, 14, sh_d)

    def paint_ns_row(y: int, *, east_arm: bool = False) -> None:
        # 6px-wide N-S Gerudo sandstone courtyard wall (x=5..10) + east shadow (x=11)
        merlon_gap = (y % 5 == 2)
        frieze_gem = (y % 5 in (0, 3))
        spx(arr, 5, y, ss_jnt)
        if merlon_gap:
            spx(arr, 6, y, ss_top)
            spx(arr, 7, y, ss_lit)
            spx(arr, 8, y, ss_mid)
        else:
            spx(arr, 6, y, ss_hi)
            spx(arr, 7, y, ss_top)
            spx(arr, 8, y, tq_lit if frieze_gem else ss_lit)
        # East wall face shows turquoise glazed inset frieze strip
        spx(arr, 9, y, tq_mid if frieze_gem else ss_drk)
        spx(arr, 10, y, ss_out)

        if east_arm and 3 <= y <= 13:
            if y == 3:
                spx(arr, 9, y, ss_drk)
                spx(arr, 10, y, ss_hi)
                spx(arr, 11, y, ss_top)
            elif y == 4:
                spx(arr, 9, y, ss_top)
                spx(arr, 10, y, ss_hi)
                spx(arr, 11, y, ss_top)
            elif y == 5:
                spx(arr, 9, y, ss_lit)
                spx(arr, 10, y, ss_lit)
                spx(arr, 11, y, ss_mid)
            elif y == 6:
                spx(arr, 10, y, ss_jnt)
                spx(arr, 11, y, ss_jnt)
            elif 7 <= y <= 9:
                spx(arr, 10, y, gd_acc if y == 7 else ss_lit)
                spx(arr, 11, y, tq_lit if y < 9 else tq_mid)
            elif y == 10:
                spx(arr, 10, y, ss_top)
                spx(arr, 11, y, ss_top)
            elif y in (11, 12):
                spx(arr, 10, y, ss_mid)
                spx(arr, 11, y, ss_lit if y == 11 else ss_mid)
            else:
                spx(arr, 11, y, ss_out)
        else:
            spx(arr, 11, y, sh_d)

    def paint_gerudo_bastion_post() -> None:
        # Stepped Gerudo sandstone corner bastion pier with 3/4 pyramidion cap & turquoise diamond tile!
        cy0 = 2 if n else 1
        cx0 = 5 if (n and s and not w) else 4

        # 1) 3/4 Stepped Sandstone Bastion Cap (y=cy0..4, >=3px top plane!)
        fpx(arr, cx0, cy0, 11, 5, ss_jnt)
        fpx(arr, cx0 + 1, cy0 + 1, 10, 4, ss_top)
        fpx(arr, cx0 + 1, cy0 + 1, 8, cy0 + 2, ss_hi)
        spx(arr, cx0 + 1, cy0 + 2, ss_hi)
        # Golden-turquoise inlay jewel set into top of bastion cap
        spx(arr, 7, cy0 + 2, tq_hi)
        spx(arr, 8, cy0 + 2, tq_mid)
        fpx(arr, cx0 + 1, 4, 10, 5, ss_lit)
        spx(arr, 9, 4, ss_mid)

        if n:
            for x in range(6, 9):
                spx(arr, x, 2, ss_hi if x == 6 else ss_top)
        if w:
            spx(arr, cx0, 4, ss_top)
            spx(arr, cx0, 5, ss_lit)
        if e:
            spx(arr, 9, 4, ss_top)
            spx(arr, 10, 4, ss_hi)
            spx(arr, 10, 5, ss_lit)

        # 2) South face of Gerudo bastion pier with recessed turquoise diamond tile medallion
        if not s:
            for y in range(5, 13):
                spx(arr, 4, y, ss_out)
                spx(arr, 10, y, ss_out if not e else ss_drk)
                if y == 5:
                    fpx(arr, 5, y, 10, y + 1, ss_jnt)
                elif y == 6:
                    spx(arr, 5, y, ss_top)
                    spx(arr, 6, y, gd_acc)
                    spx(arr, 7, y, tq_hi)
                    spx(arr, 8, y, gd_acc)
                    spx(arr, 9, y, ss_drk)
                elif y == 7:
                    spx(arr, 5, y, ss_lit)
                    spx(arr, 6, y, tq_hi)
                    spx(arr, 7, y, gd_acc)
                    spx(arr, 8, y, tq_mid)
                    spx(arr, 9, y, ss_drk)
                elif y == 8:
                    spx(arr, 5, y, ss_lit)
                    spx(arr, 6, y, gd_acc)
                    spx(arr, 7, y, tq_lit)
                    spx(arr, 8, y, gd_acc)
                    spx(arr, 9, y, ss_drk)
                elif y == 9:
                    fpx(arr, 5, y, 10, y + 1, ss_top)
                    spx(arr, 9, y, ss_mid)
                else:
                    spx(arr, 5, y, ss_lit if y < 12 else ss_mid)
                    spx(arr, 6, y, ss_lit if y == 10 else ss_mid)
                    spx(arr, 7, y, ss_mid)
                    spx(arr, 8, y, ss_mid if y == 10 else ss_drk)
                    spx(arr, 9, y, ss_drk)
            fpx(arr, 4, 13, 11, 14, ss_out)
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

    paint_gerudo_bastion_post()

    if s:
        spx(arr, 6, 4, ss_hi)
        spx(arr, 7, 4, ss_top)
        spx(arr, 8, 4, ss_lit)

    return arr


# ===========================================================================
# 8. FENCE 4: RITO-WOOD-DECK-RAIL (16-Mask Cardinal Autotile, N=1..W=8)
# ===========================================================================

def draw_rito_wood_deck_rail(mask: int, R: dict[str, list[Color]]) -> np.ndarray:
    """Warm alpine cedar timber cliff-deck railing with rope-lashed posts and carved
    feather-motif top beam.

    - Crisp 3/4 alpine cedar top beam (`y=3..5`, 3px tall!) inlaid with carved Rito white/sky
      feather chevrons + braided hemp rope lashings + sturdy cedar deck balusters & lower
      cliff-deck sill beam (`y=11..13`) + soft cool alpine shadow (`y=14`).
    - Exact 4-way seam profiles:
      * E-W (`x=0` when W=1, `x=15` when E=1): `y=3..14` opaque (`y=0..2, 15` alpha=0).
      * S-N (`y=0` when N=1, `y=15` when S=1): `x=5..11` opaque (`x=0..4, 12..15` alpha=0).
    """
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_d   = R["kawara"][3]     # #51597c soft cool alpine slate-blue shadow on snow
    sh_s   = R["coolwhite"][1]  # #8088a0 gentle snow penumbra

    # Warm alpine cedar timber
    cd_out = R["darkwood"][3]   # #462a28 dark seasoned cedar contour
    cd_drk = R["cedar"][1]      # #5a3b38 shaded cedar underside
    cd_mid = R["cedar"][3]      # #9a7048 warm planed alpine cedar face
    cd_warm = R["floorwood"][4] # #c48a48 rich golden-amber cedar heartwood
    cd_lit = R["cedar"][5]      # #d2ac78 sunlit 3/4 cedar beam top plane
    cd_hi  = R["cedar"][6]      # #e6c898 bright planed cedar top bevel

    # Braided golden hemp rope lashings
    rp_drk = R["straw"][1]      # #5f5230 shaded hemp rope twist
    rp_mid = R["straw"][3]      # #aa9c5c braided hemp cord
    rp_hi  = R["straw"][5]      # #e4dca4 sunlit hemp rope strand

    # Carved & painted Rito sky-feather motif accents
    ft_sky = R["glass"][5]      # #86b8c8 Rito sky-cyan feather vane
    ft_trq = R["teal"][4]       # #6cbca0 Rito turquoise feather accent
    ft_wht = R["coolwhite"][5]  # #eef2f2 crisp white Rito feather tip

    def paint_ew_col(x: int) -> None:
        # Solid cedar balusters at x in {0,1, 6,7,8,9, 14,15}; open deck windows at {2..5, 10..13}
        is_open = x in (2, 3, 4, 5, 10, 11, 12, 13)
        rope_col = x in (1, 7, 8, 14)
        feather_col = x in (3, 4, 11, 12)

        # 1) Carved Feather-Motif 3/4 Cedar Top Beam (y=3..5, 3px tall!)
        if rope_col:
            spx(arr, x, 3, rp_mid)
            spx(arr, x, 4, rp_hi if x in (1, 7) else rp_mid)
            spx(arr, x, 5, rp_drk)
        elif feather_col:
            # Carved Rito white & sky-cyan feather chevron inlaid into 3/4 cedar top beam!
            is_tip = x in (3, 11)
            spx(arr, x, 3, cd_out)
            spx(arr, x, 4, ft_wht if is_tip else ft_sky)
            spx(arr, x, 5, ft_trq if is_tip else cd_warm)
        else:
            spx(arr, x, 3, cd_out)
            spx(arr, x, 4, cd_hi if (x % 2 == 0) else cd_lit)
            spx(arr, x, 5, cd_warm if (x % 2 == 0) else cd_mid)

        # 2) Rope-Lashed Cedar Balusters & Diagonal Braced Deck Windows (y=6..10)
        if is_open:
            spx(arr, x, 6, cd_drk)
            # Diagonal carved timber wind-strut / taut rope line inside open window, keeping air open!
            if (x == 2 and True) or (x == 13):
                spx(arr, x, 7, rp_mid)
            elif x in (3, 12):
                spx(arr, x, 8, rp_hi)
            elif x in (4, 11):
                spx(arr, x, 9, rp_mid)
            spx(arr, x, 10, cd_lit)  # 3/4 lower deck sill top plane
        else:
            left_b = x in (0, 6, 14)
            mid_b = x in (7, 8)
            for y in range(6, 10):
                if y == 6 and mid_b:
                    # Criss-cross hemp rope lashing under top beam
                    spx(arr, x, y, rp_hi if x == 7 else rp_mid)
                elif y == 9 and rope_col:
                    spx(arr, x, y, rp_mid if x in (1, 7) else rp_drk)
                else:
                    spx(arr, x, y, cd_lit if left_b else (cd_warm if mid_b else cd_drk))
            spx(arr, x, 10, cd_hi if left_b else cd_lit)

        # 3) Cedar Cliff-Deck Sill Beam (y=11..13) + Soft Alpine Shadow (y=14)
        spx(arr, x, 11, rp_mid if rope_col else cd_mid)
        spx(arr, x, 12, cd_drk)
        spx(arr, x, 13, cd_out)
        spx(arr, x, 14, sh_d)

    def paint_ns_row(y: int, *, east_arm: bool = False) -> None:
        # 6px-wide N-S 3/4 alpine cedar top beam spine (x=5..10) + east shadow (x=11)
        lashed = (y % 5 == 2)
        feather = (y % 5 == 4)
        spx(arr, 5, y, cd_out)
        if lashed:
            spx(arr, 6, y, rp_hi)
            spx(arr, 7, y, rp_mid)
            spx(arr, 8, y, rp_drk)
        elif feather:
            spx(arr, 6, y, ft_wht)
            spx(arr, 7, y, ft_sky)
            spx(arr, 8, y, ft_trq)
        else:
            spx(arr, 6, y, cd_hi)
            spx(arr, 7, y, cd_lit)
            spx(arr, 8, y, cd_warm)
        spx(arr, 9, y, rp_drk if lashed else cd_drk)
        spx(arr, 10, y, cd_out)

        if east_arm and 3 <= y <= 13:
            if y == 3:
                spx(arr, 9, y, cd_out)
                spx(arr, 10, y, cd_out)
                spx(arr, 11, y, cd_out)
            elif y == 4:
                spx(arr, 9, y, cd_lit)
                spx(arr, 10, y, rp_hi)
                spx(arr, 11, y, ft_wht)
            elif y == 5:
                spx(arr, 9, y, cd_warm)
                spx(arr, 10, y, rp_drk)
                spx(arr, 11, y, ft_trq)
            elif 6 <= y <= 9:
                spx(arr, 11, y, cd_drk if y == 6 else rp_mid)
            elif y == 10:
                spx(arr, 10, y, cd_lit)
                spx(arr, 11, y, cd_lit)
            elif y in (11, 12):
                spx(arr, 10, y, cd_mid if y == 11 else cd_drk)
                spx(arr, 11, y, cd_mid if y == 11 else cd_drk)
            else:
                spx(arr, 11, y, cd_out)
        else:
            spx(arr, 11, y, sh_d)

    def paint_rito_totem_post() -> None:
        # Rope-lashed alpine cedar cliff-deck post with beveled 3/4 cap & Rito feather crest!
        cy0 = 2 if n else 1
        cx0 = 5 if (n and s and not w) else 4

        # 1) 3/4 Beveled Cedar Cap (y=cy0..4, >=3px top plane!)
        fpx(arr, cx0, cy0, 11, 5, cd_out)
        fpx(arr, cx0 + 1, cy0 + 1, 10, 4, cd_lit)
        spx(arr, cx0 + 1, cy0 + 1, cd_hi)
        spx(arr, cx0 + 2, cy0 + 1, cd_hi)
        # Carved Rito feather inlay on post crown
        spx(arr, 7, cy0 + 1, ft_wht)
        spx(arr, 8, cy0 + 1, ft_sky)
        spx(arr, 7, cy0 + 2, ft_sky)
        spx(arr, 8, cy0 + 2, ft_trq)
        fpx(arr, cx0 + 1, 4, 10, 5, cd_warm)
        spx(arr, 9, 4, cd_mid)

        if w:
            spx(arr, cx0, 4, rp_hi)
            spx(arr, cx0, 5, rp_mid)
        if e:
            spx(arr, 10, 4, rp_hi)
            spx(arr, 10, 5, rp_mid)

        # 2) Rope-lashed cedar post shaft + carved feather emblem when not continuing south
        if not s:
            for y in range(5, 13):
                spx(arr, 4, y, cd_out)
                spx(arr, 10, y, cd_out)
                if y in (5, 6, 10):
                    # Criss-cross braided golden hemp rope lashings around post
                    odd = (y % 2 == 1)
                    spx(arr, 5, y, rp_hi if odd else rp_mid)
                    spx(arr, 6, y, rp_mid if odd else rp_hi)
                    spx(arr, 7, y, rp_hi if odd else rp_drk)
                    spx(arr, 8, y, rp_mid)
                    spx(arr, 9, y, rp_drk)
                elif y in (7, 8):
                    # Painted Rito white/turquoise wing-feather motif on cedar post front
                    spx(arr, 5, y, cd_lit)
                    spx(arr, 6, y, ft_wht if y == 7 else ft_sky)
                    spx(arr, 7, y, ft_sky if y == 7 else ft_trq)
                    spx(arr, 8, y, cd_warm)
                    spx(arr, 9, y, cd_drk)
                else:
                    spx(arr, 5, y, cd_lit)
                    spx(arr, 6, y, cd_warm)
                    spx(arr, 7, y, cd_mid)
                    spx(arr, 8, y, cd_mid if y < 12 else cd_drk)
                    spx(arr, 9, y, cd_drk)
            fpx(arr, 4, 13, 11, 14, cd_out)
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

    paint_rito_totem_post()

    if s:
        spx(arr, 6, 4, cd_hi)
        spx(arr, 7, 4, cd_lit)
        spx(arr, 8, 4, cd_warm)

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


def bake_and_verify_regional_terrain(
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

    # 1. Verify 64x64 shared-seam master (`seam_delta <= 1.0`, `distinct == 16/16`, `dL <= max_oklab_dl`)
    seam_rep = verify_shared_seam_64(
        master_path,
        allowed_rgb,
        is_liquid=False,
        max_oklab_dl=max_oklab_dl,
        max_adj_dl=3.2,
        max_seam_ratio=1.0,
    )
    if not seam_rep.ok:
        raise AssertionError(f"{slug}_master64 failed verify_shared_seam_64: {seam_rep.errors}")
    if seam_rep.distinct_subcells != 16:
        raise AssertionError(
            f"{slug}_master64 expected 16 distinct subcells, got {seam_rep.distinct_subcells}"
        )
    if seam_rep.subcell_seam_ratio > 1.0:
        raise AssertionError(
            f"{slug}_master64 seam_ratio={seam_rep.subcell_seam_ratio:.2f} > 1.0"
        )

    # 2. Verify std, grad & Oklab L parity across ALL 16 subcells b00..b15 + full 64x64 master
    m_arr = np.asarray(master_64)
    m64_std, _m64_rng, m64_grad = array_contrast_metrics(m_arr)
    if m64_std > max_std or m64_grad > max_grad:
        raise AssertionError(
            f"{slug}_master64 exceeded contrast budget: std={m64_std:.2f}<={max_std}, grad={m64_grad:.2f}<={max_grad}"
        )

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

    # 4. Verify EVERY single PNG (1 master + 53 pack PNGs = 54 PNGs) with verify_sprite + verify_terrain_pack_dir
    all_pngs = [master_path, *sorted(rdir.glob("*.png"))]
    assert len(all_pngs) == 54, f"{slug}: expected 54 PNGs (1 master + 53 pack), got {len(all_pngs)}"
    for png_p in all_pngs:
        rep = verify_sprite(png_p, allowed_rgb, forbid_pure_black=True)
        if not rep.ok:
            raise AssertionError(f"{slug}/{png_p.name} failed verify_sprite: {rep.errors}")
        if rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise AssertionError(f"{slug}/{png_p.name} had palette/alpha/#000000 violations")

    ok, pack_metrics, errs = verify_terrain_pack_dir(rdir, kind="biome", palette_path=PALETTE_PATH)
    if not ok:
        raise AssertionError(f"{slug} failed verify_terrain_pack_dir: {errs}")
    assert pack_metrics["tiles"] == 53

    m255_std, _m255_rng, m255_grad = tile_contrast_metrics(rdir / "m_255.png")
    if m255_std > max_std or m255_grad > max_grad:
        raise AssertionError(
            f"{slug}/m_255.png exceeded budget: std={m255_std:.2f}<={max_std}, grad={m255_grad:.2f}<={max_grad}"
        )

    # 5. Strictly enforce green_px == 0 across master + all 53 output tiles
    green_px, first_green = count_green_grass_pixels(all_pngs, R)
    if green_px != 0:
        raise AssertionError(f"{slug} contains {green_px} forbidden green pixels (first: {first_green})!")

    b_max_std = max(b_stds)
    b_max_grad = max(b_grads)
    short_metrics = (
        f"seam={seam_rep.subcell_seam_ratio:.2f}<=1.0 | "
        f"std={b_max_std:.2f}<={max_std:.1f} | "
        f"grad={b_max_grad:.2f}<={max_grad:.1f} | "
        f"dL={seam_rep.oklab_dl_span:.1f}<={max_oklab_dl:.0f}"
    )
    metrics_str = (
        f"pv=0 av=0 #000=0 green_px=0 | distinct={seam_rep.distinct_subcells}/16 | "
        f"{short_metrics} | adj_dL={seam_rep.adj_oklab_dl:.2f}<=3.2 | "
        f"m_255(std={m255_std:.2f}, grad={m255_grad:.2f})"
    )
    print(f"[TERRAIN PASS] {slug:20s} | {metrics_str}")

    return {
        "slug": slug,
        "title": title,
        "master_64": master_64,
        "cells": cells,
        "bodies": bodies,
        "metrics_str": metrics_str,
        "short_metrics": short_metrics,
        "png_count": len(all_pngs),
    }


def bake_and_verify_regional_fence(
    *,
    slug: str,
    title: str,
    terrain_slug: str,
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
        f"3/4 top rail >=3px + drop shadow | unique_colors={len(unique_cols)} "
        f"(m_10={m10_rep.unique_colors}, m_15={m15_rep.unique_colors})"
    )
    print(f"[FENCE PASS]   {slug:20s} | {metrics_str}")

    return {
        "slug": slug,
        "title": title,
        "terrain_slug": terrain_slug,
        "tiles": tiles_im,
        "metrics_str": metrics_str,
        "png_count": 16,
    }


# ===========================================================================
# Dual-Context 3x Visual QA Sheet Renderer
#   - 4 Terrains: 4x4 continuous tiled block + organic 7x5 autotile island over
#     contrasting ground (Dual-Context A & B) + 24x32 Hero + metric labels
#   - 4 Fences: complete 5x4 closed courtyard enclosure + cross junction (T/+/corners/ends)
#     over matching regional terrain + 24x32 Hero + 16-mask 3x atlas!
# ===========================================================================

def _load_rpg_actors(charset_png: Path) -> tuple[Image.Image, Image.Image]:
    sheet = Image.open(charset_png).convert("RGBA")
    actor_a = sheet.crop((24, 64, 48, 96))
    actor_b = sheet.crop((96, 64, 120, 96))
    return actor_a, actor_b


def _make_dark_slate_contrast_bg(R: dict[str, list[Color]]) -> Image.Image:
    """Calm 16x16 dark charcoal-slate ground (zero green) for high-contrast bright-terrain halo inspection."""
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    arr[:, :] = R["tarmac"][1]  # #3a3848 (L=34.9)
    for tx, ty in ((2, 3), (10, 6), (5, 12), (13, 14)):
        arr[ty, tx] = R["tarmac"][0]
        arr[ty, (tx + 1) % T] = R["tarmac"][0]
    for tx, ty in ((7, 2), (14, 9), (3, 14)):
        arr[ty, tx] = R["tarmac"][2]
    return Image.fromarray(arr, "RGBA")


def _make_pale_limestone_contrast_bg(R: dict[str, list[Color]]) -> Image.Image:
    """Calm 16x16 pale warm-stone ground (zero green) for dark/mid-terrain halo inspection."""
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    arr[:, :] = R["pavement"][5]  # #b2aca8 (L=74.8)
    for tx, ty in ((2, 3), (10, 6), (5, 12), (13, 14)):
        arr[ty, tx] = R["pavement"][4]
        arr[ty, (tx + 1) % T] = R["pavement"][4]
    for tx, ty in ((7, 2), (14, 9), (3, 14)):
        arr[ty, tx] = R["pavement"][6]
    return Image.fromarray(arr, "RGBA")


def _make_warm_earth_contrast_bg(R: dict[str, list[Color]]) -> Image.Image:
    """Calm 16x16 deep earthy-terracotta ground (zero green) contrasting both pale stone & golden sand."""
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    arr[:, :] = R["earth"][1]  # #7e5c44 (L=50.4)
    for tx, ty in ((2, 3), (10, 6), (5, 12), (13, 14)):
        arr[ty, tx] = R["earth"][0]
        arr[ty, (tx + 1) % T] = R["earth"][0]
    for tx, ty in ((7, 2), (14, 9), (3, 14)):
        arr[ty, tx] = R["earth"][2]
    return Image.fromarray(arr, "RGBA")


def _render_4x4_tiled_block(
    bodies_16: list[Image.Image],
    actor_a: Image.Image,
) -> Image.Image:
    """Render a pure 4x4 continuous interior tiled block (64x64 -> 5x5 wrap check at 80x80) with Hero."""
    # Show 5x5 tile grid (4x4 full subcells + 1-tile wrap row/col on right/bottom) so cross-master
    # wrap continuity AND internal 4x4 subcell seams are simultaneously visible!
    w, h = 5, 5
    im = Image.new("RGBA", (w * T, h * T))
    for y in range(h):
        for x in range(w):
            im.paste(bodies_16[(y % 4) * 4 + (x % 4)], (x * T, y * T))
    im.alpha_composite(actor_a, (2 * T - 4, 2 * T - 10))
    return im


def _render_organic_7x5_island_scene(
    cells: dict[int, Image.Image],
    bodies_16: list[Image.Image],
    bg_16: Image.Image,
    actor_a: Image.Image,
    actor_b: Image.Image,
) -> Image.Image:
    """Render an organic 7x5 autotile island inside a 9x7 contrasting ground frame + 24x32 Hero."""
    w, h = 9, 7
    # Organic 7x5 island (x=1..7, y=1..5) exercising outer corners, inner concave corners,
    # 2-tile bay, peninsula tip, and wide 4x3 plaza heart!
    shape_7x5 = [
        [0, 1, 1, 1, 1, 0, 0],  # y=1 (4-wide north headland)
        [1, 1, 1, 1, 1, 1, 1],  # y=2 (full 7-wide organic span + east peninsula)
        [1, 1, 1, 1, 1, 1, 0],  # y=3 (6-wide main body + concave inner corner)
        [1, 1, 1, 1, 0, 1, 1],  # y=4 (cove notch at x=5 + SE spur)
        [0, 1, 1, 1, 0, 0, 1],  # y=5 (south shore + SE tip)
    ]
    grid = [[False] * w for _ in range(h)]
    for sy in range(5):
        for sx in range(7):
            if shape_7x5[sy][sx]:
                grid[sy + 1][sx + 1] = True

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
                if 0 <= nx < w and 0 <= ny < h and grid[ny][nx]:
                    m |= DIRS[name]
            cm = canon_mask(m)
            tile = bodies_16[(y % 4) * 4 + (x % 4)] if cm == 255 else cells[cm]
            im.alpha_composite(tile, (x * T, y * T))

    # 24x32 Hero standing clearly on the organic 7x5 island
    im.alpha_composite(actor_a, (3 * T - 4, 2 * T - 6))
    im.alpha_composite(actor_b, (6 * T - 4, 2 * T - 10))
    return im


def _render_fence_courtyard_scene(
    fence_tiles: dict[int, Image.Image],
    terrain_cells: dict[int, Image.Image],
    terrain_bodies: list[Image.Image],
    outer_bg_16: Image.Image | None,
    actor_a: Image.Image,
    actor_b: Image.Image,
) -> Image.Image:
    """Render complete 5x4 closed courtyard enclosure + cross/T/ends/isolated post over matching regional terrain."""
    w, h = 13, 6
    im = Image.new("RGBA", (w * T, h * T))

    # Either full regional terrain ground (Context A) or organic 11x5 regional plaza island on contrasting bg (Context B)
    for y in range(h):
        for x in range(w):
            if outer_bg_16 is None:
                im.paste(terrain_bodies[(y % 4) * 4 + (x % 4)], (x * T, y * T))
            else:
                im.paste(outer_bg_16, (x * T, y * T))

    if outer_bg_16 is not None:
        pgrid = [[(1 <= x <= 11 and 0 <= y <= 5) for x in range(w)] for y in range(h)]
        # Round corners of the regional island slightly at (1,0), (11,0), (1,5), (11,5)
        for cx, cy in ((1, 0), (11, 0), (1, 5), (11, 5)):
            pgrid[cy][cx] = False
        for y in range(h):
            for x in range(w):
                if not pgrid[y][x]:
                    continue
                m = 0
                for name, (dx, dy) in (
                    ("N", (0, -1)), ("E", (1, 0)), ("S", (0, 1)), ("W", (-1, 0)),
                    ("NE", (1, -1)), ("SE", (1, 1)), ("SW", (-1, 1)), ("NW", (-1, -1)),
                ):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and pgrid[ny][nx]:
                        m |= DIRS[name]
                cm = canon_mask(m)
                ptile = terrain_bodies[(y % 4) * 4 + (x % 4)] if cm == 255 else terrain_cells[cm]
                im.alpha_composite(ptile, (x * T, y * T))

    fgrid = [[False] * w for _ in range(h)]
    # 1) Complete 5x4 closed courtyard enclosure at x=1..5, y=1..4!
    #    Exercises NW(m_06), NE(m_12), SW(m_03), SE(m_09), E-W(m_10), N-S(m_05)!
    for x in range(1, 6):
        fgrid[1][x] = True
        fgrid[4][x] = True
    for y in range(1, 5):
        fgrid[y][1] = True
        fgrid[y][5] = True

    # 2) Connected East cross-junction wing attached at (5, 2) -> T-east(m_07) at (5,2),
    #    4-way cross (+, m_15) at (8,2), T-south(m_14) / T-north(m_11) / T-west(m_13),
    #    cardinal ends N(m_04), S(m_01), W(m_02), E(m_08), and isolated post(m_00) at (11, 1)!
    for x in range(6, 11):
        fgrid[2][x] = True          # horizontal beam through (8,2) -> E end m_08 at (10,2)
    for y in range(1, 5):
        fgrid[y][8] = True          # vertical cross-arm through (8,2) -> + m_15 at (8,2)!
    fgrid[1][7] = True              # makes (8,1) T-west/south + W end m_02 at (7,1)
    fgrid[4][9] = True              # makes (8,4) L/T + E end at (9,4)
    fgrid[1][11] = True             # isolated post m_00
    fgrid[3][11] = True             # N-end m_04
    fgrid[4][11] = True             # S-end m_01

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

    # Stamp 24x32 Hero inside the 5x4 closed courtyard + companion Hero beside the + cross junction!
    im.alpha_composite(actor_a, (3 * T - 4, 2 * T - 4))
    im.alpha_composite(actor_b, (9 * T - 2, 2 * T - 2))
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
        draw.rectangle(
            [ox - 1, oy + 12, ox + cell_px, oy + 13 + cell_px],
            fill=(56, 62, 78, 255),
            outline=(86, 96, 120, 255),
        )
        up = fence_tiles[m].resize((cell_px, cell_px), Image.Resampling.NEAREST)
        panel.alpha_composite(up, (ox, oy + 13))
    return panel


def render_w4_b5_qa_sheet_3x(
    terrain_results: list[dict[str, Any]],
    fence_results: list[dict[str, Any]],
    R: dict[str, list[Color]],
    out_png: Path,
) -> Path:
    scale = 3
    actor_a, actor_b = _load_rpg_actors(CHARSET_PATH)
    dark_slate_bg = _make_dark_slate_contrast_bg(R)
    pale_stone_bg = _make_pale_limestone_contrast_bg(R)
    warm_earth_bg = _make_warm_earth_contrast_bg(R)

    by_slug = {item["slug"]: item for item in terrain_results}

    row_cards: list[Image.Image] = []
    pad = 12
    head_h = 46

    # 1) 4 Regional Terrain Rows: 4x4 Tiled Block + Dual-Context Organic 7x5 Islands + 64x64 Master + Metric Labels
    for item in terrain_results:
        slug = item["slug"]
        title = item["title"]
        metrics_str = item["metrics_str"]
        short_metrics = item["short_metrics"]
        cells = item["cells"]
        bodies = item["bodies"]
        master_64 = item["master_64"]

        # Choose contrasting dual-context backgrounds so every edge pixel & zero-green-halo is stark!
        if slug == "goron-ash-road":
            bg_a, lbl_a = pale_stone_bg, "7x5 Island (Pale Limestone Bg)"
            bg_b, lbl_b = warm_earth_bg, "7x5 Island (Warm Terracotta Bg)"
        elif slug == "gerudo-desert-sand":
            bg_a, lbl_a = dark_slate_bg, "7x5 Island (Dark Basalt Bg)"
            bg_b, lbl_b = pale_stone_bg, "7x5 Island (Pale Stone Bg)"
        else:
            # zora-silver-stone & rito-alpine-snow (luminous light terrains)
            bg_a, lbl_a = dark_slate_bg, "7x5 Island (Dark Basalt Bg)"
            bg_b, lbl_b = warm_earth_bg, "7x5 Island (Warm Earth Bg)"

        tiled_4x4 = _render_4x4_tiled_block(bodies, actor_a)
        island_a = _render_organic_7x5_island_scene(cells, bodies, bg_a, actor_a, actor_b)
        island_b = _render_organic_7x5_island_scene(cells, bodies, bg_b, actor_a, actor_b)

        up_4x4 = tiled_4x4.resize((tiled_4x4.width * scale, tiled_4x4.height * scale), Image.Resampling.NEAREST)
        up_ia = island_a.resize((island_a.width * scale, island_a.height * scale), Image.Resampling.NEAREST)
        up_ib = island_b.resize((island_b.width * scale, island_b.height * scale), Image.Resampling.NEAREST)
        up_m64 = master_64.resize((64 * scale, 64 * scale), Image.Resampling.NEAREST)

        row_w = pad + up_4x4.width + pad + up_ia.width + pad + up_ib.width + pad + up_m64.width + pad
        row_h = head_h + max(up_ia.height, up_4x4.height, up_m64.height + 16) + pad

        rcard = Image.new("RGBA", (row_w, row_h), (24, 27, 36, 255))
        draw = ImageDraw.Draw(rcard)
        draw.rectangle([0, 0, row_w - 1, row_h - 1], outline=(62, 70, 90, 255))
        draw.text(
            (pad, 6),
            f"[TERRAIN] {slug} - {title}   [{short_metrics}]",
            fill=(238, 243, 252, 255),
        )
        draw.text((pad, 24), metrics_str, fill=(164, 218, 238, 255))

        x_cur = pad
        draw.text((x_cur, head_h - 13), "4x4 Tiled (+Wrap) + Hero:", fill=(215, 224, 240, 255))
        rcard.paste(up_4x4, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + up_4x4.width, head_h + up_4x4.height], outline=(86, 98, 124, 255))

        x_cur += up_4x4.width + pad
        rcard.paste(up_ia, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + up_ia.width, head_h + up_ia.height], outline=(78, 86, 108, 255))
        draw.rectangle([x_cur + 2, head_h + 2, x_cur + 218, head_h + 16], fill=(20, 24, 34, 220))
        draw.text((x_cur + 5, head_h + 3), lbl_a, fill=(242, 248, 240, 255))

        x_cur += up_ia.width + pad
        rcard.paste(up_ib, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + up_ib.width, head_h + up_ib.height], outline=(78, 86, 108, 255))
        draw.rectangle([x_cur + 2, head_h + 2, x_cur + 218, head_h + 16], fill=(20, 24, 34, 220))
        draw.text((x_cur + 5, head_h + 3), lbl_b, fill=(242, 248, 240, 255))

        x_cur += up_ib.width + pad
        draw.text((x_cur, head_h - 13), "64x64 Master (16/16):", fill=(210, 218, 235, 255))
        rcard.paste(up_m64, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + up_m64.width, head_h + up_m64.height], outline=(92, 102, 128, 255))

        row_cards.append(rcard)

    # 2) 4 Regional Fence Rows: Complete 5x4 Closed Courtyard + Cross (+/T/Corners/Ends) over Matching Terrain + 16-Mask Atlas
    for fitem in fence_results:
        fslug = fitem["slug"]
        ftitle = fitem["title"]
        fmetrics = fitem["metrics_str"]
        ftiles = fitem["tiles"]
        tslug = fitem["terrain_slug"]
        titem = by_slug[tslug]

        contrast_bg = pale_stone_bg if tslug == "goron-ash-road" else dark_slate_bg

        fscene_a = _render_fence_courtyard_scene(
            ftiles, titem["cells"], titem["bodies"], None, actor_a, actor_b
        )
        fscene_b = _render_fence_courtyard_scene(
            ftiles, titem["cells"], titem["bodies"], contrast_bg, actor_a, actor_b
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
            f"[16-MASK FENCE] {fslug} (on {tslug}) - {ftitle}",
            fill=(248, 238, 210, 255),
        )
        draw.text((pad, 24), fmetrics, fill=(172, 232, 198, 255))

        x_cur = pad
        rcard.paste(fup_a, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + fup_a.width, head_h + fup_a.height], outline=(78, 86, 108, 255))
        draw.rectangle([x_cur + 2, head_h + 2, x_cur + 286, head_h + 16], fill=(20, 24, 34, 220))
        draw.text((x_cur + 5, head_h + 3), f"5x4 Closed Courtyard + T/+ on {tslug}", fill=(242, 248, 240, 255))

        x_cur += fup_a.width + pad
        rcard.paste(fup_b, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + fup_b.width, head_h + fup_b.height], outline=(78, 86, 108, 255))
        draw.rectangle([x_cur + 2, head_h + 2, x_cur + 292, head_h + 16], fill=(20, 24, 34, 220))
        draw.text((x_cur + 5, head_h + 3), f"Ctx B: {tslug} Plaza Island + Courtyard", fill=(242, 248, 240, 255))

        x_cur += fup_b.width + pad
        rcard.paste(atlas_3x, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + atlas_3x.width, head_h + atlas_3x.height], outline=(92, 102, 128, 255))

        row_cards.append(rcard)

    banner_h = 48
    gap = 10
    total_w = max(c.width for c in row_cards) + 20
    total_h = banner_h + sum(c.height for c in row_cards) + gap * (len(row_cards) + 1)

    sheet = Image.new("RGBA", (total_w, total_h), (16, 18, 26, 255))
    sdraw = ImageDraw.Draw(sheet)
    sdraw.text(
        (12, 8),
        "Wild-Frontier Wave 4 Batch 5 - 4 Regional 64x64 Shared-Seam Terrains + 4 Regional 16-Mask Fences/Balustrades (3x QA)",
        fill=(245, 248, 255, 255),
    )
    sdraw.text(
        (12, 26),
        "280/280 PNGs PASS | 100% fable-city.json (pv=0, av=0, #000000=0px, green_px=0) | 4x4 Tiled + 7x5 Islands + 5x4 Courtyards + T/+ + 24x32 Heroes",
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
            "slug": "zora-silver-stone",
            "title": "Zora's Domain Luminous Silver-Blue & Pale Pearl Carved Plaza Slabs",
            "master_64": build_zora_silver_stone_master(R),
            "max_oklab_dl": 18.0,
            "max_std": 11.5,
            "max_grad": 9.5,
            "outer_kind": "snow_ground",
            "v_indices": (0, 1, 4, 8, 13),
            "seed": 911,
            "rim_curb": CurbRimSpec(
                lip_light=R["glass"][6],       # #c4e0e4 pearl-aqua carved plaza curb chamfer
                lip_mid=R["tile"][5],          # #92a8b8 dressed silver-blue Zora curb face
                lip_dark=R["tile"][3],         # #546a88 calm silver-slate curb edge shadow
                inner_shade=R["teal"][4],      # #6cbca0 delicate turquoise inlay curb tick
            ),
        },
        {
            "slug": "goron-ash-road",
            "title": "Goron City Compacted Dark Volcanic Ash & Warm Basalt-Gravel Road",
            "master_64": build_goron_ash_road_master(R),
            "max_oklab_dl": 18.0,
            "max_std": 11.5,
            "max_grad": 9.5,
            "outer_kind": "volcanic_ash",
            "v_indices": (0, 2, 5, 9, 14),
            "seed": 929,
            "rim_curb": CurbRimSpec(
                lip_light=R["tarmac"][4],      # #565464 worn grey basalt road verge stone
                lip_mid=R["soil"][2],          # #604034 warm basalt-gravel road shoulder
                lip_dark=R["kuro"][1],         # #201e30 compacted dark volcanic ash trim
                inner_shade=R["cha"][2],       # #5a2e33 warm volcanic cinder shoulder grit
            ),
        },
        {
            "slug": "gerudo-desert-sand",
            "title": "Gerudo Wind-Swept Golden Ochre Dunes & Warm Terracotta Troughs",
            "master_64": build_gerudo_desert_sand_master(R),
            "max_oklab_dl": 17.0,
            "max_std": 11.0,
            "max_grad": 8.5,
            "outer_kind": "desert_sand",
            "v_indices": (0, 3, 6, 10, 15),
            "seed": 941,
            "rim_curb": CurbRimSpec(
                lip_light=R["orange"][5],      # #f6cc7c sunlit golden-amber dune bank crest
                lip_mid=R["cha"][6],           # #d0a068 wind-swept ochre sand bevel
                lip_dark=R["cha"][5],          # #b47a4c warm terracotta-sand bank edge
                inner_shade=R["brick"][6],     # #dc9c74 subtle terracotta breeze dimple
            ),
        },
        {
            "slug": "rito-alpine-snow",
            "title": "Hebra / Rito Crisp Sunlit Alpine Snowfield & Blue-Lavender Drifts",
            "master_64": build_rito_alpine_snow_master(R),
            "max_oklab_dl": 17.0,
            "max_std": 11.0,
            "max_grad": 8.5,
            "outer_kind": "snow_ground",
            "v_indices": (0, 2, 7, 11, 14),
            "seed": 953,
            "rim_curb": CurbRimSpec(
                lip_light=R["white"][6],       # #fcfaf4 gleaming sunlit snowbank crest
                lip_mid=R["coolwhite"][4],     # #dde2e8 compacted alpine snow bevel
                lip_dark=R["coolwhite"][2],    # #a4acbe cool frost-blue snowbank shadow
                inner_shade=R["white"][3],     # #d0ccd4 blue-lavender snowdrift dimple
            ),
        },
    ]

    fence_specs: list[dict[str, Any]] = [
        {
            "slug": "zora-crystal-rail",
            "title": "Sculpted Silver-Blue Zora Balustrade & Turquoise Crystal Post Caps",
            "terrain_slug": "zora-silver-stone",
            "builder": draw_zora_crystal_rail,
        },
        {
            "slug": "goron-iron-chain-rail",
            "title": "Bolted Volcanic Basalt Bollards & Forged Dark-Iron Double Chains",
            "terrain_slug": "goron-ash-road",
            "builder": draw_goron_iron_chain_rail,
        },
        {
            "slug": "gerudo-sandstone-wall",
            "title": "Crenelated Gerudo Carved Sandstone Wall & Turquoise Tile Frieze",
            "terrain_slug": "gerudo-desert-sand",
            "builder": draw_gerudo_sandstone_wall,
        },
        {
            "slug": "rito-wood-deck-rail",
            "title": "Alpine Cedar Cliff-Deck Railing, Rope Lashings & Feather Top Beam",
            "terrain_slug": "rito-alpine-snow",
            "builder": draw_rito_wood_deck_rail,
        },
    ]

    terrain_results: list[dict[str, Any]] = []
    for sp in terrain_specs:
        terrain_results.append(
            bake_and_verify_regional_terrain(
                **sp,
                allowed_rgb=allowed_rgb,
                R=R,
            )
        )

    fence_results: list[dict[str, Any]] = []
    for fsp in fence_specs:
        fence_results.append(
            bake_and_verify_regional_fence(
                **fsp,
                allowed_rgb=allowed_rgb,
                R=R,
            )
        )

    total_pngs = sum(t["png_count"] for t in terrain_results) + sum(f["png_count"] for f in fence_results)
    assert total_pngs == 280, f"Expected 280 verified PNGs (4*53 + 4*16 + 4), got {total_pngs}"
    print(f"[ALL {total_pngs}/280 PNGs VERIFIED 100% PASS]")

    qa_out = render_w4_b5_qa_sheet_3x(terrain_results, fence_results, R, QA_SHEET_OUT)
    print(f"[QA SHEET]     {qa_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
