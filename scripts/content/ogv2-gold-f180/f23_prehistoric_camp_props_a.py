#!/usr/bin/env python3
"""F23 — Authentic object-gen-v2 Gold Standard Prehistoric Outdoor Clan Camp & Hunting Props A.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `prehistoric`:
  1. pr-f18-prop-roasting-spit-fire.png    (4x3 = 64x48px, type: "prop")
     Clan Feast Bonfire & Forked-Stick Spit roasting a giant glazed primeval
     haunch over river-stone hearth embers, charred firewood & clay basting pot.
  2. pr-f18-prop-hide-stretching-frame.png (3x3 = 48x48px, type: "prop")
     Lashed Sapling A-Frame Tanning Rack stretching a spotted saber-cat pelt
     with taut sinew eyelets, bottleneck oil gourd & hafted obsidian scraper.
  3. pr-f18-prop-spear-club-rack.png       (4x2 = 64x32px, type: "prop")
     Bone-and-Driftwood Hunter Weapon Rack holding glossy obsidian-tipped
     spears, toothed jawbone war-clubs, basalt mace & painted hide shields.
  4. pr-f18-prop-totem-pole-triad.png      (3x5 = 48x80px, type: "prop")
     Carved & Red-Ochre Painted Clan Totem Pole (outspread pterodactyl wings +
     snarling saber-fang face + mammoth tusk base) flanked by flaming bone torches.
  5. pr-f18-prop-flint-knapping-anvil.png  (3x2 = 48x32px, type: "prop")
     Columnar Basalt Boulder Knapping Block surrounded by glossy black obsidian
     cores, deer-antler billet hammer, hide debitage mat & woven flake basket.
  6. pr-f18-prop-mammoth-war-drum.png      (3x3 = 48x48px, type: "prop")
     Giant Hollowed-Log & Taut Rawhide Tribal War Drum lashed to sweeping
     bleached mammoth tusks with zigzag sinew lacing & bone drumsticks.

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/prehistoric.json`
    (pv=0, av=0, #000000=0).
  - Zero text/letters anywhere (pure geometric tribal motifs only).
  - Material-colored [0] ramp contours (`wood[0]`, `stone[0]`, `kuro[0]`,
    `cream[0]`, `cha[0]`, `aka[0]`, `straw[0]`).
  - Generous 3/4 top planes (25-45% top visibility) + grounded 2-tone shadows.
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "prehistoric" / "ogv2-f180" / "pieces"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Binary-Alpha 3/4 Pixel Canvas
# ===========================================================================


class PaletteBank:
    """Typed ramp lookup around prehistoric.json returning exact opaque RGBA colors."""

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
    """Integer-grid RGBA pixel canvas with crisp binary-alpha 3/4 geometry helpers."""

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

    def stroke_polygon(self, pts: list[tuple[float, float]], color: RGBA) -> None:
        n = len(pts)
        for i in range(n):
            p1 = pts[i]
            p2 = pts[(i + 1) % n]
            self.line(int(round(p1[0])), int(round(p1[1])), int(round(p2[0])), int(round(p2[1])), color)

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
        def _shade(_x: int, _y: int, nx: float, ny: float) -> RGBA:
            d = math.hypot(nx, ny)
            return inner if d < 0.72 else outer

        self.fill_ellipse(cx, cy, rx, ry, _shade, only_empty=True)

    def draw_cobble_34(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        ramp: list[RGBA],
        *,
        warm_glow: RGBA | None = None,
        glow_dx: float = 0.0,
        glow_dy: float = 0.0,
    ) -> None:
        """Sculpted 3/4 rounded river/basalt stone with sunlit top & material [0] contour."""

        def _shade(_x: int, _y: int, nx: float, ny: float) -> RGBA:
            d = math.hypot(nx, ny)
            if d > 0.83:
                return ramp[0]
            if warm_glow is not None:
                gd = nx * glow_dx + ny * glow_dy
                if gd > 0.40 and d < 0.78:
                    return warm_glow
            lit = -0.45 * nx - 0.75 * ny
            if lit > 0.35:
                return ramp[min(len(ramp) - 1, 5)]
            if lit > 0.08:
                return ramp[min(len(ramp) - 1, 4)]
            if lit > -0.22:
                return ramp[min(len(ramp) - 1, 3)]
            if lit > -0.50:
                return ramp[min(len(ramp) - 1, 2)]
            return ramp[1]

        self.fill_ellipse(cx, cy, rx, ry, _shade)

    def draw_ivory_curve(
        self,
        pts: list[tuple[float, float, float]],
        cream: list[RGBA],
        white: list[RGBA],
        aka: list[RGBA],
        *,
        band_idx: tuple[int, int] = (-1, -1),
    ) -> None:
        """Two-pass smooth 3/4 cylindrical bleached ivory tusk/bone (contour pass -> ivory core pass)."""
        for cx, cy, r in pts:
            rr = max(1.15, r)
            self.fill_ellipse(cx, cy, rr, rr, lambda _x, _y, _nx, _ny: cream[0])

        for idx, (cx, cy, r) in enumerate(pts):
            in_band = band_idx[0] <= idx <= band_idx[1]
            core_r = max(0.75, r - 0.85)

            def _ivory_core(_x: int, _y: int, nx: float, ny: float, b: bool = in_band) -> RGBA:
                if b:
                    return aka[4] if (nx + ny < 0.0) else aka[2]
                if nx < -0.15 and ny < 0.20:
                    return white[6]
                if nx + ny < 0.30:
                    return cream[5]
                if nx + ny < 0.70:
                    return cream[4]
                return cream[3]

            self.fill_ellipse(cx, cy, core_r, core_r, _ivory_core)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        return im


# ===========================================================================
# 1. pr-f18-prop-roasting-spit-fire.png (4x3 tiles = 64x48px, type: "prop")
#    Clan Feast Bonfire & Forked-Stick Spit roasting a giant glazed primeval
#    haunch over river-stone hearth embers, charred logs & clay basting pot.
# ===========================================================================


def _draw_hearth_ring_and_embers(cv: PixelCanvas, pal: PaletteBank) -> None:
    stone = pal.ramp("stone")
    flag = pal.ramp("flagstone")
    asph = pal.ramp("asphalt")
    dwood = pal.ramp("darkwood")
    red = pal.ramp("red")
    orange = pal.ramp("orange")
    rooft = pal.ramp("rooftile")
    cream = pal.ramp("cream")
    maple = pal.ramp("maple")

    # Grounded 2-tone contact shadows under central hearth, posts & clay pot
    cv.contact_shadow_ellipse(32.5, 36.0, 23.0, 10.0, asph[0], asph[1])
    cv.contact_shadow_ellipse(9.5, 39.2, 6.5, 3.2, asph[0], asph[1])
    cv.contact_shadow_ellipse(54.5, 39.2, 6.8, 3.2, asph[0], asph[1])
    cv.contact_shadow_ellipse(14.0, 43.2, 5.2, 2.5, asph[0], asph[1])

    # Back arc of sculpted 3/4 river-stone hearth cobbles (warm inner glow facing south)
    rear_stones = [
        (16.2, 31.6, 3.8, 2.7, stone),
        (21.6, 28.9, 4.0, 2.7, flag),
        (28.0, 27.4, 4.3, 2.6, stone),
        (35.0, 27.4, 4.2, 2.6, flag),
        (41.4, 28.8, 4.0, 2.7, stone),
        (46.8, 31.4, 3.9, 2.7, flag),
    ]
    for sx, sy, srx, sry, sramp in rear_stones:
        cv.draw_cobble_34(sx, sy, srx, sry, sramp, warm_glow=orange[3], glow_dx=0.0, glow_dy=0.9)

    # Recessed white-ash rim & glowing crimson/amber ember bed (cx=31.8, cy=34.0)
    def _ash_bed(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        hval = ((x * 37 + y * 61) ^ (x * 13)) & 15
        if d > 0.86:
            return cream[1] if hval < 8 else stone[1]
        if d > 0.66:
            return maple[2] if hval < 9 else red[2]
        if d > 0.40:
            return red[3] if hval < 7 else orange[2]
        if hval < 5:
            return rooft[6]
        if hval < 11:
            return orange[4]
        return red[4]

    cv.fill_ellipse(31.8, 34.0, 16.0, 6.0, _ash_bed)

    # Crossed charred split-logs over the glowing coals with fiery bark cracks
    log_segments = [
        (19, 35, 43, 31),
        (20, 30, 44, 36),
        (25, 37, 39, 29),
    ]
    for lx0, ly0, lx1, ly1 in log_segments:
        for dy, col in [(-1, dwood[2]), (0, dwood[1]), (1, dwood[0])]:
            cv.line(lx0, ly0 + dy, lx1, ly1 + dy, col)
        for step in range(1, 7):
            mx = lx0 + (lx1 - lx0) * step // 7
            my = ly0 + (ly1 - ly0) * step // 7
            cv.px(mx, my, orange[4] if (step % 2 == 0) else red[3])
            if step in (2, 5):
                cv.px(mx + 1, my - 1, rooft[5])

    # Separated organic flickering bonfire tongues (varied heights & sway, not a solid pyramid)
    flame_tongues = [
        (21, 33, 20, 26, 2),
        (25, 34, 24, 22, 3),
        (30, 35, 29, 20, 3),
        (34, 35, 35, 21, 3),
        (39, 34, 40, 23, 3),
        (43, 33, 44, 27, 2),
    ]
    for bx, by, tx, ty, half_w in flame_tongues:
        h_span = max(1, by - ty)
        for y in range(ty, by + 1):
            u = (by - y) / float(h_span)
            w_here = max(0, int(round(half_w * (1.0 - 0.78 * (u ** 1.2)))))
            sway = math.sin(y * 0.85 + bx * 0.5) * 0.75
            cx_here = int(round(bx + (tx - bx) * u + sway))
            for dx in range(-w_here, w_here + 1):
                adx = abs(dx)
                if u > 0.85:
                    col = red[3] if adx > 0 else orange[4]
                elif adx == w_here and w_here >= 1:
                    col = red[2] if u > 0.55 else red[3]
                elif u < 0.45 and adx == 0:
                    col = rooft[6]
                elif u < 0.68 and adx <= 1:
                    col = orange[5]
                else:
                    col = orange[4]
                cv.px(cx_here + dx, y, col)

    # Front arc of river-stone hearth cobbles overlapping lower fire bed
    front_stones = [
        (14.0, 34.8, 3.9, 2.8, flag, 0.7, -0.4),
        (18.5, 38.2, 4.2, 2.9, stone, 0.4, -0.8),
        (24.8, 40.2, 4.4, 3.0, flag, 0.2, -0.9),
        (32.0, 40.8, 4.6, 3.1, stone, 0.0, -1.0),
        (39.2, 40.1, 4.4, 3.0, flag, -0.2, -0.9),
        (45.2, 38.0, 4.2, 2.9, stone, -0.4, -0.8),
        (49.4, 34.6, 3.9, 2.8, flag, -0.7, -0.4),
    ]
    for sx, sy, srx, sry, sramp, gdx, gdy in front_stones:
        cv.draw_cobble_34(sx, sy, srx, sry, sramp, warm_glow=orange[3], glow_dx=gdx, glow_dy=gdy)


def _draw_spit_posts_haunch_and_basting_pot(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cha = pal.ramp("cha")
    straw = pal.ramp("straw")
    stone = pal.ramp("stone")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    orange = pal.ramp("orange")
    rooft = pal.ramp("rooftile")
    maple = pal.ramp("maple")
    foliage = pal.ramp("foliage")

    # Brace stones wedging the left and right Y-fork posts
    cv.draw_cobble_34(6.8, 39.0, 3.1, 2.2, stone)
    cv.draw_cobble_34(11.8, 39.6, 2.8, 2.0, stone)
    cv.draw_cobble_34(52.0, 39.6, 2.9, 2.1, stone)
    cv.draw_cobble_34(57.0, 39.0, 3.1, 2.2, stone)

    # Left & Right Y-shaped forked hardwood posts with bark knots & sinew wraps
    for px_c in (9, 54):
        for y in range(18, 40):
            cv.px(px_c - 2, y, wood[0])
            cv.px(px_c - 1, y, cedar[4] if (y % 5 != 0) else cedar[3])
            cv.px(px_c, y, cedar[2] if y != 29 else wood[1])
            cv.px(px_c + 1, y, wood[1])
            cv.px(px_c + 2, y, wood[0])
        for dy in range(0, 8):
            y = 18 - dy
            spread = (dy + 1) // 2 + 1
            lx = px_c - spread
            rx = px_c + spread
            cv.px(lx - 1, y, wood[0])
            cv.px(lx, y, cedar[4])
            cv.px(lx + 1, y, cedar[2])
            cv.px(lx + 2, y, wood[0])
            cv.px(rx - 1, y, wood[0])
            cv.px(rx, y, cedar[3])
            cv.px(rx + 1, y, wood[1])
            cv.px(rx + 2, y, wood[0])
        cv.hline(px_c - 4, px_c - 3, 10, cedar[5])
        cv.hline(px_c + 3, px_c + 4, 10, cedar[5])
        for ly in range(19, 23):
            cv.hline(px_c - 2, px_c + 2, ly, straw[4] if (ly % 2 == 0) else straw[2])
            cv.px(px_c - 2, ly, straw[0])
            cv.px(px_c + 2, ly, straw[0])

    # Horizontal peeled cedar spit pole spanning x=3..60, y=14..16
    for x in range(3, 61):
        cv.px(x, 14, wood[0] if x in (3, 60) else cedar[5])
        cv.px(x, 15, cedar[3] if (x % 6 != 0) else cedar[4])
        cv.px(x, 16, wood[0])

    # Right-hand bone crank arm & grip for rotating the feast roast (x=58..62, y=15..23)
    cv.vline(59, 15, 21, wood[0])
    cv.vline(60, 15, 21, cedar[4])
    cv.vline(61, 15, 21, wood[1])
    cv.hline(58, 62, 21, cream[5])
    cv.hline(58, 62, 22, cream[3])
    cv.hline(58, 62, 23, cream[0])
    cv.px(62, 21, white[6])

    # Protruding mammoth/bison femur bone ends of the giant primeval haunch
    cv.fill_ellipse(16.2, 15.0, 3.2, 3.2, lambda _x, _y, nx, ny: (
        cream[0] if math.hypot(nx, ny) > 0.80 else (aka[2] if math.hypot(nx + 0.25, ny) < 0.36 else cream[5])
    ))
    cv.rect(17, 13, 20, 17, cream[4])
    cv.hline(17, 20, 13, white[5])
    cv.hline(17, 20, 17, cream[0])

    cv.fill_ellipse(47.0, 13.8, 2.5, 2.2, lambda _x, _y, nx, ny: cream[0] if math.hypot(nx, ny) > 0.78 else cream[5])
    cv.fill_ellipse(47.4, 16.5, 2.5, 2.2, lambda _x, _y, nx, ny: cream[0] if math.hypot(nx, ny) > 0.78 else cream[4])
    cv.rect(43, 14, 46, 16, cream[4])
    cv.px(47, 13, white[6])

    # Organic sculpted Primeval Beast Haunch (plump hip on left x=19..33, tapering hock right x=34..45)
    haunch_pts = [
        (22, 7), (28, 5), (35, 6), (41, 9), (45, 13),
        (45, 17), (41, 21), (34, 23), (26, 23), (20, 20),
        (19, 16), (19, 11),
    ]

    def _haunch_shader(x: int, y: int) -> RGBA:
        ny = (y - 14.5) / 9.0
        nx = (x - 31.5) / 13.5
        rel_x = x - 20
        is_cord = rel_x in (6, 13, 20)
        is_sear = ((x + y // 2) in (25, 30, 35, 40)) and (-0.55 < ny < 0.65)
        if is_cord:
            return straw[5] if ny < -0.20 else (straw[3] if ny < 0.35 else straw[1])
        if is_sear:
            return aka[1] if ny < 0.1 else aka[0]
        # Sprig of prehistoric wild rosemary/fern tucked under center sinew cord!
        if ny < -0.15 and (29 <= x <= 32) and (8 <= y <= 11) and ((x + y) % 2 == 0):
            return foliage[4] if y <= 9 else foliage[2]
        # Crispy honey-amber glazed 3/4 top plane vs juicy seared front & fire-lit belly
        if ny < -0.42:
            return rooft[6] if (-0.50 < nx < 0.20) else orange[4]
        if ny < -0.08:
            if -0.55 < nx < 0.25 and ((x * 3 + y) % 7 == 0):
                return rooft[6]
            return orange[4] if nx < 0.22 else aka[5]
        if ny < 0.32:
            return red[3] if nx < 0.30 else aka[4]
        if ny < 0.65:
            return aka[2] if nx > 0.20 else maple[3]
        return orange[3] if (-0.45 < nx < 0.45) else aka[1]

    cv.fill_polygon(haunch_pts, _haunch_shader)
    cv.stroke_polygon(haunch_pts, aka[0])

    # Sizzling fat glaze highlights & dripping amber droplets above flames
    for gx, gy in [(25, 8), (26, 8), (30, 7), (35, 8)]:
        cv.px(gx, gy, rooft[6])
    for dx_drop, dy_drop in [(28, 24), (34, 25), (18, 22), (46, 21)]:
        cv.px(dx_drop, dy_drop, orange[5])

    # Foreground Prop (drawn LAST so unoccluded): Earthenware Glaze Pot & Bone Herb Brush (x=10..18, y=37..45)
    def _pot_body(_x: int, _y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.82:
            return maple[0]
        if ny < -0.25 and nx < 0.2:
            return rooft[5]
        if nx < -0.15:
            return rooft[4]
        return maple[3] if nx < 0.30 else maple[1]

    cv.fill_ellipse(14.0, 41.5, 4.2, 3.4, _pot_body)
    # 3/4 open mouth rim filled with golden herb-fat glaze
    cv.hline(11, 17, 38, maple[0])
    cv.hline(11, 17, 39, rooft[4])
    cv.hline(12, 16, 39, orange[4])
    cv.px(11, 39, maple[0])
    cv.px(17, 39, maple[0])
    # Bone-handled fern basting brush resting in pot mouth
    cv.line(14, 38, 18, 34, cream[5])
    cv.line(15, 38, 19, 35, cream[2])
    cv.px(18, 34, white[6])
    cv.px(13, 38, foliage[3])


def build_roasting_spit_fire(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_hearth_ring_and_embers(cv, pal)
    _draw_spit_posts_haunch_and_basting_pot(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. pr-f18-prop-hide-stretching-frame.png (3x3 tiles = 48x48px, type: "prop")
#    Lashed Sapling A-Frame Tanning Rack stretching a spotted saber-cat pelt
#    with taut sinew eyelets, bottleneck oil gourd & hafted obsidian scraper.
# ===========================================================================


def _draw_sapling_aframe_rack(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    straw = pal.ramp("straw")
    asph = pal.ramp("asphalt")
    stone = pal.ramp("stone")

    # Grounded 2-tone contact shadow for main frame, rear A-struts & foreground tools
    cv.contact_shadow_ellipse(24.0, 39.5, 20.5, 5.8, asph[0], asph[1])
    cv.contact_shadow_ellipse(14.0, 34.5, 4.5, 2.2, asph[0], asph[1])
    cv.contact_shadow_ellipse(34.0, 34.5, 4.5, 2.2, asph[0], asph[1])

    # Rear diagonal A-frame support struts + staked pegs (true 3/4 depth behind hide)
    for x_top, x_bot in [(9, 15), (38, 32)]:
        for dy in range(0, 28):
            y = 8 + dy
            cx = int(round(x_top + (x_bot - x_top) * (dy / 27.0)))
            cv.px(cx - 1, y, wood[0])
            cv.px(cx, y, wood[3])
            cv.px(cx + 1, y, wood[1])
            cv.px(cx + 2, y, wood[0])
        cv.vline(x_bot + 1, 32, 35, cedar[4])
        cv.px(x_bot + 1, 31, straw[4])

    # Stone footing wedges at base of main front uprights
    cv.draw_cobble_34(6.5, 40.2, 2.8, 2.0, stone)
    cv.draw_cobble_34(41.2, 40.2, 2.8, 2.0, stone)

    # Lower horizontal sapling crossbar (x=4..43, y=34..37)
    for x in range(4, 44):
        if x in (4, 43):
            cv.vline(x, 34, 37, wood[0])
        else:
            cv.px(x, 34, wood[0])
            cv.px(x, 35, cedar[5] if (x % 6 != 0) else cedar[4])
            cv.px(x, 36, cedar[2])
            cv.px(x, 37, wood[0])

    # Left & Right main sapling upright poles with natural bark ring knots
    for side, x_base, x_apex in [(-1, 7, 9), (1, 40, 38)]:
        for y in range(4, 42):
            u = (41 - y) / 37.0
            cx = int(round(x_base + (x_apex - x_base) * u))
            is_knot = y in (15, 26)
            cv.px(cx - 2, y, wood[0])
            cv.px(cx - 1, y, cedar[3] if is_knot else (cedar[5] if side < 0 else cedar[4]))
            cv.px(cx, y, wood[2] if is_knot else cedar[3])
            cv.px(cx + 1, y, wood[1])
            cv.px(cx + 2, y, wood[0])
        cv.hline(x_apex - 1, x_apex + 1, 3, wood[0])
        cv.hline(x_apex - 1, x_apex + 1, 4, cedar[6])

    # Upper horizontal sapling crossbar with sunlit 3/4 top cylinder highlight (x=4..43, y=6..9)
    for x in range(4, 44):
        if x in (4, 43):
            cv.vline(x, 6, 9, wood[0])
            cv.px(x, 7, cedar[5])
        else:
            cv.px(x, 6, wood[0])
            cv.px(x, 7, cedar[6] if (x % 7 != 0) else cedar[5])
            cv.px(x, 8, cedar[3])
            cv.px(x, 9, wood[0])

    # Crisscross rawhide/sinew corner lashings at all 4 sapling intersections
    for lx, ly in [(9, 8), (38, 8), (7, 35), (40, 35)]:
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 or abs(dy) == 2:
                    cv.px(lx + dx, ly + dy, straw[1])
                elif (dx + dy) % 2 == 0:
                    cv.px(lx + dx, ly + dy, straw[5])
                else:
                    cv.px(lx + dx, ly + dy, straw[3])


def _draw_stretched_pelt_and_tools(cv: PixelCanvas, pal: PaletteBank) -> None:
    cha = pal.ramp("cha")
    fwood = pal.ramp("floorwood")
    dwood = pal.ramp("darkwood")
    cream = pal.ramp("cream")
    straw = pal.ramp("straw")
    rooft = pal.ramp("rooftile")
    orange = pal.ramp("orange")
    kuro = pal.ramp("kuro")
    glass = pal.ramp("glass")
    cwhite = pal.ramp("coolwhite")
    cedar = pal.ramp("cedar")
    wood = pal.ramp("wood")

    # 12 taut rawhide tension cords pulling pelt eyelets outward to sapling frame
    eyelets_and_anchors = [
        ((14, 13), (11, 9)),
        ((20, 12), (19, 9)),
        ((27, 12), (28, 9)),
        ((33, 13), (36, 9)),
        ((14, 19), (9, 18)),
        ((14, 26), (8, 27)),
        ((33, 19), (38, 18)),
        ((33, 26), (39, 27)),
        ((14, 31), (10, 34)),
        ((20, 32), (19, 34)),
        ((27, 32), (28, 34)),
        ((33, 31), (37, 34)),
    ]
    for (ex, ey), (ax, ay) in eyelets_and_anchors:
        cv.line(ex, ey, ax, ay, straw[4])
        cv.px(ax, ay, straw[5])

    # Stretched Saber-Cat Pelt polygon with 4 corner leg tabs, neck crown & tufted tail
    pelt_poly = [
        (21, 11), (26, 11),
        (29, 13), (34, 12), (35, 15),
        (32, 19), (33, 25),
        (35, 29), (34, 32), (29, 31),
        (25, 32), (24, 34), (22, 32),
        (18, 31), (13, 32), (12, 29),
        (14, 25), (15, 19),
        (12, 15), (13, 12), (18, 13),
    ]

    # Smooth continuous radial/spine fur shading (zero rectangular quadrant splits or checkerboards!)
    def _pelt_base_shader(x: int, y: int) -> RGBA:
        dx = x - 23.5
        dy = y - 21.5
        # Pale cream belly/edge skin along outer scalloped margin
        if abs(dx) > 8.6 or abs(dy) > 9.0:
            return cream[5] if (dx + dy < 0.0) else cream[3]
        # Rich dark-russet dorsal spine stripe down center (abs(dx) <= 1.6)
        if abs(dx) <= 1.5 and 13 <= y <= 31:
            return cha[3] if y > 20 else cha[4]
        # Smooth diagonal top-left sunlight gradient across golden-tawny fur
        lit = -0.55 * (dx / 9.0) - 0.65 * (dy / 9.5)
        if lit > 0.28:
            return cha[7]
        if lit > -0.08:
            return cha[6]
        if lit > -0.38:
            return fwood[4]
        return cha[5]

    cv.fill_polygon(pelt_poly, _pelt_base_shader)

    # Stamp organic C-shaped & irregular saber-cat rosettes (not 3x3 square boxes!)
    organic_rosettes = [
        (18, 16, [(0, -1), (-1, 0), (1, 0), (0, 1)]),
        (28, 16, [(0, -1), (1, 0), (0, 1), (-1, 1)]),
        (19, 21, [(-1, -1), (0, -1), (-1, 0), (1, 1)]),
        (27, 21, [(0, -1), (1, -1), (1, 0), (-1, 1)]),
        (18, 26, [(-1, 0), (0, 1), (1, 0), (0, -1)]),
        (29, 26, [(0, -1), (1, 0), (0, 1)]),
        (21, 28, [(-1, 0), (0, 1)]),
        (26, 28, [(1, 0), (0, 1)]),
    ]
    for rx, ry, offsets in organic_rosettes:
        cv.px(rx, ry, fwood[3])
        for ox, oy in offsets:
            cv.px(rx + ox, ry + oy, dwood[1] if oy >= 0 else cha[1])

    # Crisp dark-hide contour & punched eyelet highlights
    cv.stroke_polygon(pelt_poly, cha[0])
    for (ex, ey), _ in eyelets_and_anchors:
        cv.px(ex, ey, cream[6])

    # Front-Left Prop: Tied Bottleneck Tanning-Oil Calabash Gourd (x=4..12, y=36..45)
    cv.fill_ellipse(8.0, 41.5, 3.8, 3.2, lambda _x, _y, nx, ny: (
        cha[0] if math.hypot(nx, ny) > 0.82 else (
            rooft[6] if (nx < -0.15 and ny < -0.15) else (
                rooft[5] if (nx + ny < 0.2) else (rooft[4] if nx < 0.35 else rooft[2])
            )
        )
    ))
    cv.fill_ellipse(8.0, 37.8, 2.3, 2.0, lambda _x, _y, nx, ny: (
        cha[0] if math.hypot(nx, ny) > 0.80 else (orange[4] if nx < 0.1 else rooft[4])
    ))
    cv.hline(6, 10, 39, straw[4])
    cv.px(8, 35, wood[2])
    cv.px(8, 36, cedar[5])

    # Front-Right Prop: Cedar Scraping Block + Hafted Obsidian Hide-Scraper (x=31..44, y=37..45)
    cv.rect(31, 38, 43, 40, cedar[5])
    cv.hline(31, 43, 37, wood[0])
    cv.vline(31, 38, 44, wood[0])
    cv.vline(43, 38, 44, wood[0])
    cv.rect(32, 41, 42, 43, cedar[2])
    cv.hline(31, 43, 44, wood[0])
    for gx in (34, 37, 40):
        cv.vline(gx, 41, 43, wood[1])

    # Bone-handled hafted obsidian end-scraper resting across block top
    cv.line(33, 40, 38, 38, cream[6])
    cv.line(33, 41, 38, 39, cream[3])
    cv.rect(38, 37, 39, 39, straw[4])
    cv.rect(40, 36, 43, 39, kuro[0])
    cv.rect(40, 37, 42, 38, kuro[2])
    cv.px(40, 36, glass[5])
    cv.px(41, 37, cwhite[5])


def build_hide_stretching_frame(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_sapling_aframe_rack(cv, pal)
    _draw_stretched_pelt_and_tools(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. pr-f18-prop-spear-club-rack.png (4x2 tiles = 64x32px, type: "prop")
#    Bone-and-Driftwood Hunter Weapon Rack holding glossy obsidian-tipped
#    spears, toothed jawbone war-clubs, basalt mace & painted hide shields.
# ===========================================================================


def _draw_driftwood_bone_rack(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cream = pal.ramp("cream")
    straw = pal.ramp("straw")
    asph = pal.ramp("asphalt")

    # Grounded 2-tone contact shadow across full rack & leaning shields
    cv.contact_shadow_ellipse(32.0, 26.5, 28.5, 4.3, asph[0], asph[1])
    cv.contact_shadow_ellipse(52.5, 27.8, 8.2, 3.0, asph[0], asph[1])

    # 3/4 Slotted Lower Base Trough (x=8..55, y=20..26) — clear sunlit top plane + slot + front face
    cv.hline(8, 55, 20, wood[0])
    for y in range(21, 24):
        for x in range(9, 55):
            if y == 22 and 11 <= x <= 52:
                cv.px(x, y, wood[1] if (x % 6 != 0) else wood[2])
            else:
                cv.px(x, y, cedar[5] if y == 21 else cedar[4])
    for x in range(8, 56):
        cv.px(x, 24, cedar[2] if (x % 7 != 0) else wood[1])
        cv.px(x, 25, wood[1])
        cv.px(x, 26, wood[0])
    cv.vline(8, 20, 26, wood[0])
    cv.vline(55, 20, 26, wood[0])

    # Upper Notched Driftwood Cross-Rail (x=7..56, y=10..13) with sunlit 3/4 top edge
    cv.hline(7, 56, 10, wood[0])
    for x in range(8, 56):
        is_notch = x in (15, 21, 27, 33, 39, 45)
        cv.px(x, 11, wood[1] if is_notch else cedar[5])
        cv.px(x, 12, cedar[2] if is_notch else cedar[3])
        cv.px(x, 13, wood[0])
    cv.vline(7, 10, 13, wood[0])
    cv.vline(56, 10, 13, wood[0])

    # Left & Right A-Frame Driftwood + Curved Mammoth-Rib End Uprights
    for x_center, side in [(9, -1), (54, 1)]:
        cv.line(x_center, 8, x_center - side * 3, 24, wood[2])
        cv.line(x_center + side, 8, x_center - side * 2, 24, wood[0])
        for y in range(7, 28):
            cv.px(x_center - 1, y, wood[0])
            cv.px(x_center, y, cedar[4])
            cv.px(x_center + 1, y, cedar[2])
            cv.px(x_center + 2, y, wood[0])
        cv.hline(x_center, x_center + 1, 7, cedar[6])
        # Bleached mammoth-rib brace lashed across A-frame
        for dy in range(0, 10):
            bx = x_center - side * (1 + dy // 3)
            by = 9 + dy
            cv.px(bx - side, by, cream[0])
            cv.px(bx, by, cream[5] if dy < 5 else cream[3])
            cv.px(bx + side, by, cream[0])
        cv.rect(x_center - 1, 10, x_center + 2, 12, straw[4])
        cv.hline(x_center - 1, x_center + 2, 11, straw[2])


def _draw_spears_clubs_and_shields(cv: PixelCanvas, pal: PaletteBank) -> None:
    fwood = pal.ramp("floorwood")
    cedar = pal.ramp("cedar")
    wood = pal.ramp("wood")
    cha = pal.ramp("cha")
    kuro = pal.ramp("kuro")
    glass = pal.ramp("glass")
    cwhite = pal.ramp("coolwhite")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    straw = pal.ramp("straw")
    aka = pal.ramp("aka")
    stone = pal.ramp("stone")

    # 4 Sleek Chipped-Obsidian Hunting Spears (tapered razor points, not bulbous circles!)
    spear_specs = [
        (15, 1, True),
        (21, 0, False),
        (27, 1, True),
        (33, 2, False),
    ]
    for sx, tip_y, has_feather in spear_specs:
        # Hardwood shaft descending into slotted base trough
        for y in range(tip_y + 8, 25):
            cv.px(sx - 1, y, wood[0])
            cv.px(sx, y, fwood[4] if (y % 5 != 0) else aka[4])
            cv.px(sx + 1, y, wood[1])
        # Sinew socket binding + optional raptor feather fetish
        hy = tip_y + 7
        cv.hline(sx - 1, sx + 1, hy, straw[5])
        cv.hline(sx - 1, sx + 1, hy + 1, aka[4])
        if has_feather:
            cv.line(sx - 2, hy + 1, sx - 4, hy + 4, cream[5])
            cv.px(sx - 4, hy + 5, aka[3])
            cv.px(sx - 3, hy + 3, cream[2])

        # Sleek 7px-tall leaf-shaped obsidian spearhead with [0] dark border & glassy ridge
        widths = [0, 0, 1, 1, 2, 2, 1]
        for dy, hw in enumerate(widths):
            y = tip_y + dy
            if hw == 0:
                cv.px(sx, y, cwhite[5] if dy == 0 else glass[5])
                if dy == 1:
                    cv.px(sx + 1, y, kuro[0])
            else:
                for dx in range(-hw, hw + 1):
                    if dx == hw:
                        col = kuro[0]
                    elif dx == -hw:
                        col = kuro[0] if dy >= 5 else glass[4]
                    elif dx == 0:
                        col = cwhite[5] if dy == 3 else kuro[5]
                    else:
                        col = kuro[1]
                    cv.px(sx + dx, y, col)

    # Weapon 5 (x=39): Toothed Prehistoric Mandible Jawbone War-Club (crisp cream[0] contour!)
    for y in range(12, 25):
        cv.px(38, y, cha[0])
        cv.px(39, y, cha[5] if y % 3 != 0 else straw[4])
        cv.px(40, y, cha[2])
        cv.px(41, y, cha[0])
    jaw_pts = [(38, 12), (41, 11), (41, 5), (38, 3), (35, 5), (35, 9), (37, 11)]
    cv.fill_polygon(jaw_pts, lambda x, y: (
        white[6] if (x in (37, 38) and y <= 6) else (cream[5] if x <= 39 and y <= 9 else cream[3])
    ))
    cv.stroke_polygon(jaw_pts, cream[0])
    # Sharp white canine & molar teeth jutting left from mandible
    for fy in (5, 7, 9):
        cv.px(34, fy, white[6])
        cv.px(35, fy, cream[4])
        cv.px(34, fy + 1, cream[0])
    cv.hline(38, 40, 12, aka[4])

    # Weapon 6 (x=45): Grooved Basalt Skull-Cracker Mace
    for y in range(11, 25):
        cv.px(44, y, wood[0])
        cv.px(45, y, cedar[4])
        cv.px(46, y, wood[1])
    cv.draw_cobble_34(45.2, 7.6, 3.8, 2.9, stone)
    cv.vline(45, 5, 10, aka[4])
    cv.hline(43, 47, 8, straw[4])

    # Helper to draw a 3/4 oval stretched-hide clan buckler shield
    def _draw_hide_shield(cx: float, cy: float, rx: float, ry: float) -> None:
        def _sh(x: int, y: int, nx: float, ny: float) -> RGBA:
            d = math.hypot(nx, ny)
            if d > 0.85:
                return cha[0]
            if d > 0.69:
                return straw[5] if ((x + y) % 2 == 0) else cha[3]
            if d < 0.25:
                return white[6] if (nx < 0 and ny < 0) else cream[4]
            chev = abs(abs(x - int(round(cx))) - abs(y - int(round(cy))))
            if chev <= 1 and d < 0.63:
                return aka[4] if ny < 0 else aka[2]
            return cream[4] if (nx + ny < 0.0) else straw[3]

        cv.fill_ellipse(cx, cy, rx, ry, _sh)

    _draw_hide_shield(8.5, 22.0, 5.2, 6.2)
    _draw_hide_shield(52.5, 20.5, 7.2, 8.2)


def build_spear_club_rack(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 32)
    _draw_driftwood_bone_rack(cv, pal)
    _draw_spears_clubs_and_shields(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. pr-f18-prop-totem-pole-triad.png (3x5 tiles = 48x80px, type: "prop")
#    Carved & Red-Ochre Painted Clan Totem Pole (outspread pterodactyl wings +
#    snarling saber-fang face + mammoth tusk base) flanked by bone torches.
# ===========================================================================


def _draw_totem_plinth_and_mammoth_base(cv: PixelCanvas, pal: PaletteBank) -> None:
    stone = pal.ramp("stone")
    flag = pal.ramp("flagstone")
    asph = pal.ramp("asphalt")
    cedar = pal.ramp("cedar")
    wood = pal.ramp("wood")
    cha = pal.ramp("cha")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    aka = pal.ramp("aka")
    teal = pal.ramp("teal")

    # Grounded 2-tone contact shadow for ritual stone cairn + flanking bone torches
    cv.contact_shadow_ellipse(24.0, 71.5, 20.8, 6.2, asph[0], asph[1])

    # Stepped Basalt Ritual Plinth (x=9..38, y=59..73) with 3/4 octagonal top slab
    plinth_top = [(13, 59), (34, 59), (38, 63), (34, 66), (13, 66), (9, 63)]
    cv.fill_polygon(plinth_top, lambda x, y: (
        stone[0] if y == 59 else (stone[5] if y <= 62 and x < 30 else stone[4])
    ))
    cv.stroke_polygon(plinth_top, stone[0])
    for y in range(64, 74):
        x0 = 9 if y < 71 else 10
        x1 = 38 if y < 71 else 37
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 73:
                cv.px(x, y, stone[0])
            elif y == 66:
                cv.px(x, y, aka[4] if (x % 3 == 0) else stone[2])
            elif y == 69 or ((x + (y // 3) * 4) % 7 == 0):
                cv.px(x, y, stone[1])
            else:
                cv.px(x, y, flag[3] if x < 24 else flag[2])

    # Tier 1 (Bottom, y=42..63): Carved Mammoth Ancestor Trunk Base (x=15..32)
    for y in range(42, 64):
        for x in range(15, 33):
            if x in (15, 32) or y == 63:
                cv.px(x, y, wood[0])
            elif y in (42, 43):
                cv.px(x, y, cedar[5] if y == 42 else aka[3])
            elif y in (60, 61):
                cv.px(x, y, cream[5] if ((x + y) % 2 == 0) else aka[3])
            else:
                dist = x - 23.5
                if (x in (17, 30)) and (y % 4 == 0):
                    cv.px(x, y, wood[2])  # vertical adze-carved wood grain flutes
                elif dist < -4.5:
                    cv.px(x, y, cedar[4])
                elif dist < 2.5:
                    cv.px(x, y, cedar[3])
                elif dist < 6.0:
                    cv.px(x, y, cedar[2])
                else:
                    cv.px(x, y, wood[1])

    # Mammoth turquoise-inlaid eyes (y=47..49) + carved brow ridges
    for ex in (18, 27):
        cv.rect(ex, 46, ex + 2, 46, cha[5])
        cv.rect(ex, 47, ex + 2, 49, wood[0])
        cv.px(ex + 1, 48, teal[4])
        cv.px(ex, 47, teal[5])

    # Central sculpted mammoth trunk with horizontal wrinkle rings (x=21..26, y=47..62)
    for y in range(47, 63):
        cv.px(21, y, wood[0])
        cv.px(22, y, cha[5] if (y % 2 == 0) else cha[4])
        cv.px(23, y, cha[4] if (y % 2 == 0) else cha[3])
        cv.px(24, y, cha[3])
        cv.px(25, y, wood[1])
        cv.px(26, y, wood[0])
    cv.rect(22, 60, 25, 62, aka[3])
    cv.px(23, 61, wood[0])

    # Smooth 3/4 Sweeping Ivory Mammoth Tusks (kept cleanly inside x=10..19 & x=28..37 away from torches!)
    for side in (-1, 1):
        bx = 19.5 if side < 0 else 27.5
        tusk_samples: list[tuple[float, float, float]] = []
        for s in range(18):
            u = s / 17.0
            cx = bx + side * (u * 8.2)
            cy = 54.8 + math.sin(u * math.pi * 0.88) * 3.6 - (u ** 1.7) * 5.8
            rad = 2.15 * (1.0 - 0.48 * u)
            tusk_samples.append((cx, cy, rad))
        cv.draw_ivory_curve(tusk_samples, cream, white, aka, band_idx=(12, 14))


def _draw_saber_face_pterodactyl_wings_and_torches(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cha = pal.ramp("cha")
    fwood = pal.ramp("floorwood")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    orange = pal.ramp("orange")
    rooft = pal.ramp("rooftile")
    straw = pal.ramp("straw")
    dwood = pal.ramp("darkwood")
    stone = pal.ramp("stone")

    # Tier 2 (Middle, y=24..41): Snarling Red-Ochre Painted Saber-Fang Visage (x=15..32)
    for y in range(24, 42):
        for x in range(15, 33):
            if x in (15, 32):
                cv.px(x, y, wood[0])
            elif y in (24, 25):
                cv.px(x, y, cedar[6] if y == 24 else aka[4])
            else:
                in_mask = 26 <= y <= 33 and (17 <= x <= 30)
                # Carved tribal cheek-scar chevrons
                is_cheek_carve = y in (31, 32) and x in (17, 18, 29, 30) and ((x + y) % 2 == 0)
                if is_cheek_carve:
                    cv.px(x, y, cream[5])
                elif in_mask:
                    cv.px(x, y, aka[4] if x < 24 else aka[3])
                else:
                    cv.px(x, y, fwood[4] if x < 24 else fwood[2])

    # Carved predator ear tufts jutting at y=22..25
    for ex0, ex1 in [(15, 18), (29, 32)]:
        cv.rect(ex0, 23, ex1, 25, cha[4])
        cv.px((ex0 + ex1) // 2, 22, aka[4])
        cv.vline(ex0, 23, 25, wood[0])
        cv.vline(ex1, 23, 25, wood[0])

    # Fierce amber-painted eyes + sculpted snout + snarling mouth cavity
    for ex in (18, 27):
        cv.rect(ex, 28, ex + 2, 30, wood[0])
        cv.px(ex + 1, 29, orange[5])
        cv.px(ex, 28, rooft[6])
    cv.rect(22, 30, 25, 34, cha[5])
    cv.hline(22, 25, 34, aka[2])
    cv.px(22, 33, wood[0])
    cv.px(25, 33, wood[0])

    cv.rect(18, 35, 29, 39, aka[0])
    for tx in (20, 22, 25, 27):
        cv.px(tx, 36, cream[5])
        cv.px(tx, 38, cream[4])

    # Pair of Long Ivory Saber-Canines jutting downward over Tier 1 brow (y=35..45)
    for fx in (18, 28):
        for dy in range(0, 10):
            y = 35 + dy
            if dy < 7:
                cv.px(fx - 1, y, cream[0])
                cv.px(fx, y, white[6])
                cv.px(fx + 1, y, cream[4])
                cv.px(fx + 2, y, cream[0])
            else:
                cv.px(fx, y, white[5] if dy == 7 else cream[4])
                cv.px(fx + 1, y, cream[0])

    # Tier 3 (Top, y=3..23): Outspread Pterodactyl Wings, Wing-Claws & Cranial Crest
    for side in (-1, 1):
        wing_pts = [
            (24 + side * 6, 11),
            (24 + side * 13, 7),
            (24 + side * 21, 9),
            (24 + side * 20, 16),
            (24 + side * 16, 20),
            (24 + side * 11, 19),
            (24 + side * 6, 22),
        ]

        def _wing_shader(x: int, y: int, s: int = side) -> RGBA:
            dist = abs(x - 24)
            if y <= 10 + (1 if dist > 16 else 0):
                return cedar[6] if s < 0 else cedar[5]
            if y == 11 + (1 if dist > 16 else 0):
                return straw[5]
            rib = (dist + y) % 5
            if rib == 0:
                return wood[1]
            if (dist // 3) % 2 == 0 and y <= 17:
                return aka[4] if s < 0 else aka[3]
            return cream[4] if y <= 16 else cha[3]

        cv.fill_polygon(wing_pts, _wing_shader)
        cv.stroke_polygon(wing_pts, wood[0])
        # Carved ivory wing-thumb claw at upper wing bend (x=24+side*13, y=5..7)
        claw_x = 24 + side * 13
        cv.px(claw_x, 6, white[6])
        cv.px(claw_x + side, 6, cream[0])
        # Hanging bone & feather fetish beneath inner wing
        fx_hang = 24 + side * 12
        cv.vline(fx_hang, 20, 25, straw[4])
        cv.vline(fx_hang, 24, 27, cream[5])
        cv.px(fx_hang + side, 26, aka[4])

    # Central Pterodactyl Head, High Cranial Crest & Forward-Jutting Toothed Beak
    head_pts = [(24, 3), (28, 6), (30, 12), (29, 23), (18, 23), (17, 12), (19, 6)]
    cv.fill_polygon(head_pts, lambda x, y: (
        aka[5] if y <= 8 and x <= 25 else (
            aka[3] if y <= 10 else (cedar[5] if x < 24 else cedar[3])
        )
    ))
    cv.stroke_polygon(head_pts, wood[0])

    cv.px(20, 11, orange[5])
    cv.px(27, 11, orange[5])
    for y in range(10, 22):
        hw = 2 if y < 17 else (1 if y < 20 else 0)
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw and hw > 0:
                col = aka[0]
            elif y < 15:
                col = rooft[6] if dx <= 0 else rooft[4]
            else:
                col = orange[4] if dx <= 0 else aka[4]
            cv.px(24 + dx, y, col)
    cv.px(21, 15, white[6])
    cv.px(27, 15, white[5])

    # Flanking Flaming Mammoth-Bone Standing Torches (x=5 & x=42, cleanly separated from tusks!)
    for tx in (5, 42):
        cv.draw_cobble_34(float(tx), 71.5, 3.3, 2.2, stone)
        for y in range(50, 71):
            cv.px(tx - 1, y, cream[0])
            cv.px(tx, y, cream[5] if (y % 5 != 0) else aka[3])
            cv.px(tx + 1, y, cream[3])
            cv.px(tx + 2, y, cream[0])
        cv.rect(tx - 2, 47, tx + 3, 50, dwood[1])
        cv.hline(tx - 2, tx + 3, 46, straw[4])
        cv.hline(tx - 1, tx + 2, 47, orange[3])
        for fy in range(38, 47):
            u = (46 - fy) / 8.0
            hw = 2 if u < 0.45 else (1 if u < 0.80 else 0)
            shift = 1 if (fy in (40, 41) and tx < 24) else (-1 if (fy in (40, 41) and tx > 24) else 0)
            for dx in range(-hw, hw + 1):
                if abs(dx) == hw and hw > 0:
                    col = red[3]
                elif dx == 0 and u < 0.55:
                    col = rooft[6]
                else:
                    col = orange[5] if u < 0.65 else orange[4]
                cv.px(tx + shift + dx, fy, col)


def build_totem_pole_triad(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 80)
    _draw_totem_plinth_and_mammoth_base(cv, pal)
    _draw_saber_face_pterodactyl_wings_and_torches(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. pr-f18-prop-flint-knapping-anvil.png (3x2 tiles = 48x32px, type: "prop")
#    Columnar Basalt Boulder Knapping Block surrounded by glossy black obsidian
#    cores, deer-antler billet hammer, hide debitage mat & woven flake basket.
# ===========================================================================


def _draw_hide_mat_and_basalt_anvil(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    stone = pal.ramp("stone")
    pave = pal.ramp("pavement")
    straw = pal.ramp("straw")
    cream = pal.ramp("cream")
    cha = pal.ramp("cha")
    kuro = pal.ramp("kuro")
    glass = pal.ramp("glass")

    # Grounded 2-tone contact shadows under hide mat, basalt anvil & woven basket
    cv.contact_shadow_ellipse(24.0, 24.0, 20.8, 6.0, asph[0], asph[1])
    cv.contact_shadow_ellipse(38.8, 23.0, 7.2, 4.5, asph[0], asph[1])

    # Spread Rawhide Debitage Catch-Mat on front-left ground (x=3..29, y=17..29)
    mat_pts = [(7, 18), (20, 17), (29, 20), (27, 27), (16, 29), (5, 27), (3, 22)]
    cv.fill_polygon(mat_pts, lambda x, y: (
        straw[4] if (x + y < 41 and (x * 3 + y) % 6 != 0) else (cream[3] if x < 16 else straw[3])
    ))
    cv.stroke_polygon(mat_pts, cha[0])

    # Scattered razor-sharp obsidian debitage splinters on the hide mat
    for fx, fy, fcol in [
        (11, 25, kuro[1]), (12, 25, glass[5]),
        (15, 26, kuro[0]), (16, 26, kuro[5]),
        (19, 27, kuro[1]), (20, 26, glass[6]),
        (23, 25, kuro[2]), (8, 23, kuro[5]),
    ]:
        cv.px(fx, fy, fcol)

    # Central Columnar-Basalt Knapping Anvil Block (x=13..32, y=4..23)
    anvil_top = [(16, 4), (29, 4), (32, 8), (30, 13), (15, 13), (13, 8)]

    def _anvil_top_shader(x: int, y: int) -> RGBA:
        dist_pit = math.hypot((x - 22.5) / 5.5, (y - 8.5) / 2.8)
        if dist_pit < 0.55:
            return pave[3] if ((x + y) % 2 == 0) else stone[3]
        if y == 5 or x <= 16:
            return stone[5]
        return stone[4] if x < 28 else pave[4]

    cv.fill_polygon(anvil_top, _anvil_top_shader)

    anvil_front = [(13, 8), (15, 13), (30, 13), (32, 8), (32, 19), (29, 23), (16, 23), (13, 19)]

    def _anvil_front_shader(x: int, y: int) -> RGBA:
        if y == 13:
            return stone[5] if x < 25 else stone[4]
        if x < 18:
            return stone[3] if y < 19 else stone[2]
        if x in (18, 26):
            return stone[1]
        if x < 26:
            return pave[2] if y < 20 else pave[1]
        return asph[2] if y < 18 else asph[1]

    cv.fill_polygon(anvil_front, _anvil_front_shader)
    outer_anvil = [(16, 4), (29, 4), (32, 8), (32, 19), (29, 23), (16, 23), (13, 19), (13, 8)]
    cv.stroke_polygon(outer_anvil, stone[0])


def _draw_obsidian_cores_antler_and_basket(cv: PixelCanvas, pal: PaletteBank) -> None:
    kuro = pal.ramp("kuro")
    glass = pal.ramp("glass")
    cwhite = pal.ramp("coolwhite")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    yellow = pal.ramp("yellow")
    cha = pal.ramp("cha")
    cedar = pal.ramp("cedar")
    straw = pal.ramp("straw")
    fwood = pal.ramp("floorwood")
    aka = pal.ramp("aka")

    # Atop the Anvil 1: Half-knapped glossy black obsidian biface spear-core (x=16..23, y=7..11)
    core_pts = [(16, 9), (18, 7), (22, 7), (23, 9), (21, 11), (17, 11)]
    cv.fill_polygon(core_pts, lambda x, y: (
        glass[5] if (x in (18, 19) and y == 8) else (kuro[5] if (x == 20 and y == 8) else kuro[1])
    ))
    cv.stroke_polygon(core_pts, kuro[0])
    cv.px(18, 8, cwhite[5])
    cv.px(19, 8, glass[6])

    # Atop the Anvil 2: Curved Deer-Antler Billet Hammer (x=24..30, y=6..11)
    cv.line(24, 10, 29, 7, cream[5])
    cv.line(24, 11, 29, 8, yellow[3])
    cv.px(30, 7, cha[3])
    cv.px(30, 8, cha[1])
    cv.line(26, 8, 25, 6, white[6])

    # Left Ground Cluster: Clean Faceted Glossy Black Obsidian Nodule (crisp glassy conchoidal planes!)
    obs_pts = [(6, 14), (11, 14), (13, 17), (12, 22), (7, 23), (4, 20), (4, 16)]

    def _obs_nodule(x: int, y: int) -> RGBA:
        # Upper-left sunlit glassy fracture plane
        if y <= 17 and x <= 9:
            return glass[5] if y == 15 else kuro[5]
        # Mid-right secondary dark mirror facet
        if 17 < y <= 20 and 7 <= x <= 10:
            return kuro[2]
        return kuro[1] if x < 10 else kuro[0]

    cv.fill_polygon(obs_pts, _obs_nodule)
    cv.stroke_polygon(obs_pts, kuro[0])
    # Crisp 2px specular rim glint on obsidian fracture ridge (no dotted staircase!)
    cv.hline(6, 8, 15, cwhite[5])
    cv.hline(7, 9, 16, glass[5])
    cv.px(9, 18, glass[4])

    # Rounded Tan Quartzite Hammerstone beside obsidian nodule (x=9..15, y=21..26)
    cv.fill_ellipse(12.2, 23.6, 3.0, 2.3, lambda _x, _y, nx, ny: (
        cha[0] if math.hypot(nx, ny) > 0.80 else (cedar[6] if (nx + ny < -0.2) else cedar[4])
    ))

    # Right Ground Cluster: Smooth Cylindrical-Shaded Coiled Reed Basket (x=32..45, y=11..26)
    def _basket_body(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.86:
            return cha[0]
        is_coil = (y % 2 == 0)
        if nx < -0.35:
            return straw[5] if is_coil else fwood[4]
        if nx < 0.25:
            return straw[4] if is_coil else fwood[3]
        return fwood[3] if is_coil else fwood[1]

    cv.fill_ellipse(38.5, 20.2, 6.5, 5.8, _basket_body)

    def _basket_top(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.86:
            return cha[0]
        if d > 0.63:
            return straw[5] if ((x + y) % 2 == 0) else straw[3]
        return fwood[1]

    cv.fill_ellipse(38.5, 14.2, 6.3, 3.2, _basket_top)

    # Three distinct knapped obsidian blades + red-ochre pitch stick arranged cleanly in basket mouth
    for tip_x, tip_y in [(36, 11), (39, 10), (41, 12)]:
        cv.px(tip_x, tip_y, cwhite[5])
        cv.hline(tip_x - 1, tip_x + 1, tip_y + 1, kuro[1])
        cv.px(tip_x - 1, tip_y + 1, glass[5])
        cv.hline(tip_x - 1, tip_x + 1, tip_y + 2, kuro[0])
    cv.line(41, 14, 43, 12, aka[4])
    cv.px(43, 12, aka[5])


def build_flint_knapping_anvil(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    _draw_hide_mat_and_basalt_anvil(cv, pal)
    _draw_obsidian_cores_antler_and_basket(cv, pal)
    return cv.to_image()


# ===========================================================================
# 6. pr-f18-prop-mammoth-war-drum.png (3x3 tiles = 48x48px, type: "prop")
#    Giant Hollowed-Log & Taut Rawhide Tribal War Drum lashed to sweeping
#    bleached mammoth tusks with zigzag sinew lacing & bone drumsticks.
# ===========================================================================


def _draw_tusk_cradle_and_drum_barrel(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    stone = pal.ramp("stone")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    straw = pal.ramp("straw")
    cream = pal.ramp("cream")

    # Grounded 2-tone contact shadow spanning tusk sockets & central resonator barrel
    cv.contact_shadow_ellipse(24.0, 39.2, 20.8, 6.2, asph[0], asph[1])

    # Heavy wedged basalt base blocks & cross-beam cradle anchoring tusks (y=34..42)
    cv.draw_cobble_34(9.0, 38.5, 4.2, 2.8, stone)
    cv.draw_cobble_34(39.0, 38.5, 4.2, 2.8, stone)
    cv.rect(11, 37, 36, 39, wood[2])
    cv.hline(11, 36, 37, cedar[4])
    cv.hline(11, 36, 40, wood[0])

    # Giant Hollowed-Log Resonator Barrel (x=13..34, y=16..39)
    for y in range(16, 40):
        bulge = 1 if 22 <= y <= 32 else 0
        x0 = 13 - bulge
        x1 = 34 + bulge
        if y >= 36:
            inset = (y - 35) * 2
            x0 += inset
            x1 -= inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 39:
                cv.px(x, y, wood[0])
                continue
            nx = (x - 23.5) / 11.5
            if 35 <= y <= 37 and 21 <= x <= 26:
                cv.px(x, y, wood[0] if y == 36 else wood[1])
                continue
            if y in (31, 33):
                cv.px(x, y, aka[3] if nx < 0.25 else aka[1])
                continue
            if y == 32:
                cv.px(x, y, cream[5] if (x % 3 == 0) else aka[4])
                continue
            if (x % 4 == 0) and y > 22:
                cv.px(x, y, wood[1] if nx > 0 else cha[2])
            elif nx < -0.42:
                cv.px(x, y, cha[5])
            elif nx < 0.18:
                cv.px(x, y, cha[4])
            elif nx < 0.58:
                cv.px(x, y, cha[2])
            else:
                cv.px(x, y, wood[1])

    # Zigzag Rawhide Tension Lacing & Wooden Tuning Pegs around upper barrel (y=20..30)
    for i, px_peg in enumerate([14, 18, 22, 26, 30, 33]):
        cv.rect(px_peg - 1, 28, px_peg, 29, cedar[5])
        cv.px(px_peg, 29, wood[0])
        cv.line(px_peg, 28, px_peg - 2, 21, straw[4])
        cv.line(px_peg, 28, px_peg + 2, 21, cream[4] if i < 4 else straw[3])


def _draw_rawhide_drumhead_tusks_and_beaters(cv: PixelCanvas, pal: PaletteBank) -> None:
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    straw = pal.ramp("straw")
    yellow = pal.ramp("yellow")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    wood = pal.ramp("wood")

    # Generous 3/4 Elliptical Taut Rawhide Drumhead (cx=23.5, cy=16.2, rx=11.8, ry=5.6)
    def _drumhead_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.87:
            return cha[0]
        if d > 0.73:
            return straw[5] if ((x + y) % 2 == 0) else cha[3]
        if 0.36 <= d <= 0.52:
            return aka[4] if (nx + ny < 0.1) else aka[2]
        if d < 0.20:
            return red[3]
        if (abs(x - 24) <= 1 and 0.50 < d < 0.72) or (abs(y - 16) <= 1 and 0.50 < d < 0.72):
            return aka[3]
        if nx + ny < -0.25:
            return cream[6]
        if nx + ny < 0.25:
            return yellow[5] if (x + y) % 3 == 0 else cream[5]
        return straw[4]

    cv.fill_ellipse(23.5, 16.2, 11.8, 5.6, _drumhead_shader)

    # Diagonal Taut Sinew Suspension Ropes from Drum Collar out to Mammoth Tusks (leaves clear air gap!)
    for side in (-1, 1):
        drum_x = 12 if side < 0 else 35
        tusk_x = 5 if side < 0 else 42
        cv.line(drum_x, 19, tusk_x, 17, straw[5])
        cv.line(drum_x, 20, tusk_x, 18, cha[0])
        cv.line(drum_x, 23, tusk_x, 22, straw[4])
        cv.line(drum_x, 24, tusk_x, 23, cha[0])

    # Pair of Colossal Sweeping Bleached Ivory Mammoth Tusks framing the war drum (bright warm ivory!)
    for side in (-1, 1):
        tusk_pts: list[tuple[float, float, float]] = []
        steps = 40
        for s in range(steps + 1):
            u = s / float(steps)
            arch = math.sin(u * math.pi) * 5.0
            inward_tip = (u ** 2.5) * 3.8
            cx = 23.5 + side * (14.5 + arch - inward_tip)
            cy = 38.5 - u * 32.5
            rad = 2.65 * (1.0 - 0.58 * (u ** 1.35))
            tusk_pts.append((cx, cy, rad))
        cv.draw_ivory_curve(tusk_pts, cream, white, aka, band_idx=(31, 34))

        # Wrapped leather cuff around tusk where suspension cords tie (y=17..23) + hanging claw fetish
        cuff_x = 5 if side < 0 else 42
        cv.rect(cuff_x - 1, 17, cuff_x + 1, 22, cha[3])
        cv.hline(cuff_x - 1, cuff_x + 1, 18, straw[5])
        cv.hline(cuff_x - 1, cuff_x + 1, 21, straw[4])
        # Dangling bone & raptor-claw rattle hanging from outer tusk cuff
        rat_x = cuff_x + side * 2
        cv.vline(rat_x, 22, 26, cream[5])
        cv.px(rat_x, 27, white[6])
        cv.px(rat_x - side, 25, aka[4])

    # Drumstick 1: Heavy Bone & Hide-Wrapped Beater resting diagonally on taut drumhead
    cv.line(26, 15, 35, 19, cream[6])
    cv.line(26, 16, 35, 20, cream[2])
    cv.px(35, 19, white[6])
    cv.fill_ellipse(24.8, 14.8, 2.2, 1.9, lambda _x, _y, nx, ny: (
        cha[0] if math.hypot(nx, ny) > 0.80 else (aka[5] if nx + ny < 0 else aka[3])
    ))

    # Drumstick 2: Second Bone Mallet leaning against front-right stone & barrel
    cv.line(34, 32, 41, 43, cream[5])
    cv.line(33, 32, 40, 43, cream[2])
    cv.line(35, 32, 42, 43, cream[0])
    cv.px(41, 43, white[6])
    cv.fill_ellipse(33.8, 31.0, 2.3, 2.1, lambda _x, _y, nx, ny: (
        wood[0] if math.hypot(nx, ny) > 0.80 else (aka[5] if nx + ny < 0 else aka[3])
    ))


def build_mammoth_war_drum(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_tusk_cradle_and_drum_barrel(cv, pal)
    _draw_rawhide_drumhead_tusks_and_beaters(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("pr-f18-prop-roasting-spit-fire.png", (64, 48), build_roasting_spit_fire),
    ("pr-f18-prop-hide-stretching-frame.png", (48, 48), build_hide_stretching_frame),
    ("pr-f18-prop-spear-club-rack.png", (64, 32), build_spear_club_rack),
    ("pr-f18-prop-totem-pole-triad.png", (48, 80), build_totem_pole_triad),
    ("pr-f18-prop-flint-knapping-anvil.png", (48, 32), build_flint_knapping_anvil),
    ("pr-f18-prop-mammoth-war-drum.png", (48, 48), build_mammoth_war_drum),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f23_prehistoric_camp_") as tmp:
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
                f"[{status}] {filename:40s} {rep.width:3d}x{rep.height:<3d} "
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
            print(f"F23 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F23 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate F23 Prehistoric Outdoor Clan Camp & Hunting Props A (6 PNGs)")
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
        help="Locked JSON palette path (prehistoric.json)",
    )
    parser.add_argument(
        "--preview-4x",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = parser.parse_args(argv)
    return generate_all(args.out, args.palette, args.preview_4x)


if __name__ == "__main__":
    raise SystemExit(main())
