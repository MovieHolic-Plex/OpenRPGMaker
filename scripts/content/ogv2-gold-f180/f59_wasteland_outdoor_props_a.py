#!/usr/bin/env python3
"""F59 — Authentic object-gen-v2 Gold Standard Wasteland-Ruins Outdoor Defense, Power & Siege Props A.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `wasteland-ruins`:
  1. wl-f18-prop-scrap-autoturret-bunker.png (3x3 = 48x48px, type: "prop")
     Sandbagged automated twin-barrel scrap sentry turret with olive ammo drum,
     glowing crimson optical sensor lens, copper power cable & steel tripod mount.
  2. wl-f18-prop-wind-rotor-dynamo.png       (3x5 = 48x80px, type: "prop")
     Jury-rigged 3-blade scrap wind turbine lattice mast with salvaged alternator
     nacelle, hazard tail vane & wired bank of 3 heavy lead-acid batteries at base.
  3. wl-f18-prop-solar-panel-still-rig.png   (4x3 = 64x48px, type: "prop")
     Tilted 3/4 photovoltaic solar panel array paired with a glass-cone solar
     water condenser still dripping pure distillate into blue & olive jerrycans.
  4. wl-f18-prop-raider-tire-spike-wall.png  (4x2 = 64x32px, type: "prop")
     Stacked heavy rubber truck tires, sharpened steel rebar spikes & rusted
     muscle-car hood shield frontline raider barricade.
  5. wl-f18-prop-scrap-catapult-launcher.png (4x4 = 64x64px, type: "prop")
     Leaf-spring and I-beam raider scrap siege catapult with ratchet winch,
     cocked throwing arm & loaded pressurized crimson fuel canister projectile.
  6. wl-f18-prop-geiger-warning-totem.png    (2x4 = 32x64px, type: "prop")
     Welded rebar radiation boundary pole with yellow/dark radiation trefoil
     triangle, gas-mask skull trophy, analog Geiger box & glowing cyan-green rad canister.

Strict Art & Engineering Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/wasteland-ruins.json`
    (pv=0, av=0, #000000=0).
  - Zero text/letters/digits anywhere on any sprite.
  - Material-colored [0] ramp contours (`kuro[0]`, `steel[0]`, `concrete[0]`,
    `wood[0]`, `midori[0]`, `red[0]`, `aka[0]`, `foliage[0]`, `yellow[0]`).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "wasteland-ruins" / "ogv2-f180" / "pieces"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Binary-Alpha 3/4 Wasteland Pixel Canvas
# ===========================================================================


class PaletteBank:
    """Typed ramp lookup around wasteland-ruins.json returning exact opaque RGBA colors."""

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
    """Integer-grid RGBA pixel canvas with crisp binary-alpha 3/4 wasteland helpers."""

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
            return core if (nx * nx + ny * ny) < 0.58 else fringe

        self.fill_ellipse(cx, cy, rx, ry, _sh, only_empty=True)

    def sandbag_pillow(
        self,
        x0: int,
        y0: int,
        w: int,
        h: int,
        yellow: list[RGBA],
        soil: list[RGBA],
        cha: list[RGBA],
        *,
        tie_side: int = 0,
    ) -> None:
        """3/4 bleached-canvas sandbag pillow with sunlit top plane, seam stitch & rust dust."""
        x1 = x0 + w - 1
        y1 = y0 + h - 1
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                corner = (x in (x0, x1)) and (y in (y0, y1))
                if corner:
                    continue
                if y == y0 or y == y1 or x == x0 or x == x1:
                    self.px(x, y, soil[0] if y >= y1 - 1 else yellow[0])
                elif y == y0 + 1:
                    self.px(x, y, yellow[5] if x < x0 + (w * 2) // 3 else yellow[4])
                elif y == y0 + 2:
                    self.px(x, y, yellow[4] if (x + y) % 5 != 0 else yellow[3])
                elif y == y1 - 1:
                    self.px(x, y, soil[2] if (x + y) % 3 != 0 else cha[2])
                else:
                    self.px(x, y, yellow[2] if (x * 3 + y) % 6 != 0 else cha[3])
        if tie_side < 0 and x0 - 2 >= 0:
            ym = (y0 + y1) // 2
            self.px(x0 - 1, ym, yellow[4])
            self.px(x0 - 2, ym, yellow[0])
            self.px(x0 - 1, ym - 1, yellow[0])
            self.px(x0 - 1, ym + 1, soil[0])
        elif tie_side > 0 and x1 + 2 < self.w:
            ym = (y0 + y1) // 2
            self.px(x1 + 1, ym, yellow[3])
            self.px(x1 + 2, ym, yellow[0])
            self.px(x1 + 1, ym - 1, yellow[0])
            self.px(x1 + 1, ym + 1, soil[0])

    def tire_34(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        depth: int,
        kuro: list[RGBA],
        asphalt: list[RGBA],
        ink: list[RGBA],
    ) -> None:
        """Horizontal 3/4 rubber truck tire with carved tread lugs, top shoulder & dark inner well."""
        # Lower extruded rubber sidewall & carved chevron treads
        for dy in range(depth, 0, -1):
            def _side(x: int, y: int, nx: float, ny: float, _dy: int = dy) -> RGBA | None:
                r2 = nx * nx + ny * ny
                if r2 > 1.0:
                    return None
                if r2 > 0.84 or _dy == depth:
                    return kuro[0]
                tread = (x + _dy) % 3 == 0
                if nx < -0.35:
                    return asphalt[3] if not tread else kuro[1]
                if nx < 0.30:
                    return asphalt[2] if not tread else kuro[0]
                return asphalt[1] if not tread else kuro[0]

            self.fill_ellipse(cx, cy + dy, rx, ry, _side)

        # 3/4 Top tire casing & dark hollow wheel well
        def _top(x: int, y: int, nx: float, ny: float) -> RGBA:
            r = math.hypot(nx, ny)
            if r > 0.88:
                return kuro[0]
            if r < 0.44:
                return ink[0] if ny < 0.1 else asphalt[1]
            if r < 0.54:
                return kuro[1] if ny < 0 else asphalt[3]
            lit = -0.6 * nx - 0.7 * ny
            if lit > 0.22:
                return kuro[5] if (x + y) % 4 == 0 else kuro[4]
            if lit > -0.18:
                return asphalt[4]
            return asphalt[2]

        self.fill_ellipse(cx, cy, rx, ry, _top)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# Sprite 1: wl-f18-prop-scrap-autoturret-bunker.png (3x3 = 48x48px, prop)
# ===========================================================================


def _draw_autoturret_sandbag_pit_and_tripod(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asphalt = pal.ramp("asphalt")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    yellow = pal.ramp("yellow")
    soil = pal.ramp("soil")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    midori = pal.ramp("midori")
    foliage = pal.ramp("foliage")

    # Grounded 2-tone contact shadow around circular bunker apron
    cv.contact_shadow_ellipse(24.0, 40.5, 21.5, 6.2, ink[0], asphalt[1])
    cv.contact_shadow_ellipse(25.5, 42.0, 18.5, 4.8, ink[0], asphalt[2])

    # Dark tamped bunker floor pit inside the sandbag ring (y=24..37)
    cv.fill_ellipse(
        24.0,
        30.5,
        15.5,
        6.2,
        lambda x, y, nx, ny: asphalt[0] if (nx * nx + ny * ny) < 0.65 else asphalt[2],
    )
    # Spent brass shell casings glinting on the pit floor & front dirt
    for sx, sy in ((14, 31), (16, 32), (18, 30), (12, 43), (15, 44), (33, 44)):
        cv.px(sx, sy, cha[6])
        cv.px(sx + 1, sy, cha[4])

    # Back/side upper sandbag shoulders framing the rear flanks (drawn behind tripod)
    cv.sandbag_pillow(5, 25, 10, 6, yellow, soil, cha, tie_side=-1)
    cv.sandbag_pillow(33, 25, 10, 6, yellow, soil, cha, tie_side=1)
    cv.sandbag_pillow(3, 29, 10, 6, yellow, soil, cha, tie_side=-1)
    cv.sandbag_pillow(35, 29, 10, 6, yellow, soil, cha, tie_side=1)

    # Armored battery & servo control box tucked inside right pit flank (x=29..36, y=24..32)
    cv.rect(29, 24, 36, 31, midori[2])
    cv.hline(29, 36, 24, midori[0])
    cv.hline(30, 35, 25, midori[5])
    cv.hline(30, 35, 26, midori[4])
    cv.vline(29, 24, 31, midori[0])
    cv.vline(36, 24, 31, midori[0])
    cv.hline(29, 36, 31, kuro[0])
    cv.px(31, 28, foliage[5])
    cv.px(32, 28, foliage[6])
    cv.px(34, 28, aka[5])

    # Heavy bolted steel tripod mount straddling the bunker center (x=13..34, y=21..35)
    # Rear-left tripod leg
    cv.line(22, 23, 14, 32, steel[0])
    cv.line(23, 23, 15, 32, steel[4])
    cv.line(23, 24, 16, 32, steel[2])
    cv.rect(13, 31, 16, 33, kuro[1])
    # Rear-right tripod leg
    cv.line(25, 23, 33, 32, steel[3])
    cv.line(26, 23, 34, 32, steel[0])
    cv.line(25, 24, 32, 32, steel[1])
    cv.rect(31, 31, 34, 33, kuro[1])
    # Front-center heavy brace leg descending behind front sandbags
    cv.vline(23, 23, 34, steel[0])
    cv.vline(24, 23, 34, steel[5])
    cv.vline(25, 23, 34, steel[2])
    cv.vline(26, 23, 34, steel[0])
    # Horizontal tripod spider cross-ring & central elevation screw
    cv.hline(17, 30, 28, steel[0])
    cv.hline(18, 29, 27, steel[4])
    # Azimuth turret ring collar (x=18..29, y=21..25)
    cv.rect(18, 21, 29, 24, steel[2])
    cv.frame(18, 21, 29, 24, steel[0])
    cv.hline(19, 28, 22, steel[5])
    for bx in (19, 22, 25, 28):
        cv.px(bx, 23, steel[6])

    # Coiled copper/orange servo power cable from turret neck to right control box
    for cx, cy in ((27, 21), (28, 22), (29, 23), (30, 24), (31, 25), (30, 27), (28, 26)):
        cv.px(cx, cy, cha[6] if (cx + cy) % 2 == 0 else aka[5])

    # Front semicircular 2-course sandbag parapet wall (overlapping tripod feet!)
    # Course 1 (bottom staggered foundation course, y=36..42)
    cv.sandbag_pillow(5, 34, 11, 6, yellow, soil, cha, tie_side=-1)
    cv.sandbag_pillow(14, 36, 11, 6, yellow, soil, cha)
    cv.sandbag_pillow(24, 36, 11, 6, yellow, soil, cha)
    cv.sandbag_pillow(33, 34, 10, 6, yellow, soil, cha, tie_side=1)
    # Course 2 (upper staggered parapet course with central firing embrasure dip, y=31..37)
    cv.sandbag_pillow(7, 30, 11, 6, yellow, soil, cha, tie_side=-1)
    cv.sandbag_pillow(17, 32, 14, 5, yellow, soil, cha)
    cv.sandbag_pillow(30, 30, 11, 6, yellow, soil, cha, tie_side=1)

    # Corrugated rusted scrap-armor front blast plate & rebar stakes (y=38..45)
    for rx in (11, 12, 35, 36):
        cv.vline(rx, 36, 44, kuro[0] if rx in (11, 36) else aka[4])
    cv.rect(16, 39, 31, 44, steel[2])
    cv.frame(16, 39, 31, 44, steel[0])
    for gx in range(18, 31, 3):
        cv.vline(gx, 40, 43, steel[4])
        cv.vline(gx + 1, 40, 43, aka[2])
    # Barbed-wire X-chevrons staked across the front apron (x=7..40, y=41..46)
    for wx in (9, 20, 28, 38):
        cv.line(wx - 2, 41, wx + 2, 45, aka[3])
        cv.line(wx + 2, 41, wx - 2, 45, aka[4])
        cv.px(wx, 43, steel[6])
    for x in range(8, 40):
        wy = 43 + ((x * 2) % 3 - 1)
        if not cv.is_opaque(x, wy) or x % 3 == 0:
            cv.px(x, wy, steel[4] if x % 2 == 0 else steel[5])


def _draw_autoturret_receiver_drum_and_barrels(cv: PixelCanvas, pal: PaletteBank) -> None:
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    ibushi = pal.ramp("ibushi")
    midori = pal.ramp("midori")
    cha = pal.ramp("cha")
    red = pal.ramp("red")
    aka = pal.ramp("aka")
    foliage = pal.ramp("foliage")
    white = pal.ramp("white")

    # Whip telemetry antenna on rear-left of turret housing (x=15..16, y=2..10)
    cv.vline(16, 3, 10, steel[4])
    cv.vline(15, 5, 10, kuro[0])
    cv.px(16, 2, foliage[6])
    cv.px(15, 2, foliage[4])
    cv.px(16, 3, foliage[3])

    # Side-mounted cylindrical olive-drab ammo drum on left flank (x=5..14, y=12..22)
    # 3/4 rounded drum body + front circular end-cap with stamped radial ribs
    cv.rect(6, 12, 14, 21, midori[2])
    cv.frame(6, 12, 14, 21, midori[0])
    cv.hline(7, 13, 13, midori[5])
    cv.hline(7, 13, 14, midori[4])
    cv.hline(7, 13, 20, midori[1])
    cv.fill_ellipse(
        8.5,
        17.0,
        3.6,
        4.3,
        lambda x, y, nx, ny: (
            midori[0]
            if (nx * nx + ny * ny) > 0.78
            else (cha[5] if abs(nx) < 0.28 and abs(ny) < 0.28 else (midori[4] if nx + ny < -0.1 else midori[2]))
        ),
    )
    # Exposed brass/copper disintegrating link ammo belt feeding into receiver breach!
    for bx in range(12, 16):
        cv.px(bx, 14, cha[7] if bx % 2 == 0 else kuro[1])
        cv.px(bx, 15, cha[6] if bx % 2 == 0 else cha[4])
        cv.px(bx, 16, cha[3])

    # Main 3/4 Armored Turret Receiver Housing (x=15..33, y=8..22)
    # Top 3/4 sloped armor roof deck (y=8..14 — generous ~45% top plane!)
    roof_pts = [(17, 8), (31, 8), (33, 13), (15, 13)]
    cv.fill_polygon(
        roof_pts,
        lambda x, y: (
            cha[6]
            if (20 <= x <= 27 and 9 <= y <= 11 and (x + y) % 3 != 0)
            else (kuro[1] if (20 <= x <= 27 and 9 <= y <= 11) else (midori[5] if y <= 10 else midori[4]))
        ),
    )
    cv.stroke_polygon(roof_pts, midori[0])
    # Sunlit bevel highlight along front edge of roof deck
    cv.hline(16, 32, 13, midori[6])

    # Front & side vertical armored receiver faces (x=15..33, y=14..21)
    cv.rect(15, 14, 33, 21, steel[2])
    cv.frame(15, 14, 33, 21, kuro[0])
    # Olive armored cheek plates flanking the central twin-gun mantlet
    cv.rect(16, 14, 19, 20, midori[3])
    cv.rect(29, 14, 32, 20, midori[2])
    cv.vline(16, 14, 19, midori[4])
    cv.vline(32, 14, 20, midori[1])
    # Central ribbed gunmetal recoil mantlet (x=20..28, y=14..21)
    cv.rect(20, 14, 28, 21, ibushi[2])
    cv.frame(20, 14, 28, 21, kuro[0])
    cv.hline(21, 27, 15, ibushi[5])

    # Glowing Crimson Optical Sensor & Laser Rangefinder Pod (top-right, x=26..35, y=5..12)
    cv.rect(26, 5, 34, 11, steel[2])
    cv.frame(26, 5, 34, 11, kuro[0])
    cv.hline(27, 33, 6, steel[5])
    # Twin optics: large crimson targeting lens + secondary green thermal eye
    cv.rect(27, 7, 30, 10, red[1])
    cv.rect(28, 7, 30, 9, red[4])
    cv.px(28, 8, red[5])
    cv.px(29, 7, white[6])
    cv.px(32, 8, foliage[5])
    cv.px(32, 9, foliage[3])

    # Twin Heavy Perforated Gunmetal Autocannon Barrels projecting forward-down-left (3/4 front)
    # Left barrel: from mantlet (21, 18) -> muzzle (17, 33)
    # Right barrel: from mantlet (26, 18) -> muzzle (22, 33)
    for b_idx, x_start in enumerate((21, 26)):
        for step in range(16):
            by = 18 + step
            bx = x_start - (step // 4)
            is_jacket = step < 10
            is_muzzle = step >= 13
            # Outer dark gunmetal contour
            cv.px(bx - 1, by, kuro[0])
            cv.px(bx + 2, by, kuro[0])
            if is_jacket:
                # Perforated cooling shroud with dark vent ports every 2px
                vent = step % 2 == 1
                cv.px(bx, by, kuro[1] if vent else steel[6])
                cv.px(bx + 1, by, kuro[0] if vent else steel[3])
            elif is_muzzle:
                # Slotted flash suppressor cage with heat-blued/orange muzzle tip
                cv.px(bx - 1, by, kuro[0])
                cv.px(bx, by, steel[5] if step == 13 else ibushi[4])
                cv.px(bx + 1, by, aka[4] if step == 15 else steel[2])
                if step == 15:
                    cv.px(bx, by + 1, kuro[0])
                    cv.px(bx + 1, by + 1, kuro[0])
            else:
                # Fluted heavy steel barrel shaft
                cv.px(bx, by, steel[5] if b_idx == 0 else steel[6])
                cv.px(bx + 1, by, steel[2])


def build_scrap_autoturret_bunker(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_autoturret_sandbag_pit_and_tripod(cv, pal)
    _draw_autoturret_receiver_drum_and_barrels(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 2: wl-f18-prop-wind-rotor-dynamo.png (3x5 = 48x80px, prop)
# ===========================================================================


def _draw_wind_dynamo_concrete_skid_and_battery_bank(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asphalt = pal.ramp("asphalt")
    concrete = pal.ramp("concrete")
    pavement = pal.ramp("pavement")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    blue = pal.ramp("blue")
    cream = pal.ramp("cream")
    foliage = pal.ramp("foliage")

    # Grounded 2-tone contact shadow under concrete generator foundation (y=73..79)
    cv.contact_shadow_ellipse(24.5, 75.0, 21.8, 4.0, ink[0], asphalt[1])
    cv.hline(5, 44, 76, ink[0])

    # 3/4 Cracked Bunker Concrete Skid Foundation (x=3..44, y=58..75)
    # Top 3/4 concrete deck (y=58..66)
    deck_pts = [(6, 58), (41, 58), (44, 66), (3, 66)]
    cv.fill_polygon(
        deck_pts,
        lambda x, y: (
            concrete[4]
            if (x + y) % 9 == 0
            else (concrete[3] if y <= 62 else pavement[4])
        ),
    )
    cv.stroke_polygon(deck_pts, concrete[0])
    cv.hline(4, 43, 66, concrete[5])

    # Front vertical concrete curb wall (x=3..44, y=67..75)
    cv.rect(3, 67, 44, 75, pavement[2])
    cv.frame(3, 67, 44, 75, concrete[0])
    cv.hline(4, 43, 68, pavement[3])
    cv.hline(4, 43, 74, asphalt[1])
    # Hazard yellow/dark corner chevrons painted on left & right base corners (zero text!)
    for hx in range(4, 12):
        cv.px(hx, 72, cha[7] if (hx % 3 != 0) else kuro[0])
        cv.px(hx, 73, cha[6] if ((hx + 1) % 3 != 0) else kuro[0])
    # Cracks & rust streaks along concrete face
    cv.line(15, 68, 17, 73, concrete[0])
    cv.vline(21, 69, 73, aka[2])

    # Analog Charge Controller / Breaker Box mounted beside mast (x=22..29, y=52..66)
    cv.rect(22, 52, 29, 65, steel[2])
    cv.frame(22, 52, 29, 65, kuro[0])
    cv.hline(23, 28, 53, steel[5])
    cv.hline(23, 28, 54, steel[4])
    # Round analog ammeter dial (cream face + red needle, zero digits)
    cv.rect(24, 56, 27, 59, cream[5])
    cv.px(25, 57, red[4])
    cv.px(26, 58, kuro[1])
    # Green charging LED + knife switch lever
    cv.px(24, 61, foliage[6])
    cv.px(25, 61, foliage[4])
    cv.px(27, 61, red[4])
    cv.px(27, 62, steel[5])

    # Welded Angle-Iron Battery Rack holding 3 Heavy Lead-Acid Truck Batteries (x=28..43, y=59..73)
    cv.rect(28, 63, 43, 73, kuro[1])
    cv.frame(28, 63, 43, 73, kuro[0])
    for b_idx, bx0 in enumerate((29, 34, 39)):
        bx1 = bx0 + 3
        # 3/4 pale-cream/grey molded polypropylene battery top cover (y=59..62)
        cv.rect(bx0, 59, bx1, 62, cream[4] if b_idx != 1 else cream[5])
        cv.hline(bx0, bx1, 59, kuro[0])
        # Red (+) and Blue (-) lead terminal posts
        cv.px(bx0, 60, red[4])
        cv.px(bx1, 60, blue[4])
        # Ribbed dark ebonite front battery casing (y=63..71)
        cv.rect(bx0, 63, bx1, 71, asphalt[1] if b_idx % 2 == 0 else kuro[2])
        cv.hline(bx0, bx1, 66, asphalt[3])
        cv.hline(bx0, bx1, 69, asphalt[2])
        # Glowing green hydrometer charge eye on each battery
        cv.px(bx0 + 1, 65, foliage[5])
    # Rusted steel front tie-down strap across battery bank + heavy copper busbar on top
    cv.hline(28, 43, 71, aka[4])
    cv.hline(28, 43, 72, kuro[0])
    cv.hline(27, 41, 58, cha[6])
    cv.line(27, 58, 29, 60, red[4])
    cv.line(28, 61, 39, 61, blue[3])


def _draw_wind_dynamo_lattice_mast_nacelle_and_rotor(cv: PixelCanvas, pal: PaletteBank) -> None:
    steel = pal.ramp("steel")
    ibushi = pal.ramp("ibushi")
    kuro = pal.ramp("kuro")
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    cha = pal.ramp("cha")
    yellow = pal.ramp("yellow")
    white = pal.ramp("white")

    # Tapered 3/4 Steel Angle-Iron Lattice Mast (base x=8..22 at y=64 -> top x=13..19 at y=24)
    # Bolt plates anchoring mast legs onto concrete pad
    cv.rect(7, 62, 11, 65, steel[2])
    cv.frame(7, 62, 11, 65, kuro[0])
    cv.rect(19, 62, 23, 65, steel[2])
    cv.frame(19, 62, 23, 65, kuro[0])
    cv.px(9, 63, steel[6])
    cv.px(21, 63, steel[6])

    # Internal back-plane X-bracing drawn first for crisp 3D depth
    tiers = [63, 54, 45, 36, 28, 23]
    for i in range(len(tiers) - 1):
        yb = tiers[i]
        yt = tiers[i + 1]
        xb_l = int(round(9 + (63 - yb) * 0.11))
        xb_r = int(round(21 - (63 - yb) * 0.08))
        xt_l = int(round(9 + (63 - yt) * 0.11))
        xt_r = int(round(21 - (63 - yt) * 0.08))
        cv.line(xb_l + 1, yb - 1, xt_r - 1, yt + 1, steel[2])
        cv.line(xb_r - 1, yb - 1, xt_l + 1, yt + 1, ibushi[4])
        # Horizontal bolted cross-girder with occasional rust patch
        girder_col = aka[4] if i == 2 else steel[4]
        cv.hline(xt_l, xt_r, yt, girder_col)
        cv.hline(xt_l, xt_r, yt + 1, kuro[0])

    # Primary front-left & front-right angle-iron mast legs
    for y in range(23, 64):
        xl = int(round(9 + (63 - y) * 0.11))
        xr = int(round(21 - (63 - y) * 0.08))
        cv.px(xl - 1, y, kuro[0])
        cv.px(xl, y, steel[5] if y % 7 != 0 else aka[4])
        cv.px(xr, y, ibushi[3] if y % 6 != 0 else aka[3])
        cv.px(xr + 1, y, kuro[0])

    # Guy-wire cable & turnbuckle anchored to far-left pad corner (x=5, y=63)
    cv.line(13, 35, 5, 62, steel[3], only_empty=True)
    cv.vline(5, 61, 64, aka[5])
    cv.px(5, 64, kuro[0])

    # Spiralling thick copper/insulated DC power cable down mast to controller box
    for y in range(25, 56):
        cx = int(round(16.5 + 2.2 * math.sin(y * 0.45)))
        cv.px(cx, y, cha[6] if y % 2 == 0 else red[3])
    cv.line(18, 55, 23, 55, cha[6])

    # Upper Salvaged Truck Alternator / Dynamo Nacelle Drum (x=13..31, y=15..24)
    cv.rect(14, 15, 30, 24, aka[3])
    cv.frame(14, 15, 30, 24, kuro[0])
    cv.hline(15, 29, 16, aka[6])
    cv.hline(15, 29, 17, aka[5])
    cv.hline(15, 29, 22, aka[1])
    cv.hline(15, 29, 23, kuro[1])
    # Steel mounting straps & dark cooling louver slots along nacelle
    for sx in (18, 24, 29):
        cv.vline(sx, 15, 24, steel[4])
        cv.px(sx, 16, steel[6])
    for lx in (20, 22, 26, 27):
        cv.vline(lx, 19, 21, kuro[0])

    # Tail Boom & Sheet-Metal Hazard Tail Vane (x=31..45, y=14..24)
    cv.hline(30, 35, 19, kuro[0])
    cv.hline(30, 35, 20, steel[5])
    cv.hline(30, 35, 21, steel[2])
    cv.hline(30, 35, 22, kuro[0])
    vane_pts = [(35, 15), (45, 13), (45, 23), (35, 23)]
    cv.fill_polygon(
        vane_pts,
        lambda x, y: cha[7] if ((x + y) % 4 < 2) else kuro[1],
    )
    cv.stroke_polygon(vane_pts, kuro[0])
    cv.hline(36, 44, 14, aka[5])

    # Jury-Rigged 3-Blade Scrap Metal Wind Rotor (centered at hub 16, 20)
    # Blade 1: Vertical-up corrugated tin & red-tip blade (x=14..18, y=1..18)
    b1_pts = [(15, 18), (13, 3), (15, 1), (18, 2), (17, 18)]
    cv.fill_polygon(
        b1_pts,
        lambda x, y: (
            red[4] if y <= 4 else (aka[5] if y == 5 else (steel[6] if x <= 15 else ibushi[4]))
        ),
    )
    cv.stroke_polygon(b1_pts, kuro[0])
    cv.vline(15, 6, 16, white[5])
    cv.px(16, 10, aka[4])

    # Blade 2: Down-left road-sign / sheet-steel blade (hub 15,21 -> tip 2,34)
    b2_pts = [(15, 19), (16, 22), (4, 35), (1, 33), (2, 30)]
    cv.fill_polygon(
        b2_pts,
        lambda x, y: (
            red[3] if x <= 5 else (cha[6] if x == 6 else (steel[5] if (x + y) % 5 != 0 else yellow[3]))
        ),
    )
    cv.stroke_polygon(b2_pts, kuro[0])

    # Blade 3: Down-right patched galvanized blade (hub 17,21 -> tip 33,32)
    b3_pts = [(17, 19), (33, 29), (34, 32), (31, 33), (16, 22)]
    cv.fill_polygon(
        b3_pts,
        lambda x, y: (
            red[4] if x >= 30 else (aka[5] if x == 29 else (ibushi[5] if y <= 26 else steel[3]))
        ),
    )
    cv.stroke_polygon(b3_pts, kuro[0])

    # Heavy bolted steel rotor spinner hub (centered at 16, 20)
    cv.fill_ellipse(
        16.0,
        20.0,
        3.2,
        3.2,
        lambda x, y, nx, ny: (
            kuro[0]
            if (nx * nx + ny * ny) > 0.72
            else (white[6] if (nx < -0.1 and ny < -0.1) else steel[4])
        ),
    )
    cv.px(16, 20, kuro[1])


def build_wind_rotor_dynamo(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 80)
    _draw_wind_dynamo_concrete_skid_and_battery_bank(cv, pal)
    _draw_wind_dynamo_lattice_mast_nacelle_and_rotor(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 3: wl-f18-prop-solar-panel-still-rig.png (4x3 = 64x48px, prop)
# ===========================================================================


def _draw_tilted_photovoltaic_solar_array(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asphalt = pal.ramp("asphalt")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    steel = pal.ramp("steel")
    ibushi = pal.ramp("ibushi")
    kuro = pal.ramp("kuro")
    navy = pal.ramp("navy")
    blue = pal.ramp("blue")
    glass = pal.ramp("glass")
    teal = pal.ramp("teal")
    cwhite = pal.ramp("coolwhite")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    foliage = pal.ramp("foliage")

    # Unified 2-tone ground contact shadow spanning both solar rack & condenser still
    cv.contact_shadow_ellipse(19.0, 41.5, 17.5, 4.8, ink[0], asphalt[1])
    cv.contact_shadow_ellipse(46.5, 42.0, 15.8, 4.8, ink[0], asphalt[1])

    # Timber & rusted steel skid rails tying left solar array to right water still (y=36..43)
    for ry in (36, 41):
        cv.rect(4, ry, 56, ry + 2, wood[2])
        cv.hline(4, 56, ry, cedar[4])
        cv.hline(4, 56, ry + 2, wood[0])
    # Steel A-frame support legs under solar array (x=5..31, y=25..42)
    for lx in (6, 18, 30):
        cv.vline(lx, 26, 42, kuro[0])
        cv.vline(lx + 1, 26, 42, steel[4])
        cv.vline(lx + 2, 26, 42, aka[3] if lx == 18 else steel[2])
    # Rear taller struts holding upper edge of tilted solar frame
    for rx in (8, 29):
        cv.vline(rx, 9, 28, kuro[0])
        cv.vline(rx + 1, 9, 28, steel[3])
    cv.line(7, 35, 18, 28, steel[3])
    cv.line(19, 35, 30, 28, steel[3])

    # Under-rack DC Inverter / Pump Junction Box + Copper Heat Coil Pipe to Still (x=9..35, y=30..39)
    cv.rect(10, 30, 17, 38, steel[2])
    cv.frame(10, 30, 17, 38, kuro[0])
    cv.hline(11, 16, 31, steel[5])
    cv.px(12, 33, foliage[5])
    cv.px(14, 33, red[4])
    # Insulated copper heat/power conduit feeding right into evaporation basin
    cv.hline(18, 35, 33, cha[6])
    cv.hline(18, 35, 34, cha[3])
    cv.px(25, 33, red[4])
    cv.px(26, 33, red[4])

    # Generous 3/4 Tilted Twin-Module Photovoltaic Solar Panel Array (x=2..33, y=6..28)
    # Tilted parallelogram: top edge (5,6)..(33,6), bottom edge (2,27)..(30,27)
    outer_pts = [(5, 6), (33, 6), (30, 27), (2, 27)]
    cv.fill_polygon(outer_pts, lambda x, y: ibushi[6] if y <= 8 else ibushi[5])
    cv.stroke_polygon(outer_pts, steel[0])
    # Thick 3/4 bottom edge lip of aluminum solar frame (y=28..29)
    cv.hline(2, 30, 28, steel[3])
    cv.hline(2, 30, 29, kuro[0])

    # Deep Cobalt/Navy Monocrystalline Silicon Cell Matrix inside bezel (y=8..25)
    for y in range(8, 26):
        shift = (26 - y) // 7
        xl = 4 + shift
        xr = 29 + shift
        is_h_bus = y in (13, 19)
        for x in range(xl, xr + 1):
            rel_x = x - xl
            is_center_gap = rel_x == 12 or rel_x == 13
            is_v_bus = rel_x in (6, 19)
            # Patched cracked wasteland cell in top-right quadrant!
            in_patch_cell = (rel_x >= 20) and (8 <= y <= 12)
            if is_center_gap:
                cv.px(x, y, ibushi[5] if rel_x == 12 else steel[1])
            elif is_h_bus:
                cv.px(x, y, cwhite[4])
            elif is_v_bus:
                cv.px(x, y, cwhite[3] if y % 2 == 0 else blue[4])
            elif in_patch_cell:
                if x + y == 34:
                    cv.px(x, y, cha[6])  # Copper solder repair bridge!
                else:
                    cv.px(x, y, teal[3] if (x + y) % 2 == 0 else teal[1])
            else:
                # Diagonal sky-glass specular glint ribbons across deep solar cells
                diag = x + y
                if diag in (22, 23, 36):
                    cv.px(x, y, glass[6] if diag == 22 else glass[4])
                elif (rel_x + y) % 5 == 0:
                    cv.px(x, y, blue[3])
                elif y < 14:
                    cv.px(x, y, navy[3])
                else:
                    cv.px(x, y, navy[2] if (x + y) % 3 != 0 else navy[1])
    # Rusted corner clamp brackets holding panel to struts
    for cx, cy in ((4, 8), (32, 8), (2, 26), (30, 26)):
        cv.rect(cx, cy, cx + 1, cy + 1, aka[4])


def _draw_glass_cone_solar_still_and_jerrycans(cv: PixelCanvas, pal: PaletteBank) -> None:
    steel = pal.ramp("steel")
    ibushi = pal.ramp("ibushi")
    kuro = pal.ramp("kuro")
    glass = pal.ramp("glass")
    white = pal.ramp("white")
    blue = pal.ramp("blue")
    midori = pal.ramp("midori")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    yellow = pal.ramp("yellow")

    # Steel pedestal legs raising the solar still basin above the jerrycan spout height
    for sx in (36, 44, 51):
        cv.vline(sx, 31, 41, kuro[0])
        cv.vline(sx + 1, 31, 41, steel[3])

    # Insulated Galvanized & Rusted Cylindrical Evaporation Basin (x=34..53, y=20..32)
    cv.rect(34, 22, 53, 31, steel[2])
    cv.frame(34, 22, 53, 31, kuro[0])
    cv.hline(35, 52, 23, ibushi[5])
    cv.hline(35, 52, 27, aka[4])
    cv.hline(35, 52, 28, aka[2])
    for rx in range(36, 52, 3):
        cv.vline(rx, 24, 30, steel[4])
    # Dark solar-absorbing black-slate brine pan visible at top of basin (x=35..52, y=19..23)
    cv.fill_ellipse(
        43.5,
        21.0,
        8.8,
        2.6,
        lambda x, y, nx, ny: kuro[0] if (nx * nx + ny * ny) > 0.78 else (glass[2] if (x + y) % 4 == 0 else kuro[1]),
    )

    # Crystal-Clear 3/4 Conical Glass Solar Condenser Hood (apex 43..44,7 -> rim x=35..52, y=20)
    cone_pts = [(43, 7), (44, 7), (52, 20), (35, 20)]

    def _cone_shader(x: int, y: int) -> RGBA:
        # Left sunlit glass facet vs right cool shaded refraction + internal water beads
        if x + (y // 2) in (47, 48):
            return white[6] if y < 15 else glass[6]
        if x < 43:
            if (x * 3 + y * 5) % 11 == 0:
                return white[5]  # Sparkling condensation droplet!
            return glass[5] if y < 15 else glass[4]
        if x == 43 or x == 44:
            return steel[4]  # Thin center glazing mullion rib
        if (x * 5 + y * 3) % 9 == 0:
            return glass[6]  # Condensation bead on shaded pane
        return glass[3] if y < 16 else glass[2]

    cv.fill_polygon(cone_pts, _cone_shader)
    cv.stroke_polygon(cone_pts, glass[0])
    # Brass apex vent cap & stainless condensate collection collar ring
    cv.rect(42, 6, 45, 8, cha[6])
    cv.px(43, 6, white[6])
    cv.hline(34, 53, 20, glass[6])
    cv.hline(34, 53, 21, steel[5])

    # Copper/Glass Distillate Spigot Tube + Falling Pure Water Droplet (x=52..56, y=22..29)
    cv.hline(52, 55, 22, cha[6])
    cv.hline(52, 55, 23, cha[3])
    cv.vline(55, 22, 25, cha[5])
    # Sparkling cyan-white water droplet mid-air above blue jerrycan funnel!
    cv.px(55, 26, white[6])
    cv.px(55, 27, glass[6])
    cv.px(54, 27, glass[4])

    # Jerrycan 1 (Left-front): Military Olive Steel Jerrycan (x=37..47, y=31..45)
    cv.rect(37, 33, 47, 44, midori[2])
    cv.frame(37, 33, 47, 44, midori[0])
    # 3/4 Olive top shoulder + triple-bar carry handle + brass cam-lock cap
    cv.rect(38, 31, 46, 33, midori[4])
    cv.hline(38, 46, 31, midori[0])
    cv.hline(40, 44, 32, midori[6])
    cv.rect(38, 30, 40, 32, cha[6])
    # Stamped X-reinforcement ribs on olive jerrycan front face
    cv.line(39, 35, 45, 42, midori[4])
    cv.line(45, 35, 39, 42, midori[4])
    cv.px(42, 38, midori[5])

    # Jerrycan 2 (Right-front, under drip): Salvaged Blue Potable Water Jerrycan (x=49..60, y=29..44)
    # Small funnel neck catching the condenser drip at (54..56, 28..30)
    cv.hline(53, 57, 28, yellow[5])
    cv.hline(54, 56, 29, yellow[3])
    cv.rect(49, 31, 60, 43, blue[2])
    cv.frame(49, 31, 60, 43, blue[0])
    # 3/4 sunlit blue top plane & molded handle
    cv.rect(50, 30, 59, 32, blue[4])
    cv.hline(50, 59, 30, blue[0])
    cv.hline(51, 58, 31, blue[5])
    # Visible water fill level sheen & molded X-ribs on blue plastic body
    cv.rect(50, 33, 59, 36, blue[3])
    cv.line(51, 34, 58, 41, blue[4])
    cv.line(58, 34, 51, 41, blue[4])
    cv.vline(50, 32, 42, blue[4])


def build_solar_panel_still_rig(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_tilted_photovoltaic_solar_array(cv, pal)
    _draw_glass_cone_solar_still_and_jerrycans(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 4: wl-f18-prop-raider-tire-spike-wall.png (4x2 = 64x32px, prop)
# ===========================================================================


def _draw_stacked_tires_and_rebar_back_spikes(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asphalt = pal.ramp("asphalt")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    ibushi = pal.ramp("ibushi")
    concrete = pal.ramp("concrete")
    yellow = pal.ramp("yellow")
    soil = pal.ramp("soil")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    white = pal.ramp("white")

    # Continuous heavy 2-tone contact shadow across the 4-tile barricade footprint (y=26..31)
    cv.contact_shadow_ellipse(14.0, 27.5, 13.2, 3.6, ink[0], asphalt[1])
    cv.contact_shadow_ellipse(32.0, 28.0, 16.0, 3.4, ink[0], asphalt[1])
    cv.contact_shadow_ellipse(50.0, 27.5, 13.2, 3.6, ink[0], asphalt[1])

    # Rear-tier sharpened steel rebar spikes thrusting skyward behind tires & hood (y=1..16)
    rear_spikes = [
        (8, 13, 4, 2),
        (14, 12, 12, 1),
        (22, 11, 20, 1),
        (31, 10, 31, 1),
        (40, 11, 43, 1),
        (49, 13, 52, 2),
        (56, 14, 60, 3),
    ]
    for x0, y0, x1, y1 in rear_spikes:
        cv.line(x0 - 1, y0, x1 - 1, y1 + 1, kuro[0])
        cv.line(x0, y0, x1, y1, cha[4] if (x0 % 2 == 0) else steel[4])
        cv.line(x0 + 1, y0, x1 + 1, y1 + 1, kuro[0])
        # Razor-ground gleaming chisel tip!
        cv.px(x1, y1, white[6])
        cv.px(x1, y1 + 1, steel[6])
        cv.px(x1 + (1 if x1 >= x0 else -1), y1 + 2, steel[5])

    # Center-bottom foundation concrete curb, sandbag ballast & tire base (y=18..29)
    cv.rect(19, 22, 28, 28, concrete[2])
    cv.frame(19, 22, 28, 28, concrete[0])
    cv.hline(20, 27, 23, concrete[4])
    cv.sandbag_pillow(27, 23, 10, 6, yellow, soil, cha)
    cv.tire_34(39.0, 22.0, 7.8, 3.1, 6, kuro, asphalt, ink)

    # Left Column: Staggered 3-High Stack of Heavy Off-Road Truck Tires (x=2..21, y=9..29)
    cv.tire_34(11.5, 21.5, 8.8, 3.4, 6, kuro, asphalt, ink)
    cv.tire_34(10.0, 16.5, 8.4, 3.2, 5, kuro, asphalt, ink)
    cv.tire_34(12.0, 11.5, 7.8, 3.0, 5, kuro, asphalt, ink)
    # Crisp sunlit top rubber rim ring + rusted steel lug-nut hub inside top-left tire!
    cv.hline(8, 15, 9, kuro[5])
    cv.hline(9, 14, 13, kuro[4])
    cv.rect(10, 11, 13, 12, aka[3])
    cv.px(11, 11, steel[5])
    # Rebar pike thrusting straight out of the top-left tire hollow well!
    cv.line(12, 12, 9, 2, steel[5])
    cv.line(13, 12, 10, 3, aka[3])
    cv.line(11, 12, 8, 3, kuro[0])
    cv.px(9, 2, white[6])

    # Right Column: 3-High Off-Road Tire Stack + Lashed Steel Chain (x=43..62, y=10..29)
    cv.tire_34(52.0, 21.5, 8.8, 3.4, 6, kuro, asphalt, ink)
    cv.tire_34(50.5, 16.0, 8.2, 3.1, 5, kuro, asphalt, ink)
    cv.tire_34(53.0, 11.5, 7.4, 2.9, 4, kuro, asphalt, ink)
    # Crisp sunlit top rubber shoulder + steel wheel rim Dish inside top-right tire
    cv.hline(49, 56, 9, kuro[5])
    cv.hline(50, 55, 13, ibushi[4])
    cv.rect(51, 11, 54, 12, steel[3])
    cv.px(52, 11, white[5])
    # Heavy steel chain lashed diagonally around the right tire stack
    for step in range(9):
        cx = 46 + step
        cy = 14 + step + (step % 2)
        cv.px(cx, cy, steel[6] if step % 2 == 0 else steel[3])
        cv.px(cx, cy + 1, kuro[0])
    # Rebar pike thrusting up-right out of the right tire stack well
    cv.line(53, 12, 57, 2, steel[5])
    cv.line(54, 12, 58, 3, aka[3])
    cv.line(52, 12, 56, 3, kuro[0])
    cv.px(57, 2, white[6])


def _draw_rusted_car_hood_shield_and_front_spikes(cv: PixelCanvas, pal: PaletteBank) -> None:
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    ibushi = pal.ramp("ibushi")
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    cha = pal.ramp("cha")
    yellow = pal.ramp("yellow")
    white = pal.ramp("white")

    # Salvaged Rusted Muscle-Car Hood bolted tilted-upright as central armor shield (x=17..46, y=7..26)
    # Curved 3/4 trapezoidal hood silhouette (wider rear cowl at top, tapered nose at bottom)
    hood_pts = [(19, 7), (44, 7), (46, 12), (43, 25), (20, 25), (17, 12)]

    def _hood_shader(x: int, y: int) -> RGBA:
        # Top 3/4 rolled cowl lip (y=7..9) — bright sunlit top plane!
        if y == 8:
            return cha[7] if x < 31 else aka[6]
        if y == 9:
            return aka[6] if x < 34 else aka[5]
        # Central raised V8 hood power-bulge scoop (x=29..34, y=10..22)
        if 29 <= x <= 34 and 10 <= y <= 22:
            if y == 10:
                return kuro[0]  # Dark air intake slot!
            if x == 29:
                return red[5]
            if x == 34:
                return aka[1]
            return red[3] if y < 17 else aka[3]
        # Weathered diagonal yellow/cream hazard racing stripe across left-center (zero letters!)
        if 8 <= (x - y) <= 11 and y >= 11:
            return yellow[5] if (x + y) % 4 != 0 else cha[5]
        # Riveted galvanized scrap armor patch over bullet holes on right wing (x=36..42, y=12..19)
        if 36 <= x <= 42 and 12 <= y <= 19:
            if x in (36, 42) or y in (12, 19):
                return steel[1]
            return ibushi[6] if (x + y) < 54 else steel[3]
        # Stamped chrome radiator grille bars still attached at bottom of hood nose (y=22..24)
        if 24 <= x <= 39 and 22 <= y <= 24:
            return steel[5] if x % 2 == 0 else kuro[1]
        # Sunlit oxidized crimson-rust left panel vs deeper rust-brown lower/right shade
        if x + y < 40:
            return red[4] if (x * 3 + y) % 7 != 0 else cha[5]
        if y < 19:
            return aka[4] if (x + y) % 5 != 0 else red[2]
        return aka[2] if (x + y) % 4 != 0 else cha[2]

    cv.fill_polygon(hood_pts, _hood_shader)
    cv.stroke_polygon(hood_pts, aka[0])

    # Rivets on steel armor patch & dark bullet-dent craters with silver bare-metal rims
    for rx, ry in ((37, 13), (41, 13), (37, 18), (41, 18)):
        cv.px(rx, ry, white[6])
    for bx, by in ((22, 13), (24, 17), (32, 18)):
        cv.px(bx, by, kuro[0])
        cv.px(bx + 1, by, steel[6])

    # Welded steel C-clamp brackets & horizontal angle-iron crossbar locking hood to tire stacks
    for cx in (17, 45):
        cv.rect(cx, 13, cx + 1, 16, steel[4])
        cv.px(cx, 14, white[5])
    cv.hline(15, 48, 20, kuro[0])
    cv.hline(15, 48, 21, steel[5])
    cv.hline(15, 48, 22, kuro[1])

    # Front-jutting Cheval-de-Frise Rebar Spikes & Coiled Razor Wire along toe (y=17..30)
    front_spikes = [
        (7, 25, 2, 19),
        (16, 26, 12, 17),
        (24, 26, 21, 16),
        (32, 26, 32, 16),
        (40, 26, 43, 16),
        (48, 26, 52, 17),
        (56, 25, 61, 19),
    ]
    for x0, y0, x1, y1 in front_spikes:
        cv.line(x0 - 1, y0, x1 - 1, y1 + 1, kuro[0])
        cv.line(x0, y0, x1, y1, steel[5])
        cv.line(x0 + 1, y0, x1 + 1, y1 + 1, kuro[0])
        cv.px(x1, y1, white[6])
        cv.px(x1, y1 + 1, aka[4])
    # Razor-wire coils & rusted X-stakes glinting across bottom front apron (x=5..58, y=25..29)
    for sx in (11, 28, 45):
        cv.line(sx - 1, 25, sx + 1, 29, aka[4])
        cv.line(sx + 1, 25, sx - 1, 29, aka[3])
    for x in range(6, 58, 2):
        wy = 27 + ((x // 2) % 2)
        cv.px(x, wy, steel[5] if x % 4 == 0 else steel[3])
        if x % 6 == 0:
            cv.px(x, wy - 1, white[5])


def build_raider_tire_spike_wall(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 32)
    _draw_stacked_tires_and_rebar_back_spikes(cv, pal)
    _draw_rusted_car_hood_shield_and_front_spikes(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 5: wl-f18-prop-scrap-catapult-launcher.png (4x4 = 64x64px, prop)
# ===========================================================================


def _draw_catapult_ibeam_chassis_wheels_and_winch(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asphalt = pal.ramp("asphalt")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    ibushi = pal.ramp("ibushi")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    aka = pal.ramp("aka")
    cha = pal.ramp("cha")
    red = pal.ramp("red")
    white = pal.ramp("white")

    # Broad grounded 2-tone siege chassis shadow (y=51..62)
    cv.contact_shadow_ellipse(32.0, 55.5, 28.5, 6.2, ink[0], asphalt[1])
    cv.contact_shadow_ellipse(33.0, 57.5, 25.0, 4.8, ink[0], asphalt[2])

    # Rear & Front Cross-Timbers bolted under the steel I-beams (x=6..57, y=41..55)
    for tx0, tx1 in ((9, 16), (28, 36), (46, 53)):
        cv.rect(tx0, 40, tx1, 55, wood[2])
        cv.frame(tx0, 40, tx1, 55, wood[0])
        cv.vline(tx0 + 1, 41, 54, cedar[4])

    # Far-side (back) 3/4 Rusted Steel I-Beam Rail (x=7..56, y=38..44)
    cv.rect(7, 38, 56, 43, steel[2])
    cv.frame(7, 38, 56, 43, kuro[0])
    cv.hline(8, 55, 39, ibushi[5])
    cv.hline(8, 55, 41, aka[3])

    # Near-side (front) Heavy 3/4 Rusted Steel I-Beam Rail (x=5..58, y=46..54)
    # Clear 3/4 top flange (y=46..48), recessed dark web (y=49..52), bottom flange (y=53..54)
    cv.rect(5, 46, 58, 48, ibushi[5])
    cv.hline(5, 58, 46, kuro[0])
    cv.hline(6, 57, 47, steel[6])
    cv.rect(5, 49, 58, 52, steel[1])
    for wx in range(8, 56, 5):
        cv.vline(wx, 49, 52, aka[4] if wx % 10 == 3 else steel[3])
    cv.rect(5, 53, 58, 54, steel[3])
    cv.hline(5, 58, 54, kuro[0])

    # Chocked Salvaged Steel-Rim Carriage Wheels at Rear-Left & Front-Right (y=48..59)
    for wcx in (15.0, 47.0):
        cv.fill_ellipse(
            wcx,
            53.5,
            5.6,
            5.2,
            lambda x, y, nx, ny: (
                kuro[0]
                if (nx * nx + ny * ny) > 0.78
                else (
                    cha[6]
                    if (nx * nx + ny * ny) < 0.16
                    else (steel[4] if (nx * nx + ny * ny) > 0.54 else asphalt[2])
                )
            ),
        )
        # Wooden wheel chock wedges hammered under both sides of each wheel
        cv.polygon_w1 = [(int(wcx) - 7, 58), (int(wcx) - 4, 55), (int(wcx) - 4, 58)]
        cv.fill_polygon(cv.polygon_w1, lambda _x, _y: cha[5])
        cv.stroke_polygon(cv.polygon_w1, wood[0])

    # Rear-Left Toothed Ratchet Winch Drum & Handwheel Crank (x=6..19, y=34..47)
    cv.rect(8, 35, 17, 45, steel[2])
    cv.frame(8, 35, 17, 45, kuro[0])
    # Coiled steel cable spool inside winch drum
    for cx in range(10, 16):
        cv.vline(cx, 37, 43, ibushi[5] if cx % 2 == 0 else steel[1])
    # Toothed iron ratchet gear wheel + spoke crank on front of winch
    cv.fill_ellipse(
        11.0,
        41.0,
        4.2,
        4.2,
        lambda x, y, nx, ny: kuro[0] if (nx * nx + ny * ny) > 0.72 else (aka[4] if (x + y) % 2 == 0 else steel[4]),
    )
    cv.line(11, 41, 6, 36, cha[6])
    cv.px(6, 36, white[5])

    # Spare Pressurized Crimson Fuel Canister staged on front-right ammo rack (x=48..59, y=42..55)
    cv.rect(50, 43, 57, 53, red[3])
    cv.frame(50, 43, 57, 53, red[0])
    cv.vline(51, 44, 52, red[5])
    cv.vline(52, 44, 52, red[4])
    cv.hline(51, 56, 47, cha[7])
    cv.hline(51, 56, 48, cha[5])
    cv.rect(52, 41, 55, 43, cha[6])
    cv.px(53, 41, white[6])


def _draw_catapult_aframe_leafspring_and_loaded_arm(cv: PixelCanvas, pal: PaletteBank) -> None:
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    ibushi = pal.ramp("ibushi")
    asphalt = pal.ramp("asphalt")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    white = pal.ramp("white")

    # Bowed Multi-Leaf Truck Suspension Spring Bundle at Front-Right Nose (x=35..57, y=28..45)
    # Curved laminated spring-steel stack providing lethal launch torsion!
    for leaf in range(4):
        for t in range(22):
            sx = 36 + t
            sy = int(round(44 - leaf * 1.4 - 0.032 * (t * t)))
            col = steel[6] if leaf == 0 else (aka[4] if leaf == 2 else steel[3])
            cv.px(sx, sy, col)
            if leaf == 3:
                cv.px(sx, sy + 1, kuro[0])
            if leaf == 0:
                cv.px(sx, sy - 1, kuro[0])
    # Steel U-bolt clamp bands binding the leaf-spring stack
    for ux in (41, 48, 53):
        uy = int(round(44 - 0.032 * ((ux - 36) ** 2)))
        cv.vline(ux, uy - 5, uy + 1, cha[6])

    # Twin Angled Steel A-Frame Uprights & Rubber-Tire Crossbar Buffer (x=23..43, y=17..48)
    # Rear upright pair
    cv.line(25, 43, 31, 18, kuro[0])
    cv.line(26, 43, 32, 18, steel[4])
    cv.line(40, 43, 34, 18, steel[2])
    cv.line(41, 43, 35, 18, kuro[0])
    # Front upright pair with riveted gusset plate at apex
    cv.line(23, 48, 30, 19, kuro[0])
    cv.line(24, 48, 31, 19, steel[5])
    cv.line(25, 48, 32, 19, aka[3])
    cv.line(42, 48, 35, 19, steel[4])
    cv.line(43, 48, 36, 19, kuro[0])
    # Padded rubber-tire stop buffer wrapped around top A-frame crossbar (x=29..37, y=18..24)
    cv.rect(29, 18, 37, 23, asphalt[2])
    cv.frame(29, 18, 37, 23, kuro[0])
    for tx in range(30, 37, 2):
        cv.vline(tx, 19, 22, kuro[4])

    # Cocked Reinforced Timber & Steel Throwing Arm (pivot 34,37 -> launch cup 15,15)
    arm_pts = [(36, 39), (38, 36), (18, 13), (14, 17)]
    cv.fill_polygon(
        arm_pts,
        lambda x, y: (
            steel[5]
            if (x - y) >= 3
            else (cedar[4] if (x + y) % 5 != 0 else aka[4])
        ),
    )
    cv.stroke_polygon(arm_pts, kuro[0])
    # Pivot axle hub at (35, 37) with bolted flange & central brass grease cap
    cv.fill_ellipse(
        35.0,
        37.0,
        3.2,
        3.2,
        lambda x, y, nx, ny: (
            kuro[0]
            if (nx * nx + ny * ny) > 0.68
            else (cha[6] if (abs(nx) < 0.28 and abs(ny) < 0.28) else (steel[5] if nx + ny < 0 else steel[3]))
        ),
    )
    # Taut steel winch haul-down cable + leaf-spring power cable attached to arm shackle!
    cv.line(19, 19, 12, 37, steel[5])
    cv.rect(26, 26, 28, 29, cha[5])
    cv.line(28, 27, 56, 29, ibushi[6])
    cv.line(28, 28, 56, 30, kuro[1])

    # Welded Scrap-Steel Launch Basket / Cup at upper-left end of throwing arm (x=6..24, y=10..24)
    cup_pts = [(6, 14), (20, 9), (24, 17), (12, 24)]
    cv.fill_polygon(
        cup_pts,
        lambda x, y: steel[4] if y <= 14 else (steel[2] if (x + y) % 4 != 0 else aka[3]),
    )
    cv.stroke_polygon(cup_pts, kuro[0])

    # Loaded Pressurized Crimson Fuel Canister Projectile inside Launch Cup! (x=8..23, y=3..18)
    # Angled cylindrical red propane/fuel bomb with yellow hazard band, brass gauge & igniter flare
    can_pts = [(8, 10), (17, 4), (23, 12), (14, 18)]

    def _canister_shader(x: int, y: int) -> RGBA:
        diag = x + y
        if diag in (24, 25):
            return cha[7] if diag == 24 else cha[5]  # Bright hazard band!
        lit = (17 - x) * 0.3 + (11 - y) * 0.7
        if lit > 2.2:
            return red[5]
        if lit > -0.5:
            return red[4]
        if lit > -2.8:
            return red[3]
        return aka[2]

    cv.fill_polygon(can_pts, _canister_shader)
    cv.stroke_polygon(can_pts, red[0])
    # Specular hot highlight along upper cylinder shoulder
    cv.line(10, 10, 16, 6, white[5])
    # Brass valve guard collar, round white pressure gauge & flickering orange igniter fuse at nose (18..23, 3..8)
    cv.rect(18, 4, 21, 7, cha[6])
    cv.px(19, 5, white[6])
    cv.px(20, 5, red[4])
    # Lit rag/flare spark at (22..24, 3..5)
    cv.px(22, 4, red[5])
    cv.px(23, 3, cha[7])
    cv.px(24, 4, red[4])
    # Steel hold-down strap clamping canister into cup until release
    cv.line(11, 16, 19, 10, steel[6])


def build_scrap_catapult_launcher(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 64)
    _draw_catapult_ibeam_chassis_wheels_and_winch(cv, pal)
    _draw_catapult_aframe_leafspring_and_loaded_arm(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 6: wl-f18-prop-geiger-warning-totem.png (2x4 = 32x64px, prop)
# ===========================================================================


def _draw_totem_concrete_base_rad_canister_and_pole(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asphalt = pal.ramp("asphalt")
    concrete = pal.ramp("concrete")
    pavement = pal.ramp("pavement")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    aka = pal.ramp("aka")
    cha = pal.ramp("cha")
    red = pal.ramp("red")
    cream = pal.ramp("cream")
    foliage = pal.ramp("foliage")
    green = pal.ramp("green")
    teal = pal.ramp("teal")
    white = pal.ramp("white")

    # Grounded 2-tone contact shadow + glowing radioactive puddle seepage (y=56..62)
    cv.contact_shadow_ellipse(16.0, 58.5, 13.5, 3.8, ink[0], asphalt[1])

    # Cracked 3/4 Bunker Concrete Block & Rusted Wheel-Rim Base (x=3..27, y=48..59)
    top_pts = [(6, 48), (24, 48), (27, 53), (3, 53)]
    cv.fill_polygon(top_pts, lambda x, y: concrete[4] if x < 17 else concrete[3])
    cv.stroke_polygon(top_pts, concrete[0])
    cv.rect(3, 53, 27, 58, pavement[2])
    cv.frame(3, 53, 27, 58, concrete[0])
    cv.hline(4, 26, 54, concrete[4])
    # Rusted truck wheel-rim collar welded around base of rebar pole (x=8..19, y=47..52)
    cv.fill_ellipse(
        13.5,
        49.5,
        5.5,
        2.4,
        lambda _x, _y, nx, ny: kuro[0] if (nx * nx + ny * ny) > 0.72 else (aka[4] if ny < 0 else steel[2]),
    )

    # Bundled Welded Rebar Spine Pole rising from base to skull spire (x=11..16, y=4..50)
    for y in range(6, 50):
        rib = y % 3 == 0
        cv.px(11, y, kuro[0])
        cv.px(12, y, aka[5] if rib else aka[3])
        cv.px(13, y, steel[5] if not rib else steel[3])
        cv.px(14, y, kuro[1])
        cv.px(15, y, cha[4] if rib else aka[2])
        cv.px(16, y, kuro[0])
    # Welded horizontal scrap tie-plates & diagonal rebar spurs along pole
    for wy in (18, 39, 45):
        cv.rect(10, wy, 17, wy + 1, steel[4])
        cv.px(10, wy, kuro[0])
        cv.px(17, wy, kuro[0])

    # Analog Geiger Counter Box & Claxon Strobe on left side of pole (x=4..12, y=38..47)
    cv.rect(4, 39, 11, 47, steel[2])
    cv.frame(4, 39, 11, 47, kuro[0])
    cv.hline(5, 10, 40, steel[5])
    # Round cream Geiger meter face + crimson needle (ZERO letters/digits!)
    cv.rect(5, 41, 8, 44, cream[5])
    cv.px(7, 42, red[4])
    cv.px(6, 43, kuro[1])
    cv.px(9, 42, foliage[6])
    cv.px(9, 44, red[4])
    # Red warning strobe light perched atop Geiger box
    cv.rect(6, 37, 8, 39, red[4])
    cv.px(7, 37, red[5])

    # Glowing Cyan-Green Pressurized Rad Canister clamped on right base (x=17..28, y=41..58)
    # Heavy leaded steel top & bottom containment caps
    cv.rect(17, 42, 28, 45, steel[3])
    cv.frame(17, 42, 28, 45, kuro[0])
    cv.hline(18, 27, 43, steel[6])
    cv.rect(21, 40, 24, 42, cha[6])
    cv.rect(17, 54, 28, 57, steel[2])
    cv.frame(17, 54, 28, 57, kuro[0])

    # Glowing Cyan-Green Glass Containment Core (x=18..27, y=45..54)
    for y in range(45, 54):
        for x in range(18, 28):
            if x in (18, 27):
                cv.px(x, y, foliage[1])
            elif y == 49:
                # Dark steel protective rib band around mid-cylinder
                cv.px(x, y, kuro[1] if x != 21 else steel[5])
            elif x in (20, 21):
                cv.px(x, y, white[6] if (x == 20 and y in (46, 51)) else foliage[6])
            elif x in (22, 23):
                cv.px(x, y, teal[5] if y % 2 == 0 else foliage[5])
            elif x in (19, 24, 25):
                cv.px(x, y, foliage[4] if (x + y) % 2 == 0 else green[4])
            else:
                cv.px(x, y, foliage[2])
    # Copper sensor tube linking rad canister to Geiger box + glowing toxic drip puddle!
    cv.line(17, 44, 11, 44, cha[6])
    cv.fill_ellipse(
        23.5,
        59.0,
        5.5,
        2.0,
        lambda x, y, nx, ny: (
            foliage[1]
            if (nx * nx + ny * ny) > 0.70
            else (foliage[6] if (nx < 0 and ny < 0) else foliage[4])
        ),
    )


def _draw_totem_trefoil_sign_and_gasmask_skull(cv: PixelCanvas, pal: PaletteBank) -> None:
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    yellow = pal.ramp("yellow")
    cream = pal.ramp("cream")
    wood = pal.ramp("wood")
    midori = pal.ramp("midori")
    foliage = pal.ramp("foliage")
    glass = pal.ramp("glass")
    white = pal.ramp("white")

    # Yellow/Dark Radiation Trefoil Warning Triangle (x=3..28, y=20..38 — ZERO letters!)
    # 3/4 sheet-metal thickness shadow along bottom edge + clean single-stroke dark rim
    tri_pts = [(15, 20), (16, 20), (28, 37), (3, 37)]
    cv.hline(3, 28, 38, kuro[0])
    cv.fill_polygon(
        tri_pts,
        lambda x, y: (
            aka[3]
            if (x <= 6 and y >= 35) or (x >= 25 and y >= 35)
            else (cha[7] if (x + y) < 48 else (cha[6] if y < 35 else yellow[3]))
        ),
    )
    cv.stroke_polygon(tri_pts, kuro[0])
    cv.hline(6, 25, 36, kuro[1])

    # Unmistakable 3-Blade Geometric Radiation Trefoil Icon centered at (15.5, 30.5)
    # Central dark hub dot at (15..16, 30..31)
    cv.rect(15, 30, 16, 31, kuro[0])
    # Upper-left trefoil fan blade
    for px_c in ((11, 27), (12, 27), (13, 27), (11, 28), (12, 28), (13, 28), (12, 29), (13, 29)):
        cv.px(px_c[0], px_c[1], kuro[0])
    # Upper-right trefoil fan blade
    for px_c in ((18, 27), (19, 27), (20, 27), (18, 28), (19, 28), (20, 28), (18, 29), (19, 29)):
        cv.px(px_c[0], px_c[1], kuro[0])
    # Lower-center trefoil fan blade
    for px_c in ((15, 33), (16, 33), (14, 34), (15, 34), (16, 34), (17, 34)):
        cv.px(px_c[0], px_c[1], kuro[0])
    # Two steel mounting bolts clamping sign to rebar spine
    cv.px(15, 23, white[5])
    cv.px(15, 36, steel[5])

    # Crowning Gas-Mask Skull Trophy + Rusted Barbed-Wire Halo Prongs (x=6..25, y=2..19)
    # Rebar spear tip & diagonal barbed-wire prongs protruding behind skull
    cv.vline(14, 1, 5, aka[4])
    cv.px(14, 1, steel[6])
    cv.line(14, 9, 6, 4, aka[3])
    cv.line(15, 9, 24, 4, aka[3])
    cv.px(6, 4, steel[5])
    cv.px(24, 4, steel[5])

    # Bleached Bone Cranium Dome (x=9..20, y=4..12)
    cv.fill_ellipse(
        14.5,
        8.0,
        5.6,
        4.2,
        lambda x, y, nx, ny: (
            wood[0]
            if (nx * nx + ny * ny) > 0.78
            else (cream[6] if (nx + ny) < -0.25 else (cream[4] if ny < 0.2 else yellow[3]))
        ),
    )
    # Cranial fracture suture line on forehead
    cv.px(16, 5, wood[1])
    cv.px(15, 6, wood[1])

    # Military Olive/Rubber Gas Mask Facepiece strapped over lower skull (x=9..20, y=9..18)
    cv.rect(9, 9, 20, 15, kuro[2])
    cv.frame(9, 9, 20, 15, kuro[0])
    cv.hline(9, 20, 9, midori[2])
    # Twin Glowing Cyan-Green Circular Glass Eyepiece Lenses!
    for lx in (10, 16):
        cv.rect(lx, 10, lx + 3, 13, kuro[0])
        cv.rect(lx + 1, 11, lx + 2, 12, foliage[5])
        cv.px(lx + 1, 11, glass[6])
        cv.px(lx + 2, 12, foliage[6])

    # Ribbed Central Respirator Snout + Angled Olive Cheek Filter Canister (x=12..24, y=13..19)
    cv.rect(12, 14, 17, 18, kuro[3])
    cv.frame(12, 14, 17, 18, kuro[0])
    cv.hline(13, 16, 15, steel[5])
    cv.hline(13, 16, 17, steel[4])
    # Protruding angled olive side filter drum on right cheek (x=18..24, y=13..18)
    cv.rect(18, 13, 23, 18, midori[3])
    cv.frame(18, 13, 23, 18, midori[0])
    cv.hline(19, 22, 14, midori[5])
    cv.vline(22, 14, 17, steel[4])


def build_geiger_warning_totem(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(32, 64)
    _draw_totem_concrete_base_rad_canister_and_pole(cv, pal)
    _draw_totem_trefoil_sign_and_gasmask_skull(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("wl-f18-prop-scrap-autoturret-bunker.png", (48, 48), build_scrap_autoturret_bunker),
    ("wl-f18-prop-wind-rotor-dynamo.png", (48, 80), build_wind_rotor_dynamo),
    ("wl-f18-prop-solar-panel-still-rig.png", (64, 48), build_solar_panel_still_rig),
    ("wl-f18-prop-raider-tire-spike-wall.png", (64, 32), build_raider_tire_spike_wall),
    ("wl-f18-prop-scrap-catapult-launcher.png", (64, 64), build_scrap_catapult_launcher),
    ("wl-f18-prop-geiger-warning-totem.png", (32, 64), build_geiger_warning_totem),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f59_wasteland_props_a_") as tmp:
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
            print(f"F59 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F59 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F59 Wasteland-Ruins Outdoor Defense, Power & Siege Props A (6 PNGs)"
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
        help="Locked wasteland-ruins.json palette path",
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
