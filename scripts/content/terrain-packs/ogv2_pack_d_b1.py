#!/usr/bin/env python3
"""1-Pass object-gen-v2 Carbon Medium remake for Pack D Batch 1 (3 Walkable 4-Way 16-Mask Railway Track Autotiles).

Targets (16x16 RGBA each, m_00..m_15, N=1 E=2 S=4 W=8, binary alpha 0|255,
100% locked to harness/object-gen-v2/palettes/fable-city.json, pv=0, av=0, black=0):
  1. rail-modern — Crisp modern railway & streetcar track (dark-oak creosote sleepers,
     crushed granite gravel scatter, steel tie-plates, gleaming specular twin rails,
     smooth curved 90-degree bends, clean T-switches & 4-way diamond crossing)
  2. rail-rusted — Abandoned weathered apocalypse/badlands railway (crooked/splintered
     sun-bleached gray-brown ties, oxidized rust-orange & pitted dark iron rails,
     sprouting moss/weed tufts, clean curved bends)
  3. rail-mine   — Dungeon/minecart heavy timber railway (chunky adzed cedar/oak
     crossbeams, bright hammered iron nail spikes, dark forged-iron rails with metallic
     sheen, dim cave stone-chip scatter, clean curved bends)

Overwrites:
  tiledata/modern-city/global2000/terrain_packs/pack_d_tracks/<slug>/m_00.png .. m_15.png
Renders 3x live autotile QA sheets via objectgen_v2.terrain_packs.render_terrain_qa_sheet(..., topology="16-mask") to:
  /home/main/.t3/userdata/providers/antigravity/1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/scratch/terrain_packs_vqa/carbon_pack_bcd/pack_d/<slug>_sheet.png
"""
from __future__ import annotations

import json
import math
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
SLUGS: tuple[str, ...] = ("rail-modern", "rail-rusted", "rail-mine")
RGBA = tuple[int, int, int, int]


def _hex_rgba(hex_str: str) -> RGBA:
    s = hex_str.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {name: [_hex_rgba(c) for c in cols] for name, cols in raw.items()}


def h2(x: int, y: int, seed: int = 0) -> int:
    """Deterministic non-periodic 2D pixel hash returning 0..255."""
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def set_px(arr: np.ndarray, x: int, y: int, col: RGBA) -> None:
    if 0 <= x < T and 0 <= y < T:
        arr[y, x] = col


# ---------------------------------------------------------------------------
# Base E+S (m=6) 90-degree curve pixel templates (centered around (15.5, 15.5))
# Symmetric under x <-> y, constant 4.0px gauge, zero '+' overhangs!
# ---------------------------------------------------------------------------

# Outer rail (radius ~ 10.5..11.5 around (15.5, 15.5))
ES_OUTER_HI: tuple[tuple[int, int], ...] = (
    (15, 4), (14, 4), (13, 4),
    (12, 5), (11, 5),
    (10, 6), (9, 6),
    (8, 7),
    (7, 8),
    (6, 9), (6, 10),
    (5, 11), (5, 12),
    (4, 13), (4, 14), (4, 15),
)
ES_OUTER_SH: tuple[tuple[int, int], ...] = (
    (15, 5), (14, 5), (13, 5),
    (12, 6), (11, 6),
    (10, 7), (9, 7),
    (8, 8),
    (7, 9), (7, 10),
    (6, 11), (6, 12),
    (5, 13), (5, 14), (5, 15),
)

# Inner rail (radius ~ 4.5..5.5 around (15.5, 15.5))
ES_INNER_HI: tuple[tuple[int, int], ...] = (
    (15, 10), (14, 10),
    (13, 11), (12, 11),
    (11, 12), (11, 13),
    (10, 14), (10, 15),
)
ES_INNER_SH: tuple[tuple[int, int], ...] = (
    (15, 11), (14, 11),
    (13, 12), (12, 12),
    (12, 13),
    (11, 14), (11, 15),
)


def _xform_pt(x: int, y: int, corner_mask: int) -> tuple[int, int]:
    """Transform an E+S (m=6) template coordinate into m=6, m=12(S+W), m=3(N+E), or m=9(W+N)."""
    if corner_mask == 6:   # E + S
        return (x, y)
    if corner_mask == 12:  # S + W
        return (15 - x, y)
    if corner_mask == 3:   # N + E
        return (x, 15 - y)
    if corner_mask == 9:   # W + N
        return (15 - x, 15 - y)
    raise ValueError(f"Not a corner mask: {corner_mask}")


def _corridor_mask(mask: int) -> np.ndarray:
    """Boolean 16x16 footprint where subtle roadbed gravel/chips/weeds may appear."""
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)
    cor = np.zeros((T, T), dtype=bool)

    if mask == 0:
        cor[2:14, 1:15] = True
        return cor

    if mask in (3, 6, 9, 12):
        cx = 15.5 if e else -0.5
        cy = 15.5 if s else -0.5
        for y in range(T):
            for x in range(T):
                r = math.hypot(x - cx, y - cy)
                if 2.3 <= r <= 13.7:
                    cor[y, x] = True
        return cor

    if mask in (1, 2, 4, 8):
        if e:
            cor[2:14, 2:16] = True
        elif w:
            cor[2:14, 0:14] = True
        elif s:
            cor[2:16, 2:14] = True
        elif n:
            cor[0:14, 2:14] = True
        return cor

    # Straight (5, 10), T-switches (7, 11, 13, 14), 4-way cross (15)
    if n and s:
        cor[0:16, 2:14] = True
    if e and w:
        cor[2:14, 0:16] = True
    if n and not s:
        cor[0:12, 2:14] = True
    if s and not n:
        cor[4:16, 2:14] = True
    if e and not w:
        cor[2:14, 4:16] = True
    if w and not e:
        cor[2:14, 0:12] = True
    return cor


# ---------------------------------------------------------------------------
# Layer 1: Subtle Gravel Ballast / Stone-Chip / Cinder & Moss Scatter
# ---------------------------------------------------------------------------

def _draw_ballast_scatter(
    arr: np.ndarray,
    slug: str,
    mask: int,
    cor: np.ndarray,
    R: Mapping[str, list[RGBA]],
) -> None:
    """Paint sparse 2-3px shaded pebbles/ballast flecks under rails & between ties (background stays alpha=0)."""
    seed_base = {"rail-modern": 101, "rail-rusted": 211, "rail-mine": 307}[slug] + mask * 17

    if slug == "rail-modern":
        c_hi = R["concrete"][3]   # #908a94 sunlit crushed granite
        c_mid = R["pavement"][3]  # #767084 mid granite ballast
        c_sh = R["pavement"][2]   # #5a546c shaded gravel
        c_dp = R["pavement"][1]   # #403a56 deep ballast pocket
        density = 62
    elif slug == "rail-rusted":
        c_hi = R["stone"][3]      # #928484 sun-bleached gravel chip
        c_mid = R["stone"][2]     # #6d6363 dusty cinder stone
        c_sh = R["soil"][2]       # #604034 weathered dirt clod
        c_dp = R["soil"][1]       # #44282a dark cinder shadow
        density = 52
    else:  # rail-mine
        c_hi = R["flagstone"][2]  # #605f52 cave slate chip highlight
        c_mid = R["tarmac"][3]    # #4c4a5a mid dungeon rubble
        c_sh = R["tarmac"][1]     # #3a3848 dark rock chip
        c_dp = R["kuro"][1]       # #201e30 deep slate crevice
        density = 56

    # Place small 2px shaded pebble pairs inside corridor so it never looks like 1px salt noise
    for y in range(T):
        for x in range(T):
            if not cor[y, x]:
                continue
            # Slightly higher ballast density directly along the track bed center than outer verge
            edge_near = (
                (x == 0 or not cor[y, x - 1])
                or (x == 15 or not cor[y, x + 1])
                or (y == 0 or not cor[y - 1, x])
                or (y == 15 or not cor[y + 1, x])
            )
            thresh = (density // 2) if edge_near else density
            hv = h2(x, y, seed_base)
            if hv < thresh:
                # 2px pebble cluster (sunlit NW + shaded E/S partner)
                if hv % 3 == 0:
                    set_px(arr, x, y, c_hi)
                    if x + 1 < T and cor[y, x + 1]:
                        set_px(arr, x + 1, y, c_sh)
                elif hv % 3 == 1:
                    set_px(arr, x, y, c_mid)
                    if y + 1 < T and cor[y + 1, x]:
                        set_px(arr, x, y + 1, c_dp)
                else:
                    set_px(arr, x, y, c_sh)


# ---------------------------------------------------------------------------
# Layer 2: Sleepers / Crossbeams (ID grid -> 3/4 Top-Left Bevel & Wood Grain)
# ---------------------------------------------------------------------------

def _add_rect_sleeper(grid: np.ndarray, sid: int, x0: int, y0: int, x1: int, y1: int) -> None:
    """Fill [x0..x1) x [y0..y1) with sleeper ID `sid`."""
    xa, xb = max(0, x0), min(T, x1)
    ya, yb = max(0, y0), min(T, y1)
    if xa < xb and ya < yb:
        grid[ya:yb, xa:xb] = sid


def _build_es_radial_sleepers(slug: str) -> np.ndarray:
    """Build 16x16 sleeper ID grid (>0) for E+S (m=6) curve centered at (15.5, 15.5)."""
    grid = np.zeros((T, T), dtype=np.int32)
    cx, cy = 15.5, 15.5

    if slug == "rail-mine":
        # 3 chunky adzed radial timber beams (~2.6px tangential width) matching 3-beam mine cadence
        # Angles in degrees from North-of-center (dx=15.5-x, dy=15.5-y; 0 deg = East seam, 90 deg = South seam)
        specs = [
            (1, 15.0, 1.32, 2.7, 13.5),
            (2, 45.0, 1.38, 2.8, 13.5),
            (3, 75.0, 1.32, 2.7, 13.5),
        ]
    else:
        # 4 sawn/weathered radial sleepers (~2.0px tangential width) at 13, 34, 56, 77 deg
        specs = [
            (1, 12.5, 0.98, 2.7, 13.4),
            (2, 34.0, 1.02, 2.8, 13.4),
            (3, 56.0, 1.02, 2.8, 13.4),
            (4, 77.5, 0.98, 2.7, 13.4),
        ]

    for sid, deg, half_w, r_min, r_max in specs:
        rad = math.radians(deg)
        # Unit radial direction from (15.5, 15.5) into NW quadrant: (-sin(rad), -cos(rad))
        ux, uy = -math.sin(rad), -math.cos(rad)
        # Perpendicular tangential unit vector:
        tx, ty = -uy, ux
        r_lo, r_hi = r_min, r_max
        if slug == "rail-rusted":
            # Subtle crooked length variation on weathered curve ties
            if sid == 2:
                r_hi -= 0.7
            elif sid == 3:
                r_lo += 0.5
        for y in range(T):
            for x in range(T):
                dx = (x + 0.5) - cx
                dy = (y + 0.5) - cy
                proj_r = dx * ux + dy * uy
                perp_d = abs(dx * tx + dy * ty)
                if r_lo <= proj_r <= r_hi and perp_d <= half_w:
                    grid[y, x] = sid
    return grid


def _build_sleeper_grid(slug: str, mask: int) -> np.ndarray:
    """Return 16x16 integer grid where >0 identifies distinct individual wooden sleepers."""
    grid = np.zeros((T, T), dtype=np.int32)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    # Straight sleeper intervals along 0..15:
    # modern / rusted: 4 ties of 2px width -> (1,3), (5,7), (9,11), (13,15)
    # mine: 3 chunky beams of 3px width -> (1,4), (6,9), (11,14)
    if slug == "rail-mine":
        spans = ((1, 4), (6, 9), (11, 14))
    else:
        spans = ((1, 3), (5, 7), (9, 11), (13, 15))

    def _tie_bounds(idx: int) -> tuple[int, int]:
        """Perpendicular sleeper span (default 2..14), crooked/staggered for rail-rusted."""
        if slug != "rail-rusted":
            return (2, 14)
        offsets = ((2, 13), (3, 14), (2, 14), (3, 13))
        return offsets[(idx + mask) % len(offsets)]

    # 1) Isolated single tile (m=0): standalone horizontal 3-sleeper track section
    if mask == 0:
        iso_spans = ((2, 5), (7, 10), (11, 14)) if slug == "rail-mine" else ((2, 4), (7, 9), (12, 14))
        for idx, (a, b) in enumerate(iso_spans, start=1):
            lo, hi = _tie_bounds(idx)
            _add_rect_sleeper(grid, idx, a, lo, b, hi)
        return grid

    # 2) 90-degree curved bends (m=3, 6, 9, 12): pure radial sleepers, ZERO '+' overhangs
    if mask in (3, 6, 9, 12):
        es_grid = _build_es_radial_sleepers(slug)
        for y in range(T):
            for x in range(T):
                sid = int(es_grid[y, x])
                if sid > 0:
                    tx, ty = _xform_pt(x, y, mask)
                    grid[ty, tx] = sid
        return grid

    # 3) End-caps (m=1, 2, 4, 8): sleepers only on active side up to end bumper
    if mask in (1, 2, 4, 8):
        sid = 1
        if e:  # enters from East (15), stops at x=3
            for idx, (a, b) in enumerate(spans):
                if a >= 5:
                    lo, hi = _tie_bounds(idx)
                    _add_rect_sleeper(grid, sid, a, lo, b, hi)
                    sid += 1
        elif w:  # enters from West (0), stops at x=12
            for idx, (a, b) in enumerate(spans):
                if b <= 11:
                    lo, hi = _tie_bounds(idx)
                    _add_rect_sleeper(grid, sid, a, lo, b, hi)
                    sid += 1
        elif s:  # enters from South (15), stops at y=3
            for idx, (a, b) in enumerate(spans):
                if a >= 5:
                    lo, hi = _tie_bounds(idx)
                    _add_rect_sleeper(grid, sid, lo, a, hi, b)
                    sid += 1
        elif n:  # enters from North (0), stops at y=12
            for idx, (a, b) in enumerate(spans):
                if b <= 11:
                    lo, hi = _tie_bounds(idx)
                    _add_rect_sleeper(grid, sid, lo, a, hi, b)
                    sid += 1
        return grid

    # 4) Straight horizontal (m=10) & straight vertical (m=5)
    if mask == 10:
        for idx, (a, b) in enumerate(spans, start=1):
            lo, hi = _tie_bounds(idx)
            _add_rect_sleeper(grid, idx, a, lo, b, hi)
            if slug == "rail-rusted" and idx == 2:
                # Crooked notched corner on weathered tie
                grid[lo, b - 1] = 0
                if hi < T:
                    grid[hi - 1, a] = 0
        return grid

    if mask == 5:
        for idx, (a, b) in enumerate(spans, start=1):
            lo, hi = _tie_bounds(idx)
            _add_rect_sleeper(grid, idx, lo, a, hi, b)
            if slug == "rail-rusted" and idx == 3:
                grid[b - 1, lo] = 0
                if hi < T:
                    grid[a, hi - 1] = 0
        return grid

    # 5) T-Switches (m=7, 11, 13, 14): full mainline headblock ties + clean branch tie, ZERO overhang on closed side
    if mask in (7, 13):  # N+S mainline, branch E (7) or W (13)
        sid = 1
        for idx, (a, b) in enumerate(spans):
            lo, hi = _tie_bounds(idx)
            # Extend middle switch headblock ties toward the open branch side
            if e and 4 <= a <= 11:
                hi = max(hi, 14)
            if w and 4 <= a <= 11:
                lo = min(lo, 2)
            _add_rect_sleeper(grid, sid, lo, a, hi, b)
            sid += 1
        # Add dedicated vertical branch sleeper near open East/West seam
        if e:
            _add_rect_sleeper(grid, sid, 13, 2, 15, 14)
        if w:
            _add_rect_sleeper(grid, sid, 1, 2, 3, 14)
        return grid

    if mask in (11, 14):  # E+W mainline, branch N (11) or S (14)
        sid = 1
        for idx, (a, b) in enumerate(spans):
            lo, hi = _tie_bounds(idx)
            if s and 4 <= a <= 11:
                hi = max(hi, 14)
            if n and 4 <= a <= 11:
                lo = min(lo, 2)
            _add_rect_sleeper(grid, sid, a, lo, b, hi)
            sid += 1
        if s:
            _add_rect_sleeper(grid, sid, 2, 13, 14, 15)
        if n:
            _add_rect_sleeper(grid, sid, 2, 1, 14, 3)
        return grid

    # 6) 4-Way Diamond Crossing (m=15): timber crossing crib + 4 outer approach ties
    _add_rect_sleeper(grid, 1, 2, 1, 14, 3)    # North approach tie
    _add_rect_sleeper(grid, 2, 2, 13, 14, 15)  # South approach tie
    _add_rect_sleeper(grid, 3, 1, 2, 3, 14)    # West approach tie
    _add_rect_sleeper(grid, 4, 13, 2, 15, 14)  # East approach tie
    # Inner heavy crossing frame beams under the 4 diamond frogs
    _add_rect_sleeper(grid, 5, 3, 4, 13, 6)
    _add_rect_sleeper(grid, 6, 3, 10, 13, 12)
    _add_rect_sleeper(grid, 7, 4, 3, 6, 13)
    _add_rect_sleeper(grid, 8, 10, 3, 12, 13)
    return grid


def _shade_sleepers(
    arr: np.ndarray,
    sgrid: np.ndarray,
    cor: np.ndarray,
    slug: str,
    mask: int,
    R: Mapping[str, list[RGBA]],
) -> None:
    """Render 3/4 top-left beveled sleepers with wood grain and 1px grounded SE drop shadow."""
    if slug == "rail-modern":
        c_lip = R["darkwood"][1]    # #22141c deep creosote shadow lip
        c_sh = R["darkwood"][3]     # #462a28 dark tarred oak
        c_mid = R["darkwood"][4]    # #5c3a30 mid creosote oak
        c_hi = R["darkwood"][5]     # #744e3c sunlit top-left oak bevel
        c_grain = R["wood"][4]      # #7e5536 warm oak grain streak
    elif slug == "rail-rusted":
        c_lip = R["wood"][1]        # #33202a deep rotten split / under-tie shadow
        c_sh = R["soil"][2]         # #604034 weathered brown tie shade
        c_mid = R["cream"][1]       # #857466 sun-bleached grey-taupe driftwood
        c_hi = R["stone"][4]        # #aa9a94 dry bleached splinter highlight
        c_grain = R["soil"][1]      # #44282a dark split wood crack
    else:  # rail-mine
        c_lip = R["wood"][0]        # #1e1420 deep timber shadow lip
        c_sh = R["wood"][2]         # #4a2e2c dark hewn oak side
        c_mid = R["cedar"][2]       # #7a543e warm adzed cedar body
        c_hi = R["cedar"][3]        # #9a7048 sunlit hand-hewn timber top
        c_grain = R["cedar"][4]     # #b88e5c crisp top-left adzed bevel highlight

    # First pass: 1px grounded drop shadow at (x+1, y+1) or (x, y+1)/(x+1, y) behind sleepers
    for y in range(T):
        for x in range(T):
            sid = int(sgrid[y, x])
            if sid <= 0:
                continue
            for dx, dy in ((1, 0), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < T and 0 <= ny < T and sgrid[ny, nx] == 0 and cor[ny, nx]:
                    set_px(arr, nx, ny, c_lip)

    # Second pass: shade each sleeper pixel by its own sleeper ID boundary (consistent NW light)
    for y in range(T):
        for x in range(T):
            sid = int(sgrid[y, x])
            if sid <= 0:
                continue
            up_same = y > 0 and sgrid[y - 1, x] == sid
            lf_same = x > 0 and sgrid[y, x - 1] == sid
            dn_same = y + 1 < T and sgrid[y + 1, x] == sid
            rt_same = x + 1 < T and sgrid[y, x + 1] == sid

            hv = h2(x, y, 409 + mask * 13)
            if (not up_same or not lf_same) and (dn_same or rt_same):
                # Top-left sunlit bevel of the sleeper
                if slug == "rail-mine" and not up_same and not lf_same:
                    col = c_grain
                elif slug == "rail-modern" and hv < 70:
                    col = c_grain
                elif slug == "rail-rusted" and hv < 55:
                    col = c_mid  # weathered uneven bevel
                else:
                    col = c_hi
            elif not dn_same and not rt_same:
                col = c_sh
            elif not dn_same or not rt_same:
                if slug == "rail-rusted" and hv < 50:
                    col = c_grain  # dark wood split crack
                else:
                    col = c_sh if hv < 150 else c_mid
            else:
                # Interior of 3px chunky timber beam (rail-mine)
                if slug == "rail-mine":
                    col = c_hi if hv < 95 else c_mid
                elif slug == "rail-rusted" and hv < 60:
                    col = c_grain
                else:
                    col = c_mid
            set_px(arr, x, y, col)


# ---------------------------------------------------------------------------
# Layer 3 & 4: Twin Steel / Rusted / Forged-Iron Rails, Tie-Plates & Spikes
# ---------------------------------------------------------------------------

def _build_rail_layers(mask: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (rail_hi, rail_sh, guide_accents) boolean 16x16 masks for mask 0..15.

    Guarantees:
      - Exact seam match at N (y=0: x=4 hi, x=5 sh; x=10 hi, x=11 sh),
        S (y=15: x=4 hi, x=5 sh; x=10 hi, x=11 sh),
        W (x=0: y=4 hi, y=5 sh; y=10 hi, y=11 sh),
        E (x=15: y=4 hi, y=5 sh; y=10 hi, y=11 sh).
      - Smooth circular 90-degree bends on m=3, 6, 9, 12 with ZERO '+' overhangs.
      - Clean T-switches on m=7, 11, 13, 14 with ZERO rail protrusion on the closed side.
    """
    hi = np.zeros((T, T), dtype=bool)
    sh = np.zeros((T, T), dtype=bool)
    gd = np.zeros((T, T), dtype=bool)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    def _add_h_rail(x0: int, x1: int) -> None:
        hi[4, x0:x1] = True
        sh[5, x0:x1] = True
        hi[10, x0:x1] = True
        sh[11, x0:x1] = True

    def _add_v_rail(y0: int, y1: int) -> None:
        hi[y0:y1, 4] = True
        sh[y0:y1, 5] = True
        hi[y0:y1, 10] = True
        sh[y0:y1, 11] = True

    # Isolated tile (m=0)
    if mask == 0:
        _add_h_rail(1, 15)
        return hi, sh, gd

    # Straight horizontal / vertical
    if mask == 10:
        _add_h_rail(0, 16)
        return hi, sh, gd
    if mask == 5:
        _add_v_rail(0, 16)
        return hi, sh, gd

    # End-caps (m=1, 2, 4, 8)
    if mask in (1, 2, 4, 8):
        if e:
            _add_h_rail(3, 16)
        elif w:
            _add_h_rail(0, 13)
        elif s:
            _add_v_rail(3, 16)
        elif n:
            _add_v_rail(0, 13)
        return hi, sh, gd

    # Smooth 90-degree curved bends (m=3, 6, 9, 12)
    if mask == 6:  # E + S: outer_hi & inner_hi face NW directly toward top-left light
        for x, y in ES_OUTER_HI + ES_INNER_HI:
            hi[y, x] = True
        for x, y in ES_OUTER_SH + ES_INNER_SH:
            sh[y, x] = True
        return hi, sh, gd

    if mask == 9:  # W + N: transformed ES_*_SH lies on the NW sunlit side, ES_*_HI on SE shaded side
        for x, y in ES_OUTER_SH + ES_INNER_SH:
            tx, ty = _xform_pt(x, y, 9)
            hi[ty, tx] = True
        for x, y in ES_OUTER_HI + ES_INNER_HI:
            tx, ty = _xform_pt(x, y, 9)
            sh[ty, tx] = True
        return hi, sh, gd

    if mask == 12:  # S + W: near W seam (y < 15-x) *_HI is North (bright); near S seam (y > 15-x) *_SH is West (bright)
        for x, y in ES_OUTER_HI + ES_INNER_HI:
            tx, ty = _xform_pt(x, y, 12)
            if ty <= (15 - tx):
                hi[ty, tx] = True
            else:
                sh[ty, tx] = True
        for x, y in ES_OUTER_SH + ES_INNER_SH:
            tx, ty = _xform_pt(x, y, 12)
            if ty < (15 - tx):
                sh[ty, tx] = True
            else:
                hi[ty, tx] = True
        return hi, sh, gd

    if mask == 3:  # N + E: near N seam (x < 15-y) *_HI is West (bright); near E seam (x > 15-y) *_SH is North (bright)
        for x, y in ES_OUTER_HI + ES_INNER_HI:
            tx, ty = _xform_pt(x, y, 3)
            if tx <= (15 - ty):
                hi[ty, tx] = True
            else:
                sh[ty, tx] = True
        for x, y in ES_OUTER_SH + ES_INNER_SH:
            tx, ty = _xform_pt(x, y, 3)
            if tx < (15 - ty):
                sh[ty, tx] = True
            else:
                hi[ty, tx] = True
        return hi, sh, gd

    # T-Switches (m=7, 11, 13, 14): zero rail overhang on closed side + curved switch frog guide blade
    if mask == 7:  # N + E + S (closed W)
        _add_v_rail(0, 16)
        _add_h_rail(5, 16)
        # Clean vertical West rail continuous at x=4..5
        hi[0:16, 4] = True
        sh[4, 5] = False
        hi[4, 5] = True
        sh[10, 5] = False
        hi[10, 5] = True
        for gx, gy in ((7, 6), (8, 7), (8, 8), (7, 9)):
            gd[gy, gx] = True
        return hi, sh, gd

    if mask == 13:  # N + S + W (closed E)
        _add_v_rail(0, 16)
        _add_h_rail(0, 11)
        sh[0:16, 11] = True
        for gx, gy in ((8, 6), (7, 7), (7, 8), (8, 9)):
            gd[gy, gx] = True
        return hi, sh, gd

    if mask == 14:  # E + S + W (closed N)
        _add_h_rail(0, 16)
        _add_v_rail(5, 16)
        hi[4, 0:16] = True
        sh[5, 4] = False
        hi[5, 4] = True
        sh[5, 10] = False
        hi[5, 10] = True
        for gx, gy in ((6, 7), (7, 8), (8, 8), (9, 7)):
            gd[gy, gx] = True
        return hi, sh, gd

    if mask == 11:  # N + E + W (closed S)
        _add_h_rail(0, 16)
        _add_v_rail(0, 11)
        sh[11, 0:16] = True
        for gx, gy in ((6, 8), (7, 7), (8, 7), (9, 8)):
            gd[gy, gx] = True
        return hi, sh, gd

    # 4-Way Diamond Crossing (m=15)
    _add_h_rail(0, 16)
    _add_v_rail(0, 16)
    # Crisp cast-steel diamond frogs at the 4 rail intersections
    for fx, fy in ((4, 4), (10, 4), (4, 10), (10, 10)):
        hi[fy, fx] = True
        sh[fy, fx] = False
        hi[fy, fx + 1] = True
        sh[fy, fx + 1] = False
        hi[fy + 1, fx] = True
        sh[fy + 1, fx] = False
        sh[fy + 1, fx + 1] = True
        hi[fy + 1, fx + 1] = False
    for gx, gy in ((6, 6), (9, 6), (6, 9), (9, 9)):
        gd[gy, gx] = True
    return hi, sh, gd


def _paint_fasteners_and_rails(
    arr: np.ndarray,
    sgrid: np.ndarray,
    cor: np.ndarray,
    hi: np.ndarray,
    sh: np.ndarray,
    gd: np.ndarray,
    slug: str,
    mask: int,
    R: Mapping[str, list[RGBA]],
) -> None:
    """Stamp tie-plates / iron spikes on sleepers adjacent to rails, under-rail drop-shadow lip, and rails."""
    rail_any = hi | sh

    if slug == "rail-modern":
        c_under = R["steel"][0]     # #1c1c2c crisp under-rail contact shadow
        c_plate = R["steel"][1]     # #30303f cast steel tie-plate
        c_clip = R["steel"][3]      # #646874 Pandrol fastener clip & switch guide
        c_web = R["steel"][2]       # #484a58 shaded steel rail web
        c_crown = R["steel"][5]     # #a8aeb0 polished steel rail crown
        c_spec = R["steel"][6]      # #cdd2d0 bright top-left specular gleam
        c_mid = R["steel"][4]       # #848a92 brushed steel transition
    elif slug == "rail-rusted":
        c_under = R["brick"][0]     # #2e1830 deep pitted iron shadow lip
        c_plate = R["brick"][0]     # #2e1830 rusted spike base
        c_clip = R["aka"][3]        # #8e3c38 oxidized rust stain / frog guide
        c_web = R["brick"][2]       # #6b2c2b dark maroon-rust rail web
        c_crown = R["rooftile"][4]  # #c67832 sunlit rust-orange oxide
        c_spec = R["rooftile"][5]   # #e0a04c dry ochre rust highlight
        c_mid = R["brick"][4]       # #a8503e flaking red-ochre rust
    else:  # rail-mine
        c_under = R["kuro"][0]      # #14121f deep forged-iron under-shadow
        c_plate = R["kawara"][1]    # #2a2c4a wrought-iron bracket base
        c_clip = R["kawara"][6]     # #adb3ba bright hammered iron nail spike head!
        c_web = R["kawara"][1]      # #2a2c4a dark forged blue-iron web
        c_crown = R["kawara"][3]    # #51597c forged-iron rail crown
        c_spec = R["kawara"][5]     # #8a94a8 worn minecart-wheel metallic sheen
        c_mid = R["kawara"][2]      # #3b4263 cold dark wrought-iron mid

    # 1) Tie-plates / iron spikes on sleeper pixels directly bordering a rail
    for y in range(T):
        for x in range(T):
            if sgrid[y, x] <= 0 or rail_any[y, x]:
                continue
            adj_nw_rail = (x + 1 < T and rail_any[y, x + 1]) or (y + 1 < T and rail_any[y + 1, x])
            adj_se_rail = (x > 0 and rail_any[y, x - 1]) or (y > 0 and rail_any[y - 1, x])
            if not (adj_nw_rail or adj_se_rail):
                continue
            hv = h2(x, y, 613 + mask * 7)
            if slug == "rail-mine":
                # Chunky timber crossbeams get bright hammered square iron nail spikes on sunlit side
                if adj_nw_rail and hv < 175:
                    set_px(arr, x, y, c_clip)
                elif adj_se_rail:
                    set_px(arr, x, y, c_plate)
            elif slug == "rail-modern":
                set_px(arr, x, y, c_clip if (adj_nw_rail and hv < 130) else c_plate)
            else:  # rail-rusted
                if hv < 170:
                    set_px(arr, x, y, c_clip if adj_nw_rail else c_plate)

    # 2) 1px under-rail drop-shadow lip on the bottom/right (+y, +x) of shaded rail pixels
    for y in range(T):
        for x in range(T):
            if not sh[y, x]:
                continue
            for dx, dy in ((0, 1), (1, 0)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < T and 0 <= ny < T and not rail_any[ny, nx]:
                    if sgrid[ny, nx] > 0 or (cor[ny, nx] and h2(nx, ny, 733) < 120):
                        set_px(arr, nx, ny, c_under)

    # 3) Switch frog / diamond guard-rail accents
    guide_col = R["kawara"][3] if slug == "rail-mine" else c_clip
    for y in range(T):
        for x in range(T):
            if gd[y, x] and not rail_any[y, x]:
                set_px(arr, x, y, guide_col)

    # 4) Paint shaded rail web (sh) and gleaming sunlit rail crown (hi)
    for y in range(T):
        for x in range(T):
            if not rail_any[y, x]:
                continue
            hv = h2(x, y, 857 + mask * 11)
            if hi[y, x] and not sh[y, x]:
                if slug == "rail-modern":
                    # Gleaming steel crown with crisp top-left specular running strip
                    col = c_spec if hv < 165 else (c_crown if hv < 235 else c_mid)
                elif slug == "rail-rusted":
                    # Variegated flaking rust-orange + pitted dark oxide nicks
                    if hv < 85:
                        col = c_crown
                    elif hv < 175:
                        col = c_mid
                    elif hv < 215:
                        col = c_spec
                    else:
                        col = c_clip
                else:  # rail-mine
                    # Dark forged iron with subtle metallic minecart wheel polish
                    if hv < 95:
                        col = c_spec
                    elif hv < 215:
                        col = c_crown
                    else:
                        col = R["kawara"][6] if (mask in (3, 6, 9, 12, 15) and hv > 240) else c_mid
                set_px(arr, x, y, col)
            else:
                if slug == "rail-modern":
                    col = c_web if hv < 200 else c_plate
                elif slug == "rail-rusted":
                    col = c_web if hv < 185 else c_under
                else:
                    col = c_mid if hv < 110 else c_web
                set_px(arr, x, y, col)


# ---------------------------------------------------------------------------
# Layer 5: End-Cap Buffers / Broken Spurs & Rusted Moss/Weed Tufts
# ---------------------------------------------------------------------------

def _paint_endcap_and_details(
    arr: np.ndarray,
    cor: np.ndarray,
    hi: np.ndarray,
    sh: np.ndarray,
    slug: str,
    mask: int,
    R: Mapping[str, list[RGBA]],
) -> None:
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)
    rail_any = hi | sh

    # End-cap buffer beams / dismantled rail stubs on m=1, 2, 4, 8
    if mask in (1, 2, 4, 8):
        if slug == "rail-modern":
            # Crisp bolted steel-and-oak buffer beam + amber/red warning bumper pads
            bm_hi, bm_mid, bm_sh = R["steel"][5], R["steel"][3], R["steel"][1]
            wd_hi, wd_sh = R["darkwood"][5], R["darkwood"][2]
            warn = R["yellow"][3]  # #d4ac38 safety amber reflector
            if e:  # buffer at x=2..3, y=2..13
                for y in range(2, 14):
                    set_px(arr, 2, y, wd_hi if y < 13 else wd_sh)
                    set_px(arr, 3, y, bm_mid if y not in (4, 5, 10, 11) else bm_sh)
                for ry in (4, 10):
                    set_px(arr, 2, ry, bm_hi)
                    set_px(arr, 3, ry, warn)
                    set_px(arr, 3, ry + 1, bm_sh)
            elif w:  # buffer at x=12..13, y=2..13
                for y in range(2, 14):
                    set_px(arr, 12, y, bm_hi if y not in (4, 5, 10, 11) else bm_mid)
                    set_px(arr, 13, y, wd_sh)
                for ry in (4, 10):
                    set_px(arr, 12, ry, warn)
                    set_px(arr, 13, ry, bm_sh)
                    set_px(arr, 12, ry + 1, bm_sh)
            elif s:  # buffer at x=2..13, y=2..3
                for x in range(2, 14):
                    set_px(arr, x, 2, wd_hi if x < 13 else wd_sh)
                    set_px(arr, x, 3, bm_mid if x not in (4, 5, 10, 11) else bm_sh)
                for rx in (4, 10):
                    set_px(arr, rx, 2, bm_hi)
                    set_px(arr, rx, 3, warn)
                    set_px(arr, rx + 1, 3, bm_sh)
            elif n:  # buffer at x=2..13, y=12..13
                for x in range(2, 14):
                    set_px(arr, x, 12, bm_hi if x not in (4, 5, 10, 11) else bm_mid)
                    set_px(arr, x, 13, wd_sh)
                for rx in (4, 10):
                    set_px(arr, rx, 12, warn)
                    set_px(arr, rx, 13, bm_sh)
                    set_px(arr, rx + 1, 12, bm_sh)

        elif slug == "rail-mine":
            # Heavy minecart squared timber bumper block with iron straps & bright rivets
            tm_hi, tm_mid, tm_sh, tm_lip = R["cedar"][4], R["cedar"][3], R["wood"][2], R["wood"][0]
            ir_sh, ir_bolt = R["kawara"][2], R["kawara"][6]
            if e:
                for y in range(2, 14):
                    set_px(arr, 2, y, tm_hi if y == 2 else tm_mid)
                    set_px(arr, 3, y, tm_mid if y < 13 else tm_sh)
                    set_px(arr, 4, y, tm_sh if y < 13 else tm_lip)
                for ry in (4, 10):
                    set_px(arr, 2, ry, ir_bolt)
                    set_px(arr, 3, ry, ir_sh)
                    set_px(arr, 3, ry + 1, ir_sh)
            elif w:
                for y in range(2, 14):
                    set_px(arr, 11, y, tm_hi if y == 2 else tm_mid)
                    set_px(arr, 12, y, tm_mid if y < 13 else tm_sh)
                    set_px(arr, 13, y, tm_sh if y < 13 else tm_lip)
                for ry in (4, 10):
                    set_px(arr, 12, ry, ir_bolt)
                    set_px(arr, 13, ry, ir_sh)
                    set_px(arr, 12, ry + 1, ir_sh)
            elif s:
                for x in range(2, 14):
                    set_px(arr, x, 2, tm_hi if x == 2 else tm_mid)
                    set_px(arr, x, 3, tm_mid if x < 13 else tm_sh)
                    set_px(arr, x, 4, tm_sh if x < 13 else tm_lip)
                for rx in (4, 10):
                    set_px(arr, rx, 2, ir_bolt)
                    set_px(arr, rx, 3, ir_sh)
                    set_px(arr, rx + 1, 3, ir_sh)
            elif n:
                for x in range(2, 14):
                    set_px(arr, x, 11, tm_hi if x == 2 else tm_mid)
                    set_px(arr, x, 12, tm_mid if x < 13 else tm_sh)
                    set_px(arr, x, 13, tm_sh if x < 13 else tm_lip)
                for rx in (4, 10):
                    set_px(arr, rx, 12, ir_bolt)
                    set_px(arr, rx, 13, ir_sh)
                    set_px(arr, rx + 1, 12, ir_sh)

        else:  # rail-rusted: broken jagged rail tips + canted tie + weed clump
            rs_hi, rs_sh = R["rooftile"][4], R["brick"][2]
            wd_m, wd_s = R["cream"][1], R["soil"][2]
            if e:
                set_px(arr, 2, 4, rs_hi)  # uneven snapped top rail
                for y in range(3, 13):
                    set_px(arr, 3 + (y // 8), y, wd_m if y < 8 else wd_s)
                set_px(arr, 3, 11, rs_sh)
            elif w:
                set_px(arr, 13, 10, rs_hi)
                for y in range(3, 13):
                    set_px(arr, 12 - (y // 8), y, wd_m if y < 8 else wd_s)
                set_px(arr, 12, 5, rs_sh)
            elif s:
                set_px(arr, 10, 2, rs_hi)
                for x in range(3, 13):
                    set_px(arr, x, 3 + (x // 8), wd_m if x < 8 else wd_s)
                set_px(arr, 5, 3, rs_sh)
            elif n:
                set_px(arr, 4, 13, rs_hi)
                for x in range(3, 13):
                    set_px(arr, x, 12 - (x // 8), wd_m if x < 8 else wd_s)
                set_px(arr, 11, 12, rs_sh)

    # Sprouting moss & weed tufts between sleepers on rail-rusted (2-3px shaded clusters)
    if slug == "rail-rusted":
        m_dp = R["moss"][1]     # #3a4526 deep moss shadow
        m_md = R["moss"][2]     # #566432 olive weed base
        m_hi = R["moss"][3]     # #768644 sunlit dry weed
        f_hi = R["foliage"][4]  # #4b8c3c green sprout tip
        # Candidate tuft anchor coordinates inside track corridor
        anchors = (
            (3, 7), (7, 3), (8, 8), (12, 7),
            (7, 12), (4, 8), (11, 3), (3, 12),
        )
        placed = 0
        for idx, (ax, ay) in enumerate(anchors):
            if placed >= 3:
                break
            if not (0 <= ax < T and 0 <= ay < T and cor[ay, ax]):
                continue
            if rail_any[ay, ax]:
                continue
            if h2(ax, ay, 977 + mask * 29 + idx) > 155:
                continue
            set_px(arr, ax, ay, f_hi if idx % 2 == 0 else m_hi)
            if ax + 1 < T and cor[ay, ax + 1] and not hi[ay, ax + 1]:
                set_px(arr, ax + 1, ay, m_md)
            if ay + 1 < T and cor[ay + 1, ax] and not hi[ay + 1, ax]:
                set_px(arr, ax, ay + 1, m_dp)
            placed += 1


def build_track_tile(slug: str, mask: int, R: Mapping[str, list[RGBA]]) -> Image.Image:
    """Synthesize one 16x16 RGBA railway autotile piece for (slug, mask)."""
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    cor = _corridor_mask(mask)
    _draw_ballast_scatter(arr, slug, mask, cor, R)
    sgrid = _build_sleeper_grid(slug, mask)
    _shade_sleepers(arr, sgrid, cor, slug, mask, R)
    hi, sh, gd = _build_rail_layers(mask)
    _paint_fasteners_and_rails(arr, sgrid, cor, hi, sh, gd, slug, mask, R)
    _paint_endcap_and_details(arr, cor, hi, sh, slug, mask, R)
    return Image.fromarray(arr, "RGBA")


def main() -> int:
    R = load_ramps()
    allowed = load_palette(PALETTE_PATH)
    VQA_OUT_DIR.mkdir(parents=True, exist_ok=True)

    total_pass = 0
    total_count = 0
    failures: list[str] = []

    print("=== Pack D Batch 1 — 16-Mask Railway Track Autotiles (Carbon Medium) ===")
    for slug in SLUGS:
        slug_dir = PACK_D_DIR / slug
        slug_dir.mkdir(parents=True, exist_ok=True)
        slug_colors: set[tuple[int, int, int]] = set()
        tile_min_c, tile_max_c = 999, 0
        slug_pass = 0

        for m in range(16):
            out_png = slug_dir / f"m_{m:02d}.png"
            im = build_track_tile(slug, m, R)
            im.save(out_png)

            rep = verify_sprite(out_png, allowed, forbid_pure_black=True)
            total_count += 1
            if rep.ok and rep.palette_violations == 0 and rep.alpha_violations == 0 and rep.pure_black_pixels == 0:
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

        sheet_path = VQA_OUT_DIR / f"{slug}_sheet.png"
        render_terrain_qa_sheet(slug_dir, sheet_path, topology="16-mask")
        print(
            f"  [{slug}] {slug_pass}/16 PASS (pv=0 av=0 black=0) | "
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
