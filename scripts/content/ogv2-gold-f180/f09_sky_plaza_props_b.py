#!/usr/bin/env python3
"""Gold Standard 1-Pass Pixel-Art Generator — F09 (sky-island Outdoor Plaza & Relic Props B).

Produces ONLY the 6 assigned F09 sprites locked 100% to
`harness/object-gen-v2/palettes/sky-island.json` (`pv=0, av=0, #000000=0`,
zero text/letters, authentic 3/4 top-down Sky-Island plaza & relic perspective):

  1. si-f18-prop-sundial-astrolabe.png      (48x48, 3x3, type="prop")
  2. si-f18-prop-winged-valkyrie-statue.png (48x80, 3x5, type="prop")
  3. si-f18-prop-sky-notice-board.png       (48x48, 3x3, type="prop")
  4. si-f18-prop-marble-park-bench.png      (48x32, 3x2, type="prop")
  5. si-f18-prop-cargo-net-crates.png       (48x32, 3x2, type="prop")
  6. si-f18-prop-telescope-tripod.png       (32x48, 2x3, type="prop")

Anchored to Gold Standard references:
  - harness/object-gen-v2/references/mc-c-campus-bench.png
  - harness/object-gen-v2/references/mc-c-campus-scoreboard.png
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import tempfile
from pathlib import Path
from typing import Callable, Iterable, Sequence

from PIL import Image

Color = tuple[int, int, int, int]
RGB = tuple[int, int, int]
CLEAR: Color = (0, 0, 0, 0)


# ============================================================================
# Locked Palette Loader & Pixel Canvas Engine
# ============================================================================


class LockedPalette:
    """Strict wrapper around palettes/sky-island.json ramps."""

    def __init__(self, palette_path: Path) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        ramps_raw: dict[str, list[str]] = raw["ramps"]
        self.ramps: dict[str, tuple[Color, ...]] = {}
        self.allowed_rgb: set[RGB] = set()
        for name, hex_list in ramps_raw.items():
            cols: list[Color] = []
            for hx in hex_list:
                s = hx.strip()
                rgb: RGB = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
                if rgb == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 forbidden in ramp {name}")
                self.allowed_rgb.add(rgb)
                cols.append((rgb[0], rgb[1], rgb[2], 255))
            self.ramps[name] = tuple(cols)

    def c(self, ramp: str, idx: int) -> Color:
        seq = self.ramps[ramp]
        clamped = max(0, min(len(seq) - 1, idx))
        return seq[clamped]

    def ramp(self, name: str) -> tuple[Color, ...]:
        return self.ramps[name]


class PixelCanvas:
    """Deterministic integer RGBA pixel canvas with 3/4 sculpting primitives."""

    def __init__(self, width: int, height: int, pal: LockedPalette) -> None:
        if width % 16 != 0 or height % 16 != 0:
            raise ValueError(f"Dimensions {width}x{height} must be multiples of 16")
        self.w = width
        self.h = height
        self.pal = pal
        self.buf: list[Color] = [CLEAR] * (width * height)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> Color:
        if not self.in_bounds(x, y):
            return CLEAR
        return self.buf[y * self.w + x]

    def is_opaque(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.buf[y * self.w + x][3] == 255

    def px(self, x: int, y: int, col: Color | None) -> None:
        if col is None or not self.in_bounds(x, y):
            return
        if col[3] == 0:
            self.buf[y * self.w + x] = CLEAR
            return
        rgb = (col[0], col[1], col[2])
        if rgb not in self.pal.allowed_rgb:
            raise ValueError(f"RGB {rgb} at ({x},{y}) violates locked palette")
        if rgb == (0, 0, 0):
            raise ValueError(f"Pure black #000000 at ({x},{y}) is forbidden")
        self.buf[y * self.w + x] = (col[0], col[1], col[2], 255)

    def px_if_empty(self, x: int, y: int, col: Color) -> None:
        if self.in_bounds(x, y) and not self.is_opaque(x, y):
            self.px(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        """Integer Bresenham segment."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def poly(self, pts: Sequence[tuple[int, int]], col: Color) -> None:
        """Scanline-fill a closed integer polygon."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        ymin = max(0, min(ys))
        ymax = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(ymin, ymax + 1):
            sy = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= sy < y1) or (y1 <= sy < y0):
                    t = (sy - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[j] - 0.5))
                xb = int(math.floor(xs[j + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)
        for i in range(n):
            self.line(pts[i][0], pts[i][1], pts[(i + 1) % n][0], pts[(i + 1) % n][1], col)

    def stamp_rows(
        self,
        ox: int,
        oy: int,
        rows: Sequence[str],
        cmap: dict[str, Color | None],
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in (".", " "):
                    continue
                col = cmap.get(ch)
                if col is not None:
                    self.px(ox + dx, oy + dy, col)

    def contact_shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner: Color,
        outer: Color,
        jagged: bool = True,
    ) -> None:
        """Grounded 2-step pixel shadow (strictly binary alpha)."""
        x0 = max(0, int(math.floor(cx - rx - 2)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 2)))
        y0 = max(0, int(math.floor(cy - ry - 2)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 2)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(1.0, rx)
                ny = (y - cy) / max(1.0, ry)
                d2 = nx * nx + ny * ny
                notch = ((x * 7 + y * 13) % 5) * 0.035 if jagged else 0.0
                if d2 <= 0.70 - notch * 0.4:
                    self.px(x, y, inner)
                elif d2 <= 1.0 - notch:
                    self.px(x, y, outer)

    def verify_clean(self) -> None:
        opaque = 0
        for idx, c in enumerate(self.buf):
            a = c[3]
            if a not in (0, 255):
                raise AssertionError(f"Alpha violation {a} at idx={idx}")
            if a == 255:
                opaque += 1
                rgb = (c[0], c[1], c[2])
                if rgb == (0, 0, 0):
                    raise AssertionError(f"Pure black pixel at idx={idx}")
                if rgb not in self.pal.allowed_rgb:
                    raise AssertionError(f"Palette violation {rgb} at idx={idx}")
        if opaque == 0:
            raise AssertionError("Empty sprite")

    def to_image(self) -> Image.Image:
        self.verify_clean()
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        return im

    def save_1x(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.to_image().save(out_path, format="PNG")


# ============================================================================
# 1. si-f18-prop-sundial-astrolabe.png (48x48, 3x3)
#    Interlocking Brass Armillary Sphere & Marble Sundial Pedestal in 3/4 view
# ============================================================================


def build_sundial_astrolabe(p: LockedPalette) -> PixelCanvas:
    cv = PixelCanvas(48, 48, p)

    # 1) Grounded 2-step plaza contact shadow shifted bottom-right
    cv.contact_shadow_oval(
        cx=25.0,
        cy=41.8,
        rx=18.2,
        ry=4.8,
        inner=p.c("asphalt", 0),
        outer=p.c("pavement", 1),
    )

    # 2) Lower Octagonal Celeste White-Marble Terrace Step (x=7..40, y=36..44)
    step_top_spans = {
        36: (14, 33),
        37: (11, 36),
        38: (9, 38),
        39: (8, 39),
        40: (8, 39),
    }
    for y, (xa, xb) in step_top_spans.items():
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 36:
                cv.px(x, y, p.c("stone", 1))
            elif y == 37 and x < 26:
                cv.px(x, y, p.c("white", 6))
            elif x < 18:
                cv.px(x, y, p.c("white", 5))
            elif x < 30:
                cv.px(x, y, p.c("white", 4))
            else:
                cv.px(x, y, p.c("coolwhite", 3))

    # Front lip highlight & 3-facet octagonal risers (left sunlit, center mid, right shaded)
    cv.hline(12, 26, 40, p.c("white", 6))
    cv.hline(27, 35, 40, p.c("coolwhite", 4))
    riser_spans = {
        41: (8, 39),
        42: (8, 39),
        43: (10, 37),
        44: (13, 34),
    }
    for y, (xa, xb) in riser_spans.items():
        for x in range(xa, xb + 1):
            if x == xa or y == 44 or (y == 43 and x in (xa, xb)):
                cv.px(x, y, p.c("stone", 0) if x > 26 else p.c("stone", 1))
            elif x == xb:
                cv.px(x, y, p.c("stone", 0))
            elif x < 15:
                cv.px(x, y, p.c("white", 4) if y == 41 else p.c("coolwhite", 3))
            elif x <= 32:
                cv.px(x, y, p.c("coolwhite", 3) if y == 41 else p.c("coolwhite", 2))
            else:
                cv.px(x, y, p.c("stone", 3) if y == 41 else p.c("stone", 2))

    # Facet seam lines + bronze corner bosses + lapis dots on lower step
    for y in range(41, 44):
        cv.px(15, y, p.c("coolwhite", 4))
        cv.px(32, y, p.c("stone", 1))
    for bx in (15, 32):
        cv.px(bx, 42, p.c("cha", 6))
    for lx in (19, 24, 28):
        cv.px(lx, 42, p.c("blue", 3))

    # 3) Fluted Marble Sundial Pedestal Column (x=13..34, y=29..39)
    cv.hline(14, 33, 37, p.c("white", 5))
    cv.hline(13, 34, 38, p.c("coolwhite", 3))
    cv.hline(14, 33, 39, p.c("stone", 1))
    cv.px(13, 38, p.c("stone", 1))
    cv.px(34, 38, p.c("stone", 0))
    for x in range(15, 23):
        cv.px(x, 38, p.c("white", 4))

    for y in range(30, 37):
        cv.px(15, y, p.c("stone", 1))
        cv.px(32, y, p.c("stone", 0))
        for x in range(16, 32):
            if x in (17, 20):
                col = p.c("white", 5)
            elif x in (18, 21):
                col = p.c("coolwhite", 3)
            elif x in (23, 24):
                col = p.c("coolwhite", 2)
            elif x in (26, 29):
                col = p.c("coolwhite", 3)
            elif x in (27, 30):
                col = p.c("stone", 3)
            else:
                col = p.c("white", 4) if x < 23 else p.c("stone", 2)
            cv.px(x, y, col)

    # Central vertical cyan-aether meridian cabochon on column front
    cv.rect(23, 32, 24, 35, p.c("cha", 4))
    cv.px(23, 33, p.c("glass", 6))
    cv.px(24, 33, p.c("teal", 4))
    cv.px(23, 34, p.c("teal", 3))
    cv.px(24, 34, p.c("glass", 3))

    # 4) Broad 3/4 Elliptical Horizontal Marble & Lapis Sundial Table (cx=23.5, cy=27.2)
    for y in range(28, 32):
        for x in range(10, 38):
            nx = (x - 23.5) / 13.0
            ny = (y - 29.3) / 3.8
            if nx * nx + ny * ny <= 1.0:
                if y >= 31 or x <= 11 or x >= 36:
                    cv.px(x, y, p.c("stone", 1) if x < 26 else p.c("stone", 0))
                elif x < 20:
                    cv.px(x, y, p.c("white", 4))
                elif x < 28:
                    cv.px(x, y, p.c("coolwhite", 3))
                else:
                    cv.px(x, y, p.c("stone", 3))

    for y in range(22, 32):
        for x in range(10, 38):
            nx = (x - 23.5) / 12.8
            ny = (y - 27.2) / 4.6
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.82:
                    if x + y * 2 < 75:
                        cv.px(x, y, p.c("white", 6))
                    elif x > 30:
                        cv.px(x, y, p.c("coolwhite", 3))
                    else:
                        cv.px(x, y, p.c("white", 5))
                elif d2 >= 0.62:
                    cv.px(x, y, p.c("orange", 4) if x < 25 else p.c("cha", 5))
                else:
                    cv.px(x, y, p.c("blue", 2) if x >= 24 else p.c("blue", 3))

    # Crisp radial 1px brass hour tick dots around dial perimeter (strictly zero numbers/text!)
    for deg in (0, 35, 70, 110, 145, 180, 215, 250, 290, 325):
        rad = math.radians(deg)
        tx = int(round(23.5 + math.cos(rad) * 9.3))
        ty = int(round(27.2 + math.sin(rad) * 3.2))
        cv.px(tx, ty, p.c("yellow", 5) if deg in (180, 215, 250) else p.c("orange", 5))

    # Sundial gnomon shadow wedge + triangular brass gnomon fin
    cv.line(24, 27, 30, 29, p.c("blue", 0))
    cv.line(24, 28, 29, 29, p.c("blue", 1))
    cv.poly([(22, 27), (25, 24), (26, 28)], p.c("orange", 3))
    cv.line(22, 27, 25, 24, p.c("yellow", 5))
    cv.rect(22, 26, 25, 28, p.c("cha", 4))
    cv.hline(22, 24, 26, p.c("orange", 5))

    # 5) U-Shaped Bronze Meridian Cradle & Interlocking Brass Armillary Sphere (cx=23.5, cy=14.0)
    cx, cy = 23.5, 14.0

    # Back-hemisphere portions of interlocking rings
    for y in range(2, 27):
        for x in range(10, 38):
            dx = x - cx
            dy = y - cy
            u1 = (dx * 0.86 + dy * 0.50) / 10.6
            v1 = (-dx * 0.50 + dy * 0.86) / 4.8
            d_col1 = math.hypot(u1, v1)
            if 0.83 <= d_col1 <= 1.05 and dy < 1.5:
                cv.px(x, y, p.c("cha", 3) if d_col1 > 0.96 else p.c("cha", 5))

            ue = (dx * 0.96 - dy * 0.28) / 11.4
            ve = (dx * 0.28 + dy * 0.96) / 4.3
            d_ecl = math.hypot(ue, ve)
            if 0.78 <= d_ecl <= 1.06 and ve < 0.0:
                cv.px(x, y, p.c("cha", 2) if abs(d_ecl - 0.92) > 0.10 else p.c("cha", 4))

    # Diagonal polar axis rod piercing sphere
    cv.line(18, 5, 29, 23, p.c("cha", 3))
    cv.line(17, 5, 28, 23, p.c("orange", 4))
    cv.px(16, 4, p.c("yellow", 5))
    cv.px(17, 4, p.c("orange", 5))

    # Floating Luminous Cyan-Aether Celestial Core Orb (cx=23.5, cy=14.0, r=3.8)
    for y in range(10, 19):
        for x in range(19, 29):
            dist = math.hypot(x - cx, y - cy)
            if dist <= 3.8:
                if dist >= 3.1:
                    cv.px(x, y, p.c("teal", 1) if x > cx else p.c("teal", 2))
                elif x < cx - 0.6 and y < cy - 0.4:
                    cv.px(x, y, p.c("glass", 6))
                elif x < cx + 0.5 and y < cy + 0.6:
                    cv.px(x, y, p.c("glass", 5))
                elif x < cx + 1.4:
                    cv.px(x, y, p.c("teal", 4))
                else:
                    cv.px(x, y, p.c("glass", 3))
    cv.px(22, 12, p.c("white", 6))
    for ox in range(20, 28):
        cv.px(ox, 14, p.c("orange", 4) if ox < 24 else p.c("cha", 5))
    cv.px(23, 14, p.c("yellow", 5))

    # Outer Vertical Brass Meridian Ring + U-Cradle Support
    for y in range(2, 27):
        for x in range(10, 38):
            dx = x - cx
            dy = y - cy
            dm = math.hypot(dx / 11.8, dy / 11.2)
            if 0.84 <= dm <= 1.03:
                if dm >= 0.98 or dm <= 0.86:
                    cv.px(x, y, p.c("cha", 1) if dx > 3 else p.c("cha", 2))
                elif dx < -2 and dy < 2:
                    cv.px(x, y, p.c("yellow", 5) if dy < -4 else p.c("orange", 5))
                elif dx < 4:
                    cv.px(x, y, p.c("orange", 4))
                else:
                    cv.px(x, y, p.c("orange", 3) if dy < 0 else p.c("cha", 5))

            dc = math.hypot(dx / 13.3, dy / 12.4)
            if dy >= -1 and 0.90 <= dc <= 1.04:
                cv.px(x, y, p.c("cha", 1) if dc > 0.99 else (p.c("cha", 6) if dx < 0 else p.c("cha", 4)))

    # Front-hemisphere wide Ecliptic Brass Band + Colure Ring weaving OVER core & meridian
    for y in range(6, 23):
        for x in range(11, 37):
            dx = x - cx
            dy = y - cy
            ue = (dx * 0.96 - dy * 0.28) / 11.4
            ve = (dx * 0.28 + dy * 0.96) / 4.3
            d_ecl = math.hypot(ue, ve)
            if 0.76 <= d_ecl <= 1.08 and ve >= -0.05:
                if d_ecl >= 1.02 or d_ecl <= 0.80:
                    cv.px(x, y, p.c("cha", 1))
                elif dx < -1:
                    cv.px(x, y, p.c("yellow", 5) if abs(d_ecl - 0.92) < 0.05 else p.c("orange", 5))
                elif dx < 5:
                    cv.px(x, y, p.c("orange", 4))
                else:
                    cv.px(x, y, p.c("orange", 3))

            u1 = (dx * 0.86 + dy * 0.50) / 10.6
            v1 = (-dx * 0.50 + dy * 0.86) / 4.8
            d_col1 = math.hypot(u1, v1)
            if 0.84 <= d_col1 <= 1.03 and dy >= 1.0 and not (0.76 <= d_ecl <= 1.08 and ve >= 0.1):
                cv.px(x, y, p.c("cha", 2) if d_col1 > 0.98 else p.c("orange", 4))

    for rx_dot, ry_dot in ((16, 15), (20, 17), (25, 18), (30, 17)):
        cv.px(rx_dot, ry_dot, p.c("glass", 6) if rx_dot == 20 else p.c("yellow", 5))
    cv.rect(10, 13, 11, 15, p.c("orange", 4))
    cv.px(10, 13, p.c("yellow", 5))
    cv.rect(36, 13, 37, 15, p.c("cha", 4))
    cv.px(36, 13, p.c("orange", 4))
    cv.vline(23, 1, 3, p.c("yellow", 5))
    cv.vline(24, 2, 3, p.c("orange", 3))
    cv.hline(22, 25, 3, p.c("cha", 5))

    return cv


# ============================================================================
# 2. si-f18-prop-winged-valkyrie-statue.png (48x80, 3x5)
#    Carved Pale-Marble Statue of an Ancient Sky-Guardian with spread stone
#    wings & spear on octagonal pedestal
# ============================================================================


def build_winged_valkyrie_statue(p: LockedPalette) -> PixelCanvas:
    cv = PixelCanvas(48, 80, p)

    # 1) Grounded plaza contact shadow (shifted bottom-right for top-left sun)
    cv.contact_shadow_oval(25.0, 73.5, 19.2, 5.2, p.c("asphalt", 0), p.c("pavement", 1))

    # 2) Grand Octagonal Pale-Marble Pedestal Base (x=6..41, y=64..75)
    plinth_top = {64: (13, 34), 65: (10, 37), 66: (8, 39), 67: (7, 40), 68: (7, 40)}
    for y, (xa, xb) in plinth_top.items():
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 64:
                cv.px(x, y, p.c("stone", 1))
            elif y == 65 and x < 28:
                cv.px(x, y, p.c("white", 6))
            elif x < 18:
                cv.px(x, y, p.c("white", 5))
            elif x < 31:
                cv.px(x, y, p.c("white", 4))
            else:
                cv.px(x, y, p.c("coolwhite", 3))
    cv.hline(10, 27, 68, p.c("white", 6))
    cv.hline(28, 37, 68, p.c("coolwhite", 4))

    plinth_riser = {69: (7, 40), 70: (7, 40), 71: (7, 40), 72: (7, 40), 73: (8, 39), 74: (10, 37), 75: (13, 34)}
    for y, (xa, xb) in plinth_riser.items():
        for x in range(xa, xb + 1):
            if x == xa or y == 75 or (y >= 73 and x in (xa, xb)):
                cv.px(x, y, p.c("stone", 1) if x < 24 else p.c("stone", 0))
            elif x == xb:
                cv.px(x, y, p.c("stone", 0))
            elif x < 14:
                cv.px(x, y, p.c("white", 5) if y <= 70 else p.c("coolwhite", 3))
            elif x <= 33:
                cv.px(x, y, p.c("coolwhite", 3) if y <= 70 else p.c("coolwhite", 2))
            else:
                cv.px(x, y, p.c("stone", 3) if y <= 70 else p.c("stone", 2))
    for y in range(69, 74):
        cv.px(14, y, p.c("white", 5))
        cv.px(33, y, p.c("stone", 1))

    # 3) Tall Octagonal Pedestal Die & Winged Sky-Crest Relief (x=10..37, y=47..67)
    cv.hline(11, 36, 65, p.c("white", 5))
    cv.hline(10, 37, 66, p.c("coolwhite", 3))
    cv.hline(11, 36, 67, p.c("stone", 1))
    cv.px(10, 66, p.c("stone", 1))
    cv.px(37, 66, p.c("stone", 0))

    for y in range(52, 65):
        for x in range(11, 37):
            if x == 11:
                cv.px(x, y, p.c("stone", 1))
            elif x == 36:
                cv.px(x, y, p.c("stone", 0))
            elif x < 16:
                cv.px(x, y, p.c("white", 5) if y < 58 else p.c("white", 4))
            elif x <= 31:
                cv.px(x, y, p.c("white", 4) if y == 52 else p.c("coolwhite", 3))
            else:
                cv.px(x, y, p.c("stone", 3) if y < 58 else p.c("stone", 2))
        cv.px(16, y, p.c("white", 6) if y < 60 else p.c("white", 5))
        cv.px(31, y, p.c("stone", 2))

    # Recessed front marble tablet (x=18..29, y=54..63) + gilded sky-wing crest (ZERO TEXT!)
    cv.rect(18, 54, 29, 63, p.c("coolwhite", 2))
    cv.hline(18, 29, 54, p.c("stone", 2))
    cv.vline(18, 54, 63, p.c("stone", 2))
    cv.hline(19, 29, 63, p.c("white", 5))
    cv.vline(29, 55, 63, p.c("white", 4))
    crest_cmap = {"G": p.c("orange", 4), "g": p.c("cha", 4), "C": p.c("glass", 6), "c": p.c("teal", 4)}
    cv.stamp_rows(
        18,
        56,
        ["..GG....GG..", ".GGGGccGGGG.", "..gGGCCGGg..", "...ggCCgg...", "....gccg...."],
        crest_cmap,
    )

    # 3/4 Octagonal Pedestal Cornice Cap (x=10..37, y=47..51)
    cap_spans = {47: (14, 33), 48: (11, 36), 49: (10, 37), 50: (10, 37), 51: (11, 36)}
    for y, (xa, xb) in cap_spans.items():
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 47:
                cv.px(x, y, p.c("stone", 1) if x < 28 else p.c("stone", 0))
            elif y <= 49:
                cv.px(x, y, p.c("white", 6) if x < 24 else p.c("white", 5))
            elif y == 50:
                cv.px(x, y, p.c("white", 6) if x < 26 else p.c("coolwhite", 4))
            else:
                cv.px(x, y, p.c("coolwhite", 2) if x < 28 else p.c("stone", 2))

    # 4) Spread Carved Pale-Marble Stone Wings (drawn behind torso, x=2..45, y=8..37)
    cv.poly([(20, 19), (14, 10), (5, 9), (2, 14), (4, 23), (9, 31), (16, 35), (20, 29)], p.c("white", 5))
    cv.poly([(27, 19), (33, 10), (42, 9), (45, 14), (43, 23), (38, 31), (31, 35), (27, 29)], p.c("coolwhite", 3))

    left_arch = [(20, 18), (15, 10), (6, 9), (2, 13), (3, 18)]
    right_arch = [(27, 18), (32, 10), (41, 9), (45, 13), (44, 18)]
    for i in range(len(left_arch) - 1):
        cv.line(left_arch[i][0], left_arch[i][1], left_arch[i + 1][0], left_arch[i + 1][1], p.c("stone", 1))
        cv.line(left_arch[i][0], left_arch[i][1] + 1, left_arch[i + 1][0], left_arch[i + 1][1] + 1, p.c("white", 6))
        cv.line(right_arch[i][0], right_arch[i][1], right_arch[i + 1][0], right_arch[i + 1][1], p.c("stone", 1))
        cv.line(right_arch[i][0], right_arch[i][1] + 1, right_arch[i + 1][0], right_arch[i + 1][1] + 1, p.c("white", 5))

    # Chiseled marble primary & secondary feather blades
    for x0, y0, x1, y1 in ((14, 14, 3, 16), (15, 17, 4, 20), (16, 20, 5, 24), (17, 23, 7, 28), (18, 26, 10, 32), (19, 28, 14, 35)):
        cv.line(x0, y0, x1, y1, p.c("white", 6))
        cv.line(x0, y0 + 1, x1 + 1, y1 + 1, p.c("coolwhite", 2))
        cv.px(x1, y1, p.c("stone", 1))
    for x0, y0, x1, y1 in ((33, 14, 44, 16), (32, 17, 43, 20), (31, 20, 42, 24), (30, 23, 40, 28), (29, 26, 37, 32), (28, 28, 33, 35)):
        cv.line(x0, y0, x1, y1, p.c("white", 4))
        cv.line(x0, y0 + 1, x1 - 1, y1 + 1, p.c("stone", 2))
        cv.px(x1, y1, p.c("stone", 0))
    for ry in (15, 18, 21, 24):
        cv.hline(14, 18, ry, p.c("white", 6))
        cv.hline(29, 33, ry, p.c("coolwhite", 4))

    # 5) Carved Marble Valkyrie Figure: Plinth, Pleated Robe, Cuirass & Winged Diadem Head
    cv.rect(16, 46, 31, 48, p.c("white", 4))
    cv.hline(17, 29, 45, p.c("white", 6))
    cv.hline(16, 31, 49, p.c("stone", 2))
    cv.px(16, 47, p.c("stone", 1))
    cv.px(31, 47, p.c("stone", 1))

    # Flowing pleated marble chiton skirt & greaves (x=17..30, y=28..45)
    for y in range(28, 46):
        spread = (y - 28) // 6
        lx, rx = 19 - spread, 28 + spread
        cv.px(lx, y, p.c("stone", 1))
        cv.px(rx, y, p.c("stone", 0))
        for x in range(lx + 1, rx):
            if x in (20, 23):
                col = p.c("white", 6) if y < 38 else p.c("white", 5)
            elif x in (21, 24):
                col = p.c("coolwhite", 3)
            elif x == 26:
                col = p.c("white", 4)
            elif x >= 27:
                col = p.c("stone", 3)
            else:
                col = p.c("white", 5)
            cv.px(x, y, col)
    cv.rect(19, 45, 21, 46, p.c("white", 5))
    cv.rect(26, 45, 28, 46, p.c("coolwhite", 3))

    # Sculpted breastplate, pauldrons, gilded belt & cyan sky-gem gorget
    fig_cmap = {
        "s": p.c("stone", 1),
        "S": p.c("coolwhite", 3),
        "H": p.c("coolwhite", 2),
        "W": p.c("white", 5),
        "G": p.c("white", 6),
        "c": p.c("glass", 6),
        "B": p.c("cha", 6),
        "b": p.c("orange", 4),
    }
    cv.stamp_rows(
        16,
        19,
        [
            "..ssWWWWWWWWss..",
            ".sGGGGWWWWWWWWs.",
            "sGGGGccWWWWSSSSs",
            "sWWWWccWWWWsSSSs",
            ".sWWWWWWWWWSSSS.",
            "..sWWWWWWWSSSS..",
            "..ssBBBBBBBBss..",
            "...sWWWWWWSSS...",
            "..sWWWWWWWWSSS..",
        ],
        fig_cmap,
    )
    cv.rect(15, 21, 17, 27, p.c("white", 5))
    cv.vline(14, 22, 26, p.c("stone", 1))
    cv.vline(15, 21, 25, p.c("white", 6))
    cv.rect(30, 21, 35, 23, p.c("coolwhite", 4))
    cv.hline(30, 35, 20, p.c("white", 5))
    cv.hline(30, 35, 24, p.c("stone", 1))

    # Serene Classical Marble Valkyrie Face, Flowing Hair Locks & Winged Celestial Tiara
    cv.stamp_rows(
        17,
        10,
        [
            "....ssGGss....",
            "...sGGGGGGs...",
            "Gs.sbbbbbbS.sW",
            "GGsbWWWWWWbsWW",
            ".GsWWHWWHWSsW.",
            "..sWWWWWWWWs..",
            "..sHWWWWWWSS..",
            "..sHHsWWsHSS..",
            "...ssWWWWss...",
        ],
        fig_cmap,
    )
    cv.px(23, 9, p.c("white", 6))
    cv.px(24, 9, p.c("coolwhite", 4))
    cv.px(23, 12, p.c("glass", 6))  # Cyan diadem star-gem on brow

    # 6) Tall Ceremonial Bronze-and-Aether Sky-Spear (x=32..40, y=1..49)
    for y in range(13, 49):
        cv.px(35, y, p.c("orange", 4) if y % 6 != 0 else p.c("yellow", 5))
        cv.px(36, y, p.c("cha", 2))
    cv.hline(35, 36, 49, p.c("stone", 0))
    cv.rect(34, 21, 37, 23, p.c("white", 5))
    cv.hline(34, 37, 23, p.c("coolwhite", 2))

    spear_cmap = {
        "Y": p.c("yellow", 5),
        "G": p.c("orange", 4),
        "C": p.c("glass", 6),
        "b": p.c("cha", 2),
        "P": p.c("white", 5),
        "p": p.c("coolwhite", 3),
    }
    cv.stamp_rows(
        32,
        2,
        [
            "...YG...",
            "..YCCG..",
            "..YCCG..",
            ".bYCCGb.",
            "bbYCCGbb",
            ".bYGGGbb",
            "..bYYbb.",
            "...bbPP.",
            "....bPPP",
            ".....PPp",
        ],
        spear_cmap,
    )
    cv.px(35, 1, p.c("white", 6))

    return cv


# ============================================================================
# 3. si-f18-prop-sky-notice-board.png (48x48, 3x3)
#    Gabled Bronze-and-Cedar Skyfarer Quest Board pinned with parchment maps,
#    compass seal & monster sketch (STRICTLY ZERO TEXT / LETTERS!)
# ============================================================================


def build_sky_notice_board(p: LockedPalette) -> PixelCanvas:
    cv = PixelCanvas(48, 48, p)

    # 1) Grounded plaza shadows under twin stone post shoes & central board overhang
    cv.contact_shadow_oval(10.0, 42.5, 6.2, 3.2, p.c("asphalt", 0), p.c("pavement", 1))
    cv.contact_shadow_oval(38.0, 42.5, 6.2, 3.2, p.c("asphalt", 0), p.c("pavement", 1))
    cv.hline(14, 34, 42, p.c("pavement", 1))
    cv.hline(16, 32, 43, p.c("pavement", 1))

    # 2) Twin Carved White-Marble Post Footings & Bronze Collars (y=36..44)
    for px0 in (5, 34):
        cv.hline(px0 + 1, px0 + 7, 37, p.c("white", 6))
        cv.hline(px0, px0 + 8, 38, p.c("white", 5))
        cv.px(px0, 38, p.c("stone", 1))
        cv.px(px0 + 8, 38, p.c("stone", 0))
        for y in range(39, 44):
            cv.px(px0, y, p.c("stone", 1))
            cv.px(px0 + 8, y, p.c("stone", 0))
            for dx in range(1, 8):
                col = p.c("white", 4) if dx < 4 else (p.c("coolwhite", 3) if dx < 6 else p.c("stone", 3))
                cv.px(px0 + dx, y, col)
        cv.hline(px0 + 1, px0 + 7, 44, p.c("stone", 0))
        cv.hline(px0 + 2, px0 + 6, 36, p.c("orange", 4))
        cv.px(px0 + 2, 36, p.c("yellow", 5))
        cv.px(px0 + 6, 36, p.c("cha", 3))

    # 3) Heavy Cedar Timber Posts + Decorative Hanging Brass Sky-Lantern (y=13..36)
    for px0 in (7, 36):
        for y in range(14, 36):
            cv.px(px0, y, p.c("darkwood", 1))
            cv.px(px0 + 1, y, p.c("soil", 4) if y % 5 != 0 else p.c("soil", 5))
            cv.px(px0 + 2, y, p.c("soil", 3))
            cv.px(px0 + 3, y, p.c("soil", 2))
            cv.px(px0 + 4, y, p.c("darkwood", 0))

    # Under-frame cedar cross-rail & diagonal timber knee-braces (y=35..39)
    cv.rect(12, 35, 35, 36, p.c("soil", 2))
    cv.hline(12, 35, 34, p.c("soil", 4))
    cv.hline(12, 35, 37, p.c("darkwood", 0))
    cv.line(12, 37, 15, 39, p.c("darkwood", 1))
    cv.line(12, 36, 15, 38, p.c("soil", 3))
    cv.line(35, 37, 32, 39, p.c("darkwood", 0))
    cv.line(35, 36, 32, 38, p.c("soil", 2))

    # Small hanging cyan-aether sky-lantern on left post hook (x=3..6, y=22..29)
    cv.hline(4, 6, 22, p.c("cha", 5))
    cv.px(4, 23, p.c("orange", 4))
    cv.rect(3, 24, 5, 27, p.c("teal", 3))
    cv.px(4, 25, p.c("glass", 6))
    cv.px(4, 26, p.c("glass", 5))
    cv.hline(3, 5, 24, p.c("cha", 5))
    cv.hline(3, 5, 28, p.c("cha", 3))

    # 4) Recessed Cedar & Bronze Bulletin Cabinet (x=9..38, y=15..34)
    cv.rect(9, 15, 38, 34, p.c("soil", 3))
    cv.hline(9, 38, 15, p.c("soil", 4))
    cv.hline(9, 38, 34, p.c("soil", 5))
    cv.vline(9, 15, 34, p.c("soil", 4))
    cv.vline(38, 15, 34, p.c("soil", 1))

    for y in range(16, 34):
        for x in range(11, 37):
            grain = (x * 3 + y * 5) % 7
            col = p.c("wood", 2) if grain < 4 else (p.c("wood", 3) if grain < 6 else p.c("floorwood", 1))
            cv.px(x, y, col)
    cv.hline(11, 36, 16, p.c("darkwood", 0))
    cv.vline(11, 16, 33, p.c("darkwood", 1))

    # 5) Graphical Pinned Skyfarer Items — STRICTLY PICTORIAL, ZERO TEXT/LETTERS!
    # (A) Left Parchment: Sky-Archipelago Chart (x=12..22, y=18..28)
    cv.rect(13, 19, 23, 29, p.c("darkwood", 1))
    cv.rect(12, 18, 22, 28, p.c("yellow", 4))
    cv.hline(12, 21, 18, p.c("yellow", 5))
    cv.vline(12, 18, 27, p.c("yellow", 5))
    cv.px(22, 28, p.c("wood", 2))
    cv.px(21, 28, p.c("cha", 6))
    cv.px(22, 27, p.c("cha", 6))
    cv.rect(14, 20, 20, 26, p.c("blue", 4))
    cv.rect(15, 21, 17, 23, p.c("foliage", 5))
    cv.px(16, 21, p.c("green", 5))
    cv.hline(15, 17, 24, p.c("earth", 2))
    cv.rect(18, 23, 20, 24, p.c("foliage", 4))
    cv.px(19, 25, p.c("earth", 2))
    cv.px(17, 18, p.c("orange", 5))
    cv.px(17, 19, p.c("cha", 3))

    # (B) Right Vellum Sheet: Horned Sky-Wyvern Silhouette Portrait (x=25..35, y=17..26)
    cv.rect(26, 18, 36, 27, p.c("darkwood", 1))
    cv.rect(25, 17, 35, 26, p.c("cream", 6))
    cv.hline(25, 35, 26, p.c("cream", 4))
    cv.vline(35, 17, 26, p.c("cream", 4))
    wyvern_rows = [
        ".r...m...r.",
        "rrr.mmm.rrr",
        ".rrrrrrrrr.",
        "..rrYrrmr..",
        "....rrr....",
        "...rr.rr...",
    ]
    cv.stamp_rows(
        25,
        19,
        wyvern_rows,
        {
            "r": p.c("brick", 2),
            "m": p.c("maple", 2),
            "Y": p.c("orange", 5),
        },
    )
    cv.px(30, 17, p.c("orange", 5))
    cv.rect(33, 24, 34, 25, p.c("red", 3))
    cv.px(33, 24, p.c("red", 4))

    # (C) Bottom-Left Cyan Crystal Cluster Diagram Card (x=13..18, y=29..33)
    cv.rect(13, 29, 18, 33, p.c("cha", 7))
    cv.vline(15, 30, 32, p.c("teal", 4))
    cv.px(16, 30, p.c("glass", 6))
    cv.px(16, 31, p.c("teal", 3))
    cv.px(14, 31, p.c("glass", 5))
    cv.px(13, 29, p.c("orange", 5))

    # (D) Bottom-Center Brass & Azure 4-Point Compass Rose Seal + Twin Ribbons (x=20..28, y=27..33)
    compass_rows = [
        "...oYo...",
        "..obYbo..",
        ".oYYCYYo.",
        "..obYbo..",
        "...oYo...",
        "..rr.rr..",
        "..r...r..",
    ]
    cv.stamp_rows(
        20,
        27,
        compass_rows,
        {
            "o": p.c("cha", 3),
            "Y": p.c("orange", 5),
            "b": p.c("blue", 2),
            "C": p.c("glass", 6),
            "r": p.c("red", 3),
        },
    )

    # (E) Bottom-Right Sunburst Medallion Tag + Rolled Map Tube on Right Post (x=30..44)
    cv.rect(30, 28, 35, 32, p.c("yellow", 3))
    cv.rect(32, 29, 33, 31, p.c("orange", 4))
    cv.px(32, 29, p.c("yellow", 5))
    cv.px(30, 28, p.c("teal", 4))
    # Rolled leather & parchment chart quiver strapped to right post (x=41..43, y=23..30)
    cv.rect(41, 24, 43, 30, p.c("cha", 3))
    cv.vline(42, 24, 29, p.c("cha", 5))
    cv.hline(41, 43, 23, p.c("yellow", 5))
    cv.hline(41, 43, 27, p.c("orange", 4))

    # 6) 3/4 Gabled Celeste Bronze-Plate & Cedar Canopy Roof (x=2..45, y=1..16)
    for y in range(4, 14):
        inset = max(0, (11 - y) * 2)
        xa = 3 + inset
        xb = 44 - inset
        course_line = (y in (7, 10))
        for x in range(xa, xb + 1):
            if x == xa or x == xb:
                cv.px(x, y, p.c("kawara", 1))
            elif abs(x - 23.5) <= 1.5:
                cv.px(x, y, p.c("orange", 5) if x <= 23 else p.c("cha", 5))
            elif x < 23:
                if (x - xa) % 5 == 0:
                    cv.px(x, y, p.c("kawara", 6))
                elif course_line:
                    cv.px(x, y, p.c("kawara", 3))
                else:
                    cv.px(x, y, p.c("kawara", 5) if y <= 6 else p.c("kawara", 4))
            else:
                if (xb - x) % 5 == 0:
                    cv.px(x, y, p.c("kawara", 5))
                elif course_line:
                    cv.px(x, y, p.c("kawara", 2))
                else:
                    cv.px(x, y, p.c("kawara", 4) if y <= 6 else p.c("kawara", 3))

    cv.hline(15, 32, 4, p.c("orange", 5))
    cv.hline(17, 30, 3, p.c("cha", 3))
    cv.hline(2, 45, 13, p.c("orange", 4))
    cv.hline(3, 24, 13, p.c("yellow", 5))
    cv.hline(3, 44, 14, p.c("soil", 2))
    cv.hline(5, 42, 15, p.c("darkwood", 1))
    cv.px(2, 14, p.c("orange", 5))
    cv.px(45, 14, p.c("cha", 5))
    cv.vline(23, 1, 3, p.c("yellow", 5))
    cv.vline(24, 1, 3, p.c("orange", 4))
    cv.hline(21, 26, 2, p.c("orange", 5))
    cv.px(23, 2, p.c("glass", 6))

    return cv


# ============================================================================
# 4. si-f18-prop-marble-park-bench.png (48x32, 3x2)
#    Curved White-Marble & Teak-Slat Overlook Bench flanked by twin flower urns
# ============================================================================


def build_marble_park_bench(p: LockedPalette) -> PixelCanvas:
    cv = PixelCanvas(48, 32, p)

    # 1) Grounded, airy 2-step plaza shadows beneath each urn & the 3 bench leg piers
    cv.contact_shadow_oval(5.5, 27.6, 5.0, 2.4, p.c("asphalt", 0), p.c("pavement", 1))
    cv.contact_shadow_oval(12.2, 27.4, 3.8, 2.2, p.c("asphalt", 0), p.c("pavement", 1))
    cv.contact_shadow_oval(24.0, 26.8, 4.2, 2.0, p.c("asphalt", 0), p.c("pavement", 1))
    cv.contact_shadow_oval(35.8, 27.4, 3.8, 2.2, p.c("asphalt", 0), p.c("pavement", 1))
    cv.contact_shadow_oval(42.5, 27.6, 5.0, 2.4, p.c("asphalt", 0), p.c("pavement", 1))
    # Soft cast shadow band linking underneath the curved seat apron
    cv.hline(14, 34, 26, p.c("pavement", 1))
    cv.hline(15, 33, 27, p.c("pavement", 0))

    # Smooth gentle scenic overlook curve (0px at center x=17..30, +1px toward outer stiles)
    def bench_curve(x: int) -> int:
        return 0 if 16 <= x <= 31 else 1

    # 2) Curved White-Marble Crest Rail & Three Continuous Golden-Teak Backrest Slats
    for x in range(13, 35):
        cy_off = bench_curve(x)
        # Carved marble top crest rail (2px high + stone top contour)
        cv.px(x, 4 + cy_off, p.c("stone", 2))
        cv.px(x, 5 + cy_off, p.c("white", 6) if x < 27 else p.c("white", 5))
        cv.px(x, 6 + cy_off, p.c("white", 4) if x < 26 else p.c("coolwhite", 3))

        # Slat 1 (upper golden-teak rail with woodgrain highlight)
        cv.px(x, 7 + cy_off, p.c("darkwood", 1))
        cv.px(x, 8 + cy_off, p.c("yellow", 3) if x in (15, 16, 19, 20) else (p.c("soil", 5) if x < 26 else p.c("soil", 4)))
        cv.px(x, 9 + cy_off, p.c("soil", 3))

        # Slat 2 (middle golden-teak rail)
        cv.px(x, 10 + cy_off, p.c("darkwood", 1))
        cv.px(x, 11 + cy_off, p.c("soil", 5) if x < 22 else p.c("soil", 4))
        cv.px(x, 12 + cy_off, p.c("soil", 3) if x < 26 else p.c("soil", 2))

        # Slat 3 (lower lumbar teak rail + shadow gap above seat)
        cv.px(x, 13 + cy_off, p.c("darkwood", 0))

    # Central sculpted marble medallion stile + gilded brass sun-emblem on crest
    cv.rect(22, 3, 25, 6, p.c("white", 6))
    cv.hline(22, 25, 3, p.c("stone", 2))
    cv.px(22, 4, p.c("stone", 2))
    cv.px(25, 4, p.c("stone", 2))
    cv.rect(23, 4, 24, 5, p.c("orange", 5))
    cv.px(23, 4, p.c("yellow", 5))
    cv.px(24, 6, p.c("glass", 6))  # Tiny cyan celeste jewel below sun crest
    for y in range(7, 14):
        cv.px(23, y, p.c("white", 5))
        cv.px(24, y, p.c("coolwhite", 3))

    # 3) Broad 3/4 Curved Teak-Slat Seat Plane (x=13..34, y=14..21 — 6px visible top depth!)
    for x in range(13, 35):
        sy_off = 0 if 15 <= x <= 32 else 1
        # Rear seat plank
        cv.px(x, 14 + sy_off, p.c("soil", 4) if x < 25 else p.c("soil", 3))
        cv.px(x, 15 + sy_off, p.c("soil", 3))
        # Crisp plank groove
        cv.px(x, 16 + sy_off, p.c("soil", 1))
        # Middle sunlit seat plank
        cv.px(x, 17 + sy_off, p.c("soil", 5) if x < 27 else p.c("soil", 4))
        # Front bullnose teak edge (brightest sunlit top-left highlight + warm front lip)
        cv.px(x, 18 + sy_off, p.c("yellow", 3) if x < 23 else p.c("soil", 5))
        cv.px(x, 19 + sy_off, p.c("soil", 2))
        # Carved pale-marble curved front apron & stone shadow molding
        cv.px(x, 20 + sy_off, p.c("white", 5) if x < 25 else p.c("coolwhite", 3))
        cv.px(x, 21 + sy_off, p.c("stone", 1))

    # Brass bolt studs along the central seat plank line
    for bx in (15, 23, 24, 32):
        cv.px(bx, 17, p.c("orange", 4))

    # 4) Central Marble Support Pier & Left/Right Scroll Armrests with Lion-Paw Feet
    # Central recessed marble support pier (x=22..25, y=21..26)
    cv.rect(23, 21, 24, 25, p.c("coolwhite", 3))
    cv.vline(22, 21, 25, p.c("stone", 1))
    cv.vline(25, 21, 25, p.c("stone", 0))
    cv.hline(22, 25, 25, p.c("white", 4))
    cv.hline(22, 25, 26, p.c("stone", 1))

    # Left (sunlit) & Right (cool-shaded) marble scroll armrests + carved legs
    for ax, sunlit in ((10, True), (34, False)):
        top_c = p.c("white", 6) if sunlit else p.c("white", 5)
        mid_c = p.c("white", 5) if sunlit else p.c("coolwhite", 3)
        shd_c = p.c("coolwhite", 3) if sunlit else p.c("stone", 3)

        # Backrest marble pier post & brass finial ball (y=5..12)
        cv.rect(ax + 1, 6, ax + 2, 12, mid_c)
        cv.vline(ax, 7, 12, p.c("stone", 1))
        cv.vline(ax + 3, 7, 12, p.c("stone", 1))
        cv.px(ax + 1, 5, p.c("yellow", 5) if sunlit else p.c("orange", 4))
        cv.px(ax + 2, 5, p.c("orange", 4))

        # 3/4 Swept Marble Scroll Armrest Top Plane (y=12..15)
        cv.hline(ax, ax + 3, 12, p.c("stone", 1))
        cv.hline(ax, ax + 3, 13, top_c)
        cv.hline(ax, ax + 3, 14, mid_c)

        # Front scroll volute & fluted marble leg pier down to lion-paw foot (y=15..27)
        for y in range(15, 26):
            cv.px(ax, y, p.c("stone", 1))
            cv.px(ax + 1, y, top_c if y in (15, 16, 24) else mid_c)
            cv.px(ax + 2, y, mid_c if y < 19 else shd_c)
            cv.px(ax + 3, y, p.c("stone", 1) if sunlit else p.c("stone", 0))
        cv.px(ax + 1, 16, p.c("orange", 4))  # Gilded scroll volute center
        cv.px(ax + 2, 17, p.c("cha", 4))
        cv.hline(ax, ax + 3, 25, top_c)
        cv.hline(ax, ax + 3, 26, shd_c)
        cv.hline(ax, ax + 3, 27, p.c("stone", 0))

    # 5) Twin Flanked Classical Fluted Marble Flower Urns (x=1..9 left, x=38..46 right)
    left_bouquet = [
        "...fLf...",
        "..fLLBBf.",
        ".fLPPLBBf",
        "fLLPPLggf",
        "fFLLLggPP",
        ".fFFggPPf",
        ".fBBFFggf",
        "..fBBFFf.",
        "..ffFFFf.",
    ]
    right_bouquet = [
        "...fLf...",
        ".fBBLLf..",
        "fBBLPPLf.",
        "fggLPPLLf",
        "PPggLLLFf",
        "fPPggFFf.",
        "fggFFBBf.",
        ".fFFBBf..",
        ".fFFFff..",
    ]
    for ux, is_left, b_rows in ((1, True, left_bouquet), (38, False, right_bouquet)):
        urn_rows = [
            ".sGGGGGs.",
            "sooooooos",
            "sWgWgWgss",
            ".sWWWWss.",
            "..sWWss..",
            "...sWs...",
            "..sWWWs..",
            ".sWWWWWss",
            ".ssssssss",
        ]
        cv.stamp_rows(
            ux,
            19,
            urn_rows,
            {
                "s": p.c("stone", 1) if is_left else p.c("stone", 0),
                "G": p.c("white", 6) if is_left else p.c("white", 5),
                "W": p.c("white", 5) if is_left else p.c("coolwhite", 4),
                "g": p.c("coolwhite", 3) if is_left else p.c("stone", 3),
                "o": p.c("orange", 4),
            },
        )
        cv.hline(ux + 2, ux + 6, 18, p.c("soil", 1))

        cv.stamp_rows(
            ux,
            10,
            b_rows,
            {
                "f": p.c("foliage", 1),
                "F": p.c("foliage", 3),
                "g": p.c("foliage", 4),
                "L": p.c("foliage", 5),
                "B": p.c("blue", 4),
                "P": p.c("pink", 4),
            },
        )
        # Specular petals & golden stamens
        if is_left:
            cv.px(ux + 5, 11, p.c("glass", 6))
            cv.px(ux + 3, 12, p.c("pink", 5))
            cv.px(ux + 4, 13, p.c("yellow", 5))
            cv.px(ux + 7, 14, p.c("pink", 5))
            cv.px(ux + 2, 16, p.c("blue", 5))
            cv.px(ux + 2, 11, p.c("foliage", 6))
        else:
            cv.px(ux + 2, 11, p.c("glass", 6))
            cv.px(ux + 5, 12, p.c("pink", 5))
            cv.px(ux + 4, 13, p.c("yellow", 5))
            cv.px(ux + 1, 14, p.c("pink", 5))
            cv.px(ux + 5, 16, p.c("blue", 5))
            cv.px(ux + 5, 11, p.c("foliage", 6))

    return cv


# ============================================================================
# 5. si-f18-prop-cargo-net-crates.png (48x32, 3x2)
#    Airship Mooring Pallet with hemp cargo net, brass-bound trunks & coiled
#    mooring hawser (ZERO TEXT / STENCILS!)
# ============================================================================


def build_cargo_net_crates(p: LockedPalette) -> PixelCanvas:
    cv = PixelCanvas(48, 32, p)

    # 1) Grounded 2-step contact shadow under timber mooring pallet & front rope coil
    cv.contact_shadow_oval(24.5, 26.8, 21.0, 4.0, p.c("asphalt", 0), p.c("pavement", 1))
    cv.contact_shadow_oval(12.5, 28.2, 7.5, 2.8, p.c("asphalt", 0), p.c("pavement", 1))

    # 2) Heavy Slatted Timber Airship Mooring Pallet (x=3..44, y=20..28)
    cv.poly([(6, 20), (41, 20), (44, 24), (3, 24)], p.c("floorwood", 3))
    cv.hline(6, 41, 20, p.c("darkwood", 1))
    cv.hline(5, 42, 21, p.c("floorwood", 4))
    cv.hline(4, 43, 22, p.c("soil", 2))
    cv.hline(4, 43, 23, p.c("floorwood", 4))

    # Front pallet deck edge, runner blocks & fork-slot shadow pockets (y=24..27)
    cv.rect(3, 24, 44, 27, p.c("soil", 3))
    cv.hline(3, 44, 24, p.c("floorwood", 5))
    cv.hline(3, 44, 27, p.c("darkwood", 0))
    cv.vline(3, 24, 27, p.c("darkwood", 1))
    cv.vline(44, 24, 27, p.c("darkwood", 0))
    # Distinct timber stringer blocks (left, center, right) + recessed dark fork channels
    for bx0, bx1 in ((4, 7), (22, 26), (40, 43)):
        cv.rect(bx0, 25, bx1, 26, p.c("soil", 4))
        cv.px(bx0, 25, p.c("floorwood", 5))
    for sx0, sx1 in ((8, 21), (27, 39)):
        cv.rect(sx0, 25, sx1, 26, p.c("darkwood", 0))
    # Forged brass tie-down mooring D-rings bolted to outer runner blocks
    for rx in (5, 41):
        cv.rect(rx, 25, rx + 1, 26, p.c("orange", 4))
        cv.px(rx, 25, p.c("yellow", 5))

    # 3) Back-Left Seasoned Cedar Airship Cargo Crate (x=6..24, y=3..22)
    # 3/4 Top Lid Plane (y=3..9 — 7px visible top plane!)
    cv.rect(6, 3, 24, 9, p.c("soil", 4))
    cv.hline(6, 24, 3, p.c("darkwood", 1))
    cv.vline(6, 3, 9, p.c("darkwood", 1))
    cv.vline(24, 3, 9, p.c("darkwood", 1))
    cv.hline(7, 23, 4, p.c("soil", 5))
    cv.hline(7, 23, 6, p.c("soil", 3))
    cv.hline(7, 23, 8, p.c("soil", 5))
    cv.hline(6, 24, 9, p.c("darkwood", 1))

    # Crate Front Vertical Face (y=10..22) with recessed frame & diagonal carpentry brace
    cv.rect(6, 10, 24, 22, p.c("soil", 3))
    cv.vline(6, 10, 22, p.c("darkwood", 1))
    cv.vline(24, 10, 22, p.c("darkwood", 0))
    cv.hline(6, 24, 22, p.c("darkwood", 1))
    cv.rect(7, 10, 8, 21, p.c("soil", 4))
    cv.rect(22, 10, 23, 21, p.c("soil", 2))
    cv.rect(9, 11, 21, 20, p.c("soil", 2))
    cv.hline(9, 21, 14, p.c("soil", 1))
    cv.hline(9, 21, 17, p.c("soil", 1))
    for i in range(11):
        cv.px(9 + i, 11 + (i * 9) // 11, p.c("soil", 4))
        cv.px(10 + i, 11 + (i * 9) // 11, p.c("soil", 3))
    for cx0, cy0 in ((6, 3), (23, 3), (6, 9), (23, 9), (6, 21)):
        cv.rect(cx0, cy0, cx0 + 1, cy0 + 1, p.c("orange", 4))
        cv.px(cx0, cy0, p.c("yellow", 5))

    # 4) Back-Right Navy Canvas Skyship Tarp Bale + Small Brass-Bound Courier Case (x=24..41, y=2..18)
    cv.poly([(26, 6), (39, 6), (41, 9), (41, 17), (24, 17), (24, 8)], p.c("navy", 3))
    cv.hline(26, 39, 6, p.c("navy", 0))
    cv.vline(41, 9, 17, p.c("navy", 0))
    cv.rect(26, 7, 38, 9, p.c("blue", 4))
    cv.hline(27, 36, 7, p.c("blue", 5))
    cv.hline(25, 40, 10, p.c("navy", 4))
    for y in range(11, 17):
        for x in range(25, 41):
            cv.px(x, y, p.c("navy", 3) if (x + y) % 5 != 0 else p.c("navy", 2))
    # Glowing cyan aether pressure gauge cap on side of bale
    cv.rect(36, 10, 39, 13, p.c("cha", 4))
    cv.rect(37, 11, 38, 12, p.c("glass", 6))

    # Small crimson-leather & brass sky-courier dispatch valise perched atop tarp (x=27..36, y=2..7)
    valise_rows = [
        "bbbbbbbbbb",
        "bRRRRRRRRb",
        "brrrrrrrrb",
        "boorYYroob",
        "boorrrroob",
        "dddddddddd",
    ]
    cv.stamp_rows(
        27,
        2,
        valise_rows,
        {
            "b": p.c("brick", 1),
            "R": p.c("brick", 5),
            "r": p.c("brick", 3),
            "o": p.c("orange", 4),
            "Y": p.c("yellow", 5),
            "d": p.c("darkwood", 0),
        },
    )
    # Leather carry handle arching atop courier valise
    cv.hline(30, 33, 1, p.c("cha", 4))
    cv.px(31, 1, p.c("orange", 4))

    # 5) Woven Hemp Cargo Net Draped Across Crate & Canvas Bale (x=6..41, y=4..21)
    for y in range(4, 21):
        for x in range(7, 41):
            in_crate = (7 <= x <= 23 and 4 <= y <= 20)
            in_bale = (24 <= x <= 40 and 7 <= y <= 15)
            if not (in_crate or in_bale):
                continue
            d_plus = (x + y) % 6 == 0
            d_minus = (x - y) % 6 == 0
            if d_plus and d_minus:
                cv.px(x, y, p.c("yellow", 5))
                if y + 1 <= 20:
                    cv.px(x, y + 1, p.c("darkwood", 1))
            elif d_plus or d_minus:
                cv.px(x, y, p.c("straw", 4) if y < 11 else p.c("straw", 3))
    # Taut guy-ropes & brass turnbuckles anchoring cargo net to pallet corner D-rings
    cv.line(7, 19, 5, 25, p.c("straw", 4))
    cv.px(6, 22, p.c("orange", 4))
    cv.line(40, 14, 41, 25, p.c("straw", 3))
    cv.px(41, 20, p.c("orange", 4))

    # 6) Foreground-Right Burnished Brass-Bound Skyfarer Steamer Trunk (x=21..39, y=12..24)
    cv.rect(21, 12, 39, 16, p.c("wood", 3))
    cv.hline(21, 39, 12, p.c("darkwood", 0))
    cv.hline(22, 38, 13, p.c("wood", 5))
    cv.hline(22, 38, 14, p.c("wood", 4))
    cv.hline(21, 39, 16, p.c("orange", 4))
    cv.rect(21, 17, 39, 24, p.c("wood", 2))
    cv.hline(21, 39, 24, p.c("darkwood", 0))
    cv.vline(21, 12, 24, p.c("cha", 4))
    cv.vline(39, 12, 24, p.c("cha", 2))
    # Recessed mahogany panels, side brass carrying bail & twin vertical brass straps
    cv.rect(23, 18, 24, 22, p.c("wood", 1))
    cv.rect(36, 18, 37, 22, p.c("wood", 1))
    cv.rect(39, 18, 40, 20, p.c("cha", 5))
    for sx in (25, 35):
        cv.vline(sx, 12, 23, p.c("orange", 4))
        cv.px(sx, 13, p.c("yellow", 5))
        cv.px(sx, 16, p.c("yellow", 5))
        cv.px(sx, 19, p.c("yellow", 5))
    for bx, by in ((21, 12), (38, 12), (21, 23), (38, 23)):
        cv.rect(bx, by, bx + 1, by + 1, p.c("orange", 4))
        cv.px(bx, by, p.c("yellow", 5))
    # Central brass hasp lock plate & cyan aether ward seal
    lock_rows = [
        "oYo",
        "oGo",
        "oCo",
        "ooo",
    ]
    cv.stamp_rows(
        29,
        16,
        lock_rows,
        {
            "o": p.c("orange", 4),
            "Y": p.c("yellow", 5),
            "G": p.c("glass", 6),
            "C": p.c("teal", 4),
        },
    )

    # 7) Foreground-Left Thick Coiled Hemp Mooring Hawser & Brass Eye-Hook (x=6..20, y=19..29)
    for y in range(19, 29):
        for x in range(6, 19):
            nx = (x - 12.2) / 6.0
            ny = (y - 23.8) / 4.2
            r = math.hypot(nx, ny)
            if r <= 1.05:
                if r < 0.30:
                    cv.px(x, y, p.c("darkwood", 0))
                elif r > 0.92:
                    cv.px(x, y, p.c("straw", 0))
                else:
                    ring_band = int(r * 5.2) % 2
                    twist = (x + y) % 3 == 0
                    if y < 24 and ring_band == 1:
                        cv.px(x, y, p.c("yellow", 5) if twist else p.c("straw", 5))
                    elif ring_band == 1:
                        cv.px(x, y, p.c("straw", 4) if twist else p.c("straw", 3))
                    else:
                        cv.px(x, y, p.c("straw", 2) if y < 25 else p.c("straw", 1))
    cv.hline(14, 17, 27, p.c("straw", 4))
    cv.hline(14, 17, 28, p.c("straw", 1))
    cv.rect(17, 27, 19, 29, p.c("orange", 4))
    cv.px(18, 27, p.c("yellow", 5))
    cv.px(19, 28, p.c("cha", 1))

    return cv


# ============================================================================
# 6. si-f18-prop-telescope-tripod.png (32x48, 2x3)
#    Cliffside Brass Coin-Spyglass / Stargazer Telescope on wooden tripod
# ============================================================================


def build_telescope_tripod(p: LockedPalette) -> PixelCanvas:
    cv = PixelCanvas(32, 48, p)

    # 1) Grounded 2-step cliffside shadow connecting the three splayed tripod feet
    cv.contact_shadow_oval(
        cx=16.5,
        cy=41.8,
        rx=12.0,
        ry=4.2,
        inner=p.c("asphalt", 0),
        outer=p.c("pavement", 1),
    )

    # 2) Rear-Center Wooden Tripod Leg (recessed darker depth tone: x=14..17, y=26..40)
    for y in range(26, 40):
        cv.px(15, y, p.c("soil", 2))
        cv.px(16, y, p.c("darkwood", 1))
    cv.rect(15, 38, 16, 40, p.c("cha", 4))
    cv.px(15, 40, p.c("darkwood", 0))

    # Horizontal brass spreader tray, accessory eyepiece holder & central plumb-bob (y=32..37)
    cv.hline(9, 22, 33, p.c("cha", 5))
    cv.hline(10, 21, 34, p.c("cha", 2))
    cv.rect(13, 32, 18, 33, p.c("orange", 4))  # 3/4 brass accessory tray top!
    cv.px(14, 32, p.c("yellow", 5))
    cv.px(17, 32, p.c("glass", 6))             # Spare cyan star-filter lens on tray
    cv.vline(15, 28, 35, p.c("cha", 4))
    cv.rect(14, 35, 16, 36, p.c("orange", 4))
    cv.px(15, 35, p.c("yellow", 5))
    cv.px(15, 37, p.c("cha", 2))

    # 3) Front-Left & Front-Right Splayed Teak Tripod Legs (y=25..44)
    for step in range(19):
        y = 25 + step
        lx = int(round(12.5 - step * 0.42))
        cv.px(lx - 1, y, p.c("darkwood", 1))
        cv.px(lx, y, p.c("soil", 5) if step < 10 else p.c("soil", 4))
        cv.px(lx + 1, y, p.c("soil", 3))
        cv.px(lx + 2, y, p.c("darkwood", 0))
        if step in (8, 9):
            cv.hline(lx - 1, lx + 2, y, p.c("orange", 4) if step == 8 else p.c("cha", 3))

        rx = int(round(17.5 + step * 0.42))
        cv.px(rx - 1, y, p.c("darkwood", 1))
        cv.px(rx, y, p.c("soil", 4) if step < 8 else p.c("soil", 3))
        cv.px(rx + 1, y, p.c("soil", 2))
        cv.px(rx + 2, y, p.c("darkwood", 0))
        if step in (8, 9):
            cv.hline(rx - 1, rx + 2, y, p.c("orange", 4) if step == 8 else p.c("cha", 3))

    # Pointed brass ground spike ferrules + marble foot pads on cliff flagstones (y=42..45)
    cv.rect(4, 42, 6, 43, p.c("orange", 4))
    cv.px(4, 42, p.c("yellow", 5))
    cv.hline(3, 6, 44, p.c("white", 4))
    cv.px(5, 45, p.c("stone", 1))

    cv.rect(25, 42, 27, 43, p.c("cha", 5))
    cv.px(25, 42, p.c("orange", 4))
    cv.hline(25, 28, 44, p.c("coolwhite", 3))
    cv.px(26, 45, p.c("stone", 0))

    # 4) Central Clockwork Coin-Box & Brass Alt-Azimuth Yoke Mount (x=9..22, y=15..28)
    cv.hline(12, 19, 21, p.c("yellow", 5))
    cv.hline(11, 20, 22, p.c("orange", 4))
    for y in range(23, 28):
        cv.px(11, y, p.c("cha", 1))
        cv.px(20, y, p.c("cha", 0))
        for x in range(12, 20):
            cv.px(x, y, p.c("cha", 6) if x < 15 else (p.c("cha", 4) if x < 18 else p.c("cha", 3)))
    cv.hline(12, 19, 27, p.c("cha", 1))
    # Vertical coin-slot, brass coin-return button & glowing cyan ready-jewel
    cv.vline(14, 24, 25, p.c("cha", 1))
    cv.px(15, 24, p.c("orange", 5))
    cv.px(17, 24, p.c("glass", 6))
    cv.px(17, 25, p.c("teal", 3))
    # Left brass slow-motion azimuth handwheel & right counterweight arm
    cv.rect(9, 24, 10, 26, p.c("orange", 4))
    cv.px(9, 24, p.c("yellow", 5))
    cv.line(18, 19, 22, 22, p.c("cha", 3))
    cv.rect(21, 21, 23, 23, p.c("orange", 4))
    cv.px(21, 21, p.c("yellow", 5))

    # U-Shaped Brass Yoke Cradle & Toothed Elevation Sector Arc
    cv.vline(13, 16, 20, p.c("orange", 4))
    cv.vline(18, 15, 20, p.c("cha", 4))
    cv.hline(13, 18, 20, p.c("orange", 5))
    for ax, ay in ((12, 18), (13, 19), (17, 19), (18, 18), (19, 17)):
        cv.px(ax, ay, p.c("cha", 5))

    # 5) Tilted 3-Draw Stepped Brass Refractor Tube (aimed skyward upper-right: x=2..29, y=4..22)
    ax0, ay0 = 5.0, 20.0
    ax1, ay1 = 25.2, 9.2
    adx, ady = ax1 - ax0, ay1 - ay0
    alen = math.hypot(adx, ady)
    ux, uy = adx / alen, ady / alen
    nx, ny = uy, -ux

    for y in range(3, 24):
        for x in range(2, 30):
            px_dx = x - ax0
            px_dy = y - ay0
            s = px_dx * ux + px_dy * uy
            d = px_dx * nx + px_dy * ny
            if s < -1.0 or s > alen + 1.8:
                continue

            if s < 4.8:
                rad = 2.0
            elif s < 10.5:
                rad = 2.9
            elif s < 17.5:
                rad = 3.7
            else:
                rad = 4.7

            if abs(d) <= rad:
                is_collar = (4.4 <= s <= 5.3) or (10.1 <= s <= 11.1) or (13.2 <= s <= 14.4) or (17.1 <= s <= 18.2)
                if abs(d) >= rad - 0.85:
                    cv.px(x, y, p.c("cha", 2) if d > 0 else p.c("cha", 0))
                elif is_collar:
                    cv.px(x, y, p.c("yellow", 5) if d > 0.6 else (p.c("orange", 5) if d > -0.8 else p.c("cha", 4)))
                else:
                    if d > rad * 0.35:
                        cv.px(x, y, p.c("yellow", 5))
                    elif d > -rad * 0.05:
                        cv.px(x, y, p.c("orange", 5) if s >= 10.5 else p.c("orange", 4))
                    elif d > -rad * 0.48:
                        cv.px(x, y, p.c("orange", 3))
                    else:
                        cv.px(x, y, p.c("cha", 3))

    # 6) Eyepiece Bronze Ocular Cup, Star-Diagonal Prism & Parallel Mini Finder-Scope
    ocular_rows = [
        ".oY.",
        "cGGb",
        "bbbb",
    ]
    cv.stamp_rows(
        2,
        19,
        ocular_rows,
        {
            "o": p.c("orange", 4),
            "Y": p.c("yellow", 5),
            "c": p.c("glass", 6),
            "G": p.c("cha", 4),
            "b": p.c("cha", 1),
        },
    )
    cv.rect(7, 20, 8, 21, p.c("yellow", 5))
    cv.px(8, 21, p.c("orange", 4))

    cv.line(12, 11, 11, 9, p.c("cha", 2))
    cv.line(18, 8, 17, 6, p.c("cha", 2))
    for step in range(9):
        fx = 10 + step
        fy = 9 - (step * 4) // 8
        cv.px(fx, fy - 1, p.c("yellow", 5) if step % 3 != 0 else p.c("orange", 5))
        cv.px(fx, fy, p.c("orange", 3))
    cv.px(19, 4, p.c("cha", 2))
    cv.px(19, 5, p.c("glass", 6))

    # 7) Fully Bezel-Framed 3/4 Elliptical Cyan-Aether Objective Lens (x=23..29, y=4..14)
    for y in range(4, 14):
        for x in range(23, 30):
            du = ((x - 26.0) * 0.88 - (y - 9.0) * 0.47) / 2.6
            dv = ((x - 26.0) * 0.47 + (y - 9.0) * 0.88) / 4.3
            r2 = du * du + dv * dv
            if r2 <= 1.04:
                if r2 >= 0.66:
                    # Complete brass & bronze dew-shield bezel rim around entire lens perimeter!
                    if y <= 6:
                        cv.px(x, y, p.c("cha", 2) if r2 >= 0.86 else p.c("yellow", 5))
                    elif x >= 28 or y >= 12:
                        cv.px(x, y, p.c("cha", 1))
                    else:
                        cv.px(x, y, p.c("orange", 4))
                elif x + y <= 33:
                    cv.px(x, y, p.c("glass", 6))
                elif x + y <= 35:
                    cv.px(x, y, p.c("glass", 5))
                elif y < 10:
                    cv.px(x, y, p.c("teal", 3))
                else:
                    cv.px(x, y, p.c("glass", 2))
    # Crisp celestial specular starlight glint inside the objective lens
    cv.px(25, 7, p.c("white", 6))
    cv.px(26, 8, p.c("white", 6))
    cv.px(26, 11, p.c("glass", 5))

    return cv


# ============================================================================
# Strict Verification, Staging & Batch Orchestrator
# ============================================================================


F09_SPRITES: tuple[tuple[str, tuple[int, int], Callable[[LockedPalette], PixelCanvas]], ...] = (
    ("si-f18-prop-sundial-astrolabe.png", (48, 48), build_sundial_astrolabe),
    ("si-f18-prop-winged-valkyrie-statue.png", (48, 80), build_winged_valkyrie_statue),
    ("si-f18-prop-sky-notice-board.png", (48, 48), build_sky_notice_board),
    ("si-f18-prop-marble-park-bench.png", (48, 32), build_marble_park_bench),
    ("si-f18-prop-cargo-net-crates.png", (48, 32), build_cargo_net_crates),
    ("si-f18-prop-telescope-tripod.png", (32, 48), build_telescope_tripod),
)


def resolve_default_palette(repo_root: Path) -> Path:
    return repo_root / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"


def _iter_rgba_pixels(rgba: Image.Image) -> Iterable[tuple[int, int, int, int]]:
    get_flat = getattr(rgba, "get_flattened_data", None)
    if callable(get_flat):
        return get_flat()
    return rgba.getdata()


def verify_png_against_palette(png_path: Path, pal: LockedPalette, expected_size: tuple[int, int]) -> dict[str, int]:
    """Verify saved PNG bytes on disk for pv=0, av=0, #000000=0, and exact dimensions."""
    with Image.open(png_path) as im:
        rgba = im.convert("RGBA")
        if rgba.size != expected_size:
            raise AssertionError(f"{png_path.name}: size {rgba.size} != expected {expected_size}")
        pv = 0
        av = 0
        pure_black = 0
        opaque = 0
        for r, g, b, a in _iter_rgba_pixels(rgba):
            if a not in (0, 255):
                av += 1
            if a > 0:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    pure_black += 1
                if (r, g, b) not in pal.allowed_rgb:
                    pv += 1
        if pv != 0 or av != 0 or pure_black != 0 or opaque == 0:
            raise AssertionError(
                f"{png_path.name} failed gate: pv={pv}, av={av}, #000000={pure_black}, opaque={opaque}"
            )
        return {"pv": pv, "av": av, "black": pure_black, "opaque": opaque}


def generate_staged_and_copy(
    out_dir: Path,
    palette_path: Path,
    emit_x4_dir: Path | None = None,
) -> list[Path]:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs to out_dir."""
    pal = LockedPalette(palette_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    if emit_x4_dir is not None:
        emit_x4_dir.mkdir(parents=True, exist_ok=True)

    copied: list[Path] = []
    with tempfile.TemporaryDirectory(prefix="ogv2_f09_sky_") as tmp_str:
        stage_dir = Path(tmp_str)
        for filename, expected_wh, builder in F09_SPRITES:
            canvas = builder(pal)
            if (canvas.w, canvas.h) != expected_wh:
                raise AssertionError(f"{filename}: canvas {(canvas.w, canvas.h)} != {expected_wh}")
            staged_png = stage_dir / filename
            canvas.save_1x(staged_png)
            stats = verify_png_against_palette(staged_png, pal, expected_wh)

            dest = out_dir / filename
            shutil.copy2(staged_png, dest)
            verify_png_against_palette(dest, pal, expected_wh)
            copied.append(dest)

            if emit_x4_dir is not None:
                with Image.open(staged_png) as im:
                    im4 = im.convert("RGBA").resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
                    im4.save(emit_x4_dir / f"{dest.stem}-x4.png", format="PNG")
            print(
                f"[F09] {filename:38s} {expected_wh[0]:2d}x{expected_wh[1]:2d} "
                f"pv={stats['pv']} av={stats['av']} #000000={stats['black']} opaque={stats['opaque']}"
            )
    return copied


def main(argv: Iterable[str] | None = None) -> int:
    repo_root = Path(__file__).resolve().parents[3]
    parser = argparse.ArgumentParser(
        description="Generate F09 Gold Standard sky-island Outdoor Plaza & Relic Props B (6 PNGs)."
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=repo_root / "tiledata" / "sky-island" / "ogv2-f180" / "pieces",
        help="Destination directory for verified 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=resolve_default_palette(repo_root),
        help="Locked sky-island palette JSON path",
    )
    parser.add_argument(
        "--x4-dir",
        type=Path,
        default=None,
        help="Optional directory for 4x NEAREST preview PNGs",
    )
    args = parser.parse_args(list(argv) if argv is not None else None)
    generate_staged_and_copy(args.out, args.palette, emit_x4_dir=args.x4_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
