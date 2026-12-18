#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 — Worker V01: Farm-Valley Beodeul Ground Terrains (4 sprites).

Authors 4 full-bleed 64x64 (`4x4` tiles, 4096/4096 opaque, 100% toroidal-seamless mod 64)
Beodeul-calm ground & indoor floor terrains strictly locked to
`harness/object-gen-v2/palettes/farm-valley.json`
(`pv=0`, `av=0`, `pure_black=0`, `oklab_dl_span <= 17.5`, `adj_oklab_dl <= 3.0`, zero 16px grid lines):

  1. fm-f18-ter-clover-pasture.png     — 클로버 들꽃 방목 초지 (lawn/moss/green + dainty cream blossoms)
  2. fm-f18-ter-flagstone-patio.png    — 농장 사암 판석 마당 (8px-course irregular lane/stone[3..5] patio)
  3. fm-f18-ter-oak-plank-floor.png    — 참나무 시골 마루 바닥 (staggered floorwood/cedar planks + peg joints)
  4. fm-f18-ter-cellar-brick-floor.png — 양조장 적벽돌 헤링본 바닥 (muted earth/brick herringbone floor)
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
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
OUT_ROOT = ROOT / "tiledata" / "farm-valley" / "ogv2-f180"
PIECES_DIR = OUT_ROOT / "pieces"
META_PATH = OUT_ROOT / "meta_v01.json"

MAX_OKLAB_DL = 17.5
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
# 1. fm-f18-ter-clover-pasture.png — 클로버 들꽃 방목 초지
# ==============================================================================

def make_clover_pasture() -> Image.Image:
    """64x64 lush Beodeul-cluster green clover pasture with dainty soft cream blossoms.

    Palette span: lawn[3] #198e6c (L=57.71) .. kinari[2] #a8a9ad (L=73.52)
    => oklab_dl_span = 15.81 <= 17.5, seamless mod 64, zero 16px grid seams.
    """
    c_base = col("lawn", 3)     # #198e6c (L=57.71) Beodeul meadow pasture base (matches fm-ter-meadow-grass)
    c_deep = col("midori", 4)   # #588868 (L=58.30) shadowed clover pocket & leaf underside
    c_moss = col("moss", 3)     # #668771 (L=59.17) muted sage clover stem & root cluster
    c_leaf = col("green", 3)    # #3c9858 (L=60.81) warm emerald 3-leaf clover lobe
    c_bright = col("lawn", 4)   # #2d9f76 (L=62.91) sunlit meadow leaf & clover crown
    c_petal0 = col("straw", 3)  # #a09c84 (L=68.95) warm cream clover blossom base
    c_calyx = col("moss", 4)    # #86a98f (L=70.13) pale sage-dew calyx cushioning blossoms
    c_petal1 = col("kinari", 2) # #a8a9ad (L=73.52) soft cream white-clover blossom head

    im = Image.new("RGBA", (64, 64), c_base)
    px = im.load()

    # Layer A: Rich interwoven Beodeul 3-leaf clover mat & turf tufts on a jittered 16x16 lattice
    turf_motifs: list[list[tuple[int, int, RGBA]]] = [
        # 0: Crisp 3-leaf clover trefoil with warm green lobes + moss stem
        [
            (0, -1, c_bright), (1, -1, c_bright),
            (-1, 0, c_leaf), (0, 0, c_base), (1, 0, c_leaf), (2, 0, c_leaf),
            (0, 1, c_deep), (1, 1, c_moss),
        ],
        # 1: Horizontal Beodeul grass tuft (mirrors fm-ter-meadow-grass cluster rhythm)
        [
            (0, 0, c_bright), (1, 0, c_bright), (2, 0, c_leaf),
            (1, 1, c_moss), (2, 1, c_deep),
        ],
        # 2: Twin clover trefoil runner
        [
            (0, -1, c_leaf), (1, -1, c_bright), (2, -1, c_leaf),
            (0, 0, c_moss), (1, 0, c_deep), (2, 0, c_moss),
        ],
        # 3: Broad 4px sunlit clover & blade cluster
        [
            (0, -1, c_leaf), (1, -1, c_bright), (2, -1, c_bright), (3, -1, c_leaf),
            (1, 0, c_deep), (2, 0, c_moss),
        ],
        # 4: Gentle V-shaped pasture sprout
        [
            (-1, -1, c_bright), (0, -1, c_bright), (1, -1, c_leaf),
            (0, 0, c_moss), (1, 0, c_deep),
        ],
        # 5: Calm moss-green pocket
        [
            (0, 0, c_moss), (1, 0, c_moss), (1, -1, c_leaf), (2, -1, c_leaf),
        ],
        # 6, 7: Calm lawn[3] breathing space
        [],
        [],
    ]

    for gy in range(16):
        for gx in range(16):
            hs = h32(gx, gy, 113)
            cx = (gx * 4 + (gy % 2) * 2 + (hs & 1) + 3) % 64
            cy = (gy * 4 + ((hs >> 2) & 1) + 2) % 64
            motif = turf_motifs[(hs >> 4) % len(turf_motifs)]
            if motif:
                _stamp_mod64(px, cx, cy, motif)

    _despeckle_mod64(im, passes=2)

    # Layer B: Dainty 2px miniature soft-cream white-clover blossoms tucked into emerald trefoils
    blossoms = [
        (6, 5, 0),   (23, 6, 1),  (40, 4, 2),  (55, 7, 0),
        (13, 14, 2), (30, 13, 0), (47, 12, 1),
        (5, 24, 1),  (21, 25, 0), (38, 22, 2), (57, 24, 0),
        (11, 36, 0), (28, 38, 1), (44, 35, 2), (59, 39, 1),
        (7, 52, 2),  (25, 54, 0), (42, 51, 1), (53, 56, 0),
    ]
    blossom_shapes: list[list[tuple[int, int, RGBA]]] = [
        # 0: Petite 2x1 cream blossom crown over warm straw base + 3-leaf clover
        [
            (0, -1, c_petal1), (1, -1, c_petal1),
            (-1, 0, c_calyx), (0, 0, c_petal0), (1, 0, c_petal0), (2, 0, c_bright),
            (-1, 1, c_leaf), (0, 1, c_leaf), (1, 1, c_moss),
        ],
        # 1: Dainty warm-cream clover bud nestled in sage calyx
        [
            (0, -1, c_calyx), (1, -1, c_petal1), (2, -1, c_petal1),
            (0, 0, c_bright), (1, 0, c_petal0), (2, 0, c_calyx),
            (0, 1, c_leaf), (1, 1, c_moss), (2, 1, c_leaf),
        ],
        # 2: Unopened soft-cream & sage dew bud
        [
            (0, -1, c_calyx), (1, -1, c_calyx),
            (-1, 0, c_bright), (0, 0, c_petal0), (1, 0, c_petal0), (2, 0, c_leaf),
            (0, 1, c_moss), (1, 1, c_leaf),
        ],
    ]
    for bx, by, kind in blossoms:
        _stamp_mod64(px, bx, by, blossom_shapes[kind])

    return im


# ==============================================================================
# 2. fm-f18-ter-flagstone-patio.png — 농장 사암 판석 마당
# ==============================================================================

def make_flagstone_patio() -> Image.Image:
    """64x64 8px-course irregular sandstone/flagstone village courtyard.

    Each individual flagstone keeps a coherent dressed slab tone (cool river stone,
    pale courtyard flagstone, or sun-warmed sandstone) with crisp Beodeul top bevels
    and zero noisy internal blotches.
    Palette span: stone[3] #828992 (L=62.72) .. stone[5] #b5bbc3 (L=78.98)
    => oklab_dl_span = 16.26 <= 17.5.
    """
    s_joint = col("stone", 3)     # #828992 (L=62.72) recessed T-junction mortar pocket
    s_mort = col("lane", 3)       # #848b94 (L=63.39) dressed courtyard mortar seam
    s_shade = col("lane", 4)      # #8d949c (L=66.34) lower slab chamfer & shadow edge
    s_lane = col("lane", 5)       # #979ea5 (L=69.58) weathered river-flagstone slab face A
    s_body = col("stone", 4)      # #989fa7 (L=69.94) dressed courtyard stone slab face B
    s_sand = col("earth", 5)      # #ac9c93 (L=70.41) warm sunlit sandstone slab face C
    s_warm_sh = col("straw", 3)   # #a09c84 (L=68.95) warm sandstone lower bevel
    s_pave = col("pavement", 5)   # #a7aeb8 (L=74.84) sunlit upper slab bevel & pale stone face
    s_hi = col("stone", 5)        # #b5bbc3 (L=78.98) crisp sunlit top-edge flagstone highlight

    grain = _toroidal_grain(64, 64, seed=211, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), s_body)
    px = im.load()

    # 8 courses x 8px tall; y shifted by +5 => horizontal mortar at y = 4,12,20,28,36,44,52,60.
    # Irregular slab widths avoid vertical joints on {0, 15, 16, 31, 32, 47, 48, 63}.
    courses: list[tuple[int, list[int]]] = [
        (3,  [18, 14, 19, 13]),  # joints at 3, 21, 35, 54
        (10, [15, 18, 13, 18]),  # joints at 10, 25, 43, 56
        (5,  [17, 13, 20, 14]),  # joints at 5, 22, 35, 55
        (12, [14, 16, 15, 19]),  # joints at 12, 26, 42, 57
        (2,  [19, 15, 16, 14]),  # joints at 2, 21, 36, 52
        (9,  [16, 14, 19, 15]),  # joints at 9, 25, 39, 58
        (6,  [15, 19, 13, 17]),  # joints at 6, 21, 40, 53
        (13, [14, 15, 17, 18]),  # joints at 13, 27, 42, 59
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
            sh = h32(ci, si, 241)
            slab_kind = sh % 4  # 0: warm sandstone, 1: pale stone, 2: cool river-lane, 3: dressed mid stone
            g = grain[y][x]

            is_h_mort = (sy == 7)
            is_v_mort = (sx == 0)
            is_corner = (sy in (0, 6) and sx in (1, sw - 1))

            if is_h_mort and is_v_mort:
                c_out = s_joint
            elif is_h_mort:
                if sx in (1, sw - 1):
                    c_out = s_joint if sx == 1 else s_mort
                else:
                    c_out = s_mort if ((x + ci * 3) % 6 != 0) else s_shade
            elif is_v_mort:
                c_out = s_joint if sy in (0, 6) else s_mort
            elif is_corner:
                c_out = s_shade
            elif sx == 1:
                c_out = s_pave if (sy == 1 and slab_kind == 1) else (s_sand if slab_kind == 0 and sy <= 3 else s_lane)
            elif sx == sw - 1:
                c_out = s_shade
            elif sy == 0:
                # Crisp sunlit top bevel along slab upper edge (cushioned near ends)
                if slab_kind == 1:
                    c_out = s_hi if 3 <= sx <= sw - 4 else s_pave
                elif slab_kind == 0:
                    c_out = s_pave if 3 <= sx <= sw - 4 else s_sand
                else:
                    c_out = s_pave if 3 <= sx <= sw - 3 else s_body
            elif sy == 6:
                # Subtle recessed lower edge chamfer
                if slab_kind == 0:
                    c_out = s_warm_sh if sx <= sw - 4 else s_shade
                else:
                    c_out = s_shade if (sx >= sw - 4 or g < 0.0) else s_lane
            else:
                # Coherent calm Beodeul stone plane per slab + occasional subtle chisel line
                chisel_x = 4 + ((sh >> 4) % max(3, sw - 8))
                if slab_kind == 0:
                    if sy == 1 and 3 <= sx <= sw - 4:
                        c_out = s_sand
                    elif sy == 5 and g < -0.15:
                        c_out = s_warm_sh
                    else:
                        c_out = s_sand if g > -0.22 else s_body
                elif slab_kind == 1:
                    if sy == 1 and 3 <= sx <= 7:
                        c_out = s_hi if sx <= 5 else s_pave
                    else:
                        c_out = s_pave if g > -0.10 else s_body
                elif slab_kind == 2:
                    if (sh & 8) and sy in (2, 3) and sx in (chisel_x, chisel_x + 1) and sx <= sw - 4:
                        c_out = s_shade
                    elif sy == 1 and 3 <= sx <= sw - 4 and g > 0.05:
                        c_out = s_body
                    else:
                        c_out = s_lane if g < 0.18 else s_body
                else:
                    if sy == 1 and 3 <= sx <= sw - 5 and g > 0.05:
                        c_out = s_pave
                    else:
                        c_out = s_body if g > -0.18 else s_lane

            px[x, y] = c_out

    return im


# ==============================================================================
# 3. fm-f18-ter-oak-plank-floor.png — 참나무 시골 마루 바닥
# ==============================================================================

def make_oak_plank_floor() -> Image.Image:
    """64x64 warm staggered country oak floorboards with subtle dowel peg joints.

    Uses long farmhouse boards (2 planks per 64px row, 8px tall) locked strictly to
    floorwood[3..4], cedar[3..4], wood[6], and earth[2..5] for warm cohesive ash-oak.
    Palette span: earth[2] #816e68 (L=55.44) .. earth[5] #ac9c93 (L=70.41)
    => oklab_dl_span = 14.97 <= 17.5.
    """
    w_peg = col("earth", 2)        # #816e68 (L=55.44) countersunk wooden peg & deep seam shadow
    w_seam = col("floorwood", 3)   # #8f6e62 (L=56.76) warm oak plank seam & butt joint
    w_grain = col("cedar", 3)      # #8a746c (L=57.74) subtle oak heartwood grain streak
    w_mellow = col("earth", 3)     # #907d75 (L=60.48) mellow chamfer & grain cushion
    w_warm = col("earth", 4)       # #9d8b82 (L=65.03) aged country oak board tone A
    w_oak = col("wood", 6)         # #a99083 (L=67.23) natural country oak board tone B
    w_cedar = col("cedar", 4)      # #a79286 (L=67.53) ash-oak board tone C
    w_bright = col("floorwood", 4) # #ae9181 (L=67.88) warm sunlit oak plank face D
    w_bevel = col("earth", 5)      # #ac9c93 (L=70.41) soft sunlit top-edge bevel gleam

    grain = _toroidal_grain(64, 64, seed=317, rx=7, ry=0)
    im = Image.new("RGBA", (64, 64), w_oak)
    px = im.load()

    # 8 plank rows x 8px high; y shifted by +3 => horizontal seams at y = 2,10,18,26,34,42,50,58.
    # 2 long staggered boards per row; butt joints strictly avoid {0,15,16,31,32,47,48,63}!
    row_specs: list[tuple[int, int, int]] = [
        (5,  34, 30),  # butt joints at 5, 39
        (25, 30, 34),  # butt joints at 25, 55
        (11, 34, 30),  # butt joints at 11, 45
        (43, 30, 34),  # butt joints at 43, 9
        (19, 34, 30),  # butt joints at 19, 53
        (37, 30, 34),  # butt joints at 37, 3
        (7,  34, 30),  # butt joints at 7, 41
        (53, 30, 34),  # butt joints at 53, 19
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
            bh = h32(row, bi, 349)
            board_tone = bh % 4
            g = grain[y][x]

            hi_s = 4 + (bh % 5)
            hi_e = min(blen - 4, hi_s + 16 + ((bh >> 3) % 6))

            if sy == 7:
                c_out = w_seam if ((x + row * 5) % 6 != 0) else w_grain
            elif bx == 0:
                c_out = w_peg if sy in (0, 6) else w_seam
            elif bx in (2, blen - 2) and sy in (2, 5):
                # Subtle twin wooden dowel pegs near each plank butt end
                c_out = w_peg if sy == 2 else w_seam
            elif bx in (1, blen - 1):
                c_out = w_mellow if sy in (0, 2, 5, 6) else w_warm
            elif sy == 0 and 2 <= bx <= blen - 2:
                if hi_s <= bx <= hi_e:
                    c_out = w_bevel
                else:
                    c_out = w_bright if board_tone in (0, 3) else w_cedar
            elif sy == 6:
                c_out = w_mellow if g < -0.14 else (w_warm if board_tone == 2 else w_oak)
            else:
                # Calm lengthwise horizontal oak woodgrain streaks
                if sy in (3, 4) and g < -0.24 and 5 <= bx <= blen - 5:
                    c_out = w_grain if g < -0.34 else w_mellow
                elif sy == 2 and g > 0.22 and 5 <= bx <= blen - 5:
                    c_out = w_bevel if board_tone == 0 else w_bright
                elif board_tone == 0:
                    c_out = w_bright if g > -0.06 else w_oak
                elif board_tone == 1:
                    c_out = w_cedar if g > -0.08 else w_warm
                elif board_tone == 2:
                    c_out = w_oak if g > 0.08 else w_warm
                else:
                    c_out = w_bright if g > 0.08 else w_cedar

            px[x, y] = c_out

    return im


# ==============================================================================
# 4. fm-f18-ter-cellar-brick-floor.png — 양조장 적벽돌 헤링본 바닥
# ==============================================================================

def make_cellar_brick_floor() -> Image.Image:
    """64x64 muted herringbone brewery cellar / bakery brick floor.

    Uses an exact 16x16 half-brick torus (4x4px sub-blocks shifted by (2, 2))
    partitioned by staircase `s = (bx + by) % 4` into interlocking 8x4 horizontal
    and 4x8 vertical bricks — 100% seamless mod 64 with zero mortar lines on {15,31,47,63}.
    Each individual 7x3 / 3x7 brick maintains a calm coherent kiln-fired hue.

    Palette span: earth[1] #735f5a (L=50.36) .. earth[4] #9d8b82 (L=65.03)
    => oklab_dl_span = 14.67 <= 17.5.
    """
    b_joint = col("earth", 1)      # #735f5a (L=50.36) recessed dusty cellar mortar pocket
    b_kiln = col("rooftile", 3)    # #984b5f (L=51.39) deep kiln-fired burgundy brick shade
    b_red = col("brick", 4)        # #a1515f (L=53.62) classic muted cellar red-brick body A
    b_clay = col("orange", 2)      # #9c5b4a (L=54.12) warm bakery terracotta brick body B
    b_mort = col("earth", 2)       # #816e68 (L=55.44) dusty lime-earth mortar seam
    b_brown = col("floorwood", 3)  # #8f6e62 (L=56.76) weathered earth-brown brick body C
    b_dust = col("earth", 3)       # #907d75 (L=60.48) lime-dusted worn brick bevel cushion
    b_bevel = col("brick", 5)      # #bb767a (L=63.99) sunlit muted rose-brick top bevel
    b_warmhi = col("earth", 4)     # #9d8b82 (L=65.03) sunlit stone-worn brick highlight

    im = Image.new("RGBA", (64, 64), b_red)
    px = im.load()

    # Coherent muted cellar brick palette per individual brick (zero noisy intra-brick speckle)
    brick_profiles: list[tuple[RGBA, RGBA, RGBA]] = [
        # (body, top_bevel, bottom_shade)
        (b_red,   b_bevel,  b_kiln),
        (b_clay,  b_dust,   b_mort),
        (b_red,   b_dust,   b_kiln),
        (b_brown, b_warmhi, b_mort),
        (b_clay,  b_bevel,  b_kiln),
        (b_kiln,  b_red,    b_joint),
    ]

    for y in range(64):
        sy_shift = (y - 2) % 64
        by = sy_shift // 4
        ly = sy_shift % 4

        for x in range(64):
            sx_shift = (x - 2) % 64
            bx = sx_shift // 4
            lx = sx_shift % 4

            s = (bx + by) % 4

            if s in (0, 1):
                # Horizontal 8x4 brick anchored at left half-block
                ax = bx if s == 0 else (bx - 1) % 16
                ay = by
                ux = lx if s == 0 else lx + 4  # 0..7 (7 = right mortar)
                uy = ly                        # 0..3 (3 = bottom mortar)
                bw, bh_px = 8, 4
            else:
                # Vertical 4x8 brick anchored at top half-block
                ax = bx
                ay = by if s == 2 else (by - 1) % 16
                ux = lx                        # 0..3 (3 = right mortar)
                uy = ly if s == 2 else ly + 4  # 0..7 (7 = bottom mortar)
                bw, bh_px = 4, 8

            bh = h32(ax, ay, 457)
            body_c, top_c, shade_c = brick_profiles[bh % len(brick_profiles)]

            is_r_mort = (ux == bw - 1)
            is_b_mort = (uy == bh_px - 1)

            if is_r_mort and is_b_mort:
                c_out = b_joint
            elif is_r_mort or is_b_mort:
                c_out = b_joint if ((ax + ay + ux + uy) % 5 == 0) else b_mort
            elif ux == 0 and uy == 0:
                c_out = b_dust if top_c in (b_bevel, b_warmhi) else top_c
            elif uy == 0 and 1 <= ux <= bw - 3:
                c_out = top_c if ux <= bw - 4 else (b_dust if top_c in (b_bevel, b_warmhi) else body_c)
            elif ux == 0 and 1 <= uy <= bh_px - 3:
                c_out = b_dust if (uy <= 2 and top_c in (b_bevel, b_warmhi)) else body_c
            elif (uy == bh_px - 2 and ux >= 1) or (ux == bw - 2 and uy >= 1):
                c_out = shade_c if (ux == bw - 2 and uy == bh_px - 2) else body_c
            else:
                c_out = body_c

            px[x, y] = c_out

    return im


# ==============================================================================
# Toroidal Seamlessness & Anti-16px-Grid Verification
# ==============================================================================

def _verify_toroidal_and_nongrid(im: Image.Image, fname: str, rgb_to_l: Callable[[int, int, int], float]) -> tuple[float, float]:
    """Assert 100% toroidal continuity across (63->0) and absence of 16px grid-line spikes."""
    px = im.load()
    l_grid = [[rgb_to_l(*px[x, y][:3]) for x in range(64)] for y in range(64)]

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


META_V01: list[dict[str, object]] = [
    {
        "id": "fm-f18-ter-clover-pasture",
        "name": "클로버 들꽃 방목 초지",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["farm-valley", "terrain", "clover", "pasture", "meadow", "blossom"],
        "description": "버들 클러스터 결을 살린 초록 세잎클로버 군락 위로 잔잔한 크림빛 토끼풀 들꽃이 피어난 방목 초지 (64x64 심리스)",
    },
    {
        "id": "fm-f18-ter-flagstone-patio",
        "name": "농장 사암 판석 마당",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["farm-valley", "terrain", "flagstone", "sandstone", "patio", "courtyard"],
        "description": "8px 단 높이의 비정형 사암·강돌 판석을 16px 경계선 없이 엇갈려 깐 농장 마을 마당 포석 바닥 (64x64 심리스)",
    },
    {
        "id": "fm-f18-ter-oak-plank-floor",
        "name": "참나무 시골 마루 바닥",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["farm-valley", "terrain", "indoor", "oak", "plank", "wood-floor"],
        "description": "은은한 나무못(페그) 이음매와 결이 살아 있는 따뜻한 참나무·삼나무 시골 실내 마루 바닥 (64x64 심리스)",
    },
    {
        "id": "fm-f18-ter-cellar-brick-floor",
        "name": "양조장 적벽돌 헤링본 바닥",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["farm-valley", "terrain", "indoor", "brick", "herringbone", "cellar", "bakery"],
        "description": "차분한 테라코타·적벽돌과 흙회반죽 줄눈이 직교 헤링본 무늬로 맞물린 양조장·화덕 빵집 바닥 (64x64 심리스)",
    },
]


def main() -> int:
    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
    from objectgen_v2.palette import _rgb_to_oklab_l100, load_palette, verify_sprite

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    builders: list[tuple[str, Callable[[], Image.Image]]] = [
        ("fm-f18-ter-clover-pasture.png", make_clover_pasture),
        ("fm-f18-ter-flagstone-patio.png", make_flagstone_patio),
        ("fm-f18-ter-oak-plank-floor.png", make_oak_plank_floor),
        ("fm-f18-ter-cellar-brick-floor.png", make_cellar_brick_floor),
    ]

    allowed = load_palette(PALETTE_PATH)
    sig_params = inspect.signature(verify_sprite).parameters

    with tempfile.TemporaryDirectory(prefix="stage_v01_farm_ter_") as tmp_s:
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

        tmp_meta = OUT_ROOT / f".tmp.{os.getpid()}.meta_v01.json"
        tmp_meta.write_text(json.dumps(META_V01, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp_meta, META_PATH)

    print(f"Published 4/4 verified farm-valley terrains -> {PIECES_DIR}")
    print(f"Wrote metadata -> {META_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
