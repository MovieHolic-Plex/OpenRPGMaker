#!/usr/bin/env python3
"""
Subagent F07 — Sky-Island Flora, Crystal Spires & Ruins (6 Gold Standard Sprites)
Target pack: tiledata/sky-island/ogv2-f180/
Locked palette: harness/object-gen-v2/palettes/sky-island.json (pv=0, av=0, #000000=0, zero text)

Sprites authored at 1x (16px grid):
  1. si-f18-tree-world-banyan.png           (5x6 = 80x96px, prop) Ancient Floating-Root Sky Banyan Tree
  2. si-f18-tree-celeste-cypress.png        (3x5 = 48x80px, prop) Tall Wind-Sculpted Sky Cypress & Silver-Blossom Tree
  3. si-f18-prop-aether-crystal-cluster.png (4x4 = 64x64px, prop) Giant Faceted Cyan Aether-Crystal Formation
  4. si-f18-prop-floating-boulder-shrine.png(3x4 = 48x64px, prop) Levitating Chained Anchor-Stone & Miniature Wind-Shrine
  5. si-f18-prop-fallen-sky-pillar.png      (4x2 = 64x32px, prop) Broken Fluted Marble Temple Column with Ivy & Sky-Lilies
  6. si-f18-prop-cloud-fountain.png         (4x4 = 64x64px, prop) Ornate Circular Marble Winged-Seraph Fountain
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
PIECES_DIR = REPO_ROOT / "tiledata" / "sky-island" / "ogv2-f180" / "pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


# ==============================================================================
# Palette Bank & Strict Binary-Alpha Pixel Canvas
# ==============================================================================


class PaletteBank:
    """Strict lookup helper over `sky-island.json` material ramps."""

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
        """Deterministic integer scanline polygon fill for crisp crystal facets & crags."""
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
        """Keyaki-style 2-step opaque scalloped ground contact/levitation shadow."""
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
    Keyaki-anchored (`mc-c-city-tree-keyaki.png`) clustered leaf tuft bough:
    - Multi-harmonic scalloped leaf-tuft perimeter (ZERO smooth ellipses or radial pillow shading!).
    - Partitioned into sloped 3x2 / 2x3 leaf-blade tuft cells lit from NW (-0.58, -0.72).
    - Casts a 1-2px deep inter-bough crevice onto underlying canopy lobes.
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
            lobe5 = 0.14 * math.sin(5.0 * ang + ph1)
            lobe9 = 0.08 * math.cos(9.0 * ang - ph2)
            serr = 0.06 * math.sin(13.0 * ang + ph3)
            tuft_j = ((_hash2d(x // 2, y // 2, seed) % 100) / 100.0 - 0.5) * 0.10
            lim = 1.0 + lobe5 + lobe9 + serr + tuft_j
            if dx * dx + dy * dy <= lim * lim:
                mask.add((x, y))

    cleaned = {
        (x, y)
        for (x, y) in mask
        if sum((nx, ny) in mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))) >= 2
    }
    mask = cleaned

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
        bias = ((cell_h % 100) / 100.0 - 0.48) * 0.54 + (0.20 if in_nw else (-0.22 if in_se else 0.0))
        score = sun + bias
        sub_crevice = math.sin(dx * 4.5 + ph1) * math.cos(dy * 4.3 - ph2)
        if sub_crevice < -0.50 and score < 0.34:
            tidx = 1 if score > -0.10 else 0
        elif score > 0.65:
            tidx = 5
        elif score > 0.33:
            tidx = 4
        elif score > 0.03:
            tidx = 3
        elif score > -0.27:
            tidx = 2
        else:
            tidx = 1
        cv.put(x, y, tones[tidx])

    return mask


def seal_canopy_pinholes(cv: PixelCanvas, y_max: int, crevice_col: RGBA) -> None:
    """Erase tiny detached <5px specks in canopy zone and seal interior pinholes."""
    visited: set[tuple[int, int]] = set()
    for y in range(0, y_max + 1):
        for x in range(cv.w):
            if not cv.is_opaque(x, y) or (x, y) in visited:
                continue
            comp: list[tuple[int, int]] = []
            stack = [(x, y)]
            visited.add((x, y))
            while stack:
                cx_i, cy_i = stack.pop()
                comp.append((cx_i, cy_i))
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = cx_i + ox, cy_i + oy
                    if 0 <= nx < cv.w and 0 <= ny <= y_max and cv.is_opaque(nx, ny) and (nx, ny) not in visited:
                        visited.add((nx, ny))
                        stack.append((nx, ny))
            if len(comp) < 5:
                for px_i, py_i in comp:
                    cv.erase(px_i, py_i)

    ext: set[tuple[int, int]] = set()
    queue: list[tuple[int, int]] = []
    for x in range(cv.w):
        if not cv.is_opaque(x, 0):
            ext.add((x, 0))
            queue.append((x, 0))
    for y in range(y_max + 1):
        for bx in (0, cv.w - 1):
            if not cv.is_opaque(bx, y) and (bx, y) not in ext:
                ext.add((bx, y))
                queue.append((bx, y))
    while queue:
        cx_i, cy_i = queue.pop()
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = cx_i + ox, cy_i + oy
            if 0 <= nx < cv.w and 0 <= ny <= y_max and not cv.is_opaque(nx, ny) and (nx, ny) not in ext:
                ext.add((nx, ny))
                queue.append((nx, ny))
    for y in range(1, y_max):
        for x in range(1, cv.w - 1):
            if not cv.is_opaque(x, y) and (x, y) not in ext:
                cv.put(x, y, crevice_col)


# ==============================================================================
# Sprite 1: si-f18-tree-world-banyan.png (5x6 tiles = 80x96px, prop)
# ==============================================================================


def _paint_banyan_leaf_tufts(
    cv: PixelCanvas,
    anchors: Sequence[tuple[int, int, str]],
    tones: Sequence[RGBA],
) -> None:
    """Stamp crisp 3-5px pointed celeste-emerald leaf tufts across banyan bough crowns."""
    glyphs: dict[str, list[tuple[int, int, int]]] = {
        "nw": [
            (0, 0, 5), (1, 0, 5), (-1, 1, 4), (0, 1, 5), (1, 1, 4),
            (2, 1, 3), (-1, 2, 3), (0, 2, 3), (1, 2, 2),
        ],
        "ne": [
            (0, 0, 5), (-1, 0, 4), (-2, 1, 3), (-1, 1, 4), (0, 1, 4),
            (1, 1, 3), (0, 2, 2), (1, 2, 1),
        ],
        "mid": [
            (0, 0, 4), (1, 0, 4), (-1, 1, 3), (0, 1, 4), (1, 1, 3),
            (2, 1, 2), (0, 2, 2), (1, 2, 1),
        ],
        "pocket": [
            (-1, 0, 1), (0, 0, 0), (1, 0, 0), (2, 0, 1),
            (-1, 1, 2), (0, 1, 1), (1, 1, 2),
        ],
    }
    for ax, ay, kind in anchors:
        for dx, dy, tidx in glyphs[kind]:
            if cv.is_opaque(ax + dx, ay + dy):
                cv.put(ax + dx, ay + dy, tones[tidx])


def _paint_aerial_root_strand(
    cv: PixelCanvas,
    pal: PaletteBank,
    x_top: int,
    y_top: int,
    length: int,
    sway_dir: int,
    *,
    thick: bool = False,
    glow_tip: bool = True,
) -> None:
    """Sculpt a braided silver-bark aerial banyan root curtain with celeste aether tip."""
    b_out = pal.c("ibushi", 1)
    b_shd = pal.c("ibushi", 3)
    b_mid = pal.c("cream", 3)
    b_lit = pal.c("cream", 5)
    c_mid = pal.c("teal", 3)
    c_glow = pal.c("teal", 5)
    c_spec = pal.c("glass", 6)

    for dy in range(length):
        t = dy / max(1, length - 1)
        wave = int(round(math.sin(dy * 0.36 + x_top * 0.2) * 1.1)) * sway_dir
        rx = x_top + wave
        ry = y_top + dy
        if thick and t < 0.55:
            cv.put(rx - 1, ry, b_out if dy % 3 == 0 else b_mid)
            cv.put(rx, ry, b_lit if dy % 2 == 0 else b_mid)
            cv.put(rx + 1, ry, b_shd)
        elif t < 0.80:
            cv.put(rx, ry, b_lit if dy % 2 == 0 else b_mid)
            if dy % 3 != 2:
                cv.put(rx + 1, ry, b_shd if t < 0.6 else b_out)
        else:
            cv.put(rx, ry, c_glow if glow_tip and t > 0.90 else (c_mid if glow_tip else b_mid))
    if glow_tip:
        end_wave = int(round(math.sin((length - 1) * 0.36 + x_top * 0.2) * 1.1)) * sway_dir
        cv.put(x_top + end_wave, y_top + length, c_spec)


def build_world_banyan(pal: PaletteBank) -> PixelCanvas:
    """
    1. `si-f18-tree-world-banyan.png` (5x6 tiles = 80x96px, prop)
    Ancient Floating-Root Sky Banyan Tree — lush emerald/celeste clustered leaf canopy,
    pale silver-bark trunk with glowing heartwood hollow, hovering limestone root-island,
    dangling aerial roots & glowing cyan motes.
    """
    cv = PixelCanvas(80, 96, pal)

    # Material shorthand
    st0, st1, st2, st3, st4, st5, st6 = [pal.c("stone", i) for i in range(7)]
    co1, co2, co3, co4, co5 = [pal.c("concrete", i) for i in range(1, 6)]
    ib0, ib1, ib2, ib3, ib4, ib5, ib6, ib7 = [pal.c("ibushi", i) for i in range(8)]
    cr1, cr2, cr3, cr4, cr5, cr6 = [pal.c("cream", i) for i in range(1, 7)]
    wh4, wh5, wh6 = pal.c("white", 4), pal.c("white", 5), pal.c("white", 6)
    fo0, fo1, fo2, fo3, fo4, fo5, fo6 = [pal.c("foliage", i) for i in range(7)]
    lw2, lw3, lw4, lw5 = [pal.c("lawn", i) for i in range(2, 6)]
    tl3, tl4, tl5 = pal.c("teal", 3), pal.c("teal", 4), pal.c("teal", 5)
    gl2, gl3, gl4, gl5, gl6 = [pal.c("glass", i) for i in range(2, 7)]
    mo2, mo3, mo4 = pal.c("moss", 2), pal.c("moss", 3), pal.c("moss", 4)

    # ------------------------------------------------------------------
    # 1) Ground Levitation Shadow (y=86..94) & Updraft Aether Sparks
    # ------------------------------------------------------------------
    cv.paint_shadow_2step(40.0, 90.0, 26.5, 4.0, scallop_seed=13)
    # Soft cyan updraft shimmer pixels hovering over the ground shadow
    cv.plot_many([
        (24, 89, gl3), (25, 89, gl5), (34, 91, gl4), (35, 91, gl6),
        (46, 90, gl5), (47, 90, gl3), (54, 89, gl4),
    ])

    # ------------------------------------------------------------------
    # 2) Suspended Floating Limestone & Emerald Turf Root-Island (y=67..84, x=17..62)
    # ------------------------------------------------------------------
    # Craggy inverted stalactite limestone underside (3 polygonal stone wedges)
    cv.fill_polygon([(18, 71), (61, 71), (56, 78), (46, 82), (39, 84), (31, 81), (22, 77)], st1)
    cv.fill_polygon([(19, 71), (37, 72), (34, 81), (24, 77)], st4)  # NW sunlit stone crag
    cv.fill_polygon([(36, 72), (48, 72), (45, 81), (39, 83), (35, 80)], st3)  # Central crag
    cv.fill_polygon([(47, 72), (60, 71), (55, 78), (46, 81)], st2)  # SE shadowed crag

    # Smaller secondary floating rocklet chips flanking the main root-clod
    cv.fill_polygon([(10, 74), (15, 73), (14, 77), (11, 78)], st3)
    cv.hline(11, 14, 73, lw4)
    cv.put(10, 74, st0)
    cv.put(15, 74, st0)
    cv.fill_polygon([(64, 75), (70, 74), (68, 79), (65, 78)], st2)
    cv.hline(65, 69, 74, fo4)
    cv.put(64, 75, st0)
    cv.put(70, 75, st0)

    # Facet arrises, horizontal limestone strata & glowing cyan aether vein in floating clod
    for y in range(71, 84):
        for x in range(17, 63):
            if not cv.is_opaque(x, y):
                continue
            is_perim = any(not cv.is_opaque(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, 1)))
            if is_perim and y >= 72:
                cv.put(x, y, st0)
    cv.line(26, 73, 29, 79, st5)
    cv.line(37, 73, 39, 82, co4)
    cv.line(48, 73, 46, 79, st1)
    # Glowing cyan fissure running through central limestone stalactite
    cv.plot_many([
        (39, 74, gl4), (40, 75, gl6), (40, 76, tl5), (41, 77, gl5), (40, 78, gl4),
        (29, 75, gl4), (30, 76, gl5),
    ])

    # 3/4 Lush Emerald Turf & Moss Crown Plane atop the floating island (y=66..73, x=17..62)
    for y in range(66, 74):
        half_w = int(round(22.5 * math.sqrt(max(0.0, 1.0 - ((y - 69.5) / 4.2) ** 2))))
        for x in range(40 - half_w, 40 + half_w + 1):
            if y == 66 or x == 40 - half_w:
                cv.put(x, y, fo1)
            elif x == 40 + half_w:
                cv.put(x, y, fo0)
            elif y <= 69:
                col = fo5 if (x + y) % 4 == 0 else (lw4 if x < 42 else fo3)
                cv.put(x, y, col)
            elif y <= 71:
                cv.put(x, y, lw5 if (x < 38 and x % 3 == 0) else (fo4 if x < 44 else fo2))
            else:
                # Overhanging turf lip teeth dripping over limestone
                if (x + y) % 2 == 0:
                    cv.put(x, y, fo2 if x < 40 else fo0)
                else:
                    cv.put(x, y, mo3 if x < 36 else st3)

    # Trailing under-island roots hanging into open air (y=79..89)
    for rx, ry, ln, sw in [
        (24, 78, 7, -1), (31, 81, 7, 1), (39, 83, 6, -1),
        (45, 81, 7, 1), (53, 78, 6, -1),
    ]:
        _paint_aerial_root_strand(cv, pal, rx, ry, ln, sw, thick=False, glow_tip=True)

    # ------------------------------------------------------------------
    # 3) Rear Dangling Aerial Root Curtains (Behind Main Trunk, y=42..73)
    # ------------------------------------------------------------------
    rear_roots = [
        (11, 41, 24, -1, True),
        (15, 43, 26, 1, False),
        (20, 44, 24, -1, True),
        (59, 44, 24, 1, True),
        (64, 42, 26, -1, False),
        (68, 40, 23, 1, True),
    ]
    for rx, ry, ln, sw, thk in rear_roots:
        _paint_aerial_root_strand(cv, pal, rx, ry, ln, sw, thick=thk, glow_tip=True)

    # ------------------------------------------------------------------
    # 4) Ancient Pale Silver-Bark Banyan Trunk, Buttress Roots & Limbs (y=36..72)
    # ------------------------------------------------------------------
    # Sweeping left & right upper banyan boughs (visible beneath canopy skirt y=36..49)
    for step in range(16):
        # Left great bough from trunk (35, 49) out-up-left to (19, 39)
        lx = int(round(35 - step * 1.0))
        ly = int(round(49 - step * 0.62))
        cv.vline(lx, ly - 2, ly + 2, cr5 if step % 3 != 0 else wh4)
        cv.put(lx, ly - 3, ib1)
        cv.put(lx, ly + 2, ib2)
        cv.put(lx, ly + 3, ib0)
        # Right great bough from trunk (45, 49) out-up-right to (61, 39)
        rx = int(round(45 + step * 1.0))
        ry = int(round(49 - step * 0.62))
        cv.vline(rx, ry - 2, ry + 2, cr3 if step < 8 else ib5)
        cv.put(rx, ry - 3, ib1)
        cv.put(rx, ry + 2, ib1)
        cv.put(rx, ry + 3, ib0)

    # Massive waisted & buttressed pale silver-bark central trunk (y=42..71)
    for y in range(42, 72):
        t = (y - 42) / 29.0
        # Waist around y=53, flaring strongly at crown (y=42) and buttress roots (y=71)
        flare = 4.5 * ((t - 0.38) ** 2) * 3.4
        half_w = int(round(6.2 + flare))
        x0 = 40 - half_w
        x1 = 40 + half_w
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            furrow = ((x + (y // 3)) % 4 == 0)
            if x == x0:
                cv.put(x, y, ib1)
            elif x == x1:
                cv.put(x, y, ib0)
            elif rel < 0.24:
                cv.put(x, y, wh5 if not furrow else cr4)
            elif rel < 0.52:
                cv.put(x, y, cr5 if not furrow else cr2)
            elif rel < 0.78:
                cv.put(x, y, cr3 if not furrow else ib3)
            else:
                cv.put(x, y, ib4 if not furrow else ib1)

    # Buttress root claws gripping the floating turf mound + organic teardrop sap hollow
    for b_idx, path in enumerate([
        [(31, 65), (29, 67), (26, 69), (23, 70), (21, 71)],
        [(36, 66), (35, 68), (33, 70), (32, 72)],
        [(44, 66), (45, 68), (47, 70), (48, 72)],
        [(49, 65), (51, 67), (54, 69), (57, 70), (59, 71)],
    ]):
        lit_r, shd_r = (cr5, cr2) if b_idx < 2 else (cr3, ib2)
        for px, py in path:
            cv.row_span(px - 1, py, [ib1, lit_r, shd_r, ib0])
            cv.put(px, py + 1, shd_r)

    # Organic Almond/Teardrop Glowing Aether-Sap Knot inside trunk (x=38..42, y=53..60)
    cv.plot_many([
        (40, 53, ib1), (39, 54, ib0), (40, 54, gl4), (41, 54, ib0),
        (38, 55, cr5), (39, 55, ib0), (40, 55, gl6), (41, 55, gl3), (42, 55, ib0),
        (38, 56, wh4), (39, 56, gl4), (40, 56, wh6), (41, 56, gl5), (42, 56, ib0),
        (38, 57, cr4), (39, 57, gl3), (40, 57, gl6), (41, 57, tl4), (42, 57, ib1),
        (39, 58, ib0), (40, 58, gl5), (41, 58, ib0), (40, 59, ib1),
        (33, 69, fo4), (34, 69, fo5), (34, 70, lw3), (42, 69, fo3), (43, 69, fo4),
        (26, 70, mo4), (27, 70, fo4), (52, 70, mo2), (53, 70, fo2),
    ])

    # ------------------------------------------------------------------
    # 5) Lush Emerald & Celeste-Teal Multi-Cluster Canopy (y=2..48, x=3..76)
    # ------------------------------------------------------------------
    deep_tones = [fo0, fo1, fo2, fo3, fo4, fo5]
    celeste_tones = [fo0, fo2, fo3, fo4, fo5, fo6]
    crown_tones = [fo1, fo2, fo4, fo5, tl5, fo6]

    # Lower/Rear Shaded Canopy Boughs (5 wide spreading banyan lobes)
    lower_boughs = [
        (16.0, 34.0, 12.5, 9.5, 101),
        (63.0, 34.0, 12.5, 9.5, 107),
        (28.0, 37.5, 13.5, 9.0, 113),
        (51.5, 37.5, 13.5, 9.0, 127),
        (40.0, 39.0, 14.0, 8.5, 131),
    ]
    for cx, cy, rx, ry, sd in lower_boughs:
        sculpt_leaf_cluster(
            cv, cx, cy, rx, ry, deep_tones,
            seed=sd, nw_outline=fo1, se_outline=fo0, crevice_lip=True,
        )

    # Mid-Tier Sunlit Celeste-Emerald Boughs (4 distinct overlapping lobes)
    mid_boughs = [
        (18.5, 22.5, 13.5, 10.0, 211),
        (60.5, 23.0, 13.5, 10.0, 223),
        (32.5, 25.5, 14.5, 10.5, 229),
        (48.5, 26.0, 14.0, 10.5, 239),
    ]
    for cx, cy, rx, ry, sd in mid_boughs:
        sculpt_leaf_cluster(
            cv, cx, cy, rx, ry, celeste_tones,
            seed=sd, nw_outline=fo2, se_outline=fo0, crevice_lip=True,
        )

    # Upper Crown Sunlit Celeste Boughs (3 majestic summit clusters)
    upper_boughs = [
        (28.5, 13.5, 13.0, 9.5, 307),
        (50.5, 14.5, 12.5, 9.5, 313),
        (39.5, 11.5, 14.0, 9.5, 331),
    ]
    for cx, cy, rx, ry, sd in upper_boughs:
        sculpt_leaf_cluster(
            cv, cx, cy, rx, ry, crown_tones,
            seed=sd, nw_outline=fo2, se_outline=fo0, crevice_lip=True,
        )

    seal_canopy_pinholes(cv, 47, fo0)

    # Hand-stamped crisp leaf-blade tuft highlights & inter-bough shadow pockets
    _paint_banyan_leaf_tufts(
        cv,
        [
            (34, 5, "nw"), (39, 6, "nw"), (23, 9, "nw"), (27, 11, "nw"),
            (46, 9, "ne"), (52, 11, "ne"), (12, 17, "nw"), (17, 19, "nw"),
            (29, 20, "nw"), (36, 22, "mid"), (45, 21, "mid"), (57, 18, "ne"),
            (9, 30, "nw"), (23, 33, "mid"), (37, 34, "mid"), (51, 33, "mid"),
            (63, 30, "ne"), (26, 29, "pocket"), (41, 29, "pocket"), (53, 29, "pocket"),
            (33, 18, "pocket"), (45, 18, "pocket"),
        ],
        crown_tones,
    )

    # Foreground short aerial root tendrils & glowing cyan motes drifting around canopy
    for rx, ry, ln, sw in [(25, 45, 12, -1), (55, 45, 13, 1), (7, 39, 14, -1), (72, 39, 13, 1)]:
        _paint_aerial_root_strand(cv, pal, rx, ry, ln, sw, thick=False, glow_tip=True)

    # Luminous cyan & pearl aether motes (2x2 / cross glints) floating around boughs & roots
    motes = [
        (8, 22, True), (15, 56, False), (23, 62, True), (66, 15, True),
        (73, 28, False), (62, 58, True), (50, 10, False), (20, 8, False),
        (30, 56, False), (51, 54, True),
    ]
    for mx, my, has_halo in motes:
        cv.put(mx, my, wh6)
        if has_halo:
            cv.plot_many([
                (mx - 1, my, gl5), (mx + 1, my, gl5),
                (mx, my - 1, tl5), (mx, my + 1, gl4),
            ])
        else:
            cv.put(mx + 1, my, gl6)
            cv.put(mx, my + 1, tl4)

    return cv


# ==============================================================================
# Sprite 2: si-f18-tree-celeste-cypress.png (3x5 tiles = 48x80px, prop)
# ==============================================================================


def _paint_silver_blossom_cluster(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: int,
    cy: int,
    radius: int,
    seed: int,
) -> None:
    """Sculpt a crisp clustered silver-and-celeste sky-blossom tuft (zero smooth ovals!)."""
    cw0, cw2, cw3, cw4, cw5 = (
        pal.c("coolwhite", 0),
        pal.c("coolwhite", 2),
        pal.c("coolwhite", 3),
        pal.c("coolwhite", 4),
        pal.c("coolwhite", 5),
    )
    wh5, wh6 = pal.c("white", 5), pal.c("white", 6)
    gl4, gl5, gl6 = pal.c("glass", 4), pal.c("glass", 5), pal.c("glass", 6)
    yl5 = pal.c("yellow", 5)

    pts: set[tuple[int, int]] = set()
    for dy in range(-radius - 1, radius + 2):
        for dx in range(-radius - 2, radius + 3):
            nx = dx / (radius + 0.8)
            ny = dy / (radius + 0.2)
            ang = math.atan2(ny, nx)
            pet = 0.22 * math.cos(5.0 * ang + seed * 0.4)
            if nx * nx + ny * ny <= (1.0 + pet) ** 2:
                pts.add((cx + dx, cy + dy))

    for px, py in sorted(pts, key=lambda p: (p[1], p[0])):
        is_edge = any((px + ox, py + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        rx_d = px - cx
        ry_d = py - cy
        if is_edge:
            cv.put(px, py, cw3 if (rx_d + ry_d < 0) else cw0)
        elif rx_d + ry_d <= -1:
            cv.put(px, py, wh6 if (px + py + seed) % 2 == 0 else cw5)
        elif rx_d + ry_d <= 1:
            cv.put(px, py, gl6 if (px + seed) % 3 == 0 else wh5)
        else:
            cv.put(px, py, cw2 if (px + py) % 2 == 0 else gl4)

    # Golden/celeste blossom stamen heart
    cv.put(cx, cy, yl5 if seed % 2 == 0 else gl5)
    cv.put(cx - 1, cy - 1, wh6)


def build_celeste_cypress(pal: PaletteBank) -> PixelCanvas:
    """
    2. `si-f18-tree-celeste-cypress.png` (3x5 tiles = 48x80px, prop)
    Tall Wind-Sculpted Sky Cypress & Silver-Blossom Tree on mossy stone root mound.
    """
    cv = PixelCanvas(48, 80, pal)

    st0, st1, st2, st3, st4, st5, st6 = [pal.c("stone", i) for i in range(7)]
    co2, co3, co4, co5 = [pal.c("concrete", i) for i in range(2, 6)]
    cd0, cd1, cd2, cd3, cd4, cd5, cd6 = [pal.c("cedar", i) for i in range(7)]
    cr3, cr4, cr5, cr6 = [pal.c("cream", i) for i in range(3, 7)]
    fo0, fo1, fo2, fo3, fo4, fo5, fo6 = [pal.c("foliage", i) for i in range(7)]
    mo1, mo2, mo3, mo4, mo5 = [pal.c("moss", i) for i in range(1, 6)]
    tl2, tl3, tl4, tl5 = [pal.c("teal", i) for i in range(2, 6)]
    gl4, gl5, gl6 = pal.c("glass", 4), pal.c("glass", 5), pal.c("glass", 6)
    wh5, wh6 = pal.c("white", 5), pal.c("white", 6)
    cw3, cw4, cw5 = pal.c("coolwhite", 3), pal.c("coolwhite", 4), pal.c("coolwhite", 5)

    # ------------------------------------------------------------------
    # 1) 2-Step Scalloped Ground Shadow (y=70..78, x=5..43)
    # ------------------------------------------------------------------
    cv.paint_shadow_2step(24.5, 74.0, 18.0, 3.6, scallop_seed=9)

    # ------------------------------------------------------------------
    # 2) 3/4 Tiered Mossy Sky-Limestone Root Mound (y=61..75, x=7..41)
    # ------------------------------------------------------------------
    # Left stone boulder block (x=8..21, y=64..74)
    cv.fill_polygon([(9, 66), (20, 65), (21, 73), (14, 75), (8, 72)], st2)
    cv.fill_polygon([(10, 65), (20, 65), (19, 69), (10, 69)], st5)  # 3/4 top stone plane
    cv.fill_polygon([(9, 69), (19, 69), (18, 74), (10, 73)], st3)   # Front face

    # Right stepped limestone slab (x=25..40, y=65..74)
    cv.fill_polygon([(25, 66), (38, 66), (40, 72), (33, 75), (25, 74)], st1)
    cv.fill_polygon([(26, 66), (37, 66), (38, 69), (26, 69)], st4)  # 3/4 top ledge
    cv.fill_polygon([(26, 69), (38, 69), (36, 74), (26, 74)], st2)

    # Central elevated root-collar stone & moss cushion (x=15..32, y=61..74)
    cv.fill_polygon([(16, 62), (31, 62), (33, 71), (24, 75), (15, 72)], st2)
    cv.fill_polygon([(17, 62), (30, 62), (30, 66), (17, 66)], co5)
    cv.fill_polygon([(16, 66), (31, 66), (29, 73), (18, 73)], st3)

    # Stone contour & mortar crevices on root mound
    for y in range(62, 76):
        for x in range(7, 42):
            if cv.is_opaque(x, y) and y <= 74:
                if any(not cv.is_opaque(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1))):
                    cv.put(x, y, st0 if x > 24 else st1)
    cv.line(18, 69, 25, 70, st1)
    cv.line(28, 69, 35, 70, st0)
    cv.hline(11, 18, 66, st6)
    cv.hline(18, 29, 63, wh5)

    # Lush emerald & sage moss cushions draped across the limestone ledges
    moss_patches = [
        (11, 65, [mo4, fo5, fo4, mo3]),
        (12, 66, [fo4, fo3, mo2]),
        (17, 62, [mo5, fo5, fo4, mo4, fo3]),
        (18, 63, [fo4, fo3, fo2, mo2]),
        (29, 65, [mo4, fo4, fo3, mo3, fo2]),
        (30, 66, [fo3, fo2, mo1, fo1]),
        (21, 72, [mo4, fo4, fo3, mo2]),
    ]
    for mx, my, cols in moss_patches:
        cv.row_span(mx, my, cols)

    # Small glowing cyan rune-pebble & fallen silver petals on the mossy mound
    cv.plot_many([
        (14, 71, gl6), (15, 71, tl4), (33, 72, wh6), (34, 72, cw4),
        (11, 74, cw5), (37, 74, wh5), (27, 75, cw3),
    ])

    # ------------------------------------------------------------------
    # 3) Wind-Sculpted Pale Silver-Cedar Trunk & Blossom Side Bough (y=38..67)
    # ------------------------------------------------------------------
    # Continuous exposed silver-cedar root flares clasping the upper mossy ledge (y=60..67)
    cv.line(20, 60, 15, 65, cd5)
    cv.line(19, 60, 14, 65, cd1)
    cv.line(22, 61, 21, 66, cr5)
    cv.line(23, 61, 22, 66, cd2)
    cv.line(25, 60, 30, 65, cd4)
    cv.line(26, 60, 31, 65, cd0)

    # Graceful S-curved main trunk with vertical wind-twisted bark furrows (NO checkerboard!)
    for y in range(42, 63):
        t = (y - 42) / 20.0
        cx_t = 21.5 + math.sin(t * 2.6) * 1.5 + t * 1.1
        hw = 2.1 + t * 1.3
        x0 = int(round(cx_t - hw))
        x1 = int(round(cx_t + hw))
        for x in range(x0, x1 + 1):
            furrow = ((x + (y // 3)) % 3 == 0)
            if x == x0 or x == x1:
                cv.put(x, y, cd0)
            elif x <= x0 + 1:
                cv.put(x, y, cr6 if not furrow else cr4)
            elif x < x1 - 1:
                cv.put(x, y, cd5 if not furrow else cd3)
            else:
                cv.put(x, y, cd2 if not furrow else cd1)

    # Sweeping right wind-sculpted silver-blossom branch (from (23, 52) out-right to (40, 41))
    for step in range(18):
        bx = int(round(23 + step * 0.95))
        by = int(round(52 - step * 0.62 + math.sin(step * 0.35) * 1.1))
        cv.put(bx, by - 1, cd0)
        cv.put(bx, by, cr5 if step < 10 else cd5)
        cv.put(bx, by + 1, cd2)
        if step < 11:
            cv.put(bx, by + 2, cd0)

    # ------------------------------------------------------------------
    # 4) Tall Tapered Wind-Sculpted Sky Cypress Spire (9 Ascending Flame Boughs, y=2..52)
    # ------------------------------------------------------------------
    cypress_deep = [fo0, fo1, fo2, fo3, mo4, fo5]
    cypress_mid = [fo0, fo2, fo3, tl3, fo5, fo6]
    cypress_crown = [fo1, fo2, tl3, fo5, tl5, fo6]

    # Stacked wind-curved cypress tiers tapering to a rightward-flicking wind-swept spire tip!
    spire_tiers = [
        (17.5, 44.0, 9.0, 6.8, cypress_deep, 401),
        (25.5, 45.0, 9.5, 6.8, cypress_deep, 409),
        (21.0, 37.5, 10.5, 7.2, cypress_mid, 419),
        (17.5, 30.5, 8.8, 6.8, cypress_mid, 431),
        (24.5, 31.0, 9.2, 6.8, cypress_deep, 439),
        (21.0, 23.5, 9.2, 6.8, cypress_mid, 449),
        (22.0, 16.5, 7.8, 6.2, cypress_crown, 461),
        (23.5, 10.5, 5.8, 5.2, cypress_crown, 479),
        (25.5, 5.8, 3.8, 3.8, cypress_crown, 491),
    ]
    for cx, cy, rx, ry, t_pal, sd in spire_tiers:
        sculpt_leaf_cluster(
            cv, cx, cy, rx, ry, t_pal,
            seed=sd, nw_outline=fo2, se_outline=fo0, crevice_lip=True,
        )

    seal_canopy_pinholes(cv, 50, fo0)

    # Crisp wind-swept apex flame tip curving rightward at y=2..6 (wind-sculpted signature!)
    cv.plot_many([
        (26, 2, fo2), (27, 2, fo6), (28, 2, tl5),
        (25, 3, fo5), (26, 3, fo6), (27, 3, tl5), (28, 3, fo3),
        (24, 4, fo6), (25, 4, fo5), (26, 4, fo4), (27, 4, fo2),
        (23, 5, fo5), (24, 5, fo4),
    ])

    # Upward-flicking cypress scale-needle tufts across sunlit NW spire flank
    needle_tufts = [
        (19, 8), (16, 14), (21, 15), (14, 21), (19, 22), (24, 23),
        (12, 29), (17, 29), (22, 31), (13, 36), (19, 37), (25, 39), (14, 43),
    ]
    for nx, ny in needle_tufts:
        if cv.is_opaque(nx, ny):
            cv.put(nx, ny, fo6)
        if cv.is_opaque(nx, ny + 1):
            cv.put(nx, ny + 1, fo5)
        if cv.is_opaque(nx + 1, ny + 1):
            cv.put(nx + 1, ny + 1, tl4)
        if cv.is_opaque(nx + 1, ny + 2):
            cv.put(nx + 1, ny + 2, fo2)

    # ------------------------------------------------------------------
    # 5) Luminous Silver-Blossom Boughs & Wind-Borne Petals
    # ------------------------------------------------------------------
    # Right side blossom bough clusters (x=31..44, y=35..45) + spiral blossom garland on spire
    blossom_nodes = [
        (36, 39, 4, 11),
        (41, 37, 3, 17),
        (32, 42, 3, 23),
        (27, 35, 3, 29),
        (18, 26, 3, 37),
        (24, 19, 2, 41),
        (21, 12, 2, 47),
    ]
    for bx, by, rad, sd in blossom_nodes:
        _paint_silver_blossom_cluster(cv, pal, bx, by, rad, sd)

    # Drifting wind-swept silver blossoms & cyan motes to the right (wind direction NW -> E)
    cv.plot_many([
        (33, 9, wh6), (34, 9, gl5),
        (37, 15, wh6), (38, 15, cw4),
        (41, 22, gl6), (42, 22, tl4),
        (44, 30, wh6), (45, 31, cw4),
        (44, 45, wh5), (40, 50, gl6), (41, 50, tl4),
        (9, 52, gl5), (10, 52, wh6),
    ])

    return cv


# ==============================================================================
# Sprite 3: si-f18-prop-aether-crystal-cluster.png (4x4 tiles = 64x64px, prop)
# ==============================================================================


def _paint_hex_crystal_prism(
    cv: PixelCanvas,
    pal: PaletteBank,
    *,
    tip: tuple[float, float],
    sh_l: tuple[float, float],
    sh_ml: tuple[float, float],
    sh_mr: tuple[float, float],
    sh_r: tuple[float, float],
    b_l: tuple[float, float],
    b_ml: tuple[float, float],
    b_mr: tuple[float, float],
    b_r: tuple[float, float],
    palette_variant: str = "cyan",
) -> None:
    """
    Render a true 3/4 hexagonal faceted crystal spire with:
    - 3 distinct pyramidal crown facets (NW sunlit, center-top celeste, SE shadow)
    - 3 vertical prism shaft facets (left ice-lit, center cyan-veined, right deep sapphire)
    - Crisp `white[6]` internal arris ridges & diagonal refraction bands (zero blur!).
    """
    gl0, gl1, gl2, gl3, gl4, gl5, gl6 = [pal.c("glass", i) for i in range(7)]
    bl1, bl2, bl3, bl4, bl5 = [pal.c("blue", i) for i in range(1, 6)]
    tl3, tl4, tl5 = pal.c("teal", 3), pal.c("teal", 4), pal.c("teal", 5)
    wh5, wh6 = pal.c("white", 5), pal.c("white", 6)

    if palette_variant == "teal":
        f_crown_l, f_crown_m, f_crown_r = tl5, tl4, tl3
        f_body_l, f_body_m, f_body_r = gl6, tl3, gl2
        c_out_nw, c_out_se = gl1, gl0
    else:
        f_crown_l, f_crown_m, f_crown_r = wh5, gl6, gl4
        f_body_l, f_body_m, f_body_r = gl6, gl4, bl2
        c_out_nw, c_out_se = gl1, gl0

    # Fill 3 shaft facets
    shaft_l = cv.fill_polygon([sh_l, sh_ml, b_ml, b_l], f_body_l)
    shaft_m = cv.fill_polygon([sh_ml, sh_mr, b_mr, b_ml], f_body_m)
    shaft_r = cv.fill_polygon([sh_mr, sh_r, b_r, b_mr], f_body_r)

    # Fill 3 pyramidal crown facets (visible 3/4 top crystal termination!)
    crown_l = cv.fill_polygon([tip, sh_ml, sh_l], f_crown_l)
    crown_m = cv.fill_polygon([tip, sh_mr, sh_ml], f_crown_m)
    crown_r = cv.fill_polygon([tip, sh_r, sh_mr], f_crown_r)

    all_px = shaft_l | shaft_m | shaft_r | crown_l | crown_m | crown_r

    # Internal diagonal refraction chevrons & vertical core glow before outlining
    y_top = int(round(tip[1]))
    y_bot = int(round(max(b_l[1], b_ml[1], b_mr[1], b_r[1])))
    span_y = max(1, y_bot - y_top)
    for px, py in all_px:
        ry_norm = (py - y_top) / span_y
        band = (px + py * 2) % 11
        if (px, py) in shaft_l:
            if band in (0, 1) and ry_norm < 0.75:
                cv.put(px, py, wh6)
            elif ry_norm > 0.78:
                cv.put(px, py, gl5)
        elif (px, py) in shaft_m:
            if band == 3 and ry_norm < 0.70:
                cv.put(px, py, gl6)
            elif ry_norm > 0.80:
                cv.put(px, py, gl3)
            elif (px + py) % 7 == 0:
                cv.put(px, py, tl4 if palette_variant == "teal" else gl5)
        elif (px, py) in shaft_r:
            if band == 5 and ry_norm < 0.65:
                cv.put(px, py, bl4)
            elif ry_norm > 0.76:
                cv.put(px, py, bl1)
            elif (px + py) % 5 == 0:
                cv.put(px, py, gl2)

    # Crisp specular internal arris lines separating the 3 facets!
    cv.line(int(round(tip[0])), int(round(tip[1])), int(round(sh_ml[0])), int(round(sh_ml[1])), wh6)
    cv.line(int(round(sh_ml[0])), int(round(sh_ml[1])), int(round(b_ml[0])), int(round(b_ml[1])), wh6)
    cv.line(int(round(sh_l[0])), int(round(sh_l[1])), int(round(sh_ml[0])), int(round(sh_ml[1])), wh6)
    cv.line(int(round(sh_ml[0])), int(round(sh_ml[1])), int(round(sh_mr[0])), int(round(sh_mr[1])), gl6)
    cv.line(int(round(tip[0])), int(round(tip[1])), int(round(sh_mr[0])), int(round(sh_mr[1])), gl5)
    cv.line(int(round(sh_mr[0])), int(round(sh_mr[1])), int(round(b_mr[0])), int(round(b_mr[1])), bl4)

    # Material-colored outer crystal contour (`glass[1]` NW, `glass[0]` SE)
    cv.line(int(round(tip[0])), int(round(tip[1])), int(round(sh_l[0])), int(round(sh_l[1])), c_out_nw)
    cv.line(int(round(sh_l[0])), int(round(sh_l[1])), int(round(b_l[0])), int(round(b_l[1])), c_out_nw)
    cv.line(int(round(tip[0])), int(round(tip[1])), int(round(sh_r[0])), int(round(sh_r[1])), c_out_se)
    cv.line(int(round(sh_r[0])), int(round(sh_r[1])), int(round(b_r[0])), int(round(b_r[1])), c_out_se)
    # Bright 1px apex glint inside tip
    cv.put(int(round(tip[0])), int(round(tip[1])) + 1, wh6)


def build_aether_crystal_cluster(pal: PaletteBank) -> PixelCanvas:
    """
    3. `si-f18-prop-aether-crystal-cluster.png` (4x4 tiles = 64x64px, prop)
    Giant Faceted Cyan Aether-Crystal Formation erupting from cracked floating limestone.
    """
    cv = PixelCanvas(64, 64, pal)

    st0, st1, st2, st3, st4, st5, st6 = [pal.c("stone", i) for i in range(7)]
    co2, co3, co4, co5, co6 = [pal.c("concrete", i) for i in range(2, 7)]
    gl0, gl1, gl2, gl3, gl4, gl5, gl6 = [pal.c("glass", i) for i in range(7)]
    tl3, tl4, tl5 = pal.c("teal", 3), pal.c("teal", 4), pal.c("teal", 5)
    mo2, mo3, mo4 = pal.c("moss", 2), pal.c("moss", 3), pal.c("moss", 4)
    wh5, wh6 = pal.c("white", 5), pal.c("white", 6)

    # ------------------------------------------------------------------
    # 1) 2-Step Ground Contact/Levitation Shadow (y=51..62)
    # ------------------------------------------------------------------
    cv.paint_shadow_2step(32.0, 56.5, 25.5, 5.0, scallop_seed=19)

    # ------------------------------------------------------------------
    # 2) Cracked Floating Limestone Crater Base (Rear Rim & Top Plane, y=38..58)
    # ------------------------------------------------------------------
    # Main polygonal limestone platform body
    cv.fill_polygon(
        [(5, 45), (14, 39), (32, 37), (50, 39), (58, 45), (56, 54), (43, 58), (20, 58), (7, 53)],
        st2,
    )
    # 3/4 Sunlit top limestone shelf plane (y=38..49)
    cv.fill_polygon([(7, 45), (15, 39), (32, 38), (49, 39), (56, 45), (48, 49), (16, 49)], st5)
    cv.fill_polygon([(8, 45), (16, 40), (31, 39), (28, 48), (14, 48)], co6)
    # Recessed glowing crater bed where crystals erupt (x=16..48, y=41..49)
    cv.fill_polygon([(16, 44), (25, 41), (39, 41), (47, 44), (43, 49), (20, 49)], gl2)
    cv.fill_polygon([(20, 44), (32, 42), (43, 44), (39, 48), (24, 48)], gl5)

    # ------------------------------------------------------------------
    # 3) Rear Emerald-Teal Secondary Crystal Prisms (Depth Layer)
    # ------------------------------------------------------------------
    # Rear-left angled celeste prism
    _paint_hex_crystal_prism(
        cv, pal,
        tip=(18, 12),
        sh_l=(14, 19), sh_ml=(17, 20), sh_mr=(21, 19), sh_r=(23, 18),
        b_l=(18, 43), b_ml=(21, 44), b_mr=(24, 43), b_r=(26, 42),
        palette_variant="teal",
    )
    # Rear-right angled celeste prism
    _paint_hex_crystal_prism(
        cv, pal,
        tip=(45, 10),
        sh_l=(40, 17), sh_ml=(43, 18), sh_mr=(47, 18), sh_r=(50, 16),
        b_l=(37, 43), b_ml=(40, 44), b_mr=(44, 43), b_r=(46, 42),
        palette_variant="teal",
    )

    # ------------------------------------------------------------------
    # 4) Main Sovereign Spire & Flanking Outward-Angled Cyan Spires
    # ------------------------------------------------------------------
    # Left dramatic outward-tilted spire (tip at (9, 20) down-right to base (15..25, 46))
    _paint_hex_crystal_prism(
        cv, pal,
        tip=(9, 20),
        sh_l=(8, 27), sh_ml=(12, 26), sh_mr=(16, 25), sh_r=(19, 25),
        b_l=(14, 46), b_ml=(18, 47), b_mr=(22, 46), b_r=(25, 45),
        palette_variant="cyan",
    )

    # Right dramatic outward-tilted spire (tip at (55, 18) down-left to base (39..51, 46))
    _paint_hex_crystal_prism(
        cv, pal,
        tip=(55, 18),
        sh_l=(45, 24), sh_ml=(48, 25), sh_mr=(52, 26), sh_r=(56, 26),
        b_l=(39, 45), b_ml=(42, 46), b_mr=(47, 47), b_r=(50, 46),
        palette_variant="cyan",
    )

    # Towering Central Sovereign Hexagonal Spire (y=2..48, x=23..40 — huge 3/4 top crown!)
    _paint_hex_crystal_prism(
        cv, pal,
        tip=(31, 2),
        sh_l=(23, 13), sh_ml=(28, 15), sh_mr=(35, 15), sh_r=(40, 12),
        b_l=(24, 47), b_ml=(29, 49), b_mr=(35, 49), b_r=(39, 47),
        palette_variant="cyan",
    )

    # Foreground left & right short stub crystals piercing the front rim
    _paint_hex_crystal_prism(
        cv, pal,
        tip=(19, 31),
        sh_l=(17, 36), sh_ml=(20, 37), sh_mr=(23, 37), sh_r=(25, 35),
        b_l=(18, 49), b_ml=(21, 50), b_mr=(24, 50), b_r=(26, 48),
        palette_variant="teal",
    )
    _paint_hex_crystal_prism(
        cv, pal,
        tip=(43, 29),
        sh_l=(38, 35), sh_ml=(41, 36), sh_mr=(44, 36), sh_r=(47, 34),
        b_l=(37, 48), b_ml=(40, 50), b_mr=(44, 50), b_r=(46, 48),
        palette_variant="cyan",
    )

    # ------------------------------------------------------------------
    # 5) Foreground Cracked Limestone Rim Jaws, Glowing Fissures & Shards (y=46..59)
    # ------------------------------------------------------------------
    # Up-tilted jagged limestone teeth gripping the base of the erupting crystals!
    cv.fill_polygon([(6, 46), (16, 45), (21, 49), (19, 57), (8, 54)], st4)
    cv.fill_polygon([(20, 49), (28, 47), (32, 50), (31, 58), (20, 58)], st3)
    cv.fill_polygon([(32, 50), (38, 47), (45, 49), (44, 58), (32, 58)], st2)
    cv.fill_polygon([(45, 49), (51, 45), (58, 46), (56, 54), (44, 57)], st1)

    # Crisp 3/4 top bevel highlights along each upturned limestone jaw tooth
    cv.line(7, 46, 16, 45, st6)
    cv.line(16, 45, 20, 48, co5)
    cv.line(21, 49, 28, 47, st6)
    cv.line(28, 47, 32, 50, st4)
    cv.line(33, 50, 38, 47, st5)
    cv.line(45, 49, 51, 45, st4)

    # Outer limestone contour on front/sides
    cv.line(5, 45, 7, 54, st0)
    cv.line(7, 54, 20, 58, st0)
    cv.line(20, 58, 43, 58, st0)
    cv.line(43, 58, 56, 54, st0)
    cv.line(56, 54, 58, 45, st0)

    # Glowing Cyan Aether Fissure Cracks splitting the front limestone cliff!
    fissures = [
        [(20, 49), (19, 50), (19, 51), (18, 52), (18, 53), (19, 54), (19, 55), (18, 56)],
        [(32, 49), (32, 50), (31, 51), (31, 52), (32, 53), (32, 54), (33, 55), (33, 56)],
        [(44, 49), (45, 50), (45, 51), (44, 52), (44, 53), (45, 54), (45, 55), (44, 56)],
    ]
    for fpath in fissures:
        for idx, (fx, fy) in enumerate(fpath):
            cv.put(fx, fy, wh6 if idx < 2 else (gl6 if idx < 5 else tl5))
            cv.put(fx - 1, fy, gl4 if idx < 4 else st1)
            cv.put(fx + 1, fy, gl3 if idx < 3 else st0)

    # Sage moss tufts on limestone & scattered detached cyan crystal shards on ground
    cv.row_span(9, 47, [mo4, mo3, mo2])
    cv.row_span(49, 47, [mo3, mo2, st2])
    # Detached ground crystal shards at left (7..11, 56..59) & right (51..56, 55..59)
    cv.plot_many([
        (8, 56, gl0), (9, 55, wh6), (10, 56, gl5), (8, 57, gl6), (9, 57, gl4), (10, 57, gl1),
        (52, 56, gl1), (53, 55, wh6), (54, 56, gl5), (53, 57, gl6), (54, 57, gl3), (55, 57, gl0),
    ])

    # Sparkling star-glints & floating cyan aether motes around crystal tips
    for sx, sy in [(21, 6), (42, 6), (11, 14), (53, 12), (7, 33), (57, 32)]:
        cv.put(sx, sy, wh6)
        cv.plot_many([(sx - 1, sy, gl5), (sx + 1, sy, gl5), (sx, sy - 1, tl5), (sx, sy + 1, gl4)])

    return cv


# ==============================================================================
# Sprite 4: si-f18-prop-floating-boulder-shrine.png (3x4 tiles = 48x64px, prop)
# ==============================================================================


def _paint_iron_chain(
    cv: PixelCanvas,
    pal: PaletteBank,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
) -> None:
    """Draw a crisp link-by-link wrought-iron anchor chain (`steel[0..5]`)."""
    s0, s1, s3, s5 = pal.c("steel", 0), pal.c("steel", 1), pal.c("steel", 3), pal.c("steel", 5)
    steps = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(steps + 1):
        t = i / max(1, steps)
        px = int(round(x0 + (x1 - x0) * t))
        py = int(round(y0 + (y1 - y0) * t))
        if i % 3 == 0:
            # Open link eye with bright iron top glint
            cv.put(px - 1, py, s1)
            cv.put(px, py, s5)
            cv.put(px + 1, py, s0)
        elif i % 3 == 1:
            cv.put(px, py, s3)
            cv.put(px + 1, py, s0)
        else:
            cv.put(px, py, s1)


def build_floating_boulder_shrine(pal: PaletteBank) -> PixelCanvas:
    """
    4. `si-f18-prop-floating-boulder-shrine.png` (3x4 tiles = 48x64px, prop)
    Levitating Chained Anchor-Stone & Miniature Wind-Shrine hovering over a stone rune ring.
    """
    cv = PixelCanvas(48, 64, pal)

    st0, st1, st2, st3, st4, st5, st6 = [pal.c("stone", i) for i in range(7)]
    co2, co3, co4, co5 = [pal.c("concrete", i) for i in range(2, 6)]
    wh1, wh2, wh3, wh4, wh5, wh6 = [pal.c("white", i) for i in range(1, 7)]
    cw2, cw3, cw4, cw5 = [pal.c("coolwhite", i) for i in range(2, 6)]
    kw0, kw1, kw2, kw3, kw4, kw5, kw6, kw7 = [pal.c("kawara", i) for i in range(8)]
    yl1, yl2, yl3, yl4, yl5 = [pal.c("yellow", i) for i in range(1, 6)]
    or3, or4, or5 = pal.c("orange", 3), pal.c("orange", 4), pal.c("orange", 5)
    gl1, gl2, gl3, gl4, gl5, gl6 = [pal.c("glass", i) for i in range(1, 7)]
    bl1, bl2, bl3, bl4 = [pal.c("blue", i) for i in range(1, 5)]
    tl4, tl5 = pal.c("teal", 4), pal.c("teal", 5)
    fo1, fo2, fo3, fo4, fo5 = [pal.c("foliage", i) for i in range(1, 6)]
    mo3, mo4 = pal.c("moss", 3), pal.c("moss", 4)
    sl0, sl2, sl4, sl5 = pal.c("steel", 0), pal.c("steel", 2), pal.c("steel", 4), pal.c("steel", 5)

    # ------------------------------------------------------------------
    # 1) Ground Contact Shadow & 3/4 Carved Stone Rune Ring (y=46..62, x=3..44)
    # ------------------------------------------------------------------
    cv.paint_shadow_2step(24.0, 54.5, 20.5, 7.2, scallop_seed=5)

    # 3/4 Elliptical Stone Rune Ring around (cx=24.0, cy=53.0, rx_out=19.0, ry_out=7.0)
    cx_r, cy_r = 24.0, 53.0
    for y in range(45, 62):
        for x in range(3, 45):
            nx = (x - cx_r) / 19.0
            ny = (y - cy_r) / 7.0
            d2 = nx * nx + ny * ny
            # Front stone skirt thickness (2px vertical bevel below outer ellipse)
            ny_up = (y - 2 - cy_r) / 7.0
            d2_skirt = nx * nx + ny_up * ny_up

            if d2 <= 0.30:
                # Central glowing aether vortex basin inside rune ring!
                ring_v = math.sqrt(d2 / 0.30)
                if ring_v < 0.38:
                    cv.put(x, y, wh6 if (x + y) % 2 == 0 else gl6)
                elif ring_v < 0.72:
                    cv.put(x, y, gl4 if (x + y) % 2 == 0 else bl4)
                else:
                    cv.put(x, y, bl1 if y < cy_r else bl2)
            elif d2 <= 0.38:
                # Inner ring stone wall bevel
                cv.put(x, y, st1 if y < cy_r else st4)
            elif d2 <= 0.92:
                # 3/4 Flat carved limestone top face with radial ashlar joints
                ang = math.atan2(ny, nx)
                joint = abs(math.sin(ang * 6.0)) < 0.11
                if joint:
                    cv.put(x, y, st2)
                elif x + y < 76:
                    cv.put(x, y, st6 if d2 < 0.62 else st5)
                else:
                    cv.put(x, y, st4 if d2 < 0.65 else st3)
            elif d2 <= 1.04:
                cv.put(x, y, st1 if x < 24 else st0)
            elif y > cy_r and d2_skirt <= 1.02:
                # Front 3/4 vertical stone curb face
                cv.put(x, y, st0 if y >= cy_r + 6 else (st3 if x < 22 else st1))

    # 8 Inlaid Glowing Cyan Rune Glyphs around the stone ring top surface
    for k in range(8):
        ang = k * (math.pi / 4.0) + 0.38
        gx = int(round(cx_r + math.cos(ang) * 14.2))
        gy = int(round(cy_r + math.sin(ang) * 5.1))
        cv.put(gx, gy, wh6 if k % 2 == 0 else gl6)
        cv.put(gx + (1 if k < 4 else -1), gy, tl5)

    # Iron anchor staples bolted into left, right & front-south rune blocks
    for ax, ay in [(7, 52), (40, 52), (24, 58)]:
        cv.fill_rect(ax - 1, ay - 1, ax + 1, ay + 1, sl0)
        cv.put(ax, ay - 1, sl5)
        cv.put(ax - 1, ay, sl4)
        cv.put(ax + 1, ay, sl2)

    # Rear updraft cyan energy filaments rising through the air gap (y=41..51)
    for ux, uy0, uy1 in [(20, 42, 50), (24, 43, 52), (28, 42, 50)]:
        for uy in range(uy0, uy1 + 1, 2):
            cv.put(ux, uy, gl6 if uy % 4 == 0 else tl4)

    # ------------------------------------------------------------------
    # 2) Levitating Faceted Anchor-Stone Boulder (Hovering at y=24..43, x=9..38!)
    #    Clear 5-8px open levitation gap above rune ring center (y=44..49)!
    # ------------------------------------------------------------------
    # Inverted faceted limestone boulder cone
    cv.fill_polygon([(10, 27), (37, 27), (35, 35), (29, 41), (24, 43), (18, 40), (12, 34)], st2)
    cv.fill_polygon([(11, 27), (24, 28), (23, 42), (18, 40), (12, 34)], st4)   # Sunlit NW crag
    cv.fill_polygon([(12, 28), (19, 28), (18, 38), (13, 33)], co5)              # High NW facet
    cv.fill_polygon([(24, 28), (36, 27), (34, 35), (29, 41), (24, 42)], st1)   # Shadowed SE crag

    # Boulder outer contour + faceted crag ridges
    for y in range(27, 44):
        for x in range(9, 39):
            if cv.is_opaque(x, y) and y >= 28:
                if any(not cv.is_opaque(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, 1))):
                    cv.put(x, y, st0 if x >= 24 else st1)
    cv.line(23, 29, 24, 42, st5)
    cv.line(29, 29, 28, 39, st2)

    # Carved Glowing Cyan Seal-Band & Central Diamond Rune around floating boulder equator (y=32..35)
    for x in range(13, 35):
        ry_seal = 33 + (1 if 18 <= x <= 29 else 0)
        cv.put(x, ry_seal - 1, st1)
        cv.put(x, ry_seal, gl6 if x % 2 == 0 else tl5)
        cv.put(x, ry_seal + 1, gl3)
    # Glowing diamond seal core on front of boulder (x=22..26, y=32..36)
    cv.plot_many([
        (24, 32, wh6), (23, 33, gl6), (24, 33, wh6), (25, 33, gl6),
        (22, 34, tl5), (23, 34, wh6), (24, 34, wh6), (25, 34, gl6), (26, 34, gl4),
        (23, 35, gl5), (24, 35, gl6), (25, 35, gl4), (24, 36, tl4),
    ])

    # 3/4 Lush Emerald Moss & Marble Plateau Top of the Floating Boulder (y=23..29, x=10..37)
    for y in range(23, 29):
        hw = int(round(13.5 * math.sqrt(max(0.0, 1.0 - ((y - 26.0) / 3.2) ** 2))))
        for x in range(24 - hw, 24 + hw + 1):
            if y == 23 or x == 24 - hw:
                cv.put(x, y, fo1)
            elif x == 24 + hw:
                cv.put(x, y, st0)
            elif y <= 26:
                cv.put(x, y, fo5 if (x + y) % 3 == 0 else (fo4 if x < 26 else fo3))
            else:
                cv.put(x, y, mo4 if (x % 2 == 0 and x < 24) else (fo3 if x < 28 else fo1))

    # ------------------------------------------------------------------
    # 3) Taut Iron Anchor-Chains Tethering Hovering Boulder to Rune Ring
    # ------------------------------------------------------------------
    # Left & right iron collars bolted onto boulder shoulders + taut diagonal chains
    _paint_iron_chain(cv, pal, 12, 33, 7, 51)
    _paint_iron_chain(cv, pal, 35, 33, 40, 51)
    # Front-center vertical/angled anchor chain from boulder nose (24, 41) to front staple (24, 57)
    _paint_iron_chain(cv, pal, 24, 42, 24, 57)

    # Iron shackles on the boulder flanks
    for sx, sy in [(12, 33), (35, 33), (24, 41)]:
        cv.fill_rect(sx - 1, sy - 1, sx + 1, sy + 1, sl0)
        cv.put(sx, sy, sl5)

    # ------------------------------------------------------------------
    # 4) Miniature Celestial Wind-Shrine Seated Atop Floating Boulder (y=2..26, x=11..36)
    # ------------------------------------------------------------------
    # 2-Step Carved White Marble Plinth & Stairs (x=14..33, y=21..26) with crisp marble contour
    cv.fill_rect(14, 23, 33, 26, cw2)
    cv.hline(15, 32, 23, wh6)
    cv.hline(15, 32, 24, wh4)
    cv.vline(14, 23, 26, cw2)
    cv.vline(33, 23, 26, st1)
    cv.hline(14, 33, 26, st1)
    cv.fill_rect(16, 21, 31, 23, wh5)
    cv.hline(16, 31, 21, cw2)
    cv.hline(17, 30, 22, wh6)
    cv.vline(16, 21, 23, cw2)
    cv.vline(31, 21, 23, st2)
    # Tiny 3-step front sanctuary stair at x=21..26, y=22..26
    for sy_step in (22, 24, 26):
        cv.hline(21, 26, sy_step, wh6 if sy_step < 26 else wh4)
        cv.put(20, sy_step, yl3)
        cv.put(27, sy_step, yl2)

    # Sanctuary Chamber Walls, Corner Marble Pillars & Glowing Spirit Lantern (x=17..30, y=14..21)
    cv.fill_rect(17, 14, 30, 21, wh2)
    cv.fill_rect(18, 14, 29, 20, wh4)
    # Corner fluted pillars with crisp outer vertical marble contours
    cv.vline(17, 14, 21, cw2)
    cv.vline(18, 14, 21, wh6)
    cv.vline(29, 14, 21, wh3)
    cv.vline(30, 14, 21, st1)
    # Gilded bronze lattice sanctuary doorway (x=21..26, y=15..21) with glowing cyan spirit core!
    cv.fill_rect(21, 15, 26, 21, yl1)
    cv.hline(21, 26, 15, yl5)
    cv.vline(21, 15, 21, yl4)
    cv.vline(26, 15, 21, yl2)
    cv.fill_rect(22, 16, 25, 20, gl3)
    cv.fill_rect(23, 17, 24, 19, wh6)
    cv.put(23, 16, gl6)
    cv.put(24, 20, tl5)

    # Swept 3/4 Celeste-Slate Curved Shrine Roof (`kawara` ramp, y=6..15, x=11..36)
    roof_spans = {
        6: (20, 27),
        7: (19, 28),
        8: (18, 29),
        9: (16, 31),
        10: (15, 32),
        11: (13, 34),
        12: (11, 36),
        13: (12, 35),
        14: (14, 33),
    }
    for ry, (rx0, rx1) in roof_spans.items():
        for rx in range(rx0, rx1 + 1):
            if ry == 6:
                cv.put(rx, ry, kw2 if rx < 25 else kw1)
            elif rx == rx0 or rx == rx1:
                cv.put(rx, ry, kw3 if (ry <= 12 and rx == rx0) else kw0)
            elif ry == 7:
                cv.put(rx, ry, wh6 if rx < 25 else cw4)
            elif ry == 8:
                cv.put(rx, ry, yl4 if rx % 2 == 0 else kw5)
            elif ry <= 12:
                # 3/4 Visible roof tile ribs (sunlit NW left slope, deeper SE right slope)
                rib = (rx % 2 == 0)
                if rx < 24:
                    cv.put(rx, ry, kw7 if rib else kw5)
                else:
                    cv.put(rx, ry, kw5 if rib else kw3)
            elif ry == 13:
                # Front gilded fascia & curved gable bargeboard
                if 21 <= rx <= 26:
                    cv.put(rx, ry, yl5 if rx < 24 else yl3)
                else:
                    cv.put(rx, ry, kw6 if rx < 24 else kw2)
            else:
                # Under-eave deep soffit shadow
                cv.put(rx, ry, kw0 if not (22 <= rx <= 25) else yl4)

    # Gilded Brass Wind-Vane Finial & Glowing Pearl Spire at Apex (x=22..26, y=2..7)
    cv.vline(24, 2, 6, yl4)
    cv.put(24, 2, or5)
    cv.row_span(22, 4, [yl5, or5, wh6, yl4, yl3])  # Wind-vane cross-wing
    cv.put(21, 4, gl6)
    cv.put(27, 4, tl5)
    cv.row_span(23, 6, [yl5, or4, yl2])

    # Hanging Brass Wind-Bells & Fluttering White/Cyan Prayer Streamers under both eaves!
    for ex, sway in [(12, -1), (35, 1)]:
        cv.put(ex, 14, yl5)
        cv.put(ex, 15, or4)
        # Wind-blown prayer ribbon streaming rightward in sky breeze
        cv.plot_many([
            (ex, 16, wh6),
            (ex + 1, 17, cw4),
            (ex + 1, 18, gl6),
            (ex + 2, 19, wh5),
            (ex + 2 + (1 if sway > 0 else 0), 20, tl5),
        ])

    return cv


# ==============================================================================
# Sprite 5: si-f18-prop-fallen-sky-pillar.png (4x2 tiles = 64x32px, prop)
# ==============================================================================


def _paint_sky_lily(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: int,
    cy: int,
    variant: int = 0,
) -> None:
    """Stamp a crisp 4-petal white & celeste Sky-Lily with golden stamen center."""
    wh5, wh6 = pal.c("white", 5), pal.c("white", 6)
    cw3, cw4 = pal.c("coolwhite", 3), pal.c("coolwhite", 4)
    gl5, gl6 = pal.c("glass", 5), pal.c("glass", 6)
    tl5 = pal.c("teal", 5)
    yl5 = pal.c("yellow", 5)
    or5 = pal.c("orange", 5)

    # 4 pointed star-lily petals + diagonal celeste sepal glints
    cv.plot_many([
        (cx, cy - 2, wh6),
        (cx - 1, cy - 1, wh6), (cx, cy - 1, gl6), (cx + 1, cy - 1, cw4),
        (cx - 2, cy, wh6), (cx - 1, cy, tl5), (cx, cy, yl5 if variant % 2 == 0 else or5),
        (cx + 1, cy, gl5), (cx + 2, cy, wh5),
        (cx - 1, cy + 1, cw4), (cx, cy + 1, gl5), (cx + 1, cy + 1, cw3),
        (cx, cy + 2, wh5),
    ])


def build_fallen_sky_pillar(pal: PaletteBank) -> PixelCanvas:
    """
    5. `si-f18-prop-fallen-sky-pillar.png` (4x2 tiles = 64x32px, prop)
    Broken Fluted Marble Temple Column overgrown with emerald ivy & sky-lilies.
    """
    cv = PixelCanvas(64, 32, pal)

    wh0, wh1, wh2, wh3, wh4, wh5, wh6 = [pal.c("white", i) for i in range(7)]
    cw0, cw1, cw2, cw3, cw4, cw5 = [pal.c("coolwhite", i) for i in range(6)]
    cr1, cr2, cr3, cr4, cr5, cr6 = [pal.c("cream", i) for i in range(1, 7)]
    co0, co1, co2, co3, co4 = [pal.c("concrete", i) for i in range(5)]
    st0, st1, st2, st3, st4, st5 = [pal.c("stone", i) for i in range(6)]
    yl2, yl3, yl4, yl5 = [pal.c("yellow", i) for i in range(2, 6)]
    fo0, fo1, fo2, fo3, fo4, fo5, fo6 = [pal.c("foliage", i) for i in range(7)]
    gr2, gr3, gr4, gr5 = [pal.c("green", i) for i in range(2, 6)]
    mo2, mo3, mo4 = pal.c("moss", 2), pal.c("moss", 3), pal.c("moss", 4)
    gl5, gl6 = pal.c("glass", 5), pal.c("glass", 6)
    tl5 = pal.c("teal", 5)

    # ------------------------------------------------------------------
    # 1) 2-Step Scalloped Ground Contact Shadow (y=21..30, x=2..61)
    # ------------------------------------------------------------------
    cv.paint_shadow_2step(24.5, 25.5, 21.5, 4.2, scallop_seed=3)
    cv.paint_shadow_2step(52.5, 25.5, 9.0, 3.8, scallop_seed=11)
    # Shadow bridge across fracture gap
    cv.fill_rect(41, 24, 48, 28, pal.c("tarmac", 0))
    cv.fill_rect(42, 25, 47, 27, pal.c("asphalt", 0))

    # ------------------------------------------------------------------
    # 2) Left Carved Ionic/Corinthian Volute Capital & Abacus (x=3..18, y=5..26)
    # ------------------------------------------------------------------
    # Square 3/4 Marble Abacus End-Block (x=3..12, y=5..26, slightly canted) with soft marble contour
    cv.fill_polygon([(4, 6), (11, 5), (12, 10), (5, 11)], wh6)     # 3/4 Sunlit top plane
    cv.fill_polygon([(3, 10), (5, 11), (5, 25), (3, 23)], cw4)     # Left end-face
    cv.fill_polygon([(5, 11), (12, 10), (12, 25), (5, 26)], wh3)   # Front vertical face
    cv.line(4, 6, 11, 5, cw1)
    cv.line(3, 10, 4, 6, cw1)
    cv.line(3, 10, 3, 23, cw1)
    cv.line(3, 23, 5, 26, co0)
    cv.line(5, 26, 12, 25, co0)
    # Gilded bronze egg-and-dart band along capital neck (x=11..13, y=7..24)
    for y in range(7, 25):
        cv.put(12, y, yl5 if y % 2 == 0 else yl3)
        cv.put(13, y, yl2 if y < 18 else st1)

    # Twin Carved Spiral Ionic Volutes (Upper scroll y=6..14 & Lower scroll y=16..25 at x=9..18)
    for vy_c, is_top in [(10, True), (20, False)]:
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                r2 = dx * dx + dy * dy
                px, py = 14 + dx, vy_c + dy
                if r2 <= 18:
                    if r2 >= 13:
                        cv.put(px, py, cw1 if (dx + dy > 0) else cw0)
                    elif r2 in (5, 6, 7):
                        # Spiral carved volute groove!
                        cv.put(px, py, cw2 if is_top else co2)
                    elif r2 <= 2:
                        # Gilded bronze volute eye!
                        cv.put(px, py, yl5 if dx <= 0 else yl3)
                    else:
                        cv.put(px, py, wh6 if (is_top and dy <= 0) else (wh4 if dy <= 1 else cw3))

    # ------------------------------------------------------------------
    # 3) Main Fallen Horizontal Fluted Marble Column Shaft (x=17..45, y=7..25)
    # ------------------------------------------------------------------
    # Slightly sloped downward toward the fractured right end (y_center: 15.5 -> 17.0)
    flute_offsets = [(-6.5, True), (-4.0, False), (-1.5, True), (1.2, False), (3.8, True), (6.0, False)]
    for x in range(17, 45):
        t = (x - 17) / 27.0
        yc = 15.3 + t * 1.6
        y_top = int(round(yc - 8.0))
        y_bot = int(round(yc + 8.0))
        # Jagged diagonal fracture edge at right end (x=41..44)
        jagged_cut = 44 - int((int(yc) + x * 0) % 2)
        for y in range(y_top, y_bot + 1):
            # Carve jagged V-notch at x=42..44 so break isn't a vertical ruler line!
            notch = 2 if (y - y_top) in (3, 4, 10, 11) else (1 if (y - y_top) in (2, 5, 9, 12) else 0)
            if x > 44 - notch:
                continue
            rel = (y - yc) / 8.0  # -1.0 (top sunlit crown) .. +1.0 (bottom under-curve)
            if y == y_top:
                cv.put(x, y, cw1)
                continue
            if y == y_bot:
                cv.put(x, y, co0)
                continue

            # Carved longitudinal flutes + crisp sunlit marble arrises!
            dy_f = y - yc
            in_groove = any(abs(dy_f - fo) < 0.75 and not is_arris for fo, is_arris in flute_offsets)
            on_arris = any(abs(dy_f - fo) < 0.65 and is_arris for fo, is_arris in flute_offsets)

            if rel < -0.52:
                col = wh6 if (on_arris or not in_groove) else cw4
            elif rel < -0.08:
                col = wh6 if on_arris else (cw3 if in_groove else wh5)
            elif rel < 0.38:
                col = wh5 if on_arris else (cw2 if in_groove else wh3)
            elif rel < 0.74:
                col = wh3 if on_arris else (co2 if in_groove else cw1)
            else:
                col = cw1 if on_arris else co1
            cv.put(x, y, col)

    # Rough 3/4 Fractured Cross-Section End on Main Shaft (x=42..45, y=10..24)
    for y in range(10, 25):
        fx = 44 - (2 if (y - 9) in (3, 4, 10, 11) else (1 if (y - 9) in (2, 5, 9, 12) else 0))
        cv.put(fx, y, st1 if y > 18 else cw1)
        if cv.is_opaque(fx - 1, y):
            cv.put(fx - 1, y, cr5 if (y % 2 == 0 and y < 18) else st3)
        if y in (13, 14, 17, 18, 20):
            cv.put(fx - 2, y, cr3 if y % 2 == 0 else st2)

    # Subtle weathered hairline crack on shaft barrel
    cv.plot_many([(31, 9, cw1), (32, 10, co2), (32, 11, cw2), (33, 12, co1)])

    # ------------------------------------------------------------------
    # 4) Detached Tilted End-Drum Fragment & Molded Torus Base (x=47..60, y=10..27)
    # ------------------------------------------------------------------
    # 3/4 Elliptical rough fractured marble face facing NW-left (x=47..51, y=11..25)
    for y in range(11, 26):
        ny = (y - 18.0) / 7.2
        if abs(ny) > 1.0:
            continue
        hw = int(round(2.4 * math.sqrt(max(0.0, 1.0 - ny * ny))))
        for x in range(49 - hw, 49 + hw + 1):
            if abs(ny) > 0.85 or x == 49 - hw:
                cv.put(x, y, st1)
            else:
                # Granular broken limestone/marble core texture!
                grain = (x * 3 + y * 5) % 4
                cv.put(x, y, cr5 if grain == 0 else (st4 if grain == 1 else (cr3 if grain == 2 else st2)))

    # Short tilted fluted barrel + molded Attic torus base ring (x=50..60, y=10..26)
    for x in range(50, 61):
        yc = 18.2 - (x - 50) * 0.15
        rad = 7.2 if x < 57 else (8.2 if x < 59 else 8.6)
        yt = int(round(yc - rad))
        yb = int(round(yc + rad))
        for y in range(yt, yb + 1):
            rel = (y - yc) / rad
            if y == yt or x == 60:
                cv.put(x, y, co0 if y > yc else cw1)
            elif y == yb:
                cv.put(x, y, co0)
            elif x >= 57:
                # Molded marble base torus & gilded fillet!
                if x == 57:
                    cv.put(x, y, yl5 if rel < 0.0 else yl2)
                elif rel < -0.35:
                    cv.put(x, y, wh6)
                elif rel < 0.25:
                    cv.put(x, y, wh4)
                else:
                    cv.put(x, y, cw1)
            else:
                flute = int(round(y - yc)) in (-4, -1, 2, 5)
                if rel < -0.4:
                    cv.put(x, y, wh6 if not flute else cw4)
                elif rel < 0.2:
                    cv.put(x, y, wh4 if not flute else cw2)
                else:
                    cv.put(x, y, cw1 if not flute else co1)

    # Scattered fallen marble rubble chips on the ground
    for rx, ry in [(15, 26), (17, 27), (44, 26), (46, 27), (50, 27)]:
        cv.row_span(rx, ry, [wh5, cr3, st1])
        cv.row_span(rx, ry + 1, [st2, co0])

    # ------------------------------------------------------------------
    # 5) Overgrown Emerald Ivy Vines & Luminous Sky-Lilies (y=3..28)
    # ------------------------------------------------------------------
    ivy_tones = [fo0, fo1, fo2, fo4, gr4, fo6]
    # Lush clustered ivy blankets draped over the column saddle & fracture gap
    ivy_lobes = [
        (24.0, 11.5, 6.2, 4.6, 503),
        (30.5, 14.5, 5.8, 4.8, 509),
        (21.5, 18.5, 4.8, 4.2, 521),
        (46.0, 22.0, 4.5, 3.6, 541),
    ]
    for cx, cy, rx, ry, sd in ivy_lobes:
        sculpt_leaf_cluster(
            cv, cx, cy, rx, ry, ivy_tones,
            seed=sd, nw_outline=fo1, se_outline=fo0, crevice_lip=False,
        )

    # Creeping ivy vine tendrils & 2-3px pointed ivy leaves wrapping shaft & capital
    vine_runs = [
        [(18, 12), (16, 11), (14, 12), (12, 13), (10, 14), (8, 15)],
        [(34, 14), (36, 15), (38, 16), (39, 18), (41, 20), (43, 22)],
        [(26, 17), (27, 20), (28, 22), (29, 24), (31, 25)],
        [(49, 20), (51, 19), (53, 18), (55, 19)],
    ]
    for vpath in vine_runs:
        for idx, (vx, vy) in enumerate(vpath):
            cv.put(vx, vy, fo5 if idx % 2 == 0 else gr4)
            cv.put(vx + 1, vy, fo2)
            if idx % 2 == 1:
                cv.put(vx, vy - 1, fo6)
                cv.put(vx - 1, vy + 1, mo3)

    # 5 Blooming Celeste-and-White Sky-Lilies nestled in the emerald ivy!
    for idx, (lx, ly) in enumerate([(22, 8), (29, 10), (20, 20), (35, 16), (47, 21)]):
        _paint_sky_lily(cv, pal, lx, ly, variant=idx)

    # Tiny drifting celeste pollen motes above the sky-lilies
    cv.plot_many([(25, 5, wh6), (26, 5, gl5), (33, 7, gl6), (45, 16, tl5)])

    return cv


# ==============================================================================
# Sprite 6: si-f18-prop-cloud-fountain.png (4x4 tiles = 64x64px, prop)
# ==============================================================================


def _paint_water_arc_and_curtain(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Paint sparkling parabolic amphora water jets, mid-bowl cascades & lower pool ripples."""
    wh5, wh6 = pal.c("white", 5), pal.c("white", 6)
    gl4, gl5, gl6 = pal.c("glass", 4), pal.c("glass", 5), pal.c("glass", 6)
    tl4, tl5 = pal.c("teal", 4), pal.c("teal", 5)
    bl3, bl4, bl5 = pal.c("blue", 3), pal.c("blue", 4), pal.c("blue", 5)

    # 1) Twin parabolic water jets rising from seraph's golden amphora (31..32, 14) up to y=5
    #    and arching gracefully down into the scalloped upper cloud bowl (x=22..41, y=25)!
    for side in (-1, 1):
        for step in range(18):
            t = step / 17.0
            jx = int(round(31.5 + side * (1.2 + t * 8.8)))
            jy = int(round(13.5 - 19.0 * t + 31.0 * (t * t)))
            col = wh6 if step in (2, 3, 6, 7, 14, 17) else (gl6 if step % 2 == 0 else tl5)
            cv.put(jx, jy, col)
            if 0.25 <= t <= 0.85:
                cv.put(jx, jy + 1, gl5 if step % 2 == 0 else bl4)

    # Central vertical fountain plume crest above seraph's amphora/halo (y=2..5)
    cv.plot_many([
        (31, 2, wh6), (32, 2, gl6),
        (30, 3, gl6), (31, 3, wh6), (32, 3, wh6), (33, 3, tl5),
        (31, 4, gl5), (32, 4, gl6),
    ])

    # 2) 6 Sparkling Azure Water Ribbons overflowing the scalloped cloud bowl (y=30..44)
    stream_xs = [20, 24, 28, 35, 39, 43]
    for idx, sx in enumerate(stream_xs):
        y_start = 29 if sx in (20, 43) else (30 if sx in (24, 39) else 31)
        y_end = 42 if sx in (20, 43) else (44 if sx in (24, 39) else 45)
        drift = -1 if sx < 26 else (1 if sx > 37 else 0)
        for wy in range(y_start, y_end + 1):
            wx = sx + (drift if wy > y_start + 6 else 0)
            phase = (wy + idx * 2) % 4
            if phase == 0:
                cv.put(wx, wy, wh6)
                cv.put(wx + 1, wy, gl5)
            elif phase == 1:
                cv.put(wx, wy, gl6)
                cv.put(wx + 1, wy, bl4)
            elif phase == 2:
                cv.put(wx, wy, tl5)
                cv.put(wx + 1, wy, gl4)
            else:
                cv.put(wx, wy, bl5)
        # White foam splash ring where each water ribbon hits the lower azure pool!
        ex = sx + drift
        cv.row_span(ex - 1, y_end + 1, [wh6, gl6, wh6])
        cv.row_span(ex - 2, y_end + 2, [gl5, wh5, tl5, gl5])

    # 3) Concentric elliptical water-ripple highlights across the lower azure pool!
    for ang_deg in range(0, 360, 14):
        rad = math.radians(ang_deg)
        rx_p = int(round(31.5 + math.cos(rad) * 19.5))
        ry_p = int(round(45.5 + math.sin(rad) * 6.8))
        if ry_p >= 40 and cv.is_opaque(rx_p, ry_p):
            cv.put(rx_p, ry_p, wh5 if ang_deg % 28 == 0 else gl6)


def build_cloud_fountain(pal: PaletteBank) -> PixelCanvas:
    """
    6. `si-f18-prop-cloud-fountain.png` (4x4 tiles = 64x64px, prop)
    Ornate Circular Marble Winged-Seraph Fountain overflowing with sparkling azure aether-water.
    """
    cv = PixelCanvas(64, 64, pal)

    wh0, wh1, wh2, wh3, wh4, wh5, wh6 = [pal.c("white", i) for i in range(7)]
    cw0, cw1, cw2, cw3, cw4, cw5 = [pal.c("coolwhite", i) for i in range(6)]
    co0, co1, co2, co3, co4 = [pal.c("concrete", i) for i in range(5)]
    st1, st2, st4 = pal.c("stone", 1), pal.c("stone", 2), pal.c("stone", 4)
    yl2, yl3, yl4, yl5 = [pal.c("yellow", i) for i in range(2, 6)]
    or4, or5 = pal.c("orange", 4), pal.c("orange", 5)
    bl1, bl2, bl3, bl4, bl5 = [pal.c("blue", i) for i in range(1, 6)]
    gl2, gl3, gl4, gl5, gl6 = [pal.c("glass", i) for i in range(2, 7)]
    tl4, tl5 = pal.c("teal", 4), pal.c("teal", 5)

    # ------------------------------------------------------------------
    # 1) 2-Step Scalloped Ground Shadow (y=38..62, x=2..61)
    # ------------------------------------------------------------------
    cv.paint_shadow_2step(31.5, 50.5, 28.0, 11.2, scallop_seed=17)

    # ------------------------------------------------------------------
    # 2) Circular 3/4 White-Marble Lower Fountain Basin & Azure Pool (y=34..60)
    # ------------------------------------------------------------------
    cx_b, cy_b = 31.5, 45.5
    rx_out, ry_out = 26.5, 10.2
    skirt_h = 6  # Sculpted fluted front marble curb height (y up to 61)

    for y in range(34, 62):
        for x in range(3, 61):
            nx = (x - cx_b) / rx_out
            ny = (y - cy_b) / ry_out
            d2 = nx * nx + ny * ny

            if d2 <= 0.72:
                # Sparkling Azure & Cyan Aether-Water Pool inside the 3/4 circular basin!
                # Inner marble reflection + radial cyan shimmer
                w_band = (x + y * 2) % 7
                if d2 < 0.18:
                    cv.put(x, y, gl6 if w_band < 3 else tl5)
                elif d2 < 0.44:
                    cv.put(x, y, gl5 if w_band == 0 else (bl4 if y > cy_b else bl3))
                else:
                    cv.put(x, y, bl3 if (y > cy_b and w_band < 3) else (bl2 if y < cy_b - 2 else gl4))
            elif d2 <= 0.79:
                # Inner marble basin wall visible at rear (north inner lip y < cy_b)!
                cv.put(x, y, cw2 if y < cy_b else wh6)
            elif d2 <= 1.00:
                # Wide 3/4 Molded Circular Marble Coping Ring (visible top plane all around!)
                ang = math.atan2(ny, nx)
                radial_joint = abs(math.sin(ang * 8.0)) < 0.08
                if radial_joint:
                    cv.put(x, y, cw2)
                elif x + y < 76:
                    cv.put(x, y, wh6 if d2 < 0.90 else wh5)
                else:
                    cv.put(x, y, wh4 if d2 < 0.90 else cw3)
            elif d2 <= 1.07:
                # Crisp outer upper rim contour
                cv.put(x, y, cw1 if x < 32 else co0)
            elif y > cy_b:
                # Check vertical fluted marble front skirt below outer ellipse!
                if abs(nx) <= 1.0:
                    y_rim_front = cy_b + ry_out * math.sqrt(max(0.0, 1.0 - nx * nx))
                    dy_s = y - y_rim_front
                    if 0.0 < dy_s <= skirt_h:
                        if dy_s > skirt_h - 1.0 or abs(nx) > 0.96:
                            cv.put(x, y, co0)
                        elif dy_s > skirt_h - 2.1:
                            # Stepped lower marble plinth molding
                            cv.put(x, y, wh4 if x < 32 else cw1)
                        else:
                            # Fluted vertical front marble drum + 3 gilded cloud medallions!
                            flute = (x % 3 == 0)
                            if x < 22:
                                cv.put(x, y, wh5 if not flute else cw3)
                            elif x < 41:
                                cv.put(x, y, wh4 if not flute else cw2)
                            else:
                                cv.put(x, y, cw2 if not flute else co2)

    # Gilded Bronze Cloud-Scroll Medallions on the front marble basin wall
    for mx, my in [(18, 55), (31, 58), (45, 55)]:
        cv.fill_rect(mx - 1, my - 1, mx + 2, my + 1, yl2)
        cv.row_span(mx - 1, my - 1, [yl5, or5, yl4, yl3])
        cv.row_span(mx - 1, my, [yl4, wh6, yl5, yl2])

    # ------------------------------------------------------------------
    # 3) Fluted Central Pedestal & Scalloped Cloud Upper Bowl (y=23..45)
    # ------------------------------------------------------------------
    # White foam collar around central marble pedestal base (x=25..38, y=43..46)
    cv.fill_rect(26, 44, 37, 46, gl5)
    cv.hline(25, 38, 45, wh6)

    # Fluted marble pedestal shaft rising out of pool (x=27..36, y=31..44)
    for y in range(31, 45):
        hw = 5 if y >= 41 else 4
        for x in range(32 - hw, 31 + hw + 1):
            if x == 32 - hw or x == 31 + hw:
                cv.put(x, y, cw1 if x < 32 else co0)
            elif x <= 30:
                cv.put(x, y, wh6 if x % 2 == 0 else wh4)
            elif x <= 33:
                cv.put(x, y, wh5 if x % 2 == 0 else cw3)
            else:
                cv.put(x, y, cw2)
    # Gilded bronze collar ring under upper bowl (y=32)
    cv.hline(28, 35, 32, yl4)
    cv.put(29, 32, yl5)

    # 3/4 Scalloped Cloud-Petal Upper Marble Bowl (cx=31.5, cy=27.5, rx=14.0, ry=4.8)
    for y in range(22, 33):
        for x in range(16, 48):
            nx = (x - 31.5) / 14.0
            ny = (y - 27.0) / 4.6
            ang = math.atan2(ny, nx)
            scallop = 0.08 * math.cos(8.0 * ang)
            d2 = nx * nx + ny * ny
            lim2 = (1.0 + scallop) ** 2
            if d2 <= 0.60 * lim2:
                # Upper bowl brimming glowing cyan aether-water!
                cv.put(x, y, wh6 if d2 < 0.18 else (gl6 if (x + y) % 2 == 0 else tl5))
            elif d2 <= 0.86 * lim2:
                # Scalloped white-marble cloud lip top face
                cv.put(x, y, wh6 if x + y < 58 else cw4)
            elif d2 <= lim2:
                # Crisp marble outer rim contour so bowl reads cleanly on light & dark tiles
                cv.put(x, y, cw2 if x < 32 else cw1)
            elif y > 27 and abs(nx) <= 0.96:
                # Sculpted cloud-lobe underside of upper bowl (y=28..32)
                y_lip = 27.0 + 4.6 * math.sqrt(max(0.0, 1.0 - nx * nx))
                if 0.0 < y - y_lip <= 3.2:
                    lobe = int((x - 16) // 4) % 2 == 0
                    if y - y_lip > 2.2:
                        cv.put(x, y, co1)
                    else:
                        cv.put(x, y, (wh5 if lobe else cw3) if x < 32 else (cw3 if lobe else co2))

    # ------------------------------------------------------------------
    # 4) Carved Marble Winged-Seraph Statue & Gilded Halo/Amphora (y=4..26, x=17..46)
    # ------------------------------------------------------------------
    # Outspread Feathered White-Marble Seraph Wings (Left x=17..28, Right x=35..46, y=5..20)
    left_wing = cv.fill_polygon([(28, 12), (24, 6), (18, 5), (17, 10), (19, 15), (23, 19), (28, 18)], wh5)
    right_wing = cv.fill_polygon([(35, 12), (39, 6), (45, 5), (46, 10), (44, 15), (40, 19), (35, 18)], wh4)

    for px, py in left_wing | right_wing:
        is_left = px < 31
        edge = any(not cv.is_opaque(px + ox, py + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            if py <= 7:
                cv.put(px, py, cw2 if is_left else cw1)  # Soft marble upper wing contour!
            else:
                cv.put(px, py, cw1 if is_left else co1)
        else:
            # Diagonal feather shaft ribs!
            feather_rib = ((px + py) % 3 == 0) if is_left else ((px - py) % 3 == 0)
            if py <= 10:
                cv.put(px, py, wh6 if feather_rib else wh5)
            elif py <= 15:
                cv.put(px, py, wh5 if feather_rib else (cw4 if is_left else cw3))
            else:
                cv.put(px, py, cw3 if feather_rib else cw2)

    # Notched feather tips along lower outer wing edges for unmistakable avian silhouette
    for fx, fy in [(17, 11), (18, 14), (21, 18), (46, 11), (45, 14), (42, 18)]:
        cv.erase(fx, fy)

    # Gilded Bronze Halo Ring behind Seraph's Head (x=28..35, y=4..10)
    for hy in range(4, 11):
        for hx in range(28, 36):
            d2 = ((hx - 31.5) / 3.6) ** 2 + ((hy - 7.0) / 3.0) ** 2
            if 0.52 <= d2 <= 1.12:
                cv.put(hx, hy, or5 if hy <= 6 else (yl5 if hx < 32 else yl3))

    # Seraph Marble Head, Flowing Classical Chiton Robes & Orb Plinth (x=28..35, y=6..26)
    # Head (x=30..33, y=6..10)
    cv.fill_rect(30, 6, 33, 10, wh5)
    cv.row_span(30, 6, [wh6, wh6, wh5, cw3])
    cv.row_span(30, 8, [wh6, cw3, wh5, cw2])  # Serene carved brow/eyes shadow
    cv.put(29, 8, cw2)
    cv.put(34, 8, co1)

    # Draped marble torso & pleated chiton skirt (y=11..25)
    for y in range(11, 26):
        hw = 3 if y <= 16 else (4 if y <= 23 else 5)
        for x in range(32 - hw, 31 + hw + 1):
            if x == 32 - hw or x == 31 + hw:
                cv.put(x, y, cw1 if x < 32 else co1)
            elif y >= 24:
                # Gilded marble orb/lotus pedestal inside upper water bowl
                cv.put(x, y, yl5 if x < 32 else yl3)
            else:
                pleat = (x % 2 == 0)
                if x <= 30:
                    cv.put(x, y, wh6 if pleat else wh5)
                elif x <= 32:
                    cv.put(x, y, wh5 if pleat else cw4)
                else:
                    cv.put(x, y, cw3 if pleat else cw2)

    # Golden Amphora/Chalice cradled at Seraph's chest (x=30..33, y=13..16)
    cv.row_span(30, 13, [gl6, wh6, wh6, tl5])  # Glowing water brimming at amphora mouth!
    cv.row_span(30, 14, [yl5, or5, yl4, yl2])
    cv.row_span(30, 15, [yl4, yl5, or4, yl2])
    cv.row_span(31, 16, [yl4, yl2])

    # ------------------------------------------------------------------
    # 5) Sparkling Azure Water Arcs, Overflowing Cascades & Foam Glints
    # ------------------------------------------------------------------
    _paint_water_arc_and_curtain(cv, pal)

    # Drifting cyan water-mist sparkles around the winged seraph & lower curb
    cv.plot_many([
        (14, 18, wh6), (15, 18, gl5), (49, 17, wh6), (48, 17, tl5),
        (11, 35, gl6), (52, 35, gl6), (25, 2, gl5), (38, 2, tl4),
    ])

    return cv


# ==============================================================================
# Verification, Staging in TemporaryDirectory & Final Export
# ==============================================================================


SPRITE_BUILDERS = [
    ("si-f18-tree-world-banyan.png", (80, 96), build_world_banyan),
    ("si-f18-tree-celeste-cypress.png", (48, 80), build_celeste_cypress),
    ("si-f18-prop-aether-crystal-cluster.png", (64, 64), build_aether_crystal_cluster),
    ("si-f18-prop-floating-boulder-shrine.png", (48, 64), build_floating_boulder_shrine),
    ("si-f18-prop-fallen-sky-pillar.png", (64, 32), build_fallen_sky_pillar),
    ("si-f18-prop-cloud-fountain.png", (64, 64), build_cloud_fountain),
]


def verify_png_strict(png_path: Path, pal: PaletteBank, expected_size: tuple[int, int]) -> dict[str, int]:
    """Verify exact pixel dimensions, pv=0, av=0, and #000000=0 against sky-island.json."""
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
    parser = argparse.ArgumentParser(description="Generate F07 sky-island flora, crystals & ruins.")
    parser.add_argument("--out-dir", type=Path, default=PIECES_DIR, help="Destination 1x pieces directory")
    parser.add_argument("--x4-dir", type=Path, default=None, help="Optional 4x NEAREST preview directory")
    args = parser.parse_args()

    pal = PaletteBank(PALETTE_PATH)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.x4_dir is not None:
        args.x4_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f07_sky_") as tmp:
        stage_dir = Path(tmp)
        print(f"Staging 6 F07 Sky-Island sprites in {stage_dir} ...")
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
                f"  [PASS] {fname:40s} {exp_dims[0]:2d}x{exp_dims[1]:<2d} "
                f"opaque={stats['opaque']:4d} pv={stats['pv']} av={stats['av']} #000000={stats['black']}"
            )


if __name__ == "__main__":
    main()
