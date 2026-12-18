#!/usr/bin/env python3
"""Wild-Frontier Wave 5 — Batch 4: 3 Royal & Sacred-Forest 64x64 Terrains + 3 16-Mask Walls/Hedges.

Genuine `object-gen-v2` Carbon 4 Medium pixel craft locked 100% to `fable-city.json`
(`pv=0, av=0, #000000=0px`, binary alpha 0|255, ZERO green grass halo on all 3 terrains):

  3 x 64x64 Shared-Seam Masters + 47-Blob Autotiles (`synthesize_curb_47`):
    1. `castle-royal-plaza`: Hyrule Castle sunlit pale cream-limestone dressed courtyard
       flagstones with delicate inlaid slate-blue geometric border accents
       (`std <= 11.0`, `grad <= 8.5`, `dL <= 17`, `distinct=16/16`, `green_px=0`).
    2. `korok-moss-meadow`: Korok Forest / Lost Woods rich lush dappled emerald-jade
       velvety moss carpet dotted with tiny pale pink petals & clover tufts
       (`std <= 11.0`, `grad <= 8.5`, `dL <= 17`, `distinct=16/16`, dark shadowed
       forest-loam curb rims — zero bright lime grass halo!).
    3. `castle-carpet-hall`: Hyrule Castle / Temple of Time regal interior dark-crimson
       woven carpet runner & warm gold-ochre patterned hall floor
       (`std <= 11.5`, `grad <= 9.0`, `dL <= 18`, `distinct=16/16`, `green_px=0`).

  3 x 16-Mask Cardinal Walls / Hedges (`N=1, E=2, S=4, W=8`, `m_00.png..m_15.png`):
    1. `hyrule-castle-battlement`: Fortified pale-limestone royal castle rampart parapet
       wall with crenelated stone merlons, crisp 3/4 top coping (`>= 4px`) & subtle
       royal-blue/gold crest molding.
    2. `temple-mossy-colonnade`: Weathered mossy ancient limestone Temple of Time low
       sanctuary wall with ivy tendrils & carved cornice cap (`>= 4px` 3/4 top plane).
    3. `korok-root-hedge`: Lush ancient twisted tree-root & dense emerald leaf-hedge
       border dotted with glowing pale-blue blossoms & crisp 3/4 rounded crown.

Outputs (210 PNGs total = 3 masters + 3*53 terrain blobs + 3*16 fence masks, plus 3x QA sheet):
  - Masters:  `tiledata/wild-frontier/masters64/<slug>_master64.png`
  - Terrains: `tiledata/wild-frontier/terrain/<slug>/m_000.png..m_255.png` (+ `v_0..v_4.png`, `outer.png`)
  - Fences:   `tiledata/wild-frontier/fences/<slug>/m_00.png..m_15.png`
  - QA Sheet: `w5_b4_royal_terrains_3x.png`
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
    "scratch/wild_frontier_w5_vqa/w5_b4_royal_terrains_3x.png"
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


def verify_no_lime_curb_halo(
    rim: CurbRimSpec,
    outer_png: Path,
    R: dict[str, list[Color]],
) -> None:
    """Verify `korok-moss-meadow` outer ground and outer curb rim contain zero bright lime grass halo."""
    bright_lime = {
        R["lawn"][5][:3],     # #73b83e
        R["foliage"][5][:3],  # #73b83e
        R["foliage"][6][:3],  # #a4d468
        R["moss"][5][:3],     # #bcc884
        R["green"][5][:3],    # #a0dca0
    }
    for field_name, col in (
        ("lip_light", rim.lip_light),
        ("lip_mid", rim.lip_mid),
        ("lip_dark", rim.lip_dark),
        ("inner_shade", rim.inner_shade),
    ):
        if col[:3] in bright_lime:
            raise AssertionError(f"CurbRimSpec.{field_name}={col[:3]} uses forbidden bright lime halo!")
    green_outer, hit = count_green_grass_pixels([outer_png], R)
    if green_outer != 0:
        raise AssertionError(f"outer.png contains {green_outer} green grass halo pixels ({hit})")


# ===========================================================================
# 1. CASTLE-ROYAL-PLAZA — Sunlit Pale Cream-Limestone Flagstones + Slate-Blue Inlay
# ===========================================================================

def build_castle_royal_plaza_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam Hyrule Castle sunlit pale cream-limestone dressed courtyard
    flagstones with delicate inlaid slate-blue geometric border accents.

    - Palette window (`kawara[6]`, `stone[5..6]`, `blue[5]`, `cream[3..5]`, `tile[6]`,
      `concrete[5..6]`, `coolwhite[3]`, `ibushi[7]`):
      Oklab L = 76.41 (`#adb3ba`) .. 92.98 (`#f2e8c4`) -> dL = 16.56 <= 17.0!
    - Crisp dressed royal ashlar limestone courses with delicate inlaid slate-blue
      geometric filigree border channels & corner lozenges (`std <= 11.0`, `grad <= 8.5`,
      `seam_delta <= 1.0`, `distinct == 16/16`, `green_px == 0`).
    """
    c_slate_d = R["kawara"][6]     # #adb3ba (L=76.41, Y=178) cool slate-stone groove
    c_mortar  = R["stone"][5]      # #c4b8ac (L=78.92, Y=186) warm dressed limestone mortar
    c_slate_b = R["blue"][5]       # #a0c0e0 (L=79.51, Y=186) inlaid royal slate-blue border accent!
    c_chamf   = R["cream"][3]      # #cdbd92 (L=80.10, Y=189) warm golden-limestone bevel
    c_slate_l = R["tile"][6]       # #b8c8d0 (L=82.30, Y=196) pale slate-blue geometric inlay band
    c_lime_d  = R["concrete"][5]   # #cdc8ba (L=83.29, Y=200) dressed pale limestone cushion
    c_silv_in = R["coolwhite"][3]  # #c4cad6 (L=83.80, Y=202) silver-slate inlay corner node
    c_lime_a  = R["stone"][6]      # #dcd4c4 (L=87.20, Y=213) primary pale limestone flagstone A
    c_cream_a = R["cream"][4]      # #e4d6a8 (L=87.61, Y=213) sunlit warm cream-limestone flagstone B
    c_ivory   = R["ibushi"][7]     # #dcd9cc (L=88.41, Y=216) crisp dressed ivory-limestone slab C
    c_cream_l = R["concrete"][6]   # #e6e2d0 (L=91.11, Y=225) bright sunlit cream-limestone bevel
    c_sun_hi  = R["cream"][5]      # #f2e8c4 (L=92.98, Y=231) gleaming cream-limestone catchlight

    # Per-subcell royal courtyard ashlar & slate-blue geometric inlay layouts:
    # (yt_mid, yb_mid, jx_mid, split2_x, crest_xy, slab_tone_mode)
    configs: list[tuple[int, int, int, int | None, tuple[int, int], int]] = [
        (4, 12, 8,  None, (8, 8),  0),  # b00: balanced royal flagstones + slate-blue diamond node
        (5, 12, 9,  None, (6, 8),  1),  # b01: stepped upper royal course
        (4, 11, 7,  None, (10, 7), 2),  # b02: raised lower courtyard slab
        (4, 12, 6,  11,   (8, 8),  0),  # b03: twin inlaid royal keystone blocks
        (3, 12, 9,  None, (6, 7),  1),  # b04: broad central cream-limestone slab
        (4, 13, 8,  None, (10, 9), 2),  # b05: deep sunlit courtyard block
        (5, 11, 10, None, (7, 8),  0),  # b06: chamfered palace course
        (4, 12, 5,  10,   (8, 7),  1),  # b07: 3-panel royal procession flagstones
        (4, 12, 10, None, (6, 8),  2),  # b08: wide sunlit ivory-cream slab
        (5, 12, 7,  None, (10, 8), 0),  # b09: offset slate-blue border course
        (4, 11, 9,  None, (6, 7),  1),  # b10: royal courtyard ashlar bond
        (3, 12, 6,  11,   (8, 8),  2),  # b11: paired castle court slabs
        (4, 13, 9,  None, (6, 9),  0),  # b12: grand limestone flagstone
        (5, 12, 8,  None, (11, 8), 1),  # b13: inlaid slate-blue cross-joint
        (4, 11, 10, None, (7, 7),  2),  # b14: dressed palace stone course
        (4, 12, 7,  11,   (9, 8),  0),  # b15: interlocking royal ashlar slabs
    ]

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        yt_mid, yb_mid, jx_m, split2, (cx_g, cy_g), tmode = configs[j]

        # Horizontal ashlar joints locked at y=4 and y=12 across collar x in {0..2, 13..15}
        y_top = [4 if (x <= 2 or x >= 13) else yt_mid for x in range(T)]
        y_bot = [12 if (x <= 2 or x >= 13) else yb_mid for x in range(T)]
        if yt_mid != 4:
            y_top[3] = 4
            y_top[12] = 4
        if yb_mid != 12:
            y_bot[3] = 12
            y_bot[12] = 12

        # 1. Sunlit pale cream-limestone dressed flagstone faces (smooth wrap across x=15->0 & y=15->0)
        for y in range(T):
            for x in range(T):
                is_collar = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
                if y < y_top[x] or y >= y_bot[x]:
                    in_mid_span = 5 < x <= 11
                    base = c_cream_a if in_mid_span else c_lime_a
                else:
                    if split2 is not None:
                        lo_x, hi_x = min(jx_m, split2), max(jx_m, split2)
                        if lo_x < x <= hi_x:
                            base = c_cream_a if (tmode != 1) else c_ivory
                        else:
                            base = c_lime_a
                    else:
                        if 3 <= x <= jx_m and tmode == 1:
                            base = c_cream_a
                        elif jx_m < x <= 12 and tmode == 0:
                            base = c_ivory
                        else:
                            base = c_lime_a

                # Subtle 3x2 dressed limestone grain inside slab interior (zero 1px static)
                if not is_collar:
                    hv = h2(x // 3, y // 2, 1511 + j * 19)
                    if hv < 36:
                        base = c_cream_a if base != c_cream_a else c_ivory
                    elif hv > 232:
                        base = c_lime_d
                arr[y, x] = base

        # 2. Dressed limestone mortar + delicate inlaid slate-blue geometric border accents
        for x in range(T):
            yt = y_top[x]
            yb = y_bot[x]
            # Alternating royal slate-blue geometric inlay bar & warm limestone mortar along course seams
            arr[yt, x] = c_slate_b if (x % 4 == 1) else (c_slate_l if (x % 2 == 0) else c_lime_d)
            if yt + 1 < T and 2 <= x <= 13:
                arr[yt + 1, x] = c_cream_l if (x in (4, 9)) else c_ivory

            arr[yb, x] = c_slate_b if (x % 4 == 3) else (c_slate_l if (x % 2 == 1) else c_lime_d)
            if yb + 1 < T and 2 <= x <= 13:
                arr[yb + 1, x] = c_cream_l if (x in (6, 11)) else c_ivory

        # 3. Top & bottom vertical ashlar joints at x=5 (y=0..y_top[5]) and x=11 (y=y_bot[11]..15)
        for y in range(0, y_top[5] + 1):
            arr[y, 5] = c_slate_l if (y % 2 == 1) else c_lime_d
            if 1 <= y < y_top[5]:
                arr[y, 6] = c_ivory
        arr[y_top[5], 5] = c_slate_b

        for y in range(y_bot[11], T):
            arr[y, 11] = c_slate_l if (y % 2 == 0) else c_lime_d
            if y_bot[11] < y <= 14:
                arr[y, 12] = c_ivory
        arr[y_bot[11], 11] = c_slate_b

        # 4. Central vertical ashlar joint(s) strictly inside x=3..12 with inlaid slate-blue trim
        for y in range(y_top[jx_m], y_bot[jx_m] + 1):
            arr[y, jx_m] = c_slate_b if (y == 8) else (c_slate_l if (y % 2 == 1) else c_chamf)
            if y_top[jx_m] < y < y_bot[jx_m] and jx_m + 1 <= 12:
                arr[y, jx_m + 1] = c_ivory

        if split2 is not None:
            for y in range(y_top[split2], y_bot[split2] + 1):
                arr[y, split2] = c_slate_l if (y % 2 == 0) else c_lime_d
                if y_top[split2] < y < y_bot[split2] and split2 + 1 <= 12:
                    arr[y, split2 + 1] = c_ivory

        # 5. Signature Hyrule royal inlaid slate-blue geometric lozenge/border accent inside 4..11 x 6..10
        cx = min(11, max(4, cx_g))
        cy = min(10, max(6, cy_g))
        arr[cy, cx] = c_slate_d if (j % 4 == 0) else c_slate_b
        arr[cy, cx - 1] = c_slate_b
        arr[cy, cx + 1] = c_slate_l
        arr[cy - 1, cx] = c_silv_in
        arr[cy + 1, cx] = c_slate_l
        if cx + 2 <= 12:
            arr[cy, cx + 2] = c_cream_l

        # Guarantee 16/16 byte-distinct subcells with sunlit pale cream-limestone catchlight
        px_u = 3 + ((j * 5) % 9)
        py_u = 5 + (j % 6)
        if abs(px_u - cx) + abs(py_u - cy) > 1:
            arr[py_u, px_u] = c_sun_hi

        return arr

    subcells = [paint_subcell(j) for j in range(16)]
    return assemble_master_64(subcells)


# ===========================================================================
# 2. KOROK-MOSS-MEADOW — Lush Dappled Emerald-Jade Velvety Moss + Pink Petals
# ===========================================================================

def build_korok_moss_meadow_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam Korok Forest / Lost Woods rich lush dappled emerald-jade
    velvety moss carpet dotted with tiny pale pink petals & clover tufts.

    - Palette window (`moss[3..4]`, `green[3..4]`, `teal[3..4]`, `lawn[4]`, `pink[3..4]`,
      `midori[5]`, `foliage[5]`, `kinari[2]`):
      Oklab L = 59.16 (`#768644`) .. 75.84 (`#e09aa8`) -> dL = 16.69 <= 17.0!
    - Velvety emerald-jade moss swells (`green[3]`, `teal[3]`, `midori[5]`, `green[4]`, `teal[4]`)
      dotted with 3-leaf clover tufts and tiny pale sakura-pink fallen Korok petals (`pink[4]`
      cushioned by `pink[3]` / `kinari[2]`), `std <= 11.0`, `grad <= 8.5`, `distinct == 16/16`.
    """
    c_moss_sh = R["moss"][3]     # #768644 (L=59.16, Y=122) soft olive-moss hollow cushion
    c_emer_d  = R["green"][3]    # #3c9858 (L=60.81, Y=117) rich lush emerald moss carpet body!
    c_jade_d  = R["teal"][3]     # #3c9888 (L=62.02, Y=123) deep Lost Woods emerald-jade moss!
    c_clov_d  = R["lawn"][4]     # #5c9c3d (L=62.85, Y=126) lush forest clover leaf base
    c_pet_sh  = R["pink"][3]     # #c47088 (L=64.49, Y=140) soft rose-pink petal calyx
    c_sage_m  = R["midori"][5]   # #7ea67e (L=68.48, Y=149) velvety misty Korok sage-jade moss
    c_moss_l  = R["moss"][4]     # #98a85e (L=70.19, Y=155) sun-dappled velvety moss swell
    c_clov_m  = R["foliage"][5]  # #73b83e (L=71.18, Y=149) vibrant clover trefoil leaf
    c_emer_l  = R["green"][4]    # #68bc74 (L=72.37, Y=155) sunlit dappled emerald moss & clover!
    c_blush   = R["kinari"][2]   # #b8a49e (L=73.43, Y=169) warm dew-blush petal cushion
    c_jade_l  = R["teal"][4]     # #6cbca0 (L=73.58, Y=161) luminous pale jade dew-clover highlight!
    c_petal   = R["pink"][4]     # #e09aa8 (L=75.84, Y=177) tiny pale sakura-pink Korok petal!

    # Per-subcell organic clover tufts & tiny pale pink petals (strictly inside 3..11 x 3..11):
    # (dapple_dy1, dapple_dy2, clovers[(x,y,jade_variant)], petals[(x,y)])
    moss_configs: list[tuple[int, int, list[tuple[int, int, bool]], list[tuple[int, int]]]] = [
        (0,  0,  [(4, 5, True),  (9, 10, False)], [(10, 5), (5, 11)]),   # b00
        (1,  0,  [(5, 6, False), (10, 9, True)],  [(4, 10)]),            # b01
        (0, -1,  [(3, 5, True),  (9, 11, False)], [(10, 6), (6, 9)]),    # b02
        (-1, 0,  [(6, 5, False), (10, 10, True)], [(4, 8)]),             # b03
        (0,  1,  [(4, 6, True),  (8, 10, False)], [(10, 5), (4, 11)]),   # b04
        (1, -1,  [(5, 5, False), (10, 8, True)],  [(6, 11)]),            # b05
        (-1, 1,  [(3, 7, True),  (9, 5, False)],  [(10, 10), (5, 4)]),   # b06
        (0,  0,  [(6, 6, False), (10, 11, True)], [(4, 9)]),             # b07
        (1,  0,  [(4, 5, False), (9, 9, True)],   [(11, 5), (5, 11)]),   # b08
        (0, -1,  [(5, 7, True),  (10, 5, False)], [(4, 11)]),            # b09
        (-1, 0,  [(3, 6, False), (8, 10, True)],  [(10, 6), (5, 9)]),    # b10
        (0,  1,  [(6, 5, True),  (10, 9, False)], [(4, 7)]),             # b11
        (1,  1,  [(4, 8, True),  (9, 5, False)],  [(10, 11), (5, 5)]),   # b12
        (-1, -1, [(5, 6, False), (10, 10, True)], [(4, 10)]),            # b13
        (0,  0,  [(3, 5, True),  (8, 9, False)],  [(10, 7), (6, 11)]),   # b14
        (1, -1,  [(6, 7, False), (10, 5, True)],  [(4, 5), (9, 11)]),    # b15
    ]

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        dy1, dy2, clovers, petals = moss_configs[j]

        # 1. Lush velvety emerald-jade moss carpet base (4x2 rounded organic moss cushions)
        #    Centered on lush dappled emerald-jade (`green[4]`/`midori[5]`/`teal[4]`) with soft
        #    deep emerald-jade canopy shadows (`teal[3]`/`green[3]`) so figure-ground stays calm!
        for y in range(T):
            for x in range(T):
                is_collar = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
                gx = 0 if is_collar else (x // 4)
                gy = (y // 2) % 7 if is_collar else (y // 2)
                hv = h2(gx, gy, 1607 + (0 if is_collar else j * 29))
                if hv < 96:
                    col = c_emer_l
                elif hv < 176:
                    col = c_sage_m
                elif hv < 224:
                    col = c_clov_m if not is_collar else c_emer_l
                else:
                    col = c_jade_l
                arr[y, x] = col

        # 2. Two gentle dappled emerald-jade canopy shadow & light swells wrapping cleanly at y=4 and y=11
        for x in range(T):
            in_mid = 4 <= x <= 11
            yr1 = 4 + (dy1 if in_mid else 0)
            yr2 = 11 + (dy2 if in_mid else 0)

            if not (6 + (j % 3) <= x <= 8 + (j % 3)):
                spx(arr, x, yr1 - 1, c_jade_d if (x % 3 == 1) else (c_clov_d if (x % 2 == 0) else c_sage_m))
                spx(arr, x, yr1, c_sage_m if (x % 2 == 0) else c_emer_l)
                spx(arr, x, yr1 + 1, c_jade_l if (x in (4, 9)) else c_emer_l)

            if not (4 + ((j * 2) % 4) <= x <= 6 + ((j * 2) % 4)):
                spx(arr, x, yr2 - 1, c_emer_d if (x == 7) else (c_jade_d if (x % 3 == 0) else c_sage_m))
                spx(arr, x, yr2, c_emer_l if (x % 2 == 0) else c_moss_l)
                spx(arr, x, yr2 + 1, c_sage_m)

        # 3. Crisp 3-leaf Korok clover tufts (2x2 trefoil clusters) inside x=3..11, y=3..11
        for cx_c, cy_c, is_jade in clovers:
            if 3 <= cx_c <= 11 and 3 <= cy_c <= 11:
                arr[cy_c, cx_c] = c_jade_l if is_jade else c_emer_l
                arr[cy_c, cx_c + 1] = c_clov_m if is_jade else c_jade_l
                arr[cy_c + 1, cx_c] = c_jade_d if is_jade else c_emer_d
                arr[cy_c + 1, cx_c + 1] = c_clov_d

        # 4. Tiny pale sakura-pink fallen Korok blossom petals (softly cushioned 2px petal pair)
        for px_p, py_p in petals:
            if 3 <= px_p <= 11 and 3 <= py_p <= 11:
                arr[py_p, px_p] = c_petal
                arr[py_p, px_p + 1] = c_blush if ((px_p + py_p) % 2 == 0) else c_pet_sh
                if py_p + 1 <= 12:
                    arr[py_p + 1, px_p] = c_sage_m

        # Guarantee 16/16 byte-distinct subcells
        ux = 3 + ((j * 5) % 9)
        uy = 3 + ((j * 3) % 9)
        if arr[uy, ux, 0] != c_petal[0]:
            arr[uy, ux] = c_jade_l

        return arr

    subcells = [paint_subcell(j) for j in range(16)]
    return assemble_master_64(subcells)


# ===========================================================================
# 3. CASTLE-CARPET-HALL — Dark-Crimson Woven Carpet Runner & Gold-Ochre Hall Floor
# ===========================================================================

def build_castle_carpet_hall_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam Hyrule Castle / Temple of Time regal interior dark-crimson
    woven carpet runner & warm gold-ochre patterned hall floor.

    - Palette window (`maple[3..4]`, `aka[3..4]`, `yellow[1..2]`, `cedar[2..3]`,
      `rooftile[3]`, `pink[2]`, `brick[4]`, `red[3]`, `floorwood[3]`, `straw[2]`, `cha[5]`):
      Oklab L = 45.33 (`#942c30`) .. 62.93 (`#b47a4c`) -> dL = 17.60 <= 18.0!
    - Rich woven dark-crimson royal carpet twill panels framed by continuous interlocking
      warm gold-ochre patterned hall trim bands & Hylian crest diamond medallions
      (`std <= 11.5`, `grad <= 9.0`, `seam_delta <= 1.0`, `distinct == 16/16`, `green_px == 0`).
    """
    c_crim_d  = R["maple"][3]      # #942c30 (L=45.33, Y=76)  deep regal dark-crimson carpet pile!
    c_garnet  = R["aka"][3]        # #8e3c38 (L=46.58, Y=84)  dark garnet-crimson tapestry shadow
    c_gold_sh = R["yellow"][1]     # #7a5420 (L=47.69, Y=89)  antique dark-bronze gold trim groove
    c_och_jnt = R["cedar"][2]      # #7a543e (L=48.15, Y=93)  warm bronze-ochre hall stone joint
    c_crim_m  = R["rooftile"][3]   # #a04a38 (L=51.51, Y=98)  woven crimson-vermilion carpet midtone
    c_damask  = R["pink"][2]       # #984c6a (L=51.90, Y=102) royal burgundy damask weave thread
    c_crim_w  = R["brick"][4]      # #a8503e (L=53.74, Y=104) warm woven crimson tapestry twill
    c_crim_l  = R["red"][3]        # #b84434 (L=54.38, Y=101) rich royal crimson carpet highlight
    c_scar_l  = R["maple"][4]      # #b44c3c (L=54.94, Y=105) velvety crimson-scarlet weave crest
    c_cush    = R["aka"][4]        # #ac5640 (L=55.32, Y=109) warm crimson-to-ochre brocade bridge
    c_amber_o = R["floorwood"][3]  # #a4662c (L=56.75, Y=114) warm amber-ochre patterned hall band
    c_brass   = R["straw"][2]      # #857644 (L=56.79, Y=117) antique burnished brass-gold filigree
    c_ochre_m = R["cedar"][3]      # #9a7048 (L=57.85, Y=120) dressed warm gold-ochre hall floor tile
    c_gold_hi = R["yellow"][2]     # #aa8024 (L=62.52, Y=130) gleaming royal gold-ochre brocade!
    c_ochre_l = R["cha"][5]        # #b47a4c (L=62.93, Y=134) sunlit warm gold-ochre patterned inlay!

    # Per-subcell royal carpet medallion & gold-ochre hall band variations:
    # (crest_x, crest_y, crest_style, rib_x)
    hall_configs: list[tuple[int, int, int, int | None]] = [
        (8, 8, 0, None),  # b00: centered royal gold-ochre diamond crest on woven crimson runner
        (7, 8, 1, 11),    # b01: royal trefoil medallion + gold-ochre cross-band
        (9, 8, 2, 5),     # b02: Temple lozenge crest + west gold-ochre cross-band
        (8, 8, 0, 4),     # b03: paired royal sanctuary brocade panel
        (6, 8, 1, 10),    # b04
        (9, 7, 2, None),  # b05
        (7, 8, 0, 11),    # b06
        (8, 8, 1, 5),     # b07
        (9, 8, 0, None),  # b08
        (6, 7, 2, 10),    # b09
        (8, 8, 1, 4),     # b10
        (7, 8, 2, 11),    # b11
        (8, 7, 0, 5),     # b12
        (9, 8, 1, None),  # b13
        (6, 8, 2, 10),    # b14
        (8, 8, 0, 11),    # b15
    ]

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        cx_m, cy_m, cstyle, rib_x = hall_configs[j]

        # 1. Regal interior layout:
        #    - y in {0, 15}: Warm gold-ochre patterned hall floor border course (wraps y=15->0 seamlessly!)
        #    - y in {1, 14}: Burnished gold-ochre & crimson brocade carpet runner border band!
        #    - y in {2..13}: Regal woven dark-crimson royal carpet runner field (`c_crim_m`, `c_crim_l`,
        #      `c_crim_w`, `c_damask`, with deep crimson velvet pockets `c_garnet` / `c_crim_d`)!
        for y in range(T):
            for x in range(T):
                is_collar = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
                if y in (0, 15):
                    # Warm gold-ochre patterned hall floor border course (x=15->0 & y=15->0 periodic!)
                    if x in (4, 12):
                        col = c_gold_sh
                    elif x % 4 in (1, 2):
                        col = c_gold_hi if ((x + y) % 2 == 0) else c_amber_o
                    else:
                        col = c_amber_o if (x % 2 == 0) else c_och_jnt
                elif y in (1, 14):
                    # Burnished gold-ochre runner trim cushioned into deep crimson brocade
                    if x % 4 == 0:
                        col = c_gold_sh
                    elif x % 2 == 1:
                        col = c_amber_o
                    else:
                        col = c_damask
                else:
                    # Deep regal dark-crimson woven velvet carpet runner pile (y=2..13): 4x2 damask twill
                    wx = 0 if is_collar else (x // 4)
                    wy = y // 2
                    hv = h2(wx, wy, 1723 + (0 if is_collar else j * 31))
                    if hv < 34 and not is_collar:
                        col = c_crim_d if (hv < 12) else c_garnet
                    elif hv < 128:
                        col = c_damask
                    elif hv < 198:
                        col = c_crim_l
                    else:
                        col = c_scar_l
                arr[y, x] = col

        # 2. Optional subtle transverse gold-ochre brocade rib across carpet field (strictly interior x=4..11)
        if rib_x is not None and 4 <= rib_x <= 11:
            for y in range(2, 14):
                arr[y, rib_x] = c_amber_o if (y % 2 == 0) else c_gold_sh
                if y in (5, 10):
                    arr[y, rib_x] = c_gold_hi

        # 3. Woven royal gold-ochre Hylian / Temple crest medallion centered on dark-crimson carpet (y=5..10)
        cx = min(10, max(5, cx_m))
        cy = min(9, max(6, cy_m))
        if cstyle == 0:
            # Diamond royal gold crest with crimson jewel heart
            arr[cy, cx] = c_scar_l
            arr[cy - 1, cx] = c_gold_hi
            arr[cy + 1, cx] = c_amber_o
            arr[cy, cx - 1] = c_gold_hi
            arr[cy, cx + 1] = c_amber_o
            arr[cy - 1, cx - 1] = c_gold_sh
            arr[cy + 1, cx + 1] = c_gold_sh
        elif cstyle == 1:
            # Royal 3-point Hylian wing/trefoil gold brocade emblem
            arr[cy, cx] = c_gold_hi
            arr[cy, cx - 1] = c_amber_o
            arr[cy, cx + 1] = c_amber_o
            arr[cy - 1, cx] = c_gold_hi
            arr[cy + 1, cx - 1] = c_gold_sh
            arr[cy + 1, cx + 1] = c_gold_sh
        else:
            # Temple of Time hourglass/lozenge gold filigree knot
            arr[cy, cx] = c_gold_hi
            arr[cy - 1, cx - 1] = c_gold_hi
            arr[cy - 1, cx + 1] = c_amber_o
            arr[cy + 1, cx - 1] = c_amber_o
            arr[cy + 1, cx + 1] = c_gold_sh
            arr[cy, cx - 1] = c_damask
            arr[cy, cx + 1] = c_damask

        # Guarantee 16/16 byte-distinct subcells
        ux = 3 + ((j * 5) % 9)
        uy = 4 + (j % 7)
        if abs(ux - cx) + abs(uy - cy) > 2:
            arr[uy, ux] = c_scar_l

        return arr

    subcells = [paint_subcell(j) for j in range(16)]
    return assemble_master_64(subcells)


# ===========================================================================
# 4. WALL 1: HYRULE-CASTLE-BATTLEMENT (16-Mask Cardinal Autotile, N=1..W=8)
# ===========================================================================

def draw_hyrule_castle_battlement(mask: int, R: dict[str, list[Color]]) -> np.ndarray:
    """Fortified pale-limestone royal castle rampart parapet wall with crenelated stone
    merlons, crisp 3/4 top coping (`>= 4px`) & subtle royal-blue/gold crest molding.

    - Crisp 3/4 pale-limestone top coping (`y=2..5` = 4px everywhere, `y=1..5` = 5px on
      crenelated stone merlons!) + subtle royal-blue & gold Hylian crest molding frieze
      (`y=7..9`) + fortified dressed limestone ashlar rampart base (`y=10..13`) + soft
      cool slate drop shadow (`y=14`).
    - Exact 4-way seam profiles:
      * E-W (`x=0` when W=1, `x=15` when E=1): `y=2..14` opaque (`y=0..1, 15` alpha=0).
      * S-N (`y=0` when N=1, `y=15` when S=1): `x=4..11` opaque (`x=0..3, 12..15` alpha=0).
    """
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_d   = R["kawara"][3]     # #51597c soft royal slate courtyard drop shadow
    sh_s   = R["kawara"][4]     # #6a7592 softer outer shadow penumbra

    # Fortified pale cream-limestone rampart stone
    st_out = R["stone"][1]      # #4a3a52 grounded dark castle plinth contour (non-black!)
    st_jnt = R["stone"][2]      # #6d6363 deep cornice shadow / ashlar mortar joint
    st_drk = R["stone"][3]      # #928484 shaded limestone face
    st_mid = R["stone"][5]      # #c4b8ac dressed warm-pale limestone block
    st_lit = R["stone"][6]      # #dcd4c4 sunlit pale limestone ashlar face
    cp_mid = R["cream"][4]      # #e4d6a8 warm cream-limestone 3/4 coping body
    cp_lit = R["cream"][5]      # #f2e8c4 sunlit 3/4 pale-limestone coping top plane
    cp_hi  = R["cream"][6]      # #faf3dc gleaming merlon coping crest highlight

    # Subtle Royal-Blue & Gold Hylian Crest Molding
    bl_drk = R["blue"][1]       # #1c3068 deep royal-blue molding recess
    bl_mid = R["blue"][2]       # #2c4c90 regal Hylian royal-blue frieze band
    bl_lit = R["blue"][3]       # #4470b0 sunlit royal-blue crest enamel
    bl_hi  = R["blue"][4]       # #6c98cc bright slate-blue crest bevel
    gd_drk = R["yellow"][2]     # #aa8024 burnished royal gold molding shadow
    gd_mid = R["yellow"][3]     # #d4ac38 royal Hylian gold crest molding
    gd_hi  = R["yellow"][4]     # #ecd060 gleaming sunlit gold crest highlight

    def paint_ew_col(x: int) -> None:
        # Crenelated castle merlons at x in {2..5, 10..13}; embrasure crenels at {0,1, 6..9, 14,15}
        # Notice x=0 and x=15 are locked to y=2..14 opaque!
        in_merlon = x in (2, 3, 4, 5, 10, 11, 12, 13)
        merlon_l = x in (2, 10)
        merlon_r = x in (5, 13)

        # 1) Crisp 3/4 Pale-Limestone Top Coping (>= 4px tall: y=2..5 everywhere, y=1..5 on merlons!)
        if in_merlon:
            spx(arr, x, 1, st_jnt if merlon_r else st_drk)
            spx(arr, x, 2, cp_hi if not merlon_r else cp_mid)
            spx(arr, x, 3, cp_hi if merlon_l else cp_lit)
            spx(arr, x, 4, gd_mid if x in (3, 4, 11, 12) else cp_mid)
            spx(arr, x, 5, cp_lit if not merlon_r else st_mid)
        else:
            spx(arr, x, 2, st_drk)
            spx(arr, x, 3, cp_lit)
            spx(arr, x, 4, cp_mid)
            spx(arr, x, 5, st_lit)

        # 2) Cornice Shadow (y=6) + Subtle Royal-Blue & Gold Crest Molding Frieze (y=7..9)
        spx(arr, x, 6, st_jnt)
        fmod = x % 8
        if fmod in (3, 4):
            # Golden Hylian crest lozenge set into the royal-blue molding band
            spx(arr, x, 7, gd_hi if fmod == 3 else gd_mid)
            spx(arr, x, 8, gd_mid if fmod == 3 else gd_drk)
            spx(arr, x, 9, bl_drk)
        elif fmod in (0, 7):
            # Carved pale-limestone pilaster divider framing the royal-blue frieze
            spx(arr, x, 7, st_lit)
            spx(arr, x, 8, st_mid)
            spx(arr, x, 9, st_drk)
        else:
            spx(arr, x, 7, bl_hi if fmod in (1, 2) else bl_lit)
            spx(arr, x, 8, bl_mid)
            spx(arr, x, 9, gd_drk if fmod in (2, 5) else bl_drk)

        # 3) Fortified Dressed Pale-Limestone Ashlar Rampart Plinth (y=10..13) + Drop Shadow (y=14)
        ashlar_j1 = (x % 6 == 2)
        ashlar_j2 = (x % 6 == 5)
        spx(arr, x, 10, st_drk if ashlar_j1 else cp_lit)
        spx(arr, x, 11, st_jnt if ashlar_j1 else st_lit)
        spx(arr, x, 12, st_jnt if ashlar_j2 else st_mid)
        spx(arr, x, 13, st_out)
        spx(arr, x, 14, sh_d)

    def paint_ns_row(y: int, *, east_arm: bool = False) -> None:
        # 7px-wide fortified N-S rampart wall (x=4..10) with 4px-wide 3/4 top coping (x=5..8) + east shadow (x=11)
        merlon_dip = (y % 6 in (2, 3))
        crest_gem = (y % 6 in (0, 5))
        spx(arr, 4, y, st_jnt)
        if merlon_dip:
            # Embrasure dip along 4px-wide 3/4 stone coping plane (x=5..8)
            spx(arr, 5, y, cp_lit)
            spx(arr, 6, y, cp_mid)
            spx(arr, 7, y, st_lit)
            spx(arr, 8, y, st_mid)
        else:
            # Raised merlon cap along 4px-wide 3/4 stone coping plane (x=5..8)
            spx(arr, 5, y, cp_hi)
            spx(arr, 6, y, cp_lit)
            spx(arr, 7, y, gd_mid if crest_gem else cp_mid)
            spx(arr, 8, y, bl_lit if crest_gem else st_lit)
        # Shaded east vertical rampart face showing royal-blue/gold molding strip
        spx(arr, 9, y, gd_mid if (y % 6 == 0) else (bl_mid if crest_gem else st_drk))
        spx(arr, 10, y, st_out)

        if east_arm and 2 <= y <= 13:
            if y == 2:
                spx(arr, 9, y, st_drk)
                spx(arr, 10, y, cp_hi)
                spx(arr, 11, y, cp_hi)
            elif y in (3, 4):
                spx(arr, 9, y, cp_lit)
                spx(arr, 10, y, cp_lit if y == 3 else gd_mid)
                spx(arr, 11, y, cp_mid)
            elif y == 5:
                spx(arr, 9, y, st_lit)
                spx(arr, 10, y, cp_lit)
                spx(arr, 11, y, st_mid)
            elif y == 6:
                spx(arr, 10, y, st_jnt)
                spx(arr, 11, y, st_jnt)
            elif 7 <= y <= 9:
                spx(arr, 10, y, gd_hi if y == 7 else bl_mid)
                spx(arr, 11, y, bl_lit if y == 7 else (bl_mid if y == 8 else gd_drk))
            elif y in (10, 11, 12):
                spx(arr, 10, y, cp_lit if y == 10 else st_mid)
                spx(arr, 11, y, st_lit if y < 12 else st_mid)
            else:
                spx(arr, 11, y, st_out)
        else:
            spx(arr, 11, y, sh_d)

    def paint_royal_turret_post() -> None:
        # Fortified square Hyrule Castle corner/end bastion turret with >=4px 3/4 crenelated cap & royal crest!
        cy0 = 1
        cx0 = 4 if (n and s and not w) else 3

        # 1) Broad 3/4 Crenelated Turret Coping Cap (y=1..5 -> 5px tall 3/4 top plane!)
        fpx(arr, cx0, cy0, 11, 6, st_jnt)
        fpx(arr, cx0 + 1, cy0 + 1, 10, 5, cp_lit)
        # NW sunlit turret merlon rim
        fpx(arr, cx0 + 1, cy0 + 1, 9, cy0 + 2, cp_hi)
        spx(arr, cx0 + 1, cy0 + 2, cp_hi)
        # Recessed royal-blue & gold crest jewel on top of turret cap (y=3..4)
        spx(arr, 6, 3, gd_hi)
        spx(arr, 7, 3, bl_hi)
        spx(arr, 8, 3, bl_mid)
        spx(arr, 6, 4, cp_mid)
        spx(arr, 7, 4, gd_mid)
        spx(arr, 8, 4, cp_mid)
        # Front 3/4 coping lip at y=5
        fpx(arr, cx0 + 1, 5, 10, 6, cp_mid)
        spx(arr, cx0 + 1, 5, cp_lit)

        if n:
            for x in range(5, 9):
                spx(arr, x, 1, cp_hi if x <= 6 else cp_lit)
        if w:
            for y in (3, 4, 5):
                spx(arr, cx0, y, cp_lit if y < 5 else st_lit)
        if e:
            for y in (3, 4, 5):
                spx(arr, 10, y, cp_lit if y < 5 else st_mid)

        # 2) Fortified turret shaft with royal-blue & gold Hylian shield crest when not continuing south
        if not s:
            for y in range(6, 13):
                spx(arr, cx0, y, st_out)
                spx(arr, 10, y, st_out if not e else st_drk)
                if y == 6:
                    fpx(arr, cx0 + 1, y, 10, y + 1, st_jnt)
                elif y == 7:
                    spx(arr, cx0 + 1, y, st_lit)
                    spx(arr, 5, y, gd_hi)
                    spx(arr, 6, y, bl_hi)
                    spx(arr, 7, y, gd_hi)
                    spx(arr, 8, y, bl_lit)
                    spx(arr, 9, y, st_drk)
                elif y == 8:
                    spx(arr, cx0 + 1, y, st_lit)
                    spx(arr, 5, y, bl_lit)
                    spx(arr, 6, y, gd_hi)
                    spx(arr, 7, y, gd_mid)
                    spx(arr, 8, y, bl_mid)
                    spx(arr, 9, y, st_drk)
                elif y == 9:
                    spx(arr, cx0 + 1, y, st_mid)
                    spx(arr, 5, y, bl_mid)
                    spx(arr, 6, y, bl_mid)
                    spx(arr, 7, y, gd_mid)
                    spx(arr, 8, y, bl_drk)
                    spx(arr, 9, y, st_drk)
                elif y == 10:
                    fpx(arr, cx0 + 1, y, 10, y + 1, cp_lit)
                    spx(arr, 9, y, st_mid)
                else:
                    spx(arr, cx0 + 1, y, st_lit if y == 11 else st_mid)
                    spx(arr, 5, y, st_lit)
                    spx(arr, 6, y, st_mid)
                    spx(arr, 7, y, st_mid)
                    spx(arr, 8, y, st_drk)
                    spx(arr, 9, y, st_drk)
            fpx(arr, cx0, 13, 11, 14, st_out)
            fpx(arr, cx0, 14, 12, 15, sh_d)
            spx(arr, cx0, 14, sh_s)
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

    paint_royal_turret_post()

    if s:
        for x, col in ((5, cp_hi), (6, cp_lit), (7, cp_mid), (8, st_lit)):
            spx(arr, x, 5, col)

    return arr


# ===========================================================================
# 5. WALL 2: TEMPLE-MOSSY-COLONNADE (16-Mask Cardinal Autotile, N=1..W=8)
# ===========================================================================

def draw_temple_mossy_colonnade(mask: int, R: dict[str, list[Color]]) -> np.ndarray:
    """Weathered mossy ancient limestone Temple of Time low sanctuary wall with ivy tendrils
    & carved cornice cap (`>= 4px` 3/4 top plane).

    - Carved ancient Temple limestone cornice cap (`y=2..5` = 4px everywhere, `y=1..5` = 5px
      on carved sanctuary pediment capitals!) draped with creeping emerald-olive moss cushions
      + fluted classical colonnade metope/pilaster wall (`y=6..12`) with cascading ivy tendrils
      + weathered plinth (`y=13`) + soft sanctuary floor drop shadow (`y=14`).
    - Exact 4-way seam profiles:
      * E-W (`x=0` when W=1, `x=15` when E=1): `y=2..14` opaque (`y=0..1, 15` alpha=0).
      * S-N (`y=0` when N=1, `y=15` when S=1): `x=4..11` opaque (`x=0..3, 12..15` alpha=0).
    """
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_d   = R["pavement"][1]    # #403a56 grounded ancient sanctuary drop shadow
    sh_s   = R["pavement"][2]    # #5a546c soft outer sanctuary penumbra

    # Weathered ancient Temple of Time warm-grey & ivory limestone
    tm_out = R["flagstone"][1]   # #44443e dark weathered sanctuary stone contour
    tm_jnt = R["flagstone"][2]   # #605f52 carved cornice undercut & flute groove
    tm_drk = R["flagstone"][3]   # #7e7c68 weathered shaded limestone drum
    tm_mid = R["flagstone"][4]   # #9c9a82 aged Temple limestone ashlar face
    tm_lit = R["flagstone"][5]   # #bab8a0 sunlit weathered limestone cornice front
    tm_top = R["stone"][6]       # #dcd4c4 broad 3/4 carved Temple cornice top plane
    tm_hi  = R["ibushi"][7]      # #dcd9cc sunlit carved ivory-limestone cornice crest
    gd_rel = R["straw"][3]       # #aa9c5c faded antique gold sacred relief accent

    # Creeping sanctuary moss cushions & cascading ivy tendrils
    ms_out = R["foliage"][1]     # #163428 deep shaded ivy vine tuck
    ms_drk = R["moss"][1]        # #3a4526 dark olive moss crevice
    ms_mid = R["moss"][2]        # #566432 lush weathered sanctuary moss body
    ms_lit = R["moss"][3]        # #768644 sunlit velvety cornice moss patch
    ms_hi  = R["moss"][4]        # #98a85e bright dappled moss highlight
    iv_mid = R["foliage"][3]     # #2f6a36 trailing emerald ivy tendril leaf
    iv_lit = R["foliage"][4]     # #4b8c3c sunlit ivy leaf tip

    def paint_ew_col(x: int) -> None:
        # Carved Temple colonnade pilaster capitals at x in {1,2, 7,8, 13,14}; mossy metopes between
        is_pilaster = x in (1, 2, 7, 8, 13, 14)
        cap_rise = x in (2, 7, 8, 13)
        moss_drape = x in (3, 4, 5, 10, 11)
        ivy_vine_x = x in (4, 11)

        # 1) Carved Classical Cornice Cap (>= 4px 3/4 top plane: y=2..5, + y=1 on capitals!)
        if cap_rise:
            spx(arr, x, 1, tm_jnt if x in (8, 13) else tm_drk)
        if moss_drape:
            # Weathered moss cushion organically draping across part of the 4px 3/4 cornice cap
            spx(arr, x, 2, ms_drk if x in (3, 10) else tm_jnt)
            spx(arr, x, 3, ms_hi if x in (4, 10) else ms_lit)
            spx(arr, x, 4, ms_lit if x != 5 else tm_top)
            spx(arr, x, 5, iv_lit if ivy_vine_x else ms_mid)
        else:
            spx(arr, x, 2, tm_hi if cap_rise else tm_jnt)
            spx(arr, x, 3, tm_hi if is_pilaster else tm_top)
            spx(arr, x, 4, tm_top if is_pilaster else tm_lit)
            spx(arr, x, 5, tm_lit if (x % 2 == 0) else gd_rel)

        # 2) Cornice Undercut (y=6) + Fluted Colonnade Sanctuary Wall & Trailing Ivy Tendrils (y=7..11)
        spx(arr, x, 6, ms_out if ivy_vine_x else tm_jnt)
        if ivy_vine_x:
            # Cascading Temple ivy tendril hanging from the mossy cornice down the limestone face!
            spx(arr, x, 7, iv_lit)
            spx(arr, x, 8, iv_mid)
            spx(arr, x, 9, ms_lit if x == 4 else iv_lit)
            spx(arr, x, 10, iv_mid if x == 4 else tm_mid)
            spx(arr, x, 11, ms_drk if x == 4 else tm_lit)
        elif x in (5, 10):
            # Secondary diagonal ivy leaf offshoot beside main tendril + recessed carved metope
            spx(arr, x, 7, ms_mid)
            spx(arr, x, 8, iv_lit if x == 5 else tm_drk)
            spx(arr, x, 9, tm_drk)
            spx(arr, x, 10, gd_rel)  # faint sacred Temple carved stone relief bar
            spx(arr, x, 11, tm_lit)
        elif is_pilaster:
            left_flute = x in (1, 7, 13)
            spx(arr, x, 7, tm_top if left_flute else tm_mid)
            spx(arr, x, 8, tm_lit if left_flute else tm_jnt)
            spx(arr, x, 9, tm_lit if left_flute else tm_jnt)
            spx(arr, x, 10, tm_top if left_flute else tm_mid)
            spx(arr, x, 11, tm_hi if left_flute else tm_lit)
        else:
            # Recessed ancient sanctuary metope panel
            spx(arr, x, 7, tm_drk)
            spx(arr, x, 8, tm_mid)
            spx(arr, x, 9, gd_rel if x in (6, 12) else tm_drk)
            spx(arr, x, 10, tm_drk)
            spx(arr, x, 11, tm_lit)

        # 3) Weathered Mossy Plinth Base (y=12..13) + Soft Sanctuary Shadow (y=14)
        spx(arr, x, 12, ms_mid if (x in (0, 3, 4, 9, 10, 15)) else tm_mid)
        spx(arr, x, 13, ms_out if (x in (3, 4, 10)) else tm_out)
        spx(arr, x, 14, sh_d)

    def paint_ns_row(y: int, *, east_arm: bool = False) -> None:
        # 7px-wide N-S Temple sanctuary colonnade wall (x=4..10) with 4px 3/4 cornice cap (x=5..8) + shadow (x=11)
        moss_band = (y % 6 in (2, 3))
        flute_cap = (y % 6 in (0, 5))
        spx(arr, 4, y, ms_drk if moss_band else tm_jnt)
        if moss_band:
            spx(arr, 5, y, ms_hi if (y % 2 == 0) else ms_lit)
            spx(arr, 6, y, ms_lit)
            spx(arr, 7, y, iv_lit if (y % 2 == 0) else ms_mid)
            spx(arr, 8, y, iv_mid)
        elif flute_cap:
            spx(arr, 5, y, tm_hi)
            spx(arr, 6, y, tm_top)
            spx(arr, 7, y, gd_rel)
            spx(arr, 8, y, tm_lit)
        else:
            spx(arr, 5, y, tm_top)
            spx(arr, 6, y, tm_top)
            spx(arr, 7, y, tm_lit)
            spx(arr, 8, y, tm_mid)
        spx(arr, 9, y, iv_mid if moss_band else tm_drk)
        spx(arr, 10, y, ms_out if moss_band else tm_out)

        if east_arm and 2 <= y <= 13:
            if y == 2:
                spx(arr, 9, y, tm_jnt)
                spx(arr, 10, y, ms_drk)
                spx(arr, 11, y, tm_hi)
            elif y in (3, 4):
                spx(arr, 9, y, tm_top)
                spx(arr, 10, y, ms_hi if y == 3 else ms_lit)
                spx(arr, 11, y, tm_top if y == 3 else ms_lit)
            elif y == 5:
                spx(arr, 9, y, tm_lit)
                spx(arr, 10, y, iv_lit)
                spx(arr, 11, y, tm_lit)
            elif y == 6:
                spx(arr, 10, y, ms_out)
                spx(arr, 11, y, tm_jnt)
            elif 7 <= y <= 10:
                spx(arr, 10, y, iv_mid if y <= 8 else tm_mid)
                spx(arr, 11, y, iv_lit if y == 7 else (tm_drk if y < 10 else gd_rel))
            elif y in (11, 12):
                spx(arr, 10, y, tm_lit if y == 11 else ms_mid)
                spx(arr, 11, y, tm_lit if y == 11 else tm_mid)
            else:
                spx(arr, 11, y, tm_out)
        else:
            spx(arr, 11, y, sh_d)

    def paint_temple_pilaster_post() -> None:
        # Carved Temple of Time fluted sanctuary corner pedestal with >=4px mossy cornice cap!
        cy0 = 1
        cx0 = 4 if (n and s and not w) else 3

        # 1) Carved 3/4 Temple Pedestal Capital (y=1..5 -> 5px tall 3/4 top plane!)
        fpx(arr, cx0, cy0, 11, 6, tm_jnt)
        fpx(arr, cx0 + 1, cy0 + 1, 10, 5, tm_top)
        fpx(arr, cx0 + 1, cy0 + 1, 8, cy0 + 2, tm_hi)
        # Lush creeping moss tuft & sacred relief carved into NE corner of pedestal cap
        spx(arr, 7, 2, ms_hi)
        spx(arr, 8, 2, ms_lit)
        spx(arr, 9, 2, ms_mid)
        spx(arr, 8, 3, iv_lit)
        spx(arr, 9, 3, ms_mid)
        spx(arr, 6, 3, gd_rel)
        # Carved stepped cornice molding lip at y=4..5
        fpx(arr, cx0 + 1, 4, 10, 5, tm_top)
        spx(arr, 8, 4, ms_lit)
        spx(arr, 9, 4, iv_mid)
        fpx(arr, cx0 + 1, 5, 10, 6, tm_lit)
        spx(arr, 6, 5, gd_rel)
        spx(arr, 8, 5, iv_lit)

        if n:
            for x in range(5, 9):
                spx(arr, x, 1, tm_hi if x <= 6 else ms_lit)
        if w:
            for y in (3, 4, 5):
                spx(arr, cx0, y, tm_top if y < 5 else tm_lit)
        if e:
            for y in (3, 4, 5):
                spx(arr, 10, y, ms_lit if y == 3 else tm_lit)

        # 2) Fluted sanctuary column shaft with trailing ivy tendril when not continuing south
        if not s:
            for y in range(6, 13):
                spx(arr, cx0, y, tm_out)
                spx(arr, 10, y, tm_out if not e else tm_drk)
                if y == 6:
                    fpx(arr, cx0 + 1, y, 10, y + 1, tm_jnt)
                    spx(arr, 8, y, ms_out)
                elif 7 <= y <= 10:
                    # Fluted stone ribs + trailing emerald ivy vine down right side of column
                    spx(arr, cx0 + 1, y, tm_hi if y == 7 else tm_top)
                    spx(arr, 5, y, tm_jnt)
                    spx(arr, 6, y, gd_rel if y in (8, 9) else tm_lit)
                    spx(arr, 7, y, iv_lit if y in (8, 9) else tm_jnt)
                    spx(arr, 8, y, iv_lit if y == 7 else (iv_mid if y <= 9 else ms_mid))
                    spx(arr, 9, y, ms_drk if y <= 8 else tm_drk)
                elif y == 11:
                    fpx(arr, cx0 + 1, y, 10, y + 1, tm_top)
                    spx(arr, 8, y, ms_lit)
                    spx(arr, 9, y, tm_mid)
                else:
                    spx(arr, cx0 + 1, y, ms_mid)
                    spx(arr, 5, y, tm_mid)
                    spx(arr, 6, y, tm_mid)
                    spx(arr, 7, y, ms_mid)
                    spx(arr, 8, y, ms_drk)
                    spx(arr, 9, y, tm_drk)
            fpx(arr, cx0, 13, 11, 14, tm_out)
            spx(arr, 7, 13, ms_out)
            spx(arr, 8, 13, ms_out)
            fpx(arr, cx0, 14, 12, 15, sh_d)
            spx(arr, cx0, 14, sh_s)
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

    paint_temple_pilaster_post()

    if s:
        for x, col in ((5, tm_hi), (6, tm_top), (7, ms_lit), (8, tm_lit)):
            spx(arr, x, 5, col)

    return arr


# ===========================================================================
# 6. HEDGE 3: KOROK-ROOT-HEDGE (16-Mask Cardinal Autotile, N=1..W=8)
# ===========================================================================

def draw_korok_root_hedge(mask: int, R: dict[str, list[Color]]) -> np.ndarray:
    """Lush ancient twisted tree-root & dense emerald leaf-hedge border dotted with
    glowing pale-blue blossoms & crisp 3/4 rounded crown.

    - Crisp 3/4 rounded emerald-jade leaf crown (`y=2..6` = 5px deep rounded canopy, rising
      to `y=1` on billowy organic leaf domes!) dotted with luminous pale-blue Korok / Silent
      Princess blossoms + interwoven ancient twisted Lost Woods cedar/bark tree-roots (`y=8..13`)
      + soft forest-loam drop shadow (`y=14`).
    - Exact 4-way seam profiles:
      * E-W (`x=0` when W=1, `x=15` when E=1): `y=2..14` opaque (`y=0..1, 15` alpha=0).
      * S-N (`y=0` when N=1, `y=15` when S=1): `x=4..11` opaque (`x=0..3, 12..15` alpha=0).
    """
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_d   = R["foliage"][0]     # #0e2024 deep Lost Woods canopy floor shadow
    sh_s   = R["midori"][1]      # #1c3638 soft forest moss penumbra

    # Dense emerald & jade Lost Woods leaf-hedge canopy
    lf_out = R["foliage"][1]     # #163428 deep forest hedge contour
    lf_drk = R["green"][1]       # #164838 rich dark emerald foliage shadow
    lf_mid = R["green"][2]       # #247048 dense emerald hedge body
    lf_jad = R["teal"][2]        # #20706c deep jade-emerald leaf cluster
    lf_lit = R["green"][3]       # #3c9858 sunlit emerald hedge crown
    lf_crn = R["green"][4]       # #68bc74 bright 3/4 rounded emerald leaf crown!
    lf_dew = R["teal"][4]        # #6cbca0 luminous jade-dew crown highlight

    # Ancient twisted Korok tree-roots
    rt_out = R["darkwood"][1]    # #22141c dark root bark crevice (non-black!)
    rt_drk = R["wood"][2]        # #4a2e2c shaded twisted root bark
    rt_mid = R["wood"][4]        # #7e5536 warm gnarled ancient root heartwood
    rt_lit = R["cedar"][4]       # #b88e5c sunlit twisted root ridge
    rt_hi  = R["cedar"][5]       # #d2ac78 top root knuckle highlight

    # Glowing pale-blue Korok / Silent Princess blossoms
    fl_cor = R["coolwhite"][5]   # #eef2f2 glowing white-aqua blossom heart
    fl_hi  = R["glass"][6]       # #c4e0e4 luminous pale-aqua glowing petal!
    fl_mid = R["glass"][5]       # #86b8c8 soft sky-cyan blossom outer petal
    fl_blu = R["blue"][5]        # #a0c0e0 pale periwinkle-blue blossom aura

    def paint_ew_col(x: int) -> None:
        # Billowy organic leaf domes at x in {2..5, 9..13}; x=0,15 locked cleanly to y=2..14!
        in_dome = x in (2, 3, 4, 5, 9, 10, 11, 12, 13)
        dome_peak = x in (3, 4, 10, 11, 12)

        # 1) Crisp 3/4 Rounded Emerald Leaf-Hedge Crown (y=1..6 -> 5px rounded 3/4 canopy!)
        if in_dome:
            spx(arr, x, 1, lf_drk if not dome_peak else lf_mid)
            spx(arr, x, 2, lf_dew if dome_peak else lf_lit)
        else:
            spx(arr, x, 2, lf_drk)
        spx(arr, x, 3, lf_crn if (x % 3 != 2) else lf_dew)
        spx(arr, x, 4, lf_crn if dome_peak else lf_lit)
        spx(arr, x, 5, lf_lit if (x % 2 == 0) else lf_mid)
        spx(arr, x, 6, lf_jad if (x % 3 == 0) else lf_mid)
        spx(arr, x, 7, lf_drk)

        # Glowing pale-blue Korok blossoms nestled in the 3/4 emerald crown (around x=3..4 and x=11..12)
        if x == 3:
            spx(arr, x, 3, fl_blu)
            spx(arr, x, 4, fl_cor)
            spx(arr, x, 5, fl_mid)
        elif x == 4:
            spx(arr, x, 3, fl_hi)
            spx(arr, x, 4, fl_hi)
        elif x == 11:
            spx(arr, x, 4, fl_hi)
            spx(arr, x, 5, fl_cor)
            spx(arr, x, 6, fl_mid)
        elif x == 12:
            spx(arr, x, 4, fl_blu)
            spx(arr, x, 5, fl_hi)

        # 2) Interwoven Ancient Twisted Tree-Roots & Mossy Undertuck (y=8..13) + Shadow (y=14)
        #    Two braided root strands arching & crossing organically across x=0..15!
        arch_a = 9 if (x % 8 in (2, 3, 4)) else (10 if (x % 8 in (1, 5)) else 11)
        arch_b = 11 if (x % 8 in (2, 3, 4)) else (10 if (x % 8 in (0, 7)) else 12)
        for y in range(8, 13):
            if y == arch_a:
                spx(arr, x, y, rt_hi if (x % 4 in (2, 3)) else rt_lit)
            elif y == arch_a + 1:
                spx(arr, x, y, rt_mid)
            elif y == arch_b:
                spx(arr, x, y, rt_lit if (x % 3 == 0) else rt_mid)
            elif y == 8:
                spx(arr, x, y, lf_out if (x % 2 == 0) else lf_drk)
            else:
                spx(arr, x, y, rt_drk if (y >= 11) else lf_drk)
        spx(arr, x, 13, rt_out if (x % 4 != 0) else lf_out)
        spx(arr, x, 14, sh_d)

    def paint_ns_row(y: int, *, east_arm: bool = False) -> None:
        # 7px-wide N-S Korok root-and-hedge border (x=4..10) with 4px rounded 3/4 crown (x=5..8) + shadow (x=11)
        blossom_y = (y % 7 in (2, 3))
        root_knuckle = (y % 5 in (0, 4))
        spx(arr, 4, y, lf_out)
        if blossom_y:
            is_top = (y % 7 == 2)
            spx(arr, 5, y, lf_crn)
            spx(arr, 6, y, fl_cor if is_top else fl_hi)
            spx(arr, 7, y, fl_hi if is_top else fl_blu)
            spx(arr, 8, y, lf_lit)
        else:
            spx(arr, 5, y, lf_dew if (y % 3 == 1) else lf_crn)
            spx(arr, 6, y, lf_crn)
            spx(arr, 7, y, lf_lit)
            spx(arr, 8, y, rt_lit if root_knuckle else lf_mid)
        # Twisted root ribs visible along shaded east hedge flank
        spx(arr, 9, y, rt_mid if root_knuckle else lf_drk)
        spx(arr, 10, y, rt_out if root_knuckle else lf_out)

        if east_arm and 2 <= y <= 13:
            if y == 2:
                spx(arr, 9, y, lf_drk)
                spx(arr, 10, y, lf_dew)
                spx(arr, 11, y, lf_dew)
            elif y in (3, 4, 5):
                spx(arr, 9, y, lf_crn if y == 3 else lf_lit)
                spx(arr, 10, y, fl_hi if y == 4 else lf_crn)
                spx(arr, 11, y, fl_cor if y == 5 else (fl_hi if y == 4 else lf_crn))
            elif y in (6, 7):
                spx(arr, 10, y, lf_mid if y == 6 else lf_drk)
                spx(arr, 11, y, fl_mid if y == 6 else lf_drk)
            elif 8 <= y <= 12:
                spx(arr, 10, y, rt_lit if y in (9, 10) else rt_drk)
                spx(arr, 11, y, rt_hi if y == 9 else (rt_mid if y in (10, 11) else rt_drk))
            else:
                spx(arr, 11, y, rt_out)
        else:
            spx(arr, 11, y, sh_d)

    def paint_korok_burl_post() -> None:
        # Ancient gnarled Korok root-burl & rounded emerald hedge dome crowned with glowing pale-blue blossom!
        cy0 = 1
        cx0 = 4 if (n and s and not w) else 3

        # 1) Lush 3/4 Rounded Emerald Hedge Dome (y=1..5 -> 5px rounded crown!)
        fpx(arr, cx0 + 1, cy0, 10, 2, lf_drk)
        fpx(arr, cx0, 2, 11, 6, lf_out)
        fpx(arr, cx0 + 1, 2, 10, 6, lf_lit)
        fpx(arr, cx0 + 1, 2, 8, 4, lf_crn)
        spx(arr, cx0 + 1, 2, lf_dew)
        spx(arr, cx0 + 2, 2, lf_dew)
        # Glowing pale-blue Silent Princess / Korok blossom cluster on crown (x=6..8, y=3..4)
        spx(arr, 7, 2, fl_blu)
        spx(arr, 6, 3, fl_hi)
        spx(arr, 7, 3, fl_cor)
        spx(arr, 8, 3, fl_hi)
        spx(arr, 7, 4, fl_mid)
        spx(arr, 9, 4, lf_mid)
        spx(arr, 9, 5, lf_drk)

        if n:
            for x in range(5, 9):
                spx(arr, x, 1, lf_crn if x <= 6 else lf_lit)
        if w:
            for y in (3, 4, 5):
                spx(arr, cx0, y, lf_crn if y < 5 else lf_lit)
        if e:
            for y in (3, 4, 5):
                spx(arr, 10, y, lf_lit if y < 5 else lf_mid)

        # 2) Gnarled braided ancient tree-root base gripping the forest floor when not continuing south
        if not s:
            for y in range(6, 13):
                spx(arr, cx0, y, lf_out if y < 9 else rt_out)
                spx(arr, 10, y, (lf_out if y < 9 else rt_out) if not e else lf_drk)
                if y in (6, 7):
                    spx(arr, cx0 + 1, y, lf_lit if y == 6 else lf_mid)
                    spx(arr, 5, y, lf_mid)
                    spx(arr, 6, y, fl_hi if y == 6 else lf_jad)
                    spx(arr, 7, y, lf_mid)
                    spx(arr, 8, y, lf_drk)
                    spx(arr, 9, y, lf_drk)
                elif y == 8:
                    # Transition where twisted roots emerge out of dense emerald leaves
                    spx(arr, cx0 + 1, y, lf_drk)
                    spx(arr, 5, y, rt_lit)
                    spx(arr, 6, y, rt_hi)
                    spx(arr, 7, y, lf_drk)
                    spx(arr, 8, y, rt_mid)
                    spx(arr, 9, y, lf_out)
                elif y in (9, 10):
                    # Intertwined gnarled root arch
                    spx(arr, cx0 + 1, y, rt_lit if y == 9 else rt_mid)
                    spx(arr, 5, y, rt_hi if y == 9 else rt_lit)
                    spx(arr, 6, y, rt_mid if y == 9 else rt_drk)
                    spx(arr, 7, y, rt_lit if y == 10 else rt_drk)
                    spx(arr, 8, y, rt_mid)
                    spx(arr, 9, y, rt_drk)
                else:
                    # Root claws & mossy hollow pockets at y=11..12
                    spx(arr, cx0 + 1, y, rt_mid)
                    spx(arr, 5, y, lf_drk if y == 12 else rt_lit)
                    spx(arr, 6, y, rt_drk)
                    spx(arr, 7, y, rt_mid if y == 11 else lf_out)
                    spx(arr, 8, y, rt_lit if y == 11 else rt_drk)
                    spx(arr, 9, y, rt_out)
            fpx(arr, cx0, 13, 11, 14, rt_out)
            spx(arr, 6, 13, lf_out)
            fpx(arr, cx0, 14, 12, 15, sh_d)
            spx(arr, cx0, 14, sh_s)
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

    paint_korok_burl_post()

    if s:
        for x, col in ((5, lf_dew), (6, lf_crn), (7, lf_lit), (8, lf_mid)):
            spx(arr, x, 5, col)

    return arr


# ===========================================================================
# Verification Gates for Terrains & 16-Mask Walls/Hedges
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


def bake_and_verify_royal_terrain(
    *,
    slug: str,
    title: str,
    master_64: Image.Image,
    max_oklab_dl: float,
    max_std: float,
    max_grad: float,
    forbid_green: bool,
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
    outer_png = rdir / "outer.png"
    Image.fromarray(out_arr, "RGBA").save(outer_png)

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

    # 5. Enforce green_px == 0 on stone/carpet terrains, and zero bright-lime grass halo on korok-moss-meadow!
    if forbid_green:
        green_px, first_green = count_green_grass_pixels(all_pngs, R)
        if green_px != 0:
            raise AssertionError(f"{slug} contains {green_px} forbidden green pixels (first: {first_green})!")
        halo_tag = "green_px=0"
    else:
        verify_no_lime_curb_halo(rim_curb, outer_png, R)
        halo_tag = "loam_curb(lime_halo=0)"

    b_max_std = max(b_stds)
    b_max_grad = max(b_grads)
    short_metrics = (
        f"seam={seam_rep.subcell_seam_ratio:.2f}<=1.0 | "
        f"std={b_max_std:.2f}<={max_std:.1f} | "
        f"grad={b_max_grad:.2f}<={max_grad:.1f} | "
        f"dL={seam_rep.oklab_dl_span:.1f}<={max_oklab_dl:.0f}"
    )
    metrics_str = (
        f"pv=0 av=0 #000=0 {halo_tag} | distinct={seam_rep.distinct_subcells}/16 | "
        f"{short_metrics} | adj_dL={seam_rep.adj_oklab_dl:.2f}<=3.2 | "
        f"m_255(std={m255_std:.2f}, grad={m255_grad:.2f})"
    )
    print(f"[TERRAIN PASS] {slug:22s} | {metrics_str}")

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


def bake_and_verify_royal_fence(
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
        f"3/4 top coping >=4px + drop shadow | unique_colors={len(unique_cols)} "
        f"(m_10={m10_rep.unique_colors}, m_15={m15_rep.unique_colors})"
    )
    print(f"[WALL/HEDGE]   {slug:22s} | {metrics_str}")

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
#   - 3 Terrains: 4x4 continuous tiled block (+wrap) + Dual-Context organic 7x5
#     autotile islands + 64x64 Master + 24x32 Hero sprites + metric banners
#   - 3 Walls/Hedges: 5x4 closed courtyards + T/+ junctions + ends + isolated post
#     over matching terrain (Dual-Context A & B) + 24x32 Heroes + 16-mask 3x atlas!
# ===========================================================================

def _load_rpg_actors(charset_png: Path) -> tuple[Image.Image, Image.Image]:
    sheet = Image.open(charset_png).convert("RGBA")
    actor_a = sheet.crop((24, 64, 48, 96))
    actor_b = sheet.crop((96, 64, 120, 96))
    return actor_a, actor_b


def _make_dark_slate_contrast_bg(R: dict[str, list[Color]]) -> Image.Image:
    """Calm 16x16 dark charcoal-slate sanctuary floor (zero green) for stark edge inspection."""
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    arr[:, :] = R["tarmac"][1]  # #3a3848 (L=34.9)
    for tx, ty in ((2, 3), (10, 6), (5, 12), (13, 14)):
        arr[ty, tx] = R["tarmac"][0]
        arr[ty, (tx + 1) % T] = R["tarmac"][0]
    for tx, ty in ((7, 2), (14, 9), (3, 14)):
        arr[ty, tx] = R["tarmac"][2]
    return Image.fromarray(arr, "RGBA")


def _make_pale_limestone_contrast_bg(R: dict[str, list[Color]]) -> Image.Image:
    """Calm 16x16 pale dressed stone ground (zero green) for dark/mid-terrain halo inspection."""
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    arr[:, :] = R["pavement"][5]  # #b2aca8 (L=74.8)
    for tx, ty in ((2, 3), (10, 6), (5, 12), (13, 14)):
        arr[ty, tx] = R["pavement"][4]
        arr[ty, (tx + 1) % T] = R["pavement"][4]
    for tx, ty in ((7, 2), (14, 9), (3, 14)):
        arr[ty, tx] = R["pavement"][6]
    return Image.fromarray(arr, "RGBA")


def _make_forest_loam_contrast_bg(R: dict[str, list[Color]]) -> Image.Image:
    """Calm 16x16 deep forest-loam earth ground (zero green) contrasting stone, moss & carpet."""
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
    """Render 5x5 tile grid (4x4 full subcells + 1-tile wrap row/col) with 24x32 Hero."""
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
    """Render an organic 7x5 autotile island inside a 9x7 contrasting ground frame + 24x32 Heroes."""
    w, h = 9, 7
    shape_7x5 = [
        [0, 1, 1, 1, 1, 0, 0],  # y=1
        [1, 1, 1, 1, 1, 1, 1],  # y=2
        [1, 1, 1, 1, 1, 1, 0],  # y=3
        [1, 1, 1, 1, 0, 1, 1],  # y=4
        [0, 1, 1, 1, 0, 0, 1],  # y=5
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
    """Render complete 5x4 closed courtyard enclosure + cross/T/ends/isolated post over matching terrain."""
    w, h = 13, 6
    im = Image.new("RGBA", (w * T, h * T))

    for y in range(h):
        for x in range(w):
            if outer_bg_16 is None:
                im.paste(terrain_bodies[(y % 4) * 4 + (x % 4)], (x * T, y * T))
            else:
                im.paste(outer_bg_16, (x * T, y * T))

    if outer_bg_16 is not None:
        pgrid = [[(1 <= x <= 11 and 0 <= y <= 5) for x in range(w)] for y in range(h)]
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
    # 1) Complete 5x4 closed courtyard enclosure at x=1..5, y=1..4
    for x in range(1, 6):
        fgrid[1][x] = True
        fgrid[4][x] = True
    for y in range(1, 5):
        fgrid[y][1] = True
        fgrid[y][5] = True

    # 2) Connected East cross-junction wing attached at (5, 2) exercising T, +, corners, ends & m_00
    for x in range(6, 11):
        fgrid[2][x] = True
    for y in range(1, 5):
        fgrid[y][8] = True
    fgrid[1][7] = True
    fgrid[4][9] = True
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


def render_w5_b4_qa_sheet_3x(
    terrain_results: list[dict[str, Any]],
    fence_results: list[dict[str, Any]],
    R: dict[str, list[Color]],
    out_png: Path,
) -> Path:
    scale = 3
    actor_a, actor_b = _load_rpg_actors(CHARSET_PATH)
    dark_slate_bg = _make_dark_slate_contrast_bg(R)
    pale_stone_bg = _make_pale_limestone_contrast_bg(R)
    forest_loam_bg = _make_forest_loam_contrast_bg(R)

    by_slug = {item["slug"]: item for item in terrain_results}

    row_cards: list[Image.Image] = []
    pad = 12
    head_h = 46

    # 1) 3 Royal & Sacred-Forest Terrain Rows
    for item in terrain_results:
        slug = item["slug"]
        title = item["title"]
        metrics_str = item["metrics_str"]
        short_metrics = item["short_metrics"]
        cells = item["cells"]
        bodies = item["bodies"]
        master_64 = item["master_64"]

        if slug == "castle-royal-plaza":
            bg_a, lbl_a = dark_slate_bg, "7x5 Island (Dark Slate Bg)"
            bg_b, lbl_b = forest_loam_bg, "7x5 Island (Warm Loam Bg)"
        elif slug == "korok-moss-meadow":
            bg_a, lbl_a = forest_loam_bg, "7x5 Island (Forest Loam Bg)"
            bg_b, lbl_b = pale_stone_bg, "7x5 Island (Pale Stone Bg)"
        else:
            # castle-carpet-hall
            bg_a, lbl_a = pale_stone_bg, "7x5 Runner Island (Pale Stone Bg)"
            bg_b, lbl_b = dark_slate_bg, "7x5 Runner Island (Dark Slate Bg)"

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
        draw.rectangle([x_cur + 2, head_h + 2, x_cur + 232, head_h + 16], fill=(20, 24, 34, 220))
        draw.text((x_cur + 5, head_h + 3), lbl_a, fill=(242, 248, 240, 255))

        x_cur += up_ia.width + pad
        rcard.paste(up_ib, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + up_ib.width, head_h + up_ib.height], outline=(78, 86, 108, 255))
        draw.rectangle([x_cur + 2, head_h + 2, x_cur + 232, head_h + 16], fill=(20, 24, 34, 220))
        draw.text((x_cur + 5, head_h + 3), lbl_b, fill=(242, 248, 240, 255))

        x_cur += up_ib.width + pad
        draw.text((x_cur, head_h - 13), "64x64 Master (16/16):", fill=(210, 218, 235, 255))
        rcard.paste(up_m64, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + up_m64.width, head_h + up_m64.height], outline=(92, 102, 128, 255))

        row_cards.append(rcard)

    # 2) 3 Royal & Sacred-Forest 16-Mask Wall/Hedge Rows
    for fitem in fence_results:
        fslug = fitem["slug"]
        ftitle = fitem["title"]
        fmetrics = fitem["metrics_str"]
        ftiles = fitem["tiles"]
        tslug = fitem["terrain_slug"]
        titem = by_slug[tslug]

        if tslug == "castle-carpet-hall":
            contrast_bg = pale_stone_bg
        elif tslug == "korok-moss-meadow":
            contrast_bg = forest_loam_bg
        else:
            contrast_bg = dark_slate_bg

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
            f"[16-MASK WALL/HEDGE] {fslug} (on {tslug}) - {ftitle}",
            fill=(248, 238, 210, 255),
        )
        draw.text((pad, 24), fmetrics, fill=(172, 232, 198, 255))

        x_cur = pad
        rcard.paste(fup_a, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + fup_a.width, head_h + fup_a.height], outline=(78, 86, 108, 255))
        draw.rectangle([x_cur + 2, head_h + 2, x_cur + 298, head_h + 16], fill=(20, 24, 34, 220))
        draw.text((x_cur + 5, head_h + 3), f"5x4 Closed Courtyard + T/+ on {tslug}", fill=(242, 248, 240, 255))

        x_cur += fup_a.width + pad
        rcard.paste(fup_b, (x_cur, head_h))
        draw.rectangle([x_cur - 1, head_h - 1, x_cur + fup_b.width, head_h + fup_b.height], outline=(78, 86, 108, 255))
        draw.rectangle([x_cur + 2, head_h + 2, x_cur + 306, head_h + 16], fill=(20, 24, 34, 220))
        draw.text((x_cur + 5, head_h + 3), f"Ctx B: {tslug} Island + Courtyard", fill=(242, 248, 240, 255))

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
        "Wild-Frontier Wave 5 Batch 4 - 3 Royal & Sacred-Forest 64x64 Terrains + 3 16-Mask Walls/Hedges (3x QA)",
        fill=(245, 248, 255, 255),
    )
    sdraw.text(
        (12, 26),
        "210/210 PNGs PASS | 100% fable-city.json (pv=0, av=0, #000000=0px, zero grass halo) | 4x4 Tiled + 7x5 Islands + 5x4 Courtyards + T/+ + 24x32 Heroes",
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
            "slug": "castle-royal-plaza",
            "title": "Hyrule Castle Pale Cream-Limestone Flagstones & Slate-Blue Inlay",
            "master_64": build_castle_royal_plaza_master(R),
            "max_oklab_dl": 17.0,
            "max_std": 11.0,
            "max_grad": 8.5,
            "forbid_green": True,
            "outer_kind": "snow_ground",
            "v_indices": (0, 1, 4, 8, 13),
            "seed": 1013,
            "rim_curb": CurbRimSpec(
                lip_light=R["cream"][5],       # #f2e8c4 sunlit pale cream-limestone curb chamfer
                lip_mid=R["stone"][5],         # #c4b8ac dressed royal limestone curb face
                lip_dark=R["kawara"][4],       # #6a7592 cool slate-blue courtyard curb shadow
                inner_shade=R["blue"][5],      # #a0c0e0 delicate inlaid slate-blue border tick
            ),
        },
        {
            "slug": "korok-moss-meadow",
            "title": "Korok Forest Lush Dappled Emerald-Jade Moss, Petals & Clover",
            "master_64": build_korok_moss_meadow_master(R),
            "max_oklab_dl": 17.0,
            "max_std": 11.0,
            "max_grad": 8.5,
            "forbid_green": False,
            "outer_kind": "badlands_dust",
            "v_indices": (0, 2, 5, 10, 14),
            "seed": 1031,
            "rim_curb": CurbRimSpec(
                lip_light=R["midori"][4],      # #588868 velvety emerald-jade moss bank lip
                lip_mid=R["soil"][3],          # #7e5c44 rich forest-loam soil shoulder
                lip_dark=R["soil"][1],         # #44282a dark shadowed forest-loam curb rim!
                inner_shade=R["midori"][3],    # #3d6a5a shaded deep jade moss edge tuck
            ),
        },
        {
            "slug": "castle-carpet-hall",
            "title": "Regal Dark-Crimson Woven Carpet Runner & Gold-Ochre Hall Floor",
            "master_64": build_castle_carpet_hall_master(R),
            "max_oklab_dl": 18.0,
            "max_std": 11.5,
            "max_grad": 9.0,
            "forbid_green": True,
            "outer_kind": "wet_concrete",
            "v_indices": (0, 3, 6, 11, 15),
            "seed": 1049,
            "rim_curb": CurbRimSpec(
                lip_light=R["yellow"][3],      # #d4ac38 gleaming royal gold carpet/hall border trim
                lip_mid=R["yellow"][2],        # #aa8024 burnished gold-ochre brocade band
                lip_dark=R["maple"][2],        # #701c2c deep regal crimson carpet edge binding
                inner_shade=R["rooftile"][4],  # #c67832 warm golden-amber inner brocade stitch
            ),
        },
    ]

    fence_specs: list[dict[str, Any]] = [
        {
            "slug": "hyrule-castle-battlement",
            "title": "Fortified Pale-Limestone Castle Rampart, Merlons & Royal-Blue/Gold Molding",
            "terrain_slug": "castle-royal-plaza",
            "builder": draw_hyrule_castle_battlement,
        },
        {
            "slug": "temple-mossy-colonnade",
            "title": "Weathered Mossy Limestone Temple of Time Wall, Ivy Tendrils & Cornice Cap",
            "terrain_slug": "castle-carpet-hall",
            "builder": draw_temple_mossy_colonnade,
        },
        {
            "slug": "korok-root-hedge",
            "title": "Ancient Twisted Tree-Root & Dense Emerald Leaf-Hedge + Pale-Blue Blossoms",
            "terrain_slug": "korok-moss-meadow",
            "builder": draw_korok_root_hedge,
        },
    ]

    terrain_results: list[dict[str, Any]] = []
    for sp in terrain_specs:
        terrain_results.append(
            bake_and_verify_royal_terrain(
                **sp,
                allowed_rgb=allowed_rgb,
                R=R,
            )
        )

    fence_results: list[dict[str, Any]] = []
    for fsp in fence_specs:
        fence_results.append(
            bake_and_verify_royal_fence(
                **fsp,
                allowed_rgb=allowed_rgb,
                R=R,
            )
        )

    total_pngs = sum(t["png_count"] for t in terrain_results) + sum(f["png_count"] for f in fence_results)
    assert total_pngs == 210, f"Expected 210 verified PNGs (3*53 + 3*16 + 3), got {total_pngs}"
    print(f"[ALL {total_pngs}/210 PNGs VERIFIED 100% PASS]")

    qa_out = render_w5_b4_qa_sheet_3x(terrain_results, fence_results, R, QA_SHEET_OUT)
    print(f"[QA SHEET]     {qa_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
