#!/usr/bin/env python3
"""F37 — Authentic object-gen-v2 Gold Standard Snow-North Outdoor Village & Fjord Harbor Props A.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `snow-north`:
  1. sn-f18-prop-frozen-stone-well.png       (3x3 = 48x48px, type: "prop")
     Snow-Capped Fjord Granite Well with dark-spruce gable roof, icicles,
     forged cast-iron winch crank & iced oak bucket over glacial borehole.
  2. sn-f18-prop-stockfish-drying-rack.png   (4x3 = 64x48px, type: "prop")
     Nordic Hjell Spruce Timber A-Frame Rack hung with two tiered rows of
     frost-cured silver codfish & snow-dusted salted-herring barrels.
  3. sn-f18-prop-iron-fire-beacon.png        (3x3 = 48x48px, type: "prop")
     Heavy Cast-Iron Basket Signal Brazier blazing orange-gold fire over a
     melted snow-ringed granite plinth + stacked pitch-pine logs & poker.
  4. sn-f18-prop-fur-market-stall.png        (4x3 = 64x48px, type: "prop")
     Snow-Capped Crimson-and-Cream Awning Nordic Market Stall displaying
     white wolf/bear pelts, horned iron helmets & glowing amber mead jugs.
  5. sn-f18-prop-ice-fishing-hole-hut.png    (3x3 = 48x48px, type: "prop")
     Cut Circular Ice-Fishing Hole in glacial ice with wooden windbreak
     screen, jigging fishing rod, warm storm lantern & bucket of silver char.
  6. sn-f18-prop-splitting-stump-woodpile.png (4x2 = 64x32px, type: "prop")
     Snow-Topped Stacked Birch/Spruce Firewood Cord + Gnarled Chopping Block
     Stump with embedded bearded Viking steel axe & scattered split quarters.

Strict Art & Engineering Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/snow-north.json`
    (pv=0, av=0, #000000=0).
  - Crisp pure Arctic snow white (`white` & `coolwhite` ramps — ZERO yellow cast!).
  - Zero text/letters/runes anywhere.
  - Material-colored [0] ramp contours (`darkwood[0]`, `wood[0]`, `stone[0]`,
    `kuro[0]`, `steel[0]`, `coolwhite[0]`, `red[0]`, `cha[0]`).
  - Generous 3/4 top planes (30-45% top visibility) + grounded 2-tone shadows.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "snow-north" / "ogv2-f180" / "pieces"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Binary-Alpha 3/4 Nordic Pixel Canvas
# ===========================================================================


class PaletteBank:
    """Typed ramp lookup around snow-north.json returning exact opaque RGBA colors."""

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
    """Integer-grid RGBA pixel canvas with crisp binary-alpha 3/4 Arctic helpers."""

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

    def px(self, x: int, y: int, color: RGBA | None, *, only_empty: bool = False) -> None:
        if color is None or not self.in_bounds(x, y):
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

    def frame(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        self.hline(x0, x1, y0, color)
        self.hline(x0, x1, y1, color)
        self.vline(x0, y0, y1, color)
        self.vline(x1, y0, y1, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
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
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        inv_rx = 1.0 / max(0.5, rx)
        inv_ry = 1.0 / max(0.5, ry)
        for y in range(y0, y1 + 1):
            ny = (y - cy) * inv_ry
            for x in range(x0, x1 + 1):
                nx = (x - cx) * inv_rx
                if nx * nx + ny * ny <= 1.0:
                    col = shader(x, y, nx, ny)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

    def fill_polygon(
        self,
        pts: list[tuple[float, float]],
        shader: Callable[[int, int], RGBA | None],
        *,
        only_empty: bool = False,
    ) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    col = shader(x, y)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

    def stroke_polygon(self, pts: list[tuple[int, int]], color: RGBA) -> None:
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            self.line(x0, y0, x1, y1, color)

    def contact_shadow_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        core: RGBA,
        fringe: RGBA,
    ) -> None:
        def _sh(_x: int, _y: int, nx: float, ny: float) -> RGBA:
            return core if (nx * nx + ny * ny) < 0.56 else fringe

        self.fill_ellipse(cx, cy, rx, ry, _sh, only_empty=True)

    def snow_pillow(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        white: list[RGBA],
        cwhite: list[RGBA],
        *,
        outline_bottom: bool = True,
    ) -> None:
        """Pure Arctic snow drift cushion (white/coolwhite only, ZERO yellow cast)."""

        def _sh(_x: int, _y: int, nx: float, ny: float) -> RGBA:
            d = math.hypot(nx, ny)
            if outline_bottom and d > 0.84 and ny > 0.15:
                return cwhite[0]
            if d > 0.86:
                return cwhite[2] if (nx + ny < 0) else cwhite[1]
            lit = -0.65 * nx - 0.75 * ny
            if lit > 0.30:
                return white[6]
            if lit > -0.05:
                return white[5]
            if lit > -0.38:
                return cwhite[4]
            return cwhite[3]

        self.fill_ellipse(cx, cy, rx, ry, _sh)

    def icicle(self, x: int, y_top: int, length: int, glass: list[RGBA], white: list[RGBA]) -> None:
        """Sparkling blue-white eave icicle with top glint and crisp tip."""
        for dy in range(length):
            y = y_top + dy
            if dy == 0:
                self.px(x, y, white[6])
                if length >= 4:
                    self.px(x + 1, y, glass[4])
            elif dy == length - 1:
                self.px(x, y, glass[5])
            elif dy % 2 == 1:
                self.px(x, y, glass[6])
            else:
                self.px(x, y, white[5])

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# 1. sn-f18-prop-frozen-stone-well.png (3x3 tiles = 48x48px, type: "prop")
#    Snow-Capped Fjord Granite Well with dark-spruce gable roof, icicles,
#    iron winch crank & iced oak bucket.
# ===========================================================================


def _draw_well_apron_and_granite_curb(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    stone = pal.ramp("stone")
    pave = pal.ramp("pavement")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    glass = pal.ramp("glass")
    blue = pal.ramp("blue")

    # Grounded 2-tone contact shadow + snow-dusted circular flagstone apron (y=34..46)
    cv.contact_shadow_ellipse(24.5, 40.5, 19.5, 5.8, asph[0], asph[1])

    def _apron_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.88:
            return stone[0] if ny > 0 else cwhite[1]
        # Staggered radial granite flagstones with frost seams
        joint = ((x + (y // 2) * 3) % 6 == 0) or (y in (38, 42) and (x % 5 != 0))
        if joint:
            return pave[2] if ny < 0.2 else stone[1]
        if nx + ny < -0.25:
            return stone[5]
        if nx < 0.30:
            return stone[4] if y < 41 else stone[3]
        return pave[3] if y < 41 else pave[2]

    cv.fill_ellipse(23.5, 39.5, 18.2, 5.8, _apron_shader)

    # Pure white snowdrifts banked against the left and right base of the well curb
    cv.snow_pillow(9.5, 39.0, 4.8, 2.5, white, cwhite)
    cv.snow_pillow(37.5, 40.2, 4.5, 2.3, white, cwhite)

    # Cylindrical Fjord Granite Well Wall (x=9..38, y=28..41)
    for y in range(28, 42):
        # Bottom elliptical curvature following the 3/4 base
        dy_bot = y - 36.8
        half_w = 14.5
        if dy_bot > 0:
            ratio = min(1.0, dy_bot / 4.8)
            half_w = 14.5 * math.sqrt(max(0.0, 1.0 - 0.55 * ratio * ratio))
        x0 = int(round(23.5 - half_w))
        x1 = int(round(23.5 + half_w))
        course = (y - 28) // 3
        is_mortar_h = ((y - 28) % 3 == 0) and y > 28
        stagger = (course % 2) * 4

        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 41:
                cv.px(x, y, stone[0])
                continue
            nx = (x - 23.5) / 14.5
            is_mortar_v = ((x + stagger) % 7 == 0)
            # Frost & snow creeping up the bottom course
            if y >= 39 and ((x * 3 + y) % 4 != 0):
                cv.px(x, y, white[5] if nx < 0 else cwhite[3])
                continue
            if is_mortar_h or is_mortar_v:
                cv.px(x, y, stone[1] if nx < 0.35 else stone[0])
                continue
            # Sunlit top-left to cool fjord shadow right
            block_var = ((x + stagger) // 7 + course) % 2
            if nx < -0.45:
                cv.px(x, y, stone[5] if block_var == 0 else stone[4])
            elif nx < 0.15:
                cv.px(x, y, stone[4] if block_var == 0 else stone[3])
            elif nx < 0.60:
                cv.px(x, y, stone[2] if block_var == 0 else pave[2])
            else:
                cv.px(x, y, stone[1])

    # 3/4 Elliptical Granite Coping Ring & Deep Glacial Borehole (cy=28.2, rx=15.0, ry=5.2)
    def _well_top_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.89:
            return stone[0]
        # Coping stone ring (0.58..0.89)
        if d >= 0.57:
            if (int(math.atan2(ny, nx) * 5.0) % 2 == 0) and d > 0.82:
                return stone[2]
            if ny < -0.15 or nx < -0.25:
                return stone[6] if d < 0.76 else stone[5]
            return stone[4] if nx < 0.4 else stone[3]
        # Jagged translucent glacial shelf ice clinging inside the borehole rim (0.38..0.57)
        ice_jag = 0.38 + 0.07 * ((x * 5 + y * 3) % 3)
        if d >= ice_jag:
            if ny < 0:
                return glass[4] if d > 0.48 else glass[5]
            return white[6] if d < 0.46 else glass[6]
        # Deep dark Arctic borehole water with cold specular ripple
        if y == 28 and 21 <= x <= 25:
            return glass[4]
        return blue[0] if ny < 0 else glass[1]

    cv.fill_ellipse(23.5, 28.2, 15.0, 5.2, _well_top_shader)

    # Plump pure-white snow pillows resting atop the left & front-right well coping rim
    cv.snow_pillow(13.0, 28.5, 4.6, 2.1, white, cwhite, outline_bottom=True)
    cv.snow_pillow(33.2, 29.2, 4.2, 1.9, white, cwhite, outline_bottom=True)
    cv.hline(17, 23, 32, white[6])
    cv.hline(18, 24, 33, cwhite[4])


def _draw_well_posts_winch_and_bucket(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cha = pal.ramp("cha")
    straw = pal.ramp("straw")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    glass = pal.ramp("glass")

    # Left & Right Heavy Dark-Spruce Timber Uprights (y=13..29)
    for px0 in (10, 34):
        cv.rect(px0, 13, px0 + 3, 29, dwood[2])
        cv.vline(px0, 13, 29, dwood[0])
        cv.vline(px0 + 1, 13, 28, wood[4])
        cv.vline(px0 + 2, 13, 28, wood[2])
        cv.vline(px0 + 3, 13, 29, dwood[0])
        # Forged iron post collar & bolt at base where post meets granite curb
        cv.rect(px0, 26, px0 + 3, 28, kuro[2])
        cv.hline(px0, px0 + 3, 26, steel[4])
        cv.px(px0 + 1, 27, steel[6])

    # Carved diagonal spruce knee braces under roof eaves
    cv.line(13, 18, 16, 14, wood[3])
    cv.line(13, 19, 17, 14, dwood[0])
    cv.line(34, 18, 31, 14, wood[2])
    cv.line(34, 19, 30, 14, dwood[0])

    # Horizontal Oak Winch Axle & Coiled Frosty Hemp Rope Drum (x=13..34, y=20..23)
    cv.hline(13, 34, 20, dwood[0])
    cv.hline(13, 34, 21, wood[5])
    cv.hline(13, 34, 22, wood[3])
    cv.hline(13, 34, 23, dwood[0])
    # Rope coil wound tightly in center of drum (x=19..28, y=19..23)
    for rx in range(19, 29):
        top_c = white[5] if rx in (20, 23, 26) else straw[5]
        mid_c = straw[4] if rx % 2 == 0 else cha[4]
        cv.px(rx, 19, dwood[0])
        cv.px(rx, 20, top_c)
        cv.px(rx, 21, mid_c)
        cv.px(rx, 22, straw[2])
        cv.px(rx, 23, cha[0])

    # Forged Cast-Iron S-Curve Winch Crank & Wooden Grip on Right Post (x=38..43, y=18..26)
    cv.rect(37, 20, 39, 23, kuro[3])
    cv.px(38, 21, steel[5])
    cv.vline(39, 18, 25, kuro[1])
    cv.vline(40, 18, 25, steel[4])
    cv.hline(40, 43, 24, cha[5])
    cv.hline(40, 43, 25, cha[2])
    cv.px(43, 24, cedar[6])

    # Vertical Rope & Iced Hooped Oak Bucket suspended over borehole (x=20..27, y=23..31)
    cv.vline(23, 23, 25, straw[5])
    cv.vline(24, 23, 25, cha[1])
    # Iron bail handle
    cv.line(21, 26, 23, 24, steel[4])
    cv.line(26, 26, 24, 24, kuro[2])
    # Iced Oak Bucket body (x=20..27, y=26..31)
    for by in range(26, 32):
        for bx in range(20, 28):
            if bx in (20, 27) or by == 31:
                cv.px(bx, by, dwood[0])
            elif by in (27, 30):
                cv.px(bx, by, steel[5] if bx < 24 else kuro[3])
            else:
                cv.px(bx, by, cha[5] if bx < 23 else (cha[3] if bx < 25 else wood[2]))
    # Overflowing pure-white snow/ice cap + tiny icicle dripping from bucket lip
    cv.hline(20, 27, 25, white[6])
    cv.hline(21, 26, 26, glass[6])
    cv.px(22, 27, white[6])
    cv.px(22, 28, glass[5])
    cv.px(25, 32, glass[6])


def _draw_well_spruce_gable_roof_and_icicles(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    glass = pal.ramp("glass")

    # Dark under-roof truss & recessed shadow cavity beneath front gable (x=9..38, y=9..15)
    under_pts = [(23, 5), (41, 14), (37, 15), (10, 15), (6, 14)]
    cv.fill_polygon(under_pts, lambda x, y: dwood[0] if y < 12 else dwood[1])

    # Carved Nordic Spruce Gable Bargeboards & Central Kingpost Truss (visible under snow eaves)
    cv.vline(23, 6, 14, wood[3])
    cv.vline(24, 6, 14, dwood[1])
    cv.hline(12, 35, 13, wood[2])
    cv.hline(12, 35, 14, dwood[0])

    # Generous 3/4 Pitched Roof Top Plane blanketed in thick Arctic snow (x=4..43, y=2..15)
    # Left sunlit slope (x=4..23) & Right cool-shaded slope (x=24..43)
    left_roof = [(23, 2), (17, 2), (4, 11), (5, 15), (23, 7)]
    right_roof = [(24, 2), (30, 2), (43, 11), (42, 15), (24, 7)]

    def _left_snow_roof(x: int, y: int) -> RGBA:
        # Exposed dark tarred spruce shingle edge along bottom eave
        eave_y = 14 - int((x - 5) * 7 / 18.0)
        if y >= eave_y:
            return dwood[0] if y > eave_y else wood[3]
        if y == eave_y - 1:
            return cwhite[3]
        if x + y < 22:
            return white[6]
        return white[5] if (x + y) % 5 != 0 else cwhite[4]

    def _right_snow_roof(x: int, y: int) -> RGBA:
        eave_y = 7 + int((x - 24) * 7 / 18.0)
        if y >= eave_y:
            return dwood[0] if y > eave_y else dwood[2]
        if y == eave_y - 1:
            return cwhite[2]
        if y <= 5:
            return white[5]
        return cwhite[4] if x < 35 else cwhite[3]

    cv.fill_polygon(left_roof, _left_snow_roof)
    cv.fill_polygon(right_roof, _right_snow_roof)

    # Thick overhanging snow cornice along top ridge & gable brow + carved spruce ridge finial
    cv.hline(17, 30, 2, white[6])
    cv.hline(16, 31, 3, white[5])
    cv.line(16, 3, 4, 11, white[6])
    cv.line(31, 3, 43, 11, cwhite[4])
    # Nordic carved dragon-scroll finial piercing through ridge snow at (23..24, 0..4)
    cv.vline(23, 1, 4, cedar[5])
    cv.vline(24, 1, 4, dwood[1])
    cv.px(22, 1, cedar[6])
    cv.px(25, 2, dwood[0])
    cv.px(23, 0, white[6])

    # Sparkling blue-white icicles hanging along both front gable eaves & horizontal tie-beam
    for ix, iy, ilen in [
        (6, 14, 5),
        (9, 13, 4),
        (13, 11, 4),
        (17, 9, 3),
        (30, 9, 3),
        (34, 11, 4),
        (38, 13, 5),
        (41, 14, 6),
    ]:
        cv.icicle(ix, iy, ilen, glass, white)


def build_frozen_stone_well(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_well_apron_and_granite_curb(cv, pal)
    _draw_well_posts_winch_and_bucket(cv, pal)
    _draw_well_spruce_gable_roof_and_icicles(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. sn-f18-prop-stockfish-drying-rack.png (4x3 tiles = 64x48px, type: "prop")
#    Nordic Hjell Spruce Timber A-Frame Rack hung with rows of frost-cured
#    silver codfish & snow-dusted barrels.
# ===========================================================================


def _draw_codfish(
    cv: PixelCanvas,
    cx: int,
    y_pole: int,
    length: int,
    pal: PaletteBank,
    *,
    is_back_row: bool = False,
) -> None:
    """Draw a paired split frost-cured Nordic stockfish (Tørrfisk) hung by tail twine."""
    steel = pal.ramp("steel")
    ibushi = pal.ramp("ibushi")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    straw = pal.ramp("straw")
    aka = pal.ramp("aka")
    kuro = pal.ramp("kuro")

    # Hemp twine loop over horizontal drying pole
    cv.px(cx, y_pole, straw[5] if not is_back_row else straw[3])
    cv.px(cx, y_pole + 1, straw[4] if not is_back_row else straw[2])

    # V-splayed cured tail fin at top (y_pole+2 .. y_pole+4)
    tail_col = steel[4] if not is_back_row else ibushi[3]
    tail_hi = white[5] if not is_back_row else steel[4]
    cv.px(cx - 1, y_pole + 2, tail_hi)
    cv.px(cx + 1, y_pole + 2, tail_col)
    cv.hline(cx - 1, cx + 1, y_pole + 3, tail_col)
    cv.px(cx, y_pole + 4, steel[2] if is_back_row else steel[5])

    # Split triangular/fusiform cod body hanging vertically (headless cured stockfish)
    body_y0 = y_pole + 5
    body_y1 = y_pole + length
    for y in range(body_y0, body_y1 + 1):
        t = (y - body_y0) / max(1.0, float(body_y1 - body_y0))
        # Widens toward mid-shoulder then clean collar cut at bottom
        hw = 2 if (0.18 <= t <= 0.85) else 1
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if dx == -hw:
                col = kuro[1] if is_back_row else (cwhite[5] if y % 3 != 0 else steel[5])
            elif dx == hw:
                col = kuro[0] if is_back_row else steel[1]
            elif dx == 0 and 0.30 <= t <= 0.78 and not is_back_row:
                # Split cured salmon-ochre inner spine groove visible on front fish
                col = aka[4] if y % 2 == 0 else aka[2]
            else:
                if is_back_row:
                    col = ibushi[3] if dx < 0 else ibushi[2]
                else:
                    col = white[5] if (dx < 0 and y % 4 == 0) else (steel[5] if dx <= 0 else steel[3])
            cv.px(x, y, col)

    # Frost-rimmed collar cut & lateral fin barb on front-row cod
    if not is_back_row:
        cv.px(cx - 3, body_y0 + int((body_y1 - body_y0) * 0.45), steel[4])
        cv.hline(cx - 1, cx + 1, body_y1, cwhite[4])
        cv.px(cx, body_y1 + 1, kuro[1])


def _draw_hjell_aframe_and_stockfish(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    glass = pal.ramp("glass")

    # Grounded 2-tone contact shadows under A-frame rack & harbor barrels
    cv.contact_shadow_ellipse(27.5, 40.5, 23.5, 5.2, asph[0], asph[1])
    cv.contact_shadow_ellipse(51.5, 42.0, 10.5, 4.2, asph[0], asph[1])

    # Trampled snow pads around rear & front A-frame leg footings
    for sx, sy in [(12, 37), (46, 37), (6, 42), (41, 42)]:
        cv.snow_pillow(sx, sy, 3.8, 1.8, white, cwhite)

    # Rear A-Frame Legs & Rear Horizontal Drying Pole (receded north for 3/4 top depth)
    # Left rear leg: (10, 6) -> (14, 37); Right rear leg: (45, 6) -> (48, 36)
    for step in range(32):
        yl = 6 + step
        xl_l = 10 + (step // 8)
        xl_r = 45 + (step // 10)
        cv.hline(xl_l, xl_l + 2, yl, dwood[2])
        cv.px(xl_l, yl, dwood[0])
        cv.hline(xl_r, xl_r + 2, yl, dwood[2])
        cv.px(xl_r + 2, yl, dwood[0])

    # Rear Horizontal Drying Pole (x=8..50, y=5..7) + pure snow ridge
    cv.hline(8, 50, 6, wood[3])
    cv.hline(8, 50, 7, dwood[0])
    cv.hline(9, 49, 4, white[6])
    cv.hline(8, 50, 5, cwhite[4])

    # Back-Row Stockfish hanging from rear pole (x=15..42, y=7..28)
    for bx, blen in [(15, 17), (20, 19), (25, 18), (30, 20), (35, 18), (40, 17)]:
        _draw_codfish(cv, bx, 7, blen, pal, is_back_row=True)

    # Middle Slatted Cross-Pole in 3/4 Top Plane (x=7..48, y=8..10) + snow cap
    cv.hline(7, 48, 9, wood[4])
    cv.hline(7, 48, 10, dwood[1])
    cv.hline(8, 47, 8, white[5])

    # Front-Row Stockfish hanging from front drying beam (7 crisp detailed codfish!)
    front_cod = [(12, 21), (17, 23), (22, 20), (27, 24), (32, 22), (37, 23), (42, 19)]
    for fx, flen in front_cod:
        _draw_codfish(cv, fx, 12, flen, pal, is_back_row=False)

    # Front Horizontal Spruce Drying Beam (x=4..47, y=11..14) + thick sculpted snow cap + icicles
    cv.hline(4, 47, 12, cedar[4])
    cv.hline(4, 47, 13, wood[2])
    cv.hline(4, 47, 14, dwood[0])
    for x in range(5, 47):
        snow_top = 9 if (x % 7 in (1, 2, 3)) else 10
        cv.vline(x, snow_top, 11, white[6] if snow_top == 9 else white[5])
        cv.px(x, 11, cwhite[4] if x % 3 != 0 else white[5])
    cv.icicle(14, 14, 4, glass, white)
    cv.icicle(29, 14, 5, glass, white)
    cv.icicle(44, 14, 4, glass, white)

    # Front A-Frame Slanted Spruce Legs & Cross-Gussets (drawn in front of fish rows!)
    # Left front A-leg: apex (10, 5) -> front foot (5, 42) and back-strut (10, 5) -> (14, 37)
    for y in range(6, 43):
        t = (y - 6) / 36.0
        lx = int(round(10.0 - t * 5.0))
        rx = int(round(43.0 - t * 2.0))
        # Left front leg (3px thick with sunlit left bevel & darkwood[0] contour)
        cv.px(lx - 1, y, dwood[0])
        cv.px(lx, y, cedar[4] if y < 32 else wood[4])
        cv.px(lx + 1, y, wood[2])
        cv.px(lx + 2, y, dwood[0])
        # Right front leg (at x~41..43, framing the cod rows cleanly)
        cv.px(rx - 1, y, dwood[0])
        cv.px(rx, y, cedar[3] if y < 30 else wood[3])
        cv.px(rx + 1, y, wood[1])
        cv.px(rx + 2, y, dwood[0])

    # Side A-frame cross-bars & iron bolt gussets at Left (x=7..13, y=22..24) & Right (x=42..47, y=21..23)
    cv.hline(8, 13, 22, cedar[4])
    cv.hline(8, 13, 23, dwood[0])
    cv.hline(42, 47, 21, wood[4])
    cv.hline(42, 47, 22, dwood[0])
    # Top 3/4 gable tie rafters connecting front pole (y=11) to rear pole (y=5)
    cv.line(9, 11, 11, 5, cedar[5])
    cv.line(10, 11, 12, 5, dwood[0])
    cv.line(43, 11, 46, 5, cedar[4])
    cv.line(44, 11, 47, 5, dwood[0])
    # Forged iron bolt plates at A-frame apices
    for ax in (9, 43):
        cv.rect(ax, 11, ax + 2, 13, kuro[2])
        cv.px(ax + 1, 12, steel[6])


def _draw_harbor_herring_barrel_and_ice_crate(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cha = pal.ramp("cha")
    cedar = pal.ramp("cedar")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    glass = pal.ramp("glass")

    # Upright Snow-Dusted Salted-Herring Oak Barrel on right (x=48..60, y=24..43)
    for y in range(26, 44):
        bulge = 1 if 30 <= y <= 39 else 0
        x0, x1 = 49 - bulge, 59 + bulge
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 43:
                cv.px(x, y, dwood[0])
            elif y in (29, 34, 40):
                # Riveted forged iron hoops
                cv.px(x, y, steel[5] if x < 53 else (steel[3] if x < 57 else kuro[2]))
            elif (x - 49) % 3 == 0:
                cv.px(x, y, wood[1])
            else:
                cv.px(x, y, cha[5] if x < 53 else (cha[4] if x < 56 else wood[2]))

    # Plump 3/4 Pure-White Snow Cap atop upright barrel (cx=54, cy=26, rx=5.8, ry=2.6)
    cv.snow_pillow(54.0, 26.0, 5.8, 2.6, white, cwhite)

    # Foreground Low Wooden Fish Crate packed with crushed glacial ice & 2 silver cod (x=37..52, y=34..45)
    # 3/4 crate top rim & crushed ice bed (y=34..39)
    cv.rect(37, 35, 51, 44, dwood[0])
    cv.rect(38, 35, 50, 38, glass[5])
    for ix in range(38, 51):
        for iy in range(35, 39):
            if (ix + iy) % 2 == 0:
                cv.px(ix, iy, white[6] if iy < 37 else cwhite[4])
            elif (ix * 3 + iy) % 5 == 0:
                cv.px(ix, iy, glass[6])
    # Two fresh silver cod heads/bodies nestled diagonally on the crushed ice
    cv.line(40, 37, 45, 35, steel[6])
    cv.line(40, 38, 45, 36, steel[3])
    cv.px(40, 37, white[6])
    cv.line(44, 38, 49, 36, steel[5])
    cv.line(44, 39, 49, 37, kuro[2])
    # Crate front slatted oak planks & iron corner brackets (y=39..44)
    for y in range(39, 44):
        for x in range(38, 51):
            if y == 41:
                cv.px(x, y, wood[1])
            elif x in (38, 50):
                cv.px(x, y, kuro[3] if y % 2 == 0 else steel[4])
            else:
                cv.px(x, y, cedar[4] if x < 45 else wood[3])
    # Snow drift tucked against right base of barrel & crate
    cv.snow_pillow(58.0, 43.2, 3.2, 1.5, white, cwhite)


def build_stockfish_drying_rack(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_hjell_aframe_and_stockfish(cv, pal)
    _draw_harbor_herring_barrel_and_ice_crate(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. sn-f18-prop-iron-fire-beacon.png (3x3 tiles = 48x48px, type: "prop")
#    Heavy Cast-Iron Basket Signal Brazier blazing orange-gold fire over
#    melted snow-ringed granite plinth + stacked logs.
# ===========================================================================


def _draw_melted_snow_ring_and_granite_plinth(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    pave = pal.ramp("pavement")
    stone = pal.ramp("stone")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")

    # Outer snow-melt ring & thawed wet slate circle (cx=22.0, cy=39.2, rx=19.8, ry=6.8)
    def _melt_ring_shader(x: int, y: int, nx: float, ny: float) -> RGBA | None:
        d = math.hypot(nx, ny)
        # Jagged outer snowbank edge where beacon heat melts back the snow
        jag = 0.05 * (((x * 7 + y * 5) % 3) - 1)
        if d > 0.94 + jag:
            return None
        if d > 0.75 + jag:
            # Pure white snow rim curving around the thawed dark circle
            if d > 0.88 + jag and ny > 0.2:
                return cwhite[1]
            return white[6] if (nx + ny < -0.15) else (white[5] if ny < 0.3 else cwhite[4])
        if d > 0.64:
            # Wet slush & dark thawed mud/slate transition ring
            return pave[2] if (x + y) % 2 == 0 else asph[1]
        # Dark wet cobble ground directly beneath brazier heat
        return asph[0] if d < 0.42 else asph[1]

    cv.fill_ellipse(22.0, 39.2, 19.8, 6.8, _melt_ring_shader)

    # Stepped Octagonal Fjord Granite Plinth (x=9..34, y=32..43)
    # Bottom plinth tier (x=9..34, y=36..43)
    plinth_bot_top = [(12, 34), (31, 34), (34, 37), (31, 40), (12, 40), (9, 37)]
    cv.fill_polygon(
        plinth_bot_top,
        lambda x, y: (
            cha[5] if (18 <= x <= 25 and 35 <= y <= 38) else (stone[5] if x < 23 else stone[4])
        ),
    )
    for y in range(37, 44):
        x0 = 9 + max(0, y - 41) * 2
        x1 = 34 - max(0, y - 41) * 2
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 43:
                cv.px(x, y, stone[0])
            elif y == 37 and 12 <= x <= 31:
                cv.px(x, y, stone[5] if x < 24 else stone[4])
            elif x in (14, 22, 29):
                cv.px(x, y, stone[1])
            elif x < 15:
                cv.px(x, y, stone[4] if y < 41 else stone[3])
            elif x < 28:
                cv.px(x, y, stone[3] if y < 41 else stone[2])
            else:
                cv.px(x, y, pave[2] if y < 41 else stone[1])

    # Upper granite cap block warmed on top by orange firelight glow (x=12..31, y=31..37)
    cap_top = [(14, 31), (29, 31), (31, 33), (29, 35), (14, 35), (12, 33)]
    cv.fill_polygon(
        cap_top,
        lambda x, y: (
            orange[3]
            if (19 <= x <= 24 and 32 <= y <= 34)
            else (cha[5] if (16 <= x <= 27 and y <= 34) else stone[5])
        ),
    )
    cv.hline(14, 29, 35, stone[4])
    cv.hline(13, 30, 36, stone[2])
    cv.hline(13, 30, 37, stone[0])


def _draw_cast_iron_brazier_and_blazing_fire(cv: PixelCanvas, pal: PaletteBank) -> None:
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cha = pal.ramp("cha")
    red = pal.ramp("red")
    orange = pal.ramp("orange")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")

    # Forged Cast-Iron Tripod Legs & Riveted Ash Pan (y=27..35)
    # Left scrolled leg, center front leg, right scrolled leg
    for lx0, ly0, lx1, ly1, hi in [
        (15, 27, 13, 34, steel[4]),
        (21, 28, 21, 35, orange[3]),
        (28, 27, 30, 34, kuro[4]),
    ]:
        cv.line(lx0, ly0, lx1, ly1, kuro[2])
        cv.line(lx0 - 1, ly0, lx1 - 1, ly1, kuro[0])
        cv.line(lx0 + 1, ly0, lx1 + 1, ly1, hi)
        # Riveted foot flange on granite cap
        cv.rect(lx1 - 1, ly1 - 1, lx1 + 1, ly1, kuro[1])
        cv.px(lx1, ly1 - 1, steel[5])

    # Suspended Iron Ash-Catcher Pan with glowing fallen embers (cx=21.5, cy=30.5)
    cv.fill_ellipse(
        21.5,
        30.5,
        6.5,
        2.2,
        lambda x, _y, nx, ny: (
            kuro[0]
            if math.hypot(nx, ny) > 0.82
            else (orange[4] if (x in (20, 23) and abs(ny) < 0.4) else (red[3] if abs(nx) < 0.45 else kuro[2]))
        ),
    )

    # Rear Rim of Flared Cast-Iron Signal Basket (drawn BEFORE fire so flames rise out of the cage!)
    cv.fill_ellipse(
        21.5,
        17.5,
        12.5,
        3.8,
        lambda _x, ny_y, nx, ny: (
            kuro[0] if math.hypot(nx, ny) > 0.86 else (dwood[0] if ny > -0.2 else kuro[2])
        ),
    )

    # Bed of Charred Pitch-Pine Logs & Incandescent Red-Gold Coals inside basket (x=11..32, y=17..27)
    for y in range(17, 28):
        t = (y - 17) / 10.0
        hw = int(round(11.0 - t * 3.5))
        x0, x1 = 21 - hw, 22 + hw
        for x in range(x0, x1 + 1):
            dist_c = abs(x - 21.5) / max(1.0, float(hw))
            if (x + y * 2) % 5 == 0 and y >= 21:
                # Charred pitch-pine billet crust
                cv.px(x, y, dwood[1])
            elif dist_c < 0.42 and y <= 23:
                cv.px(x, y, orange[5] if (x + y) % 2 == 0 else orange[4])
            elif dist_c < 0.72:
                cv.px(x, y, orange[3] if y < 24 else red[4])
            else:
                cv.px(x, y, red[2] if y < 25 else red[1])

    # Roaring Multi-Tongued Blazing Signal Flame Crown (x=11..32, y=2..21)
    # Sculpted crisp bold pixel flame tongues (zero noisy checkerboard dither!)
    flame_columns: list[tuple[int, int, int]] = [
        (12, 14, 19),
        (13, 11, 20),
        (14, 12, 20),
        (15, 9, 21),
        (16, 7, 21),
        (17, 8, 21),
        (18, 5, 21),
        (19, 3, 21),
        (20, 2, 21),
        (21, 3, 21),
        (22, 4, 21),
        (23, 2, 21),
        (24, 5, 21),
        (25, 7, 21),
        (26, 6, 21),
        (27, 8, 21),
        (28, 10, 20),
        (29, 12, 20),
        (30, 11, 19),
        (31, 14, 19),
    ]
    for fx, y_tip, y_base in flame_columns:
        span = max(1, y_base - y_tip)
        dist_mid = abs(fx - 21.0)
        for y in range(y_tip, y_base + 1):
            u = (y - y_tip) / float(span)  # 0 at tip -> 1 at base
            if u < 0.14 or dist_mid >= 8.5:
                col = red[3] if u < 0.08 else red[4]
            elif u < 0.34 or dist_mid >= 6.2:
                col = orange[3]
            elif u < 0.62 or dist_mid >= 3.6:
                col = orange[4]
            elif u < 0.84 or dist_mid >= 1.8:
                col = orange[5]
            else:
                col = white[6]
            cv.px(fx, y, col)

    # Crisp detached rising ember sparks & flame wisps above beacon crown
    for sx, sy, scol in [
        (16, 4, orange[4]),
        (20, 0, orange[5]),
        (25, 3, orange[5]),
        (28, 6, red[4]),
        (14, 7, red[4]),
    ]:
        cv.px(sx, sy, scol)

    # Foreground Cast-Iron Basket Cage Ribs & Riveted Horizontal Hoops (occluding fire!)
    # Lower iron collar (y=26..27), mid iron hoop (y=22), front elliptical top ring (y=18..20)
    cv.hline(13, 30, 27, kuro[0])
    cv.hline(13, 30, 26, kuro[3])
    cv.hline(11, 32, 22, kuro[1])
    cv.hline(12, 31, 21, steel[3])

    # Vertical curved forged iron cage bars across front face (glowing warm on inner edges!)
    for bx_top, bx_bot in [(10, 13), (14, 15), (18, 18), (22, 22), (26, 25), (29, 28), (33, 30)]:
        cv.line(bx_top, 18, bx_bot, 27, kuro[0])
        if bx_top <= 22:
            cv.line(bx_top + 1, 19, bx_bot + 1, 26, kuro[3] if bx_top < 16 else orange[2])

    # Front lip of top iron ring + side forged carrying rings (left x=7..9, right x=34..36)
    for x in range(9, 35):
        ry = 18 + (1 if 13 <= x <= 30 else 0) + (1 if 18 <= x <= 25 else 0)
        cv.px(x, ry, steel[4] if x < 22 else kuro[3])
        cv.px(x, ry + 1, kuro[0])
    for rx_ring in (8, 35):
        cv.frame(rx_ring - 1, 19, rx_ring + 1, 22, kuro[1])
        cv.px(rx_ring - 1, 19, steel[4])

    # Stacked Snow-Dusted Pitch-Pine Logs & Iron Fire-Poker beside plinth (x=31..45, y=28..44)
    log_centers = [(35, 42), (39, 42), (43, 42), (37, 39), (41, 39), (39, 36)]
    for lcx, lcy in log_centers:
        # Short 3/4 log billet body extending back-left + bright split end-grain face on front-right
        cv.rect(lcx - 4, lcy - 2, lcx, lcy, wood[1])
        cv.hline(lcx - 4, lcx, lcy - 2, wood[3])
        cv.frame(lcx - 1, lcy - 2, lcx + 2, lcy + 1, dwood[0])
        cv.rect(lcx, lcy - 1, lcx + 1, lcy, cha[6] if (lcx + lcy) % 2 == 0 else cha[5])
    # Pure white snow cap resting on outer logs (away from direct flame) + leaning iron fire-poker
    cv.hline(37, 42, 34, white[6])
    cv.hline(36, 43, 35, cwhite[4])
    cv.line(31, 27, 35, 43, kuro[1])
    cv.line(32, 27, 36, 43, steel[4])
    cv.px(31, 26, orange[3])


def build_iron_fire_beacon(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_melted_snow_ring_and_granite_plinth(cv, pal)
    _draw_cast_iron_brazier_and_blazing_fire(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. sn-f18-prop-fur-market-stall.png (4x3 tiles = 64x48px, type: "prop")
#    Snow-Capped Crimson-and-Cream Awning Nordic Market Stall displaying
#    white wolf/bear pelts, horned helmets & amber mead jugs.
# ===========================================================================


def _draw_stall_counter_and_storage(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    fwood = pal.ramp("floorwood")
    cha = pal.ramp("cha")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    kinari = pal.ramp("kinari")

    # Grounded 2-tone contact shadow under full 4-tile Nordic market stall
    cv.contact_shadow_ellipse(32.0, 42.5, 29.5, 4.5, asph[0], asph[1])

    # Lower Timber Stall Counter Front (x=5..58, y=28..43)
    cv.rect(5, 28, 58, 43, dwood[0])
    for y in range(29, 43):
        for x in range(6, 58):
            if y in (29, 42):
                cv.px(x, y, wood[3] if y == 29 else dwood[1])
            elif x in (6, 7, 31, 32, 56, 57):
                # Heavy vertical spruce corner & center posts
                cv.px(x, y, wood[4] if x in (6, 31, 56) else wood[2])
            elif 34 <= x <= 54 and 32 <= y <= 41:
                # Recessed storage cubby under right side of stall
                cv.px(x, y, dwood[0] if y < 35 else dwood[1])
            else:
                # Vertical tongue-and-groove spruce wainscot planks
                plank_edge = (x % 4 == 0)
                cv.px(x, y, dwood[1] if plank_edge else (wood[3] if x < 24 else wood[2]))

    # Tucked-under Mead Cask & Bound Fur Roll inside lower storage cubby (x=36..53, y=34..41)
    cv.fill_ellipse(
        41.0,
        38.0,
        4.2,
        3.2,
        lambda x, _y, nx, ny: (
            dwood[0]
            if math.hypot(nx, ny) > 0.84
            else (steel[4] if abs(nx) in (0.3, 0.4) else (cha[5] if ny < 0 else cha[3]))
        ),
    )
    cv.vline(39, 35, 40, steel[4])
    cv.vline(43, 35, 40, kuro[3])
    # Bound polar-fur bundle next to cask
    cv.rect(47, 36, 53, 40, kinari[4])
    cv.hline(47, 53, 36, white[5])
    cv.vline(50, 36, 40, cha[3])

    # Draped Arctic Wolf Pelt hanging down over left counter apron (x=11..23, y=28..40)
    pelt_hang = [(11, 28), (23, 28), (22, 36), (19, 40), (17, 38), (15, 40), (12, 35)]
    cv.fill_polygon(
        pelt_hang,
        lambda x, y: (
            white[6]
            if (x + y < 44)
            else (white[5] if x < 19 else (cwhite[4] if y < 36 else cwhite[3]))
        ),
    )
    cv.stroke_polygon(pelt_hang, cwhite[0])

    # Forged iron corner L-brackets & pure white snowdrifts banked against stall base
    for bx in (6, 55):
        cv.rect(bx, 29, bx + 2, 31, kuro[2])
        cv.px(bx + 1, 30, steel[5])
    cv.snow_pillow(8.5, 43.0, 5.2, 1.9, white, cwhite)
    cv.snow_pillow(27.5, 43.5, 4.5, 1.6, white, cwhite)
    cv.snow_pillow(55.5, 43.0, 5.0, 1.9, white, cwhite)

    # Generous 3/4 Spruce Counter Tabletop Plane (x=4..59, y=21..29)
    top_pts = [(7, 21), (56, 21), (59, 27), (4, 27)]

    def _counter_top_shader(x: int, y: int) -> RGBA:
        if y == 21:
            return dwood[0]
        if y in (23, 25):
            return wood[2]
        return cedar[4] if x < 36 else fwood[3]

    cv.fill_polygon(top_pts, _counter_top_shader)
    cv.hline(4, 59, 27, cedar[5])
    cv.hline(4, 59, 28, dwood[0])
    cv.line(4, 27, 7, 21, dwood[0])
    cv.line(59, 27, 56, 21, dwood[0])

    # Four Corner Timber Awning Posts + Shaded Spruce Stall Interior Backdrop (makes white pelts & horns pop!)
    for y in range(13, 22):
        for x in range(8, 56):
            if (x - 8) % 6 == 0:
                cv.px(x, y, dwood[0])
            else:
                cv.px(x, y, dwood[1] if y < 17 else dwood[2])
    for px0, py0, py1 in [(8, 13, 22), (54, 13, 22), (5, 14, 27), (56, 14, 27)]:
        cv.rect(px0, py0, px0 + 2, py1, wood[3])
        cv.vline(px0, py0, py1, dwood[0])
        cv.vline(px0 + 1, py0, py1, cedar[4])
        cv.vline(px0 + 2, py0, py1, dwood[0])


def _draw_pelts_helmets_mead_and_awning(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    cha = pal.ramp("cha")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    cream = pal.ramp("cream")
    kinari = pal.ramp("kinari")
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    orange = pal.ramp("orange")
    glass = pal.ramp("glass")

    # Merchandise 1 (Left x=8..24, y=18..27): Stacked White Polar Bear & Silver Wolf Pelts
    for layer_i, (x0, y0, x1, y1, main_c, shade_c) in enumerate(
        [
            (9, 23, 23, 26, kinari[4], kinari[2]),
            (10, 20, 22, 24, cwhite[5], cwhite[3]),
            (11, 18, 21, 21, white[6], white[4]),
        ]
    ):
        cv.frame(x0, y0, x1, y1, cwhite[0])
        cv.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, main_c)
        cv.hline(x0 + 1, x1 - 1, y1 - 1, shade_c)
        if layer_i == 2:
            # Sculpted polar wolf head/ears resting atop folded pelt stack
            cv.px(12, 17, white[6])
            cv.px(15, 17, white[6])
            cv.rect(12, 18, 15, 20, white[6])
            cv.px(13, 20, kuro[1])  # dark wolf nose tip

    # Merchandise 2 (Center x=25..42, y=17..27): Crimson Display Cloth + 2 Nordic Horned Iron Helmets
    cv.rect(25, 22, 42, 27, maple[2])
    cv.hline(25, 42, 22, red[3])
    for hcx, hcy in [(29, 22), (38, 23)]:
        # Forged iron dome + nasal guard + bronze spectacle rim
        cv.fill_ellipse(
            float(hcx),
            float(hcy),
            3.4,
            3.0,
            lambda x, y, nx, ny: (
                kuro[0]
                if math.hypot(nx, ny) > 0.84
                else (
                    cha[6]
                    if y == hcy + 1
                    else (steel[6] if (nx + ny < -0.3) else (steel[4] if nx < 0.2 else kuro[3]))
                )
            ),
        )
        cv.vline(hcx, hcy + 1, hcy + 3, cha[5])
        # Sweeping curved ivory horns on left & right of each helmet!
        cv.line(hcx - 3, hcy, hcx - 5, hcy - 3, cream[6])
        cv.px(hcx - 5, hcy - 4, white[6])
        cv.px(hcx - 4, hcy, cha[4])
        cv.line(hcx + 3, hcy, hcx + 5, hcy - 3, cream[5])
        cv.px(hcx + 5, hcy - 4, cream[6])
        cv.px(hcx + 4, hcy, cha[3])

    # Merchandise 3 (Right x=44..55, y=17..27): 3 Glowing Amber Honey-Mead Jugs
    for jcx, jcy in [(46, 23), (50, 21), (53, 24)]:
        # Translucent amber glass/glazed belly glowing with golden mead
        cv.fill_ellipse(
            float(jcx),
            float(jcy),
            2.5,
            2.6,
            lambda _x, _y, nx, ny: (
                cha[0]
                if math.hypot(nx, ny) > 0.82
                else (
                    white[6]
                    if (nx < -0.2 and ny < -0.2)
                    else (orange[5] if nx + ny < 0.15 else (orange[3] if ny < 0.4 else cha[3]))
                )
            ),
        )
        # Narrow neck, cork stopper & curved jug handle
        cv.rect(jcx - 1, jcy - 3, jcx + 1, jcy - 2, cream[5])
        cv.px(jcx, jcy - 4, cha[5])
        cv.px(jcx + 2, jcy - 1, cha[2])

    # 3/4 Sloped Crimson-and-Cream Striped Nordic Awning + Snow Blanket (x=3..60, y=2..16)
    # Pitched top plane from ridge (x=6..57, y=3) forward to front valance brow (x=3..60, y=12)
    for y in range(3, 13):
        t = (y - 3) / 9.0
        x0 = int(round(6.0 - t * 3.0))
        x1 = int(round(57.0 + t * 3.0))
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                cv.px(x, y, maple[0])
                continue
            stripe = ((x - 3) // 5) % 2
            if stripe == 0:
                # Bold Nordic crimson stripe
                col = red[4] if y < 7 else (red[3] if y < 11 else maple[3])
            else:
                # Crisp cool-cream canvas stripe (zero yellow!)
                col = cream[6] if y < 7 else (cream[5] if y < 11 else kinari[3])
            cv.px(x, y, col)

    # Scalloped Front Awning Valance Tabs (x=3..60, y=13..16, ZERO text!)
    cv.hline(3, 60, 12, maple[0])
    for x in range(3, 61):
        stripe = ((x - 3) // 5) % 2
        local_x = (x - 3) % 5
        tab_bot = 15 if local_x in (1, 2, 3) else 14
        for y in range(13, tab_bot + 1):
            if y == tab_bot or x in (3, 60):
                cv.px(x, y, maple[0] if stripe == 0 else cream[1])
            else:
                cv.px(x, y, red[2] if stripe == 0 else cream[4])

    # Thick Pure-White Arctic Snow Blanket piled across upper awning ridge & corners + icicles
    for x in range(5, 59):
        wave = 6 + int(1.6 * math.sin(x * 0.28)) + (1 if (x < 15 or x > 48) else 0)
        top_y = 2 if (10 <= x <= 26 or 38 <= x <= 53) else 3
        for y in range(top_y, wave + 1):
            if y == top_y:
                cv.px(x, y, cwhite[2])
            elif y == top_y + 1 or x in (5, 58):
                cv.px(x, y, white[6] if y == top_y + 1 else cwhite[2])
            elif y == wave:
                cv.px(x, y, cwhite[3] if x > 32 else cwhite[4])
            else:
                cv.px(x, y, white[6] if x < 34 else white[5])
    for ix, ilen in [(5, 4), (16, 3), (31, 4), (46, 3), (58, 5)]:
        cv.icicle(ix, 15, ilen, glass, white)


def build_fur_market_stall(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_stall_counter_and_storage(cv, pal)
    _draw_pelts_helmets_mead_and_awning(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. sn-f18-prop-ice-fishing-hole-hut.png (3x3 tiles = 48x48px, type: "prop")
#    Cut Circular Ice-Fishing Hole in glacial ice with wooden windbreak
#    screen, fishing rod, lantern & bucket of silver char.
# ===========================================================================


def _draw_glacial_ice_pad_and_borehole(cv: PixelCanvas, pal: PaletteBank) -> None:
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    glass = pal.ramp("glass")
    blue = pal.ramp("blue")
    red = pal.ramp("red")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    cha = pal.ramp("cha")

    # Sculpted 3/4 Glacial Ice Apron & Cleared Snow Bank (cx=24.0, cy=33.0, rx=21.5, ry=12.8)
    def _ice_apron_shader(x: int, y: int, nx: float, ny: float) -> RGBA | None:
        d = math.hypot(nx, ny)
        jag = 0.06 * (((x * 5 + y * 3) % 3) - 1)
        if d > 0.95 + jag:
            return None
        if d > 0.87 + jag:
            return cwhite[1] if ny > 0.25 else cwhite[3]
        # Outer cleared snow berm around swept translucent blue-white lake ice
        if d > 0.68:
            return white[6] if (nx + ny < -0.1) else (white[5] if ny < 0.35 else cwhite[4])
        # Swept glacial ice surface with crisp diagonal frost fractures
        if (x + y * 2) % 11 == 0:
            return white[5]
        return cwhite[5] if (nx + ny < 0) else glass[6]

    cv.fill_ellipse(24.0, 33.0, 21.5, 12.8, _ice_apron_shader)

    # Cut Circular 3/4 Ice-Fishing Borehole (cx=24.5, cy=35.0, rx=9.2, ry=5.2)
    def _borehole_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.88:
            return glass[3] if ny < 0 else white[6]
        # Thick 3/4 vertical cut glacial ice wall visible along north/upper rim!
        if ny < -0.15 and y <= 34:
            wall_depth = y - int(35.0 - 5.2 * math.sqrt(max(0.0, 1.0 - nx * nx)))
            if wall_depth <= 1:
                return white[6]
            if wall_depth <= 3:
                return glass[6] if nx < 0.2 else glass[5]
            if wall_depth == 4:
                return glass[3]
        # Deep dark fjord water with concentric ripples around central bobber
        rip = math.hypot((x - 24.0) / 5.5, (y - 36.0) / 2.8)
        if 0.82 <= rip <= 1.02:
            return glass[4]
        return blue[0] if ny < 0.1 else glass[1]

    cv.fill_ellipse(24.5, 35.0, 9.2, 5.2, _borehole_shader)

    # Crisp Red-and-White Cork Fishing Bobber floating in borehole at (24, 35..36)
    cv.px(24, 34, white[6])
    cv.hline(23, 25, 35, red[4])
    cv.px(24, 36, red[2])

    # Chipped Glacial Ice Blocks & Iron Ice-Chisel (Spud Bar) piled beside hole (x=11..18, y=38..43)
    for icx, icy in [(13, 40), (16, 41), (14, 42)]:
        cv.rect(icx - 1, icy - 1, icx + 1, icy, glass[6])
        cv.px(icx - 1, icy - 1, white[6])
        cv.px(icx + 1, icy, glass[4])
    # Leaning iron-tipped ice spud chisel on far left snow berm (x=5..10, y=19..34)
    cv.line(6, 19, 9, 32, cha[5])
    cv.line(7, 19, 10, 32, cha[2])
    cv.rect(9, 32, 11, 35, steel[5])
    cv.vline(11, 32, 35, kuro[1])


def _draw_windbreak_hut_rod_lantern_and_bucket(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cha = pal.ramp("cha")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    glass = pal.ramp("glass")
    orange = pal.ramp("orange")
    red = pal.ramp("red")

    # Angled L-Shaped Nordic Spruce Windbreak Shelter along North-West & North (x=5..37, y=3..28)
    # Left angled wing (x=5..14, y=9..28) + North back wall (x=14..37, y=7..24)
    left_wall = [(5, 13), (14, 8), (14, 23), (5, 28)]

    def _left_wall_shader(x: int, y: int) -> RGBA:
        if x in (5, 14) or y >= 27:
            return dwood[0]
        if (x - 5) % 3 == 0:
            return dwood[1]
        return wood[4] if y < 20 else wood[3]

    cv.fill_polygon(left_wall, _left_wall_shader)
    cv.stroke_polygon(left_wall, dwood[0])

    # North back spruce plank screen with horizontal battens (x=14..37, y=8..23)
    for y in range(8, 24):
        for x in range(14, 38):
            if x in (14, 26, 37) or y in (8, 23):
                cv.px(x, y, dwood[0] if x in (14, 37) or y == 23 else wood[4])
            elif y in (12, 19):
                # Horizontal timber bracing batten with iron nail heads
                cv.px(x, y, kuro[1] if x % 4 == 0 else cedar[4])
            elif (x - 14) % 4 == 0:
                cv.px(x, y, dwood[1])
            else:
                cv.px(x, y, wood[3] if x < 28 else wood[2])

    # 3/4 Slanted Lean-To Windbreak Roof Overhang + Thick Pure-White Snow Cap + Icicles (x=4..39, y=3..12)
    roof_poly = [(14, 3), (38, 3), (39, 9), (15, 9), (6, 14), (4, 9)]
    cv.fill_polygon(
        roof_poly,
        lambda x, y: (
            dwood[0]
            if y >= (8 if x >= 14 else 12)
            else (white[6] if (x + y < 28) else (white[5] if y < 7 else cwhite[4]))
        ),
    )
    cv.hline(14, 38, 3, cwhite[2])
    cv.line(14, 3, 4, 9, cwhite[2])
    cv.line(38, 3, 39, 8, cwhite[2])
    for ix, iy, ilen in [(8, 13, 3), (18, 9, 4), (27, 9, 3), (35, 9, 4)]:
        cv.icicle(ix, iy, ilen, glass, white)

    # Fur-Topped Wooden Angler's Stool + Propped Jigging Rod inside shelter lee (x=10..24, y=22..35)
    # Stool legs (x=10..16, y=26..31) & fluffy white sheepskin seat cushion (y=23..26)
    cv.vline(11, 26, 31, dwood[0])
    cv.vline(12, 26, 31, wood[4])
    cv.vline(15, 26, 31, wood[2])
    cv.vline(16, 26, 31, dwood[0])
    cv.hline(11, 16, 28, wood[3])
    cv.snow_pillow(13.5, 25.0, 4.2, 2.0, white, cwhite)

    # Curved Birch Ice-Fishing Jigging Rod propped from stool over borehole + taut line to bobber!
    cv.line(13, 25, 23, 20, cha[6])
    cv.line(13, 26, 20, 22, dwood[0])
    cv.px(24, 20, white[6])  # rod tip eyelet
    # Crisp 1px taut vertical fishing line from rod tip (24,21) down to bobber (24,33)
    for ly in range(21, 34):
        cv.px(24, ly, cwhite[5] if ly % 2 == 0 else glass[5])

    # Warm Glowing Iron Storm Lantern hung from forged bracket on right windbreak post (x=35..41, y=11..21)
    cv.hline(37, 40, 11, kuro[1])
    cv.px(39, 12, steel[4])
    cv.hline(36, 41, 13, kuro[2])
    cv.rect(37, 14, 40, 18, orange[4])
    cv.rect(38, 15, 39, 17, orange[5])
    cv.px(38, 16, white[6])
    cv.vline(36, 14, 18, kuro[2])
    cv.vline(41, 14, 18, kuro[0])
    cv.rect(36, 19, 41, 20, kuro[1])
    # Soft warm lantern glow reflection on snow just below post (clear air gap above bucket!)
    cv.hline(36, 40, 23, orange[4])
    cv.hline(35, 41, 24, orange[3])

    # Hooped Oak Catch Bucket packed with Snow & 2 Sleek Silver Arctic Char (x=34..43, y=28..41)
    for y in range(33, 42):
        for x in range(35, 43):
            if x in (35, 42) or y == 41:
                cv.px(x, y, dwood[0])
            elif y in (35, 39):
                cv.px(x, y, steel[5] if x < 39 else kuro[3])
            else:
                cv.px(x, y, cha[5] if x < 38 else (cha[3] if x < 41 else wood[2]))
    # Crushed snow mouth + 2 sleek silver-belly Arctic char tails/bodies rising cleanly from bucket!
    cv.hline(36, 41, 32, white[6])
    cv.hline(36, 41, 33, cwhite[4])
    # Left Arctic Char (head down in ice, silver body + crimson belly + V-tail at top-left 34..36, 27..28)
    cv.px(34, 27, steel[3])
    cv.px(36, 27, steel[3])
    cv.px(35, 28, steel[5])
    for dy_f, fx in enumerate([35, 36, 36, 37]):
        fy = 29 + dy_f
        cv.px(fx - 1, fy, steel[2])
        cv.px(fx, fy, white[6] if dy_f < 2 else steel[6])
        cv.px(fx + 1, fy, red[4] if dy_f in (1, 2) else steel[4])
    # Right Arctic Char (protruding up-right 39..42, 28..32)
    cv.px(41, 28, steel[3])
    cv.px(43, 28, steel[3])
    cv.px(42, 29, steel[5])
    for dy_f, fx in enumerate([41, 41, 40]):
        fy = 30 + dy_f
        cv.px(fx - 1, fy, red[4] if dy_f == 1 else steel[5])
        cv.px(fx, fy, white[6] if dy_f == 0 else steel[6])
        cv.px(fx + 1, fy, steel[2])


def build_ice_fishing_hole_hut(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_glacial_ice_pad_and_borehole(cv, pal)
    _draw_windbreak_hut_rod_lantern_and_bucket(cv, pal)
    return cv.to_image()


# ===========================================================================
# 6. sn-f18-prop-splitting-stump-woodpile.png (4x2 tiles = 64x32px, type: "prop")
#    Snow-Topped Stacked Birch/Spruce Firewood Cord + Chopping Block with
#    embedded bearded steel axe.
# ===========================================================================


def _draw_snow_topped_birch_spruce_cordwood(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cha = pal.ramp("cha")
    fwood = pal.ramp("floorwood")
    kinari = pal.ramp("kinari")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    glass = pal.ramp("glass")

    # Grounded 2-tone contact shadow under left cordwood rack & right chopping block
    cv.contact_shadow_ellipse(22.0, 26.8, 20.5, 3.8, asph[0], asph[1])
    cv.contact_shadow_ellipse(50.5, 27.2, 11.0, 3.8, asph[0], asph[1])

    # Bottom Elevated Timber Skids keeping cordwood off wet snow (x=4..39, y=25..27)
    cv.rect(4, 25, 39, 27, dwood[1])
    cv.hline(4, 39, 25, wood[3])
    cv.hline(4, 39, 27, dwood[0])

    # Rear & Front Vertical Spruce Rack End-Stakes (left x=3..5, right x=38..40, y=6..27)
    for sx in (3, 38):
        cv.rect(sx, 6, sx + 2, 27, wood[3])
        cv.vline(sx, 6, 27, dwood[0])
        cv.vline(sx + 1, 6, 26, cedar[4])
        cv.vline(sx + 2, 6, 27, dwood[0])

    # Tightly Stacked Rows of 3/4 Split Birch & Spruce Firewood Logs (x=6..37, y=9..24, ZERO air holes!)
    cv.rect(6, 9, 37, 24, dwood[0])
    row_ys = [21, 17, 13, 9]
    for r_idx, cy in enumerate(row_ys):
        stagger = (r_idx % 2) * 2
        cx = 6 + stagger
        col_i = 0
        # Fill edge half-billet on staggered rows so zero dark voids appear beside end-stakes
        if stagger > 0:
            cv.rect(6, cy, 7, cy + 2, cha[5])
            cv.px(6, cy, cha[6])
        while cx <= 34:
            w_log = 4 if (col_i % 3 != 1) else 3
            x_end = min(37, cx + w_log)
            is_birch = ((r_idx + col_i) % 2 == 0)
            is_split = ((r_idx * 3 + col_i) % 3 != 0)
            # Top 1px bark rim (silver-white birch bark with dark lenticel vs weathered brown spruce bark)
            bark_hi = kinari[5] if is_birch else wood[4]
            cv.hline(cx, x_end - 1, cy, bark_hi)
            if is_birch and x_end - cx >= 3:
                cv.px(cx + 1, cy, dwood[1])
            # Cut warm heartwood end-grain face (3px tall, tightly packed with 1px darkwood[0] seam)
            heart_hi = cha[7] if is_birch else cha[6]
            heart_mid = cha[6] if is_birch else cha[5]
            heart_sh = fwood[3] if is_birch else cha[3]
            for ly in range(cy + 1, cy + 4):
                for lx in range(cx, x_end):
                    if lx == x_end - 1:
                        cv.px(lx, ly, dwood[0])
                    elif ly == cy + 3:
                        cv.px(lx, ly, heart_sh if lx < x_end - 2 else wood[2])
                    elif is_split and lx == cx:
                        cv.px(lx, ly, heart_hi)
                    else:
                        cv.px(lx, ly, heart_mid if (lx + ly) % 2 == 0 else heart_hi)
            cx = x_end
            col_i += 1
        if cx <= 37:
            cv.rect(cx, cy + 1, 37, cy + 3, cha[5])
            cv.hline(cx, 37, cy, kinari[4])

    # Thick Sculpted 3/4 Pure-White Arctic Snow Blanket piled atop the Cordwood Stack (x=2..41, y=2..10)
    for x in range(2, 42):
        # Generous 3/4 top snow pillow (8px deep = ~30% of stack height!)
        top_y = 2 if (8 <= x <= 23 or 28 <= x <= 36) else (3 if 4 <= x <= 39 else 5)
        bot_y = 9 + (1 if (x % 7 in (2, 3, 4)) else 0)
        for y in range(top_y, bot_y + 1):
            if y == top_y or x in (2, 41):
                cv.px(x, y, cwhite[2])
            elif y == bot_y:
                cv.px(x, y, cwhite[1] if x in (2, 41) else cwhite[3])
            elif y == bot_y - 1:
                cv.px(x, y, cwhite[4])
            elif x + y < 26:
                cv.px(x, y, white[6])
            else:
                cv.px(x, y, white[5])

    # Small snowdrifts at base of woodpile + sparkling eave icicles hanging over top logs
    cv.snow_pillow(8.0, 27.5, 4.5, 1.6, white, cwhite)
    cv.snow_pillow(34.0, 27.8, 4.2, 1.5, white, cwhite)
    cv.icicle(11, 10, 4, glass, white)
    cv.icicle(25, 10, 3, glass, white)
    cv.icicle(36, 10, 4, glass, white)


def _draw_chopping_stump_and_bearded_axe(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    fwood = pal.ramp("floorwood")
    cha = pal.ramp("cha")
    kinari = pal.ramp("kinari")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")

    # Gnarled Spruce Chopping Block Stump with Flaring Root Buttresses (x=43..57, y=14..28)
    for y in range(16, 29):
        flare = max(0, y - 24)
        x0 = 44 - (flare // 2)
        x1 = 56 + ((flare + 1) // 2)
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 28:
                cv.px(x, y, dwood[0])
                continue
            nx = (x - 50.0) / 6.5
            # Vertical furrowed bark ridges
            if x in (46, 50, 53):
                cv.px(x, y, dwood[1] if nx > -0.2 else wood[1])
            elif nx < -0.35:
                cv.px(x, y, wood[4] if y < 25 else cedar[3])
            elif nx < 0.25:
                cv.px(x, y, wood[3] if y < 25 else wood[2])
            else:
                cv.px(x, y, dwood[2] if y < 25 else dwood[1])

    # Generous 3/4 Elliptical End-Grain Top of Chopping Block (cx=50.0, cy=15.8, rx=6.6, ry=3.3)
    def _stump_top_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.85:
            return dwood[0]
        if d > 0.72:
            # Bark collar around heartwood
            return wood[3] if nx < 0 else wood[1]
        # Concentric growth rings + radial chopping check split
        if x == 47 and y >= 16:
            return wood[1]
        if 0.36 <= d <= 0.50:
            return cha[5]
        return cha[7] if (nx + ny < 0.1) else fwood[4]

    cv.fill_ellipse(50.0, 15.8, 6.6, 3.3, _stump_top_shader)
    # Light dusting of pure white snow on back-left rim of stump top
    cv.hline(45, 48, 13, white[6])
    cv.hline(44, 47, 14, cwhite[4])

    # Freshly Split Birch Quarter Logs & Golden Woodchips scattered on snow around stump (y=24..30)
    # Split birch billet 1 (left of stump, x=41..46, y=26..29)
    cv.snow_pillow(45.5, 28.5, 4.8, 1.8, white, cwhite)
    cv.snow_pillow(56.5, 28.0, 4.8, 1.8, white, cwhite)
    cv.line(41, 28, 45, 26, kinari[5])
    cv.line(41, 29, 45, 27, cha[6])
    cv.px(43, 27, dwood[1])
    # Split birch billet 2 (front-right of stump, x=54..60, y=25..29)
    cv.polygon_billet = [(54, 26), (59, 24), (60, 26), (55, 28)]
    cv.fill_polygon(
        cv.polygon_billet,
        lambda x, y: cha[7] if y <= 25 else (kinari[4] if x > 57 else cha[5]),
    )
    cv.stroke_polygon(cv.polygon_billet, dwood[0])
    # Crisp woodchips on snow
    cv.px(48, 29, cha[7])
    cv.px(52, 29, cha[6])
    cv.px(53, 28, fwood[5])

    # Embedded Bearded Viking Steel Axe bitten deep into top center of chopping block!
    # Dark split kerf slot in end-grain at (48..52, 15)
    cv.hline(48, 52, 15, dwood[0])
    # Broad Forged Bearded Steel Axe Head (x=47..54, y=9..15, hooked beard hanging at x=47..49, y=13..15)
    axe_head_pts = [(48, 15), (47, 13), (48, 10), (52, 8), (54, 10), (52, 12), (51, 15)]

    def _axe_head_shader(x: int, y: int) -> RGBA:
        if y >= 14 or x == 47:
            # Razor-sharp polished beveled bit edge bitten into wood
            return white[6] if y == 13 else steel[6]
        if x + y <= 59:
            return steel[5]
        if x >= 52:
            # Forged dark iron poll/socket eye
            return kuro[2]
        return steel[3]

    cv.fill_polygon(axe_head_pts, _axe_head_shader)
    cv.stroke_polygon(axe_head_pts, kuro[0])
    # Re-assert gleaming steel edge highlight along buried bit & bearded hook
    cv.vline(48, 11, 14, steel[6])
    cv.px(48, 12, white[6])
    cv.px(52, 9, steel[5])

    # Sweeping Curved Ash/Hickory Haft angled boldly up-right (from socket 52,9 -> pommel 60,2)
    for step in range(9):
        hx = 52 + step
        hy = 9 - int(round(step * 0.82))
        cv.px(hx, hy - 1, dwood[0])
        # Leather grip wrap near upper pommel
        if step in (5, 6, 7):
            cv.px(hx, hy, dwood[2] if step == 6 else cha[4])
        else:
            cv.px(hx, hy, cha[7] if step < 4 else cha[6])
        cv.px(hx, hy + 1, cha[3])
        cv.px(hx + 1, hy + 1, dwood[0])
    # Swelled fawn-foot axe pommel knob at (60..61, 2..3)
    cv.rect(60, 2, 61, 3, cha[6])
    cv.px(60, 1, dwood[0])
    cv.px(61, 4, dwood[0])


def build_splitting_stump_woodpile(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 32)
    _draw_snow_topped_birch_spruce_cordwood(cv, pal)
    _draw_chopping_stump_and_bearded_axe(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("sn-f18-prop-frozen-stone-well.png", (48, 48), build_frozen_stone_well),
    ("sn-f18-prop-stockfish-drying-rack.png", (64, 48), build_stockfish_drying_rack),
    ("sn-f18-prop-iron-fire-beacon.png", (48, 48), build_iron_fire_beacon),
    ("sn-f18-prop-fur-market-stall.png", (64, 48), build_fur_market_stall),
    ("sn-f18-prop-ice-fishing-hole-hut.png", (48, 48), build_ice_fishing_hole_hut),
    ("sn-f18-prop-splitting-stump-woodpile.png", (64, 32), build_splitting_stump_woodpile),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f37_snow_props_a_") as tmp:
        stage_dir = Path(tmp)
        failed = 0
        staged_files: list[Path] = []

        for filename, expected_size, builder in SPRITE_BUILDERS:
            img = builder(pal)
            if img.size != expected_size:
                raise ValueError(f"{filename}: expected {expected_size}, got {img.size}")
            stage_path = stage_dir / filename
            img.save(stage_path, format="PNG")

            rep = verify_sprite(stage_path, allowed_rgb, forbid_pure_black=True)
            status = "PASS" if rep.ok else "FAIL"
            if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0:
                failed += 1
            err_s = f" | {'; '.join(rep.errors)}" if rep.errors else ""
            print(
                f"[{status}] {filename:42s} {rep.width:3d}x{rep.height:<3d} "
                f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} adj={rep.adj_oklab_dl:4.2f} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"sha={rep.pixel_sha256[:12]}{err_s}"
            )
            staged_files.append(stage_path)

            if preview_4x_dir is not None:
                preview_4x_dir.mkdir(parents=True, exist_ok=True)
                up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
                up.save(preview_4x_dir / filename, format="PNG")

        if failed:
            print(f"F37 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F37 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F37 Snow-North Outdoor Village & Fjord Harbor Props A (6 PNGs)"
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Target output directory for verified 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=PALETTE_PATH,
        help="Locked snow-north.json palette path",
    )
    parser.add_argument(
        "--preview-4x",
        type=Path,
        default=None,
        help="Optional directory to export 4x NEAREST preview PNGs",
    )
    args = parser.parse_args(argv)
    return generate_all(args.out, args.palette, args.preview_4x)


if __name__ == "__main__":
    raise SystemExit(main())
