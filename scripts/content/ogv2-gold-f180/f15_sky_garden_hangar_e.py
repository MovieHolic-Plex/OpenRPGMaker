#!/usr/bin/env python3
"""F15 — Authentic object-gen-v2 Gold Standard Sky-Island Final Sky-Garden & Hangar Props E.

Completes the `+84` Floor-180 expansion for `sky-island` with 6 strict 3/4 top-down sprites:
  1. si-f18-prop-propeller-repair-rig.png   (4x3 = 64x48px, type: "prop")
     Airship Hangar 4-Blade Brass Propeller Balancing Trestle with steel chain hoist,
     copper oil can & open wooden mechanic toolbox.
  2. si-f18-prop-aether-battery-bank.png    (4x2 = 64x32px, type: "prop")
     Row of 3 Linked Copper-and-Glass Aether Capacitor Cells glowing cyan on a
     riveted steel skid pallet with parallel copper busbars & analog charge dial.
  3. si-f18-prop-cloud-tea-gazebo-set.png   (3x3 = 48x48px, type: "prop")
     Outdoor Celeste-and-White Parasol Umbrella & White Wrought-Iron Bistro Table
     flanked by cushioned chairs with porcelain teapot & teacup pair.
  4. si-f18-prop-sky-well-pulley.png        (3x3 = 48x48px, type: "prop")
     Carved White-Marble Rain/Cloud-Dew Cistern Well with ornate bronze arch pulley,
     suspended cedar bucket & glowing azure water surface.
  5. si-f18-in-observatory-lens-cradle.png  (3x3 = 48x48px, type: "furniture")
     Precision Polishing Cradle holding a giant convex sapphire-glass telescope
     objective lens with 3 brass micrometer arms, rouge bottle & royal velvet cloth.
  6. si-f18-in-treasure-sky-chest.png       (3x2 = 48x32px, type: "furniture")
     Ornate Winged-Bronze & Celeste-Enamel Skyfarer Guild Vault Chest with aether
     lock gem, spilling gold coin pouch & bronze-capped crystal scroll tube.

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/sky-island.json`
    (pv=0, av=0, #000000=0).
  - Zero text/letters anywhere (pure analog dial ticks, bevels, and iconography).
  - Material-colored [0] ramp contours (`cha[0]`, `wood[0]`, `stone[0]`,
    `steel[0]`, `blue[0]`, `navy[0]`, `glass[0]`).
  - Generous 3/4 top planes (28-45% top visibility) + grounded 2-tone shadows.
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
    """Deterministic integer hash for repeatable marble grain, timber, and metal rivets."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return (n ^ (n >> 16)) & 0xFFFF


# ===========================================================================
# 1. si-f18-prop-propeller-repair-rig.png (4x3 = 64x48px, type: "prop")
#    Airship Hangar 4-Blade Brass Propeller Balancing Trestle with steel chain
#    hoist, copper oil can & wooden mechanic toolbox.
# ===========================================================================


def _draw_propeller_trestle_frame(cv: PixelCanvas, pal: PaletteBank) -> None:
    steel = pal.ramp("steel")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cha = pal.ramp("cha")
    teal = pal.ramp("teal")
    white = pal.ramp("white")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Ground contact shadow spanning gantry base + toolbox + oil can
    cv.contact_shadow_rounded_rect(4, 39, 60, 46, asphalt[0], pave[1])
    # 3/4 Slatted Cedar & Steel Balancing Platform Deck (x=5..48, y=33..42)
    for y in range(33, 38):
        inset = max(0, 35 - y)
        xl, xr = 5 + inset, 48 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 33:
                cv.px(x, y, steel[0])
            elif y == 37:
                cv.px(x, y, steel[5] if x < 30 else steel[4])
            elif (x - xl) % 5 == 0:
                cv.px(x, y, wood[1])
            else:
                grain = det_hash(x, y, 11) % 3
                cv.px(x, y, cedar[4] if (x < 26 and grain != 0) else cedar[3])
    # Front Riveted Steel Skid Skirt of Trestle (x=5..48, y=38..42)
    for y in range(38, 43):
        for x in range(5, 49):
            if x in (5, 48) or y == 42:
                cv.px(x, y, steel[0])
            elif y == 38:
                cv.px(x, y, steel[4] if x < 28 else steel[3])
            elif y == 40 and x in (9, 15, 21, 27, 33, 39, 44):
                cv.px(x, y, steel[5])
            else:
                cv.px(x, y, steel[2] if y < 41 else steel[1])

    # Heavy Timber A-Frame Trestle Uprights (Left x=7..14, Right x=39..46, y=8..36)
    for base_x in (7, 39):
        for y in range(8, 37):
            t = (y - 8) / 28.0
            lx = base_x + int(round((1.0 - t) * 1.5))
            rx = base_x + 6 - int(round((1.0 - t) * 1.0))
            for x in range(lx, rx + 1):
                if x in (lx, rx):
                    cv.px(x, y, wood[0])
                elif x == lx + 1:
                    cv.px(x, y, cedar[4] if y < 22 else cedar[3])
                elif x == rx - 1:
                    cv.px(x, y, wood[2])
                else:
                    cv.px(x, y, wood[4] if (y + x) % 4 != 0 else wood[3])
        # Steel gusset plates at top & foot of each A-frame leg
        cv.box(base_x + 1, 9, base_x + 5, 13, steel[0], steel[3])
        cv.px(base_x + 2, 10, steel[5])
        cv.px(base_x + 4, 12, steel[5])
        cv.box(base_x, 32, base_x + 6, 36, steel[0], steel[2])
        cv.px(base_x + 2, 34, steel[5])
        cv.px(base_x + 4, 34, steel[5])

    # Inner Precision Balancing Saddle Pillars & Spirit Bubble Level (x=16..19 & x=34..37, y=21..35)
    for sx in (16, 34):
        cv.box(sx, 22, sx + 3, 35, steel[0], steel[3])
        cv.vline(sx + 1, 23, 34, steel[4])
        # Brass V-block roller saddle on top (y=19..22)
        cv.rect(sx, 19, sx + 3, 22, cha[1])
        cv.px(sx, 19, cha[6])
        cv.px(sx + 3, 19, cha[5])
        cv.px(sx + 1, 20, cha[4])
        cv.px(sx + 2, 20, cha[3])

    # Glowing Cyan Aether Spirit-Level Tube on Front Crossbar (x=22..31, y=33..35)
    cv.box(21, 32, 32, 35, cha[0], cha[4])
    cv.hline(23, 30, 33, teal[4])
    cv.hline(25, 28, 33, teal[5])
    cv.px(26, 33, white[6])

    # Overhead Steel I-Beam Cross-Girder (x=4..50, y=2..8)
    # Crisp 3/4 Top Flange (y=2..4)
    cv.box(5, 2, 49, 4, steel[0], steel[5])
    cv.hline(6, 36, 3, steel[6])
    # Front Web & Bottom Flange (y=5..8)
    cv.box(4, 5, 50, 8, steel[0], steel[2])
    cv.hline(5, 49, 5, steel[4])
    for rx in range(8, 47, 5):
        cv.px(rx, 6, steel[5])
        cv.px(rx + 1, 6, steel[1])


def _draw_chain_hoist_and_propeller(cv: PixelCanvas, pal: PaletteBank) -> None:
    steel = pal.ramp("steel")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    yellow = pal.ramp("yellow")
    teal = pal.ramp("teal")
    white = pal.ramp("white")

    # Geared Overhead Trolley & Chain Hoist Block (x=22..31, y=4..14)
    cv.box(22, 4, 31, 10, steel[0], steel[3])
    cv.hline(23, 30, 5, steel[5])
    # Trolley rollers on I-beam
    cv.box(23, 4, 25, 6, steel[0], orange[4])
    cv.box(28, 4, 30, 6, steel[0], orange[4])
    # Geared hoist drum housing
    cv.fill_ellipse(
        26.5,
        9.5,
        3.8,
        3.2,
        lambda _x, _y, nx, ny: steel[0]
        if nx * nx + ny * ny > 0.72
        else (orange[4] if nx + ny < 0 else cha[3]),
    )
    cv.px(26, 9, yellow[5])

    # Dual Load Chains & Endless Hand-Chain Loop on Right
    for y in range(12, 21):
        link_hi = steel[5] if y % 2 == 0 else steel[3]
        link_lo = steel[1] if y % 2 == 0 else steel[0]
        cv.px(24, y, link_hi)
        cv.px(25, y, link_lo)
        cv.px(28, y, link_lo)
        cv.px(29, y, link_hi)
    # Looping pull-chain hanging down beside right saddle (x=32..33, y=10..29)
    for y in range(10, 29):
        cv.px(32, y, steel[4] if y % 2 == 0 else steel[1])
        cv.px(33, y, steel[1] if y % 2 == 0 else steel[3])
    cv.hline(32, 33, 29, steel[0])

    # Horizontal Steel Balancing Arbor Shaft (x=14..39, y=20..22)
    cv.hline(14, 39, 20, steel[5])
    cv.hline(14, 39, 21, steel[3])
    cv.hline(14, 39, 22, steel[0])
    cv.vline(14, 19, 22, orange[4])
    cv.vline(39, 19, 22, orange[3])

    # 4-Blade Brass Airship Propeller (cx=26.5, cy=21.0) in 3/4 Foreshortened Pitch
    cx, cy = 26.5, 21.0
    # Four pitched aerofoil blades: (angle_deg, length_px, half_width_px)
    blade_specs = [
        (-138.0, 16.5, 3.6),  # Top-left sunlit blade
        (-38.0, 16.0, 3.5),   # Top-right pitched blade
        (142.0, 16.0, 3.6),   # Bottom-left sweeping blade
        (38.0, 16.8, 3.7),    # Bottom-right foreground blade
    ]
    for ang_deg, length, hw in blade_specs:
        rad = math.radians(ang_deg)
        ux, uy = math.cos(rad), math.sin(rad)
        px_v, py_v = -uy, ux
        for y in range(3, 40):
            for x in range(8, 46):
                dx = x - cx
                dy = (y - cy) * 1.18  # 3/4 vertical foreshortening
                along = dx * ux + dy * uy
                across = dx * px_v + dy * py_v
                if 2.2 <= along <= length:
                    t = (along - 2.2) / (length - 2.2)
                    # Tapered paddle-aerofoil profile widest at 62% span
                    env = math.sin(min(1.0, t * 1.12) * math.pi * 0.88)
                    w_here = max(1.15, hw * (0.42 + 0.72 * env))
                    if abs(across) <= w_here:
                        edge_ratio = abs(across) / w_here
                        if edge_ratio > 0.78 or along > length - 0.95:
                            cv.px(x, y, cha[0])
                        elif across < -0.28 * w_here:
                            # Leading-edge pitched bevel catching skylight
                            cv.px(x, y, yellow[5] if t < 0.75 else yellow[4])
                        elif across < 0.18 * w_here:
                            cv.px(x, y, orange[5] if uy < 0 else orange[4])
                        elif across < 0.52 * w_here:
                            cv.px(x, y, cha[6] if uy < 0 else orange[3])
                        else:
                            cv.px(x, y, cha[4] if uy < 0 else cha[2])
                        # Copper tip reinforcement band near 82% span
                        if 0.76 <= t <= 0.85 and edge_ratio <= 0.76:
                            cv.px(x, y, orange[2] if across > 0 else yellow[4])

    # Central Brass Propeller Hub & Conical Spinner Nose Cone (cx=26.5, cy=21.0)
    def _hub_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        r2 = nx * nx + ny * ny
        if r2 > 0.76:
            return cha[0]
        if r2 > 0.52:
            # Bolted brass mounting ring
            return yellow[4] if (x + y) % 2 == 0 and nx + ny < 0.2 else cha[3]
        if nx + ny < -0.32:
            return yellow[5]
        if nx + ny < 0.15:
            return orange[4]
        return cha[3]

    cv.fill_ellipse(26.5, 21.0, 5.2, 4.6, _hub_shader)
    # Glowing cyan balancing center jewel / cap nut
    cv.px(26, 20, white[6])
    cv.px(27, 20, teal[5])
    cv.px(26, 21, teal[4])


def _draw_hangar_toolbox_and_oilcan(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    brick = pal.ramp("brick")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    yellow = pal.ramp("yellow")
    steel = pal.ramp("steel")

    # Spouted Copper/Brass Mechanic Oil Can (x=36..43, y=35..43)
    # Long precision diagonal oiler spout reaching up-left (x=35..38, y=33..37)
    cv.line(38, 37, 35, 33, cha[0])
    cv.line(39, 37, 36, 33, yellow[4])
    cv.px(35, 32, orange[5])
    # Domed copper oil reservoir body (x=37..43, y=37..43)
    cv.fill_ellipse(
        40.0,
        40.2,
        3.4,
        3.0,
        lambda _x, _y, nx, ny: cha[0]
        if nx * nx + ny * ny > 0.72
        else (yellow[4] if nx + ny < -0.3 else (brick[5] if nx < 0.2 else brick[3])),
    )
    cv.hline(38, 42, 43, cha[0])
    # Curved thumb handle on right of oil can
    cv.px(43, 38, cha[0])
    cv.px(44, 39, orange[4])
    cv.px(43, 40, cha[0])

    # Open-Top Cedar Mechanic Toolbox (x=45..60, y=33..45)
    # 3/4 Open Top Tray Compartment (x=45..60, y=33..38)
    cv.box(45, 33, 60, 38, wood[0], wood[1])
    cv.hline(46, 59, 34, cedar[4])
    cv.hline(46, 59, 38, cedar[5])
    # Steel wrench, brass caliper & screwdriver handles gleaming inside tray
    cv.hline(47, 52, 35, steel[5])
    cv.px(47, 36, steel[6])
    cv.hline(53, 57, 36, orange[4])
    cv.px(58, 35, brick[4])
    cv.px(57, 35, yellow[5])
    # Elevated wooden carry handle bar spanning the toolbox
    cv.hline(48, 57, 32, wood[0])
    cv.hline(49, 56, 33, cedar[5])
    cv.vline(48, 32, 35, wood[0])
    cv.vline(57, 32, 35, wood[0])

    # Toolbox Front Cedar Body & Brass Corner Clasps (x=45..60, y=39..45)
    for y in range(39, 46):
        for x in range(45, 61):
            if x in (45, 60) or y == 45:
                cv.px(x, y, wood[0])
            elif x in (46, 59) and y in (39, 40, 43, 44):
                cv.px(x, y, orange[4] if x == 46 else cha[5])
            elif y == 39:
                cv.px(x, y, cedar[4])
            elif y == 42:
                cv.px(x, y, wood[2])
            else:
                cv.px(x, y, cedar[3] if x < 54 else wood[3])
    # Center brass latch plate
    cv.box(51, 40, 54, 42, cha[0], yellow[4])


def build_propeller_repair_rig(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_propeller_trestle_frame(cv, pal)
    _draw_chain_hoist_and_propeller(cv, pal)
    _draw_hangar_toolbox_and_oilcan(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. si-f18-prop-aether-battery-bank.png (4x2 = 64x32px, type: "prop")
#    Row of 3 Linked Copper-and-Glass Aether Capacitor Cells glowing cyan on
#    a riveted steel skid.
# ===========================================================================


def _draw_battery_steel_skid(cv: PixelCanvas, pal: PaletteBank) -> None:
    steel = pal.ramp("steel")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Ground contact shadow underneath steel skid
    cv.contact_shadow_rounded_rect(2, 24, 61, 30, asphalt[0], pave[1])

    # Generous 3/4 Diamond-Plate Steel Skid Top Deck (x=4..59, y=18..23)
    for y in range(18, 24):
        inset = max(0, 20 - y)
        xl = 4 + inset
        xr = 59 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 18:
                cv.px(x, y, steel[0])
            elif y == 23:
                cv.px(x, y, steel[5] if x < 38 else steel[4])
            else:
                # Subtle steel tread diamond ticks
                is_tread = (x + y * 2) % 6 == 0
                if x < 28:
                    cv.px(x, y, steel[5] if is_tread else steel[4])
                else:
                    cv.px(x, y, steel[4] if is_tread else steel[3])

    # Heavy Riveted Steel Skid Front Channel & Forklift Pockets (x=4..59, y=24..28)
    for y in range(24, 29):
        for x in range(4, 60):
            if x in (4, 59) or y == 28:
                cv.px(x, y, steel[0])
            elif y in (25, 26) and (14 <= x <= 21 or 38 <= x <= 45):
                # Recessed dark forklift/sling pockets
                cv.px(x, y, asphalt[0] if y == 25 else steel[1])
            elif x in (6, 7, 56, 57) and y in (25, 26):
                # Brass corner safety bumper bevels (no text!)
                cv.px(x, y, orange[4] if (x + y) % 2 == 0 else cha[2])
            elif y == 24:
                cv.px(x, y, steel[3])
            else:
                cv.px(x, y, steel[2] if y < 27 else steel[1])

    # Rivet studs along steel skid beam
    for rx in (10, 25, 31, 35, 49, 53):
        cv.px(rx, 25, steel[5])
        cv.px(rx, 26, steel[1])


def _draw_single_capacitor_cell(cv: PixelCanvas, pal: PaletteBank, cx: int) -> None:
    brick = pal.ramp("brick")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    yellow = pal.ramp("yellow")
    glass = pal.ramp("glass")
    teal = pal.ramp("teal")
    foliage = pal.ramp("foliage")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")

    x0, x1 = cx - 6, cx + 6

    # Bottom Copper Mounting Base Collar (y=18..22)
    for y in range(18, 23):
        curve = 1 if y in (18, 22) else 0
        for x in range(x0 + curve, x1 - curve + 1):
            if x in (x0 + curve, x1 - curve) or y == 22:
                cv.px(x, y, cha[0])
            elif y == 18:
                cv.px(x, y, orange[4] if x < cx else cha[5])
            else:
                dx = x - cx
                if dx <= -3:
                    cv.px(x, y, yellow[4] if dx == -4 else orange[4])
                elif dx <= 1:
                    cv.px(x, y, brick[5])
                else:
                    cv.px(x, y, brick[3] if dx < 4 else cha[2])

    # Thick Armored Glass Cylinder with Glowing Cyan Aether Plasma (y=8..18)
    for y in range(8, 19):
        for x in range(x0 + 1, x1):
            dx = x - cx
            if x in (x0 + 1, x1 - 1):
                cv.px(x, y, glass[0])
            elif y == 12:
                # Mid-height copper reinforcement retaining band
                if dx <= -2:
                    cv.px(x, y, yellow[4])
                elif dx <= 2:
                    cv.px(x, y, orange[4])
                else:
                    cv.px(x, y, cha[2])
            elif dx == -4:
                # Crisp vertical glass specular reflection bar
                cv.px(x, y, white[6] if y < 15 else glass[6])
            elif dx == 0:
                # Glowing central high-voltage aether core filament
                cv.px(x, y, white[6] if (y + cx) % 2 == 0 else foliage[6])
            elif abs(dx) == 1:
                cv.px(x, y, foliage[6] if y % 3 != 0 else teal[5])
            elif abs(dx) == 2:
                bubble = det_hash(x, y, cx) % 5 == 0
                cv.px(x, y, white[6] if bubble else teal[4])
            elif dx < 0:
                cv.px(x, y, glass[5] if y < 12 else teal[3])
            else:
                cv.px(x, y, glass[3] if dx == 3 else glass[2])

    # 3/4 Elliptical Domed Copper Cap (cx, y=4..8)
    def _cap_shader(_x: int, _y: int, nx: float, ny: float) -> RGBA:
        r2 = nx * nx + ny * ny
        if r2 > 0.78:
            return cha[0]
        if ny > 0.45:
            return cha[2]
        if nx + ny < -0.35:
            return yellow[5]
        if nx + ny < 0.15:
            return orange[4]
        return brick[4] if nx < 0.35 else brick[2]

    cv.fill_ellipse(float(cx), 6.5, 6.2, 2.8, _cap_shader)

    # Twin Porcelain Insulator Bushings & Brass Terminal Posts on Top (y=2..5)
    for tx in (cx - 3, cx + 3):
        cv.px(tx, 5, cwhite[1])
        cv.px(tx, 4, white[6])
        cv.px(tx + 1, 4, cwhite[3])
        cv.px(tx, 3, yellow[5])
        cv.px(tx, 2, orange[4])


def _draw_busbars_and_terminal_box(cv: PixelCanvas, pal: PaletteBank) -> None:
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    yellow = pal.ramp("yellow")
    steel = pal.ramp("steel")
    teal = pal.ramp("teal")
    foliage = pal.ramp("foliage")
    white = pal.ramp("white")
    red = pal.ramp("red")

    # Parallel Heavy Copper Busbars Linking All 3 Cells (x=10..48, y=2..4)
    # Rear negative busbar (y=2) & front positive busbar (y=4)
    cv.hline(10, 47, 1, cha[0])
    cv.hline(10, 47, 2, yellow[4])
    cv.hline(16, 50, 3, cha[1])
    cv.hline(16, 51, 4, orange[4])
    # Glowing cyan arc-bridge jewel nodes between cells (x=21, 35)
    for jx in (21, 35):
        cv.box(jx - 1, 2, jx + 1, 5, cha[0], teal[5])
        cv.px(jx, 3, white[6])

    # Right-Side Armored Control Switchbox & Analog Voltmeter Dial (x=50..59, y=9..22)
    # 3/4 Top Lid of Switchbox (y=9..12)
    cv.box(50, 9, 59, 12, steel[0], steel[5])
    cv.hline(51, 57, 10, steel[6])
    # Copper feeder conduit into switchbox
    cv.hline(48, 52, 4, orange[4])
    cv.vline(52, 4, 9, orange[4])
    cv.vline(53, 4, 9, cha[1])

    # Front Face of Switchbox (y=13..22)
    cv.box(50, 13, 59, 22, steel[0], steel[2])
    # Circular Analog Charge Dial (x=52..57, y=14..18, zero text!)
    cv.box(52, 14, 57, 18, cha[0], white[6])
    cv.px(54, 17, steel[0])
    cv.px(55, 16, red[3])
    cv.px(53, 15, foliage[5])
    # Cyan status indicator lamp + brass knife-switch lever on side
    cv.px(52, 20, foliage[6])
    cv.px(53, 20, teal[4])
    cv.px(56, 20, orange[4])
    cv.px(57, 20, yellow[5])
    # Braided armored cable loop between cells at base (y=20..22)
    for bx in (20, 21, 22, 34, 35, 36):
        cv.px(bx, 20, steel[4])
        cv.px(bx, 21, steel[1])


def build_aether_battery_bank(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 32)
    _draw_battery_steel_skid(cv, pal)
    for cell_cx in (13, 28, 43):
        _draw_single_capacitor_cell(cv, pal, cell_cx)
    _draw_busbars_and_terminal_box(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. si-f18-prop-cloud-tea-gazebo-set.png (3x3 = 48x48px, type: "prop")
#    Outdoor Celeste Parasol Umbrella & White Wrought-Iron Bistro Table with
#    porcelain teapot & teacup pair.
# ===========================================================================


def _draw_wrought_iron_bistro_chairs(cv: PixelCanvas, pal: PaletteBank) -> None:
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    stone = pal.ramp("stone")
    blue = pal.ramp("blue")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Shared soft plaza shadow under chairs & round bistro table
    cv.contact_shadow_ellipse(23.5, 41.5, 19.5, 5.2, asphalt[0], pave[1])

    # Left Bistro Chair (x=3..14, y=24..42) & Right Bistro Chair (x=33..44, y=24..42)
    for side in ("left", "right"):
        is_left = side == "left"
        bx = 4 if is_left else 39
        sx0, sx1 = (5, 14) if is_left else (33, 42)

        # Wrought-iron filigree arched backrest (y=24..33)
        in_d = 1 if is_left else -1
        cv.px(bx + in_d, 24, stone[1])
        for y in range(25, 34):
            cv.px(bx, y, stone[1])
            cv.px(bx + in_d, y, white[6] if y < 30 else cwhite[4])
            if y in (25, 28, 31):
                cv.px(bx + in_d * 2, y, cwhite[3] if y < 30 else stone[2])
            elif y in (26, 29):
                cv.px(bx + in_d * 2, y, white[5])

        # Cabriole Wrought-Iron Chair Legs (y=34..42)
        leg_l = sx0 + 1
        leg_r = sx1 - 1
        for y in range(34, 43):
            cv.px(leg_l, y, stone[1] if y == 42 else white[5])
            cv.px(leg_l + 1, y, cwhite[2])
            cv.px(leg_r, y, stone[1] if y == 42 else cwhite[4])
        # Cross-stretcher ring between chair legs
        cv.hline(leg_l + 1, leg_r - 1, 38, cwhite[2])

        # 3/4 Cushioned Celeste Velvet Seat Pad (y=32..35)
        def _seat_shader(_x: int, _y: int, nx: float, ny: float) -> RGBA:
            if nx * nx + ny * ny > 0.76:
                return blue[1]
            if ny > 0.35:
                return white[5]  # White wrought-iron seat apron
            return blue[5] if nx + ny < -0.15 else blue[4]

        cv.fill_ellipse((sx0 + sx1) / 2.0, 33.5, 4.8, 2.3, _seat_shader)


def _draw_bistro_table_and_tea_service(cv: PixelCanvas, pal: PaletteBank) -> None:
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    stone = pal.ramp("stone")
    blue = pal.ramp("blue")
    teal = pal.ramp("teal")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")

    # Central Wrought-Iron Pedestal & 4 Scrolled Tripod Feet (y=34..44)
    cv.vline(23, 34, 42, white[6])
    cv.vline(24, 34, 42, cwhite[3])
    cv.vline(25, 34, 42, stone[1])
    # Scrolled tripod feet splaying outward
    cv.line(23, 39, 17, 43, white[5])
    cv.line(23, 40, 17, 44, stone[1])
    cv.line(25, 39, 31, 43, cwhite[4])
    cv.line(25, 40, 31, 44, stone[1])
    cv.vline(24, 40, 44, white[5])
    cv.px(24, 44, stone[1])

    # Generous 3/4 Round White-Marble & Filigree Bistro Tabletop (cx=24.0, cy=30.0, rx=11.5, ry=5.2)
    def _table_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        r2 = nx * nx + ny * ny
        if r2 > 0.84:
            return stone[1] if ny > 0.1 else cwhite[1]
        if ny > 0.56:
            # Lacy wrought-iron apron skirt under front rim
            return white[6] if (x + y) % 2 == 0 else cwhite[3]
        if 0.62 <= r2 <= 0.84:
            # Delicate celeste porcelain mosaic border inlay
            return blue[4] if (x + y) % 2 == 0 else white[6]
        if nx + ny < -0.25:
            return white[6]
        if nx + ny < 0.28:
            return white[5]
        return cwhite[4]

    cv.fill_ellipse(24.0, 30.0, 11.5, 5.2, _table_shader)

    # Brass Umbrella Pole Lower Segment Rising from Table Center (x=23..24, y=17..29)
    for y in range(17, 29):
        cv.px(23, y, yellow[4] if y < 24 else orange[4])
        cv.px(24, y, cha[2])
    cv.hline(22, 25, 29, orange[3])

    # Porcelain Cloud-Teapot on Right-Center of Table (x=25..31, y=24..29)
    cv.hline(26, 30, 29, cwhite[1])
    cv.box(26, 25, 30, 28, blue[2], white[6])
    cv.hline(27, 29, 27, blue[4])
    cv.px(29, 26, cwhite[4])
    # Gold teapot lid finial, left curved spout & right porcelain handle
    cv.hline(27, 29, 24, white[5])
    cv.px(28, 23, yellow[5])
    cv.px(25, 26, white[6])
    cv.px(25, 25, blue[4])
    cv.px(31, 26, white[5])
    cv.px(31, 27, blue[2])

    # Pair of Delicate Porcelain Teacups & Saucers (Left x=16..20, Front x=20..24)
    for cx_cup, cy_cup in ((18, 29), (21, 32)):
        # White saucer
        cv.hline(cx_cup - 2, cx_cup + 2, cy_cup + 1, white[5])
        cv.hline(cx_cup - 1, cx_cup + 1, cy_cup + 2, cwhite[2])
        # Cup rim & glowing turquoise cloud-tea surface inside
        cv.hline(cx_cup - 1, cx_cup + 1, cy_cup - 1, white[6])
        cv.px(cx_cup, cy_cup - 1, teal[4])
        cv.hline(cx_cup - 1, cx_cup + 1, cy_cup, blue[4])
        cv.px(cx_cup + 2, cy_cup, white[5])  # Tiny porcelain handle


def _draw_celeste_parasol_canopy(cv: PixelCanvas, pal: PaletteBank) -> None:
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    blue = pal.ramp("blue")
    navy = pal.ramp("navy")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    yellow = pal.ramp("yellow")

    # 8-Gore Striped Celeste-and-White Octagonal Parasol Canopy (cx=23.5, cy=10.0, rx=19.5, ry=7.8)
    cx, cy = 23.5, 10.0
    rx, ry = 19.5, 7.8
    apex_x, apex_y = 23.5, 4.5

    for y in range(3, 19):
        for x in range(3, 45):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            # Slight octagonal facet modulation around ellipse
            ang = math.atan2(ny, nx)
            oct_mod = 0.94 + 0.06 * math.cos(8.0 * ang)
            r = math.hypot(nx, ny) / oct_mod
            if r <= 1.0:
                # Gore index from apex (8 alternating celeste & white fabric panels)
                gore_ang = math.atan2((y - apex_y) * 1.85, x - apex_x)
                gore_idx = int(math.floor((gore_ang + math.pi) / (math.pi / 4.0))) % 8
                is_celeste = gore_idx % 2 == 0
                sun_bias = (x - cx) * 0.03 + (y - cy) * 0.06

                # Rib seam line along 45-degree gore boundaries
                frac = abs(((gore_ang + math.pi) / (math.pi / 4.0)) - round((gore_ang + math.pi) / (math.pi / 4.0)))
                is_rib = frac < 0.055 and r > 0.16

                if r > 0.92:
                    cv.px(x, y, navy[1] if is_celeste else cwhite[0])
                elif is_rib:
                    cv.px(x, y, blue[2] if is_celeste else cwhite[2])
                elif is_celeste:
                    if sun_bias < -0.22:
                        cv.px(x, y, blue[5])
                    elif sun_bias < 0.25:
                        cv.px(x, y, blue[4])
                    else:
                        cv.px(x, y, blue[3] if r < 0.78 else blue[2])
                else:
                    if sun_bias < -0.15:
                        cv.px(x, y, white[6])
                    elif sun_bias < 0.28:
                        cv.px(x, y, white[5])
                    else:
                        cv.px(x, y, cwhite[4] if r < 0.78 else cwhite[3])

    # Scalloped Front Valance Fringe & Golden Tassels along Front Rim (y=14..19)
    for x in range(5, 43):
        dx = (x - cx) / rx
        if abs(dx) <= 0.95:
            base_y = int(round(cy + ry * math.sqrt(max(0.0, 1.0 - dx * dx)) * 0.94))
            scallop = 1 if ((x - 5) // 3) % 2 == 0 else 0
            is_celeste = ((x - 5) // 5) % 2 == 0
            for vy in range(base_y, base_y + 2 + scallop):
                if vy == base_y + 1 + scallop:
                    cv.px(x, vy, navy[1] if is_celeste else cwhite[1])
                else:
                    cv.px(x, vy, blue[3] if is_celeste else white[5])
            if (x - 6) % 6 == 0:
                cv.px(x, base_y + 2 + scallop, yellow[4])
                cv.px(x, base_y + 3 + scallop, orange[3])

    # Gilded Brass Spire Finial & Crown Collar at Parasol Apex (x=22..25, y=1..5)
    cv.hline(22, 25, 5, cha[1])
    cv.hline(22, 25, 4, orange[4])
    cv.px(23, 3, yellow[5])
    cv.px(24, 3, orange[4])
    cv.px(23, 2, yellow[5])
    cv.px(24, 2, cha[3])
    cv.px(23, 1, white[6])


def build_cloud_tea_gazebo_set(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_wrought_iron_bistro_chairs(cv, pal)
    _draw_bistro_table_and_tea_service(cv, pal)
    _draw_celeste_parasol_canopy(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. si-f18-prop-sky-well-pulley.png (3x3 = 48x48px, type: "prop")
#    Carved White-Marble Rain/Cloud-Dew Cistern Well with bronze arch pulley,
#    cedar bucket & glowing azure water surface.
# ===========================================================================


def _draw_marble_well_base_and_basin(cv: PixelCanvas, pal: PaletteBank) -> None:
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    stone = pal.ramp("stone")
    blue = pal.ramp("blue")
    teal = pal.ramp("teal")
    foliage = pal.ramp("foliage")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Ground contact shadow + stepped white-marble octagonal plinth
    cv.contact_shadow_ellipse(24.0, 41.2, 20.2, 5.8, asphalt[0], pave[1])

    # Stepped White-Marble Octagonal Plinth (cx=24.0, cy=38.5, rx=18.8, ry=5.6)
    def _plinth_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        r2 = nx * nx + ny * ny
        if r2 > 0.84:
            return stone[0] if ny > 0.1 else stone[1]
        if ny > 0.52:
            # Front vertical marble step riser with ashlar joints
            if (x - 6) % 7 == 0:
                return cwhite[1]
            return cwhite[4] if x < 24 else cwhite[2]
        return white[5] if nx + ny < 0.0 else cwhite[4]

    cv.fill_ellipse(24.0, 38.5, 18.8, 5.6, _plinth_shader)

    # Fluted Carved White-Marble Cylinder Wall (x=9..39, y=26..39)
    for y in range(26, 40):
        curve = int(round(3.6 * math.sqrt(max(0.0, 1.0 - ((x_span := 15.0) / 15.0) * 0.0))))
        for x in range(9, 40):
            dx = (x - 24.0) / 15.2
            if abs(dx) > 1.0:
                continue
            bot_y = int(round(36.2 + 3.4 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            if y > bot_y:
                continue
            if abs(dx) > 0.91 or y == bot_y:
                cv.px(x, y, stone[0])
            elif y == bot_y - 1:
                cv.px(x, y, cwhite[2] if dx < 0 else cwhite[1])
            else:
                # Carved vertical marble fluting & celeste relief medallions
                flute = (x - 10) % 4
                if y in (32, 33) and x in (17, 18, 24, 30, 31):
                    cv.px(x, y, blue[4] if y == 32 else blue[3])
                elif flute == 0:
                    cv.px(x, y, cwhite[2] if dx > 0 else cwhite[3])
                elif dx < -0.25:
                    cv.px(x, y, white[6] if flute == 1 else white[5])
                elif dx < 0.32:
                    cv.px(x, y, white[5] if flute == 1 else cwhite[4])
                else:
                    cv.px(x, y, cwhite[3] if flute == 1 else cwhite[2])

    # Small Bronze Lion/Cloud Overflow Ring Emblem on Front Center (x=23..25, y=34..36)
    cv.box(23, 34, 25, 36, cha[1], orange[4])
    cv.px(24, 35, teal[5])

    # Wide 3/4 Carved White-Marble Coping Rim + Glowing Azure Cloud-Dew Water (cx=24.0, cy=25.5)
    def _rim_and_water_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        r = math.hypot(nx, ny)
        if r > 0.92:
            return stone[0]
        if r >= 0.68:
            # Sunlit 3/4 sculpted white-marble rim with radial stone joints
            ang = math.atan2(ny, nx)
            joint = abs(((ang + math.pi) / (math.pi / 5.0)) - round((ang + math.pi) / (math.pi / 5.0))) < 0.045
            if joint:
                return cwhite[2]
            if r < 0.74:
                return blue[4] if ny < 0 else white[6]
            return white[6] if nx + ny < 0.1 else (white[5] if nx < 0.35 else cwhite[4])

        # Inner Well Shaft Shadow Lip (north inner wall visible above water!)
        water_ny = ny - 0.14
        if ny < -0.22 and math.hypot(nx * 1.05, water_ny) > 0.56:
            return cwhite[1] if nx < 0 else stone[1]

        # Glowing Azure & Cyan Cloud-Dew Water Surface!
        wr = math.hypot(nx / 0.68, (ny - 0.08) / 0.60)
        ripple = abs(wr - 0.42) < 0.09 or abs(wr - 0.76) < 0.07
        sparkle = (x == 19 and y == 25) or (x == 28 and y == 27) or (x == 23 and y == 26)
        if sparkle:
            return white[6]
        if wr < 0.28:
            return foliage[6]
        if ripple:
            return teal[5] if ny < 0.15 else blue[5]
        if wr < 0.65:
            return teal[4] if nx < 0.15 else blue[4]
        return blue[3] if ny > 0 else blue[2]

    cv.fill_ellipse(24.0, 25.5, 16.0, 6.2, _rim_and_water_shader)


def _draw_bronze_arch_pulley_and_bucket(cv: PixelCanvas, pal: PaletteBank) -> None:
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    cedar = pal.ramp("cedar")
    wood = pal.ramp("wood")
    steel = pal.ramp("steel")
    straw = pal.ramp("straw")
    teal = pal.ramp("teal")
    foliage = pal.ramp("foliage")
    white = pal.ramp("white")
    blue = pal.ramp("blue")

    # Twin Wrought-Bronze Side Pillars Anchored on Well Rim (x=9..11 & x=36..38, y=10..26)
    for px0 in (9, 36):
        # Molded bronze base boot on marble rim
        cv.box(px0 - 1, 24, px0 + 3, 26, cha[0], orange[4])
        cv.hline(px0, px0 + 2, 24, yellow[4])
        for y in range(10, 25):
            cv.px(px0, y, cha[0])
            cv.px(px0 + 1, y, yellow[4] if px0 == 9 else orange[4])
            cv.px(px0 + 2, y, cha[2] if y % 4 != 0 else orange[3])
        # Decorative bronze collar ring mid-pillar
        cv.hline(px0 - 1, px0 + 3, 17, orange[4])
        cv.hline(px0 - 1, px0 + 3, 18, cha[1])

    # Ornate Wrought-Bronze Overhead Arch & Scroll Filigree (x=9..38, y=3..12)
    for x in range(9, 39):
        dx = (x - 23.5) / 14.5
        arch_y = int(round(5.0 + 5.5 * dx * dx))
        cv.px(x, arch_y - 1, cha[0])
        cv.px(x, arch_y, yellow[5] if x < 24 else orange[4])
        cv.px(x, arch_y + 1, orange[3] if x < 24 else cha[3])
        cv.px(x, arch_y + 2, cha[0])
    # Filigree scroll braces inside upper arch corners
    for sx, dir_s in ((12, 1), (35, -1)):
        cv.px(sx, 11, orange[4])
        cv.px(sx + dir_s, 12, yellow[4])
        cv.px(sx + dir_s * 2, 11, cha[3])

    # Celeste Dewdrop Crest Finial at Crown of Arch (x=22..25, y=1..5)
    cv.box(22, 3, 25, 5, cha[0], orange[4])
    cv.px(23, 1, white[6])
    cv.px(24, 1, teal[5])
    cv.px(23, 2, teal[5])
    cv.px(24, 2, blue[4])

    # Central Spoked Bronze Pulley Sheave Wheel (cx=23.5, cy=9.5)
    cv.fill_ellipse(
        23.5,
        9.5,
        3.2,
        3.2,
        lambda x, y, nx, ny: cha[0]
        if nx * nx + ny * ny > 0.72
        else (yellow[5] if abs(nx) < 0.28 or abs(ny) < 0.28 else cha[2]),
    )
    cv.px(23, 9, white[6])

    # Side Hand-Crank Windlass Drum & Handle on Right Pillar (x=38..44, y=15..21)
    cv.box(38, 16, 41, 19, cha[0], straw[4])
    cv.vline(42, 15, 20, cha[0])
    cv.vline(43, 18, 21, orange[4])
    cv.hline(43, 45, 21, cedar[4])
    # Taut diagonal rope from pulley to windlass
    cv.line(26, 9, 38, 16, straw[4])
    cv.line(26, 10, 38, 17, straw[2])

    # Vertical Braided Hemp Rope Dropping to Bucket (x=23..24, y=12..17)
    for y in range(12, 18):
        cv.px(23, y, straw[5] if y % 2 == 0 else straw[3])
        cv.px(24, y, straw[2])

    # Suspended Iron-Hooped Cedar Bucket Brimming with Glowing Cyan Dew (x=20..27, y=17..24)
    # Curved iron bail handle (y=16..18)
    cv.hline(21, 26, 16, steel[4])
    cv.vline(20, 17, 19, steel[1])
    cv.vline(27, 17, 19, steel[1])
    # 3/4 Glowing Cyan Water Rim at Top of Bucket (y=18..19)
    cv.hline(21, 26, 18, wood[0])
    cv.hline(21, 26, 19, foliage[6])
    cv.px(22, 19, white[6])
    cv.px(25, 19, teal[4])
    # Cedar staves & iron hoops (y=20..24)
    for y in range(20, 25):
        for x in range(20, 28):
            if x in (20, 27) or y == 24:
                cv.px(x, y, wood[0])
            elif y in (20, 23):
                cv.px(x, y, steel[4] if x < 24 else steel[2])
            else:
                cv.px(x, y, cedar[4] if x < 23 else (cedar[3] if x < 25 else wood[3]))


def build_sky_well_pulley(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_marble_well_base_and_basin(cv, pal)
    _draw_bronze_arch_pulley_and_bucket(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. si-f18-in-observatory-lens-cradle.png (3x3 = 48x48px, type: "furniture")
#    Polishing Cradle holding a giant sapphire-glass telescope objective lens
#    with brass micrometer arms & velvet cloth.
# ===========================================================================


def _draw_optical_workbench_and_velvet(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    dwood = pal.ramp("darkwood")
    cedar = pal.ramp("cedar")
    navy = pal.ramp("navy")
    blue = pal.ramp("blue")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    red = pal.ramp("red")
    pink = pal.ramp("pink")
    white = pal.ramp("white")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Ground contact shadow underneath optical polishing bench
    cv.contact_shadow_rounded_rect(4, 38, 43, 45, asphalt[0], pave[1])

    # Sturdy Turned Mahogany Legs & Brass Leveling Feet (y=34..43)
    for lx in (6, 38):
        cv.box(lx, 34, lx + 3, 42, dwood[0], wood[3])
        cv.vline(lx + 1, 35, 41, cedar[3])
        # Brass leveling foot pad
        cv.hline(lx, lx + 3, 42, orange[4])
        cv.hline(lx, lx + 3, 43, cha[0])
    # Rear legs peeking in 3/4 depth
    for rlx in (11, 33):
        cv.box(rlx, 35, rlx + 2, 40, dwood[0], dwood[2])

    # Generous 3/4 Mahogany Optical Bench Top Plane (x=5..42, y=25..31)
    for y in range(25, 32):
        inset = max(0, 27 - y)
        xl = 5 + inset
        xr = 42 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 25:
                cv.px(x, y, dwood[0])
            elif y == 31:
                cv.px(x, y, cedar[4] if x < 26 else wood[4])
            else:
                grain = det_hash(x, y, 29) % 4
                cv.px(x, y, wood[5] if (x < 24 and grain != 0) else wood[4])

    # Front Cabinet Apron with Precision Instrument Drawer (x=5..42, y=32..37)
    cv.box(5, 32, 42, 37, dwood[0], wood[2])
    cv.hline(6, 41, 32, wood[4])
    # Recessed instrument drawer on right (x=25..39, y=33..36)
    cv.box(25, 33, 39, 36, dwood[0], wood[3])
    cv.hline(31, 33, 34, yellow[4])
    cv.px(32, 35, cha[1])

    # Draped Royal-Navy & Celeste Velvet Polishing Cloth with Gold Fringe (x=8..24, y=26..39)
    for y in range(26, 39):
        xl = 8 + (1 if y > 35 else 0)
        xr = 23 - (1 if y > 36 else 0)
        for x in range(xl, xr + 1):
            fold = math.sin((x - 9) * 0.75 + y * 0.25)
            if y == 38 or (y == 37 and (x + y) % 2 == 0):
                # Gold braided tassel fringe hanging off front drape!
                cv.px(x, y, yellow[4] if x % 2 == 0 else orange[3])
            elif x in (xl, xr):
                cv.px(x, y, navy[0])
            elif y <= 30:
                # Top-plane velvet catching studio skylight
                cv.px(x, y, blue[4] if fold > 0.25 else (navy[4] if fold > -0.2 else navy[3]))
            else:
                # Draped vertical velvet folds over front apron
                cv.px(x, y, navy[4] if fold > 0.35 else (navy[2] if fold > -0.25 else navy[1]))


def _draw_sapphire_lens_and_micrometer_arms(cv: PixelCanvas, pal: PaletteBank) -> None:
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    steel = pal.ramp("steel")
    blue = pal.ramp("blue")
    glass = pal.ramp("glass")
    teal = pal.ramp("teal")
    foliage = pal.ramp("foliage")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")

    # Twin Heavy Cast-Brass Trunnion Yoke Pillars Supporting Lens Cradle (x=8..11 & x=36..39, y=14..28)
    for px0 in (8, 36):
        cv.box(px0 - 1, 26, px0 + 3, 28, cha[0], orange[4])
        for y in range(15, 27):
            cv.px(px0, y, cha[0])
            cv.px(px0 + 1, y, yellow[4] if px0 == 8 else orange[4])
            cv.px(px0 + 2, y, cha[3])
        # Knurled brass trunnion handwheel & axle solid against pillar (y=15..19)
        axle_x = px0 - 1 if px0 == 8 else px0 + 3
        wx = px0 - 2 if px0 == 8 else px0 + 4
        cv.hline(min(axle_x, wx), max(axle_x, wx), 17, cha[0])
        cv.vline(wx, 15, 19, orange[4] if px0 == 8 else cha[4])
        cv.px(wx, 16, yellow[5])
        cv.px(wx, 18, cha[1])

    # Tilted 3/4 Graduated Brass Gimbal Ring + Giant Convex Sapphire Objective Lens (cx=23.5, cy=16.5)
    cx, cy = 23.5, 16.5
    rx_outer, ry_outer = 13.8, 9.6

    # Thick 3/4 lower rim depth of brass cell (y offset +2px)
    cv.fill_ellipse(
        cx,
        cy + 2.0,
        rx_outer,
        ry_outer,
        lambda _x, _y, nx, ny: cha[0]
        if nx * nx + ny * ny > 0.84
        else (cha[3] if nx < 0 else cha[1]),
    )

    def _lens_cradle_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        r = math.hypot(nx, ny)
        if r > 0.94:
            return cha[0]
        if r >= 0.76:
            # Graduated brass lens cell bezel with vernier degree ticks
            ang = math.atan2(ny, nx)
            tick = abs(((ang + math.pi) / (math.pi / 8.0)) - round((ang + math.pi) / (math.pi / 8.0))) < 0.055
            if tick:
                return cha[1]
            if nx + ny < -0.28:
                return yellow[5]
            if nx + ny < 0.25:
                return orange[4]
            return cha[4] if nx < 0.2 else cha[2]

        # Giant Convex Sapphire-Glass Telescope Objective Lens (r < 0.76)!
        lr = r / 0.76
        lx, ly = nx / 0.76, ny / 0.76

        # Primary top-left curved optical doublet specular reflection arc
        spec_arc = 0.42 <= lr <= 0.68 and -0.88 <= lx <= -0.10 and -0.88 <= ly <= -0.05
        # Secondary bottom-right internal sapphire caustic crescent
        caustic_arc = 0.50 <= lr <= 0.74 and lx > 0.12 and ly > 0.12

        if spec_arc and abs(lr - 0.55) < 0.09:
            return white[6]
        if spec_arc:
            return glass[6]
        if (x == 19 and y == 13) or (x == 20 and y == 12):
            return white[6]
        if caustic_arc:
            return foliage[6] if abs(lr - 0.62) < 0.07 else teal[5]
        if lr > 0.88:
            return glass[1]
        # Smooth convex sapphire-cyan dome gradient
        dome_light = -0.55 * lx - 0.55 * ly + 0.25 * (1.0 - lr * lr)
        if dome_light > 0.42:
            return teal[5]
        if dome_light > 0.14:
            return blue[5]
        if dome_light > -0.15:
            return blue[4]
        if dome_light > -0.42:
            return glass[3]
        return blue[2]

    cv.fill_ellipse(cx, cy, rx_outer, ry_outer, _lens_cradle_shader)

    # 3 Precision Brass Micrometer Caliper / Polishing Arms Engaging Lens Rim
    # 1) Upper-Left Micrometer Arm (from x=11, y=7 -> pad at x=16, y=11)
    cv.box(9, 5, 13, 8, cha[0], orange[4])
    cv.px(10, 6, yellow[5])
    cv.line(12, 7, 16, 11, steel[5])
    cv.line(11, 8, 15, 12, steel[1])
    cv.box(15, 10, 18, 12, cha[0], cwhite[5])  # Soft chamois polishing pad

    # 2) Upper-Right Micrometer Arm (from x=36, y=6 -> pad at x=31, y=11)
    cv.box(34, 5, 38, 8, cha[0], orange[4])
    cv.px(36, 6, yellow[5])
    cv.line(35, 7, 31, 11, steel[5])
    cv.line(36, 8, 32, 12, steel[1])
    cv.box(29, 10, 32, 12, cha[0], cwhite[5])

    # 3) Front-Right Vernier Gauge Arm Rising from Bench (x=30..33, y=22..28 -> x=28, y=22)
    cv.box(30, 24, 33, 28, cha[0], orange[4])
    cv.px(31, 25, yellow[5])
    cv.line(31, 24, 28, 21, steel[5])
    cv.line(32, 24, 29, 22, cha[2])
    cv.box(26, 20, 29, 22, cha[0], yellow[4])

    # Jeweler's Cerium/Rouge Glass Bottle in Foreground Right of Bench (x=35..39, y=25..31)
    red = pal.ramp("red")
    pink = pal.ramp("pink")
    cv.box(35, 27, 39, 31, red[0], red[3])
    cv.px(36, 28, pink[4])
    cv.px(36, 29, red[4])
    cv.hline(36, 38, 26, white[5])
    cv.px(37, 25, yellow[4])


def build_observatory_lens_cradle(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_optical_workbench_and_velvet(cv, pal)
    _draw_sapphire_lens_and_micrometer_arms(cv, pal)
    return cv.to_image()


# ===========================================================================
# 6. si-f18-in-treasure-sky-chest.png (3x2 = 48x32px, type: "furniture")
#    Ornate Winged-Bronze & Celeste-Enamel Skyfarer Guild Vault Chest +
#    stacked gold coin pouch & crystal scroll tube.
# ===========================================================================


def _draw_winged_vault_chest(cv: PixelCanvas, pal: PaletteBank) -> None:
    blue = pal.ramp("blue")
    navy = pal.ramp("navy")
    teal = pal.ramp("teal")
    foliage = pal.ramp("foliage")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    white = pal.ramp("white")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Ground contact shadow spanning vault chest + gold pouch + crystal scroll tube
    cv.contact_shadow_rounded_rect(3, 23, 45, 30, asphalt[0], pave[1])

    # 4 Ornate Bronze Griffin-Claw Feet under Chest Corners (y=24..27)
    for fx in (5, 30):
        cv.box(fx, 24, fx + 3, 27, cha[0], orange[4])
        cv.px(fx + 1, 25, yellow[5])
        cv.px(fx + 2, 26, cha[2])

    #Generous 3/4 Barrel-Vaulted Lid in Celeste Enamel & Gilded Bronze (x=5..33, y=4..14)
    for y in range(4, 15):
        # Curved barrel-vault top profile
        inset = 2 if y == 4 else (1 if y in (5, 6) else 0)
        xl = 5 + inset
        xr = 33 - inset
        for x in range(xl, xr + 1):
            is_strap = x in (xl, xl + 1, 13, 14, 24, 25, xr - 1, xr)
            if x in (xl, xr) or y == 4:
                cv.px(x, y, cha[0])
            elif y == 14:
                # Heavy bronze lid lip meeting chest body
                cv.px(x, y, yellow[4] if x < 22 else orange[4])
            elif is_strap:
                # Raised gilded bronze chest straps with rivets
                if y in (6, 10, 12) and x in (xl + 1, 14, 24, xr - 1):
                    cv.px(x, y, yellow[5])
                elif y < 9:
                    cv.px(x, y, yellow[4] if x < 20 else orange[4])
                else:
                    cv.px(x, y, orange[4] if x < 20 else cha[5])
            else:
                # Cloisonne celeste-enamel coffered vault panels with sky-cloud filigree
                if y <= 7:
                    cv.px(x, y, teal[5] if (x + y) % 5 == 0 else blue[5])
                elif y <= 10:
                    cv.px(x, y, blue[4] if x < 24 else blue[3])
                else:
                    cv.px(x, y, blue[3] if x < 24 else navy[3])

    # Sculpted Bronze Skyfarer Wings Flaring from Upper Shoulders of Chest!
    # Left Wing (x=1..7, y=4..12) & Right Wing (x=31..37, y=4..12)
    wing_rows = [
        (4, 1, 4),
        (5, 1, 5),
        (6, 2, 6),
        (7, 2, 6),
        (8, 3, 6),
        (9, 4, 6),
        (10, 5, 6),
    ]
    for wy, span_out, span_in in wing_rows:
        # Left flared wing
        for dx in range(span_out, span_in + 1):
            lx = dx
            if dx == span_out or wy in (4, 10):
                cv.px(lx, wy, cha[0])
            elif wy <= 6:
                cv.px(lx, wy, yellow[5] if dx <= span_out + 2 else orange[4])
            else:
                cv.px(lx, wy, orange[4] if wy % 2 == 0 else cha[4])
        # Right flared wing (mirrored around x=38)
        for dx in range(span_out, span_in + 1):
            rx = 38 - dx
            if dx == span_out or wy in (4, 10):
                cv.px(rx, wy, cha[0])
            elif wy <= 6:
                cv.px(rx, wy, yellow[4] if dx <= span_out + 2 else orange[4])
            else:
                cv.px(rx, wy, orange[3] if wy % 2 == 0 else cha[3])

    # Front Chest Body in Recessed Celeste Enamel & Bronze Framing (x=5..33, y=15..25)
    for y in range(15, 26):
        for x in range(5, 34):
            is_frame = x in (5, 6, 13, 14, 24, 25, 32, 33) or y in (15, 24, 25)
            if x in (5, 33) or y == 25:
                cv.px(x, y, cha[0])
            elif is_frame:
                if y == 24:
                    cv.px(x, y, cha[3])
                else:
                    cv.px(x, y, orange[4] if x < 20 else cha[5])
            else:
                # Recessed celeste enamel front coffers with diamond filigree glint
                if (x in (9, 28) and y == 19) or (x in (10, 29) and y == 20):
                    cv.px(x, y, teal[4])
                elif y == 16:
                    cv.px(x, y, navy[1])  # Lid overhang cast shadow!
                else:
                    cv.px(x, y, blue[3] if y < 21 else navy[3])

    # Side Bronze Carrying Ring on Left End (x=3..4, y=17..21)
    cv.vline(3, 18, 20, orange[4])
    cv.px(4, 17, cha[0])
    cv.px(4, 21, cha[0])

    # Central Winged-Crest Bronze Escutcheon Lockplate & Glowing Aether Gem (x=15..23, y=12..20)
    cv.box(16, 12, 22, 19, cha[0], orange[4])
    cv.hline(15, 23, 13, yellow[5])
    cv.hline(15, 23, 14, orange[4])
    cv.px(19, 20, cha[0])
    # Faceted glowing cyan aether lock jewel in center (x=18..20, y=14..17)
    cv.box(18, 14, 20, 17, teal[1], teal[5])
    cv.px(19, 15, white[6])
    cv.px(19, 16, foliage[6])


def _draw_gold_pouch_and_crystal_scroll(cv: PixelCanvas, pal: PaletteBank) -> None:
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    red = pal.ramp("red")
    brick = pal.ramp("brick")
    straw = pal.ramp("straw")
    glass = pal.ramp("glass")
    teal = pal.ramp("teal")
    foliage = pal.ramp("foliage")
    white = pal.ramp("white")

    # Bronze-Capped Crystal Scroll Tube Leaning Behind Gold Pouch (x=37..46, y=11..25)
    # Angled cylindrical crystal body from top-right (44, 12) to bottom-left (38, 23)
    for step in range(13):
        cx_s = 44.0 - step * 0.46
        cy_s = 12.0 + step * 0.92
        ix, iy = int(round(cx_s)), int(round(cy_s))
        is_cap = step <= 2 or step >= 10
        for dx in range(-2, 3):
            px_x = ix + dx
            if dx in (-2, 2):
                cv.px(px_x, iy, cha[0] if is_cap else glass[1])
            elif is_cap:
                # Gilded bronze end-caps with finial stud
                cv.px(px_x, iy, yellow[5] if dx == -1 else (orange[4] if dx == 0 else cha[3]))
            else:
                # Transparent crystal cylinder revealing rolled parchment & cyan seal inside!
                if dx == -1:
                    cv.px(px_x, iy, white[6])  # Crisp crystal highlight
                elif dx == 0:
                    cv.px(px_x, iy, teal[5] if step == 6 else straw[5])
                else:
                    cv.px(px_x, iy, glass[5] if step % 2 == 0 else teal[4])
    # Top finial knob on crystal scroll cap
    cv.px(44, 11, yellow[5])
    cv.px(45, 11, cha[0])

    # Plump Crimson-Leather & Gold-Cord Skyfarer Coin Pouch (x=33..41, y=17..27)
    # Ruffled leather pouch crest above drawstring (x=35..39, y=17..19)
    cv.hline(35, 39, 17, red[0])
    cv.hline(35, 39, 18, red[4])
    cv.px(36, 18, brick[5])
    # Gold braided drawstring cinch & tassel (y=19..20)
    cv.hline(35, 39, 19, yellow[5])
    cv.px(40, 20, orange[4])
    cv.px(40, 21, yellow[4])

    # Plump rounded coin pouch belly (cx=37.0, cy=23.2, rx=4.2, ry=3.6)
    def _pouch_shader(_x: int, _y: int, nx: float, ny: float) -> RGBA:
        if nx * nx + ny * ny > 0.78:
            return red[0]
        if nx + ny < -0.28:
            return red[4]
        if nx + ny < 0.25:
            return red[3]
        return red[2]

    cv.fill_ellipse(37.0, 23.2, 4.2, 3.6, _pouch_shader)
    # Small gold wing emblem stitched on pouch front
    cv.px(36, 23, yellow[5])
    cv.px(37, 23, orange[4])
    cv.px(38, 22, yellow[4])

    # Neat Glittering Stacks & Spilled Gold Sky-Sovereign Coins (x=30..43, y=24..29)
    # Tall coin stack at (x=31..34, y=23..28) + short stack at (x=39..42, y=25..29) + loose coins
    coin_stacks = [
        (31, 28, 4),
        (39, 29, 3),
    ]
    for sx, bot_y, count in coin_stacks:
        for i in range(count):
            cy_c = bot_y - i
            cv.px(sx, cy_c, cha[0])
            cv.px(sx + 1, cy_c, yellow[5] if i == count - 1 else orange[4])
            cv.px(sx + 2, cy_c, yellow[4] if i == count - 1 else cha[5])
            cv.px(sx + 3, cy_c, cha[0])
        # Bright 3/4 gold top face of top coin
        top_y = bot_y - count
        cv.hline(sx + 1, sx + 2, top_y, yellow[5])
        cv.px(sx, top_y, orange[4])

    # Loose gleaming gold coins spilled in foreground (x=35..38, y=27..29)
    for lx, ly in ((35, 28), (37, 29), (43, 28)):
        cv.px(lx, ly, yellow[5])
        cv.px(lx + 1, ly, orange[4])
        cv.px(lx + 1, ly + 1 if ly < 29 else ly, cha[1])


def build_treasure_sky_chest(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    _draw_winged_vault_chest(cv, pal)
    _draw_gold_pouch_and_crystal_scroll(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("si-f18-prop-propeller-repair-rig.png", (64, 48), build_propeller_repair_rig),
    ("si-f18-prop-aether-battery-bank.png", (64, 32), build_aether_battery_bank),
    ("si-f18-prop-cloud-tea-gazebo-set.png", (48, 48), build_cloud_tea_gazebo_set),
    ("si-f18-prop-sky-well-pulley.png", (48, 48), build_sky_well_pulley),
    ("si-f18-in-observatory-lens-cradle.png", (48, 48), build_observatory_lens_cradle),
    ("si-f18-in-treasure-sky-chest.png", (48, 32), build_treasure_sky_chest),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f15_sky_garden_hangar_") as tmp:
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
            print(f"F15 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F15 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate F15 Sky-Island Final Sky-Garden & Hangar Props E (6 PNGs)")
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
