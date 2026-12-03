#!/usr/bin/env python3
"""OGv2 Gold Standard F180 — Worker F01: Sky-Island Beodeul Ground Terrains (6 sprites).

Authors 6 full-bleed 64x64 (`4x4` tiles, 4096/4096 opaque, 100% toroidal-seamless mod 64)
Beodeul-calm ground terrains locked to `harness/object-gen-v2/palettes/sky-island.json`
(`pv=0`, `av=0`, `#000000=0`, `max_oklab_dl <= 18.0`, `max_adj_dl <= 2.8`, zero 16px grid lines):

  1. si-f18-ter-cloud-sea-floor.png     (passable) — Soft billowy celeste/ivory compacted cloud-walk turf (coolwhite/white)
  2. si-f18-ter-celeste-marble-pave.png (passable) — Luminous sky-citadel pale marble plaza flagstones (stone/coolwhite)
  3. si-f18-ter-aether-meadow.png       (passable) — Lush floating-island emerald clover & cyan-dew meadow grass (lawn/foliage)
  4. si-f18-ter-wind-wood-deck.png      (passable) — Airship dock weathered sky-cedar plank decking (floorwood/wood)
  5. si-f18-ter-sun-ruin-moss.png       (passable) — Ancient sky-temple mossy limestone ruin floor (flagstone/moss)
  6. si-f18-ter-sky-abyss-cloud.png     (blocked)  — Deep swirling azure-celeste sky-chasm cloud sea (blue/glass)
"""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
OUT_ROOT = ROOT / "tiledata" / "sky-island" / "ogv2-f180"
PIECES_DIR = OUT_ROOT / "pieces"
META_PATH = OUT_ROOT / "meta_f01.json"

TAU = 2.0 * math.pi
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


def _despeckle_mod64(im: Image.Image, passes: int = 3) -> None:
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


def _cushion_ordered_mod64(im: Image.Image, ordered: list[RGBA], max_step: int = 2) -> None:
    """Ensure adjacent toroidal neighbors do not jump across too many luminance steps."""
    idx_map = {c_val: i for i, c_val in enumerate(ordered)}
    px = im.load()
    for _ in range(3):
        updates: list[tuple[int, int, RGBA]] = []
        for y in range(64):
            for x in range(64):
                ci = idx_map[px[x, y]]
                target = ci
                for nx, ny in (((x + 1) % 64, y), ((x - 1) % 64, y), (x, (y + 1) % 64), (x, (y - 1) % 64)):
                    ni = idx_map[px[nx, ny]]
                    if ni - target > max_step:
                        target = ni - max_step
                if target != ci:
                    updates.append((x, y, ordered[target]))
        if not updates:
            break
        for x, y, c_new in updates:
            px[x, y] = c_new


# ==============================================================================
# 1. si-f18-ter-cloud-sea-floor.png (passable)
# ==============================================================================

def make_cloud_sea_floor() -> Image.Image:
    """64x64 soft billowy celeste/ivory compacted cloud-walk turf (coolwhite/white).

    Palette span: coolwhite[3] #bfcbda (L=83.75) .. white[6] #f6fbff (L=98.55) => dL = 14.80 <= 18.0.
    Uses 100% toroidal-invariant overlapping 3-lobed scalloped cloud cushions.
    """
    c_crease = col("coolwhite", 3)  # #bfcbda (L=83.75) soft celeste fold tuck
    c_shade = col("white", 3)       # #c5cfdb (L=85.05) silver-celeste billow underside
    c_base_a = col("white", 4)      # #dae2ed (L=91.00) pearl cloud-walk turf body
    c_base_b = col("coolwhite", 4)  # #d7e3f0 (L=91.07) cool celeste cloud weave
    c_puff_a = col("white", 5)      # #e8f0f9 (L=95.17) sunlit cloud cushion crown
    c_puff_b = col("coolwhite", 5)  # #e8f2fe (L=95.72) luminous celeste puff rim
    c_gleam = col("white", 6)       # #f6fbff (L=98.55) crisp ivory top-left gleam

    grain = _toroidal_grain(64, 64, seed=101, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), c_base_a)
    px = im.load()

    # Build organic non-16px-periodic 3-lobed cloud cushions across 8 staggered rows (mod 64)
    puffs: list[tuple[int, int, int, int, int]] = []
    row_layouts: list[tuple[int, int, list[int]]] = [
        (0,  4,  [18, 14, 17, 15]),
        (8,  13, [15, 18, 14, 17]),
        (16, 7,  [17, 15, 18, 14]),
        (24, 15, [14, 17, 15, 18]),
        (32, 3,  [18, 15, 16, 15]),
        (40, 11, [15, 17, 18, 14]),
        (48, 6,  [16, 14, 17, 17]),
        (56, 14, [17, 16, 14, 17]),
    ]
    for ry_i, (cy_row, x_sh, p_widths) in enumerate(row_layouts):
        acc_x = x_sh
        for rx_i, pw in enumerate(p_widths):
            hs = h32(rx_i, ry_i, 113)
            cx = (acc_x + pw // 2) % 64
            acc_x += pw
            cy = (cy_row + ((hs >> 2) % 3) - 1) % 64
            half_w = max(6, pw // 2)
            variant = (hs >> 6) & 3
            puffs.append((cx, cy, half_w, variant, ry_i))

    def _puff_top_profile(dx: int, half_w: int, variant: int) -> int | None:
        """Return crisp integer top-edge y-offset for a 3-lobed scalloped cloud puff."""
        if abs(dx) > half_w:
            return None
        # Central dome + left/right plump shoulder lobes
        adx = abs(dx)
        if adx <= 3:
            top = -4
        elif adx <= 5:
            top = -3 if (variant % 2 == 0 or dx < 0) else -2
        elif adx <= half_w - 1:
            top = -2
        else:
            top = -1
        # Subtle asymmetry favoring sunlit top-left crown
        if variant == 1 and -5 <= dx <= -2:
            top -= 1
        elif variant == 2 and 2 <= dx <= 4:
            top = max(top, -3)
        return top

    for y in range(64):
        for x in range(64):
            g = grain[y][x]
            # Evaluate foreground cloud puff covering (x, y) + tuck crease just above north rim
            best_fg: tuple[int, int, int, int, int] | None = None
            tuck_level = 0  # 2 = deep tuck crease, 1 = soft underside cushion

            for cx, cy, half_w, variant, _ry in puffs:
                dx = ((x - cx + 32) % 64) - 32
                dy = ((y - cy + 32) % 64) - 32
                if abs(dx) > half_w or abs(dy) > 7:
                    continue
                top_y = _puff_top_profile(dx, half_w, variant)
                if top_y is None:
                    continue
                bot_y = 4
                if top_y <= dy <= bot_y:
                    # Southmost puff center (smallest dy = y - cy, i.e. largest local cy) overlaps behind
                    cand = (dy, dx, top_y, half_w, variant)
                    if best_fg is None or cand[0] < best_fg[0]:
                        best_fg = cand
                elif dy == top_y - 1 and abs(dx) <= half_w - 1:
                    tuck_level = max(tuck_level, 2 if abs(dx) <= half_w - 3 else 1)
                elif dy == top_y - 2 and abs(dx) <= half_w - 2:
                    tuck_level = max(tuck_level, 1)

            if best_fg is not None:
                dy, dx, top_y, half_w, variant = best_fg
                d_top = dy - top_y
                # If a closer puff right in front casts a tuck shadow onto the bottom of this puff:
                if tuck_level == 2 and d_top >= 3:
                    c_out = c_crease if g < 0.12 else c_shade
                elif tuck_level == 1 and d_top >= 2:
                    c_out = c_shade if g < 0.25 else c_base_b
                elif d_top == 0:
                    if -4 <= dx <= 1 and abs(dx) <= half_w - 2:
                        c_out = c_puff_b if (variant & 1) else c_puff_a
                    else:
                        c_out = c_puff_a if g > -0.2 else c_base_b
                elif d_top == 1:
                    if -3 <= dx <= 0 and g > -0.10:
                        c_out = c_gleam
                    elif -5 <= dx <= 3:
                        c_out = c_puff_a if g > -0.15 else c_puff_b
                    else:
                        c_out = c_base_a if g > 0.0 else c_base_b
                elif d_top == 2:
                    if -3 <= dx <= 1 and g > 0.18:
                        c_out = c_puff_a
                    else:
                        c_out = c_base_a if g > -0.05 else c_base_b
                else:
                    c_out = c_base_a if g > 0.04 else c_base_b
            else:
                if tuck_level == 2:
                    c_out = c_crease if g < 0.0 else c_shade
                elif tuck_level == 1:
                    c_out = c_shade
                else:
                    c_out = c_base_a if g > 0.0 else c_base_b

            px[x, y] = c_out

    ordered = [c_crease, c_shade, c_base_a, c_base_b, c_puff_a, c_puff_b, c_gleam]
    _cushion_ordered_mod64(im, ordered, max_step=3)
    _despeckle_mod64(im, passes=3)
    return im


# ==============================================================================
# 2. si-f18-ter-celeste-marble-pave.png (passable)
# ==============================================================================

def make_celeste_marble_pave() -> Image.Image:
    """64x64 luminous sky-citadel pale marble plaza flagstones (stone/coolwhite).

    All horizontal and vertical mortar joints are strictly shifted off 16px seams.
    Palette span: coolwhite[2] #a0aebe (L=74.50) .. coolwhite[4] #d7e3f0 (L=91.07) => dL = 16.57 <= 18.0.
    """
    m_joint = col("coolwhite", 2)  # #a0aebe (L=74.50) T-intersection recessed mortar accent
    m_mort = col("stone", 5)       # #b2bbc6 (L=78.84) dressed sky-marble mortar seam
    m_vein = col("coolwhite", 3)   # #bfcbda (L=83.75) celeste mineral vein & corner chamfer
    m_body = col("stone", 6)       # #cdd6e0 (L=87.22) luminous pale marble slab plane
    m_sheen = col("coolwhite", 4)  # #d7e3f0 (L=91.07) polished sunlit top bevel & upper-left sheen

    grain = _toroidal_grain(64, 64, seed=205, rx=2, ry=1)
    im = Image.new("RGBA", (64, 64), m_body)
    px = im.load()

    # 8 courses x 8px tall; y shifted by +5 => horizontal joints at y = 4,12,20,28,36,44,52,60 (none % 16 == 0).
    # Vertical joints strictly avoid x in {0, 16, 32, 48} in every course!
    courses: list[tuple[int, list[int]]] = [
        (3,  [17, 15, 18, 14]),  # joints at 3, 20, 35, 53
        (11, [15, 18, 14, 17]),  # joints at 11, 26, 44, 58
        (5,  [18, 14, 16, 16]),  # joints at 5, 23, 37, 53
        (13, [14, 17, 15, 18]),  # joints at 13, 27, 44, 59
        (2,  [17, 16, 17, 14]),  # joints at 2, 19, 35, 52
        (10, [16, 15, 18, 15]),  # joints at 10, 26, 41, 59
        (6,  [15, 18, 14, 17]),  # joints at 6, 21, 39, 53
        (14, [17, 14, 17, 16]),  # joints at 14, 31, 45, 62
    ]

    for y in range(64):
        ry = (y - 5) % 64
        ci = ry // 8
        sy = ry % 8
        x_off, widths = courses[ci]

        for x in range(64):
            rx = (x - x_off) % 64
            si = 0
            sx = rx
            for idx_w, sw in enumerate(widths):
                if sx < sw:
                    si = idx_w
                    break
                sx -= sw
            sw = widths[si]
            sh = h32(ci, si, 229)
            slab_var = sh % 4
            g = grain[y][x]

            is_h_mort = (sy == 7)
            is_v_mort = (sx == 0)
            is_corner = (sy in (0, 6) and sx in (1, sw - 1))

            if is_h_mort and is_v_mort:
                c_out = m_joint
            elif is_h_mort:
                if sx in (1, sw - 1):
                    c_out = m_mort
                else:
                    c_out = m_mort if ((x + ci * 3) % 6 != 0) else m_vein
            elif is_v_mort:
                c_out = m_mort if sy in (0, 1, 5, 6) else (m_mort if ((ci + si + sy) % 3 != 0) else m_vein)
            elif is_corner:
                c_out = m_vein
            elif sy == 0 and 2 <= sx <= sw - 2:
                # Crisp sunlit top bevel along slab edge (cushioned from mortar by m_vein corners)
                c_out = m_sheen if sx <= sw - 3 else m_body
            elif sy == 6 and 2 <= sx <= sw - 2:
                # Subtle lower edge bevel cushion before mortar
                c_out = m_vein if (g < -0.10 or sx >= sw - 3) else m_body
            else:
                # Delicate stepped celeste marble vein inside select flagstones
                vein_x = 4 + (sh >> 4) % max(3, sw - 9)
                v_dx = sx - (vein_x + (sy - 1) * (1 if (sh & 8) else -1))
                if slab_var in (0, 2) and sy in (2, 3, 4) and v_dx in (0, 1) and 2 <= sx <= sw - 3:
                    c_out = m_vein
                elif slab_var in (0, 2) and sy in (1, 2, 3) and v_dx == -1 and 2 <= sx <= sw - 3:
                    c_out = m_sheen
                elif sy == 1 and 2 <= sx <= 6 and g > -0.15:
                    c_out = m_sheen
                elif g > 0.24:
                    c_out = m_sheen
                elif g < -0.24:
                    c_out = m_vein
                else:
                    c_out = m_body

            px[x, y] = c_out

    return im


# ==============================================================================
# 3. si-f18-ter-aether-meadow.png (passable)
# ==============================================================================

def make_aether_meadow() -> Image.Image:
    """64x64 lush floating-island emerald clover & cyan-dew meadow grass (lawn/foliage).

    Palette span: lawn[3]/foliage[4] #0b8f6e (L=57.87) .. foliage[5]/lawn[5] #37bc8b (L=71.18)
    => dL = 13.31 <= 18.0, clustered 2-4px Beodeul blade & clover motifs, adj_dl ~ 1.6.
    """
    g_root = col("lawn", 3)      # #0b8f6e (L=57.87, also foliage[4]) deep emerald clover root shade
    g_clover = col("green", 3)   # #3c9858 (L=60.81) warm emerald 3-leaf clover body
    g_aether = col("teal", 3)    # #3c9888 (L=62.02) cool aether-tinted meadow leaf
    g_mid = col("lawn", 4)       # #259f79 (L=62.81) lush floating-island emerald turf base
    g_dew = col("foliage", 5)    # #37bc8b (L=71.18, also lawn[5]) cyan-dew clover glint & sprout tip

    im = Image.new("RGBA", (64, 64), g_mid)
    px = im.load()

    # Layer A: Interwoven 2-4px Beodeul turf & clover leaf clusters on a jittered 16x16 lattice (mod 64)
    motifs: list[list[tuple[int, int, RGBA]]] = [
        # 0: 3px emerald root run + warm clover leaf pair above
        [(0, 0, g_root), (1, 0, g_root), (2, 0, g_root), (0, -1, g_clover), (1, -1, g_clover)],
        # 1: 3-leaf emerald clover trefoil with root pocket
        [(0, -1, g_clover), (1, -1, g_clover), (-1, 0, g_clover), (0, 0, g_mid), (1, 0, g_clover), (0, 1, g_root), (1, 1, g_root)],
        # 2: Cool aether-leaf sweep + root shadow
        [(0, -1, g_aether), (1, -1, g_aether), (2, -1, g_mid), (1, 0, g_root), (2, 0, g_root)],
        # 3: Classic Beodeul V-blade tuft with cyan-dew tip cushioned on mid/aether
        [(-1, -1, g_aether), (0, -1, g_dew), (1, -1, g_dew), (2, -1, g_aether), (0, 0, g_mid), (1, 0, g_mid), (0, 1, g_root), (1, 1, g_root)],
        # 4: Compact emerald clover pocket
        [(0, 0, g_root), (1, 0, g_root), (0, -1, g_aether), (1, -1, g_clover), (2, -1, g_clover)],
        # 5: 4px lush meadow blade arch
        [(0, 0, g_clover), (1, 0, g_clover), (2, 0, g_aether), (3, 0, g_aether), (1, 1, g_root), (2, 1, g_root)],
        # 6: Calm cool-aether leaf cluster
        [(0, 0, g_aether), (1, 0, g_aether), (2, 0, g_aether), (1, 1, g_root), (2, 1, g_root)],
        # 7: Rest cell (preserves ~42% calm lawn[4] breathing space)
        [],
        # 8: Rest cell
        [],
    ]

    for gy in range(16):
        for gx in range(16):
            hs = h32(gx, gy, 317)
            cx = (gx * 4 + (gy % 2) * 2 + (hs & 1) + 3) % 64
            cy = (gy * 4 + ((hs >> 2) & 1) + 2) % 64
            motif = motifs[(hs >> 4) % len(motifs)]
            if motif:
                _stamp_mod64(px, cx, cy, motif)

    # Layer B: 18 hero cyan-dew clover trefoils placed off 16px seams (cushioned so dew sits on mid/aether)
    dew_clovers = [
        (5, 6), (22, 5), (39, 7), (55, 4),
        (13, 14), (30, 13), (46, 15),
        (7, 25), (25, 23), (43, 26), (59, 24),
        (11, 38), (28, 36), (45, 39),
        (4, 52), (20, 54), (37, 51), (53, 55),
    ]
    for idx, (tx, ty) in enumerate(dew_clovers):
        if idx % 2 == 0:
            _stamp_mod64(px, tx, ty, [
                (0, -2, g_aether), (1, -2, g_aether),
                (-1, -1, g_aether), (0, -1, g_dew), (1, -1, g_dew), (2, -1, g_clover),
                (-1, 0, g_clover), (0, 0, g_mid), (1, 0, g_mid), (2, 0, g_clover),
                (0, 1, g_root), (1, 1, g_root),
            ])
        else:
            _stamp_mod64(px, tx, ty, [
                (0, -1, g_aether), (1, -1, g_dew), (2, -1, g_dew), (3, -1, g_aether),
                (0, 0, g_clover), (1, 0, g_mid), (2, 0, g_mid), (3, 0, g_aether),
                (1, 1, g_root), (2, 1, g_root),
            ])

    _despeckle_mod64(im, passes=3)
    return im


# ==============================================================================
# 4. si-f18-ter-wind-wood-deck.png (passable)
# ==============================================================================

def make_wind_wood_deck() -> Image.Image:
    """64x64 airship dock weathered sky-cedar plank decking (floorwood/wood).

    8px-high staggered weathered planks with butt-end dowel pegs & horizontal woodgrain.
    Palette span: floorwood[3] #8d6f66 (L=56.85) .. earth[5] #b89a78 (L=70.48) => dL = 13.63 <= 18.0.
    """
    w_seam = col("floorwood", 3)   # #8d6f66 (L=56.85) recessed plank joint & dowel peg
    w_grain = col("wood", 5)       # #8a746c (L=57.74) weathered cedar grain streak & butt seam
    w_body_a = col("wood", 6)      # #a69087 (L=67.05) wind-weathered driftwood-cedar plank body A
    w_body_b = col("floorwood", 4) # #ac9185 (L=67.78) warm sky-cedar plank body B
    w_hi = col("earth", 5)         # #b89a78 (L=70.48) sunlit top-edge bevel highlight

    grain = _toroidal_grain(64, 64, seed=409, rx=6, ry=0)
    im = Image.new("RGBA", (64, 64), w_body_a)
    px = im.load()

    # 8 plank rows x 8px high; y shifted by +3 => seams at y = 2,10,18,26,34,42,50,58 (none % 16 == 0).
    # Staggered butt joints strictly avoid x in {0, 16, 32, 48}!
    row_specs: list[tuple[int, int, int]] = [
        (5,  34, 30),  # joints at 5, 39
        (25, 30, 34),  # joints at 25, 55
        (11, 34, 30),  # joints at 11, 45
        (43, 30, 34),  # joints at 43, 9
        (19, 34, 30),  # joints at 19, 53
        (37, 30, 34),  # joints at 37, 3
        (7,  34, 30),  # joints at 7, 41
        (53, 30, 34),  # joints at 53, 19
    ]

    for y in range(64):
        ry = (y - 3) % 64
        row = ry // 8
        sy = ry % 8
        x_off, w_a, w_b = row_specs[row]

        for x in range(64):
            rx = (x - x_off) % 64
            bi = 0 if rx < w_a else 1
            bx = rx if bi == 0 else rx - w_a
            blen = w_a if bi == 0 else w_b
            bh = h32(row, bi, 431)
            warm_board = (bh % 2 == 0)
            g = grain[y][x]

            hi_s = 3 + (bh % 5)
            hi_e = hi_s + 14 + ((bh >> 3) % 6)

            if sy == 7:
                c_out = w_seam if ((x + row * 5) % 6 != 0) else w_grain
            elif bx == 0:
                c_out = w_seam if sy in (0, 6) else w_grain
            elif bx in (2, blen - 2) and sy in (2, 5):
                # Airship deck countersunk dowel pegs near plank butt ends
                c_out = w_seam if sy == 2 else w_grain
            elif sy == 0 and 2 <= bx <= blen - 3:
                if hi_s <= bx <= min(blen - 3, hi_e):
                    c_out = w_hi
                else:
                    c_out = w_body_b if warm_board else w_body_a
            else:
                if sy in (3, 4) and g < -0.30 and 4 <= bx <= blen - 5:
                    c_out = w_grain
                elif g > 0.16:
                    c_out = w_body_b
                elif g < -0.14:
                    c_out = w_body_a
                else:
                    c_out = w_body_b if warm_board else w_body_a

            px[x, y] = c_out

    return im


# ==============================================================================
# 5. si-f18-ter-sun-ruin-moss.png (passable)
# ==============================================================================

def make_sun_ruin_moss() -> Image.Image:
    """64x64 ancient sky-temple mossy limestone ruin floor (flagstone/moss).

    Palette span: flagstone[3] #737c86 (L=58.22) .. pavement[5] #a4afba (L=74.88) => dL = 16.66 <= 18.0.
    Features dressed ruin limestone slabs (shifted off 16px seams) with warm sun patina & joint moss clusters.
    """
    r_joint = col("flagstone", 3)  # #737c86 (L=58.22) eroded ruin mortar & hairline crack
    r_moss0 = col("moss", 3)       # #638774 (L=59.05) deep temple moss tucked in joints
    r_stone = col("flagstone", 4)  # #919aa3 (L=68.18) weathered ancient limestone body A
    r_pale = col("stone", 4)       # #959fab (L=69.84) dressed sky-limestone body B
    r_warm = col("straw", 3)       # #a09c86 (L=69.00) subtle sun-warmed ancient limestone patina
    r_moss1 = col("moss", 4)       # #83aa93 (L=70.27) sunlit sage-emerald moss cushion crown
    r_bevel = col("pavement", 5)   # #a4afba (L=74.88) sunlit pale limestone top bevel

    grain = _toroidal_grain(64, 64, seed=503, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), r_stone)
    px = im.load()

    # 8 courses x 8px tall; y shifted by +6 => horizontal joints at y = 5,13,21,29,37,45,53,61 (none % 16 == 0).
    # Vertical joints avoid {0, 16, 32, 48}.
    courses: list[tuple[int, list[int]]] = [
        (4,  [18, 15, 17, 14]),  # joints at 4, 22, 37, 54
        (11, [16, 14, 19, 15]),  # joints at 11, 27, 41, 60
        (3,  [15, 19, 14, 16]),  # joints at 3, 18, 37, 51
        (10, [17, 15, 18, 14]),  # joints at 10, 27, 42, 60
        (5,  [16, 18, 15, 15]),  # joints at 5, 21, 39, 54
        (13, [14, 16, 17, 17]),  # joints at 13, 27, 43, 60
        (2,  [19, 15, 16, 14]),  # joints at 2, 21, 36, 52
        (9,  [15, 17, 15, 17]),  # joints at 9, 24, 41, 56
    ]

    for y in range(64):
        ry = (y - 6) % 64
        ci = ry // 8
        sy = ry % 8
        x_off, widths = courses[ci]

        for x in range(64):
            rx = (x - x_off) % 64
            si = 0
            sx = rx
            for idx_w, sw in enumerate(widths):
                if sx < sw:
                    si = idx_w
                    break
                sx -= sw
            sw = widths[si]
            sh = h32(ci, si, 521)
            slab_kind = sh % 3  # 0: cool limestone, 1: pale dressed, 2: warm sun-kissed slab
            g = grain[y][x]

            is_h_mort = (sy == 7)
            is_v_mort = (sx == 0)
            is_corner = (sy in (0, 6) and sx in (1, sw - 1))

            if is_h_mort or is_v_mort:
                c_out = r_moss0 if ((x + y + ci) % 4 == 0) else r_joint
            elif is_corner:
                c_out = r_joint if sy == 6 else r_stone
            elif sy == 0 and 2 <= sx <= sw - 3:
                c_out = r_bevel if sx <= sw - 4 else r_pale
            elif sy == 6:
                c_out = r_joint if g < -0.28 else r_stone
            else:
                crack_x = 5 + (sh >> 4) % max(3, sw - 9)
                if (sh % 6 == 0) and sy in (1, 2, 3) and sx == crack_x + (sy - 1):
                    c_out = r_joint
                elif slab_kind == 2:
                    if sy in (1, 2) and 2 <= sx <= sw - 4 and g > -0.10:
                        c_out = r_warm
                    else:
                        c_out = r_warm if g > 0.14 else r_stone
                elif slab_kind == 1:
                    c_out = r_bevel if (sy == 1 and g > 0.24) else (r_pale if g > -0.08 else r_stone)
                else:
                    c_out = r_pale if g > 0.16 else r_stone

            px[x, y] = c_out

    # Layer B: Clustered temple moss cushions hugging eroded mortar seams & T-junctions (wrapping mod 64)
    moss_patches = [
        (4, 5, 0), (22, 5, 1), (45, 5, 2),
        (11, 13, 1), (33, 13, 0), (60, 13, 2),
        (18, 21, 0), (37, 21, 1), (51, 21, 0),
        (10, 29, 2), (27, 29, 0), (48, 29, 1),
        (5, 37, 1), (21, 37, 0), (39, 37, 2), (55, 37, 1),
        (13, 45, 0), (31, 45, 1), (60, 45, 2),
        (21, 53, 1), (36, 53, 0), (52, 53, 2),
        (9, 61, 0), (24, 61, 2), (41, 61, 1), (57, 61, 0),
    ]
    moss_shapes: list[list[tuple[int, int, RGBA]]] = [
        # 0: Lush 6x3 corner moss cushion (sunlit r_moss1 top-left, deep r_moss0 root tucked in joint)
        [
            (-1, -1, r_moss1), (0, -1, r_moss1), (1, -1, r_moss1), (2, -1, r_moss0),
            (-2, 0, r_moss0), (-1, 0, r_moss1), (0, 0, r_moss1), (1, 0, r_moss0), (2, 0, r_moss0), (3, 0, r_moss0),
            (-1, 1, r_moss0), (0, 1, r_moss0), (1, 1, r_moss1), (2, 1, r_moss0),
        ],
        # 1: Elongated 7x2 mortar-hugging moss runner
        [
            (-2, -1, r_moss1), (-1, -1, r_moss1), (0, -1, r_moss1), (1, -1, r_moss0), (2, -1, r_moss1),
            (-3, 0, r_moss0), (-2, 0, r_moss0), (-1, 0, r_moss0), (0, 0, r_moss0), (1, 0, r_moss0), (2, 0, r_moss0), (3, 0, r_moss0),
            (-1, 1, r_moss1), (0, 1, r_moss1), (1, 1, r_moss0),
        ],
        # 2: Compact 5x3 temple moss tuft
        [
            (0, -1, r_moss1), (1, -1, r_moss1), (2, -1, r_moss0),
            (-1, 0, r_moss0), (0, 0, r_moss1), (1, 0, r_moss1), (2, 0, r_moss0), (3, 0, r_moss0),
            (0, 1, r_moss0), (1, 1, r_moss0), (2, 1, r_moss0),
        ],
    ]
    for mx, my, kind in moss_patches:
        _stamp_mod64(px, mx, my, moss_shapes[kind])

    _despeckle_mod64(im, passes=2)
    return im


# ==============================================================================
# 6. si-f18-ter-sky-abyss-cloud.png (blocked)
# ==============================================================================

def make_sky_abyss_cloud() -> Image.Image:
    """64x64 deep swirling azure-celeste sky-chasm cloud sea (blue/glass, passage: blocked).

    Palette span: glass[3] #346a86 (L=49.96) .. blue[4] #6c98cc (L=66.87) => dL = 16.91 <= 18.0.
    Uses toroidal overlapping billowing chasm cloud-banks & crisp wind-stream eddies (zero sin/cos amoebas).
    """
    a_deep = col("glass", 3)   # #346a86 (L=49.96) deep cerulean sky-chasm trough
    a_azure = col("blue", 3)   # #4470b0 (L=54.36) rich royal-azure chasm body
    a_mist = col("glass", 4)   # #5490a8 (L=62.19) swirling celeste cloud-bank crown
    a_crest = col("blue", 4)   # #6c98cc (L=66.87) luminous high-altitude sky-azure rim gleam

    grain = _toroidal_grain(64, 64, seed=607, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), a_azure)
    px = im.load()

    # Staggered billowing sky-chasm cloud rollers across 8 rows (crowns centered inside 16px bands -> zero 16px seams!)
    rollers: list[tuple[int, int, int, int]] = []
    roller_rows: list[tuple[int, int, list[int]]] = [
        (0,  5,  [20, 23, 21]),
        (8,  14, [22, 19, 23]),
        (16, 3,  [21, 22, 21]),
        (24, 12, [19, 24, 21]),
        (32, 6,  [23, 20, 21]),
        (40, 15, [20, 21, 23]),
        (48, 4,  [22, 22, 20]),
        (56, 13, [21, 20, 23]),
    ]
    for ry_i, (cy_row, x_sh, r_widths) in enumerate(roller_rows):
        acc_x = x_sh
        for rx_i, rw in enumerate(r_widths):
            hs = h32(rx_i, ry_i, 619)
            cx = (acc_x + rw // 2) % 64
            acc_x += rw
            cy = (cy_row + ((hs >> 2) % 3) - 1) % 64
            half_w = max(8, rw // 2)
            variant = (hs >> 5) & 3
            rollers.append((cx, cy, half_w, variant))

    def _roller_top(dx: int, half_w: int, variant: int) -> int | None:
        """Asymmetric wind-swept multi-lobe chasm cloud roller profile."""
        if abs(dx) > half_w:
            return None
        # Wind-sheared billowing crest (taller dome on windward left-center, sweeping tail to the right)
        if -4 <= dx <= 1:
            top = -4
        elif -7 <= dx <= -5:
            top = -3 if (variant & 1) == 0 else -2
        elif 2 <= dx <= 5:
            top = -3
        elif abs(dx) <= half_w - 2:
            top = -2
        else:
            top = -1
        if variant == 2 and -2 <= dx <= 3:
            top = -4
        return top

    for y in range(64):
        for x in range(64):
            g = grain[y][x]
            best_fg: tuple[int, int, int, int, int] | None = None
            chasm_tuck = 0  # 2 = deep cerulean chasm trough, 1 = royal-azure shadow lip

            for cx, cy, half_w, variant in rollers:
                dx = ((x - cx + 32) % 64) - 32
                dy = ((y - cy + 32) % 64) - 32
                if abs(dx) > half_w or abs(dy) > 7:
                    continue
                top_y = _roller_top(dx, half_w, variant)
                if top_y is None:
                    continue
                if top_y <= dy <= 4:
                    cand = (dy, dx, top_y, half_w, variant)
                    if best_fg is None or cand[0] < best_fg[0]:
                        best_fg = cand
                elif dy in (top_y - 1, top_y - 2) and abs(dx) <= half_w - 1:
                    chasm_tuck = max(chasm_tuck, 2 if (dy == top_y - 1 and abs(dx) <= half_w - 2) else 1)
                elif dy == top_y - 3 and abs(dx) <= half_w - 3:
                    chasm_tuck = max(chasm_tuck, 1)

            if best_fg is not None:
                dy, dx, top_y, half_w, variant = best_fg
                d_top = dy - top_y
                if chasm_tuck == 2 and d_top >= 3:
                    c_out = a_deep
                elif chasm_tuck == 1 and d_top >= 2:
                    c_out = a_deep if g < 0.05 else a_azure
                elif d_top == 0:
                    if -5 <= dx <= 3 and abs(dx) <= half_w - 2:
                        c_out = a_mist
                    else:
                        c_out = a_mist if g > 0.05 else a_azure
                elif d_top == 1:
                    if -4 <= dx <= 1 and g > -0.15:
                        c_out = a_crest
                    elif -6 <= dx <= 5:
                        c_out = a_mist
                    else:
                        c_out = a_azure
                elif d_top == 2:
                    if -3 <= dx <= 3 and g > 0.08:
                        c_out = a_mist
                    else:
                        c_out = a_azure if g > -0.22 else a_deep
                else:
                    c_out = a_deep if g < -0.02 else a_azure
            else:
                c_out = a_deep if (chasm_tuck >= 1 or g < 0.0) else a_azure

            px[x, y] = c_out

    # Crisp horizontal wind-stream ribbons bridging across chasm troughs (mod 64, off 16px seams)
    wind_ribbons = [
        (9, 7, 7), (41, 6, 6),
        (22, 23, 8), (54, 22, 6),
        (6, 39, 7), (37, 38, 8),
        (19, 55, 7), (50, 54, 6),
    ]
    for wx, wy, wlen in wind_ribbons:
        pts = [(i, 0, a_mist) for i in range(wlen)] + [(i, 1, a_azure) for i in range(1, wlen - 1)]
        _stamp_mod64(px, wx, wy, pts)

    _cushion_ordered_mod64(im, [a_deep, a_azure, a_mist, a_crest], max_step=2)
    _despeckle_mod64(im, passes=3)
    return im


# ==============================================================================
# Toroidal Seamlessness & Anti-16px-Grid Verification
# ==============================================================================

def _verify_toroidal_and_nongrid(im: Image.Image, fname: str, rgb_to_l: Callable[[int, int, int], float]) -> tuple[float, float]:
    """Assert 100% toroidal continuity across (63->0) and absence of 16px grid-line spikes."""
    px = im.load()
    l_grid = [[rgb_to_l(*px[x, y][:3]) for x in range(64)] for y in range(64)]

    # Wrap seam gradient (x=63->0 and y=63->0) vs all-64 toroidal gradient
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
    if wrap_ratio > 1.35:
        raise RuntimeError(f"{fname}: toroidal wrap seam spike wrap_ratio={wrap_ratio:.2f} > 1.35")
    if grid16_ratio > 1.25:
        raise RuntimeError(f"{fname}: 16px grid seam spike grid16_ratio={grid16_ratio:.2f} > 1.25")
    return wrap_ratio, grid16_ratio


META_F01: list[dict[str, object]] = [
    {
        "id": "si-f18-ter-cloud-sea-floor",
        "name": "천공 다진 운해 구름바닥",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["sky-island", "terrain", "cloud", "celeste", "turf"],
        "description": "부드럽게 뭉친 셀레스트·아이보리 구름결 위를 걸을 수 있는 다진 운해 바닥 (64x64 심리스)",
    },
    {
        "id": "si-f18-ter-celeste-marble-pave",
        "name": "천공성 백색 대리석 광장 포석",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["sky-island", "terrain", "marble", "plaza", "flagstone"],
        "description": "은은한 셀레스트 광맥이 흐르는 천공성 백색 대리석 광장 포석 바닥 (16px 경계 비정렬 줄눈)",
    },
    {
        "id": "si-f18-ter-aether-meadow",
        "name": "부유섬 에테르 클로버 초원 잔디",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["sky-island", "terrain", "grass", "meadow", "clover", "aether"],
        "description": "에메랄드 세잎클로버와 시안빛 에테르 이슬이 맺힌 부유섬 초원 잔디 바닥",
    },
    {
        "id": "si-f18-ter-wind-wood-deck",
        "name": "비공정 선착장 풍화 천공삼나무 갑판",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["sky-island", "terrain", "wood", "deck", "airship", "plank"],
        "description": "고공 바람에 멋스럽게 풍화된 비공정 선착장 천공삼나무 엇갈림 판재 갑판 바닥",
    },
    {
        "id": "si-f18-ter-sun-ruin-moss",
        "name": "고대 천공신전 이끼 낀 석회암 유적 바닥",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["sky-island", "terrain", "ruin", "limestone", "moss", "temple"],
        "description": "햇살 머금은 고대 천공신전 석회암 판석 줄눈마다 비취색 이끼가 내려앉은 유적 바닥",
    },
    {
        "id": "si-f18-ter-sky-abyss-cloud",
        "name": "천공 심연 소용돌이 창공 운해",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "passage": "blocked",
        "tags": ["sky-island", "terrain", "abyss", "cloud-sea", "chasm", "blocked"],
        "description": "부유섬 절벽 아래 깊고 푸른 아주르·셀레스트 기류가 소용돌이치는 통행 불가 천공 심연 운해",
    },
]


def main() -> int:
    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
    from objectgen_v2.palette import _rgb_to_oklab_l100, load_palette, verify_sprite

    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    builders: list[tuple[str, Callable[[], Image.Image]]] = [
        ("si-f18-ter-cloud-sea-floor.png", make_cloud_sea_floor),
        ("si-f18-ter-celeste-marble-pave.png", make_celeste_marble_pave),
        ("si-f18-ter-aether-meadow.png", make_aether_meadow),
        ("si-f18-ter-wind-wood-deck.png", make_wind_wood_deck),
        ("si-f18-ter-sun-ruin-moss.png", make_sun_ruin_moss),
        ("si-f18-ter-sky-abyss-cloud.png", make_sky_abyss_cloud),
    ]

    allowed = load_palette(PALETTE_PATH)
    with tempfile.TemporaryDirectory(prefix="stage_f01_sky_ter_") as tmp_s:
        stage_dir = Path(tmp_s)
        staged_paths: list[Path] = []

        for fname, fn in builders:
            im = fn()
            assert im.size == (64, 64), f"{fname}: expected (64, 64), got {im.size}"
            out_p = stage_dir / fname
            im.save(out_p, format="PNG")

            rep = verify_sprite(
                out_p,
                allowed,
                forbid_pure_black=True,
                max_oklab_dl=18.0,
                max_adj_dl=2.8,
            )
            assert rep.opaque_pixels == 4096, f"{fname}: expected 4096 opaque px, got {rep.opaque_pixels}"
            if not rep.ok:
                raise RuntimeError(f"{fname} failed verify_sprite: {rep.errors}")

            wrap_r, grid16_r = _verify_toroidal_and_nongrid(im, fname, _rgb_to_oklab_l100)
            print(
                f"  [STAGE OK] {fname:36s} colors={rep.unique_colors:2d} "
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
            "--palette",
            str(PALETTE_PATH),
            "--no-pure-black",
            "--max-oklab-dl",
            "18.0",
            "--max-adj-dl",
            "2.8",
            str(stage_dir),
        ]
        res = subprocess.run(cmd, cwd=str(ROOT), env=env, text=True, capture_output=True)
        sys.stdout.write(res.stdout)
        if res.stderr:
            sys.stderr.write(res.stderr)
        if res.returncode != 0 or "Summary: 6/6 PASS" not in res.stdout:
            raise RuntimeError(f"CLI verify did not pass 6/6 (rc={res.returncode})")

        for src in staged_paths:
            shutil.copy2(src, PIECES_DIR / src.name)

    META_PATH.write_text(json.dumps(META_F01, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Published 6/6 verified sky-island terrains -> {PIECES_DIR}")
    print(f"Wrote metadata -> {META_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
