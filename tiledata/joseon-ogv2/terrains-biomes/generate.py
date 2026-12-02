#!/usr/bin/env python3
"""Expanded Baram-ui Nara Biome Ground Terrains (object-gen-v2 Low-Contrast Grammar).

Generates 6 toroidal-seamless 64x64 (4x4 16px-tile) opaque RGBA PNG pieces in
`tiledata/joseon-ogv2/terrains-biomes/pieces/`, strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (`pv=0`, `av=0`, `#000000=0`)
under strict low-contrast ground surface caps (`dL <= 20.0`, `adj <= 3.2`)
so characters and buildings pop cleanly on top.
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


def _mode64(x: float, y: float, kx: int, ky: int, phase: float) -> float:
    """Toroidal 64x64 Fourier mode with strict ban on 16px harmonics (k % 4 == 0)."""
    if (kx != 0 and kx % 4 == 0) or (ky != 0 and ky % 4 == 0):
        raise ValueError(f"Forbidden 16px harmonic ({kx}, {ky})")
    return math.sin(TAU * (kx * x + ky * y) / 64.0 + phase)


def _brush_grain(w: int, h: int, seed: int, rx: int = 3, ry: int = 1) -> list[list[float]]:
    """Toroidal triangle-filtered brush grain producing smooth painterly clusters."""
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
            cx = round((ix + 0.5 + 0.66 * jx) * 64.0 / nx) % 64
            cy = round((iy + 0.5 + 0.66 * jy) * 64.0 / ny) % 64
            sites.append((cx, cy, hv))
    return sites


def _torus_dist2(x1: float, y1: float, x2: float, y2: float) -> float:
    dx = ((x1 - x2 + 32.0) % 64.0) - 32.0
    dy = ((y1 - y2 + 32.0) % 64.0) - 32.0
    return dx * dx + dy * dy


def make_js_trn_snow_field() -> Image.Image:
    """1. js-trn-snow-field: 극지방 설원 눈밭 — soft cool-white & pale frost-blue drifted snow ripples.
    Target: dL <= 14.5, adj <= 1.8.
    """
    s0 = c("tile", 6)       # #b8c8d0 L=82.3 pale frost-blue snow drift lee shadow
    s1 = c("coolwhite", 3)  # #c4cad6 L=83.8 cool arctic hollow
    s2 = c("white", 3)      # #d0ccd4 L=85.1 soft silver-snow mid-shade
    s3 = c("glass", 6)      # #c4e0e4 L=88.7 delicate icy frost-blue reflection
    s4 = c("coolwhite", 4)  # #dde2e8 L=91.1 main polar snowfield plane
    s5 = c("white", 5)      # #f2eeea L=95.1 sunlit wind-packed snow shoulder
    s6 = c("coolwhite", 5)  # #eef2f2 L=95.8 sunlit cool-white snow drift crest (span = 13.5)

    grain = _brush_grain(64, 64, 8101, rx=5, ry=1)
    soft = _brush_grain(64, 64, 8117, rx=3, ry=2)
    im = Image.new("RGBA", (64, 64), s4)
    px = im.load()

    for y in range(64):
        for x in range(64):
            # Smooth horizontal wind-swept snow drift courses (ky=5 & ky=6, zero k%4==0)
            und_y = (
                y
                + 2.2 * _mode64(x, 0, 1, 0, 0.5)
                + 1.1 * _mode64(x, 0, 2, 0, 1.8)
                + 0.5 * _mode64(x, 0, 3, 0, 2.7)
            )
            drift1 = math.sin(TAU * (5.0 * und_y) / 64.0 + 0.6)
            drift2 = math.sin(TAU * (6.0 * y - x) / 64.0 + 2.0)
            frost_tint = soft[y][x] + 0.20 * _mode64(x, y, 2, -3, 1.1)
            v = 0.48 * drift1 + 0.16 * drift2 + 0.52 * grain[y][x]

            if v < -0.36:
                px[x, y] = s0 if frost_tint < 0.0 else s1
            elif v < -0.18:
                px[x, y] = s1 if frost_tint < 0.08 else s2
            elif v < -0.02:
                px[x, y] = s3 if frost_tint > 0.12 else s4
            elif v < 0.24:
                px[x, y] = s4
            elif v < 0.44:
                px[x, y] = s5
            else:
                px[x, y] = s6

    # Crisp wind-sculpted polar sastrugi snow drift lips (sunlit crest + soft frost-blue lee shadow)
    for idx, (rx, ry, hv) in enumerate(_jittered_sites(8147, 5, 7)):
        if idx % 4 == 3:
            continue
        rlen = 5 + (hv % 3)
        pts: list[tuple[int, int, RGBA]] = [(0, 0, s4)]
        for i in range(1, rlen):
            arch_dy = -1 if (2 <= i <= rlen - 2 and hv % 2 == 0) else 0
            pts.append((i, arch_dy, s6 if (1 < i < rlen - 1) else s5))
            pts.append((i, arch_dy + 1, s3 if (i == 1 or i == rlen - 1) else s1))
            if 2 <= i <= rlen - 2:
                pts.append((i, arch_dy + 2, s0 if (i + idx) % 2 == 0 else s1))
        pts.append((rlen, 0, s4))
        _stamp_wrap(px, 64, 64, rx, ry, pts)

    return im


def make_js_trn_frozen_ice() -> Image.Image:
    """2. js-trn-frozen-ice: 극지방 빙판 — translucent pale-cyan & slate-blue glacial ice floor
    with subtle soft fracture veins (calm walkable ice).
    Target: dL <= 18.0, adj <= 2.2.
    """
    i0 = c("glass", 4)  # #5490a8 L=62.2 deep glacial cyan subsurface pocket
    i1 = c("blue", 4)   # #6c98cc L=66.9 cold arctic azure / subtle fracture vein
    i2 = c("tile", 5)   # #92a8b8 L=72.0 frosted slate-blue walkable ice plane
    i3 = c("glass", 5)  # #86b8c8 L=75.3 translucent pale-cyan glacial ice body
    i4 = c("blue", 5)   # #a0c0e0 L=79.5 pale frost refraction & specular sheen (span = 17.3)

    sheen = _brush_grain(64, 64, 8209, rx=6, ry=1)
    fine = _brush_grain(64, 64, 8221, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), i3)
    px = im.load()

    # Polygonal glacial ice plates shifted off border seams
    plates = [((sx + 9) % 64, (sy + 11) % 64, hv) for sx, sy, hv in _jittered_sites(8233, 5, 3)]

    for y in range(64):
        for x in range(64):
            # Subtle organic warp so glacial fracture lines bend naturally
            wx = x + 1.5 * _mode64(x, y, 2, 3, 0.7) + 0.8 * _mode64(x, y, -3, 1, 1.9)
            wy = y + 1.5 * _mode64(x, y, 1, -2, 1.4) + 0.8 * _mode64(x, y, 3, 2, 2.5)

            d1 = 1e9
            d2 = 1e9
            p_idx = 0
            for idx, (sx, sy, _) in enumerate(plates):
                dd = _torus_dist2(wx, wy, sx, sy)
                if dd < d1:
                    d2 = d1
                    d1 = dd
                    p_idx = idx
                elif dd < d2:
                    d2 = dd

            edge_gap = math.sqrt(d2) - math.sqrt(d1)
            # Sleek diagonal glacial sheen bands (no round camo puddles)
            diag_band = (
                0.52 * math.sin(TAU * (2.0 * x + 3.0 * y) / 64.0 + 0.5)
                + 0.30 * math.sin(TAU * (3.0 * x + 5.0 * y) / 64.0 + 1.9)
            )
            plate_tint = ((p_idx % 3) - 1) * 0.08
            v = 0.44 * diag_band + 0.42 * sheen[y][x] + 0.16 * fine[y][x] + plate_tint

            # Intermittent subtle fracture vein along glacial plate boundaries
            vein_mask = _mode64(x, y, 3, -2, 0.9) + 0.5 * _mode64(x, y, -1, 3, 2.3)
            if edge_gap < 0.72 and vein_mask > -0.35:
                px[x, y] = i0 if (edge_gap < 0.30 and vein_mask > 0.35) else i1
            elif 0.72 <= edge_gap < 1.45 and vein_mask > -0.20:
                # Soft pale refraction lip hugging the fracture vein
                px[x, y] = i4 if v > -0.18 else i3
            else:
                if v < -0.38:
                    px[x, y] = i1
                elif v < -0.06:
                    px[x, y] = i2
                elif v < 0.30:
                    px[x, y] = i3
                else:
                    px[x, y] = i4

    # Delicate diagonal surface frost specular glints (calm walkable ice cues)
    glints = [
        (7, 9), (26, 6), (48, 12),
        (15, 24), (39, 27), (57, 22),
        (6, 42), (29, 45), (51, 39),
        (19, 57), (43, 59),
    ]
    for gx, gy in glints:
        _stamp_wrap(px, 64, 64, gx, gy, [
            (0, 0, i3), (1, 0, i4), (2, 0, i4),
            (2, -1, i4), (3, -1, i3),
        ])

    return im


def make_js_trn_coral_seabed() -> Image.Image:
    """3. js-trn-coral-seabed: 용궁 해저 모래바닥 — soft aqua-tinted underwater sand ripples
    with gentle light caustic bands and tiny pale shell/pebble hints.
    Target: dL <= 17.5, adj <= 2.3.
    """
    u0 = c("tile", 5)       # #92a8b8 L=72.0 cool underwater ripple trough shadow
    u1 = c("teal", 4)       # #6cbca0 L=73.6 soft turquoise-aqua underwater sand trough
    u2 = c("glass", 5)      # #86b8c8 L=75.3 clear ocean-aqua sand wash
    u3 = c("flagstone", 5)  # #bab8a0 L=77.8 submerged warm seabed sand grain
    u4 = c("midori", 6)     # #a8c49a L=78.8 pale seafoam-aqua sand slope
    u5 = c("cream", 3)      # #cdbd92 L=80.1 sunlit underwater buff sand ripple crest
    u6 = c("tile", 6)       # #b8c8d0 L=82.3 smooth pale sea pebble / caustic halo
    u7 = c("kinari", 3)     # #d6c4b4 L=83.1 tiny pale rosy-ivory seashell hint
    u8 = c("teal", 5)       # #a4dcc0 L=84.8 luminous pale-aqua underwater caustic band
    u9 = c("glass", 6)      # #c4e0e4 L=88.7 gentle bright pale-cyan caustic node (span = 16.7)

    sand_grain = _brush_grain(64, 64, 8311, rx=4, ry=1)
    soft_patch = _brush_grain(64, 64, 8329, rx=3, ry=2)
    im = Image.new("RGBA", (64, 64), u3)
    px = im.load()

    # Cellular toroidal underwater caustic centers shifted off border seams
    caustic_sites = [((sx + 9) % 64, (sy + 11) % 64, hv) for sx, sy, hv in _jittered_sites(8353, 3, 3)]

    for y in range(64):
        for x in range(64):
            # 1) Gently undulating horizontal seabed sand ripples (ky=5, zero k%4==0)
            und_y = (
                y
                + 2.2 * _mode64(x, 0, 1, 0, 0.8)
                + 1.1 * _mode64(x, 0, 2, 0, 2.2)
            )
            ripple = math.sin(TAU * (5.0 * und_y) / 64.0 + 1.35)
            sv = 0.50 * ripple + 0.44 * sand_grain[y][x]

            # 2) Gentle Voronoi ridge underwater water-light caustic ribbons
            cx_w = x + 2.2 * _mode64(x, y, 1, 2, 0.5)
            cy_w = y + 2.2 * _mode64(x, y, 2, -1, 1.7)
            cd1 = 1e9
            cd2 = 1e9
            for sx, sy, _ in caustic_sites:
                dd = _torus_dist2(cx_w, cy_w, sx, sy)
                if dd < cd1:
                    cd2 = cd1
                    cd1 = dd
                elif dd < cd2:
                    cd2 = dd
            c_gap = math.sqrt(cd2) - math.sqrt(cd1)

            # Smooth translucent caustic illumination curve (0.0 away from ridge -> 1.0 on ridge crest)
            caustic = max(0.0, (2.4 - c_gap) / 2.4)
            aqua_mix = soft_patch[y][x] + 0.20 * _mode64(x, y, 2, 3, 1.3)
            lit = sv + 0.72 * caustic

            if caustic > 0.72:
                px[x, y] = u9 if (caustic > 0.90 and sv > 0.05) else u8
            elif caustic > 0.38:
                px[x, y] = u8 if sv > 0.0 else (u6 if aqua_mix < 0.0 else u4)
            else:
                if lit < -0.28:
                    px[x, y] = u1 if aqua_mix > -0.05 else u0
                elif lit < -0.04:
                    px[x, y] = u2 if aqua_mix > 0.04 else u4
                elif lit < 0.24:
                    px[x, y] = u3 if aqua_mix < 0.12 else u4
                else:
                    px[x, y] = u5

    # Sparse tiny pale seashells & smooth ocean pebbles tucked in seabed sand
    accents = _jittered_sites(8377, 5, 3)
    for idx, (ax, ay, hv) in enumerate(accents):
        if idx % 5 == 4:
            continue
        if idx % 2 == 0:
            # Tiny 3px pale rosy-ivory fan shell hint + soft sand shadow
            _stamp_wrap(px, 64, 64, ax, ay, [
                (0, 0, u7), (1, 0, u7), (2, 0, u5),
                (0, 1, u3), (1, 1, u0),
            ])
        else:
            # Tiny smooth aqua-washed sea pebble pair
            _stamp_wrap(px, 64, 64, ax, ay, [
                (0, 0, u6), (1, 0, u6),
                (0, 1, u2), (1, 1, u1),
            ])

    return im


def make_js_trn_haunted_soil() -> Image.Image:
    """4. js-trn-haunted-soil: 흉가·유령굴 저주받은 흙 — muted dusky plum-brown & cool grey
    cursed earth with sparse withered moss patches (atmospheric spooky Baram haunted ground).
    Target: dL <= 17.5, adj <= 2.3.
    """
    h0 = c("soil", 1)      # #44282a L=31.3 deep cursed plum-earth hollow
    h1 = c("rooftile", 1)  # #562945 L=35.2 dusky haunted plum-violet soil shadow
    h2 = c("cha", 2)       # #5a2e33 L=36.0 dark wine-brown cursed soil
    h3 = c("pavement", 1)  # #403a56 L=36.7 eerie twilight slate-violet earth
    h4 = c("moss", 1)      # #3a4526 L=37.2 dark withered dead-moss root shade
    h5 = c("stone", 1)     # #4a3a52 L=37.5 muted dusky plum-slate earth mid
    h6 = c("tarmac", 2)    # #434151 L=38.4 cool haunted ash-grey earth
    h7 = c("soil", 2)     # #604034 L=40.5 damp weathered plum-umber loam
    h8 = c("tarmac", 3)    # #4c4a5a L=41.7 cool ghostly grey-slate soil plane
    h9 = c("straw", 1)     # #5f5230 L=44.3 withered yellowish-olive dead turf wisp
    h10 = c("cream", 0)    # #5e4f5c L=44.7 dusty plum-grey cursed earth crown
    h11 = c("pavement", 2) # #5a546c L=46.1 pale cool-grey ash scuff
    h12 = c("moss", 2)     # #566432 L=47.9 sparse withered olive moss patch (span = 16.6)

    g_med = _brush_grain(64, 64, 8419, rx=3, ry=1)
    g_zone = _brush_grain(64, 64, 8431, rx=5, ry=2)
    im = Image.new("RGBA", (64, 64), h5)
    px = im.load()

    for y in range(64):
        for x in range(64):
            drift = 0.16 * _mode64(x, y, 2, 3, 0.6) + 0.12 * _mode64(x, y, -3, 2, 1.9)
            v = 0.72 * g_med[y][x] + drift
            # Blend between dusky plum-brown loam and cool ghostly ash-grey cursed earth
            plum_vs_grey = g_zone[y][x] + 0.22 * _mode64(x, y, 1, -3, 1.1)

            if plum_vs_grey >= 0.0:
                # Dusky plum-brown cursed earth zone (smooth painterly runs, zero 1px checkerboard)
                if v < -0.28:
                    px[x, y] = h0 if v < -0.42 else h1
                elif v < -0.12:
                    px[x, y] = h2
                elif v < 0.06:
                    px[x, y] = h5
                elif v < 0.22:
                    px[x, y] = h7
                else:
                    px[x, y] = h10
            else:
                # Cool ghostly slate-ash cursed earth zone
                if v < -0.26:
                    px[x, y] = h3
                elif v < -0.04:
                    px[x, y] = h6
                elif v < 0.18:
                    px[x, y] = h8
                else:
                    px[x, y] = h10 if v < 0.30 else h11

    # Eroded cursed soil clods & gnarled dead root/ash ridges (non-16px jittered)
    for idx, (cx, cy, hv) in enumerate(_jittered_sites(8443, 7, 5)):
        if idx % 3 == 2:
            continue
        if idx % 2 == 0:
            _stamp_wrap(px, 64, 64, cx, cy, [
                (0, 0, h10), (1, 0, h11), (2, 0, h10), (3, 0, h7),
                (0, 1, h2), (1, 1, h0), (2, 1, h1), (3, 1, h5),
            ])
        else:
            _stamp_wrap(px, 64, 64, cx, cy, [
                (0, 0, h8), (1, 0, h10), (2, 0, h8),
                (1, 1, h3), (2, 1, h6),
            ])

    # Sparse withered moss & dead creeping lichen patches (~14 irregular clusters across 64x64)
    for idx, (mx, my, hv) in enumerate(_jittered_sites(8461, 5, 5)):
        if idx % 5 in (2, 4):
            continue
        if (hv & 1) == 0:
            _stamp_wrap(px, 64, 64, mx, my, [
                (0, -1, h4), (1, -1, h12), (2, -1, h9),
                (-1, 0, h4), (0, 0, h12), (1, 0, h12), (2, 0, h4), (3, 0, h9),
                (0, 1, h4), (1, 1, h0), (2, 1, h4),
            ])
        else:
            _stamp_wrap(px, 64, 64, mx, my, [
                (0, 0, h9), (1, 0, h12), (2, 0, h4),
                (0, 1, h4), (1, 1, h4), (2, 1, h1),
            ])

    return im


def make_js_trn_dungeon_flagstone() -> Image.Image:
    """5. js-trn-dungeon-flagstone: 해골굴·지하묘지 석판 — aged weathered slate-grey ancient
    dungeon stone slabs with soft mossy joints (16px-aligned masonry so 16x16 sub-cells align cleanly!).
    Target: dL <= 17.5, adj <= 2.5.
    """
    d0 = c("tarmac", 1)  # #3a3848 L=34.9 deep mortar T-junction & corner pocket
    d1 = c("tarmac", 2)  # #434151 L=38.4 1px recessed ancient dungeon mortar joint
    d2 = c("ibushi", 2)  # #464558 L=39.9 weathered dark slate edge / hairline crack
    d3 = c("tarmac", 3)  # #4c4a5a L=41.7 cool dark slate slab lower tone
    d4 = c("tarmac", 4)  # #565464 L=45.4 main aged dungeon slate-grey slab body
    d5 = c("kuro", 4)    # #575a6c L=47.2 cool blue-slate catacomb stone variant
    d6 = c("tarmac", 5)  # #615f6e L=49.3 worn lighter slate slab face
    d7 = c("steel", 3)   # #646874 L=51.8 subtle chiseled top-lip highlight (span = 16.9)

    m0 = c("moss", 1)    # #3a4526 L=37.2 dark damp crypt moss in mortar joint
    m1 = c("midori", 2)  # #2a4e48 L=39.5 cool damp dungeon lichen-moss
    m2 = c("moss", 2)    # #566432 L=47.9 soft olive moss creeping from mortar seam
    m3 = c("midori", 3)  # #3d6a5a L=48.7 muted damp jade-moss cushion

    grain = _brush_grain(64, 64, 8513, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), d4)
    px = im.load()

    # Strictly 16px-aligned Beodeul 2-course-per-16px running-bond dungeon masonry,
    # phase-shifted by (4, 4) so every 16x16 sub-cell (cx, cy) has identical 16px periodicity
    # AND mortar joints sit at y % 8 == 3 (y=3,11,19,27,35,43,51,59) and x % 16 in (3, 11),
    # keeping both 16x16 sub-cell edges and 64x64 wrap edges inside calm stone interiors!
    split_course_a_cells = {(0, 1), (2, 0), (1, 3), (3, 2)}

    for y in range(64):
        ry = (y - 4) % 64
        cy_cell = ry // 16
        ly = ry % 16
        course_b = ly >= 8
        sy = ly - 8 if course_b else ly  # 0..7 within 8px course

        for x in range(64):
            rx = (x - 4) % 64
            cx_cell = rx // 16
            lx = rx % 16

            # Determine slab ID and local x within slab
            if not course_b:
                if (cx_cell, cy_cell) in split_course_a_cells:
                    is_vjoint = lx in (7, 15)
                    sx = lx if lx < 7 else (lx - 8)
                    sw = 7
                    slab_id = h32(cx_cell * 2 + (1 if lx >= 8 else 0), cy_cell * 2, 851)
                else:
                    is_vjoint = lx == 15
                    sx = lx
                    sw = 15
                    slab_id = h32(cx_cell, cy_cell * 2, 853)
            else:
                is_vjoint = lx == 7
                # Staggered stone spans lx=8..15 of cx_cell and lx=0..6 of (cx_cell+1)%4
                stagger_cx = cx_cell if lx >= 8 else (cx_cell - 1) % 4
                sx = (lx - 8) if lx >= 8 else (lx + 8)
                sw = 15
                slab_id = h32(stagger_cx, cy_cell * 2 + 1, 857)

            g = grain[y][x]
            cool_variant = (slab_id & 3) == 0
            slab_shift = (((slab_id >> 2) % 3) - 1) * 0.14

            if sy == 7:
                # 1px horizontal mortar seam aligned to y % 8 == 3 (y=3,11,19,27,35,43,51,59)
                if is_vjoint:
                    col = d0
                elif (rx + cy_cell * 5) % 13 == 4:
                    col = d2
                else:
                    col = d1
            elif is_vjoint:
                # 1px vertical staggered mortar joint
                col = d0 if sy in (0, 6) and (slab_id & 1) == 0 else (d2 if sy == 3 else d1)
            elif sy == 0 and 2 <= sx <= sw - 3:
                # Subtle Beodeul partial top-lip highlight (~6% of pixels, never 4-sided box)
                hi_len = 3 + (slab_id % 4)
                if 2 <= sx <= 1 + hi_len:
                    col = d7 if (slab_id % 3 != 0) else d6
                elif sx <= sw - 4 and g > -0.05:
                    col = d6 if not cool_variant else d5
                else:
                    col = d5 if cool_variant else d4
            elif sy == 6 and 1 <= sx <= sw - 2:
                col = d3 if (g + slab_shift) < 0.12 else d4
            else:
                v = g + slab_shift
                if v < -0.22:
                    col = d3
                elif v < 0.14:
                    col = d5 if cool_variant else d4
                else:
                    col = d6 if v > 0.30 else (d5 if not cool_variant else d6)
            px[x, y] = col

    # Subtle ancient hairline cracks inside 4 selected slab interiors (away from 16px cell seams)
    cracks = [
        (7, 6, [(0, 0, d2), (1, 1, d1), (2, 1, d6), (2, 2, d2), (3, 2, d5)]),
        (40, 23, [(0, 0, d2), (1, 1, d2), (2, 1, d6), (1, 2, d3)]),
        (24, 45, [(0, 0, d2), (0, 1, d1), (1, 1, d6), (1, 2, d2)]),
        (55, 54, [(0, 0, d2), (1, 0, d3), (1, 1, d2), (2, 1, d6)]),
    ]
    for cx, cy, pts in cracks:
        _stamp_wrap(px, 64, 64, cx, cy, pts)

    # Soft mossy joints nestled along 16px-aligned mortar seams (y = 3, 11, 19, 27, 35, 43, 51, 59)
    moss_joints = [
        (10, 11, True), (26, 11, False), (57, 11, True),
        (17, 19, False), (49, 19, True),
        (12, 27, False), (42, 27, True),
        (33, 35, True), (59, 35, False),
        (9, 43, True), (45, 43, False),
        (23, 51, False), (58, 51, True),
        (27, 59, True), (58, 59, False),
        (18, 3, True), (46, 3, False),
    ]
    for mx, my, olive in moss_joints:
        if olive:
            _stamp_wrap(px, 64, 64, mx, my, [
                (0, 0, m0), (1, 0, m2), (2, 0, m2), (3, 0, m1),
                (1, -1, m0), (2, -1, m3),
                (1, 1, m1),
            ])
        else:
            _stamp_wrap(px, 64, 64, mx, my, [
                (0, 0, m1), (1, 0, m3), (2, 0, m2),
                (1, -1, m1), (2, 1, m0),
            ])

    return im


def make_js_trn_lava_basalt() -> Image.Image:
    """6. js-trn-lava-basalt: 화산·지옥굴 현무암 — dark cool-charcoal & warm umber volcanic
    basalt rock floor with faint muted ember-rust cracks (strictly low-contrast dL <= 20.0!).
    Target: dL <= 17.5, adj <= 2.3.
    """
    b0 = c("tarmac", 0)    # #2a2838 L=28.6 deep cooled basalt fissure shadow
    b1 = c("kuro", 2)      # #2f2e42 L=31.1 dark volcanic blue-charcoal hollow
    b2 = c("soil", 1)      # #44282a L=31.3 scorched dark umber fissure rim
    b3 = c("steel", 1)     # #30303f L=31.6 cold iron-charcoal basalt base
    b4 = c("wood", 2)      # #4a2e2c L=33.5 warm scorched volcanic umber rock
    b5 = c("tarmac", 1)    # #3a3848 L=34.9 main dark cool-charcoal basalt body
    b6 = c("cha", 2)       # #5a2e33 L=36.0 warm rust-umber heated crack margin
    b7 = c("brick", 2)     # #6b2c2b L=38.2 muted deep ember-rust fissure glow
    b8 = c("tarmac", 2)    # #434151 L=38.4 weathered cool-charcoal basalt crown
    b9 = c("darkwood", 4)  # #5c3a30 L=38.6 warm umber volcanic crust shoulder
    b10 = c("soil", 2)     # #604034 L=40.5 toasted warm umber basalt ridge
    b11 = c("orange", 1)   # #783420 L=41.4 faint warm volcanic ember-rust vein
    b12 = c("brick", 3)    # #893437 L=44.6 faint glowing ember-crimson core (span = 16.0)

    grain = _brush_grain(64, 64, 8609, rx=3, ry=2)
    umber_patch = _brush_grain(64, 64, 8623, rx=4, ry=2)
    im = Image.new("RGBA", (64, 64), b5)
    px = im.load()

    # 15 non-16px jittered toroidal polygonal basalt columns/plates shifted off border seams
    plates = [((sx + 9) % 64, (sy + 11) % 64, hv) for sx, sy, hv in _jittered_sites(8641, 5, 3)]

    for y in range(64):
        for x in range(64):
            wx = x + 1.7 * _mode64(x, y, 2, 3, 0.5) + 0.9 * _mode64(x, y, -3, 2, 1.8)
            wy = y + 1.7 * _mode64(x, y, -2, 3, 1.3) + 0.9 * _mode64(x, y, 3, 1, 2.4)

            d1 = 1e9
            d2 = 1e9
            p_idx = 0
            for idx, (sx, sy, _) in enumerate(plates):
                dd = _torus_dist2(wx, wy, sx, sy)
                if dd < d1:
                    d2 = d1
                    d1 = dd
                    p_idx = idx
                elif dd < d2:
                    d2 = dd

            gap = math.sqrt(d2) - math.sqrt(d1)
            # Smooth toroidal heat field selects continuous fissure stretches for faint ember-rust glow
            heat = (
                0.55 * _mode64(x, y, 2, -1, 0.7)
                + 0.45 * _mode64(x, y, -1, 3, 2.0)
            )
            umb = umber_patch[y][x] + 0.22 * _mode64(x, y, 1, 2, 1.5) + (((p_idx % 3) - 1) * 0.08)
            g = grain[y][x] + 0.16 * _mode64(x, y, 3, -2, 0.9)

            if gap < 0.78:
                # Cooling polygonal basalt crack: faint muted ember-rust vein where subterranean heat rises
                if heat > 0.22:
                    px[x, y] = b11 if (gap < 0.36 and heat > 0.46) else (b12 if heat > 0.62 else b7)
                elif heat > -0.05:
                    px[x, y] = b6 if umb > 0.0 else b2
                else:
                    px[x, y] = b0 if gap < 0.42 else b1
            elif gap < 1.55:
                # Scorched umber / charcoal basalt rim bordering the fissure
                if heat > 0.18:
                    px[x, y] = b6 if gap < 1.15 else b4
                else:
                    px[x, y] = b8 if (g > 0.05 and umb <= 0.05) else (b9 if umb > 0.05 else b5)
            else:
                # Interior of volcanic basalt plate: dark cool-charcoal blended with warm umber rock
                if umb > 0.10:
                    if g < -0.20:
                        px[x, y] = b2
                    elif g < 0.08:
                        px[x, y] = b4
                    elif g < 0.28:
                        px[x, y] = b9
                    else:
                        px[x, y] = b10
                else:
                    if g < -0.22:
                        px[x, y] = b1 if g < -0.36 else b3
                    elif g < 0.16:
                        px[x, y] = b5
                    else:
                        px[x, y] = b8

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
        ("js-trn-snow-field", make_js_trn_snow_field, 15.0, 2.0),
        ("js-trn-frozen-ice", make_js_trn_frozen_ice, 18.0, 2.4),
        ("js-trn-coral-seabed", make_js_trn_coral_seabed, 18.0, 2.4),
        ("js-trn-haunted-soil", make_js_trn_haunted_soil, 18.0, 2.4),
        ("js-trn-dungeon-flagstone", make_js_trn_dungeon_flagstone, 18.0, 2.6),
        ("js-trn-lava-basalt", make_js_trn_lava_basalt, 18.0, 2.4),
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
            f"PASS {stem:26s} 64x64 colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"dL={rep.oklab_dl_span:5.2f}/{max_dl:4.1f} "
            f"adj={rep.adj_oklab_dl:4.2f}/{max_adj:3.1f} "
            f"seam_adj={seam_adj:4.2f}"
        )


if __name__ == "__main__":
    main()
