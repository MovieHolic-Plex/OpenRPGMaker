#!/usr/bin/env python3
"""
Subagent F22 — Prehistoric Primeval Flora & Giant Cycads (6 Gold Standard Sprites)
Target pack: tiledata/prehistoric/ogv2-f180/
Locked palette: harness/object-gen-v2/palettes/prehistoric.json (pv=0, av=0, #000000=0, zero text)

Sprites authored at 1x (16px grid):
  1. pr-f18-tree-giant-tree-fern.png           (4x5 = 64x80px, prop) Towering Jurassic Dicksonia Tree-Fern
  2. pr-f18-tree-cycad-sago-palm.png           (4x4 = 64x64px, prop) Stout Armored-Trunk Prehistoric Cycad
  3. pr-f18-tree-araucaria-monkey-pine.png     (5x6 = 80x96px, prop) Ancient Tiered Araucaria Dino-Pine
  4. pr-f18-prop-carnivorous-pitcher-plant.png (3x3 = 48x48px, prop) Giant Prehistoric Nepenthes & Venus-Jaw Cluster
  5. pr-f18-prop-horsetail-reed-clump.png      (3x3 = 48x48px, prop) Dense Calamites Giant Segmented Horsetail Reeds
  6. pr-f18-prop-fallen-hollow-log.png         (4x2 = 64x32px, prop) Giant Moss-Covered Hollow Redwood Trunk
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import tempfile
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
PIECES_DIR = REPO_ROOT / "tiledata" / "prehistoric" / "ogv2-f180" / "pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


# ==============================================================================
# Palette Bank & Strict Binary-Alpha Pixel Canvas
# ==============================================================================


class PaletteBank:
    """Strict lookup helper over `prehistoric.json` material ramps."""

    def __init__(self, palette_path: Path = PALETTE_PATH) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        self.allowed_rgb: set[tuple[int, int, int]] = set()
        for ramp_name, hex_list in raw["ramps"].items():
            parsed: list[RGBA] = []
            for hx in hex_list:
                s = hx.strip().lstrip("#")
                if len(s) != 6:
                    raise ValueError(f"Invalid hex {hx} in {ramp_name}")
                r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 forbidden in {ramp_name}")
                parsed.append((r, g, b, 255))
                self.allowed_rgb.add((r, g, b))
            self.ramps[ramp_name] = parsed

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Deterministic integer-grid RGBA canvas enforcing locked palette & binary alpha."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.buf: list[list[RGBA]] = [
            [TRANSPARENT for _ in range(width)] for _ in range(height)
        ]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def is_opaque(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.buf[y][x][3] == 255

    def get(self, x: int, y: int) -> RGBA:
        return self.buf[y][x] if self.in_bounds(x, y) else TRANSPARENT

    def put(self, x: int, y: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        if not self.in_bounds(x, y):
            return
        if color[3] == 0:
            if not only_if_empty:
                self.buf[y][x] = TRANSPARENT
            return
        if only_if_empty and self.buf[y][x][3] != 0:
            return
        r, g, b, _ = color
        if (r, g, b) == (0, 0, 0) or (r, g, b) not in self.pal.allowed_rgb:
            raise ValueError(f"Illegal pixel RGB {(r, g, b)} at ({x}, {y})")
        self.buf[y][x] = (r, g, b, 255)

    def erase(self, x: int, y: int) -> None:
        if self.in_bounds(x, y):
            self.buf[y][x] = TRANSPARENT

    def plot_many(self, pts: Iterable[tuple[int, int, RGBA]]) -> None:
        for x, y, col in pts:
            self.put(x, y, col)

    def row_span(self, x0: int, y: int, colors: Sequence[RGBA | None]) -> None:
        for dx, col in enumerate(colors):
            if col is not None:
                self.put(x0 + dx, y, col)

    def hline(self, x0: int, x1: int, y: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, color, only_if_empty=only_if_empty)

    def vline(self, x: int, y0: int, y1: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, color, only_if_empty=only_if_empty)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, color, only_if_empty=only_if_empty)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_polygon(self, verts: Sequence[tuple[float, float]], color: RGBA) -> set[tuple[int, int]]:
        """Deterministic integer scanline polygon fill for rocks, roots & trap lobes."""
        ys = [v[1] for v in verts]
        xs = [v[0] for v in verts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        x_min = max(0, int(math.floor(min(xs))))
        x_max = min(self.w - 1, int(math.ceil(max(xs))))
        filled: set[tuple[int, int]] = set()
        n = len(verts)
        for py in range(y_min, y_max + 1):
            sy = py + 0.5
            nodes: list[float] = []
            j = n - 1
            for i in range(n):
                xi, yi = verts[i]
                xj, yj = verts[j]
                if (yi < sy <= yj) or (yj < sy <= yi):
                    nodes.append(xi + (sy - yi) / (yj - yi) * (xj - xi))
                j = i
            nodes.sort()
            for k in range(0, len(nodes) - 1, 2):
                xa = max(x_min, int(math.ceil(nodes[k] - 0.5)))
                xb = min(x_max, int(math.floor(nodes[k + 1] - 0.5)))
                for px in range(xa, xb + 1):
                    self.put(px, py, color)
                    filled.add((px, py))
        return filled

    def paint_shadow_2step(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        *,
        scallop_seed: int = 7,
        core_col: RGBA | None = None,
        rim_col: RGBA | None = None,
    ) -> None:
        """Keyaki-anchored 2-step opaque scalloped ground contact shadow."""
        core = core_col or self.pal.c("asphalt", 0)
        rim = rim_col or self.pal.c("tarmac", 0)
        x_min = max(0, int(math.floor(cx - rx - 2)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 2)))
        y_min = max(0, int(math.floor(cy - ry - 2)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 2)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d2 = nx * nx + ny * ny
                tooth = 0.08 if ((x + y * 2 + scallop_seed) % 3 == 0) else 0.0
                if d2 <= 0.62:
                    self.put(x, y, core)
                elif d2 <= 1.0 + tooth:
                    self.put(x, y, rim)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.buf for px in row])
        return im


def _hash2d(x: int, y: int, seed: int) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFF


def sculpt_leaf_cluster(
    cv: PixelCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    tones: Sequence[RGBA],
    *,
    seed: int,
    nw_outline: RGBA,
    se_outline: RGBA,
    crevice_lip: bool = True,
) -> set[tuple[int, int]]:
    """
    Keyaki/Zelkova-anchored clustered needle/leaf tuft bough (ZERO radial pillow shading!):
    - Multi-harmonic notched perimeter mimicking discrete prickly foliage tufts.
    - Partitioned into 3x2 / 2x3 leaf-pocket cells lit directionally from NW (-0.58, -0.72).
    - Casts a 1-2px deep inter-whorl shadow lip onto underlying canopy tiers.
    """
    assert len(tones) == 6
    x_min = max(1, int(math.floor(cx - rx - 4)))
    x_max = min(cv.w - 2, int(math.ceil(cx + rx + 4)))
    y_min = max(1, int(math.floor(cy - ry - 4)))
    y_max = min(cv.h - 2, int(math.ceil(cy + ry + 4)))

    ph1 = (seed % 37) * 0.19
    ph2 = (seed % 23) * 0.31
    ph3 = (seed % 17) * 0.43

    mask: set[tuple[int, int]] = set()
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            ang = math.atan2(dy, dx)
            lobe5 = 0.15 * math.sin(5.0 * ang + ph1)
            lobe9 = 0.09 * math.cos(9.0 * ang - ph2)
            serr = 0.07 * math.sin(13.0 * ang + ph3)
            tuft_j = ((_hash2d(x // 2, y // 2, seed) % 100) / 100.0 - 0.5) * 0.11
            lim = 1.0 + lobe5 + lobe9 + serr + tuft_j
            if dx * dx + dy * dy <= lim * lim:
                mask.add((x, y))

    mask = {
        (x, y)
        for (x, y) in mask
        if sum((nx, ny) in mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))) >= 2
    }

    if crevice_lip:
        for (x, y) in mask:
            for ox, oy in ((0, 1), (1, 1), (0, 2)):
                tx, ty = x + ox, y + oy
                if (tx, ty) not in mask and cv.is_opaque(tx, ty):
                    cv.put(tx, ty, tones[0] if oy == 1 else tones[1])

    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        is_edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            illum = -0.62 * dx - 0.78 * dy
            if illum > 0.16 or (illum > -0.14 and (_hash2d(x, y, seed + 5) % 3 == 0)):
                cv.put(x, y, nw_outline)
            else:
                cv.put(x, y, se_outline)
            continue

        cell_x = (x + (y // 2) + (seed % 5)) // 3
        cell_y = (y - (x // 3) + (seed % 7)) // 2
        cell_h = _hash2d(cell_x, cell_y, seed + 97)
        in_nw = ((x + (seed % 3)) % 3 == 0) and ((y + (seed % 2)) % 2 == 0)
        in_se = ((x + (seed % 3)) % 3 == 2) and ((y + (seed % 2)) % 2 == 1)

        sun = -0.58 * dx - 0.72 * dy + 0.16
        bias = ((cell_h % 100) / 100.0 - 0.48) * 0.56 + (0.21 if in_nw else (-0.23 if in_se else 0.0))
        score = sun + bias
        sub_crevice = math.sin(dx * 4.6 + ph1) * math.cos(dy * 4.4 - ph2)
        if sub_crevice < -0.48 and score < 0.35:
            tidx = 1 if score > -0.10 else 0
        elif score > 0.64:
            tidx = 5
        elif score > 0.32:
            tidx = 4
        elif score > 0.02:
            tidx = 3
        elif score > -0.28:
            tidx = 2
        else:
            tidx = 1
        cv.put(x, y, tones[tidx])

    return mask


def prune_detached_specks(cv: PixelCanvas, min_size: int = 4) -> None:
    """Remove accidental tiny floating <min_size pixel islands for clean 1x silhouettes."""
    visited: set[tuple[int, int]] = set()
    for y in range(cv.h):
        for x in range(cv.w):
            if not cv.is_opaque(x, y) or (x, y) in visited:
                continue
            comp: list[tuple[int, int]] = []
            stack = [(x, y)]
            visited.add((x, y))
            while stack:
                cx, cy = stack.pop()
                comp.append((cx, cy))
                for nx, ny in (
                    (cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1),
                    (cx - 1, cy - 1), (cx + 1, cy - 1), (cx - 1, cy + 1), (cx + 1, cy + 1),
                ):
                    if cv.is_opaque(nx, ny) and (nx, ny) not in visited:
                        visited.add((nx, ny))
                        stack.append((nx, ny))
            if len(comp) < min_size:
                for px, py in comp:
                    cv.erase(px, py)


# ==============================================================================
# Sprite 1: pr-f18-tree-giant-tree-fern.png (4x5 tiles = 64x80px, prop)
# Towering Jurassic Dicksonia Tree-Fern — fibrous brown trunk, radiating
# emerald feather-frond crown & curled fiddlehead shoots.
# ==============================================================================


def _paint_dicksonia_frond(
    cv: PixelCanvas,
    x0: float,
    y0: float,
    angle_deg: float,
    length: float,
    droop: float,
    max_pinna: float,
    *,
    tones: Sequence[RGBA],
    rachis_hi: RGBA,
    rachis_lo: RGBA,
    is_upper: bool,
    seed: int,
) -> None:
    """Sculpt one 3/4 bipinnate feather-frond with discrete serrated pinnae leaflets."""
    rad = math.radians(angle_deg)
    ux, uy = math.cos(rad), math.sin(rad)
    # Perpendicular vector for bilateral feather pinnae
    px_v, py_v = -uy, ux

    steps = int(length * 1.45)
    spine_pts: list[tuple[float, float, float]] = []
    for s in range(steps + 1):
        t = s / max(1, steps)
        sx = x0 + ux * (length * t)
        sy = y0 + uy * (length * t * 0.86) + droop * (t * t)
        spine_pts.append((sx, sy, t))

    # 1) Dark crevice shadow under upper fronds where they overlap lower fronds
    if is_upper:
        for sx, sy, t in spine_pts:
            if 0.10 <= t <= 0.90:
                rx, ry = int(round(sx)), int(round(sy)) + 2
                if cv.is_opaque(rx, ry):
                    cv.put(rx, ry, tones[0])

    # 2) Individual serrated pinnae pairs every ~1.7px along the arching rachis
    pair_count = max(6, int(length / 1.70))
    for k in range(1, pair_count + 1):
        t = k / (pair_count + 0.5)
        sx = x0 + ux * (length * t)
        sy = y0 + uy * (length * t * 0.86) + droop * (t * t)
        env = math.sin(min(1.0, t) * math.pi * 0.92) ** 0.68
        plen = max(1.8, max_pinna * env)

        # Solid dark-emerald pinna web along inner rachis so zero interior pinholes appear
        for wx in (-1, 0, 1):
            for wy in (0, 1):
                if t < 0.84:
                    cv.put(int(round(sx)) + wx, int(round(sy)) + wy, tones[1 if is_upper else 0], only_if_empty=True)

        for side in (-1, 1):
            vx = px_v * side * (1.0 - 0.16 * abs(uy)) + ux * 0.34
            vy = py_v * side * 0.78 + uy * 0.34 + 0.22 * t
            vnorm = max(0.001, math.hypot(vx, vy))
            vx, vy = vx / vnorm, vy / vnorm

            p_steps = max(2, int(round(plen * 1.4)))
            for ps in range(1, p_steps + 1):
                u = ps / p_steps
                lx = int(round(sx + vx * (plen * u)))
                ly = int(round(sy + vy * (plen * u)))
                nw_sun = -0.60 * ((lx - 31.5) / 26.0) - 0.74 * ((ly - 22.0) / 20.0)
                side_lit = -0.55 * vx - 0.68 * vy
                jitter = ((_hash2d(lx, ly, seed + k * 13 + side * 7) % 100) / 100.0 - 0.5) * 0.24
                score = nw_sun * 0.55 + side_lit * 0.45 + (0.26 if is_upper else -0.18) + jitter

                if u >= 0.86:
                    col = tones[1] if score < 0.08 else tones[2]
                elif score > 0.52:
                    col = tones[5]
                elif score > 0.24:
                    col = tones[4]
                elif score > -0.05:
                    col = tones[3]
                elif score > -0.32:
                    col = tones[2]
                else:
                    col = tones[1]
                cv.put(lx, ly, col)
                # Broad 2px feather leaflet lamina up to u=0.80 (leaving serrated outer tips!)
                if t <= 0.84 and u <= 0.80:
                    bx = int(round(sx + vx * (plen * u) + ux * 0.85))
                    by = int(round(sy + vy * (plen * u) + uy * 0.75))
                    sub_idx = max(0, tones.index(col) - (0 if score > 0.32 else 1))
                    cv.put(bx, by, tones[sub_idx])
                    cv.put(bx, by + 1, tones[max(0, sub_idx - 1)], only_if_empty=True)

    # 3) Curved frond rachis midrib (softened on downward-front fronds, never a vertical ruler line)
    for sx, sy, t in spine_pts:
        ix, iy = int(round(sx)), int(round(sy))
        if t < 0.82:
            nw_rachis = (ix <= 34 and iy <= 23) or (is_upper and uy < 0.55)
            cv.put(ix, iy, rachis_hi if (nw_rachis and t < 0.64) else rachis_lo)
        else:
            cv.put(ix, iy, tones[3 if is_upper else 2])


def _paint_fiddlehead_crozier(
    cv: PixelCanvas,
    x0: int,
    y0: int,
    tip_x: int,
    tip_y: int,
    curl_dir: int,
    pal: PaletteBank,
) -> None:
    """Draw a coiled Jurassic fiddlehead crozier shoot rising from the tree-fern crown."""
    st_dk = pal.c("green", 1)
    st_md = pal.c("green", 3)
    st_hi = pal.c("green", 4)
    st_br = pal.c("green", 5)
    fuzz_dk = pal.c("cha", 3)
    fuzz_md = pal.c("orange", 3)
    fuzz_hi = pal.c("yellow", 4)

    # Arching crozier stem from crown center (x0, y0) to spiral neck (tip_x, tip_y)
    steps = max(abs(tip_x - x0), abs(tip_y - y0), 4) * 2
    for i in range(steps + 1):
        t = i / steps
        arch = -math.sin(t * math.pi) * 1.6 * curl_dir
        px = int(round(x0 + (tip_x - x0) * t + arch))
        py = int(round(y0 + (tip_y - y0) * t))
        cv.put(px, py, st_hi if t > 0.35 else fuzz_md)
        if i % 3 == 0:
            cv.put(px + curl_dir, py, st_dk if t > 0.4 else fuzz_dk)

    # Iconic tight spiral head (5x5 pixel coiled crozier!)
    cx, cy = tip_x + curl_dir * 2, tip_y + 1
    coil_offsets = [
        (0, -2, st_hi), (curl_dir, -2, st_br), (2 * curl_dir, -1, st_hi),
        (2 * curl_dir, 0, st_md), (2 * curl_dir, 1, st_dk), (curl_dir, 2, st_md),
        (0, 2, st_dk), (-curl_dir, 1, st_md), (-curl_dir, 0, st_hi),
        (0, -1, fuzz_hi), (curl_dir, 0, fuzz_md), (0, 0, st_br), (curl_dir, 1, fuzz_dk),
    ]
    for ox, oy, col in coil_offsets:
        cv.put(cx + ox, cy + oy, col)


def build_giant_tree_fern(pal: PaletteBank) -> PixelCanvas:
    """Build `pr-f18-tree-giant-tree-fern.png` (64x80px, 4x5 prop)."""
    cv = PixelCanvas(64, 80, pal)
    dw0, dw1, dw2, dw3 = [pal.c("darkwood", i) for i in range(4)]
    ch2, ch3, ch4, ch5, ch6 = [pal.c("cha", i) for i in range(2, 7)]
    fw2, fw3, fw4 = pal.c("floorwood", 2), pal.c("floorwood", 3), pal.c("floorwood", 4)
    ms0, ms1, ms2, ms3, ms4 = [pal.c("moss", i) for i in range(5)]
    fo0, fo1, fo2, fo3, fo4, fo5, fo6 = [pal.c("foliage", i) for i in range(7)]
    gr1, gr2, gr3, gr4, gr5 = [pal.c("green", i) for i in range(1, 6)]
    md4, md5, md6 = pal.c("midori", 4), pal.c("midori", 5), pal.c("midori", 6)
    st1, st2, st3 = pal.c("stone", 1), pal.c("stone", 2), pal.c("stone", 3)
    or3, or4 = pal.c("orange", 3), pal.c("orange", 4)

    # 1) Ground Contact Shadow, Mossy Forest Mound & Basal Baby Ferns
    cv.paint_shadow_2step(32.5, 73.5, 19.5, 5.2, scallop_seed=19)
    cv.fill_polygon([(18, 74), (23, 70), (32, 69), (42, 70), (46, 74), (39, 76), (24, 76)], ms1)
    for y in range(69, 77):
        for x in range(18, 47):
            if not cv.is_opaque(x, y):
                continue
            if x >= 40 and y >= 72:
                cv.put(x, y, st3 if y == 72 else (st2 if x < 44 else st1))
            elif y <= 71 and x <= 34:
                cv.put(x, y, ms3 if ((x // 2 + y) % 2 == 0) else ms2)
            elif y >= 75:
                cv.put(x, y, dw1 if (x % 3 == 0) else ms0)

    # Fibrous adventitious root skirt flaring from trunk base (y=62..75)
    for y in range(62, 76):
        t = (y - 62) / 13.0
        half_w = 4.2 + (t ** 1.55) * 6.8
        cx = 31.8 + 0.4 * math.sin(t * 2.0)
        x_l, x_r = int(round(cx - half_w)), int(round(cx + half_w))
        for x in range(x_l, x_r + 1):
            rel = (x - cx) / max(1.0, half_w)
            strand = _hash2d(x, y // 2, 41) % 4
            if x in (x_l, x_r):
                if y >= 74 and (x % 3 == 1):
                    continue
                cv.put(x, y, dw1 if rel < 0 else dw0)
            elif rel < -0.38:
                cv.put(x, y, ch4 if strand == 0 else (ch3 if strand < 3 else fw2))
            elif rel < 0.22:
                cv.put(x, y, ch3 if strand == 1 else (dw3 if strand == 2 else ch2))
            else:
                cv.put(x, y, dw2 if strand < 2 else dw1)

    lower_tones = [fo0, fo1, gr1, fo3, gr3, gr4]
    for bx, by, bang, blen, bdrp, bp in [
        (22.0, 72.0, 205.0, 8.5, 2.2, 2.4), (25.0, 73.0, 165.0, 7.5, 2.0, 2.2),
        (39.0, 72.0, -25.0, 8.0, 2.4, 2.2), (41.0, 73.0, 18.0, 7.5, 1.8, 2.1),
    ]:
        _paint_dicksonia_frond(
            cv, bx, by, bang, blen, bdrp, bp,
            tones=lower_tones, rachis_hi=md5, rachis_lo=gr2, is_upper=False, seed=int(bx * 7),
        )

    # 2) Towering Fibrous Dicksonia Trunk with Diamond Leaf-Scar Armor
    for y in range(25, 64):
        u = (63 - y) / 38.0
        cx = 31.8 - 1.1 * math.sin(u * math.pi * 1.15) + 0.4 * u
        half_w = 4.3 - 1.05 * u + (0.55 if u > 0.84 else 0.0)
        x_l, x_r = int(round(cx - half_w)), int(round(cx + half_w))
        in_canopy_shade = y <= 34
        for x in range(x_l, x_r + 1):
            rel = (x - cx) / max(1.0, half_w)
            is_scar_rim = ((x + y) % 4 == 0) or ((x - y) % 4 == 0)
            is_scar_pit = ((x + y) % 4 == 2) and ((x - y) % 4 == 2)
            if x == x_l:
                cv.put(x, y, dw1 if not in_canopy_shade else dw0)
            elif x == x_r:
                cv.put(x, y, dw0)
            elif in_canopy_shade:
                cv.put(x, y, (ch3 if is_scar_rim else dw2) if rel < -0.2 else (dw2 if is_scar_rim else dw1))
            elif is_scar_pit:
                cv.put(x, y, dw2 if rel < 0.1 else dw1)
            elif rel < -0.30:
                cv.put(x, y, ch5 if is_scar_rim else fw3)
            elif rel < 0.20:
                cv.put(x, y, fw4 if (is_scar_rim and y % 3 == 0) else (ch4 if is_scar_rim else ch3))
            else:
                cv.put(x, y, ch2 if is_scar_rim else dw2)

    cv.plot_many([
        (27, 48, ms2), (28, 47, ms4), (29, 47, gr4), (28, 48, ms3),
        (29, 48, ms2), (30, 49, ms3), (28, 49, ms1), (29, 50, ms1),
    ])

    # 3) Radiating 3/4 Emerald Feather-Frond Rosette (2 Overlapping Tiers!)
    cx_crown, cy_crown = 31.5, 22.5
    skirt_tones = [fo0, fo1, fo2, gr2, fo4, gr4]
    crown_tones = [fo0, gr1, fo3, gr3, gr4, gr5]
    sun_tones = [fo0, fo2, gr2, gr3, fo5, fo6]

    for ang, flen, drp, pmax, sd in [
        (-138.0, 24.5, 6.2, 5.4, 101), (-44.0, 24.0, 6.6, 5.2, 102),
        (178.0,  28.5, 8.8, 6.0, 103), (4.0,   28.0, 9.2, 5.8, 104),
        (142.0,  26.5, 9.5, 5.8, 105), (38.0,  26.5, 9.8, 5.7, 106),
        (110.0,  22.0, 8.5, 5.4, 107), (70.0,  22.0, 8.6, 5.4, 108),
    ]:
        _paint_dicksonia_frond(
            cv, cx_crown, cy_crown + 1.5, ang, flen, drp, pmax,
            tones=skirt_tones, rachis_hi=md4, rachis_lo=fo2, is_upper=False, seed=sd,
        )

    # Woolly golden-russet Dicksonia crown apex bowl (`x=26..37, y=18..25`)
    for y in range(18, 26):
        for x in range(26, 38):
            d2 = ((x - 31.5) / 5.8) ** 2 + ((y - 21.8) / 3.8) ** 2
            if d2 <= 1.0:
                if y <= 20 and x <= 33:
                    cv.put(x, y, or4 if (x + y) % 2 == 0 else ch5)
                else:
                    cv.put(x, y, (dw2 if y >= 21 else ch4) if d2 <= 0.45 else (or3 if x < 32 else ch2))

    # Tier B: Upper sunlit 3/4 umbrella fronds (angled naturally — zero dead-vertical mid-line!)
    for ang, flen, drp, pmax, sd, tset in [
        (-112.0, 20.5, 3.8, 5.0, 201, sun_tones),   (-68.0, 20.0, 4.0, 4.9, 202, crown_tones),
        (-156.0, 26.5, 6.4, 5.6, 203, sun_tones),   (-22.0, 26.0, 6.8, 5.4, 204, crown_tones),
        (156.0,  24.5, 7.4, 5.4, 205, crown_tones), (24.0,  24.5, 7.8, 5.3, 206, crown_tones),
        (104.0,  18.5, 6.5, 4.8, 207, crown_tones), (74.0,  18.0, 6.6, 4.8, 208, crown_tones),
    ]:
        _paint_dicksonia_frond(
            cv, cx_crown, cy_crown - 1.0, ang, flen, drp, pmax,
            tones=tset, rachis_hi=md6, rachis_lo=gr3, is_upper=True, seed=sd,
        )

    # 4) Uncurling Jurassic Fiddlehead Crozier Shoots in Central Rosette
    _paint_fiddlehead_crozier(cv, 30, 20, 25, 10, -1, pal)
    _paint_fiddlehead_crozier(cv, 32, 19, 32, 7, 1, pal)
    _paint_fiddlehead_crozier(cv, 34, 21, 38, 12, 1, pal)
    cv.plot_many([(31, 18, ch6), (32, 18, or4), (30, 19, or3), (31, 19, or4), (32, 19, ch4)])

    prune_detached_specks(cv, min_size=5)
    return cv


# ==============================================================================
# Sprite 2: pr-f18-tree-cycad-sago-palm.png (4x4 tiles = 64x64px, prop)
# Stout Armored-Trunk Prehistoric Cycad with golden central seed-cone &
# arching dark-emerald fronds.
# ==============================================================================


def _paint_cycad_frond(
    cv: PixelCanvas,
    x0: float,
    y0: float,
    angle_deg: float,
    length: float,
    droop: float,
    pinna_len: float,
    *,
    tones: Sequence[RGBA],
    rachis_col: RGBA,
    is_upper: bool,
    seed: int,
) -> None:
    """Paint one stiff V-keeled prehistoric cycad frond with sharp spiky pinnae."""
    rad = math.radians(angle_deg)
    ux, uy = math.cos(rad), math.sin(rad)
    px_v, py_v = -uy, ux

    steps = int(length * 1.5)
    if is_upper:
        for s in range(3, steps - 1):
            t = s / steps
            sx = int(round(x0 + ux * (length * t)))
            sy = int(round(y0 + uy * (length * t * 0.84) + droop * (t * t))) + 2
            if cv.is_opaque(sx, sy):
                cv.put(sx, sy, tones[0])

    # Sharp stiff needle-pinnae arranged herringbone-style every 1.6px
    n_pairs = max(6, int(length / 1.60))
    for k in range(1, n_pairs + 1):
        t = k / (n_pairs + 0.4)
        sx = x0 + ux * (length * t)
        sy = y0 + uy * (length * t * 0.84) + droop * (t * t)
        env = math.sin(min(1.0, t) * math.pi * 0.90) ** 0.60
        plen = max(1.6, pinna_len * env)
        if t < 0.80:
            cv.put(int(round(sx)), int(round(sy)) + 1, tones[1], only_if_empty=True)

        for side in (-1, 1):
            vx = px_v * side * 0.72 + ux * 0.56
            vy = py_v * side * 0.66 + uy * 0.52 + 0.14 * t
            vn = max(0.001, math.hypot(vx, vy))
            vx, vy = vx / vn, vy / vn

            p_steps = max(2, int(round(plen * 1.35)))
            for ps in range(1, p_steps + 1):
                u = ps / p_steps
                lx = int(round(sx + vx * (plen * u)))
                ly = int(round(sy + vy * (plen * u)))
                sun = (
                    -0.58 * ((lx - 31.5) / 25.0)
                    - 0.74 * ((ly - 22.0) / 18.0)
                    - 0.35 * vx
                    - 0.45 * vy
                    + (0.24 if is_upper else -0.18)
                )
                jit = ((_hash2d(lx, ly, seed + k * 19 + side * 3) % 100) / 100.0 - 0.5) * 0.22
                sc = sun + jit
                if u >= 0.88:
                    col = tones[1] if sc < 0.20 else tones[3]
                elif sc > 0.50:
                    col = tones[5]
                elif sc > 0.22:
                    col = tones[4]
                elif sc > -0.06:
                    col = tones[3]
                elif sc > -0.32:
                    col = tones[2]
                else:
                    col = tones[1]
                cv.put(lx, ly, col)
                if t <= 0.80 and u <= 0.74:
                    bx = int(round(sx + vx * (plen * u) + ux * 0.75))
                    by = int(round(sy + vy * (plen * u) + uy * 0.65))
                    cv.put(bx, by, tones[max(0, tones.index(col) - 1)], only_if_empty=True)

    # Woody-green keeled rachis spine
    for s in range(steps + 1):
        t = s / max(1, steps)
        ix = int(round(x0 + ux * (length * t)))
        iy = int(round(y0 + uy * (length * t * 0.84) + droop * (t * t)))
        cv.put(ix, iy, rachis_col if t < 0.78 else tones[3 if is_upper else 2])


def build_cycad_sago_palm(pal: PaletteBank) -> PixelCanvas:
    """Build `pr-f18-tree-cycad-sago-palm.png` (64x64px, 4x4 prop)."""
    cv = PixelCanvas(64, 64, pal)

    dw0, dw1, dw2, dw3, dw4 = [pal.c("darkwood", i) for i in range(5)]
    ch1, ch2, ch3, ch4, ch5, ch6 = [pal.c("cha", i) for i in range(1, 7)]
    fw2, fw3, fw4 = pal.c("floorwood", 2), pal.c("floorwood", 3), pal.c("floorwood", 4)
    st0, st1, st2, st3, st4 = [pal.c("stone", i) for i in range(5)]
    ms1, ms2, ms3, ms4 = [pal.c("moss", i) for i in range(1, 5)]
    fo0, fo1, fo2, fo3, fo4, fo5, fo6 = [pal.c("foliage", i) for i in range(7)]
    gr1, gr2, gr3, gr4, gr5 = [pal.c("green", i) for i in range(1, 6)]
    tl1, tl2, tl3 = pal.c("teal", 1), pal.c("teal", 2), pal.c("teal", 3)
    md4, md5, md6 = pal.c("midori", 4), pal.c("midori", 5), pal.c("midori", 6)
    or0, or1, or2, or3, or4, or5 = [pal.c("orange", i) for i in range(6)]
    rt2, rt4, rt5, rt6 = pal.c("rooftile", 2), pal.c("rooftile", 4), pal.c("rooftile", 5), pal.c("rooftile", 6)
    yl2, yl3, yl4, yl5 = [pal.c("yellow", i) for i in range(2, 6)]

    # ------------------------------------------------------------------
    # 1) Ground Contact Shadow, Basalt Root Collar & Side Cycad Pup Bulb
    # ------------------------------------------------------------------
    cv.paint_shadow_2step(32.0, 56.5, 21.5, 5.5, scallop_seed=31)

    # Moss-rimmed volcanic stone slabs around trunk base (x=14..49, y=51..59)
    cv.fill_polygon([(15, 56), (20, 52), (32, 51), (46, 52), (50, 56), (43, 59), (21, 59)], st1)
    for y in range(51, 60):
        for x in range(15, 51):
            if not cv.is_opaque(x, y):
                continue
            if y <= 53 and 18 <= x <= 29:
                cv.put(x, y, ms3 if (x + y) % 2 == 0 else ms2)
            elif y <= 54 and x < 34:
                cv.put(x, y, st3 if (x % 3 != 0) else st4)
            elif y >= 58:
                cv.put(x, y, st0)
            else:
                cv.put(x, y, st2 if (x + y) % 3 != 0 else ms1)

    # ------------------------------------------------------------------
    # 2) Stout Barrel-Shaped Armored Trunk (Rhomboid Leaf-Base Scales!)
    # ------------------------------------------------------------------
    # Barrel silhouette: y=27..56, widest around y=42 (rx ~ 9.8 -> ~20px stout barrel!)
    for y in range(27, 57):
        v = (y - 27) / 29.0
        # Bulging prehistoric cycad caudex profile + slight basal flare
        bulge = math.sin(v * math.pi * 0.88) * 1.9 + (1.2 if v > 0.82 else 0.0)
        rx = 7.6 + bulge
        cx = 31.0
        x_l = int(round(cx - rx))
        x_r = int(round(cx + rx))

        # Diamond armor grid: staggered brick-diamond rows of 3px height x 4px width
        row_idx = (y - 27) // 3
        row_sub = (y - 27) % 3
        x_shift = 2 if (row_idx % 2 == 1) else 0
        under_frond_lip = y <= 31

        for x in range(x_l, x_r + 1):
            rel = (x - cx) / rx
            col_sub = (x + x_shift) % 4

            # Sawtooth armored edge silhouette every 3px vertically!
            if (x == x_l or x == x_r) and row_sub == 2 and 31 <= y <= 52:
                continue
            if x == x_l or (x == x_l + 1 and row_sub == 2):
                cv.put(x, y, dw1 if rel < 0 else dw0)
                continue
            if x == x_r or (x == x_r - 1 and row_sub == 2):
                cv.put(x, y, dw0)
                continue

            # Scale mortar groove vs raised diamond scale boss
            is_groove = (row_sub == 0 and col_sub in (0, 3)) or (row_sub == 1 and col_sub == 0)
            is_boss_top = (row_sub == 1 and col_sub in (1, 2))

            if under_frond_lip:
                cv.put(x, y, dw1 if is_groove else (ch2 if rel < 0 else dw2))
            elif is_groove:
                cv.put(x, y, dw2 if rel < -0.15 else dw1)
            elif rel < -0.36:
                cv.put(x, y, ch6 if is_boss_top else ch5)
            elif rel < 0.08:
                cv.put(x, y, fw4 if is_boss_top else ch4)
            elif rel < 0.48:
                cv.put(x, y, ch3 if is_boss_top else dw3)
            else:
                cv.put(x, y, dw3 if is_boss_top else dw2)

    # Side Pup-Offshoot Mini Cycad Bulb nestled on right flank (`x=40..48, y=45..56`)
    for y in range(46, 56):
        for x in range(40, 48):
            d2 = ((x - 43.8) / 3.8) ** 2 + ((y - 51.0) / 4.8) ** 2
            if d2 <= 1.0:
                if x == 40 or d2 > 0.78:
                    cv.put(x, y, dw1)
                elif (x + y) % 3 == 0:
                    cv.put(x, y, dw2)
                else:
                    cv.put(x, y, ch4 if x <= 43 else ch2)
    # Mini pup spiky frond tuft sprouting from pup apex (`44, 45`)
    dark_emerald = [fo0, fo1, tl1, fo3, fo4, gr4]
    for pang, plen in [(-65.0, 9.5), (-22.0, 10.5), (18.0, 9.5), (-115.0, 7.5)]:
        _paint_cycad_frond(
            cv, 44.0, 45.5, pang, plen, 2.2, 2.2,
            tones=dark_emerald, rachis_col=md4, is_upper=True, seed=int(abs(pang)) + 300,
        )

    # ------------------------------------------------------------------
    # 3) Arching Dark-Emerald Cycad Frond Rosette (Back/Lower Bowl First)
    # ------------------------------------------------------------------
    cx_top, cy_top = 31.0, 24.5
    lower_cycad_tones = [fo0, fo1, tl1, fo2, tl3, fo4]
    upper_cycad_tones = [fo0, fo1, fo2, fo3, fo4, fo5]
    sun_cycad_tones = [fo0, fo2, gr2, fo4, gr4, fo6]

    # Back & outer recurved fronds (drawn BEFORE the central golden cone so the cone sits inside!)
    back_and_skirt_fronds = [
        (-125.0, 23.0, 3.2, 4.4, 401, sun_cycad_tones, True),
        (-90.0,  20.5, 2.0, 4.2, 402, upper_cycad_tones, True),
        (-55.0,  22.5, 3.4, 4.3, 403, upper_cycad_tones, True),
        (-158.0, 26.5, 5.8, 4.8, 404, sun_cycad_tones, True),
        (-22.0,  26.0, 6.2, 4.7, 405, upper_cycad_tones, True),
        (178.0,  27.5, 7.8, 5.0, 406, lower_cycad_tones, False),
        (2.0,    27.0, 8.0, 4.9, 407, lower_cycad_tones, False),
    ]
    for ang, flen, drp, plen, sd, tset, up in back_and_skirt_fronds:
        _paint_cycad_frond(
            cv, cx_top, cy_top, ang, flen, drp, plen,
            tones=tset, rachis_col=md5 if up else fo3, is_upper=up, seed=sd,
        )

    # Woolly golden-tan tomentum nest surrounding the central seed-cone (`x=23..39, y=22..28`)
    for y in range(22, 29):
        for x in range(23, 40):
            d2 = ((x - 31.0) / 8.0) ** 2 + ((y - 25.2) / 3.2) ** 2
            if d2 <= 1.0:
                cv.put(x, y, yl3 if (x + y) % 2 == 0 else (or2 if y < 26 else ch3))

    # ------------------------------------------------------------------
    # 4) Golden Central Megasporophyll Seed-Cone (`x=25..36, y=9..26`)
    # ------------------------------------------------------------------
    for y in range(9, 27):
        v = (y - 9) / 17.0
        # Ovoid pointed golden cone: narrow apex at y=9, plump mid-belly at y=19
        rx = 1.2 + math.sin(min(1.0, v * 0.94 + 0.06) * math.pi) * 4.8
        x_l = int(round(31.0 - rx))
        x_r = int(round(31.0 + rx))
        s_row = (y - 9) // 2
        s_sub = (y - 9) % 2
        shift = 1 if (s_row % 2 == 1) else 0

        for x in range(x_l, x_r + 1):
            rel = (x - 31.0) / max(1.0, rx)
            is_edge = (x == x_l or x == x_r or y == 9)
            scale_seam = ((x + shift) % 3 == 0) and s_sub == 1

            if is_edge:
                cv.put(x, y, or1 if (rel < 0 and y < 22) else or0)
            elif scale_seam:
                cv.put(x, y, rt2 if rel > 0.1 else or2)
            elif rel < -0.32 and v < 0.72:
                cv.put(x, y, yl5 if s_sub == 0 else or5)
            elif rel < 0.15:
                cv.put(x, y, rt6 if (s_sub == 0 and v < 0.45) else (or4 if s_sub == 0 else rt5))
            elif rel < 0.55:
                cv.put(x, y, or3 if s_sub == 0 else rt4)
            else:
                cv.put(x, y, or2 if s_sub == 0 else or1)

    # ------------------------------------------------------------------
    # 5) Foreground Arching 3/4 Fronds Framing the Golden Seed-Cone & Armored Trunk
    # ------------------------------------------------------------------
    front_fronds = [
        (152.0, 26.0, 7.2, 5.0, 408, sun_cycad_tones),
        (28.0,  25.5, 7.6, 4.9, 409, upper_cycad_tones),
        (124.0, 19.5, 6.2, 4.4, 410, upper_cycad_tones),
        (56.0,  19.5, 6.4, 4.4, 411, upper_cycad_tones),
    ]
    for ang, flen, drp, plen, sd, tset in front_fronds:
        rad = math.radians(ang)
        start_x = 31.0 + math.cos(rad) * 4.8
        start_y = 25.5 + math.sin(rad) * 1.8
        _paint_cycad_frond(
            cv, start_x, start_y, ang, flen * 0.86, drp, plen,
            tones=tset, rachis_col=md5 if ang > 100 else fo4, is_upper=True, seed=sd,
        )

    prune_detached_specks(cv, min_size=5)
    return cv


# ==============================================================================
# Sprite 3: pr-f18-tree-araucaria-monkey-pine.png (5x6 tiles = 80x96px, prop)
# Ancient Tiered Araucaria Dino-Pine with umbrella-whorl emerald branches,
# scaly bark & mossy roots.
# ==============================================================================


def _paint_araucaria_bough_arm(
    cv: PixelCanvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    pal: PaletteBank,
) -> None:
    """Paint a thick upturned scaly monkey-puzzle branch arm connecting trunk to needle pad."""
    dw1, dw2 = pal.c("darkwood", 1), pal.c("darkwood", 2)
    ch2, ch4 = pal.c("cha", 2), pal.c("cha", 4)
    fo1, fo3 = pal.c("foliage", 1), pal.c("foliage", 3)

    steps = max(abs(x1 - x0), abs(y1 - y0), 4) * 2
    for i in range(steps + 1):
        t = i / steps
        # Upturned candelabrum sag in middle, curving up at tip
        sag = math.sin(t * math.pi) * 2.4
        px = int(round(x0 + (x1 - x0) * t))
        py = int(round(y0 + (y1 - y0) * t + sag))
        if t < 0.65:
            cv.put(px, py - 1, ch4 if px < 40 else ch2)
            cv.put(px, py, dw2)
            cv.put(px, py + 1, dw1)
        else:
            # Imbricate green monkey-puzzle tail scales wrapping branch tip
            cv.put(px, py - 1, fo3)
            cv.put(px, py, fo1)


def _paint_araucaria_whorl_deck(
    cv: PixelCanvas,
    cx: float,
    y_trunk: int,
    span_rx: float,
    lobes: Sequence[tuple[float, float, float, float, int, bool]],
    tones_sun: Sequence[RGBA],
    tones_mid: Sequence[RGBA],
    tones_deep: Sequence[RGBA],
    pal: PaletteBank,
) -> None:
    """Sculpt one complete horizontal Araucaria umbrella whorl: upturned arms + prickly needle pads."""
    fo0 = pal.c("foliage", 0)
    md0 = pal.c("midori", 0)
    gr2 = pal.c("green", 2)

    # 1) Back/underside shadowed bough pads first
    for ox, oy, rx, ry, sd, is_front in lobes:
        if not is_front:
            sculpt_leaf_cluster(
                cv, cx + ox, y_trunk + oy, rx, ry, tones_deep,
                seed=sd, nw_outline=gr2, se_outline=fo0, crevice_lip=True,
            )

    # 2) Visible upturned candelabrum branch arms radiating from central trunk
    arm_targets = [
        (int(round(cx - span_rx * 0.82)), y_trunk - 1),
        (int(round(cx + span_rx * 0.82)), y_trunk - 1),
        (int(round(cx - span_rx * 0.46)), y_trunk + 2),
        (int(round(cx + span_rx * 0.46)), y_trunk + 2),
    ]
    for tx, ty in arm_targets:
        _paint_araucaria_bough_arm(cv, int(round(cx)), y_trunk + 2, tx, ty, pal)

    # 3) Sunlit & mid-tone prickly monkey-puzzle needle pads along outer/front rim
    for ox, oy, rx, ry, sd, is_front in lobes:
        if is_front:
            tset = tones_sun if ox <= 4.0 else tones_mid
            sculpt_leaf_cluster(
                cv, cx + ox, y_trunk + oy, rx, ry, tset,
                seed=sd, nw_outline=gr2 if ox <= 6 else md0, se_outline=fo0, crevice_lip=True,
            )

    # 4) Spiky imbricate monkey-puzzle shoots poking up from pad edges (signature silhouette!)
    for k in range(-3, 4):
        sx = int(round(cx + k * (span_rx * 0.27)))
        sy = y_trunk - 4 + abs(k)
        if cv.is_opaque(sx, sy + 2):
            cv.put(sx, sy, tones_sun[4] if k <= 0 else tones_mid[3])
            cv.put(sx, sy + 1, tones_sun[3] if k <= 0 else tones_mid[2])


def _paint_araucaria_seed_cone(cv: PixelCanvas, cx: int, cy: int, pal: PaletteBank) -> None:
    """Paint a globose golden-brown prehistoric Araucaria seed-cone perched on a bough."""
    or1, or3, or5 = pal.c("orange", 1), pal.c("orange", 3), pal.c("orange", 5)
    ch2, ch5 = pal.c("cha", 2), pal.c("cha", 5)
    yl4 = pal.c("yellow", 4)
    pts = [
        (cx - 1, cy - 2, yl4), (cx, cy - 2, or5), (cx + 1, cy - 2, or3),
        (cx - 2, cy - 1, or5), (cx - 1, cy - 1, yl4), (cx, cy - 1, or3), (cx + 1, cy - 1, ch5), (cx + 2, cy - 1, or1),
        (cx - 2, cy, or3), (cx - 1, cy, ch5), (cx, cy, or3), (cx + 1, cy, ch2), (cx + 2, cy, or1),
        (cx - 1, cy + 1, ch2), (cx, cy + 1, or1), (cx + 1, cy + 1, ch2),
    ]
    cv.plot_many(pts)


def build_araucaria_monkey_pine(pal: PaletteBank) -> PixelCanvas:
    """Build `pr-f18-tree-araucaria-monkey-pine.png` (80x96px, 5x6 prop)."""
    cv = PixelCanvas(80, 96, pal)

    dw0, dw1, dw2, dw3, dw4 = [pal.c("darkwood", i) for i in range(5)]
    wd1, wd2, wd3, wd4, wd5 = [pal.c("wood", i) for i in range(1, 6)]
    ch2, ch3, ch4, ch5 = [pal.c("cha", i) for i in range(2, 6)]
    st0, st1, st2, st3, st4 = [pal.c("stone", i) for i in range(5)]
    ms0, ms1, ms2, ms3, ms4, ms5 = [pal.c("moss", i) for i in range(6)]
    fo0, fo1, fo2, fo3, fo4, fo5, fo6 = [pal.c("foliage", i) for i in range(7)]
    gr0, gr1, gr2, gr3, gr4, gr5 = [pal.c("green", i) for i in range(6)]
    md1, md2, md3, md4, md5, md6 = [pal.c("midori", i) for i in range(1, 7)]

    tones_sun = [fo0, gr1, fo3, gr3, gr4, gr5]
    tones_mid = [fo0, fo1, fo2, fo3, fo4, fo5]
    tones_deep = [fo0, md1, fo1, md2, fo2, md4]

    # ------------------------------------------------------------------
    # 1) Wide Forest Contact Shadow, Basalt Boulders & Mossy Buttress Roots
    # ------------------------------------------------------------------
    cv.paint_shadow_2step(40.0, 88.0, 27.5, 6.2, scallop_seed=53)

    # Moss-draped volcanic forest rocks gripped by ancient dinosaur-era pine roots
    cv.fill_polygon([(16, 89), (22, 84), (39, 82), (57, 84), (64, 89), (55, 92), (24, 92)], st1)
    for y in range(82, 93):
        for x in range(16, 65):
            if not cv.is_opaque(x, y):
                continue
            if y <= 85 and 20 <= x <= 48:
                cv.put(x, y, ms4 if (x + y) % 3 == 0 else (ms3 if x < 38 else ms2))
            elif x >= 50 and y <= 88:
                cv.put(x, y, st4 if y <= 85 else (st3 if x < 58 else st2))
            elif y >= 91:
                cv.put(x, y, st0)
            else:
                cv.put(x, y, ms1 if (((x // 3) + y) % 2 == 0) else st2)

    # Columnar Trunk (`y=15..86`, `cx=39.5`) + Spreading Tabular Root Claws (`y=74..91`)
    for y in range(15, 87):
        u = (86 - y) / 71.0
        cx = 39.5 - 0.6 * math.sin(u * math.pi)
        if y >= 74:
            flare = ((y - 74) / 12.0) ** 1.65 * 9.5
        else:
            flare = 0.0
        rx = 5.2 - 1.9 * u + flare
        x_l = int(round(cx - rx))
        x_r = int(round(cx + rx))

        # Horizontal Araucaria bark ring-scars every 3px!
        is_ring = (y % 3 == 0)
        # Deep cast shadow bands directly underneath the 4 branch whorls
        under_whorl = (15 <= y <= 21) or (29 <= y <= 35) or (44 <= y <= 50) or (60 <= y <= 67)

        for x in range(x_l, x_r + 1):
            rel = (x - cx) / max(1.0, rx)
            plate = ((x + (y // 3)) % 3 == 0)
            if x == x_l:
                cv.put(x, y, dw1 if not under_whorl else dw0)
            elif x == x_r:
                cv.put(x, y, dw0)
            elif under_whorl:
                cv.put(x, y, dw2 if (rel < 0 and not is_ring) else dw1)
            elif is_ring:
                cv.put(x, y, dw2 if rel < 0.0 else dw1)
            elif rel < -0.35:
                cv.put(x, y, wd5 if plate else ch4)
            elif rel < 0.15:
                cv.put(x, y, wd4 if plate else wd3)
            else:
                cv.put(x, y, wd2 if plate else dw2)

    # Clawed buttress root toes gripping the mossy rocks (`y=84..91`)
    root_claws = [
        [(33, 80), (26, 86), (21, 90), (25, 91), (34, 84)],
        [(38, 82), (35, 89), (37, 92), (40, 91), (41, 83)],
        [(45, 80), (52, 86), (58, 90), (54, 91), (44, 84)],
    ]
    for ci, rpoly in enumerate(root_claws):
        pts = cv.fill_polygon(rpoly, wd3 if ci == 0 else wd2)
        for rx_p, ry_p in pts:
            if ry_p >= 90 or rx_p > 46:
                cv.put(rx_p, ry_p, dw1)
            elif rx_p < 36 and ry_p <= 87:
                cv.put(rx_p, ry_p, ch4 if (rx_p + ry_p) % 2 == 0 else ms3)

    # Green cushion moss creeping up trunk base & fallen pine cone on left rock
    for mx, my, mcol in [
        (35, 77, ms3), (36, 76, ms4), (36, 78, ms3), (37, 78, ms2), (38, 79, ms3),
        (43, 79, ms2), (44, 80, ms1), (29, 85, ms4), (30, 85, ms5),
    ]:
        cv.put(mx, my, mcol)
    _paint_araucaria_seed_cone(cv, 20, 88, pal)

    # ------------------------------------------------------------------
    # 2) Four Distinct Tiered Umbrella-Whorl Canopy Decks (Bottom to Top!)
    #    Leaving authentic glimpses of scaly trunk & dark air gaps between whorls!
    # ------------------------------------------------------------------

    # TIER 1 (Lowest widest candelabrum skirt whorl: y_trunk=58, span x=5..74)
    tier1_lobes = [
        (-24.0, -2.0, 9.5, 5.2, 501, False),
        ( 24.0, -2.0, 9.5, 5.2, 502, False),
        (-11.0, -3.0, 9.0, 4.8, 503, False),
        ( 11.0, -3.0, 9.0, 4.8, 504, False),
        (-28.0,  1.0, 8.8, 5.0, 505, True),
        ( 28.0,  1.0, 8.8, 5.0, 506, True),
        (-15.5,  3.2, 9.2, 5.2, 507, True),
        ( 15.5,  3.2, 9.2, 5.2, 508, True),
        (  0.0,  4.0, 8.2, 4.6, 509, True),
    ]
    _paint_araucaria_whorl_deck(
        cv, 39.5, 57, 31.0, tier1_lobes, tones_sun, tones_mid, tones_deep, pal
    )
    # Hanging beard-moss wisps & globose cones on Tier 1 outer boughs
    for bx, by in [(12, 63), (13, 64), (25, 65), (54, 65), (66, 63), (66, 65)]:
        cv.put(bx, by, ms4 if bx < 40 else ms3)
        cv.put(bx, by + 1, ms2)
    _paint_araucaria_seed_cone(cv, 17, 56, pal)
    _paint_araucaria_seed_cone(cv, 60, 57, pal)

    # TIER 2 (Mid-lower umbrella whorl: y_trunk=42, span x=10..69)
    tier2_lobes = [
        (-19.5, -2.0, 8.8, 4.8, 511, False),
        ( 19.5, -2.0, 8.8, 4.8, 512, False),
        ( -8.0, -3.0, 8.2, 4.5, 513, False),
        (  8.0, -3.0, 8.2, 4.5, 514, False),
        (-23.0,  0.8, 8.4, 4.8, 515, True),
        ( 23.0,  0.8, 8.4, 4.8, 516, True),
        (-11.5,  2.8, 8.6, 4.9, 517, True),
        ( 11.5,  2.8, 8.6, 4.9, 518, True),
    ]
    _paint_araucaria_whorl_deck(
        cv, 39.5, 42, 25.5, tier2_lobes, tones_sun, tones_mid, tones_deep, pal
    )
    _paint_araucaria_seed_cone(cv, 24, 41, pal)
    _paint_araucaria_seed_cone(cv, 54, 42, pal)

    # TIER 3 (Mid-upper umbrella whorl: y_trunk=27, span x=16..63)
    tier3_lobes = [
        (-15.0, -1.8, 8.0, 4.5, 521, False),
        ( 15.0, -1.8, 8.0, 4.5, 522, False),
        (  0.0, -2.5, 8.5, 4.5, 523, False),
        (-17.5,  0.8, 7.8, 4.5, 524, True),
        ( 17.5,  0.8, 7.8, 4.5, 525, True),
        ( -7.5,  2.4, 7.8, 4.6, 526, True),
        (  7.5,  2.4, 7.8, 4.6, 527, True),
    ]
    _paint_araucaria_whorl_deck(
        cv, 39.5, 27, 19.5, tier3_lobes, tones_sun, tones_mid, tones_deep, pal
    )

    # TIER 4 (Broad Sunlit Prehistoric Umbrella Crown Apex: y=3..19, span x=21..58)
    crown_lobes = [
        (-10.5,  3.5, 8.2, 4.8, 531, False),
        ( 10.5,  3.5, 8.2, 4.8, 532, False),
        (-12.5,  5.2, 7.8, 4.6, 533, True),
        ( 12.5,  5.2, 7.8, 4.6, 534, True),
        ( -5.5,  1.2, 8.4, 5.0, 535, True),
        (  5.5,  1.5, 8.2, 4.8, 536, True),
        (  0.0, -1.2, 7.6, 4.5, 537, True),
        (  0.0,  5.8, 8.0, 4.6, 538, True),
    ]
    _paint_araucaria_whorl_deck(
        cv, 39.5, 11, 14.5, crown_lobes,
        [fo0, gr2, fo3, gr3, gr5, fo6], tones_sun, tones_mid, pal,
    )
    # Upright golden female seed-cones crowning the sunlit canopy dome
    _paint_araucaria_seed_cone(cv, 33, 8, pal)
    _paint_araucaria_seed_cone(cv, 46, 10, pal)

    prune_detached_specks(cv, min_size=5)
    return cv


# ==============================================================================
# Sprite 4: pr-f18-prop-carnivorous-pitcher-plant.png (3x3 tiles = 48x48px, prop)
# Giant Prehistoric Crimson-Spotted Nepenthes Pitcher & Venus-Jaw Cluster
# on mossy jungle rock.
# ==============================================================================


def _paint_nepenthes_pitcher(
    cv: PixelCanvas,
    cx: float,
    top_y: int,
    height: int,
    belly_rx: float,
    mouth_rx: float,
    lean: float,
    lid_side: int,
    pal: PaletteBank,
    *,
    seed: int,
) -> None:
    """Sculpt a 3/4 crimson-spotted Nepenthes pitcher with ribbed peristome & open digestive pool."""
    gr0, gr1, gr2, gr3, gr4, gr5 = [pal.c("green", i) for i in range(6)]
    yl3, yl4, yl5 = pal.c("yellow", 3), pal.c("yellow", 4), pal.c("yellow", 5)
    mp0, mp1, mp2, mp3, mp4 = [pal.c("maple", i) for i in range(5)]
    rd1, rd2, rd3, rd4, rd5 = [pal.c("red", i) for i in range(1, 6)]
    fo0, fo4 = pal.c("foliage", 0), pal.c("foliage", 4)
    tl2, tl4 = pal.c("teal", 2), pal.c("teal", 4)
    gl5 = pal.c("glass", 5)

    mouth_y = top_y + 4
    bot_y = top_y + height

    # 1) Tubular-ventricose pitcher body (`y = mouth_y+2 .. bot_y`)
    for y in range(mouth_y + 2, bot_y + 1):
        v = (y - (mouth_y + 2)) / max(1, bot_y - (mouth_y + 2))
        # Narrow neck under peristome (v~0.18), swollen bulbous lower digestive belly (v~0.68), rounded base
        if v < 0.25:
            profile = 0.78 + 0.14 * math.cos(v / 0.25 * math.pi)
        else:
            u = (v - 0.25) / 0.75
            profile = 0.66 + math.sin(u * math.pi * 0.90) * 0.46
        rx = belly_rx * profile
        row_cx = cx + lean * (v - 0.3)
        x_l = int(round(row_cx - rx))
        x_r = int(round(row_cx + rx))

        for x in range(x_l, x_r + 1):
            rel = (x - row_cx) / max(1.0, rx)
            # Bold crimson/burgundy Nepenthes blotches via clustered 2x3 cell hash
            spot_h = _hash2d((x + seed) // 2, (y + seed) // 3, seed + 71) % 10
            is_spot = (spot_h in (0, 1, 2)) and (v < 0.88)

            if x == x_l:
                cv.put(x, y, mp1 if is_spot else gr1)
            elif x == x_r or y == bot_y:
                cv.put(x, y, mp0 if is_spot else gr0)
            elif is_spot:
                if rel < -0.22:
                    cv.put(x, y, rd4 if v < 0.55 else rd3)
                elif rel < 0.30:
                    cv.put(x, y, mp4 if v < 0.50 else mp3)
                else:
                    cv.put(x, y, mp2 if v < 0.65 else mp1)
            else:
                # Chartreuse-emerald carnivorous pitcher skin gradient
                if rel < -0.32:
                    cv.put(x, y, yl4 if v < 0.45 else gr4)
                elif rel < 0.22:
                    cv.put(x, y, gr4 if v < 0.38 else gr3)
                elif rel < 0.62:
                    cv.put(x, y, gr2)
                else:
                    cv.put(x, y, gr1)

        # Fringed crimson ventral alae (twin toothed wings down front of pitcher!)
        if 0.22 <= v <= 0.84 and (y % 2 == 0):
            wx1 = int(round(row_cx - rx * 0.45))
            wx2 = int(round(row_cx + rx * 0.35))
            cv.put(wx1, y, rd3)
            cv.put(wx2, y, mp2)

    # 2) 3/4 Open Ribbed Peristome Collar & Shimmering Digestive Fluid Pool
    ry_mouth = max(2.2, mouth_rx * 0.48)
    for y in range(int(round(mouth_y - ry_mouth - 1)), int(round(mouth_y + ry_mouth + 2))):
        for x in range(int(round(cx - mouth_rx - 1)), int(round(cx + mouth_rx + 2))):
            nx = (x - cx) / mouth_rx
            ny = (y - mouth_y) / ry_mouth
            d2 = nx * nx + ny * ny
            if d2 <= 0.48:
                # Open 3/4 pitcher interior: dark enzymatic nectar pool + cyan sheen glint!
                if ny > 0.05 and nx < 0.15:
                    cv.put(x, y, gl5 if (nx < -0.15 and ny < 0.35) else tl4)
                else:
                    cv.put(x, y, tl2 if ny > -0.15 else fo0)
            elif d2 <= 1.12:
                # Glossy rolled peristome lip striped with alternating crimson & gold-green ribs!
                stripe = (x + (1 if y > mouth_y else 0)) % 2 == 0
                if ny < -0.25:
                    cv.put(x, y, rd4 if stripe else yl4)
                elif ny > 0.35:
                    cv.put(x, y, rd5 if (stripe and nx < 0.2) else (rd3 if stripe else yl5))
                else:
                    cv.put(x, y, mp3 if stripe else rd2)

    # 3) Overarching Spotted Operculum Hood Lid poised above pitcher mouth
    lid_cx = cx + lid_side * (mouth_rx * 0.35)
    lid_cy = top_y + 1.2
    lid_rx = mouth_rx * 0.88
    lid_ry = 2.4
    # Neck spur connecting back of peristome to lid
    spur_x = int(round(cx + lid_side * (mouth_rx * 0.72)))
    cv.vline(spur_x, int(round(lid_cy + 1)), mouth_y, mp2)
    for y in range(int(round(lid_cy - lid_ry - 1)), int(round(lid_cy + lid_ry + 1))):
        for x in range(int(round(lid_cx - lid_rx - 1)), int(round(lid_cx + lid_rx + 1))):
            d2 = ((x - lid_cx) / lid_rx) ** 2 + ((y - lid_cy) / lid_ry) ** 2
            if d2 <= 1.0:
                if d2 > 0.72:
                    cv.put(x, y, gr2 if y <= lid_cy else mp1)
                elif (x + y) % 3 == 0:
                    cv.put(x, y, rd4 if x < lid_cx else mp3)
                else:
                    cv.put(x, y, gr5 if x <= lid_cx else gr3)


def _paint_venus_jaw_trap(
    cv: PixelCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    tilt: int,
    pal: PaletteBank,
) -> None:
    """Paint a gaping prehistoric snap-trap Venus jaw with crimson throat & ivory teeth."""
    gr1, gr2, gr4, gr5 = pal.c("green", 1), pal.c("green", 2), pal.c("green", 4), pal.c("green", 5)
    rd1, rd2, rd3, rd4 = pal.c("red", 1), pal.c("red", 2), pal.c("red", 3), pal.c("red", 4)
    pk3 = pal.c("pink", 3)
    yl4, yl5 = pal.c("yellow", 4), pal.c("yellow", 5)
    mp0 = pal.c("maple", 0)

    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            px = cx + dx
            py = cy + dy + (dx * tilt) // 5
            d2 = (dx / max(1.0, rx)) ** 2 + (dy / max(1.0, ry)) ** 2
            if d2 > 1.08:
                continue
            if d2 > 0.68:
                # Distinct green muscular outer bivalve shell rim
                cv.put(px, py, gr5 if dy < 0 else (gr4 if dx < 0 else gr2))
            elif dy == 0 and abs(dx) <= rx - 2:
                # Deep dark-crimson jaw cleft hinge
                cv.put(px, py, mp0)
            else:
                # Vivid crimson digestive throat interior
                cv.put(px, py, pk3 if (dy == -1 and dx < 0) else (rd4 if dy < 0 else (rd3 if dx < 1 else rd2)))

    # Crisp alternating ivory-yellow marginal trigger teeth along upper & lower jaw rims!
    for tx in range(-rx + 1, rx, 2):
        px = cx + tx
        sh = (tx * tilt) // 5
        cv.put(px, cy - ry + sh - 1, yl5)
        cv.put(px, cy - ry + sh, gr4)
        cv.put(px + 1, cy + ry + sh + 1, yl4)
        cv.put(px + 1, cy + ry + sh, gr1)
        if abs(tx) <= rx - 2:
            cv.put(px, cy + sh, rd1)


def build_carnivorous_pitcher_plant(pal: PaletteBank) -> PixelCanvas:
    """Build `pr-f18-prop-carnivorous-pitcher-plant.png` (48x48px, 3x3 prop)."""
    cv = PixelCanvas(48, 48, pal)

    st0, st1, st2, st3, st4 = [pal.c("stone", i) for i in range(5)]
    ms0, ms1, ms2, ms3, ms4, ms5 = [pal.c("moss", i) for i in range(6)]
    fo0, fo1, fo2, fo3, fo4, fo5 = [pal.c("foliage", i) for i in range(6)]
    gr1, gr2, gr3, gr4, gr5 = [pal.c("green", i) for i in range(1, 6)]
    ch3, ch4, ch5 = pal.c("cha", 3), pal.c("cha", 4), pal.c("cha", 5)
    mp2, mp3 = pal.c("maple", 2), pal.c("maple", 3)

    # ------------------------------------------------------------------
    # 1) Ground Contact Shadow & Moss-Clad Basalt Jungle Rock Base
    # ------------------------------------------------------------------
    cv.paint_shadow_2step(24.5, 42.0, 19.5, 4.8, scallop_seed=67)

    rock_pts = cv.fill_polygon(
        [(5, 40), (9, 32), (19, 28), (33, 29), (42, 34), (43, 41), (35, 44), (13, 44)],
        st2,
    )
    for x, y in sorted(rock_pts, key=lambda p: (p[1], p[0])):
        is_edge = any((x + ox, y + oy) not in rock_pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            cv.put(x, y, ms1 if y <= 34 else st0)
        elif y <= 34 or (y <= 37 and ((x * 3 + y) % 5 < 3)):
            # Velvety cushion-moss cap across top of basalt boulder
            cv.put(x, y, ms4 if (x < 24 and (x + y) % 2 == 0) else (ms3 if y <= 35 else ms2))
        else:
            # Faceted dark volcanic basalt face on SE front
            facet = (x // 4 + y // 3) % 3
            cv.put(x, y, st3 if (x < 22 and facet == 0) else (st2 if facet != 2 else st1))

    # Broad glossy emerald rosette blades splayed across the mossy rock (`y=24..42`)
    rosette_leaves = [
        [(22, 31), (11, 25), (3, 27), (7, 33), (18, 35)],
        [(23, 33), (12, 36), (6, 41), (15, 42), (24, 36)],
        [(26, 30), (36, 24), (44, 26), (40, 31), (29, 33)],
        [(26, 34), (35, 38), (44, 40), (38, 43), (27, 38)],
    ]
    for li, lverts in enumerate(rosette_leaves):
        lpts = cv.fill_polygon(lverts, fo3 if li % 2 == 0 else gr3)
        for lx, ly in lpts:
            edge = any((lx + ox, ly + oy) not in lpts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if edge:
                cv.put(lx, ly, fo1 if ly < 35 else fo0)
            elif lx < 24 and ly < 34:
                cv.put(lx, ly, gr4 if (lx + ly) % 3 != 0 else gr5)
            elif (lx + ly) % 4 == 0:
                cv.put(lx, ly, fo4 if li < 2 else gr2)

    # Coiling crimson-bronze Nepenthes tendrils looping from leaf tips to pitcher bases!
    tendril_paths = [
        [(6, 30), (7, 34), (9, 36), (12, 35), (15, 32)],
        [(25, 29), (27, 26), (30, 25), (31, 22)],
        [(18, 34), (15, 38), (11, 39), (9, 37)],
    ]
    for path in tendril_paths:
        for i in range(len(path) - 1):
            x0, y0 = path[i]
            x1, y1 = path[i + 1]
            cv.line(x0, y0, x1, y1, ch4 if i % 2 == 0 else mp3)

    # Dense interior foliage cushion behind pitchers so zero empty center gaps appear
    cv.fill_polygon([(18, 29), (24, 19), (31, 22), (33, 31), (22, 33)], fo1)
    for fx, fy in [(23, 22), (24, 21), (25, 22), (24, 25), (26, 26), (27, 27)]:
        cv.put(fx, fy, gr2 if (fx + fy) % 2 == 0 else fo2)

    # ------------------------------------------------------------------
    # 2) Three Crimson-Spotted Prehistoric Nepenthes Pitchers (3/4 Depth!)
    # ------------------------------------------------------------------
    # Back-right tall slender pitcher (`cx=30.5, top_y=3..24`)
    _paint_nepenthes_pitcher(
        cv, cx=30.5, top_y=3, height=21, belly_rx=5.4, mouth_rx=4.8,
        lean=1.2, lid_side=1, pal=pal, seed=701,
    )

    # Hero foreground swollen-belly king pitcher (`cx=17.5, top_y=7..33`)
    _paint_nepenthes_pitcher(
        cv, cx=17.5, top_y=7, height=25, belly_rx=6.8, mouth_rx=5.8,
        lean=-1.0, lid_side=-1, pal=pal, seed=702,
    )

    # Young lower-left spotted side pitcher (`cx=8.5, top_y=21..37`)
    _paint_nepenthes_pitcher(
        cv, cx=8.5, top_y=21, height=15, belly_rx=4.2, mouth_rx=3.6,
        lean=-0.8, lid_side=-1, pal=pal, seed=703,
    )

    # ------------------------------------------------------------------
    # 3) Two Gaping Snap-Trap Venus-Jaws on Right Side of Rock (`x=26..45`)
    # ------------------------------------------------------------------
    # Muscular green arching petiole stalks supporting the jaws
    cv.line(25, 33, 35, 25, gr2)
    cv.line(25, 32, 35, 24, gr4)
    cv.line(26, 35, 37, 34, gr1)
    cv.line(26, 34, 37, 33, gr3)

    # Upper-right gaping Venus jaw (`37, 23`) & lower-right Venus jaw (`37, 34`)
    _paint_venus_jaw_trap(cv, cx=38, cy=22, rx=6, ry=4, tilt=-1, pal=pal)
    _paint_venus_jaw_trap(cv, cx=36, cy=33, rx=6, ry=3, tilt=1, pal=pal)

    # Dew-drop nectar glints on moss & peristome rim
    cv.plot_many([(21, 31, ms5), (29, 32, ms5), (14, 12, pal.c("yellow", 5))])

    prune_detached_specks(cv, min_size=4)
    return cv


# ==============================================================================
# Sprite 5: pr-f18-prop-horsetail-reed-clump.png (3x3 tiles = 48x48px, prop)
# Dense Calamites Giant Segmented Horsetail Bamboo-Reeds & Marsh Ferns.
# ==============================================================================


def _paint_calamites_culm(
    cv: PixelCanvas,
    cx: int,
    y_top: int,
    y_bot: int,
    width: int,
    node_step: int,
    *,
    has_cone: bool,
    broken_open: bool,
    is_front: bool,
    pal: PaletteBank,
    seed: int,
) -> None:
    """Paint one giant Carboniferous/Jurassic Calamites segmented reed stalk + nodal leaf whorls."""
    fo0, fo1, fo2, fo3, fo4, fo5 = [pal.c("foliage", i) for i in range(6)]
    gr0, gr1, gr2, gr3, gr4, gr5 = [pal.c("green", i) for i in range(6)]
    md2, md4, md5, md6 = pal.c("midori", 2), pal.c("midori", 4), pal.c("midori", 5), pal.c("midori", 6)
    dw1, dw2 = pal.c("darkwood", 1), pal.c("darkwood", 2)
    yl3, yl4, yl5 = pal.c("yellow", 3), pal.c("yellow", 4), pal.c("yellow", 5)
    or1, or3, or4, or5 = pal.c("orange", 1), pal.c("orange", 3), pal.c("orange", 4), pal.c("orange", 5)

    x_l = cx - (width // 2)
    x_r = x_l + width - 1

    # 1) Back-half of nodal needle-leaflets (sweeping behind adjacent stalks)
    node_ys = list(range(y_bot - node_step + 1, y_top + 2, -node_step))
    for ny in node_ys:
        t_h = (y_bot - ny) / max(1, y_bot - y_top)
        w_len = int(round(3.5 + 3.2 * math.sin(min(1.0, t_h * 1.1 + 0.15) * math.pi)))
        for ang_d in (-152, -128, -52, -28):
            rad = math.radians(ang_d)
            ex = int(round(cx + math.cos(rad) * w_len))
            ey = int(round(ny + math.sin(rad) * (w_len * 0.68)))
            cv.line(cx, ny, ex, ey, gr3 if (ang_d < -90 and is_front) else fo2)

    # 2) Vertical ribbed segmented hollow cylinder culm (`y_top .. y_bot`)
    for y in range(y_top, y_bot + 1):
        dist_node = min((abs(y - ny) for ny in node_ys), default=99)
        is_node_ring = dist_node == 0
        is_sheath = (y + 1) in node_ys  # Dark toothed nodal sheath just above ring!

        for x in range(x_l, x_r + 1):
            rel = (x - (x_l + x_r) / 2.0) / max(1.0, width / 2.0)
            if x == x_l:
                cv.put(x, y, gr1 if is_front else fo1)
            elif x == x_r:
                cv.put(x, y, fo0)
            elif is_node_ring:
                cv.put(x, y, yl4 if rel < 0.0 else md5)
            elif is_sheath:
                cv.put(x, y, dw2 if (x % 2 == 0) else gr1)
            else:
                # Longitudinal Calamites vascular ribs!
                rib = (x - x_l) % 2 == 0
                if not is_front:
                    cv.put(x, y, fo4 if (rel < -0.15 and rib) else (fo3 if rel < 0.25 else fo2))
                elif rel < -0.15:
                    cv.put(x, y, gr5 if rib else gr4)
                elif rel < 0.30:
                    cv.put(x, y, gr4 if rib else gr3)
                else:
                    cv.put(x, y, fo3 if rib else gr2)

    # 3) Front-sweeping 3/4 star-whorl needle leaflets radiating from each node
    for idx, ny in enumerate(node_ys):
        t_h = (y_bot - ny) / max(1, y_bot - y_top)
        w_len = int(round(4.0 + 3.6 * math.sin(min(1.0, t_h * 1.05 + 0.18) * math.pi)))
        if not is_front:
            w_len = max(3, w_len - 1)
        whorl_angles = (-168, 166, -12, 14, 142, 38)
        for ai, ang_d in enumerate(whorl_angles):
            rad = math.radians(ang_d + ((seed + idx * 7 + ai * 5) % 9 - 4))
            ex = int(round(cx + math.cos(rad) * w_len))
            ey = int(round(ny + math.sin(rad) * (w_len * 0.58) - 0.8))
            leaf_col = (
                gr5 if (is_front and ang_d < 0 and abs(ang_d) > 90)
                else (gr4 if is_front and abs(ang_d) > 90 else (fo5 if is_front else fo3))
            )
            cv.line(cx + (-1 if abs(ang_d) > 90 else 1), ny, ex, ey, leaf_col)
            cv.put(ex, ey, gr2 if not is_front else fo4)

    # 4) Apical Golden Spore Strobilus Cone OR 3/4 Broken Hollow Culm Mouth
    if has_cone:
        cone_h = max(5, width + 2)
        c_top = max(1, y_top - cone_h + 1)
        for y in range(c_top, y_top + 1):
            u = (y - c_top) / max(1, cone_h - 1)
            hw = 0 if y == c_top else max(1, int(round(math.sin(min(1.0, u * 0.88 + 0.12) * math.pi) * (width * 0.55))))
            for x in range(cx - hw, cx + hw + 1):
                if x == cx + hw or (y % 2 == 1 and (x + y) % 2 == 0):
                    cv.put(x, y, or1 if x >= cx else or3)
                elif x < cx:
                    cv.put(x, y, yl5 if y < c_top + 3 else or5)
                else:
                    cv.put(x, y, or4 if y < c_top + 3 else yl3)
    elif broken_open:
        # Crisp 3/4 oval hollow reed lumen on broken foreground culm!
        for x in range(x_l, x_r + 1):
            cv.put(x, y_top - 1, md6 if x < cx else md4)
            cv.put(x, y_top + 1, yl4 if x <= cx else md2)
            cv.put(x, y_top, gr1 if (x == x_l or x == x_r) else dw1)


def build_horsetail_reed_clump(pal: PaletteBank) -> PixelCanvas:
    """Build `pr-f18-prop-horsetail-reed-clump.png` (48x48px, 3x3 prop)."""
    cv = PixelCanvas(48, 48, pal)

    sl0, sl1, sl2, sl3 = [pal.c("soil", i) for i in range(4)]
    ms0, ms1, ms2, ms3, ms4 = [pal.c("moss", i) for i in range(5)]
    tl0, tl1, tl2, tl3, tl4 = [pal.c("teal", i) for i in range(5)]
    gl4, gl5, gl6 = pal.c("glass", 4), pal.c("glass", 5), pal.c("glass", 6)
    fo0, fo1, fo2, fo3, fo4 = [pal.c("foliage", i) for i in range(5)]
    gr1, gr2, gr3, gr4, gr5 = [pal.c("green", i) for i in range(1, 6)]
    st1, st2, st3 = pal.c("stone", 1), pal.c("stone", 2), pal.c("stone", 3)

    # ------------------------------------------------------------------
    # 1) Marsh Contact Shadow, Shallow Peat-Water Pool & Mossy Hummock
    # ------------------------------------------------------------------
    cv.paint_shadow_2step(24.0, 41.5, 20.0, 5.0, scallop_seed=83)

    # Shallow prehistoric marsh puddle wrapping around front-right of reed hummock (`x=14..44, y=36..45`)
    pool_pts = cv.fill_polygon(
        [(13, 42), (20, 38), (34, 36), (44, 39), (43, 44), (29, 45), (16, 44)],
        tl1,
    )
    for px, py in pool_pts:
        edge = any((px + ox, py + oy) not in pool_pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            cv.put(px, py, sl1 if py <= 39 else tl0)
        elif py <= 39:
            # 3/4 north mud bank lip above water surface!
            cv.put(px, py, sl2 if (px % 2 == 0) else ms1)
        else:
            cv.put(px, py, tl2 if (px + py) % 3 != 0 else tl3)
    # Crisp 2-4px horizontal Beodeul-style water glints + duckweed specks
    cv.hline(29, 32, 41, gl5)
    cv.put(30, 41, gl6)
    cv.hline(36, 38, 42, gl4)
    cv.plot_many([(23, 42, gr4), (24, 42, gr3), (39, 40, gr4)])

    # Raised peat-mud & mossy marsh hummock anchoring the Calamites rhizomes (`x=5..37, y=33..43`)
    mound_pts = cv.fill_polygon(
        [(5, 40), (10, 35), (22, 33), (34, 35), (37, 39), (28, 42), (12, 43)],
        ms1,
    )
    for mx, my in mound_pts:
        if my >= 41:
            cv.put(mx, my, sl0 if (mx % 3 == 0) else sl1)
        elif mx >= 30 and my >= 36:
            cv.put(mx, my, st3 if my == 36 else (st2 if mx < 34 else st1))
        elif my <= 36 and mx <= 26:
            cv.put(mx, my, ms4 if (mx + my) % 3 == 0 else ms3)
        else:
            cv.put(mx, my, ms2 if (((mx // 3) + (my // 2)) % 2 == 0) else sl2)

    # ------------------------------------------------------------------
    # 2) Back Row of Calamites Segmented Culms (Darker Jade Depth Layer)
    # ------------------------------------------------------------------
    back_culms = [
        # (cx, y_top, y_bot, width, node_step, has_cone, broken_open, seed)
        (14, 10, 37, 3, 5, True,  False, 801),
        (26,  6, 36, 4, 6, True,  False, 802),
        (36, 13, 37, 3, 5, True,  False, 803),
    ]
    for cx, yt, yb, wd, ns, hc, bo, sd in back_culms:
        _paint_calamites_culm(
            cv, cx, yt, yb, wd, ns,
            has_cone=hc, broken_open=bo, is_front=False, pal=pal, seed=sd,
        )

    # ------------------------------------------------------------------
    # 3) Basal Marsh Ferns Arching out from Behind & Around the Culms
    # ------------------------------------------------------------------
    marsh_fern_tones = [fo0, fo1, gr1, fo3, gr3, gr5]
    marsh_ferns = [
        (11.0, 36.0, 192.0, 9.5, 3.0, 2.5, 811),
        (12.0, 38.0, 152.0, 9.0, 3.2, 2.4, 812),
        (33.0, 36.0, -18.0, 10.5, 3.4, 2.5, 813),
        (35.0, 37.5,  22.0, 9.5, 2.8, 2.3, 814),
    ]
    for fx, fy, fang, flen, fdrp, fp, fsd in marsh_ferns:
        _paint_dicksonia_frond(
            cv, fx, fy, fang, flen, fdrp, fp,
            tones=marsh_fern_tones, rachis_hi=gr4, rachis_lo=fo2, is_upper=True, seed=fsd,
        )

    # ------------------------------------------------------------------
    # 4) Foreground Hero Calamites Segmented Bamboo-Reeds + Hollow Stump
    # ------------------------------------------------------------------
    front_culms = [
        ( 9, 18, 39, 3, 5, False, False, 821),
        (19,  5, 39, 5, 6, True,  False, 822),
        (31,  9, 38, 4, 6, True,  False, 823),
        (24, 23, 40, 4, 5, False, True,  824),  # Broken hollow foreground stalk showing 3/4 lumen!
        (40, 24, 39, 3, 4, True,  False, 825),  # Young marsh shoot on right bank
    ]
    for cx, yt, yb, wd, ns, hc, bo, sd in front_culms:
        _paint_calamites_culm(
            cv, cx, yt, yb, wd, ns,
            has_cone=hc, broken_open=bo, is_front=True, pal=pal, seed=sd,
        )

    prune_detached_specks(cv, min_size=4)
    return cv


# ==============================================================================
# Sprite 6: pr-f18-prop-fallen-hollow-log.png (4x2 tiles = 64x32px, prop)
# Giant Moss-Covered Hollow Redwood Trunk sprouted with shelf-fungi & fern tufts.
# ==============================================================================


def _paint_shelf_fungus(
    cv: PixelCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    pal: PaletteBank,
) -> None:
    """Paint a 3/4 semi-circular bracket polypore mushroom with concentric amber top & cream pore lip."""
    or1, or3, or4, or5 = pal.c("orange", 1), pal.c("orange", 3), pal.c("orange", 4), pal.c("orange", 5)
    rd2, rd3 = pal.c("red", 2), pal.c("red", 3)
    yl4, yl5 = pal.c("yellow", 4), pal.c("yellow", 5)
    dw0 = pal.c("darkwood", 0)

    # Cast 1px contact shadow beneath bracket mushroom onto redwood bark
    for sx in range(cx - rx + 1, cx + rx):
        if cv.is_opaque(sx, cy + ry + 1):
            cv.put(sx, cy + ry + 1, dw0)

    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d2 = (dx / max(1.0, rx)) ** 2 + (dy / max(1.0, ry)) ** 2
            if d2 > 1.05:
                continue
            px, py = cx + dx, cy + dy
            if dy == ry or (d2 > 0.72 and dy >= 0):
                # Pale cream-gold pore underside lip visible in 3/4 view!
                cv.put(px, py, yl5 if dx <= 0 else yl4)
            elif d2 <= 0.30:
                # Deep rufous-red inner growth ring near bark attachment
                cv.put(px, py, rd3 if dx <= 0 else rd2)
            elif d2 <= 0.65:
                cv.put(px, py, or4 if dx <= 0 else or3)
            else:
                cv.put(px, py, or5 if (dy < 0 and dx <= 1) else or1)


def build_fallen_hollow_log(pal: PaletteBank) -> PixelCanvas:
    """Build `pr-f18-prop-fallen-hollow-log.png` (64x32px, 4x2 prop)."""
    cv = PixelCanvas(64, 32, pal)

    ink0 = pal.c("ink", 0)
    dw0, dw1, dw2, dw3 = [pal.c("darkwood", i) for i in range(4)]
    fw0, fw1, fw2, fw3, fw4, fw5 = [pal.c("floorwood", i) for i in range(6)]
    ch1, ch2, ch3, ch4, ch5, ch6 = [pal.c("cha", i) for i in range(1, 7)]
    br1, br2 = pal.c("brick", 1), pal.c("brick", 2)
    ms0, ms1, ms2, ms3, ms4, ms5 = [pal.c("moss", i) for i in range(6)]
    fo0, fo1, fo2, fo3, fo4, fo5, fo6 = [pal.c("foliage", i) for i in range(7)]
    gr1, gr2, gr3, gr4, gr5 = [pal.c("green", i) for i in range(1, 6)]

    # ------------------------------------------------------------------
    # 1) 2-Step Scalloped Forest Floor Shadow & Root-Litter Apron
    # ------------------------------------------------------------------
    for x in range(4, 61):
        u = (x - 4) / 56.0
        sy_c = 23.0 + 3.2 * u
        ry_s = 4.2 if 10 <= x <= 55 else 2.8
        for y in range(int(sy_c - ry_s), min(31, int(sy_c + ry_s + 2))):
            dy = abs(y - sy_c) / ry_s
            tooth = 0.14 if ((x + y * 2) % 3 == 0) else 0.0
            if dy <= 0.62:
                cv.put(x, y, pal.c("asphalt", 0))
            elif dy <= 1.0 + tooth:
                cv.put(x, y, pal.c("tarmac", 0))

    # ------------------------------------------------------------------
    # 2) Giant 3/4 Cylindrical Redwood Trunk (`x=4..58, y=7..27`)
    #    Angled slightly from NW-left (`x=6, cy=15.5`) to SE-right (`x=53, cy=18.2`)
    # ------------------------------------------------------------------
    for x in range(5, 55):
        u = (x - 5) / 49.0
        cy = 15.2 + 3.0 * u - 0.6 * math.sin(u * math.pi)
        ry = 7.4 + 0.9 * math.sin(u * math.pi * 0.85)

        # Left shattered butt-end jagged splinters (`x=5..10`)
        if x <= 10:
            jag = ((x * 5) % 4) - 1
            y_top = int(round(cy - ry + max(0, (9 - x) * 0.7) + (1 if jag > 0 else 0)))
            y_bot = int(round(cy + ry - max(0, (8 - x) * 0.5)))
        else:
            y_top = int(round(cy - ry))
            y_bot = int(round(cy + ry))

        for y in range(y_top, y_bot + 1):
            v = (y - cy) / max(1.0, ry)  # -1.0 (3/4 top back) .. +1.0 (bottom belly)

            # Shattered amber-redwood sapwood splinters on left butt (`x <= 9`)
            if x <= 9 and ((y + x) % 3 != 0) and abs(v) < 0.72:
                cv.put(x, y, fw4 if v < 0 else (ch4 if x > 6 else dw2))
                continue

            # Top & bottom outer bark contour
            if y == y_top:
                cv.put(x, y, ch2 if x < 45 else dw1)
                continue
            if y == y_bot:
                cv.put(x, y, dw0)
                continue

            # Deeply furrowed longitudinal redwood bark ridges curving slightly with cylinder
            furrow_phase = (y * 3 - int(round(u * 6)) + (x // 7)) % 5
            knot_d = math.hypot((x - 28.0) / 3.5, (y - 19.5) / 2.2)

            if knot_d <= 1.05:
                # Gaping hollow knothole skylight mid-trunk revealing dark hollow core!
                cv.put(x, y, ink0 if knot_d <= 0.62 else (fw3 if y < 19.5 else dw1))
            elif v < -0.42:
                # Sunlit 3/4 top-plane redwood bark (largely covered by moss saddle next!)
                cv.put(x, y, fw3 if furrow_phase in (1, 2) else ch4)
            elif v < 0.12:
                # Upper-front warm rufous redwood bark courses
                if furrow_phase == 0:
                    cv.put(x, y, dw2)
                elif furrow_phase in (1, 2):
                    cv.put(x, y, fw2 if (x + y) % 4 != 0 else ch4)
                else:
                    cv.put(x, y, ch3 if (x % 3 != 0) else br2)
            elif v < 0.62:
                # Lower-front shadowed redwood bark
                cv.put(x, y, dw1 if furrow_phase == 0 else (fw1 if furrow_phase < 3 else br1))
            else:
                # Deep belly core shadow + damp forest moss creeping up bottom seam
                cv.put(x, y, ms1 if (x % 4 == 0 and 16 <= x <= 44) else dw1)

    # Shattered root-splinter spikes sticking out of left end (`x=2..7, y=12..21`)
    splinters = [
        (3, 14, ch5), (4, 14, fw4), (5, 14, fw3),
        (2, 17, dw2), (3, 17, fw3), (4, 17, ch3),
        (4, 20, dw1), (5, 20, fw2), (6, 21, dw1),
    ]
    cv.plot_many(splinters)

    # ------------------------------------------------------------------
    # 3) Open 3/4 Oval Hollow Redwood Cavity on Right-Front End (`x=46..59, y=10..26`)
    # ------------------------------------------------------------------
    h_cx, h_cy, h_rx, h_ry = 52.5, 18.2, 6.2, 7.6
    for y in range(int(h_cy - h_ry - 1), int(h_cy + h_ry + 2)):
        for x in range(int(h_cx - h_rx - 1), int(h_cx + h_rx + 2)):
            nx = (x - h_cx) / h_rx
            ny = (y - h_cy) / h_ry
            d2 = nx * nx + ny * ny
            if d2 > 1.08:
                continue
            # Jagged broken bark notch at top-right of hollow rim
            if nx > 0.45 and -0.55 < ny < -0.15 and d2 > 0.72:
                continue
            if d2 > 0.78:
                # Outer rough bark collar
                cv.put(x, y, ch3 if (ny < -0.2 and nx < 0.3) else (dw2 if ny < 0.3 else dw0))
            elif d2 > 0.50:
                # Warm golden-amber splintered heartwood/sapwood thickness ring!
                cv.put(x, y, ch6 if (ny < -0.15 and nx < 0.25) else (fw4 if ny < 0.35 else fw2))
            else:
                # Deep cavernous hollow interior + smooth shadowed lower floor wood grain
                if ny > 0.38:
                    cv.put(x, y, fw1 if ny > 0.55 else dw2)
                elif nx < 0.05 and ny < 0.15:
                    cv.put(x, y, ink0)
                else:
                    cv.put(x, y, dw0 if ny < 0.10 else dw1)

    # Subtle emerald bioluminescent forest-spore glints inside the dark hollow!
    cv.plot_many([(50, 17, fo5), (51, 17, fo6), (52, 20, fo4)])

    # ------------------------------------------------------------------
    # 4) Velvety 3/4 Cushion-Moss Blanket Draping Across Log Back (`x=10..49, y=6..18`)
    # ------------------------------------------------------------------
    moss_tones = [ms0, ms1, gr1, ms3, gr4, ms5]
    moss_pads = [
        (15.5, 11.2, 6.2, 3.6, 901),
        (23.5, 10.8, 7.2, 4.0, 902),
        (32.5, 11.4, 7.6, 4.2, 903),
        (41.5, 12.2, 6.8, 3.8, 904),
        (47.5, 12.8, 4.6, 3.0, 905),
    ]
    for mcx, mcy, mrx, mry, msd in moss_pads:
        sculpt_leaf_cluster(
            cv, mcx, mcy, mrx, mry, moss_tones,
            seed=msd, nw_outline=ms2, se_outline=fo0, crevice_lip=True,
        )

    # Trailing emerald moss fringes dripping down the front bark (`y=14..20`)
    for tx, ty_end in [(14, 17), (19, 18), (24, 17), (35, 19), (36, 18), (43, 19)]:
        for y in range(13, ty_end + 1):
            cv.put(tx, y, ms4 if y == 13 else (ms3 if y < ty_end else ms1))

    # ------------------------------------------------------------------
    # 5) Sprouting Emerald Fern Tufts, Tiny Fiddlehead & Bracket Shelf-Fungi
    # ------------------------------------------------------------------
    log_fern_tones = [fo0, fo1, gr1, fo3, gr4, gr5]
    log_ferns = [
        (21.0,  9.5, -135.0, 8.5, 2.2, 2.3, 911),
        (23.0,  9.0,  -62.0, 8.0, 2.0, 2.2, 912),
        (33.5, 10.0, -122.0, 7.5, 2.0, 2.1, 913),
        (35.0, 10.0,  -38.0, 8.5, 2.4, 2.3, 914),
        (11.0, 23.5,  165.0, 6.5, 1.8, 2.0, 915),  # Ground fern tuft tucked against left log base
    ]
    for fx, fy, fang, flen, fdrp, fp, fsd in log_ferns:
        _paint_dicksonia_frond(
            cv, fx, fy, fang, flen, fdrp, fp,
            tones=log_fern_tones, rachis_hi=gr5, rachis_lo=fo3, is_upper=True, seed=fsd,
        )
    # Miniature uncurling fiddlehead shoot on mossy log saddle (`x=27..30, y=3..9`)
    _paint_fiddlehead_crozier(cv, 28, 9, 28, 4, 1, pal)

    # Three staggered clusters of golden-orange polypore shelf-fungi on front bark!
    _paint_shelf_fungus(cv, cx=17, cy=19, rx=4, ry=2, pal=pal)
    _paint_shelf_fungus(cv, cx=21, cy=21, rx=3, ry=1, pal=pal)
    _paint_shelf_fungus(cv, cx=38, cy=20, rx=4, ry=2, pal=pal)
    _paint_shelf_fungus(cv, cx=42, cy=22, rx=3, ry=2, pal=pal)
    _paint_shelf_fungus(cv, cx=56, cy=22, rx=3, ry=2, pal=pal)

    prune_detached_specks(cv, min_size=4)
    return cv


# ==============================================================================
# Verification, Staging in TemporaryDirectory & Final Export
# ==============================================================================


SPRITE_BUILDERS = [
    ("pr-f18-tree-giant-tree-fern.png", (64, 80), build_giant_tree_fern),
    ("pr-f18-tree-cycad-sago-palm.png", (64, 64), build_cycad_sago_palm),
    ("pr-f18-tree-araucaria-monkey-pine.png", (80, 96), build_araucaria_monkey_pine),
    ("pr-f18-prop-carnivorous-pitcher-plant.png", (48, 48), build_carnivorous_pitcher_plant),
    ("pr-f18-prop-horsetail-reed-clump.png", (48, 48), build_horsetail_reed_clump),
    ("pr-f18-prop-fallen-hollow-log.png", (64, 32), build_fallen_hollow_log),
]


def verify_png_strict(png_path: Path, pal: PaletteBank, expected_size: tuple[int, int]) -> dict[str, int]:
    """Verify exact pixel dimensions, pv=0, av=0, and #000000=0 against prehistoric.json."""
    with Image.open(png_path) as im:
        rgba = im.convert("RGBA")
        if rgba.size != expected_size:
            raise AssertionError(f"{png_path.name}: size {rgba.size} != {expected_size}")
        pv = 0
        av = 0
        black = 0
        opaque = 0
        raw_bytes = rgba.tobytes()
        for i in range(0, len(raw_bytes), 4):
            r, g, b, a = raw_bytes[i], raw_bytes[i + 1], raw_bytes[i + 2], raw_bytes[i + 3]
            if a not in (0, 255):
                av += 1
            if a == 255:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    black += 1
                if (r, g, b) not in pal.allowed_rgb:
                    pv += 1
        if pv != 0 or av != 0 or black != 0:
            raise AssertionError(
                f"{png_path.name} FAILED gate: pv={pv}, av={av}, pure_black={black}"
            )
        return {"opaque": opaque, "pv": pv, "av": av, "black": black}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate F22 prehistoric primeval flora & giant cycads.")
    parser.add_argument("--out-dir", type=Path, default=PIECES_DIR, help="Destination 1x pieces directory")
    parser.add_argument("--x4-dir", type=Path, default=None, help="Optional 4x NEAREST preview directory")
    args = parser.parse_args()

    pal = PaletteBank(PALETTE_PATH)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.x4_dir is not None:
        args.x4_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f22_prehistoric_") as tmp:
        stage_dir = Path(tmp)
        print(f"Staging 6 F22 Prehistoric Flora sprites in {stage_dir} ...")
        for fname, exp_dims, builder_fn in SPRITE_BUILDERS:
            canvas = builder_fn(pal)
            staged_png = stage_dir / fname
            img = canvas.to_image()
            img.save(staged_png, format="PNG")

            stats = verify_png_strict(staged_png, pal, exp_dims)
            dest_png = args.out_dir / fname
            shutil.copy2(staged_png, dest_png)

            if args.x4_dir is not None:
                im4 = img.resize((exp_dims[0] * 4, exp_dims[1] * 4), resample=Image.Resampling.NEAREST)
                im4.save(args.x4_dir / fname, format="PNG")

            print(
                f"  [PASS] {fname:44s} {exp_dims[0]:2d}x{exp_dims[1]:<2d} "
                f"opaque={stats['opaque']:4d} pv={stats['pv']} av={stats['av']} #000000={stats['black']}"
            )


if __name__ == "__main__":
    main()
