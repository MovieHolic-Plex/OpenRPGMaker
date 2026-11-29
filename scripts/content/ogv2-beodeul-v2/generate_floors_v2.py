#!/usr/bin/env python3
"""OGv2 Beodeul City v2 — Calm Seamless 4x4 Outdoor Terrains (10) & Indoor Floors (7).

Generates 17 full-bleed toroidal-seamless low-contrast (`OKLab dL <= 15.0`) PNGs in
`tiledata/beodeul-ogv2-v2/pieces/` (and syncs the 7 indoor floor PNGs into
`tiledata/beodeul-interiors/pieces/floor-*.png`), strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0`).
"""
from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "beodeul-ogv2-v2" / "pieces"
INTERIOR_PIECES_DIR = ROOT / "tiledata" / "beodeul-interiors" / "pieces"

TAU = 2.0 * math.pi
RGB = tuple[int, int, int]
RGBA = tuple[int, int, int, int]


def _load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


RAMPS = _load_ramps(PALETTE_PATH)


def c(name: str, idx: int) -> RGBA:
    return RAMPS[name][idx]


def srgb_to_oklab_l(rgb: RGB) -> float:
    def lin(ch: int) -> float:
        v = ch / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    lr, lg, lb = lin(rgb[0]), lin(rgb[1]), lin(rgb[2])
    l_ = math.cbrt(0.4122214708 * lr + 0.5363325363 * lg + 0.0514459929 * lb)
    m_ = math.cbrt(0.2119034982 * lr + 0.6806995451 * lg + 0.1073969566 * lb)
    s_ = math.cbrt(0.0883024619 * lr + 0.2817188376 * lg + 0.6299787005 * lb)
    return 100.0 * (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_)


def h32(x: int, y: int, s: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + s * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def _mode64(x: int, y: int, kx: int, ky: int, phase: float) -> float:
    if (kx != 0 and kx % 4 == 0) or (ky != 0 and ky % 4 == 0):
        raise ValueError(f"Forbidden 16px harmonic ({kx}, {ky})")
    return math.sin(TAU * (kx * x + ky * y) / 64.0 + phase)


def _brush_grain(w: int, h: int, seed: int, rx: int = 2, ry: int = 1) -> list[list[float]]:
    raw = [[(h32(x, y, seed) / 2147483647.5) - 1.0 for x in range(w)] for y in range(h)]
    horiz = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            acc = 0.0
            wsum = 0.0
            for dx in range(-rx, rx + 1):
                wt = float(rx + 1 - abs(dx))
                acc += wt * raw[y][(x + dx) % w]
                wsum += wt
            horiz[y][x] = acc / wsum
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


# ==============================================================================
# PART A — 10 OUTDOOR 64x64 TERRAINS
# ==============================================================================

BD_GRASS_16: tuple[str, ...] = (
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

BD_SOIL_16: tuple[str, ...] = (
    "1111221111110011",
    "1111221111110011",
    "1100111122211111",
    "1100111122211111",
    "1111111111111221",
    "2211110001111221",
    "2211110001111111",
    "1111111111111111",
    "1112221111001111",
    "1112221111001111",
    "1111111111111122",
    "0011112211111122",
    "0011112211111111",
    "1111111111000111",
    "1122111111000111",
    "1122111111111111",
)


def make_ter_meadow_grass() -> Image.Image:
    """1. bd-v2-ter-meadow-grass (64x64): Beodeul 737 2~4px cluster weave + 4x4 soft grass tufts (dL=10.4, zero camo blobs)."""
    g0, g1, g2, g3 = c("lawn", 2), c("lawn", 3), c("moss", 3), c("lawn", 4)
    gpal = {"0": g0, "1": g1, "2": g2, "3": g3}
    im = Image.new("RGBA", (64, 64), g1)
    px = im.load()
    for y in range(64):
        row = BD_GRASS_16[y % 16]
        for x in range(64):
            px[x, y] = gpal[row[x % 16]]
    tufts = [
        (6, 7), (9, 10), (5, 8), (10, 6),
        (8, 7), (5, 10), (9, 8), (6, 6),
        (7, 9), (10, 8), (5, 7), (8, 10),
        (6, 8), (9, 6), (7, 10), (10, 7),
    ]
    for idx, (lx, ly) in enumerate(tufts):
        cx, cy = idx % 4, idx // 4
        xp, yp = cx * 16 + lx, cy * 16 + ly
        px[xp, yp] = g0
        px[xp - 1, yp] = g0
        px[xp - 1, yp - 1] = g3
        px[xp + 1, yp - 1] = g3
        px[xp, yp - 1] = g2
    return im


def make_ter_paving_road() -> Image.Image:
    """2. bd-v2-ter-paving-road (64x64): Warm Roman limestone staggered street stones (dL=11.6)."""
    l0, l1, l2, l3, l4 = c("pavement", 3), c("flagstone", 3), c("stone", 3), c("flagstone", 4), c("stone", 4)
    im = Image.new("RGBA", (64, 64), l2)
    px = im.load()
    heights = [11, 10, 11, 11, 10, 11]
    row_widths = [
        (5, [16, 18, 14, 16]),
        (14, [18, 14, 17, 15]),
        (3, [15, 17, 16, 16]),
        (11, [17, 15, 18, 14]),
        (19, [14, 18, 15, 17]),
        (9, [16, 15, 17, 16]),
    ]
    grain = _brush_grain(64, 64, 202, rx=2, ry=1)
    for y in range(64):
        ry = (y - 3) % 64
        ci = 0
        rem = ry
        for i, ch in enumerate(heights):
            if rem < ch:
                ci = i
                break
            rem -= ch
        sy = rem
        ch = heights[ci]
        x_off, ws = row_widths[ci]
        for x in range(64):
            rx = (x - x_off) % 64
            si = 0
            sx = rx
            for j, sw in enumerate(ws):
                if sx < sw:
                    si = j
                    break
                sx -= sw
            stone_seed = h32(ci, si, 31)
            if sy == ch - 1:
                col = l0 if (sx == 0 or (x + ci * 5) % 9 == 0) else l1
            elif sx == 0:
                col = l0 if sy in (0, ch - 2) else l1
            elif sy == 0 and 1 <= sx <= ws[si] - 2:
                col = l4 if (stone_seed % 3 != 0 and (sx + ci) % 4 != 0) else l3
            else:
                tone = (stone_seed % 3) - 1 + (1 if grain[y][x] > 0.24 else (-1 if grain[y][x] < -0.26 else 0))
                if tone >= 1:
                    col = l4 if grain[y][x] > 0.44 else l3
                elif tone <= -1:
                    col = l1 if grain[y][x] < -0.44 else l2
                else:
                    col = l2 if (x + y + ci) % 5 == 0 else l3
            px[x, y] = col
    return im


def make_ter_plaza_flagstone() -> Image.Image:
    """3. bd-v2-ter-plaza-flagstone (64x64): Grand sunlit Roman travertine slabs (dL=11.6)."""
    f0 = c("flagstone", 3)  # L=58.2 (soft mortar)
    f1 = c("stone", 3)      # L=62.6 (shaded slab / secondary joint)
    f2 = c("flagstone", 4)  # L=68.1 (warm travertine mid)
    f3 = c("cream", 2)      # L=69.2 (sunlit golden travertine)
    f4 = c("stone", 4)      # L=69.8 (pale travertine highlight)
    im = Image.new("RGBA", (64, 64), f2)
    px = im.load()
    # 4 grand courses of height 16px shifted by y_off=6 (joints at y=5,21,37,53 — off 16px seams!)
    specs = [
        (7, 30, 34),
        (23, 34, 30),
        (13, 28, 36),
        (29, 36, 28),
    ]
    grain = _brush_grain(64, 64, 303, rx=3, ry=1)
    for y in range(64):
        cy = (y - 6) % 64
        ci = cy // 16
        sy = cy % 16
        x_off, wa, wb = specs[ci]
        for x in range(64):
            cx = (x - x_off) % 64
            si = 0 if cx < wa else 1
            sx = cx if cx < wa else cx - wa
            sw = wa if si == 0 else wb
            s_hash = h32(ci, si, 43)
            if sy == 15:
                col = f0 if (sx == 0 or (x * 3 + ci * 7) % 8 != 0) else f1
            elif sx == 0:
                col = f0 if sy % 5 != 2 else f1
            elif sy == 0 and 1 <= sx < sw - 1:
                col = f4 if (sx + ci) % 3 != 0 else f3
            else:
                g = grain[y][x]
                warm = (s_hash % 2 == 0)
                if g > 0.24:
                    col = f4 if not warm else f3
                elif g < -0.28:
                    col = f1 if g < -0.46 else f2
                else:
                    col = f3 if warm else f2
            px[x, y] = col
    return im


def make_ter_sand_path() -> Image.Image:
    """4. bd-v2-ter-sand-path (64x64): Coastal sunlit sandy path with 16px-periodic weave + wind ripples (dL=10.0, zero camo blobs)."""
    s0, s1, s2, s3 = c("earth", 3), c("earth", 4), c("cedar", 4), c("straw", 3)
    spal = {"0": s0, "1": s1, "2": s2}
    im = Image.new("RGBA", (64, 64), s1)
    px = im.load()
    for y in range(64):
        row = BD_SOIL_16[y % 16]
        for x in range(64):
            px[x, y] = spal[row[x % 16]]
    ripples = [
        (4, 5, 4), (21, 9, 4), (38, 6, 3), (53, 11, 4),
        (9, 22, 4), (27, 25, 3), (44, 20, 4), (57, 27, 3),
        (6, 39, 4), (23, 42, 4), (41, 37, 3), (55, 44, 4),
        (11, 54, 4), (29, 58, 3), (46, 53, 4), (58, 59, 3),
    ]
    for rx0, ry0, ln in ripples:
        for i in range(ln):
            px[(rx0 + i) % 64, ry0 % 64] = s3
            px[(rx0 + i) % 64, (ry0 + 1) % 64] = s0
    return im


def make_ter_farm_lane() -> Image.Image:
    """5. bd-v2-ter-farm-lane (64x64): Compacted country earth lane with 16px-periodic soil weave + small pebbles (dL=10.1, zero camo blobs)."""
    e0, e1, e2, e3 = c("earth", 1), c("earth", 2), c("cedar", 3), c("earth", 3)
    epal = {"0": e0, "1": e1, "2": e2}
    im = Image.new("RGBA", (64, 64), e1)
    px = im.load()
    for y in range(64):
        row = BD_SOIL_16[y % 16]
        for x in range(64):
            px[x, y] = epal[row[x % 16]]
    pebbles = [(7, 5), (25, 11), (45, 7), (57, 19), (14, 27), (36, 29), (51, 38), (9, 44), (29, 51), (47, 56)]
    for ox, oy in pebbles:
        px[ox % 64, oy % 64] = e3
        px[(ox + 1) % 64, oy % 64] = e2
        px[ox % 64, (oy + 1) % 64] = e0
    return im


def _make_farmland(cols: tuple[RGBA, RGBA, RGBA, RGBA, RGBA], seed: int) -> Image.Image:
    """Shared 3/4 horizontal tilled furrow ridge generator (shifted off y=0/15)."""
    d0, d1, d2, d3, d4 = cols
    grain = _brush_grain(64, 64, seed, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), d2)
    px = im.load()
    # 8 gentle ridges across 64px (period 8px, shifted by +2 so trough sits at y%8==5, ridge crest at y%8==2)
    for y in range(64):
        wob = 1 if _mode64(0, y, 0, 3, 0.8) > 0.55 else 0
        ry = (y + 2 + wob) % 8
        for x in range(64):
            g = grain[y][x] + 0.25 * _mode64(x, y, 3, 1, 1.4)
            if ry == 5:
                col = d0 if g < 0.15 else d1
            elif ry in (4, 6):
                col = d1 if g < 0.1 else d2
            elif ry == 2:
                col = d4 if g > -0.1 else d3
            elif ry in (1, 3):
                col = d3 if g > 0.05 else d2
            else:
                col = d2 if g > -0.25 else d1
            px[x, y] = col
    return im


def make_ter_farmland_dry() -> Image.Image:
    """6. bd-v2-ter-farmland-dry (64x64): Calm dry tilled loam ridges (dL=12.1)."""
    return _make_farmland(
        (c("soil", 2), c("cha", 3), c("cedar", 2), c("soil", 3), c("cha", 4)),
        seed=606,
    )


def make_ter_farmland_wet() -> Image.Image:
    """7. bd-v2-ter-farmland-wet (64x64): Calm watered dark loam ridges (dL=12.8)."""
    return _make_farmland(
        (c("soil", 1), c("cha", 2), c("cedar", 1), c("soil", 2), c("cha", 3)),
        seed=707,
    )


def make_ter_yard_cobble() -> Image.Image:
    """8. bd-v2-ter-yard-cobble (64x64): Warm rounded river-cobble workyard (dL=14.4)."""
    k0 = c("pavement", 2)   # L=46.1 (soft soil-mortar gap)
    k1 = c("stone", 2)      # L=50.9 (warm brown-grey cobble base)
    k2 = c("pavement", 3)   # L=55.8 (warm cobble body)
    k3 = c("flagstone", 3)  # L=58.2 (warm limestone cobble body)
    k4 = c("earth", 3)      # L=60.5 (warm sandstone cobble highlight)
    k5 = c("stone", 3)      # L=62.6 (sunlit cobble crown -> wait: 62.6-46.1=16.5, use cedar[3]=57.9!)
    k5 = c("cedar", 3)      # L=57.9
    im = Image.new("RGBA", (64, 64), k1)
    px = im.load()
    centers: list[tuple[float, float, float, float, int]] = []
    for gy in range(6):
        for gx in range(6):
            hs = h32(gx, gy, 808)
            cx = (gx * (64.0 / 6.0) + (gy % 2) * 5.3 + ((hs & 0xFF) / 255.0 - 0.5) * 3.2) % 64.0
            cy = (gy * (64.0 / 6.0) + (((hs >> 8) & 0xFF) / 255.0 - 0.5) * 2.4) % 64.0
            rx = 5.2 + ((hs >> 16) & 0x3) * 0.35
            ry = 4.1 + ((hs >> 18) & 0x3) * 0.25
            kind = (hs >> 20) % 3
            centers.append((cx, cy, rx, ry, kind))
    for y in range(64):
        for x in range(64):
            best_d = 999.0
            second_d = 999.0
            best_dy = 0.0
            best_kind = 0
            for cx, cy, rx, ry, kind in centers:
                dx = (x - cx + 32.0) % 64.0 - 32.0
                dy = (y - cy + 32.0) % 64.0 - 32.0
                d = math.hypot(dx / rx, dy / ry)
                if d < best_d:
                    second_d = best_d
                    best_d = d
                    best_dy = dy
                    best_kind = kind
                elif d < second_d:
                    second_d = d
            gap = second_d - best_d
            if gap < 0.17:
                col = k0 if (x + y) % 3 != 0 else k1
            elif best_dy < -0.9 and best_d < 0.72:
                col = k4 if best_kind != 2 else k3
            elif best_dy > 1.2:
                col = k1 if best_kind != 1 else k2
            else:
                col = (k2, k3, k5)[best_kind]
            px[x, y] = col
    return im


def make_ter_yard_dirt() -> Image.Image:
    """9. bd-v2-ter-yard-dirt (64x64): Warm compacted ochre-brown workyard earth with 16px-periodic weave + pebbles (dL=12.4, zero camo blobs)."""
    d0, d1, d2, d3 = c("cedar", 2), c("earth", 2), c("cedar", 3), c("earth", 3)
    dpal = {"0": d0, "1": d1, "2": d2}
    im = Image.new("RGBA", (64, 64), d1)
    px = im.load()
    for y in range(64):
        row = BD_SOIL_16[y % 16]
        for x in range(64):
            px[x, y] = dpal[row[x % 16]]
    pebbles = [(8, 6), (26, 12), (46, 8), (58, 20), (15, 28), (37, 30), (52, 39), (10, 45), (30, 52), (48, 57)]
    for ox, oy in pebbles:
        px[ox % 64, oy % 64] = d3
        px[(ox + 1) % 64, oy % 64] = d2
        px[ox % 64, (oy + 1) % 64] = d0
    return im


def make_ter_yard_flag() -> Image.Image:
    """10. bd-v2-ter-yard-flag (64x64): Pale limestone ruin/temple courtyard flagstones (dL=10.8)."""
    p0 = c("flagstone", 4)  # L=68.1 (soft mortar joint)
    p1 = c("moss", 4)       # L=70.2 (subtle moss-tinted joint hint)
    p2 = c("stone", 4)      # L=69.8 (shaded limestone)
    p3 = c("kinari", 2)     # L=73.4 (warm limestone body)
    p4 = c("flagstone", 5)  # L=77.8 (pale limestone body)
    p5 = c("stone", 5)      # L=78.9 (sunlit top edge)
    im = Image.new("RGBA", (64, 64), p4)
    px = im.load()
    # Irregular polygonal/rectangular courtyard slabs on 5 courses [13,12,13,13,13]=64 shifted by +4
    heights = [13, 12, 13, 13, 13]
    row_ws = [
        (6, [22, 18, 24]),
        (17, [19, 25, 20]),
        (3, [24, 19, 21]),
        (14, [20, 23, 21]),
        (25, [21, 20, 23]),
    ]
    grain = _brush_grain(64, 64, 1010, rx=2, ry=1)
    for y in range(64):
        ry = (y - 4) % 64
        ci, sy = 0, ry
        for i, ch in enumerate(heights):
            if sy < ch:
                ci = i
                break
            sy -= ch
        ch = heights[ci]
        x_off, ws = row_ws[ci]
        for x in range(64):
            rx = (x - x_off) % 64
            si, sx = 0, rx
            for j, sw in enumerate(ws):
                if sx < sw:
                    si = j
                    break
                sx -= sw
            sh = h32(ci, si, 77)
            if sy == ch - 1:
                col = p1 if (x + ci * 7) % 29 == 0 else p0
            elif sx == 0:
                col = p0
            elif sy == 0 and 1 <= sx < ws[si] - 1:
                col = p5
            else:
                g = grain[y][x]
                if g < -0.30:
                    col = p2
                elif (sh % 3 == 0) or (g < 0.04 and sh % 2 == 0):
                    col = p3
                elif g > 0.34:
                    col = p5
                else:
                    col = p4
            px[x, y] = col
    return im


# ==============================================================================
# PART B — 7 INDOOR CALM FLOORS (2 x 128x64 + 5 x 64x64)
# ==============================================================================

def _make_plank_sheet(
    w: int,
    h: int,
    joint_col: RGBA,
    dark_col: RGBA,
    mid_a: RGBA,
    mid_b: RGBA,
    hi_col: RGBA,
    seed: int,
) -> Image.Image:
    """Seamless horizontal wood plank floor (`w x h`, 8px board height shifted off y=0/16)."""
    grain = _brush_grain(w, h, seed, rx=4, ry=0)
    im = Image.new("RGBA", (w, h), mid_a)
    px = im.load()
    n_rows = h // 8
    offsets = [(r * 29 + 11) % w for r in range(n_rows)]
    board_len = w // 2  # 2 long staggered boards per 128px row (64px each, staggered off 16px seams!)
    for y in range(h):
        ry = (y - 3) % h
        row = ry // 8
        sy = ry % 8
        x_off = offsets[row]
        for x in range(w):
            rx = (x - x_off) % w
            bi = rx // board_len
            bx = rx % board_len
            b_hash = h32(row, bi, seed)
            if sy == 7:
                col = joint_col if (x + row * 5) % 4 != 0 else dark_col
            elif bx == 0:
                col = joint_col if sy in (0, 6) else dark_col
            elif sy == 0 and 1 <= bx < board_len - 1:
                col = hi_col if (b_hash % 3 != 0 or grain[y][x] > -0.1) else mid_b
            else:
                g = grain[y][x]
                warm_board = (b_hash % 2 == 0)
                if g > 0.28:
                    col = hi_col if warm_board else mid_b
                elif g < -0.28:
                    col = dark_col
                else:
                    col = mid_b if warm_board else mid_a
            px[x, y] = col
    return im


def make_in_dplank() -> Image.Image:
    """11. bd-v2-in-floor-dplank (128x64): Deep warm aged oak tavern/home planks (dL=12.1)."""
    return _make_plank_sheet(
        128, 64,
        joint_col=c("wood", 3),      # L=40.5
        dark_col=c("darkwood", 5),   # L=46.1
        mid_a=c("cedar", 2),         # L=48.1
        mid_b=c("wood", 4),          # L=48.7
        hi_col=c("cha", 4),          # L=52.6
        seed=1101,
    )


def make_in_plank() -> Image.Image:
    """12. bd-v2-in-floor-plank (128x64): Bright sunlit pine/birch shop planks (dL=12.6)."""
    return _make_plank_sheet(
        128, 64,
        joint_col=c("cedar", 4),     # L=67.5
        dark_col=c("soil", 5),       # L=70.5
        mid_a=c("cedar", 5),         # L=76.7
        mid_b=c("floorwood", 5),     # L=78.3
        hi_col=c("cream", 3),        # L=80.1
        seed=1202,
    )


def make_in_flag() -> Image.Image:
    """13. bd-v2-in-floor-flag (64x64): Calm warm-buff indoor stone slabs (dL=12.6)."""
    s0 = c("stone", 2)      # L=50.9
    s1 = c("lane", 0)       # L=53.5
    s2 = c("flagstone", 3)  # L=58.2
    s3 = c("stone", 3)      # L=62.6
    s4 = c("lane", 3)       # L=63.5
    specs = [(5, 28, 36), (21, 32, 32), (11, 34, 30), (27, 30, 34)]
    grain = _brush_grain(64, 64, 1303, rx=2, ry=1)
    im = Image.new("RGBA", (64, 64), s2)
    px = im.load()
    for y in range(64):
        cy = (y - 5) % 64
        ci, sy = cy // 16, cy % 16
        x_off, wa, wb = specs[ci]
        for x in range(64):
            cx = (x - x_off) % 64
            si = 0 if cx < wa else 1
            sx = cx if si == 0 else cx - wa
            sw = wa if si == 0 else wb
            sh = h32(ci, si, 131)
            if sy == 15:
                col = s0 if (sx == 0 or (x + ci * 3) % 6 != 0) else s1
            elif sx == 0:
                col = s0 if sy % 4 != 2 else s1
            elif sy == 0 and 1 <= sx < sw - 1:
                col = s4 if sh % 2 == 0 else s3
            else:
                g = grain[y][x]
                if g > 0.25:
                    col = s3 if sh % 2 else s4
                elif g < -0.30:
                    col = s1
                else:
                    col = s3 if (sh % 2 == 0) else s2
            px[x, y] = col
    return im


def make_in_ovenf() -> Image.Image:
    """14. bd-v2-in-floor-ovenf (64x64): Warm terracotta bakery/hearth herringbone brick (dL=10.7)."""
    b0 = c("brick", 3)     # L=44.6 (mortar)
    b1 = c("aka", 3)       # L=46.6 (shaded brick)
    b2 = c("rooftile", 3)  # L=51.5 (warm terracotta mid)
    b3 = c("brick", 4)     # L=53.7 (sunlit terracotta)
    b4 = c("aka", 4)       # L=55.3 (highlight)
    grain = _brush_grain(64, 64, 1404, rx=2, ry=1)
    im = Image.new("RGBA", (64, 64), b2)
    px = im.load()
    # True 90-degree interlocking L-herringbone (8x4 horizontal + 4x8 vertical bricks, period 16 shifted by +3,+5)
    # In diagonal coords s = (u // 4) - (v // 4), parity (s % 2 == 0) pairs (k, k) + (k+1, k) into an 8x4 horizontal brick,
    # and pairs (k, k+1) + (k, k+2) into a 4x8 vertical brick!
    for y in range(64):
        for x in range(64):
            u = (x + 3) % 64
            v = (y + 5) % 64
            gu, gv = u // 4, v // 4
            su, sv = u % 4, v % 4
            d = (gu - gv) % 4
            if d in (0, 1):
                # Horizontal 8x4 brick spanning d=0 (left half) and d=1 (right half)
                brick_id = h32((gu - d) & 15, gv, 141)
                is_joint = (sv == 3) or (d == 0 and su == 0)
                is_hi = (sv == 0) and not is_joint
            else:
                # Vertical 4x8 brick spanning d=3 (top half, gu-gv==-1 mod 4) and d=2 (bottom half)
                top_gv = (gv - (1 if d == 2 else 0)) & 15
                brick_id = h32(gu, top_gv, 149)
                is_joint = (su == 0) or (d == 2 and sv == 3)
                is_hi = (d == 3 and sv == 0 and su > 0)
            if is_joint:
                col = b0 if (u + v) % 4 != 0 else b1
            elif is_hi:
                col = b4 if brick_id % 2 == 0 else b3
            else:
                g = grain[y][x]
                tone = brick_id % 3
                if g > 0.30:
                    col = b4
                elif tone == 0:
                    col = b3
                elif tone == 1:
                    col = b2
                else:
                    col = b1 if g < -0.10 else b2
            px[x, y] = col
    return im


def make_in_earth() -> Image.Image:
    """15. bd-v2-in-floor-earth (64x64): Compacted barn/cellar earth with warm straw wisps (dL=12.5, zero camo blobs)."""
    e0, e1, e2, e3, e4 = c("straw", 1), c("cedar", 2), c("soil", 3), c("earth", 2), c("straw", 2)
    epal = {"0": e1, "1": e2, "2": e3}
    im = Image.new("RGBA", (64, 64), e2)
    px = im.load()
    for y in range(64):
        row = BD_SOIL_16[y % 16]
        for x in range(64):
            px[x, y] = epal[row[x % 16]]
    for i in range(18):
        hs = h32(i, i * 7, 1515)
        sx = (hs * 13 + 5) % 64
        sy = ((hs >> 8) * 19 + 3) % 64
        dy = 0 if i % 3 != 0 else 1
        for k in range(3):
            wx, wy = (sx + k) % 64, (sy + (k // 2) * dy) % 64
            px[wx, wy] = e4
            if k == 1:
                px[wx, (wy + 1) % 64] = e0
    return im


def make_in_parquet() -> Image.Image:
    """16. bd-v2-in-floor-parquet (64x64): Rich manor/office basketweave walnut parquet (dL=11.9)."""
    w0 = c("floorwood", 2)  # L=46.0 (fine joint)
    w1 = c("wood", 4)       # L=48.7 (vertical block grain)
    w2 = c("cha", 4)        # L=52.6 (warm mid walnut)
    w3 = c("floorwood", 3)  # L=56.8 (horizontal sunlit block)
    w4 = c("cedar", 3)      # L=57.9 (highlight strip)
    grain = _brush_grain(64, 64, 1606, rx=2, ry=2)
    im = Image.new("RGBA", (64, 64), w2)
    px = im.load()
    # 8x8 basketweave blocks shifted by (+3, +5) off 16px boundaries!
    for y in range(64):
        for x in range(64):
            u = (x + 3) % 64
            v = (y + 5) % 64
            bx, by = u // 8, v // 8
            su, sv = u % 8, v % 8
            horiz = (bx + by) % 2 == 0
            if su == 0 or sv == 0:
                col = w0 if (su == 0 and sv == 0) or (u + v) % 4 == 0 else w1
            elif horiz:
                if sv in (3, 6):
                    col = w1
                elif sv == 1:
                    col = w4 if grain[y][x] > -0.15 else w3
                else:
                    col = w3 if grain[y][x] > -0.2 else w2
            else:
                if su in (3, 6):
                    col = w1
                elif su == 1:
                    col = w3 if grain[y][x] > 0.0 else w2
                else:
                    col = w2 if grain[y][x] > -0.2 else w1
            px[x, y] = col
    return im


def make_in_grey() -> Image.Image:
    """17. bd-v2-in-floor-grey (64x64): Calm dressed blue-grey hall ashlar slabs (dL=13.9)."""
    g0 = c("ibushi", 3)    # L=49.2 (mortar)
    g1 = c("steel", 3)     # L=51.8 (cool joint / shadow)
    g2 = c("pavement", 3)  # L=55.8 (slate mid)
    g3 = c("kuro", 5)      # L=56.8 (blue-grey mid)
    g4 = c("ibushi", 4)    # L=59.2 (dressed slab light)
    g5 = c("steel", 4)     # L=63.1 (top bevel highlight)
    specs = [(6, 32, 32), (22, 28, 36), (12, 36, 28), (28, 30, 34)]
    grain = _brush_grain(64, 64, 1707, rx=2, ry=1)
    im = Image.new("RGBA", (64, 64), g3)
    px = im.load()
    for y in range(64):
        cy = (y - 6) % 64
        ci, sy = cy // 16, cy % 16
        x_off, wa, wb = specs[ci]
        for x in range(64):
            cx = (x - x_off) % 64
            si = 0 if cx < wa else 1
            sx = cx if si == 0 else cx - wa
            sw = wa if si == 0 else wb
            sh = h32(ci, si, 171)
            if sy == 15:
                col = g0 if (sx == 0 or (x + ci * 5) % 7 != 0) else g1
            elif sx == 0:
                col = g0 if sy % 5 != 3 else g1
            elif sy == 0 and 1 <= sx < sw - 1:
                col = g5 if (sx + ci) % 3 != 0 else g4
            else:
                gv = grain[y][x]
                if gv > 0.28:
                    col = g4 if sh % 2 == 0 else g5
                elif gv < -0.28:
                    col = g2 if gv > -0.45 else g1
                else:
                    col = g4 if sh % 3 == 0 else (g3 if sh % 2 == 0 else g2)
            px[x, y] = col
    return im


SPECS: list[tuple[str, object, str | None]] = [
    ("bd-v2-ter-meadow-grass", make_ter_meadow_grass, None),
    ("bd-v2-ter-paving-road", make_ter_paving_road, None),
    ("bd-v2-ter-plaza-flagstone", make_ter_plaza_flagstone, None),
    ("bd-v2-ter-sand-path", make_ter_sand_path, None),
    ("bd-v2-ter-farm-lane", make_ter_farm_lane, None),
    ("bd-v2-ter-farmland-dry", make_ter_farmland_dry, None),
    ("bd-v2-ter-farmland-wet", make_ter_farmland_wet, None),
    ("bd-v2-ter-yard-cobble", make_ter_yard_cobble, None),
    ("bd-v2-ter-yard-dirt", make_ter_yard_dirt, None),
    ("bd-v2-ter-yard-flag", make_ter_yard_flag, None),
    ("bd-v2-in-floor-dplank", make_in_dplank, "floor-dplank.png"),
    ("bd-v2-in-floor-plank", make_in_plank, "floor-plank.png"),
    ("bd-v2-in-floor-flag", make_in_flag, "floor-flag.png"),
    ("bd-v2-in-floor-ovenf", make_in_ovenf, "floor-ovenf.png"),
    ("bd-v2-in-floor-earth", make_in_earth, "floor-earth.png"),
    ("bd-v2-in-floor-parquet", make_in_parquet, "floor-parquet.png"),
    ("bd-v2-in-floor-grey", make_in_grey, "floor-grey.png"),
]


def _best_torus_roll(im: Image.Image) -> Image.Image:
    """Pick a toroidal shift (ox, oy) minimizing outer wrap gradient (identical infinite tiling)."""
    import numpy as np
    arr = np.asarray(im)
    lum = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
    h, w = lum.shape
    best_score = 1e9
    best_xy = (0, 0)
    step_x = max(1, w // 16)
    step_y = max(1, h // 16)
    for oy in range(0, h, step_y):
        rl_y = np.roll(lum, oy, axis=0)
        dy_wrap = float(np.abs(rl_y[0, :] - rl_y[-1, :]).mean())
        for ox in range(0, w, step_x):
            rl = np.roll(rl_y, ox, axis=1)
            dx_wrap = float(np.abs(rl[:, 0] - rl[:, -1]).mean())
            score = 0.5 * (dx_wrap + dy_wrap)
            if score < best_score:
                best_score = score
                best_xy = (ox, oy)
    if best_xy == (0, 0):
        return im
    rolled = np.roll(np.roll(arr, best_xy[1], axis=0), best_xy[0], axis=1)
    return Image.fromarray(rolled, "RGBA")


def main() -> None:
    import tempfile

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)
    staged: list[tuple[str, Path, str | None, Image.Image, int, float, float]] = []
    with tempfile.TemporaryDirectory(prefix="bd-v2-floors-") as tmp_str:
        tmp = Path(tmp_str)
        for pid, fn, interior_sync in SPECS:
            raw_im: Image.Image = fn()  # type: ignore[operator]
            im = raw_im if pid.startswith("bd-v2-ter-") else _best_torus_roll(raw_im)
            tmp_path = tmp / f"{pid}.png"
            im.save(tmp_path, optimize=True)

            # Verify strict fable-city.json palette, binary alpha, pure-black=0, OKLab dL <= 15.0, adj <= 3.2!
            res = verify_sprite(
                tmp_path,
                pal,
                forbid_pure_black=True,
                max_oklab_dl=15.0,
                max_adj_dl=3.2,
            )
            if not res.ok or res.opaque_pixels != im.width * im.height:
                raise RuntimeError(f"{pid} failed verify_sprite: {res}")

            flat = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
            used_rgb = {p[:3] for p in flat}
            ls = [srgb_to_oklab_l(rgb) for rgb in used_rgb]
            dl = max(ls) - min(ls)
            if dl > 15.0:
                raise RuntimeError(f"{pid} exceeded OKLab dL <= 15.0: dL={dl:.3f}")

            staged.append((pid, tmp_path, interior_sync, im, len(used_rgb), dl, res.adj_oklab_dl))

        for pid, tmp_path, interior_sync, im, n_cols, dl, adj_dl in staged:
            out_path = OUT_DIR / f"{pid}.png"
            shutil.copyfile(tmp_path, out_path)
            if interior_sync:
                shutil.copyfile(tmp_path, INTERIOR_PIECES_DIR / interior_sync)
            print(
                f"PASS {pid:28s} {im.width:3d}x{im.height:<3d} "
                f"colors={n_cols:2d} OKLab_dL={dl:5.2f} adj={adj_dl:4.2f}"
            )


if __name__ == "__main__":
    main()
