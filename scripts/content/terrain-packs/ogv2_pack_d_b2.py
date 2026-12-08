#!/usr/bin/env python3
"""1-Pass object-gen-v2 Carbon Medium remake for Pack D Batch 2 (3 Walkable 4-Way 16-Mask Autotiles).

Targets (16x16 RGBA each, m_00..m_15, N=1 E=2 S=4 W=8, binary alpha 0|255,
100% locked to harness/object-gen-v2/palettes/fable-city.json, pv=0, av=0, black=0):
  1. drain-grate   — Urban street storm-drain gutter grating: beveled concrete/steel side
     curb frame, recessed deep culvert trench shadow, crisply shaded cast-iron slotted grate
     bars with top specular metallic edge & damp water glint inside, seamless mitered corners
     & bolted catch-basin junctions.
  2. cyber-conduit — Sci-fi armored floor power conduit & fiber-optic cable channel: beveled
     dark titanium/steel housing with bolted seam plates, diagonal black/amber hazard corner
     chevrons at junctions & bends, recessed glowing cyan/teal luminous core strip with bright
     pulse nodes, seamless corners & T/cross power hubs.
  3. wood-flume    — Rural handcrafted wooden irrigation flume/aqueduct trough: shaded
     mortised cedar plank walls with overhead timber cross-braces & hammered iron nail heads,
     recessed dark wet-wood channel filled with shimmering clear blue-teal running water &
     bright specular flow ripples, seamless mortised corners & sluice junctions.

Overwrites:
  tiledata/modern-city/global2000/terrain_packs/pack_d_tracks/<slug>/m_00.png .. m_15.png
Renders 3x live autotile QA sheets via objectgen_v2.terrain_packs.render_terrain_qa_sheet(..., topology="16-mask") to:
  /home/main/.t3/userdata/providers/antigravity/1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/scratch/terrain_packs_vqa/carbon_pack_bcd/pack_d/<slug>_sheet.png
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Mapping

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
OGV2_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.terrain_packs import render_terrain_qa_sheet  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
PACK_D_DIR = (
    REPO_ROOT
    / "tiledata"
    / "modern-city"
    / "global2000"
    / "terrain_packs"
    / "pack_d_tracks"
)
VQA_OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/terrain_packs_vqa/carbon_pack_bcd/pack_d"
)

T = 16
SLUGS: tuple[str, ...] = ("drain-grate", "cyber-conduit", "wood-flume")
RGBA = tuple[int, int, int, int]


def _hex_rgba(hex_str: str) -> RGBA:
    s = hex_str.strip()
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {name: [_hex_rgba(c) for c in cols] for name, cols in raw.items()}


def set_px(arr: np.ndarray, x: int, y: int, col: RGBA | None) -> None:
    if 0 <= x < T and 0 <= y < T:
        if col is None:
            arr[y, x] = (0, 0, 0, 0)
        else:
            arr[y, x] = col


def fill_rect(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
    for yy in range(max(0, y0), min(T, y1)):
        for xx in range(max(0, x0), min(T, x1)):
            set_px(arr, xx, yy, col)


# ===========================================================================
# 1. DRAIN-GRATE — Urban Street Storm-Drain Gutter Grating
# ===========================================================================

def _drain_horiz_wall_col(x: int, side: str, y: int, R: Mapping[str, list[RGBA]]) -> RGBA:
    """Return concrete curb + recessed steel flange pixel for horizontal wall bands."""
    pv_sh = R["pavement"][0]   # #2a2640 grounded SE shadow contour
    pv_nw = R["pavement"][1]   # #403a56 NW stone-curb outer contour
    cn_j = R["concrete"][2]    # #706a80 concrete mortar joint / dark bevel
    cn_m = R["concrete"][3]    # #908a94 mid concrete bevel
    cn_l = R["concrete"][4]    # #b0aaa6 sunlit concrete curb top
    cn_h = R["concrete"][5]    # #cdc8ba top-left curb chamfer highlight
    kr_1 = R["kuro"][1]        # #201e30 deep steel recess seam
    st_1 = R["steel"][1]       # #30303f recessed north steel flange wall
    st_2 = R["steel"][2]       # #484a58 shaded iron seat
    st_3 = R["steel"][3]       # #646874 mid iron flange
    st_4 = R["steel"][4]       # #848a92 sunlit south inner iron lip

    if side == "north":
        if y == 2:
            return pv_sh if x == 8 else pv_nw
        if y == 3:
            if x == 8:
                return cn_j
            if x in (1, 2, 9, 10):
                return cn_h
            return cn_l
        # y == 4: 3/4 north vertical recessed cast-iron L-flange dropping into trench
        return kr_1 if x % 4 in (3, 0) else st_1
    else:  # south (y in 11..13)
        if y == 11:
            # Sunlit south inner iron seat rim catching top-left light
            return st_3 if x % 4 in (3, 0) else st_4
        if y == 12:
            if x == 8:
                return cn_j
            return cn_m if x % 4 in (1, 2) else cn_j
        # y == 13
        return pv_sh


def _drain_vert_wall_col(y: int, side: str, x: int, R: Mapping[str, list[RGBA]]) -> RGBA:
    """Return concrete curb + recessed steel flange pixel for vertical wall bands."""
    pv_sh = R["pavement"][0]
    pv_nw = R["pavement"][1]
    cn_j = R["concrete"][2]
    cn_m = R["concrete"][3]
    cn_l = R["concrete"][4]
    cn_h = R["concrete"][5]
    kr_1 = R["kuro"][1]
    st_1 = R["steel"][1]
    st_3 = R["steel"][3]
    st_4 = R["steel"][4]

    if side == "west":
        if x == 2:
            return pv_sh if y == 8 else pv_nw
        if x == 3:
            if y == 8:
                return cn_j
            if y in (1, 2, 9, 10):
                return cn_h
            return cn_l
        # x == 4: 3/4 west vertical recessed cast-iron flange
        return kr_1 if y % 4 in (3, 0) else st_1
    else:  # east (x in 11..13)
        if x == 11:
            # Sunlit east inner iron seat rim catching top-left light
            return st_3 if y % 4 in (3, 0) else st_4
        if x == 12:
            if y == 8:
                return cn_j
            return cn_m if y % 4 in (1, 2) else cn_j
        # x == 13
        return pv_sh


def _drain_horiz_trench_px(x: int, y: int, R: Mapping[str, list[RGBA]]) -> RGBA:
    """6px wide (y in 5..10) cast-iron slotted grate & deep culvert trench for E/W runs.

    4px-periodic & mirror-symmetric (x <-> 15-x):
      x % 4 in (1, 2): 2px cast-iron transverse bar ((1,2), (5,6), (9,10), (13,14))
      x % 4 in (3, 0): 2px recessed dark culvert slot ((3,4), (7,8), (11,12), (15,0))
    """
    kr_0 = R["kuro"][0]    # #14121f deep culvert abyss
    gl_0 = R["glass"][0]   # #0e1630 deep sump water shadow
    gl_2 = R["glass"][2]   # #224868 damp water reflection
    gl_4 = R["glass"][4]   # #5490a8 damp specular glint in trench
    st_1 = R["steel"][1]   # #30303f recessed bar shadow under north flange
    st_2 = R["steel"][2]   # #484a58 shaded bar side / tie-rod
    st_3 = R["steel"][3]   # #646874 mid cast-iron bar body
    st_4 = R["steel"][4]   # #848a92 sunlit bar face
    st_5 = R["steel"][5]   # #a8aeb0 crisp top-left metallic specular edge
    st_6 = R["steel"][6]   # #cdd2d0 pinpoint wet iron glint

    xm = x % 4
    if xm == 1:  # Left sunlit bevel of cast-iron bar
        if y == 5:
            return st_2  # tucked under y=4 north overhang shadow
        if y in (6, 9):
            return st_6 if (y == 6 and x in (5, 13)) else st_5
        return st_4
    if xm == 2:  # Right shaded half of cast-iron bar
        if y == 5:
            return st_1
        if y == 8:
            return st_4  # subtle longitudinal spine ridge across bar
        return st_3 if y in (6, 9) else st_2

    # Open culvert slot (xm in (3, 0))
    if y == 8:
        # Recessed central longitudinal tie-rod linking the grate bars
        return st_2 if xm == 3 else st_1
    if y == 5:
        return kr_0
    if y == 10:
        if x in (3, 11):
            return gl_4 if x == 11 else gl_2
        return gl_0
    if y == 9 and x in (4, 12):
        return gl_2
    return gl_0 if (y == 7 and xm == 0) else kr_0


def _drain_vert_trench_px(x: int, y: int, R: Mapping[str, list[RGBA]]) -> RGBA:
    """6px wide (x in 5..10) cast-iron slotted grate & deep culvert trench for N/S runs.

    4px-periodic & mirror-symmetric (y <-> 15-y):
      y % 4 in (1, 2): 2px cast-iron transverse bar ((1,2), (5,6), (9,10), (13,14))
      y % 4 in (3, 0): 2px recessed dark culvert slot ((3,4), (7,8), (11,12), (15,0))
    """
    kr_0 = R["kuro"][0]
    gl_0 = R["glass"][0]
    gl_2 = R["glass"][2]
    gl_4 = R["glass"][4]
    st_1 = R["steel"][1]
    st_2 = R["steel"][2]
    st_3 = R["steel"][3]
    st_4 = R["steel"][4]
    st_5 = R["steel"][5]
    st_6 = R["steel"][6]

    ym = y % 4
    if ym == 1:  # Top sunlit bevel of horizontal cast-iron bar
        if x == 5:
            return st_2  # tucked under x=4 west overhang shadow
        if x in (6, 9):
            return st_6 if (x == 6 and y in (5, 13)) else st_5
        return st_4
    if ym == 2:  # Bottom shaded half of horizontal cast-iron bar
        if x == 5:
            return st_1
        if x == 8:
            return st_4  # longitudinal spine ridge
        return st_3 if x in (6, 9) else st_2

    # Open culvert slot (ym in (3, 0))
    if x == 8:
        return st_2 if ym == 3 else st_1
    if x == 5:
        return kr_0
    if x == 10:
        if y in (3, 11):
            return gl_4 if y == 11 else gl_2
        return gl_0
    if x == 9 and y in (4, 12):
        return gl_2
    return gl_0 if (x == 7 and ym == 0) else kr_0


def build_drain_grate(mask: int, R: Mapping[str, list[RGBA]]) -> Image.Image:
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)
    deg = int(n) + int(e) + int(s) + int(w)
    is_corner = (e != w) and (n != s)

    pv_sh = R["pavement"][0]
    pv_nw = R["pavement"][1]
    cn_j = R["concrete"][2]
    cn_m = R["concrete"][3]
    cn_l = R["concrete"][4]
    cn_h = R["concrete"][5]
    kr_0 = R["kuro"][0]
    kr_1 = R["kuro"][1]
    gl_0 = R["glass"][0]
    gl_2 = R["glass"][2]
    gl_4 = R["glass"][4]
    st_1 = R["steel"][1]
    st_2 = R["steel"][2]
    st_3 = R["steel"][3]
    st_4 = R["steel"][4]
    st_5 = R["steel"][5]
    st_6 = R["steel"][6]

    # 1. Outer arm strips (0..1 and 14..15) — strictly determined by single cardinal bit
    if n:
        for y in (0, 1):
            for x in range(2, 5):
                set_px(arr, x, y, _drain_vert_wall_col(y, "west", x, R))
            for x in range(5, 11):
                set_px(arr, x, y, _drain_vert_trench_px(x, y, R))
            for x in range(11, 14):
                set_px(arr, x, y, _drain_vert_wall_col(y, "east", x, R))
    if s:
        for y in (14, 15):
            for x in range(2, 5):
                set_px(arr, x, y, _drain_vert_wall_col(y, "west", x, R))
            for x in range(5, 11):
                set_px(arr, x, y, _drain_vert_trench_px(x, y, R))
            for x in range(11, 14):
                set_px(arr, x, y, _drain_vert_wall_col(y, "east", x, R))
    if w:
        for x in (0, 1):
            for y in range(2, 5):
                set_px(arr, x, y, _drain_horiz_wall_col(x, "north", y, R))
            for y in range(5, 11):
                set_px(arr, x, y, _drain_horiz_trench_px(x, y, R))
            for y in range(11, 14):
                set_px(arr, x, y, _drain_horiz_wall_col(x, "south", y, R))
    if e:
        for x in (14, 15):
            for y in range(2, 5):
                set_px(arr, x, y, _drain_horiz_wall_col(x, "north", y, R))
            for y in range(5, 11):
                set_px(arr, x, y, _drain_horiz_trench_px(x, y, R))
            for y in range(11, 14):
                set_px(arr, x, y, _drain_horiz_wall_col(x, "south", y, R))

    # 2. Inner throats / closed side curbs around [5..10]x[5..10]
    for y in range(2, 5):
        for x in range(5, 11):
            col = _drain_vert_trench_px(x, y, R) if n else _drain_horiz_wall_col(x, "north", y, R)
            set_px(arr, x, y, col)
    for y in range(11, 14):
        for x in range(5, 11):
            col = _drain_vert_trench_px(x, y, R) if s else _drain_horiz_wall_col(x, "south", y, R)
            set_px(arr, x, y, col)
    for x in range(2, 5):
        for y in range(5, 11):
            col = _drain_horiz_trench_px(x, y, R) if w else _drain_vert_wall_col(y, "west", x, R)
            set_px(arr, x, y, col)
    for x in range(11, 14):
        for y in range(5, 11):
            col = _drain_horiz_trench_px(x, y, R) if e else _drain_vert_wall_col(y, "east", x, R)
            set_px(arr, x, y, col)

    # 3. Four 3x3 wall-corner shoulders: NW(2..4,2..4), NE(11..13,2..4), SW(2..4,11..13), SE(11..13,11..13)
    # NW (2..4, 2..4)
    if n and not w:
        for y in range(2, 5):
            for x in range(2, 5):
                set_px(arr, x, y, _drain_vert_wall_col(y, "west", x, R))
    elif w and not n:
        for y in range(2, 5):
            for x in range(2, 5):
                set_px(arr, x, y, _drain_horiz_wall_col(x, "north", y, R))
    elif n and w:
        set_px(arr, 2, 2, pv_nw)
        set_px(arr, 3, 2, cn_l); set_px(arr, 4, 2, st_1)
        set_px(arr, 2, 3, cn_l); set_px(arr, 2, 4, st_1)
        set_px(arr, 3, 3, cn_j)   # 45-deg concrete miter joint
        set_px(arr, 4, 3, st_2); set_px(arr, 3, 4, st_2)
        set_px(arr, 4, 4, st_5)   # riveted inner iron corner lug
    else:  # not n and not w (convex NW corner)
        set_px(arr, 2, 2, None)
        if is_corner:  # 2px beveled curb corner on L-bend (m_06 E+S)
            set_px(arr, 3, 2, None); set_px(arr, 2, 3, None)
            set_px(arr, 4, 2, pv_nw); set_px(arr, 3, 3, pv_nw); set_px(arr, 2, 4, pv_nw)
            set_px(arr, 4, 3, cn_h); set_px(arr, 3, 4, cn_h)
            set_px(arr, 4, 4, st_2)
        else:
            set_px(arr, 3, 2, pv_nw); set_px(arr, 4, 2, pv_nw)
            set_px(arr, 2, 3, pv_nw); set_px(arr, 2, 4, pv_nw)
            set_px(arr, 3, 3, cn_h); set_px(arr, 4, 3, cn_l); set_px(arr, 3, 4, cn_l)
            set_px(arr, 4, 4, st_5)  # corner frame bolt

    # NE (11..13, 2..4)
    if n and not e:
        for y in range(2, 5):
            for x in range(11, 14):
                set_px(arr, x, y, _drain_vert_wall_col(y, "east", x, R))
    elif e and not n:
        for y in range(2, 5):
            for x in range(11, 14):
                set_px(arr, x, y, _drain_horiz_wall_col(x, "north", y, R))
    elif n and e:
        set_px(arr, 13, 2, pv_sh)
        set_px(arr, 11, 2, st_4); set_px(arr, 12, 2, cn_m)
        set_px(arr, 13, 3, cn_l); set_px(arr, 13, 4, st_1)
        set_px(arr, 12, 3, cn_j)
        set_px(arr, 11, 3, st_3); set_px(arr, 12, 4, st_2)
        set_px(arr, 11, 4, st_5)
    else:  # not n and not e (convex NE corner)
        set_px(arr, 13, 2, None)
        if is_corner:  # m_12 S+W
            set_px(arr, 12, 2, None); set_px(arr, 13, 3, None)
            set_px(arr, 11, 2, pv_nw); set_px(arr, 12, 3, pv_sh); set_px(arr, 13, 4, pv_sh)
            set_px(arr, 11, 3, cn_l); set_px(arr, 12, 4, cn_m)
            set_px(arr, 11, 4, st_3)
        else:
            set_px(arr, 11, 2, pv_nw); set_px(arr, 12, 2, pv_nw)
            set_px(arr, 13, 3, pv_sh); set_px(arr, 13, 4, pv_sh)
            set_px(arr, 11, 3, cn_l); set_px(arr, 12, 3, cn_m); set_px(arr, 12, 4, cn_m)
            set_px(arr, 11, 4, st_5)

    # SW (2..4, 11..13)
    if s and not w:
        for y in range(11, 14):
            for x in range(2, 5):
                set_px(arr, x, y, _drain_vert_wall_col(y, "west", x, R))
    elif w and not s:
        for y in range(11, 14):
            for x in range(2, 5):
                set_px(arr, x, y, _drain_horiz_wall_col(x, "south", y, R))
    elif s and w:
        set_px(arr, 2, 13, pv_sh)
        set_px(arr, 2, 11, st_4); set_px(arr, 2, 12, cn_m)
        set_px(arr, 3, 13, cn_l); set_px(arr, 4, 13, st_1)
        set_px(arr, 3, 12, cn_j)
        set_px(arr, 3, 11, st_3); set_px(arr, 4, 12, st_2)
        set_px(arr, 4, 11, st_5)
    else:  # not s and not w (convex SW corner)
        set_px(arr, 2, 13, None)
        if is_corner:  # m_03 N+E
            set_px(arr, 2, 12, None); set_px(arr, 3, 13, None)
            set_px(arr, 2, 11, pv_nw); set_px(arr, 3, 12, pv_sh); set_px(arr, 4, 13, pv_sh)
            set_px(arr, 3, 11, cn_l); set_px(arr, 4, 12, cn_m)
            set_px(arr, 4, 11, st_3)
        else:
            set_px(arr, 2, 11, pv_nw); set_px(arr, 2, 12, pv_nw)
            set_px(arr, 3, 13, pv_sh); set_px(arr, 4, 13, pv_sh)
            set_px(arr, 3, 11, cn_l); set_px(arr, 3, 12, cn_m); set_px(arr, 4, 12, cn_m)
            set_px(arr, 4, 11, st_5)

    # SE (11..13, 11..13)
    if s and not e:
        for y in range(11, 14):
            for x in range(11, 14):
                set_px(arr, x, y, _drain_vert_wall_col(y, "east", x, R))
    elif e and not s:
        for y in range(11, 14):
            for x in range(11, 14):
                set_px(arr, x, y, _drain_horiz_wall_col(x, "south", y, R))
    elif s and e:
        set_px(arr, 13, 13, pv_sh)
        set_px(arr, 11, 13, st_4); set_px(arr, 12, 13, cn_m)
        set_px(arr, 13, 11, st_4); set_px(arr, 13, 12, cn_m)
        set_px(arr, 12, 12, cn_j)
        set_px(arr, 12, 11, st_3); set_px(arr, 11, 12, st_3)
        set_px(arr, 11, 11, st_6)  # bright sunlit SE inner corner rivet
    else:  # not s and not e (convex SE corner)
        set_px(arr, 13, 13, None)
        if is_corner:  # m_09 N+W
            set_px(arr, 12, 13, None); set_px(arr, 13, 12, None)
            set_px(arr, 11, 13, pv_sh); set_px(arr, 12, 12, pv_sh); set_px(arr, 13, 11, pv_sh)
            set_px(arr, 11, 12, cn_m); set_px(arr, 12, 11, cn_m)
            set_px(arr, 11, 11, st_4)
        else:
            set_px(arr, 11, 13, pv_sh); set_px(arr, 12, 13, pv_sh)
            set_px(arr, 13, 11, pv_sh); set_px(arr, 13, 12, pv_sh)
            set_px(arr, 12, 11, cn_m); set_px(arr, 11, 12, cn_m); set_px(arr, 12, 12, cn_j)
            set_px(arr, 11, 11, st_5)

    # 4. Central 6x6 Grate Core [5..10] x [5..10]
    if mask == 0:
        # Standalone rectangular street catch-basin storm grate with central spine & 4 dark sump slots
        for y in range(5, 11):
            for x in range(5, 11):
                set_px(arr, x, y, _drain_horiz_trench_px(x, y, R))
        # Reinforced iron catch-basin rim bolts
        set_px(arr, 5, 5, st_3); set_px(arr, 10, 5, st_4)
        set_px(arr, 5, 10, st_4); set_px(arr, 10, 10, st_5)
        set_px(arr, 7, 9, gl_4); set_px(arr, 8, 10, gl_2)
    elif mask in (2, 8, 10):
        # Pure horizontal trench run
        for y in range(5, 11):
            for x in range(5, 11):
                set_px(arr, x, y, _drain_horiz_trench_px(x, y, R))
        if mask in (2, 8):
            # Subtle damp glint inside dead-end sump slot
            set_px(arr, 7, 9, gl_4); set_px(arr, 8, 10, gl_2)
    elif mask in (1, 4, 5):
        # Pure vertical trench run
        for y in range(5, 11):
            for x in range(5, 11):
                set_px(arr, x, y, _drain_vert_trench_px(x, y, R))
        if mask in (1, 4):
            set_px(arr, 9, 7, gl_4); set_px(arr, 10, 8, gl_2)
    elif is_corner:
        # 45-degree precision-mitered cast-iron corner grating!
        for y in range(5, 11):
            for x in range(5, 11):
                if mask == 6:  # E + S (diagonal x == y)
                    if x > y:
                        set_px(arr, x, y, _drain_horiz_trench_px(x, y, R))
                    elif y > x:
                        set_px(arr, x, y, _drain_vert_trench_px(x, y, R))
                    else:
                        set_px(arr, x, y, st_6 if x == 10 else (st_2 if x == 5 else st_4))
                elif mask == 9:  # N + W (diagonal x == y)
                    if x > y:
                        set_px(arr, x, y, _drain_vert_trench_px(x, y, R))
                    elif y > x:
                        set_px(arr, x, y, _drain_horiz_trench_px(x, y, R))
                    else:
                        set_px(arr, x, y, st_5 if x in (6, 9) else st_3)
                elif mask == 12:  # S + W (diagonal x + y == 15)
                    if x + y < 15:
                        set_px(arr, x, y, _drain_horiz_trench_px(x, y, R))
                    elif x + y > 15:
                        set_px(arr, x, y, _drain_vert_trench_px(x, y, R))
                    else:
                        set_px(arr, x, y, st_6 if y == 10 else (st_3 if y == 5 else st_4))
                else:  # mask == 3: N + E (diagonal x + y == 15)
                    if x + y < 15:
                        set_px(arr, x, y, _drain_vert_trench_px(x, y, R))
                    elif x + y > 15:
                        set_px(arr, x, y, _drain_horiz_trench_px(x, y, R))
                    else:
                        set_px(arr, x, y, st_6 if x == 10 else (st_3 if x == 5 else st_4))
        # Damp water reflection in the corner sump slot
        set_px(arr, 7, 8, gl_2)
        set_px(arr, 8, 7, gl_2)
    else:
        # T-junctions (deg == 3) & 4-Way Cross (m_15): Bolted cast-iron catch-basin waffle manhole
        # Outer 6x6 collar aligns seamlessly with incoming {5,6} and {9,10} arm bars
        for i in range(5, 11):
            set_px(arr, i, 5, st_3 if not n else st_4)
            set_px(arr, i, 10, st_3)
            set_px(arr, 5, i, st_3 if not w else st_4)
            set_px(arr, 10, i, st_3)
        # 4 corner bolts on junction grate frame
        set_px(arr, 5, 5, st_5); set_px(arr, 10, 5, st_5)
        set_px(arr, 5, 10, st_5); set_px(arr, 10, 10, st_6)
        # 4 recessed dark sump windows at (6,6), (9,6), (6,9), (9,9) with damp water glint
        set_px(arr, 6, 6, kr_0); set_px(arr, 9, 6, gl_0)
        set_px(arr, 6, 9, gl_0); set_px(arr, 9, 9, gl_4)
        # Central 2x2 intersecting waffle cross-bars (7..8)
        set_px(arr, 7, 6, st_5); set_px(arr, 8, 6, st_3)
        set_px(arr, 7, 9, st_5); set_px(arr, 8, 9, st_2)
        set_px(arr, 6, 7, st_5); set_px(arr, 6, 8, st_2)
        set_px(arr, 9, 7, st_5); set_px(arr, 9, 8, st_2)
        # Center cross boss
        set_px(arr, 7, 7, st_6); set_px(arr, 8, 7, st_4)
        set_px(arr, 7, 8, st_4); set_px(arr, 8, 8, st_3)

    return Image.fromarray(arr, "RGBA")


# ===========================================================================
# 2. CYBER-CONDUIT — Sci-Fi Armored Floor Power Conduit & Fiber-Optic Channel
# ===========================================================================

def _cyber_horiz_wall_col(x: int, side: str, y: int, R: Mapping[str, list[RGBA]]) -> RGBA:
    """Beveled dark titanium/steel housing with bolted seam plates for horizontal runs."""
    kr_0 = R["kuro"][0]     # #14121f grounded SE shadow contour
    kr_1 = R["kuro"][1]     # #201e30 NW dark titanium contour & panel seam
    kr_2 = R["kuro"][2]     # #2f2e42 recessed 3/4 north housing step
    kr_3 = R["kuro"][3]     # #414257 shaded south titanium armor bevel
    kr_4 = R["kuro"][4]     # #575a6c mid gunmetal plate
    kr_5 = R["kuro"][5]     # #727685 sunlit top titanium armor plate
    st_5 = R["steel"][5]    # #a8aeb0 top-left titanium chamfer highlight
    st_6 = R["steel"][6]    # #cdd2d0 bright bolt/rivet head
    tl_1 = R["teal"][1]     # #144a50 cyan core bounce light on south inner lip

    if side == "north":
        if y == 2:
            return kr_0 if x in (0, 8, 15) else kr_1
        if y == 3:
            if x in (0, 8, 15):
                return kr_2  # bolted armor panel seam groove
            if x in (2, 13):
                return st_6  # specular titanium hex bolt
            if x in (4, 5, 10, 11):
                return st_5  # crisp sunlit titanium bevel ridge
            return kr_5
        # y == 4: 3/4 north vertical recessed housing step
        if x in (2, 13):
            return kr_4  # transverse cable clamp collar lug
        return kr_1 if x in (0, 8, 15) else kr_2
    else:  # south (y in 11..13)
        if y == 11:
            # Upward-tilted south inner titanium lip catching cyan core bounce + top-left light
            if x in (2, 13):
                return st_5
            if x in (6, 7, 8, 9):
                return kr_4
            return tl_1 if x in (4, 11) else kr_4
        if y == 12:
            if x in (0, 8, 15):
                return kr_1
            if x in (2, 13):
                return kr_5  # lower bolt head on south plate
            return kr_3
        # y == 13
        return kr_0


def _cyber_vert_wall_col(y: int, side: str, x: int, R: Mapping[str, list[RGBA]]) -> RGBA:
    """Beveled dark titanium/steel housing with bolted seam plates for vertical runs."""
    kr_0 = R["kuro"][0]
    kr_1 = R["kuro"][1]
    kr_2 = R["kuro"][2]
    kr_3 = R["kuro"][3]
    kr_4 = R["kuro"][4]
    kr_5 = R["kuro"][5]
    st_5 = R["steel"][5]
    st_6 = R["steel"][6]
    tl_1 = R["teal"][1]

    if side == "west":
        if x == 2:
            return kr_0 if y in (0, 8, 15) else kr_1
        if x == 3:
            if y in (0, 8, 15):
                return kr_2
            if y in (2, 13):
                return st_6
            if y in (4, 5, 10, 11):
                return st_5
            return kr_5
        # x == 4: 3/4 west vertical recessed housing step
        if y in (2, 13):
            return kr_4
        return kr_1 if y in (0, 8, 15) else kr_2
    else:  # east (x in 11..13)
        if x == 11:
            if y in (2, 13):
                return st_5
            if y in (6, 7, 8, 9):
                return kr_4
            return tl_1 if y in (4, 11) else kr_4
        if x == 12:
            if y in (0, 8, 15):
                return kr_1
            if y in (2, 13):
                return kr_5
            return kr_3
        # x == 13
        return kr_0


def _cyber_horiz_trench_px(x: int, y: int, R: Mapping[str, list[RGBA]]) -> RGBA:
    """6px wide (y in 5..10) recessed armored cable bay & glowing cyan/teal optic core.

    Boundary columns x=0 and x=15 are mirror-matched so all E-W tile seams join cleanly.
    """
    kr_0 = R["kuro"][0]    # #14121f deep recessed north trench shadow
    kr_3 = R["kuro"][3]    # #414257 clamp rib shade
    kr_5 = R["kuro"][5]    # #727685 clamp rib highlight
    tl_0 = R["teal"][0]    # #0c2a34 dark optic channel bed
    tl_1 = R["teal"][1]    # #144a50 ambient teal cable sheath
    tl_2 = R["teal"][2]    # #20706c mid teal glow
    tl_3 = R["teal"][3]    # #3c9888 bright teal plasma stream
    tl_4 = R["teal"][4]    # #6cbca0 high-intensity cyan-mint core
    gl_5 = R["glass"][5]   # #86b8c8 cool cyan refraction
    gl_6 = R["glass"][6]   # #c4e0e4 brilliant white-cyan pulse node

    is_clamp = x in (2, 13)
    is_pulse = x in (5, 10)

    if y == 5:
        return kr_3 if is_clamp else kr_0
    if y == 6:
        if is_clamp:
            return kr_5  # titanium retaining strap over sub-cable
        return tl_2 if is_pulse else tl_1
    if y == 7:
        if is_pulse:
            return gl_6  # bright pulse node crest
        if x in (4, 6, 9, 11):
            return gl_5
        return tl_4
    if y == 8:
        if is_pulse:
            return gl_5
        if x in (4, 6, 9, 11):
            return tl_4
        return tl_3
    if y == 9:
        if is_clamp:
            return kr_3
        return tl_2 if is_pulse else tl_1
    # y == 10
    return kr_0 if is_clamp else tl_0


def _cyber_vert_trench_px(x: int, y: int, R: Mapping[str, list[RGBA]]) -> RGBA:
    """6px wide (x in 5..10) recessed armored cable bay & glowing cyan/teal optic core."""
    kr_0 = R["kuro"][0]
    kr_3 = R["kuro"][3]
    kr_5 = R["kuro"][5]
    tl_0 = R["teal"][0]
    tl_1 = R["teal"][1]
    tl_2 = R["teal"][2]
    tl_3 = R["teal"][3]
    tl_4 = R["teal"][4]
    gl_5 = R["glass"][5]
    gl_6 = R["glass"][6]

    is_clamp = y in (2, 13)
    is_pulse = y in (5, 10)

    if x == 5:
        return kr_3 if is_clamp else kr_0
    if x == 6:
        if is_clamp:
            return kr_5
        return tl_2 if is_pulse else tl_1
    if x == 7:
        if is_pulse:
            return gl_6
        if y in (4, 6, 9, 11):
            return gl_5
        return tl_4
    if x == 8:
        if is_pulse:
            return gl_5
        if y in (4, 6, 9, 11):
            return tl_4
        return tl_3
    if x == 9:
        if is_clamp:
            return kr_3
        return tl_2 if is_pulse else tl_1
    # x == 10
    return kr_0 if is_clamp else tl_0


def _paint_hazard_chevron_block(
    arr: np.ndarray,
    x0: int,
    y0: int,
    w: int,
    h: int,
    parity_dir: int,
    R: Mapping[str, list[RGBA]],
) -> None:
    """Paint crisp diagonal black-and-yellow industrial hazard chevrons inside [x0..x0+w, y0..y0+h]."""
    kr_1 = R["kuro"][1]     # #201e30 dark hazard stripe
    yl_1 = R["yellow"][1]   # #7a5420 shaded amber edge
    yl_3 = R["yellow"][3]   # #d4ac38 mid hazard yellow
    yl_4 = R["yellow"][4]   # #ecd060 bright sunlit hazard yellow
    for dy in range(h):
        for dx in range(w):
            v = (dx + dy) if parity_dir >= 0 else (dx - dy + 8)
            if v % 2 == 0:
                col = yl_4 if (dy == 0 or dx == 0) else yl_3
            else:
                col = kr_1 if (dy > 0) else yl_1
            set_px(arr, x0 + dx, y0 + dy, col)


def build_cyber_conduit(mask: int, R: Mapping[str, list[RGBA]]) -> Image.Image:
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)
    deg = int(n) + int(e) + int(s) + int(w)
    is_corner = (e != w) and (n != s)

    kr_0 = R["kuro"][0]
    kr_1 = R["kuro"][1]
    kr_2 = R["kuro"][2]
    kr_3 = R["kuro"][3]
    kr_4 = R["kuro"][4]
    kr_5 = R["kuro"][5]
    st_5 = R["steel"][5]
    st_6 = R["steel"][6]
    tl_0 = R["teal"][0]
    tl_1 = R["teal"][1]
    tl_2 = R["teal"][2]
    tl_3 = R["teal"][3]
    tl_4 = R["teal"][4]
    gl_5 = R["glass"][5]
    gl_6 = R["glass"][6]
    yl_1 = R["yellow"][1]
    yl_3 = R["yellow"][3]
    yl_4 = R["yellow"][4]
    or_3 = R["orange"][3]   # #d07a2c warm amber status LED

    # 1. Outer arm strips (0..1 and 14..15)
    if n:
        for y in (0, 1):
            for x in range(2, 5):
                set_px(arr, x, y, _cyber_vert_wall_col(y, "west", x, R))
            for x in range(5, 11):
                set_px(arr, x, y, _cyber_vert_trench_px(x, y, R))
            for x in range(11, 14):
                set_px(arr, x, y, _cyber_vert_wall_col(y, "east", x, R))
    if s:
        for y in (14, 15):
            for x in range(2, 5):
                set_px(arr, x, y, _cyber_vert_wall_col(y, "west", x, R))
            for x in range(5, 11):
                set_px(arr, x, y, _cyber_vert_trench_px(x, y, R))
            for x in range(11, 14):
                set_px(arr, x, y, _cyber_vert_wall_col(y, "east", x, R))
    if w:
        for x in (0, 1):
            for y in range(2, 5):
                set_px(arr, x, y, _cyber_horiz_wall_col(x, "north", y, R))
            for y in range(5, 11):
                set_px(arr, x, y, _cyber_horiz_trench_px(x, y, R))
            for y in range(11, 14):
                set_px(arr, x, y, _cyber_horiz_wall_col(x, "south", y, R))
    if e:
        for x in (14, 15):
            for y in range(2, 5):
                set_px(arr, x, y, _cyber_horiz_wall_col(x, "north", y, R))
            for y in range(5, 11):
                set_px(arr, x, y, _cyber_horiz_trench_px(x, y, R))
            for y in range(11, 14):
                set_px(arr, x, y, _cyber_horiz_wall_col(x, "south", y, R))

    # 2. Inner throats / closed titanium bulkheads around [5..10]x[5..10]
    for y in range(2, 5):
        for x in range(5, 11):
            col = _cyber_vert_trench_px(x, y, R) if n else _cyber_horiz_wall_col(x, "north", y, R)
            set_px(arr, x, y, col)
    for y in range(11, 14):
        for x in range(5, 11):
            col = _cyber_vert_trench_px(x, y, R) if s else _cyber_horiz_wall_col(x, "south", y, R)
            set_px(arr, x, y, col)
    for x in range(2, 5):
        for y in range(5, 11):
            col = _cyber_horiz_trench_px(x, y, R) if w else _cyber_vert_wall_col(y, "west", x, R)
            set_px(arr, x, y, col)
    for x in range(11, 14):
        for y in range(5, 11):
            col = _cyber_horiz_trench_px(x, y, R) if e else _cyber_vert_wall_col(y, "east", x, R)
            set_px(arr, x, y, col)

    # Add hazard chevron stripes on closed bulkhead plates of endcaps (deg == 1) & T-junctions (deg == 3)
    if deg in (1, 3):
        if not n and (e or w or s):
            _paint_hazard_chevron_block(arr, 6, 3, 4, 1, 1, R)
        if not s and (e or w or n):
            _paint_hazard_chevron_block(arr, 6, 12, 4, 1, 1, R)
        if not w and (n or s or e):
            _paint_hazard_chevron_block(arr, 3, 6, 1, 4, 1, R)
        if not e and (n or s or w):
            _paint_hazard_chevron_block(arr, 12, 6, 1, 4, 1, R)

    # 3. Four 3x3 wall-corner shoulders with hazard corner chevrons at junctions & bends!
    # NW (2..4, 2..4)
    if n and not w:
        for y in range(2, 5):
            for x in range(2, 5):
                set_px(arr, x, y, _cyber_vert_wall_col(y, "west", x, R))
    elif w and not n:
        for y in range(2, 5):
            for x in range(2, 5):
                set_px(arr, x, y, _cyber_horiz_wall_col(x, "north", y, R))
    elif n and w:
        # Concave junction shoulder with hazard corner chevron!
        set_px(arr, 2, 2, kr_1)
        set_px(arr, 3, 2, kr_5); set_px(arr, 4, 2, kr_2)
        set_px(arr, 2, 3, kr_5); set_px(arr, 2, 4, kr_2)
        _paint_hazard_chevron_block(arr, 3, 3, 2, 2, 1, R)
    else:  # not n and not w (convex NW armor corner)
        set_px(arr, 2, 2, None); set_px(arr, 3, 2, None); set_px(arr, 2, 3, None)
        set_px(arr, 4, 2, kr_1); set_px(arr, 3, 3, kr_1); set_px(arr, 2, 4, kr_1)
        if is_corner or mask == 0:
            set_px(arr, 4, 3, yl_4); set_px(arr, 3, 4, yl_4); set_px(arr, 4, 4, kr_1)
        else:
            set_px(arr, 4, 3, st_5); set_px(arr, 3, 4, st_5); set_px(arr, 4, 4, st_6)

    # NE (11..13, 2..4)
    if n and not e:
        for y in range(2, 5):
            for x in range(11, 14):
                set_px(arr, x, y, _cyber_vert_wall_col(y, "east", x, R))
    elif e and not n:
        for y in range(2, 5):
            for x in range(11, 14):
                set_px(arr, x, y, _cyber_horiz_wall_col(x, "north", y, R))
    elif n and e:
        set_px(arr, 13, 2, kr_0)
        set_px(arr, 11, 2, kr_4); set_px(arr, 12, 2, kr_3)
        set_px(arr, 13, 3, kr_5); set_px(arr, 13, 4, kr_2)
        _paint_hazard_chevron_block(arr, 11, 3, 2, 2, -1, R)
    else:  # not n and not e (convex NE armor corner)
        set_px(arr, 13, 2, None); set_px(arr, 12, 2, None); set_px(arr, 13, 3, None)
        set_px(arr, 11, 2, kr_1); set_px(arr, 12, 3, kr_0); set_px(arr, 13, 4, kr_0)
        if is_corner or mask == 0:
            set_px(arr, 11, 3, yl_4); set_px(arr, 12, 4, yl_3); set_px(arr, 11, 4, kr_1)
        else:
            set_px(arr, 11, 3, kr_5); set_px(arr, 12, 4, kr_3); set_px(arr, 11, 4, st_6)

    # SW (2..4, 11..13)
    if s and not w:
        for y in range(11, 14):
            for x in range(2, 5):
                set_px(arr, x, y, _cyber_vert_wall_col(y, "west", x, R))
    elif w and not s:
        for y in range(11, 14):
            for x in range(2, 5):
                set_px(arr, x, y, _cyber_horiz_wall_col(x, "south", y, R))
    elif s and w:
        set_px(arr, 2, 13, kr_0)
        set_px(arr, 2, 11, kr_4); set_px(arr, 2, 12, kr_3)
        set_px(arr, 3, 13, kr_5); set_px(arr, 4, 13, kr_2)
        _paint_hazard_chevron_block(arr, 3, 11, 2, 2, -1, R)
    else:  # not s and not w (convex SW armor corner)
        set_px(arr, 2, 13, None); set_px(arr, 2, 12, None); set_px(arr, 3, 13, None)
        set_px(arr, 2, 11, kr_1); set_px(arr, 3, 12, kr_0); set_px(arr, 4, 13, kr_0)
        if is_corner or mask == 0:
            set_px(arr, 3, 11, yl_4); set_px(arr, 4, 12, yl_3); set_px(arr, 4, 11, kr_1)
        else:
            set_px(arr, 3, 11, kr_5); set_px(arr, 4, 12, kr_3); set_px(arr, 4, 11, st_6)

    # SE (11..13, 11..13)
    if s and not e:
        for y in range(11, 14):
            for x in range(11, 14):
                set_px(arr, x, y, _cyber_vert_wall_col(y, "east", x, R))
    elif e and not s:
        for y in range(11, 14):
            for x in range(11, 14):
                set_px(arr, x, y, _cyber_horiz_wall_col(x, "south", y, R))
    elif s and e:
        set_px(arr, 13, 13, kr_0)
        set_px(arr, 11, 13, kr_4); set_px(arr, 12, 13, kr_3)
        set_px(arr, 13, 11, kr_4); set_px(arr, 13, 12, kr_3)
        _paint_hazard_chevron_block(arr, 11, 11, 2, 2, 1, R)
    else:  # not s and not e (convex SE armor corner)
        set_px(arr, 13, 13, None); set_px(arr, 12, 13, None); set_px(arr, 13, 12, None)
        set_px(arr, 11, 13, kr_0); set_px(arr, 12, 12, kr_0); set_px(arr, 13, 11, kr_0)
        if is_corner or mask == 0:
            set_px(arr, 11, 12, yl_3); set_px(arr, 12, 11, yl_3); set_px(arr, 11, 11, kr_1)
        else:
            set_px(arr, 11, 12, kr_3); set_px(arr, 12, 11, kr_3); set_px(arr, 11, 11, st_5)

    # 4. Central 6x6 Power Core & Fiber-Optic Bay [5..10] x [5..10]
    if mask == 0:
        # Octagonal floor power pylon hatch with 4 corner hazard accents & central pulse core
        fill_rect(arr, 5, 5, 11, 11, kr_2)
        fill_rect(arr, 6, 6, 10, 10, tl_1)
        set_px(arr, 5, 5, kr_4); set_px(arr, 10, 5, kr_4)
        set_px(arr, 5, 10, kr_4); set_px(arr, 10, 10, kr_5)
        set_px(arr, 6, 6, or_3); set_px(arr, 9, 9, tl_3)
        set_px(arr, 7, 6, tl_3); set_px(arr, 8, 6, tl_3)
        set_px(arr, 7, 9, tl_3); set_px(arr, 8, 9, tl_3)
        set_px(arr, 6, 7, tl_3); set_px(arr, 6, 8, tl_3)
        set_px(arr, 9, 7, tl_3); set_px(arr, 9, 8, tl_3)
        set_px(arr, 7, 7, gl_6); set_px(arr, 8, 7, gl_5)
        set_px(arr, 7, 8, gl_5); set_px(arr, 8, 8, tl_4)
    elif mask == 10:
        # Straight horizontal run with central armored retaining bridge over sub-cables
        for y in range(5, 11):
            for x in range(5, 11):
                set_px(arr, x, y, _cyber_horiz_trench_px(x, y, R))
        # Mid-span bolted retaining bridge at x in (7, 8) (core blazes through y=7..8!)
        set_px(arr, 7, 5, kr_4); set_px(arr, 8, 5, kr_2)
        set_px(arr, 7, 6, st_5); set_px(arr, 8, 6, kr_4)
        set_px(arr, 7, 9, kr_4); set_px(arr, 8, 9, kr_3)
        set_px(arr, 7, 10, kr_2); set_px(arr, 8, 10, kr_1)
    elif mask == 5:
        # Straight vertical run with central armored retaining bridge
        for y in range(5, 11):
            for x in range(5, 11):
                set_px(arr, x, y, _cyber_vert_trench_px(x, y, R))
        set_px(arr, 5, 7, kr_4); set_px(arr, 5, 8, kr_2)
        set_px(arr, 6, 7, st_5); set_px(arr, 6, 8, kr_4)
        set_px(arr, 9, 7, kr_4); set_px(arr, 9, 8, kr_3)
        set_px(arr, 10, 7, kr_2); set_px(arr, 10, 8, kr_1)
    elif mask in (1, 2, 4, 8):
        # Endcap terminal socket node with glowing cyan core plug & amber status LED
        for y in range(5, 11):
            for x in range(5, 11):
                if mask in (2, 8):
                    set_px(arr, x, y, _cyber_horiz_trench_px(x, y, R))
                else:
                    set_px(arr, x, y, _cyber_vert_trench_px(x, y, R))
        # Armored terminal collar inside closed end + bright socket pulse node
        if mask == 2:  # opens East, closed West
            for y in range(5, 11):
                set_px(arr, 5, y, kr_2)
            set_px(arr, 5, 6, or_3); set_px(arr, 5, 9, st_5)
            set_px(arr, 6, 7, gl_6); set_px(arr, 6, 8, gl_5)
        elif mask == 8:  # opens West, closed East
            for y in range(5, 11):
                set_px(arr, 10, y, kr_3)
            set_px(arr, 10, 6, or_3); set_px(arr, 10, 9, st_5)
            set_px(arr, 9, 7, gl_6); set_px(arr, 9, 8, gl_5)
        elif mask == 4:  # opens South, closed North
            for x in range(5, 11):
                set_px(arr, x, 5, kr_2)
            set_px(arr, 6, 5, or_3); set_px(arr, 9, 5, st_5)
            set_px(arr, 7, 6, gl_6); set_px(arr, 8, 6, gl_5)
        else:  # mask == 1: opens North, closed South
            for x in range(5, 11):
                set_px(arr, x, 10, kr_3)
            set_px(arr, 6, 10, or_3); set_px(arr, 9, 10, st_5)
            set_px(arr, 7, 9, gl_6); set_px(arr, 8, 9, gl_5)
    elif is_corner:
        # 90-degree beveled optic bend + outer corner hazard chevron armor plate!
        fill_rect(arr, 5, 5, 11, 11, tl_0)
        if mask == 6:  # E + S (bend around NW)
            for y in range(5, 11):
                for x in range(5, 11):
                    if x >= y:
                        set_px(arr, x, y, _cyber_horiz_trench_px(x, y, R))
                    else:
                        set_px(arr, x, y, _cyber_vert_trench_px(x, y, R))
            # Outer NW corner armor gusset with hazard chevron extension + status LED
            set_px(arr, 5, 5, yl_3); set_px(arr, 6, 5, kr_1); set_px(arr, 5, 6, kr_1)
            set_px(arr, 6, 6, kr_3)
            # Smooth 45-deg luminous core turn & relay pulse node
            set_px(arr, 7, 7, gl_6); set_px(arr, 8, 7, gl_6); set_px(arr, 7, 8, gl_6)
            set_px(arr, 8, 8, tl_4); set_px(arr, 9, 9, tl_1); set_px(arr, 10, 10, tl_0)
        elif mask == 12:  # S + W (bend around NE)
            for y in range(5, 11):
                for x in range(5, 11):
                    if x + y <= 15:
                        set_px(arr, x, y, _cyber_horiz_trench_px(x, y, R))
                    else:
                        set_px(arr, x, y, _cyber_vert_trench_px(x, y, R))
            set_px(arr, 10, 5, yl_3); set_px(arr, 9, 5, kr_1); set_px(arr, 10, 6, kr_1)
            set_px(arr, 9, 6, kr_3)
            set_px(arr, 8, 7, gl_6); set_px(arr, 7, 7, gl_6); set_px(arr, 8, 8, gl_6)
            set_px(arr, 7, 8, tl_4); set_px(arr, 6, 9, tl_1); set_px(arr, 5, 10, kr_0)
        elif mask == 3:  # N + E (bend around SW)
            for y in range(5, 11):
                for x in range(5, 11):
                    if x + y <= 15:
                        set_px(arr, x, y, _cyber_vert_trench_px(x, y, R))
                    else:
                        set_px(arr, x, y, _cyber_horiz_trench_px(x, y, R))
            set_px(arr, 5, 10, yl_3); set_px(arr, 5, 9, kr_1); set_px(arr, 6, 10, kr_1)
            set_px(arr, 6, 9, kr_3)
            set_px(arr, 7, 8, gl_6); set_px(arr, 7, 7, gl_6); set_px(arr, 8, 8, gl_6)
            set_px(arr, 8, 7, tl_4); set_px(arr, 9, 6, tl_1); set_px(arr, 10, 5, kr_0)
        else:  # mask == 9: N + W (bend around SE)
            for y in range(5, 11):
                for x in range(5, 11):
                    if x >= y:
                        set_px(arr, x, y, _cyber_vert_trench_px(x, y, R))
                    else:
                        set_px(arr, x, y, _cyber_horiz_trench_px(x, y, R))
            set_px(arr, 10, 10, yl_3); set_px(arr, 9, 10, kr_1); set_px(arr, 10, 9, kr_1)
            set_px(arr, 9, 9, kr_3)
            set_px(arr, 8, 8, gl_6); set_px(arr, 8, 7, gl_5); set_px(arr, 7, 8, gl_5)
            set_px(arr, 7, 7, gl_6); set_px(arr, 6, 6, tl_1); set_px(arr, 5, 5, kr_0)
    else:
        # T-junctions (deg == 3) & 4-Way Cross (m_15): Recessed Power Distribution Hub!
        fill_rect(arr, 5, 5, 11, 11, tl_0)
        fill_rect(arr, 6, 6, 10, 10, tl_1)
        # 4 armored corner gussets inside [5..10]x[5..10] with status LEDs & bolts
        set_px(arr, 5, 5, kr_2); set_px(arr, 10, 5, kr_2)
        set_px(arr, 5, 10, kr_2); set_px(arr, 10, 10, kr_3)
        set_px(arr, 6, 6, or_3); set_px(arr, 9, 6, st_5)
        set_px(arr, 6, 9, st_5); set_px(arr, 9, 9, or_3 if mask == 15 else tl_2)
        # Connect each active arm's 2px glowing core (7..8) straight into central 2x2 pulse hub
        if n:
            set_px(arr, 6, 5, tl_1); set_px(arr, 9, 5, tl_1)
            set_px(arr, 7, 5, gl_5); set_px(arr, 8, 5, tl_4)
            set_px(arr, 7, 6, gl_5); set_px(arr, 8, 6, tl_4)
        else:
            for x in range(6, 10):
                set_px(arr, x, 5, kr_2)
        if s:
            set_px(arr, 6, 10, tl_1); set_px(arr, 9, 10, tl_1)
            set_px(arr, 7, 9, gl_5); set_px(arr, 8, 9, tl_4)
            set_px(arr, 7, 10, gl_5); set_px(arr, 8, 10, tl_4)
        else:
            for x in range(6, 10):
                set_px(arr, x, 10, kr_3)
        if w:
            set_px(arr, 5, 6, tl_1); set_px(arr, 5, 9, tl_1)
            set_px(arr, 5, 7, gl_5); set_px(arr, 5, 8, tl_4)
            set_px(arr, 6, 7, gl_5); set_px(arr, 6, 8, tl_4)
        else:
            for y in range(6, 10):
                set_px(arr, 5, y, kr_2)
        if e:
            set_px(arr, 10, 6, tl_1); set_px(arr, 10, 9, tl_1)
            set_px(arr, 9, 7, gl_5); set_px(arr, 9, 8, tl_4)
            set_px(arr, 10, 7, gl_5); set_px(arr, 10, 8, tl_4)
        else:
            for y in range(6, 10):
                set_px(arr, 10, y, kr_3)
        # Central 2x2 brilliant white-cyan junction core node
        set_px(arr, 7, 7, gl_6); set_px(arr, 8, 7, gl_6)
        set_px(arr, 7, 8, gl_6); set_px(arr, 8, 8, gl_5)

    return Image.fromarray(arr, "RGBA")


# ===========================================================================
# 3. WOOD-FLUME — Rural Handcrafted Wooden Irrigation Flume / Aqueduct Trough
# ===========================================================================

def _flume_horiz_wall_col(x: int, side: str, y: int, R: Mapping[str, list[RGBA]]) -> RGBA:
    """3/4 mortised cedar plank walls with plank grain, joints & nail heads (horizontal)."""
    dw_1 = R["darkwood"][1]  # #22141c grounded SE exterior shadow
    dw_3 = R["darkwood"][3]  # #462a28 wet inner north plank vertical face
    wd_0 = R["wood"][0]      # #1e1420 NW dark timber contour
    wd_2 = R["wood"][2]      # #4a2e2c plank butt-joint / shaded outer wood
    cd_2 = R["cedar"][2]     # #7a543e damp cedar / shaded south outer face
    cd_3 = R["cedar"][3]     # #9a7048 warm cedar grain
    cd_4 = R["cedar"][4]     # #b88e5c sunlit cedar plank top
    cd_5 = R["cedar"][5]     # #d2ac78 bright planed cedar chamfer
    st_1 = R["steel"][1]     # #30303f iron nail seat
    st_4 = R["steel"][4]     # #848a92 hammered iron nail head

    if side == "north":
        if y == 2:
            return dw_1 if x == 12 else wd_0
        if y == 3:
            if x == 12:
                return wd_2  # plank butt-joint seam
            if x in (2, 14):
                return st_4  # hammered wrought-iron nail head
            if x in (3, 15):
                return cd_3
            return cd_5 if x in (0, 1, 5, 6, 9, 10) else cd_4
        # y == 4: 3/4 inner north vertical cedar plank wall above waterline!
        if x == 12:
            return dw_1
        return cd_2 if x in (1, 6, 10, 14) else dw_3
    else:  # south (y in 11..13)
        if y == 11:
            # Sunlit top rim of south cedar plank
            if x == 4:
                return wd_2
            if x in (2, 14):
                return st_4
            if x in (3, 15):
                return cd_3
            return cd_5 if x in (0, 1, 6, 7, 10, 11) else cd_4
        if y == 12:
            # 3/4 outer vertical front face of south cedar plank
            if x == 4:
                return dw_3
            if x in (2, 14):
                return st_1  # iron tie spike shadow on front face
            return cd_2 if x in (0, 5, 6, 9, 10, 13) else wd_2
        # y == 13: grounded exterior drop shadow
        return dw_1


def _flume_vert_wall_col(y: int, side: str, x: int, R: Mapping[str, list[RGBA]]) -> RGBA:
    """3/4 mortised cedar plank walls with plank grain, joints & nail heads (vertical)."""
    dw_1 = R["darkwood"][1]
    dw_3 = R["darkwood"][3]
    wd_0 = R["wood"][0]
    wd_2 = R["wood"][2]
    cd_2 = R["cedar"][2]
    cd_3 = R["cedar"][3]
    cd_4 = R["cedar"][4]
    cd_5 = R["cedar"][5]
    st_1 = R["steel"][1]
    st_4 = R["steel"][4]

    if side == "west":
        if x == 2:
            return dw_1 if y == 12 else wd_0
        if x == 3:
            if y == 12:
                return wd_2
            if y in (2, 14):
                return st_4
            if y in (3, 15):
                return cd_3
            return cd_5 if y in (0, 1, 5, 6, 9, 10) else cd_4
        # x == 4: 3/4 inner east-facing wet plank wall
        if y == 12:
            return dw_1
        return cd_2 if y in (1, 6, 10, 14) else dw_3
    else:  # east (x in 11..13)
        if x == 11:
            if y == 4:
                return wd_2
            if y in (2, 14):
                return st_4
            if y in (3, 15):
                return cd_3
            return cd_5 if y in (0, 1, 6, 7, 10, 11) else cd_4
        if x == 12:
            if y == 4:
                return dw_3
            if y in (2, 14):
                return st_1
            return cd_2 if y in (0, 5, 6, 9, 10, 13) else wd_2
        # x == 13
        return dw_1


def _flume_horiz_water_px(x: int, y: int, R: Mapping[str, list[RGBA]]) -> RGBA:
    """6px wide (y in 5..10) shimmering clear blue-teal running water over wet dark wood.

    Boundary columns x=0 and x=15 join seamlessly across E-W tiles.
    """
    tl_0 = R["teal"][0]    # #0c2a34 deep wet-wood waterline shadow under north plank
    tl_2 = R["teal"][2]    # #20706c rich blue-teal mid water
    tl_3 = R["teal"][3]    # #3c9888 sunlit teal current
    gl_2 = R["glass"][2]   # #224868 cool deep water trough shadow
    gl_3 = R["glass"][3]   # #346a86 clear cerulean flowing water
    gl_4 = R["glass"][4]   # #5490a8 shimmering flow wave
    gl_5 = R["glass"][5]   # #86b8c8 bright ripple tail
    gl_6 = R["glass"][6]   # #c4e0e4 specular water crest glint

    if y == 5:
        # Submerged wet wood shadow right beneath y=4 inner north cedar wall
        return gl_2 if x in (2, 3, 10, 11) else tl_0
    if y == 6:
        if x in (3, 4):
            return gl_5 if x == 3 else gl_6  # upper flow ripple streak
        if x in (2, 5, 11, 12):
            return gl_4
        return gl_3 if x % 2 == 0 else tl_2
    if y == 7:
        if x in (11, 12):
            return gl_6 if x == 11 else gl_5  # staggered midstream specular ripple
        if x in (0, 15):
            return gl_4  # seamless boundary current highlight
        return tl_3 if x in (3, 4, 5, 10, 13) else gl_3
    if y == 8:
        if x in (1, 2):
            return gl_5 if x == 2 else gl_4
        if x in (5, 6):
            return gl_6 if x == 5 else gl_5
        return gl_3 if x in (0, 8, 9, 15) else tl_2
    if y == 9:
        if x in (12, 13):
            return gl_5 if x == 12 else gl_4
        return tl_3 if x in (2, 3, 6, 7, 11, 14) else gl_3
    # y == 10: sunlit caustics washing against the south cedar wall
    return gl_4 if x in (1, 2, 6, 7, 12, 13) else tl_3


def _flume_vert_water_px(x: int, y: int, R: Mapping[str, list[RGBA]]) -> RGBA:
    """6px wide (x in 5..10) shimmering clear blue-teal running water (vertical)."""
    tl_0 = R["teal"][0]
    tl_2 = R["teal"][2]
    tl_3 = R["teal"][3]
    gl_2 = R["glass"][2]
    gl_3 = R["glass"][3]
    gl_4 = R["glass"][4]
    gl_5 = R["glass"][5]
    gl_6 = R["glass"][6]

    if x == 5:
        return gl_2 if y in (2, 3, 10, 11) else tl_0
    if x == 6:
        if y in (3, 4):
            return gl_5 if y == 3 else gl_6
        if y in (2, 5, 11, 12):
            return gl_4
        return gl_3 if y % 2 == 0 else tl_2
    if x == 7:
        if y in (11, 12):
            return gl_6 if y == 11 else gl_5
        if y in (0, 15):
            return gl_4
        return tl_3 if y in (3, 4, 5, 10, 13) else gl_3
    if x == 8:
        if y in (1, 2):
            return gl_5 if y == 2 else gl_4
        if y in (5, 6):
            return gl_6 if y == 5 else gl_5
        return gl_3 if y in (0, 8, 9, 15) else tl_2
    if x == 9:
        if y in (12, 13):
            return gl_5 if y == 12 else gl_4
        return tl_3 if y in (2, 3, 6, 7, 11, 14) else gl_3
    # x == 10
    return gl_4 if y in (1, 2, 6, 7, 12, 13) else tl_3


def _paint_mortise_post_2x2(
    arr: np.ndarray,
    x0: int,
    y0: int,
    R: Mapping[str, list[RGBA]],
) -> None:
    """Paint a 2x2 handcrafted square mortised cedar corner post with iron nail spike."""
    set_px(arr, x0, y0, R["cedar"][6])          # #e6c898 sunlit top-left wood end-grain
    set_px(arr, x0 + 1, y0, R["cedar"][4])      # #b88e5c warm cedar top
    set_px(arr, x0, y0 + 1, R["steel"][4])      # #848a92 hammered iron nail pin
    set_px(arr, x0 + 1, y0 + 1, R["wood"][2])   # #4a2e2c shaded post corner


def _paint_horiz_cross_brace(
    arr: np.ndarray,
    bx: int,
    R: Mapping[str, list[RGBA]],
) -> None:
    """Paint a 2px mortised timber cross-brace spanning y=3..11 over a horizontal water channel."""
    cd_3 = R["cedar"][3]
    cd_4 = R["cedar"][4]
    cd_5 = R["cedar"][5]
    wd_2 = R["wood"][2]
    st_1 = R["steel"][1]
    st_4 = R["steel"][4]
    tl_0 = R["teal"][0]
    gl_2 = R["glass"][2]

    # Mortised ends into north (y=3..4) and south (y=11) plank tops with iron nail heads
    set_px(arr, bx, 3, st_4);     set_px(arr, bx + 1, 3, cd_3)
    set_px(arr, bx, 4, cd_5);     set_px(arr, bx + 1, 4, wd_2)
    for y in range(5, 11):
        set_px(arr, bx, y, cd_5 if y in (6, 7, 8) else cd_4)
        set_px(arr, bx + 1, y, cd_3 if y in (6, 7, 8) else wd_2)
        # Cast 1px dark water shadow immediately east of the overhead timber brace!
        if bx + 2 < T:
            set_px(arr, bx + 2, y, tl_0 if y <= 7 else gl_2)
    set_px(arr, bx, 11, st_4);    set_px(arr, bx + 1, 11, cd_3)
    set_px(arr, bx, 12, wd_2);    set_px(arr, bx + 1, 12, st_1)


def _paint_vert_cross_brace(
    arr: np.ndarray,
    by: int,
    R: Mapping[str, list[RGBA]],
) -> None:
    """Paint a 2px mortised timber cross-brace spanning x=3..11 over a vertical water channel."""
    cd_3 = R["cedar"][3]
    cd_4 = R["cedar"][4]
    cd_5 = R["cedar"][5]
    wd_2 = R["wood"][2]
    st_1 = R["steel"][1]
    st_4 = R["steel"][4]
    tl_0 = R["teal"][0]
    gl_2 = R["glass"][2]

    set_px(arr, 3, by, st_4);     set_px(arr, 3, by + 1, cd_3)
    set_px(arr, 4, by, cd_5);     set_px(arr, 4, by + 1, wd_2)
    for x in range(5, 11):
        set_px(arr, x, by, cd_5 if x in (6, 7, 8) else cd_4)
        set_px(arr, x, by + 1, cd_3 if x in (6, 7, 8) else wd_2)
        # Cast 1px dark water shadow immediately south of the overhead timber brace!
        if by + 2 < T:
            set_px(arr, x, by + 2, tl_0 if x <= 7 else gl_2)
    set_px(arr, 11, by, st_4);    set_px(arr, 11, by + 1, cd_3)
    set_px(arr, 12, by, wd_2);    set_px(arr, 12, by + 1, st_1)


def build_wood_flume(mask: int, R: Mapping[str, list[RGBA]]) -> Image.Image:
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)
    is_corner = (e != w) and (n != s)

    dw_1 = R["darkwood"][1]
    dw_3 = R["darkwood"][3]
    wd_0 = R["wood"][0]
    wd_2 = R["wood"][2]
    cd_2 = R["cedar"][2]
    cd_4 = R["cedar"][4]
    tl_0 = R["teal"][0]
    tl_2 = R["teal"][2]
    tl_3 = R["teal"][3]
    gl_2 = R["glass"][2]
    gl_3 = R["glass"][3]
    gl_4 = R["glass"][4]
    gl_5 = R["glass"][5]
    gl_6 = R["glass"][6]

    # 1. Outer arm strips (0..1 and 14..15)
    if n:
        for y in (0, 1):
            for x in range(2, 5):
                set_px(arr, x, y, _flume_vert_wall_col(y, "west", x, R))
            for x in range(5, 11):
                set_px(arr, x, y, _flume_vert_water_px(x, y, R))
            for x in range(11, 14):
                set_px(arr, x, y, _flume_vert_wall_col(y, "east", x, R))
    if s:
        for y in (14, 15):
            for x in range(2, 5):
                set_px(arr, x, y, _flume_vert_wall_col(y, "west", x, R))
            for x in range(5, 11):
                set_px(arr, x, y, _flume_vert_water_px(x, y, R))
            for x in range(11, 14):
                set_px(arr, x, y, _flume_vert_wall_col(y, "east", x, R))
    if w:
        for x in (0, 1):
            for y in range(2, 5):
                set_px(arr, x, y, _flume_horiz_wall_col(x, "north", y, R))
            for y in range(5, 11):
                set_px(arr, x, y, _flume_horiz_water_px(x, y, R))
            for y in range(11, 14):
                set_px(arr, x, y, _flume_horiz_wall_col(x, "south", y, R))
    if e:
        for x in (14, 15):
            for y in range(2, 5):
                set_px(arr, x, y, _flume_horiz_wall_col(x, "north", y, R))
            for y in range(5, 11):
                set_px(arr, x, y, _flume_horiz_water_px(x, y, R))
            for y in range(11, 14):
                set_px(arr, x, y, _flume_horiz_wall_col(x, "south", y, R))

    # 2. Inner throats / closed cedar sluice boards around [5..10]x[5..10]
    for y in range(2, 5):
        for x in range(5, 11):
            col = _flume_vert_water_px(x, y, R) if n else _flume_horiz_wall_col(x, "north", y, R)
            set_px(arr, x, y, col)
    for y in range(11, 14):
        for x in range(5, 11):
            col = _flume_vert_water_px(x, y, R) if s else _flume_horiz_wall_col(x, "south", y, R)
            set_px(arr, x, y, col)
    for x in range(2, 5):
        for y in range(5, 11):
            col = _flume_horiz_water_px(x, y, R) if w else _flume_vert_wall_col(y, "west", x, R)
            set_px(arr, x, y, col)
    for x in range(11, 14):
        for y in range(5, 11):
            col = _flume_horiz_water_px(x, y, R) if e else _flume_vert_wall_col(y, "east", x, R)
            set_px(arr, x, y, col)

    # 3. Four 3x3 wall-corner shoulders with handcrafted mortised square corner posts!
    # NW (2..4, 2..4)
    if n and not w:
        for y in range(2, 5):
            for x in range(2, 5):
                set_px(arr, x, y, _flume_vert_wall_col(y, "west", x, R))
    elif w and not n:
        for y in range(2, 5):
            for x in range(2, 5):
                set_px(arr, x, y, _flume_horiz_wall_col(x, "north", y, R))
    elif n and w:
        set_px(arr, 2, 2, wd_0)
        set_px(arr, 3, 2, cd_4); set_px(arr, 4, 2, dw_3)
        set_px(arr, 2, 3, cd_4); set_px(arr, 2, 4, dw_3)
        _paint_mortise_post_2x2(arr, 3, 3, R)
    else:  # not n and not w (convex NW corner post)
        set_px(arr, 2, 2, None)
        set_px(arr, 3, 2, wd_0); set_px(arr, 4, 2, wd_0)
        set_px(arr, 2, 3, wd_0); set_px(arr, 2, 4, wd_0)
        _paint_mortise_post_2x2(arr, 3, 3, R)

    # NE (11..13, 2..4)
    if n and not e:
        for y in range(2, 5):
            for x in range(11, 14):
                set_px(arr, x, y, _flume_vert_wall_col(y, "east", x, R))
    elif e and not n:
        for y in range(2, 5):
            for x in range(11, 14):
                set_px(arr, x, y, _flume_horiz_wall_col(x, "north", y, R))
    elif n and e:
        set_px(arr, 13, 2, dw_1)
        set_px(arr, 11, 2, cd_4); set_px(arr, 12, 2, cd_2)
        set_px(arr, 13, 3, cd_4); set_px(arr, 13, 4, dw_3)
        _paint_mortise_post_2x2(arr, 11, 3, R)
    else:  # not n and not e (convex NE corner post)
        set_px(arr, 13, 2, None)
        set_px(arr, 11, 2, wd_0); set_px(arr, 12, 2, wd_0)
        set_px(arr, 13, 3, dw_1); set_px(arr, 13, 4, dw_1)
        _paint_mortise_post_2x2(arr, 11, 3, R)

    # SW (2..4, 11..13)
    if s and not w:
        for y in range(11, 14):
            for x in range(2, 5):
                set_px(arr, x, y, _flume_vert_wall_col(y, "west", x, R))
    elif w and not s:
        for y in range(11, 14):
            for x in range(2, 5):
                set_px(arr, x, y, _flume_horiz_wall_col(x, "south", y, R))
    elif s and w:
        set_px(arr, 2, 13, dw_1)
        set_px(arr, 2, 11, cd_4); set_px(arr, 2, 12, cd_2)
        set_px(arr, 3, 13, cd_4); set_px(arr, 4, 13, dw_3)
        _paint_mortise_post_2x2(arr, 3, 11, R)
    else:  # not s and not w (convex SW corner post)
        set_px(arr, 2, 13, None)
        set_px(arr, 2, 11, wd_0); set_px(arr, 2, 12, wd_0)
        set_px(arr, 3, 13, dw_1); set_px(arr, 4, 13, dw_1)
        _paint_mortise_post_2x2(arr, 3, 11, R)

    # SE (11..13, 11..13)
    if s and not e:
        for y in range(11, 14):
            for x in range(11, 14):
                set_px(arr, x, y, _flume_vert_wall_col(y, "east", x, R))
    elif e and not s:
        for y in range(11, 14):
            for x in range(11, 14):
                set_px(arr, x, y, _flume_horiz_wall_col(x, "south", y, R))
    elif s and e:
        set_px(arr, 13, 13, dw_1)
        set_px(arr, 11, 13, cd_4); set_px(arr, 12, 13, cd_2)
        set_px(arr, 13, 11, cd_4); set_px(arr, 13, 12, cd_2)
        _paint_mortise_post_2x2(arr, 11, 11, R)
    else:  # not s and not e (convex SE corner post)
        set_px(arr, 13, 13, None)
        set_px(arr, 11, 13, dw_1); set_px(arr, 12, 13, dw_1)
        set_px(arr, 13, 11, dw_1); set_px(arr, 13, 12, dw_1)
        _paint_mortise_post_2x2(arr, 11, 11, R)

    # 4. Central 6x6 Water Channel [5..10] x [5..10] & Overhead Timber Cross-Braces
    if mask == 0:
        # Handcrafted square wooden spring cistern box with clear shimmering water & center shimmer
        for y in range(5, 11):
            for x in range(5, 11):
                set_px(arr, x, y, _flume_horiz_water_px(x, y, R))
        for i in range(5, 11):
            set_px(arr, 5, i, tl_0 if i < 9 else gl_2)
        set_px(arr, 7, 7, gl_6); set_px(arr, 8, 7, gl_5)
        set_px(arr, 8, 9, gl_5); set_px(arr, 9, 9, gl_4)
    elif mask == 10:
        # Straight horizontal aqueduct trough with overhead mortised timber cross-brace!
        for y in range(5, 11):
            for x in range(5, 11):
                set_px(arr, x, y, _flume_horiz_water_px(x, y, R))
        _paint_horiz_cross_brace(arr, 7, R)
    elif mask == 5:
        # Straight vertical aqueduct trough with overhead mortised timber cross-brace!
        for y in range(5, 11):
            for x in range(5, 11):
                set_px(arr, x, y, _flume_vert_water_px(x, y, R))
        _paint_vert_cross_brace(arr, 7, R)
    elif mask in (2, 8):
        for y in range(5, 11):
            for x in range(5, 11):
                set_px(arr, x, y, _flume_horiz_water_px(x, y, R))
        if mask == 2:  # opens East, closed West at x=4 -> wet shadow at x=5 + brace at x=10
            for y in range(5, 11):
                set_px(arr, 5, y, tl_0 if y <= 8 else gl_2)
            _paint_horiz_cross_brace(arr, 10, R)
        else:  # mask == 8: opens West, closed East -> brace at x=4
            _paint_horiz_cross_brace(arr, 4, R)
    elif mask in (1, 4):
        for y in range(5, 11):
            for x in range(5, 11):
                set_px(arr, x, y, _flume_vert_water_px(x, y, R))
        if mask == 4:  # opens South, closed North -> brace at y=10
            for x in range(5, 11):
                set_px(arr, x, 5, tl_0 if x <= 8 else gl_2)
            _paint_vert_cross_brace(arr, 10, R)
        else:  # mask == 1: opens North, closed South -> brace at y=4
            _paint_vert_cross_brace(arr, 4, R)
    elif is_corner:
        # Smooth curved water bend with 3/4 plank overhang shadow & swirling specular bend ripples!
        for y in range(5, 11):
            for x in range(5, 11):
                if mask == 6:  # E + S (closed N, W -> dark wet shadow along y=5 and x=5)
                    col = _flume_horiz_water_px(x, y, R) if x >= y else _flume_vert_water_px(x, y, R)
                    set_px(arr, x, y, col)
                elif mask == 12:  # S + W (closed N, E -> dark wet shadow along y=5)
                    col = _flume_horiz_water_px(x, y, R) if (x + y <= 15) else _flume_vert_water_px(x, y, R)
                    set_px(arr, x, y, col)
                elif mask == 3:  # N + E (closed S, W -> dark wet shadow along x=5)
                    col = _flume_vert_water_px(x, y, R) if (x + y <= 15) else _flume_horiz_water_px(x, y, R)
                    set_px(arr, x, y, col)
                else:  # mask == 9: N + W (closed S, E)
                    col = _flume_vert_water_px(x, y, R) if x >= y else _flume_horiz_water_px(x, y, R)
                    set_px(arr, x, y, col)

        # Crisp curved specular water current turning the 90-degree corner
        if mask == 6:  # E + S
            for i in range(5, 11):
                set_px(arr, i, 5, tl_0); set_px(arr, 5, i, tl_0)
            set_px(arr, 9, 7, gl_5); set_px(arr, 8, 7, gl_6); set_px(arr, 7, 8, gl_6); set_px(arr, 7, 9, gl_5)
            set_px(arr, 9, 9, gl_4); set_px(arr, 10, 9, tl_3)
        elif mask == 12:  # S + W
            for i in range(5, 11):
                set_px(arr, i, 5, tl_0); set_px(arr, 10, i, tl_3 if i >= 7 else gl_3)
            set_px(arr, 6, 7, gl_5); set_px(arr, 7, 7, gl_6); set_px(arr, 8, 8, gl_6); set_px(arr, 8, 9, gl_5)
        elif mask == 3:  # N + E
            for i in range(5, 11):
                set_px(arr, 5, i, tl_0); set_px(arr, i, 10, tl_3 if i >= 7 else gl_3)
            set_px(arr, 7, 6, gl_5); set_px(arr, 7, 7, gl_6); set_px(arr, 8, 8, gl_6); set_px(arr, 9, 8, gl_5)
        else:  # mask == 9: N + W
            set_px(arr, 5, 5, tl_0)
            set_px(arr, 8, 6, gl_5); set_px(arr, 8, 7, gl_6); set_px(arr, 7, 8, gl_6); set_px(arr, 6, 8, gl_5)
            set_px(arr, 9, 9, gl_4); set_px(arr, 10, 10, tl_3)
    else:
        # T-junctions (deg == 3) & 4-Way Cross (m_15): Open Sluice Confluence Basin!
        for y in range(5, 11):
            for x in range(5, 11):
                base = gl_3 if (x + y) % 2 == 0 else tl_2
                if x >= 9 or y >= 9:
                    base = tl_3 if (x + y) % 2 == 0 else gl_4
                set_px(arr, x, y, base)
        # 3/4 wet plank shadow along closed north or west walls
        if not n:
            for x in range(5, 11):
                set_px(arr, x, 5, tl_0 if x < 9 else gl_2)
        else:
            set_px(arr, 5, 5, tl_0)
        if not w:
            for y in range(5, 11):
                set_px(arr, 5, y, tl_0 if y < 9 else gl_2)
        else:
            set_px(arr, 5, 5, tl_0)
        # Lively swirling confluence ripples where streams merge in the junction
        set_px(arr, 7, 6, gl_5); set_px(arr, 8, 6, gl_4)
        set_px(arr, 6, 7, gl_4); set_px(arr, 7, 7, gl_6); set_px(arr, 8, 7, gl_5)
        set_px(arr, 7, 8, gl_4); set_px(arr, 8, 8, gl_5); set_px(arr, 9, 8, gl_6)
        set_px(arr, 8, 9, gl_4)

    return Image.fromarray(arr, "RGBA")


def build_tile(slug: str, mask: int, R: Mapping[str, list[RGBA]]) -> Image.Image:
    if slug == "drain-grate":
        return build_drain_grate(mask, R)
    if slug == "cyber-conduit":
        return build_cyber_conduit(mask, R)
    if slug == "wood-flume":
        return build_wood_flume(mask, R)
    raise ValueError(f"Unknown slug: {slug!r}")


def verify_cardinal_seams(slug: str, tiles: Mapping[int, Image.Image]) -> list[str]:
    """Assert every connected cardinal tile edge has invariant opaque footprint & wall alignment."""
    errs: list[str] = []
    arrs = {m: np.asarray(im) for m, im in tiles.items()}

    n_rows = [arrs[m][0, :, :] for m in range(16) if (m & 1)]
    s_rows = [arrs[m][15, :, :] for m in range(16) if (m & 4)]
    w_cols = [arrs[m][:, 0, :] for m in range(16) if (m & 8)]
    e_cols = [arrs[m][:, 15, :] for m in range(16) if (m & 2)]

    for idx, row in enumerate(n_rows[1:], 1):
        if not np.array_equal(n_rows[0], row):
            errs.append(f"{slug}: North edge y=0 mismatch across N-connected masks (idx={idx})")
            break
    for idx, row in enumerate(s_rows[1:], 1):
        if not np.array_equal(s_rows[0], row):
            errs.append(f"{slug}: South edge y=15 mismatch across S-connected masks (idx={idx})")
            break
    for idx, col in enumerate(w_cols[1:], 1):
        if not np.array_equal(w_cols[0], col):
            errs.append(f"{slug}: West edge x=0 mismatch across W-connected masks (idx={idx})")
            break
    for idx, col in enumerate(e_cols[1:], 1):
        if not np.array_equal(e_cols[0], col):
            errs.append(f"{slug}: East edge x=15 mismatch across E-connected masks (idx={idx})")
            break

    # Alpha profile between N(y=0) and S(y=15) must match 100%, and W(x=0) and E(x=15) must match 100%
    if not np.array_equal(n_rows[0][:, 3], s_rows[0][:, 3]):
        errs.append(f"{slug}: N(y=0) vs S(y=15) alpha footprint mismatch")
    if not np.array_equal(w_cols[0][:, 3], e_cols[0][:, 3]):
        errs.append(f"{slug}: W(x=0) vs E(x=15) alpha footprint mismatch")
    return errs


def main() -> int:
    R = load_ramps()
    allowed = load_palette(PALETTE_PATH)
    VQA_OUT_DIR.mkdir(parents=True, exist_ok=True)
    charset_path = REPO_ROOT / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
    charset_arg = charset_path if charset_path.is_file() else None

    total_pass = 0
    total_count = 0
    failures: list[str] = []

    print("=== Pack D Batch 2 — 16-Mask Drain, Cyber Conduit & Flume Autotiles (Carbon Medium) ===")
    for slug in SLUGS:
        slug_dir = PACK_D_DIR / slug
        slug_dir.mkdir(parents=True, exist_ok=True)
        slug_colors: set[tuple[int, int, int]] = set()
        tile_min_c, tile_max_c = 999, 0
        slug_pass = 0
        tiles: dict[int, Image.Image] = {}

        for m in range(16):
            out_png = slug_dir / f"m_{m:02d}.png"
            im = build_tile(slug, m, R)
            im.save(out_png)
            tiles[m] = im

            rep = verify_sprite(out_png, allowed, forbid_pure_black=True)
            total_count += 1
            if (
                rep.ok
                and rep.palette_violations == 0
                and rep.alpha_violations == 0
                and rep.pure_black_pixels == 0
            ):
                total_pass += 1
                slug_pass += 1
            else:
                failures.append(
                    f"{slug}/{out_png.name}: pv={rep.palette_violations} "
                    f"av={rep.alpha_violations} black={rep.pure_black_pixels} errs={rep.errors}"
                )

            rgba = np.asarray(im)
            opaque_rgb = rgba[rgba[:, :, 3] == 255][:, :3]
            uniq = {tuple(int(v) for v in row) for row in opaque_rgb}
            slug_colors.update(uniq)
            tile_min_c = min(tile_min_c, len(uniq))
            tile_max_c = max(tile_max_c, len(uniq))

        seam_errs = verify_cardinal_seams(slug, tiles)
        failures.extend(seam_errs)

        sheet_path = VQA_OUT_DIR / f"{slug}_sheet.png"
        render_terrain_qa_sheet(
            slug_dir,
            sheet_path,
            topology="16-mask",
            charset_png=charset_arg,
        )
        print(
            f"  [{slug}] {slug_pass}/16 PASS (pv=0 av=0 black=0 seams={'OK' if not seam_errs else 'FAIL'}) | "
            f"unique_colors={len(slug_colors)} (per-tile {tile_min_c}..{tile_max_c}) | "
            f"sheet={sheet_path}"
        )

    print(f"TOTAL: {total_pass}/{total_count} PASS")
    if failures:
        for f in failures:
            print(f"  FAIL: {f}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
