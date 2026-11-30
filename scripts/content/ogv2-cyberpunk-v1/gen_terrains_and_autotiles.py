#!/usr/bin/env python3
"""Generate Cyberpunk Neon City v1 outdoor seamless 64x64 low-contrast terrains
and 6 halo-free 47-shape blob autotile sheets (192x64 = 12x4 cells).

Outputs:
  - tiledata/cyberpunk-ogv2-v1/terrains/*.png (6 x 64x64, dL <= 20.0, adj <= 3.2)
  - tiledata/cyberpunk-ogv2-v1/autotiles/*.png (6 x 192x64, 47 canonical shapes + out_cell)
  - tiledata/cyberpunk-ogv2-v1/terrains_manifest.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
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

AUTOTILES_DIR = BUNDLE_DIR / "autotiles"
MANIFEST_PATH = BUNDLE_DIR / "terrains_manifest.json"
TILE_SIZE = 16
AT_COLS = 12
AT_ROWS = 4

DIRS: dict[str, int] = {
    "N": 1,
    "E": 2,
    "S": 4,
    "W": 8,
    "NE": 16,
    "SE": 32,
    "SW": 64,
    "NW": 128,
}

SHAPES: tuple[list[int], ...] = (
    [0, 0, 0, 1, 1, 2, 2, 1, 1, 0, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 1, 0, 0, 1, 2, 1, 1, 0, 0, 0],
    [0, 0, 0, 1, 2, 1, 1, 0, 1, 1, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 1, 2, 2, 1, 1, 1, 1, 0, 0, 0, 0],
)


def canon(m: int) -> int:
    """Collapse an 8-neighbor mask (0..255) into one of the 47 canonical blob masks."""
    n, e, s, w = m & 1, m & 2, m & 4, m & 8
    out = m & 15
    if n and e:
        out |= m & 16
    if s and e:
        out |= m & 32
    if s and w:
        out |= m & 64
    if n and w:
        out |= m & 128
    return out


CANON: list[int] = sorted({canon(m) for m in range(256)})
if len(CANON) != 47:
    raise RuntimeError(f"Expected 47 canonical masks, got {len(CANON)}")
CANON_INDEX: dict[int, int] = {cm: idx for idx, cm in enumerate(CANON)}


# ---------------------------------------------------------------------------
# 16x16 Periodic Base Weaves (shared between base terrains & autotile outsides)
# ---------------------------------------------------------------------------

TARMAC_WEAVE_16: tuple[str, ...] = (
    "1122211112232111",
    "1122111122332111",
    "1221100112221122",
    "1211001111111222",
    "1111111221112232",
    "2211112242111221",
    "2211122422111111",
    "1111112211100111",
    "1122321111001121",
    "1123321111111221",
    "1112211122111221",
    "0111111222211110",
    "0111221122111110",
    "1112221111122111",
    "1122321111224211",
    "1112211111122111",
)

TURF_WEAVE_16: tuple[str, ...] = (
    "1112211111121111",
    "1122211001122111",
    "1112110011112111",
    "1111111112211101",
    "2111223112211001",
    "2211232111111111",
    "1111121111001112",
    "1101111110011122",
    "1001112211111121",
    "1111122321111111",
    "1121112211122111",
    "1221111111223211",
    "1121100111122111",
    "1111001111111121",
    "1111111221111221",
    "1111111221111111",
)


def wet_tarmac_weave_16(wx: int, wy: int) -> RGBA:
    """16x16 periodic rain-dampened asphalt weave (tarmac[0..3] + kawara[2] cool sheen)."""
    ch = TARMAC_WEAVE_16[wy % 16][wx % 16]
    if ch == "0":
        return R("tarmac", 0)
    if ch == "1":
        return R("tarmac", 1)
    if ch == "2":
        return R("tarmac", 2)
    if ch == "3":
        return R("tarmac", 3)
    return R("kawara", 2)


def cyber_pavement_weave_16(wx: int, wy: int) -> RGBA:
    """16x16 periodic staggered architectural slate/polymer sidewalk slabs on `lane` ramp."""
    lx, ly = wx % 16, wy % 16
    row = ly // 8
    ry = ly % 8
    sx = (lx + (4 if row == 1 else 0)) % 8
    mrt = R("lane", 0)
    lo = R("lane", 1)
    b1 = R("lane", 2)
    b2 = R("lane", 3)
    hi = R("lane", 4)
    if ry == 7 or sx == 7:
        return mrt if (lx + ly) % 3 != 0 else lo
    if (ry in (0, 6)) and (sx in (0, 6)):
        return lo
    if ry == 0 and 1 <= sx <= 4:
        return hi
    if ry == 6 or sx == 6:
        return lo
    return b2 if ((row + (lx + (4 if row == 1 else 0)) // 8) % 2 == 0) else b1


def synth_turf_weave_16(wx: int, wy: int) -> RGBA:
    """16x16 periodic dark-emerald synthetic/bio-moss turf (`teal[2]` + `lawn[2..4]`)."""
    ch = TURF_WEAVE_16[wy % 16][wx % 16]
    if ch == "0":
        return R("teal", 2)
    if ch == "1":
        return R("lawn", 2)
    if ch == "2":
        return R("lawn", 3)
    return R("lawn", 4)


# ---------------------------------------------------------------------------
# 6 Outdoor 64x64 Seamless Low-Contrast Terrains
# ---------------------------------------------------------------------------


def gen_wet_tarmac() -> Image.Image:
    """cp-v1-ter-wet-tarmac: Dark rain-dampened urban asphalt (16x16 periodic base + subtle puddles)."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    for y in range(64):
        for x in range(64):
            px[x, y] = wet_tarmac_weave_16(x, y)

    # Interior-safe damp sheen patches (strictly inside 3..12 of each 16x16 cell so borders stay 16x16-periodic)
    puddles = [
        (0, 0, 5, 6, 5, 3),
        (2, 0, 6, 8, 4, 3),
        (1, 1, 5, 7, 5, 3),
        (3, 1, 6, 6, 4, 4),
        (0, 2, 6, 8, 5, 3),
        (2, 2, 5, 6, 5, 3),
        (1, 3, 6, 7, 4, 3),
        (3, 3, 5, 8, 5, 3),
    ]
    c_deep = R("tarmac", 0)
    c_cool = R("kawara", 1)
    c_glint = R("tarmac", 4)
    for cx, cy, lx0, ly0, pw, ph in puddles:
        for dy in range(ph):
            for dx in range(pw):
                if (dx in (0, pw - 1)) and (dy in (0, ph - 1)):
                    continue
                xp = cx * 16 + lx0 + dx
                yp = cy * 16 + ly0 + dy
                if dy == 0 and 1 <= dx <= pw - 2:
                    px[xp, yp] = c_glint if dx == 2 else R("kawara", 2)
                elif dy == ph - 1:
                    px[xp, yp] = c_deep
                else:
                    px[xp, yp] = c_cool if (dx + dy) % 2 == 0 else c_deep
    return im


def gen_cyber_pavement() -> Image.Image:
    """cp-v1-ter-cyber-pavement: Beodeul-style staggered architectural slate/polymer sidewalk slabs."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    for y in range(64):
        for x in range(64):
            px[x, y] = cyber_pavement_weave_16(x, y)

    # Subtle 64x64 macro slab tone variation inside slab interiors (keeps 16x16 seam compatibility)
    c_hi2 = R("lane", 5)
    c_mid = R("pavement", 4)
    accents = [(1, 0), (3, 0), (0, 1), (2, 2), (3, 2), (1, 3)]
    for cx, cy in accents:
        ox, oy = cx * 16 + 5, cy * 16 + 1
        px[ox, oy] = c_hi2
        px[ox + 1, oy] = c_hi2
        px[ox, oy + 2] = c_mid
        px[ox + 1, oy + 2] = c_mid
    return im


def gen_kowloon_concrete() -> Image.Image:
    """cp-v1-ter-kowloon-concrete: Weathered back-alley concrete flagstones (dL <= 18)."""
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    assert px is not None
    mortar = R("concrete", 2)     # L=53.8
    damp = R("earth", 2)          # L=55.5
    lo = R("pavement", 3)         # L=55.8
    b1 = R("lane", 1)             # L=57.9
    b2 = R("lane", 2)             # L=60.9
    warm = R("earth", 3)          # L=60.4
    b3 = R("concrete", 3)         # L=64.2
    hi = R("lane", 4)             # L=66.3

    for y in range(h):
        for x in range(w):
            px[x, y] = mortar if (hash2d(x, y, 11) % 4 != 0) else damp

    row_joints = [
        [(2, 18, "a"), (18, 33, "b"), (33, 50, "c"), (50, 66, "a")],
        [(10, 26, "b"), (26, 42, "a"), (42, 56, "c"), (56, 74, "b")],
        [(4, 20, "c"), (20, 37, "a"), (37, 51, "b"), (51, 68, "a")],
        [(12, 27, "a"), (27, 44, "c"), (44, 58, "b"), (58, 76, "a")],
        [(1, 17, "b"), (17, 34, "a"), (34, 49, "c"), (49, 65, "b")],
        [(9, 24, "a"), (24, 40, "b"), (40, 55, "a"), (55, 73, "c")],
        [(3, 19, "c"), (19, 35, "b"), (35, 50, "a"), (50, 67, "b")],
        [(11, 27, "a"), (27, 42, "c"), (42, 57, "b"), (57, 75, "a")],
    ]
    fams = {
        "a": (hi, b3, b2, b1),
        "b": (b3, b2, b1, lo),
        "c": (b3, b2, warm, lo),
    }
    for r, segs in enumerate(row_joints):
        y0 = r * 8
        sh = 7
        for x0, x1, fam in segs:
            sw = x1 - x0 - 1
            c_hi, c_b1, c_b2, c_lo = fams[fam]
            for dy in range(sh):
                for dx in range(sw):
                    if (dy in (0, sh - 1)) and (dx in (0, sw - 1)):
                        continue
                    xp, yp = (x0 + dx) % w, (y0 + dy) % h
                    if dy == 0 and 1 <= dx <= sw // 2:
                        c = c_hi
                    elif dy == sh - 1 or dx == sw - 1:
                        c = c_lo
                    else:
                        n = hash2d(xp, yp, 37) % 7
                        c = c_b1 if n in (0, 1) else (c_b2 if n in (2, 3, 4) else c_lo)
                    px[xp, yp] = c

    # Subtle weathered hairline cracks inside 4 slabs
    for cx, cy in ((8, 11), (38, 19), (22, 43), (53, 51)):
        px[cx % 64, cy % 64] = mortar
        px[(cx + 1) % 64, (cy + 1) % 64] = lo
        px[(cx + 2) % 64, (cy + 1) % 64] = damp
    return im


def gen_steel_catwalk() -> Image.Image:
    """cp-v1-ter-steel-catwalk: Subtle industrial diamond-plate / tech deck (dL <= 18.5, adj <= 3.2)."""
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    assert px is not None
    seam = R("tarmac", 1)         # L=34.9
    sh = R("tarmac", 2)           # L=38.4
    base_a = R("ibushi", 2)       # L=39.9
    base_b = R("steel", 2)        # L=41.3
    mid = R("tarmac", 3)          # L=41.7
    tread = R("tarmac", 4)        # L=45.4
    rim_hi = R("kawara", 3)       # L=47.2
    bolt_hi = R("tarmac", 5)      # L=49.3

    for y in range(h):
        for x in range(w):
            # 16x16 bolted deck panels with staggered X offset every row of panels
            py = y % 16
            px_off = (x + (8 if (y // 16) % 2 == 1 else 0)) % 16
            if py == 15 or px_off == 15:
                c = seam
            elif py == 0 and 1 <= px_off <= 13:
                c = rim_hi if px_off <= 7 else tread
            elif px_off == 0 and 1 <= py <= 13:
                c = tread
            elif py == 14 or px_off == 14:
                c = sh
            else:
                c = base_b if ((x // 16 + y // 16) % 2 == 0) else base_a
                # Calm spaced diamond-plate chevrons (2px soft ribs, low contrast)
                gx, gy = px_off - 3, py - 3
                if 0 <= gx <= 9 and 0 <= gy <= 8:
                    if gx in (1, 6) and gy in (1, 5):
                        c = tread
                    elif gx in (2, 7) and gy in (1, 5):
                        c = mid
                    elif gx in (2, 7) and gy in (2, 6):
                        c = sh
            # Corner recessed rivets
            if px_off in (2, 12) and py in (2, 12):
                c = bolt_hi if py == 2 else sh
            px[x, y] = c
    return im


def gen_synth_turf() -> Image.Image:
    """cp-v1-ter-synth-turf: Corporate plaza dark-emerald synthetic/bio-moss turf (16x16 periodic!)."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    # Strictly 16x16 periodic so any tile alignment matches autotile interiors & borders seamlessly
    c_sh = R("teal", 2)           # L=49.7
    c_mid = R("midori", 4)        # L=58.3
    c_hi = R("green", 3)          # L=60.8
    for y in range(64):
        for x in range(64):
            c = synth_turf_weave_16(x, y)
            lx, ly = x % 16, y % 16
            if (lx, ly) in ((5, 5), (12, 11)):
                c = c_hi
            elif (lx, ly) in ((5, 6), (12, 12)):
                c = c_sh
            elif (lx, ly) in ((6, 5), (11, 11)):
                c = c_mid
            px[x, y] = c
    return im


def gen_neon_canal() -> Image.Image:
    """cp-v1-ter-neon-canal: Deep dark coolant/rain-drainage canal water (blocked, dL <= 18)."""
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    assert px is not None
    w_deep = R("teal", 0)         # L=26.8
    w_dark = R("glass", 1)        # L=28.6
    w_mid = R("navy", 2)          # L=33.2
    w_cool = R("tile", 1)         # L=34.6
    w_teal = R("teal", 1)         # L=37.7
    w_glint = R("glass", 2)       # L=39.0

    for y in range(h):
        for x in range(w):
            band = ((x // 4) * 3 + (y // 2) * 5) % 9
            if band in (0, 1):
                c = w_deep
            elif band in (2, 3, 4, 5):
                c = w_dark
            elif band in (6, 7):
                c = w_mid
            else:
                c = w_cool
            px[x, y] = c

    # Smooth horizontal coolant wavelets (toroidal)
    ripples = [
        (5, 6, 5), (27, 5, 4), (48, 9, 5),
        (14, 19, 5), (36, 22, 4), (55, 26, 4),
        (7, 35, 5), (29, 38, 5), (50, 42, 4),
        (17, 51, 5), (40, 55, 5), (58, 59, 4),
    ]
    for rx, ry, ln in ripples:
        for i in range(ln):
            xp = (rx + i) % w
            px[xp, ry % h] = w_glint if 1 <= i <= ln - 2 else w_teal
            px[xp, (ry + 1) % h] = w_deep
    return im


# ---------------------------------------------------------------------------
# 47-Shape Blob Autotile Synthesizer (192x64 = 12x4 cells, zero halo)
# ---------------------------------------------------------------------------


def _mask_depth(
    m: int,
    lx: int,
    ly: int,
    inset_n: int = 3,
    inset_e: int = 3,
    inset_s: int = 3,
    inset_w: int = 3,
    amp: int = 0,
    radius: float = 2.5,
    seed: int = 7,
) -> tuple[float, str | None]:
    out = {k for k, bit in DIRS.items() if not (m & bit)}
    ins = {"N": inset_n, "E": inset_e, "S": inset_s, "W": inset_w}
    best_d = 99.0
    best_eff: str | None = None
    cx, cy = lx + 0.5, ly + 0.5

    for side in ("N", "E", "S", "W"):
        if side not in out:
            continue
        if side == "N":
            sv, along = cy, lx
        elif side == "S":
            sv, along = 16.0 - cy, lx
        elif side == "W":
            sv, along = cx, ly
        else:
            sv, along = 16.0 - cx, ly
        bmp = min(amp, SHAPES[("NESW".index(side) + seed) % 4][along]) if amp > 0 else 0
        d = sv - (ins[side] + bmp)
        if d < best_d:
            best_d, best_eff = d, side

    for a, b in (("N", "W"), ("N", "E"), ("S", "W"), ("S", "E")):
        if a in out and b in out:
            ccx = ins["W"] + radius if b == "W" else 16.0 - ins["E"] - radius
            ccy = ins["N"] + radius if a == "N" else 16.0 - ins["S"] - radius
            if (cx < ccx if b == "W" else cx > ccx) and (cy < ccy if a == "N" else cy > ccy):
                d = radius - math.hypot(cx - ccx, cy - ccy)
                if d < best_d:
                    best_d = d
                    best_eff = a if abs(cy - ccy) >= abs(cx - ccx) else b

    for diag in ("NE", "NW", "SE", "SW"):
        v, h = diag[0], diag[1]
        if diag not in out or v in out or h in out:
            continue
        qx = 16.0 - ins["E"] if h == "E" else float(ins["W"])
        qy = float(ins["N"]) if v == "N" else 16.0 - ins["S"]
        dx = (qx - cx) if h == "E" else (cx - qx)
        dy = (cy - qy) if v == "N" else (qy - cy)
        if dx > 0 and dy > 0:
            d = math.hypot(dx, dy) - 1.2
            eff = v if dy < dx else h
        elif dx > 0:
            d, eff = dx, h
        elif dy > 0:
            d, eff = dy, v
        else:
            d = -min(-dx, -dy)
            eff = v if -dy < -dx else h
        if d < best_d:
            best_d, best_eff = d, eff

    return best_d, best_eff


def _plaza_inner_16(lx: int, ly: int) -> RGBA:
    """Corporate geometric plaza tile interior (sleek slate slabs + subtle teal inlay)."""
    gx, gy = lx % 8, ly % 8
    if gx == 7 or gy == 7:
        return R("kawara", 2)
    if (lx in (7, 8)) and (ly in (7, 8)):
        return R("teal", 2)
    if gy == 0 and 1 <= gx <= 5:
        return R("kawara", 5)
    if gx == 0 and 1 <= gy <= 5:
        return R("kawara", 4)
    return R("kawara", 3) if ((lx // 8 + ly // 8) % 2 == 0) else R("tile", 3)


def build_autotile_sheet_192x64(
    mode: str,
    inside_64: Image.Image,
) -> Image.Image:
    """Synthesize a 192x64 (12x4) 47-blob autotile sheet + slot 47 outer reference cell."""
    sheet = Image.new("RGBA", (AT_COLS * TILE_SIZE, AT_ROWS * TILE_SIZE))

    outer_fn = (
        cyber_pavement_weave_16
        if mode in ("plaza-on-sidewalk", "turf-on-sidewalk")
        else wet_tarmac_weave_16
    )

    for shape_idx, m in enumerate(CANON):
        cell = Image.new("RGBA", (TILE_SIZE, TILE_SIZE))
        px = cell.load()
        assert px is not None
        for ly in range(TILE_SIZE):
            for lx in range(TILE_SIZE):
                if mode == "sidewalk-on-tarmac":
                    # Raised 3D polymer sidewalk + cyan-steel curb edge over wet-tarmac
                    d, eff = _mask_depth(m, lx, ly, 3, 3, 3, 3, amp=0, radius=2.2, seed=3)
                    joint = ((lx % 8 == 0) and eff in ("N", "S")) or ((ly % 8 == 0) and eff in ("E", "W"))
                    if eff is None or d >= 1.0:
                        px[lx, ly] = cyber_pavement_weave_16(lx, ly)
                    elif d >= 0.0:
                        px[lx, ly] = R("lane", 5) if eff in ("N", "W") else R("lane", 1)
                    elif d >= -1.0:
                        px[lx, ly] = R("steel", 2) if joint else (R("glass", 5) if eff == "N" else R("tile", 4))
                    elif d >= -2.2:
                        if eff == "S":
                            px[lx, ly] = R("steel", 1) if d >= -1.6 else R("ink", 0)
                        else:
                            px[lx, ly] = R("steel", 2) if not joint else R("steel", 1)
                    else:
                        px[lx, ly] = outer_fn(lx, ly)

                elif mode == "alley-on-tarmac":
                    # Weathered Kowloon concrete paving + jointed stone curb over wet-tarmac
                    d, eff = _mask_depth(m, lx, ly, 3, 3, 2, 3, amp=1, radius=2.8, seed=13)
                    joint = ((lx % 8 == 3) and eff in ("N", "S")) or ((ly % 8 == 3) and eff in ("E", "W"))
                    if eff is None or d >= 1.0:
                        px[lx, ly] = inside_64.getpixel((lx + 16, ly + 16))
                    elif d >= 0.0:
                        px[lx, ly] = R("concrete", 4) if eff in ("N", "W") else R("concrete", 2)
                    elif d >= -1.8:
                        if joint:
                            px[lx, ly] = R("concrete", 1)
                        elif eff == "S":
                            px[lx, ly] = R("concrete", 1) if d >= -1.0 else R("tarmac", 0)
                        else:
                            px[lx, ly] = R("concrete", 3) if eff in ("N", "W") else R("concrete", 2)
                    else:
                        px[lx, ly] = outer_fn(lx, ly)

                elif mode == "catwalk-on-tarmac":
                    # Raised steel catwalk deck + riveted dark-steel frame & amber hazard glint over wet-tarmac
                    d, eff = _mask_depth(m, lx, ly, 2, 2, 3, 2, amp=0, radius=1.8, seed=21)
                    bolt = ((lx % 4 == 1) and eff in ("N", "S")) or ((ly % 4 == 1) and eff in ("E", "W"))
                    hazard = ((lx + ly) % 4 < 2)
                    if eff is None or d >= 1.0:
                        px[lx, ly] = inside_64.getpixel((lx, ly))
                    elif d >= 0.0:
                        px[lx, ly] = R("steel", 4) if eff in ("N", "W") else R("steel", 2)
                    elif d >= -1.2:
                        if eff == "S" and hazard:
                            px[lx, ly] = R("yellow", 2)
                        else:
                            px[lx, ly] = R("steel", 5) if bolt else R("steel", 2)
                    elif d >= -2.3 and eff == "S":
                        px[lx, ly] = R("kuro", 1)
                    else:
                        px[lx, ly] = outer_fn(lx, ly)

                elif mode == "plaza-on-sidewalk":
                    # Corporate geometric plaza tile + brushed brass/teal border inlay over cyber-pavement
                    d, eff = _mask_depth(m, lx, ly, 2, 2, 2, 2, amp=0, radius=2.0, seed=7)
                    if eff is None or d >= 1.0:
                        px[lx, ly] = _plaza_inner_16(lx, ly)
                    elif d >= 0.0:
                        px[lx, ly] = R("teal", 3) if ((lx + ly) % 4 == 0) else R("yellow", 3)
                    elif d >= -1.3:
                        px[lx, ly] = R("kawara", 2) if eff in ("S", "E") else R("kawara", 4)
                    else:
                        px[lx, ly] = outer_fn(lx, ly)

                elif mode == "turf-on-sidewalk":
                    # Recessed bio-planter synth-turf bed framed by 3D stone planter curb over cyber-pavement
                    d, eff = _mask_depth(m, lx, ly, 3, 3, 3, 3, amp=0, radius=2.5, seed=17)
                    if eff is None or d >= 1.8:
                        px[lx, ly] = synth_turf_weave_16(lx, ly)
                    elif d >= 0.4:
                        # Inner north planter shadow on turf
                        px[lx, ly] = R("foliage", 1) if eff == "N" else R("teal", 2)
                    elif d >= -1.0:
                        # Crisp stone curb top rim
                        px[lx, ly] = R("coolwhite", 3) if eff in ("N", "W") else R("coolwhite", 2)
                    elif d >= -2.1:
                        px[lx, ly] = R("pavement", 2) if eff == "S" else R("lane", 0)
                    else:
                        px[lx, ly] = outer_fn(lx, ly)

                elif mode == "canal-on-tarmac":
                    # Recessed concrete canal wall dropping into blocked neon-canal over wet-tarmac
                    d, eff = _mask_depth(m, lx, ly, 4, 3, 2, 3, amp=0, radius=2.5, seed=31)
                    joint = (lx % 8 == 0)
                    if eff is None or d >= 2.2:
                        px[lx, ly] = inside_64.getpixel((lx, ly))
                    elif d >= 1.0:
                        # Glowing cyan-teal coolant waterline
                        px[lx, ly] = R("teal", 2) if eff == "N" else R("teal", 1)
                    elif d >= -0.4:
                        # Vertical 3/4 north bulkhead concrete wall vs overhang shadow
                        if eff == "N":
                            px[lx, ly] = R("concrete", 0) if joint else R("concrete", 1)
                        else:
                            px[lx, ly] = R("ink", 0)
                    elif d >= -1.8:
                        # Concrete coping rim with subtle cyan beacon stud
                        if eff == "N" and (lx in (4, 12)) and d < -0.9:
                            px[lx, ly] = R("glass", 4)
                        else:
                            px[lx, ly] = R("concrete", 3) if eff in ("N", "W") else R("concrete", 2)
                    elif d >= -2.6:
                        px[lx, ly] = R("tarmac", 0)
                    else:
                        px[lx, ly] = outer_fn(lx, ly)
                else:
                    raise ValueError(f"Unknown autotile mode: {mode}")

        cx, cy = shape_idx % AT_COLS, shape_idx // AT_COLS
        sheet.paste(cell, (cx * TILE_SIZE, cy * TILE_SIZE))

    # Slot 47 (col 11, row 3): clean 16x16 periodic outer base cell (keeps 192x64 100% opaque av=0)
    out_cell = Image.new("RGBA", (TILE_SIZE, TILE_SIZE))
    opx = out_cell.load()
    assert opx is not None
    for ly in range(TILE_SIZE):
        for lx in range(TILE_SIZE):
            opx[lx, ly] = outer_fn(lx, ly)
    sheet.paste(out_cell, (11 * TILE_SIZE, 3 * TILE_SIZE))
    return sheet


def main() -> None:
    TERRAINS_DIR.mkdir(parents=True, exist_ok=True)
    AUTOTILES_DIR.mkdir(parents=True, exist_ok=True)

    terrain_specs: list[tuple[str, str, str, list[str], Image.Image]] = [
        (
            "cp-v1-ter-wet-tarmac",
            "젖은 도심 아스팔트 도로",
            "walkable",
            ["cyberpunk", "road", "tarmac", "asphalt", "wet", "바닥"],
            gen_wet_tarmac(),
        ),
        (
            "cp-v1-ter-cyber-pavement",
            "사이버 폴리머 보도 판석",
            "walkable",
            ["cyberpunk", "sidewalk", "pavement", "slate", "바닥"],
            gen_cyber_pavement(),
        ),
        (
            "cp-v1-ter-kowloon-concrete",
            "구룡 뒷골목 노후 콘크리트 판석",
            "walkable",
            ["cyberpunk", "kowloon", "alley", "concrete", "바닥"],
            gen_kowloon_concrete(),
        ),
        (
            "cp-v1-ter-steel-catwalk",
            "산업용 강철 다이아몬드 캣워크",
            "walkable",
            ["cyberpunk", "industrial", "steel", "catwalk", "바닥"],
            gen_steel_catwalk(),
        ),
        (
            "cp-v1-ter-synth-turf",
            "메가코프 바이오 합성 잔디",
            "walkable",
            ["cyberpunk", "plaza", "turf", "grass", "바닥"],
            gen_synth_turf(),
        ),
        (
            "cp-v1-ter-neon-canal",
            "네온 냉각수 배수 운하 수면",
            "blocked",
            ["cyberpunk", "canal", "water", "coolant", "물"],
            gen_neon_canal(),
        ),
    ]

    terrain_imgs: dict[str, Image.Image] = {}
    terrain_manifest_items: list[dict[str, Any]] = []

    for tid, ko_name, passage, tags, im in terrain_specs:
        out_path = save_png(im, f"{tid}.png", out_dir=TERRAINS_DIR)
        rep = verify_sprite(
            out_path,
            ALLOWED_RGB,
            forbid_pure_black=True,
            max_oklab_dl=20.0,
            max_adj_dl=3.2,
        )
        if not rep.ok:
            raise RuntimeError(f"Terrain low-contrast check failed for {tid}: {rep.errors}")
        terrain_imgs[tid] = im
        terrain_manifest_items.append(
            {
                "id": tid,
                "file": f"terrains/{tid}.png",
                "name": ko_name,
                "w": 4,
                "h": 4,
                "pixelSize": [64, 64],
                "place": "ground",
                "layer": "lower",
                "role": "water" if passage == "blocked" else "terrain",
                "passage": passage,
                "toroidal": True,
                "periodic16": tid in ("cp-v1-ter-wet-tarmac", "cp-v1-ter-synth-turf"),
                "oklabDlSpan": round(rep.oklab_dl_span, 2),
                "adjOklabDl": round(rep.adj_oklab_dl, 2),
                "pixelSha256": rep.pixel_sha256,
                "tags": tags,
            }
        )
        print(f"[terrain] {tid:28s} PASS dL={rep.oklab_dl_span:5.2f} adj={rep.adj_oklab_dl:4.2f}")

    mask_to_shape = {str(m): CANON_INDEX[canon(m)] for m in range(256)}
    mask_to_canon = {str(m): canon(m) for m in range(256)}
    shape_cells = [
        {"shape": idx, "canonMask": cm, "col": idx % AT_COLS, "row": idx // AT_COLS}
        for idx, cm in enumerate(CANON)
    ]

    autotile_specs: list[tuple[str, str, str, str, str, str, list[str]]] = [
        (
            "cp-v1-at-sidewalk-on-tarmac",
            "sidewalk-on-tarmac",
            "사이버 보도 연석 오토타일 (젖은 아스팔트 바탕)",
            "cp-v1-ter-cyber-pavement",
            "cp-v1-ter-wet-tarmac",
            "walkable",
            ["cyberpunk", "autotile", "sidewalk", "curb"],
        ),
        (
            "cp-v1-at-alley-on-tarmac",
            "alley-on-tarmac",
            "구룡 골목 콘크리트 오토타일 (젖은 아스팔트 바탕)",
            "cp-v1-ter-kowloon-concrete",
            "cp-v1-ter-wet-tarmac",
            "walkable",
            ["cyberpunk", "autotile", "alley", "concrete"],
        ),
        (
            "cp-v1-at-catwalk-on-tarmac",
            "catwalk-on-tarmac",
            "산업용 강철 캣워크 오토타일 (젖은 아스팔트 바탕)",
            "cp-v1-ter-steel-catwalk",
            "cp-v1-ter-wet-tarmac",
            "walkable",
            ["cyberpunk", "autotile", "catwalk", "steel"],
        ),
        (
            "cp-v1-at-plaza-on-sidewalk",
            "plaza-on-sidewalk",
            "메가코프 기하 광장 타일 오토타일 (사이버 보도 바탕)",
            "cp-v1-ter-cyber-pavement",
            "cp-v1-ter-cyber-pavement",
            "walkable",
            ["cyberpunk", "autotile", "plaza", "corp"],
        ),
        (
            "cp-v1-at-turf-on-sidewalk",
            "turf-on-sidewalk",
            "바이오 플랜터 합성 잔디 오토타일 (사이버 보도 바탕)",
            "cp-v1-ter-synth-turf",
            "cp-v1-ter-cyber-pavement",
            "walkable",
            ["cyberpunk", "autotile", "turf", "planter"],
        ),
        (
            "cp-v1-at-canal-on-tarmac",
            "canal-on-tarmac",
            "네온 배수 운하 수벽 오토타일 (진입불가·젖은 아스팔트 바탕)",
            "cp-v1-ter-neon-canal",
            "cp-v1-ter-wet-tarmac",
            "blocked",
            ["cyberpunk", "autotile", "canal", "water"],
        ),
    ]

    autotile_manifest_items: list[dict[str, Any]] = []
    for aid, mode, ko_name, in_tid, out_tid, passage, tags in autotile_specs:
        sheet = build_autotile_sheet_192x64(mode, terrain_imgs[in_tid])
        out_path = save_png(sheet, f"{aid}.png", out_dir=AUTOTILES_DIR)
        rep = verify_sprite(out_path, ALLOWED_RGB, forbid_pure_black=True)
        if not rep.ok:
            raise RuntimeError(f"Autotile check failed for {aid}: {rep.errors}")
        autotile_manifest_items.append(
            {
                "id": aid,
                "file": f"autotiles/{aid}.png",
                "name": ko_name,
                "mode": mode,
                "insideTerrain": in_tid,
                "outsideTerrain": out_tid,
                "sheetSize": [192, 64],
                "grid": [AT_COLS, AT_ROWS],
                "tileSize": TILE_SIZE,
                "neighborhood": 8,
                "shapeCount": 47,
                "outCellIndex": 47,
                "layer": "lower",
                "role": "water" if passage == "blocked" else "terrain",
                "passage": passage,
                "edgeConnects": True,
                "pixelSha256": rep.pixel_sha256,
                "tags": tags,
                "maskToShape": mask_to_shape,
            }
        )
        print(f"[autotile] {aid:30s} PASS 192x64 (47 shapes + out_cell)")

    manifest_doc = {
        "schema": "cyberpunk-ogv2-terrains/1",
        "packId": "cyberpunk-ogv2-v1",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
        "tileSize": TILE_SIZE,
        "canonicalMasks": CANON,
        "shapeCells": shape_cells,
        "maskToShape": mask_to_shape,
        "maskToCanon": mask_to_canon,
        "terrains": terrain_manifest_items,
        "autotiles": autotile_manifest_items,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {MANIFEST_PATH.relative_to(BUNDLE_DIR.parent.parent)}")


if __name__ == "__main__":
    main()
