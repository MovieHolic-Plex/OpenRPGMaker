#!/usr/bin/env python3
"""
G41 — Wasteland Ruins Seamless Terrains & Corrugated Scrap Barricade Walls
Gold Standard 1-Pass Pixel-Art Generator (`gemini-4-carbon`, `medium`)

Standalone self-contained Pillow script (zero shared `_pal.py` dependency) producing
6 bespoke 16px-grid 3/4 top-down RPG assets locked strictly to `wasteland-ruins.json`:

  Terrains (4x4 tiles = 64x64 px, 100% opaque, mod-64 X/Y toroidal seamless):
    1. wl-w12-ter-cracked-tarmac.png  (dL <= 18.0, adj <= 2.8)
    2. wl-w12-ter-rust-dust.png       (dL <= 18.0, adj <= 2.8)
    3. wl-w12-ter-bunker-slab.png     (dL <= 18.0, adj <= 2.8)
    4. wl-w12-ter-toxic-sludge.png    (dL <= 18.5, adj <= 2.9, passage: blocked)

  Corrugated Scrap Barricade Walls (3/4 top-down depth, material-colored [0] contours):
    5. wl-w12-corrugated-wall-h.png   (4x2 tiles = 64x32 px, mod-64 X seamless)
    6. wl-w12-corrugated-wall-v.png   (1x4 tiles = 16x64 px, mod-64 Y seamless, x=2..13 solid)
"""

from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

from PIL import Image

RGBA = Tuple[int, int, int, int]
RGB = Tuple[int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)
TAU: float = 2.0 * math.pi

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE_PATH = (
    REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
)
DEFAULT_STAGE_TER = (
    REPO_ROOT / "tiledata" / "wasteland-ruins" / "ogv2-w12" / "_stage_g41_ter"
)
DEFAULT_STAGE_STR = (
    REPO_ROOT / "tiledata" / "wasteland-ruins" / "ogv2-w12" / "_stage_g41_str"
)


# =============================================================================
# 1. Locked Palette Loader & Color-Science Diagnostics (OKLab L100)
# =============================================================================


def parse_hex_rgba(hex_code: str) -> RGBA:
    s = hex_code.strip()
    if not s.startswith("#") or len(s) != 7:
        raise ValueError(f"Malformed hex color in palette: {hex_code!r}")
    r = int(s[1:3], 16)
    g = int(s[3:5], 16)
    b = int(s[5:7], 16)
    if (r, g, b) == (0, 0, 0):
        raise ValueError("Pure black (#000000) is forbidden by Gold Standard rules")
    return (r, g, b, 255)


def rgb_to_oklab_l100(r: int, g: int, b: int) -> float:
    """Compute exact OKLab L* scaled to 0..100 matching objectgen_v2.palette."""

    def srgb_to_linear(c8: int) -> float:
        x = c8 / 255.0
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4

    rl = srgb_to_linear(r)
    gl = srgb_to_linear(g)
    bl = srgb_to_linear(b)
    l_ = (0.4122214708 * rl + 0.5363325363 * gl + 0.0514459929 * bl) ** (1.0 / 3.0)
    m_ = (0.2119034982 * rl + 0.6806995451 * gl + 0.1073969566 * bl) ** (1.0 / 3.0)
    s_ = (0.0883024619 * rl + 0.2817188376 * gl + 0.6299787005 * bl) ** (1.0 / 3.0)
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_) * 100.0


class LockedPalette:
    """Strict accessor around wasteland-ruins.json with semantic aliases and L* lookup."""

    def __init__(self, path: Path) -> None:
        payload = json.loads(path.read_text(encoding="utf-8"))
        raw_ramps = payload.get("ramps", {})
        if not raw_ramps:
            raise ValueError(f"No ramps found in palette file {path}")

        self.ramps: Dict[str, List[RGBA]] = {}
        self.allowed_rgb: Set[RGB] = set()
        self.l_map: Dict[RGB, float] = {}

        for name, hex_list in raw_ramps.items():
            tones = [parse_hex_rgba(hx) for hx in hex_list]
            self.ramps[name] = tones
            for r, g, b, _ in tones:
                self.allowed_rgb.add((r, g, b))
                self.l_map[(r, g, b)] = rgb_to_oklab_l100(r, g, b)

    def tone(self, ramp: str, idx: int) -> RGBA:
        seq = self.ramps[ramp]
        if idx < 0 or idx >= len(seq):
            raise IndexError(f"Ramp {ramp!r} index {idx} out of range 0..{len(seq)-1}")
        return seq[idx]

    def l100(self, col: RGBA) -> float:
        return self.l_map[(col[0], col[1], col[2])]


# =============================================================================
# 2. Deterministic Toroidal Math & Pixel Canvas Primitives
# =============================================================================


def hash_u32(x: int, y: int, seed: int = 0) -> int:
    """Deterministic 2D spatial integer hash (0 .. 2^32-1)."""
    n = (
        (x * 374761393)
        + (y * 668265263)
        + (seed * 2246822519)
        + 0x9E3779B9
    ) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def hash_torus(x: int, y: int, w: int, h: int, seed: int = 0) -> int:
    """Deterministic 2D hash strictly periodic in (w, h)."""
    return hash_u32(x % w, y % h, seed)


def hash_unit(x: int, y: int, w: int, h: int, seed: int = 0) -> float:
    """Periodic hash in [0.0, 1.0)."""
    return hash_torus(x, y, w, h, seed) / 4294967296.0


def torus_wave64(x: int, y: int, kx: int, ky: int, phase: float = 0.0) -> float:
    """64px-periodic harmonic wave avoiding 16px sub-tile grid repetition."""
    if (kx != 0 and kx % 4 == 0) or (ky != 0 and ky % 4 == 0):
        raise ValueError(f"Sub-tile 16px harmonic ({kx}, {ky}) is disallowed")
    return math.sin(TAU * (kx * (x % 64) + ky * (y % 64)) / 64.0 + phase)


def build_foreshortened_field(
    w: int,
    h: int,
    seed: int,
    rx: int = 3,
    ry: int = 1,
    passes: int = 1,
) -> List[List[float]]:
    """
    Build a 3/4 foreshortened (wider in X than Y) toroidally periodic brush field
    normalized cleanly into [-1.0, 1.0].
    """
    grid = [
        [(hash_unit(x, y, w, h, seed) * 2.0 - 1.0) for x in range(w)]
        for y in range(h)
    ]
    for _ in range(passes):
        horiz = [[0.0] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                acc = 0.0
                wsum = 0.0
                for dx in range(-rx, rx + 1):
                    wt = float(rx + 1 - abs(dx))
                    acc += wt * grid[y][(x + dx) % w]
                    wsum += wt
                horiz[y][x] = acc / wsum

        vert = [[0.0] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                acc = 0.0
                wsum = 0.0
                for dy in range(-ry, ry + 1):
                    wt = float(ry + 1 - abs(dy))
                    acc += wt * horiz[(y + dy) % h][x]
                    wsum += wt
                vert[y][x] = acc / wsum
        grid = vert

    peak = max(abs(grid[y][x]) for y in range(h) for x in range(w)) or 1.0
    return [[grid[y][x] / peak for x in range(w)] for y in range(h)]


class PixelSurface:
    """Explicit integer-coordinate RGBA pixel canvas with optional X/Y wrapping."""

    def __init__(
        self,
        w: int,
        h: int,
        pal: LockedPalette,
        fill: RGBA = CLEAR,
        wrap_x: bool = False,
        wrap_y: bool = False,
    ) -> None:
        self.w = w
        self.h = h
        self.pal = pal
        self.wrap_x = wrap_x
        self.wrap_y = wrap_y
        self.buf: List[List[RGBA]] = [[fill for _ in range(w)] for _ in range(h)]

    def _resolve(self, x: int, y: int) -> Optional[Tuple[int, int]]:
        rx = (x % self.w) if self.wrap_x else x
        ry = (y % self.h) if self.wrap_y else y
        if 0 <= rx < self.w and 0 <= ry < self.h:
            return (rx, ry)
        return None

    def put(self, x: int, y: int, col: RGBA) -> None:
        pt = self._resolve(x, y)
        if pt is not None:
            self.buf[pt[1]][pt[0]] = col

    def get(self, x: int, y: int) -> RGBA:
        pt = self._resolve(x, y)
        if pt is None:
            return CLEAR
        return self.buf[pt[1]][pt[0]]

    def hspan(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vspan(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def fill_rect(self, x0: int, y0: int, w: int, h: int, col: RGBA) -> None:
        for dy in range(h):
            for dx in range(w):
                self.put(x0 + dx, y0 + dy, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> List[Tuple[int, int]]:
        """Bresenham integer pixel line returning plotted raw coordinates."""
        pts: List[Tuple[int, int]] = []
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        cx, cy = x0, y0
        while True:
            self.put(cx, cy, col)
            pts.append((cx, cy))
            if cx == x1 and cy == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx += sx
            if e2 <= dx:
                err += dx
                cy += sy
        return pts

    def despckle_torus(self, passes: int = 1, preserve: Optional[Set[RGBA]] = None) -> None:
        """
        Remove isolated 1px orphan speckles on toroidal surfaces so Beodeul ground
        weaves group into crisp 2-4px clusters rather than noisy 1px salt-and-pepper.
        """
        keep = preserve or set()
        for _ in range(passes):
            nxt = [row[:] for row in self.buf]
            for y in range(self.h):
                for x in range(self.w):
                    cur = self.buf[y][x]
                    if cur in keep or cur[3] == 0:
                        continue
                    n4 = (
                        self.buf[y][(x - 1) % self.w],
                        self.buf[y][(x + 1) % self.w],
                        self.buf[(y - 1) % self.h][x],
                        self.buf[(y + 1) % self.h][x],
                    )
                    if cur not in n4:
                        nxt[y][x] = Counter(n4).most_common(1)[0][0]
            self.buf = nxt

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata([px for row in self.buf for px in row])
        return img

    @classmethod
    def from_image(
        cls,
        img: Image.Image,
        pal: LockedPalette,
        wrap_x: bool = False,
        wrap_y: bool = False,
    ) -> "PixelSurface":
        w, h = img.size
        surf = cls(w, h, pal, wrap_x=wrap_x, wrap_y=wrap_y)
        flat = list(
            img.get_flattened_data()
            if hasattr(img, "get_flattened_data")
            else img.getdata()
        )
        for idx, px in enumerate(flat):
            surf.buf[idx // w][idx % w] = px
        return surf

    def measure_metrics(self) -> Dict[str, float]:
        """Compute internal + toroidal seam OKLab metrics and palette/alpha checks."""
        opaque = 0
        pal_viol = 0
        alpha_viol = 0
        pure_black = 0
        l_vals: List[float] = []
        l_grid: List[List[Optional[float]]] = [[None] * self.w for _ in range(self.h)]

        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.buf[y][x]
                if a not in (0, 255):
                    alpha_viol += 1
                elif a == 255:
                    opaque += 1
                    rgb = (r, g, b)
                    if rgb == (0, 0, 0):
                        pure_black += 1
                    if rgb not in self.pal.allowed_rgb:
                        pal_viol += 1
                    lv = rgb_to_oklab_l100(r, g, b)
                    l_vals.append(lv)
                    l_grid[y][x] = lv

        dl_span = (max(l_vals) - min(l_vals)) if l_vals else 0.0

        adj_sum = 0.0
        adj_cnt = 0
        for y in range(self.h):
            for x in range(self.w):
                lv = l_grid[y][x]
                if lv is None:
                    continue
                if x + 1 < self.w and l_grid[y][x + 1] is not None:
                    adj_sum += abs(lv - l_grid[y][x + 1])  # type: ignore[operator]
                    adj_cnt += 1
                if y + 1 < self.h and l_grid[y + 1][x] is not None:
                    adj_sum += abs(lv - l_grid[y + 1][x])  # type: ignore[operator]
                    adj_cnt += 1
        adj_dl = (adj_sum / adj_cnt) if adj_cnt else 0.0

        seam_x_sum = 0.0
        seam_x_cnt = 0
        if self.wrap_x:
            for y in range(self.h):
                l0 = l_grid[y][0]
                l1 = l_grid[y][self.w - 1]
                if l0 is not None and l1 is not None:
                    seam_x_sum += abs(l0 - l1)
                    seam_x_cnt += 1
        seam_y_sum = 0.0
        seam_y_cnt = 0
        if self.wrap_y:
            for x in range(self.w):
                l0 = l_grid[0][x]
                l1 = l_grid[self.h - 1][x]
                if l0 is not None and l1 is not None:
                    seam_y_sum += abs(l0 - l1)
                    seam_y_cnt += 1

        return {
            "opaque": float(opaque),
            "pv": float(pal_viol),
            "av": float(alpha_viol),
            "black": float(pure_black),
            "dl": dl_span,
            "adj": adj_dl,
            "seam_x": (seam_x_sum / seam_x_cnt) if seam_x_cnt else 0.0,
            "seam_y": (seam_y_sum / seam_y_cnt) if seam_y_cnt else 0.0,
        }


# =============================================================================
# 3. Sprite 1 — `wl-w12-ter-cracked-tarmac.png` (64x64 Seamless Terrain)
# =============================================================================


def build_ter_cracked_tarmac(pal: LockedPalette) -> Image.Image:
    """Sun-baked cracked asphalt road (64x64 seamless, L* 34.9..50.9 -> dL=16.0)."""
    w, h = 64, 64
    c_fissure = pal.tone("tarmac", 1)   # L=34.9
    c_tar_dk = pal.tone("tarmac", 2)    # L=38.4
    c_slate_dk = pal.tone("ibushi", 2)  # L=39.9
    c_base = pal.tone("tarmac", 3)      # L=41.7
    c_worn = pal.tone("tarmac", 4)      # L=45.4
    c_slate_lt = pal.tone("ibushi", 3)  # L=49.2
    c_bleach = pal.tone("tarmac", 5)    # L=49.3
    c_dust = pal.tone("stone", 2)       # L=50.9

    surf = PixelSurface(w, h, pal, fill=c_base, wrap_x=True, wrap_y=True)

    # Layer 1: 3/4 foreshortened sun-baked roadbed weave + subtle wheel-rut wear
    macro = build_foreshortened_field(w, h, seed=4101, rx=4, ry=2, passes=2)
    grain = build_foreshortened_field(w, h, seed=4102, rx=2, ry=1, passes=1)

    for y in range(h):
        for x in range(w):
            # Subtle diagonal/wandering road wear avoiding 16px tile harmonics
            swerve = 3.5 * math.sin(TAU * y / 64.0 + 0.7)
            rut_a = math.cos(TAU * ((x + swerve - 18.0) / 64.0))
            rut_b = math.cos(TAU * ((x + swerve - 46.0) / 64.0))
            rut_wear = 0.22 * max(rut_a, rut_b)
            undul = (
                0.52 * macro[y][x]
                + 0.34 * grain[y][x]
                + rut_wear
                + 0.12 * torus_wave64(x, y, 1, 2, 0.9)
            )
            if undul < -0.44:
                col = c_tar_dk
            elif undul < -0.18:
                col = c_slate_dk
            elif undul < 0.20:
                col = c_base
            elif undul < 0.48:
                col = c_worn
            else:
                col = c_bleach if ((x + y) % 3 != 0) else c_slate_lt
            surf.put(x, y, col)

    surf.despckle_torus(passes=1)

    # Layer 2: Two weathered cold-patch asphalt repair rectangles (toroidal safe)
    patches = [
        (9, 13, 15, 9, 4110),
        (42, 46, 14, 10, 4111),
    ]
    for px, py, pw, ph, pseed in patches:
        for dy in range(ph):
            for dx in range(pw):
                # Slightly ragged hand-tamped asphalt patch edge
                edge_jagger = (hash_torus(px + dx, py + dy, w, h, pseed) % 3) == 0
                on_border = dx == 0 or dy == 0 or dx == pw - 1 or dy == ph - 1
                if on_border and edge_jagger:
                    continue
                rx, ry = px + dx, py + dy
                if dx == 0 or dy == 0:
                    surf.put(rx, ry, c_tar_dk)
                elif dx == pw - 1 or dy == ph - 1:
                    surf.put(rx, ry, c_worn)
                else:
                    hval = hash_torus(rx // 2, ry, w, h, pseed + 7) % 5
                    surf.put(rx, ry, c_tar_dk if hval < 3 else c_slate_dk)

    # Layer 3: Subtle wind-drifted wasteland dust pockets in shallow depressions
    dust_field = build_foreshortened_field(w, h, seed=4120, rx=3, ry=2, passes=2)
    for y in range(h):
        for x in range(w):
            if dust_field[y][x] > 0.56:
                surf.put(x, y, c_dust if dust_field[y][x] > 0.68 else c_bleach)
            elif dust_field[y][x] > 0.44 and surf.get(x, y) in (c_tar_dk, c_slate_dk):
                surf.put(x, y, c_base)

    # Layer 4: Exposed aggregate grit clusters (2x1 crisp horizontal flecks)
    agg_coords = [
        (5, 6), (19, 4), (33, 9), (51, 5), (59, 14),
        (12, 26), (28, 22), (44, 29), (62, 25), (3, 38),
        (17, 43), (36, 37), (53, 41), (8, 56), (25, 52),
        (39, 59), (57, 61),
    ]
    for ax, ay in agg_coords:
        surf.put(ax, ay, c_slate_lt)
        surf.put(ax + 1, ay, c_worn)
        if (ax + ay) % 2 == 0:
            surf.put(ax, ay + 1, c_base)

    # Layer 5: Toroidal-seamless branching hairline tar fissures + sun-caught south/east lip
    # Each polyline connects cleanly or wraps across the 64x64 boundary.
    fissure_chains: List[List[Tuple[int, int]]] = [
        # Main alligator-crack spine wrapping vertically (y=0 .. y=64 -> 0) and meandering X
        [
            (22, 0), (23, 5), (21, 11), (24, 17), (27, 23),
            (25, 30), (22, 36), (24, 43), (21, 50), (19, 56), (22, 64),
        ],
        # Cross-transverse thermal expansion crack wrapping horizontally (x=0 .. x=64 -> 0)
        [
            (0, 33), (7, 32), (14, 34), (22, 36), (31, 35),
            (39, 32), (47, 34), (56, 35), (64, 33),
        ],
        # Secondary branching spall fork in NE -> SW quadrant
        [
            (39, 32), (42, 26), (46, 20), (50, 15), (53, 11),
        ],
        # Secondary branching fork from main spine toward SE -> NW wrap
        [
            (21, 50), (15, 53), (9, 52), (3, 54), (-4, 53),
        ],
        # Small localized spider-crack fork near upper-left roadbed
        [
            (21, 11), (16, 8), (11, 9), (7, 6),
        ],
    ]

    crack_pixels: Set[Tuple[int, int]] = set()
    for chain in fissure_chains:
        for i in range(len(chain) - 1):
            x0, y0 = chain[i]
            x1, y1 = chain[i + 1]
            pts = surf.line(x0, y0, x1, y1, c_fissure)
            for px, py in pts:
                crack_pixels.add((px % w, py % h))

    # Soften selected crack segments to c_tar_dk so hairline fissures taper naturally,
    # and add subtle sunlit bevel / trapped dust along crack shoulders (low adj_dl!)
    for cx, cy in sorted(crack_pixels):
        h_seg = hash_torus(cx, cy, w, h, 4199) % 7
        if h_seg in (0, 1):
            surf.put(cx, cy, c_tar_dk)
        # Cushion North/West neighbor to avoid harsh 16-dL jumps across 1px
        nx, ny = (cx - 1) % w, (cy - 1) % h
        if (nx, cy) not in crack_pixels and surf.get(nx, cy) in (c_dust, c_bleach, c_slate_lt):
            surf.put(nx, cy, c_worn)
        if (cx, ny) not in crack_pixels and surf.get(cx, ny) in (c_dust, c_bleach, c_slate_lt):
            surf.put(cx, ny, c_worn)
        # Subtle sun-caught south-east lip & trapped dust at crack junctions
        sx, sy = (cx + 1) % w, (cy + 1) % h
        if (cx, sy) not in crack_pixels and h_seg in (2, 3, 4):
            surf.put(cx, sy, c_worn if h_seg != 4 else c_bleach)
        if (sx, cy) not in crack_pixels and h_seg == 5:
            surf.put(sx, cy, c_dust)

    return surf.to_image()


# =============================================================================
# 4. Sprite 2 — `wl-w12-ter-rust-dust.png` (64x64 Seamless Terrain)
# =============================================================================


def build_ter_rust_dust(pal: LockedPalette) -> Image.Image:
    """Wind-rippled oxidized red-ochre hardpan & sand (64x64 seamless, dL=17.1)."""
    w, h = 64, 64
    c_trough_dk = pal.tone("earth", 1)  # L=50.4
    c_rust_dk = pal.tone("cha", 4)      # L=52.6
    c_terra_dk = pal.tone("aka", 4)     # L=55.3
    c_loam = pal.tone("earth", 2)       # L=55.5
    c_ochre_mid = pal.tone("cedar", 3)  # L=57.9
    c_sand_mid = pal.tone("earth", 3)   # L=60.4
    c_rust_lt = pal.tone("cha", 5)      # L=62.9
    c_tan_lt = pal.tone("earth", 4)     # L=64.9
    c_terra_lt = pal.tone("aka", 5)     # L=65.1
    c_crest = pal.tone("cedar", 4)      # L=67.5

    surf = PixelSurface(w, h, pal, fill=c_ochre_mid, wrap_x=True, wrap_y=True)

    # Fields for hardpan exposure vs windblown rust-sand dunes (strictly mod-64)
    hardpan_mask = build_foreshortened_field(w, h, seed=4201, rx=5, ry=3, passes=2)
    hue_drift = build_foreshortened_field(w, h, seed=4202, rx=4, ry=2, passes=2)
    micro_sand = build_foreshortened_field(w, h, seed=4203, rx=2, ry=1, passes=1)

    # Layer 1: 3/4 wind-rippled sand ridges (7 crests per 64px vertically, gently tilted
    # by 1 cycle across 64px horizontally: kx=1, ky=7 -> zero 16px harmonic!)
    for y in range(h):
        for x in range(w):
            # Subtle phase warp so wind ripples fork and meander organically
            warp = (
                1.35 * torus_wave64(x, y, 1, 1, 0.4)
                + 0.75 * torus_wave64(x, y, 2, 1, 2.1)
            )
            theta = TAU * (1.0 * x + 7.0 * y) / 64.0 + warp
            # Asymmetric wind-dune profile: gradual windward slope, steeper leeward slipface
            asym_ripple = 0.76 * math.sin(theta) + 0.24 * math.sin(2.0 * theta - 0.55)

            pan = hardpan_mask[y][x]
            warmth = hue_drift[y][x]
            grain = micro_sand[y][x]

            if pan > 0.36:
                # Exposed compacted hardpan crust patch (flatter, earthier)
                val = 0.28 * asym_ripple + 0.48 * grain - 0.16
            else:
                # Active wind-rippled oxidized sand sheet
                val = 0.68 * asym_ripple + 0.24 * grain + 0.08 * warmth

            is_red = warmth > -0.08
            if val < -0.58:
                col = c_trough_dk if not is_red else c_rust_dk
            elif val < -0.26:
                col = c_rust_dk if is_red else c_loam
            elif val < 0.02:
                col = c_terra_dk if is_red else c_loam
            elif val < 0.28:
                col = c_ochre_mid if is_red else c_sand_mid
            elif val < 0.54:
                col = c_rust_lt if is_red else c_sand_mid
            elif val < 0.76:
                col = c_terra_lt if is_red else c_tan_lt
            else:
                col = c_crest
            surf.put(x, y, col)

    surf.despckle_torus(passes=1)

    # Layer 2: Subtle hardpan desiccation polygon seams inside exposed hardpan zones
    pan_seams = [
        [(10, 18), (15, 17), (20, 19), (24, 18)],
        [(15, 17), (16, 22), (14, 25)],
        [(44, 49), (50, 48), (55, 50), (59, 49)],
        [(50, 48), (51, 53), (49, 56)],
    ]
    for seam in pan_seams:
        for i in range(len(seam) - 1):
            pts = surf.line(seam[i][0], seam[i][1], seam[i + 1][0], seam[i + 1][1], c_trough_dk)
            for px, py in pts:
                if surf.get(px, py + 1) in (c_loam, c_rust_dk, c_terra_dk):
                    surf.put(px, py + 1, c_ochre_mid)

    # Layer 3: Scattered oxidized ironstone pebbles & wind-scoured gravel clusters
    # Each pebble has a sunlit top-left crown and soft low-contrast lee shadow
    pebbles_3x2 = [
        (7, 9), (29, 6), (52, 13), (18, 31),
        (41, 27), (61, 36), (11, 54), (34, 46), (56, 60),
    ]
    for px, py in pebbles_3x2:
        surf.put(px, py, c_crest)
        surf.put(px + 1, py, c_terra_lt)
        surf.put(px + 2, py, c_rust_lt)
        surf.put(px, py + 1, c_rust_dk)
        surf.put(px + 1, py + 1, c_trough_dk)
        surf.put(px + 2, py + 1, c_rust_dk)
        # Wind-scoured sand tail to the east
        surf.put(px + 3, py + 1, c_sand_mid)

    pebbles_2x1 = [
        (3, 22), (24, 14), (37, 16), (48, 4),
        (8, 41), (26, 38), (47, 39), (19, 61), (42, 58),
    ]
    for px, py in pebbles_2x1:
        surf.put(px, py, c_tan_lt)
        surf.put(px + 1, py, c_rust_dk)

    return surf.to_image()


# =============================================================================
# 5. Sprite 3 — `wl-w12-ter-bunker-slab.png` (64x64 Seamless Terrain)
# =============================================================================


def build_ter_bunker_slab(pal: LockedPalette) -> Image.Image:
    """Fallout bunker precast concrete slabs (64x64 seamless, L* 53.5..69.6 -> dL=16.0)."""
    w, h = 64, 64
    c_joint = pal.tone("lane", 0)         # L=53.5
    c_joint_alt = pal.tone("concrete", 2) # L=53.8
    c_scuff_dk = pal.tone("pavement", 3)  # L=55.8
    c_slab_sh = pal.tone("lane", 1)       # L=57.9
    c_oil = pal.tone("flagstone", 3)      # L=58.2
    c_cool_sh = pal.tone("ibushi", 4)     # L=59.3
    c_slab_lo = pal.tone("lane", 2)       # L=60.9
    c_warm_gr = pal.tone("stone", 3)      # L=62.6
    c_slab_mid = pal.tone("lane", 3)      # L=63.5
    c_slab_up = pal.tone("concrete", 3)   # L=64.2
    c_pave_lt = pal.tone("pavement", 4)   # L=65.5
    c_bevel_lo = pal.tone("lane", 4)      # L=66.3
    c_bevel_hi = pal.tone("lane", 5)      # L=69.6

    surf = PixelSurface(w, h, pal, fill=c_slab_mid, wrap_x=True, wrap_y=True)

    trowel_field = build_foreshortened_field(w, h, seed=4301, rx=4, ry=2, passes=2)
    scuff_field = build_foreshortened_field(w, h, seed=4302, rx=3, ry=2, passes=2)

    # Staggered precast bunker geometry shifted (+3, +3) off 16px tile edges:
    # 4 horizontal courses of height 16px starting at y = 3, 19, 35, 51 (mod 64)
    # Course X offsets (3, 19, 11, 27) break vertical alignment & wrap cleanly mod-64!
    course_offsets = (3, 19, 11, 27)

    for course_idx in range(4):
        y0 = course_idx * 16 + 3
        x_off = course_offsets[course_idx]
        for slab_idx in range(2):
            sx0 = x_off + slab_idx * 32
            slab_seed = 4310 + course_idx * 13 + slab_idx * 29
            slab_bias = ((slab_seed % 3) - 1) * 0.11

            # Fill interior of 32x16 slab (dx=0..31, dy=0..15)
            for dy in range(16):
                for dx in range(32):
                    gx = (sx0 + dx) % w
                    gy = (y0 + dy) % h

                    # Expansion joint lines (top row dy==0 and left col dx==0)
                    if dy == 0 or dx == 0:
                        j_hash = hash_torus(gx, gy, w, h, 4350) % 5
                        if (dy == 0 and dx == 0):
                            surf.put(gx, gy, c_joint)
                        elif j_hash == 0:
                            surf.put(gx, gy, c_scuff_dk)
                        elif j_hash == 1:
                            surf.put(gx, gy, c_joint_alt)
                        else:
                            surf.put(gx, gy, c_joint)
                        continue

                    # South & East 1px recessed shadow margin next to next joint
                    if dy == 15 or dx == 31:
                        s_hash = hash_torus(gx, gy, w, h, 4355) % 4
                        surf.put(gx, gy, c_slab_sh if s_hash < 3 else c_slab_lo)
                        continue

                    # Top & Left 1px sunlit concrete chamfer bevel (partial Beodeul style, not 4-sided box!)
                    if dy == 1:
                        b_hash = hash_torus(gx // 3, gy, w, h, 4360) % 6
                        if b_hash in (0, 1):
                            surf.put(gx, gy, c_bevel_hi)
                        elif b_hash in (2, 3, 4):
                            surf.put(gx, gy, c_bevel_lo)
                        else:
                            surf.put(gx, gy, c_pave_lt)
                        continue
                    if dx == 1:
                        b_hash = hash_torus(gx, gy // 2, w, h, 4361) % 5
                        surf.put(gx, gy, c_bevel_lo if b_hash < 3 else c_pave_lt)
                        continue

                    # Steel-troweled precast concrete body texture + oil/boot scuffing
                    tv = trowel_field[gy][gx] + slab_bias
                    sv = scuff_field[gy][gx]
                    if sv < -0.52:
                        # Subtle bunker grease / oil scuff patch
                        col = c_oil if sv < -0.64 else c_cool_sh
                    elif tv < -0.45:
                        col = c_slab_sh
                    elif tv < -0.18:
                        col = c_slab_lo if ((gx + gy) % 4 != 0) else c_cool_sh
                    elif tv < 0.16:
                        col = c_slab_mid if sv >= -0.15 else c_warm_gr
                    elif tv < 0.45:
                        col = c_slab_up
                    else:
                        col = c_pave_lt
                    surf.put(gx, gy, col)

            # Sculpt 4 recessed corner tie-bolt / lifting-lug dimples inside each 32x16 slab!
            # Placed at (dx=3, dy=3), (dx=28, dy=3), (dx=3, dy=12), (dx=28, dy=12)
            for bx, by in ((3, 3), (28, 3), (3, 12), (28, 12)):
                surf.put(sx0 + bx, y0 + by, c_joint)
                surf.put(sx0 + bx + 1, y0 + by, c_scuff_dk)
                surf.put(sx0 + bx, y0 + by + 1, c_slab_sh)
                surf.put(sx0 + bx + 1, y0 + by + 1, c_bevel_hi)

    # Layer 2: Localized corner spall chips & hairline stress cracks on selected slabs
    spall_cracks = [
        [(19, 19), (21, 21), (24, 22), (26, 24)],
        [(43, 35), (41, 38), (38, 39)],
        [(59, 51), (62, 53), (65, 54), (68, 56)],
        [(3, 7), (6, 9), (8, 9)],
    ]
    for chain in spall_cracks:
        for i in range(len(chain) - 1):
            pts = surf.line(chain[i][0], chain[i][1], chain[i + 1][0], chain[i + 1][1], c_scuff_dk)
            for px, py in pts:
                if surf.get(px, py + 1) not in (c_joint, c_joint_alt):
                    surf.put(px, py + 1, c_bevel_lo)

    # Layer 3: Two subtle warm-olive oil drip stains from fallout generator machinery
    oil_stains = [(25, 26, 6, 4), (49, 58, 7, 4)]
    for ox, oy, ow, oh in oil_stains:
        for dy in range(oh):
            for dx in range(ow):
                # Elliptical soft stain respecting expansion joints
                nx = (dx - (ow - 1) / 2.0) / (ow / 2.0)
                ny = (dy - (oh - 1) / 2.0) / (oh / 2.0)
                r2 = nx * nx + ny * ny
                cur = surf.get(ox + dx, oy + dy)
                if cur in (c_joint, c_joint_alt):
                    continue
                if r2 <= 0.55:
                    surf.put(ox + dx, oy + dy, c_scuff_dk)
                elif r2 <= 1.05:
                    surf.put(ox + dx, oy + dy, c_oil)

    return surf.to_image()


# =============================================================================
# 6. Sprite 4 — `wl-w12-ter-toxic-sludge.png` (64x64 Seamless Blocked Terrain)
# =============================================================================


def build_ter_toxic_sludge(pal: LockedPalette) -> Image.Image:
    """Viscous radioactive green toxic sludge pool (64x64 seamless, blocked, dL=17.7)."""
    w, h = 64, 64
    c_deep_grn = pal.tone("lawn", 2)     # L=52.5
    c_body_grn = pal.tone("foliage", 4)  # L=57.8
    c_murk_teal = pal.tone("midori", 4)  # L=58.3
    c_scum_olv = pal.tone("moss", 3)     # L=59.2
    c_chem_em = pal.tone("green", 3)     # L=60.8
    c_chem_teal = pal.tone("teal", 3)    # L=62.0
    c_glow_grn = pal.tone("lawn", 4)     # L=62.8
    c_foam_sage = pal.tone("midori", 5)  # L=68.5
    c_bubble_hi = pal.tone("moss", 4)    # L=70.2

    surf = PixelSurface(w, h, pal, fill=c_body_grn, wrap_x=True, wrap_y=True)

    # Toroidally periodic domain-warped swirl flow fields (3/4 foreshortened horizontally)
    warp_x = build_foreshortened_field(w, h, seed=4401, rx=5, ry=3, passes=2)
    warp_y = build_foreshortened_field(w, h, seed=4402, rx=5, ry=3, passes=2)
    slick_hue = build_foreshortened_field(w, h, seed=4403, rx=4, ry=2, passes=2)

    for y in range(h):
        for x in range(w):
            # Domain-warped toroidal coordinates -> viscous slow-churning vortex ribbons
            ux = x + 6.5 * warp_x[y][x]
            uy = y + 4.2 * warp_y[y][x]

            swirl_a = math.sin(TAU * (1.0 * ux + 2.0 * uy) / 64.0 + 0.5)
            swirl_b = math.cos(TAU * (2.0 * ux - 3.0 * uy) / 64.0 + 1.4)
            eddy = math.sin(TAU * (3.0 * ux + 1.0 * uy) / 64.0 - 0.8)

            flow = 0.48 * swirl_a + 0.34 * swirl_b + 0.18 * eddy
            chem = slick_hue[y][x]

            if flow < -0.46:
                col = c_deep_grn
            elif flow < -0.14:
                col = c_body_grn if chem > -0.22 else c_murk_teal
            elif flow < 0.16:
                if chem > 0.30:
                    col = c_scum_olv
                elif chem < -0.28:
                    col = c_murk_teal
                else:
                    col = c_body_grn
            elif flow < 0.44:
                if chem < -0.18:
                    col = c_chem_teal
                elif chem > 0.25:
                    col = c_scum_olv
                else:
                    col = c_chem_em
            elif flow < 0.70:
                col = c_glow_grn if chem >= -0.10 else c_chem_teal
            else:
                # Brightest swirl crests cushioned with c_glow_grn / c_foam_sage
                col = c_foam_sage if flow > 0.82 else c_glow_grn
            surf.put(x, y, col)

    surf.despckle_torus(passes=1)

    # Layer 2: Subtle acid micro-bubbles (3x2 & 2x2 viscous blisters cushioned so adj_dl stays low)
    bubbles_large = [
        (10, 11), (36, 8), (54, 19),
        (21, 31), (47, 37), (7, 49),
        (31, 55), (58, 52),
    ]
    for bx, by in bubbles_large:
        # Cushion ring around bubble so L=70.2 never touches L=52.5 directly
        for dy in range(-1, 3):
            for dx in range(-1, 4):
                if surf.get(bx + dx, by + dy) == c_deep_grn:
                    surf.put(bx + dx, by + dy, c_body_grn)
        # 3x2 foreshortened acid blister: sunlit NW specular, darker olive-green SE interior
        surf.put(bx, by, c_bubble_hi)
        surf.put(bx + 1, by, c_foam_sage)
        surf.put(bx + 2, by, c_glow_grn)
        surf.put(bx, by + 1, c_glow_grn)
        surf.put(bx + 1, by + 1, c_scum_olv)
        surf.put(bx + 2, by + 1, c_chem_em)

    bubbles_small = [
        (14, 13), (33, 11), (51, 22), (25, 29),
        (44, 40), (11, 52), (28, 58), (62, 49),
        (18, 6), (42, 23), (4, 34), (53, 62),
    ]
    for bx, by in bubbles_small:
        for dy in range(-1, 2):
            for dx in range(-1, 3):
                if surf.get(bx + dx, by + dy) == c_deep_grn:
                    surf.put(bx + dx, by + dy, c_body_grn)
        surf.put(bx, by, c_bubble_hi)
        surf.put(bx + 1, by, c_glow_grn)
        surf.put(bx, by + 1, c_scum_olv)

    return surf.to_image()


# =============================================================================
# 7. Reusable Wasteland 3/4 Micro-Props (Sandbags, Scrap Tires, Barbed Wire)
# =============================================================================


def draw_sandbag_h(
    surf: PixelSurface, pal: LockedPalette, x0: int, y0: int, w: int, h: int,
    tie_right: bool = True, variant: int = 0,
) -> None:
    """Sculpt a plump 3/4 burlap sandbag with soil[0] contour & stitched seam."""
    c_out, c_sh_dk, c_sh_mid = pal.tone("soil", 0), pal.tone("soil", 2), pal.tone("earth", 1)
    c_mid = pal.tone("earth", 3) if variant % 2 == 0 else pal.tone("straw", 2)
    c_top = pal.tone("straw", 3) if variant % 2 == 0 else pal.tone("cream", 2)
    c_hi = pal.tone("cream", 3) if variant % 2 == 0 else pal.tone("straw", 4)
    c_seam = pal.tone("earth", 0)

    for dy in range(h):
        for dx in range(w):
            if (dx in (0, w - 1)) and (dy in (0, h - 1)):
                continue
            on_edge = (
                dx in (0, w - 1) or dy in (0, h - 1)
                or (dx in (1, w - 2) and dy in (0, h - 1))
            )
            if on_edge:
                surf.put(x0 + dx, y0 + dy, c_sh_mid if (dy == 0 and 2 <= dx <= w - 3) else c_out)
                continue
            if dy == 1:
                col = c_hi if dx < (w * 2) // 3 else c_top
            elif dy == 2:
                col = c_top if dx < w // 2 else c_mid
            elif dy == h - 2:
                col = c_sh_dk if dx > w // 3 else c_sh_mid
            else:
                col = c_mid if ((dx + dy + variant) % 3 != 0) else c_sh_mid
            if dy == h // 2 and dx % 2 == 1 and 2 <= dx <= w - 3:
                col = c_seam
            surf.put(x0 + dx, y0 + dy, col)

    tx, cy = ((x0 + w) if tie_right else (x0 - 1)), y0 + h // 2
    surf.put(tx, cy - 1, c_out)
    surf.put(tx, cy, c_top)
    surf.put(tx, cy + 1, c_out)


def draw_scrap_tire_3q(
    surf: PixelSurface, pal: LockedPalette, cx: int, cy: int, leaning: bool = False,
) -> None:
    """Sculpt a chunky 3/4 black rubber scrap tire (~12x8 px) in kuro[0..4]."""
    k0, k1, k2, k3, k4 = (pal.tone("kuro", i) for i in range(5))
    c_mud = pal.tone("soil", 2)
    rows = (
        [
            "...0233320..", ".0234433220.", "023200001220", "032000000120",
            "022100002310", "012233322110", ".01212121m0.", "..00101000..",
        ]
        if not leaning
        else [
            "..0233320...", ".034432210..", "03320001210.", "03200000220.",
            "022100023110", ".01233321m10", "..012121110.", "...0001000..",
        ]
    )
    cmap = {"0": k0, "1": k1, "2": k2, "3": k3, "4": k4, "m": c_mud}
    x0, y0 = cx - 6, cy - 4
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                surf.put(x0 + dx, y0 + dy, cmap[ch])


# =============================================================================
# 8. Sprite 5 — `wl-w12-corrugated-wall-h.png` (64x32 Horizontal Barricade)
# =============================================================================


def build_corrugated_wall_h(pal: LockedPalette) -> Image.Image:
    """Horizontally seamless (mod-64 X) 64x32 corrugated iron & tire/sandbag barricade."""
    w, h = 64, 32
    surf = PixelSurface(w, h, pal, fill=CLEAR, wrap_x=True, wrap_y=False)

    # Material ramps
    st = [pal.tone("steel", i) for i in range(7)]
    ib = [pal.tone("ibushi", i) for i in range(8)]
    kr = [pal.tone("kuro", i) for i in range(8)]
    ak = [pal.tone("aka", i) for i in range(8)]
    br = [pal.tone("brick", i) for i in range(7)]
    ch = [pal.tone("cha", i) for i in range(8)]
    wd = [pal.tone("wood", i) for i in range(7)]
    yl = [pal.tone("yellow", i) for i in range(6)]
    asph0 = pal.tone("asphalt", 0)
    asph1 = pal.tone("asphalt", 1)

    # -------------------------------------------------------------------------
    # Step A: Continuous Grounded Contact Shadow Along South Foot (y=28..31)
    # -------------------------------------------------------------------------
    for x in range(w):
        bulge = 1 if (x % 16 in (4, 5, 6, 7, 8, 9, 10)) else 0
        surf.hspan(x, x, 28, asph1)
        surf.hspan(x, x, 29, kr[0])
        if bulge or (x % 8 in (2, 3, 4, 5)):
            surf.put(x, 30, asph0)

    # -------------------------------------------------------------------------
    # Step B: Four Overlapping Salvaged Corrugated Panels (mod-64 seamless!)
    #   Posts sit at x=14..18 (center 16) and x=46..50 (center 48).
    #   Span 1 (x=19..32): Oxidized terracotta/brick rust corrugated iron
    #   Span 2 (x=33..45): Dark weathered ibushi corrugated iron + hazard patch
    #   Span 3 (x=51..63 -> 0..2): Galvanized zinc steel corrugated sheet (wraps x=0!)
    #   Span 4 (x=3..13): Patched rust-streaked steel corrugated sheet
    # -------------------------------------------------------------------------
    def panel_scheme(x_mod: int) -> str:
        if 19 <= x_mod <= 32:
            return "rust"
        if 33 <= x_mod <= 45:
            return "dark_salvage"
        if x_mod >= 51 or x_mod <= 2:
            return "zinc_wrap"
        return "weathered_steel"

    # Top profile height of each panel sheet (slight jagged salvage unevenness 6..7)
    top_y_by_x: List[int] = []
    for x in range(w):
        sch = panel_scheme(x)
        rib_phase = x % 4  # 4px corrugated wave period (divides 64 cleanly!)
        wave_dip = 1 if rib_phase in (2, 3) else 0
        base_top = 6 if sch in ("zinc_wrap", "rust") else 7
        top_y_by_x.append(base_top + wave_dip)

    # Paint 3/4 Top Thickness Plane of the Wall Header & Corrugated Cap (y=6..11)
    # Behind the corrugated front lip sits a thick timber + steel backing beam (y=7..10)
    for x in range(w):
        ty = top_y_by_x[x]
        sch = panel_scheme(x)
        # Backing beam top plane (visible behind corrugated sheet top edge)
        surf.put(x, ty - 1, st[0] if sch != "rust" else br[0])
        surf.put(x, ty, st[5] if sch == "zinc_wrap" else (ak[5] if sch == "rust" else ib[5]))
        # 3/4 horizontal backing beam thickness (3px visible top plane!)
        surf.put(x, ty + 1, wd[4] if (x % 2 == 0) else wd[5])
        surf.put(x, ty + 2, wd[3])
        surf.put(x, ty + 3, wd[1])

    # Paint Vertical Corrugated Wall Face (y = ty+3 .. 27)
    for x in range(w):
        sch = panel_scheme(x)
        rib = x % 4  # 0: lit crest, 1: mid slope, 2: deep flute shadow, 3: rising slope
        y_start = top_y_by_x[x] + 3
        y_end = 27

        # Vertical overlap seam dark line between salvage sheets at x=3 and x=33
        is_overlap_seam = x in (3, 33)

        for y in range(y_start, y_end + 1):
            if y == y_end:
                surf.put(x, y, br[0] if sch == "rust" else st[0])
                continue

            # Vertical grime & bottom rust splash gradient near ground
            grime = 1 if y >= 23 else 0
            rust_bleed = (hash_torus(x, y, w, h, 4501) % 7 == 0) and (y >= 20)

            if is_overlap_seam:
                col = br[0] if sch == "rust" else st[0]
                if y in (13, 19, 24):
                    col = st[5]  # bright seam rivet
                surf.put(x, y, col)
                continue

            if sch == "zinc_wrap":
                tones = (st[5], st[4], st[2], st[3])
                col = tones[rib]
                if grime:
                    col = st[max(1, (4 - rib) - 1)]
                if rust_bleed:
                    col = ch[3] if rib == 2 else ch[4]
            elif sch == "rust":
                tones = (ak[5], ak[4], br[2], ak[3])
                col = tones[rib]
                if y >= 22:
                    col = br[1] if rib == 2 else br[3]
                elif (x + y * 3) % 11 == 0:
                    col = ch[5]
            elif sch == "dark_salvage":
                tones = (ib[4], ib[3], ib[1], ib[2])
                col = tones[rib]
                if rust_bleed:
                    col = br[2] if rib == 2 else ak[3]
            else:  # weathered_steel
                tones = (st[4], ib[4], st[1], st[3])
                col = tones[rib]
                if (x * 5 + y) % 9 == 0 or y >= 22:
                    col = ch[4] if rib in (0, 1) else br[2]

            surf.put(x, y, col)

    # -------------------------------------------------------------------------
    # Step C: Horizontal Steel Angle-Iron Stringer Rail & Bolted Salvage Patches
    # -------------------------------------------------------------------------
    for x in range(w):
        surf.put(x, 16, st[5] if x % 4 != 2 else st[4])
        surf.put(x, 17, st[2] if x % 4 != 2 else st[1])
        if x % 8 == 2:
            surf.put(x, 16, st[6])  # hex bolt highlight
            surf.put(x, 18, br[2])  # faint rust weep below bolt

    # Salvaged yellow/black hazard road-sign armor patch bolted at x=35..43, y=12..19
    for dy in range(8):
        for dx in range(9):
            px, py = 35 + dx, 12 + dy
            if dx in (0, 8) or dy in (0, 7):
                surf.put(px, py, wd[0])
            else:
                # Diagonal hazard stripes (yellow[3..4] vs kuro[1..2])
                stripe = ((dx + dy) // 2) % 2 == 0
                if stripe:
                    surf.put(px, py, yl[4] if dy <= 2 else yl[3])
                else:
                    surf.put(px, py, kr[2] if dy <= 2 else kr[1])
    for bx, by in ((36, 13), (42, 13), (36, 18), (42, 18)):
        surf.put(bx, by, st[6])

    # Rusted copper/terracotta weld patch bridging seam at x=61..63 -> 0..2, y=11..16
    for dy in range(6):
        for dx in range(6):
            px, py = 61 + dx, 11 + dy
            if dx in (0, 5) or dy in (0, 5):
                surf.put(px, py, br[0])
            else:
                surf.put(px, py, ak[5] if (dx + dy < 5) else ak[3])
    surf.put(62, 12, st[5])
    surf.put(1, 12, st[5])
    surf.put(62, 15, st[4])
    surf.put(1, 15, st[4])

    # -------------------------------------------------------------------------
    # Step D: Two Heavy 3/4 Structural H-Beam Posts (x=14..18 and x=46..50)
    # -------------------------------------------------------------------------
    for post_x in (14, 46):
        # 3/4 H-beam top cross-section cap at y=5..9 (clear H-flange geometry!)
        surf.hspan(post_x, post_x + 4, 5, st[0])
        surf.hspan(post_x, post_x + 4, 6, st[5])      # rear H-flange sunlit
        surf.put(post_x, 7, st[1])
        surf.put(post_x + 1, 7, st[2])
        surf.put(post_x + 2, 7, st[4])                # center web
        surf.put(post_x + 3, 7, st[2])
        surf.put(post_x + 4, 7, st[1])
        surf.hspan(post_x, post_x + 4, 8, st[6])      # front H-flange bright edge
        surf.hspan(post_x, post_x + 4, 9, st[1])

        # Vertical H-beam column shaft (y=10..27) with recessed web & riveted flanges
        for y in range(10, 28):
            surf.put(post_x, y, st[0])
            surf.put(post_x + 1, y, st[4] if y < 22 else ch[3])  # lit west flange
            surf.put(post_x + 2, y, st[1] if y % 4 != 0 else st[3])  # recessed web
            surf.put(post_x + 3, y, st[3] if y < 23 else br[2])  # east flange
            surf.put(post_x + 4, y, st[0])
            if y in (12, 16, 20, 24):
                surf.put(post_x + 1, y, st[5])
                surf.put(post_x + 3, y, st[4])

    # -------------------------------------------------------------------------
    # Step E: Top Barbed-Wire / Razor-Wire Coils (y=0..6, mod-64 X seamless!)
    # -------------------------------------------------------------------------
    # Angled V-struts welded to the two H-beam posts + intermediate brackets
    for bracket_x in (0, 16, 32, 48):
        surf.line(bracket_x - 2, 1, bracket_x, 5, st[2])
        surf.line(bracket_x + 2, 1, bracket_x, 5, st[1])
        surf.put(bracket_x - 2, 1, st[4])
        surf.put(bracket_x + 2, 1, st[3])

    # Continuous double-helix concertina loops (8 loops of 8px period = 64px exact!)
    for x in range(w):
        ph = (x % 8) / 8.0 * TAU
        y_a = int(round(3.0 + 2.1 * math.sin(ph)))
        y_b = int(round(3.2 + 2.0 * math.cos(ph + 0.5)))

        # Back wire strand
        surf.put(x, y_b, st[2] if y_b >= 3 else st[3])
        # Front sunlit wire strand
        surf.put(x, y_a, st[5] if y_a <= 2 else (st[4] if y_a == 3 else st[1]))

        # Sharp 4-point razor barbs at loop crests and crossings
        if x % 8 == 2:
            surf.put(x, max(0, y_a - 1), st[6])
            surf.put(x + 1, y_a, st[0])
        elif x % 8 == 6:
            surf.put(x, max(0, y_b - 1), st[5])
            surf.put(x - 1, y_b + 1, st[1])

    # Tension wire running horizontally through coil center (y=3)
    for x in range(w):
        if surf.get(x, 3) == CLEAR and x % 2 == 0:
            surf.put(x, 3, st[2])

    # -------------------------------------------------------------------------
    # Step F: South Base Buttress — Stacked Burlap Sandbags & Scrap Tires!
    #   Placed along y=19..30 so they overlap across x=0/63 seamlessly too.
    # -------------------------------------------------------------------------
    # Bottom course of sandbags wrapping across x=57..63 -> 0..7, x=18..39
    draw_sandbag_h(surf, pal, x0=58, y0=24, w=11, h=6, tie_right=True, variant=0)
    draw_sandbag_h(surf, pal, x0=18, y0=24, w=11, h=6, tie_right=False, variant=1)
    draw_sandbag_h(surf, pal, x0=28, y0=24, w=11, h=6, tie_right=True, variant=2)
    # Upper stacked sandbags in pyramid course
    draw_sandbag_h(surf, pal, x0=61, y0=20, w=10, h=5, tie_right=False, variant=1)
    draw_sandbag_h(surf, pal, x0=22, y0=20, w=11, h=5, tie_right=True, variant=0)

    # Scrap rubber tires buttressing H-beam posts & mid-wall (x=11, x=45, x=51)
    draw_scrap_tire_3q(surf, pal, cx=12, cy=26, leaning=False)
    draw_scrap_tire_3q(surf, pal, cx=44, cy=26, leaning=False)
    draw_scrap_tire_3q(surf, pal, cx=50, cy=23, leaning=True)
    draw_scrap_tire_3q(surf, pal, cx=46, cy=28, leaning=False)

    return surf.to_image()


# =============================================================================
# 9. Sprite 6 — `wl-w12-corrugated-wall-v.png` (16x64 Vertical Barricade)
# =============================================================================


def build_corrugated_wall_v(pal: LockedPalette) -> Image.Image:
    """Vertically seamless (mod-64 Y) 16x64 barricade wall with x=2..13 solid core."""
    w, h = 16, 64
    surf = PixelSurface(w, h, pal, fill=CLEAR, wrap_x=False, wrap_y=True)

    st = [pal.tone("steel", i) for i in range(7)]
    ib = [pal.tone("ibushi", i) for i in range(8)]
    kr = [pal.tone("kuro", i) for i in range(8)]
    ak = [pal.tone("aka", i) for i in range(8)]
    br = [pal.tone("brick", i) for i in range(7)]
    ch = [pal.tone("cha", i) for i in range(8)]
    wd = [pal.tone("wood", i) for i in range(7)]
    yl = [pal.tone("yellow", i) for i in range(6)]
    sw = [pal.tone("straw", i) for i in range(6)]
    ea = [pal.tone("earth", i) for i in range(6)]
    so = [pal.tone("soil", i) for i in range(6)]
    asph0 = pal.tone("asphalt", 0)

    # -------------------------------------------------------------------------
    # Step A: Base Solid 12px-Thick Double-Sided Corrugated Wall (x=2..13, y=0..63)
    #   Divided into 4 salvaged sheet segments along Y (wrapping mod-64):
    #     - y=50..63 -> 0..11 : Galvanized zinc steel west + rust east (wraps y=0!)
    #     - y=18..43          : Oxidized terracotta/rust west + dark ibushi east
    #     - y=12..17 & 44..49 : Heavy 3/4 structural H-beam columns (32px period!)
    # -------------------------------------------------------------------------
    for y in range(h):
        in_seg_rust = 18 <= y <= 43
        rib = y % 4  # 4px horizontal corrugation wave running along the N-S sheets!
        # Slight 1px wavy edge in the sheet metal inside x=3..12 while x=2..13 stays solid
        west_contour = br[0] if in_seg_rust else st[0]
        east_contour = kr[0]

        # x=2: West outer contour
        surf.put(2, y, west_contour)

        # x=3..4: Sunlit west corrugated sheet face (catches strong NW daylight)
        if in_seg_rust:
            w3 = (ak[5], ak[4], br[3], ak[4])[rib]
            w4 = (ak[4], ak[3], br[2], ch[4])[rib]
        else:
            w3 = (st[5], st[4], st[3], st[4])[rib]
            w4 = (st[4], ib[4], st[2], st[3])[rib]
            if (y * 3) % 11 == 0:
                w4 = ch[4]  # weathered rust streak on zinc sheet
        surf.put(3, y, w3)
        surf.put(4, y, w4)

        # x=5..10: Thick 3/4 Top Cavity / Timber-and-Channel Core Cap
        # Shows unmistakable 3/4 top thickness between the west & east corrugated skins!
        surf.put(5, y, wd[1] if rib == 2 else st[1])  # inner west lip shadow
        surf.put(6, y, wd[5] if (y % 8 != 0) else st[4])  # sunlit timber spacer plank
        surf.put(7, y, wd[4] if (y % 2 == 0) else wd[3])
        surf.put(8, y, wd[3] if (y % 8 != 0) else st[3])
        surf.put(9, y, wd[2])
        surf.put(10, y, st[4] if not in_seg_rust else ak[4])  # east sheet top rim catching sun!

        # x=11..12: Shaded east corrugated sheet face
        if in_seg_rust:
            e11 = (ib[3], ib[2], ib[1], br[2])[rib]
            e12 = (ib[2], ib[1], kr[1], br[1])[rib]
        else:
            e11 = (st[3], st[2], st[1], ib[2])[rib]
            e12 = (st[2], st[1], kr[1], st[1])[rib]
        surf.put(11, y, e11)
        surf.put(12, y, e12)

        # x=13: Deep east shadow edge
        surf.put(13, y, east_contour)

        # Cross-tie steel spacer bolts every 8px along the wall cap
        if y % 8 == 3:
            surf.put(5, y, st[5])
            surf.put(6, y, st[3])
            surf.put(9, y, st[3])
            surf.put(10, y, st[5])

    # -------------------------------------------------------------------------
    # Step B: Bolted Terracotta & Brass Salvage Patch Plates (wrapping-safe)
    # -------------------------------------------------------------------------
    # 1) Bolted brass/hazard salvage reinforcement plate at y=2..8 (near top, clear of seam)
    for py in range(2, 9):
        for px in range(4, 12):
            if py in (2, 8) or px in (4, 11):
                surf.put(px, py, wd[0])
            else:
                surf.put(px, py, yl[3] if (px + py) % 3 != 0 else yl[2])
    for bx, by in ((5, 3), (10, 3), (5, 7), (10, 7)):
        surf.put(bx, by, yl[4])

    # 2) Heavy rusted boiler-plate patch bolted across west/top cap at y=27..35
    for py in range(27, 36):
        for px in range(3, 11):
            if py in (27, 35) or px in (3, 10):
                surf.put(px, py, br[0])
            else:
                surf.put(px, py, ak[4] if px <= 6 else (ak[3] if px <= 8 else br[3]))
    for bx, by in ((4, 28), (9, 28), (4, 34), (9, 34)):
        surf.put(bx, by, st[5])

    # 3) Galvanized steel splice plate wrapping cleanly across y=61..63 -> 0..1!
    for dy in range(5):
        py = 61 + dy
        for px in range(4, 12):
            if dy in (0, 4) or px in (4, 11):
                surf.put(px, py, st[0])
            else:
                surf.put(px, py, st[4] if px <= 7 else st[3])
    surf.put(5, 62, yl[3])
    surf.put(10, 62, yl[3])
    surf.put(5, 0, yl[3])
    surf.put(10, 0, yl[3])

    # -------------------------------------------------------------------------
    # Step C: Two Heavy 3/4 Structural H-Beam Posts (y=12..17 and y=44..49)
    #   Includes x=1..14 base gusset lugs so columns read as stout iron pillars!
    # -------------------------------------------------------------------------
    for post_y in (12, 44):
        # Gusset foot lugs protruding 1px on west (x=1) and east (x=14)
        for dy in (1, 2, 3, 4):
            surf.put(1, post_y + dy, st[0] if dy in (1, 4) else st[3])
            surf.put(14, post_y + dy, kr[0])

        # North border of H-beam top flange (y = post_y)
        surf.hspan(2, 13, post_y, st[0])
        # North H-flange bar (y = post_y + 1)
        surf.put(2, post_y + 1, st[0])
        surf.hspan(3, 11, post_y + 1, st[5])
        surf.put(12, post_y + 1, st[3])
        surf.put(13, post_y + 1, kr[0])

        # Recessed H-beam center web + vertical side flanges (dy = 2, 3)
        for dy in (2, 3):
            ry = post_y + dy
            surf.put(2, ry, st[0])
            surf.put(3, ry, st[5])  # sunlit west flange
            surf.put(4, ry, st[2])
            surf.put(5, ry, st[1])  # recessed pocket
            surf.put(6, ry, st[2])
            surf.put(7, ry, st[4])  # center steel web
            surf.put(8, ry, st[3])
            surf.put(9, ry, st[1])  # recessed pocket
            surf.put(10, ry, st[2])
            surf.put(11, ry, st[4])  # east flange top
            surf.put(12, ry, st[2])
            surf.put(13, ry, kr[0])

        # South H-flange bright 3/4 edge (y = post_y + 4) + drop shadow (y = post_y + 5)
        surf.put(2, post_y + 4, st[0])
        surf.hspan(3, 10, post_y + 4, st[6])
        surf.hspan(11, 12, post_y + 4, st[4])
        surf.put(13, post_y + 4, kr[0])
        surf.hspan(2, 13, post_y + 5, st[0])

        # Corner anchor bolts on H-beam flanges
        surf.put(4, post_y + 1, yl[4])
        surf.put(11, post_y + 1, yl[3])

    # -------------------------------------------------------------------------
    # Step D: Sandbag Toe Reinforcements Along West (x=1..4) & East (x=11..14)
    #   Sculpted as vertical 3/4 burlap sacks buttressing the wall toes!
    # -------------------------------------------------------------------------
    west_bags = [(20, 7), (36, 7), (52, 7)]
    for by0, bh in west_bags:
        for dy in range(bh):
            ry = by0 + dy
            if dy in (0, bh - 1):
                surf.put(1, ry, so[0])
                surf.put(2, ry, so[2])
                surf.put(3, ry, ea[2])
            else:
                surf.put(1, ry, so[0])
                surf.put(2, ry, sw[4] if dy <= 2 else sw[3])
                surf.put(3, ry, sw[2] if dy != bh // 2 else ea[1])
                surf.put(4, ry, so[1])

    east_bags = [(5, 6), (23, 7), (38, 6), (54, 7)]
    for by0, bh in east_bags:
        for dy in range(bh):
            ry = by0 + dy
            if dy in (0, bh - 1):
                surf.put(12, ry, so[1])
                surf.put(13, ry, so[0])
                surf.put(14, ry, asph0)
            else:
                surf.put(11, ry, so[0])
                surf.put(12, ry, sw[2] if dy <= 2 else ea[3])
                surf.put(13, ry, ea[1] if dy != bh // 2 else so[1])
                surf.put(14, ry, so[0])
                if 0 <= 15 < w and dy >= 2:
                    surf.put(15, ry, asph0)  # subtle 1px ground shadow cast east

    # -------------------------------------------------------------------------
    # Step E: Continuous North-South Barbed-Wire Spiral Over Top Cap (y=0..63!)
    #   8 complete helical loops of 8px period -> wraps y=63 to y=0 seamlessly!
    # -------------------------------------------------------------------------
    for y in range(h):
        ph = (y % 8) / 8.0 * TAU
        x_a = int(round(7.5 + 2.2 * math.sin(ph)))
        x_b = int(round(7.5 + 2.0 * math.cos(ph + 0.4)))

        # Lower strand shadow + wire
        surf.put(x_b, y, st[2] if x_b >= 8 else st[3])
        # Upper glinting razor strand
        surf.put(x_a, y, st[6] if x_a <= 6 else (st[5] if x_a <= 8 else st[3]))
        if x_a + 1 <= 11 and y % 2 == 0:
            surf.put(x_a + 1, y, st[0])  # crisp coil drop shadow on cap

        # 4-point barbs glinting every 4px along the spiral
        if y % 8 == 2:
            surf.put(max(3, x_a - 1), y, st[6])
            surf.put(min(11, x_a + 1), y, st[1])
        elif y % 8 == 6:
            surf.put(min(11, x_b + 1), y, st[5])
            surf.put(max(4, x_b - 1), y, st[1])

    # Final safety pass: assert x=2..13 is 100% opaque on every row y=0..63!
    for y in range(h):
        for x in range(2, 14):
            if surf.get(x, y)[3] != 255:
                raise AssertionError(f"Non-opaque pixel inside x=2..13 barrier core at ({x}, {y})")

    return surf.to_image()


# =============================================================================
# 10. Self-Test Gate & Batch Output Entrypoint
# =============================================================================


def audit_image_toroidal(
    img: Image.Image,
    pal: LockedPalette,
    name: str,
    require_full_opaque: bool = False,
    wrap_x: bool = False,
    wrap_y: bool = False,
    max_dl: Optional[float] = None,
    max_adj: Optional[float] = None,
) -> Dict[str, float]:
    """Run strict internal + wrap-boundary verification before writing to disk."""
    w, h = img.size
    surf = PixelSurface.from_image(img, pal, wrap_x=wrap_x, wrap_y=wrap_y)
    m = surf.measure_metrics()

    if m["pv"] != 0:
        raise RuntimeError(f"{name}: palette_violations={int(m['pv'])} (must be 0)")
    if m["av"] != 0:
        raise RuntimeError(f"{name}: alpha_violations={int(m['av'])} (must be 0)")
    if m["black"] != 0:
        raise RuntimeError(f"{name}: pure_black_pixels={int(m['black'])} (must be 0)")
    if require_full_opaque and int(m["opaque"]) != w * h:
        raise RuntimeError(
            f"{name}: opaque={int(m['opaque'])} != {w * h} (terrains must be 100% opaque)"
        )
    if max_dl is not None and m["dl"] > max_dl:
        raise RuntimeError(f"{name}: dL={m['dl']:.2f} exceeds target cap {max_dl:.2f}")
    if max_adj is not None and m["adj"] > max_adj:
        raise RuntimeError(f"{name}: adj_dL={m['adj']:.2f} exceeds target cap {max_adj:.2f}")
    seam_cap = (max_adj + 1.0) if max_adj is not None else max(12.0, m["adj"] * 1.45)
    if wrap_x and m["seam_x"] > seam_cap:
        raise RuntimeError(f"{name}: X-wrap seam dL={m['seam_x']:.2f} exceeds {seam_cap:.2f}")
    if wrap_y and m["seam_y"] > seam_cap:
        raise RuntimeError(f"{name}: Y-wrap seam dL={m['seam_y']:.2f} exceeds {seam_cap:.2f}")

    return m


# =============================================================================
# 11. Micro-Detail Polish Passes (Rivets, Weld Beads, Graffiti Stencil, Scuffs)
# =============================================================================


def enrich_tarmac_road_markings(img: Image.Image, pal: LockedPalette) -> Image.Image:
    """Add faded sun-bleached lane remnant dashes & tar beads within dL <= 18.0."""
    w, h = img.size
    surf = PixelSurface.from_image(img, pal, wrap_x=True, wrap_y=True)
    c_tar_dk = pal.tone("tarmac", 2)
    c_base = pal.tone("tarmac", 3)
    c_worn = pal.tone("tarmac", 4)
    c_bleach = pal.tone("tarmac", 5)
    c_dust = pal.tone("stone", 2)
    c_fissure = pal.tone("tarmac", 1)

    for y_start, y_end in ((4, 19), (38, 53)):
        for y in range(y_start, y_end + 1):
            for x in (31, 32, 33):
                if surf.get(x, y) == c_fissure:
                    continue
                chip = hash_torus(x, y, w, h, 5101) % 7
                if chip in (0, 1):
                    continue
                if x in (31, 33):
                    surf.put(x, y, c_worn if chip == 2 else c_bleach)
                else:
                    surf.put(x, y, c_dust if chip >= 4 else c_bleach)
            for sx in (30, 34):
                if surf.get(sx, y) == c_tar_dk:
                    surf.put(sx, y, c_base)

    tar_beads = [
        (23, 6), (22, 14), (26, 25), (23, 39),
        (20, 54), (11, 33), (35, 34), (51, 35),
    ]
    for bx, by in tar_beads:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if surf.get(bx + dx, by + dy) in (c_dust, c_bleach):
                surf.put(bx + dx, by + dy, c_worn)
        surf.put(bx, by, c_tar_dk)

    return surf.to_image()


def enrich_rust_dust_relics(img: Image.Image, pal: LockedPalette) -> Image.Image:
    """Add half-buried oxidized rebar traces & sand tails within dL <= 18.0."""
    surf = PixelSurface.from_image(img, pal, wrap_x=True, wrap_y=True)
    c_trough_dk = pal.tone("earth", 1)
    c_rust_dk = pal.tone("cha", 4)
    c_terra_dk = pal.tone("aka", 4)
    c_ochre_mid = pal.tone("cedar", 3)
    c_rust_lt = pal.tone("cha", 5)
    c_tan_lt = pal.tone("earth", 4)
    c_crest = pal.tone("cedar", 4)

    for rx, ry, rlen in ((31, 20, 6), (60, 10, 5), (14, 48, 5)):
        for i in range(rlen):
            px, py = rx + i, ry + (i // 3)
            for dy in (-1, 0, 1):
                if surf.get(px, py + dy) == c_crest:
                    surf.put(px, py + dy, c_rust_lt)
            surf.put(px, py, c_rust_dk if i % 2 == 0 else c_terra_dk)
            surf.put(px, py - 1, c_rust_lt if i < rlen - 1 else c_ochre_mid)
            if i in (1, rlen - 2):
                surf.put(px, py + 1, c_trough_dk)

    for tx, ty, tlen in ((10, 10, 4), (32, 7, 4), (44, 28, 4), (37, 47, 4)):
        for dx in range(tlen):
            surf.put(tx + dx, ty, c_tan_lt if dx < 2 else c_rust_lt)

    return surf.to_image()


def enrich_bunker_slab_utility_covers(img: Image.Image, pal: LockedPalette) -> Image.Image:
    """Inset two flush cast-concrete conduit hatches inside precast slabs."""
    surf = PixelSurface.from_image(img, pal, wrap_x=True, wrap_y=True)
    c_joint = pal.tone("lane", 0)
    c_scuff_dk = pal.tone("pavement", 3)
    c_slab_sh = pal.tone("lane", 1)
    c_slab_lo = pal.tone("lane", 2)
    c_slab_mid = pal.tone("lane", 3)
    c_bevel_lo = pal.tone("lane", 4)
    c_bevel_hi = pal.tone("lane", 5)

    for hx, hy, hw, hh in ((14, 8, 10, 6), (22, 40, 10, 6)):
        for dy in range(hh):
            for dx in range(hw):
                px, py = hx + dx, hy + dy
                if dx == 0 or dy == 0:
                    surf.put(px, py, c_scuff_dk)
                elif dx == hw - 1 or dy == hh - 1:
                    surf.put(px, py, c_bevel_lo)
                elif dy == 1 and 1 <= dx <= hw - 2:
                    surf.put(px, py, c_bevel_hi if dx <= 4 else c_bevel_lo)
                else:
                    surf.put(px, py, c_slab_lo if (dx + dy) % 2 == 0 else c_slab_sh)
        surf.put(hx + hw // 2, hy + hh // 2, c_joint)
        surf.put(hx + hw // 2 - 1, hy + hh // 2, c_slab_mid)

    return surf.to_image()


def enrich_toxic_sludge_iridescence(img: Image.Image, pal: LockedPalette) -> Image.Image:
    """Add concentric ripple rings around chemical vents within dL <= 18.5."""
    surf = PixelSurface.from_image(img, pal, wrap_x=True, wrap_y=True)
    c_deep_grn = pal.tone("lawn", 2)
    c_body_grn = pal.tone("foliage", 4)
    c_chem_em = pal.tone("green", 3)
    c_chem_teal = pal.tone("teal", 3)
    c_glow_grn = pal.tone("lawn", 4)

    ring_offsets = ((-3, 0), (4, 0), (-2, -2), (3, -2), (-2, 2), (3, 2), (0, -2), (1, 2))
    for vx, vy in ((37, 9), (22, 32), (8, 50)):
        for ox, oy in ring_offsets:
            px, py = vx + ox, vy + oy
            cur = surf.get(px, py)
            if cur == c_deep_grn:
                surf.put(px, py, c_body_grn)
            elif cur == c_body_grn:
                surf.put(px, py, c_chem_teal if (ox + oy) % 2 == 0 else c_chem_em)
            elif cur == c_chem_em:
                surf.put(px, py, c_glow_grn)

    return surf.to_image()


def enrich_wall_h_survivor_details(img: Image.Image, pal: LockedPalette) -> Image.Image:
    """Add survivor warning stencil, weld scars & rust drips to horizontal wall."""
    surf = PixelSurface.from_image(img, pal, wrap_x=True, wrap_y=False)
    st = [pal.tone("steel", i) for i in range(7)]
    ak = [pal.tone("aka", i) for i in range(8)]
    br = [pal.tone("brick", i) for i in range(7)]
    cr = [pal.tone("cream", i) for i in range(7)]
    rd = [pal.tone("red", i) for i in range(6)]

    stencil_pts = [
        (22, 12, cr[4]), (22, 13, cr[3]), (22, 14, cr[2]),
        (24, 12, rd[3]), (25, 13, rd[4]), (26, 14, rd[3]),
        (26, 12, rd[4]), (24, 14, rd[2]),
        (28, 12, cr[4]), (28, 13, cr[3]), (28, 14, cr[2]),
    ]
    for sx, sy, scol in stencil_pts:
        surf.put(sx, sy, scol)

    for dx in range(4):
        surf.put(54 + dx, 12 + (dx // 2), st[1])
        surf.put(54 + dx, 11 + (dx // 2), st[6])
    for bx, by in ((7, 13), (10, 19), (56, 19)):
        surf.put(bx, by, st[0])
        surf.put(bx + 1, by + 1, st[6])
        surf.put(bx, by + 1, ak[3])
    for rx in (10, 26, 58):
        surf.put(rx, 19, br[2])
        surf.put(rx, 20, ak[3])

    return surf.to_image()


def enrich_wall_v_survivor_details(img: Image.Image, pal: LockedPalette) -> Image.Image:
    """Add riveted tie-straps & bullet nicks to vertical wall (x=2..13 solid)."""
    w, h = img.size
    surf = PixelSurface.from_image(img, pal, wrap_x=False, wrap_y=True)
    st = [pal.tone("steel", i) for i in range(7)]
    ak = [pal.tone("aka", i) for i in range(8)]
    br = [pal.tone("brick", i) for i in range(7)]
    yl = [pal.tone("yellow", i) for i in range(6)]

    for strap_y in (22, 39, 55):
        surf.put(3, strap_y, st[5])
        surf.put(4, strap_y, yl[4])
        surf.put(5, strap_y, st[5])
        surf.put(6, strap_y, st[4])
        surf.put(9, strap_y, st[3])
        surf.put(10, strap_y, st[5])
        surf.put(11, strap_y, st[3])
        surf.put(3, strap_y + 1, st[1])
        surf.put(11, strap_y + 1, st[0])

    for ny in (9, 25, 41, 58):
        surf.put(3, ny, br[1])
        surf.put(4, ny, st[5])
        surf.put(3, ny + 1, ak[4])

    for y in range(h):
        for x in range(2, 14):
            if surf.get(x, y)[3] != 255:
                raise AssertionError(f"Broken solid barrier pixel at ({x}, {y})")

    return surf.to_image()


# =============================================================================
# 12. Detailed ASCII / Diagnostic Summary & Orchestration CLI
# =============================================================================


TERRAIN_SPECS: Tuple[Tuple[str, float, float], ...] = (
    ("wl-w12-ter-cracked-tarmac.png", 18.0, 2.8),
    ("wl-w12-ter-rust-dust.png", 18.0, 2.8),
    ("wl-w12-ter-bunker-slab.png", 18.0, 2.8),
    ("wl-w12-ter-toxic-sludge.png", 18.5, 2.9),
)

WALL_SPECS: Tuple[Tuple[str, bool, bool], ...] = (
    ("wl-w12-corrugated-wall-h.png", True, False),
    ("wl-w12-corrugated-wall-v.png", False, True),
)


def generate_all(
    palette_path: Path,
    ter_dir: Path,
    str_dir: Path,
    emit_x4: bool = False,
) -> None:
    pal = LockedPalette(palette_path)
    ter_dir.mkdir(parents=True, exist_ok=True)
    str_dir.mkdir(parents=True, exist_ok=True)

    # 1. Author & polish the 4 seamless 64x64 terrains
    ter_images: Dict[str, Image.Image] = {
        "wl-w12-ter-cracked-tarmac.png": enrich_tarmac_road_markings(
            build_ter_cracked_tarmac(pal), pal
        ),
        "wl-w12-ter-rust-dust.png": enrich_rust_dust_relics(
            build_ter_rust_dust(pal), pal
        ),
        "wl-w12-ter-bunker-slab.png": enrich_bunker_slab_utility_covers(
            build_ter_bunker_slab(pal), pal
        ),
        "wl-w12-ter-toxic-sludge.png": enrich_toxic_sludge_iridescence(
            build_ter_toxic_sludge(pal), pal
        ),
    }

    for fname, max_dl, max_adj in TERRAIN_SPECS:
        img = ter_images[fname]
        m = audit_image_toroidal(
            img,
            pal,
            fname,
            require_full_opaque=True,
            wrap_x=True,
            wrap_y=True,
            max_dl=max_dl,
            max_adj=max_adj,
        )
        out_path = ter_dir / fname
        img.save(out_path, format="PNG")
        if emit_x4:
            x4 = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
            x4.save(ter_dir / f"{out_path.stem}-x4.png", format="PNG")
        print(
            f"[TER PASS] {fname:32s} {img.width:2d}x{img.height:<2d} "
            f"dL={m['dl']:4.1f}/{max_dl:4.1f} adj={m['adj']:4.2f}/{max_adj:4.2f} "
            f"seamXY=({m['seam_x']:.2f},{m['seam_y']:.2f}) pv={int(m['pv'])} av={int(m['av'])}"
        )

    # 2. Author & polish the 2 seamless corrugated scrap barricade walls
    wall_images: Dict[str, Image.Image] = {
        "wl-w12-corrugated-wall-h.png": enrich_wall_h_survivor_details(
            build_corrugated_wall_h(pal), pal
        ),
        "wl-w12-corrugated-wall-v.png": enrich_wall_v_survivor_details(
            build_corrugated_wall_v(pal), pal
        ),
    }

    for fname, wx, wy in WALL_SPECS:
        img = wall_images[fname]
        m = audit_image_toroidal(
            img,
            pal,
            fname,
            require_full_opaque=False,
            wrap_x=wx,
            wrap_y=wy,
        )
        out_path = str_dir / fname
        img.save(out_path, format="PNG")
        if emit_x4:
            x4 = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
            x4.save(str_dir / f"{out_path.stem}-x4.png", format="PNG")
        print(
            f"[STR PASS] {fname:32s} {img.width:2d}x{img.height:<2d} "
            f"opaque={int(m['opaque']):4d} dL={m['dl']:4.1f} adj={m['adj']:4.2f} "
            f"seam=({m['seam_x']:.2f},{m['seam_y']:.2f}) pv={int(m['pv'])} av={int(m['av'])}"
        )


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Generate G41 wasteland-ruins seamless terrains & scrap barricade walls"
    )
    p.add_argument("--palette", type=Path, default=DEFAULT_PALETTE_PATH)
    p.add_argument("--ter-dir", type=Path, default=DEFAULT_STAGE_TER)
    p.add_argument("--str-dir", type=Path, default=DEFAULT_STAGE_STR)
    p.add_argument("--x4", action="store_true")
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_arg_parser().parse_args(argv)
    generate_all(args.palette, args.ter_dir, args.str_dir, emit_x4=args.x4)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
