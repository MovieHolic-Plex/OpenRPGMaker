#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 — Worker V31: Occult-Zombie Beodeul Ground Terrains (4 sprites).

Authors 4 full-bleed 64x64 (`4x4` tiles, 4096/4096 opaque, 100% toroidal-seamless mod 64)
Beodeul-calm ground & indoor floor terrains strictly locked to
`harness/object-gen-v2/palettes/occult-zombie.json`
(`pv=0`, `av=0`, `pure_black=0`, `oklab_dl_span <= 18.0`, `adj_oklab_dl <= 3.0`,
`wrap_r < 1.0`, zero harsh 16x16 grid lines):

  1. oz-f18-ter-cracked-sidewalk.png      — 균열 난 격리구역 보도블록
  2. oz-f18-ter-pine-needle-mountain.png  — 당산 숲 솔잎·황토 오솔길
  3. oz-f18-ter-school-wood-floor.png     — 봉쇄 고등학교 왁스 마룻바닥
  4. oz-f18-ter-subway-concourse-tile.png — 지하철 대합실 회백 테라조 타일
"""
from __future__ import annotations

import inspect
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
OUT_ROOT = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180"
PIECES_DIR = OUT_ROOT / "pieces"
META_PATH = OUT_ROOT / "meta_v31.json"

MAX_OKLAB_DL = 17.8
MAX_ADJ_DL = 3.0

RGBA = tuple[int, int, int, int]


def _load_ramps(path: Path) -> dict[str, list[RGBA]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        ramps[name] = [
            (int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16), 255)
            for hx in hex_list
        ]
    return ramps


RAMPS = _load_ramps(PALETTE_PATH)


def col(ramp: str, idx: int) -> RGBA:
    return RAMPS[ramp][idx]


def h32(x: int, y: int, seed: int = 0) -> int:
    n = ((x & 0xFFFF) * 374761393 + (y & 0xFFFF) * 668265263 + seed * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def _toroidal_grain(w: int, h: int, seed: int, rx: int = 2, ry: int = 1) -> list[list[float]]:
    """Toroidally wrapped separable triangle-filtered grain (mod w, mod h)."""
    raw = [[(h32(x % w, y % h, seed) / 2147483647.5) - 1.0 for x in range(w)] for y in range(h)]
    horiz = [[0.0] * w for _ in range(h)]
    for y in range(h):
        row = raw[y]
        for x in range(w):
            acc = 0.0
            wsum = 0.0
            for dx in range(-rx, rx + 1):
                wt = float(rx + 1 - abs(dx))
                acc += wt * row[(x + dx) % w]
                wsum += wt
            horiz[y][x] = acc / wsum
    if ry <= 0:
        return horiz
    out = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            acc = 0.0
            wsum = 0.0
            for dy in range(-ry, ry + 1):
                wt = float(ry + 1 - abs(dy))
                acc += wt * horiz[(y + dy) % h][x]
                wsum += wt
            out[y][x] = acc / wsum
    return out


def _stamp_mod64(px, cx: int, cy: int, pts: list[tuple[int, int, RGBA]]) -> None:
    for dx, dy, c_rgba in pts:
        px[(cx + dx) % 64, (cy + dy) % 64] = c_rgba


def _despeckle_mod64(im: Image.Image, passes: int = 2) -> None:
    """Eliminate isolated 1px salt-pepper pixels whose 4-neighbors all differ (mod 64)."""
    px = im.load()
    for _ in range(passes):
        changes: list[tuple[int, int, RGBA]] = []
        for y in range(64):
            for x in range(64):
                cur = px[x, y]
                nbs = [
                    px[(x - 1) % 64, y],
                    px[(x + 1) % 64, y],
                    px[x, (y - 1) % 64],
                    px[x, (y + 1) % 64],
                ]
                if cur not in nbs:
                    rep = nbs[0] if nbs[0] == nbs[1] else max(set(nbs), key=nbs.count)
                    changes.append((x, y, rep))
        if not changes:
            break
        for x, y, rep in changes:
            px[x, y] = rep


# ==============================================================================
# 1. oz-f18-ter-cracked-sidewalk.png — 균열 난 격리구역 보도블록
# ==============================================================================

def make_cracked_sidewalk() -> Image.Image:
    """64x64 weathered Korean concrete sidewalk pavers with subtle hairline cracks & joint moss/dust.

    8px-high running-bond concrete pavers shifted by y_off=5 (joints at y=4,12,20,28,36,44,52,60)
    and staggered x_off=5 / 13 (joints at x=5,21,37,53 and x=13,29,45,61), keeping all edges
    well clear of {0, 15, 16, 31, 32, 47, 48, 63} so wrap_r < 1.0 and grid16_r < 1.0.
    Palette span: lane[0] #666e78 (L=53.49) .. lane[4] #8d949c (L=66.34)
    => oklab_dl_span = 12.85 <= 17.8.
    """
    c_joint = col("lane", 0)       # #666e78 (L=53.49) recessed sand-mortar joint & crack core
    c_chamfer = col("concrete", 2) # #666f7a (L=53.79) weathered joint edge chamfer
    c_damp = col("pavement", 3)    # #6c757f (L=55.83) damp concrete shadow & crack seat
    c_dust = col("straw", 2)       # #767773 (L=56.71) dry silt & dust pocket in neglected joints
    c_body_a = col("lane", 1)      # #737b84 (L=57.92) overcast concrete paver body A
    c_body_b = col("flagstone", 3) # #757c84 (L=58.31) weathered concrete paver body B
    c_moss = col("moss", 3)        # #688674 (L=59.15) tiny quarantine weeds/moss in joint corners
    c_body_c = col("lane", 2)      # #7c838d (L=60.75) standard precast concrete paver body C
    c_body_d = col("stone", 3)     # #818992 (L=62.64) sun-bleached concrete paver body D
    c_bevel = col("concrete", 3)   # #858e98 (L=64.26) sunlit top-left paver bevel
    c_lip = col("pavement", 4)     # #89929b (L=65.55) crisp sunlit top lip & crack spall rim
    c_glint = col("lane", 4)       # #8d949c (L=66.34) sparing quartz-sand highlight fleck

    grain = _toroidal_grain(64, 64, seed=3101, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), c_body_c)
    px = im.load()

    for y in range(64):
        ry = (y - 5) % 64
        ci = ry // 8
        sy = ry % 8
        x_off = 5 if (ci % 2 == 0) else 13

        for x in range(64):
            rx = (x - x_off) % 64
            bi = rx // 16
            sx = rx % 16
            bh = h32(ci, bi, 3119)
            paver_kind = bh % 4  # subtle Korean concrete paver batch variation
            g = grain[y][x]

            is_h_joint = (sy == 7)
            is_v_joint = (sx == 0)

            if is_h_joint and is_v_joint:
                c_out = c_joint
            elif is_h_joint:
                if sx in (1, 15):
                    c_out = c_joint if sx == 1 else c_chamfer
                elif ((x + ci * 5) % 9 == 0):
                    c_out = c_dust
                else:
                    c_out = c_joint if g < 0.08 else c_damp
            elif is_v_joint:
                c_out = c_joint if (1 <= sy <= 5) else c_chamfer
            elif (sy in (0, 6) and sx in (1, 15)):
                c_out = c_damp
            elif sy == 0:
                # Crisp top sunlit bevel of precast concrete paver
                if paver_kind == 3 and 3 <= sx <= 12:
                    c_out = c_lip if g > -0.10 else c_bevel
                elif paver_kind in (1, 2) and 3 <= sx <= 12:
                    c_out = c_bevel
                else:
                    c_out = c_body_d if 2 <= sx <= 13 else c_body_c
            elif sy == 6:
                # Subtle north-facing recessed chamfer above horizontal joint
                c_out = c_damp if (sx >= 12 or g < -0.04) else c_body_a
            elif sx == 1:
                c_out = c_bevel if (1 <= sy <= 3 and paver_kind in (2, 3)) else c_body_d
            elif sx == 15:
                c_out = c_damp if sy >= 4 else c_body_a
            else:
                # Calm concrete aggregate surface per paver
                if paver_kind == 0:
                    c_out = c_body_a if g < 0.05 else c_body_b
                elif paver_kind == 1:
                    c_out = c_body_b if g < -0.10 else (c_body_d if g > 0.19 else c_body_c)
                elif paver_kind == 2:
                    c_out = c_body_a if g < -0.16 else (c_bevel if g > 0.22 else c_body_c)
                else:
                    c_out = c_body_c if g < -0.12 else (c_bevel if g > 0.16 else c_body_d)

            px[x, y] = c_out

    _despeckle_mod64(im, passes=1)

    # Layer B: Subtle hairline settlement cracks cutting across concrete pavers (kept inside 3..60)
    cracks: list[list[tuple[int, int, RGBA]]] = [
        # Crack 1: Upper-left stepped hairline across 2 pavers (around x=14..20, y=9..16)
        [
            (14, 9, c_damp), (15, 10, c_joint), (16, 10, c_lip),
            (15, 11, c_joint), (16, 11, c_bevel),
            (16, 12, c_joint),
            (16, 13, c_joint), (17, 13, c_lip),
            (17, 14, c_joint), (18, 14, c_glint),
            (18, 15, c_damp), (19, 15, c_bevel),
            # tiny fork
            (15, 14, c_damp), (14, 15, c_body_a),
        ],
        # Crack 2: Mid-right diagonal stress fracture (around x=41..48, y=22..29)
        [
            (46, 22, c_damp), (45, 23, c_joint), (46, 23, c_lip),
            (44, 24, c_joint), (45, 24, c_bevel),
            (43, 25, c_joint), (44, 25, c_lip),
            (43, 26, c_damp), (44, 26, c_bevel),
            (42, 27, c_joint), (43, 27, c_glint),
            # short side branch
            (46, 25, c_damp), (47, 26, c_body_a),
        ],
        # Crack 3: Lower-left corner spall & hairline (around x=9..15, y=45..51)
        [
            (9, 45, c_damp), (10, 46, c_joint), (11, 46, c_bevel),
            (11, 47, c_joint), (12, 47, c_lip),
            (12, 48, c_damp), (13, 48, c_bevel),
            (12, 49, c_joint), (13, 49, c_lip),
            (13, 50, c_damp),
        ],
        # Crack 4: Lower-right subtle transverse crack (around x=48..54, y=50..56)
        [
            (49, 50, c_damp), (50, 51, c_joint), (51, 51, c_lip),
            (50, 52, c_joint),
            (51, 53, c_joint), (52, 53, c_glint),
            (52, 54, c_damp), (53, 54, c_bevel),
        ],
    ]
    for pts in cracks:
        for cx, cy, cc in pts:
            px[cx % 64, cy % 64] = cc

    # Layer C: Tiny neglected quarantine moss tufts & windblown dust flecks nestled at T-junctions
    joint_tufts: list[tuple[int, int, list[tuple[int, int, RGBA]]]] = [
        (5, 12,  [(0, 0, c_moss), (1, 0, c_moss), (0, -1, c_dust), (2, 0, c_dust)]),
        (37, 12, [(-1, 0, c_dust), (0, 0, c_moss), (1, 0, c_moss), (0, 1, c_damp)]),
        (29, 20, [(0, 0, c_moss), (1, 0, c_dust), (-1, 0, c_moss)]),
        (53, 28, [(0, 0, c_moss), (1, 0, c_moss), (0, -1, c_moss), (-1, 0, c_dust)]),
        (13, 36, [(0, 0, c_dust), (1, 0, c_moss), (2, 0, c_moss)]),
        (45, 36, [(-1, 0, c_moss), (0, 0, c_moss), (1, 0, c_dust)]),
        (21, 44, [(0, 0, c_moss), (1, 0, c_moss), (0, 1, c_dust)]),
        (61, 52, [(-1, 0, c_dust), (0, 0, c_moss), (-2, 0, c_moss)]),
        (37, 60, [(0, 0, c_moss), (1, 0, c_dust), (-1, 0, c_dust)]),
    ]
    for jx, jy, jpts in joint_tufts:
        _stamp_mod64(px, jx, jy, jpts)

    return im


# ==============================================================================
# 2. oz-f18-ter-pine-needle-mountain.png — 당산 숲 솔잎·황토 오솔길
# ==============================================================================

def make_pine_needle_mountain() -> Image.Image:
    """64x64 damp dark Korean sacred mountain (dangsan) forest soil with pine needles & flat pebbles.

    Compacted ochre-loam & dark humus soil (`soil`/`earth`/`moss`/`straw`) scattered with
    fallen Korean red-pine needle pairs (`cha[3..4]` / `yellow[1]` / `straw[2]`) and flat
    mountain granite stepping pebbles (`stone[2]` / `pavement[3]`), seamless mod 64.
    Palette span: earth[0] #544545 (L=40.60) .. cedar[3] #887570 (L=57.86)
    => oklab_dl_span = 17.26 <= 17.8.
    """
    e_deep = col("earth", 0)       # #544545 (L=40.60) damp dark humus pocket & pebble shadow seat
    e_pine_d = col("cha", 3)       # #77423a (L=44.15) damp fallen red-pine needle shadow
    e_humus = col("straw", 1)      # #525450 (L=44.27) damp decaying forest litter pocket
    e_clay_d = col("floorwood", 2) # #6b514c (L=46.06) damp reddish mountain clay-loam (황토 음영)
    e_ochre = col("yellow", 1)     # #675a4d (L=47.64) weathered mountain ochre-earth (황토)
    e_moss = col("moss", 2)        # #4a6458 (L=47.85) damp dangsan forest moss patch
    e_loam = col("wood", 4)        # #6f5a57 (L=48.77) compacted dark forest trail soil A
    e_base = col("earth", 1)       # #70605e (L=50.39) primary damp mountain soil B
    e_peb_d = col("stone", 2)      # #5f6770 (L=51.01) flat mountain granite pebble body
    e_pine_l = col("cha", 4)       # #95593f (L=52.62) warm fallen Korean red-pine needle (솔잎)
    e_tread = col("earth", 2)      # #7e6f6b (L=55.45) compacted ochre-soil footpath cluster
    e_peb_m = col("pavement", 3)   # #6c757f (L=55.83) flat stepping stone mid plane
    e_straw = col("straw", 2)      # #767773 (L=56.71) dry straw needle & pebble sunlit bevel
    e_ochre_hi = col("cedar", 3)   # #887570 (L=57.86) sunlit warm ochre trail pebble/crumb

    grain_coarse = _toroidal_grain(64, 64, seed=3137, rx=5, ry=4)
    grain_fine = _toroidal_grain(64, 64, seed=3163, rx=2, ry=1)

    im = Image.new("RGBA", (64, 64), e_base)
    px = im.load()

    # Layer A: Organic Beodeul compacted mountain loam, damp ochre pockets & subtle moss verges
    for y in range(64):
        for x in range(64):
            gc = grain_coarse[y][x]
            gf = grain_fine[y][x]
            blend = gc * 0.65 + gf * 0.35
            if blend < -0.19:
                c_out = e_deep if gf < -0.10 else e_humus
            elif blend < -0.09:
                c_out = e_clay_d if ((x + y) & 1) == 0 else e_ochre
            elif blend < 0.06:
                c_out = e_loam if gf < 0.0 else e_base
            elif blend < 0.17:
                c_out = e_ochre if gf < -0.05 else e_base
            else:
                c_out = e_tread if gf < 0.14 else e_ochre_hi
            px[x, y] = c_out

    _despeckle_mod64(im, passes=2)

    # Layer B: Damp forest moss clusters nestled into shaded humus hollows (away from 63->0 seam)
    moss_clusters: list[tuple[int, int, int]] = [
        (6, 7, 0),   (28, 5, 1),  (51, 8, 0),
        (14, 21, 1), (43, 19, 0), (57, 25, 1),
        (8, 38, 1),  (33, 35, 0), (54, 41, 0),
        (19, 53, 0), (39, 55, 1), (56, 56, 1),
    ]
    moss_shapes: list[list[tuple[int, int, RGBA]]] = [
        [
            (0, 0, e_moss), (1, 0, e_moss), (2, 0, e_humus),
            (-1, 1, e_humus), (0, 1, e_moss), (1, 1, e_deep),
        ],
        [
            (0, 0, e_humus), (1, 0, e_moss), (2, 0, e_moss),
            (0, 1, e_moss), (1, 1, e_humus), (2, 1, e_deep),
        ],
    ]
    for mx, my, mk in moss_clusters:
        _stamp_mod64(px, mx, my, moss_shapes[mk])

    # Layer C: Fallen Korean pine-needle fascicles (2-needle V & diagonal red/straw needles)
    pine_motifs: list[list[tuple[int, int, RGBA]]] = [
        # 0: Warm red-pine V-fascicle pointing SE
        [(0, 0, e_pine_d), (1, 0, e_pine_l), (2, 0, e_pine_l), (0, 1, e_pine_l), (1, 2, e_ochre)],
        # 1: Diagonal red-pine needle pair NE-SW
        [(0, 1, e_pine_d), (1, 0, e_pine_l), (2, 0, e_ochre_hi), (1, 1, e_clay_d)],
        # 2: Dry straw & ochre needle pair
        [(0, 0, e_ochre), (1, 0, e_straw), (2, 1, e_straw), (0, 1, e_clay_d)],
        # 3: Crossed fallen pine needles
        [(0, 0, e_pine_l), (1, 1, e_pine_d), (2, 1, e_pine_l), (1, 0, e_straw)],
        # 4: Horizontal red-pine needle wisp
        [(0, 0, e_clay_d), (1, 0, e_pine_l), (2, 0, e_pine_l), (3, 0, e_ochre)],
    ]
    needle_coords: list[tuple[int, int, int]] = [
        (4, 4, 0),   (16, 6, 2),  (24, 10, 1), (37, 7, 4),  (47, 5, 3),  (58, 11, 1),
        (9, 15, 3),  (21, 17, 0), (31, 14, 2), (49, 16, 4), (59, 19, 0),
        (5, 27, 4),  (17, 29, 1), (27, 24, 3), (39, 27, 0), (48, 30, 2), (57, 32, 4),
        (11, 34, 2), (22, 39, 4), (35, 42, 1), (45, 37, 3), (58, 46, 0),
        (5, 46, 1),  (15, 49, 0), (29, 48, 2), (42, 49, 4), (51, 52, 1),
        (8, 57, 4),  (25, 58, 3), (34, 59, 0), (47, 58, 2),
    ]
    for nx, ny, nk in needle_coords:
        _stamp_mod64(px, nx, ny, pine_motifs[nk])

    # Layer D: Flat embedded mountain stepping pebbles (납작한 오솔길 디딤 자갈, 4x3 ~ 5x3px)
    pebble_shapes: list[list[tuple[int, int, RGBA]]] = [
        # 0: 5x3 flat oval granite stepping stone with sunlit top bevel & damp soil seat
        [
            (1, 0, e_straw), (2, 0, e_straw), (3, 0, e_peb_m),
            (0, 1, e_peb_m), (1, 1, e_peb_m), (2, 1, e_peb_d), (3, 1, e_peb_d), (4, 1, e_humus),
            (1, 2, e_deep),  (2, 2, e_deep),  (3, 2, e_deep),
        ],
        # 1: 4x3 compact rounded river/mountain pebble
        [
            (1, 0, e_straw), (2, 0, e_peb_m),
            (0, 1, e_peb_m), (1, 1, e_peb_d), (2, 1, e_peb_d), (3, 1, e_humus),
            (1, 2, e_deep),  (2, 2, e_deep),
        ],
        # 2: 4x3 warm ochre-sandstone flat trail stone
        [
            (1, 0, e_ochre_hi), (2, 0, e_ochre_hi),
            (0, 1, e_tread), (1, 1, e_tread), (2, 1, e_ochre), (3, 1, e_clay_d),
            (1, 2, e_deep),  (2, 2, e_deep),
        ],
    ]
    pebbles: list[tuple[int, int, int]] = [
        (10, 9, 0),  (32, 8, 1),  (53, 13, 2),
        (6, 22, 1),  (24, 20, 2), (38, 22, 0),
        (13, 31, 2), (28, 33, 0), (50, 34, 1),
        (9, 42, 0),  (20, 44, 1), (39, 45, 2),
        (14, 55, 1), (30, 53, 2), (52, 48, 0),
    ]
    for px_c, py_c, pk in pebbles:
        _stamp_mod64(px, px_c, py_c, pebble_shapes[pk])

    return im


# ==============================================================================
# 3. oz-f18-ter-school-wood-floor.png — 봉쇄 고등학교 왁스 마룻바닥
# ==============================================================================

def make_school_wood_floor() -> Image.Image:
    """64x64 classic aged Korean high-school oiled/waxed wooden strip flooring.

    8 horizontal classroom strip courses x 8px high; y shifted by +3 so plank seams
    sit at y = 2, 10, 18, 26, 34, 42, 50, 58 (y=63->0 sits cleanly mid-plank -> wrap_r < 1.0).
    3 staggered strips per 64px row with butt joints strictly clear of {0,15,16,31,32,47,48,63}.
    Palette span: floorwood[2] #6b514c (L=46.06) .. soil[4] #8c7e79 (L=60.43)
    => oklab_dl_span = 14.37 <= 17.8.
    """
    w_seam = col("floorwood", 2)   # #6b514c (L=46.06) tight tongue-and-groove classroom plank seam
    w_olive = col("yellow", 1)     # #675a4d (L=47.64) aged linseed-oil shadow & rubber-shoe scuff
    w_sh = col("cedar", 2)         # #6b5959 (L=48.18) plank lower chamfer & muted dark grain
    w_strip_a = col("wood", 4)     # #6f5a57 (L=48.77) aged classroom strip tone A
    w_scuff = col("earth", 1)      # #70605e (L=50.39) chalk-muted desk/shoe scuff patch
    w_amber = col("cha", 4)        # #95593f (L=52.62) classic warm amber school-wax heartwood glow
    w_strip_b = col("earth", 2)    # #7e6f6b (L=55.45) aged oiled classroom strip tone B
    w_wax = col("floorwood", 3)    # #8c6f68 (L=56.80) classic warm oiled Korean school wood body C
    w_bevel = col("wood", 5)       # #89746e (L=57.69) satin waxed plank bevel
    w_lip = col("cedar", 3)        # #887570 (L=57.86) sunlit waxed upper plank lip
    w_glint = col("soil", 4)       # #8c7e79 (L=60.43) faint wax-polish & chalk sheen highlight

    grain = _toroidal_grain(64, 64, seed=3181, rx=7, ry=0)
    im = Image.new("RGBA", (64, 64), w_wax)
    px = im.load()

    # Each row: (x_off, [len0, len1, len2]) summing to 64.
    # Butt joints checked: none fall on {0, 1, 15, 16, 31, 32, 47, 48, 62, 63}!
    row_specs: list[tuple[int, list[int]]] = [
        (5,  [21, 22, 21]),  # joints at 5, 26, 48 -> adjust 48! Use [21, 20, 23] -> 5, 26, 46
        (12, [22, 21, 21]),  # joints at 12, 34, 55
        (4,  [21, 20, 23]),  # joints at 4, 25, 45
        (10, [20, 22, 22]),  # joints at 10, 30, 52
        (6,  [21, 22, 21]),  # joints at 6, 27, 49
        (13, [21, 20, 23]),  # joints at 13, 34, 54
        (3,  [20, 21, 23]),  # joints at 3, 23, 44
        (9,  [20, 23, 21]),  # joints at 9, 29, 52
    ]
    row_specs[0] = (5, [21, 20, 23])  # joints at 5, 26, 46

    for y in range(64):
        ry = (y - 3) % 64
        row = ry // 8
        sy = ry % 8
        x_off, widths = row_specs[row]

        for x in range(64):
            rx = (x - x_off) % 64
            bi = 0
            bx = rx
            for idx_w, bw in enumerate(widths):
                if bx < bw:
                    bi = idx_w
                    break
                bx -= bw
            blen = widths[bi]
            bh = h32(row, bi, 3203)
            strip_tone = bh % 4  # 0: warm oiled wax, 1: aged amber-pine, 2: muted corridor wood, 3: pale waxed cedar
            g = grain[y][x]

            hi_s = 3 + (bh % 4)
            hi_e = max(hi_s + 4, blen - 4 - ((bh >> 3) % 3))

            if sy == 7:
                # Tight classroom tongue-and-groove seam
                c_out = w_seam if ((x + row * 5) % 7 != 0) else w_sh
            elif bx == 0:
                # Butt joint between strips (avoiding x=63/0 by row_specs design)
                c_out = w_seam if (1 <= sy <= 5) else w_sh
            elif bx == 1:
                # Subtle twin face-nail / dowel pinheads at classroom plank ends (sy in 2, 5)
                if sy in (2, 5):
                    c_out = w_olive
                else:
                    c_out = w_strip_b if strip_tone in (0, 3) else w_strip_a
            elif bx == blen - 1:
                c_out = w_sh if sy in (0, 5, 6) else w_strip_a
            elif sy == 0:
                # Waxed upper plank lip catching classroom window light
                if hi_s <= bx <= hi_e:
                    c_out = w_glint if (strip_tone == 3 and g > 0.08) else w_lip
                else:
                    c_out = w_bevel if strip_tone in (0, 3) else w_strip_b
            elif sy == 6:
                # Calm lower plank edge before horizontal groove
                c_out = w_sh if (g < 0.02 or strip_tone == 2) else w_strip_a
            else:
                # Long quarter-sawn classroom pine/apiton grain with warm linseed-wax streaks
                if sy == 3 and (bh & 4) and 4 <= bx <= blen - 4 and g < -0.03:
                    c_out = w_amber if strip_tone in (0, 1) else w_sh
                elif strip_tone == 0:
                    if g < -0.16:
                        c_out = w_strip_a
                    elif g > 0.14:
                        c_out = w_bevel
                    else:
                        c_out = w_wax
                elif strip_tone == 1:
                    if g < -0.14:
                        c_out = w_olive
                    elif g < 0.02:
                        c_out = w_amber
                    elif g > 0.16:
                        c_out = w_wax
                    else:
                        c_out = w_strip_b
                elif strip_tone == 2:
                    if g < -0.15:
                        c_out = w_sh
                    elif g > 0.13:
                        c_out = w_strip_b
                    else:
                        c_out = w_strip_a if ((y + bi) & 1) == 0 else w_scuff
                else:
                    if g < -0.15:
                        c_out = w_strip_b
                    elif g > 0.15:
                        c_out = w_glint if sy == 1 else w_lip
                    else:
                        c_out = w_bevel if g > 0.0 else w_wax

            px[x, y] = c_out

    # Layer B: Subtle desk-leg & sneaker scuff marks across worn classroom strips (interior coords)
    scuffs: list[tuple[int, int, list[tuple[int, int, RGBA]]]] = [
        (16, 14, [(0, 0, w_scuff), (1, 0, w_olive), (2, 0, w_scuff), (3, 1, w_scuff)]),
        (38, 22, [(0, 1, w_scuff), (1, 0, w_olive), (2, 0, w_scuff), (3, 0, w_glint)]),
        (20, 38, [(0, 0, w_olive), (1, 0, w_scuff), (2, 1, w_scuff), (3, 1, w_strip_b)]),
        (46, 54, [(0, 0, w_scuff), (1, 0, w_scuff), (2, 0, w_olive), (3, 0, w_glint)]),
    ]
    for sx_c, sy_c, spts in scuffs:
        _stamp_mod64(px, sx_c, sy_c, spts)

    return im


# ==============================================================================
# 4. oz-f18-ter-subway-concourse-tile.png — 지하철 대합실 회백 테라조 타일
# ==============================================================================

def make_subway_concourse_tile() -> Image.Image:
    """64x64 underground Korean metro concourse cool-grey terrazzo stone tiles.

    Clean 32px main structural divider bays + 16px honed sub-tile grout rhythm shifted
    by (+8, +8) so grout lines sit cleanly at x, y in {8, 24, 40, 56} — exact midpoints
    8px clear of both 63->0 wrap boundaries and 16px cell edges ({15, 31, 47, 63}),
    guaranteeing wrap_r < 1.0 and grid16_r < 1.0 while tiling with crisp 16px/32px rhythm!
    Palette span: tile[5] #92a8b8 (L=72.00) .. stone[6] #cfd6dd (L=87.28)
    => oklab_dl_span = 15.28 <= 17.8.
    """
    z_chip_b = col("tile", 5)       # #92a8b8 (L=72.00) cool blue-slate aggregate chip & 32px divider pin
    z_grout32 = col("kinari", 2)    # #a4aab0 (L=73.51) 32px main metro bay divider joint
    z_chip_g = col("concrete", 4)   # #a4acb6 (L=74.12) dark granite terrazzo chip & 16px hair-grout
    z_chip_c = col("coolwhite", 2)  # #a1aeba (L=74.44) cool quartz aggregate fleck
    z_chamfer = col("steel", 5)     # #a4aeb8 (L=74.60) honed terrazzo lower-right chamfer
    z_grout16 = col("white", 2)     # #abb4bf (L=76.63) fine 16px honed terrazzo sub-joint
    z_mat_a = col("flagstone", 5)   # #b1b7bf (L=77.71) Korean metro cool-grey terrazzo matrix A
    z_mat_b = col("stone", 5)       # #b4bbc3 (L=78.90) Korean metro cool-grey terrazzo matrix B
    z_fluor = col("tile", 6)        # #b8c8d0 (L=82.30) underground fluorescent cool-blue sheen
    z_polish = col("concrete", 5)   # #c1c9d3 (L=83.27) polished pale terrazzo plane C
    z_bevel = col("coolwhite", 3)   # #c0cbd7 (L=83.73) crisp top-left honed terrazzo bevel
    z_chip_w = col("stone", 6)      # #cfd6dd (L=87.28) white calcite terrazzo chip & bay specular lip

    grain = _toroidal_grain(64, 64, seed=3229, rx=3, ry=2)
    im = Image.new("RGBA", (64, 64), z_mat_b)
    px = im.load()

    # Grout phase shifted so ly==15 / lx==15 land at {8, 24, 40, 56}:
    # (y + 7) % 16 == 15  <=>  y in {8, 24, 40, 56}.
    # Furthermore, (y + 7) % 32 == 15  <=>  y in {8, 40} (32px main concourse brass/mortar strip),
    # while y in {24, 56} are finer 16px sub-tile joints!
    for y in range(64):
        ry = (y + 7) % 64
        ty = ry // 16
        ly = ry % 16
        is_h_main32 = ((ry % 32) == 15)  # y in {8, 40}
        is_h_sub16 = (ly == 15) and not is_h_main32  # y in {24, 56}

        for x in range(64):
            rx = (x + 7) % 64
            tx = rx // 16
            lx = rx % 16
            is_v_main32 = ((rx % 32) == 15)  # x in {8, 40}
            is_v_sub16 = (lx == 15) and not is_v_main32  # x in {24, 56}

            bay_checker = ((ry // 32) + (rx // 32)) & 1
            sub_checker = (tx + ty) & 1
            g = grain[y][x]

            if (is_h_main32 or is_h_sub16) and (is_v_main32 or is_v_sub16):
                # 4-way concourse grout intersection
                c_out = z_chip_b if (is_h_main32 and is_v_main32) else z_grout32
            elif is_h_main32:
                # 32px main concourse expansion/divider strip
                c_out = z_chamfer if lx in (0, 14) else z_grout32
            elif is_v_main32:
                c_out = z_chamfer if ly in (0, 14) else z_grout32
            elif is_h_sub16:
                # Crisp but delicate 16px honed sub-tile joint
                c_out = z_grout16 if ((x + ty) % 5 != 0) else z_chamfer
            elif is_v_sub16:
                c_out = z_grout16 if ((y + tx) % 5 != 0) else z_chamfer
            elif ly in (0, 14) and lx in (0, 14):
                c_out = z_grout16
            elif ly == 0:
                # Polished top bevel below horizontal joint (stronger on 32px main bay edge)
                if ((ry % 32) == 16) and 3 <= lx <= 11:
                    c_out = z_chip_w if bay_checker == 0 else z_bevel
                elif 2 <= lx <= 12:
                    c_out = z_bevel if sub_checker == 0 else z_polish
                else:
                    c_out = z_polish
            elif ly == 14:
                c_out = z_chamfer if (is_h_main32 or ((ry % 32) == 14 and lx >= 10)) else z_mat_a
            elif lx == 0:
                c_out = z_bevel if (2 <= ly <= 10 and sub_checker == 0) else z_polish
            elif lx == 14:
                c_out = z_mat_a if ly <= 10 else z_chamfer
            else:
                # Calm honed cool-grey terrazzo stone matrix
                if bay_checker == 0:
                    if g < -0.17:
                        c_out = z_mat_a
                    elif g > 0.16:
                        c_out = z_polish if sub_checker == 0 else z_fluor
                    else:
                        c_out = z_mat_b
                else:
                    if g < -0.16:
                        c_out = z_mat_a
                    elif g > 0.15:
                        c_out = z_fluor if sub_checker == 0 else z_polish
                    else:
                        c_out = z_mat_b if g > -0.03 else z_mat_a

            px[x, y] = c_out

    # Layer B: Authentic polished terrazzo marble & granite aggregate chips inside each 16x16 tile
    # Tile interiors correspond to lx in 2..12, ly in 2..12 where x = (tx*16 + lx - 7) % 64.
    chip_templates: list[list[tuple[int, int, RGBA]]] = [
        # 0: Cool slate + white calcite paired terrazzo aggregate
        [(0, 0, z_chip_b), (1, 0, z_chip_c), (0, 1, z_mat_a), (3, 2, z_chip_w), (4, 2, z_polish)],
        # 1: Dark granite + pale blue-grey quartz flecks
        [(0, 0, z_chip_g), (1, 0, z_mat_a), (3, 1, z_fluor), (4, 1, z_chip_w)],
        # 2: Crisp white marble chip + cool quartz speckle
        [(0, 0, z_chip_w), (1, 0, z_bevel), (2, 2, z_chip_c), (3, 2, z_chip_g)],
        # 3: Subtle dual granite-calcite terrazzo scatter
        [(0, 0, z_chip_c), (1, 0, z_fluor), (3, 1, z_chip_b), (3, 2, z_mat_a)],
    ]
    for ty in range(4):
        for tx in range(4):
            th = h32(tx, ty, 3251)
            # Two small aggregate clusters per 16x16 terrazzo tile, avoiding x,y in {63,0,15,16,31,32,47,48}
            for k in range(2):
                kh = h32(tx * 2 + k, ty, 3271)
                lx0 = (2 + (kh % 4)) if k == 0 else (7 + (kh % 3))
                ly0 = (2 + ((kh >> 3) % 4)) if k == 0 else (7 + ((kh >> 3) % 4))
                gx = (tx * 16 + lx0 - 7) % 64
                gy = (ty * 16 + ly0 - 7) % 64
                # Keep aggregate flecks off the 63->0 wrap line so wrap_r stays ultra-smooth (< 1.0)
                if gx in (62, 63, 0) or gy in (62, 63, 0):
                    continue
                tmpl = chip_templates[(th + k) % len(chip_templates)]
                _stamp_mod64(px, gx, gy, tmpl)

    return im


# ==============================================================================
# Toroidal Seamless & Non-16px-Grid Verification + CLI Staging Gate
# ==============================================================================

def _verify_toroidal_and_nongrid(
    im: Image.Image,
    fname: str,
    l_fn: Callable[[int, int, int], float],
) -> tuple[float, float]:
    """Verify strict toroidal wrap continuity (wrap_r < 1.0) and absence of 16px grid lines."""
    px = im.load()
    l_grid = [[l_fn(*px[x, y][:3]) for x in range(64)] for y in range(64)]

    all_sum = 0.0
    all_cnt = 0
    wrap_sum = 0.0
    wrap_cnt = 0
    grid16_sum = 0.0
    grid16_cnt = 0

    for y in range(64):
        for x in range(64):
            dx_l = abs(l_grid[y][x] - l_grid[y][(x + 1) % 64])
            dy_l = abs(l_grid[y][x] - l_grid[(y + 1) % 64][x])
            all_sum += dx_l + dy_l
            all_cnt += 2
            if x == 63:
                wrap_sum += dx_l
                wrap_cnt += 1
            if y == 63:
                wrap_sum += dy_l
                wrap_cnt += 1
            if x in (15, 31, 47, 63):
                grid16_sum += dx_l
                grid16_cnt += 1
            if y in (15, 31, 47, 63):
                grid16_sum += dy_l
                grid16_cnt += 1

    mean_all = all_sum / all_cnt
    mean_wrap = wrap_sum / wrap_cnt
    mean_grid16 = grid16_sum / grid16_cnt

    wrap_ratio = mean_wrap / max(0.35, mean_all)
    grid16_ratio = mean_grid16 / max(0.35, mean_all)
    if wrap_ratio >= 1.0:
        raise RuntimeError(f"{fname}: toroidal wrap_ratio={wrap_ratio:.3f} must be < 1.0")
    if grid16_ratio > 1.15:
        raise RuntimeError(f"{fname}: 16px grid seam spike grid16_ratio={grid16_ratio:.3f} > 1.15")
    return wrap_ratio, grid16_ratio


META_V31: list[dict[str, object]] = [
    {
        "id": "oz-f18-ter-cracked-sidewalk",
        "name": "균열 난 격리구역 보도블록",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["occult-zombie", "terrain", "sidewalk", "pavement", "concrete", "quarantine"],
        "description": "미세 실금과 줄눈 사이 이끼·먼지 입자가 낀 격리구역 노후 콘크리트 보도블록 바닥 (64x64 심리스)",
    },
    {
        "id": "oz-f18-ter-pine-needle-mountain",
        "name": "당산 숲 솔잎·황토 오솔길",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["occult-zombie", "terrain", "mountain", "forest", "pine-needle", "soil", "dangsan"],
        "description": "축축한 당산 숲 황토·부엽토 위로 적송 솔잎과 납작한 디딤 자갈이 흩뿌려진 산길 바닥 (64x64 심리스)",
    },
    {
        "id": "oz-f18-ter-school-wood-floor",
        "name": "봉쇄 고등학교 왁스 마룻바닥",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["occult-zombie", "terrain", "indoor", "school", "wood-floor", "classroom"],
        "description": "엇갈린 쪽마루 이음매와 은은한 왁스 광택·책걸상 쓸림 흔적을 살린 봉쇄 고등학교 마룻바닥 (64x64 심리스)",
    },
    {
        "id": "oz-f18-ter-subway-concourse-tile",
        "name": "지하철 대합실 회백 테라조 타일",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["occult-zombie", "terrain", "indoor", "subway", "concourse", "terrazzo", "tile"],
        "description": "정갈한 16/32px 줄눈 리듬과 미세 종석 골재 입자가 박힌 지하철 대합실 회백색 테라조 타일 바닥 (64x64 심리스)",
    },
]


def main() -> int:
    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
    from objectgen_v2.palette import _rgb_to_oklab_l100, load_palette, verify_sprite

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    builders: list[tuple[str, Callable[[], Image.Image]]] = [
        ("oz-f18-ter-cracked-sidewalk.png", make_cracked_sidewalk),
        ("oz-f18-ter-pine-needle-mountain.png", make_pine_needle_mountain),
        ("oz-f18-ter-school-wood-floor.png", make_school_wood_floor),
        ("oz-f18-ter-subway-concourse-tile.png", make_subway_concourse_tile),
    ]

    allowed = load_palette(PALETTE_PATH)
    sig_params = inspect.signature(verify_sprite).parameters

    with tempfile.TemporaryDirectory(prefix="stage_v31_occult_ter_") as tmp_s:
        stage_dir = Path(tmp_s)
        staged_paths: list[Path] = []

        for fname, fn in builders:
            im = fn()
            assert im.size == (64, 64), f"{fname}: expected (64, 64), got {im.size}"
            out_p = stage_dir / fname
            im.save(out_p, format="PNG")

            v_kwargs: dict[str, object] = {
                "forbid_pure_black": True,
                "max_oklab_dl": MAX_OKLAB_DL,
                "max_adj_dl": MAX_ADJ_DL,
            }
            if "terrain" in sig_params:
                v_kwargs["terrain"] = True

            rep = verify_sprite(out_p, allowed, **v_kwargs)
            assert rep.opaque_pixels == 4096, f"{fname}: expected 4096 opaque px, got {rep.opaque_pixels}"
            if not rep.ok:
                raise RuntimeError(f"{fname} failed verify_sprite: {rep.errors}")

            wrap_r, grid16_r = _verify_toroidal_and_nongrid(im, fname, _rgb_to_oklab_l100)
            print(
                f"  [STAGE OK] {fname:40s} colors={rep.unique_colors:2d} "
                f"dL={rep.oklab_dl_span:5.2f} adj_dL={rep.adj_oklab_dl:4.2f} "
                f"wrap_r={wrap_r:4.2f} grid16_r={grid16_r:4.2f}"
            )
            staged_paths.append(out_p)

        env = dict(os.environ)
        env["PYTHONPATH"] = str(ROOT / "harness" / "object-gen-v2")
        cmd = [
            sys.executable,
            "-m",
            "objectgen_v2.cli",
            "verify",
            "--terrain",
            "--palette",
            str(PALETTE_PATH),
            "--no-pure-black",
            "--max-oklab-dl",
            str(MAX_OKLAB_DL),
            "--max-adj-dl",
            str(MAX_ADJ_DL),
            str(stage_dir),
        ]
        res = subprocess.run(cmd, cwd=str(ROOT), env=env, text=True, capture_output=True)
        sys.stdout.write(res.stdout)
        if res.stderr:
            sys.stderr.write(res.stderr)
        if res.returncode != 0 or "Summary: 4/4 PASS" not in res.stdout:
            raise RuntimeError(f"CLI verify did not pass 4/4 (rc={res.returncode})")

        # Atomic copy into PIECES_DIR (same-filesystem temp file + os.replace)
        for src in staged_paths:
            dst = PIECES_DIR / src.name
            tmp_dst = PIECES_DIR / f".tmp.{os.getpid()}.{src.name}"
            tmp_dst.write_bytes(src.read_bytes())
            os.replace(tmp_dst, dst)

        tmp_meta = OUT_ROOT / f".tmp.{os.getpid()}.meta_v31.json"
        tmp_meta.write_text(json.dumps(META_V31, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp_meta, META_PATH)

    print(f"Published 4/4 verified occult-zombie terrains -> {PIECES_DIR}")
    print(f"Wrote metadata -> {META_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
