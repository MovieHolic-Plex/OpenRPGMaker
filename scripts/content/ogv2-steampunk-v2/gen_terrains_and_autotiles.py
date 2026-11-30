#!/usr/bin/env python3
"""Part A: Generate 6 seamless 64x64 Steampunk base terrains + 6 halo-free 47-blob 192x64 autotile sheets.

Outputs:
  - tiledata/steampunk-ogv2-v2/terrains/sp-v2-ter-*.png (6 x 64x64, oklab_dl_span <= 20.0, adj_oklab_dl <= 3.2)
  - tiledata/steampunk-ogv2-v2/autotiles/sp-v2-at-*.png (6 x 192x64 = 12x4 cells: 47 canonical shapes + 1 pad)
  - tiledata/steampunk-ogv2-v2/terrains_manifest.json
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parents[2]
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-wizarding-v3"))

from common import (  # noqa: E402
    ALLOWED_RGB,
    BUNDLE_DIR,
    R,
    RGBA,
    TERRAINS_DIR,
    hash2d,
    save_png,
    verify_sprite,
)
import autotile_v3 as AT  # noqa: E402

AUTOTILES_DIR = BUNDLE_DIR / "autotiles"
MANIFEST_PATH = BUNDLE_DIR / "terrains_manifest.json"

BLOBS_47: list[int] = list(AT.CANON)
if len(BLOBS_47) != 47:
    raise RuntimeError(f"Expected 47 canonical blob masks, got {len(BLOBS_47)}")

SHAPE_INDEX_BY_CANON: dict[int, int] = {cm: idx for idx, cm in enumerate(BLOBS_47)}
MASK_TO_SHAPE: list[int] = [SHAPE_INDEX_BY_CANON[AT.canon(m)] for m in range(256)]


# ==============================================================================
# 16x16 Periodic Base Weaves (shared by 64x64 terrains & autotile outer/inner cells
# so every autotile boundary is 100% halo-free and seam-aligned across 16px cells)
# ==============================================================================

_TURF_WEAVE_16: tuple[str, ...] = (
    "0011111121111111",
    "1112111111111111",
    "1111111101001211",
    "0110131110001111",
    "1010120111011010",
    "1011100111001010",
    "1000101111100010",
    "0111100111111110",
    "1010111111112121",
    "1111011112112112",
    "2221111111223112",
    "1111112111122111",
    "1111211111210111",
    "1111112121221111",
    "1111111122111111",
    "1111111111111111",
)


def soot_turf_16(wx: int, wy: int) -> RGBA:
    """Smoky Victorian park grass 16x16 periodic weave (lawn[2..4] + moss[3])."""
    ch = _TURF_WEAVE_16[wy % 16][wx % 16]
    if ch == "0":
        return R("lawn", 2)   # #3d7b39 (L=52.5)
    if ch == "1":
        return R("lawn", 3)   # #4b8c3c (L=57.8)
    if ch == "2":
        return R("moss", 3)   # #768644 (L=59.2)
    return R("lawn", 4)       # #5c9c3d (L=62.8)


_CINDER_WEAVE_16: tuple[str, ...] = (
    "1111221111110011",
    "1111221133110011",
    "1100111122211111",
    "1100111122211111",
    "1111331111111221",
    "2211110001111221",
    "2211110001111111",
    "1111111111331111",
    "1112221111001111",
    "1112221111001111",
    "3311111111111122",
    "0011112211111122",
    "0011112233111111",
    "1111111111000111",
    "1122111111000111",
    "1122111111111111",
)


def coal_cinder_16(wx: int, wy: int) -> RGBA:
    """Compacted coal-ash & warm industrial yard earth 16x16 periodic weave."""
    ch = _CINDER_WEAVE_16[wy % 16][wx % 16]
    if ch == "0":
        return R("tarmac", 2)  # #434151 (L=38.4)
    if ch == "1":
        return R("tarmac", 3)  # #4c4a5a (L=41.7)
    if ch == "2":
        return R("tarmac", 4)  # #565464 (L=45.4)
    return R("earth", 0)       # #604034 (L=40.5)


def soot_cobble_16(wx: int, wy: int) -> RGBA:
    """Beodeul-style 8px-course Victorian granite cobblestone 16x16 periodic weave."""
    lx, ly = wx % 16, wy % 16
    course = ly // 8
    ry = ly % 8
    sx = (lx + (4 if course == 1 else 0)) % 16
    gx = sx // 8
    rx = sx % 8
    mortar = R("tarmac", 4)   # #565464 (L=45.4)
    sh = R("tarmac", 5)       # #615f6e (L=49.3)
    b0 = R("lane", 0)         # #6f6a7c (L=53.5)
    b1 = R("lane", 1)         # #7c7786 (L=57.9)
    b2 = R("lane", 2)         # #85808d (L=60.9)
    hi = R("lane", 3)         # #8d8894 (L=63.5)

    if ry == 7 or rx == 7:
        return mortar
    if (ry in (0, 6)) and (rx in (0, 6)):
        return mortar
    tone = (course + gx) % 2
    if ry == 0 and 1 <= rx <= 4:
        return hi if tone == 0 else b2
    if ry == 6 or rx == 6:
        return sh if (ry == 6 and rx >= 2) else b0
    return b1 if tone == 0 else b0


def red_brick_16(wx: int, wy: int) -> RGBA:
    """90-degree interlocking Victorian herringbone red-brick 16x16 periodic weave."""
    lx, ly = wx % 16, wy % 16
    i_band = ly // 4
    hx0 = (4 * i_band) % 16
    u = (lx - hx0) % 16

    mortar = R("brick", 3)    # #893437 (L=44.6)
    joint_w = R("cha", 3)     # #77423a (L=44.1)
    sh = R("aka", 3)          # #8e3c38 (L=46.6)
    bd0 = R("earth", 1)       # #7e5c44 (L=50.4)
    bd1 = R("cha", 4)         # #95593f (L=52.6)
    hi0 = R("brick", 4)       # #a8503e (L=53.7)
    hi1 = R("aka", 4)         # #ac5640 (L=55.3)

    if u < 8:
        v = ly % 4
        warm = (i_band % 2 == 0)
        if v == 3 and u == 7:
            return R("earth", 0)  # #604034 (L=40.5) T-junction
        if v == 3 or u == 7:
            return mortar if ((u + v) % 3 != 0) else joint_w
        if v == 0:
            return (hi1 if u < 4 else hi0) if warm else (hi0 if u < 5 else bd1)
        if v == 2 and u >= 4:
            return sh
        return (hi0 if (v == 1 and 1 <= u <= 3) else bd1) if warm else (bd1 if v == 1 else bd0)
    else:
        j_col = lx // 4
        vy0 = (4 * j_col + 4) % 16
        vu = lx % 4
        vv = (ly - vy0) % 16
        warm = (j_col % 2 == 1)
        if vu == 3 and vv == 7:
            return R("earth", 0)
        if vu == 3 or vv == 7:
            return mortar if ((vu + vv) % 3 != 0) else joint_w
        if vv == 0 or (vu == 0 and vv < 5):
            return hi0 if warm else bd1
        if vv == 6 or vu == 2:
            return sh if vv == 6 else (bd1 if warm else bd0)
        return bd1 if warm else bd0


def brass_grate_16(wx: int, wy: int) -> RGBA:
    """Industrial cast-iron floorplate with brass corner rivets & diamond tread (16x16)."""
    lx, ly = wx % 16, wy % 16
    seam = R("tarmac", 2)     # #434151 (L=38.4)
    dk = R("tarmac", 3)       # #4c4a5a (L=41.7)
    trim = R("straw", 1)      # #5f5230 (L=44.3)
    mid = R("tarmac", 4)      # #565464 (L=45.4)
    hi = R("tarmac", 5)       # #615f6e (L=49.3)
    st_hi = R("steel", 3)     # #646874 (L=51.8)
    br0 = R("earth", 1)       # #7e5c44 (L=50.4)
    br1 = R("straw", 2)       # #857644 (L=56.8)

    if lx == 15 or ly == 15:
        return seam
    if lx == 0 or ly == 0:
        return hi if (lx < 12 and ly < 12) else mid
    if lx == 14 or ly == 14:
        return dk
    # Brass corner rivets
    if (lx, ly) in ((2, 2), (12, 2), (2, 12), (12, 12)):
        return br1
    if (lx, ly) in ((3, 2), (13, 2), (3, 12), (13, 12), (2, 3), (12, 3)):
        return trim
    # Calm cast-iron plate interior with recessed grate slots & subtle diamond lugs
    if ly in (5, 9) and lx in (4, 5, 9, 10):
        return seam
    if ly in (4, 8) and lx in (4, 5, 9, 10):
        return st_hi
    if (lx, ly) in ((7, 6), (7, 10)):
        return br0
    if (lx, ly) in ((6, 7), (8, 7), (7, 3), (7, 11)):
        return hi
    return mid if ((lx // 4 + ly // 4) % 2 == 0) else dk


def canal_water_16(wx: int, wy: int) -> RGBA:
    """Deep dark-teal industrial canal 16x16 base weave."""
    lx, ly = wx % 16, wy % 16
    w0 = R("navy", 1)         # #181c4c (L=25.5)
    w1 = R("teal", 0)         # #0c2a34 (L=26.8)
    w2 = R("midori", 1)       # #1c3638 (L=31.3)
    w3 = R("teal", 1)         # #144a50 (L=37.7)
    if ly in (4, 12) and 3 <= ((lx + (6 if ly == 12 else 0)) % 16) <= 6:
        return w3
    if ly in (5, 13) and 3 <= ((lx + (6 if ly == 13 else 0)) % 16) <= 6:
        return w0
    band = ((lx // 4) * 3 + (ly // 2) * 5) % 7
    if band in (0, 1):
        return w2
    if band == 2:
        return w0
    return w1


# ==============================================================================
# 6 Seamless 64x64 Toroidal Low-Contrast Base Terrains
# ==============================================================================

def gen_soot_turf() -> Image.Image:
    """1. sp-v2-ter-soot-turf.png (64x64): Smoky Victorian park grass."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    for y in range(64):
        for x in range(64):
            px[x, y] = soot_turf_16(x, y)
    # 2~4px smoky olive & clover leaf clusters safely inside each 16x16 subcell (4..11)
    tufts = [
        (6, 7), (9, 9), (5, 8), (10, 6),
        (8, 7), (6, 10), (9, 8), (6, 6),
        (7, 9), (10, 8), (5, 7), (8, 10),
        (6, 8), (9, 6), (7, 10), (10, 7),
    ]
    c_sh = R("moss", 2)       # #566432 (L=47.9)
    c_dk = R("lawn", 2)       # #3d7b39 (L=52.5)
    c_ol = R("moss", 3)       # #768644 (L=59.2)
    c_hi = R("lawn", 4)       # #5c9c3d (L=62.8)
    for idx, (lx, ly) in enumerate(tufts):
        cx, cy = idx % 4, idx // 4
        xp, yp = cx * 16 + lx, cy * 16 + ly
        px[xp, yp] = c_sh
        px[xp - 1, yp] = c_dk
        px[xp - 1, yp - 1] = c_hi
        px[xp, yp - 1] = c_ol
        if idx % 2 == 0:
            px[xp + 1, yp - 1] = c_hi
    return im


def gen_coal_cinder() -> Image.Image:
    """2. sp-v2-ter-coal-cinder.png (64x64): Compacted coal-ash / industrial yard earth."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    for y in range(64):
        for x in range(64):
            px[x, y] = coal_cinder_16(x, y)
    # Subtle compacted clinker & warm rust-earth granules safely inside 16x16 cells
    c_sh = R("tarmac", 2)     # #434151 (L=38.4)
    c_e1 = R("earth", 1)      # #7e5c44 (L=50.4)
    c_e2 = R("earth", 2)      # #8d6b4f (L=55.5)
    c_t5 = R("tarmac", 5)     # #615f6e (L=49.3)
    clinkers = [
        (6, 6, True), (23, 9, False), (39, 7, True), (55, 10, False),
        (9, 23, False), (25, 22, True), (41, 25, False), (56, 23, True),
        (7, 39, True), (22, 41, False), (38, 38, True), (54, 41, False),
        (8, 55, False), (24, 54, True), (40, 57, False), (55, 55, True),
    ]
    for ox, oy, warm in clinkers:
        px[ox, oy] = c_e2 if warm else c_t5
        px[ox + 1, oy] = c_e1 if warm else R("tarmac", 4)
        px[ox, oy + 1] = c_sh
        px[ox + 1, oy + 1] = c_sh
    return im


def gen_soot_cobble() -> Image.Image:
    """3. sp-v2-ter-soot-cobble.png (64x64): Beodeul-style 8px-course Victorian granite cobblestone."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    for y in range(64):
        for x in range(64):
            px[x, y] = soot_cobble_16(x, y)
    # Subtle warm/cool mineral variation inside interior cobble faces (away from 16x16 cell borders)
    warm_st = R("stone", 2)   # #6d6363 (L=50.9)
    warm_hi = R("stone", 3)   # #928484 (L=62.6)
    cool_md = R("lane", 2)    # #85808d (L=60.9)
    for cy in range(4):
        for cx in range(4):
            ox, oy = cx * 16, cy * 16
            if (cx + cy) % 2 == 0:
                px[ox + 2, oy + 2] = warm_hi
                px[ox + 3, oy + 3] = warm_st
                px[ox + 10, oy + 11] = cool_md
            else:
                px[ox + 10, oy + 2] = warm_hi
                px[ox + 11, oy + 3] = warm_st
                px[ox + 6, oy + 10] = cool_md
    return im


def gen_red_brick_pave() -> Image.Image:
    """4. sp-v2-ter-red-brick-pave.png (64x64): Herringbone weathered Victorian brick plaza."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    for y in range(64):
        for x in range(64):
            px[x, y] = red_brick_16(x, y)
    # Subtle weathered soot & kiln-warmth variation across the 4x4 torus
    soot_fleck = R("earth", 0)   # #604034 (L=40.5)
    moss_fleck = R("moss", 2)    # #566432 (L=47.9)
    kiln_warm = R("aka", 4)      # #ac5640 (L=55.3)
    accents = [
        (5, 5, kiln_warm), (21, 9, soot_fleck), (37, 13, moss_fleck), (53, 5, kiln_warm),
        (13, 21, moss_fleck), (29, 25, kiln_warm), (45, 21, soot_fleck), (61, 29, kiln_warm),
        (5, 37, soot_fleck), (21, 45, kiln_warm), (37, 37, kiln_warm), (53, 43, moss_fleck),
        (11, 53, kiln_warm), (27, 57, moss_fleck), (43, 53, kiln_warm), (59, 61, soot_fleck),
    ]
    for ax, ay, ac in accents:
        px[ax % 64, ay % 64] = ac
    return im


def gen_brass_grate_deck() -> Image.Image:
    """5. sp-v2-ter-brass-grate-deck.png (64x64): Industrial iron/brass floorplate decking."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    for y in range(64):
        for x in range(64):
            px[x, y] = brass_grate_16(x, y)
    # Add alternating inspection hatch / brass nameplate detail in diagonal 16x16 plates
    br_mid = R("earth", 2)       # #8d6b4f (L=55.5)
    br_dk = R("straw", 1)        # #5f5230 (L=44.3)
    st_lo = R("tarmac", 2)       # #434151 (L=38.4)
    for cy in range(4):
        for cx in range(4):
            if (cx + cy) % 2 == 1:
                ox, oy = cx * 16, cy * 16
                # Small tarnished brass serial plate at center (6..9, 6..8)
                for dx in range(6, 10):
                    px[ox + dx, oy + 6] = br_mid
                    px[ox + dx, oy + 7] = br_dk
                px[ox + 6, oy + 8] = st_lo
                px[ox + 9, oy + 8] = st_lo
    return im


def gen_canal_water() -> Image.Image:
    """6. sp-v2-ter-canal-water.png (64x64): Deep industrial canal dark-teal water (blocked)."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    w0 = R("navy", 1)         # #181c4c (L=25.5)
    w1 = R("teal", 0)         # #0c2a34 (L=26.8)
    w2 = R("midori", 1)       # #1c3638 (L=31.3)
    w3 = R("navy", 2)         # #262e6c (L=33.2)
    w4 = R("teal", 1)         # #144a50 (L=37.7)
    w5 = R("midori", 2)       # #2a4e48 (L=39.5)

    for y in range(64):
        for x in range(64):
            swirl = ((x // 4) * 5 + (y // 2) * 7 + ((x + y) // 8) * 3) % 11
            if swirl in (0, 1):
                px[x, y] = w2
            elif swirl == 3:
                px[x, y] = w0
            elif swirl == 6:
                px[x, y] = w3
            else:
                px[x, y] = w1

    # Toroidal horizontal industrial canal wavelets & subtle oil-teal glints
    glints = [
        (5, 6, 5, True), (25, 4, 4, False), (46, 9, 5, True),
        (13, 19, 5, False), (35, 22, 5, True), (53, 26, 4, False),
        (7, 35, 5, True), (29, 38, 4, False), (49, 42, 5, True),
        (16, 51, 5, False), (39, 54, 5, True), (57, 58, 4, False),
    ]
    for gx, gy, ln, sheen in glints:
        for i in range(ln):
            xp = (gx + i) % 64
            px[xp, gy % 64] = w5 if (sheen and 1 <= i <= ln - 2) else w4
            px[xp, (gy + 1) % 64] = w0
    return im


# ==============================================================================
# 6 Halo-Free 47-Shape Blob Autotile Sheets (192x64 = 12x4 cells: 47 + 1 pad)
# ==============================================================================

def _render_autotile_cell(mode: str, m: int) -> Image.Image:
    im = Image.new("RGBA", (16, 16))
    px = im.load()
    assert px is not None

    for ly in range(16):
        for lx in range(16):
            if mode == "cobble-on-turf":
                d, eff = AT._mask_depth(m, lx, ly, 3, 3, 3, 3, amp=0, radius=2.5, seed=5)
                c_hi = R("lane", 4)     # #969199
                c_top = R("lane", 2)    # #85808d
                c_sh = R("tarmac", 2)   # #434151
                c_tuck = R("lawn", 1)   # #2f6a36
                if eff is None or d >= 1.0:
                    px[lx, ly] = R("tarmac", 3) if (eff == "N" and d < 1.8) else soot_cobble_16(lx, ly)
                elif d >= 0.0:
                    px[lx, ly] = c_sh
                elif d >= -2.0:
                    joint = ((lx % 8 == 0) and eff in ("N", "S")) or ((ly % 8 == 0) and eff in ("E", "W"))
                    px[lx, ly] = c_sh if joint else (c_hi if (d < -1.0 and eff in ("N", "W")) else c_top)
                elif d >= -2.8 and eff == "S":
                    px[lx, ly] = c_tuck
                else:
                    px[lx, ly] = soot_turf_16(lx, ly)

            elif mode == "cobble-on-cinder":
                d, eff = AT._mask_depth(m, lx, ly, 3, 3, 3, 3, amp=0, radius=2.5, seed=9)
                c_hi = R("lane", 4)     # #969199
                c_top = R("lane", 2)    # #85808d
                c_sh = R("tarmac", 1)   # #3a3848
                if eff is None or d >= 1.0:
                    px[lx, ly] = R("tarmac", 3) if (eff == "N" and d < 1.8) else soot_cobble_16(lx, ly)
                elif d >= 0.0:
                    px[lx, ly] = c_sh
                elif d >= -2.0:
                    joint = ((lx % 8 == 0) and eff in ("N", "S")) or ((ly % 8 == 0) and eff in ("E", "W"))
                    px[lx, ly] = c_sh if joint else (c_hi if (d < -1.0 and eff in ("N", "W")) else c_top)
                elif d >= -2.8 and eff == "S":
                    px[lx, ly] = c_sh
                else:
                    px[lx, ly] = coal_cinder_16(lx, ly)

            elif mode == "brick-on-cobble":
                d, eff = AT._mask_depth(m, lx, ly, 3, 3, 3, 3, amp=0, radius=2.0, seed=13)
                c_hi = R("stone", 5)    # #c4b8ac dressed sandstone curb highlight
                c_top = R("stone", 3)   # #928484 dressed sandstone curb body
                c_br = R("straw", 3)    # #aa9c5c brass pin accent
                c_sh = R("tarmac", 2)   # #434151 mortar shadow
                if eff is None or d >= 1.0:
                    px[lx, ly] = R("brick", 2) if (eff == "N" and d < 1.8) else red_brick_16(lx, ly)
                elif d >= 0.0:
                    px[lx, ly] = c_sh
                elif d >= -2.0:
                    joint = ((lx % 8 == 0) and eff in ("N", "S")) or ((ly % 8 == 0) and eff in ("E", "W"))
                    pin = ((lx % 8 == 4) and eff in ("N", "S")) or ((ly % 8 == 4) and eff in ("E", "W"))
                    if joint:
                        px[lx, ly] = c_sh
                    elif pin and d >= -1.2:
                        px[lx, ly] = c_br
                    else:
                        px[lx, ly] = c_hi if (d < -1.0 and eff in ("N", "W")) else c_top
                else:
                    px[lx, ly] = soot_cobble_16(lx, ly)

            elif mode == "brass-grate-on-cinder":
                d, eff = AT._mask_depth(m, lx, ly, 3, 3, 3, 3, amp=0, radius=2.0, seed=17)
                c_br_hi = R("yellow", 3)   # #d4ac38 brass rivet glint
                c_br_md = R("straw", 2)    # #857644 tarnished brass angle bar
                c_st_hi = R("steel", 4)    # #848a92 steel bevel
                c_flange = R("asphalt", 1) # #2a2838 cast-iron drop shadow
                if eff is None or d >= 1.0:
                    px[lx, ly] = R("tarmac", 2) if (eff == "N" and d < 1.8) else brass_grate_16(lx, ly)
                elif d >= 0.0:
                    px[lx, ly] = R("tarmac", 1)
                elif d >= -2.0:
                    rivet = ((lx % 4 == 2) and eff in ("N", "S")) or ((ly % 4 == 2) and eff in ("E", "W"))
                    if rivet and d >= -1.2:
                        px[lx, ly] = c_br_hi
                    elif d < -1.0 and eff in ("N", "W"):
                        px[lx, ly] = c_st_hi
                    else:
                        px[lx, ly] = c_br_md
                elif d >= -2.8 and eff in ("S", "E"):
                    px[lx, ly] = c_flange
                else:
                    px[lx, ly] = coal_cinder_16(lx, ly)

            elif mode == "cinder-on-turf":
                d, eff = AT._mask_depth(m, lx, ly, 3, 2, 2, 2, amp=2, radius=4.0, seed=29)
                if eff is None or d >= 1.2:
                    px[lx, ly] = coal_cinder_16(lx, ly)
                elif d >= 0.0:
                    px[lx, ly] = R("tarmac", 1) if eff in ("N", "W") else R("earth", 0)
                else:
                    e = -d
                    if e <= 1.4:
                        px[lx, ly] = R("moss", 2) if eff in ("N", "W") else R("lawn", 2)
                    else:
                        px[lx, ly] = soot_turf_16(lx, ly)

            elif mode == "canal-on-cobble":
                # Recessed 3/4 Victorian masonry quay wall dropping into dark-teal canal water!
                d, eff = AT._mask_depth(m, lx, ly, 3, 3, 2, 3, amp=0, radius=2.5, seed=37)
                c_cop_hi = R("lane", 4)     # #969199 granite coping highlight
                c_cop_md = R("lane", 2)     # #85808d granite coping top
                c_cop_jt = R("tarmac", 2)   # #434151 coping mortar joint
                c_wall_dk = R("asphalt", 1) # #2a2838 recessed quay shadow
                c_wall_md = R("tarmac", 1)  # #3a3848 vertical masonry face
                c_wall_br = R("brick", 2)   # #6b2c2b damp brickwork course
                c_algae = R("midori", 1)    # #1c3638 waterline moss/algae
                c_foam = R("teal", 2)       # #20706c canal waterline ripple
                if eff is None:
                    px[lx, ly] = canal_water_16(lx, ly)
                elif d < -2.0:
                    px[lx, ly] = soot_cobble_16(lx, ly)
                elif d < 0.0:
                    # Raised stone quay coping wall around canal rim
                    joint = ((lx % 8 == 0) and eff in ("N", "S")) or ((ly % 8 == 0) and eff in ("E", "W"))
                    ring = (lx == 4 and eff == "N" and d >= -1.0)
                    if joint:
                        px[lx, ly] = c_cop_jt
                    elif ring:
                        px[lx, ly] = R("straw", 3)  # brass mooring ring glint
                    else:
                        px[lx, ly] = c_cop_hi if (d < -1.0 and eff in ("N", "W")) else c_cop_md
                else:
                    # Inside canal basin (d >= 0.0): show vertical masonry drop on North wall!
                    if eff == "N":
                        vjoint = (lx % 6 == 0)
                        if d < 1.2:
                            px[lx, ly] = c_wall_dk if vjoint else (c_wall_br if (lx // 6) % 2 == 0 else c_wall_md)
                        elif d < 2.3:
                            px[lx, ly] = c_wall_dk if vjoint else c_algae
                        elif d < 3.2:
                            px[lx, ly] = c_foam if ((lx + ly) % 3 != 0) else R("teal", 1)
                        else:
                            px[lx, ly] = canal_water_16(lx, ly)
                    elif eff in ("W", "E"):
                        if d < 1.1:
                            px[lx, ly] = c_wall_dk
                        elif d < 2.1:
                            px[lx, ly] = R("navy", 0)
                        else:
                            px[lx, ly] = canal_water_16(lx, ly)
                    else:  # eff == "S"
                        if d < 0.9:
                            px[lx, ly] = c_wall_dk
                        elif d < 1.7:
                            px[lx, ly] = R("teal", 1)
                        else:
                            px[lx, ly] = canal_water_16(lx, ly)
            else:
                raise ValueError(f"Unknown autotile mode: {mode}")

    return im


def _render_pad_cell(outside_fn) -> Image.Image:
    im = Image.new("RGBA", (16, 16))
    px = im.load()
    assert px is not None
    for ly in range(16):
        for lx in range(16):
            px[lx, ly] = outside_fn(lx, ly)
    return im


def build_blob47_sheet(mode: str, outside_fn) -> Image.Image:
    """Assemble 192x64 (12x4 = 48 cells) sheet: cells 0..46 = BLOBS_47, cell 47 = pad outer weave."""
    sheet = Image.new("RGBA", (12 * 16, 4 * 16))
    for idx, cm in enumerate(BLOBS_47):
        cell = _render_autotile_cell(mode, cm)
        cx, cy = idx % 12, idx // 12
        sheet.paste(cell, (cx * 16, cy * 16))
    pad = _render_pad_cell(outside_fn)
    sheet.paste(pad, (11 * 16, 3 * 16))
    return sheet


def _write_json_atomic(path: Path, doc: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".json", dir=str(path.parent))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        tmp_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp_path, path)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def main() -> None:
    TERRAINS_DIR.mkdir(parents=True, exist_ok=True)
    AUTOTILES_DIR.mkdir(parents=True, exist_ok=True)

    terrain_specs = [
        ("sp-v2-ter-soot-turf", "연기 낀 빅토리아 공원 잔디", "passable", 20.0, gen_soot_turf),
        ("sp-v2-ter-coal-cinder", "다져진 석탄재·공업 마당 흙바닥", "passable", 20.0, gen_coal_cinder),
        ("sp-v2-ter-soot-cobble", "그을음 낀 빅토리아 화강암 포석", "passable", 20.0, gen_soot_cobble),
        ("sp-v2-ter-red-brick-pave", "헤링본 적벽돌 광장 포장", "passable", 19.0, gen_red_brick_pave),
        ("sp-v2-ter-brass-grate-deck", "리벳 강철·황동 격자 바닥판", "passable", 19.5, gen_brass_grate_deck),
        ("sp-v2-ter-canal-water", "공업 운하 심연 청록 수면", "blocked", 18.0, gen_canal_water),
    ]

    terrain_entries = []
    for tid, ko_name, passage, max_dl, fn in terrain_specs:
        im = fn()
        out_path = save_png(im, f"{tid}.png", out_dir=TERRAINS_DIR)
        rep = verify_sprite(
            out_path,
            ALLOWED_RGB,
            forbid_pure_black=True,
            max_oklab_dl=max_dl,
            max_adj_dl=3.2,
        )
        if not rep.ok:
            raise RuntimeError(f"Terrain {tid} failed low-contrast check: {rep.errors}")
        print(
            f"[terrain]  {tid:28s} 64x64 PASS dL={rep.oklab_dl_span:5.2f} (<= {max_dl:.1f}) "
            f"adj={rep.adj_oklab_dl:4.2f} colors={rep.unique_colors}"
        )
        terrain_entries.append({
            "id": tid,
            "file": f"{tid}.png",
            "path": f"tiledata/steampunk-ogv2-v2/terrains/{tid}.png",
            "ko": ko_name,
            "width": 64,
            "height": 64,
            "cols": 4,
            "rows": 4,
            "passage": passage,
            "role": "water" if passage == "blocked" else "terrain",
            "oklabDlSpan": round(rep.oklab_dl_span, 2),
            "adjOklabDl": round(rep.adj_oklab_dl, 2),
            "pixelSha256": rep.pixel_sha256,
        })

    autotile_specs = [
        (
            "sp-v2-at-cobble-on-turf",
            "cobble-on-turf",
            "화강암 연석 포석길 (공원 잔디 위)",
            "sp-v2-ter-soot-cobble",
            "sp-v2-ter-soot-turf",
            soot_turf_16,
            "passable",
        ),
        (
            "sp-v2-at-cobble-on-cinder",
            "cobble-on-cinder",
            "화강암 연석 포석길 (석탄재 마당 위)",
            "sp-v2-ter-soot-cobble",
            "sp-v2-ter-coal-cinder",
            coal_cinder_16,
            "passable",
        ),
        (
            "sp-v2-at-brick-on-cobble",
            "brick-on-cobble",
            "빅토리아 적벽돌 광장 (화강암 포석 위)",
            "sp-v2-ter-red-brick-pave",
            "sp-v2-ter-soot-cobble",
            soot_cobble_16,
            "passable",
        ),
        (
            "sp-v2-at-brass-grate-on-cinder",
            "brass-grate-on-cinder",
            "강철·황동 격자 보행판 (석탄재 마당 위)",
            "sp-v2-ter-brass-grate-deck",
            "sp-v2-ter-coal-cinder",
            coal_cinder_16,
            "passable",
        ),
        (
            "sp-v2-at-cinder-on-turf",
            "cinder-on-turf",
            "석탄재 공업 오솔길 (공원 잔디 위)",
            "sp-v2-ter-coal-cinder",
            "sp-v2-ter-soot-turf",
            soot_turf_16,
            "passable",
        ),
        (
            "sp-v2-at-canal-on-cobble",
            "canal-on-cobble",
            "석조 안벽 공업 운하 수로 (화강암 포석 위)",
            "sp-v2-ter-canal-water",
            "sp-v2-ter-soot-cobble",
            soot_cobble_16,
            "blocked",
        ),
    ]

    autotile_entries = []
    for at_id, mode, ko_name, in_ter, out_ter, out_fn, passage in autotile_specs:
        sheet = build_blob47_sheet(mode, out_fn)
        out_path = save_png(sheet, f"{at_id}.png", out_dir=AUTOTILES_DIR)
        rep = verify_sprite(out_path, ALLOWED_RGB, forbid_pure_black=True)
        if not rep.ok or rep.opaque_pixels != 192 * 64:
            raise RuntimeError(f"Autotile {at_id} failed verification: opaque={rep.opaque_pixels} errors={rep.errors}")
        print(
            f"[autotile] {at_id:30s} 192x64 (12x4) PASS colors={rep.unique_colors:2d} "
            f"dL={rep.oklab_dl_span:5.2f} passage={passage}"
        )
        autotile_entries.append({
            "id": at_id,
            "file": f"{at_id}.png",
            "path": f"tiledata/steampunk-ogv2-v2/autotiles/{at_id}.png",
            "ko": ko_name,
            "insideTerrain": in_ter,
            "outsideTerrain": out_ter,
            "passage": passage,
            "role": "water" if passage == "blocked" else "terrain",
            "width": 192,
            "height": 64,
            "cols": 12,
            "rows": 4,
            "shapeCount": 47,
            "padCellIndex": 47,
            "blobs47": BLOBS_47,
            "maskToShape": MASK_TO_SHAPE,
            "pixelSha256": rep.pixel_sha256,
        })

    manifest = {
        "schema": "steampunk-ogv2-v2-terrains/1",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
        "tileSize": 16,
        "blobs47": BLOBS_47,
        "maskToShape": MASK_TO_SHAPE,
        "maskToShapeMap": {str(m): MASK_TO_SHAPE[m] for m in range(256)},
        "variantMapCanon": {str(m): AT.canon(m) for m in range(256)},
        "terrains": terrain_entries,
        "autotiles": autotile_entries,
    }
    _write_json_atomic(MANIFEST_PATH, manifest)
    print(f"Wrote {MANIFEST_PATH} ({len(terrain_entries)} terrains, {len(autotile_entries)} autotiles)")


if __name__ == "__main__":
    main()
