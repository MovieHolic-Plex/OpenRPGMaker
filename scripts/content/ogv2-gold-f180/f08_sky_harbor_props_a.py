#!/usr/bin/env python3
"""F08 — Authentic object-gen-v2 Gold Standard Sky-Island Harbor & Plaza Props A.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `sky-island`:
  1. si-f18-prop-dock-crane-hoist.png      (4x5 = 64x80px, type: "prop")
     Swiveling Bronze-and-Timber Airship Cargo Jib Crane with toothed turntable,
     stone dock plinth, counterweight, geared winch, iron chain hook & suspended
     slatted crate of glowing cyan/sapphire aether crystals.
  2. si-f18-prop-aether-fuel-pump.png      (3x3 = 48x48px, type: "prop")
     Pressurized Brass & Glass Aether-Gas Refueling Dispenser with glowing cyan
     sight cylinder, dual circular pressure dial gauges, coiled hose & brass nozzle.
  3. si-f18-prop-crystal-market-stall.png  (4x3 = 64x48px, type: "prop")
     Striped Celeste-Canopy Sky Bazaar Stall with faceted gem pictogram header,
     cut sapphire/emerald crystals, brass spyglasses & corked bottled clouds.
  4. si-f18-prop-skyfruit-bakery-stall.png (4x3 = 64x48px, type: "prop")
     Warm Cedar Market Stall with golden star-melon pictogram header, ribbed
     star-melons, fluffy cloud-bread baskets & amber sky-honey jars.
  5. si-f18-prop-aether-streetlamp.png     (2x4 = 32x64px, type: "prop")
     Wrought-Bronze Swan-Neck Streetlamp with filigree scroll brace suspending
     a hexagonal glowing cyan aether-crystal lantern over an octagonal stone plinth.
  6. si-f18-prop-windsock-mast.png         (2x4 = 32x64px, type: "prop")
     Airship Harbor Brass 3-Cup Anemometer, Wind Vane & Billowing Striped Celeste
     Windsock Mast anchored to a sky-stone mooring plinth with guy-wires.

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/sky-island.json`
    (pv=0, av=0, #000000=0).
  - Zero text/letters anywhere (pure pictograms & analog dial ticks only).
  - Material-colored [0] ramp contours (`cha[0]`, `soil[0]`, `stone[0]`,
    `steel[0]`, `blue[0]`, `glass[0]`, `foliage[0]`).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "sky-island" / "ogv2-f180" / "pieces"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Binary-Alpha 3/4 Pixel Canvas
# ===========================================================================


class PaletteBank:
    """Typed ramp lookup around sky-island.json returning exact opaque RGBA colors."""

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

    def contact_shadow_rounded_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        inner: RGBA,
        outer: RGBA,
    ) -> None:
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
    """Deterministic integer hash for repeatable stone, grain, and crystal facets."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return (n ^ (n >> 16)) & 0xFFFF


# ===========================================================================
# 1. si-f18-prop-dock-crane-hoist.png (4x5 = 64x80px)
#    Swiveling Bronze-and-Timber Airship Cargo Jib Crane with iron chain hook
#    & suspended crystal crate.
# ===========================================================================


def _draw_crane_plinth_and_turntable(cv: PixelCanvas, pal: PaletteBank) -> None:
    stone = pal.ramp("stone")
    steel = pal.ramp("steel")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Dual contact shadows: heavy dock plinth on left + detached hovering crate shadow on right
    cv.contact_shadow_ellipse(20.5, 73.2, 16.8, 4.8, asphalt[0], pave[1])
    cv.contact_shadow_ellipse(49.5, 74.2, 11.2, 3.3, asphalt[0], pave[1])

    # Stepped Octagonal Sky-Stone Dock Plinth (x=5..34, y=62..75)
    # 3/4 Sunlit Top Deck (y=62..67)
    for y in range(62, 68):
        inset = max(0, 64 - y) + (1 if y == 67 else 0)
        xl = 5 + inset
        xr = 34 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 62:
                cv.px(x, y, stone[0])
            elif y == 67:
                cv.px(x, y, stone[6] if x < 22 else stone[5])
            else:
                h = det_hash(x // 2, y, 7)
                if x < 16 and y <= 65:
                    cv.px(x, y, stone[6] if h % 4 != 0 else stone[5])
                elif x > 26:
                    cv.px(x, y, stone[4])
                else:
                    cv.px(x, y, stone[5])

    # 4 Iron Corner Anchor Bolts on Stone Top Deck
    for bx, by in ((9, 64), (30, 64), (7, 66), (32, 66)):
        cv.px(bx, by, steel[5])
        cv.px(bx + 1, by, steel[1])

    # Front Stepped Ashlar Stone Face (y=68..75)
    for y in range(68, 76):
        xl = 5 if y < 73 else 4
        xr = 34 if y < 73 else 35
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 75:
                cv.px(x, y, stone[0])
            elif y == 68:
                cv.px(x, y, stone[2])
            elif y == 73:
                cv.px(x, y, stone[5] if x < 21 else stone[3])
            else:
                joint = (y in (70, 72) and x % 7 == 0) or (y == 71)
                if joint:
                    cv.px(x, y, stone[1])
                elif x < 14:
                    cv.px(x, y, stone[4])
                elif x < 25:
                    cv.px(x, y, stone[3])
                else:
                    cv.px(x, y, stone[2])

    # Swiveling Toothed Wrought-Bronze Gear Turntable (cx=19.5, cy=61.5, rx=11.5, ry=3.8)
    def gear_ring_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.88:
            return cha[0]
        if ny > 0.30:
            # Toothed bronze gear front skirt
            tooth = (x % 3) == 0
            if tooth:
                return orange[4] if x < 19 else cha[5]
            return cha[2] if x < 22 else cha[1]
        if d < 0.48:
            return cha[2]
        return cha[6] if (nx < -0.15 and ny < 0.1) else (cha[5] if nx < 0.25 else cha[3])

    cv.fill_ellipse(19.5, 61.5, 11.5, 3.8, gear_ring_shader)

    # Central Bronze Pivot Collar Pedestal (x=14..25, y=56..60)
    cv.hline(14, 25, 56, cha[0])
    for y in range(57, 61):
        for x in range(14, 26):
            if x in (14, 25):
                cv.px(x, y, cha[0])
            elif y == 57:
                cv.px(x, y, orange[5] if x < 20 else cha[5])
            elif x < 18:
                cv.px(x, y, cha[6])
            elif x < 22:
                cv.px(x, y, cha[4])
            else:
                cv.px(x, y, cha[2])
    cv.hline(14, 25, 60, cha[0])


def _draw_crane_mast_counterweight_and_winch(cv: PixelCanvas, pal: PaletteBank) -> None:
    soil = pal.ramp("soil")
    earth = pal.ramp("earth")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    stone = pal.ramp("stone")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")

    # Cantilevered Left Counterweight Support Beams (x=8..16, y=42..51)
    cv.line(10, 50, 16, 54, soil[0])
    cv.line(10, 49, 16, 53, soil[3])
    cv.line(11, 48, 16, 52, soil[4])

    # Iron-Bound Sky-Stone Counterweight Ballast Box (x=3..14, y=37..49)
    # 3/4 Top Plane of Counterweight (y=37..41)
    for y in range(37, 42):
        xl = 4 if y == 37 else 3
        xr = 14
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 37:
                cv.px(x, y, steel[0])
            elif x in (6, 11):
                cv.px(x, y, steel[5] if y < 40 else steel[4])
            else:
                cv.px(x, y, stone[5] if x < 10 else stone[4])
    cv.hline(3, 14, 41, steel[1])

    # Front Face of Counterweight (y=42..49)
    for y in range(42, 50):
        for x in range(3, 15):
            if x in (3, 14) or y == 49:
                cv.px(x, y, steel[0])
            elif x in (6, 11):
                cv.px(x, y, steel[4] if y % 3 != 0 else steel[6])
            elif y == 45:
                cv.px(x, y, steel[2])
            else:
                cv.px(x, y, stone[3] if x < 9 else stone[2])

    # Twin Heavy Cedar Mast Timbers (x=15..24, y=12..56)
    for y in range(12, 57):
        for x in range(15, 25):
            if x in (15, 24):
                cv.px(x, y, soil[0])
            elif x in (19, 20):
                # Central recessed wrought-iron truss slot
                cv.px(x, y, kuro[1] if (y % 4 != 0) else steel[4])
            elif x in (16, 17):
                cv.px(x, y, earth[5] if x == 16 else soil[4])
            elif x == 18:
                cv.px(x, y, soil[3])
            elif x in (21, 22):
                cv.px(x, y, soil[3] if x == 21 else soil[2])
            else:
                cv.px(x, y, soil[1])

    # Riveted Wrought-Bronze Mast Collar Bands
    for by in (16, 27, 38, 52):
        cv.hline(14, 25, by, cha[0])
        for x in range(14, 26):
            if x in (14, 25):
                cv.px(x, y := by + 1, cha[0])
            elif x in (16, 20, 23):
                cv.px(x, by + 1, orange[5])
            else:
                cv.px(x, by + 1, cha[5] if x < 20 else cha[3])
        cv.hline(14, 25, by + 2, cha[1])

    # 3/4 Bronze Mast Cap & Spherical Swivel Finial (x=14..25, y=7..13)
    cv.box(14, 10, 25, 13, cha[0], cha[4])
    cv.hline(15, 24, 11, orange[5])
    cv.fill_ellipse(
        19.5,
        8.2,
        2.8,
        2.4,
        lambda _x, _y, nx, ny: cha[0]
        if math.hypot(nx, ny) > 0.82
        else (orange[5] if (nx < 0.0 and ny < 0.0) else (cha[6] if nx < 0.3 else cha[3])),
    )

    # Geared Winch Drum, Coiled Iron Chain & Spoked Bull-Wheel (x=11..30, y=44..54)
    # Coiled Chain Barrel (x=17..26, y=46..51)
    for y in range(46, 52):
        for x in range(17, 27):
            if y in (46, 51):
                cv.px(x, y, steel[0])
            else:
                rib = (x + (y % 2)) % 2 == 0
                if y == 47:
                    cv.px(x, y, steel[6] if rib else steel[4])
                elif y <= 49:
                    cv.px(x, y, steel[4] if rib else steel[2])
                else:
                    cv.px(x, y, steel[2] if rib else steel[1])

    # Spoked Bronze Bull-Gear Wheel on Left Cheek (cx=15, cy=48.5, r=4.6)
    def bull_gear_shader(x: int, y: int, nx: float, ny: float) -> RGBA | None:
        d = math.hypot(nx, ny)
        if d > 0.84:
            return cha[0] if ((x + y) % 2 == 0) else orange[4]
        if d > 0.62:
            return orange[5] if (nx < 0.1 and ny < 0.1) else cha[4]
        if d < 0.28:
            return steel[5] if nx < 0 else steel[2]
        if abs(nx) < 0.20 or abs(ny) < 0.20:
            return cha[5]
        return kuro[1]

    cv.fill_ellipse(15.0, 48.5, 4.6, 4.6, bull_gear_shader)

    # Right Crank Arm & Wooden Handle Grip (x=26..30, y=47..52)
    cv.vline(27, 47, 51, cha[0])
    cv.vline(26, 47, 51, cha[5])
    cv.hline(27, 30, 51, soil[0])
    cv.hline(27, 30, 50, earth[4])


def _draw_crane_jib_boom_and_rigging(cv: PixelCanvas, pal: PaletteBank) -> None:
    soil = pal.ramp("soil")
    earth = pal.ramp("earth")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    steel = pal.ramp("steel")

    # Lower Timber Knee-Brace Strut from Mast (24, 41) to Boom Midpoint (36, 24)
    for step in range(20):
        t = step / 19.0
        bx = int(round(24 + t * 12))
        by = int(round(41 - t * 17))
        cv.px(bx - 1, by, soil[0])
        cv.px(bx, by, earth[4])
        cv.px(bx + 1, by, soil[2])
        cv.px(bx + 2, by, soil[0])

    # Upper Tension Tie-Rod + Brass Turnbuckle from Mast Cap (24, 10) to Jib Tip (50, 9)
    cv.line(24, 10, 50, 9, steel[1])
    cv.line(24, 9, 50, 8, steel[5])
    # Brass Turnbuckle Sleeve in Middle (x=35..39, y=8..10)
    cv.rect(35, 8, 39, 10, cha[0])
    cv.hline(36, 38, 8, orange[5])
    cv.hline(36, 38, 9, cha[4])

    # Main 3/4 Angled Timber Jib Boom from (22, 32) up-right to (54, 10)
    boom_poly = [
        (21.0, 28.0),
        (52.0, 7.0),
        (55.0, 11.0),
        (23.0, 34.0),
    ]

    def boom_shader(x: int, y: int) -> RGBA:
        # Signed perpendicular offset from boom centerline
        t = (x - 22.0) / 31.0
        cy_top = 28.0 - t * 21.0
        dy = y - cy_top
        # Bronze reinforcement straps along boom
        strap = any(abs((x - sx) + (y - sy) * 0.6) < 1.3 for sx, sy in ((28, 25), (38, 18), (47, 12)))
        if dy <= 0.9 or dy >= 4.9:
            return cha[0] if strap else soil[0]
        if strap:
            return orange[5] if dy < 2.6 else cha[4]
        # 3/4 top sunlit cedar plane vs shadowed lower-front cheek
        if dy < 2.5:
            return earth[5] if (x + y) % 5 != 0 else earth[4]
        if dy < 3.6:
            return soil[3]
        return soil[2]

    cv.fill_polygon(boom_poly, boom_shader)

    # Vertical Iron Truss Tie between Tension Rod & Boom (x=37, y=10..17)
    cv.vline(37, 10, 17, steel[1])
    cv.vline(36, 10, 17, steel[5])

    # Jib Nose Wrought-Bronze Sheave Housing & Grooved Pulley Wheel (x=49..58, y=6..15)
    cv.fill_ellipse(
        53.5,
        11.0,
        4.2,
        4.0,
        lambda _x, _y, nx, ny: steel[0]
        if math.hypot(nx, ny) > 0.80
        else (steel[5] if (nx < 0.1 and ny < 0.1) else steel[3]),
    )
    # Bronze Cheek Bracket over Pulley Axle
    cv.box(49, 8, 55, 12, cha[0], cha[5])
    cv.hline(50, 54, 9, orange[5])
    cv.px(53, 10, steel[6])

    # Taut Hoist Chain along Underside of Boom from Winch (25, 46) to Jib Head (49, 14)
    cv.line(25, 46, 48, 14, steel[2], only_empty=True)


def _draw_crane_hook_and_crystal_crate(cv: PixelCanvas, pal: PaletteBank) -> None:
    steel = pal.ramp("steel")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    soil = pal.ramp("soil")
    earth = pal.ramp("earth")
    glass = pal.ramp("glass")
    blue = pal.ramp("blue")
    teal = pal.ramp("teal")
    white = pal.ramp("white")

    # Double-Reeved Heavy Iron Hoist Chain (x=49..53, y=14..32)
    for y in range(14, 33):
        link_open = (y % 3) == 1
        # Left chain fall (x=49..50)
        cv.px(49, y, steel[5] if link_open else steel[1])
        cv.px(50, y, steel[0] if link_open else steel[4])
        # Right chain fall (x=52..53)
        cv.px(52, y, steel[5] if not link_open else steel[1])
        cv.px(53, y, steel[0] if not link_open else steel[4])

    # Bronze Travelling Pulley Block (x=48..54, y=32..36)
    cv.box(48, 32, 54, 36, cha[0], cha[4])
    cv.hline(49, 53, 33, orange[5])
    cv.px(51, 34, steel[6])

    # Forged Steel Cargo Swivel C-Hook (x=48..53, y=37..42)
    cv.px(51, 37, steel[5])
    cv.px(50, 38, steel[5])
    cv.px(51, 38, steel[2])
    cv.px(49, 39, steel[6])
    cv.px(50, 39, steel[2])
    cv.px(49, 40, steel[5])
    cv.px(50, 40, steel[0])
    cv.hline(49, 52, 41, steel[4])
    cv.px(53, 40, steel[6])
    cv.hline(50, 52, 42, steel[0])

    # Four Taut Sling Chains Fanning to Suspended Crate Shackle Corners (y=41..47)
    cv.line(50, 41, 41, 47, steel[3])
    cv.line(51, 41, 57, 47, steel[2])
    cv.line(50, 42, 44, 51, steel[5])
    cv.line(51, 42, 55, 51, steel[4])

    # Suspended 3/4 Open-Top Slatted Aether-Crystal Cargo Crate (x=39..59, y=46..66)
    # 1) Crate 3/4 Top Interior Recessed Bed (x=40..58, y=47..53)
    cv.rect(40, 47, 58, 53, soil[1])
    cv.box(39, 46, 59, 53, soil[0])
    cv.hline(40, 58, 47, earth[4])

    # 2) Jutting Faceted Cyan & Sapphire Aether Crystals Rising out of Crate Top (y=43..52)
    crystal_spires = [
        # (cx, top_y, base_y, half_w, is_sapphire)
        (44, 44, 52, 2, True),
        (49, 42, 52, 3, False),
        (54, 44, 52, 2, False),
        (47, 46, 52, 2, True),
        (52, 46, 52, 2, False),
    ]
    for cx, ty, by, hw, is_sap in crystal_spires:
        for y in range(ty, by + 1):
            t = (y - ty) / max(1, by - ty)
            w = max(1, int(round(t * hw + 0.6)))
            for x in range(cx - w, cx + w + 1):
                if x in (cx - w, cx + w) or y == ty:
                    cv.px(x, y, blue[0] if is_sap else glass[0])
                elif x < cx:
                    cv.px(x, y, white[6] if y <= ty + 2 else (blue[5] if is_sap else glass[6]))
                elif x == cx:
                    cv.px(x, y, blue[4] if is_sap else teal[5])
                else:
                    cv.px(x, y, blue[2] if is_sap else glass[3])

    # Front Rim of 3/4 Crate Top Collar (y=52..53)
    cv.hline(39, 59, 52, soil[0])
    cv.hline(40, 58, 53, earth[5])

    # 3) Slatted Crate Front Wall with Luminous Crystal Glow Behind Slats (y=54..66)
    for y in range(54, 67):
        for x in range(39, 60):
            if x in (39, 59) or y == 66:
                cv.px(x, y, soil[0])
            elif x in (40, 41, 57, 58):
                # Corner vertical stiles
                cv.px(x, y, earth[4] if x in (40, 57) else soil[3])
            elif y in (54, 58, 62, 65):
                # Horizontal timber slats
                cv.px(x, y, earth[4] if x < 51 else soil[3])
            elif abs((x - 41) - (y - 54) * 1.3) <= 1.1:
                # Diagonal timber brace
                cv.px(x, y, earth[3])
            else:
                # Glowing cyan/sapphire crystals visible through slat gaps!
                cv.px(x, y, glass[6] if (x + y) % 4 == 0 else (teal[4] if x < 50 else blue[3]))

    # 4) Riveted Bronze Corner Brackets on Crate
    for bx, by in ((39, 46), (57, 46), (39, 52), (57, 52), (39, 64), (57, 64)):
        cv.rect(bx, by, bx + 2, by + 2, cha[0])
        cv.px(bx + 1, by + 1, orange[5])


def build_dock_crane_hoist(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 80)
    _draw_crane_plinth_and_turntable(cv, pal)
    _draw_crane_mast_counterweight_and_winch(cv, pal)
    _draw_crane_jib_boom_and_rigging(cv, pal)
    _draw_crane_hook_and_crystal_crate(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. si-f18-prop-aether-fuel-pump.png (3x3 = 48x48px)
#    Pressurized Brass & Glass Aether-Gas Refueling Dispenser with coiled hose
#    & dial gauges.
# ===========================================================================


def _draw_pump_island_and_aux_tank(cv: PixelCanvas, pal: PaletteBank) -> None:
    stone = pal.ramp("stone")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    blue = pal.ramp("blue")
    steel = pal.ramp("steel")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Grounded 2-tone Contact Shadow (x=4..44, y=40..46)
    cv.contact_shadow_rounded_rect(4, 40, 44, 46, asphalt[0], pave[1])

    # 3/4 Beveled Sky-Stone Safety Island Plinth (x=5..39, y=35..44)
    for y in range(35, 40):
        inset = max(0, 37 - y)
        xl = 5 + inset
        xr = 39 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 35:
                cv.px(x, y, stone[0])
            elif y == 39:
                cv.px(x, y, stone[6] if x < 25 else stone[5])
            else:
                cv.px(x, y, stone[5] if x < 24 else stone[4])

    for y in range(40, 45):
        for x in range(5, 40):
            if x in (5, 39) or y == 44:
                cv.px(x, y, stone[0])
            elif y == 40:
                cv.px(x, y, stone[2])
            elif x % 8 == 0:
                cv.px(x, y, stone[1])
            else:
                cv.px(x, y, stone[4] if x < 20 else stone[3])

    # Short Brass-and-Celeste Bumper Bollards at Island Corners (x=6..8, x=36..38)
    for bx in (6, 36):
        cv.box(bx, 31, bx + 2, 38, cha[0], cha[4])
        cv.px(bx + 1, 32, orange[5])
        cv.px(bx + 1, 34, blue[4])
        cv.px(bx + 1, 36, orange[4])

    # Left Auxiliary Pressurized Copper/Brass Stabilizer Bottle (x=9..13, y=23..37)
    cv.hline(10, 12, 23, cha[0])
    cv.hline(9, 13, 24, cha[0])
    cv.px(10, 24, orange[5])
    cv.px(11, 24, cha[5])
    for y in range(25, 38):
        cv.px(9, y, cha[0])
        cv.px(10, y, orange[4] if y not in (28, 33) else steel[5])
        cv.px(11, y, cha[5] if y not in (28, 33) else steel[3])
        cv.px(12, y, cha[2])
        cv.px(13, y, cha[0])
    cv.hline(9, 13, 37, cha[0])
    # Connecting brass pipe into main dispenser manifold
    cv.hline(12, 14, 26, steel[4])
    cv.hline(12, 14, 27, steel[1])


def _draw_pump_crown_and_glass_cylinder(cv: PixelCanvas, pal: PaletteBank) -> None:
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    glass = pal.ramp("glass")
    teal = pal.ramp("teal")
    white = pal.ramp("white")
    steel = pal.ramp("steel")

    # Top Luminous Cyan Aether Beacon Globe (cx=22.5, cy=5.2, rx=3.4, ry=2.8)
    def beacon_shader(_x: int, _y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.80:
            return glass[0]
        if nx < -0.1 and ny < -0.1:
            return white[6]
        if d < 0.45:
            return glass[6]
        return teal[4] if ny < 0.2 else glass[3]

    cv.fill_ellipse(22.5, 5.2, 3.4, 2.8, beacon_shader)
    cv.hline(20, 25, 8, cha[0])

    # 3/4 Domed Polished Brass Hood Cap (x=13..32, y=8..13)
    for y in range(8, 14):
        inset = max(0, 11 - y)
        xl = 13 + inset
        xr = 32 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 8:
                cv.px(x, y, cha[0])
            elif y == 13:
                cv.px(x, y, cha[1])
            elif y == 12:
                cv.px(x, y, orange[5] if x < 24 else cha[5])
            else:
                if x < 19:
                    cv.px(x, y, yellow[5] if y <= 10 else orange[5])
                elif x < 25:
                    cv.px(x, y, orange[4] if y <= 10 else cha[5])
                else:
                    cv.px(x, y, cha[3])

    # Visible Pressurized Glass Aether-Gas Sight Cylinder (x=14..31, y=14..24)
    for y in range(14, 25):
        # External Brass Tie-Rods on Left (x=14) and Right (x=31)
        cv.px(14, y, orange[4] if y % 2 == 0 else cha[5])
        cv.px(31, y, cha[3] if y % 2 == 0 else cha[1])

        # Thick Pressurized Cylinder Walls & Luminous Swirling Cyan Aether Gas (x=16..29)
        cv.px(15, y, glass[0])
        cv.px(30, y, glass[0])
        for x in range(16, 30):
            # Meniscus gas/liquid boundary around y=16..17
            wave = 16 + (1 if (x // 3) % 2 == 0 else 0)
            if x in (17, 18):
                # Crisp vertical glass reflection highlight
                cv.px(x, y, white[6] if x == 17 and y < 22 else glass[6])
            elif x == 28 and y in (16, 18, 20, 22):
                # Brass level graduation ticks
                cv.px(x, y, cha[5])
            elif y < wave:
                # Upper pressurized vapor head-space
                cv.px(x, y, glass[4] if x < 23 else glass[2])
            elif y == wave:
                # Bright glowing meniscus crest
                cv.px(x, y, white[5] if x < 24 else glass[6])
            else:
                # Swirling dense cyan-teal liquid aether + rising micro-bubbles
                bubble = (x, y) in ((21, 19), (24, 21), (22, 23), (26, 18))
                if bubble:
                    cv.px(x, y, white[6])
                elif x < 22:
                    cv.px(x, y, teal[5] if (x + y) % 3 != 0 else glass[5])
                elif x < 27:
                    cv.px(x, y, teal[4] if (x + y) % 2 == 0 else glass[4])
                else:
                    cv.px(x, y, glass[2])

    # 3/4 Brass Mid-Collar Deck (x=13..32, y=24..26)
    cv.hline(13, 32, 24, cha[0])
    for x in range(13, 33):
        cv.px(x, 25, cha[0] if x in (13, 32) else (orange[5] if x < 24 else cha[5]))
        cv.px(x, 26, cha[0] if x in (13, 32) else (cha[4] if x < 24 else cha[2]))


def _draw_pump_cabinet_gauges_and_hose(cv: PixelCanvas, pal: PaletteBank) -> None:
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    blue = pal.ramp("blue")
    white = pal.ramp("white")
    red = pal.ramp("red")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    navy = pal.ramp("navy")

    # Lower Celeste-Enamel & Riveted Bronze Compressor Cabinet (x=13..32, y=27..38)
    for y in range(27, 39):
        for x in range(13, 33):
            if x in (13, 32) or y == 38:
                cv.px(x, y, cha[0])
            elif x in (14, 31):
                # Riveted bronze vertical corner pilasters
                rivet = y in (28, 32, 36)
                if x == 14:
                    cv.px(x, y, orange[5] if rivet else cha[5])
                else:
                    cv.px(x, y, cha[5] if rivet else cha[2])
            elif y >= 36:
                # Lower compressor intake louver slots
                cv.px(x, y, kuro[1] if (x % 2 == 0 and y == 37) else steel[3])
            else:
                # Celeste sky-blue enameled steel recessed panel
                cv.px(x, y, blue[3] if x < 23 else blue[2])

    # Twin Circular Analog Pressure Dial Gauges (Left cx=18.5, Right cx=26.5, y=27..32)
    for gcx, needle_col in ((18, red[3]), (26, blue[2])):
        cv.box(gcx - 2, 27, gcx + 3, 32, cha[1], white[6])
        cv.px(gcx - 2, 27, blue[3])
        cv.px(gcx + 3, 27, blue[2])
        cv.px(gcx - 2, 32, blue[3])
        cv.px(gcx + 3, 32, blue[2])
        # Brass bezel highlights
        cv.hline(gcx - 1, gcx + 2, 27, orange[4])
        # Analog needle (zero text/digits!)
        cv.px(gcx, 30, kuro[1])
        cv.px(gcx + 1, 29, needle_col)
        cv.px(gcx - 1, 29, white[4])

    # Crimson & Brass Star-Wheel Shutoff Valve (x=20..25, y=33..36)
    cv.box(20, 33, 25, 36, red[0], red[3])
    cv.px(21, 33, red[5])
    cv.px(24, 33, red[4])
    cv.px(22, 34, orange[5])
    cv.px(23, 34, cha[5])

    # Right Side Brass Hose Hanger, Coiled Braided Hose & Trigger Nozzle (x=32..43, y=15..37)
    # Brass Side Manifold & Hanger Hook (x=32..36, y=20..23)
    cv.rect(32, 20, 35, 23, cha[0])
    cv.hline(33, 35, 21, orange[5])
    cv.px(36, 21, cha[5])
    cv.px(36, 20, orange[4])

    # Three Overlapping Loops of Armored Navy/Slate Pressure Hose (cx=37.5, cy=29.0)
    def hose_coil_shader(x: int, y: int, nx: float, ny: float) -> RGBA | None:
        d = math.hypot(nx, ny)
        if d < 0.44 or d > 0.96:
            return None
        if d > 0.84 or d < 0.54:
            return kuro[0]
        rib = (x + y) % 2 == 0
        if ny < -0.2 or nx < -0.2:
            return navy[4] if rib else kuro[5]
        return navy[2] if rib else kuro[2]

    cv.fill_ellipse(37.5, 29.0, 5.2, 6.8, hose_coil_shader)
    # Connect manifold down into hose loop
    cv.vline(33, 24, 28, kuro[1])
    cv.vline(34, 24, 28, navy[3])

    # Holstered Polished Brass Refueling Gun & Steel Spout (x=36..43, y=15..22)
    # Steel dispensing spout angled up-right
    cv.line(39, 19, 43, 15, steel[0])
    cv.line(38, 19, 42, 15, steel[6])
    cv.px(43, 16, steel[4])
    # Brass valve body & trigger guard
    cv.box(36, 18, 40, 22, cha[0], cha[5])
    cv.hline(37, 39, 19, orange[5])
    cv.px(38, 21, kuro[1])


def build_aether_fuel_pump(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_pump_island_and_aux_tank(cv, pal)
    _draw_pump_crown_and_glass_cylinder(cv, pal)
    _draw_pump_cabinet_gauges_and_hose(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. si-f18-prop-crystal-market-stall.png (4x3 = 64x48px)
#    Striped Celeste-Canopy Sky Bazaar Stall displaying cut sapphire/emerald
#    crystals, brass spyglasses & bottled clouds (gem pictogram header!).
# ===========================================================================


def _draw_crystal_stall_canopy_and_crest(cv: PixelCanvas, pal: PaletteBank) -> None:
    blue = pal.ramp("blue")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    navy = pal.ramp("navy")
    glass = pal.ramp("glass")
    foliage = pal.ramp("foliage")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Grounded 2-tone Stall Contact Shadow (x=3..61, y=40..46)
    cv.contact_shadow_rounded_rect(3, 40, 61, 46, asphalt[0], pave[1])

    # Bronze Upper Ridge Beam & Acorn Finials (x=5..58, y=4..5)
    cv.hline(7, 56, 4, cha[0])
    cv.hline(7, 56, 5, orange[4])
    for fx in (5, 57):
        cv.rect(fx, 3, fx + 1, 5, cha[0])
        cv.px(fx, 3, orange[5])
        cv.px(fx + 1, 4, cha[5])

    # 3/4 Sloped Striped Celeste-and-Cloud Canopy (y=5..16, widening x=7..56 -> x=3..60)
    for y in range(5, 17):
        t = (y - 5) / 11.0
        xl = int(round(7 - t * 4))
        xr = int(round(56 + t * 4))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 5:
                cv.px(x, y, blue[0])
                continue
            # 7 perspective-fanned stripes across canopy width
            u = (x - xl) / max(1.0, (xr - xl))
            stripe = min(6, int(u * 7.0))
            stripe_pos = (u * 7.0) - stripe
            is_celeste = (stripe % 2) == 0
            seam = stripe_pos < 0.08
            if is_celeste:
                if seam:
                    cv.px(x, y, blue[1])
                elif y <= 9:
                    cv.px(x, y, blue[5] if u < 0.65 else blue[4])
                elif y <= 13:
                    cv.px(x, y, blue[4] if u < 0.65 else blue[3])
                else:
                    cv.px(x, y, blue[3])
            else:
                if seam:
                    cv.px(x, y, cwhite[2])
                elif y <= 9:
                    cv.px(x, y, white[6] if u < 0.65 else white[5])
                elif y <= 13:
                    cv.px(x, y, white[5] if u < 0.65 else white[4])
                else:
                    cv.px(x, y, white[4])

    # Scalloped Front Valance Fringe & Golden Tassel Beads (x=3..60, y=16..20)
    cv.hline(3, 60, 16, blue[0])
    for x in range(3, 61):
        u = (x - 3) / 57.0
        stripe = min(6, int(u * 7.0))
        local = ((u * 7.0) - stripe) - 0.5
        drop = 20 if abs(local) < 0.28 else (19 if abs(local) < 0.44 else 18)
        is_celeste = (stripe % 2) == 0
        for y in range(17, drop + 1):
            if x in (3, 60) or y == drop:
                cv.px(x, y, blue[0] if is_celeste else cwhite[0])
            else:
                cv.px(x, y, blue[2] if is_celeste else white[3])
        if drop == 18 and 5 <= x <= 58 and abs(local) >= 0.44:
            cv.px(x, 19, orange[4])

    # Ornate Bronze Crest with Faceted Gem Pictogram Header (x=24..39, y=2..11 — ZERO TEXT!)
    for y in range(2, 12):
        inset = 2 if y in (2, 11) else (1 if y in (3, 10) else 0)
        xl = 24 + inset
        xr = 39 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (2, 11):
                cv.px(x, y, cha[0])
            elif x in (xl + 1, xr - 1) or y in (3, 10):
                cv.px(x, y, orange[5] if (x + y < 36) else cha[4])
            else:
                cv.px(x, y, navy[0] if y > 6 else navy[1])

    # Crisp Faceted Cut-Diamond / Sapphire Pictogram Centered at (31..32, 4..9)
    cv.hline(30, 33, 4, white[6])
    cv.hline(29, 34, 5, glass[6])
    cv.px(30, 5, white[6])
    cv.px(33, 5, blue[4])
    cv.hline(28, 35, 6, glass[5])
    cv.px(28, 6, glass[6])
    cv.px(31, 6, white[6])
    cv.px(34, 6, blue[3])
    cv.px(35, 6, blue[2])
    cv.hline(29, 34, 7, blue[4])
    cv.px(30, 7, glass[5])
    cv.px(33, 7, blue[2])
    cv.hline(30, 33, 8, blue[3])
    cv.px(31, 8, glass[4])
    cv.hline(31, 32, 9, blue[2])
    # Flanking tiny emerald sparkle dots inside plaque
    cv.px(26, 6, foliage[6])
    cv.px(37, 6, foliage[6])


def _draw_crystal_stall_posts_and_wares(cv: PixelCanvas, pal: PaletteBank) -> None:
    soil = pal.ramp("soil")
    earth = pal.ramp("earth")
    ink = pal.ramp("ink")
    navy = pal.ramp("navy")
    blue = pal.ramp("blue")
    glass = pal.ramp("glass")
    foliage = pal.ramp("foliage")
    green = pal.ramp("green")
    red = pal.ramp("red")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")

    # Deep Interior Bazaar Shade Backdrop (x=7..56, y=19..26) so glowing crystals pop
    for y in range(19, 26):
        for x in range(7, 57):
            cv.px(x, y, ink[0] if y < 22 else ink[1], only_empty=True)

    # Cedar Support Posts (x=5..7 and x=56..58, y=19..42)
    for px0 in (5, 56):
        for y in range(19, 43):
            cv.px(px0, y, soil[0])
            cv.px(px0 + 1, y, earth[4] if y > 21 else soil[3])
            cv.px(px0 + 2, y, soil[2])
            if px0 == 5:
                cv.px(px0 + 3, y, soil[0], only_empty=True)

    # Hanging Cyan Crystal Prism in Upper Alcove (x=24..26, y=19..23) & Brass Astrolabe on Right (x=40..43)
    cv.px(25, 19, cha[5])
    cv.vline(25, 20, 23, glass[6])
    cv.px(24, 21, white[6])
    cv.px(26, 21, blue[4])
    cv.px(24, 22, glass[5])
    cv.px(26, 22, blue[3])

    cv.box(39, 19, 42, 22, orange[4])
    cv.px(40, 20, yellow[5])
    cv.px(41, 21, cha[4])

    # 3/4 Velvet-Draped Cedar Counter Top Plane (x=5..58, y=25..33)
    cv.box(5, 25, 58, 33, soil[0], navy[1])
    cv.hline(6, 57, 25, earth[4])
    for y in range(26, 33):
        cv.px(6, y, earth[4])
        cv.px(57, y, soil[2])
        for x in range(7, 57):
            cv.px(x, y, navy[2] if (x + y) % 7 == 0 else (navy[1] if y < 30 else navy[0]))
    cv.hline(6, 57, 32, earth[5])

    # --- ZONE 1 (Left x=9..23): Cut Sapphire Clusters & Faceted Emerald Prisms ---
    # Velvet jewelry cushion
    cv.rect(9, 28, 23, 31, navy[0])
    cv.hline(9, 23, 28, cha[5])
    # Tall Pointed Cut Sapphire Spires (x=10..16, y=21..30)
    for sx, top_y, col_hi, col_lo in ((11, 23, glass[6], blue[3]), (13, 21, white[6], blue[4]), (15, 23, blue[5], blue[2])):
        cv.px(sx, top_y - 1, blue[0])
        cv.px(sx, top_y, white[6])
        for y in range(top_y + 1, 30):
            cv.px(sx - 1, y, blue[0], only_empty=(sx > 11))
            cv.px(sx, y, col_hi if y <= top_y + 2 else blue[4])
            cv.px(sx + 1, y, col_lo)
            cv.px(sx + 2, y, blue[0], only_empty=True)
    # Cut Emerald Prisms & Ruby Cabochon (x=17..23, y=22..30)
    for ex, top_y in ((18, 22), (21, 24)):
        for y in range(top_y, 30):
            cv.px(ex - 1, y, foliage[0])
            cv.px(ex, y, green[5] if y <= top_y + 2 else foliage[6])
            cv.px(ex + 1, y, foliage[4])
            cv.px(ex + 2, y, foliage[0])
    # Small Ruby Accent Gem
    cv.rect(15, 29, 16, 30, red[4])
    cv.px(15, 29, red[5])

    # --- ZONE 2 (Center x=25..39): Polished Brass Spyglasses & Loupe ---
    # Wooden cradle mat
    cv.rect(25, 27, 39, 31, soil[2])
    cv.box(25, 27, 39, 31, soil[0])
    # Spyglass 1 (angled left-to-right x=26..35, y=24..28)
    for step in range(10):
        sx = 26 + step
        sy = 27 - (step // 3)
        cv.px(sx, sy - 1, cha[0])
        cv.px(sx, sy, yellow[5] if step in (0, 4, 8) else orange[5])
        cv.px(sx, sy + 1, cha[4] if step < 6 else cha[3])
        cv.px(sx, sy + 2, cha[0])
    # Cyan objective glass lens at front-right end of spyglass 1
    cv.px(36, 24, white[6])
    cv.px(36, 25, glass[5])
    cv.px(37, 24, glass[0])
    cv.px(37, 25, glass[0])

    # Spyglass 2 (shorter compact brass telescope x=27..34, y=29..31)
    for sx in range(27, 35):
        cv.px(sx, 29, yellow[5] if sx in (27, 31, 34) else orange[4])
        cv.px(sx, 30, cha[3])
    cv.px(35, 29, glass[6])
    cv.px(35, 30, glass[4])
    # Brass Navigator Compass (x=36..38, y=28..30)
    cv.box(36, 28, 38, 30, orange[4], white[6])
    cv.px(37, 29, red[3])

    # --- ZONE 3 (Right x=41..55): Three Corked Bottled Clouds ---
    for bx, by_top in ((42, 22), (47, 20), (52, 22)):
        # Cork stopper
        cv.hline(bx + 1, bx + 2, by_top, earth[4])
        cv.hline(bx + 1, bx + 2, by_top + 1, soil[2])
        # Glass bottle neck & rim
        cv.hline(bx, bx + 3, by_top + 2, glass[5])
        # Plump glass apothecary jar body (w=5, h=7)
        for y in range(by_top + 3, 31):
            cv.px(bx - 1, y, glass[0])
            cv.px(bx + 4, y, glass[0])
            for x in range(bx, bx + 4):
                # Miniature swirling puffy white cloud inside jar!
                in_cloud = (by_top + 5 <= y <= 29) and (bx <= x <= bx + 3)
                if x == bx and y <= by_top + 5:
                    cv.px(x, y, white[6])
                elif in_cloud:
                    cv.px(x, y, white[6] if (x + y) % 2 == 0 else (white[5] if y < 29 else cwhite[3]))
                else:
                    cv.px(x, y, glass[4] if x < bx + 2 else glass[2])
        cv.hline(bx, bx + 3, 31, glass[0])


def _draw_crystal_stall_front_skirt(cv: PixelCanvas, pal: PaletteBank) -> None:
    soil = pal.ramp("soil")
    earth = pal.ramp("earth")
    blue = pal.ramp("blue")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    glass = pal.ramp("glass")
    teal = pal.ramp("teal")
    white = pal.ramp("white")

    # Carved Cedar Stall Front Skirt (x=5..58, y=33..43)
    for y in range(33, 44):
        for x in range(5, 59):
            if x in (5, 58) or y == 43:
                cv.px(x, y, soil[0])
            elif y == 33:
                cv.px(x, y, soil[1])
            elif x % 6 == 0:
                cv.px(x, y, soil[1])
            else:
                cv.px(x, y, earth[3] if x < 34 else soil[3])

    # Draped Celeste Merchant Banner Cloth at Center (x=23..40, y=33..41 — geometric diamond trim, zero text!)
    for y in range(33, 42):
        inset = 1 if y == 41 else 0
        for x in range(23 + inset, 41 - inset):
            if x in (23 + inset, 40 - inset) or y == 41:
                cv.px(x, y, blue[0])
            elif y == 39:
                cv.px(x, y, orange[4] if x % 2 == 0 else cha[5])
            elif (x in (29, 34) and y == 36) or (x in (31, 32) and y in (35, 37)):
                # Embroidered golden diamond motif
                cv.px(x, y, orange[5])
            elif x in (30, 33) and y == 36:
                cv.px(x, y, white[6])
            else:
                cv.px(x, y, blue[3] if (x // 3) % 2 == 0 else blue[2])

    # Floor Crate of Raw Cyan Quartz Shards in Front-Left (x=10..20, y=36..44)
    for x in range(11, 20):
        h_top = 34 if x in (13, 16, 17) else 35
        for y in range(h_top, 38):
            cv.px(x, y, white[6] if y == h_top else (glass[5] if x % 2 == 0 else teal[4]))
    cv.box(10, 38, 20, 44, soil[0], earth[3])
    cv.hline(11, 19, 39, earth[5])
    cv.hline(11, 19, 41, soil[2])


def build_crystal_market_stall(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_crystal_stall_canopy_and_crest(cv, pal)
    _draw_crystal_stall_posts_and_wares(cv, pal)
    _draw_crystal_stall_front_skirt(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. si-f18-prop-skyfruit-bakery-stall.png (4x3 = 64x48px)
#    Warm Cedar Market Stall laden with golden star-melons, cloud-bread baskets
#    & honey jars.
# ===========================================================================


def _draw_bakery_canopy_and_star_crest(cv: PixelCanvas, pal: PaletteBank) -> None:
    soil = pal.ramp("soil")
    earth = pal.ramp("earth")
    orange = pal.ramp("orange")
    aka = pal.ramp("aka")
    cream = pal.ramp("cream")
    yellow = pal.ramp("yellow")
    foliage = pal.ramp("foliage")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Grounded 2-tone Contact Shadow (x=3..61, y=40..46)
    cv.contact_shadow_rounded_rect(3, 40, 61, 46, asphalt[0], pave[1])

    # Warm Cedar Ridge Beam & Carved End Finials (x=5..58, y=4..5)
    cv.hline(7, 56, 4, soil[0])
    cv.hline(7, 56, 5, earth[5])
    for fx in (5, 57):
        cv.box(fx, 3, fx + 1, 5, soil[0], earth[4])
        cv.px(fx, 3, yellow[4])

    # 3/4 Sloped Striped Warm-Apricot & Cream Awning with Cedar Battens (y=5..16)
    for y in range(5, 17):
        t = (y - 5) / 11.0
        xl = int(round(7 - t * 4))
        xr = int(round(56 + t * 4))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 5:
                cv.px(x, y, soil[0])
                continue
            u = (x - xl) / max(1.0, (xr - xl))
            stripe = min(6, int(u * 7.0))
            stripe_pos = (u * 7.0) - stripe
            is_warm = (stripe % 2) == 0
            batten = stripe_pos < 0.08
            if batten:
                cv.px(x, y, earth[2] if y > 10 else earth[3])
            elif is_warm:
                if y <= 9:
                    cv.px(x, y, orange[5] if u < 0.6 else aka[6])
                elif y <= 13:
                    cv.px(x, y, orange[4] if u < 0.6 else aka[5])
                else:
                    cv.px(x, y, orange[3])
            else:
                if y <= 9:
                    cv.px(x, y, cream[6] if u < 0.6 else yellow[5])
                elif y <= 13:
                    cv.px(x, y, cream[5] if u < 0.6 else yellow[4])
                else:
                    cv.px(x, y, cream[4])

    # Scalloped Warm Valance Trim (x=3..60, y=16..19)
    cv.hline(3, 60, 16, soil[0])
    for x in range(3, 61):
        u = (x - 3) / 57.0
        stripe = min(6, int(u * 7.0))
        local = ((u * 7.0) - stripe) - 0.5
        drop = 19 if abs(local) < 0.34 else 18
        is_warm = (stripe % 2) == 0
        for y in range(17, drop + 1):
            if x in (3, 60) or y == drop:
                cv.px(x, y, soil[0])
            else:
                cv.px(x, y, orange[3] if is_warm else cream[4])

    # Carved Cedar Sign Plaque with Golden Star-Melon Pictogram (x=24..39, y=2..11 — ZERO TEXT!)
    for y in range(2, 12):
        inset = 2 if y in (2, 11) else (1 if y in (3, 10) else 0)
        xl = 24 + inset
        xr = 39 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (2, 11):
                cv.px(x, y, soil[0])
            elif x in (xl + 1, xr - 1) or y in (3, 10):
                cv.px(x, y, earth[5] if x + y < 36 else earth[3])
            else:
                cv.px(x, y, soil[1])

    # Crisp 5-Point Golden Star-Melon + Green Leaf Pictogram Centered at (31..32, 4..9)
    cv.px(32, 4, foliage[6])
    cv.px(31, 4, yellow[5])
    cv.hline(31, 32, 5, yellow[5])
    cv.hline(29, 34, 6, orange[5])
    cv.px(31, 6, yellow[5])
    cv.px(32, 6, yellow[5])
    cv.hline(30, 33, 7, orange[5])
    cv.px(31, 7, yellow[5])
    cv.px(30, 8, orange[5])
    cv.px(33, 8, orange[4])
    cv.px(29, 9, orange[4])
    cv.px(34, 9, orange[3])


def _draw_bakery_counter_and_goods(cv: PixelCanvas, pal: PaletteBank) -> None:
    soil = pal.ramp("soil")
    earth = pal.ramp("earth")
    wood = pal.ramp("wood")
    straw = pal.ramp("straw")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    red = pal.ramp("red")
    foliage = pal.ramp("foliage")
    white = pal.ramp("white")
    cream = pal.ramp("cream")
    cwhite = pal.ramp("coolwhite")
    cha = pal.ramp("cha")

    # Warm Cedar Interior Backdrop & Corner Posts (x=5..58, y=19..33)
    for y in range(19, 26):
        for x in range(7, 57):
            cv.px(x, y, wood[0] if y < 22 else wood[1], only_empty=True)

    for px0 in (5, 56):
        for y in range(19, 43):
            cv.px(px0, y, soil[0])
            cv.px(px0 + 1, y, earth[5] if px0 == 5 else earth[4])
            cv.px(px0 + 2, y, earth[3])
            if px0 == 5:
                cv.px(px0 + 3, y, soil[0], only_empty=True)

    # Hanging Braided Pretzel Wreath in Alcove (x=21..24, y=19..22) & Brass Scale (x=40..44)
    cv.box(21, 19, 24, 22, orange[4])
    cv.px(21, 19, yellow[5])
    cv.px(22, 19, red[3])
    cv.px(42, 19, cha[5])
    cv.hline(40, 44, 20, orange[4])
    cv.px(40, 21, cha[4])
    cv.px(44, 21, cha[4])
    cv.hline(39, 41, 22, yellow[4])
    cv.hline(43, 45, 22, yellow[4])

    # 3/4 Warm Cedar Plank Counter Top (x=5..58, y=25..33)
    cv.box(5, 25, 58, 33, soil[0], earth[3])
    for y in range(26, 33):
        for x in range(6, 58):
            plank_seam = (y == 29) or (x % 9 == 0)
            if plank_seam:
                cv.px(x, y, earth[1])
            else:
                cv.px(x, y, earth[5] if y >= 31 else (earth[4] if x < 36 else earth[3]))

    # --- ZONE 1 (Left x=8..23): Golden Star-Melons (Whole Ribbed + Sliced Star Core) ---
    cv.box(8, 27, 23, 31, soil[0], earth[2])
    # 3 Plump Ribbed Golden Star-Melons
    for mcx, mcy in ((11.5, 25.5), (16.5, 24.5), (14.0, 28.2)):
        def melon_shader(x: int, _y: int, nx: float, ny: float) -> RGBA:
            d = math.hypot(nx, ny)
            if d > 0.82:
                return orange[1]
            rib = int((nx + 1.0) * 3.0) % 2 == 0
            if nx < -0.15 and ny < 0.0:
                return yellow[5]
            if d < 0.65:
                return orange[5] if rib else orange[4]
            return orange[3]

        cv.fill_ellipse(mcx, mcy, 3.0, 2.5, melon_shader)
        cv.px(int(mcx), int(mcy - 2.6), foliage[5])
        cv.px(int(mcx) + 1, int(mcy - 2.6), foliage[3])

    # Halved Star-Melon Showing Golden-Coral Star Seed Core (x=18..22, y=26..30)
    cv.fill_ellipse(
        20.2,
        28.2,
        2.6,
        2.2,
        lambda _x, _y, nx, ny: foliage[2]
        if math.hypot(nx, ny) > 0.78
        else (yellow[5] if math.hypot(nx, ny) > 0.42 else red[4]),
    )
    cv.px(20, 28, yellow[5])

    # --- ZONE 2 (Center x=25..41): Two Woven Baskets of Fluffy Cloud-Bread & Braided Loaves ---
    # Basket A (Snow-White Puffy Cloud-Buns x=25..32, y=22..31)
    for bcx, bcy in ((27.2, 24.5), (30.2, 24.5), (28.8, 22.8), (26.8, 26.2), (30.6, 26.2)):
        cv.fill_ellipse(
            bcx,
            bcy,
            2.1,
            1.7,
            lambda _x, _y, nx, ny: cwhite[1]
            if math.hypot(nx, ny) > 0.80
            else (white[6] if (nx < 0.1 and ny < 0.1) else cream[5]),
        )
    # Tiny golden crust glaze dots on cloud-buns
    cv.px(28, 22, orange[4])
    cv.px(27, 24, orange[4])
    cv.px(30, 24, orange[4])
    # Wicker rim & basket base A
    cv.box(25, 27, 32, 31, soil[0], straw[4])
    for x in range(26, 32):
        cv.px(x, 28, straw[5] if x % 2 == 0 else earth[3])
        cv.px(x, 29, earth[3] if x % 2 == 0 else straw[3])

    # Basket B (Golden-Glazed Braided Sky-Loaves x=34..41, y=23..31)
    for lx, ly in ((35, 24), (38, 24), (36, 26)):
        cv.box(lx, ly, lx + 3, ly + 2, orange[1], orange[4])
        cv.px(lx + 1, ly, yellow[5])
        cv.px(lx + 2, ly + 1, orange[5])
        cv.px(lx + 1, ly + 1, white[6])
    cv.box(34, 27, 41, 31, soil[0], straw[4])
    for x in range(35, 41):
        cv.px(x, 28, straw[5] if x % 2 == 0 else earth[3])
        cv.px(x, 29, earth[3] if x % 2 == 0 else straw[3])

    # --- ZONE 3 (Right x=43..55): Tiered Riser of 4 Amber Sky-Honey Jars ---
    cv.rect(43, 27, 55, 31, earth[2])
    cv.hline(43, 55, 27, earth[5])
    for jx, jy in ((44, 22), (48, 21), (52, 22), (46, 25)):
        # Ruffled cream cloth bonnet + red twine ribbon
        cv.hline(jx, jx + 2, jy, cream[6])
        cv.hline(jx, jx + 2, jy + 1, red[3])
        # Glowing golden-amber honey jar body
        for y in range(jy + 2, jy + 6):
            if y >= 31:
                break
            cv.px(jx - 1, y, orange[1])
            cv.px(jx + 3, y, orange[1])
            cv.px(jx, y, white[6] if y == jy + 2 else yellow[5])
            cv.px(jx + 1, y, orange[5] if y < jy + 4 else orange[4])
            cv.px(jx + 2, y, orange[3])
        if jy + 6 <= 31:
            cv.hline(jx, jx + 2, jy + 6, orange[1])


def _draw_bakery_front_apron_and_sacks(cv: PixelCanvas, pal: PaletteBank) -> None:
    soil = pal.ramp("soil")
    earth = pal.ramp("earth")
    straw = pal.ramp("straw")
    cream = pal.ramp("cream")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    red = pal.ramp("red")
    foliage = pal.ramp("foliage")

    # Tongue-and-Groove Warm Cedar Front Skirt (x=5..58, y=33..43)
    for y in range(33, 44):
        for x in range(5, 59):
            if x in (5, 58) or y == 43:
                cv.px(x, y, soil[0])
            elif y == 33:
                cv.px(x, y, soil[1])
            elif x % 5 == 0:
                cv.px(x, y, earth[1])
            else:
                cv.px(x, y, earth[4] if x < 33 else earth[3])

    # Draped Warm Cream Linen Bakery Runner at Center (x=24..39, y=33..40)
    for y in range(33, 41):
        for x in range(24, 40):
            if x in (24, 39) or y == 40:
                cv.px(x, y, earth[1])
            elif y == 38:
                cv.px(x, y, orange[4] if x % 2 == 0 else red[3])
            else:
                cv.px(x, y, cream[5] if x < 33 else cream[4])

    # Tied Burlap Sky-Flour Sack at Front-Left Base (x=9..17, y=35..44)
    cv.hline(12, 14, 35, straw[4])
    cv.hline(11, 15, 36, red[3])
    cv.fill_ellipse(
        13.0,
        40.2,
        4.2,
        3.8,
        lambda _x, _y, nx, ny: soil[0]
        if math.hypot(nx, ny) > 0.83
        else (straw[5] if (nx < 0.0 and ny < 0.1) else (straw[4] if nx < 0.35 else straw[2])),
    )

    # Overflow Wicker Basket of Golden Star-Melons at Front-Right Base (x=46..56, y=35..44)
    for mcx in (49.0, 53.0):
        cv.fill_ellipse(
            mcx,
            37.0,
            2.3,
            2.0,
            lambda _x, _y, nx, ny: orange[1]
            if math.hypot(nx, ny) > 0.80
            else (yellow[5] if nx < 0 else orange[4]),
        )
        cv.px(int(mcx), 35, foliage[5])
    cv.box(46, 38, 56, 44, soil[0], straw[3])
    for x in range(47, 56):
        cv.px(x, 39, straw[5] if x % 2 == 0 else earth[3])
        cv.px(x, 41, earth[3] if x % 2 == 0 else straw[2])


def build_skyfruit_bakery_stall(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_bakery_canopy_and_star_crest(cv, pal)
    _draw_bakery_counter_and_goods(cv, pal)
    _draw_bakery_front_apron_and_sacks(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. si-f18-prop-aether-streetlamp.png (2x4 = 32x64px)
#    Wrought-Bronze Swan-Neck Streetlamp suspending a glowing cyan
#    aether-crystal lantern + stone plinth.
# ===========================================================================


def _draw_streetlamp_stone_plinth(cv: PixelCanvas, pal: PaletteBank) -> None:
    stone = pal.ramp("stone")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    glass = pal.ramp("glass")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Grounded 2-tone Contact Shadow (shifted bottom-right under lantern overhang)
    cv.contact_shadow_ellipse(16.8, 58.5, 11.5, 3.6, asphalt[0], pave[1])

    # Stepped Lower Stone Footing (x=4..21, y=56..60)
    for y in range(56, 61):
        for x in range(4, 22):
            if x in (4, 21) or y == 60:
                cv.px(x, y, stone[0])
            elif y == 56:
                cv.px(x, y, stone[5] if x < 15 else glass[5])
            else:
                cv.px(x, y, stone[4] if x < 13 else (stone[3] if x < 18 else stone[2]))

    # Carved Octagonal Stone Pedestal Die with Inlaid Bronze Medallion (x=6..19, y=48..55)
    for y in range(48, 56):
        for x in range(6, 20):
            if x in (6, 19):
                cv.px(x, y, stone[0])
            elif 9 <= x <= 16 and 50 <= y <= 54:
                # Recessed panel with bronze diamond medallion
                if (x in (12, 13) and y in (51, 53)) or (x in (11, 14) and y == 52):
                    cv.px(x, y, orange[5] if x <= 12 else cha[4])
                elif x in (12, 13) and y == 52:
                    cv.px(x, y, glass[6])
                else:
                    cv.px(x, y, stone[2])
            else:
                cv.px(x, y, stone[5] if x < 10 else (stone[4] if x < 16 else stone[3]))

    # 3/4 Beveled Sky-Stone Pedestal Cap with Cyan Lantern Catch-Light (x=5..20, y=44..48)
    for y in range(44, 49):
        inset = 1 if y in (44, 45) else 0
        xl = 5 + inset
        xr = 20 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 44:
                cv.px(x, y, stone[0])
            elif y == 48:
                cv.px(x, y, stone[2])
            elif x >= 15 and y <= 47:
                # Soft cyan skylight glow from overhead crystal lantern!
                cv.px(x, y, glass[6] if y == 46 else glass[5])
            else:
                cv.px(x, y, stone[6] if x < 13 else stone[5])


def _draw_streetlamp_column_and_swan_neck(cv: PixelCanvas, pal: PaletteBank) -> None:
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    kuro = pal.ramp("kuro")

    # Cast-Bronze Bell-Shaped Column Base (x=9..16, y=40..45)
    cv.hline(10, 15, 40, cha[0])
    for y in range(41, 46):
        w_extra = 1 if y >= 43 else 0
        xl = 10 - w_extra
        xr = 15 + w_extra
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 45:
                cv.px(x, y, cha[0])
            elif y == 43:
                cv.px(x, y, orange[5] if x <= 13 else cha[4])
            else:
                cv.px(x, y, cha[6] if x <= 11 else (cha[4] if x <= 13 else cha[2]))

    # Fluted Wrought-Bronze Post Shaft (x=11..14, y=16..40)
    for y in range(16, 41):
        cv.px(11, y, cha[0])
        cv.px(12, y, orange[4] if y % 4 != 0 else yellow[5])
        cv.px(13, y, cha[4])
        cv.px(14, y, cha[0])

    # Decorative Ring Collars & Double-Scroll Crossbar Banneret Bracket
    for cy in (34, 25):
        cv.hline(10, 15, cy, cha[0])
        cv.hline(10, 15, cy + 1, orange[5])
        cv.px(10, cy + 1, cha[0])
        cv.px(15, cy + 1, cha[0])
    # Crossbar scroll ears at y=25..27 (x=8..17)
    cv.hline(8, 17, 26, cha[5])
    cv.px(8, 27, orange[4])
    cv.px(17, 27, cha[3])
    cv.px(9, 27, cha[0])
    cv.px(16, 27, cha[0])

    # Sweeping Wrought-Bronze Swan-Neck Arch (from shaft x=12..13,y=16 over crest x=18,y=4 to x=23,y=13)
    arch_pts = [
        (12, 16), (12, 13), (13, 10), (14, 8), (15, 6), (17, 5),
        (19, 5), (21, 6), (22, 8), (23, 10), (23, 13),
    ]
    for i in range(len(arch_pts) - 1):
        x0, y0 = arch_pts[i]
        x1, y1 = arch_pts[i + 1]
        cv.line(x0 - 1, y0, x1 - 1, y1, cha[0])
        cv.line(x0, y0 - 1, x1, y1 - 1, cha[0])
        cv.line(x0 + 1, y0 + 1, x1 + 1, y1 + 1, cha[0])
    for i in range(len(arch_pts) - 1):
        x0, y0 = arch_pts[i]
        x1, y1 = arch_pts[i + 1]
        cv.line(x0, y0, x1, y1, orange[5] if y0 <= 9 else cha[5])
        cv.line(x0, y0 + 1, x1, y1 + 1, cha[3])

    # Bronze Crest Spire Finial on Top of Swan-Neck Arch (x=18, y=2..4)
    cv.px(18, 2, yellow[5])
    cv.px(18, 3, orange[5])
    cv.px(17, 4, cha[0])
    cv.px(18, 4, cha[5])
    cv.px(19, 4, cha[0])

    # Delicate S-Scroll Wrought Filigree Brace Inside Arch (x=14..21, y=9..21)
    cv.line(14, 21, 21, 9, kuro[1], only_empty=True)
    cv.line(14, 20, 20, 9, cha[4], only_empty=True)
    # Spiral curl medallions inside brace
    cv.px(16, 15, orange[4])
    cv.px(17, 16, cha[5])
    cv.px(19, 12, orange[4])
    cv.px(18, 11, cha[5])


def _draw_streetlamp_aether_lantern(cv: PixelCanvas, pal: PaletteBank) -> None:
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    glass = pal.ramp("glass")
    teal = pal.ramp("teal")
    blue = pal.ramp("blue")
    white = pal.ramp("white")

    # Suspension Chain Links at x=23, y=13..15
    cv.px(23, 13, orange[5])
    cv.px(23, 14, cha[1])
    cv.px(23, 15, orange[4])

    # 3/4 Hexagonal Bronze Lantern Canopy Hood (x=17..29, y=16..20)
    cv.hline(21, 25, 16, cha[0])
    cv.hline(19, 27, 17, cha[0])
    cv.hline(20, 26, 17, orange[5])
    cv.hline(18, 28, 18, cha[0])
    for x in range(19, 28):
        cv.px(x, 18, yellow[5] if x < 23 else orange[4])
    cv.hline(17, 29, 19, cha[0])
    for x in range(18, 29):
        cv.px(x, 19, orange[5] if x < 23 else cha[4])
    cv.hline(17, 29, 20, cha[0])
    # Tiny upturned bronze eave horns
    cv.px(17, 18, orange[4])
    cv.px(29, 18, cha[4])

    # Hexagonal Glass & Bronze Cage Housing Radiant Cyan Aether Crystal (x=18..28, y=21..29)
    for y in range(21, 30):
        taper = 1 if y >= 27 else 0
        xl = 18 + taper
        xr = 28 - taper
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                # Outer bronze cage struts
                cv.px(x, y, cha[0])
            elif x == 23 and y in (21, 29):
                cv.px(x, y, cha[2])
            else:
                # Radiant faceted cyan aether crystal & luminous aura!
                dist = abs(x - 23) + abs(y - 25) * 0.85
                if dist <= 1.6:
                    cv.px(x, y, white[6])
                elif dist <= 2.9:
                    cv.px(x, y, glass[6] if x <= 23 else teal[5])
                elif dist <= 4.2:
                    cv.px(x, y, teal[4] if y < 26 else glass[4])
                else:
                    cv.px(x, y, glass[3] if x < 23 else blue[3])

    # Central Thin Front Cage Mullion Hint (preserving dazzling core!)
    cv.px(20, 21, cha[2])
    cv.px(26, 21, cha[1])
    cv.px(20, 28, cha[2])
    cv.px(26, 28, cha[1])

    # Lower Bronze Lantern Cup & Acorn Drop-Finial (x=19..27, y=30..34)
    cv.hline(19, 27, 30, cha[0])
    for x in range(20, 27):
        cv.px(x, 30, orange[4] if x < 23 else cha[4])
    cv.hline(20, 26, 31, cha[0])
    cv.hline(22, 24, 32, orange[5])
    cv.px(23, 33, cha[5])
    cv.px(23, 34, cha[0])


def build_aether_streetlamp(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(32, 64)
    _draw_streetlamp_stone_plinth(cv, pal)
    _draw_streetlamp_column_and_swan_neck(cv, pal)
    _draw_streetlamp_aether_lantern(cv, pal)
    return cv.to_image()


# ===========================================================================
# 6. si-f18-prop-windsock-mast.png (2x4 = 32x64px)
#    Airship Harbor Brass Anemometer Cups & Striped Celeste Windsock Pole.
# ===========================================================================


def _draw_windsock_plinth_and_mast(cv: PixelCanvas, pal: PaletteBank) -> None:
    stone = pal.ramp("stone")
    steel = pal.ramp("steel")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    white = pal.ramp("white")
    red = pal.ramp("red")
    blue = pal.ramp("blue")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Grounded 2-tone Contact Shadow (x=3..28, y=56..62)
    cv.contact_shadow_ellipse(14.5, 58.6, 11.8, 3.5, asphalt[0], pave[1])

    # 3/4 Beveled Sky-Stone Mooring Plinth (x=3..19, y=49..60)
    for y in range(49, 54):
        inset = max(0, 51 - y)
        xl = 3 + inset
        xr = 19 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 49:
                cv.px(x, y, stone[0])
            elif y == 53:
                cv.px(x, y, stone[6] if x < 13 else stone[5])
            else:
                cv.px(x, y, stone[5] if x < 12 else stone[4])

    for y in range(54, 61):
        for x in range(3, 20):
            if x in (3, 19) or y == 60:
                cv.px(x, y, stone[0])
            elif y == 54:
                cv.px(x, y, stone[2])
            elif x in (8, 14) and y >= 55:
                cv.px(x, y, stone[1])
            else:
                cv.px(x, y, stone[4] if x < 11 else stone[3])

    # Bolted Bronze Mast Shoe Collar (x=8..14, y=45..51)
    cv.box(8, 45, 14, 51, cha[0], cha[4])
    cv.hline(9, 13, 46, orange[5])
    cv.px(6, 51, steel[5])
    cv.px(16, 51, steel[5])

    # Two Taut Diagonal Steel Guy-Wires Anchored to Stone Deck Eye-Bolts
    cv.line(9, 33, 5, 50, steel[4])
    cv.line(13, 33, 17, 50, steel[3])
    cv.px(5, 51, steel[0])
    cv.px(17, 51, steel[0])

    # Tapered Brass & Steel Harbor Mast Pole (x=10..12, y=7..45)
    for y in range(7, 46):
        is_joint = y in (16, 26, 33)
        if is_joint:
            cv.hline(9, 13, y, cha[0])
            cv.px(10, y, orange[5])
            cv.px(11, y, yellow[5])
            cv.px(12, y, cha[4])
        else:
            cv.px(10, y, cha[0])
            cv.px(11, y, orange[5] if y % 3 != 0 else yellow[5])
            cv.px(12, y, cha[3])
            if y > 26:
                cv.px(13, y, cha[0])

    # Climbing Foot-Rung Pegs Along Lower Mast
    for ry in (29, 32, 43):
        cv.px(9, ry, steel[5])
        cv.px(8, ry, steel[1])

    # Mast-Mounted Brass Harbor Barometer / Wind-Speed Dial Box (x=8..14, y=36..42 — ZERO TEXT!)
    cv.box(8, 36, 14, 42, cha[0], white[6])
    cv.hline(9, 13, 36, orange[5])
    cv.px(9, 37, white[5])
    cv.px(11, 39, cha[1])
    cv.px(12, 38, red[3])
    cv.px(10, 40, blue[3])


def _draw_anemometer_and_vane(cv: PixelCanvas, pal: PaletteBank) -> None:
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")

    # Central Top Brass Finial Spindle (x=10..12, y=2..8)
    cv.px(11, 2, yellow[5])
    cv.px(11, 3, orange[5])
    cv.hline(10, 12, 4, cha[0])
    cv.px(11, 4, orange[4])
    cv.vline(11, 5, 8, steel[5])

    # Horizontal Steel Cross-Arm for 3-Cup Spinning Brass Anemometer (x=5..18, y=6)
    cv.hline(5, 18, 6, steel[1])
    cv.hline(5, 17, 5, steel[5])

    # Left Brass Wind Cup (Convex Sunlit Outer Dome x=2..5, y=4..8)
    cv.fill_ellipse(
        4.0,
        6.0,
        2.1,
        2.2,
        lambda _x, _y, nx, ny: cha[0]
        if math.hypot(nx, ny) > 0.78
        else (yellow[5] if (nx < 0.0 and ny < 0.0) else orange[4]),
    )

    # Center-Front Foreshortened Brass Wind Cup (x=9..13, y=5..9)
    cv.box(10, 5, 12, 8, cha[0], orange[5])
    cv.px(11, 6, yellow[5])

    # Right Brass Wind Cup (Concave Open Cup Catching the Wind x=17..20, y=4..8)
    cv.fill_ellipse(
        18.6,
        6.0,
        2.1,
        2.2,
        lambda _x, _y, nx, ny: cha[0]
        if math.hypot(nx, ny) > 0.78
        else (kuro[1] if nx < 0.15 else orange[5]),
    )
    cv.px(18, 4, orange[5])
    cv.px(18, 8, cha[4])

    # Sleek Brass Directional Wind-Vane Pointer Arrow & Tail Feather (x=4..19, y=11..14)
    cv.hline(5, 18, 12, cha[0])
    cv.hline(6, 17, 11, orange[5])
    # Left Arrowhead Point (x=4..6, y=10..13)
    cv.px(4, 12, yellow[5])
    cv.px(5, 11, yellow[5])
    cv.px(5, 13, orange[4])
    cv.px(6, 10, orange[5])
    cv.px(6, 13, cha[0])
    # Right Split Brass Tail-Fin (x=16..19, y=10..14)
    for tx in range(16, 20):
        cv.px(tx, 10, orange[5] if tx < 19 else cha[0])
        cv.px(tx, 11, orange[4])
        cv.px(tx, 13, cha[4])
        cv.px(tx, 14, cha[0])


def _draw_striped_celeste_windsock(cv: PixelCanvas, pal: PaletteBank) -> None:
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    steel = pal.ramp("steel")
    ink = pal.ramp("ink")
    blue = pal.ramp("blue")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")

    # Swivel Collar & 3 Taut Bridle Lines to Brass Intake Hoop (x=10..16, y=18..26)
    cv.box(10, 21, 12, 23, cha[0], orange[5])
    cv.line(12, 21, 14, 19, steel[4])
    cv.line(12, 22, 14, 22, steel[5])
    cv.line(12, 23, 14, 25, steel[3])

    # 3/4 Open Elliptical Brass Mouth Hoop Showing Dark Hollow Throat (x=14..16, y=18..26)
    for y in range(18, 27):
        if y in (18, 26):
            cv.px(14, y, cha[0])
            cv.px(15, y, orange[5])
            cv.px(16, y, cha[0])
        else:
            cv.px(14, y, orange[5] if y < 23 else cha[4])
            cv.px(15, y, ink[0] if 20 <= y <= 24 else blue[0])
            cv.px(16, y, cha[3])

    # Billowing Tapered Striped Celeste-and-White Windsock Cone (x=16..30, y=18..28)
    # 5 crisp vertical bands: Celeste -> White -> Celeste -> White -> Celeste
    for x in range(16, 31):
        u = (x - 16) / 14.0
        # Smooth aerodynamic breeze curve & clean monotonic taper
        wave_y = 22.1 + math.sin(u * math.pi * 1.2) * 1.1 + u * 1.5
        half_h = 4.1 * (1.0 - 0.54 * u)
        y_top = int(round(wave_y - half_h))
        y_bot = int(round(wave_y + half_h))

        band = min(4, int(u * 5.0))
        is_celeste = (band % 2) == 0
        band_seam = abs((u * 5.0) - round(u * 5.0)) < 0.06 and 0 < band < 4

        # Split fluttering tail notch at x=29..30
        for y in range(y_top, y_bot + 1):
            if x >= 29 and y == int(round(wave_y)):
                continue
            if y in (y_top, y_bot) or (x == 30):
                cv.px(x, y, blue[0])
            elif band_seam:
                cv.px(x, y, blue[1] if is_celeste else cwhite[2])
            else:
                rel_y = (y - y_top) / max(1.0, (y_bot - y_top))
                if is_celeste:
                    if rel_y < 0.34:
                        cv.px(x, y, blue[5])
                    elif rel_y < 0.72:
                        cv.px(x, y, blue[4])
                    else:
                        cv.px(x, y, blue[2])
                else:
                    if rel_y < 0.34:
                        cv.px(x, y, white[6])
                    elif rel_y < 0.72:
                        cv.px(x, y, white[5])
                    else:
                        cv.px(x, y, cwhite[3])


def build_windsock_mast(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(32, 64)
    _draw_windsock_plinth_and_mast(cv, pal)
    _draw_anemometer_and_vane(cv, pal)
    _draw_striped_celeste_windsock(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("si-f18-prop-dock-crane-hoist.png", (64, 80), build_dock_crane_hoist),
    ("si-f18-prop-aether-fuel-pump.png", (48, 48), build_aether_fuel_pump),
    ("si-f18-prop-crystal-market-stall.png", (64, 48), build_crystal_market_stall),
    ("si-f18-prop-skyfruit-bakery-stall.png", (64, 48), build_skyfruit_bakery_stall),
    ("si-f18-prop-aether-streetlamp.png", (32, 64), build_aether_streetlamp),
    ("si-f18-prop-windsock-mast.png", (32, 64), build_windsock_mast),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f08_sky_harbor_") as tmp:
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
            print(f"F08 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F08 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate F08 Sky-Island Harbor & Plaza Props A (6 PNGs)")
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
        help="Locked JSON palette path (sky-island.json)",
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
