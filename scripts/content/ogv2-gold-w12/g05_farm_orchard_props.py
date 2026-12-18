#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Wave 12 — Worker G05: Farm Valley Orchard Trees & Field Props
=========================================================================================

Generates strictly palette-locked (`palettes/farm-valley.json`), binary-alpha (`av=0`),
zero-pure-black (`#000000` == 0) 3/4 top-down pixel-art sprites for `farm-valley`:

1. `fm-crop-grape-trellis.png`  (4x3 = 64x48px)
   - 3/4 timber arbor pergola (`wood`/`cedar` crossbeams, rafters, purlins & posts with
     clearly visible top lattice plane!) draped in lush multi-lobed vine foliage (`foliage`)
     and 9 hanging purple/burgundy grape bunches (`pink`/`red`/`navy`).

2. `fm-tree-apple-orchard.png`  (3x4 = 48x64px, `--urban-class tree-boulevard`)
   - Anchored to `mc-c-city-tree-keyaki.png` multi-cluster canopy grammar: gnarled orchard
     trunk & root flare (`wood`/`darkwood`), 8 rich multi-layered green leaf clusters
     (`foliage`/`lawn`) with directional NW/SE contours and deep `foliage[0..1]` crevices,
     studded with 12 glossy crimson apples (`red`/`orange`/`white` 1px shine), plus a
     3/4 woven wicker apple basket at the root and 2-step opaque ground shadow.

3. `fm-tree-peach-blossom.png`  (3x4 = 48x64px, `--urban-class tree-boulevard`)
   - Anchored to `mc-c-city-tree-keyaki.png` multi-cluster canopy grammar: graceful sweeping
     dark bark trunk & exposed branches (`darkwood`/`cha`) crowned by 8 billowy spring pink
     blossom clusters (`pink`/`red`/`white` + tender spring leaf sprigs), 9 blush-pink/gold
     ripe cleft peaches (`pink`/`orange`/`yellow`), and fallen petals on 2-step ground shadow.

4. `fm-prop-scarecrow.png`      (2x3 = 32x48px)
   - Charming 3/4 straw-hatted scarecrow (`straw`/`yellow` crown & wide brim) in patched blue
     denim overalls & woven red tartan plaid shirt (`blue`/`red`/`cream`) on a crossed wooden
     pole, with a perched black crow (`kuro`/`navy`) on its outstretched arm & golden straw tufts.

5. `fm-prop-beehive-pair.png`   (3x2 = 48x32px)
   - Pair of painted 3/4 wooden Langstroth beehives (`cream`/`white` 3-super hive & `yellow`
     2-super hive with visible 3/4 pitched roofs, side depth, recessed handholds & entrance
     slits on an elevated cedar stand) + corked glass honey jar (`orange`/`yellow`) on a
     mini crate, buzzing bees & blooming wildflowers.

6. `fm-prop-sprinkler-rig.png`  (2x2 = 32x32px)
   - Copper-and-brass tripod rotary irrigation standpipe (`orange`/`yellow`/`steel`) with
     spoked red/brass gate valve wheel, coiled green garden hose (`foliage`), and crisp
     sparkling cyan/white parabolic water jets & droplets (`teal`/`white`/`glass`).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "farm-valley" / "ogv2-w12" / "_stage_g05"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


# ==============================================================================
# Palette & Pixel Canvas Primitives
# ==============================================================================


class PaletteBank:
    """Strict lookup helper over `farm-valley.json` material color ramps."""

    def __init__(self, palette_path: Path = DEFAULT_PALETTE) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        self.allowed_rgb: set[tuple[int, int, int]] = set()
        for ramp_name, hex_list in raw["ramps"].items():
            parsed_ramp: list[RGBA] = []
            for hx in hex_list:
                s = hx.strip()
                r = int(s[1:3], 16)
                g = int(s[3:5], 16)
                b = int(s[5:7], 16)
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black forbidden in ramp {ramp_name}")
                parsed_ramp.append((r, g, b, 255))
                self.allowed_rgb.add((r, g, b))
            self.ramps[ramp_name] = parsed_ramp

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Deterministic integer-grid RGBA pixel canvas with strictly binary alpha."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.px: list[list[RGBA]] = [
            [TRANSPARENT for _ in range(width)] for _ in range(height)
        ]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> RGBA:
        if not self.in_bounds(x, y):
            return TRANSPARENT
        return self.px[y][x]

    def is_opaque(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.px[y][x][3] == 255

    def put(self, x: int, y: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        if not self.in_bounds(x, y):
            return
        if color[3] == 0:
            if not only_if_empty:
                self.px[y][x] = TRANSPARENT
            return
        if only_if_empty and self.px[y][x][3] != 0:
            return
        r, g, b, _ = color
        assert (r, g, b) in self.pal.allowed_rgb, f"Illegal RGB {(r, g, b)}"
        assert (r, g, b) != (0, 0, 0), "Pure black forbidden"
        self.px[y][x] = (r, g, b, 255)

    def erase(self, x: int, y: int) -> None:
        if self.in_bounds(x, y):
            self.px[y][x] = TRANSPARENT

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

    def fill_rect(
        self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_if_empty: bool = False
    ) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, color, only_if_empty=only_if_empty)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        """Bresenham integer pixel line."""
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

    def fill_ellipse(
        self, cx: float, cy: float, rx: float, ry: float, color: RGBA, *, only_if_empty: bool = False
    ) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.put(x, y, color, only_if_empty=only_if_empty)

    def paint_shadow_2step(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        *,
        core_color: RGBA | None = None,
        rim_color: RGBA | None = None,
        scallop_seed: int = 7,
    ) -> None:
        """
        Authentic Keyaki-style 2-step opaque ground shadow:
        - Inner core: `asphalt[0]` (#1c1a2c)
        - Outer scalloped rim: `tarmac[0]` (#2a2838) with organic 1px edge teeth
        """
        core = core_color or self.pal.c("asphalt", 0)
        rim = rim_color or self.pal.c("tarmac", 0)
        x_min = max(0, int(math.floor(cx - rx - 2)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 2)))
        y_min = max(0, int(math.floor(cy - ry - 2)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 2)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d2 = nx * nx + ny * ny
                # Keyaki-style alternating organic outer teeth along left/right rim
                tooth = 0.07 if ((x + y * 2 + scallop_seed) % 3 == 0) else 0.0
                if d2 <= 0.64:
                    self.put(x, y, core)
                elif d2 <= 1.0 + tooth:
                    self.put(x, y, rim)

    def stamp_ascii(
        self, x0: int, y0: int, rows: Sequence[str], legend: dict[str, RGBA]
    ) -> None:
        """Stamp an explicit pixel-art glyph table onto `(x0, y0)`."""
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in (".", " "):
                    continue
                self.put(x0 + dx, y0 + dy, legend[ch])

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [px for row in self.px for px in row]
        im.putdata(flat)
        return im

    def save_1x_and_4x(self, out_dir: Path, stem: str, *, write_x4: bool = False) -> Path:
        out_dir.mkdir(parents=True, exist_ok=True)
        im = self.to_image()
        p1 = out_dir / f"{stem}.png"
        im.save(p1, format="PNG")
        if write_x4:
            im4 = im.resize((self.w * 4, self.h * 4), resample=Image.Resampling.NEAREST)
            im4.save(out_dir / f"{stem}-x4.png", format="PNG")
        return p1


def _hash2d(x: int, y: int, seed: int) -> int:
    """Deterministic integer spatial hash for repeatable leaf-tuft micro-shapes."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFF


# ==============================================================================
# Keyaki-Grammar Multi-Cluster Canopy Sculpting Engine
# ==============================================================================


def sculpt_canopy_cluster(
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
    Paint ONE overlapping scalloped tree canopy cluster following `mc-c-city-tree-keyaki.png`:
    - NEVER a smooth oval or radial lollipop gradient!
    - Outer boundary is modulated by angular leaf-lobe harmonics (5-lobe + 9-serration + 3px tufts)
      so the silhouette forms jagged, leafy 2-5px tufts.
    - Interior is partitioned into overlapping 2-4px diagonal leaf-blade tufts (`tuft_id`) rather
      than smooth concentric distance rings, stepping across `tones[0..5]` (0=deepest crevice,
      5=sunlit NW crown tip).
    - Bottom/right under-lip casts a 1-2px deep crevice pocket onto underlying clusters so each
      of the 8 clusters reads as a distinct layered bough!
    """
    assert len(tones) == 6, "Expected 6 canopy tones from deepest shadow [0] to sunlit tip [5]"
    painted: set[tuple[int, int]] = set()

    x_min = max(1, int(math.floor(cx - rx - 4)))
    x_max = min(cv.w - 2, int(math.ceil(cx + rx + 4)))
    y_min = max(1, int(math.floor(cy - ry - 4)))
    y_max = min(cv.h - 2, int(math.ceil(cy + ry + 4)))

    ph1 = (seed % 37) * 0.17
    ph2 = (seed % 23) * 0.29
    ph3 = (seed % 19) * 0.41

    mask: set[tuple[int, int]] = set()
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            ang = math.atan2(dy, dx)
            # Multi-harmonic scalloped leaf-tuft silhouette (zero smooth circles!)
            lobe5 = 0.13 * math.sin(5.0 * ang + ph1)
            lobe8 = 0.08 * math.cos(8.0 * ang - ph2)
            serr = 0.06 * math.sin(13.0 * ang + ph3)
            # Small deterministic 2px tuft notch
            tuft_j = ((_hash2d(x // 2, y // 2, seed) % 100) / 100.0 - 0.5) * 0.10
            limit = 1.0 + lobe5 + lobe8 + serr + tuft_j
            if dx * dx + dy * dy <= limit * limit:
                mask.add((x, y))

    # Remove isolated 1px whiskers so tufts stay crisp 2-5px clusters
    cleaned: set[tuple[int, int]] = set()
    for (x, y) in mask:
        nbrs = sum(
            1
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if (nx, ny) in mask
        )
        if nbrs >= 2:
            cleaned.add((x, y))
    mask = cleaned

    # Optional deep inter-cluster crevice cast immediately beneath/southeast of this cluster
    if crevice_lip:
        for (x, y) in mask:
            for ox, oy in ((0, 1), (1, 1), (0, 2)):
                tx, ty = x + ox, y + oy
                if (tx, ty) not in mask and cv.is_opaque(tx, ty):
                    # Darken the underlying cluster pocket where upper bough overhangs it
                    cv.put(tx, ty, tones[0] if oy == 1 else tones[1])

    # Paint interior using 2-4px diagonal leaf-tuft cells + NW sunlight vector
    for (x, y) in sorted(mask, key=lambda pt: (pt[1], pt[0])):
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        is_edge = any(
            (x + ox, y + oy) not in mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            # Directional Keyaki outline: NW sunlit perimeter uses softer mid-dark contour;
            # SE shadowed perimeter uses deep crevice contour!
            illum_edge = -0.62 * dx - 0.78 * dy
            if illum_edge > 0.18:
                cv.put(x, y, nw_outline)
            elif illum_edge > -0.15 and ((_hash2d(x, y, seed + 3) % 3) == 0):
                cv.put(x, y, nw_outline)
            else:
                cv.put(x, y, se_outline)
            painted.add((x, y))
            continue

        # Group pixels into sloped 3x2 / 2x3 leaf-blade tuft cells
        cell_x = (x + (y // 2) + (seed % 5)) // 3
        cell_y = (y - (x // 3) + (seed % 7)) // 2
        cell_h = _hash2d(cell_x, cell_y, seed + 101)
        # Local offset inside tuft cell: top-left of each 3x2 tuft catches extra glint!
        in_tuft_nw = ((x + (seed % 3)) % 3 == 0) and ((y + (seed % 2)) % 2 == 0)
        in_tuft_se = ((x + (seed % 3)) % 3 == 2) and ((y + (seed % 2)) % 2 == 1)

        # NW directional sunlight across the cluster (NOT radial distance!)
        sun = -0.58 * dx - 0.72 * dy + 0.16
        tuft_bias = ((cell_h % 100) / 100.0 - 0.48) * 0.52
        if in_tuft_nw:
            tuft_bias += 0.20
        elif in_tuft_se:
            tuft_bias -= 0.22

        score = sun + tuft_bias
        # Carve organic internal leaf crevices between sub-lobes so cluster never looks flat
        sub_crevice = math.sin(dx * 4.4 + ph1) * math.cos(dy * 4.2 - ph2)
        if sub_crevice < -0.52 and score < 0.35:
            tone_idx = 1 if score > -0.1 else 0
        elif score > 0.66:
            tone_idx = 5
        elif score > 0.34:
            tone_idx = 4
        elif score > 0.04:
            tone_idx = 3
        elif score > -0.26:
            tone_idx = 2
        else:
            tone_idx = 1

        cv.put(x, y, tones[tone_idx])
        painted.add((x, y))

    return painted


def stamp_leaf_tuft_accents(
    cv: PixelCanvas,
    anchors: Iterable[tuple[int, int, str]],
    tones: Sequence[RGBA],
) -> None:
    """
    Hand-sculpted 3-5px pointed leaf-blade tufts stamped across cluster crowns & pockets
    to guarantee unmistakable crisp Keyaki foliage texture at 1x.
    """
    shapes: dict[str, list[tuple[int, int, int]]] = {
        # (dx, dy, tone_idx)
        "crown_nw": [
            (0, 0, 5), (1, 0, 5), (-1, 1, 4), (0, 1, 5), (1, 1, 4),
            (0, 2, 3), (2, 1, 3), (1, 2, 2),
        ],
        "crown_ne": [
            (0, 0, 5), (-1, 0, 4), (-1, 1, 4), (0, 1, 4), (1, 1, 3),
            (-2, 1, 3), (0, 2, 2), (1, 2, 1),
        ],
        "mid_lobe": [
            (0, 0, 4), (1, 0, 4), (-1, 1, 3), (0, 1, 4), (1, 1, 3),
            (2, 1, 2), (0, 2, 2), (1, 2, 1),
        ],
        "crevice_arc": [
            (-1, 0, 1), (0, 0, 0), (1, 0, 0), (2, 0, 1),
            (0, 1, 1), (1, 1, 2), (-1, 1, 2),
        ],
    }
    for ax, ay, kind in anchors:
        for dx, dy, tidx in shapes[kind]:
            if cv.is_opaque(ax + dx, ay + dy):
                cv.put(ax + dx, ay + dy, tones[tidx])


def seal_canopy_pinholes_and_islets(
    cv: PixelCanvas,
    y_max_canopy: int,
    crevice_color: RGBA,
) -> None:
    """
    Guarantee Keyaki-grade solid canopy topology:
    1) Remove any tiny detached floating leaf specks (< 6px) in `0..y_max_canopy`.
    2) Flood-fill exterior transparency from canvas borders; any unreached transparent
       pixel inside `0..y_max_canopy` is an enclosed pinhole/slit and is sealed with
       `crevice_color` (`tones[0]`).
    """
    visited: set[tuple[int, int]] = set()
    for y in range(0, y_max_canopy + 1):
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
                    if 0 <= nx < cv.w and 0 <= ny <= y_max_canopy:
                        if cv.is_opaque(nx, ny) and (nx, ny) not in visited:
                            visited.add((nx, ny))
                            stack.append((nx, ny))
            if len(comp) < 6:
                for px_i, py_i in comp:
                    cv.erase(px_i, py_i)

    # Exterior flood fill from top/left/right edges
    ext: set[tuple[int, int]] = set()
    q: list[tuple[int, int]] = []
    for x in range(cv.w):
        if not cv.is_opaque(x, 0):
            ext.add((x, 0))
            q.append((x, 0))
    for y in range(y_max_canopy + 1):
        for bx in (0, cv.w - 1):
            if not cv.is_opaque(bx, y) and (bx, y) not in ext:
                ext.add((bx, y))
                q.append((bx, y))
    while q:
        cx_i, cy_i = q.pop()
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = cx_i + ox, cy_i + oy
            if 0 <= nx < cv.w and 0 <= ny <= y_max_canopy:
                if not cv.is_opaque(nx, ny) and (nx, ny) not in ext:
                    ext.add((nx, ny))
                    q.append((nx, ny))

    for y in range(1, y_max_canopy):
        for x in range(1, cv.w - 1):
            if not cv.is_opaque(x, y) and (x, y) not in ext:
                cv.put(x, y, crevice_color)


# ==============================================================================
# Sprite 1: `fm-crop-grape-trellis.png` (4x3 = 64x48px)
# ==============================================================================


def _paint_grape_bunch(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: int,
    top_y: int,
    size: str = "large",
) -> None:
    """
    Sculpt a lush, individual-berry 3/4 hanging purple/burgundy grape cluster (`pink`/`red`/`navy`)
    with woody stem attachment and waxy 1px NW bloom highlights.
    """
    c_stem = pal.c("cedar", 4)
    c_deep = pal.c("navy", 0)
    c_indigo = pal.c("navy", 1)
    c_burg0 = pal.c("red", 0)
    c_plum1 = pal.c("pink", 0)
    c_plum2 = pal.c("pink", 1)
    c_berry = pal.c("pink", 2)
    c_bloom = pal.c("pink", 4)
    c_spec = pal.c("pink", 5)
    c_cool = pal.c("navy", 3)

    # Tiny stem attachment to vine above
    cv.put(cx, top_y - 1, c_stem)

    if size == "large":
        # 10 interlocking 2x2 / 3x2 berries tapering naturally to a single bottom grape
        berries = [
            (cx - 3, top_y, "nw"),
            (cx, top_y, "mid"),
            (cx + 2, top_y + 1, "se"),
            (cx - 4, top_y + 2, "nw"),
            (cx - 1, top_y + 2, "nw"),
            (cx + 1, top_y + 3, "se"),
            (cx - 2, top_y + 5, "nw"),
            (cx + 1, top_y + 5, "se"),
            (cx - 1, top_y + 7, "mid"),
            (cx, top_y + 9, "tip"),
        ]
    elif size == "medium":
        berries = [
            (cx - 2, top_y, "nw"),
            (cx + 1, top_y, "se"),
            (cx - 3, top_y + 2, "nw"),
            (cx, top_y + 2, "mid"),
            (cx + 2, top_y + 2, "se"),
            (cx - 2, top_y + 4, "mid"),
            (cx + 1, top_y + 4, "se"),
            (cx - 1, top_y + 6, "tip"),
        ]
    else:  # "small" rear depth cluster
        berries = [
            (cx - 2, top_y, "mid"),
            (cx + 1, top_y, "se"),
            (cx - 1, top_y + 2, "mid"),
            (cx + 1, top_y + 2, "se"),
            (cx, top_y + 4, "tip"),
        ]

    # Soft dark berry-cluster silhouette backing so berries interlock without gaps
    for bx, by, _ in berries:
        for dy in range(-1, 3):
            for dx in range(-1, 3):
                if abs(dx - 0.5) + abs(dy - 0.5) <= 2.1:
                    cv.put(bx + dx, by + dy, c_deep)

    # Individual 2x2 spherical grapes with NW specular bloom & SE burgundy/navy shadow
    for idx, (bx, by, mode) in enumerate(berries):
        if mode == "nw":
            cv.put(bx, by, c_spec if idx % 2 == 0 else c_bloom)
            cv.put(bx + 1, by, c_berry)
            cv.put(bx, by + 1, c_berry)
            cv.put(bx + 1, by + 1, c_plum1)
        elif mode == "mid":
            cv.put(bx, by, c_bloom)
            cv.put(bx + 1, by, c_plum2)
            cv.put(bx, by + 1, c_cool if idx % 3 == 1 else c_plum2)
            cv.put(bx + 1, by + 1, c_burg0)
        elif mode == "se":
            cv.put(bx, by, c_berry)
            cv.put(bx + 1, by, c_plum1)
            cv.put(bx, by + 1, c_plum1)
            cv.put(bx + 1, by + 1, c_indigo)
        else:  # tip
            cv.put(bx, by, c_bloom)
            cv.put(bx + 1, by, c_plum2)
            cv.put(bx, by + 1, c_plum1)
            cv.put(bx + 1, by + 1, c_deep)


def build_fm_crop_grape_trellis(pal: PaletteBank) -> PixelCanvas:
    """
    1. `fm-crop-grape-trellis.png` (4x3 = 64x48px)
    3/4 timber arbor pergola (`wood`/`cedar` crossbeams & posts with visible top lattice plane!)
    draped in lush vine foliage (`foliage`) and hanging purple/burgundy grape bunches (`pink`/`red`/`navy`).
    """
    cv = PixelCanvas(64, 48, pal)

    # Shorthand material colors
    w0, w1, w2, w3, w4, w5, w6 = [pal.c("wood", i) for i in range(7)]
    c0, c1, c2, c3, c4, c5, c6 = [pal.c("cedar", i) for i in range(7)]
    dw0, dw1, dw2, dw3, dw4, dw5 = [pal.c("darkwood", i) for i in range(6)]
    st0, st1, st2, st3, st4, st5, st6 = [pal.c("stone", i) for i in range(7)]
    sh_core = pal.c("asphalt", 0)
    sh_rim = pal.c("tarmac", 0)

    # ------------------------------------------------------------------
    # 1) 2-Step Opaque Ground Contact Shadow (3/4 pergola footprint + dappled vine shade)
    # ------------------------------------------------------------------
    # Left & right side post-to-post shadow runners
    cv.fill_rect(6, 36, 13, 45, sh_rim)
    cv.fill_rect(7, 37, 12, 44, sh_core)
    cv.fill_rect(50, 36, 58, 45, sh_rim)
    cv.fill_rect(51, 37, 57, 44, sh_core)

    # Rear tie shadow & dappled overhead arbor canopy shadow on soil/grass
    cv.fill_rect(12, 36, 51, 39, sh_rim)
    cv.fill_rect(14, 37, 49, 38, sh_core)
    # Dappled vine shadow oval beneath central arbor (organic scalloped edge, NOT flat bars!)
    cv.paint_shadow_2step(32.0, 41.5, 22.0, 4.2, core_color=sh_core, rim_color=sh_rim, scallop_seed=11)
    # Front post plinth contact shadows
    cv.paint_shadow_2step(8.0, 44.5, 5.2, 2.1, core_color=sh_core, rim_color=sh_rim, scallop_seed=3)
    cv.paint_shadow_2step(55.5, 44.5, 5.5, 2.1, core_color=sh_core, rim_color=sh_rim, scallop_seed=5)

    # ------------------------------------------------------------------
    # 2) Rear Timber Posts, Stone Plinths & Side Trellis Slats (Background Depth)
    # ------------------------------------------------------------------
    for rx in (10, 50):
        # Rear timber post (y=7..34)
        cv.vline(rx, 7, 34, w0)
        cv.vline(rx + 1, 7, 34, w3)
        cv.vline(rx + 2, 7, 34, w2)
        cv.vline(rx + 3, 7, 34, w1)
        cv.vline(rx + 4, 7, 34, w0)
        # Rear beveled stone plinth (y=34..38)
        cv.fill_rect(rx - 1, 34, rx + 5, 38, st0)
        cv.hline(rx, rx + 4, 34, st4)
        cv.fill_rect(rx, 35, rx + 3, 37, st2)
        cv.vline(rx + 4, 35, 37, st1)

    # Side horizontal trellis laths connecting front posts (x=6..10, 53..57) to rear posts
    for sy in (22, 27, 32):
        # Left side lath receding up-right from front post (x=8) to rear post (x=11)
        cv.line(8, sy + 2, 11, sy, w3)
        cv.line(8, sy + 3, 11, sy + 1, w1)
        # Right side lath receding up-left from front post (x=54) to rear post (x=51)
        cv.line(54, sy + 2, 51, sy, w3)
        cv.line(54, sy + 3, 51, sy + 1, w1)

    # Rear longitudinal header beam (y=5..8, x=5..58)
    cv.fill_rect(5, 5, 58, 8, w0)
    cv.hline(6, 57, 5, c5)
    cv.hline(6, 57, 6, w4)
    cv.hline(6, 57, 7, w2)
    # Chamfered pergola beam end-tails on rear header
    cv.put(4, 6, w0)
    cv.put(5, 8, TRANSPARENT)
    cv.put(59, 6, w0)
    cv.put(58, 8, TRANSPARENT)

    # ------------------------------------------------------------------
    # 3) 3/4 Top Pergola Lattice Plane (Rafters + Purlin Grid y=2..19 — 35% visible top!)
    # ------------------------------------------------------------------
    # Longitudinal purlin slats across the 3/4 roof plane (y=8..9, y=11..12, y=14..15)
    for py in (8, 11, 14):
        cv.hline(4, 59, py, c4)
        cv.hline(4, 59, py + 1, w2)
        cv.put(3, py, w0)
        cv.put(3, py + 1, w0)
        cv.put(60, py, w0)
        cv.put(60, py + 1, w0)

    # 8 Transverse rafters spanning from rear overhang (y=2) forward to front eave (y=19)
    # Slight 3/4 perspective splay from center x=31.5 so the top plane reads unmistakably!
    rafter_specs = [
        (8, 6),    # (rear_x, front_x)
        (15, 14),
        (22, 21),
        (29, 29),
        (35, 35),
        (42, 43),
        (49, 50),
        (55, 57),
    ]
    for rx_top, rx_bot in rafter_specs:
        for y in range(2, 20):
            t = (y - 2) / 17.0
            cx_r = int(round(rx_top * (1.0 - t) + rx_bot * t))
            if y == 2:
                # Top end-cap of rear rafter tail
                cv.put(cx_r - 1, y, w0)
                cv.put(cx_r, y, c5)
                cv.put(cx_r + 1, y, c4)
                cv.put(cx_r + 2, y, w0)
            elif y < 18:
                # 3/4 top face of rafter: bright sunlit cedar top + dark side edge
                cv.put(cx_r - 1, y, w1)
                cv.put(cx_r, y, c6 if y < 10 else c5)
                cv.put(cx_r + 1, y, c4)
                cv.put(cx_r + 2, y, w1)
            else:
                # Front notched rafter end-grain overhanging front header beam!
                cv.put(cx_r - 1, y, w0)
                cv.put(cx_r, y, c6 if y == 18 else c3)
                cv.put(cx_r + 1, y, c5 if y == 18 else w2)
                cv.put(cx_r + 2, y, w0)

    # Front main longitudinal header beam (y=15..19, x=2..61) with scrolled pergola tails
    cv.fill_rect(2, 15, 61, 19, w0)
    cv.hline(3, 60, 15, c6)  # crisp sunlit top plane of front header
    cv.hline(3, 60, 16, c4)  # upper front fascia
    cv.hline(3, 60, 17, w4)  # mid wood grain fascia
    cv.hline(4, 59, 18, w2)  # lower bevel
    # Decorative stepped pergola tail notch at left (x=2..4) and right (x=59..61)
    cv.erase(2, 18)
    cv.erase(2, 19)
    cv.erase(3, 19)
    cv.erase(61, 18)
    cv.erase(61, 19)
    cv.erase(60, 19)
    # Re-stamp crisp front rafter end-caps protruding over the front header at y=17..19
    for _, rx_bot in rafter_specs:
        cv.fill_rect(rx_bot - 1, 17, rx_bot + 2, 19, w0)
        cv.put(rx_bot, 17, c6)
        cv.put(rx_bot + 1, 17, c5)
        cv.put(rx_bot, 18, c4)
        cv.put(rx_bot + 1, 18, w3)

    # ------------------------------------------------------------------
    # 4) Hanging Purple/Burgundy Grape Bunches (Rear & Mid Layer Under Arbor, y=18..34)
    # ------------------------------------------------------------------
    # Rear slightly tucked bunches for lush 3D orchard depth
    _paint_grape_bunch(cv, pal, 20, 20, "small")
    _paint_grape_bunch(cv, pal, 33, 21, "small")
    _paint_grape_bunch(cv, pal, 44, 20, "small")

    # Main foreground/midground lush hanging bunches
    _paint_grape_bunch(cv, pal, 15, 19, "large")
    _paint_grape_bunch(cv, pal, 24, 18, "medium")
    _paint_grape_bunch(cv, pal, 29, 20, "large")
    _paint_grape_bunch(cv, pal, 38, 18, "large")
    _paint_grape_bunch(cv, pal, 48, 19, "medium")

    # ------------------------------------------------------------------
    # 5) Front Timber Posts, Knee Braces, Stone Footings & Climbing Vine Trunks
    # ------------------------------------------------------------------
    # Diagonal timber knee braces under front header beam
    for step in range(5):
        # Left brace: from post (x=9, y=24) up-right to header (x=13, y=20)
        cv.put(9 + step, 24 - step, c4)
        cv.put(9 + step, 25 - step, w2)
        cv.put(9 + step, 26 - step, w0)
        # Right brace: from post (x=54, y=24) up-left to header (x=50, y=20)
        cv.put(54 - step, 24 - step, c3)
        cv.put(54 - step, 25 - step, w2)
        cv.put(54 - step, 26 - step, w0)

    for px in (5, 54):
        # Sturdy 5px-wide 3/4 front timber post (y=19..40)
        cv.vline(px, 19, 40, w0)
        cv.vline(px + 1, 19, 40, c5)  # sunlit NW arris
        cv.vline(px + 2, 19, 40, c4)  # warm cedar face
        cv.vline(px + 3, 19, 40, w3)  # 3/4 right shaded side plane
        cv.vline(px + 4, 19, 40, w0)  # soft wood[0] contour
        # Subtle wood grain knots
        cv.put(px + 2, 25, w3)
        cv.put(px + 2, 33, w3)
        cv.put(px + 1, 29, c4)

        # Carved 3/4 stone masonry footing block (y=39..45)
        cv.fill_rect(px - 1, 39, px + 5, 45, st0)
        cv.hline(px, px + 4, 39, st6)  # 3/4 stone cap top highlight
        cv.hline(px, px + 4, 40, st5)  # 3/4 stone top plane
        cv.fill_rect(px, 41, px + 2, 44, st4)  # sunlit front stone face
        cv.vline(px + 3, 41, 44, st3)
        cv.vline(px + 4, 41, 44, st1)  # 3/4 right stone side shadow
        cv.put(px + 1, 42, st3)

    # Gnarled woody grapevine trunks climbing around both front posts!
    left_vine_pts = [
        (10, 43), (10, 41), (9, 39), (8, 37), (7, 35), (7, 33),
        (8, 31), (9, 29), (9, 27), (8, 25), (8, 23), (9, 21), (10, 19),
    ]
    for vx, vy in left_vine_pts:
        cv.put(vx, vy, dw4)
        cv.put(vx + 1, vy, dw2)
        cv.put(vx + 1, vy + 1, dw0)
    right_vine_pts = [
        (53, 43), (53, 41), (54, 39), (55, 37), (56, 35), (56, 33),
        (55, 31), (54, 29), (54, 27), (55, 25), (55, 23), (54, 21), (53, 19),
    ]
    for vx, vy in right_vine_pts:
        cv.put(vx, vy, dw4)
        cv.put(vx + 1, vy, dw1)

    # Small rustic harvest basket filled with purple grapes beside right post (x=45..52, y=38..45)
    cv.fill_rect(45, 40, 52, 45, w0)
    cv.hline(46, 51, 40, pal.c("straw", 5))
    cv.hline(46, 51, 41, c4)
    for bx in range(46, 52):
        cv.put(bx, 42, pal.c("straw", 4 if bx % 2 == 0 else 2))
        cv.put(bx, 43, c3 if bx % 2 == 1 else w3)
        cv.put(bx, 44, w2)
    # Harvested grapes heaped in basket top (y=38..40)
    for gx, gy, gc in (
        (46, 39, pal.c("pink", 2)), (47, 38, pal.c("pink", 4)), (48, 39, pal.c("pink", 1)),
        (49, 38, pal.c("pink", 5)), (50, 39, pal.c("pink", 2)), (51, 39, pal.c("red", 0)),
        (48, 38, pal.c("navy", 1)), (50, 38, pal.c("pink", 3)),
    ):
        cv.put(gx, gy, gc)

    # ------------------------------------------------------------------
    # 6) Lush Multi-Cluster Grapevine Canopy Draped Across Pergola Roof
    #    (Leaves outer rafters/corners visibly exposed so 3/4 lattice roof reads!)
    # ------------------------------------------------------------------
    leaf_tones = [
        pal.c("foliage", 0),
        pal.c("foliage", 1),
        pal.c("foliage", 2),
        pal.c("foliage", 3),
        pal.c("foliage", 4),
        pal.c("foliage", 5),
    ]
    nw_out = pal.c("foliage", 2)
    se_out = pal.c("foliage", 0)

    # 7 overlapping vine-leaf clusters draped diagonally & scalloped across x=10..54, y=3..20
    vine_clusters = [
        (20.0, 8.0, 7.5, 4.6, 21),
        (32.0, 7.2, 8.2, 4.8, 37),
        (43.5, 8.5, 7.2, 4.5, 53),
        (14.5, 13.5, 6.8, 4.4, 71),
        (25.5, 13.0, 7.8, 4.8, 89),
        (37.5, 12.8, 7.8, 4.8, 107),
        (48.0, 14.0, 6.5, 4.2, 131),
    ]
    for cx_v, cy_v, rx_v, ry_v, vseed in vine_clusters:
        sculpt_canopy_cluster(
            cv,
            cx_v,
            cy_v,
            rx_v,
            ry_v,
            leaf_tones,
            seed=vseed,
            nw_outline=nw_out,
            se_outline=se_out,
            crevice_lip=True,
        )

    # Bright sunlit NW grape-leaf highlights (`foliage[6]`) & trailing vine tendrils
    f6 = pal.c("foliage", 6)
    f5 = pal.c("foliage", 5)
    f3 = pal.c("foliage", 3)
    f1 = pal.c("foliage", 1)
    for hx, hy in (
        (17, 5), (18, 5), (16, 6), (29, 4), (30, 4), (28, 5), (31, 5),
        (41, 6), (42, 6), (12, 11), (13, 11), (23, 10), (24, 10), (22, 11),
        (35, 10), (36, 10), (46, 12), (47, 12),
    ):
        if cv.is_opaque(hx, hy):
            cv.put(hx, hy, f6)
            if cv.is_opaque(hx + 1, hy):
                cv.put(hx + 1, hy, f5)

    # Hanging curly vine tendrils & serrated front vine leaves overlapping the top of grape stems
    tendrils = [
        (11, 18), (11, 19), (12, 20), (11, 21),
        (22, 18), (22, 19), (21, 20),
        (34, 18), (34, 19), (35, 20),
        (51, 18), (52, 19), (51, 20), (52, 21),
    ]
    for tx, ty in tendrils:
        cv.put(tx, ty, f5 if ty % 2 == 0 else f3)
        cv.put(tx + 1, ty, f1, only_if_empty=True)

    return cv


# ==============================================================================
# Sprite 2: `fm-tree-apple-orchard.png` (3x4 = 48x64px, `tree-boulevard`)
# ==============================================================================


def _stamp_glossy_apple(
    cv: PixelCanvas, pal: PaletteBank, x: int, y: int, *, variant: int = 0
) -> None:
    """
    Stamp a crisp 4x4 / 4x5 orchard crimson apple nestled into a dark leaf cup:
    - Recessed leaf-shadow cup (`foliage[0]`) so the fruit sits IN the canopy, not pasted flat
    - Tiny `wood[3]` stem + `foliage[5]` sprout leaf
    - Glossy `red[1..4]` + warm `orange[4]` sun-cheek + 1px `white[6]` specular shine!
    """
    f0 = pal.c("foliage", 0)
    f5 = pal.c("foliage", 5)
    stem = pal.c("wood", 4)
    r0 = pal.c("red", 0)
    r1 = pal.c("red", 1)
    r2 = pal.c("red", 2)
    r3 = pal.c("red", 3)
    r4 = pal.c("red", 4)
    or4 = pal.c("orange", 4)
    shine = pal.c("white", 6)

    # Subtle 1px leaf-pocket recess around bottom/right of apple
    for dx, dy in ((0, 4), (1, 4), (2, 4), (3, 3), (4, 1), (4, 2), (-1, 2)):
        if cv.is_opaque(x + dx, y + dy):
            cv.put(x + dx, y + dy, f0)

    # Stem + tiny bright leaf at crown calyx
    cv.put(x + 1, y - 1, stem)
    if variant % 2 == 0:
        cv.put(x + 2, y - 1, f5)
    else:
        cv.put(x, y - 1, f5)

    # 4x4 rounded crimson apple body
    apple_rows = [
        [r3, r1, r3, r2],
        [r3, shine, or4 if variant % 3 == 0 else r4, r2],
        [r3, r4 if variant % 2 == 0 else or4, r3, r1],
        [r1, r2, r1, r0],
    ]
    for dy, row in enumerate(apple_rows):
        for dx, col in enumerate(row):
            # Rounded top corners on 1px silhouette if needed, keep crisp heart-apple shape
            cv.put(x + dx, y + dy, col)
    # Soften bottom-left / bottom-right corners into deep red contour
    cv.put(x, y + 3, f0 if cv.is_opaque(x - 1, y + 3) else r0)
    cv.put(x + 3, y + 3, f0 if cv.is_opaque(x + 4, y + 3) else r0)


def build_fm_tree_apple_orchard(pal: PaletteBank) -> PixelCanvas:
    """
    2. `fm-tree-apple-orchard.png` (3x4 = 48x64px, `--urban-class tree-boulevard`)
    Gnarled orchard trunk (`wood`/`darkwood`), 8 rich multi-layered green leaf clusters
    (`foliage`/`lawn`) studded with 12 glossy crimson apples (`red`/`orange`/`white` 1px shine),
    plus wicker apple basket at root!
    """
    cv = PixelCanvas(48, 64, pal)

    dw0, dw1, dw2, dw3, dw4, dw5 = [pal.c("darkwood", i) for i in range(6)]
    w0, w1, w2, w3, w4, w5, w6 = [pal.c("wood", i) for i in range(7)]
    c3, c4, c5 = pal.c("cedar", 3), pal.c("cedar", 4), pal.c("cedar", 5)
    st1, st2, st3, st4, st5 = [pal.c("straw", i) for i in range(1, 6)]

    # ------------------------------------------------------------------
    # 1) 2-Step Opaque Ground Shadow (Keyaki-anchored y=52..62, x=7..42)
    # ------------------------------------------------------------------
    cv.paint_shadow_2step(24.5, 57.0, 16.5, 4.6, scallop_seed=19)
    # Extra basket contact shadow bulge on right side of root
    cv.paint_shadow_2step(34.5, 58.0, 6.8, 2.8, scallop_seed=23)

    # ------------------------------------------------------------------
    # 2) Gnarled Orchard Trunk, Root Flare & Forked Boughs (`wood`/`darkwood`)
    # ------------------------------------------------------------------
    # Root flare & 3 organic gnarled root toes (y=51..58, x=15..30)
    root_rows = [
        # x=15..30 (width 16), y=50..58
        ".....0454310....",  # y=50
        ".....0454320....",  # y=51
        "....045543210...",  # y=52
        "...03554332210..",  # y=53
        "..0354323432110.",  # y=54
        ".035420134310210",  # y=55
        "034310..0320.010",  # y=56
        "0210.....010..0.",  # y=57
    ]
    trunk_legend = {
        "0": dw0,
        "1": dw2,
        "2": dw4,
        "3": w3,
        "4": w4,
        "5": w5,
        "6": c4,
    }
    cv.stamp_ascii(15, 50, root_rows, trunk_legend)

    # Main gnarled trunk shaft (y=38..49, x=18..28) with natural slight curve & bark knot hole!
    trunk_shaft = [
        "045310..03210",  # y=38: forked left & right orchard boughs!
        ".045310034210",  # y=39
        "..0454234310.",  # y=40
        "...055433210.",  # y=41
        "...056432210.",  # y=42
        "...045410310.",  # y=43: dark bark knot hole at center-right!
        "...045301310.",  # y=44
        "...056433210.",  # y=45
        "...055432210.",  # y=46
        "...04543310..",  # y=47
        "...04554310..",  # y=48
        "...04554320..",  # y=49
    ]
    cv.stamp_ascii(17, 38, trunk_shaft, trunk_legend)

    # Upper bough branches reaching into canopy crevices (visible in deep leaf gaps!)
    cv.line(18, 38, 13, 33, dw3)
    cv.line(19, 38, 14, 33, w4)
    cv.line(27, 38, 33, 33, dw3)
    cv.line(26, 38, 32, 33, w3)

    # ------------------------------------------------------------------
    # 3) 8 Rich Multi-Layered Green Leaf Clusters (Keyaki Canopy Grammar!)
    # ------------------------------------------------------------------
    canopy_tones = [
        pal.c("foliage", 0),  # [0] deep cool crevice
        pal.c("foliage", 1),  # [1] dark under-cluster shadow
        pal.c("foliage", 2),  # [2] rich orchard shadow green
        pal.c("lawn", 2),     # [3] mid leaf pocket (#3d7b39)
        pal.c("foliage", 4),  # [4] sunlit leaf body (#4b8c3c)
        pal.c("foliage", 5),  # [5] bright NW crown leaf (#73b83e)
    ]
    nw_out = pal.c("lawn", 1)     # #2f6a36 Keyaki-exact NW sunlit perimeter contour!
    se_out = pal.c("foliage", 0)  # #0e2024 deep SE shadow contour

    # Painted back-to-front so overhanging upper clusters cast deep `foliage[0..1]` crevices!
    apple_clusters = [
        # (cx, cy, rx, ry, seed, crevice_lip)
        (14.0, 32.5, 10.2, 7.2, 101, False),  # 1. Lower-left overhanging skirt lobe
        (34.5, 33.0, 10.0, 7.0, 113, False),  # 2. Lower-right overhanging skirt lobe
        (24.0, 34.5, 8.8, 6.2, 127, True),    # 3. Lower-center bough apron above trunk fork
        (11.5, 22.5, 8.0, 7.2, 137, True),    # 4. Mid-left sunlit outer bough
        (37.0, 23.5, 8.4, 7.2, 149, True),    # 5. Mid-right outer bough
        (16.0, 13.5, 8.8, 6.8, 163, True),    # 6. Upper-left sunlit shoulder cluster
        (32.5, 14.5, 8.8, 6.8, 179, True),    # 7. Upper-right shoulder cluster
        (24.0, 8.5, 8.4, 6.6, 197, True),     # 8. Top crown apex cluster (y=2..15)
        # Central heart cluster tying mid-crown together (zero interior holes!)
        (24.0, 22.0, 10.8, 8.2, 211, True),
    ]
    for cx_c, cy_c, rx_c, ry_c, cseed, clip in apple_clusters:
        sculpt_canopy_cluster(
            cv,
            cx_c,
            cy_c,
            rx_c,
            ry_c,
            canopy_tones,
            seed=cseed,
            nw_outline=nw_out,
            se_outline=se_out,
            crevice_lip=clip,
        )
    seal_canopy_pinholes_and_islets(cv, 40, canopy_tones[0])

    # Extra crisp Keyaki leaf-blade tuft accents & sunlit `foliage[6]` crown glints
    stamp_leaf_tuft_accents(
        cv,
        [
            (21, 4, "crown_nw"),
            (12, 10, "crown_nw"),
            (30, 11, "crown_ne"),
            (7, 19, "crown_nw"),
            (20, 17, "crown_nw"),
            (27, 19, "mid_lobe"),
            (35, 20, "crown_ne"),
            (10, 29, "mid_lobe"),
            (22, 31, "mid_lobe"),
            (32, 30, "mid_lobe"),
            (18, 26, "crevice_arc"),
            (29, 27, "crevice_arc"),
            (23, 15, "crevice_arc"),
        ],
        canopy_tones,
    )
    f6 = pal.c("foliage", 6)
    for gx, gy in (
        (21, 3), (22, 3), (20, 4), (11, 9), (12, 9), (10, 10),
        (6, 18), (7, 18), (19, 16), (20, 16), (9, 28), (10, 28),
    ):
        if cv.is_opaque(gx, gy):
            cv.put(gx, gy, f6)

    # Re-expose tiny glimpses of dark woody boughs in deep lower canopy notch for realism
    for bx, by, bc in (
        (20, 36, dw2), (21, 37, w3), (26, 37, dw2), (27, 36, dw1),
        (19, 27, dw1), (20, 28, dw2), (29, 26, dw1),
    ):
        cv.put(bx, by, bc)

    # ------------------------------------------------------------------
    # 4) 12 Glossy Crimson Apples Studded Organically Across the 8 Leaf Clusters
    # ------------------------------------------------------------------
    apple_coords = [
        (22, 6),   # 1. Crown apex apple
        (13, 12),  # 2. Upper-left shoulder apple
        (31, 12),  # 3. Upper-right shoulder apple
        (22, 15),  # 4. Upper-heart apple
        (7, 21),   # 5. Far-left bough apple
        (16, 21),  # 6. Mid-left pocket apple
        (27, 20),  # 7. Mid-right heart apple
        (37, 22),  # 8. Far-right bough apple
        (21, 26),  # 9. Center-lower heart apple
        (11, 31),  # 10. Lower-left skirt apple
        (25, 32),  # 11. Lower-center skirt apple
        (34, 31),  # 12. Lower-right skirt apple
    ]
    for idx, (ax, ay) in enumerate(apple_coords):
        _stamp_glossy_apple(cv, pal, ax, ay, variant=idx)

    # ------------------------------------------------------------------
    # 5) 3/4 Woven Wicker Apple Basket at Root + Fallen Apples (`x=28..40, y=47..59`)
    # ------------------------------------------------------------------
    r1 = pal.c("red", 1)
    r2 = pal.c("red", 2)
    r3 = pal.c("red", 3)
    r4 = pal.c("red", 4)
    or4 = pal.c("orange", 4)
    wh6 = pal.c("white", 6)
    f4 = pal.c("foliage", 4)

    # Arched wicker handle rising above the heaped apples (x=32..36, y=46..49)
    basket_rows = [
        "....04540....",  # y=46: arched wicker handle top
        "...040.030...",  # y=47: handle sides
        "..03AB6CD20..",  # y=48: heaped crimson & golden-blush apples in 3/4 basket mouth!
        ".04BCAB6DC30.",  # y=49: brimming apple pile + 1px shines (`6`) + green leaf (`E`)
        "0455455455420",  # y=50: braided 3/4 front wicker rim (sunlit straw)
        "0324324324310",  # y=51: recessed rim collar
        ".04353435210.",  # y=52: woven cross-hatch wicker belly row 1
        ".03534353210.",  # y=53: woven cross-hatch wicker belly row 2
        ".04343432210.",  # y=54: woven cross-hatch wicker belly row 3
        "..034343210..",  # y=55: tapered wicker base
        "..002221100..",  # y=56: braided bottom foot ring resting on shadow
    ]
    basket_legend = {
        "0": w0,
        "1": w2,
        "2": c3,
        "3": st2,
        "4": st4,
        "5": st5,
        "6": wh6,
        "A": r2,
        "B": r3,
        "C": r4,
        "D": or4,
        "E": f4,
    }
    cv.stamp_ascii(28, 46, basket_rows, basket_legend)
    cv.put(31, 48, f4)  # tiny green apple leaf tucked in basket

    # One fallen ripe red apple resting on the left side of the root shadow (x=11..13, y=55..57)
    cv.put(11, 55, r3)
    cv.put(12, 55, wh6)
    cv.put(13, 55, r2)
    cv.put(11, 56, r3)
    cv.put(12, 56, or4)
    cv.put(13, 56, r1)
    cv.put(12, 54, c4)

    return cv


# ==============================================================================
# Sprite 3: `fm-tree-peach-blossom.png` (3x4 = 48x64px, `tree-boulevard`)
# ==============================================================================


def _stamp_ripe_peach(
    cv: PixelCanvas, pal: PaletteBank, x: int, y: int, *, variant: int = 0
) -> None:
    """
    Stamp a plump 4x4 blush-pink / golden-apricot ripe cleft peach (`pink`/`orange`/`yellow`)
    with tender emerald leaf sprout and dark blossom-pocket recess so it pops cleanly!
    """
    p0 = pal.c("pink", 0)
    p2 = pal.c("pink", 2)
    p3 = pal.c("pink", 3)
    p4 = pal.c("pink", 4)
    r3 = pal.c("red", 3)
    or3 = pal.c("orange", 3)
    or4 = pal.c("orange", 4)
    or5 = pal.c("orange", 5)
    y4 = pal.c("yellow", 4)
    y5 = pal.c("yellow", 5)
    wh6 = pal.c("white", 6)
    f1 = pal.c("foliage", 1)
    f4 = pal.c("foliage", 4)
    f5 = pal.c("foliage", 5)

    # Subtle blossom-crevice shadow cup around peach so fruit reads distinctly against pink petals
    for dx, dy in ((-1, 1), (-1, 2), (4, 1), (4, 2), (0, 4), (1, 4), (2, 4), (3, 3)):
        if cv.is_opaque(x + dx, y + dy):
            cv.put(x + dx, y + dy, p0)

    # Twin emerald peach leaves cradling top of fruit
    cv.put(x, y - 1, f5)
    cv.put(x + 1, y - 1, f4)
    cv.put(x + 2, y - 1, f1 if variant % 2 == 0 else f5)

    # Golden-apricot + rose-blush cleft peach (characteristic vertical crease + pointed tip)
    peach_rows = [
        [y5, r3, or5, p3],
        [wh6 if variant % 2 == 0 else y5, or5, p4, r3],
        [or4, y4, r3, p2],
        [p0, or3, r3, p0],
    ]
    for dy, row in enumerate(peach_rows):
        for dx, col in enumerate(row):
            cv.put(x + dx, y + dy, col)
    # Characteristic pointed honey-peach tip at bottom center
    cv.put(x + 1, y + 4, p2)
    cv.put(x + 2, y + 4, p0)


def build_fm_tree_peach_blossom(pal: PaletteBank) -> PixelCanvas:
    """
    3. `fm-tree-peach-blossom.png` (3x4 = 48x64px, `--urban-class tree-boulevard`)
    Graceful dark bark trunk & branches (`darkwood`) crowned by 8 billowy spring pink
    blossom clusters (`pink`/`red`/`white`) and blush-pink/gold ripe peaches (`pink`/`orange`),
    fallen petals on ground shadow.
    """
    cv = PixelCanvas(48, 64, pal)

    dw0, dw1, dw2, dw3, dw4, dw5 = [pal.c("darkwood", i) for i in range(6)]
    ch1, ch2, ch3, ch4 = [pal.c("cha", i) for i in range(1, 5)]
    p0, p1, p2, p3, p4, p5 = [pal.c("pink", i) for i in range(6)]
    mp0, mp1 = pal.c("maple", 0), pal.c("maple", 1)
    wh5, wh6 = pal.c("white", 5), pal.c("white", 6)

    # ------------------------------------------------------------------
    # 1) 2-Step Opaque Ground Shadow + Fallen Blossom Petals (y=52..62)
    # ------------------------------------------------------------------
    cv.paint_shadow_2step(24.0, 57.0, 16.2, 4.5, scallop_seed=31)

    # ------------------------------------------------------------------
    # 2) Graceful Sweeping Dark Prunus Bark Trunk & Lenticel Bands (`darkwood`/`cha`)
    # ------------------------------------------------------------------
    # Distinct graceful S-curve posture (leans gently left then sweeps right into boughs)
    peach_trunk = [
        # x=15..32 (width 18), y=37..58
        "..03420....03420..",  # y=37: wide graceful forked dark-bark boughs
        "...03420..034310..",  # y=38
        "....04530035310...",  # y=39
        ".....045434310....",  # y=40
        ".....04643210.....",  # y=41: horizontal Prunus bark lenticel (`6`)
        "....04543210......",  # y=42: graceful sweep left
        "....04532610......",  # y=43: lenticel band
        "....04643210......",  # y=44
        ".....0453210......",  # y=45
        ".....04546210.....",  # y=46: sweep back toward root flare
        ".....04643210.....",  # y=47
        ".....045432210....",  # y=48
        "....0455432210....",  # y=49
        "....0465433210....",  # y=50
        "...03554323210....",  # y=51
        "..0354321243210...",  # y=52
        ".034321002432210..",  # y=53
        "034310...03421210.",  # y=54
        "0210......0210.010",  # y=55
        ".0.........00...0.",  # y=56
    ]
    bark_legend = {
        "0": dw0,
        "1": dw1,
        "2": dw2,
        "3": dw3,
        "4": dw4,
        "5": dw5,
        "6": ch4,  # warm cherry/peach bark lenticel highlight
    }
    cv.stamp_ascii(15, 37, peach_trunk, bark_legend)

    #Sweeping dark upper branches reaching outward before blossom clusters are layered
    cv.line(18, 37, 11, 30, dw2)
    cv.line(19, 37, 12, 30, dw4)
    cv.line(28, 37, 36, 30, dw2)
    cv.line(27, 37, 35, 30, dw3)

    # ------------------------------------------------------------------
    # 3) 8 Billowy Spring Pink Blossom Clusters (Keyaki Canopy Grammar in Pink/White!)
    # ------------------------------------------------------------------
    blossom_tones = [
        p0,   # [0] #3c1c38 deepest plum-petal crevice
        p1,   # [1] #6a3050 deep rose under-bough shadow
        p2,   # [2] #984c6a rich dusty-rose mid shadow
        p3,   # [3] #c47088 warm spring blossom midtone
        p4,   # [4] #e09aa8 sunlit petal pink
        p5,   # [5] #f4c8cc bright shell-pink crown petal
    ]
    nw_blossom_out = p2   # soft rose contour on sunlit NW blossom scallops
    se_blossom_out = mp0  # #2c1024 deep plum-crimson contour on shadowed SE edge

    # Distinct airy, billowy spreading Prunus silhouette (8 outer clusters + central heart)
    peach_clusters = [
        (13.0, 31.5, 9.8, 6.8, 307, False),   # 1. Lower-left weeping blossom bough
        (35.0, 32.0, 9.8, 6.8, 317, False),   # 2. Lower-right weeping blossom bough
        (24.0, 32.5, 9.6, 6.6, 331, True),    # 3. Lower-center blossom skirt
        (10.5, 22.0, 8.2, 7.4, 163, True),    # 4. Mid-far-left billowing cloud (smooth scalloped shoulder)
        (37.5, 22.5, 8.2, 7.4, 179, True),    # 5. Mid-far-right billowing cloud (smooth scalloped shoulder)
        (15.5, 13.0, 9.2, 7.0, 373, True),    # 6. Upper-left crown cloud
        (32.5, 13.5, 9.2, 7.0, 389, True),    # 7. Upper-right crown cloud
        (24.0, 8.0, 8.4, 6.4, 401, True),     # 8. High spring apex cloud (y=2..14)
        (24.0, 21.5, 11.6, 8.8, 419, True),   # Central lush blossom heart (zero interior slits!)
    ]
    for cx_b, cy_b, rx_b, ry_b, bseed, clip in peach_clusters:
        sculpt_canopy_cluster(
            cv,
            cx_b,
            cy_b,
            rx_b,
            ry_b,
            blossom_tones,
            seed=bseed,
            nw_outline=nw_blossom_out,
            se_outline=se_blossom_out,
            crevice_lip=clip,
        )
    seal_canopy_pinholes_and_islets(cv, 39, blossom_tones[0])
    stamp_leaf_tuft_accents(
        cv,
        [
            (21, 4, "crown_nw"),
            (12, 10, "crown_nw"),
            (30, 10, "crown_ne"),
            (7, 19, "crown_nw"),
            (20, 16, "crown_nw"),
            (27, 19, "mid_lobe"),
            (35, 19, "crown_ne"),
            (11, 28, "mid_lobe"),
            (22, 29, "mid_lobe"),
            (32, 29, "mid_lobe"),
            (18, 25, "crevice_arc"),
            (29, 26, "crevice_arc"),
        ],
        blossom_tones,
    )

    # Crisp 4-petal / 5-petal sunlit white-pink blossom florets (`white[6]`, `white[5]`, `red[2]` stamen)
    stamen = pal.c("red", 2)
    floret_centers = [
        (22, 4), (25, 6), (14, 9), (18, 11), (30, 9), (34, 12),
        (7, 18), (11, 21), (20, 16), (25, 18), (36, 18), (40, 21),
        (10, 29), (15, 31), (23, 29), (33, 29), (38, 31),
    ]
    for fx, fy in floret_centers:
        if cv.is_opaque(fx, fy):
            cv.put(fx, fy, stamen)
            for ox, oy, pc in ((-1, 0, wh6), (0, -1, wh6), (1, 0, wh5), (0, 1, p5)):
                if cv.is_opaque(fx + ox, fy + oy):
                    cv.put(fx + ox, fy + oy, pc)

    # Graceful dark bark branch glimpses peeking through deep blossom crevices!
    branch_peeks = [
        # Left inner bough fork peeking at y=25..28, x=15..19
        (15, 25, dw2), (16, 26, dw3), (17, 27, dw4), (18, 28, dw2),
        (16, 27, dw1), (17, 28, dw1),
        # Right inner bough fork peeking at y=24..27, x=29..33
        (33, 24, dw2), (32, 25, dw3), (31, 26, dw4), (30, 27, dw2),
        (32, 26, dw1), (31, 27, dw1),
        # Upper fork peek at y=14..16, x=23..25
        (23, 15, dw2), (24, 16, dw3), (25, 15, dw1),
    ]
    for bx, by, bc in branch_peeks:
        cv.put(bx, by, bc)

    # Small tender spring leaf shoots (`foliage[2..5]`) tucked at cluster edges for botanical life
    f2, f4, f5 = pal.c("foliage", 2), pal.c("foliage", 4), pal.c("foliage", 5)
    leaf_sprigs = [
        (11, 14), (27, 13), (6, 24), (19, 23), (31, 22), (41, 25), (17, 34), (30, 34),
    ]
    for lx, ly in leaf_sprigs:
        if cv.is_opaque(lx, ly):
            cv.put(lx, ly, f5)
            if cv.is_opaque(lx + 1, ly):
                cv.put(lx + 1, ly, f4)
            if cv.is_opaque(lx + 1, ly + 1):
                cv.put(lx + 1, ly + 1, f2)

    # ------------------------------------------------------------------
    # 4) 9 Blush-Pink / Gold Ripe Cleft Peaches (`pink`/`orange`/`yellow`)
    # ------------------------------------------------------------------
    peach_coords = [
        (20, 8),   # 1. Crown peach
        (12, 14),  # 2. Upper-left peach
        (29, 14),  # 3. Upper-right peach
        (8, 22),   # 4. Mid-left outer peach
        (21, 20),  # 5. Central heart peach
        (35, 22),  # 6. Mid-right outer peach
        (13, 30),  # 7. Lower-left bough peach
        (24, 31),  # 8. Lower-center peach
        (33, 30),  # 9. Lower-right bough peach
    ]
    for idx, (px_c, py_c) in enumerate(peach_coords):
        _stamp_ripe_peach(cv, pal, px_c, py_c, variant=idx)

    # ------------------------------------------------------------------
    # 5) Scattered Fallen Pink & White Blossom Petals Across Ground Shadow!
    # ------------------------------------------------------------------
    petal_spots = [
        (11, 56, p5), (12, 56, p3),
        (15, 58, wh5), (16, 58, p4),
        (19, 59, p4),
        (22, 58, p5), (23, 58, p3),
        (27, 57, wh6), (28, 57, p4),
        (31, 59, p5), (32, 59, p3),
        (35, 56, p4), (36, 56, p2),
        (38, 58, p5),
        (13, 54, p4),
        (33, 54, wh5),
    ]
    for sx, sy, scol in petal_spots:
        cv.put(sx, sy, scol)

    # Two drifting airborne petals falling gently beside the trunk (`y=43, y=48`)
    cv.put(12, 43, p5)
    cv.put(13, 43, p3)
    cv.put(34, 47, wh5)
    cv.put(35, 47, p4)

    return cv


# ==============================================================================
# Sprite 4: `fm-prop-scarecrow.png` (2x3 = 32x48px)
# ==============================================================================


def build_fm_prop_scarecrow(pal: PaletteBank) -> PixelCanvas:
    """
    4. `fm-prop-scarecrow.png` (2x3 = 32x48px)
    Charming straw-hatted scarecrow (`straw`/`yellow`) in patched blue denim overalls &
    plaid red shirt (`blue`/`red`) on crossed wooden pole, with a perched black crow (`kuro`)
    on its outstretched arm & straw tufts.
    """
    cv = PixelCanvas(32, 48, pal)

    # Material ramps
    st0, st1, st2, st3, st4, st5 = [pal.c("straw", i) for i in range(6)]
    y2, y3, y4, y5 = [pal.c("yellow", i) for i in range(2, 6)]
    w0, w1, w2, w3, w4, w5 = [pal.c("wood", i) for i in range(6)]
    c4, c5 = pal.c("cedar", 4), pal.c("cedar", 5)
    dw0, dw1, dw2 = pal.c("darkwood", 0), pal.c("darkwood", 1), pal.c("darkwood", 2)
    so1, so2, so3, so4 = [pal.c("soil", i) for i in range(1, 5)]
    cr2, cr3, cr4, cr5 = [pal.c("cream", i) for i in range(2, 6)]
    r0, r1, r2, r3, r4 = [pal.c("red", i) for i in range(5)]
    or3, or4 = pal.c("orange", 3), pal.c("orange", 4)
    bl0, bl1, bl2, bl3, bl4, bl5 = [pal.c("blue", i) for i in range(6)]
    nv0, nv1, nv2, nv3 = [pal.c("navy", i) for i in range(4)]
    k0, k1, k2, k3, k4 = [pal.c("kuro", i) for i in range(5)]
    wh6 = pal.c("white", 6)
    f3, f4 = pal.c("foliage", 3), pal.c("foliage", 4)

    # ------------------------------------------------------------------
    # 1) 2-Step Ground Shadow + 3/4 Tamped Soil Mound & Fallen Straw Wisps (y=39..46)
    # ------------------------------------------------------------------
    cv.paint_shadow_2step(16.5, 43.5, 9.5, 2.8, scallop_seed=9)

    mound_rows = [
        "...023320...",  # y=40: 3/4 soil mound crown around stake
        "..02343210..",  # y=41
        ".0134332210.",  # y=42
        ".0123221100.",  # y=43
    ]
    cv.stamp_ascii(
        10,
        40,
        mound_rows,
        {"0": dw0, "1": so1, "2": so2, "3": so3, "4": so4},
    )
    # Sprouting field grass & fallen golden straw wisps on the mound
    for gx, gy, gc in (
        (10, 41, f4), (11, 42, f3), (21, 41, st4), (22, 42, st3),
        (13, 43, st4), (18, 42, st5),
    ):
        cv.put(gx, gy, gc)

    # ------------------------------------------------------------------
    # 2) Central Vertical Wooden Pole + Horizontal Crossbar Pole (`wood`/`cedar`)
    # ------------------------------------------------------------------
    # Vertical support pole (x=14..17, y=30..42) driven deep into soil mound
    for py in range(30, 43):
        cv.put(14, py, w0)
        cv.put(15, py, c5 if py % 4 != 0 else c4)
        cv.put(16, py, w3)
        cv.put(17, py, dw1)

    # Horizontal crossbar pole protruding past both sleeves (x=1..30, y=19..21)
    cv.hline(2, 29, 18, w0)
    cv.hline(2, 29, 19, c4)
    cv.hline(2, 29, 20, w2)
    cv.hline(2, 29, 21, dw0)
    # Left & right 3/4 circular wood end-grain caps
    cv.put(1, 19, w0)
    cv.put(1, 20, w0)
    cv.put(2, 19, c5)
    cv.put(2, 20, w4)
    cv.put(30, 19, w0)
    cv.put(30, 20, w0)
    cv.put(29, 19, c4)

    # ------------------------------------------------------------------
    # 3) Bursting Golden Straw Cuffs & Ankles + Plaid Red Shirt & Patched Denim Overalls
    # ------------------------------------------------------------------
    # Left & right cuff straw tufts bursting around crossbar ends
    straw_cuff_pts = [
        # Left cuff straw (x=2..6, y=16..23)
        (3, 17, y5), (4, 18, st5), (2, 18, st4), (3, 21, st5), (2, 22, y4), (4, 22, st3), (5, 23, st4),
        # Right cuff straw (x=25..30, y=16..23)
        (27, 17, y5), (28, 17, st4), (26, 18, st5), (29, 18, y4), (27, 21, st5), (28, 22, st4), (26, 22, st3),
    ]
    for sx, sy, scol in straw_cuff_pts:
        cv.put(sx, sy, scol)

    # Woven Red-and-Cream Tartan Plaid Shirt (x=5..26, y=16..25)
    shirt_rows = [
        # 0123456789012345678901 (x=5..26, width 22)
        ".....02343222234310...",  # y=16: 3/4 rounded shoulders around neck cinch
        ".02343242342324234320.",  # y=17: upper outstretched plaid sleeves
        "0235324532432453245310",  # y=18: tartan cream cross-threads (`5`)
        "0342342342343234234210",  # y=19: mid sleeve plaid
        "0235324532343245325310",  # y=20: tartan cross-threads
        "012312312342341231210.",  # y=21: sleeve underside fold shadow
        ".000000.023432100000..",  # y=22: sleeve bottom contour + torso waist
        "........02453410......",  # y=23: plaid shirt peeking at sides of bib
        "........01323210......",  # y=24
    ]
    shirt_legend = {
        "0": r0,
        "1": r1,
        "2": r2,
        "3": r3,
        "4": r4,
        "5": cr4,
    }
    cv.stamp_ascii(5, 16, shirt_rows, shirt_legend)

    # Patched Blue Denim Overalls (x=10..21, y=17..36) + Golden Straw Ankles!
    overalls_rows = [
        # 012345678901 (x=10..21, width 12)
        "..043..032..",  # y=17: left & right denim shoulder straps over plaid shirt
        "..043..032..",  # y=18
        "..043..032..",  # y=19
        "..0B3443B2..",  # y=20: brass overall buttons (`B`) at top of bib!
        ".0344544320.",  # y=21: 3/4 denim bib chest
        ".0342224320.",  # y=22: stitched center chest pocket top seam
        ".0343434310.",  # y=23: chest pocket body
        ".0233433210.",  # y=24: waist seam
        ".0344433210.",  # y=25: hip denim
        ".03PPSA3210.",  # y=26: stitched burlap patch (`P`,`S`,`A`) on left thigh!
        ".03PSPA3210.",  # y=27: burlap patch row 2
        ".0343302310.",  # y=28: crotch split into two trouser legs
        ".0343002310.",  # y=29
        ".0342002310.",  # y=30
        ".0332001310.",  # y=31
        ".0231001210.",  # y=32: frayed denim cuffs
        "..TWT..TWT..",  # y=33: golden straw tufts bursting from both trouser cuffs!
        "..T.W..W.T..",  # y=34: hanging straw wisps beside central pole
    ]
    overalls_legend = {
        "0": nv0,
        "1": bl1,
        "2": bl2,
        "3": bl3,
        "4": bl4,
        "5": bl5,
        "B": y5,
        "P": st4,
        "S": st5,
        "A": w3,
        "T": st4,
        "W": y4,
    }
    cv.stamp_ascii(10, 17, overalls_rows, overalls_legend)

    # ------------------------------------------------------------------
    # 4) Plump 3/4 Burlap Sack Head + Wide-Brimmed Straw Sun Hat (`straw`/`yellow`)
    # ------------------------------------------------------------------
    head_rows = [
        # x=11..20 (width 10), y=10..16
        ".01222210.",  # y=10: under-brim cast shadow on forehead
        "0245443210",  # y=11: sunlit burlap forehead
        "035K44K310",  # y=12: stitched button eyes (`K`)
        "034O5NO310",  # y=13: rosy cheeks (`O`) + stitched carrot/triangle nose (`N`)
        "024KKK4210",  # y=14: friendly crooked stitched smile
        ".02343210.",  # y=15: rounded burlap chin
        "..0RRRR0..",  # y=16: cinched twine neck rope (`R`) + straw wisps
    ]
    head_legend = {
        "0": w0,
        "1": st1,
        "2": st2,
        "3": cr3,
        "4": cr4,
        "5": cr5,
        "K": k0,
        "O": or4,
        "N": r3,
        "R": c4,
    }
    cv.stamp_ascii(11, 10, head_rows, head_legend)
    # Tiny golden straw wisps sticking out at neck collar
    cv.put(10, 16, y5)
    cv.put(21, 16, st5)

    # 3/4 Wide-Brimmed Woven Straw Hat (x=5..26, y=2..11) — visible oval top crown + sweeping brim!
    hat_rows = [
        # 0123456789012345678901 (x=5..26, width 22)
        ".......03566540.......",  # y=2: 3/4 top plane of straw hat crown!
        "......0466565420......",  # y=3: sunlit oval top crown (`5`,`6` = straw5/yellow5)
        "......0454545320......",  # y=4: woven crown front-upper ridge
        "......0343434210......",  # y=5: woven straw crown side
        "......0RRRRRRR10......",  # y=6: crimson ribbon hatband (`R`)!
        "...024556555443210....",  # y=7: 3/4 wide straw brim upper shelf
        ".0356655444444554320..",  # y=8: sweeping sunlit straw brim + frayed tips
        "045432111111112234310.",  # y=9: front brim lip + curved under-brim shadow
        ".0210..........01210..",  # y=10: drooping left/right straw brim tips
    ]
    hat_legend = {
        "0": st0,
        "1": st1,
        "2": st2,
        "3": st3,
        "4": st4,
        "5": st5,
        "6": y5,
        "R": r3,
    }
    cv.stamp_ascii(5, 2, hat_rows, hat_legend)
    # Brighten ribbon band NW highlight & dark SE ribbon fold
    cv.put(12, 6, r4)
    cv.put(13, 6, r4)
    cv.put(18, 6, r1)

    # ------------------------------------------------------------------
    # 5) Perched Glossy Black Crow (`kuro`/`navy`) on Outstretched Left Arm (x=2..11, y=9..18)
    # ------------------------------------------------------------------
    crow_rows = [
        # 0123456789 (x=2..11, width 10)
        ".....0220.",  # y=9: cocked crow head crown
        "....02W0BB",  # y=10: crisp white eye glint (`W`) + sharp amber beak (`B`)
        "....0121Y.",  # y=11: lower beak (`Y`) + throat
        "...023I20.",  # y=12: iridescent navy-sheen (`I`) breast & folded wing shoulder
        "..02I3210.",  # y=13: glossy wing feathers
        ".0123210..",  # y=14: wing tip + body
        "0120110...",  # y=15: angled tail feathers (`x=2..4`) + belly
        "00..C.C...",  # y=16: tail tip + tiny orange claws (`C`) gripping sleeve!
    ]
    crow_legend = {
        "0": k0,
        "1": k1,
        "2": k2,
        "3": k3,
        "I": nv3,
        "W": wh6,
        "B": y4,
        "Y": or3,
        "C": or4,
    }
    cv.stamp_ascii(2, 9, crow_rows, crow_legend)

    return cv


# ==============================================================================
# Sprite 5: `fm-prop-beehive-pair.png` (3x2 = 48x32px)
# ==============================================================================


def _stamp_honeybee(cv: PixelCanvas, pal: PaletteBank, x: int, y: int) -> None:
    """Crisp 3x2 buzzing pixel honeybee: golden thorax + dark stripe + glistening white wing."""
    cv.put(x, y, pal.c("white", 6))
    cv.put(x + 1, y, pal.c("coolwhite", 4))
    cv.put(x, y + 1, pal.c("yellow", 5))
    cv.put(x + 1, y + 1, pal.c("darkwood", 0))
    cv.put(x + 2, y + 1, pal.c("yellow", 4))


def build_fm_prop_beehive_pair(pal: PaletteBank) -> PixelCanvas:
    """
    5. `fm-prop-beehive-pair.png` (3x2 = 48x32px)
    Pair of painted wooden Langstroth beehives (`cream`/`white` & `yellow` stacked boxes with
    pitched roofs & entrance slits on wooden stand) + corked glass honey jar (`orange`/`yellow`)
    & wildflowers.
    """
    cv = PixelCanvas(48, 32, pal)

    # Material ramps
    w0, w1, w2, w3, w4, w5 = [pal.c("wood", i) for i in range(6)]
    c3, c4, c5, c6 = [pal.c("cedar", i) for i in range(3, 7)]
    dw0, dw1 = pal.c("darkwood", 0), pal.c("darkwood", 1)
    cr0, cr1, cr2, cr3, cr4, cr5, cr6 = [pal.c("cream", i) for i in range(7)]
    wh2, wh3, wh4, wh5, wh6 = [pal.c("white", i) for i in range(2, 7)]
    cw2, cw3, cw4, cw5 = [pal.c("coolwhite", i) for i in range(2, 6)]
    st1, st2, st3, st4, st5, st6 = [pal.c("steel", i) for i in range(1, 7)]
    y0, y1, y2, y3, y4, y5 = [pal.c("yellow", i) for i in range(6)]
    or1, or2, or3, or4, or5 = [pal.c("orange", i) for i in range(1, 6)]
    f0, f1, f2, f3, f4, f5 = [pal.c("foliage", i) for i in range(6)]
    p3, p4, p5 = pal.c("pink", 3), pal.c("pink", 4), pal.c("pink", 5)

    # ------------------------------------------------------------------
    # 1) 2-Step Opaque Ground Shadow + Lush Clover/Wildflower Tufts (y=24..30)
    # ------------------------------------------------------------------
    cv.paint_shadow_2step(24.0, 28.0, 20.5, 2.8, scallop_seed=17)

    # Background clover & grass tufts flanking left, middle gap, and right crate
    tuft_clusters = [
        (2, 23), (3, 22), (4, 24), (19, 25), (20, 24), (21, 25),
        (36, 25), (37, 24), (45, 24), (46, 25),
    ]
    for tx, ty in tuft_clusters:
        cv.fill_rect(tx, ty, tx + 1, ty + 3, f1)
        cv.put(tx, ty, f4)
        cv.put(tx + 1, ty + 1, f3)
        cv.put(tx, ty + 2, f2)

    # ------------------------------------------------------------------
    # 2) Elevated Cedar Timber Hive Stand Rails & Legs (`wood`/`cedar`, y=24..29)
    # ------------------------------------------------------------------
    # Left hive stand (x=4..20, y=25..29)
    cv.fill_rect(4, 25, 20, 27, w0)
    cv.hline(5, 19, 25, c5)  # 3/4 landing board & rail top
    cv.hline(5, 19, 26, w4)
    # Stand legs
    cv.fill_rect(5, 27, 7, 29, w0)
    cv.put(6, 27, w4)
    cv.put(6, 28, w3)
    cv.fill_rect(17, 27, 19, 29, w0)
    cv.put(18, 27, w3)
    cv.put(18, 28, w2)

    # Center-right hive stand (x=21..37, y=25..29)
    cv.fill_rect(21, 25, 37, 27, w0)
    cv.hline(22, 36, 25, c5)
    cv.hline(22, 36, 26, w4)
    cv.fill_rect(22, 27, 24, 29, w0)
    cv.put(23, 27, w4)
    cv.put(23, 28, w3)
    cv.fill_rect(34, 27, 36, 29, w0)
    cv.put(35, 27, w3)
    cv.put(35, 28, w2)

    # ------------------------------------------------------------------
    # 3) Left Hive: Tall 3-Super Painted `cream`/`white` Langstroth Beehive (x=3..21, y=2..25)
    #    True 3/4 Top-Down Perspective: Pitched Gable Roof Top + Front Face + 3/4 Right Side!
    # ------------------------------------------------------------------
    left_hive = [
        # 0123456789012345678 (x=3..21, width 19)
        "..0RRRRRRRRRRRRR0..",  # y=2: galvanized ridge cap top (`R`)
        ".0TSSSSSSSSSSSSSM0.",  # y=3: sunlit 3/4 upper roof slope (`S`)
        ".0TSSSSSSSSSSSSMM0.",  # y=4: 3/4 pitched roof top plane (`40%` visible roof!)
        "0TTLLLLLLLLLLLLMMD0",  # y=5: lower roof slope glint (`L`) + right gable eave (`M`,`D`)
        "0GGGGGGGGGGGGGGGGD0",  # y=6: front telescoping metal lid fascia (`G`) + right lip
        "011111111111111210.",  # y=7: crisp eaves shadow cast onto top brood super
        ".06666666666650320.",  # y=8: Super 1 top highlight + 3/4 right side (`32`)
        ".06555HHH555540320.",  # y=9: recessed carved hand-grip (`H`) on Super 1
        ".06555666555540320.",  # y=10: sunlit lower lip of hand-grip
        ".05555555555430210.",  # y=11: Super 1 lower plank
        ".02222222222220110.",  # y=12: horizontal super-box seam 1
        ".06666666666650320.",  # y=13: Super 2 top edge
        ".06555HHH555540320.",  # y=14: recessed carved hand-grip on Super 2
        ".06555666555540320.",  # y=15
        ".05555555555430210.",  # y=16
        ".02222222222220110.",  # y=17: horizontal super-box seam 2
        ".06666666666650320.",  # y=18: Deep Brood Box 3 top edge
        ".06555HHH555540320.",  # y=19: recessed carved hand-grip on Brood Box
        ".06555666555540320.",  # y=20
        ".05555555555430210.",  # y=21
        ".05444444444430210.",  # y=22
        ".043EEEEEEEE330110.",  # y=23: dark horizontal bee entrance slit (`E`)!
        ".0CCCCCCCCCCCC3210.",  # y=24: protruding 3/4 cedar landing porch (`C`)!
    ]
    left_legend = {
        "0": cr0,
        "1": cr1,
        "2": cr2,
        "3": cr3,
        "4": cr4,
        "5": cr5,
        "6": wh6,
        "H": cr2,
        "R": cw5,
        "T": wh6,
        "S": cw4,
        "L": wh5,
        "M": cw2,
        "D": st2,
        "G": cw3,
        "E": dw0,
        "C": c6,
    }
    cv.stamp_ascii(3, 2, left_hive, left_legend)
    # Finger-joint / dovetail corner ticks on painted cream boxes for authentic woodwork texture
    for jy in (9, 11, 14, 16, 19, 21):
        cv.put(5, jy, cr3)
        cv.put(16, jy, cr3)

    # ------------------------------------------------------------------
    # 4) Right Hive: Warm Honey-Yellow 2-Super Langstroth Beehive (x=21..38, y=7..25)
    #    Distinct height & warm golden-cedar pitched roof for lively apiary silhouette!
    # ------------------------------------------------------------------
    right_hive = [
        # 012345678901234567 (x=21..38, width 18)
        "..0RRRRRRRRRRRR0..",  # y=7: warm cedar ridge cap
        ".0TSSSSSSSSSSSM0..",  # y=8: sunlit 3/4 cedar-shingle roof top plane
        ".0TSSLLLLLLLLMM0..",  # y=9: 3/4 pitched roof slope (`40%` visible top!)
        "0TTLLLLLLLLLLMMD0.",  # y=10: roof eave highlight + 3/4 right gable lip
        "0GGGGGGGGGGGGGGD0.",  # y=11: front wooden lid fascia
        "01111111111111210.",  # y=12: eaves shadow onto upper honey super
        ".0555555555540210.",  # y=13: Honey Super 1 top highlight + 3/4 right side (`21`)
        ".05444HHH44430210.",  # y=14: recessed hand-grip
        ".0544455544430210.",  # y=15: sunlit lower lip of hand-grip
        ".0444444444320100.",  # y=16
        ".0111111111110100.",  # y=17: horizontal super seam
        ".0555555555540210.",  # y=18: Deep Brood Box top edge
        ".05444HHH44430210.",  # y=19: recessed hand-grip
        ".0544455544430210.",  # y=20
        ".0444444444320100.",  # y=21
        ".0433333333320100.",  # y=22
        ".032EEEEEEE220100.",  # y=23: dark bee entrance slit (`E`)!
        ".0CCCCCCCCCCC210..",  # y=24: protruding 3/4 cedar landing porch (`C`)!
    ]
    right_legend = {
        "0": y0,
        "1": y1,
        "2": y2,
        "3": y3,
        "4": y4,
        "5": y5,
        "H": y1,
        "R": c6,
        "T": c6,
        "S": c5,
        "L": c4,
        "M": w3,
        "D": w1,
        "G": c3,
        "E": dw0,
        "C": c6,
    }
    cv.stamp_ascii(21, 7, right_hive, right_legend)
    for jy in (14, 16, 19, 21):
        cv.put(23, jy, y2)
        cv.put(33, jy, y2)

    # ------------------------------------------------------------------
    # 5) Rustic Mini Wooden Crate + Corked Glass Honey Jar (`orange`/`yellow`, x=38..46, y=12..29)
    # ------------------------------------------------------------------
    crate_and_jar = [
        # 012345678 (x=38..46, width 9)
        "..0KKK0..",  # y=12: tapered natural cork stopper top (`K`)
        "..0kKk0..",  # y=13: cork stopper body seated in glass neck
        ".0GGGGg0.",  # y=14: glass jar lip collar (`G`,`g`)
        ".0W54310.",  # y=15: golden-amber honey meniscus + vertical white glass shine (`W`)!
        ".0W5LL20.",  # y=16: glowing honey + tiny cream label (`L`)
        ".04LLL20.",  # y=17: cream label with golden honey drop
        ".0W43310.",  # y=18: rich amber honey belly (`orange[2..4]`)
        ".0332110.",  # y=19: deep amber honey base
        "0CCCCCCC0",  # y=20: 3/4 top plank surface of mini wooden crate (`C`)
        "0cc444320",  # y=21: 3/4 crate top front arris
        "034433210",  # y=22: crate upper slat
        "011111110",  # y=23: slat gap
        "034332210",  # y=24: crate mid slat
        "011111110",  # y=25: slat gap
        "033322110",  # y=26: crate bottom slat
        "0210.0110",  # y=27: crate corner feet
    ]
    jar_legend = {
        "0": w0,
        "1": or1,
        "2": or2,
        "3": or3,
        "4": or4,
        "5": y5,
        "W": wh6,
        "G": cw5,
        "g": cw3,
        "K": pal.c("straw", 4),
        "k": c4,
        "L": cr6,
        "C": c6,
        "c": c5,
    }
    cv.stamp_ascii(38, 12, crate_and_jar, jar_legend)
    # Tiny amber bee emblem dot in center of honey jar label
    cv.put(42, 17, or4)

    # ------------------------------------------------------------------
    # 6) Blooming Wildflowers at Base & 3 Buzzing Honeybees!
    # ------------------------------------------------------------------
    # Left wildflower patch (white daisy + pink clover)
    cv.put(2, 24, wh6)
    cv.put(3, 24, y4)
    cv.put(4, 24, wh5)
    cv.put(3, 23, wh6)
    cv.put(2, 26, p4)
    cv.put(3, 26, p5)

    # Center gap wildflowers between the two hives (x=19..22, y=26..29)
    cv.fill_rect(19, 27, 21, 29, f2)
    cv.put(19, 26, f4)
    cv.put(20, 27, wh6)
    cv.put(21, 27, y5)
    cv.put(20, 28, f4)

    # Right wildflower tuft beside honey crate (pink blossom + golden dandelion)
    cv.put(37, 26, p5)
    cv.put(36, 27, p3)
    cv.put(46, 25, y5)
    cv.put(45, 26, f4)

    # 3 crisp buzzing honeybees in flight
    _stamp_honeybee(cv, pal, 16, 21)  # Bee returning to left cream hive entrance
    _stamp_honeybee(cv, pal, 27, 3)   # Bee hovering above golden hive roof
    _stamp_honeybee(cv, pal, 36, 9)   # Bee buzzing toward open-air honey jar

    return cv


# ==============================================================================
# Sprite 6: `fm-prop-sprinkler-rig.png` (2x2 = 32x32px)
# ==============================================================================


def build_fm_prop_sprinkler_rig(pal: PaletteBank) -> PixelCanvas:
    """
    6. `fm-prop-sprinkler-rig.png` (2x2 = 32x32px)
    Copper-and-brass tripod rotary irrigation standpipe (`orange`/`yellow`/`steel`) with
    valve wheel, coiled green garden hose (`foliage`), and crisp sparkling cyan/white
    water droplets (`teal`/`white`).
    """
    cv = PixelCanvas(32, 32, pal)

    # Material ramps
    st0, st1, st2, st3, st4, st5, st6 = [pal.c("steel", i) for i in range(7)]
    or0, or1, or2, or3, or4, or5 = [pal.c("orange", i) for i in range(6)]
    y0, y1, y2, y3, y4, y5 = [pal.c("yellow", i) for i in range(6)]
    r0, r1, r2, r3, r4 = [pal.c("red", i) for i in range(5)]
    f0, f1, f2, f3, f4, f5, f6 = [pal.c("foliage", i) for i in range(7)]
    tl1, tl2, tl3, tl4, tl5 = [pal.c("teal", i) for i in range(1, 6)]
    gl4, gl5, gl6 = pal.c("glass", 4), pal.c("glass", 5), pal.c("glass", 6)
    cw5 = pal.c("coolwhite", 5)
    wh6 = pal.c("white", 6)

    # ------------------------------------------------------------------
    # 1) 2-Step Opaque Ground Shadow (Under Tripod + Coiled Garden Hose, y=22..30)
    # ------------------------------------------------------------------
    cv.paint_shadow_2step(17.5, 26.5, 9.2, 3.2, scallop_seed=41)
    cv.paint_shadow_2step(9.5, 25.5, 6.8, 3.2, scallop_seed=43)

    # Tiny glistening wet water-splash dots on the ground shadow (`teal[2..4]`)
    for wx, wy, wc in (
        (6, 28, tl3), (13, 29, tl4), (21, 29, tl3), (26, 27, tl4), (24, 24, tl2),
    ):
        cv.put(wx, wy, wc)

    # ------------------------------------------------------------------
    # 2) Coiled Green Garden Hose (`foliage[0..6]`) + Brass Coupling (`x=2..16, y=19..28`)
    # ------------------------------------------------------------------
    # 3/4 flat-coiled 3-loop green garden hose resting on the left side, feeding into standpipe base
    hose_rows = [
        # 01234567890123 (x=2..15, width 14)
        "...024555420..",  # y=20: outer rear loop top highlight (`foliage[5]`)
        "..03541013530.",  # y=21: nested inner hose loop top
        ".0352045402420",  # y=22: inner 3rd coil + glossy sunlit highlight (`foliage[5..6]`)
        ".04303653013BB",  # y=23: hose feeding right into brass coupling (`B`) at standpipe!
        ".03202321023bb",  # y=24: lower brass nut (`b`) + inner coil shadow
        "..023100024310",  # y=25: front-mid hose loop
        "...0134443210.",  # y=26: front outer hose loop sunlit tube ridge
        "....00111100..",  # y=27: soft `foliage[0]` hose underside contour
    ]
    hose_legend = {
        "0": f0,
        "1": f1,
        "2": f2,
        "3": f3,
        "4": f4,
        "5": f5,
        "6": f6,
        "B": y5,
        "b": y2,
    }
    cv.stamp_ascii(2, 20, hose_rows, hose_legend)

    # ------------------------------------------------------------------
    # 3) Steel & Brass Tripod Legs + Collar Hub (`steel` / `orange`, y=18..29)
    # ------------------------------------------------------------------
    # Rear stabilizer leg receding up-right (x=17..22, y=20..25)
    cv.line(17, 20, 22, 24, st3)
    cv.line(17, 21, 22, 25, st0)
    cv.put(23, 25, st1)

    # Horizontal steel stabilizer tie-bar between front legs (y=24, x=11..22)
    cv.hline(11, 22, 24, st4)
    cv.hline(11, 22, 25, st1)

    # Front-left splayed tripod leg (`(15, 20) -> (9, 28)`) with spiked foot pad
    for step in range(9):
        lx = 15 - (step * 6) // 8
        ly = 20 + step
        cv.put(lx - 1, ly, st0)
        cv.put(lx, ly, st5 if step < 6 else st4)
        cv.put(lx + 1, ly, st2)
    cv.fill_rect(8, 28, 10, 29, st0)
    cv.put(8, 28, st5)
    cv.put(9, 28, st3)

    # Front-right splayed tripod leg (`(18, 20) -> (24, 28)`) with spiked foot pad
    for step in range(9):
        rx = 18 + (step * 6) // 8
        ry = 20 + step
        cv.put(rx - 1, ry, st1)
        cv.put(rx, ry, st4)
        cv.put(rx + 1, ry, st0)
    cv.fill_rect(23, 28, 25, 29, st0)
    cv.put(24, 28, st4)
    cv.put(23, 28, st2)

    # ------------------------------------------------------------------
    # 4) Copper Standpipe Riser + Spoked Red/Brass Valve Wheel + Rotary Impact Head
    # ------------------------------------------------------------------
    # Central cast-steel tripod clamping collar (x=14..19, y=18..21)
    cv.fill_rect(14, 18, 19, 21, st0)
    cv.hline(15, 18, 18, st6)
    cv.put(15, 19, st5)
    cv.put(16, 19, y4)  # brass locking wing-bolt
    cv.put(17, 19, st3)
    cv.put(18, 19, st2)
    cv.hline(15, 18, 20, st2)

    # Vertical cylindrical copper standpipe riser (`x=15..18, y=10..18` + lower inlet `y=21..24`)
    for py in chain_ranges((10, 18), (21, 24)):
        cv.put(15, py, or0)
        cv.put(16, py, or5 if py % 3 != 0 else or4)  # gleaming sunlit copper highlight
        cv.put(17, py, or3)                          # warm copper cylinder body
        cv.put(18, py, or1)                          # right copper shadow

    # Brass T-joint + Spoked Crimson/Brass Shutoff Gate Valve Wheel (`x=18..23, y=12..17`)
    cv.put(18, 14, y4)
    cv.put(19, 14, y3)
    cv.put(18, 15, or2)
    valve_rows = [
        ".0330.",  # y=12: top rim of round valve handwheel
        "034210",  # y=13
        "04BB10",  # y=14: gleaming brass center stem nut (`B`)
        "032210",  # y=15
        ".0110.",  # y=16: bottom rim shadow
    ]
    cv.stamp_ascii(
        19,
        12,
        valve_rows,
        {"0": r0, "1": r1, "2": r2, "3": r3, "4": r4, "B": y5},
    )

    # Precision Brass Rotary Impact Sprinkler Head (`x=11..22, y=5..10`)
    head_rows = [
        # 012345678901 (x=11..22, width 12)
        "....0SS0....",  # y=5: stainless return-spring cap (`S`)
        "..0505400540",  # y=6: left nozzle tip (`5`) + central turret + right spoon arm!
        ".05455434420",  # y=7: twin angled brass rotary arms (`yellow[3..5]`)
        "..021453210.",  # y=8: brass impact collar & counterweight shadow
        "....05430...",  # y=9: brass swivel union nut atop copper standpipe
    ]
    cv.stamp_ascii(
        11,
        5,
        head_rows,
        {
            "0": y0,
            "1": y1,
            "2": y2,
            "3": y3,
            "4": y4,
            "5": y5,
            "S": st6,
        },
    )
    # Bright white specular glint on brass turret
    cv.put(16, 6, wh6)

    # ------------------------------------------------------------------
    # 5) Crisp Sparkling Cyan/White Parabolic Water Jets & Droplets (`teal`/`white`/`glass`)
    # ------------------------------------------------------------------
    # Coherent high-pressure jet stream emerging from left nozzle (11,6) arcing up-left:
    left_jet_pixels = [
        # Core stream right out of nozzle
        (10, 5, wh6), (9, 5, cw5), (10, 6, tl5),
        (8, 4, wh6), (7, 4, tl5), (8, 5, gl6),
        # Apex of left parabolic arc (x=4..6, y=3..4)
        (6, 3, wh6), (5, 3, tl5), (4, 4, cw5), (5, 4, tl4),
        # Crisp sparkling falling droplets on left side (x=1..7, y=5..16)
        (3, 5, wh6), (2, 6, tl5), (3, 6, tl4),
        (1, 8, cw5), (2, 8, tl4),
        (5, 7, tl5), (6, 8, tl3),
        (2, 11, wh6), (1, 12, tl4),
        (4, 10, tl5), (4, 11, gl5),
        (6, 12, cw5), (6, 13, tl4),
        (3, 14, tl5), (2, 15, tl3),
        (5, 16, wh6), (5, 17, tl4),
    ]
    # Coherent high-pressure jet stream + fine deflector mist from right nozzle (22,6):
    right_jet_pixels = [
        (22, 5, wh6), (23, 5, cw5), (23, 4, wh6), (24, 4, tl5),
        # Apex of right parabolic arc (x=25..28, y=2..4)
        (25, 3, wh6), (26, 3, tl5), (27, 3, cw5), (26, 4, gl6),
        (28, 4, wh6), (29, 5, tl5), (28, 5, tl4),
        # Crisp sparkling falling droplets on right side (x=24..30, y=6..18)
        (30, 7, wh6), (30, 8, tl4),
        (27, 7, tl5), (26, 8, tl3),
        (29, 10, cw5), (30, 11, tl4),
        (25, 10, wh6), (25, 11, tl5),
        (28, 13, tl5), (28, 14, gl4),
        (26, 15, wh6), (26, 16, tl4),
        (29, 16, tl4), (30, 17, tl3),
        # Upper splash mist droplets above rotary impact spoon
        (19, 3, wh6), (20, 2, tl5), (14, 3, tl5), (13, 2, cw5),
    ]
    for wx, wy, wcol in left_jet_pixels + right_jet_pixels:
        cv.put(wx, wy, wcol)

    return cv


def chain_ranges(* pairs: tuple[int, int]) -> list[int]:
    out: list[int] = []
    for a, b in pairs:
        out.extend(range(a, b + 1))
    return out


# ==============================================================================
# Batch Entrypoint & Self-Check
# ==============================================================================


SPRITE_BUILDERS = [
    ("fm-crop-grape-trellis", build_fm_crop_grape_trellis),
    ("fm-tree-apple-orchard", build_fm_tree_apple_orchard),
    ("fm-tree-peach-blossom", build_fm_tree_peach_blossom),
    ("fm-prop-scarecrow", build_fm_prop_scarecrow),
    ("fm-prop-beehive-pair", build_fm_prop_beehive_pair),
    ("fm-prop-sprinkler-rig", build_fm_prop_sprinkler_rig),
]


def generate_all(out_dir: Path, palette_path: Path, *, write_x4: bool = False) -> list[Path]:
    pal = PaletteBank(palette_path)
    written: list[Path] = []
    for stem, fn in SPRITE_BUILDERS:
        canvas = fn(pal)
        p = canvas.save_1x_and_4x(out_dir, stem, write_x4=write_x4)
        written.append(p)
        print(f"Generated {p.name:30s} ({canvas.w}x{canvas.h})")
    return written


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate G05 farm-valley Gold Standard orchard trees & field props (6 PNGs)."
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Output staging directory for 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=DEFAULT_PALETTE,
        help="Path to locked farm-valley.json palette",
    )
    parser.add_argument(
        "--x4",
        action="store_true",
        help="Also emit *-x4.png nearest-neighbor previews",
    )
    args = parser.parse_args()
    generate_all(args.out, args.palette, write_x4=args.x4)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
