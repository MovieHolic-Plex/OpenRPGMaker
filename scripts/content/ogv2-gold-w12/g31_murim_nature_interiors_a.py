#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Wave 12 — Worker G31
Murim-Wuxia Nature, Cliff Pavilion & Feast/Alchemy (6 Gold Standard Sprites)
=============================================================================

Generates 6 strictly palette-locked (`harness/object-gen-v2/palettes/murim-wuxia.json`,
`pv=0`), binary-alpha (`av=0`), zero-pure-black (`#000000` == 0) 3/4 top-down pixel-art
sprites on the 16px grid for `tiledata/murim-wuxia/ogv2-w12`:

1. `mu-w12-weeping-willow.png`       (4x5 = 64x80 px — 강변 수양버들 거목)
2. `mu-w12-red-maple-tree.png`       (4x5 = 64x80 px — 화산파 단풍 고목)
3. `mu-w12-stone-chess-pavilion.png` (4x4 = 64x64 px — 산정 육각 바둑 정자)
4. `mu-w12-cliff-waterfall-pool.png` (4x5 = 64x80 px — 절벽 폭포수와 수련 담소)
5. `mu-w12-in-banquet-roundtable.png`(4x3 = 64x48 px — 무림맹 연회 회전 대원탁)
6. `mu-w12-in-pill-alchemy-stove.png`(3x3 = 48x48 px — 실내 팔괘 청동 연단로)

Visual & Architectural Craft Anchors:
- `harness/object-gen-v2/references/mc-c-city-tree-keyaki.png` (multi-cluster scalloped
  foliage pockets, directional NW sunlit / SE crevice soft material outlines, furrowed bark)
- `harness/object-gen-v2/references/mc-c-campus-aid-counter.png` (crisp 3/4 top plane depth,
  unmistakable miniature props at 1x, material-colored [0] soft contours)
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Callable, Iterable, Sequence

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
DEFAULT_STAGE_DIR = REPO_ROOT / "tiledata" / "murim-wuxia" / "ogv2-w12" / "_stage_g31"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


# ==============================================================================
# Palette Bank & Strict Binary-Alpha Pixel Canvas
# ==============================================================================


class PaletteBank:
    """Deterministic color lookup over `murim-wuxia.json` ramps (`pv=0`, zero `#000000`)."""

    def __init__(self, palette_path: Path = DEFAULT_PALETTE) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        self.allowed_rgb: set[tuple[int, int, int]] = set()
        for ramp_name, hex_list in raw["ramps"].items():
            parsed: list[RGBA] = []
            for hx in hex_list:
                s = hx.strip()
                rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
                if rgb == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 forbidden in {ramp_name}")
                parsed.append((rgb[0], rgb[1], rgb[2], 255))
                self.allowed_rgb.add(rgb)
            self.ramps[ramp_name] = parsed

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def ramp(self, name: str) -> list[RGBA]:
        return list(self.ramps[name])


def h2d(x: int, y: int, seed: int = 0) -> int:
    """Fast deterministic 2D integer hash for organic bark/stone/leaf micro-texture."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0x7FFFFFFF


class PixelCanvas:
    """Integer-grid RGBA pixel canvas enforcing locked palette & binary alpha (`0` or `255`)."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.px: list[list[RGBA]] = [
            [TRANSPARENT for _ in range(width)] for _ in range(height)
        ]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def is_opaque(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.px[y][x][3] == 255

    def get(self, x: int, y: int) -> RGBA:
        return self.px[y][x] if self.in_bounds(x, y) else TRANSPARENT

    def put(self, x: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if not self.in_bounds(x, y):
            return
        if color[3] == 0:
            if not only_empty:
                self.px[y][x] = TRANSPARENT
            return
        rgb = (color[0], color[1], color[2])
        if rgb not in self.pal.allowed_rgb:
            raise ValueError(f"Palette violation {rgb} at ({x}, {y})")
        if only_empty and self.px[y][x][3] != 0:
            return
        self.px[y][x] = (rgb[0], rgb[1], rgb[2], 255)

    def hline(self, x0: int, x1: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(xa, xb + 1):
            self.put(x, y, color, only_empty=only_empty)

    def vline(self, x: int, y0: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(ya, yb + 1):
            self.put(x, y, color, only_empty=only_empty)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.put(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, brush: int = 1) -> None:
        """Bresenham integer line with optional square/cross pixel thickness."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            if brush <= 1:
                self.put(x, y, color)
            elif brush == 2:
                self.put(x, y, color)
                self.put(x + 1, y, color)
                self.put(x, y + 1, color)
            else:
                r = brush // 2
                for oy in range(-r, r + 1):
                    for ox in range(-r, r + 1):
                        if abs(ox) + abs(oy) <= r + 1:
                            self.put(x + ox, y + oy, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def poly_fill(self, pts: Sequence[tuple[float, float]], color: RGBA) -> set[tuple[int, int]]:
        """Scanline integer polygon fill returning all filled coordinates."""
        filled: set[tuple[int, int]] = set()
        if len(pts) < 3:
            return filled
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            sy = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= sy < y2) or (y2 <= sy < y1):
                    t = (sy - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    self.put(x, y, color)
                    filled.add((x, y))
        return filled

    def ellipse_mask(
        self, cx: float, cy: float, rx: float, ry: float
    ) -> set[tuple[int, int]]:
        pts: set[tuple[int, int]] = set()
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    pts.add((x, y))
        return pts

    def paint_shadow_ellipse(
        self, cx: float, cy: float, rx: float, ry: float, *, jagged: bool = True, seed: int = 7
    ) -> None:
        """2-step grounded contact shadow (`asphalt[0..1]`, strictly non-black `#1c1a2c`/`#2a2838`)."""
        outer = self.pal.c("asphalt", 1)
        inner = self.pal.c("asphalt", 0)
        x0 = max(0, int(math.floor(cx - rx - 2)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 2)))
        y0 = max(0, int(math.floor(cy - ry - 2)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 2)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                jitter = (((h2d(x, y, seed) % 9) - 4) * 0.03) if jagged else 0.0
                d2 = dx * dx + dy * dy
                if d2 <= (0.74 + jitter) ** 2:
                    self.put(x, y, inner, only_empty=True)
                elif d2 <= (1.0 + jitter) ** 2:
                    self.put(x, y, outer, only_empty=True)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        flat: list[RGBA] = [px for row in self.px for px in row]
        im.putdata(flat)
        return im


def sculpt_keyaki_cluster(
    cv: PixelCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    tones: Sequence[RGBA],
    *,
    nw_contour: RGBA,
    se_contour: RGBA,
    seed: int,
    cast_crevice: bool = True,
    lobe_amp: float = 1.0,
) -> set[tuple[int, int]]:
    """
    Sculpt ONE overlapping multi-lobed leafy bough cluster following `mc-c-city-tree-keyaki.png`:
    - Angular leaf-tuft harmonics prevent smooth lollipop ovals.
    - Interior is broken into 2-4px diagonal leaf-blade tufts stepping across `tones[0..5]`.
    - Casts a 1-2px deep cool under-bough crevice onto lower overlapping clusters.
    """
    assert len(tones) == 6
    mask: set[tuple[int, int]] = set()
    x0 = max(1, int(math.floor(cx - rx - 4)))
    x1 = min(cv.w - 2, int(math.ceil(cx + rx + 4)))
    y0 = max(1, int(math.floor(cy - ry - 4)))
    y1 = min(cv.h - 2, int(math.ceil(cy + ry + 4)))

    p1 = (seed % 31) * 0.19
    p2 = (seed % 23) * 0.31
    p3 = (seed % 17) * 0.43

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            ang = math.atan2(dy, dx)
            h5 = 0.13 * lobe_amp * math.sin(5.0 * ang + p1)
            h8 = 0.08 * lobe_amp * math.cos(8.0 * ang - p2)
            h13 = 0.06 * lobe_amp * math.sin(13.0 * ang + p3)
            tuft = ((h2d(x // 2, y // 2, seed) % 100) / 100.0 - 0.5) * 0.10
            lim = 1.0 + h5 + h8 + h13 + tuft
            if dx * dx + dy * dy <= lim * lim:
                mask.add((x, y))

    # Strip single-pixel burrs for clean 2-4px tuft silhouettes
    cleaned: set[tuple[int, int]] = set()
    for x, y in mask:
        nbrs = sum(
            1
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if (nx, ny) in mask
        )
        if nbrs >= 2:
            cleaned.add((x, y))
    mask = cleaned

    # Cast deep cool shadow pocket onto lower boughs directly beneath SE lip
    if cast_crevice:
        for x, y in mask:
            for ox, oy in ((0, 1), (1, 1), (-1, 1), (0, 2)):
                tx, ty = x + ox, y + oy
                if (tx, ty) not in mask and cv.is_opaque(tx, ty):
                    cv.put(tx, ty, tones[0] if oy == 1 else tones[1])

    for x, y in sorted(mask, key=lambda pt: (pt[1], pt[0])):
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        is_edge = any(
            (x + ox, y + oy) not in mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            illum_e = -0.60 * dx - 0.80 * dy
            if illum_e > 0.16:
                cv.put(x, y, nw_contour)
            elif illum_e > -0.14 and (h2d(x, y, seed + 5) % 3 == 0):
                cv.put(x, y, nw_contour)
            else:
                cv.put(x, y, se_contour)
            continue

        # 2-4px sloped leaf-tuft cells + directional NW daylight
        cell_x = (x + (y // 2)) // 3
        cell_y = (y - (x // 3)) // 2
        cell_h = (h2d(cell_x, cell_y, seed + 11) % 100) / 100.0
        local_blade = ((x + y) % 3 == 0) and (h2d(x, y, seed + 19) % 4 == 0)

        # Sunlit top-left bias (-dx, -dy) with deep pocket notches between internal sub-lobes
        sun = -0.52 * dx - 0.72 * dy + (cell_h - 0.5) * 0.48
        pocket_wave = math.sin(dx * 4.1 + p1) * math.cos(dy * 4.3 - p2)
        if pocket_wave < -0.52 and dy > -0.25:
            idx = 0 if dy > 0.25 else 1
        elif sun > 0.52:
            idx = 5 if (cell_h > 0.38 or local_blade) else 4
        elif sun > 0.22:
            idx = 4 if cell_h > 0.32 else 3
        elif sun > -0.08:
            idx = 3 if cell_h > 0.40 else 2
        elif sun > -0.36:
            idx = 2 if cell_h > 0.45 else 1
        else:
            idx = 1 if (cell_h > 0.62 and dy < 0.55) else 0
        cv.put(x, y, tones[idx])

    # Punch deliberate 2-3px internal leaf-crevice pockets & sunlit crown leaflets
    for k in range(5):
        ang = p2 + k * 1.25
        px = int(round(cx + math.cos(ang) * rx * 0.42))
        py = int(round(cy + math.sin(ang) * ry * 0.42))
        if (px, py) in mask and (px + 1, py) in mask:
            if math.sin(ang) > 0.05:
                cv.put(px, py, tones[0])
                cv.put(px + 1, py, tones[1])
            else:
                cv.put(px, py, tones[5])
                if (px, py - 1) in mask:
                    cv.put(px, py - 1, tones[4])

    return mask


def sculpt_craggy_rock(
    cv: PixelCanvas,
    pts: Sequence[tuple[float, float]],
    ramps: Sequence[RGBA],
    *,
    seed: int = 1,
    moss_tones: Sequence[RGBA] | None = None,
) -> set[tuple[int, int]]:
    """Sculpt a 3/4 faceted scholar's rock / cliff boulder with top bevel, fissures & moss."""
    assert len(ramps) >= 6
    mask = cv.poly_fill(pts, ramps[2])
    if not mask:
        return mask
    xs = [p[0] for p in mask]
    ys = [p[1] for p in mask]
    cx = (min(xs) + max(xs)) * 0.5
    cy = (min(ys) + max(ys)) * 0.5
    rx = max(2.0, (max(xs) - min(xs)) * 0.5)
    ry = max(2.0, (max(ys) - min(ys)) * 0.5)

    for x, y in mask:
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        edge = any(
            (x + ox, y + oy) not in mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        top_edge = (x, y - 1) not in mask
        bot_edge = (x, y + 1) not in mask
        if edge:
            if top_edge and dx < 0.35:
                cv.put(x, y, ramps[1])
            elif bot_edge or dx > 0.35:
                cv.put(x, y, ramps[0])
            else:
                cv.put(x, y, ramps[1])
            continue

        # Faceted strata planes + angular cleavage
        strata = ((x // 3) + (y // 2) * 2 + (h2d(x // 2, y // 2, seed) % 3)) % 5
        illum = -0.48 * dx - 0.74 * dy + (strata - 2) * 0.11
        if (x, y - 2) not in mask and dx < 0.35:
            cv.put(x, y, ramps[5] if dx < -0.1 else ramps[4])
        elif illum > 0.38:
            cv.put(x, y, ramps[5])
        elif illum > 0.12:
            cv.put(x, y, ramps[4])
        elif illum > -0.18:
            cv.put(x, y, ramps[3])
        elif illum > -0.44:
            cv.put(x, y, ramps[2])
        else:
            cv.put(x, y, ramps[1])

    # Optional mossy top cushions
    if moss_tones and len(moss_tones) >= 4:
        for x, y in sorted(mask):
            if (x, y - 1) not in mask and (x, y + 1) in mask and (x, y + 2) in mask:
                if (h2d(x // 2, y, seed + 33) % 10) < 6:
                    cv.put(x, y + 1, moss_tones[3 if x < cx else 2])
                    if (h2d(x, y, seed + 41) % 3) == 0:
                        cv.put(x, y + 2, moss_tones[1])
    return mask

# ==============================================================================
# Sprite 1: `mu-w12-weeping-willow.png` (4x5 tiles = 64x80 px — 강변 수양버들 거목)
# ==============================================================================


def _paint_willow_frond_strand(
    cv: PixelCanvas,
    x_start: int,
    y_start: int,
    length: int,
    tones: Sequence[RGBA],
    *,
    breeze_px: float = 1.8,
    seed: int = 0,
    highlight_top: bool = True,
) -> None:
    """
    Paint one graceful wind-drifted weeping willow frond strand (`수양버들 가지`)
    with alternating 2px opposing leaflet pairs and tapered chartreuse tip.
    """
    assert len(tones) >= 5
    phase = (h2d(x_start, y_start, seed) % 10) * 0.25
    for step in range(length):
        t = step / max(1, length - 1)
        # Gentle S/catenary breeze drift toward right-foreground as strand descends
        sway = breeze_px * (t ** 1.35) + 0.55 * math.sin(t * 3.4 + phase)
        x = int(round(x_start + sway))
        y = y_start + step
        if not cv.in_bounds(x, y):
            continue

        # Vertical gradient: sunlit top attachment -> lush mid jade -> tapered tip
        if t < 0.22 and highlight_top:
            stem_col = tones[4] if (step % 2 == 0) else tones[3]
        elif t < 0.58:
            stem_col = tones[3] if ((step + seed) % 3 != 0) else tones[2]
        elif t < 0.85:
            stem_col = tones[2] if (step % 2 == 0) else tones[3]
        else:
            # Delicate chartreuse-jade tip
            stem_col = tones[4] if step == length - 1 else tones[2]

        # Skip 1px near bottom on select strands for airy feathered willow tips
        if step == length - 2 and (seed % 3 == 1):
            continue
        cv.put(x, y, stem_col)

        # Opposing willow lance-leaflets every 3px down the hanging stem
        if 2 <= step <= length - 3 and (step + (seed % 3)) % 3 == 0:
            side = -1 if ((step // 3 + seed) % 2 == 0) else 1
            lx = x + side
            if cv.in_bounds(lx, y):
                leaf_col = tones[4] if (t < 0.45 and side == -1 and highlight_top) else (
                    tones[3] if t < 0.68 else tones[2]
                )
                cv.put(lx, y, leaf_col)
                if cv.in_bounds(lx, y + 1) and t < 0.55 and (seed + step) % 3 == 0:
                    cv.put(lx, y + 1, tones[2])


def build_weeping_willow(pal: PaletteBank) -> PixelCanvas:
    """
    1. `mu-w12-weeping-willow.png` (64x80 px = 4x5 tiles — 강변 수양버들 거목)
    Ancient Jiangnan riverside weeping willow with twisted gnarled dark-brown trunk,
    mossy Taihu scholar's rocks & clutching roots, 8 Keyaki-grammar canopy clusters,
    and cascading curtains of jade/chartreuse willow fronds with airy sky/trunk gaps.
    """
    cv = PixelCanvas(64, 80, pal)

    # 1. Grounded 2-step riverside contact shadow (y=70..78)
    cv.paint_shadow_ellipse(32.0, 74.0, 25.5, 4.4, jagged=True, seed=101)
    cv.paint_shadow_ellipse(18.5, 73.5, 11.0, 3.2, jagged=True, seed=103)
    cv.paint_shadow_ellipse(46.0, 74.2, 11.5, 3.2, jagged=True, seed=107)

    # Palette ramps for rocks, moss, bark, and willow foliage
    rock_ramp = [pal.c("stone", 0), pal.c("stone", 1), pal.c("flagstone", 2), pal.c("stone", 3), pal.c("stone", 4), pal.c("stone", 5)]
    moss_ramp = [pal.c("moss", i) for i in range(5)]

    # 2. Rear/Side Mossy Jiangnan Taihu Scholar's Rocks (`태호석`) at root base
    left_rock_pts = [(9, 73), (8, 69), (11, 64), (16, 62), (22, 63), (25, 67), (24, 73), (15, 74)]
    sculpt_craggy_rock(cv, left_rock_pts, rock_ramp, seed=11, moss_tones=moss_ramp)
    # Taihu rock hollow aperture (`태호석 구멍`) showing deep cool crevice
    for hx, hy, hc in [(15, 68, pal.c("stone", 0)), (16, 68, pal.c("asphalt", 0)), (15, 69, pal.c("asphalt", 1)), (16, 69, pal.c("stone", 1)), (17, 67, pal.c("stone", 4))]:
        cv.put(hx, hy, hc)

    right_rock_pts = [(39, 73), (41, 67), (46, 65), (52, 66), (55, 70), (53, 74), (44, 75)]
    sculpt_craggy_rock(cv, right_rock_pts, rock_ramp, seed=23, moss_tones=moss_ramp)
    sculpt_craggy_rock(cv, [(13, 75), (14, 72), (18, 72), (20, 74), (17, 76)], rock_ramp, seed=31, moss_tones=None)

    # 3. Back-layer dark willow frond curtain BEHIND the trunk for 3D depth (y=28..61)
    back_frond_tones = [pal.c("foliage", 0), pal.c("foliage", 1), pal.c("foliage", 2), pal.c("foliage", 3), pal.c("moss", 3)]
    back_curtain_specs = [(13, 30, 26), (17, 28, 29), (21, 29, 27), (25, 27, 25), (37, 28, 26), (41, 27, 29), (45, 29, 27), (49, 31, 25)]
    for idx, (bx, by, blen) in enumerate(back_curtain_specs):
        _paint_willow_frond_strand(cv, bx, by, blen, back_frond_tones, breeze_px=1.3, seed=200 + idx * 7, highlight_top=False)

    # 4. Ancient Twisted Gnarled Willow Trunk, Forked Boughs & Clutching Roots (y=28..75)
    b0, b1 = pal.c("darkwood", 0), pal.c("darkwood", 2)
    b2, b3, b4, b5 = pal.c("wood", 2), pal.c("wood", 3), pal.c("wood", 4), pal.c("cedar", 4)

    # Sculpt sinuous trunk core (y=33..73): leans left around y=50 then flares into wide base
    for y in range(33, 74):
        t = (y - 33) / 40.0
        center_x = 31.0 - 2.3 * math.sin(t * math.pi * 0.95) + 1.2 * (t ** 2)
        half_w = 2.8 + 1.4 * (t ** 1.6) + (2.6 * ((max(0.0, t - 0.72) / 0.28) ** 1.8))
        xl = int(round(center_x - half_w))
        xr = int(round(center_x + half_w))
        for x in range(xl, xr + 1):
            rel = (x - xl) / max(1, xr - xl)
            # Furrowed diagonal bark ridges twisting up the ancient trunk
            furrow = ((x + (y // 2)) + (h2d(x, y // 2, 77) % 2)) % 4
            if x == xl:
                col = b1 if rel == 0 and y < 64 else b0
            elif x == xr:
                col = b0
            elif rel < 0.28:
                col = b5 if (furrow == 0 and y < 62) else b4
            elif rel < 0.56:
                col = b4 if furrow == 1 else (b2 if furrow == 3 else b3)
            elif rel < 0.80:
                col = b2 if furrow != 2 else b1
            else:
                col = b1
            cv.put(x, y, col)

    # Gnarled hollow knot (`옹이 구멍`) at mid-trunk (x=28..31, y=52..56)
    cv.rect(29, 53, 30, 55, b0)
    cv.put(28, 53, b4)
    cv.put(28, 54, b5)
    cv.put(28, 55, b3)
    cv.put(29, 52, b4)
    cv.put(30, 52, b3)
    cv.put(31, 54, b1)
    cv.put(29, 56, b2)
    cv.put(30, 56, b1)

    # Clutching surface roots gripping the left & right scholar's rocks + front soil
    root_paths = [
        # Far-left root wrapping over left Taihu rock shoulder
        [(27, 68), (23, 69), (19, 71), (15, 73), (12, 74)],
        # Mid-left foreground root claw
        [(28, 70), (25, 72), (22, 74), (20, 75)],
        # Center-front anchor root
        [(31, 71), (30, 74), (29, 75)],
        # Mid-right root gripping right boulder
        [(35, 70), (39, 72), (43, 74), (46, 75)],
        # Far-right root over rock crevice
        [(36, 68), (41, 69), (45, 70), (49, 72)],
    ]
    for r_idx, rpts in enumerate(root_paths):
        for i in range(len(rpts) - 1):
            x0, y0 = rpts[i]
            x1, y1 = rpts[i + 1]
            cv.line(x0, y0, x1, y1, b2, brush=2)
            cv.line(x0, y0 - 1, x1, y1 - 1, b4 if r_idx < 3 else b3, brush=1)
            cv.line(x0, y0 + 1, x1, y1 + 1, b0, brush=1)

    # Moss patches creeping up root crotch
    for mx, my, mi in [
        (26, 69, 3), (27, 68, 4), (33, 71, 2), (34, 70, 3), (23, 70, 3), (40, 71, 2),
    ]:
        cv.put(mx, my, pal.c("moss", mi))

    # 4 Sweeping Primary Structural Boughs spreading into the canopy (y=24..40)
    bough_specs = [
        # Left sweeping lower bough
        [(29, 40), (22, 36), (15, 33), (10, 32)],
        # Upper-left crown bough
        [(30, 35), (25, 28), (20, 22), (17, 19)],
        # Upper-right crown bough
        [(32, 35), (37, 28), (43, 22), (47, 20)],
        # Right sweeping lower bough
        [(33, 40), (40, 36), (48, 33), (53, 33)],
    ]
    for b_idx, bpts in enumerate(bough_specs):
        for i in range(len(bpts) - 1):
            x0, y0 = bpts[i]
            x1, y1 = bpts[i + 1]
            cv.line(x0, y0, x1, y1, b2, brush=2)
            cv.line(x0, y0 - 1, x1, y1 - 1, b4 if b_idx < 2 else b3, brush=1)
            cv.line(x0, y0 + 1, x1, y1 + 1, b0, brush=1)

    # 5. 8 Cascading Multi-Cluster Canopy Pockets (`mc-c-city-tree-keyaki.png` grammar!)
    willow_shade_tones = [pal.c("foliage", 0), pal.c("foliage", 1), pal.c("foliage", 2), pal.c("foliage", 3), pal.c("foliage", 4), pal.c("moss", 4)]
    willow_sun_tones = [pal.c("foliage", 0), pal.c("foliage", 2), pal.c("foliage", 3), pal.c("foliage", 4), pal.c("foliage", 5), pal.c("foliage", 6)]
    willow_gold_tones = [pal.c("foliage", 1), pal.c("foliage", 2), pal.c("foliage", 4), pal.c("moss", 4), pal.c("foliage", 6), pal.c("moss", 5)]
    nw_edge, se_edge = pal.c("foliage", 1), pal.c("foliage", 0)

    # Order back-to-front / bottom-to-top so upper sunlit clusters overhang lower pockets
    clusters = [
        (12.5, 30.5, 9.5, 7.2, willow_shade_tones, 301, False),
        (51.5, 31.5, 9.8, 7.5, willow_shade_tones, 307, False),
        (32.0, 29.5, 11.0, 7.8, willow_shade_tones, 313, True),
        (45.5, 22.0, 10.8, 8.2, willow_sun_tones, 319, True),
        (19.0, 21.0, 11.2, 8.4, willow_sun_tones, 329, True),
        (24.5, 27.5, 9.2, 6.8, willow_sun_tones, 337, True),
        (39.5, 28.0, 9.2, 6.8, willow_sun_tones, 347, True),
        (31.0, 13.5, 12.2, 8.6, willow_gold_tones, 353, True),
    ]
    for cx, cy, rx, ry, tones, sd, crev in clusters:
        sculpt_keyaki_cluster(cv, cx, cy, rx, ry, tones, nw_contour=nw_edge, se_contour=se_edge, seed=sd, cast_crevice=crev)

    # Re-expose peek-through gnarled trunk crotch & branch fork shadow in center (y=33..39)
    for py in range(34, 40):
        cv.put(30, py, b3 if py > 35 else b1)
        cv.put(31, py, b2 if py > 35 else b0)
        cv.put(32, py, b1 if py > 36 else b0)
    cv.line(28, 36, 24, 33, b1, brush=1)
    cv.line(34, 36, 38, 34, b0, brush=1)

    # 6. Signature Cascading Curtain of Trailing Willow Fronds (foreground & mid-ground)
    fg_sun_fronds = [pal.c("foliage", 0), pal.c("foliage", 2), pal.c("foliage", 4), pal.c("foliage", 5), pal.c("foliage", 6)]
    fg_chartreuse_fronds = [pal.c("foliage", 1), pal.c("moss", 3), pal.c("foliage", 5), pal.c("moss", 5), pal.c("yellow", 4)]
    fg_mid_fronds = [pal.c("foliage", 0), pal.c("foliage", 1), pal.c("foliage", 3), pal.c("foliage", 4), pal.c("moss", 4)]

    # Carefully spaced curtains leaving center trunk window (x=27..35 below y=45) open!
    curtain_strands = [
        # Left outer cascading curtain (long, lush sunlit chartreuse-jade)
        (4, 31, 26, fg_mid_fronds, 1.4, True),
        (7, 27, 34, fg_sun_fronds, 1.7, True),
        (10, 24, 39, fg_chartreuse_fronds, 1.9, True),
        (13, 22, 42, fg_sun_fronds, 1.8, True),
        (16, 25, 36, fg_chartreuse_fronds, 1.6, True),
        (19, 26, 35, fg_sun_fronds, 1.5, True),
        (22, 29, 29, fg_chartreuse_fronds, 1.4, True),
        (25, 31, 21, fg_mid_fronds, 1.1, True),
        # High central shorter veil fronds framing the trunk fork without hiding trunk
        (28, 29, 11, fg_sun_fronds, 0.8, True),
        (34, 30, 10, fg_mid_fronds, 0.9, False),
        # Right cascading curtain (rich jade & cool river-breeze shadow depth)
        (37, 30, 22, fg_mid_fronds, 1.3, True),
        (40, 28, 31, fg_sun_fronds, 1.6, True),
        (43, 25, 37, fg_chartreuse_fronds, 1.8, True),
        (46, 23, 40, fg_sun_fronds, 1.9, True),
        (49, 25, 37, fg_mid_fronds, 1.8, False),
        (52, 27, 34, fg_sun_fronds, 1.7, True),
        (55, 29, 30, fg_mid_fronds, 1.5, False),
        (58, 32, 24, back_frond_tones, 1.2, False),
    ]
    for idx, (sx, sy, slen, ftones, bpx, htop) in enumerate(curtain_strands):
        _paint_willow_frond_strand(
            cv, sx, sy, slen, ftones,
            breeze_px=bpx, seed=400 + idx * 13, highlight_top=htop,
        )

    # Extra sunlit crown golden-chartreuse sprig accents on NW top dome
    crown_sparkles = [
        (23, 8), (24, 8), (27, 6), (28, 6), (31, 6), (14, 15), (15, 15),
        (18, 13), (39, 16), (40, 16), (21, 22), (22, 22),
    ]
    for sx, sy in crown_sparkles:
        if cv.is_opaque(sx, sy):
            cv.put(sx, sy, pal.c("yellow", 4) if (sx + sy) % 3 == 0 else pal.c("moss", 5))

    # Fallen willow leaves & golden catkins on base shadow and scholar's rocks
    fallen_willow = [
        (11, 75, pal.c("foliage", 5)),
        (12, 75, pal.c("moss", 4)),
        (23, 76, pal.c("moss", 5)),
        (24, 76, pal.c("foliage", 4)),
        (36, 76, pal.c("foliage", 5)),
        (48, 76, pal.c("moss", 4)),
        (49, 76, pal.c("yellow", 4)),
        (53, 74, pal.c("foliage", 4)),
    ]
    for fx, fy, fcol in fallen_willow:
        cv.put(fx, fy, fcol)

    return cv


# ==============================================================================
# Sprite 2: `mu-w12-red-maple-tree.png` (4x5 tiles = 64x80 px — 화산파 단풍 고목)
# ==============================================================================


def _stamp_maple_star_sprig(
    cv: PixelCanvas, cx: int, cy: int, core: RGBA, tip: RGBA, shade: RGBA | None = None
) -> None:
    """Stamp a crisp 3-5px serrated 5-point autumn maple leaf sprig accent."""
    cv.put(cx, cy, core)
    cv.put(cx - 1, cy, tip)
    cv.put(cx, cy - 1, tip)
    cv.put(cx + 1, cy, core)
    if shade is not None:
        cv.put(cx, cy + 1, shade)


def build_red_maple_tree(pal: PaletteBank) -> PixelCanvas:
    """
    2. `mu-w12-red-maple-tree.png` (64x80 px = 4x5 tiles — 화산파 단풍 고목)
    Mount Hua (`화산파`) cliffside ancient windswept autumn maple with S-curved dark
    bark trunk, mossy granite crag, 16 fallen crimson/amber maple leaves on ground,
    and 8 scalloped multi-tier foliage clouds (`maple`/`red`/`orange`/`yellow` +
    deep `maple[0]`/`ink[0]` under-bough crevices).
    """
    cv = PixelCanvas(64, 80, pal)

    # 1. Grounded 2-step mountain-cliff base contact shadow (y=70..78)
    cv.paint_shadow_ellipse(32.5, 74.2, 24.5, 4.3, jagged=True, seed=501)
    cv.paint_shadow_ellipse(20.0, 73.5, 11.5, 3.3, jagged=True, seed=509)

    # 2. Craggy Mount Hua cliff-granite outcrop (`화산 암석`) wedged under left roots
    hua_rock_ramp = [
        pal.c("kawara", 0),
        pal.c("kawara", 1),
        pal.c("stone", 2),
        pal.c("stone", 3),
        pal.c("stone", 4),
        pal.c("stone", 5),
    ]
    moss_ramp = [
        pal.c("moss", 0),
        pal.c("moss", 1),
        pal.c("moss", 2),
        pal.c("moss", 3),
        pal.c("moss", 4),
    ]
    cliff_boulder = [
        (10, 74), (9, 69), (12, 63), (18, 61), (24, 63), (27, 68), (25, 74), (16, 75),
    ]
    sculpt_craggy_rock(cv, cliff_boulder, hua_rock_ramp, seed=55, moss_tones=moss_ramp)

    right_ledge = [
        (43, 74), (45, 70), (50, 69), (54, 72), (52, 75), (46, 75),
    ]
    sculpt_craggy_rock(cv, right_ledge, hua_rock_ramp, seed=61, moss_tones=None)

    # 3. Dramatic Windswept S-Curved Ancient Maple Trunk & Structural Limbs (y=24..75)
    m0 = pal.c("darkwood", 0)
    m1 = pal.c("darkwood", 2)
    m2 = pal.c("wood", 1)
    m3 = pal.c("wood", 2)
    m4 = pal.c("wood", 3)
    m5 = pal.c("cha", 4)

    # S-curve trunk centerline: rises from root at x=34, sweeps right to x=39 at y=58,
    # bends dramatically left to x=29 at y=42, then rises into crown at x=32 at y=28!
    for y in range(28, 74):
        t = (y - 28) / 45.0
        scurve = 4.6 * math.sin((t - 0.18) * math.pi * 1.55)
        cx = 33.2 + scurve
        half_w = 2.2 + 1.5 * (t ** 1.35) + (2.9 * ((max(0.0, t - 0.74) / 0.26) ** 1.7))
        xl = int(round(cx - half_w))
        xr = int(round(cx + half_w))
        for x in range(xl, xr + 1):
            rel = (x - xl) / max(1, xr - xl)
            plate = ((x // 2) + (y // 3) + (h2d(x, y // 3, 89) % 2)) % 4
            if x == xl:
                col = m1 if y < 64 else m0
            elif x == xr:
                col = m0
            elif rel < 0.30:
                col = m5 if (plate == 0 and y < 65) else m4
            elif rel < 0.58:
                col = m4 if plate == 1 else m3
            elif rel < 0.82:
                col = m2 if plate != 2 else m1
            else:
                col = m1
            cv.put(x, y, col)

    # Sweeping exposed surface roots anchoring onto granite crag & cliff soil
    maple_roots = [
        [(31, 68), (26, 69), (21, 71), (16, 74)],
        [(33, 71), (29, 73), (25, 75)],
        [(36, 72), (35, 75)],
        [(39, 70), (43, 72), (48, 74), (51, 75)],
        [(40, 68), (44, 69), (47, 71)],
    ]
    for r_i, rpts in enumerate(maple_roots):
        for i in range(len(rpts) - 1):
            x0, y0 = rpts[i]
            x1, y1 = rpts[i + 1]
            cv.line(x0, y0, x1, y1, m3, brush=2)
            cv.line(x0, y0 - 1, x1, y1 - 1, m4 if r_i < 2 else m3, brush=1)
            cv.line(x0, y0 + 1, x1, y1 + 1, m0, brush=1)

    # 5 Windswept Structural Branches reaching out to hold tiered maple clouds!
    maple_limbs = [
        # Dramatic low sweeping left bonsai-bough (visible below upper crown!)
        [(30, 48), (22, 46), (14, 43), (9, 41)],
        # Mid-right cantilevered cliff bough
        [(34, 51), (42, 48), (49, 45), (54, 44)],
        # Upper-left ascending limb
        [(29, 38), (22, 31), (16, 25), (12, 23)],
        # Upper-right wind-swept limb
        [(31, 35), (39, 29), (46, 25), (51, 24)],
        # High central crown fork
        [(31, 29), (29, 20), (27, 14)],
    ]
    for l_i, lpts in enumerate(maple_limbs):
        for i in range(len(lpts) - 1):
            x0, y0 = lpts[i]
            x1, y1 = lpts[i + 1]
            cv.line(x0, y0, x1, y1, m2, brush=2)
            cv.line(x0, y0 - 1, x1, y1 - 1, m4 if l_i in (0, 2, 4) else m3, brush=1)
            cv.line(x0, y0 + 1, x1, y1 + 1, m0, brush=1)

    # Bleached weathered deadwood `진(神)` snag spire on right knee of trunk (x=40..44, y=52..56)
    cv.line(39, 56, 43, 52, pal.c("stone", 4), brush=1)
    cv.line(40, 56, 44, 53, pal.c("stone", 2), brush=1)
    cv.put(43, 51, pal.c("stone", 5))

    # 4. 8 Scalloped Multi-Tier Mount Hua Autumn Maple Clusters (`mc-c-city-tree-keyaki.png`)
    # Deep cool crimson-plum shadow palette for lower/rear tiers
    crimson_deep_tones = [
        pal.c("ink", 0),       # #1a1226 cool plum-purple deepest under-bough crevice
        pal.c("maple", 0),     # #2c1024 deep wine shadow
        pal.c("maple", 2),     # #701c2c rich burgundy
        pal.c("maple", 3),     # #942c30 Mount Hua crimson
        pal.c("red", 3),       # #b84434 scarlet
        pal.c("maple", 4),     # #b44c3c sunlit russet-crimson
    ]
    # Mid-tier vivid scarlet-vermilion palette
    scarlet_mid_tones = [
        pal.c("maple", 0),     # #2c1024
        pal.c("maple", 1),     # #4c1428
        pal.c("red", 2),       # #8e2a30
        pal.c("red", 3),       # #b84434
        pal.c("red", 4),       # #d86a44 vermilion-flame
        pal.c("orange", 4),    # #e8a448 warm autumn gold-orange tip
    ]
    # Sunlit NW crown & forward crest fiery crimson-vermilion palette (authentic red maple!)
    sunlit_crown_tones = [
        pal.c("maple", 0),     # #2c1024
        pal.c("maple", 2),     # #701c2c
        pal.c("red", 2),       # #8e2a30
        pal.c("red", 3),       # #b84434
        pal.c("red", 4),       # #d86a44 vivid vermilion
        pal.c("orange", 4),    # #e8a448 sunlit autumn scarlet-amber crest
    ]

    nw_maple_edge = pal.c("maple", 1)
    se_maple_edge = pal.c("maple", 0)

    # Positioned as wind-sculpted horizontal/diagonal cloud tiers with sky gaps showing bark!
    maple_clusters = [
        (33.0, 26.5, 11.5, 7.2, crimson_deep_tones, 601, False),
        (50.0, 41.5, 10.5, 6.8, crimson_deep_tones, 607, True),
        (13.5, 39.0, 10.8, 6.8, scarlet_mid_tones, 613, True),
        (48.0, 25.5, 11.2, 7.2, scarlet_mid_tones, 619, True),
        (16.5, 22.5, 11.5, 7.6, sunlit_crown_tones, 631, True),
        (41.5, 34.0, 8.8, 5.8, scarlet_mid_tones, 641, True),
        (25.0, 29.5, 9.2, 6.2, sunlit_crown_tones, 647, True),
        (29.5, 12.5, 13.5, 8.2, sunlit_crown_tones, 653, True),
    ]
    for cx, cy, rx, ry, tones, sd, crev in maple_clusters:
        sculpt_keyaki_cluster(
            cv, cx, cy, rx, ry, tones,
            nw_contour=nw_maple_edge, se_contour=se_maple_edge,
            seed=sd, cast_crevice=crev, lobe_amp=1.18,
        )

    # Re-carve continuous structural branches joining smoothly into trunk!
    cv.line(34, 49, 22, 45, m3, brush=1)
    cv.line(34, 50, 22, 46, m1, brush=1)
    cv.line(34, 51, 23, 47, m0, brush=1)
    cv.line(34, 50, 41, 48, m2, brush=1)
    cv.line(34, 51, 41, 49, m0, brush=1)
    cv.line(30, 39, 33, 48, m3, brush=1)
    cv.line(31, 39, 34, 48, m1, brush=1)

    # 5. Hand-placed serrated star-maple sunlit leaf tufts & fringe twigs
    star_sprigs = [
        (22, 7, pal.c("red", 4), pal.c("orange", 4), pal.c("red", 2)),
        (27, 6, pal.c("orange", 4), pal.c("yellow", 4), pal.c("red", 3)),
        (33, 8, pal.c("red", 4), pal.c("orange", 3), pal.c("maple", 2)),
        (11, 19, pal.c("red", 4), pal.c("orange", 4), pal.c("red", 2)),
        (15, 17, pal.c("red", 3), pal.c("red", 4), pal.c("maple", 2)),
        (8, 36, pal.c("red", 4), pal.c("orange", 4), pal.c("maple", 2)),
        (13, 35, pal.c("red", 3), pal.c("orange", 3), pal.c("maple", 2)),
        (21, 26, pal.c("red", 4), pal.c("orange", 4), pal.c("red", 2)),
        (44, 21, pal.c("red", 4), pal.c("orange", 3), pal.c("maple", 3)),
        (47, 38, pal.c("red", 3), pal.c("red", 4), pal.c("maple", 2)),
    ]
    for sx, sy, c_core, c_tip, c_sh in star_sprigs:
        _stamp_maple_star_sprig(cv, sx, sy, c_core, c_tip, c_sh)

    # 2 Drifting mid-air autumn maple leaves caught in the mountain wind!
    _stamp_maple_star_sprig(cv, 6, 51, pal.c("red", 3), pal.c("orange", 4), pal.c("maple", 1))
    cv.put(56, 54, pal.c("red", 4))
    cv.put(57, 54, pal.c("orange", 4))
    cv.put(56, 55, pal.c("maple", 2))

    # 6. Carpet of 16 Fallen Crimson, Scarlet & Amber Maple Leaves at Base (y=65..77)
    fallen_leaves = [
        (12, 65, pal.c("red", 4), pal.c("orange", 4)),
        (16, 64, pal.c("maple", 4), pal.c("red", 4)),
        (10, 74, pal.c("red", 3), pal.c("orange", 3)),
        (14, 76, pal.c("red", 4), pal.c("yellow", 4)),
        (19, 75, pal.c("maple", 3), pal.c("red", 4)),
        (22, 77, pal.c("orange", 3), pal.c("yellow", 4)),
        (26, 76, pal.c("red", 3), pal.c("red", 4)),
        (29, 77, pal.c("maple", 4), pal.c("orange", 4)),
        (33, 76, pal.c("red", 4), pal.c("yellow", 3)),
        (38, 76, pal.c("maple", 3), pal.c("red", 3)),
        (41, 77, pal.c("orange", 4), pal.c("yellow", 4)),
        (45, 76, pal.c("red", 3), pal.c("orange", 3)),
        (48, 71, pal.c("red", 4), pal.c("orange", 4)),
        (50, 76, pal.c("maple", 3), pal.c("red", 4)),
        (54, 74, pal.c("orange", 3), pal.c("yellow", 3)),
        (30, 70, pal.c("red", 4), pal.c("orange", 4)),
    ]
    for lx, ly, c1, c2 in fallen_leaves:
        cv.put(lx, ly, c1)
        cv.put(lx + 1, ly, c2)
        if (lx + ly) % 2 == 0 and cv.in_bounds(lx, ly + 1):
            cv.put(lx, ly + 1, pal.c("maple", 1))

    return cv

# ==============================================================================
# Sprite 3: `mu-w12-stone-chess-pavilion.png` (4x4 = 64x64 px — 산정 육각 바둑 정자)
# ==============================================================================


def build_stone_chess_pavilion(pal: PaletteBank) -> PixelCanvas:
    """
    3. `mu-w12-stone-chess-pavilion.png` (64x64 px = 4x4 tiles — 산정 육각 바둑 정자)
    Open-sided mountain-peak hexagonal wuxia pavilion: sweeping upturned blue-grey
    glazed tile hexagonal roof (~39% height, radial ribs & bronze lotus finial),
    6 vermilion-lacquered pillars framing a carved stone `바둑판` (`weiqi` table
    mid-game + 2 celadon tea cups + 2 stone drum stools) on a stepped stone plinth.
    """
    cv = PixelCanvas(64, 64, pal)

    # 1. Grounded 2-step mountain-summit contact shadow beneath hexagonal plinth (y=53..62)
    cv.paint_shadow_ellipse(31.5, 57.5, 26.5, 4.5, jagged=True, seed=701)

    # 2. Stepped Hexagonal/Octagonal Carved Granite Plinth (`석조 기단`, y=39..60)
    st0 = pal.c("stone", 0)
    st1 = pal.c("stone", 1)
    st2 = pal.c("stone", 2)
    st3 = pal.c("stone", 3)
    st4 = pal.c("stone", 4)
    st5 = pal.c("stone", 5)
    st6 = pal.c("stone", 6)

    # Top hexagonal flagstone deck polygon (3/4 perspective: wide side wings, flat front/back)
    deck_pts = [
        (18, 39), (45, 39), (56, 45), (45, 51), (18, 51), (7, 45),
    ]
    deck_mask = cv.poly_fill(deck_pts, st4)
    for x, y in deck_mask:
        # Subtle radial/grid flagstone joints + NW sunlit deck gradient
        joint = ((y - 39) % 4 == 0) or ((x + (y // 2)) % 7 == 0)
        if y == 39:
            cv.put(x, y, st2)
        elif joint:
            cv.put(x, y, st3 if x < 34 else st2)
        elif x < 24 and y < 47:
            cv.put(x, y, st6 if (x + y) % 5 == 0 else st5)
        elif x > 42 and y > 45:
            cv.put(x, y, st3)
        else:
            cv.put(x, y, st5 if y < 45 else st4)

    # Left oblique plinth wall (sunlit warm granite, x=7..18, y=45..56)
    left_wall = [(7, 45), (18, 51), (18, 57), (7, 51)]
    lw_mask = cv.poly_fill(left_wall, st4)
    for x, y in lw_mask:
        top_lip = (x, y - 1) not in lw_mask
        bot_lip = (x, y + 1) not in lw_mask
        if bot_lip:
            cv.put(x, y, st0)
        elif top_lip:
            cv.put(x, y, st6)
        elif (x - 7) % 5 == 0:
            cv.put(x, y, st3)
        else:
            cv.put(x, y, st5 if (y - 45) < 4 else st4)
    cv.vline(7, 45, 51, st1)

    # Center front plinth wall (x=18..45, y=51..57)
    for y in range(51, 58):
        for x in range(18, 46):
            if y == 51:
                cv.put(x, y, st5)
            elif y == 57:
                cv.put(x, y, st0)
            elif y == 54:
                cv.put(x, y, st2)
            elif x in (18, 45):
                cv.put(x, y, st1)
            else:
                cv.put(x, y, st3 if x < 32 else st2)

    # Right oblique plinth wall (shaded cool granite, x=45..56, y=45..56)
    right_wall = [(45, 51), (56, 45), (56, 51), (45, 57)]
    rw_mask = cv.poly_fill(right_wall, st2)
    for x, y in rw_mask:
        top_lip = (x, y - 1) not in rw_mask
        bot_lip = (x, y + 1) not in rw_mask
        if bot_lip or x == 56:
            cv.put(x, y, st0)
        elif top_lip:
            cv.put(x, y, st4)
        elif (x - 45) % 5 == 0:
            cv.put(x, y, st1)
        else:
            cv.put(x, y, st2 if (y < 52) else st1)

    # 3-Step Carved Granite Front Stairway (`전면 돌계단`, x=24..39, y=51..60) with `소맷돌` cheeks
    for step_i, sy in enumerate((51, 54, 57)):
        sx0 = 25 - (step_i // 2)
        sx1 = 38 + (step_i // 2)
        # Sunlit step tread
        cv.hline(sx0, sx1, sy, st6 if step_i == 0 else st5)
        cv.hline(sx0, sx1, sy + 1, st4)
        # Step riser shadow
        cv.hline(sx0, sx1, sy + 2, st1 if step_i < 2 else st0)
    # Sloped side cheek-stones (`소맷돌`)
    cv.line(24, 51, 23, 59, st5, brush=1)
    cv.line(23, 52, 22, 59, st1, brush=1)
    cv.line(39, 51, 40, 59, st3, brush=1)
    cv.line(40, 52, 41, 59, st0, brush=1)

    # 3. Rear Pillars & Back Vermilion Balustrade (`주칠 기둥 · 뒷난간`)
    r0 = pal.c("red", 0)
    r1 = pal.c("red", 1)
    r2 = pal.c("red", 2)
    r3 = pal.c("red", 3)
    r4 = pal.c("red", 4)
    r5 = pal.c("aka", 6)

    # Rear-left (x=21..23, y=26..41) & rear-right (x=40..42, y=26..41) pillars in depth
    for px in (21, 40):
        # Stone lotus base (`주초석`)
        cv.hline(px - 1, px + 3, 41, st5)
        cv.hline(px - 1, px + 3, 42, st2)
        for y in range(26, 41):
            cv.put(px, y, r3)
            cv.put(px + 1, y, r2)
            cv.put(px + 2, y, r0)

    # Low rear perimeter balustrade (`x=24..39, y=37..40`) behind the weiqi table
    cv.hline(24, 39, 37, r3)
    cv.hline(24, 39, 38, r1)
    for bx in (26, 30, 33, 37):
        cv.vline(bx, 38, 40, r2)

    # 4. Open Interior Scene: Carved Granite `바둑판` (Weiqi Table), Tea Cups & 2 Stone Stools
    # Soft interior contact shadows on the flagstone deck
    for sx, sy in [(23, 47), (24, 47), (25, 47), (38, 47), (39, 47), (40, 47)]:
        cv.put(sx, sy, st2)
    cv.rect(28, 47, 35, 48, st1)

    # Left & Right Round Carved Stone Drum Stools (`석고 걸상`: x=21..25 & x=38..42, y=41..46)
    for scx in (23, 40):
        # 3/4 elliptical polished top seat
        cv.hline(scx - 1, scx + 1, 41, st6)
        cv.hline(scx - 2, scx + 2, 42, st5)
        cv.put(scx + 2, 42, st3)
        # Waisted drum body with decorative relief bead dots
        cv.hline(scx - 2, scx + 2, 43, st3)
        cv.put(scx - 1, 43, st5)
        cv.put(scx + 1, 43, st5)
        cv.hline(scx - 2, scx + 2, 44, st4 if scx == 23 else st3)
        cv.put(scx - 2, 44, st2)
        cv.put(scx + 2, 44, st1)
        cv.hline(scx - 2, scx + 2, 45, st2)
        cv.hline(scx - 1, scx + 1, 46, st0)

    # Central Carved Stone Pedestal & Weiqi Board (`돌바둑판`: x=26..37, y=38..48)
    # Stout carved octagonal stone pedestal leg (`x=29..34, y=44..48`)
    for y in range(44, 48):
        cv.put(29, y, st2)
        cv.put(30, y, st4)
        cv.put(31, y, st3)
        cv.put(32, y, st2)
        cv.put(33, y, st2)
        cv.put(34, y, st0)
    cv.hline(28, 35, 48, st0)

    # 3/4 Bevelled Stone Tabletop (`x=26..37, y=38..43`) with warm ochre-cream goban surface
    cv.hline(27, 36, 38, st2)
    cv.rect(26, 39, 37, 42, pal.c("cream", 5))
    # Subtle goban grid cross-tones (`cream[3..4]`)
    for gy in range(39, 43):
        for gx in range(27, 37):
            if (gx + gy) % 2 == 0:
                cv.put(gx, gy, pal.c("cream", 4))
    # Table bevelled stone side rims & front apron (`y=43..44`)
    cv.vline(26, 39, 43, st2)
    cv.vline(37, 39, 43, st0)
    cv.hline(26, 37, 43, st3)
    cv.put(26, 43, st1)
    cv.put(37, 43, st0)
    cv.hline(27, 36, 44, st1)

    # Mid-game Black (`kuro[0]`) & White (`white[6]`) Weiqi Stones (`흑백 바둑돌 대국`)!
    black_stone = pal.c("kuro", 0)
    white_stone = pal.c("white", 6)
    for bx, by in [(29, 39), (30, 40), (31, 40), (33, 41), (32, 39)]:
        cv.put(bx, by, black_stone)
    for wx, wy in [(30, 39), (31, 41), (32, 40), (33, 40), (29, 41)]:
        cv.put(wx, wy, white_stone)

    # Two miniature Celadon Tea Cups (`청자 찻잔`) on opposite corners of the stone table!
    cv.put(27, 41, pal.c("teal", 5))
    cv.put(27, 42, pal.c("teal", 3))
    cv.put(35, 39, pal.c("teal", 5))
    cv.put(35, 40, pal.c("teal", 3))

    # 5. Outer Wing & Foreground Vermilion Pillars + Side Lattice Balustrades (`헌함 난간`)
    # Outer-left (x=9..11, y=24..45) & outer-right (x=52..54, y=24..45) pillars
    for px, is_left in ((9, True), (52, False)):
        cv.hline(px - 1, px + 3, 45, st6 if is_left else st4)
        cv.hline(px - 1, px + 3, 46, st2 if is_left else st0)
        for y in range(24, 45):
            cv.put(px, y, r5 if is_left else r3)
            cv.put(px + 1, y, r3 if is_left else r2)
            cv.put(px + 2, y, r1 if is_left else r0)

    # Oblique side vermilion balustrades connecting outer pillars to front pillars
    # Left balustrade (`x=11..18, y=42..49`)
    cv.line(11, 42, 18, 46, r4, brush=1)
    cv.line(11, 43, 18, 47, r2, brush=1)
    cv.line(11, 45, 18, 49, r3, brush=1)
    for lx, ly in [(13, 44), (15, 45), (17, 46)]:
        cv.vline(lx, ly, ly + 2, r1)
    # Right balustrade (`x=45..52, y=42..49`)
    cv.line(45, 46, 52, 42, r3, brush=1)
    cv.line(45, 47, 52, 43, r1, brush=1)
    cv.line(45, 49, 52, 45, r2, brush=1)
    for rx_p, ry_p in [(46, 46), (48, 45), (50, 44)]:
        cv.vline(rx_p, ry_p, ry_p + 2, r0)

    # Foreground-left (`x=18..20, y=25..50`) & Foreground-right (`x=43..45, y=25..50`) Pillars
    for px, is_left in ((18, True), (43, False)):
        # Carved white-granite lotus plinth (`주초석`)
        cv.hline(px - 1, px + 3, 49, st6 if is_left else st5)
        cv.hline(px - 1, px + 3, 50, st3 if is_left else st2)
        cv.hline(px - 1, px + 3, 51, st1 if is_left else st0)
        for y in range(25, 49):
            cv.put(px, y, r5 if (is_left and y < 44) else r4)
            cv.put(px + 1, y, r3)
            cv.put(px + 2, y, r1 if is_left else r0)
            # Subtle specular lacquer highlight near upper shaft
            if 29 <= y <= 36 and is_left:
                cv.put(px, y, pal.c("aka", 7))

    # 6. Dancheong Bracket Frieze (`단청 도리 · 두공`, y=23..26) under Eaves
    cv.line(8, 23, 18, 25, pal.c("teal", 2), brush=1)
    cv.line(8, 24, 18, 26, pal.c("foliage", 1), brush=1)
    cv.hline(18, 45, 25, pal.c("teal", 3))
    cv.hline(18, 45, 26, pal.c("foliage", 1))
    cv.line(45, 25, 55, 23, pal.c("teal", 1), brush=1)
    cv.line(45, 26, 55, 24, pal.c("foliage", 0), brush=1)
    # Gold & vermilion bracket accents (`두공`) atop the 4 front/wing pillars
    for bx, by in [(9, 23), (19, 25), (31, 25), (44, 25), (53, 23)]:
        cv.put(bx, by, pal.c("yellow", 4))
        cv.put(bx + 1, by, pal.c("red", 4))
        cv.put(bx - 1, by, pal.c("teal", 4))

    # 7. Sweeping Upturned Hexagonal Glazed Roof (`청기와 육각 지붕`, y=1..25, ~39% height!)
    k0 = pal.c("kawara", 0)
    k1 = pal.c("kawara", 1)
    k2 = pal.c("kawara", 2)
    k3 = pal.c("kawara", 3)
    k4 = pal.c("kawara", 4)
    k5 = pal.c("kawara", 5)
    k6 = pal.c("kawara", 6)
    t3 = pal.c("tile", 3)
    t4 = pal.c("tile", 4)
    t5 = pal.c("tile", 5)

    # 3A: Left Sunlit Hex Roof Facet: apex (29,7) -> outer eave (5,22) -> front-left corner (19,24)
    left_roof = [(29, 7), (30, 7), (19, 24), (5, 22)]
    lr_mask = cv.poly_fill(left_roof, k4)
    for x, y in lr_mask:
        # Radial roof-tile flutes fanning from (29.5, 7)
        ang_slot = int(round(math.atan2(y - 7.0, 29.5 - x) * 14.0))
        row_lap = (y - 7) % 3 == 0
        if y >= 22 and (x, y + 1) not in lr_mask:
            cv.put(x, y, k1)
        elif ang_slot % 2 == 0:
            cv.put(x, y, k6 if y < 16 else t5)
        elif row_lap:
            cv.put(x, y, k3)
        else:
            cv.put(x, y, t4 if (x + y) % 4 == 0 else k4)

    # 3B: Center Front Hex Roof Facet: (30,7)..(33,7) -> (44,24)..(19,24)
    center_roof = [(30, 7), (33, 7), (44, 24), (19, 24)]
    cr_mask = cv.poly_fill(center_roof, k3)
    for x, y in cr_mask:
        # Radial tile ribs converging toward apex center x=31.5
        t_y = max(0.25, (y - 6.0) / 18.0)
        rib_pos = (x - 31.5) / t_y
        is_rib = int(round(rib_pos)) % 3 == 0
        row_lap = (y - 7) % 3 == 0
        if y == 24:
            # Round eave-end tiles (`수막새`) alternating glazed blue-grey cap & dark trough
            cv.put(x, y, t4 if x % 2 == 0 else k1)
        elif is_rib:
            cv.put(x, y, t5 if x < 32 else k4)
        elif row_lap:
            cv.put(x, y, k1 if x > 32 else k2)
        else:
            cv.put(x, y, t3 if x < 31 else k2)

    # 3C: Right Shaded Hex Roof Facet: (33,7)..(34,7) -> (58,22) -> (44,24)
    right_roof = [(33, 7), (34, 7), (58, 22), (44, 24)]
    rr_mask = cv.poly_fill(right_roof, k2)
    for x, y in rr_mask:
        ang_slot = int(round(math.atan2(y - 7.0, x - 33.5) * 14.0))
        row_lap = (y - 7) % 3 == 0
        if (x, y + 1) not in rr_mask:
            cv.put(x, y, k0)
        elif ang_slot % 2 == 0:
            cv.put(x, y, k3 if y < 16 else k2)
        elif row_lap:
            cv.put(x, y, k0)
        else:
            cv.put(x, y, k1)

    # Soft roof silhouette contours & dramatic upturned flying eaves (`처마 추녀 반전`)!
    cv.line(29, 7, 5, 22, k2, brush=1)
    cv.line(34, 7, 58, 22, k0, brush=1)
    # Far-left upturned flying horn (`x=2..6, y=19..22`)
    cv.put(4, 21, k5)
    cv.put(3, 20, k6)
    cv.put(2, 19, k6)
    cv.put(3, 21, k2)
    cv.put(4, 22, k1)
    # Far-right upturned flying horn (`x=57..61, y=19..22`)
    cv.put(59, 21, k4)
    cv.put(60, 20, k5)
    cv.put(61, 19, k5)
    cv.put(60, 21, k0)
    cv.put(59, 22, k0)

    # 4 Bold Radial Hip-Ribs (`우각마루`) + Upturned Front-Left & Front-Right Eave Horns
    # Left-front hip rib: (30, 7) -> (18, 24) with flying spur at (17, 23)
    cv.line(30, 7, 19, 24, k6, brush=1)
    cv.line(31, 8, 20, 24, k1, brush=1)
    cv.put(18, 24, k6)
    cv.put(17, 23, pal.c("kawara", 7))
    cv.put(21, 21, pal.c("teal", 4))  # miniature celadon ridge beast (`잡상`)

    # Right-front hip rib: (33, 7) -> (44, 24) with flying spur at (46, 23)
    cv.line(33, 7, 44, 24, k5, brush=1)
    cv.line(34, 8, 45, 24, k0, brush=1)
    cv.put(45, 24, k4)
    cv.put(46, 23, k5)
    cv.put(42, 21, pal.c("teal", 3))  # miniature ridge beast (`잡상`)

    # 8. Gilded Bronze Lotus Finial (`청동 연화 절병 · 보주`, x=28..35, y=1..7)
    cv.hline(28, 35, 7, k1)
    cv.hline(29, 34, 6, pal.c("straw", 2))
    # Lotus petal collar (`y=5`)
    cv.put(29, 5, pal.c("yellow", 3))
    cv.put(30, 5, pal.c("yellow", 4))
    cv.put(31, 5, pal.c("yellow", 5))
    cv.put(32, 5, pal.c("yellow", 4))
    cv.put(33, 5, pal.c("orange", 3))
    cv.put(34, 5, pal.c("yellow", 1))
    # Gilded treasure orb & spire (`y=1..4`)
    cv.hline(30, 33, 4, pal.c("yellow", 3))
    cv.put(30, 3, pal.c("yellow", 5))
    cv.put(31, 3, pal.c("white", 6))
    cv.put(32, 3, pal.c("yellow", 4))
    cv.put(33, 3, pal.c("orange", 3))
    cv.put(31, 2, pal.c("yellow", 5))
    cv.put(32, 2, pal.c("yellow", 3))
    cv.put(31, 1, pal.c("yellow", 4))

    return cv


# ==============================================================================
# Sprite 4: `mu-w12-cliff-waterfall-pool.png` (4x5 = 64x80 px — 절벽 폭포수와 수련 담소)
# ==============================================================================


def build_cliff_waterfall_pool(pal: PaletteBank) -> PixelCanvas:
    """
    4. `mu-w12-cliff-waterfall-pool.png` (64x80 px = 4x5 tiles — 절벽 폭포수와 수련 담소)
    Layered stepped slate/granite cliff rockface with a cliff-hanging dwarf pine &
    crimson maple sprig at the crest, twin ribbons of cascading white-and-cyan
    waterfall plunging into a foaming 3/4 turquoise meditation pool with concentric
    ripples & a flat dry sunlit meditation boulder (`수련암`) in the foreground.
    """
    cv = PixelCanvas(64, 80, pal)

    # 1. Grounded 2-step base contact shadow around pool boulders (y=68..78)
    cv.paint_shadow_ellipse(32.0, 73.8, 27.0, 4.8, jagged=True, seed=801)
    cv.paint_shadow_ellipse(46.5, 74.2, 13.5, 3.8, jagged=True, seed=809)

    # Slate & granite cliff material ramps
    slate_ramp = [pal.c("kuro", 0), pal.c("kawara", 1), pal.c("kawara", 2), pal.c("kawara", 3), pal.c("kawara", 4), pal.c("kawara", 5)]
    granite_ramp = [pal.c("stone", i) for i in range(6)]
    moss_ramp = [pal.c("moss", i) for i in range(5)]

    # 2. Stepped Layered Cliff Rockfaces (Left Crag, Central Gorge Recess, Right Crag)
    gorge_mask = cv.poly_fill([(20, 6), (44, 6), (47, 28), (46, 55), (18, 55), (17, 26)], pal.c("kuro", 1))
    for x, y in gorge_mask:
        strata = ((y // 4) + (h2d(x // 3, y // 3, 811) % 3)) % 4
        if y < 12:
            cv.put(x, y, pal.c("kawara", 2 if strata < 2 else 1))
        elif strata == 0:
            cv.put(x, y, pal.c("kuro", 0))
        elif strata == 1:
            cv.put(x, y, pal.c("kawara", 1))
        else:
            cv.put(x, y, pal.c("kuro", 2) if x < 32 else pal.c("kuro", 1))

    # Left Multi-Tiered Stepped Slate/Granite Cliff Wing (`x=3..24, y=5..58`)
    sculpt_craggy_rock(cv, [(6, 12), (9, 6), (17, 5), (24, 7), (23, 27), (14, 29), (4, 24)], granite_ramp, seed=821, moss_tones=moss_ramp)
    sculpt_craggy_rock(cv, [(4, 24), (15, 26), (22, 27), (21, 55), (13, 57), (6, 51), (3, 38)], slate_ramp, seed=823, moss_tones=moss_ramp)

    # Organic diagonal/stepped rock fissures & sunlit 3/4 cliff shelves on left wing
    cv.line(10, 15, 13, 25, pal.c("kuro", 0), brush=1)
    cv.line(14, 28, 11, 41, pal.c("kuro", 0), brush=1)
    cv.line(11, 41, 15, 51, pal.c("kawara", 1), brush=1)
    cv.line(7, 25, 18, 27, pal.c("kawara", 5), brush=1)
    cv.line(6, 38, 15, 40, pal.c("kawara", 4), brush=1)
    cv.line(6, 39, 15, 41, pal.c("kuro", 0), brush=1)

    # Right Multi-Tiered Stepped Slate/Granite Cliff Wing (`x=40..60, y=4..58`)
    right_cliff_upper = [
        (40, 7), (47, 4), (55, 6), (59, 13), (58, 26), (48, 28), (41, 25),
    ]
    sculpt_craggy_rock(cv, right_cliff_upper, granite_ramp, seed=827, moss_tones=moss_ramp)
    right_cliff_lower = [
        (42, 25), (50, 26), (59, 25), (60, 39), (57, 52), (49, 57), (42, 54),
    ]
    sculpt_craggy_rock(cv, right_cliff_lower, slate_ramp, seed=829, moss_tones=moss_ramp)

    # Organic diagonal fissures & stepped ledges on right wing
    cv.line(52, 13, 49, 25, pal.c("kuro", 0), brush=1)
    cv.line(48, 28, 52, 40, pal.c("kuro", 0), brush=1)
    cv.line(52, 40, 49, 50, pal.c("kawara", 1), brush=1)
    cv.line(44, 26, 56, 25, pal.c("kawara", 4), brush=1)
    cv.line(46, 41, 56, 39, pal.c("kawara", 3), brush=1)
    cv.line(46, 42, 56, 40, pal.c("kuro", 0), brush=1)

    # Central Protruding Mossy Splitter Boulder (`분수암`, x=31..37, y=9..23) dividing twin chutes!
    splitter_rock = [
        (32, 10), (35, 9), (37, 13), (36, 22), (33, 23), (31, 17),
    ]
    sculpt_craggy_rock(cv, splitter_rock, slate_ramp, seed=839, moss_tones=moss_ramp)

    # 3. Crest Flora: Left Dwarf Cliff-Pine (`절벽 분재송`) & Right Red Maple Sprig (`단풍 가지`)
    # Twisted pine branch jutting from upper-left cliff fissure (x=4..19, y=2..15)
    cv.line(15, 11, 9, 8, pal.c("wood", 2), brush=2)
    cv.line(9, 8, 5, 9, pal.c("wood", 3), brush=1)
    cv.line(11, 9, 13, 5, pal.c("wood", 3), brush=1)
    pine_tones = [
        pal.c("foliage", 0),
        pal.c("foliage", 1),
        pal.c("foliage", 2),
        pal.c("foliage", 3),
        pal.c("foliage", 4),
        pal.c("foliage", 5),
    ]
    sculpt_keyaki_cluster(
        cv, 7.5, 7.5, 5.2, 3.4, pine_tones,
        nw_contour=pal.c("foliage", 1), se_contour=pal.c("foliage", 0),
        seed=851, cast_crevice=True,
    )
    sculpt_keyaki_cluster(
        cv, 14.0, 5.0, 5.5, 3.5, pine_tones,
        nw_contour=pal.c("foliage", 1), se_contour=pal.c("foliage", 0),
        seed=853, cast_crevice=True,
    )

    # Crimson autumn maple sprig overhanging the upper-right cliff crest (x=45..59, y=2..14)
    cv.line(47, 10, 53, 6, pal.c("darkwood", 2), brush=1)
    cv.line(52, 7, 57, 8, pal.c("wood", 2), brush=1)
    sprig_tones = [
        pal.c("maple", 0),
        pal.c("maple", 1),
        pal.c("red", 2),
        pal.c("red", 3),
        pal.c("red", 4),
        pal.c("orange", 4),
    ]
    sculpt_keyaki_cluster(
        cv, 52.5, 5.8, 5.8, 3.6, sprig_tones,
        nw_contour=pal.c("maple", 1), se_contour=pal.c("maple", 0),
        seed=857, cast_crevice=True,
    )
    # Hanging cliff vine on mid-left ledge (`x=17..19, y=27..36`)
    for vy in range(27, 36):
        cv.put(18 + (vy % 2), vy, pal.c("foliage", 4 if vy < 31 else 2))

    # 4. Upper Gorge Stream Lip & Twin Cascading Waterfall Ribbons (`쌍폭포`, y=5..55)
    # Emerald-turquoise headwater channel at top gorge notch (`x=24..40, y=5..11`)
    for y in range(5, 12):
        for x in range(24, 41):
            if 32 <= x <= 36 and y >= 9:
                continue  # splitter crag
            if x in (24, 40):
                cv.put(x, y, pal.c("teal", 1))
            elif y >= 10:
                cv.put(x, y, pal.c("white", 6) if (x % 2 == 0) else pal.c("coolwhite", 5))
            elif (x + y) % 3 == 0:
                cv.put(x, y, pal.c("glass", 5))
            else:
                cv.put(x, y, pal.c("teal", 3) if y > 7 else pal.c("teal", 2))

    # Helper to paint organic cascading waterfall ribbon with mid-ledge bounce!
    w_white = pal.c("white", 6)
    w_foam = pal.c("coolwhite", 5)
    w_mist = pal.c("coolwhite", 4)
    w_ice = pal.c("glass", 6)
    w_cyan = pal.c("glass", 4)
    w_deep = pal.c("glass", 2)
    w_teal = pal.c("teal", 3)

    # Ribbon A: Broad Primary Left-Center Chute (`x=22..32, y=11..55`)
    for y in range(11, 56):
        t = (y - 11) / 44.0
        # Slight mid-cliff step outward at y=31 and flare at plunge base y=50..55
        step_shift = -0.8 if y < 31 else 0.4
        flare = 1.8 * max(0.0, (t - 0.72) / 0.28)
        xl = int(round(23.2 + step_shift - flare * 0.7))
        xr = int(round(31.5 + step_shift + flare))
        for x in range(xl, xr + 1):
            u = (x - xl) / max(1, xr - xl)
            streak = (h2d(x, y // 3, 863) + (y // 2)) % 5
            # Mid-cliff rock shelf bounce foam at y=30..33!
            if 30 <= y <= 33 and 0.15 <= u <= 0.88:
                col = w_white if (x + y) % 2 == 0 else w_ice
            elif y <= 13:
                col = w_white if x % 2 == 0 else w_foam
            elif u <= 0.12 or u >= 0.90:
                # Feathered cyan/mist edge veins
                if (y + x) % 3 == 0:
                    continue
                col = w_cyan if u < 0.5 else w_deep
            elif streak in (0, 1):
                col = w_white if y % 4 != 0 else w_foam
            elif streak == 2:
                col = w_ice
            elif streak == 3:
                col = w_cyan
            else:
                col = w_teal if u > 0.55 else w_foam
            cv.put(x, y, col)

    # Small jutting dark wet ledge rock peeking out at the mid-bounce (`x=29..33, y=29..31`)
    cv.hline(30, 33, 29, pal.c("kuro", 1))
    cv.hline(29, 32, 30, pal.c("kawara", 2))
    cv.put(30, 28, w_white)

    # Ribbon B: Narrower Graceful Right Secondary Cascade (`x=36..42, y=11..54`)
    for y in range(11, 55):
        t = (y - 11) / 43.0
        sway = 0.7 * math.sin(t * 4.2)
        flare = 1.2 * max(0.0, (t - 0.75) / 0.25)
        xl = int(round(36.6 + sway - flare * 0.4))
        xr = int(round(41.4 + sway + flare * 0.8))
        for x in range(xl, xr + 1):
            u = (x - xl) / max(1, xr - xl)
            streak = (h2d(x, y // 3, 877) + (y // 2)) % 5
            if y <= 13 or (32 <= y <= 34 and 0.2 <= u <= 0.8):
                col = w_white if (x + y) % 2 == 0 else w_ice
            elif u <= 0.16 or u >= 0.86:
                if (x + y) % 2 == 1:
                    continue
                col = w_deep
            elif streak in (0, 2):
                col = w_foam if y % 3 == 0 else w_white
            elif streak == 1:
                col = w_ice
            else:
                col = w_cyan if u < 0.6 else w_teal
            cv.put(x, y, col)

    # Wet glistening rock highlights & mid-air spray droplets flanking both falls
    spray_pts = [
        (20, 21), (21, 35), (19, 44), (20, 49), (34, 26), (34, 38),
        (35, 45), (44, 29), (43, 41), (45, 48),
    ]
    for sx, sy in spray_pts:
        cv.put(sx, sy, w_ice if (sx + sy) % 2 == 0 else w_mist)

    # 5. Foaming 3/4 Turquoise Meditation Pool (`수련 담소`, x=9..55, y=51..75)
    pool_pts = cv.ellipse_mask(31.5, 62.5, 22.0, 10.5)
    for x, y in pool_pts:
        dx = (x - 31.5) / 22.0
        dy = (y - 62.5) / 10.5
        r = math.sqrt(dx * dx + dy * dy)
        # Distance from waterfall plunge center (31.0, 55.5) for concentric ripple rings!
        pdx = (x - 31.0) / 15.5
        pdy = (y - 55.5) / 6.5
        pr = math.sqrt(pdx * pdx + pdy * pdy)

        if r > 0.90:
            col = pal.c("teal", 0) if dy < 0 else pal.c("teal", 1)
        elif pr < 0.42:
            # Billowing white plunge-pool foam boil!
            col = w_white if (h2d(x, y, 881) % 3 != 0) else w_foam
        elif pr < 0.66:
            col = w_ice if (x + y) % 2 == 0 else pal.c("teal", 4)
        elif 0.84 <= pr <= 0.94 or 1.18 <= pr <= 1.27 or 1.50 <= pr <= 1.58:
            # Concentric 3/4 turquoise/white ripple arcs (`물결 파문`)
            col = w_foam if (x + y) % 3 == 0 else pal.c("teal", 5)
        elif dy < -0.25:
            col = pal.c("teal", 2) if abs(dx) > 0.45 else pal.c("teal", 3)
        elif dy < 0.35:
            col = pal.c("teal", 3) if (x + y) % 4 != 0 else pal.c("glass", 4)
        else:
            col = pal.c("teal", 2) if r > 0.72 else pal.c("glass", 3)
        cv.put(x, y, col)

    # Extra billowing foam mounds & mist spray at waterfall impact (`x=21..43, y=51..57`)
    for fx, fy, frx, fry in [(26.5, 54.5, 5.5, 2.6), (32.5, 55.0, 6.0, 2.8), (39.0, 54.5, 4.5, 2.3)]:
        for x, y in cv.ellipse_mask(fx, fy, frx, fry):
            cv.put(x, y, w_white if (y < fy or (x + y) % 2 == 0) else w_foam)

    # 6. Natural Shoreline River Boulders + Foreground Flat Dry Meditation Boulder (`수련암`)
    # Left & front-left mossy shoreline boulders (`x=6..26, y=54..76`)
    shore_left_back = [(6, 61), (8, 54), (14, 53), (17, 58), (14, 63), (7, 63)]
    sculpt_craggy_rock(cv, shore_left_back, slate_ramp, seed=901, moss_tones=moss_ramp)

    shore_left_mid = [(5, 70), (7, 63), (13, 62), (17, 67), (15, 73), (8, 73)]
    sculpt_craggy_rock(cv, shore_left_mid, granite_ramp, seed=907, moss_tones=moss_ramp)

    shore_front_left = [(13, 75), (15, 69), (22, 69), (26, 73), (23, 76), (16, 76)]
    sculpt_craggy_rock(cv, shore_front_left, granite_ramp, seed=911, moss_tones=moss_ramp)

    shore_front_center = [(25, 76), (27, 72), (33, 72), (35, 75), (30, 77)]
    sculpt_craggy_rock(cv, shore_front_center, slate_ramp, seed=919, moss_tones=None)

    shore_right_back = [(49, 58), (52, 53), (58, 55), (59, 61), (53, 63)]
    sculpt_craggy_rock(cv, shore_right_back, slate_ramp, seed=923, moss_tones=moss_ramp)

    # Signature Flat-Topped Dry Sunlit Meditation Boulder (`수련암`, x=35..57, y=59..75)
    # 1) Sculpted submerged/wet stone base & vertical granite cheek (`y=62..75`)
    med_body_pts = [
        (35, 66), (38, 60), (48, 59), (55, 61), (57, 66), (55, 73), (47, 75), (37, 73),
    ]
    med_body = cv.poly_fill(med_body_pts, pal.c("stone", 2))
    for x, y in med_body:
        edge = any(
            (x + ox, y + oy) not in med_body
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if y >= 73 or (edge and y > 65):
            # Dark wet waterline & shadow contour
            cv.put(x, y, pal.c("kuro", 0) if y >= 73 else pal.c("stone", 0))
        elif y >= 71:
            cv.put(x, y, pal.c("stone", 1))
        elif x < 45:
            cv.put(x, y, pal.c("stone", 3) if (x + y) % 5 != 0 else pal.c("stone", 4))
        else:
            cv.put(x, y, pal.c("stone", 2) if x < 52 else pal.c("stone", 1))

    # 2) Broad Flat Dry Sunlit 3/4 Top Platform (`수련 좌선대`, x=37..55, y=59..66)
    med_top_pts = [
        (37, 63), (40, 59), (50, 59), (55, 62), (53, 66), (44, 67), (38, 65),
    ]
    med_top = cv.poly_fill(med_top_pts, pal.c("stone", 5))
    for x, y in med_top:
        bot_lip = (x, y + 1) not in med_top
        top_lip = (x, y - 1) not in med_top
        if bot_lip:
            # Crisp 3/4 front bevel highlight separating flat top plane from vertical stone side!
            cv.put(x, y, pal.c("stone", 6) if x < 49 else pal.c("stone", 4))
        elif top_lip:
            cv.put(x, y, pal.c("stone", 3))
        elif (x + y * 2) % 9 == 0:
            cv.put(x, y, pal.c("cream", 4))
        else:
            cv.put(x, y, pal.c("stone", 6) if (x < 47 and y < 64) else pal.c("stone", 5))

    # Crisp white-cyan water lapping lines right against the wet front-left base of `수련암`!
    cv.hline(32, 36, 68, w_foam)
    cv.hline(33, 38, 70, pal.c("glass", 5))
    cv.put(35, 67, w_white)

    return cv

# ==============================================================================
# Sprite 5: `mu-w12-in-banquet-roundtable.png` (4x3 = 64x48 px — 무림맹 연회 회전 대원탁)
# ==============================================================================


def _paint_rosewood_drum_stool(
    cv: PixelCanvas, pal: PaletteBank, cx: int, cy: int, *, shaded_rear: bool = False
) -> None:
    """
    Paint one 3/4 carved rosewood barrel-drum stool (`원형 조각 걸상`, ~9x12 px)
    with crimson silk brocade cushion, gold tuft, open-work barrel slats & brass studs.
    """
    w0 = pal.c("darkwood", 0)
    w1 = pal.c("darkwood", 2)
    w2 = pal.c("wood", 2)
    w3 = pal.c("wood", 3)
    w4 = pal.c("aka", 4)

    # Grounded stool contact shadow
    cv.paint_shadow_ellipse(cx + 0.5, cy + 5.2, 4.8, 1.8, jagged=False, seed=cx + cy)

    # Carved barrel body (`cx-4 .. cx+4`, `cy-2 .. cy+5`)
    for dy in range(-2, 6):
        y = cy + dy
        half = 3 if dy in (-2, 5) else 4
        for dx in range(-half, half + 1):
            x = cx + dx
            if dy == 5:
                col = w0
            elif abs(dx) == half:
                col = w1 if dx < 0 and not shaded_rear else w0
            elif dy in (1, 2) and dx in (-2, 1):
                # Open-work carved vertical window cut-outs in drum barrel
                col = w0
            elif dx <= -1:
                col = w3 if shaded_rear else w4
            elif dx <= 1:
                col = w2 if shaded_rear else w3
            else:
                col = w1 if shaded_rear else w2
            cv.put(x, y, col)

    # Brass nailhead studs along upper drum ring (`dy == -1`)
    for sx in (cx - 3, cx, cx + 3):
        cv.put(sx, cy - 1, pal.c("yellow", 3 if shaded_rear else 4))

    # 3/4 Elliptical Crimson Silk Brocade Cushion (`cy-4 .. cy-2`)
    cv.hline(cx - 2, cx + 2, cy - 4, pal.c("red", 1 if shaded_rear else 2))
    cv.hline(cx - 3, cx + 3, cy - 3, pal.c("red", 3 if shaded_rear else 4))
    cv.put(cx - 3, cy - 3, pal.c("red", 2))
    cv.put(cx + 3, cy - 3, pal.c("red", 1))
    cv.hline(cx - 3, cx + 3, cy - 2, pal.c("red", 2 if shaded_rear else 3))
    # Embroidered gold brocade center button
    cv.put(cx, cy - 3, pal.c("yellow", 4 if not shaded_rear else 3))
    if not shaded_rear:
        cv.put(cx - 1, cy - 3, pal.c("red", 5))


def build_in_banquet_roundtable(pal: PaletteBank) -> PixelCanvas:
    """
    5. `mu-w12-in-banquet-roundtable.png` (64x48 px = 4x3 tiles — 무림맹 연회 회전 대원탁)
    Grand wuxia alliance feast round table in rich rosewood (`aka`/`wood`/`red`) with
    raised central rotating Lazy-Susan platter (`cedar`/brass rim) laden with glazed
    roast Peking duck, bamboo steamer basket of white dumplings, blue-and-white
    porcelain (`청화백자`) wine flasks, braised fish platter, stir-fried greens,
    6 jade wine cup settings, and 6 carved drum stools (`걸상`) around the perimeter.
    """
    cv = PixelCanvas(64, 48, pal)

    # 1. Indoor floor contact shadow under central pedestal & table apron (y=33..43)
    cv.paint_shadow_ellipse(31.5, 38.0, 17.5, 4.8, jagged=False, seed=1001)

    # 2. Rear Pair of Carved Rosewood Drum Stools (tucked behind north rim, y=2..13)
    _paint_rosewood_drum_stool(cv, pal, 20, 7, shaded_rear=True)
    _paint_rosewood_drum_stool(cv, pal, 43, 7, shaded_rear=True)

    # 3. Left & Right Wing Carved Rosewood Drum Stools (flanking sides, y=18..30)
    _paint_rosewood_drum_stool(cv, pal, 5, 23, shaded_rear=False)
    _paint_rosewood_drum_stool(cv, pal, 58, 23, shaded_rear=False)

    # 4. Central Carved Rosewood Pedestal Column, Cross-Feet & Deep Carved Apron Skirt
    dw0 = pal.c("darkwood", 0)
    dw1 = pal.c("darkwood", 2)
    dw2 = pal.c("darkwood", 3)
    rw1 = pal.c("aka", 1)
    rw2 = pal.c("aka", 2)
    rw3 = pal.c("aka", 3)
    rw4 = pal.c("aka", 4)
    rw5 = pal.c("aka", 5)

    # Heavy carved pedestal column & splayed lion-claw cross-feet (`x=23..40, y=31..39`)
    cv.rect(27, 32, 36, 37, dw2)
    cv.vline(27, 32, 37, dw1)
    cv.vline(36, 32, 37, dw0)
    cv.hline(24, 39, 37, dw2)
    cv.hline(23, 40, 38, dw0)
    # Brass claw tips on pedestal feet
    cv.put(24, 37, pal.c("yellow", 3))
    cv.put(39, 37, pal.c("yellow", 3))
    cv.put(31, 35, pal.c("yellow", 2))
    cv.put(32, 35, pal.c("yellow", 3))

    # Deep 3/4 Elliptical Carved Rosewood Apron Skirt (`cx=31.5, cy=22.5, rx=20.8, ry=11.8`)
    for y in range(20, 36):
        for x in range(10, 54):
            dx = (x - 31.5) / 20.8
            dy = (y - 22.5) / 11.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0 and y >= 21:
                edge_bot = ((x - 31.5) / 20.8) ** 2 + ((y + 1 - 22.5) / 11.8) ** 2 > 1.0
                if edge_bot or x in (11, 52):
                    col = dw0
                elif dx < -0.35:
                    col = rw3 if y < 30 else rw2
                elif dx < 0.25:
                    col = rw2 if y < 31 else dw2
                else:
                    col = rw1 if y < 30 else dw1
                cv.put(x, y, col)

    # Brass cloud-scroll apron medallions (`황동 구름 장식`) around the carved skirt
    for mx, my in [(16, 29), (24, 32), (31, 33), (32, 33), (39, 32), (47, 29)]:
        cv.put(mx, my, pal.c("yellow", 3 if mx <= 32 else 2))

    # 5. Grand 3/4 Rosewood Banquet Tabletop (`cx=31.5, cy=19.5, rx=21.5, ry=11.5`)
    top_mask = cv.ellipse_mask(31.5, 19.5, 21.5, 11.5)
    for x, y in top_mask:
        dx = (x - 31.5) / 21.5
        dy = (y - 19.5) / 11.5
        r = math.sqrt(dx * dx + dy * dy)
        is_rim = any(
            (x + ox, y + oy) not in top_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_rim:
            # Soft darkwood/rosewood bevel contour + bright front lip highlight
            if dy > 0.45 and abs(dx) < 0.72:
                cv.put(x, y, pal.c("cedar", 4))
            elif dy < -0.2:
                cv.put(x, y, dw1)
            else:
                cv.put(x, y, dw0)
        elif 0.83 <= r <= 0.89:
            # Inlaid golden-cedar & brass decorative perimeter ring!
            cv.put(x, y, pal.c("cedar", 4) if dx + dy < 0.2 else pal.c("wood", 4))
        else:
            # Polished horizontal rosewood grain + NW warm sheen
            grain = ((y * 2) + (x // 4)) % 5
            illum = -0.45 * dx - 0.55 * dy
            if illum > 0.30:
                col = rw5 if grain != 0 else rw4
            elif illum > -0.10:
                col = rw4 if grain in (1, 2) else rw3
            else:
                col = rw3 if grain == 2 else rw2
            cv.put(x, y, col)

    # 6. Raised Central Rotating Lazy-Susan Turntable (`회전 원판`, cx=31.5, cy=18.5, rx=12.5, ry=6.8)
    # 1px drop shadow cast by raised turntable onto south-east rosewood top
    for x, y in cv.ellipse_mask(32.0, 19.6, 12.6, 6.9):
        if (x, y) in top_mask:
            cv.put(x, y, dw1 if y > 22 else rw1)

    susan_mask = cv.ellipse_mask(31.5, 18.4, 12.4, 6.7)
    for x, y in susan_mask:
        dx = (x - 31.5) / 12.4
        dy = (y - 18.4) / 6.7
        is_edge = any(
            (x + ox, y + oy) not in susan_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            # Gleaming bevelled brass turntable rim (`황동 테두리`)!
            if dy > 0.25:
                cv.put(x, y, pal.c("yellow", 4) if dx < 0.3 else pal.c("yellow", 3))
            elif dx < -0.2:
                cv.put(x, y, pal.c("yellow", 5))
            else:
                cv.put(x, y, pal.c("yellow", 2))
        else:
            # Warm golden-cedar turntable deck (`cedar[2..5]`)
            illum = -0.4 * dx - 0.5 * dy
            if illum > 0.22:
                cv.put(x, y, pal.c("cedar", 5))
            elif illum > -0.15:
                cv.put(x, y, pal.c("cedar", 4))
            else:
                cv.put(x, y, pal.c("cedar", 3))

    # 7. Sumptuous Wuxia Alliance Feast Dishes (`무림맹 산해진미`) on the Lazy Susan
    # (A) Front-Center Hero Dish: Glazed Roast Peking Duck (`북경오리`, x=27..35, y=18..23)
    for x, y in cv.ellipse_mask(31.2, 21.0, 4.4, 2.2):
        cv.put(x, y, pal.c("white", 6) if y <= 21 else pal.c("coolwhite", 3))
    cv.put(27, 21, pal.c("blue", 3))
    cv.put(35, 21, pal.c("blue", 3))
    # Plump crispy amber-mahogany roast duck body (`x=28..34, y=18..21`)
    cv.hline(29, 33, 18, pal.c("orange", 4))
    cv.hline(28, 34, 19, pal.c("orange", 3))
    cv.hline(28, 33, 20, pal.c("red", 3))
    cv.put(30, 18, pal.c("yellow", 4))
    cv.put(31, 18, pal.c("white", 6))      # crispy skin glaze specular shine!
    cv.put(33, 19, pal.c("orange", 5))     # drumstick curve
    cv.put(34, 20, pal.c("cream", 6))      # drumstick bone tip
    cv.put(28, 21, pal.c("foliage", 4))    # spring scallion garnish
    cv.put(29, 21, pal.c("foliage", 5))

    # (B) Mid-Left Dish: Round Bamboo Steamer Basket of White Dumplings (`만두 찜기`, x=20..26, y=15..20)
    for x, y in cv.ellipse_mask(23.2, 18.0, 3.3, 2.2):
        cv.put(x, y, pal.c("straw", 2) if y >= 19 else pal.c("straw", 4))
    for x, y in cv.ellipse_mask(23.2, 17.0, 3.1, 1.9):
        cv.put(x, y, pal.c("straw", 1))
    # 4 Plump white pleated `소룡포` steamed dumplings nestled inside steamer!
    for dx_p, dy_p in [(22, 16), (24, 16), (21, 17), (23, 17), (25, 17)]:
        cv.put(dx_p, dy_p, pal.c("white", 6))
    cv.put(22, 17, pal.c("cream", 4))
    cv.put(24, 17, pal.c("cream", 4))
    cv.hline(21, 25, 19, pal.c("straw", 3))
    cv.hline(22, 24, 20, pal.c("wood", 2))

    # (C) Upper-Center Dish: Stir-Fried Jade Greens & Red Chili (`청채볶음`, x=28..33, y=13..16)
    for x, y in cv.ellipse_mask(30.5, 14.8, 2.9, 1.6):
        cv.put(x, y, pal.c("teal", 5) if y <= 14 else pal.c("teal", 3))
    cv.put(29, 14, pal.c("foliage", 4))
    cv.put(30, 14, pal.c("foliage", 5))
    cv.put(31, 14, pal.c("red", 4))
    cv.put(30, 15, pal.c("foliage", 3))
    cv.put(31, 15, pal.c("foliage", 4))

    # (D) Mid-Right Dish: Braised Whole Carp Platter (`홍소어 생선요리`, x=36..42, y=16..20)
    for x, y in cv.ellipse_mask(39.2, 18.2, 3.4, 2.0):
        cv.put(x, y, pal.c("white", 6) if y <= 18 else pal.c("blue", 3))
    # Curved glazed braised fish with flared tail fin & garnish
    cv.hline(37, 40, 17, pal.c("rooftile", 4))
    cv.hline(37, 41, 18, pal.c("orange", 3))
    cv.put(38, 17, pal.c("orange", 5))
    cv.put(41, 17, pal.c("red", 3))        # flared carp tail
    cv.put(36, 18, pal.c("kuro", 1))       # fish head/eye
    cv.put(39, 19, pal.c("foliage", 5))    # cilantro sprig

    # (E) Pair of Blue-and-White Porcelain Wine Flasks (`청화백자 주병`)
    # Tall right-rear flask (`x=34..37, y=10..16`) & left-rear flask (`x=25..27, y=11..15`)
    # Flask 1 (`x=34..37, y=10..16`):
    cv.put(35, 10, pal.c("red", 4))        # crimson cloth wine stopper!
    cv.put(36, 10, pal.c("red", 2))
    cv.hline(35, 36, 11, pal.c("white", 6))
    cv.hline(35, 36, 12, pal.c("blue", 3))
    cv.hline(34, 37, 13, pal.c("white", 6))
    cv.put(37, 13, pal.c("coolwhite", 3))
    cv.hline(34, 37, 14, pal.c("blue", 3))
    cv.put(35, 14, pal.c("white", 6))
    cv.hline(34, 37, 15, pal.c("white", 5))
    cv.put(35, 15, pal.c("blue", 4))
    cv.hline(35, 36, 16, pal.c("coolwhite", 2))

    # Flask 2 (`x=25..27, y=11..15`):
    cv.put(26, 11, pal.c("red", 4))
    cv.put(26, 12, pal.c("white", 6))
    cv.hline(25, 27, 13, pal.c("white", 6))
    cv.put(26, 13, pal.c("blue", 3))
    cv.hline(25, 27, 14, pal.c("blue", 4))
    cv.put(25, 14, pal.c("white", 5))
    cv.hline(25, 27, 15, pal.c("coolwhite", 3))

    # 8. 6 Perimeter Guest Place Settings: Jade Wine Cups (`옥잔`), Porcelain Plates & Chopsticks!
    place_settings = [
        # (plate_x, plate_y, jade_x, jade_y, chop_x, chop_y, chop_vertical)
        (21, 10, 23, 10, 24, 10, True),    # North-left guest
        (40, 10, 39, 10, 42, 10, True),    # North-right guest
        (13, 18, 15, 17, 13, 20, False),   # West guest
        (48, 18, 46, 17, 48, 20, False),   # East guest
        (21, 26, 23, 25, 24, 26, True),    # South-left guest
        (40, 26, 38, 25, 42, 26, True),    # South-right guest
    ]
    for px, py, jx, jy, cx_s, cy_s, c_vert in place_settings:
        # Small white-porcelain tasting saucer (`white[5..6]` + `blue[4]` center dot)
        cv.rect(px, py, px + 1, py + 1, pal.c("white", 6))
        cv.put(px + 1, py + 1, pal.c("coolwhite", 3))
        cv.put(px, py + 1, pal.c("blue", 4))
        # Luminous celadon-jade wine cup (`옥잔`, `teal[5]`/`green[4]`)
        cv.put(jx, jy, pal.c("teal", 5))
        cv.put(jx, jy + 1, pal.c("green", 3))
        # Ivory/bamboo chopsticks (`젓가락`)
        if c_vert:
            cv.vline(cx_s, cy_s, cy_s + 2, pal.c("cream", 6))
        else:
            cv.hline(cx_s, cx_s + 2, cy_s, pal.c("cream", 6))

    # 9. Foreground Pair of Carved Rosewood Drum Stools (overlapping front skirt, y=33..45)
    _paint_rosewood_drum_stool(cv, pal, 18, 38, shaded_rear=False)
    _paint_rosewood_drum_stool(cv, pal, 45, 38, shaded_rear=False)

    return cv


# ==============================================================================
# Sprite 6: `mu-w12-in-pill-alchemy-stove.png` (3x3 = 48x48 px — 실내 팔괘 청동 연단로)
# ==============================================================================


def build_in_pill_alchemy_stove(pal: PaletteBank) -> PixelCanvas:
    """
    6. `mu-w12-in-pill-alchemy-stove.png` (48x48 px = 3x3 tiles — 실내 팔괘 청동 연단로)
    Ornate indoor Taoist `팔괘 청동 연단로` pill-refining furnace (`yellow`/`straw`/
    `midori`/`teal` verdigris bronze) on 3 lion-paw feet atop an octagonal stone
    hearth pad; domed perforated lotus-and-trigram lid emitting golden-violet
    immortal elixir vapor, open front firebox showing crimson-gold `영화(靈火)`,
    and woven palm fan & jade elixir gourd resting beside the base.
    """
    cv = PixelCanvas(48, 48, pal)

    # 1. Grounded 2-step indoor floor shadow beneath octagonal hearth & props (y=39..46)
    cv.paint_shadow_ellipse(24.0, 42.8, 19.5, 3.6, jagged=False, seed=1101)
    cv.paint_shadow_ellipse(39.0, 43.2, 6.2, 2.2, jagged=False, seed=1107)

    # 2. Octagonal Carved Bluestone Hearth Pad (`팔각 청석 화대`, x=6..41, y=33..44)
    k0, k1, k2, k3, k4, k5 = [pal.c("kawara", i) for i in range(6)]
    ht_mask = cv.poly_fill([(14, 33), (33, 33), (41, 36), (41, 38), (33, 41), (14, 41), (6, 38), (6, 36)], k3)
    for x, y in ht_mask:
        dist_fire = math.hypot((x - 23.5) / 6.0, (y - 36.5) / 3.2)
        if dist_fire < 0.62:
            cv.put(x, y, pal.c("orange", 3) if y < 38 else pal.c("rooftile", 4))
        elif dist_fire < 1.02:
            cv.put(x, y, pal.c("rooftile", 3) if (x + y) % 2 == 0 else pal.c("stone", 3))
        elif y == 33:
            cv.put(x, y, k2)
        elif (x, y + 1) not in ht_mask:
            cv.put(x, y, k5 if x < 30 else k4)
        elif x < 18:
            cv.put(x, y, k4 if (x + y) % 5 != 0 else k5)
        else:
            cv.put(x, y, k3 if x < 33 else k2)

    # 3-Facet Bevelled Front & Oblique Hearth Riser (`y=38..44`)
    for x, y in cv.poly_fill([(6, 38), (14, 41), (14, 44), (6, 41)], k3):
        cv.put(x, y, k0 if y >= 43 else (k4 if y <= 40 else k3))
    for y in range(41, 45):
        for x in range(14, 34):
            cv.put(x, y, k4 if (y == 41 and 19 <= x <= 28) else (k3 if y == 41 else (k0 if y == 44 else (k2 if x < 25 else k1))))
    for x, y in cv.poly_fill([(33, 41), (41, 38), (41, 41), (33, 44)], k1):
        cv.put(x, y, k0 if (y >= 43 or x >= 40) else k1)

    # 3. 3 Muscular Cast-Bronze Lion-Paw Tripod Feet (`삼족 사자발`, y=29..39)
    br0, br1, br2, br3, br4 = [pal.c("midori", i) for i in range(5)]
    gd1, gd2, gd3, gd4, gd5 = pal.c("straw", 1), pal.c("straw", 2), pal.c("yellow", 3), pal.c("yellow", 4), pal.c("yellow", 5)

    # Rear-center tripod foot (`x=22..25, y=31..36`, receding in furnace shadow)
    cv.rect(22, 31, 25, 35, pal.c("darkwood", 2))
    cv.hline(22, 25, 36, pal.c("darkwood", 0))
    cv.put(23, 34, pal.c("orange", 2))  # warm under-belly ember glint

    # Left-front Lion-Paw Cabriole Leg (`x=12..17, y=29..38`)
    left_leg_pts = [(13, 29), (17, 30), (16, 36), (17, 38), (12, 38), (12, 33)]
    for x, y in cv.poly_fill(left_leg_pts, gd2):
        if x == 12 or y == 38:
            cv.put(x, y, br0 if y == 38 else gd1)
        elif y <= 32:
            # Lion-mask knee boss (`수면문`)
            cv.put(x, y, gd4 if x <= 14 else gd3)
        else:
            cv.put(x, y, gd3 if x <= 14 else br2)
    # 3 golden lion claws gripping hearth
    cv.put(12, 37, gd4)
    cv.put(14, 37, gd4)
    cv.put(16, 37, gd3)

    # Right-front Lion-Paw Cabriole Leg (`x=30..35, y=29..38`)
    right_leg_pts = [(30, 30), (34, 29), (35, 33), (35, 38), (30, 38), (31, 36)]
    for x, y in cv.poly_fill(right_leg_pts, gd1):
        if x == 35 or y == 38:
            cv.put(x, y, br0)
        elif y <= 32:
            cv.put(x, y, gd3 if x <= 32 else gd2)
        else:
            cv.put(x, y, gd2 if x <= 32 else br1)
    cv.put(31, 37, gd3)
    cv.put(33, 37, gd3)
    cv.put(34, 37, gd2)

    # 4. Pair of Upright Squared Bronze Ear-Handles (`쌍이 고리 손잡이`, y=16..25)
    # Left ear-handle (`x=7..11, y=16..25`) with open cut-out (`x=9..10, y=18..23`)
    cv.hline(7, 11, 16, gd4)
    cv.hline(7, 11, 17, gd3)
    cv.vline(7, 16, 24, gd4)
    cv.vline(8, 17, 24, br3)
    cv.hline(7, 11, 24, gd2)
    cv.hline(8, 11, 25, br0)

    # Right ear-handle (`x=36..40, y=16..25`) with open cut-out (`x=37..38, y=18..23`)
    cv.hline(36, 40, 16, gd3)
    cv.hline(36, 40, 17, br2)
    cv.vline(39, 17, 24, gd2)
    cv.vline(40, 16, 24, br0)
    cv.hline(36, 40, 24, br1)
    cv.hline(36, 39, 25, br0)

    # 5. Bellied Octagonal/Globular Verdigris-Bronze Bagua Furnace Body (`x=11..36, y=15..31`)
    for y in range(15, 32):
        # Sculpted profile: flared neck (y=15..16), upper belly (17..20), waist band (21..22),
        # wide lower cauldron belly (23..29), rounded bottom (30..31)
        if y in (15, 16):
            xl, xr = 12, 35
        elif y in (17, 18):
            xl, xr = 11, 36
        elif y in (19, 20):
            xl, xr = 11, 36
        elif y in (21, 22):
            xl, xr = 12, 35
        elif 23 <= y <= 28:
            xl, xr = 10 if 24 <= y <= 27 else 11, 37 if 24 <= y <= 27 else 36
        elif y == 29:
            xl, xr = 12, 35
        elif y == 30:
            xl, xr = 14, 33
        else:
            xl, xr = 16, 31

        for x in range(xl, xr + 1):
            u = (x - xl) / max(1, xr - xl)
            # Soft material-colored [0] bronze/verdigris perimeter contour!
            if x == xl:
                col = br1 if y < 27 else br0
            elif x == xr or y == 31:
                col = br0
            elif y == 15:
                # Burnished brass mouth rim
                col = gd4 if u < 0.45 else (gd3 if u < 0.78 else gd1)
            elif y == 21:
                # Raised golden-bronze equatorial cloud-thunder belt (`뇌문 허리띠`)
                col = gd5 if u < 0.32 else (gd3 if u < 0.70 else gd2)
            elif y == 22:
                col = br1 if (x % 2 == 0) else gd1
            else:
                # Authentic mottled verdigris jade-patina + antique bronze sheen!
                patina = (h2d(x // 2, y // 2, 1151) % 5)
                if u < 0.24:
                    col = pal.c("teal", 4) if patina == 0 else br4
                elif u < 0.48:
                    col = gd3 if patina == 1 else (br3 if patina != 4 else pal.c("teal", 3))
                elif u < 0.74:
                    col = br2 if patina != 2 else gd2
                else:
                    col = br1 if y < 28 else br0
            cv.put(x, y, col)

    # Embossed Gold-Bronze Bagua Trigram Plaques (`팔괘 문양 ☰ ☲ ☵ ☷`) on the 4 visible facets!
    # Upper-left trigram (`☰ Qian`, x=14..16, y=17..19)
    for ty in (17, 18, 19):
        cv.hline(14, 16, ty, gd4)
    # Upper-right trigram (`☷ Kun` broken bars, x=31..33, y=17..19)
    for ty in (17, 18, 19):
        cv.put(31, ty, gd3)
        cv.put(33, ty, gd2)
    # Lower-left trigram (`☲ Li`, x=13..15, y=25..27)
    cv.hline(13, 15, 25, gd4)
    cv.put(13, 26, gd4)
    cv.put(15, 26, gd3)
    cv.hline(13, 15, 27, gd4)
    # Lower-right trigram (`☵ Kan`, x=32..34, y=25..27)
    cv.put(32, 25, gd3)
    cv.put(34, 25, gd2)
    cv.hline(32, 34, 26, gd3)
    cv.put(32, 27, gd3)
    cv.put(34, 27, gd2)

    # Central Taiji / Crimson-Gold Seal Boss (`태극 보주 문양`, x=22..25, y=17..19)
    cv.put(22, 18, gd4)
    cv.put(23, 17, pal.c("red", 4))
    cv.put(24, 17, gd4)
    cv.put(23, 18, pal.c("red", 3))
    cv.put(24, 18, pal.c("teal", 4))
    cv.put(25, 18, gd2)

    # 6. Open Arched Front Firebox & Roaring Crimson-Gold `영화(靈火)` (`x=18..29, y=23..30`)
    # Cast-bronze arched firebox molding
    cv.hline(20, 27, 23, gd4)
    cv.put(19, 24, gd4)
    cv.put(28, 24, gd2)
    cv.vline(18, 25, 29, gd3)
    cv.vline(29, 25, 29, gd1)
    cv.hline(18, 29, 30, gd2)

    # Dark recessed furnace chamber (`x=19..28, y=24..29`)
    for y in range(24, 30):
        for x in range(19, 29):
            if y == 24 and x in (19, 28):
                continue
            cv.put(x, y, pal.c("red", 0) if y < 28 else pal.c("darkwood", 0))

    # Multi-tongue roaring crimson -> orange -> gold -> white-hot immortal alchemy fire!
    # Outer crimson flame tongues
    for fx, fy in [
        (20, 27), (20, 28), (21, 25), (22, 24), (25, 24), (26, 25), (27, 27), (27, 28),
        (19, 29), (28, 29),
    ]:
        cv.put(fx, fy, pal.c("red", 3) if fy < 28 else pal.c("red", 2))
    # Mid orange-vermilion flame swirl
    for fx, fy in [
        (21, 26), (21, 27), (22, 25), (23, 24), (24, 25), (25, 25), (26, 26), (26, 27),
        (20, 29), (27, 29),
    ]:
        cv.put(fx, fy, pal.c("orange", 4) if fy <= 26 else pal.c("orange", 3))
    # Inner golden-yellow & white-hot pill-refining heart (`단화 코어`)
    for fx, fy in [(22, 26), (23, 25), (24, 26), (25, 26), (22, 28), (25, 28), (23, 28), (24, 28)]:
        cv.put(fx, fy, gd4)
    for fx, fy in [(23, 26), (23, 27), (24, 27), (22, 27), (25, 27), (23, 28)]:
        cv.put(fx, fy, gd5)
    cv.put(23, 27, pal.c("white", 6))
    cv.put(24, 27, pal.c("white", 6))
    # Glowing red-gold charcoal embers along bottom hearth sill (`y=29`)
    for ex, ecol in [
        (21, pal.c("red", 4)), (22, pal.c("orange", 4)), (23, gd4),
        (24, pal.c("orange", 5)), (25, pal.c("red", 4)), (26, pal.c("orange", 3)),
    ]:
        cv.put(ex, 29, ecol)

    # 7. Domed Perforated Lotus-Petal & Trigram Lid (`연화 투조 덮개`, x=13..34, y=6..14)
    # 3/4 Elliptical lid flange & lotus petal dome (`y=10..14`)
    lid_rows = [
        (14, 13, 34),
        (13, 14, 33),
        (12, 16, 31),
        (11, 18, 29),
        (10, 20, 27),
    ]
    for y, xl, xr in lid_rows:
        for x in range(xl, xr + 1):
            u = (x - xl) / max(1, xr - xl)
            if x == xl:
                col = gd3 if y >= 13 else br2
            elif x == xr:
                col = br0
            elif y == 14:
                # Sculpted lotus-petal collar lip (`연꽃잎 테두리`)
                petal = (x - xl) % 3 == 1
                col = gd4 if (petal and u < 0.7) else (gd3 if u < 0.5 else gd1)
            elif y == 12 and x in (19, 22, 25, 28):
                # Perforated incense/elixir vent slots glowing with violet-gold vapor!
                col = pal.c("pink", 4) if x in (22, 25) else gd5
            else:
                col = pal.c("teal", 4) if u < 0.28 else (br3 if u < 0.62 else br1)
            cv.put(x, y, col)

    # Central Golden Gourd-Lotus Finial (`연단로 보주 꼭지`, x=21..26, y=6..9)
    cv.hline(21, 26, 9, gd3)
    cv.hline(22, 25, 8, gd4)
    cv.put(22, 7, gd5)
    cv.put(23, 7, pal.c("white", 6))
    cv.put(24, 7, gd4)
    cv.put(25, 7, pal.c("orange", 3))
    cv.hline(23, 24, 6, gd5)

    # 8. Swirling Golden-Violet Immortal Elixir Vapor (`금자색 단기 · 영기`, y=1..11)
    vapor_pixels = [
        # Left ascending violet-gold wisp from vent (19, 12) -> curling up to (17..20, 2..9)
        (19, 10, pal.c("pink", 3)),
        (18, 9, pal.c("pink", 4)),
        (18, 8, pal.c("pink", 5)),
        (19, 7, pal.c("cream", 6)),
        (20, 5, pal.c("pink", 4)),
        (19, 4, pal.c("yellow", 5)),
        (18, 3, pal.c("pink", 3)),
        # Center-right immortal golden-rose vapor ribbon from vent (26, 11) -> apex (25..28, 1..9)
        (27, 10, pal.c("pink", 3)),
        (28, 9, pal.c("yellow", 4)),
        (28, 8, pal.c("yellow", 5)),
        (27, 6, pal.c("pink", 5)),
        (26, 5, pal.c("white", 6)),
        (26, 4, pal.c("pink", 4)),
        (27, 3, pal.c("yellow", 5)),
        (25, 2, pal.c("pink", 4)),
        (24, 1, pal.c("cream", 6)),
    ]
    for vx, vy, vcol in vapor_pixels:
        cv.put(vx, vy, vcol)

    # 9. Left & Right Hearthside Alchemy Props: Jade Elixir Gourd & Woven Palm Fan!
    # (A) Left: Celadon-Jade Double-Bulb Elixir Gourd (`청옥 단약 호리병`, x=4..10, y=31..42)
    j0 = pal.c("teal", 0)
    j1 = pal.c("teal", 1)
    j2 = pal.c("teal", 3)
    j3 = pal.c("teal", 4)
    j4 = pal.c("teal", 5)

    # Gold-corked mouth (`y=31..32`)
    cv.put(7, 31, pal.c("red", 4))
    cv.hline(6, 8, 32, gd4)
    # Upper gourd bulb (`x=5..9, y=33..35`)
    cv.hline(6, 8, 33, j3)
    cv.hline(5, 9, 34, j3)
    cv.put(6, 34, pal.c("white", 6))  # glossy jade highlight
    cv.put(9, 34, j1)
    cv.hline(6, 8, 35, j2)
    # Crimson silk waist cord + trailing knot (`y=36`)
    cv.hline(6, 8, 36, pal.c("red", 3))
    cv.put(7, 36, pal.c("red", 4))
    cv.put(9, 37, pal.c("red", 4))
    # Plump lower gourd bulb (`x=4..10, y=37..41`)
    for gy, gxl, gxr in [(37, 5, 9), (38, 4, 10), (39, 4, 10), (40, 5, 9), (41, 6, 8)]:
        for gx in range(gxl, gxr + 1):
            if gx == gxl:
                cv.put(gx, gy, j1)
            elif gx == gxr or gy == 41:
                cv.put(gx, gy, j0)
            elif gx <= 6 and gy <= 39:
                cv.put(gx, gy, j4 if (gx == 5 and gy == 38) else j3)
            else:
                cv.put(gx, gy, j2 if gx < 8 else j1)

    # (B) Right: Woven Cattail/Palm-Leaf Fan (`파초선 부채`, x=33..44, y=33..45)
    # Rounded 3/4 woven palm blade (`cx=39.5, cy=38.0, rx=4.6, ry=3.6`)
    fan_mask = cv.ellipse_mask(39.5, 38.0, 4.6, 3.6)
    for x, y in fan_mask:
        edge = any(
            (x + ox, y + oy) not in fan_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if edge:
            cv.put(x, y, pal.c("straw", 1) if y >= 39 else pal.c("straw", 2))
        else:
            # Diagonal woven palm-leaf cross-ribs!
            weave = (x + y) % 2 == 0
            if x + y < 77:
                cv.put(x, y, pal.c("cream", 5) if weave else pal.c("straw", 4))
            else:
                cv.put(x, y, pal.c("straw", 4) if weave else pal.c("straw", 3))
    # Bamboo fan spine, diagonal handle (`x=33..38, y=40..44`) & red silk tassel!
    cv.line(39, 38, 34, 43, pal.c("wood", 3), brush=1)
    cv.line(40, 39, 35, 44, pal.c("wood", 1), brush=1)
    cv.put(33, 44, pal.c("red", 4))
    cv.put(33, 45, pal.c("red", 3))

    return cv


# ==============================================================================
# Batch Registry, Self-Check & CLI Entrypoint
# ==============================================================================


SPRITE_BUILDERS: tuple[tuple[str, Callable[[PaletteBank], PixelCanvas]], ...] = (
    ("mu-w12-weeping-willow.png", build_weeping_willow),
    ("mu-w12-red-maple-tree.png", build_red_maple_tree),
    ("mu-w12-stone-chess-pavilion.png", build_stone_chess_pavilion),
    ("mu-w12-cliff-waterfall-pool.png", build_cliff_waterfall_pool),
    ("mu-w12-in-banquet-roundtable.png", build_in_banquet_roundtable),
    ("mu-w12-in-pill-alchemy-stove.png", build_in_pill_alchemy_stove),
)


def _assert_clean_canvas(name: str, cv: PixelCanvas, pal: PaletteBank) -> tuple[int, int]:
    """Programmatically verify `pv == 0`, `av == 0`, zero `#000000`, and 16px grid."""
    if cv.w % 16 != 0 or cv.h % 16 != 0:
        raise AssertionError(f"{name}: dimensions {cv.w}x{cv.h} not on 16px grid")
    opaque = 0
    colors: set[tuple[int, int, int]] = set()
    for y in range(cv.h):
        for x in range(cv.w):
            r, g, b, a = cv.px[y][x]
            if a not in (0, 255):
                raise AssertionError(f"{name}: alpha violation {a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                rgb = (r, g, b)
                if rgb == (0, 0, 0):
                    raise AssertionError(f"{name}: pure black #000000 at ({x}, {y})")
                if rgb not in pal.allowed_rgb:
                    raise AssertionError(f"{name}: palette violation {rgb} at ({x}, {y})")
                colors.add(rgb)
    if opaque == 0:
        raise AssertionError(f"{name}: empty sprite")
    return opaque, len(colors)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate G31 murim-wuxia Gold Standard sprites (6 PNGs)."
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Output directory for generated 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=DEFAULT_PALETTE,
        help="Locked JSON palette path (murim-wuxia.json)",
    )
    parser.add_argument(
        "--emit-x4",
        action="store_true",
        help="Optionally emit *-x4.png nearest-neighbor previews alongside 1x PNGs",
    )
    args = parser.parse_args()

    pal = PaletteBank(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    for filename, builder in SPRITE_BUILDERS:
        cv = builder(pal)
        opaque, n_colors = _assert_clean_canvas(filename, cv, pal)
        img = cv.to_image()
        out_path = args.out_dir / filename
        img.save(out_path, format="PNG")
        if args.emit_x4:
            x4 = img.resize((cv.w * 4, cv.h * 4), resample=Image.Resampling.NEAREST)
            x4.save(args.out_dir / f"{out_path.stem}-x4.png", format="PNG")
        print(
            f"[WROTE] {filename:36s} {cv.w:2d}x{cv.h:<2d} "
            f"opaque={opaque:4d} colors={n_colors:2d} -> {out_path}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
