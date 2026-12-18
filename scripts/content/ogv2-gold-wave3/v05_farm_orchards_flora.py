#!/usr/bin/env python3
"""
Subagent V05 — Farm-Valley Orchards, Berry Rows & Herb/Hop Trellises (6 Gold-Standard Sprites)
Target pack: tiledata/farm-valley/ogv2-f180/
Locked palette: harness/object-gen-v2/palettes/farm-valley.json (pv=0, av=0, #000000=0)

Sprites authored at 1x (16px grid):
  1. fm-f18-tree-cherry-orchard.png (3x4 = 48x64px, organic) 체리 과수원 나무
  2. fm-f18-tree-orange-citrus.png  (3x4 = 48x64px, organic) 감귤 오렌지 나무
  3. fm-f18-tree-golden-pear.png    (3x4 = 48x64px, organic) 황금배 과수원 나무
  4. fm-f18-crop-blueberry-row.png  (3x2 = 48x32px, organic) 블루베리 관목 이랑
  5. fm-f18-crop-hop-trellis.png    (3x2 = 48x32px, organic) 양조용 홉 덩굴 시렁
  6. fm-f18-crop-lavender-rows.png  (3x2 = 48x32px, organic) 라벤더 허브 꽃밭
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable, Iterable, Sequence

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
OUT_BASE = REPO_ROOT / "tiledata" / "farm-valley" / "ogv2-f180"
PIECES_DIR = OUT_BASE / "pieces"
META_PATH = OUT_BASE / "meta_v05.json"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


# ==============================================================================
# Palette Bank & Strict Binary-Alpha Pixel Canvas
# ==============================================================================


class PaletteBank:
    """Strict lookup helper over `farm-valley.json` material ramps."""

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

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.hline(x0, x1, y, color, only_if_empty=only_if_empty)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [px for row in self.buf for px in row]
        im.putdata(flat)
        return im


# ==============================================================================
# Shared Botanical & 3/4 Orchard Helpers (Keyaki / Apple-Orchard Grammar)
# ==============================================================================


def _hash2d(x: int, y: int, seed: int) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFF


def paint_ground_shadow_2tone(
    cv: PixelCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    core_col: RGBA,
    rim_col: RGBA,
    *,
    seed: int = 11,
) -> None:
    """Paint a stepped pixel-art 2-tone ground shadow with serrated leaf-dapple rim."""
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 2, cx + rx + 3):
            dx = (x - cx) / max(1.0, float(rx))
            dy = (y - cy) / max(1.0, float(ry))
            # Scalloped pixel-art edge modulation (never a smooth vector oval)
            tooth = ((x + y * 2 + seed) % 3 == 0) * 0.08 - ((x * 3 - y) % 4 == 0) * 0.06
            d2 = dx * dx + dy * dy + tooth
            if d2 <= 0.66:
                cv.put(x, y, core_col)
            elif d2 <= 1.02:
                cv.put(x, y, rim_col)


def stamp_leaf_tuft(
    cv: PixelCanvas,
    cx: int,
    cy: int,
    tone: RGBA,
    shade: RGBA,
    *,
    variant: int = 0,
) -> None:
    """Stamp a crisp 2-4px directional leaf cluster (never 1px salt noise)."""
    v = variant % 4
    if v == 0:
        cv.plot_many([
            (cx, cy - 1, tone),
            (cx - 1, cy, tone), (cx, cy, tone), (cx + 1, cy, shade),
            (cx, cy + 1, shade),
        ])
    elif v == 1:
        cv.plot_many([
            (cx - 1, cy - 1, tone), (cx, cy - 1, tone),
            (cx - 1, cy, tone), (cx, cy, shade), (cx + 1, cy, tone),
            (cx, cy + 1, shade),
        ])
    elif v == 2:
        cv.plot_many([
            (cx, cy - 1, tone), (cx + 1, cy - 1, tone),
            (cx - 1, cy, shade), (cx, cy, tone), (cx + 1, cy, shade),
        ])
    else:
        cv.plot_many([
            (cx - 1, cy, tone), (cx, cy, tone),
            (cx, cy + 1, shade), (cx + 1, cy + 1, shade),
        ])


def paint_foliage_pocket(
    cv: PixelCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    tones: Sequence[RGBA],
    *,
    seed: int = 1,
    sun_bias: tuple[float, float] = (-0.34, -0.40),
) -> None:
    """
    Render one scalloped leaf-pocket mass following `mc-c-city-tree-keyaki.png`
    and `fm-tree-apple-orchard.png`:
      tones = [outline_dark, deep_crevice, shadow_mid, body_mid, lit_mid, sun_tip]
    Uses angular lobes + clustered leaf tufts so the pocket has organic serrated silhouette
    and deep lower-right crevice shadow.
    """
    out_col, crev_col, shd_col, mid_col, lit_col, tip_col = tones
    sx, sy = sun_bias

    # Pass 1: scalloped organic pocket mask
    mask: set[tuple[int, int]] = set()
    for y in range(cy - ry - 2, cy + ry + 3):
        for x in range(cx - rx - 2, cx + rx + 3):
            dx = (x - cx) / max(1.0, float(rx))
            dy = (y - cy) / max(1.0, float(ry))
            ang = math.atan2(dy, dx)
            # 7-lobe scalloped silhouette + deterministic pixel notch
            lobe = 0.11 * math.sin(ang * 5.0 + seed * 0.9) + 0.08 * math.cos(ang * 7.0 - seed * 1.3)
            hval = (_hash2d(x // 2, y // 2, seed) / 255.0 - 0.5) * 0.12
            r_lim = 1.0 + lobe + hval
            if dx * dx + dy * dy <= r_lim * r_lim:
                mask.add((x, y))

    # Pass 2: shade interior by directional sun + 2x2 cluster blocks
    for (x, y) in mask:
        is_edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        dx = (x - cx) / max(1.0, float(rx))
        dy = (y - cy) / max(1.0, float(ry))
        if is_edge:
            # Top-left outer silhouette gets shadow/mid green; bottom-right gets deepest foliage[0]
            if dx + dy < -0.35:
                cv.put(x, y, crev_col)
            else:
                cv.put(x, y, out_col)
            continue

        # Illumination along top-left light vector with 2px leaf-clump quantization
        bx, by = (x + (seed & 1)) // 2, (y + ((seed >> 1) & 1)) // 2
        clump = (_hash2d(bx, by, seed + 37) / 255.0 - 0.5) * 0.28
        illum = -(dx * (-sx * 2.2) + dy * (-sy * 2.2)) - 0.14 * (dx * dx + dy * dy) + clump
        # Note: sx, sy are negative (-0.34, -0.40), so -sx, -sy are positive -> top-left dx<0, dy<0 gives positive illum!
        if dy > 0.48 or illum < -0.42:
            cv.put(x, y, crev_col)
        elif illum < -0.10:
            cv.put(x, y, shd_col)
        elif illum < 0.24:
            cv.put(x, y, mid_col)
        elif illum < 0.54:
            cv.put(x, y, lit_col)
        else:
            cv.put(x, y, tip_col)

    # Pass 3: crisp hand-stamped leaf tufts inside the pocket for unmistakable keyaki leaf-cluster grain
    tuft_offsets = [
        (-rx // 2, -ry // 2, tip_col, lit_col, 0),
        (-rx // 4 + 1, -ry // 2 - 1, tip_col, lit_col, 1),
        (rx // 4, -ry // 3, lit_col, mid_col, 2),
        (-rx // 2 + 1, 0, lit_col, mid_col, 3),
        (0, -1, lit_col, mid_col, 0),
        (rx // 3, 1, mid_col, shd_col, 1),
        (-rx // 4, ry // 3, mid_col, shd_col, 2),
        (rx // 4, ry // 3 + 1, shd_col, crev_col, 3),
    ]
    for ox, oy, t1, t2, var in tuft_offsets:
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in mask and (tx + 1, ty) in mask and (tx, ty + 1) in mask:
            stamp_leaf_tuft(cv, tx, ty, t1, t2, variant=var + seed)


def paint_orchard_trunk(
    cv: PixelCanvas,
    pal: PaletteBank,
    *,
    cx: int = 23,
    top_y: int = 38,
    bot_y: int = 58,
    lean: int = 0,
    cherry_lenticels: bool = False,
) -> None:
    """Paint a textured bark trunk with root flare, branch forks, and bark grain."""
    dw0 = pal.c("darkwood", 0)
    dw1 = pal.c("darkwood", 1)
    w1 = pal.c("wood", 1)
    w2 = pal.c("wood", 2)
    w3 = pal.c("wood", 3)
    w4 = pal.c("wood", 4)
    w5 = pal.c("wood", 5)
    cd3 = pal.c("cedar", 3)

    for y in range(top_y, bot_y + 1):
        t = (y - top_y) / max(1.0, float(bot_y - top_y))
        shift = int(round(lean * (1.0 - t)))
        xc = cx + shift
        # Trunk widens gently downward and flares into roots near bottom
        half_w = 3 if t < 0.55 else (4 if t < 0.80 else 5)
        for dx in range(-half_w, half_w + 1):
            x = xc + dx
            if dx == -half_w:
                col = dw1
            elif dx == half_w:
                col = dw0
            elif dx <= -half_w + 1:
                col = w5 if (y + x) % 3 != 0 else cd3
            elif dx == 0:
                col = w4 if (y % 4 != 0) else w3
            elif dx == 1:
                col = w3 if (y % 3 != 0) else w2
            else:
                col = w2 if dx < half_w - 1 else w1

            # Cast shadow directly under the foliage skirt (top 4 rows of trunk)
            if y <= top_y + 3:
                col = dw0 if dx >= 0 else dw1
            cv.put(x, y, col)

        # Horizontal reddish-tan cherry bark lenticels
        if cherry_lenticels and y > top_y + 4 and y < bot_y - 3 and y % 3 == 1:
            cv.put(xc - 1, y, pal.c("brick", 2))
            cv.put(xc, y, pal.c("cedar", 4))

    # Gnarled knot hollow mid-trunk
    kx = cx + int(round(lean * 0.45)) + 1
    ky = (top_y + bot_y) // 2 - 1
    cv.plot_many([
        (kx, ky, dw0), (kx + 1, ky, dw1),
        (kx, ky + 1, w1), (kx - 1, ky, w4),
    ])

    # Spreading surface roots gripping the earth (3 roots: left, center-left, right)
    # Left root flare
    cv.row_span(cx - 8, bot_y - 1, [dw1, w4, w5, w4, w3])
    cv.row_span(cx - 10, bot_y, [dw1, w3, w4, w3, w2, dw1])
    cv.row_span(cx - 9, bot_y + 1, [dw0, dw1, w2])
    # Center front root toe
    cv.row_span(cx - 2, bot_y + 1, [dw1, w4, w3, w2, dw0])
    cv.row_span(cx - 1, bot_y + 2, [dw0, w2, dw0])
    # Right root flare
    cv.row_span(cx + 3, bot_y - 1, [w3, w2, w1, dw0])
    cv.row_span(cx + 4, bot_y, [w2, w2, w1, dw1, dw0])
    cv.row_span(cx + 6, bot_y + 1, [dw1, dw0, dw0])


# ==============================================================================
# 1. fm-f18-tree-cherry-orchard (48x64, organic) — 체리 과수원 나무
# ==============================================================================


def stamp_ruby_cherry_pair(cv: PixelCanvas, pal: PaletteBank, cx: int, cy: int, *, single: bool = False) -> None:
    """Stamp a vivid twin ruby cherry cluster with V-pedicel stem and specular glints."""
    r0 = pal.c("red", 0)
    r1 = pal.c("red", 1)
    r2 = pal.c("red", 2)
    r3 = pal.c("red", 3)
    r4 = pal.c("red", 4)
    pk5 = pal.c("pink", 5)
    st1 = pal.c("green", 4)
    st0 = pal.c("foliage", 2)

    # Leafy stem attachment + V-stems
    cv.put(cx, cy - 3, st1)
    cv.put(cx - 1, cy - 2, st1)
    if not single:
        cv.put(cx + 1, cy - 2, st0)

    def _one_berry(bx: int, by: int) -> None:
        # 3x3 plump ruby cherry with 1px dark rim cradle so it pops cleanly from green leaves
        cv.put(bx, by - 1, r2)
        cv.put(bx + 1, by - 1, r1)
        cv.row_span(bx - 1, by, [r3, pk5, r2, r0])
        cv.row_span(bx - 1, by + 1, [r2, r4, r1, r0])
        cv.row_span(bx, by + 2, [r1, r0])

    _one_berry(cx - 2, cy - 1)
    if not single:
        _one_berry(cx + 2, cy)


def build_cherry_orchard(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(48, 64, pal)

    # 1) 2-tone scalloped ground shadow
    paint_ground_shadow_2tone(
        cv, 24, 58, 16, 4,
        pal.c("kuro", 0), pal.c("asphalt", 1),
        seed=19,
    )

    # 2) Textured cherry bark trunk with lenticel striations & flaring roots
    paint_orchard_trunk(cv, pal, cx=23, top_y=38, bot_y=57, lean=0, cherry_lenticels=True)

    # Upper forked boughs peeking inside canopy skirt
    for d in range(5):
        cv.row_span(18 - d, 39 - d, [pal.c("darkwood", 1), pal.c("wood", 3), pal.c("darkwood", 0)])
        cv.row_span(25 + d, 39 - d, [pal.c("darkwood", 1), pal.c("wood", 2), pal.c("darkwood", 0)])

    # 3) Multi-pocket deep emerald/midori canopy (8 distinct clustered leaf pockets, NO ellipse!)
    tones_deep = (
        pal.c("foliage", 0),
        pal.c("foliage", 1),
        pal.c("foliage", 2),
        pal.c("lawn", 2),
        pal.c("lawn", 4),
        pal.c("foliage", 5),
    )
    tones_sun = (
        pal.c("foliage", 0),
        pal.c("foliage", 1),
        pal.c("lawn", 1),
        pal.c("foliage", 4),
        pal.c("foliage", 5),
        pal.c("foliage", 6),
    )
    tones_midori = (
        pal.c("foliage", 0),
        pal.c("midori", 1),
        pal.c("midori", 2),
        pal.c("lawn", 2),
        pal.c("green", 3),
        pal.c("green", 4),
    )

    # Back/lower shadow pockets first, then mid pockets, then sun-crowned upper-left/crown pockets
    pockets = [
        (12, 34, 9, 8, tones_deep, 11),
        (35, 34, 9, 8, tones_deep, 23),
        (24, 36, 10, 7, tones_deep, 31),
        (10, 23, 8, 8, tones_midori, 43),
        (37, 23, 8, 8, tones_deep, 57),
        (16, 15, 9, 8, tones_sun, 69),
        (32, 16, 9, 8, tones_midori, 83),
        (24, 10, 9, 7, tones_sun, 97),
        (23, 24, 11, 9, tones_sun, 109),
    ]
    for px, py, rx, ry, tn, sd in pockets:
        paint_foliage_pocket(cv, px, py, rx, ry, tn, seed=sd)

    # Deep inter-pocket crevice accents so each leaf mass reads distinctly
    crev = pal.c("foliage", 0)
    crev2 = pal.c("foliage", 1)
    for cx0, cy0 in [(17, 19), (30, 20), (16, 30), (31, 30), (23, 32)]:
        cv.row_span(cx0 - 1, cy0, [crev, crev, crev2])
        cv.row_span(cx0, cy0 + 1, [crev2, crev])

    # 4) Vivid twin ruby cherry clusters studded across the leaf pockets
    cherry_sites = [
        (23, 9, False),
        (14, 15, False),
        (33, 15, False),
        (23, 18, False),
        (9, 24, True),
        (18, 25, False),
        (29, 24, False),
        (38, 25, True),
        (13, 34, False),
        (24, 34, False),
        (34, 34, False),
    ]
    for cx, cy, is_single in cherry_sites:
        stamp_ruby_cherry_pair(cv, pal, cx, cy, single=is_single)

    # Fallen twin cherries on the shaded grass at left root
    cv.plot_many([
        (11, 56, pal.c("green", 4)),
        (10, 57, pal.c("red", 4)), (11, 57, pal.c("pink", 5)),
        (10, 58, pal.c("red", 2)), (11, 58, pal.c("red", 0)),
        (13, 58, pal.c("red", 3)), (14, 58, pal.c("red", 1)),
    ])

    return cv


# ==============================================================================
# 2. fm-f18-tree-orange-citrus (48x64, organic) — 감귤 오렌지 나무
# ==============================================================================


def stamp_citrus_orange(cv: PixelCanvas, pal: PaletteBank, cx: int, cy: int, *, large: bool = True) -> None:
    """Stamp a plump warm citrus orange with calyx leaf and glossy peel highlight."""
    sh0 = pal.c("maple", 1)
    sh1 = pal.c("aka", 3)
    bd0 = pal.c("aka", 5)
    bd1 = pal.c("cha", 5)
    hi0 = pal.c("aka", 6)
    hi1 = pal.c("cha", 7)
    lf = pal.c("green", 4)
    lf_d = pal.c("foliage", 1)

    if large:
        # 4x4 plump tangerine/orange tucked beneath leaf eave
        cv.row_span(cx - 1, cy - 2, [lf_d, lf, hi0, sh1])
        cv.row_span(cx - 2, cy - 1, [bd0, hi1, hi0, bd0, sh0])
        cv.row_span(cx - 2, cy, [bd1, hi0, bd0, sh1, sh0])
        cv.row_span(cx - 1, cy + 1, [sh1, sh1, sh0])
    else:
        cv.row_span(cx - 1, cy - 1, [lf, hi0, bd0])
        cv.row_span(cx - 1, cy, [hi1, bd0, sh1, sh0])
        cv.row_span(cx, cy + 1, [sh1, sh0])


def paint_fallen_citrus_basket(cv: PixelCanvas, pal: PaletteBank, bx: int, by: int) -> None:
    """
    Paint a 3/4 tilted wicker harvest basket at the roots (`bx=28..42, by=47..59`)
    overflowing with freshly picked warm oranges spilling onto the ground.
    """
    dw0 = pal.c("darkwood", 0)
    w1 = pal.c("wood", 1)
    w2 = pal.c("wood", 2)
    st1 = pal.c("straw", 1)
    st2 = pal.c("straw", 2)
    st3 = pal.c("straw", 3)
    st4 = pal.c("straw", 4)
    st5 = pal.c("straw", 5)

    # Arched wicker handle over top
    cv.row_span(bx + 4, by, [w2, st4, st5, st4, w2])
    cv.put(bx + 3, by + 1, st3)
    cv.put(bx + 9, by + 1, w2)

    # Oranges heaped inside basket mouth (y = by+2 .. by+4)
    cv.row_span(bx + 2, by + 2, [
        pal.c("green", 4), pal.c("aka", 6), pal.c("cha", 7),
        pal.c("aka", 5), pal.c("aka", 6), pal.c("cha", 6),
        pal.c("aka", 4), pal.c("green", 3),
    ])
    cv.row_span(bx + 1, by + 3, [
        pal.c("aka", 5), pal.c("cha", 7), pal.c("aka", 5),
        pal.c("maple", 2), pal.c("aka", 6), pal.c("cha", 7),
        pal.c("aka", 5), pal.c("aka", 3), pal.c("maple", 1),
    ])

    # Braided 3/4 basket rim (y = by+4 .. by+5)
    cv.row_span(bx, by + 4, [w1, st4, st5, st3, st5, st4, st3, st5, st4, st2, w1, dw0])
    cv.row_span(bx, by + 5, [dw0, st2, st3, st2, st3, st2, st3, st2, st1, w1, dw0])

    # Woven wicker belly with crisscross diamond reed texture (y = by+6 .. by+10)
    for dy in range(6, 11):
        y = by + dy
        inset = 1 if dy < 9 else 2
        x_start = bx + inset
        x_end = bx + 11 - inset
        for x in range(x_start, x_end + 1):
            if x == x_start:
                cv.put(x, y, w1)
            elif x == x_end:
                cv.put(x, y, dw0)
            elif dy == 10:
                cv.put(x, y, w1 if x < bx + 6 else dw0)
            else:
                checker = (x + dy) % 2 == 0
                if x < bx + 5:
                    cv.put(x, y, st4 if checker else st2)
                elif x < bx + 8:
                    cv.put(x, y, st3 if checker else st1)
                else:
                    cv.put(x, y, st2 if checker else w2)

    # Spilled oranges rolled out beside the basket!
    stamp_citrus_orange(cv, pal, bx - 2, by + 9, large=False)
    stamp_citrus_orange(cv, pal, bx + 1, by + 10, large=False)


def build_orange_citrus(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(48, 64, pal)

    # 1) 2-tone ground shadow widened slightly right to ground the harvest basket
    paint_ground_shadow_2tone(
        cv, 25, 58, 17, 4,
        pal.c("kuro", 0), pal.c("asphalt", 1),
        seed=41,
    )

    # 2) Warm grey-brown citrus trunk
    paint_orchard_trunk(cv, pal, cx=21, top_y=39, bot_y=57, lean=-1, cherry_lenticels=False)

    # 3) Glossy dark-leaf evergreen citrus crown (8 clustered waxy leaf pockets)
    tones_waxy_dark = (
        pal.c("foliage", 0),
        pal.c("green", 0),
        pal.c("green", 1),
        pal.c("foliage", 3),
        pal.c("green", 3),
        pal.c("green", 4),
    )
    tones_waxy_sun = (
        pal.c("foliage", 0),
        pal.c("foliage", 1),
        pal.c("green", 1),
        pal.c("green", 2),
        pal.c("green", 3),
        pal.c("green", 5),
    )
    tones_waxy_teal = (
        pal.c("foliage", 0),
        pal.c("teal", 0),
        pal.c("foliage", 2),
        pal.c("lawn", 2),
        pal.c("foliage", 4),
        pal.c("foliage", 5),
    )

    pockets = [
        (11, 34, 8, 8, tones_waxy_dark, 15),
        (34, 35, 9, 8, tones_waxy_dark, 27),
        (22, 36, 10, 7, tones_waxy_teal, 39),
        (9, 23, 8, 8, tones_waxy_sun, 51),
        (37, 24, 8, 8, tones_waxy_dark, 63),
        (15, 14, 9, 8, tones_waxy_sun, 75),
        (31, 15, 9, 8, tones_waxy_teal, 87),
        (23, 9, 8, 7, tones_waxy_sun, 99),
        (23, 24, 11, 9, tones_waxy_sun, 113),
    ]
    for px, py, rx, ry, tn, sd in pockets:
        paint_foliage_pocket(cv, px, py, rx, ry, tn, seed=sd)

    # Deep waxy inter-pocket shadow crevices
    for cx0, cy0 in [(16, 19), (29, 19), (15, 30), (30, 31), (22, 32)]:
        cv.row_span(cx0 - 1, cy0, [pal.c("foliage", 0), pal.c("green", 0), pal.c("foliage", 1)])
        cv.row_span(cx0, cy0 + 1, [pal.c("foliage", 0), pal.c("foliage", 1)])

    # Tiny fragrant white citrus blossoms on sunlit outer shoots
    for bx, by in [(13, 9), (27, 7), (8, 19), (38, 18), (19, 28)]:
        cv.plot_many([
            (bx, by, pal.c("white", 6)),
            (bx + 1, by, pal.c("yellow", 5)),
            (bx, by + 1, pal.c("cream", 5)),
        ])

    # 4) Warm glowing citrus oranges nestled across crown pockets
    orange_sites = [
        (22, 10, True),
        (14, 15, True),
        (31, 15, True),
        (23, 19, True),
        (9, 24, False),
        (17, 25, True),
        (29, 24, True),
        (38, 26, False),
        (12, 34, True),
        (22, 34, True),
        (33, 34, True),
    ]
    for ox, oy, is_lg in orange_sites:
        stamp_citrus_orange(cv, pal, ox, oy, large=is_lg)

    # 5) Overflowing wicker basket at right roots + single fallen orange at left
    paint_fallen_citrus_basket(cv, pal, 28, 47)
    stamp_citrus_orange(cv, pal, 11, 57, large=False)

    return cv


# ==============================================================================
# 3. fm-f18-tree-golden-pear (48x64, organic) — 황금배 과수원 나무
# ==============================================================================


def stamp_golden_pear(cv: PixelCanvas, pal: PaletteBank, cx: int, cy: int) -> None:
    """
    Stamp an unmistakable pyriform (pear-shaped: slender neck + round lower belly)
    golden-yellow orchard pear with woody stem, green leaf, and russet shadow.
    """
    stem = pal.c("wood", 1)
    leaf = pal.c("green", 4)
    sh0 = pal.c("yellow", 0)
    sh1 = pal.c("cha", 4)
    gd0 = pal.c("cha", 6)
    gd1 = pal.c("yellow", 3)
    hi0 = pal.c("yellow", 4)
    hi1 = pal.c("yellow", 5)

    # Stem + leaf at top
    cv.put(cx, cy - 3, stem)
    cv.put(cx + 1, cy - 3, leaf)
    # Slender pear neck (2px wide)
    cv.row_span(cx - 1, cy - 2, [hi0, gd0, sh1])
    # Widening shoulder (4px wide)
    cv.row_span(cx - 2, cy - 1, [gd1, hi1, hi0, sh1])
    # Plump golden belly (5px wide)
    cv.row_span(cx - 2, cy, [gd0, hi1, gd1, gd0, sh0])
    cv.row_span(cx - 2, cy + 1, [sh1, gd0, sh1, sh0, sh0])
    # Rounded bottom base + calyx dimple
    cv.row_span(cx - 1, cy + 2, [sh1, sh0, sh0])


def paint_wooden_prop_stake(cv: PixelCanvas, pal: PaletteBank) -> None:
    """
    Paint a diagonal forked wooden orchard tree-prop stake (`지지목`) propping up
    the heavy fruit-laden right bough (`x=29..39, y=38..58`) with straw rope lashing.
    """
    dw0 = pal.c("darkwood", 0)
    w1 = pal.c("wood", 1)
    cd2 = pal.c("cedar", 2)
    cd4 = pal.c("cedar", 4)
    cd5 = pal.c("cedar", 5)
    st4 = pal.c("straw", 4)
    st5 = pal.c("straw", 5)

    # Heavy horizontal/drooping right bough emerging under right canopy
    for dx in range(8):
        bx = 24 + dx
        by = 41 - (dx // 4)
        cv.row_span(bx, by, [w1, cd2])
        cv.put(bx, by - 1, cd4)
        cv.put(bx, by + 1, dw0)

    # Diagonal cedar prop pole from (x=31, y=41) down-right to ground at (x=38, y=58)
    steps = 18
    for i in range(steps):
        px = 31 + (i * 7) // (steps - 1)
        py = 41 + i
        cv.put(px - 1, py, w1)
        cv.put(px, py, cd5 if i % 3 != 0 else cd4)
        cv.put(px + 1, py, cd2)
        cv.put(px + 2, py, dw0)

    # Y-fork cradle & straw rope lashing at top of stake (x=29..33, y=39..42)
    cv.plot_many([
        (29, 39, cd4), (30, 40, cd5),
        (33, 39, cd4), (32, 40, cd2),
        (30, 41, st5), (31, 41, st4), (32, 41, st5),
        (31, 42, st4), (32, 42, st4),
    ])


def build_golden_pear(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(48, 64, pal)

    # 1) 2-tone ground shadow spanning trunk + prop stake base
    paint_ground_shadow_2tone(
        cv, 25, 58, 17, 4,
        pal.c("kuro", 0), pal.c("asphalt", 1),
        seed=67,
    )

    # 2) Gently leaning pear orchard trunk + forked cedar prop stake
    paint_orchard_trunk(cv, pal, cx=21, top_y=39, bot_y=57, lean=1, cherry_lenticels=False)
    paint_wooden_prop_stake(cv, pal)

    # 3) Layered orchard canopy (warm olive-emerald `midori` + `lawn` + `foliage` tiers)
    tones_lower = (
        pal.c("foliage", 0),
        pal.c("midori", 1),
        pal.c("midori", 2),
        pal.c("midori", 3),
        pal.c("midori", 4),
        pal.c("midori", 5),
    )
    tones_mid = (
        pal.c("foliage", 0),
        pal.c("foliage", 1),
        pal.c("midori", 2),
        pal.c("green", 2),
        pal.c("midori", 4),
        pal.c("midori", 6),
    )
    tones_crown = (
        pal.c("foliage", 0),
        pal.c("midori", 1),
        pal.c("midori", 3),
        pal.c("midori", 4),
        pal.c("midori", 5),
        pal.c("midori", 6),
    )

    # Distinct 3-tier orchard pruning silhouette (wide lower skirt, stepped mid tier, sunlit top crown)
    pockets = [
        (10, 34, 8, 7, tones_lower, 13),
        (36, 35, 9, 7, tones_lower, 29),
        (23, 36, 10, 7, tones_lower, 41),
        (9, 23, 8, 7, tones_mid, 53),
        (37, 24, 8, 7, tones_lower, 71),
        (22, 25, 11, 8, tones_mid, 89),
        (15, 14, 9, 7, tones_crown, 101),
        (31, 15, 9, 7, tones_mid, 113),
        (23, 8, 8, 6, tones_crown, 127),
    ]
    for px, py, rx, ry, tn, sd in pockets:
        paint_foliage_pocket(cv, px, py, rx, ry, tn, seed=sd)

    # Crisp tier shadow bands separating the layered orchard boughs
    for x in range(11, 37):
        if (x * 3) % 5 != 0 and cv.is_opaque(x, 19):
            cv.put(x, 19, pal.c("midori", 1))
        if (x * 5) % 6 != 0 and cv.is_opaque(x, 30):
            cv.put(x, 30, pal.c("foliage", 0) if x > 24 else pal.c("midori", 1))

    # 4) Golden-yellow pyriform pears hanging from layered boughs
    pear_sites = [
        (23, 9),
        (14, 15),
        (31, 15),
        (22, 19),
        (10, 24),
        (18, 25),
        (29, 25),
        (38, 26),
        (13, 34),
        (24, 34),
        (34, 35),
    ]
    for px, py in pear_sites:
        stamp_golden_pear(cv, pal, px, py)

    # Fallen ripe golden pear resting on shaded turf at left of trunk
    cv.row_span(11, 56, [pal.c("green", 4), pal.c("yellow", 4)])
    cv.row_span(10, 57, [pal.c("yellow", 4), pal.c("yellow", 5), pal.c("cha", 6), pal.c("yellow", 0)])
    cv.row_span(10, 58, [pal.c("cha", 5), pal.c("cha", 4), pal.c("yellow", 0)])

    return cv


# ==============================================================================
# 4. fm-f18-crop-blueberry-row (48x32, organic) — 블루베리 관목 이랑
# ==============================================================================


def stamp_blueberry_cluster(cv: PixelCanvas, pal: PaletteBank, cx: int, cy: int, *, variant: int = 0) -> None:
    """Stamp a tight hanging cluster of 3-4 dusty-blue/navy blueberries with powdery bloom glints."""
    nv0 = pal.c("navy", 0)
    nv1 = pal.c("navy", 1)
    nv2 = pal.c("navy", 2)
    nv3 = pal.c("navy", 3)
    bl3 = pal.c("blue", 3)
    bl4 = pal.c("blue", 4)
    bl5 = pal.c("blue", 5)
    st = pal.c("teal", 3)

    cv.put(cx, cy - 2, st)

    def _berry2x2(bx: int, by: int, bright: bool = True) -> None:
        cv.put(bx, by, bl5 if bright else bl4)
        cv.put(bx + 1, by, bl3 if bright else nv3)
        cv.put(bx, by + 1, nv2)
        cv.put(bx + 1, by + 1, nv0 if not bright else nv1)

    if variant % 2 == 0:
        _berry2x2(cx - 2, cy - 1, True)
        _berry2x2(cx + 1, cy - 1, False)
        _berry2x2(cx - 1, cy + 1, True)
    else:
        _berry2x2(cx - 1, cy - 1, True)
        _berry2x2(cx + 1, cy, False)
        _berry2x2(cx - 2, cy + 1, False)


def build_blueberry_row(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)

    # 1) Ground contact shadow (y=28..30)
    for y in range(28, 31):
        inset = 3 + (y - 28) * 2
        cv.hline(inset, 47 - inset, y, pal.c("kuro", 0) if y < 30 else pal.c("asphalt", 1))

    # 2) 3/4 Mulched soil ridge bed (top mulch plane y=17..22 + front soil bevel y=23..28)
    s0 = pal.c("soil", 0)
    s1 = pal.c("soil", 1)
    s2 = pal.c("soil", 2)
    s3 = pal.c("soil", 3)
    s4 = pal.c("soil", 4)
    w2 = pal.c("wood", 2)
    w3 = pal.c("wood", 3)
    st2 = pal.c("straw", 2)
    st3 = pal.c("straw", 3)

    for y in range(17, 29):
        if y <= 19:
            inset = 4 + (19 - y)
        elif y <= 25:
            inset = 2
        else:
            inset = 3 + (y - 26)
        x0, x1 = inset, 47 - inset
        for x in range(x0, x1 + 1):
            h = _hash2d(x, y, 211)
            if x == x0 or x == x1:
                cv.put(x, y, s0)
            elif y <= 21:
                # Visible 3/4 top mulch plane (pine bark chips + straw flecks)
                if h < 45:
                    cv.put(x, y, w3)
                elif h < 90:
                    cv.put(x, y, st2)
                elif h < 165:
                    cv.put(x, y, s3)
                else:
                    cv.put(x, y, s4)
            elif y == 22:
                # Ridge lip highlight/transition
                cv.put(x, y, st3 if h < 70 else (s3 if h < 170 else s2))
            elif y <= 26:
                # Front vertical mulched furrow wall (3 scalloped mound scallops under the 3 shrubs)
                furrow_dip = x in (16, 17, 30, 31)
                if furrow_dip:
                    cv.put(x, y, s0 if y >= 25 else s1)
                else:
                    cv.put(x, y, w2 if h < 60 else (s2 if y <= 24 else s1))
            else:
                cv.put(x, y, s0 if (x in (16, 17, 30, 31) or y == 28) else s1)

    # 3) Woody basal stems emerging from the bark mulch for each of the 3 shrubs
    for scx in (10, 24, 37):
        cv.plot_many([
            (scx - 2, 20, pal.c("wood", 1)), (scx - 1, 19, pal.c("wood", 3)),
            (scx, 20, pal.c("wood", 4)), (scx + 1, 20, pal.c("wood", 2)),
            (scx + 2, 19, pal.c("darkwood", 1)),
            (scx - 1, 21, pal.c("wood", 2)), (scx, 21, pal.c("wood", 1)),
        ])

    # 4) 3 Mounded Multi-Pocket Blueberry Shrubs (rich blue-green `foliage` + `teal` + `lawn`)
    tones_shrub_sun = (
        pal.c("foliage", 0),
        pal.c("teal", 0),
        pal.c("teal", 1),
        pal.c("foliage", 3),
        pal.c("teal", 3),
        pal.c("foliage", 5),
    )
    tones_shrub_shade = (
        pal.c("foliage", 0),
        pal.c("foliage", 1),
        pal.c("teal", 1),
        pal.c("lawn", 2),
        pal.c("foliage", 4),
        pal.c("teal", 4),
    )

    shrub_centers = [(10, 13, 17), (24, 12, 53), (37, 13, 89)]
    for scx, scy, sd in shrub_centers:
        # 4 overlapping mini-pockets per shrub -> lush mounded multi-lobe bush, zero circle look
        paint_foliage_pocket(cv, scx - 4, scy + 2, 5, 5, tones_shrub_shade, seed=sd)
        paint_foliage_pocket(cv, scx + 4, scy + 2, 5, 5, tones_shrub_shade, seed=sd + 7)
        paint_foliage_pocket(cv, scx, scy + 3, 6, 5, tones_shrub_shade, seed=sd + 13)
        paint_foliage_pocket(cv, scx - 1, scy - 2, 6, 5, tones_shrub_sun, seed=sd + 23)

    # 5) Abundant Navy/Blue Berry Clusters across all 3 shrubs + tiny cream bell blossoms
    berry_clusters = [
        # Left shrub
        (7, 11, 0), (12, 10, 1), (9, 16, 0), (14, 15, 1),
        # Center shrub
        (21, 9, 1), (26, 10, 0), (19, 15, 0), (24, 15, 1), (28, 16, 0),
        # Right shrub
        (34, 10, 0), (39, 11, 1), (35, 16, 1), (41, 15, 0),
    ]
    for bx, by, var in berry_clusters:
        stamp_blueberry_cluster(cv, pal, bx, by, variant=var)

    # Tiny white-pink blueberry bell flowers on sunny crown tips + fallen berries on mulch
    for fx, fy in [(9, 6), (23, 5), (36, 6)]:
        cv.plot_many([(fx, fy, pal.c("white", 6)), (fx + 1, fy, pal.c("pink", 5))])
    for mx, my in [(15, 21), (16, 22), (31, 21)]:
        cv.put(mx, my, pal.c("blue", 4))
        cv.put(mx + 1, my, pal.c("navy", 1))

    return cv


# ==============================================================================
# 5. fm-f18-crop-hop-trellis (48x32, organic) — 양조용 홉 덩굴 시렁
# ==============================================================================


def stamp_hop_cone(cv: PixelCanvas, pal: PaletteBank, cx: int, cy: int, *, small: bool = False) -> None:
    """
    Stamp a pendant brewing hop strobile (cone) with overlapping lime-gold papery bracts
    (`midori[3..7]`, `yellow[3..5]`, `green[4]`).
    """
    m2 = pal.c("midori", 2)
    m4 = pal.c("midori", 4)
    m5 = pal.c("midori", 5)
    m6 = pal.c("midori", 6)
    m7 = pal.c("midori", 7)
    y4 = pal.c("yellow", 4)
    g4 = pal.c("green", 4)

    if small:
        cv.put(cx, cy - 1, g4)
        cv.row_span(cx - 1, cy, [m6, m7, m4])
        cv.row_span(cx - 1, cy + 1, [m5, y4, m2])
        cv.put(cx, cy + 2, m4)
    else:
        # 3x5 pine-cone-like papery bract hop cone
        cv.put(cx, cy - 1, g4)
        cv.row_span(cx - 1, cy, [m6, m7, m4])
        cv.row_span(cx - 1, cy + 1, [m7, m5, y4, m2])
        cv.row_span(cx - 1, cy + 2, [m5, m6, m4, m2])
        cv.row_span(cx - 1, cy + 3, [m4, y4, m2])
        cv.put(cx, cy + 4, m2)


def build_hop_trellis(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)

    # 1) Ground shadow + 3/4 tilled earth base ridge (y=24..30)
    for y in range(28, 31):
        cv.hline(3 + (y - 28), 44 - (y - 28), y, pal.c("kuro", 0) if y < 30 else pal.c("asphalt", 1))

    s0, s1, s2, s3, s4 = (
        pal.c("soil", 0), pal.c("soil", 1), pal.c("soil", 2), pal.c("soil", 3), pal.c("soil", 4)
    )
    for y in range(23, 29):
        inset = 4 if y in (23, 28) else 3
        for x in range(inset, 48 - inset):
            h = _hash2d(x, y, 307)
            if x in (inset, 47 - inset):
                cv.put(x, y, s0)
            elif y <= 24:
                cv.put(x, y, s4 if h < 90 else (s3 if h < 190 else pal.c("straw", 2)))
            elif y <= 26:
                cv.put(x, y, s2 if h < 140 else s1)
            else:
                cv.put(x, y, s0 if y == 28 else s1)

    # 2) Timber A-Frame Wire Trellis (3/4 depth: back angled legs + taut training wires + front legs + top ridge beam)
    dw0 = pal.c("darkwood", 0)
    w1 = pal.c("wood", 1)
    w2 = pal.c("wood", 2)
    w3 = pal.c("wood", 3)
    w4 = pal.c("wood", 4)
    cd3 = pal.c("cedar", 3)
    cd4 = pal.c("cedar", 4)
    cd5 = pal.c("cedar", 5)
    wire_hi = pal.c("steel", 5)
    wire_lo = pal.c("steel", 3)
    twine = pal.c("straw", 3)

    # Back-side A-frame angled struts first (darker cedar/wood for 3/4 depth separation)
    for i in range(21):
        y = 4 + i
        lx_back = 7 + (i * 3) // 20  # slopes down-right into back of soil bed
        rx_back = 40 - (i * 3) // 20
        cv.row_span(lx_back, y, [w2, w1])
        cv.row_span(rx_back, y, [w2, dw0])

    # Center timber upright post
    for y in range(4, 26):
        cv.row_span(23, y, [cd4, w2, dw0])

    # Horizontal galvanized training wires at y=10, y=16, y=21 + vertical climbing twine strings
    for wy in (10, 16, 21):
        for x in range(6, 42):
            cv.put(x, wy, wire_hi if x % 2 == 0 else wire_lo)
    for sx in (13, 19, 28, 34):
        for y in range(5, 25):
            cv.put(sx + ((y // 3) % 2), y, twine)

    # Heavy horizontal top cedar ridge beam (`y=2..4`, `x=3..44`) with 3/4 top plane (`y=2`)
    cv.hline(3, 44, 2, cd5)          # 3/4 sunlit top plane of beam
    cv.hline(3, 44, 3, cd4)          # upper front face
    cv.hline(3, 44, 4, w2)           # lower front shadow edge
    cv.put(2, 3, w1)
    cv.put(45, 3, dw0)
    cv.put(2, 4, dw0)
    cv.put(45, 4, dw0)

    # Front A-frame legs sloping forward-outward (`y=3..27`) + cross-brace collar ties (`y=9`)
    for i in range(25):
        y = 3 + i
        lx_front = 6 - (i * 3) // 24
        rx_front = 39 + (i * 3) // 24
        cv.row_span(lx_front, y, [w1, cd5, cd3, dw0])
        cv.row_span(rx_front, y, [w1, cd4, w2, dw0])

    # Cross-brace collar bars & iron bolt gussets on left/right A-frames
    cv.row_span(5, 9, [w1, cd4, cd4, cd3, w2])
    cv.row_span(38, 9, [w1, cd4, cd4, cd3, w2])
    for bx, by in [(6, 3), (24, 3), (40, 3)]:
        cv.plot_many([(bx, by, pal.c("steel", 6)), (bx + 1, by, pal.c("steel", 2))])

    # 3) Climbing Twining Hop Bines & Lobed Foliage (`foliage` + `green` + `midori`)
    tones_hop_leaf = (
        pal.c("foliage", 0),
        pal.c("green", 0),
        pal.c("green", 1),
        pal.c("green", 2),
        pal.c("green", 3),
        pal.c("green", 4),
    )
    vine_pockets = [
        (13, 8, 4, 4, 11), (20, 7, 5, 4, 23), (28, 7, 5, 4, 37), (35, 8, 4, 4, 49),
        (12, 14, 5, 4, 61), (19, 15, 5, 4, 73), (28, 14, 5, 4, 85), (35, 15, 5, 4, 97),
        (14, 20, 4, 4, 109), (20, 21, 4, 3, 121), (27, 21, 4, 3, 133), (34, 20, 4, 4, 145),
    ]
    for vx, vy, rx, ry, sd in vine_pockets:
        paint_foliage_pocket(cv, vx, vy, rx, ry, tones_hop_leaf, seed=sd)

    # Draping vine tendrils over the top cedar beam so it feels organically overgrown
    for tx in (12, 13, 19, 20, 21, 27, 28, 34, 35):
        cv.put(tx, 2, pal.c("green", 4))
        cv.put(tx, 3, pal.c("green", 2))

    # 4) Pendant Bright Lime-Gold Brewing Hop Cones (`strobiles`) hanging in lush curtains
    hop_cones = [
        (11, 8, False), (16, 7, True), (21, 8, False), (26, 7, False), (31, 8, True), (36, 8, False),
        (10, 15, True), (15, 14, False), (19, 15, False), (25, 15, True), (29, 14, False), (34, 15, False), (38, 16, True),
        (13, 21, True), (21, 21, True), (27, 21, True), (35, 21, True),
    ]
    for hx, hy, is_sm in hop_cones:
        stamp_hop_cone(cv, pal, hx, hy, small=is_sm)

    return cv


# ==============================================================================
# 6. fm-f18-crop-lavender-rows (48x32, organic) — 라벤더 허브 꽃밭
# ==============================================================================


def stamp_lavender_spike(
    cv: PixelCanvas,
    pal: PaletteBank,
    x: int,
    base_y: int,
    height: int,
    *,
    hue_shift: int = 0,
) -> None:
    """
    Stamp an upright tapering lavender flower spike rising out of silvery-sage stems,
    blending `navy[2..5]` violet-indigo whorls with `pink[2..5]` lavender-rose sunlit buds.
    """
    stem_hi = pal.c("moss", 4)
    stem_lo = pal.c("moss", 2)
    nv1 = pal.c("navy", 1)
    nv2 = pal.c("navy", 2)
    nv3 = pal.c("navy", 3)
    nv4 = pal.c("navy", 4)
    nv5 = pal.c("navy", 5)
    pk2 = pal.c("pink", 2)
    pk3 = pal.c("pink", 3)
    pk4 = pal.c("pink", 4)
    pk5 = pal.c("pink", 5)

    # Stem at bottom 2px
    cv.put(x, base_y, stem_lo)
    cv.put(x, base_y - 1, stem_hi)

    # Tapering whorled flower spike above stem
    top_y = base_y - 1 - height
    for i, y in enumerate(range(base_y - 2, top_y - 1, -1)):
        is_top = y <= top_y + 1
        if is_top:
            # Sunlit lavender-pink / pale periwinkle tip bud
            cv.put(x, y, pk5 if (hue_shift + i) % 2 == 0 else nv5)
            if y == top_y + 1 and height >= 5:
                cv.put(x + 1, y, nv3 if hue_shift % 2 == 0 else pk3)
        else:
            # Alternating 2-3px wide floret whorls along spike
            widen = (i % 2 == 0)
            if hue_shift % 3 == 0:
                left_c, mid_c, right_c = nv5, pk4, nv2
            elif hue_shift % 3 == 1:
                left_c, mid_c, right_c = pk4, nv4, nv1
            else:
                left_c, mid_c, right_c = nv4, nv5, pk2

            cv.put(x, y, mid_c)
            if widen:
                cv.put(x - 1, y, left_c)
                cv.put(x + 1, y, right_c)
            else:
                cv.put(x + 1, y, nv2)


def paint_stone_planter_bed(cv: PixelCanvas, pal: PaletteBank) -> None:
    """
    Paint a 3/4 raised river-stone-edged herb planter bed (`x=2..45, y=11..30`)
    with top coping rim, interior rich soil, and fitted front stone masonry wall.
    """
    st0 = pal.c("stone", 0)
    st1 = pal.c("stone", 1)
    st2 = pal.c("stone", 2)
    st3 = pal.c("stone", 3)
    st4 = pal.c("stone", 4)
    st5 = pal.c("stone", 5)
    st6 = pal.c("stone", 6)
    fl2 = pal.c("flagstone", 2)
    fl4 = pal.c("flagstone", 4)

    # Opaque 2-tone ground shadow along bottom & right edge
    cv.hline(4, 45, 29, pal.c("kuro", 0))
    cv.hline(5, 44, 30, pal.c("asphalt", 1))
    for y in range(16, 29):
        cv.put(45, y, pal.c("asphalt", 1))

    # Interior dark tilled herb soil (`x=5..42, y=12..22`)
    for y in range(12, 23):
        for x in range(5, 43):
            h = _hash2d(x, y, 409)
            cv.put(x, y, pal.c("soil", 1) if h < 80 else (pal.c("soil", 2) if h < 180 else pal.c("earth", 2)))

    # Back stone rim (`y=11..12, x=4..43`) & left/right side stone coping walls (`y=12..23`)
    for x in range(4, 44):
        joint = (x % 6 == 0)
        cv.put(x, 11, st2 if joint else st5)
        cv.put(x, 12, st1 if joint else st3)

    for y in range(12, 24):
        joint = (y % 4 == 0)
        # Left side curb (sunlit top face)
        cv.row_span(2, y, [st1, st5 if not joint else st2, st6 if not joint else st3, st2])
        # Right side curb (slightly shaded)
        cv.row_span(42, y, [st1, st4 if not joint else st2, st3 if not joint else st1, st0])

    # Front stone coping top lip (`y=22..23, x=2..44`) — clear 3/4 top bevel!
    for x in range(2, 45):
        joint = ((x + 2) % 7 == 0)
        if x in (2, 44):
            cv.put(x, 22, st1)
            cv.put(x, 23, st0)
        else:
            cv.put(x, 22, st3 if joint else (st6 if x < 30 else st5))
            cv.put(x, 23, st1 if joint else (st4 if x < 30 else st3))

    # Front vertical fitted river-stone masonry wall (`y=24..28, x=2..44`)
    # 2 courses of staggered rounded stones (y=24..25 and y=26..28)
    for y in range(24, 29):
        course = 0 if y <= 25 else 1
        offset = 0 if course == 0 else 4
        for x in range(2, 45):
            if x == 2:
                cv.put(x, y, st1)
                continue
            if x == 44 or y == 28:
                cv.put(x, y, st0)
                continue
            if y == 26 and (x + offset) % 2 == 0:
                # Horizontal mortar seam
                cv.put(x, y, st1)
                continue
            local_x = (x + offset) % 7
            if local_x == 0:
                # Vertical mortar joint
                cv.put(x, y, st1 if y < 27 else st0)
            elif local_x in (1, 2) and y in (24, 26):
                cv.put(x, y, st5 if x < 28 else fl4)
            elif local_x == 6 or y == 27:
                cv.put(x, y, st2 if x < 28 else fl2)
            else:
                cv.put(x, y, st4 if x < 26 else st3)


def build_lavender_rows(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)

    # 1) 3/4 Raised River-Stone Planter Bed
    paint_stone_planter_bed(cv, pal)

    # 2) Three lush parallel 3/4 rows (back -> middle -> front) of silvery-sage foliage + lavender spikes
    tones_sage = (
        pal.c("moss", 0),
        pal.c("moss", 1),
        pal.c("moss", 2),
        pal.c("moss", 3),
        pal.c("moss", 4),
        pal.c("moss", 5),
    )

    # Row A (back row: y base ~ 12, spikes rising to y=3..5)
    for cx, sd in [(10, 11), (19, 23), (28, 37), (37, 51)]:
        paint_foliage_pocket(cv, cx, 12, 5, 3, tones_sage, seed=sd)
    back_spikes = [
        (7, 11, 6, 0), (10, 11, 7, 1), (13, 11, 5, 2),
        (16, 11, 6, 1), (19, 11, 7, 0), (22, 11, 6, 2),
        (26, 11, 7, 0), (29, 11, 6, 1), (32, 11, 5, 2),
        (35, 11, 6, 0), (38, 11, 7, 1), (40, 11, 5, 2),
    ]
    for sx, sy, sh, hs in back_spikes:
        stamp_lavender_spike(cv, pal, sx, sy, sh, hue_shift=hs)

    # Dark furrow shadow between back and middle lavender rows
    for x in range(6, 42):
        if x % 3 != 0:
            cv.put(x, 14, pal.c("moss", 0))

    # Row B (middle row: y base ~ 16, spikes rising to y=7..9)
    for cx, sd in [(11, 67), (20, 79), (29, 97), (38, 109)]:
        paint_foliage_pocket(cv, cx, 16, 5, 3, tones_sage, seed=sd)
    mid_spikes = [
        (8, 16, 6, 1), (11, 16, 7, 2), (14, 16, 6, 0),
        (17, 16, 7, 2), (21, 16, 6, 0), (24, 16, 7, 1),
        (27, 16, 6, 2), (30, 16, 7, 0), (34, 16, 6, 1),
        (37, 16, 7, 2), (40, 16, 5, 0),
    ]
    for sx, sy, sh, hs in mid_spikes:
        stamp_lavender_spike(cv, pal, sx, sy, sh, hue_shift=hs)

    # Dark furrow shadow between middle and front lavender rows
    for x in range(6, 42):
        if (x + 1) % 3 != 0:
            cv.put(x, 18, pal.c("moss", 0))

    # Row C (front row spilling slightly over front stone coping: y base ~ 21, spikes rising to y=12..14)
    for cx, sd in [(10, 127), (19, 139), (28, 151), (37, 163)]:
        paint_foliage_pocket(cv, cx, 20, 5, 3, tones_sage, seed=sd)
    front_spikes = [
        (7, 21, 6, 2), (10, 21, 7, 0), (13, 21, 6, 1),
        (16, 21, 6, 0), (20, 21, 7, 1), (23, 21, 6, 2),
        (26, 21, 7, 1), (29, 21, 6, 0), (33, 21, 7, 2),
        (36, 21, 6, 0), (39, 21, 6, 1),
    ]
    for sx, sy, sh, hs in front_spikes:
        stamp_lavender_spike(cv, pal, sx, sy, sh, hue_shift=hs)

    # Delicate lavender sprigs draping just over the sunlit front stone coping (`y=22..23`)
    for dx in (10, 20, 29, 36):
        cv.plot_many([
            (dx, 22, pal.c("moss", 3)),
            (dx + 1, 22, pal.c("moss", 1)),
            (dx, 23, pal.c("pink", 4)),
        ])

    return cv


# ==============================================================================
# Metadata, TemporaryDirectory Staging & `verify_sprite` Gate
# ==============================================================================


SPRITE_SPECS: list[tuple[dict, Callable[[PaletteBank], PixelCanvas]]] = [
    (
        {
            "id": "fm-f18-tree-cherry-orchard",
            "name": "체리 과수원 나무",
            "type": "organic",
            "w": 3,
            "h": 4,
            "urbanClass": "tree-boulevard",
            "tags": ["farm-valley", "farm", "orchard", "tree", "cherry", "fruit"],
            "description": "다층으로 뭉친 짙은 청록 잎주머니 수관 사이로 루비빛 쌍둥이 체리 송이가 주렁주렁 열린 체리 과수원 나무.",
        },
        build_cherry_orchard,
    ),
    (
        {
            "id": "fm-f18-tree-orange-citrus",
            "name": "감귤 오렌지 나무",
            "type": "organic",
            "w": 3,
            "h": 4,
            "urbanClass": "tree-boulevard",
            "tags": ["farm-valley", "farm", "orchard", "tree", "orange", "citrus"],
            "description": "윤기 나는 진초록 감귤 잎사귀 군락에 따스한 주황빛 오렌지가 탐스럽게 매달리고 뿌리 옆에 수확 바구니가 놓인 감귤 오렌지 나무.",
        },
        build_orange_citrus,
    ),
    (
        {
            "id": "fm-f18-tree-golden-pear",
            "name": "황금배 과수원 나무",
            "type": "organic",
            "w": 3,
            "h": 4,
            "urbanClass": "tree-boulevard",
            "tags": ["farm-valley", "farm", "orchard", "tree", "pear", "fruit"],
            "description": "층층이 다듬은 과수원 수관에 황금빛 배가 풍성하게 열리고 나무 지지목이 무거운 가지를 받쳐 주는 황금배 과수원 나무.",
        },
        build_golden_pear,
    ),
    (
        {
            "id": "fm-f18-crop-blueberry-row",
            "name": "블루베리 관목 이랑",
            "type": "organic",
            "w": 3,
            "h": 2,
            "tags": ["farm-valley", "farm", "crop", "blueberry", "berry", "shrub"],
            "description": "수피 멀칭을 깐 밭두둑 위로 분가루가 내려앉은 남보라·청색 블루베리 송이가 가득 열린 3그루 블루베리 관목 이랑.",
        },
        build_blueberry_row,
    ),
    (
        {
            "id": "fm-f18-crop-hop-trellis",
            "name": "양조용 홉 덩굴 시렁",
            "type": "organic",
            "w": 3,
            "h": 2,
            "tags": ["farm-valley", "farm", "crop", "hop", "trellis", "brewing"],
            "description": "목재 A자 지주대와 철선 시렁을 타고 오른 덩굴마다 연두빛 양조용 홉 구과가 주렁주렁 매달린 홉 덩굴 시렁.",
        },
        build_hop_trellis,
    ),
    (
        {
            "id": "fm-f18-crop-lavender-rows",
            "name": "라벤더 허브 꽃밭",
            "type": "organic",
            "w": 3,
            "h": 2,
            "tags": ["farm-valley", "farm", "crop", "lavender", "herb", "flower"],
            "description": "강돌 연석으로 두른 3/4 돋움 화단 위로 은회색 허브 잎과 보라·연분홍 라벤더 꽃이삭이 세 줄로 피어난 라벤더 허브 꽃밭.",
        },
        build_lavender_rows,
    ),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate V05 farm-valley orchard trees & flora crops.")
    parser.add_argument("--out-dir", type=Path, default=PIECES_DIR, help="Destination 1x pieces directory")
    parser.add_argument("--meta-path", type=Path, default=META_PATH, help="Destination metadata JSON path")
    args = parser.parse_args()

    pal = PaletteBank(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.meta_path.parent.mkdir(parents=True, exist_ok=True)

    meta_entries: list[dict] = []

    with tempfile.TemporaryDirectory(prefix="ogv2_v05_farm_orchards_") as tmp:
        stage_dir = Path(tmp)
        print(f"Staging 6 V05 Farm-Valley sprites in {stage_dir} ...")

        for meta, builder_fn in SPRITE_SPECS:
            sid = meta["id"]
            fname = f"{sid}.png"
            exp_w, exp_h = int(meta["w"]) * 16, int(meta["h"]) * 16

            canvas = builder_fn(pal)
            if (canvas.w, canvas.h) != (exp_w, exp_h):
                raise AssertionError(f"{fname}: canvas {(canvas.w, canvas.h)} != {(exp_w, exp_h)}")

            staged_png = stage_dir / fname
            canvas.to_image().save(staged_png, format="PNG")

            report = verify_sprite(
                staged_png,
                allowed_rgb,
                forbid_pure_black=True,
                urban_class=meta.get("urbanClass"),
            )
            if (
                not report.ok
                or report.palette_violations != 0
                or report.alpha_violations != 0
                or report.pure_black_pixels != 0
                or (report.width, report.height) != (exp_w, exp_h)
            ):
                raise AssertionError(f"{fname} FAILED verify_sprite: {report}")

            dest_png = args.out_dir / fname
            shutil.copy2(staged_png, dest_png)
            meta_entries.append(dict(meta))

            print(
                f"  [PASS] {fname:36s} {report.width:2d}x{report.height:<2d} "
                f"opaque={report.opaque_pixels:4d} colors={report.unique_colors:2d} "
                f"pv={report.palette_violations} av={report.alpha_violations} "
                f"#000000={report.pure_black_pixels}"
            )

        staged_meta = stage_dir / "meta_v05.json"
        staged_meta.write_text(
            json.dumps(meta_entries, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        shutil.copy2(staged_meta, args.meta_path)
        print(f"Wrote metadata -> {args.meta_path} ({len(meta_entries)} items)")


if __name__ == "__main__":
    main()
