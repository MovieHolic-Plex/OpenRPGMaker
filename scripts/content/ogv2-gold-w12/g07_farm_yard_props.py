#!/usr/bin/env python3
"""G07 — Authentic object-gen-v2 Gold Standard Farmyard Structures & Artisan Props.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `farm-valley`:
  1. fm-prop-stone-roof-well.png       (3x3 = 48x48px)
     Circular mossy cobblestone well (stone/moss) showing 3/4 elliptical water
     interior (teal/blue), timber A-frame posts, pitched cedar-shake rooflet
     (cedar/wood), iron crank handle, rope & oak bucket.
  2. fm-prop-water-windmill-trough.png (3x4 = 48x64px)
     Galvanized steel lattice farm windpump tower (steel/coolwhite multi-blade
     rotor wheel & tail vane) beside a 3/4 wooden livestock trough (wood)
     brimming with clear rippling water (teal/white).
  3. fm-prop-produce-stand.png         (4x3 = 64x48px)
     Country roadside farmstand with green-and-cream striped pitched awning
     (foliage/cream), tilted wooden display baskets overflowing with red apples,
     orange carrots, purple eggplants, corn & honey jars, plus hanging brass
     scale & chalk price board.
  4. fm-prop-firewood-shed.png         (3x2 = 48x32px)
     Slanted shingle lean-to roof (wood/rooftile) sheltering tightly stacked
     split birch & oak log ends (cedar/cream wood rings) + chopping stump with
     embedded steel-headed axe (steel/wood).
  5. fm-prop-milk-churn-cart.png       (3x2 = 48x32px)
     Two-wheeled wooden handcart (wood/steel spoked wheel rims) carrying 3
     gleaming stainless/tin dairy milk cans (coolwhite/steel) & golden cheese
     wheel.
  6. fm-prop-sheep-wool-loom.png       (3x2 = 48x32px)
     Spoked wooden spinning wheel (wood/cedar), basket of fluffy white fleece
     (white/coolwhite), and upright country timber hand-loom weaving a colorful
     plaid blanket (red/yellow/blue).

Strict Art Rules Enforced:
  - Locked palette (`harness/object-gen-v2/palettes/farm-valley.json`), pv=0, av=0, #000000=0.
  - Material-specific [0] ramp outlines (`wood[0]`, `stone[0]`, `steel[0]`, `cedar[0]`, `foliage[0]`).
  - Unmistakable 3/4 top planes (25-45% top visibility), rich micro-props, and
    grounded 2-tone contact shadows (`asphalt[0]` core + `pavement[1]` penumbra).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Callable

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
DEFAULT_STAGE_DIR = REPO_ROOT / "tiledata" / "farm-valley" / "ogv2-w12" / "_stage_g07"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Strict Binary-Alpha Pixel Canvas
# ===========================================================================


class PaletteBank:
    """Typed ramp lookup around farm-valley.json returning exact opaque RGBA colors."""

    def __init__(self, json_path: Path) -> None:
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [self._hex_to_rgba(h) for h in hex_list]

    @staticmethod
    def _hex_to_rgba(h: str) -> RGBA:
        s = h.strip().lstrip("#")
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Integer-grid RGBA pixel canvas with crisp 3/4 geometry & shading helpers."""

    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.buf: list[RGBA] = [CLEAR] * (width * height)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> RGBA:
        if not self.in_bounds(x, y):
            return CLEAR
        return self.buf[y * self.w + x]

    def is_opaque(self, x: int, y: int) -> bool:
        return self.get(x, y)[3] == 255

    def px(self, x: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if not self.in_bounds(x, y):
            return
        idx = y * self.w + x
        if only_empty and self.buf[idx][3] != 0:
            return
        self.buf[idx] = color

    def hline(self, x0: int, x1: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color, only_empty=only_empty)

    def vline(self, x: int, y0: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color, only_empty=only_empty)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color, only_empty=only_empty)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: RGBA,
        fill: RGBA | None = None,
    ) -> None:
        if fill is not None and x1 - x0 >= 2 and y1 - y0 >= 2:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        """Crisp integer Bresenham line."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, color, only_empty=only_empty)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_polygon(
        self,
        pts: list[tuple[float, float]],
        shader: Callable[[int, int], RGBA | None],
        *,
        only_empty: bool = False,
    ) -> None:
        """Scanline polygon fill with custom pixel shader."""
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
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    col = shader(x, y)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

    def fill_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        shader: Callable[[int, int, float, float], RGBA | None],
        *,
        only_empty: bool = False,
    ) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            ny = (y - cy) / max(0.001, ry)
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.001, rx)
                if nx * nx + ny * ny <= 1.0:
                    col = shader(x, y, nx, ny)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

    def contact_shadow_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner: RGBA,
        outer: RGBA,
    ) -> None:
        """2-tone elliptical contact shadow shifted bottom-right."""

        def _shade(_x: int, _y: int, nx: float, ny: float) -> RGBA:
            d = math.hypot(nx, ny)
            return inner if d < 0.72 else outer

        self.fill_ellipse(cx, cy, rx, ry, _shade, only_empty=True)

    def contact_shadow_rounded_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        inner: RGBA,
        outer: RGBA,
    ) -> None:
        """2-tone rounded-corner contact shadow band beneath structures & carts."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx_edge = min(x - x0, x1 - x)
                dy_edge = min(y - y0, y1 - y)
                if dx_edge == 0 and dy_edge == 0:
                    continue
                if dx_edge + dy_edge <= 1 and (y1 - y0) >= 3:
                    continue
                is_outer = dx_edge <= 1 or dy_edge == 0
                self.px(x, y, outer if is_outer else inner, only_empty=True)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        return im


def det_hash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash for repeatable stone, grain, and moss micro-variation."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return (n ^ (n >> 16)) & 0xFFFF


# ===========================================================================
# 1. fm-prop-stone-roof-well.png (3x3 = 48x48px)
#    Circular mossy cobblestone well (stone/moss) showing 3/4 elliptical water
#    interior (teal/blue), timber A-frame posts, pitched cedar-shake rooflet
#    (cedar/wood), iron crank handle, rope & oak bucket.
# ===========================================================================


def _draw_well_apron_and_shadow(cv: PixelCanvas, pal: PaletteBank) -> None:
    stone = pal.ramp("stone")
    flag = pal.ramp("flagstone")
    moss = pal.ramp("moss")
    yellow = pal.ramp("yellow")
    foliage = pal.ramp("foliage")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 2-tone ground contact shadow shifted bottom-right
    cv.contact_shadow_ellipse(24.8, 41.2, 19.8, 5.4, asphalt[0], pave[1])

    def apron_shader(x: int, y: int, nx: float, ny: float) -> RGBA | None:
        d = math.hypot(nx, ny)
        if d > 0.96:
            return flag[0]
        ang = int((math.atan2(ny, nx) + math.pi) * 5.0)
        ring = int(d * 4.0)
        joint = ((x + y) % 5 == 0 and d > 0.56) or (
            abs(((math.atan2(ny, nx) + math.pi) * 5.0) - ang) < 0.08 and d > 0.54
        )
        if joint:
            return flag[1] if nx < 0.2 else flag[0]
        h = det_hash(x // 2, y // 2, 11 + ring)
        if 0.62 < d < 0.85 and (h % 8 == 0):
            return moss[2] if nx < 0.1 else moss[1]
        lit = -0.45 * nx - 0.35 * ny
        tone = 3 + (1 if lit > 0.15 else (-1 if lit < -0.2 else 0)) + (h % 2 - 1)
        tone = max(1, min(4, tone))
        return flag[tone] if (h & 2) else stone[tone]

    cv.fill_ellipse(23.5, 39.8, 17.8, 4.9, apron_shader)

    # Tiny clover & buttercup sprout tucked beside left cobble base
    cv.px(8, 39, foliage[3])
    cv.px(9, 39, foliage[4])
    cv.px(9, 38, yellow[5])


def _draw_well_cobble_cylinder(cv: PixelCanvas, pal: PaletteBank) -> None:
    stone = pal.ramp("stone")
    moss = pal.ramp("moss")
    teal = pal.ramp("teal")
    blue = pal.ramp("blue")
    white = pal.ramp("white")

    cx = 23.5
    rx_wall = 14.2
    top_cy = 27.5
    top_ry = 5.3
    bot_cy = 38.6
    bot_ry = 4.9

    # Cylindrical front wall (y=27..44) built from staggered rounded river cobblestones
    for y in range(27, 45):
        for x in range(8, 40):
            nx = (x - cx) / rx_wall
            if abs(nx) > 1.0:
                continue
            arc = math.sqrt(max(0.0, 1.0 - nx * nx))
            y_top_front = top_cy + top_ry * arc
            y_bot_front = bot_cy + bot_ry * arc
            if y < int(round(y_top_front)) or y > int(round(y_bot_front)):
                continue

            is_left_edge = abs(x - (cx - rx_wall)) < 1.15
            is_right_edge = abs(x - (cx + rx_wall)) < 1.15
            is_bot_edge = y >= int(round(y_bot_front))
            if is_left_edge or is_right_edge or is_bot_edge:
                cv.px(x, y, stone[0])
                continue

            rel_y = y - (top_ry * arc * 0.55)
            course = int(rel_y // 3.1)
            in_course_y = rel_y - course * 3.1
            stagger = (course % 2) * 3
            stone_col_id = (x + stagger) // 5
            in_stone_x = (x + stagger) % 5

            is_h_mortar = in_course_y < 0.72
            is_v_mortar = in_stone_x == 0
            h = det_hash(stone_col_id, course, 29)
            cyl_light = -nx * 0.85 + (0.15 if course <= 10 else -0.1)

            # Lush moss cushions creeping up damp lower courses & mortar crevices
            moss_mask = (
                (y >= int(round(y_bot_front)) - 2 and ((x + h) % 3 != 0))
                or (y >= int(round(y_bot_front)) - 4 and (stone_col_id in (3, 5, 6)) and in_stone_x in (1, 2, 3))
                or (course == 11 and stone_col_id == 3 and in_stone_x in (1, 2))
            )
            if moss_mask:
                if is_h_mortar or cyl_light < -0.35:
                    cv.px(x, y, moss[1])
                elif in_course_y < 1.6 and cyl_light > 0.05:
                    cv.px(x, y, moss[4] if (x + y) % 2 == 0 else moss[3])
                else:
                    cv.px(x, y, moss[2] if cyl_light < 0.0 else moss[3])
                continue

            if is_h_mortar or is_v_mortar:
                cv.px(x, y, stone[2] if cyl_light > 0.25 else stone[1])
            else:
                base = 4 if cyl_light > 0.35 else (3 if cyl_light > -0.18 else 2)
                if in_course_y < 1.55 and in_stone_x in (1, 2, 3) and cyl_light > -0.25:
                    base = min(6, base + 1)
                elif in_course_y > 2.3:
                    base = max(1, base - 1)
                if h % 5 == 0:
                    base = max(2, base - 1)
                cv.px(x, y, stone[base])

    # Smooth 3/4 Elliptical Stone Coping Ring + Deep Damp Shaft + Clear Water Interior
    def well_top_shader(x: int, y: int, nx: float, ny: float) -> RGBA | None:
        r = math.hypot(nx, ny)
        if r > 0.99:
            return None
        # Crisp continuous outer stone[0] contour around the entire rim
        if r >= 0.89:
            return stone[0]
        # Cut-stone coping top plane (0.66 <= r < 0.89)
        if r >= 0.66:
            ang = math.atan2(ny, nx)
            seg = int((ang + math.pi) / (math.pi / 4.5))
            seg_frac = abs(((ang + math.pi) / (math.pi / 4.5)) - seg)
            if seg_frac < 0.055 and r < 0.85:
                return stone[3] if (nx + ny) < 0 else stone[2]
            if seg in (2, 7) and 0.71 < r < 0.85:
                return moss[4] if ny < 0 else moss[3]
            lit = -0.55 * nx - 0.45 * ny
            if lit > 0.20:
                return stone[6]
            if lit > -0.20:
                return stone[5] if ny < 0.1 else stone[4]
            return stone[3]

        # Inner coping bevel lip
        if r >= 0.59:
            return stone[2] if ny < 0.0 else stone[1]

        # North inner stone shaft wall above water surface
        w_nx = (x - cx) / 9.3
        w_ny = (y - (top_cy + 1.1)) / 3.3
        if w_nx * w_nx + w_ny * w_ny > 1.0:
            if (x + y) % 4 == 0 and y >= 25:
                return moss[1]
            return stone[1] if nx > 0.15 else stone[0]

        # Clear 3/4 elliptical water interior (teal + blue)
        wd = math.hypot(w_nx, w_ny)
        if wd > 0.84 and w_ny < 0.0:
            return blue[1]
        if wd > 0.70:
            return teal[1] if w_ny < 0.1 else teal[2]
        if 0.34 < wd < 0.52 and ((x + y) % 2 == 0) and w_ny > -0.25:
            return teal[4]
        return teal[2] if w_nx < 0 else blue[2]

    cv.fill_ellipse(cx, top_cy, 14.3, 5.5, well_top_shader)
    # Crisp water shimmer glints inside the 3/4 well shaft
    cv.hline(16, 19, 28, teal[4])
    cv.px(18, 28, white[6])
    cv.hline(27, 30, 29, teal[4])
    cv.px(28, 29, teal[5])
    cv.hline(21, 25, 30, teal[3])


def _draw_well_superstructure_and_roof(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    fwood = pal.ramp("floorwood")
    steel = pal.ramp("steel")
    straw = pal.ramp("straw")
    cream = pal.ramp("cream")
    teal = pal.ramp("teal")
    white = pal.ramp("white")
    stone = pal.ramp("stone")
    moss = pal.ramp("moss")

    # Left & right timber uprights socketed into iron brackets on stone coping
    for y in range(14, 29):
        cv.px(10, y, wood[0])
        cv.px(11, y, cedar[5] if y > 16 else wood[3])
        cv.px(12, y, cedar[3] if y > 16 else wood[2])
        cv.px(13, y, wood[1] if y < 27 else wood[0])

        cv.px(33, y, wood[0])
        cv.px(34, y, cedar[4] if y > 16 else wood[3])
        cv.px(35, y, wood[3] if y > 16 else wood[2])
        cv.px(36, y, wood[0])

    for px_base in (10, 33):
        cv.hline(px_base, px_base + 3, 28, steel[2])
        cv.px(px_base + 1, 28, steel[5])
        cv.hline(px_base, px_base + 3, 29, stone[0])

    # Diagonal timber knee braces up into roof tie-beam
    for i in range(4):
        cv.px(14 + i, 18 - i, cedar[4])
        cv.px(14 + i, 19 - i, wood[1])
        cv.px(32 - i, 18 - i, cedar[3])
        cv.px(32 - i, 19 - i, wood[1])

    # Horizontal oak windlass drum (x=14..32, y=18..22)
    for x in range(14, 33):
        cv.px(x, 18, wood[0])
        cv.px(x, 19, cedar[5] if x < 24 else cedar[4])
        cv.px(x, 20, wood[4] if x < 24 else wood[3])
        cv.px(x, 21, wood[1])
        cv.px(x, 22, wood[0])

    # Iron bearing collars + wrought-iron S-crank handle with wooden grip (x=36..43)
    cv.vline(13, 19, 21, steel[3])
    cv.vline(36, 19, 21, steel[4])
    cv.px(37, 20, steel[4])
    cv.px(38, 20, steel[5])
    cv.px(37, 21, steel[0])
    cv.px(38, 21, steel[1])
    for y in range(20, 25):
        cv.px(39, y, steel[4] if y < 23 else steel[3])
        cv.px(40, y, steel[0])
    cv.hline(40, 43, 24, cedar[4])
    cv.px(41, 24, cedar[6])
    cv.hline(40, 43, 25, wood[0])
    cv.px(43, 24, wood[0])

    # Coiled braided hemp rope around center of windlass (x=20..26, y=17..22)
    for x in range(20, 27):
        odd = (x % 2) == 0
        cv.px(x, 17, straw[1])
        cv.px(x, 18, cream[5] if odd else straw[4])
        cv.px(x, 19, cream[6] if odd else straw[4])
        cv.px(x, 20, straw[4] if odd else straw[3])
        cv.px(x, 21, straw[2] if odd else straw[1])
        cv.px(x, 22, wood[0])

    # Vertical hemp rope & suspended banded oak bucket (x=20..27, y=23..30)
    cv.px(23, 23, straw[5])
    cv.px(24, 23, straw[2])
    cv.px(21, 24, steel[3])
    cv.px(22, 23, steel[4])
    cv.px(25, 23, steel[3])
    cv.px(26, 24, steel[2])

    cv.hline(21, 26, 24, wood[0])
    cv.px(20, 25, wood[0])
    cv.px(21, 25, cedar[5])
    cv.hline(22, 25, 25, teal[4])
    cv.px(23, 25, white[6])
    cv.px(26, 25, cedar[3])
    cv.px(27, 25, wood[0])

    cv.px(20, 26, steel[0])
    cv.hline(21, 26, 26, steel[4])
    cv.px(22, 26, steel[6])
    cv.px(27, 26, steel[0])

    for y in (27, 28):
        cv.px(20, y, wood[0])
        cv.px(21, y, cedar[5])
        cv.px(22, y, cedar[4])
        cv.px(23, y, wood[3])
        cv.px(24, y, cedar[4])
        cv.px(25, y, wood[3])
        cv.px(26, y, wood[2])
        cv.px(27, y, wood[0])

    cv.px(21, 29, steel[0])
    cv.hline(22, 25, 29, steel[3])
    cv.px(22, 29, steel[5])
    cv.px(26, 29, steel[0])
    cv.hline(20, 27, 30, teal[4])
    cv.px(22, 30, white[5])

    # Pitched 3/4 Cedar-Shake Rooflet (x=4..43, y=1..15)
    cv.hline(6, 41, 15, wood[0])
    cv.hline(8, 39, 14, wood[1])

    for y in range(4, 15):
        t = (y - 4) / 10.0
        half_w = int(round(14.5 + t * 5.2))
        x_left = 23 - half_w
        x_right = 24 + half_w

        course = (y - 4) // 3
        row_in_course = (y - 4) % 3
        stagger = (course % 2) * 2

        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right:
                cv.px(x, y, cedar[0])
                continue
            if x == x_left + 1:
                cv.px(x, y, cedar[5] if y < 12 else cedar[4])
                continue
            if x == x_right - 1:
                cv.px(x, y, cedar[2] if y < 12 else wood[2])
                continue

            shake_id = (x + stagger) // 4
            in_shake_x = (x + stagger) % 4
            h = det_hash(shake_id, course, 71)

            if (course == 2 and shake_id in (4, 8) and in_shake_x in (1, 2)) or (
                course == 3 and shake_id == 9 and in_shake_x in (1, 2, 3)
            ):
                cv.px(x, y, moss[4] if row_in_course == 0 else moss[2])
                continue

            if in_shake_x == 0 and row_in_course > 0:
                cv.px(x, y, wood[1] if x < 26 else wood[0])
                continue

            if row_in_course == 2 and y < 14:
                cv.px(x, y, fwood[2] if (h % 3 == 0 and x < 24) else wood[2])
                continue

            sun = (1 if x < 22 else (0 if x < 32 else -1)) + (1 if course <= 1 else 0)
            tone = max(2, min(6, 4 + sun + (h % 2 - 1) + (1 if row_in_course == 0 else 0)))
            if h % 4 == 0 and 3 <= tone <= 5:
                cv.px(x, y, fwood[min(5, tone - 1)])
            else:
                cv.px(x, y, cedar[tone])

    for x in range(5, 43):
        if x in (4, 43):
            cv.px(x, 14, cedar[0])
        elif (x % 4) in (1, 2):
            cv.px(x, 14, cedar[4] if x < 25 else cedar[3])
            cv.px(x, 15, wood[0])
        else:
            cv.px(x, 14, wood[1])

    # Carved cedar ridge beam & 3 peg finials (y=1..4)
    cv.hline(9, 38, 2, cedar[0])
    for x in range(9, 39):
        cv.px(x, 3, cedar[6] if x < 27 else cedar[5])
        cv.px(x, 4, cedar[3] if x < 27 else cedar[2])
    cv.px(8, 3, cedar[0])
    cv.px(39, 3, cedar[0])
    cv.px(8, 4, cedar[0])
    cv.px(39, 4, cedar[0])
    for fx in (11, 23, 36):
        cv.px(fx, 1, cedar[0])
        cv.px(fx + 1, 1, cedar[0])
        cv.px(fx, 2, cedar[6])
        cv.px(fx + 1, 2, cedar[4])


def build_stone_roof_well(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_well_apron_and_shadow(cv, pal)
    _draw_well_cobble_cylinder(cv, pal)
    _draw_well_superstructure_and_roof(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. fm-prop-water-windmill-trough.png (3x4 = 48x64px)
#    Galvanized steel lattice farm windpump tower (steel/coolwhite multi-blade
#    rotor wheel & tail vane) beside a 3/4 wooden livestock trough (wood)
#    brimming with clear rippling water (teal/white).
# ===========================================================================


def _draw_windpump_tower(cv: PixelCanvas, pal: PaletteBank) -> None:
    steel = pal.ramp("steel")
    cwhite = pal.ramp("coolwhite")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    stone = pal.ramp("stone")
    flag = pal.ramp("flagstone")
    teal = pal.ramp("teal")
    yellow = pal.ramp("yellow")
    moss = pal.ramp("moss")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 2-tone ground contact shadows beneath tower footings & wooden trough
    cv.contact_shadow_ellipse(13.5, 57.5, 10.5, 3.6, asphalt[0], pave[1])
    cv.contact_shadow_rounded_rect(14, 57, 46, 62, asphalt[0], pave[1])

    def tower_pad_shader(x: int, y: int, nx: float, ny: float) -> RGBA | None:
        d = math.hypot(nx, ny)
        if d > 0.92:
            return flag[0]
        if (x + y) % 5 == 0:
            return flag[1]
        if d > 0.65 and (x * 3 + y) % 7 == 0:
            return moss[2]
        return flag[3] if nx < 0 else flag[2]

    cv.fill_ellipse(13.0, 55.8, 9.8, 3.1, tower_pad_shader)

    # Rear 3/4 concrete piers & back lattice angle-iron legs
    cv.box(7, 51, 10, 54, stone[0], stone[3])
    cv.box(16, 51, 19, 54, stone[0], stone[2])

    for y in range(20, 52):
        t = (y - 20) / 31.0
        bx_l = int(round(12.2 - t * 3.7))
        bx_r = int(round(14.8 + t * 2.7))
        cv.px(bx_l, y, steel[2])
        cv.px(bx_l + 1, y, steel[1])
        cv.px(bx_r, y, steel[2])
        cv.px(bx_r - 1, y, steel[1])

    # Lattice X-bracing & horizontal girts in 3 bays
    for y0, y1 in ((22, 29), (30, 39), (40, 51)):
        t0 = (y0 - 20) / 34.0
        t1 = (y1 - 20) / 34.0
        xl0 = int(round(11.3 - t0 * 5.8))
        xr0 = int(round(15.7 + t0 * 4.8))
        xl1 = int(round(11.3 - t1 * 5.8))
        xr1 = int(round(15.7 + t1 * 4.8))
        cv.line(xl0 + 1, y0, xr1 - 1, y1, steel[2])
        cv.line(xr0 - 1, y0, xl1 + 1, y1, steel[3])
        cv.hline(xl0, xr0, y0, steel[1])
        cv.hline(xl0 + 1, xr0 - 1, y0 + 1, steel[4])

    # Central standpipe + gleaming brass pump cylinder
    for y in range(19, 55):
        if 36 <= y <= 39:
            cv.px(12, y, yellow[0])
            cv.px(13, y, yellow[5] if y == 37 else yellow[4])
            cv.px(14, y, yellow[2])
            cv.px(15, y, yellow[0])
        else:
            cv.px(13, y, teal[3] if y % 6 != 0 else steel[4])
            cv.px(14, y, teal[1] if y % 6 != 0 else steel[2])

    # Front tapered galvanized angle-iron legs
    for y in range(20, 55):
        t = (y - 20) / 34.0
        fx_l = int(round(11.0 - t * 6.0))
        fx_r = int(round(16.0 + t * 5.0))
        cv.px(fx_l - 1, y, steel[0])
        cv.px(fx_l, y, cwhite[4] if y < 38 else steel[5])
        cv.px(fx_l + 1, y, steel[3])
        cv.px(fx_r - 1, y, steel[4])
        cv.px(fx_r, y, steel[2])
        cv.px(fx_r + 1, y, steel[0])

    # Front concrete piers
    cv.box(3, 54, 7, 58, stone[0], stone[4])
    cv.hline(4, 6, 55, stone[6])
    cv.box(19, 54, 23, 58, stone[0], stone[3])
    cv.hline(20, 22, 55, stone[5])

    # 3/4 Wooden maintenance platform midway up tower (x=6..21, y=31..34)
    cv.hline(7, 20, 31, wood[0])
    for x in range(7, 21):
        cv.px(x, 32, cedar[6] if x < 15 else cedar[5])
        cv.px(x, 33, cedar[4] if (x % 3 != 0) else wood[3])
    cv.hline(6, 21, 34, wood[0])
    cv.vline(6, 32, 33, wood[0])
    cv.vline(21, 32, 33, wood[0])

    # Delivery pipe + curved galvanized gooseneck spout overhanging trough
    cv.hline(14, 24, 39, steel[0])
    cv.hline(14, 24, 40, steel[5])
    cv.hline(14, 23, 41, teal[1])
    cv.px(25, 40, steel[0])
    cv.px(24, 41, steel[5])
    cv.px(25, 41, steel[2])
    cv.px(26, 41, steel[0])
    cv.px(23, 42, steel[0])
    cv.px(24, 42, steel[4])
    cv.px(25, 42, steel[2])
    cv.px(26, 42, steel[0])


def _draw_windpump_rotor_and_vane(cv: PixelCanvas, pal: PaletteBank) -> None:
    steel = pal.ramp("steel")
    cwhite = pal.ramp("coolwhite")
    white = pal.ramp("white")
    red = pal.ramp("red")

    # Projecting corrugated galvanized tail vane with classic farm-red stripes (x=16..45, y=10..19)
    cv.hline(16, 30, 14, steel[0])
    cv.hline(16, 30, 15, steel[4])
    cv.hline(16, 30, 16, steel[1])
    cv.line(17, 18, 29, 15, steel[2])

    for y in range(10, 20):
        x_start = 29 if 12 <= y <= 17 else 30
        x_end = 45 if 11 <= y <= 18 else 44
        for x in range(x_start, x_end + 1):
            if x in (x_start, x_end) or y in (10, 19) or (y in (11, 18) and x == 29):
                cv.px(x, y, steel[0])
                continue
            if x in (33, 34, 40, 41):
                cv.px(x, y, red[4] if y < 15 else red[3])
            elif x in (35, 42):
                cv.px(x, y, red[2])
            else:
                if y in (12, 15):
                    cv.px(x, y, white[6] if x < 39 else cwhite[5])
                elif y in (13, 16):
                    cv.px(x, y, cwhite[3])
                else:
                    cv.px(x, y, cwhite[4] if y < 15 else steel[4])

    # Cast-iron masthead gearbox
    cv.box(11, 16, 16, 20, steel[0], steel[3])
    cv.hline(12, 15, 17, steel[5])

    # Crisp 12-Blade Galvanized Rotor Wheel (cx=13.5, cy=13.5, r=11.4)
    # Using polar sector math so EVERY single blade has a crisp air/shadow gap!
    w_cx, w_cy = 13.5, 13.5
    num_blades = 12
    sector = (2.0 * math.pi) / num_blades

    for y in range(1, 27):
        for x in range(1, 27):
            dx = (x - w_cx) * 0.96
            dy = y - w_cy
            dist = math.hypot(dx, dy)
            if dist > 11.6:
                continue

            # Outer steel collector rim (10.5 .. 11.6)
            if dist >= 10.45:
                if dist >= 11.10:
                    cv.px(x, y, steel[0])
                else:
                    lit = (-dx - dy) / 15.0
                    cv.px(x, y, steel[5] if lit > 0.15 else (steel[3] if lit > -0.2 else steel[1]))
                continue

            # Inner hub support ring (3.6 .. 4.5)
            if 3.6 <= dist <= 4.55:
                cv.px(x, y, steel[4] if (dx + dy) < 0 else steel[1])
                continue

            if dist < 3.6:
                continue

            # Angular position inside one of the 12 pitched sheet-metal vanes
            ang = math.atan2(dy, dx) + math.pi + (dist - 4.5) * 0.055
            in_sec = (ang % sector) / sector  # 0.0 .. 1.0 within sector

            # Keep a crisp transparent sky slot (0.64 .. 1.0) between adjacent blades!
            if in_sec > 0.62:
                continue

            lit = (-dx - dy) / 14.5
            if in_sec < 0.16:
                # Crisp dark leading-edge contour of each steel vane
                cv.px(x, y, steel[1] if lit > 0.1 else steel[0])
            elif in_sec < 0.42:
                # Sunlit sheet-metal face of vane
                if lit > 0.22:
                    cv.px(x, y, white[6])
                elif lit > -0.18:
                    cv.px(x, y, cwhite[5])
                else:
                    cv.px(x, y, cwhite[3])
            else:
                # Angled bevel half of vane
                if lit > 0.15:
                    cv.px(x, y, cwhite[4])
                elif lit > -0.20:
                    cv.px(x, y, steel[5])
                else:
                    cv.px(x, y, steel[3])

    # Painted farm-red cast-iron rotor center hub (cx=13.5, cy=13.5, r=2.7)
    def hub_shader(_x: int, _y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.78:
            return red[0]
        if nx < -0.15 and ny < -0.15:
            return red[5]
        return red[3] if (nx + ny) < 0.25 else red[2]

    cv.fill_ellipse(w_cx, w_cy, 2.7, 2.7, hub_shader)
    cv.px(13, 13, white[6])


def _draw_livestock_water_trough(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    steel = pal.ramp("steel")
    teal = pal.ramp("teal")
    glass = pal.ramp("glass")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")

    # Heavy timber sleeper skids under trough ends (y=58..60)
    cv.box(17, 58, 22, 60, wood[0], wood[2])
    cv.box(37, 58, 42, 60, wood[0], wood[2])

    # True 3/4 Parallelogram Top Opening + Front & Left Side Depth!
    # Back top rim sits at x=16..45, y=42..43; Front top rim sits at x=14..43, y=50..51!
    # First draw left 3/4 angled side wall (x=14..16, y=43..59)
    cv.line(14, 50, 16, 42, wood[0])
    cv.line(15, 50, 17, 43, cedar[5])
    cv.line(43, 50, 45, 42, cedar[4])
    cv.line(44, 50, 45, 43, wood[0])
    for y in range(43, 59):
        if y >= 50:
            cv.px(14, y, wood[0])
        if y <= 52:
            cv.px(45, y, wood[0])
        elif y <= 57:
            # 3/4 receding right end-wall visible on x=44..45!
            cv.px(44, y, wood[2])
            cv.px(45, y, wood[0])

    # Back rim top bevel (x=16..45, y=42..44)
    cv.hline(16, 45, 42, wood[0])
    cv.hline(16, 44, 43, cedar[5])
    cv.hline(17, 43, 44, wood[2])  # Shaded inner north plank lip above water

    # Rippling Clear Water Interior (parallelogram from y=45..49)
    for y in range(45, 50):
        shift = (49 - y) // 2  # +2px at back, 0px at front
        xl = 16 + shift
        xr = 42 + shift
        for x in range(xl, xr + 1):
            if y == 45:
                col = teal[1] if x % 5 != 0 else glass[3]
            elif y == 46:
                col = teal[2] if (x + y) % 3 != 0 else glass[4]
            elif y in (47, 48):
                col = teal[3] if (x % 4 != 0) else teal[4]
            else:
                col = teal[4] if x < 34 else teal[3]
            cv.px(x, y, col)

    # Shimmering horizontal water ripples across trough
    cv.hline(31, 36, 46, teal[5])
    cv.px(33, 46, white[6])
    cv.hline(35, 41, 48, teal[5])
    cv.px(38, 48, white[5])
    cv.hline(18, 21, 48, teal[5])

    # Sparkling water stream pouring from gooseneck spout (x=24..25, y=43..47) + splash rings!
    for y in range(43, 48):
        cv.px(24, y, white[6] if y % 2 == 1 else cwhite[5])
        cv.px(25, y, teal[5] if y % 2 == 1 else white[5])
    cv.hline(22, 27, 47, white[6])
    cv.px(21, 47, teal[5])
    cv.px(28, 47, teal[5])
    cv.hline(23, 26, 46, teal[5])
    cv.hline(22, 27, 48, teal[5])
    cv.px(23, 48, white[6])
    cv.px(26, 48, white[6])
    cv.px(22, 45, white[6])
    cv.px(27, 45, white[5])

    # Front Top Rim Bevel (x=14..43, y=50..51) + Front Plank Stave Wall (y=52..59)
    cv.hline(14, 43, 50, cedar[6])
    cv.hline(14, 43, 51, cedar[4])
    cv.px(14, 50, wood[0])
    cv.px(44, 50, wood[0])
    cv.px(44, 51, wood[2])

    for x in range(15, 44):
        lit_shift = 1 if x < 28 else (0 if x < 37 else -1)
        cv.px(x, 52, wood[min(5, 4 + lit_shift)])
        cv.px(x, 53, wood[max(2, 3 + lit_shift)])
        cv.px(x, 54, wood[1])  # Plank seam
        cv.px(x, 55, wood[min(5, 4 + lit_shift)])
        cv.px(x, 56, wood[max(2, 3 + lit_shift)])
        cv.px(x, 57, wood[max(1, 2 + lit_shift)])
        cv.px(x, 58, wood[1])
    cv.hline(14, 44, 59, wood[0])
    cv.vline(43, 51, 58, wood[0])

    # 3 Wrought-Iron Reinforcing Straps + Center Tie-Rod across 3/4 Trough Top!
    cv.line(29, 50, 31, 43, steel[3])  # 3/4 iron tie-rod spanning across water!
    for sx in (15, 28, 41):
        cv.px(sx, 50, steel[6])
        cv.px(sx + 1, 50, steel[3])
        cv.px(sx, 51, steel[4])
        cv.px(sx + 1, 51, steel[2])
        for y in range(52, 59):
            cv.px(sx, y, steel[4] if y in (53, 56) else steel[3])
            cv.px(sx + 1, y, steel[1])
        cv.px(sx, 53, steel[6])
        cv.px(sx, 56, steel[5])


def build_water_windmill_trough(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 64)
    _draw_windpump_tower(cv, pal)
    _draw_windpump_rotor_and_vane(cv, pal)
    _draw_livestock_water_trough(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. fm-prop-produce-stand.png (4x3 = 64x48px)
#    Country roadside farmstand with green-and-cream striped pitched awning
#    (foliage/cream), tilted wooden display baskets overflowing with red apples,
#    orange carrots, purple eggplants, corn & honey jars, plus hanging brass
#    scale & chalk price board.
# ===========================================================================


def _draw_farmstand_frame_and_interior(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    dwood = pal.ramp("darkwood")
    yellow = pal.ramp("yellow")
    white = pal.ramp("white")
    cream = pal.ramp("cream")
    straw = pal.ramp("straw")
    red = pal.ramp("red")
    orange = pal.ramp("orange")
    foliage = pal.ramp("foliage")
    pink = pal.ramp("pink")
    kuro = pal.ramp("kuro")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 2-tone ground contact shadow
    cv.contact_shadow_rounded_rect(3, 43, 61, 46, asphalt[0], pave[1])

    # Deep shaded interior recess behind shelves (x=6..57, y=16..26)
    cv.rect(6, 16, 57, 26, dwood[0])
    cv.rect(8, 18, 55, 25, dwood[1])
    cv.hline(8, 55, 20, dwood[0])
    cv.hline(8, 55, 23, dwood[0])

    # Sturdy 3/4 cedar corner posts (x=5..7 and x=56..58, y=15..43)
    for y in range(15, 44):
        cv.px(5, y, wood[0])
        cv.px(6, y, cedar[5] if y > 17 else wood[3])
        cv.px(7, y, cedar[3] if y > 17 else wood[2])
        cv.px(56, y, cedar[4] if y > 17 else wood[3])
        cv.px(57, y, wood[3] if y > 17 else wood[2])
        cv.px(58, y, wood[0])

    # Framed Chalk Price Board under center eave (x=21..42, y=17..23)
    cv.box(21, 17, 42, 23, cedar[3], kuro[0])
    cv.hline(21, 42, 17, cedar[4])
    cv.px(23, 19, red[4])
    cv.px(24, 19, red[3])
    cv.hline(26, 29, 19, white[6])
    cv.px(31, 19, yellow[4])
    cv.px(23, 21, orange[4])
    cv.px(24, 21, foliage[4])
    cv.hline(26, 29, 21, white[5])
    cv.px(31, 21, yellow[4])
    cv.px(34, 19, pink[3])
    cv.hline(36, 39, 19, white[6])
    cv.px(40, 19, yellow[4])
    cv.px(34, 21, yellow[5])
    cv.hline(36, 39, 21, cream[5])

    # Hanging Gleaming Brass Pan Scale (x=10..17, y=16..24)
    cv.vline(13, 16, 18, yellow[3])
    cv.hline(11, 16, 18, yellow[5])
    cv.px(13, 17, yellow[5])
    cv.line(11, 19, 10, 22, yellow[3])
    cv.line(16, 19, 17, 22, yellow[2])
    cv.px(12, 21, red[4])
    cv.px(13, 21, red[5])
    cv.px(14, 21, red[3])
    cv.px(15, 21, yellow[4])
    cv.hline(10, 17, 22, yellow[5])
    cv.px(12, 22, white[6])
    cv.hline(11, 16, 23, yellow[3])
    cv.hline(12, 15, 24, yellow[1])

    # Raised Shelf of Glowing Amber Honey Jars (x=44..55, y=18..23)
    cv.hline(44, 55, 23, cedar[4])
    for jx in (45, 49, 53):
        cv.hline(jx, jx + 1, 18, cream[6])
        cv.hline(jx, jx + 1, 19, red[3] if jx == 49 else straw[3])
        cv.px(jx, 20, white[6])
        cv.px(jx + 1, 20, yellow[5])
        cv.px(jx, 21, yellow[5])
        cv.px(jx + 1, 21, orange[4])
        cv.px(jx, 22, orange[4])
        cv.px(jx + 1, 22, orange[3])


def _draw_farmstand_produce_bins_and_counter(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    straw = pal.ramp("straw")
    red = pal.ramp("red")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    foliage = pal.ramp("foliage")
    lawn = pal.ramp("lawn")
    rooftile = pal.ramp("rooftile")
    pink = pal.ramp("pink")
    kinari = pal.ramp("kinari")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    kuro = pal.ramp("kuro")

    # 4 Tilted 3/4 Wooden Display Bins (x=7..56, y=24..33)
    cv.hline(7, 56, 24, cedar[3])
    for dx in (18, 31, 44):
        for y in range(24, 34):
            cv.px(dx, y, cedar[5] if y < 30 else cedar[4])
            cv.px(dx + 1, y, wood[1])

    cv.rect(8, 25, 17, 33, wood[2])
    cv.rect(20, 25, 30, 33, wood[2])
    cv.rect(33, 25, 43, 33, wood[2])
    cv.rect(46, 25, 55, 33, wood[2])

    # Bin 1 (x=8..17): Glossy Red Orchard Apples
    apple_centers = [
        (9, 26), (12, 26), (15, 26),
        (10, 29), (13, 29), (15, 29),
        (9, 31), (12, 31), (15, 31),
    ]
    for ax, ay in apple_centers:
        cv.rect(ax, ay, ax + 2, ay + 2, red[3])
        cv.px(ax, ay, red[4])
        cv.px(ax + 1, ay, yellow[5] if (ax + ay) % 3 == 0 else red[5])
        cv.px(ax + 2, ay + 2, red[1])
        cv.px(ax, ay + 2, red[2])
        if ay <= 29 and (ax % 2 == 1):
            cv.px(ax + 1, ay - 1, foliage[4])

    # Bin 2 (x=20..30): Bundled Orange Carrots with Feathery Green Tops
    for cx_c in (21, 24, 27, 29):
        cv.px(cx_c, 24, foliage[4])
        cv.px(cx_c - 1, 25, foliage[3])
        cv.px(cx_c, 25, foliage[5])
        cv.px(cx_c + 1, 25, lawn[2])
        cv.px(cx_c, 26, foliage[3])
    carrot_roots = [
        (20, 27), (22, 27), (24, 26), (26, 27), (28, 26),
        (21, 30), (23, 30), (25, 30), (27, 30), (29, 30),
    ]
    for rx_c, ry_c in carrot_roots:
        cv.px(rx_c, ry_c, orange[5])
        cv.px(rx_c + 1, ry_c, orange[4])
        cv.px(rx_c, ry_c + 1, orange[4])
        cv.px(rx_c + 1, ry_c + 1, orange[3])
        cv.px(rx_c, ry_c + 2, orange[3])
        cv.px(rx_c + 1, ry_c + 2, orange[1])
        if ry_c == 30:
            cv.px(rx_c, 29, foliage[4])

    # Bin 3 (x=33..43): Glossy Purple Eggplants (Aubergines)
    for ex, ey in ((33, 25), (37, 25), (40, 25), (34, 29), (38, 29), (41, 29)):
        cv.rect(ex, ey + 1, ex + 2, ey + 3, rooftile[1])
        cv.px(ex, ey + 1, pink[2])
        cv.px(ex + 1, ey + 2, kinari[4])
        cv.px(ex, ey + 2, pink[1])
        cv.px(ex + 2, ey + 2, rooftile[0])
        cv.px(ex + 2, ey + 3, rooftile[0])
        cv.px(ex + 1, ey + 3, rooftile[1])
        cv.px(ex + 1, ey, foliage[4])
        cv.px(ex, ey + 1, foliage[3])

    # Bin 4 (x=46..55): Golden Sweet Corn & Artisan Honey Jars
    for kx, ky in ((46, 25), (49, 25), (46, 29), (49, 29)):
        cv.vline(kx, ky + 1, ky + 3, foliage[4])
        cv.vline(kx + 2, ky + 1, ky + 3, foliage[2])
        cv.px(kx + 1, ky + 3, foliage[3])
        cv.px(kx + 1, ky, yellow[5])
        cv.px(kx + 1, ky + 1, yellow[4])
        cv.px(kx + 1, ky + 2, yellow[5])
        cv.px(kx, ky, yellow[3])
    for hx, hy in ((52, 25), (52, 29)):
        cv.hline(hx, hx + 2, hy, cream[6])
        cv.px(hx + 3, hy, cream[4])
        cv.hline(hx, hx + 2, hy + 1, orange[4])
        cv.px(hx, hy + 1, white[6])
        cv.px(hx + 1, hy + 2, cream[6])
        cv.px(hx, hy + 2, yellow[5])
        cv.px(hx + 2, hy + 2, orange[3])
        cv.hline(hx, hx + 2, hy + 3, orange[2])

    for bx0, bx1 in ((8, 17), (20, 30), (33, 43), (46, 55)):
        cv.hline(bx0, bx1, 33, straw[3])

    # Front 3/4 Counter Rail & Tongue-and-Groove Apron (drawn AFTER produce so rail is crisp!)
    for x in range(5, 59):
        cv.px(x, 34, cedar[6] if x < 42 else cedar[5])
        cv.px(x, 35, cedar[4] if x < 42 else cedar[3])
    cv.px(4, 34, wood[0])
    cv.px(4, 35, wood[0])
    cv.px(59, 34, wood[0])
    cv.px(59, 35, wood[0])
    cv.hline(6, 57, 36, wood[1])

    for y, tones in ((37, (4, 3)), (38, (3, 2)), (39, (1, 1)), (40, (4, 3)), (41, (3, 2)), (42, (2, 1))):
        for x in range(8, 56):
            if y == 39:
                cv.px(x, y, wood[1])
            else:
                t_idx = tones[0] if x < 38 else tones[1]
                cv.px(x, y, cedar[t_idx] if y in (37, 40) else wood[t_idx])
    for y in range(36, 44):
        cv.px(31, y, cedar[4])
        cv.px(32, y, wood[2])
    cv.hline(5, 58, 43, wood[0])

    # Small wooden Roadside Honesty Coin Box on center counter rail (x=29..34, y=31..35)
    cv.box(29, 31, 34, 35, wood[0], cedar[4])
    cv.hline(30, 33, 32, cedar[6])
    cv.hline(31, 32, 32, kuro[0])  # Coin slot
    cv.px(31, 31, yellow[5])       # Gleaming gold coin being dropped!


def _draw_farmstand_awning_and_ground_baskets(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    dwood = pal.ramp("darkwood")
    foliage = pal.ramp("foliage")
    cream = pal.ramp("cream")
    straw = pal.ramp("straw")
    red = pal.ramp("red")
    yellow = pal.ramp("yellow")
    orange = pal.ramp("orange")

    # Wooden ridge pole at top (x=5..58, y=2..3)
    cv.hline(5, 58, 2, wood[0])
    for x in range(5, 59):
        cv.px(x, 3, cedar[5] if x < 42 else cedar[4])
    cv.px(4, 3, wood[0])
    cv.px(59, 3, wood[0])

    # 3/4 Pitched Green-and-Cream Striped Canvas Roof (y=4..13 -> 10px visible top plane!)
    for y in range(4, 14):
        shift = (y - 4) // 4
        x_l = 5 - shift
        x_r = 58 + shift
        for x in range(x_l, x_r + 1):
            norm_x = (x - x_l) / max(1.0, float(x_r - x_l))
            stripe = min(9, int(norm_x * 10.0))
            is_green = (stripe % 2) == 0

            if x == x_l or x == x_r:
                cv.px(x, y, foliage[0] if is_green else cream[0])
                continue

            if y <= 6:
                col = foliage[5] if is_green else cream[6]
            elif y <= 10:
                col = foliage[4] if is_green else cream[5]
            elif y <= 12:
                col = foliage[3] if is_green else cream[4]
            else:
                col = foliage[1] if is_green else cream[2]

            if x > 48 and y > 6:
                col = (foliage[3] if y <= 10 else foliage[2]) if is_green else (cream[4] if y <= 10 else cream[3])
            cv.px(x, y, col)

    # Scalloped Front Awning Valance (x=3..60, y=14..16)
    for x in range(3, 61):
        norm_x = (x - 3) / 57.0
        stripe = min(9, int(norm_x * 10.0))
        in_stripe = (norm_x * 10.0) - stripe
        is_green = (stripe % 2) == 0
        dip = 0.20 <= in_stripe <= 0.80
        bot_y = 16 if dip else 15

        for y in range(14, bot_y + 1):
            if x in (3, 60):
                cv.px(x, y, foliage[0] if is_green else cream[0])
            elif y == bot_y:
                cv.px(x, y, foliage[0] if is_green else cream[1])
            else:
                cv.px(x, y, foliage[3] if is_green else cream[4])
        if 6 <= x <= 57:
            cv.px(x, bot_y + 1, dwood[0])

    # Left Foreground Woven Bushel Basket of Apples (x=2..12, y=35..44)
    for ax, ay, rcol in ((4, 35, red[4]), (7, 35, yellow[4]), (9, 36, red[5]), (3, 37, red[3]), (6, 37, red[5])):
        cv.rect(ax, ay, ax + 1, ay + 1, rcol)
    cv.px(5, 35, yellow[5])
    cv.px(8, 35, foliage[4])
    cv.hline(2, 12, 38, wood[0])
    cv.hline(3, 11, 39, straw[5])
    cv.px(2, 39, wood[0])
    cv.px(12, 39, wood[0])
    for y in range(40, 44):
        xl = 3 if y < 43 else 4
        xr = 11 if y < 43 else 10
        cv.px(xl - 1, y, wood[0])
        cv.px(xr + 1, y, wood[0])
        for x in range(xl, xr + 1):
            cv.px(x, y, straw[4] if (x + y) % 2 == 0 else cedar[3])
    cv.hline(4, 10, 44, wood[0])

    # Right Foreground Slatted Crate with Ribbed Harvest Pumpkin (x=51..61, y=34..44)
    cv.px(56, 34, foliage[3])
    cv.px(57, 35, foliage[4])
    for x in range(53, 60):
        rib = x in (54, 56, 58)
        cv.px(x, 36, orange[5] if rib else orange[3])
        cv.px(x, 37, orange[4] if rib else orange[2])
        cv.px(x, 38, orange[3] if rib else orange[1])
    cv.box(51, 38, 61, 44, wood[0], cedar[3])
    cv.hline(52, 60, 39, cedar[5])
    cv.hline(52, 60, 41, wood[1])
    cv.hline(52, 60, 42, cedar[4])
    cv.vline(52, 39, 43, cedar[5])
    cv.vline(60, 39, 43, wood[2])


def build_produce_stand(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_farmstand_frame_and_interior(cv, pal)
    _draw_farmstand_produce_bins_and_counter(cv, pal)
    _draw_farmstand_awning_and_ground_baskets(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. fm-prop-firewood-shed.png (3x2 = 48x32px)
#    Slanted shingle lean-to roof (wood/rooftile) sheltering tightly stacked
#    split birch & oak log ends (cedar/cream wood rings) + chopping stump with
#    embedded steel-headed axe (steel/wood).
# ===========================================================================


def _draw_firewood_shelter_and_logs(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    dwood = pal.ramp("darkwood")
    rooftile = pal.ramp("rooftile")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    stone = pal.ramp("stone")
    moss = pal.ramp("moss")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 2-tone ground contact shadows
    cv.contact_shadow_rounded_rect(2, 28, 35, 30, asphalt[0], pave[1])
    cv.contact_shadow_ellipse(40.5, 29.0, 6.2, 2.0, asphalt[0], pave[1])

    # Stone corner footing piers + raised timber floor sill (x=2..34, y=25..29)
    cv.box(2, 27, 6, 29, stone[0], stone[4])
    cv.px(3, 28, stone[5])
    cv.box(30, 27, 34, 29, stone[0], stone[3])
    cv.px(31, 28, stone[4])

    cv.hline(3, 33, 25, cedar[5])
    cv.hline(3, 33, 26, wood[3])
    cv.hline(3, 33, 27, wood[0])

    # Deep interior shadow behind tightly stacked logs
    cv.rect(6, 11, 31, 24, dwood[0])

    # 3/4 Slatted Left Side Wall + Front Timber Uprights (shows genuine 3D shed box!)
    for y in range(5, 27):
        if y >= 11:
            cv.px(2, y, wood[0])
            cv.px(3, y, wood[2] if (y % 3 == 0) else cedar[3])
            cv.px(4, y, wood[1] if (y % 3 == 0) else wood[3])
            cv.px(5, y, cedar[5] if y > 13 else wood[3])
            cv.px(6, y, cedar[3] if y > 13 else wood[2])

            cv.px(31, y, wood[1])
            cv.px(32, y, cedar[4] if y > 13 else wood[3])
            cv.px(33, y, wood[2])
            cv.px(34, y, wood[0])

    # Tightly Honeycombed Round & Split D-Shaped Birch & Oak Log Ends (x=7..30, y=13..24)
    def draw_organic_log(cx_l: int, cy_l: int, shape: str, is_birch: bool, eave_shade: bool) -> None:
        """Draw crisp 4x3 or 3x3 round/split-wedge log end with wood rings & bark rim."""
        bark_hi = (cwhite[3] if eave_shade else white[6]) if is_birch else (wood[2] if eave_shade else wood[3])
        bark_sh = cwhite[1] if is_birch else wood[0]
        ring_hi = (cream[4] if eave_shade else cream[6]) if is_birch else (cedar[4] if eave_shade else cream[5])
        ring_mid = (cream[3] if eave_shade else cream[5]) if is_birch else (cedar[3] if eave_shade else cedar[5])
        pith = cedar[2] if eave_shade else cedar[3]

        if shape == "round4":
            # 4x3 plump billet with rounded corners
            cv.hline(cx_l + 1, cx_l + 2, cy_l, bark_hi)
            cv.px(cx_l, cy_l + 1, bark_hi)
            cv.px(cx_l + 1, cy_l + 1, ring_hi)
            cv.px(cx_l + 2, cy_l + 1, pith)
            cv.px(cx_l + 3, cy_l + 1, bark_sh)
            cv.px(cx_l, cy_l + 2, bark_sh)
            cv.px(cx_l + 1, cy_l + 2, ring_mid)
            cv.px(cx_l + 2, cy_l + 2, ring_hi)
            cv.px(cx_l + 3, cy_l + 2, bark_sh)
        elif shape == "wedge4":
            # Flat-top split half-log (bark curve underneath, pale split heartwood top!)
            cv.hline(cx_l, cx_l + 3, cy_l, ring_hi)
            cv.px(cx_l, cy_l, bark_sh)
            cv.px(cx_l + 3, cy_l, bark_sh)
            cv.px(cx_l, cy_l + 1, bark_hi)
            cv.px(cx_l + 1, cy_l + 1, pith)
            cv.px(cx_l + 2, cy_l + 1, ring_mid)
            cv.px(cx_l + 3, cy_l + 1, bark_sh)
            cv.hline(cx_l + 1, cx_l + 2, cy_l + 2, bark_hi if is_birch else wood[2])
        else:
            # Compact 3x3 triangular/round split billet
            cv.px(cx_l + 1, cy_l, bark_hi)
            cv.px(cx_l, cy_l + 1, bark_hi)
            cv.px(cx_l + 1, cy_l + 1, ring_hi)
            cv.px(cx_l + 2, cy_l + 1, bark_sh)
            cv.px(cx_l, cy_l + 2, ring_mid)
            cv.px(cx_l + 1, cy_l + 2, pith)
            cv.px(cx_l + 2, cy_l + 2, bark_sh)

    # Oak logs grouped naturally on left/lower, white birch billets intermixed on right/middle!
    logs_spec = [
        # Bottom row (y=22..24)
        (7, 22, "round4", False, False),
        (11, 22, "wedge4", False, False),
        (15, 22, "round4", False, False),
        (19, 22, "round4", True, False),
        (23, 22, "wedge4", True, False),
        (27, 22, "round4", False, False),
        # Second staggered row (y=19..21)
        (7, 19, "split3", False, False),
        (10, 19, "round4", False, False),
        (14, 19, "wedge4", False, False),
        (18, 19, "split3", True, False),
        (21, 19, "round4", True, False),
        (25, 19, "round4", True, False),
        (29, 19, "split3", False, False),
        # Third staggered row (y=16..18)
        (7, 16, "wedge4", False, False),
        (11, 16, "round4", True, False),
        (15, 16, "round4", False, False),
        (19, 16, "wedge4", True, False),
        (23, 16, "round4", True, False),
        (27, 16, "round4", False, False),
        # Top eave-shaded row (y=13..15)
        (8, 13, "round4", False, True),
        (12, 13, "split3", False, True),
        (15, 13, "round4", True, True),
        (19, 13, "round4", True, True),
        (23, 13, "split3", True, True),
        (26, 13, "round4", False, True),
    ]
    for lx, ly, lshape, birch, eshade in logs_spec:
        draw_organic_log(lx, ly, lshape, birch, eshade)

    # 3/4 Slanted Shingle Lean-To Roof (x=1..35, y=1..12 -> 10px visible top slope!)
    cv.hline(3, 34, 1, wood[0])
    for x in range(3, 35):
        cv.px(x, 2, cedar[6] if x < 22 else cedar[5])

    for y in range(3, 12):
        # 3/4 slant: roof pitches forward-left from x=3..34 at y=3 to x=1..35 at y=11
        x_l = 3 - ((y - 3) // 4)
        x_r = 34 + ((y - 3) // 6)
        course = (y - 3) // 3
        in_c = (y - 3) % 3
        stagger = (course % 2) * 2

        for x in range(x_l, x_r + 1):
            if x == x_l or x == x_r:
                cv.px(x, y, rooftile[0])
                continue
            if x == x_l + 1:
                cv.px(x, y, cedar[5] if y < 9 else cedar[4])
                continue
            if x == x_r - 1:
                cv.px(x, y, cedar[2])
                continue

            sh_id = (x + stagger) // 4
            in_sh = (x + stagger) % 4
            h = det_hash(sh_id, course, 43)

            if course == 2 and sh_id in (6, 7) and in_sh in (1, 2):
                cv.px(x, y, moss[3] if in_c == 0 else moss[2])
                continue
            if in_sh == 0 and in_c > 0:
                cv.px(x, y, rooftile[1] if x < 24 else wood[0])
                continue
            if in_c == 2 and y < 11:
                cv.px(x, y, rooftile[2] if x < 22 else rooftile[1])
                continue

            sun = (1 if x < 18 else (0 if x < 28 else -1)) + (1 if course == 0 else 0)
            tone = max(2, min(5, 4 + sun + (h % 2 - 1)))
            cv.px(x, y, cedar[tone] if (h % 3 == 0) else rooftile[tone])

    for x in range(2, 35):
        if (x % 4) == 0:
            cv.px(x, 11, rooftile[1])
        cv.px(x, 12, wood[0] if x in (2, 34) else dwood[0])


def _draw_chopping_stump_and_axe(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cream = pal.ramp("cream")
    steel = pal.ramp("steel")
    cwhite = pal.ramp("coolwhite")

    # Furrowed bark cylinder + flaring root toes (x=35..45, y=20..29)
    for y in range(20, 30):
        flare = 1 if y >= 27 else 0
        xl = 36 - flare
        xr = 44 + flare
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 29:
                cv.px(x, y, wood[0])
            else:
                nx = (x - 40.0) / 4.5
                ridge = (x % 2 == 1)
                if nx < -0.25:
                    cv.px(x, y, wood[4] if ridge else wood[3])
                elif nx < 0.35:
                    cv.px(x, y, wood[3] if ridge else wood[2])
                else:
                    cv.px(x, y, wood[2] if ridge else wood[1])

    # Unmistakable 3/4 Elliptical Cut Wood Top Surface (cx=40.0, cy=19.8, rx=4.9, ry=2.4)
    def stump_top_shader(_x: int, _y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.86:
            return wood[0] if ny < 0 else wood[2]
        if d > 0.68:
            return cream[6] if nx < 0.2 else cream[5]
        if 0.36 < d < 0.52:
            return cedar[4]
        if d < 0.20:
            return cedar[3]
        return cream[5] if ny < 0 else cream[4]

    cv.fill_ellipse(40.0, 19.8, 4.9, 2.4, stump_top_shader)
    cv.hline(38, 42, 19, wood[1])

    # Forged Steel Axe Head Bitten Deep into Stump Top (x=37..42, y=14..19)
    cv.hline(38, 41, 14, steel[0])
    cv.px(38, 15, steel[0])
    cv.px(39, 15, steel[4])
    cv.px(40, 15, steel[3])
    cv.px(41, 15, steel[2])
    cv.px(42, 15, steel[0])

    cv.px(38, 16, steel[0])
    cv.px(39, 16, steel[5])
    cv.px(40, 16, steel[4])
    cv.px(41, 16, steel[3])
    cv.px(42, 16, steel[0])

    cv.px(37, 17, steel[0])
    cv.px(38, 17, steel[6])
    cv.px(39, 17, steel[5])
    cv.px(40, 17, steel[4])
    cv.px(41, 17, steel[3])
    cv.px(42, 17, steel[0])

    cv.px(37, 18, steel[0])
    cv.px(38, 18, cwhite[5])
    cv.px(39, 18, steel[6])
    cv.px(40, 18, steel[4])
    cv.px(41, 18, steel[2])
    cv.px(42, 18, steel[0])

    cv.hline(38, 41, 19, steel[2])
    cv.px(38, 19, steel[5])

    # Curved Hickory Axe Handle Sweeping Up-Right (x=40..47, y=7..16)
    for hx, hy in ((41, 15), (42, 14), (43, 13), (44, 12), (45, 11), (45, 10), (46, 9), (46, 8)):
        cv.px(hx - 1, hy, wood[0], only_empty=True)
        cv.px(hx, hy, cedar[5] if hy > 9 else cedar[6])
        cv.px(hx + 1, hy, wood[2] if hy > 9 else cedar[4])
        cv.px(hx + 1, hy + 1, wood[0], only_empty=True)
    cv.px(46, 7, wood[0], only_empty=True)
    cv.px(47, 8, wood[0])
    cv.px(47, 9, wood[0])

    # Fresh split wood chips around stump
    cv.px(34, 28, cream[6])
    cv.px(35, 28, cedar[4])
    cv.px(45, 29, cream[5])
    cv.px(46, 29, cedar[3])


def build_firewood_shed(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    _draw_firewood_shelter_and_logs(cv, pal)
    _draw_chopping_stump_and_axe(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. fm-prop-milk-churn-cart.png (3x2 = 48x32px)
#    Two-wheeled wooden handcart (wood/steel spoked wheel rims) carrying 3
#    gleaming stainless/tin dairy milk cans (coolwhite/steel) & golden cheese
#    wheel.
# ===========================================================================


def _draw_spoked_cart_wheel(
    cv: PixelCanvas,
    pal: PaletteBank,
    wcx: float,
    wcy: float,
    rad: float,
    *,
    is_far: bool,
) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    steel = pal.ramp("steel")
    asphalt = pal.ramp("asphalt")

    r_in = rad - 1.5
    for y in range(int(wcy - rad - 1), int(wcy + rad + 2)):
        for x in range(int(wcx - rad - 1), int(wcx + rad + 2)):
            dx = x - wcx
            dy = y - wcy
            d = math.hypot(dx, dy)
            if d > rad + 0.35:
                continue
            if d >= r_in:
                if d >= rad - 0.35:
                    col = steel[0]
                else:
                    lit = (-dx - dy) / (rad * 1.4)
                    if is_far:
                        col = steel[2] if lit > 0 else steel[1]
                    else:
                        col = steel[5] if lit > 0.2 else (steel[4] if lit > -0.2 else steel[2])
                cv.px(x, y, col)
            elif d >= r_in - 0.9:
                cv.px(x, y, wood[2] if is_far else (cedar[4] if (dx + dy) < 0 else wood[3]))
            elif d <= 1.7:
                if d <= 0.9:
                    cv.px(x, y, steel[3] if is_far else steel[6])
                else:
                    cv.px(x, y, wood[0] if is_far else steel[2])
            else:
                on_hv = abs(dx) <= 0.55 or abs(dy) <= 0.55
                on_diag = abs(abs(dx) - abs(dy)) <= 0.58
                if on_hv or on_diag:
                    cv.px(x, y, wood[2] if is_far else (cedar[4] if dy < 0 else wood[3]))
                elif not is_far and y >= 24:
                    # Fill open lower-wheel voids with dark undercarriage/ground shadow (zero white pinholes!)
                    cv.px(x, y, asphalt[0], only_empty=True)


def _draw_stainless_milk_churn(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx0: int,
    cy0: int,
    cw: int,
    ch: int,
) -> None:
    steel = pal.ramp("steel")
    cwhite = pal.ramp("coolwhite")
    white = pal.ramp("white")
    blue = pal.ramp("blue")

    x1 = cx0 + cw - 1
    y1 = cy0 + ch - 1
    lid_l = cx0 + 1
    lid_r = x1 - 1

    # Plug lid + top bar handle
    cv.hline(lid_l + 1, lid_r - 1, cy0, steel[0])
    cv.hline(lid_l, lid_r, cy0 + 1, cwhite[5])
    cv.px(lid_l, cy0 + 1, steel[0])
    cv.px(lid_r, cy0 + 1, steel[0])
    cv.px(lid_l + 1, cy0 + 1, white[6])

    # Narrow neck
    for ny in (cy0 + 2, cy0 + 3):
        cv.px(lid_l, ny, steel[0])
        for nx in range(lid_l + 1, lid_r):
            rel = (nx - (lid_l + 1)) / max(1.0, float(lid_r - lid_l - 2))
            cv.px(nx, ny, white[6] if rel < 0.35 else (cwhite[3] if rel < 0.7 else steel[3]))
        cv.px(lid_r, ny, steel[0])

    # Conical shoulder + side ear handles
    sy = cy0 + 4
    cv.px(cx0 - 1, sy, steel[2])
    cv.px(x1 + 1, sy, steel[1])
    cv.px(cx0, sy, steel[0])
    for nx in range(cx0 + 1, x1):
        rel = (nx - (cx0 + 1)) / max(1.0, float(cw - 3))
        cv.px(nx, sy, white[6] if rel < 0.35 else (cwhite[4] if rel < 0.65 else steel[3]))
    cv.px(x1, sy, steel[0])

    # Gleaming cylindrical belly + classic blue dairy stripe
    stripe_y = cy0 + 7
    for by in range(cy0 + 5, y1 + 1):
        cv.px(cx0, by, steel[0])
        cv.px(x1, by, steel[0])
        for nx in range(cx0 + 1, x1):
            rel = (nx - (cx0 + 1)) / max(1.0, float(cw - 3))
            if by == y1:
                cv.px(nx, by, steel[1])
            elif by == stripe_y:
                bcol = blue[5] if rel < 0.32 else (blue[3] if rel < 0.68 else blue[1])
                cv.px(nx, by, bcol)
            else:
                if rel < 0.18:
                    mcol = cwhite[4]
                elif rel < 0.42:
                    mcol = white[6]
                elif rel < 0.68:
                    mcol = cwhite[3]
                elif rel < 0.86:
                    mcol = steel[4]
                else:
                    mcol = steel[2]
                cv.px(nx, by, mcol)


def build_milk_churn_cart(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)

    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    steel = pal.ramp("steel")
    straw = pal.ramp("straw")
    yellow = pal.ramp("yellow")
    orange = pal.ramp("orange")
    cream = pal.ramp("cream")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1) Ground 2-tone contact shadow (y=26..30)
    cv.contact_shadow_rounded_rect(6, 26, 43, 30, asphalt[0], pave[1])

    # 2) Far-side spoked wheel peeking behind cart bed for true 3/4 two-wheel perspective
    _draw_spoked_cart_wheel(cv, pal, 23.0, 19.8, 5.8, is_far=True)

    # 3) 3/4 Open Wooden Cart Tray (back board x=6..36, y=10..15; left 3/4 angled side board x=4..6)
    cv.hline(6, 36, 10, wood[0])
    cv.hline(6, 36, 11, cedar[4])
    cv.rect(6, 12, 35, 16, wood[2])
    # Left 3/4 angled end-board connecting back rail (6,10) to front rail (4,16)
    cv.line(4, 16, 6, 10, wood[0])
    cv.line(5, 16, 7, 11, cedar[5])

    # Golden straw bedding lining the open 3/4 cart bed
    for y in range(13, 18):
        for x in range(6, 35):
            h = det_hash(x, y, 59)
            cv.px(x, y, straw[4] if (h % 3 == 0) else (straw[5] if (h % 5 == 0) else straw[3]))

    # 4) 3 Gleaming Stainless/Tin Dairy Milk Cans + Golden Farmhouse Cheese Wheel
    _draw_stainless_milk_churn(cv, pal, 7, 2, 7, 13)
    _draw_stainless_milk_churn(cv, pal, 17, 2, 7, 13)
    _draw_stainless_milk_churn(cv, pal, 11, 4, 8, 13)

    # Smooth 3/4 Golden Cheese Wheel (x=24..33, y=10..16, zero stray top pixel!)
    for y in range(12, 17):
        for x in range(24, 34):
            if x in (24, 33) or y == 16:
                cv.px(x, y, orange[0])
            else:
                nx = (x - 28.5) / 4.5
                cv.px(x, y, yellow[4] if nx < -0.2 else (orange[4] if nx < 0.35 else orange[2]))

    def cheese_top_shader(_x: int, _y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.84:
            return orange[0] if ny < 0 else orange[3]
        return yellow[5] if (nx + ny) < 0.15 else yellow[4]

    cv.fill_ellipse(28.5, 11.6, 4.8, 1.95, cheese_top_shader)
    # Cut triangular wedge notch revealing creamy Emmental interior!
    cv.hline(29, 31, 11, cream[6])
    cv.px(31, 11, cream[5])
    cv.vline(29, 12, 14, cream[6])
    cv.vline(30, 12, 14, cream[5])
    cv.vline(31, 12, 14, yellow[3])
    cv.px(26, 11, orange[3])  # Tiny cheese dimple

    # Wisps of golden straw peeking around cargo
    cv.px(6, 15, straw[5])
    cv.px(23, 15, straw[5])
    cv.px(24, 15, yellow[5])
    cv.px(33, 15, straw[5])
    cv.px(34, 14, straw[4])

    # 5) Front Side Rail Planks, Iron Corner Straps, Twin Pull Shafts & Prop Leg
    cv.hline(35, 44, 14, wood[0])
    cv.hline(35, 44, 15, cedar[3])
    cv.hline(35, 43, 16, wood[1])

    cv.box(4, 16, 36, 23, wood[0])
    for x in range(5, 36):
        lit_s = 0 if x < 28 else -1
        cv.px(x, 16, cedar[6 + lit_s])
        cv.px(x, 17, cedar[4 + lit_s])
        cv.px(x, 18, wood[3 + max(-1, lit_s)])
        cv.px(x, 19, wood[1])
        cv.px(x, 20, cedar[5 + lit_s])
        cv.px(x, 21, wood[3 + max(-1, lit_s)])
        cv.px(x, 22, wood[2])

    for sx in (5, 20, 35):
        for y in range(16, 23):
            cv.px(sx, y, steel[5] if y in (17, 20) else steel[3])
        cv.px(sx, 16, steel[6])
        cv.px(sx, 23, steel[0])

    # Near pull shaft + 3/4 wooden cross-handle
    cv.hline(36, 45, 17, wood[0])
    cv.hline(36, 45, 18, cedar[5])
    cv.hline(36, 45, 19, wood[3])
    cv.hline(36, 45, 20, wood[0])
    cv.px(44, 15, cedar[5])
    cv.px(45, 15, cedar[6])
    cv.px(46, 15, wood[0])
    cv.px(45, 16, cedar[5])
    cv.px(46, 16, wood[0])
    cv.px(45, 17, cedar[6])
    cv.px(46, 17, wood[0])
    cv.px(46, 18, cedar[4])
    cv.px(46, 19, wood[0])

    # Vertical wooden prop stand + iron shoe
    for y in range(20, 28):
        cv.px(39, y, wood[0])
        cv.px(40, y, cedar[4] if y < 26 else steel[4])
        cv.px(41, y, wood[0])
    cv.hline(38, 42, 28, steel[2])
    cv.px(40, 28, steel[5])

    # Dark axle carriage block under center of bed before foreground wheel
    cv.rect(16, 23, 23, 26, asphalt[0])

    # 6) Foreground Spoked Wooden Wheel with Forged Steel Tire Rim
    _draw_spoked_cart_wheel(cv, pal, 19.5, 23.0, 6.8, is_far=False)

    return cv.to_image()


# ===========================================================================
# 6. fm-prop-sheep-wool-loom.png (3x2 = 48x32px)
#    Spoked wooden spinning wheel (wood/cedar), basket of fluffy white fleece
#    (white/coolwhite), and upright country timber hand-loom weaving a
#    colorful plaid blanket (red/yellow/blue).
# ===========================================================================


def _draw_spinning_wheel(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    yellow = pal.ramp("yellow")
    cream = pal.ramp("cream")
    white = pal.ramp("white")

    # Splayed turned legs + footman treadle underneath slanted 3/4 bench stock
    cv.line(9, 20, 10, 27, wood[2])
    for i in range(8):
        lx = 5 - (i // 3)
        ly = 20 + i
        cv.px(lx - 1, ly, wood[0])
        cv.px(lx, ly, cedar[4])
        cv.px(lx + 1, ly, wood[2] if i < 6 else wood[0])
    for i in range(8):
        rx = 14 + (i // 4)
        ry = 20 + i
        cv.px(rx, ry, cedar[3])
        cv.px(rx + 1, ry, wood[0])

    cv.hline(5, 13, 25, cedar[3])
    cv.hline(5, 13, 26, wood[0])
    cv.vline(12, 19, 25, wood[2])

    # Slanted 3/4 Oak Bench Stock (x=2..17, y=17..20)
    cv.hline(3, 16, 17, wood[0])
    cv.hline(3, 17, 18, cedar[6])
    cv.hline(3, 17, 19, cedar[4])
    cv.hline(3, 17, 20, wood[0])
    cv.vline(2, 18, 19, wood[0])
    cv.vline(17, 18, 19, wood[0])

    # Spoked Wooden Drive Wheel (cx=8.5, cy=11.0, r=5.6)
    sw_cx, sw_cy, sw_r = 8.5, 11.0, 5.6
    for y in range(4, 18):
        for x in range(2, 16):
            dx = x - sw_cx
            dy = y - sw_cy
            d = math.hypot(dx, dy)
            if d > sw_r + 0.35:
                continue
            if d >= sw_r - 1.25:
                if d >= sw_r - 0.32:
                    cv.px(x, y, wood[0])
                else:
                    lit = (-dx - dy) / 8.0
                    cv.px(x, y, cedar[5] if lit > 0.1 else (cedar[3] if lit > -0.25 else wood[2]))
            elif d <= 1.3:
                cv.px(x, y, yellow[4] if d < 0.7 else wood[1])
            else:
                on_hv = abs(dx) <= 0.48 or abs(dy) <= 0.48
                on_dg = abs(abs(dx) - abs(dy)) <= 0.50
                if on_hv or on_dg:
                    cv.px(x, y, cedar[4] if dy < 0 else wood[3])

    # Maiden upright + flyer spindle wound with cream yarn
    cv.vline(8, 12, 17, wood[2])
    cv.vline(9, 12, 17, cedar[4])
    cv.vline(15, 11, 17, cedar[4])
    cv.vline(16, 11, 17, wood[0])
    cv.line(11, 9, 15, 12, cream[5], only_empty=True)
    cv.line(11, 13, 15, 14, cream[4], only_empty=True)
    cv.hline(14, 17, 13, cream[6])
    cv.hline(14, 17, 14, white[6])
    cv.px(18, 13, cedar[4])


def _draw_upright_plaid_loom(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    dwood = pal.ramp("darkwood")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    red = pal.ramp("red")
    yellow = pal.ramp("yellow")
    blue = pal.ramp("blue")
    foliage = pal.ramp("foliage")

    # Rear 3/4 Timber Uprights + Dark Lower Rear Stretcher (backing ivory tassel fringe!)
    for y in range(2, 28):
        cv.px(26, y, wood[2])
        cv.px(27, y, wood[1])
        cv.px(42, y, wood[3])
        cv.px(43, y, wood[0])
    cv.rect(25, 24, 41, 27, dwood[1])  # Shaded rear stretcher & floor shadow behind fringe
    cv.line(24, 4, 26, 2, cedar[4])
    cv.line(41, 4, 43, 2, cedar[4])
    cv.line(24, 27, 26, 25, wood[2])
    cv.line(41, 27, 43, 25, cedar[3])

    # Overhead 3/4 Timber Castle Crown Beam (x=23..43, y=2..5)
    cv.hline(25, 43, 2, wood[0])
    cv.hline(24, 42, 3, cedar[6])
    cv.hline(23, 41, 4, cedar[4])
    cv.hline(23, 41, 5, wood[0])

    # Upper Warp Beam Roller + Ivory Warp Threads (y=6..11)
    cv.hline(25, 40, 6, cream[6])
    cv.hline(25, 40, 7, cream[4])
    for y in range(8, 12):
        for x in range(26, 40):
            cv.px(x, y, cream[6] if (x % 2 == 0) else cream[2])

    # Wooden Heddle / Beater Reed Bar + Boat Shuttle with Red Yarn Pirn (y=11..13)
    cv.hline(24, 41, 11, cedar[5])
    cv.hline(24, 41, 12, wood[2])
    cv.hline(31, 36, 12, cedar[6])
    cv.px(33, 12, red[4])
    cv.px(34, 12, yellow[5])
    cv.hline(32, 35, 13, wood[1])

    # Vibrant Country Plaid / Tartan Blanket (x=26..39, y=13..24)
    def plaid_color(px_x: int, px_y: int) -> RGBA:
        wx = (px_x - 26) % 14
        w_hue = "Y" if wx in (4, 9) else ("B" if 5 <= wx <= 8 else "R")
        f_hue = "Y" if px_y in (16, 20) else ("B" if 17 <= px_y <= 19 else "R")
        boost = 1 if px_y == 21 else (-1 if px_y in (23, 24) else 0)
        twill = (px_x + px_y) % 2 == 0

        if w_hue == "Y" and f_hue == "Y":
            return white[6] if boost > 0 else yellow[5]
        if w_hue == "Y" or f_hue == "Y":
            other = f_hue if w_hue == "Y" else w_hue
            if other == "R":
                return yellow[min(5, 4 + boost)] if twill else red[min(5, 4 + boost)]
            return yellow[min(5, 4 + boost)] if twill else foliage[max(2, 4 + boost)]
        if w_hue == "R" and f_hue == "R":
            return red[min(5, max(2, (4 if twill else 3) + boost))]
        if w_hue == "B" and f_hue == "B":
            return blue[min(5, max(2, (4 if twill else 3) + boost))]
        return red[max(1, 2 + boost)] if twill else blue[max(1, 2 + boost)]

    for y in range(13, 25):
        for x in range(26, 40):
            cv.px(x, y, plaid_color(x, y))

    # Front cloth roller ends + crisp ivory tassel fringe (y=21..26)
    cv.px(25, 21, cedar[5])
    cv.px(40, 21, cedar[5])
    cv.px(25, 22, wood[2])
    cv.px(40, 22, wood[2])
    for x in range(26, 40):
        cv.px(x, 25, cream[6] if (x % 2 == 0) else dwood[0])
        if x % 2 == 0:
            cv.px(x, 26, cream[5])

    # Foot treadle pedals at loom base (x=29..36, y=27..28)
    for tx in (29, 32, 35):
        cv.px(tx, 27, cedar[4])
        cv.px(tx + 1, 27, cedar[3])
        cv.px(tx, 28, wood[0])
        cv.px(tx + 1, 28, wood[0])

    # Front Heavy Timber Uprights (x=23..25 and x=40..42, y=4..28)
    for y in range(4, 29):
        cv.px(23, y, wood[0])
        cv.px(24, y, cedar[5] if y < 24 else cedar[4])
        cv.px(25, y, wood[3] if y not in (11, 21) else cedar[5])
        cv.px(40, y, cedar[5] if y < 24 else cedar[4])
        cv.px(41, y, wood[3])
        cv.px(42, y, wood[0])
    cv.hline(23, 25, 28, wood[0])
    cv.hline(40, 42, 28, wood[0])

    # Side Peg Rack with 3 Colorful Yarn Spools on right upright (x=43..46, y=10..21)
    for sy, sramp in ((10, red), (14, yellow), (18, blue)):
        cv.hline(43, 45, sy, cedar[4])
        cv.px(43, sy + 1, sramp[5])
        cv.px(44, sy + 1, sramp[4])
        cv.px(45, sy + 1, sramp[2])
        cv.px(46, sy + 1, sramp[0])
        cv.px(43, sy + 2, sramp[4])
        cv.px(44, sy + 2, sramp[3])
        cv.px(45, sy + 2, sramp[1])
        cv.hline(43, 45, sy + 3, wood[2])


def _draw_fleece_basket(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    straw = pal.ramp("straw")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")

    # Billowing Cloud-Soft White Sheep Fleece Mound (x=12..22, y=16..22)
    fleece_lobes = [
        (14.8, 19.2, 3.1, 2.4),
        (18.8, 19.4, 3.1, 2.4),
        (16.8, 17.6, 2.8, 2.2),
        (13.8, 21.0, 2.5, 1.9),
        (19.8, 21.0, 2.5, 1.9),
    ]
    # Soft blue-grey wool contour (lighter coolwhite[1] on upper crest, coolwhite[0] on sides)
    for fcx, fcy, frx, fry in fleece_lobes:
        cv.fill_ellipse(
            fcx,
            fcy,
            frx + 0.65,
            fry + 0.65,
            lambda _x, y, *_: cwhite[1] if y <= 18 else cwhite[0],
        )

    for fcx, fcy, frx, fry in fleece_lobes:
        def fleece_shader(_x: int, _y: int, nx: float, ny: float) -> RGBA:
            lit = -0.55 * nx - 0.65 * ny
            if lit > 0.18:
                return white[6]
            if lit > -0.10:
                return white[5]
            if lit > -0.35:
                return cwhite[4]
            return cwhite[2]

        cv.fill_ellipse(fcx, fcy, frx, fry, fleece_shader)

    # Delicate lock dimples inside fleece + spun yarn rising to flyer bobbin
    cv.px(16, 19, cwhite[3])
    cv.px(18, 20, cwhite[3])
    cv.px(15, 17, white[6])
    cv.px(17, 17, white[6])
    cv.line(16, 16, 16, 14, white[5], only_empty=True)

    # Woven Wicker Basket (x=11..23, y=22..29)
    cv.hline(11, 23, 22, wood[0])
    for x in range(11, 24):
        cv.px(x, 23, wood[0] if x in (11, 23) else (straw[5] if x % 2 == 0 else cedar[4]))
    for y in range(24, 29):
        xl = 12 if y < 27 else 13
        xr = 22 if y < 27 else 21
        cv.px(xl - 1, y, wood[0])
        cv.px(xr + 1, y, wood[0])
        for x in range(xl, xr + 1):
            checker = (x + y) % 2 == 0
            if x > 19:
                cv.px(x, y, cedar[3] if checker else wood[2])
            else:
                cv.px(x, y, straw[4] if checker else cedar[3])
    cv.hline(13, 21, 29, wood[0])


def build_sheep_wool_loom(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Unified 2-tone ground contact shadow across y=27..30 (zero stray y=31 pixel!)
    cv.contact_shadow_rounded_rect(2, 27, 46, 30, asphalt[0], pave[1])

    _draw_spinning_wheel(cv, pal)
    _draw_upright_plaid_loom(cv, pal)
    _draw_fleece_basket(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, CLI Runner & Strict Palette/Alpha Verification
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("fm-prop-stone-roof-well.png", (48, 48), build_stone_roof_well),
    ("fm-prop-water-windmill-trough.png", (48, 64), build_water_windmill_trough),
    ("fm-prop-produce-stand.png", (64, 48), build_produce_stand),
    ("fm-prop-firewood-shed.png", (48, 32), build_firewood_shed),
    ("fm-prop-milk-churn-cart.png", (48, 32), build_milk_churn_cart),
    ("fm-prop-sheep-wool-loom.png", (48, 32), build_sheep_wool_loom),
]


def generate_all(out_dir: Path, palette_path: Path = PALETTE_PATH) -> int:
    """Render all 6 G07 Gold Standard sprites and verify locked-palette & alpha compliance."""
    out_dir.mkdir(parents=True, exist_ok=True)
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    failed = 0
    for filename, expected_size, builder in SPRITE_BUILDERS:
        img = builder(pal)
        if img.size != expected_size:
            raise ValueError(f"{filename}: expected {expected_size}, got {img.size}")
        out_path = out_dir / filename
        img.save(out_path, format="PNG")

        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else "FAIL"
        if not rep.ok:
            failed += 1
        err_s = f" | {'; '.join(rep.errors)}" if rep.errors else ""
        print(
            f"[{status}] {filename:36s} {rep.width:3d}x{rep.height:<3d} "
            f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} adj={rep.adj_oklab_dl:4.2f} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"sha={rep.pixel_sha256[:12]}{err_s}"
        )

    print(f"G07 Summary: {len(SPRITE_BUILDERS) - failed}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate G07 Gold Standard farmyard sprites (6 PNGs)")
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Target staging directory for the 6 generated 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=PALETTE_PATH,
        help="Locked JSON palette path",
    )
    args = parser.parse_args(argv)
    return generate_all(args.out, args.palette)


if __name__ == "__main__":
    raise SystemExit(main())
