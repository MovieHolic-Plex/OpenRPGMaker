#!/usr/bin/env python3
"""Joseon/Baram Natural Ground Terrains (object-gen-v2 Low-Contrast Grammar).

Generates 6 toroidal-seamless 64x64 (4x4 16px-tile) opaque RGBA PNG pieces in
`tiledata/joseon-ogv2/terrains-nature/pieces/`, strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (`pv=0`, `av=0`, `#000000=0`)
with zero 16px grid harmonics, zero sine camo splotches, and crisp 2-4px
Beodeul-style organic clusters.
"""
from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path
from PIL import Image

BATCH_DIR = Path(__file__).resolve().parent
ROOT = BATCH_DIR.parents[2]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = BATCH_DIR / "pieces"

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


def h32(x: int, y: int, s: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + s * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def _mode64(x: int, y: int, kx: int, ky: int, phase: float) -> float:
    """Toroidal 64x64 Fourier mode with strict ban on 16px harmonics (k % 4 == 0)."""
    if (kx != 0 and kx % 4 == 0) or (ky != 0 and ky % 4 == 0):
        raise ValueError(f"Forbidden 16px harmonic ({kx}, {ky})")
    return math.sin(TAU * (kx * x + ky * y) / 64.0 + phase)


def _brush_grain(w: int, h: int, seed: int, rx: int = 2, ry: int = 1) -> list[list[float]]:
    """Toroidal triangle-filtered brush grain producing 2-4px horizontal/organic runs."""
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


def _stamp_wrap(px, w: int, h: int, cx: int, cy: int, pts: list[tuple[int, int, RGBA]]) -> None:
    for dx, dy, col in pts:
        px[(cx + dx) % w, (cy + dy) % h] = col


def _jittered_sites(seed: int, nx: int, ny: int) -> list[tuple[int, int, int]]:
    """Generate toroidal non-16px-aligned jittered sites (nx, ny not divisible by 4)."""
    if nx % 4 == 0 or ny % 4 == 0:
        raise ValueError("Site grid counts must not be multiples of 4 (16px harmonic ban)")
    sites: list[tuple[int, int, int]] = []
    for iy in range(ny):
        for ix in range(nx):
            hv = h32(ix, iy, seed)
            jx = (hv & 0xFF) / 255.0 - 0.5
            jy = ((hv >> 8) & 0xFF) / 255.0 - 0.5
            cx = round((ix + 0.5 + 0.68 * jx) * 64.0 / nx) % 64
            cy = round((iy + 0.5 + 0.68 * jy) * 64.0 / ny) % 64
            sites.append((cx, cy, hv))
    return sites


def make_js_trn_grass() -> Image.Image:
    """1. js-trn-grass: 조선 평지 잔디 — lawn[2..4] + moss[3] calm 2-4px meadow blade clusters.
    Target: dL <= 12.0, adj <= 1.8, warm Joseon meadow tone, zero camo blobs, zero flowers.
    """
    g0 = c("lawn", 2)   # #3d7b39 L=52.5 cool grass root pocket
    g1 = c("lawn", 3)   # #4b8c3c L=57.8 fresh turf mid
    g2 = c("moss", 3)   # #768644 L=59.2 warm Joseon sunlit olive meadow
    g3 = c("lawn", 4)   # #5c9c3d L=62.8 sunlit blade crest (span = 10.35)

    # Fine 2-4px horizontal Beodeul turf weave (rx=2, ry=1) + mild mid-frequency variation (no big camo circles!)
    grain = _brush_grain(64, 64, 7103, rx=2, ry=1)
    warm_patch = _brush_grain(64, 64, 7129, rx=3, ry=2)
    im = Image.new("RGBA", (64, 64), g1)
    px = im.load()

    for y in range(64):
        for x in range(64):
            gentle = 0.16 * _mode64(x, y, 3, 2, 0.7) + 0.12 * _mode64(x, y, -2, 5, 1.9)
            v = 0.78 * grain[y][x] + gentle
            wp = warm_patch[y][x] + 0.18 * _mode64(x, y, 2, -3, 1.1)
            if v < -0.21:
                px[x, y] = g0
            elif v < 0.08:
                px[x, y] = g1 if wp < 0.14 else g2
            elif v < 0.25:
                px[x, y] = g2 if wp >= -0.05 else g1
            else:
                px[x, y] = g3

    # Crisp 2-4px Beodeul 737-style grass blade tufts across 9x7=63 non-16px jittered sites
    for cx, cy, hv in _jittered_sites(7151, 9, 7):
        variant = hv % 3
        if variant == 0:
            # 3px warm meadow blade arch + soft root shade
            _stamp_wrap(px, 64, 64, cx, cy, [
                (0, 0, g3), (1, 0, g3), (2, 0, g2),
                (-1, 1, g1), (0, 1, g0), (1, 1, g0), (2, 1, g1),
            ])
        elif variant == 1:
            # Double-tipped warm Joseon olive turf tuft
            _stamp_wrap(px, 64, 64, cx, cy, [
                (0, -1, g2), (2, -1, g3),
                (0, 0, g2), (1, 0, g3), (2, 0, g2),
                (0, 1, g1), (1, 1, g0), (2, 1, g0),
            ])
        else:
            # Calm 4px horizontal grass run
            _stamp_wrap(px, 64, 64, cx, cy, [
                (0, 0, g2), (1, 0, g3), (2, 0, g3), (3, 0, g2),
                (1, 1, g0), (2, 1, g0),
            ])
    return im


def make_js_trn_forest_leaf() -> Image.Image:
    """2. js-trn-forest-leaf: 산촌 짙은 낙엽숲 바닥 — deep shaded woodland moss & fallen leaves.
    Target: dL <= 16.0, adj <= 2.4.
    """
    m0 = c("moss", 1)      # #3a4526 L=37.2 deep shaded pine/oak moss hollow
    m1 = c("foliage", 2)   # #204c2c L=37.6 cool forest fern-moss shade
    e0 = c("earth", 0)     # #604034 L=40.5 damp mountain woodland humus
    l0 = c("cha", 3)       # #77423a L=44.1 damp russet chestnut leaf
    m2 = c("moss", 2)      # #566432 L=47.9 soft woodland moss cushion
    l1 = c("cedar", 2)     # #7a543e L=48.1 warm dry oak leaf litter
    l2 = c("rooftile", 3)  # #a04a38 L=51.5 muted autumn maple leaf cluster (span = 14.33)

    grain = _brush_grain(64, 64, 7207, rx=2, ry=1)
    moss_patch = _brush_grain(64, 64, 7219, rx=3, ry=2)
    im = Image.new("RGBA", (64, 64), e0)
    px = im.load()

    for y in range(64):
        for x in range(64):
            v = 0.76 * grain[y][x] + 0.16 * _mode64(x, y, 3, -2, 0.8) + 0.12 * _mode64(x, y, -2, 5, 2.1)
            mp = moss_patch[y][x] + 0.22 * _mode64(x, y, 2, 3, 1.4)
            if mp > 0.08:
                # Shaded forest moss carpet zone
                if v < -0.16:
                    px[x, y] = m1 if (x + y) % 3 == 0 else m0
                elif v < 0.18:
                    px[x, y] = m0
                else:
                    px[x, y] = m2
            else:
                # Damp woodland humus & settled leaf mulch zone
                if v < -0.20:
                    px[x, y] = m0
                elif v < 0.12:
                    px[x, y] = e0
                elif v < 0.28:
                    px[x, y] = l0
                else:
                    px[x, y] = l1

    # Crisp velvety woodland moss cushions (7x5 = 35 jittered sites, subset)
    for idx, (cx, cy, hv) in enumerate(_jittered_sites(7237, 7, 5)):
        if idx % 2 == 0:
            _stamp_wrap(px, 64, 64, cx, cy, [
                (0, -1, m2), (1, -1, m2),
                (-1, 0, m0), (0, 0, m2), (1, 0, m2), (2, 0, m0),
                (0, 1, m1), (1, 1, m0), (2, 1, m1),
            ])

    # Organic 2-4px fallen oak, chestnut & mountain maple leaf clusters (9x7 = 63 jittered sites)
    for idx, (lx, ly, hv) in enumerate(_jittered_sites(7253, 9, 7)):
        if idx % 3 == 0:
            # Fallen russet maple/zelkova leaf pair
            _stamp_wrap(px, 64, 64, lx, ly, [
                (0, 0, l2), (1, 0, l2), (2, 0, l0),
                (1, 1, l0), (2, 1, e0),
            ])
        elif idx % 3 == 1:
            # Dry oak leaf + damp humus shadow
            _stamp_wrap(px, 64, 64, lx, ly, [
                (0, 0, l1), (1, 0, l1), (2, 0, l1),
                (0, 1, e0), (1, 1, l0), (2, 1, m0),
            ])
    return im


def make_js_trn_tall_reed() -> Image.Image:
    """3. js-trn-tall-reed: 들판 억새·야생 풀밭 — calm layered meadow grass with wind-swept reed tufts.
    Target: dL <= 18.0, adj <= 2.8.
    """
    r0 = c("lawn", 2)    # #3d7b39 L=52.5 deep wild grass root shade
    r1 = c("straw", 2)   # #857644 L=56.8 olive-tan reed stalk
    r2 = c("lawn", 3)    # #4b8c3c L=57.8 wild field grass body
    r3 = c("moss", 3)    # #768644 L=59.2 warm olive meadow grass
    r4 = c("lawn", 4)    # #5c9c3d L=62.8 sunlit grass blade
    r5 = c("earth", 4)   # #a98866 L=64.9 warm tawny reed plume mid
    r6 = c("straw", 3)   # #aa9c5c L=69.0 soft golden-buff wind-swept eoksae plume (span = 16.54)

    grain = _brush_grain(64, 64, 7309, rx=2, ry=1)
    swath = _brush_grain(64, 64, 7321, rx=3, ry=2)
    im = Image.new("RGBA", (64, 64), r2)
    px = im.load()

    # Layered wild grass base weave (no giant camo circles!)
    for y in range(64):
        for x in range(64):
            v = 0.76 * grain[y][x] + 0.16 * _mode64(x, y, 3, 2, 0.5) + 0.12 * _mode64(x, y, -2, 5, 1.8)
            sw = swath[y][x] + 0.20 * _mode64(x, y, 2, -3, 2.4)
            if v < -0.22:
                px[x, y] = r0
            elif v < 0.06:
                px[x, y] = r2
            elif v < 0.24:
                px[x, y] = r3 if sw >= -0.05 else r4
            else:
                px[x, y] = r1 if sw > 0.14 else r4

    # First layer: small wild grass blade tufts (7x5 jittered)
    for cx, cy, hv in _jittered_sites(7333, 7, 5):
        _stamp_wrap(px, 64, 64, cx, cy, [
            (0, -1, r4), (2, -1, r3),
            (0, 0, r2), (1, 0, r4), (2, 0, r3),
            (0, 1, r0), (1, 1, r0),
        ])

    # Second layer: irregular natural Joseon eoksae (억새) wind-swept feathery reed clumps (5x5 = 25 jittered, varied shapes!)
    for idx, (bx, by, hv) in enumerate(_jittered_sites(7349, 5, 5)):
        if idx % 5 == 4:
            continue  # Leave natural open meadow breathers so clumps never form a grid!
        tall = (hv & 1) == 0
        if tall:
            # Multi-stalk wind-swept silvergrass clump arching up-right
            _stamp_wrap(px, 64, 64, bx, by, [
                (2, -3, r6), (3, -3, r6), (4, -3, r5),
                (1, -2, r5), (2, -2, r6), (3, -2, r5), (0, -2, r3),
                (0, -1, r1), (1, -1, r1), (2, -1, r3), (-1, -1, r4),
                (-1, 0, r2), (0, 0, r1), (1, 0, r0), (2, 0, r2),
                (-1, 1, r0), (0, 1, r0),
            ])
        else:
            # Compact wind-bent wild reed tuft
            _stamp_wrap(px, 64, 64, bx, by, [
                (1, -2, r5), (2, -2, r6), (3, -2, r6),
                (0, -1, r1), (1, -1, r5), (2, -1, r1),
                (0, 0, r3), (1, 0, r0), (2, 0, r2),
            ])
    return im


def make_js_trn_river_water() -> Image.Image:
    """4. js-trn-river-water: 조선 맑은 강·연못 물결 — calm horizontal river water currents & soft ripples.
    Target: dL <= 16.0, adj <= 2.2, passage=blocked.
    """
    w0 = c("midori", 3)  # #3d6a5a L=48.7 jade-river shallow trough
    w1 = c("teal", 2)    # #20706c L=49.7 clear river teal depth
    w2 = c("glass", 3)   # #346a86 L=50.0 calm cerulean-aqua body
    w3 = c("tile", 3)    # #546a88 L=51.9 cool sky-washed stream mid
    w4 = c("blue", 3)    # #4470b0 L=54.4 clear river azure current
    w5 = c("teal", 3)    # #3c9888 L=62.0 sunlit jade-aqua swell
    w6 = c("glass", 4)   # #5490a8 L=62.2 soft horizontal specular ripple (span = 13.53)

    # Strong horizontal brush ratio (rx=5, ry=1) creates true river current streaks instead of round blobs!
    grain = _brush_grain(64, 64, 7411, rx=5, ry=1)
    im = Image.new("RGBA", (64, 64), w2)
    px = im.load()

    for y in range(64):
        for x in range(64):
            # Undulating horizontal river wave courses (ky=5 & ky=7 -> ~10-13px wave bands, zero k%4==0!)
            und_y = (
                y
                + 1.9 * math.sin(TAU * x / 64.0 + 0.5)
                + 1.1 * math.sin(TAU * (2 * x) / 64.0 - 1.1)
                + 0.6 * math.sin(TAU * (3 * x) / 64.0 + 2.0)
            )
            wave1 = math.sin(TAU * (5.0 * und_y) / 64.0 + 0.4)
            wave2 = math.sin(TAU * (7.0 * y + x) / 64.0 + 1.9)
            v = 0.42 * wave1 + 0.18 * wave2 + 0.58 * grain[y][x]
            if v < -0.34:
                px[x, y] = w0
            elif v < -0.12:
                px[x, y] = w1
            elif v < 0.12:
                px[x, y] = w2
            elif v < 0.30:
                px[x, y] = w3
            elif v < 0.48:
                px[x, y] = w4
            else:
                px[x, y] = w5

    # Crisp 4-7px horizontal specular river-current ribbons with soft trough pairing
    for idx, (rx, ry, hv) in enumerate(_jittered_sites(7433, 5, 7)):
        if idx % 4 == 3:
            continue
        crest = w6 if (idx % 2 == 0) else w5
        run_len = 4 + (hv % 3)
        pts: list[tuple[int, int, RGBA]] = [(0, 0, w4)]
        for i in range(1, run_len):
            pts.append((i, 0, crest if 1 <= i <= run_len - 2 else w5))
            pts.append((i, 1, w2 if i % 2 == 0 else w1))
        pts.append((run_len, 0, w4))
        _stamp_wrap(px, 64, 64, rx, ry, pts)
    return im


def make_js_trn_moat_water() -> Image.Image:
    """5. js-trn-moat-water: 국내성·궁궐 푸른 해자 물 — deeper indigo-teal royal moat water ripples.
    Target: dL <= 16.0, adj <= 2.2, passage=blocked.
    """
    m0 = c("tile", 1)    # #2c3858 L=34.6 deep palace moat slate-indigo trough
    m1 = c("teal", 1)    # #144a50 L=37.7 deep royal dark-teal depth
    m2 = c("glass", 2)   # #224868 L=39.0 Prussian-indigo moat body
    m3 = c("navy", 3)    # #3a468c L=42.2 solemn royal indigo swell
    m4 = c("blue", 2)    # #2c4c90 L=43.0 deep cobalt current
    m5 = c("teal", 2)    # #20706c L=49.7 jade-teal moat shimmer
    m6 = c("glass", 3)   # #346a86 L=50.0 tranquil moat specular crest (span = 15.39)

    grain = _brush_grain(64, 64, 7517, rx=5, ry=1)
    im = Image.new("RGBA", (64, 64), m2)
    px = im.load()

    for y in range(64):
        for x in range(64):
            # Tranquil palace moat horizontal ripples (slower, broader horizontal wavelets, zero k%4==0)
            und_y = (
                y
                + 1.5 * math.sin(TAU * x / 64.0 + 1.3)
                + 0.9 * math.sin(TAU * (2 * x) / 64.0 + 0.4)
            )
            wave1 = math.sin(TAU * (5.0 * und_y) / 64.0 + 1.2)
            wave2 = math.sin(TAU * (6.0 * y - x) / 64.0 + 2.5)
            v = 0.40 * wave1 + 0.20 * wave2 + 0.58 * grain[y][x]
            if v < -0.34:
                px[x, y] = m0
            elif v < -0.12:
                px[x, y] = m1
            elif v < 0.12:
                px[x, y] = m2
            elif v < 0.32:
                px[x, y] = m3
            elif v < 0.50:
                px[x, y] = m4
            else:
                px[x, y] = m5

    # Calm horizontal double-ripple glints characteristic of still fortress/palace moat water
    for idx, (rx, ry, hv) in enumerate(_jittered_sites(7541, 5, 6)):
        if idx % 4 == 2:
            continue
        hi = m6 if (idx % 2 == 0) else m5
        _stamp_wrap(px, 64, 64, rx, ry, [
            (0, 0, m4), (1, 0, m5), (2, 0, hi), (3, 0, hi), (4, 0, m5), (5, 0, m4),
            (1, 1, m1), (2, 1, m0), (3, 1, m1), (4, 1, m2),
            (2, 2, m4), (3, 2, m5), (4, 2, m4),
        ])
    return im


def make_js_trn_mountain_rock() -> Image.Image:
    """6. js-trn-mountain-rock: 산골 화강암 바위산 윗면 — weathered Korean granite plateau slabs
    with subtle moss seams (calm `lane` ramp — zero noisy TV static!).
    Target: dL <= 18.0, adj <= 2.8.
    """
    r0 = c("lane", 0)    # #6f6a7c L=53.5 granite fracture seam shadow
    r1 = c("lane", 1)    # #7c7786 L=57.9 lower granite terrace plane
    r2 = c("lane", 2)    # #85808d L=60.9 weathered Korean granite body
    r3 = c("lane", 3)    # #8d8894 L=63.5 calm broad granite plateau face
    r4 = c("lane", 4)    # #969199 L=66.3 sunlit granite slab upper plane
    r5 = c("lane", 5)    # #a09ba1 L=69.6 crisp top-edge granite bevel highlight (span = 16.04)
    ms0 = c("midori", 4) # #588868 L=58.3 cool mountain lichen/moss in rock seam
    ms1 = c("moss", 3)   # #768644 L=59.2 warm olive crevice moss cluster

    # Broad rx=4, ry=3 smoothing guarantees calm wide granite planes (NEVER TV static!)
    grain = _brush_grain(64, 64, 7621, rx=4, ry=3)
    im = Image.new("RGBA", (64, 64), r2)
    px = im.load()

    for y in range(64):
        for x in range(64):
            strata = (
                0.52 * _mode64(x, y, 1, 2, 0.6)
                + 0.30 * _mode64(x, y, 2, -1, 1.9)
                + 0.18 * _mode64(x, y, -1, 3, 2.7)
            )
            v = 0.62 * strata + 0.38 * grain[y][x]
            if v < -0.34:
                px[x, y] = r1
            elif v < 0.04:
                px[x, y] = r2
            elif v < 0.36:
                px[x, y] = r3
            else:
                px[x, y] = r4

    # Natural stepped Korean granite plateau fractures (5 non-16px courses: 13+12+13+13+13 = 64)
    course_ys = [5, 18, 30, 43, 56]
    seam_y_at: list[list[int]] = []
    for c_idx, base_y in enumerate(course_ys):
        row_curve: list[int] = []
        for x in range(64):
            und = round(
                1.4 * math.sin(TAU * x / 64.0 + c_idx * 1.3)
                + 0.8 * math.sin(TAU * (2 * x) / 64.0 - c_idx * 0.9)
            )
            sy = (base_y + und) % 64
            row_curve.append(sy)
            if (x + c_idx * 11) % 19 not in (0, 1):
                px[x, sy] = r0 if (x + c_idx * 5) % 3 != 0 else r1
                if (x + c_idx * 7) % 5 in (0, 1, 2):
                    px[x, (sy + 1) % 64] = r5 if (x + c_idx) % 2 == 0 else r4
        seam_y_at.append(row_curve)

    # Staggered diagonal/vertical granite cross-joints connecting adjacent slab courses
    for c_idx in range(len(course_ys)):
        nxt_idx = (c_idx + 1) % len(course_ys)
        for j in range(3):
            jx0 = (j * 21 + c_idx * 13 + 7) % 64
            y_start = seam_y_at[c_idx][jx0]
            y_end = seam_y_at[nxt_idx][jx0]
            span = (y_end - y_start) % 64
            for step in range(1, span):
                if step == span // 2 and (j + c_idx) % 2 == 1:
                    continue
                jx = (jx0 + (step // 4) * (1 if (c_idx + j) % 2 == 0 else -1)) % 64
                jy = (y_start + step) % 64
                px[jx, jy] = r1 if step % 3 == 0 else r0
                px[(jx + 1) % 64, jy] = r4

    # Subtle 2-4px mountain moss seams nestled inside granite crevice junctions
    moss_seams = [
        (11, seam_y_at[0][11]), (43, seam_y_at[0][43]),
        (24, seam_y_at[1][24]), (56, seam_y_at[1][56]),
        (7, seam_y_at[2][7]), (36, seam_y_at[2][36]),
        (19, seam_y_at[3][19]), (51, seam_y_at[3][51]),
        (31, seam_y_at[4][31]), (60, seam_y_at[4][60]),
    ]
    for idx, (mx, my) in enumerate(moss_seams):
        mc_a = ms1 if idx % 2 == 0 else ms0
        mc_b = ms0 if idx % 2 == 0 else ms1
        _stamp_wrap(px, 64, 64, mx, my, [
            (0, 0, mc_a), (1, 0, mc_b), (2, 0, mc_a),
            (0, -1, r0), (1, -1, mc_a),
            (1, 1, r3), (2, 1, r4),
        ])
    return im


def _wrap_seam_adj_dl(im: Image.Image) -> float:
    """Verify toroidal wrap-around edge transitions (x=63->0 and y=63->0) match interior calmness."""
    from objectgen_v2.palette import _rgb_to_oklab_l100

    px = im.load()
    w, h = im.size
    total = 0.0
    cnt = 0
    for y in range(h):
        r1, g1, b1, _ = px[w - 1, y]
        r2, g2, b2, _ = px[0, y]
        total += abs(_rgb_to_oklab_l100(r1, g1, b1) - _rgb_to_oklab_l100(r2, g2, b2))
        cnt += 1
    for x in range(w):
        r1, g1, b1, _ = px[x, h - 1]
        r2, g2, b2, _ = px[x, 0]
        total += abs(_rgb_to_oklab_l100(r1, g1, b1) - _rgb_to_oklab_l100(r2, g2, b2))
        cnt += 1
    return total / cnt


def main() -> None:
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    specs: list[tuple[str, object, float, float]] = [
        ("js-trn-grass", make_js_trn_grass, 12.0, 1.8),
        ("js-trn-forest-leaf", make_js_trn_forest_leaf, 16.0, 2.4),
        ("js-trn-tall-reed", make_js_trn_tall_reed, 18.0, 2.8),
        ("js-trn-river-water", make_js_trn_river_water, 16.0, 2.2),
        ("js-trn-moat-water", make_js_trn_moat_water, 16.0, 2.2),
        ("js-trn-mountain-rock", make_js_trn_mountain_rock, 18.0, 2.8),
    ]

    for stem, fn, max_dl, max_adj in specs:
        im = fn()
        out_p = OUT_DIR / f"{stem}.png"
        im.save(out_p, optimize=True)
        rep = verify_sprite(
            out_p,
            pal,
            forbid_pure_black=True,
            max_oklab_dl=max_dl,
            max_adj_dl=max_adj,
        )
        seam_adj = _wrap_seam_adj_dl(im)
        if not rep.ok or rep.opaque_pixels != 64 * 64 or (im.width, im.height) != (64, 64):
            raise RuntimeError(f"{stem} failed per-item terrain gate: {rep}")
        if seam_adj > max_adj:
            raise RuntimeError(f"{stem} toroidal seam adj {seam_adj:.2f} > {max_adj:.2f}")
        print(
            f"PASS {stem:22s} 64x64 colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"dL={rep.oklab_dl_span:5.2f}/{max_dl:4.1f} "
            f"adj={rep.adj_oklab_dl:4.2f}/{max_adj:3.1f} "
            f"seam_adj={seam_adj:4.2f}"
        )


if __name__ == "__main__":
    main()
