#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c15_b07
라이브클럽·콘서트 무대·DJ·공연장 10종 (1-Pass Carbon Medium object-gen-v2)

Strict craft guarantees:
- 100% opaque pixels locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Strictly binary alpha {0, 255} (av=0)
- Zero #000000 pixels (0px)
- Form-Class A / B / C 3/4 orthographic physical-depth compliance
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
BATCH_DIR = ROOT / "tiledata/modern-objects-2000/c15_gym_entertain/c15_b07"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    _PAL_DATA = json.load(f)

RAMPS: dict[str, list[tuple[int, int, int]]] = {
    k: [hex_to_rgb(c) for c in v] for k, v in _PAL_DATA["ramps"].items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    rgb for ramp in RAMPS.values() for rgb in ramp
}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must never be in palette"


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    rgb = RAMPS[ramp][idx]
    assert rgb in ALLOWED_RGB and rgb != (0, 0, 0)
    return (rgb[0], rgb[1], rgb[2], 255)


TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, tiles_w: int, tiles_h: int):
        self.tw = tiles_w
        self.th = tiles_h
        self.w = tiles_w * 16
        self.h = tiles_h * 16
        self.im = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px_access = self.im.load()

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col[3] == 0:
                self.px_access[x, y] = TRANSPARENT
            else:
                rgb = (col[0], col[1], col[2])
                assert rgb in ALLOWED_RGB and rgb != (0, 0, 0), f"Invalid color {rgb}"
                self.px_access[x, y] = (rgb[0], rgb[1], rgb[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def dither(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        c_even: tuple[int, int, int, int],
        c_odd: tuple[int, int, int, int],
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c_even if (x + y) % 2 == 0 else c_odd)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: tuple[int, int, int, int],
    ) -> None:
        ix0 = int(math.floor(cx - rx - 1))
        ix1 = int(math.ceil(cx + rx + 1))
        iy0 = int(math.floor(cy - ry - 1))
        iy1 = int(math.ceil(cy + ry + 1))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, col)

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: tuple[int, int, int, int],
        inner_ratio: float = 0.68,
    ) -> None:
        ix0 = int(math.floor(cx - rx - 1))
        ix1 = int(math.ceil(cx + rx + 1))
        iy0 = int(math.floor(cy - ry - 1))
        iy1 = int(math.ceil(cy + ry + 1))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                d = nx * nx + ny * ny
                if inner_ratio * inner_ratio <= d <= 1.0:
                    self.px(x, y, col)

    def save(self, out_path: Path) -> None:
        # Final pixel sanity check before write
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px_access[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation {(r,g,b)}"
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
        self.im.save(out_path, "PNG")


# ==============================================================================
# 1. mo2k-c15-dj-booth-neon (4x2 = 64x32, Class B)
#    Pulsing dark club DJ booth counter glowing magenta/cyan LED bars topped
#    with dual vinyl turntables, mixer, and laptop
# ==============================================================================
def build_dj_booth_neon() -> Canvas:
    cv = Canvas(4, 2)  # 64 x 32

    # Ground contact shadow (bottom-right offset, opaque dark slate)
    cv.rect(4, 29, 61, 30, C("kuro", 0))
    cv.rect(6, 30, 62, 31, C("asphalt", 0))

    # Main rectangular booth silhouette (x=3..59, strictly vertical sides!)
    # 3/4 deep horizontal tabletop deck: y=6..14 (9px deep!)
    cv.rect(3, 6, 59, 14, C("kuro", 2))
    cv.hline(3, 59, 6, C("kuro", 0))  # rear edge outline
    cv.hline(4, 58, 7, C("kuro", 3))  # top rear rim sheen (visible 2px rear deck strip!)
    cv.rect(4, 8, 58, 13, C("asphalt", 1))
    # Subtle brushed gradient on deck front margin
    cv.hline(4, 58, 14, C("kuro", 3))

    # Front lip (1px) + eave shadow (1px)
    cv.hline(3, 59, 15, C("steel", 3))
    cv.hline(4, 30, 15, C("glass", 5))   # cyan edge glow left
    cv.hline(32, 58, 15, C("pink", 4))   # magenta edge glow right
    cv.hline(3, 59, 16, C("kuro", 0))

    # Front vertical facade (y=17..29, strictly vertical edges x=3 and x=59)
    cv.rect(3, 17, 59, 29, C("kuro", 1))
    cv.vline(3, 6, 29, C("kuro", 0))
    cv.vline(59, 6, 29, C("kuro", 0))
    cv.vline(4, 17, 28, C("kuro", 3))   # left steel pillar highlight
    cv.vline(58, 17, 28, C("kuro", 2))  # right steel pillar
    cv.hline(3, 59, 29, C("kuro", 0))   # bottom kickplate outline
    cv.hline(4, 58, 28, C("asphalt", 1))

    # Recessed dark club front panels with pulsing neon LED bars & EQ columns
    # Left wing recess (x=6..21, y=18..27) - Electric Cyan bars
    cv.rect(6, 18, 21, 27, C("kuro", 0))
    cv.rect(7, 19, 20, 26, C("glass", 1))
    cv.hline(8, 19, 20, C("glass", 5))
    cv.hline(9, 18, 20, C("glass", 6))
    cv.hline(8, 19, 23, C("teal", 4))
    cv.hline(10, 17, 23, C("teal", 5))
    cv.hline(8, 19, 25, C("glass", 4))

    # Center emblem & pulsing neon equalizer bay (x=23..39, y=18..27)
    cv.rect(23, 18, 39, 27, C("kuro", 0))
    cv.rect(24, 19, 38, 26, C("navy", 0))
    eq_heights = [3, 5, 6, 4, 7, 6, 3, 5, 7, 4, 6, 3]
    for i, eh in enumerate(eq_heights):
        ex = 25 + i
        for dy in range(eh):
            ey = 26 - dy
            if dy >= 5:
                col = C("pink", 5)
            elif dy >= 3:
                col = C("pink", 3)
            elif i % 2 == 0:
                col = C("glass", 5)
            else:
                col = C("teal", 4)
            cv.px(ex, ey, col)
    # Center pillar dividers
    cv.vline(22, 17, 28, C("steel", 2))
    cv.vline(40, 17, 28, C("steel", 2))

    # Right wing recess (x=41..56, y=18..27) - Neon Magenta bars
    cv.rect(41, 18, 56, 27, C("kuro", 0))
    cv.rect(42, 19, 55, 26, C("pink", 0))
    cv.hline(43, 54, 20, C("pink", 4))
    cv.hline(44, 53, 20, C("pink", 5))
    cv.hline(43, 54, 23, C("pink", 3))
    cv.hline(45, 52, 23, C("pink", 5))
    cv.hline(43, 54, 25, C("pink", 2))

    # --- Top Deck Gear ---
    # 1) Left Vinyl Turntable Deck (x=8..22, y=8..14)
    cv.rect(8, 8, 22, 14, C("kuro", 1))
    cv.frame(8, 8, 22, 14, C("steel", 2))
    # Vinyl platter (3/4 ellipse)
    cv.ellipse(14.0, 11.0, 4.6, 2.7, C("steel", 4))
    cv.ellipse(14.0, 11.0, 3.8, 2.2, C("kuro", 0))
    # Vinyl diagonal sheen + cyan record label
    cv.px(12, 10, C("kuro", 3))
    cv.px(16, 12, C("kuro", 3))
    cv.rect(13, 10, 15, 11, C("glass", 5))
    cv.px(14, 11, C("white", 6))
    # Tonearm & pitch slider
    cv.vline(19, 9, 12, C("steel", 5))
    cv.px(18, 12, C("steel", 6))
    cv.vline(21, 9, 13, C("kuro", 0))
    cv.px(21, 11, C("glass", 5))
    cv.px(9, 13, C("red", 4))  # strobe dot

    # 2) Center 4-Ch Club DJ Mixer (x=24..38, y=8..14)
    cv.rect(24, 8, 38, 14, C("kuro", 0))
    cv.rect(25, 8, 37, 13, C("kuro", 2))
    # EQ knob columns
    for kx in (26, 28, 34, 36):
        cv.px(kx, 9, C("steel", 4))
        cv.px(kx, 10, C("steel", 3))
        # Channel fader
        cv.vline(kx, 11, 13, C("kuro", 0))
        cv.px(kx, 12 if kx in (26, 34) else 11, C("white", 5))
    # Center glowing VU meters (green -> yellow -> red)
    for vx in (30, 32):
        cv.px(vx, 12, C("green", 4))
        cv.px(vx, 11, C("green", 5))
        cv.px(vx, 10, C("yellow", 4))
        cv.px(vx, 9, C("red", 3))
    # Crossfader track at front
    cv.hline(28, 34, 13, C("kuro", 0))
    cv.px(31, 13, C("pink", 5))

    # 3) Right Vinyl Turntable Deck (x=40..54, y=8..14)
    cv.rect(40, 8, 54, 14, C("kuro", 1))
    cv.frame(40, 8, 54, 14, C("steel", 2))
    cv.ellipse(46.0, 11.0, 4.6, 2.7, C("steel", 4))
    cv.ellipse(46.0, 11.0, 3.8, 2.2, C("kuro", 0))
    cv.px(44, 10, C("kuro", 3))
    cv.px(48, 12, C("kuro", 3))
    cv.rect(45, 10, 47, 11, C("pink", 4))
    cv.px(46, 11, C("white", 6))
    cv.vline(51, 9, 12, C("steel", 5))
    cv.px(50, 12, C("steel", 6))
    cv.vline(53, 9, 13, C("kuro", 0))
    cv.px(53, 10, C("pink", 5))
    cv.px(41, 13, C("glass", 5))

    # 4) DJ Headphones resting on left corner (x=4..7, y=9..13)
    cv.hline(5, 7, 9, C("kuro", 0))
    cv.px(4, 10, C("steel", 4))
    cv.rect(4, 11, 5, 12, C("pink", 3))
    cv.rect(6, 11, 7, 12, C("kuro", 0))

    # 5) Elevated Slim DJ Laptop on stand at rear-right (Class B slim 1px bezel! x=35..48, y=2..8)
    # Stand legs
    cv.vline(37, 7, 8, C("steel", 3))
    cv.vline(46, 7, 8, C("steel", 3))
    # Slim OLED laptop screen (1px top bezel, NO thick CRT block!)
    cv.rect(35, 2, 48, 7, C("kuro", 0))
    cv.hline(35, 48, 2, C("steel", 4))  # crisp 1px slim aluminum top edge
    cv.rect(36, 3, 47, 6, C("navy", 0))
    # Serato/Rekordbox dual glowing cyan & magenta waveforms
    cv.hline(37, 46, 4, C("glass", 5))
    cv.px(39, 3, C("glass", 6))
    cv.px(42, 4, C("white", 6))
    cv.hline(37, 46, 5, C("pink", 4))
    cv.px(40, 6, C("pink", 5))
    cv.px(44, 5, C("yellow", 4))

    return cv


# ==============================================================================
# 2. mo2k-c15-line-array-spk (2x3 = 32x48, Class A)
#    Towering matte-black live-concert dual subwoofer and PA speaker stack
#    with circular cone grilles and yellow badge
# ==============================================================================
def build_line_array_spk() -> Canvas:
    cv = Canvas(2, 3)  # 32 x 48

    # Ground contact shadow (bottom-right)
    cv.rect(5, 45, 28, 46, C("kuro", 0))
    cv.rect(7, 46, 29, 47, C("asphalt", 0))

    # Strictly rectangular vertical silhouette x=4..26, y=3..45
    # Class A Top Horizontal Roof Surface: y=3..9 (7px deep!)
    cv.rect(4, 3, 26, 9, C("kuro", 2))
    cv.hline(4, 26, 3, C("kuro", 0))
    cv.vline(4, 3, 45, C("kuro", 0))
    cv.vline(26, 3, 45, C("kuro", 0))
    cv.rect(5, 4, 25, 8, C("kuro", 3))
    # Recessed steel fly-rigging tracks & corner stacking bumpers on top face
    cv.rect(5, 4, 7, 5, C("steel", 2))
    cv.rect(23, 4, 25, 5, C("steel", 2))
    cv.rect(5, 8, 7, 9, C("steel", 3))
    cv.rect(23, 8, 25, 9, C("steel", 3))
    cv.vline(9, 4, 8, C("kuro", 1))
    cv.vline(21, 4, 8, C("kuro", 1))
    cv.rect(12, 5, 18, 7, C("kuro", 2))

    # 1px crisp top-front edge (y=10) + 1px eave shadow (y=11)
    cv.hline(4, 26, 10, C("steel", 3))
    cv.hline(5, 18, 10, C("steel", 4))
    cv.hline(4, 26, 11, C("kuro", 0))

    # --- Upper Dual-Driver / Horn PA Cabinet (y=12..26) ---
    cv.rect(5, 12, 25, 26, C("kuro", 1))
    cv.vline(5, 12, 26, C("kuro", 3))   # left cabinet bevel highlight
    cv.vline(25, 12, 26, C("kuro", 1))  # right cabinet bevel
    # Recessed perforated steel grille (x=7..23, y=13..25)
    cv.dither(7, 13, 23, 25, C("kuro", 0), C("asphalt", 1))

    # Sculpted waveguide high-frequency horn flare at upper grille (y=13..16)
    cv.rect(9, 14, 21, 16, C("kuro", 1))
    cv.hline(10, 20, 14, C("steel", 2))
    cv.rect(13, 15, 17, 16, C("kuro", 0))
    cv.px(15, 15, C("steel", 4))  # throat gleam

    # Twin 10-inch mid-bass speaker cones side-by-side (y=18..24)
    for cx in (11, 19):
        cv.ellipse(cx, 21, 3.3, 3.3, C("kuro", 2))
        cv.ellipse_ring(cx, 21, 3.3, 3.3, C("steel", 2), 0.72)
        cv.ellipse(cx, 21, 1.5, 1.5, C("kuro", 0))
        cv.px(cx, 20, C("steel", 3))  # dustcap highlight

    # Iconic yellow/orange Tour Audio badge centered at y=17
    cv.rect(14, 17, 16, 18, C("yellow", 4))
    cv.px(14, 17, C("yellow", 5))

    # --- Stack Interlock Seam & Heavy Side Rigging Clamps (y=26..28) ---
    cv.hline(4, 26, 26, C("kuro", 0))
    cv.hline(5, 25, 27, C("steel", 2))
    cv.rect(4, 26, 6, 28, C("steel", 3))
    cv.rect(24, 26, 26, 28, C("steel", 2))
    cv.hline(4, 26, 28, C("kuro", 0))

    # --- Lower Massive 18-inch Concert Subwoofer Cabinet (y=29..45) ---
    cv.rect(5, 29, 25, 44, C("kuro", 1))
    cv.vline(5, 29, 44, C("kuro", 3))
    # Recessed side pocket handles
    cv.rect(5, 34, 6, 38, C("kuro", 0))
    cv.rect(24, 34, 25, 38, C("kuro", 0))

    # Heavy subwoofer grille (x=7..23, y=30..43)
    cv.dither(7, 30, 23, 43, C("kuro", 0), C("asphalt", 1))
    # Corner bass-reflex ports (dark triangles/slots)
    for px0, py0 in ((7, 30), (22, 30), (7, 42), (22, 42)):
        cv.rect(px0, py0, px0 + 1, py0 + 1, C("kuro", 0))

    # Massive 18" subwoofer cone centered at (15, 36.5)
    cv.ellipse(15.0, 36.5, 5.8, 5.8, C("kuro", 2))
    cv.ellipse_ring(15.0, 36.5, 5.8, 5.8, C("steel", 2), 0.78)
    cv.ellipse(15.0, 36.5, 4.0, 4.0, C("kuro", 1))
    # Upper-left cone lighting sheen
    cv.px(12, 34, C("kuro", 3))
    cv.px(13, 33, C("kuro", 3))
    cv.px(11, 35, C("kuro", 3))
    # Convex center dust cap
    cv.ellipse(15.0, 36.5, 2.1, 2.1, C("kuro", 0))
    cv.px(14, 36, C("steel", 3))
    cv.px(15, 35, C("steel", 4))

    # Yellow sub badge at bottom-center of grille
    cv.rect(14, 42, 16, 43, C("yellow", 4))
    cv.px(14, 42, C("orange", 4))

    # Bottom steel skid & rubber feet
    cv.hline(4, 26, 45, C("kuro", 0))
    cv.rect(5, 44, 8, 45, C("steel", 1))
    cv.rect(22, 44, 25, 45, C("steel", 1))

    return cv


# ==============================================================================
# 3. mo2k-c15-stage-truss-lt (4x3 = 64x48, Class C)
#    Brushed-aluminum concert stage lighting truss arch rigged with glowing
#    cyan, magenta, and amber moving-head par spotlights
# ==============================================================================
def build_stage_truss_lt() -> Canvas:
    cv = Canvas(4, 3)  # 64 x 48

    # Baseplate ground shadows (left & right towers + subtle overhead drop points)
    cv.rect(3, 44, 16, 46, C("kuro", 0))
    cv.rect(49, 44, 62, 46, C("kuro", 0))

    # Heavy 3/4 Steel Outrigger Baseplates (3px top + 1px front lip, Form-Class C)
    for bx0 in (2, 48):
        bx1 = bx0 + 12
        cv.rect(bx0, 41, bx1, 43, C("kuro", 2))
        cv.hline(bx0, bx1, 41, C("kuro", 0))
        cv.hline(bx0 + 1, bx1 - 1, 42, C("steel", 2))
        cv.hline(bx0, bx1, 44, C("steel", 3))
        cv.hline(bx0, bx1, 45, C("kuro", 0))
        cv.vline(bx0, 41, 45, C("kuro", 0))
        cv.vline(bx1, 41, 45, C("kuro", 0))
        # Yellow/black safety corner stripes on baseplate front
        cv.px(bx0 + 1, 44, C("yellow", 4))
        cv.px(bx0 + 3, 44, C("yellow", 4))
        cv.px(bx1 - 1, 44, C("yellow", 4))
        cv.px(bx1 - 3, 44, C("yellow", 4))

    # --- Vertical Brushed-Aluminum Box Truss Columns (Class C open lattice) ---
    # Left column x=5..11, Right column x=51..57, y=10..42
    for tx in (5, 51):
        # Rear darker depth chord (offset +1px up/inward for 3/4 depth)
        cv.vline(tx + 2, 10, 41, C("steel", 2))
        cv.vline(tx + 5, 10, 41, C("steel", 2))

        # Zig-zag diagonal aluminum bracing with open transparent gaps!
        y = 11
        flip = False
        while y < 40:
            if not flip:
                cv.line(tx + 1, y, tx + 5, y + 4, C("steel", 4))
            else:
                cv.line(tx + 5, y, tx + 1, y + 4, C("steel", 3))
            cv.hline(tx + 1, tx + 5, y, C("steel", 3))
            flip = not flip
            y += 4

        # Front left & right main vertical cylindrical aluminum tubes (2px wide)
        cv.vline(tx, 10, 42, C("steel", 1))
        cv.vline(tx + 1, 10, 42, C("steel", 5))
        cv.vline(tx + 6, 10, 42, C("steel", 4))
        cv.vline(tx + 7, 10, 42, C("steel", 0))

    # Black DMX power cable neatly wrapped down right truss tower + floor coil
    for cy in range(13, 41, 5):
        cv.px(58, cy, C("kuro", 0))
        cv.px(58, cy + 1, C("kuro", 1))
    cv.ellipse_ring(46, 44, 2.5, 1.4, C("kuro", 1), 0.45)

    # --- Overhead Horizontal Aluminum Box Truss Span (x=4..59, y=3..10) ---
    # Rear upper chord (3/4 depth receding chord, slightly darker)
    cv.hline(5, 58, 3, C("steel", 0))
    cv.hline(5, 58, 4, C("steel", 3))
    # Rear-to-front top cross rungs (giving unmistakable 3/4 box-truss top depth!)
    for rx in range(6, 58, 6):
        cv.vline(rx, 4, 8, C("steel", 3))
        cv.line(rx, 4, min(57, rx + 5), 8, C("steel", 4))

    # Front diagonal web lacing (y=5..8)
    x = 6
    flip = False
    while x < 54:
        if not flip:
            cv.line(x, 5, x + 5, 8, C("steel", 5))
        else:
            cv.line(x, 8, x + 5, 5, C("steel", 4))
        flip = not flip
        x += 5

    # Bright front main horizontal aluminum tube (y=8..10)
    cv.hline(4, 59, 8, C("steel", 6))
    cv.hline(4, 59, 9, C("steel", 4))
    cv.hline(4, 59, 10, C("steel", 0))

    # Corner billet junction cubes (x=4..12 and x=51..59, y=3..10)
    for jx in (4, 51):
        cv.frame(jx, 3, jx + 8, 10, C("steel", 0))
        cv.rect(jx + 1, 4, jx + 7, 6, C("steel", 5))  # 3/4 top face of corner block
        cv.hline(jx + 1, jx + 7, 7, C("steel", 6))
        cv.rect(jx + 1, 8, jx + 7, 9, C("steel", 4))
        cv.px(jx + 2, 5, C("steel", 2))
        cv.px(jx + 6, 5, C("steel", 2))

    # --- Rigged Moving-Head & PAR Concert Spotlights ---
    # Helper to draw a moving-head spotlight rigged under the truss
    lights = [
        (17, "cyan"),     # Left moving-head: electric cyan
        (27, "magenta"),  # Center-left moving-head: neon magenta
        (36, "amber"),    # Center-right concert blinder/PAR: blazing amber-gold
        (46, "cyan2"),    # Right moving-head: cool electric blue-cyan
    ]
    for lx, mode in lights:
        # Steel C-clamp + base box attached to truss chord (y=10..12)
        cv.rect(lx - 2, 10, lx + 2, 12, C("kuro", 1))
        cv.hline(lx - 2, lx + 2, 11, C("kuro", 3))
        cv.px(lx - 1, 11, C("green", 4))  # tiny DMX status LED
        # U-yoke arms (y=13..18)
        cv.vline(lx - 3, 13, 18, C("kuro", 0))
        cv.vline(lx - 2, 13, 18, C("kuro", 2))
        cv.vline(lx + 2, 13, 18, C("kuro", 2))
        cv.vline(lx + 3, 13, 18, C("kuro", 0))
        # Spotlight head barrel (x=lx-2..lx+2, y=14..20)
        cv.rect(lx - 2, 14, lx + 2, 20, C("kuro", 1))
        cv.hline(lx - 2, lx + 2, 14, C("kuro", 3))
        cv.frame(lx - 2, 15, lx + 2, 20, C("kuro", 0))

        # Glowing front lens + subtle barn-door/rim flare!
        if mode == "cyan":
            cv.rect(lx - 2, 17, lx + 2, 20, C("glass", 4))
            cv.rect(lx - 1, 17, lx + 1, 20, C("glass", 5))
            cv.rect(lx - 1, 18, lx, 19, C("glass", 6))
            cv.px(lx, 18, C("white", 6))
            cv.hline(lx - 1, lx + 1, 21, C("glass", 4))
        elif mode == "magenta":
            cv.rect(lx - 2, 17, lx + 2, 20, C("pink", 2))
            cv.rect(lx - 1, 17, lx + 1, 20, C("pink", 4))
            cv.rect(lx - 1, 18, lx, 19, C("pink", 5))
            cv.px(lx, 18, C("white", 6))
            cv.hline(lx - 1, lx + 1, 21, C("pink", 3))
        elif mode == "amber":
            # Twin-cell warm concert crowd blinder / amber wash
            cv.rect(lx - 3, 16, lx + 3, 20, C("kuro", 0))
            cv.rect(lx - 2, 17, lx - 1, 19, C("orange", 4))
            cv.px(lx - 2, 18, C("yellow", 5))
            cv.rect(lx + 1, 17, lx + 2, 19, C("orange", 4))
            cv.px(lx + 1, 18, C("yellow", 5))
            cv.hline(lx - 2, lx + 2, 21, C("orange", 3))
        else:
            cv.rect(lx - 2, 17, lx + 2, 20, C("blue", 3))
            cv.rect(lx - 1, 17, lx + 1, 20, C("blue", 5))
            cv.rect(lx - 1, 18, lx, 19, C("glass", 6))
            cv.px(lx, 18, C("white", 6))
            cv.hline(lx - 1, lx + 1, 21, C("blue", 4))

    # Side tower accent PAR cans clamped inward at y=24..28
    # Left side tower magenta wash
    cv.rect(12, 25, 15, 28, C("kuro", 1))
    cv.frame(12, 25, 15, 28, C("kuro", 0))
    cv.rect(14, 26, 15, 27, C("pink", 4))
    cv.px(15, 26, C("pink", 5))
    # Right side tower amber wash
    cv.rect(48, 25, 51, 28, C("kuro", 1))
    cv.frame(48, 25, 51, 28, C("kuro", 0))
    cv.rect(48, 26, 49, 27, C("yellow", 4))
    cv.px(48, 26, C("yellow", 5))

    return cv


# ==============================================================================
# 4. mo2k-c15-guitar-amp-stack (2x3 = 32x48, Class A)
#    Iconic rock-club black-and-gold Marshall-style full guitar amp cabinet
#    stack beside a leaning crimson electric guitar
# ==============================================================================
def build_guitar_amp_stack() -> Canvas:
    cv = Canvas(2, 3)  # 32 x 48

    # Ground contact shadow
    cv.rect(3, 45, 29, 46, C("kuro", 0))
    cv.rect(18, 46, 30, 47, C("asphalt", 0))

    # --- 1) Amp Head (x=3..22, y=4..16, Class A 6px horizontal top!) ---
    cv.rect(3, 4, 22, 9, C("kuro", 2))
    cv.hline(3, 22, 4, C("kuro", 0))
    cv.vline(3, 4, 16, C("kuro", 0))
    cv.vline(22, 4, 16, C("kuro", 0))
    cv.rect(4, 5, 21, 8, C("kuro", 3))
    # Top carry strap handle with silver end-caps
    cv.rect(8, 6, 17, 7, C("kuro", 0))
    cv.px(8, 6, C("steel", 4))
    cv.px(17, 6, C("steel", 4))
    cv.hline(10, 15, 6, C("kuro", 2))
    # 1px top-front edge + 1px shadow
    cv.hline(3, 22, 10, C("kuro", 4))
    cv.hline(3, 22, 11, C("kuro", 0))
    # Amp Head Front: black cloth upper strip + iconic brushed-gold control faceplate
    cv.rect(4, 12, 21, 13, C("kuro", 1))
    # Tiny white cursive script logo on head mesh
    cv.hline(10, 15, 12, C("white", 5))
    cv.px(11, 12, C("white", 6))
    # Brushed Gold Control Panel (y=14..15)
    cv.rect(4, 14, 21, 15, C("yellow", 3))
    cv.hline(4, 21, 14, C("yellow", 4))
    cv.px(5, 14, C("red", 4))  # glowing red power toggle switch!
    for kx in (7, 9, 11, 13, 15, 17, 19):
        cv.px(kx, 14, C("kuro", 0))
        cv.px(kx, 15, C("yellow", 5))
    cv.hline(3, 22, 16, C("kuro", 0))

    # --- 2) Upper 4x12 Speaker Cabinet (x=2..23, y=17..30) ---
    # --- 3) Lower 4x12 Speaker Cabinet (x=2..23, y=31..45) ---
    for cy0, cy1 in ((17, 30), (31, 45)):
        cv.rect(2, cy0, 23, cy1, C("kuro", 1))
        cv.frame(2, cy0, 23, cy1, C("kuro", 0))
        cv.vline(3, cy0 + 1, cy1 - 1, C("kuro", 3))  # left tolex edge highlight
        # Protective black/riveted corner caps
        for cx_cap in (3, 22):
            cv.px(cx_cap, cy0 + 1, C("steel", 3))
            cv.px(cx_cap, cy1 - 1, C("steel", 2))
        # Crisp cream/white Marshall piping border around grille cloth
        cv.frame(4, cy0 + 1, 21, cy1 - 1, C("cream", 4))
        # Woven salt-and-pepper dark grille cloth interior
        cv.dither(5, cy0 + 2, 20, cy1 - 2, C("asphalt", 1), C("kuro", 1))
        # 4 subtle 12-inch speaker cone silhouettes behind cloth
        cone_ys = (cy0 + 4, cy1 - 4)
        for sp_y in cone_ys:
            for sp_x in (8, 17):
                cv.ellipse(sp_x, sp_y, 2.5, 2.0, C("kuro", 0))
                cv.px(sp_x, sp_y, C("asphalt", 2))
        # Iconic white script logo crest centered on grille
        mid_y = (cy0 + cy1) // 2
        cv.hline(9, 16, mid_y, C("white", 5))
        cv.px(10, mid_y, C("white", 6))
        cv.px(13, mid_y, C("white", 6))
        cv.px(15, mid_y - 1, C("white", 4))

    # Coiled black guitar cable from amp jack to guitar
    cv.hline(17, 21, 45, C("kuro", 1))
    cv.px(20, 15, C("steel", 4))  # input plug

    # --- 4) Leaning Crimson Electric Guitar on Right (x=18..29, y=13..45) ---
    # Headstock (x=21..24, y=13..17)
    cv.rect(22, 13, 24, 17, C("red", 2))
    cv.vline(21, 14, 17, C("kuro", 0))
    cv.px(23, 13, C("red", 4))
    # Chrome tuning pegs along left edge of headstock
    cv.px(21, 13, C("steel", 5))
    cv.px(21, 15, C("steel", 5))
    cv.px(21, 17, C("steel", 5))
    cv.hline(22, 23, 18, C("cream", 6))  # bone nut

    # Maple/Rosewood Fretboard Neck leaning slightly right (y=19..30)
    for ny in range(19, 31):
        nx = 22 + (ny - 19) // 5  # gentle lean from x=22 to x=24
        cv.px(nx - 1, ny, C("wood", 1))
        cv.px(nx, ny, C("cedar", 4))
        cv.px(nx + 1, ny, C("cedar", 5) if ny % 2 == 0 else C("wood", 3))
        cv.px(nx + 2, ny, C("kuro", 0))

    # Contoured Glossy Crimson Double-Cutaway Strat/Rock Body (x=19..29, y=29..44)
    # Left horn (higher cutaway horn)
    cv.rect(20, 29, 22, 33, C("red", 3))
    cv.px(19, 30, C("red", 0))
    cv.px(20, 28, C("red", 0))
    cv.px(21, 29, C("red", 5))  # glossy horn highlight
    # Right horn (lower cutaway horn)
    cv.rect(26, 31, 28, 34, C("red", 2))
    cv.px(28, 31, C("red", 0))
    # Main waist & lower bout
    cv.rect(20, 33, 28, 43, C("red", 2))
    cv.rect(19, 36, 29, 42, C("red", 2))
    cv.hline(20, 28, 44, C("red", 0))
    cv.vline(18, 37, 42, C("red", 0))
    cv.vline(29, 36, 42, C("red", 0))
    # Upper-left crimson gloss & specular highlight
    cv.rect(20, 35, 23, 41, C("red", 3))
    cv.vline(20, 36, 40, C("red", 4))
    cv.px(20, 37, C("red", 5))
    cv.px(21, 36, C("white", 6))
    # Lower-right deep crimson shade
    cv.vline(28, 37, 43, C("red", 1))
    cv.hline(21, 27, 43, C("red", 1))

    # Crisp Cream/White Pickguard + Silver Humbucker Pickups + Chrome Bridge
    cv.rect(22, 33, 26, 40, C("cream", 5))
    cv.px(26, 39, C("cream", 6))
    # Pickups
    cv.hline(23, 25, 34, C("steel", 3))
    cv.hline(23, 25, 36, C("steel", 3))
    # Chrome tremolo bridge & volume knobs
    cv.rect(23, 39, 25, 40, C("steel", 5))
    cv.px(26, 41, C("white", 6))
    cv.px(27, 40, C("yellow", 4))

    # Black A-frame mini floor stand prongs supporting guitar bottom
    cv.rect(20, 44, 21, 46, C("kuro", 1))
    cv.rect(27, 44, 28, 46, C("kuro", 1))
    cv.px(20, 46, C("steel", 3))
    cv.px(28, 46, C("steel", 3))

    return cv


# ==============================================================================
# 5. mo2k-c15-stage-synth-key (3x2 = 48x32, Class C)
#    Double-tier X-frame live stage stand supporting a red Nord-style stage
#    piano and dark analog synthesizer with glowing LEDs
# ==============================================================================
def build_stage_synth_key() -> Canvas:
    cv = Canvas(3, 2)  # 48 x 32

    # Ground contact shadow under X-frame feet & sustain pedal
    cv.hline(8, 40, 29, C("kuro", 0))
    cv.hline(10, 41, 30, C("asphalt", 0))

    # --- Form-Class C Double-Braced Steel X-Frame Stand (y=19..29) ---
    # Rear depth X-bars (1px higher, darker steel/kuro for 3/4 separation)
    cv.line(14, 19, 34, 28, C("kuro", 1))
    cv.line(34, 19, 14, 28, C("kuro", 1))
    cv.hline(11, 17, 28, C("kuro", 2))
    cv.hline(31, 37, 28, C("kuro", 2))

    # Front main X-bars (tubular dark steel with upper-edge highlight + circular center hub)
    cv.line(12, 20, 35, 29, C("kuro", 0))
    cv.line(13, 20, 36, 29, C("steel", 4))
    cv.line(35, 20, 12, 29, C("kuro", 0))
    cv.line(34, 20, 11, 29, C("steel", 4))
    # Center circular locking clutch disc
    cv.rect(22, 23, 25, 25, C("kuro", 0))
    cv.rect(23, 24, 24, 25, C("steel", 5))
    # Horizontal rubber-capped front floor stabilizer bars
    cv.rect(9, 28, 16, 29, C("kuro", 1))
    cv.hline(10, 15, 28, C("steel", 3))
    cv.rect(9, 28, 10, 29, C("kuro", 0))
    cv.rect(31, 28, 38, 29, C("kuro", 1))
    cv.hline(32, 37, 28, C("steel", 3))
    cv.rect(37, 28, 38, 29, C("kuro", 0))

    # Chrome Sustain Damper Pedal on stage floor (x=23..26, y=28..30) + patch cord
    cv.rect(23, 28, 26, 29, C("kuro", 1))
    cv.hline(24, 25, 29, C("steel", 5))
    cv.px(24, 30, C("steel", 6))
    cv.vline(22, 20, 28, C("kuro", 0))  # cable hanging down from keyboard

    # Upper tier support arms behind keyboards (x=11, x=36, y=9..13)
    cv.vline(11, 10, 13, C("kuro", 0))
    cv.vline(12, 10, 13, C("steel", 3))
    cv.vline(35, 10, 13, C("steel", 3))
    cv.vline(36, 10, 13, C("kuro", 0))

    # --- Tier 2 (Upper): Dark Analog Poly-Synthesizer (x=7..40, y=3..10) ---
    cv.rect(7, 3, 40, 10, C("kuro", 0))
    # Warm mahogany/walnut wooden end-cheeks
    cv.rect(8, 3, 9, 10, C("wood", 3))
    cv.px(8, 4, C("wood", 5))
    cv.rect(38, 3, 39, 10, C("wood", 2))
    # 3/4 angled dark synth control surface (y=4..7)
    cv.rect(10, 4, 37, 7, C("kuro", 2))
    cv.hline(10, 37, 4, C("kuro", 3))
    # Pitch/mod wheels on left
    cv.vline(11, 6, 8, C("steel", 3))
    # Glowing cyan OLED patch screen (x=19..24, y=5..6)
    cv.rect(19, 5, 24, 6, C("glass", 5))
    cv.px(20, 5, C("white", 6))
    # Analog filter knobs + colorful step-sequencer LEDs!
    for kx in (13, 15, 17, 26, 28, 30, 32, 34, 36):
        cv.px(kx, 5, C("steel", 4))
    led_cols = [C("red", 4), C("orange", 4), C("yellow", 4), C("green", 4), C("glass", 5), C("pink", 4)]
    for i, lc in enumerate(led_cols):
        cv.px(26 + i * 2, 6, lc)
    # 37-key synth keyboard bed (x=13..36, y=8..9)
    for kx in range(13, 37):
        cv.px(kx, 8, C("white", 5) if kx % 2 == 0 else C("white", 6))
        cv.px(kx, 9, C("white", 6) if kx % 2 == 0 else C("white", 4))
    for kx in range(14, 36):
        if (kx - 14) % 7 in (0, 1, 3, 4, 5):
            cv.px(kx, 8, C("kuro", 0))
    # 1px front chassis lip
    cv.hline(8, 39, 10, C("kuro", 1))

    # --- Tier 1 (Lower Main): Iconic Crimson Nord Stage 88 Piano (x=3..44, y=12..20) ---
    cv.rect(3, 12, 44, 20, C("red", 0))
    # Glossy crimson wooden end-cheeks
    cv.rect(4, 12, 5, 19, C("red", 3))
    cv.px(4, 13, C("red", 4))
    cv.rect(42, 12, 43, 19, C("red", 2))
    # 3/4 horizontal crimson top panel (y=13..15, 3px top + 3px keybed + 1px front lip)
    cv.rect(6, 13, 41, 15, C("red", 2))
    cv.hline(6, 41, 13, C("red", 4))  # bright top-rear bevel highlight
    # Organ drawbars (left), glowing amber/cyan central OLED screens, silver rotary knobs (right)
    for dx in (9, 10, 11, 12):
        cv.px(dx, 14, C("white", 6) if dx % 2 == 0 else C("steel", 4))
    cv.rect(16, 14, 19, 15, C("kuro", 0))
    cv.rect(17, 14, 18, 14, C("orange", 4))  # Nord orange OLED
    cv.rect(22, 14, 26, 15, C("kuro", 0))
    cv.hline(23, 25, 14, C("glass", 5))      # synth section cyan OLED
    for kx in (29, 31, 33, 35, 38, 40):
        cv.px(kx, 14, C("steel", 5))
    cv.px(28, 15, C("green", 4))
    cv.hline(37, 40, 15, C("white", 6))      # crisp white "NORD" logo stripe

    # Full 88-key weighted piano keyboard (x=7..40, y=16..18)
    cv.vline(6, 16, 18, C("kuro", 1))  # pitch stick cavity
    for kx in range(7, 41):
        cv.px(kx, 16, C("white", 6))
        cv.px(kx, 17, C("white", 6) if kx % 2 == 0 else C("white", 4))
        cv.px(kx, 18, C("white", 5) if kx % 2 == 0 else C("white", 3))
    # Realistic 2-3 black sharp key grouping across octaves
    for kx in range(8, 40):
        if (kx - 8) % 7 in (0, 1, 3, 4, 5):
            cv.vline(kx, 16, 17, C("kuro", 0))

    # Crisp 1px crimson front rail (y=19) + dark underside shadow (y=20)
    cv.hline(4, 43, 19, C("red", 3))
    cv.hline(5, 25, 19, C("red", 4))
    cv.hline(3, 44, 20, C("kuro", 0))

    return cv


# ==============================================================================
# 6. mo2k-c15-stage-monitor-w (3x2 = 48x32, Class C)
#    Front-of-stage wedge floor monitor speaker paired with a classic chrome
#    vocal boom microphone stand and coiled cable
# ==============================================================================
def build_stage_monitor_w() -> Canvas:
    cv = Canvas(3, 2)  # 48 x 32

    # Ground shadows for wedge monitor, coiled cable, and mic stand base
    cv.rect(4, 27, 25, 29, C("kuro", 0))
    cv.ellipse(36.0, 28.5, 5.5, 2.3, C("kuro", 0))

    # --- 1) Coiled XLR Cable on stage floor linking mic stand to wedge monitor ---
    cv.ellipse_ring(28.5, 27.5, 3.8, 1.8, C("kuro", 0), 0.45)
    cv.ellipse_ring(28.5, 27.0, 3.4, 1.5, C("kuro", 2), 0.50)
    cv.px(26, 26, C("steel", 3))
    cv.px(30, 26, C("kuro", 3))
    cv.hline(23, 26, 27, C("kuro", 1))
    cv.hline(31, 35, 27, C("kuro", 1))
    cv.px(24, 27, C("steel", 4))  # silver XLR plug into monitor side jack!

    # --- 2) Stage Floor T-Spike Mark + Foreshortened Floor Setlist Sheet ---
    # Stage vocalist T-mark in neon cyan gaffer tape (x=12..16, y=30)
    cv.hline(11, 15, 30, C("glass", 5))
    cv.px(13, 29, C("glass", 6))
    # Foreshortened flat paper setlist taped onto stage floor at front-right (x=25..30, y=29..30)
    cv.rect(25, 29, 30, 30, C("white", 5))
    cv.hline(26, 29, 29, C("white", 6))
    cv.px(27, 30, C("kuro", 2))
    cv.px(29, 30, C("kuro", 2))
    cv.px(25, 29, C("yellow", 4))  # gaffer tape corner
    cv.px(30, 30, C("yellow", 4))

    # --- 3) Front-of-Stage Angled Wedge Floor Monitor Speaker (x=3..24, y=14..28) ---
    # 3/4 wedge cabinet geometry:
    # Rear 4px flat horizontal top cap (y=14..17, crisp 3/4 rear box plane)
    cv.rect(3, 14, 24, 17, C("kuro", 3))
    cv.hline(3, 24, 14, C("kuro", 0))
    cv.hline(4, 23, 15, C("kuro", 4))
    cv.hline(4, 23, 17, C("steel", 3))  # front crease of rear top cap
    # Left & right protective trapezoid-profile cheek walls (vertical outer bounds x=3, x=24!)
    cv.rect(3, 15, 5, 27, C("kuro", 2))
    cv.vline(3, 14, 27, C("kuro", 0))
    cv.vline(4, 15, 26, C("kuro", 3))
    cv.px(4, 20, C("kuro", 0))  # recessed side handle pocket
    cv.px(4, 21, C("kuro", 0))
    cv.rect(22, 15, 24, 27, C("kuro", 1))
    cv.vline(24, 14, 27, C("kuro", 0))

    # Upward-angled 45-degree perforated steel speaker grille (x=5..22, y=18..25)
    cv.frame(5, 18, 22, 25, C("kuro", 0))
    cv.dither(6, 19, 21, 24, C("asphalt", 1), C("kuro", 2))
    # Left 12" woofer cone + right HF horn flare visible through grille mesh
    cv.ellipse(10.5, 21.5, 3.4, 2.4, C("kuro", 0))
    cv.ellipse_ring(10.5, 21.5, 3.4, 2.4, C("steel", 2), 0.68)
    cv.px(10, 21, C("steel", 4))
    cv.px(11, 21, C("steel", 3))
    # Sculpted HF horn on right + active bi-amp cyan/green LED + yellow tour badge
    cv.rect(16, 20, 20, 23, C("kuro", 0))
    cv.rect(17, 21, 19, 22, C("kuro", 2))
    cv.px(18, 21, C("steel", 3))
    cv.px(20, 24, C("green", 5))   # active monitor power LED
    cv.rect(7, 24, 8, 24, C("yellow", 4))  # brand badge

    # Front vertical low toe-kick lip of wedge (y=26..27)
    cv.hline(4, 23, 26, C("steel", 3))
    cv.hline(3, 24, 27, C("kuro", 0))

    # --- 4) Classic Chrome Vocal Boom Microphone Stand (x=26..43, y=3..29, Class C) ---
    # Heavy cast-iron circular weighted base (3/4 ellipse at x=31..40, y=26..29)
    cv.ellipse(35.5, 27.5, 4.6, 1.9, C("kuro", 1))
    cv.ellipse(35.5, 27.2, 3.7, 1.3, C("steel", 2))
    cv.px(34, 27, C("steel", 4))

    # Vertical gleaming chrome pole (x=35..36, y=8..27)
    cv.vline(35, 8, 27, C("steel", 6))
    cv.vline(36, 8, 27, C("steel", 2))
    # Mid-shaft black height-adjustment twist clutch (y=17..18)
    cv.rect(35, 17, 36, 18, C("kuro", 0))
    # Mic cable clipped along pole
    cv.px(34, 13, C("kuro", 0))
    cv.px(34, 21, C("kuro", 0))
    cv.vline(34, 22, 26, C("kuro", 1))

    # Boom pivot T-joint clamp at top of vertical shaft (x=34..37, y=7..9)
    cv.rect(34, 7, 37, 9, C("kuro", 0))
    cv.px(35, 8, C("steel", 5))

    # Telescopic chrome boom arm angling up-left toward singer & down-right counterweight
    cv.line(28, 4, 42, 12, C("steel", 5))
    cv.line(28, 5, 42, 13, C("steel", 2))
    # Heavy black counterweight cylinder at right end of boom (x=41..43, y=11..13)
    cv.rect(41, 11, 43, 13, C("kuro", 0))
    cv.px(42, 11, C("kuro", 3))

    # Classic Shure SM58 Vocal Microphone on clip at top-left end (x=25..29, y=3..6)
    cv.rect(27, 4, 29, 6, C("kuro", 1))   # dark mic clip & handle
    cv.rect(25, 3, 26, 4, C("steel", 5))  # iconic spherical silver mesh windscreen!
    cv.px(25, 3, C("white", 6))
    cv.px(26, 4, C("steel", 3))

    return cv


# ==============================================================================
# 7. mo2k-c15-foh-mixer-desk (4x2 = 64x32, Class B)
#    Concert hall sound-engineer mixing table loaded with a wide fader console,
#    glowing green/red VU meters, and DMX light board
# ==============================================================================
def build_foh_mixer_desk() -> Canvas:
    cv = Canvas(4, 2)  # 64 x 32

    # Ground contact shadow
    cv.rect(4, 29, 61, 30, C("kuro", 0))
    cv.rect(6, 30, 62, 31, C("asphalt", 0))

    # --- Heavy Touring FOH Mixing Table / Rack Base (x=3..59, vertical sides!) ---
    # Deep 3/4 tabletop deck: y=6..16 (11px deep!)
    cv.rect(3, 6, 59, 16, C("kuro", 2))
    cv.hline(3, 59, 6, C("kuro", 0))
    cv.hline(4, 58, 7, C("kuro", 3))
    cv.vline(3, 6, 29, C("kuro", 0))
    cv.vline(59, 6, 29, C("kuro", 0))
    # Aluminum road-case table corner trims
    cv.vline(4, 7, 28, C("steel", 3))
    cv.vline(58, 7, 28, C("steel", 2))

    # Padded black leather front wrist-bolster armrest (y=17..18) + shadow (y=19)
    cv.hline(4, 58, 17, C("steel", 3))
    cv.hline(5, 38, 17, C("steel", 4))
    cv.hline(4, 58, 18, C("kuro", 2))
    cv.hline(3, 59, 19, C("kuro", 0))

    # Under-desk 19" Outboard Gear Rack Bays (y=20..29)
    cv.rect(4, 20, 58, 28, C("kuro", 1))
    cv.hline(3, 59, 29, C("kuro", 0))
    # Left 19" rack bay: wireless mic receivers & dynamics processors (x=7..23, y=21..27)
    cv.rect(7, 21, 23, 27, C("kuro", 0))
    cv.hline(8, 22, 22, C("steel", 2))
    cv.rect(9, 22, 12, 22, C("glass", 5))
    cv.px(15, 22, C("green", 4))
    cv.px(17, 22, C("yellow", 4))
    cv.hline(8, 22, 24, C("kuro", 2))
    cv.rect(9, 24, 11, 24, C("orange", 4))
    cv.px(19, 24, C("green", 5))
    cv.hline(8, 22, 26, C("steel", 1))
    cv.px(10, 26, C("red", 4))
    cv.px(12, 26, C("green", 4))

    # Center kneehole / engineer cable bay (x=25..38, y=21..28)
    cv.rect(25, 20, 38, 28, C("asphalt", 0))
    cv.hline(25, 38, 20, C("kuro", 0))

    # Right 19" rack bay: power conditioner & DMX universe nodes (x=40..56, y=21..27)
    cv.rect(40, 21, 56, 27, C("kuro", 0))
    cv.hline(41, 55, 22, C("kuro", 2))
    cv.rect(42, 22, 45, 22, C("red", 4))     # "120V" LED voltage readout
    cv.px(52, 22, C("green", 5))
    cv.hline(41, 55, 25, C("steel", 2))
    for lx in range(43, 53, 2):
        cv.px(lx, 25, C("glass", 5) if lx % 4 == 3 else C("pink", 4))

    # --- Left/Center: Wide 32-Ch Concert Audio FOH Mixing Console (x=6..39, y=4..16) ---
    # Slim angled Rear Meterbridge (Form-Class B 3px angled hood y=4..7, NO 5px CRT brick!)
    cv.rect(6, 4, 39, 7, C("kuro", 0))
    cv.hline(6, 39, 4, C("steel", 3))  # 1px top bezel
    # Glowing multi-channel green/yellow/red VU meter bargraph across meterbridge!
    vu_levels = [1, 2, 3, 2, 3, 1, 2, 3, 3, 2, 1, 2]
    for idx, lvl in enumerate(vu_levels):
        vx = 8 + idx * 2
        cv.px(vx, 7, C("green", 4))
        if lvl >= 2:
            cv.px(vx, 6, C("yellow", 4))
        if lvl >= 3:
            cv.px(vx, 5, C("red", 4))
    # Dual embedded TFT EQ/RTA touchscreens on right of meterbridge (x=32..38, y=5..7)
    cv.rect(32, 5, 38, 7, C("navy", 1))
    cv.hline(33, 37, 6, C("glass", 5))
    cv.px(35, 5, C("green", 5))

    # Main Console Surface (x=6..39, y=8..16)
    cv.rect(6, 8, 39, 16, C("kuro", 1))
    cv.vline(6, 8, 16, C("steel", 2))
    cv.vline(39, 8, 16, C("steel", 2))
    # Upper EQ/Aux color-coded encoder matrix (y=8..10)
    for cx in range(8, 32, 2):
        cv.px(cx, 8, C("blue", 4))
        cv.px(cx, 9, C("teal", 4))
        cv.px(cx, 10, C("orange", 4))
    # Master section buttons & talkback mic (x=33..37, y=8..10)
    cv.rect(33, 8, 37, 10, C("kuro", 2))
    cv.px(34, 9, C("red", 4))
    cv.px(36, 9, C("yellow", 4))

    # Motorized Fader Bank (y=11..16): 12 channel faders + yellow subgroups + red master!
    fader_pos = [13, 12, 14, 12, 11, 13, 14, 12, 13, 12, 12, 13]
    for idx, fy in enumerate(fader_pos):
        fx = 8 + idx * 2
        cv.vline(fx, 11, 15, C("kuro", 0))
        cv.px(fx, fy, C("white", 5))
    # Subgroup (yellow) & Master L/R (red) faders on right
    for fx, cap_col, fy in ((33, C("yellow", 4), 12), (35, C("yellow", 4), 12), (37, C("red", 4), 12)):
        cv.vline(fx, 11, 15, C("kuro", 0))
        cv.px(fx, fy, cap_col)

    # --- Right: DMX Concert Lighting Console (GrandMA-style, x=41..57, y=5..16) ---
    # Angled twin command touchscreens (y=5..8, slim 1px bezel)
    cv.rect(41, 5, 56, 8, C("kuro", 0))
    cv.hline(41, 56, 5, C("steel", 3))
    cv.rect(42, 6, 48, 8, C("navy", 1))
    cv.px(43, 6, C("pink", 4))
    cv.px(45, 7, C("glass", 5))
    cv.px(47, 6, C("yellow", 4))
    cv.rect(50, 6, 55, 8, C("navy", 1))
    cv.hline(51, 54, 7, C("glass", 6))
    cv.px(52, 6, C("pink", 5))

    # DMX Playback buttons, executor faders, and grand-master wheel (x=41..57, y=9..16)
    cv.rect(41, 9, 57, 16, C("kuro", 1))
    # Illuminated RGB cue matrix pads
    pad_cols = [C("glass", 5), C("pink", 4), C("yellow", 4), C("green", 4), C("orange", 4)]
    for i, pc in enumerate(pad_cols):
        cv.px(43 + i * 2, 10, pc)
        cv.px(43 + i * 2, 11, pad_cols[(i + 2) % len(pad_cols)])
    # Playback faders
    for lx in (43, 45, 47, 49):
        cv.vline(lx, 12, 15, C("kuro", 0))
        cv.px(lx, 13, C("glass", 6))
    # Jog encoder wheels on right
    cv.rect(52, 12, 55, 15, C("kuro", 2))
    cv.px(53, 13, C("steel", 5))
    cv.px(55, 13, C("steel", 5))

    # Gooseneck Engineer Littlite Task Lamp on far right corner (x=55..58, y=2..7)
    cv.vline(58, 3, 7, C("kuro", 1))
    cv.hline(55, 58, 2, C("kuro", 2))
    cv.px(55, 3, C("yellow", 5))  # warm pinpoint task light bulb!
    cv.px(56, 3, C("orange", 4))

    return cv


# ==============================================================================
# 8. mo2k-c15-merch-booth-live (3x3 = 48x48, Class A)
#    Lively concert-lobby merchandise booth hanging graphic band tour tees,
#    glowing K-pop lightsticks, and vinyl records
# ==============================================================================
def build_merch_booth_live() -> Canvas:
    cv = Canvas(3, 3)  # 48 x 48

    # Ground contact shadow
    cv.rect(4, 45, 45, 46, C("kuro", 0))
    cv.rect(6, 46, 46, 47, C("asphalt", 0))

    # --- Class A Pop-Up Merch Booth Canopy Roof (x=3..44, y=3..9, 7px deep!) ---
    cv.rect(3, 3, 44, 9, C("navy", 1))
    cv.hline(3, 44, 3, C("navy", 0))
    cv.vline(3, 3, 45, C("kuro", 0))
    cv.vline(44, 3, 45, C("kuro", 0))
    cv.rect(4, 4, 43, 8, C("navy", 2))
    # Canopy fabric seam ribs + top-left sheen
    cv.hline(4, 43, 4, C("navy", 3))
    for sx in (16, 31):
        cv.vline(sx, 4, 9, C("navy", 1))
        cv.vline(sx + 1, 4, 8, C("navy", 3))
    # 1px crisp canopy front edge (y=10)
    cv.hline(3, 44, 10, C("glass", 5))
    cv.hline(24, 43, 10, C("pink", 4))

    # Concert Header Valance Fascia Banner (y=11..15)
    cv.rect(4, 11, 43, 15, C("kuro", 0))
    cv.hline(4, 43, 15, C("kuro", 2))
    # Neon star + bold graphic "LIVE / MERCH" pixel lettering blocks
    cv.px(7, 13, C("yellow", 5))
    cv.px(8, 12, C("yellow", 5))
    cv.px(8, 14, C("yellow", 4))
    cv.px(9, 13, C("yellow", 5))
    # Bold stylized pixel letters "TOUR" in glowing cyan/white
    # T
    cv.hline(13, 15, 12, C("white", 6))
    cv.vline(14, 12, 14, C("glass", 6))
    # O
    cv.frame(17, 12, 19, 14, C("glass", 6))
    # U
    cv.vline(21, 12, 14, C("pink", 5))
    cv.vline(23, 12, 14, C("pink", 5))
    cv.px(22, 14, C("pink", 5))
    # R
    cv.vline(25, 12, 14, C("white", 6))
    cv.px(26, 12, C("white", 6))
    cv.px(26, 13, C("pink", 4))
    cv.px(27, 12, C("pink", 4))
    cv.px(27, 14, C("white", 6))
    # Mini lightning bolt & price badge on right of banner
    cv.px(32, 12, C("yellow", 5))
    cv.px(31, 13, C("yellow", 5))
    cv.px(32, 13, C("orange", 4))
    cv.px(31, 14, C("yellow", 4))
    cv.rect(36, 12, 41, 14, C("pink", 3))
    cv.hline(37, 40, 13, C("white", 6))

    # --- Booth Side Truss Posts & Dark Merchandise Backdrop Wall (y=16..29) ---
    cv.rect(4, 16, 5, 29, C("steel", 3))
    cv.rect(42, 16, 43, 29, C("steel", 2))
    cv.rect(6, 16, 41, 29, C("kuro", 1))
    cv.hline(6, 41, 16, C("kuro", 0))
    # Chrome hanging garment rail across backdrop (y=17)
    cv.hline(6, 41, 17, C("steel", 4))

    # 1) Hanging Black Rock Tour Tee (x=7..15, y=18..26)
    cv.px(11, 17, C("steel", 6))  # hanger hook
    cv.rect(7, 19, 15, 21, C("kuro", 0))   # sleeves
    cv.rect(9, 18, 13, 26, C("kuro", 0))   # torso
    cv.rect(10, 19, 12, 25, C("kuro", 2))
    # Fiery crimson & gold tour chest graphic
    cv.rect(10, 20, 12, 22, C("red", 4))
    cv.px(11, 21, C("yellow", 5))
    cv.hline(10, 12, 23, C("orange", 4))

    # 2) Hanging Cream/White Idol/Indie Tour Tee (x=17..25, y=18..26)
    cv.px(21, 17, C("steel", 6))
    cv.rect(17, 19, 25, 21, C("white", 4))  # sleeves
    cv.rect(19, 18, 23, 26, C("white", 5))  # torso
    cv.vline(19, 19, 25, C("white", 6))
    # Cyan & magenta album portrait print on tee
    cv.rect(20, 20, 22, 23, C("navy", 2))
    cv.px(20, 20, C("pink", 4))
    cv.px(21, 21, C("glass", 6))
    cv.px(22, 22, C("pink", 5))

    # 3) Hanging Pastel-Pink / Purple Hoodie/Tee (x=27..34, y=18..26)
    cv.px(30, 17, C("steel", 6))
    cv.rect(27, 19, 34, 21, C("pink", 2))
    cv.rect(28, 18, 33, 26, C("pink", 3))
    cv.rect(29, 20, 32, 22, C("white", 6))
    cv.px(30, 21, C("glass", 5))

    # 4) Wall-mounted Vinyl LP Record Sleeves + Peeking Gold/Black Disc (x=35..41, y=18..27)
    cv.rect(35, 18, 39, 22, C("blue", 3))
    cv.rect(36, 19, 38, 21, C("yellow", 4))
    cv.ellipse(39.5, 20.0, 1.6, 1.8, C("kuro", 0))  # vinyl peeking right!
    cv.px(39, 20, C("red", 4))
    # Second vinyl jacket below
    cv.rect(35, 23, 40, 27, C("red", 3))
    cv.rect(36, 24, 39, 26, C("cream", 5))
    cv.px(37, 25, C("kuro", 0))

    # --- Class A Front Merch Counter (x=3..44, y=29..45) ---
    # Deep 3/4 horizontal counter tabletop: y=29..34 (6px deep!)
    cv.rect(4, 29, 43, 34, C("kuro", 3))
    cv.hline(4, 43, 29, C("kuro", 0))
    cv.rect(5, 30, 42, 33, C("asphalt", 2))

    # Countertop Merch Displays:
    # A) Display stand of glowing K-Pop Lightsticks! (x=6..16, y=26..33)
    cv.rect(6, 31, 16, 33, C("kuro", 1))  # black acrylic stand block
    for lx, globe_ramp in ((8, "pink"), (11, "glass"), (14, "pink")):
        cv.vline(lx, 29, 32, C("white", 5))  # sleek lightstick handle
        # Glowing spherical lightstick dome!
        cv.rect(lx - 1, 26, lx + 1, 28, C(globe_ramp, 4))
        cv.px(lx, 27, C("white", 6))
        cv.px(lx - 1, 26, C(globe_ramp, 5))

    # B) Open bin of colorful Tour Vinyls / Photocard Albums (x=19..28, y=28..33)
    cv.rect(19, 30, 28, 33, C("kuro", 0))
    cv.rect(20, 28, 23, 31, C("glass", 5))
    cv.px(21, 29, C("white", 6))
    cv.rect(24, 28, 27, 31, C("yellow", 4))
    cv.px(25, 29, C("red", 4))
    cv.hline(19, 28, 32, C("steel", 4))

    # C) Folded T-shirt stack + POS Card Terminal (x=31..41, y=29..33)
    cv.rect(31, 30, 36, 31, C("white", 5))
    cv.hline(31, 36, 32, C("pink", 4))
    cv.hline(31, 36, 33, C("kuro", 1))
    # POS terminal
    cv.rect(38, 29, 41, 32, C("kuro", 0))
    cv.rect(39, 30, 40, 31, C("glass", 5))

    # 1px crisp front counter edge (y=35) + 1px eave shadow (y=36)
    cv.hline(3, 44, 35, C("steel", 4))
    cv.hline(3, 44, 36, C("kuro", 0))

    # Front vertical counter skirt (y=37..45) with concert neon graphic stripe
    cv.rect(4, 37, 43, 44, C("navy", 0))
    cv.hline(4, 43, 45, C("kuro", 0))
    cv.frame(6, 38, 41, 43, C("navy", 2))
    cv.hline(8, 39, 40, C("pink", 4))
    cv.hline(8, 24, 40, C("glass", 5))
    cv.rect(21, 39, 26, 42, C("kuro", 0))
    cv.rect(22, 40, 25, 41, C("yellow", 5))

    return cv


# ==============================================================================
# 9. mo2k-c15-backstage-mirror (3x3 = 48x48, Class B)
#    Iconic backstage star dressing-room vanity framed by warm glowing
#    Hollywood lightbulbs with makeup brushes and flowers
# ==============================================================================
def build_backstage_mirror() -> Canvas:
    cv = Canvas(3, 3)  # 48 x 48

    # Ground contact shadow under vanity legs and tucked stool
    cv.rect(5, 44, 15, 46, C("kuro", 0))
    cv.rect(34, 44, 44, 46, C("kuro", 0))
    cv.rect(18, 45, 31, 46, C("kuro", 0))

    # --- Upper Section: Form-Class B Slim Wall-Mounted Hollywood Bulb Mirror ---
    # Slim 2px top bevel y=3..4 (NO 5px thick brick forehead on flat wall mirror!)
    cv.rect(6, 3, 41, 25, C("wood", 1))
    cv.hline(6, 41, 3, C("wood", 0))
    cv.hline(7, 40, 4, C("wood", 4))  # crisp 1px warm walnut top bevel
    cv.vline(6, 3, 25, C("wood", 0))
    cv.vline(41, 3, 25, C("wood", 0))
    cv.rect(7, 5, 40, 24, C("wood", 2))

    # Inner reflective mirror glass pane (x=11..36, y=8..24)
    cv.frame(10, 8, 37, 24, C("wood", 0))
    cv.rect(11, 9, 36, 23, C("glass", 3))
    # Subtle studio mirror gradient & crisp diagonal reflection streaks
    cv.rect(11, 9, 36, 13, C("glass", 4))
    cv.rect(11, 19, 36, 23, C("glass", 2))
    cv.line(14, 21, 24, 11, C("glass", 5))
    cv.line(15, 21, 25, 11, C("glass", 6))
    cv.line(22, 22, 31, 13, C("glass", 5))
    # Warm ambient bulb reflection tint along mirror inner edges
    cv.vline(11, 10, 22, C("cream", 4))
    cv.vline(36, 10, 22, C("cream", 3))
    # Taped yellow VIP backstage pass / star note on bottom-left of mirror glass!
    cv.rect(13, 18, 16, 21, C("cream", 6))
    cv.hline(13, 16, 18, C("pink", 4))
    cv.px(14, 20, C("kuro", 2))

    # 14 Warm Glowing Hollywood Dressing Lightbulbs framing top, left, and right!
    bulb_coords = [
        # Top row (6 bulbs)
        (9, 6), (15, 6), (21, 6), (26, 6), (32, 6), (38, 6),
        # Left column (4 bulbs)
        (8, 10), (8, 14), (8, 18), (8, 22),
        # Right column (4 bulbs)
        (39, 10), (39, 14), (39, 18), (39, 22),
    ]
    for bx, by in bulb_coords:
        # Warm golden halo
        cv.rect(bx - 1, by - 1, bx + 1, by + 1, C("orange", 4))
        cv.px(bx - 1, by, C("yellow", 4))
        cv.px(bx + 1, by, C("yellow", 4))
        cv.px(bx, by - 1, C("yellow", 5))
        cv.px(bx, by + 1, C("yellow", 4))
        # Bright incandescent filament core
        cv.px(bx, by, C("cream", 6))

    # --- Lower Section: Form-Class B Deep 3/4 Dressing Vanity Desk (x=3..44, y=25..45) ---
    # 6px deep 3/4 horizontal tabletop: y=25..30
    cv.rect(3, 25, 44, 30, C("cedar", 4))
    cv.hline(3, 44, 25, C("wood", 0))
    cv.vline(3, 25, 44, C("wood", 0))
    cv.vline(44, 25, 44, C("wood", 0))
    cv.rect(4, 26, 43, 29, C("cedar", 5))
    cv.hline(4, 43, 26, C("cedar", 6))  # warm bulb-lit rear wood gleam

    # 1px crisp front tabletop edge (y=31) + 1px under-lip eave shadow (y=32)
    cv.hline(3, 44, 31, C("cream", 5))
    cv.hline(3, 44, 32, C("wood", 0))

    # Vanity drawer apron + side drawer pedestals (y=33..44)
    # Left pedestal (x=4..14, y=33..44)
    cv.rect(4, 33, 14, 44, C("cedar", 3))
    cv.vline(14, 33, 44, C("wood", 0))
    cv.hline(4, 14, 44, C("wood", 0))
    cv.frame(5, 34, 13, 37, C("wood", 2))
    cv.px(9, 35, C("yellow", 5))  # brass knob
    cv.frame(5, 39, 13, 42, C("wood", 2))
    cv.px(9, 40, C("yellow", 5))

    # Center slim vanity drawer above open kneehole (x=15..32, y=33..36)
    cv.rect(15, 33, 32, 36, C("cedar", 3))
    cv.hline(15, 32, 37, C("wood", 0))
    cv.frame(16, 34, 31, 36, C("wood", 2))
    cv.hline(22, 25, 35, C("yellow", 5))  # brass pull

    # Right pedestal (x=33..43, y=33..44)
    cv.rect(33, 33, 43, 44, C("cedar", 3))
    cv.vline(33, 33, 44, C("wood", 0))
    cv.hline(33, 43, 44, C("wood", 0))
    cv.frame(34, 34, 42, 37, C("wood", 2))
    cv.px(38, 35, C("yellow", 5))
    cv.frame(34, 39, 42, 42, C("wood", 2))
    cv.px(38, 40, C("yellow", 5))

    # Tucked Plush Crimson Velvet Dressing Stool in Kneehole (x=18..29, y=38..45)
    cv.rect(18, 38, 29, 40, C("red", 3))     # 3px 3/4 velvet cushion top
    cv.hline(19, 28, 38, C("red", 4))
    cv.hline(18, 29, 41, C("red", 1))        # cushion front lip
    cv.hline(18, 29, 42, C("wood", 2))       # stool wood frame
    cv.rect(19, 43, 20, 45, C("wood", 1))    # left leg
    cv.rect(27, 43, 28, 45, C("wood", 1))    # right leg

    # --- Dressing Tabletop Props (Makeup Brushes, Palette, Lipstick, Star Flower Bouquet!) ---
    # 1) Ceramic cup holding fanning makeup brushes on left (x=6..10, y=22..29)
    cv.rect(7, 26, 10, 29, C("white", 5))
    cv.hline(7, 10, 29, C("white", 2))
    # Brushes fanning out
    cv.vline(7, 23, 25, C("kuro", 1))
    cv.px(7, 22, C("pink", 4))
    cv.vline(9, 22, 25, C("wood", 2))
    cv.rect(8, 21, 9, 22, C("cedar", 4))
    cv.vline(10, 23, 25, C("kuro", 1))
    cv.px(10, 22, C("cream", 5))

    # 2) Open Eyeshadow Makeup Palette + Red Lipstick Tube (x=13..22, y=26..29)
    cv.rect(13, 27, 19, 29, C("kuro", 1))
    cv.px(14, 28, C("pink", 4))
    cv.px(16, 28, C("yellow", 4))
    cv.px(18, 28, C("glass", 5))
    # Gold & crimson lipstick standing upright
    cv.px(21, 28, C("yellow", 5))
    cv.px(21, 27, C("red", 4))
    # Crystal perfume bottle in center-right (x=29..31, y=26..29)
    cv.rect(29, 27, 31, 29, C("glass", 5))
    cv.px(30, 26, C("yellow", 5))
    cv.px(29, 27, C("white", 6))

    # 3) Lush Backstage Congratulations Rose Bouquet in Glass Vase on Right (x=34..42, y=18..29)
    # Vase
    cv.rect(36, 25, 40, 29, C("glass", 4))
    cv.vline(37, 25, 28, C("glass", 6))
    cv.hline(36, 40, 29, C("glass", 2))
    # Rich multi-cluster foliage & rose blossoms (crimson, pink, cream baby's breath)
    cv.ellipse(38.0, 22.0, 4.2, 3.3, C("foliage", 2))
    cv.ellipse(37.5, 21.5, 3.5, 2.6, C("foliage", 4))
    # Individual rose blooms
    for rx, ry, r_ramp in ((36, 20, "red"), (39, 19, "pink"), (40, 22, "red"), (35, 22, "pink"), (38, 23, "pink")):
        cv.rect(rx, ry, rx + 1, ry + 1, C(r_ramp, 3))
        cv.px(rx, ry, C(r_ramp, 5))
    # Tiny white baby's breath accents
    cv.px(37, 19, C("white", 6))
    cv.px(41, 20, C("white", 6))
    cv.px(34, 21, C("white", 6))

    return cv


# ==============================================================================
# 10. mo2k-c15-flight-case-st (2x2 = 32x32, Class A)
#     Rugged black-and-aluminum wheeled concert touring flight road-case
#     plastered with colorful tour stickers and steel latches
# ==============================================================================
def build_flight_case_st() -> Canvas:
    cv = Canvas(2, 2)  # 32 x 32

    # Ground shadow under caster wheels & trunk
    cv.rect(4, 28, 28, 29, C("kuro", 0))
    cv.rect(6, 29, 29, 30, C("asphalt", 0))

    # --- Heavy-Duty Swivel Caster Wheels (4 corners in 3/4 depth! y=25..29) ---
    # Rear casters peeking slightly higher (x=7..8, x=23..24, y=25..27)
    for wx in (7, 23):
        cv.rect(wx, 25, wx + 1, 27, C("blue", 2))
    # Front casters: chrome swivel forks + blue polyurethane touring wheels!
    for wx in (5, 24):
        cv.rect(wx, 25, wx + 2, 26, C("steel", 4))       # caster bracket
        cv.rect(wx, 27, wx + 2, 29, C("blue", 3))        # blue poly tour wheel
        cv.px(wx + 1, 27, C("blue", 5))
        cv.px(wx + 1, 28, C("steel", 5))                 # axle bolt

    # --- Class A Rugged ATA Flight Road-Case Trunk (x=3..28, y=4..25) ---
    # Strictly vertical parallel outer edges!
    # 1) Class A 3/4 Horizontal Top Lid: y=4..10 (7px deep!)
    cv.rect(3, 4, 28, 10, C("kuro", 2))
    cv.hline(3, 28, 4, C("steel", 1))
    cv.vline(3, 4, 25, C("steel", 1))
    cv.vline(28, 4, 25, C("steel", 1))

    # Brushed-aluminum perimeter extrusion rails around top face
    cv.hline(4, 27, 5, C("steel", 4))
    cv.vline(4, 5, 10, C("steel", 5))
    cv.vline(27, 5, 10, C("steel", 3))
    # Matte-black hex-laminate plywood top interior (x=5..26, y=6..9)
    cv.rect(5, 6, 26, 9, C("kuro", 2))
    cv.dither(6, 6, 25, 8, C("kuro", 2), C("kuro", 3))
    # Recessed black steel stacking caster dishes on top corners
    for dish_x in (7, 23):
        cv.rect(dish_x, 7, dish_x + 1, 8, C("kuro", 0))
        cv.px(dish_x, 8, C("steel", 3))

    # 2) Aluminum Tongue-and-Groove Lid Split Valance + Spherical Steel Ball Corners (y=10..12)
    cv.hline(4, 27, 10, C("steel", 6))  # bright 1px front aluminum extrusion edge
    cv.hline(4, 27, 11, C("kuro", 0))   # lid split seam
    cv.hline(4, 27, 12, C("steel", 4))  # lower valence aluminum strip

    # Shiny Chrome Spherical Ball Corners (top-rear, top-front, bottom-front)
    for bx, by in ((3, 4), (27, 4), (3, 10), (27, 10), (3, 24), (27, 24)):
        cv.rect(bx, by, bx + 1, by + 1, C("steel", 5))
        cv.px(bx, by, C("white", 6))

    # 3) Front Vertical Road-Case Body (y=13..25)
    cv.rect(4, 13, 27, 24, C("kuro", 1))
    # Vertical aluminum edge extrusions with rivets
    cv.vline(4, 13, 24, C("steel", 5))
    cv.vline(27, 13, 24, C("steel", 3))
    cv.hline(4, 27, 24, C("steel", 4))
    cv.hline(3, 28, 25, C("kuro", 0))
    for ry in (15, 19, 22):
        cv.px(4, ry, C("steel", 2))
        cv.px(27, ry, C("steel", 1))

    # Twin Recessed Chrome Butterfly Twist-Latches straddling the lid split (x=7..10, x=21..24, y=10..15)
    for lx in (7, 21):
        cv.rect(lx, 10, lx + 3, 15, C("kuro", 0))
        cv.frame(lx, 10, lx + 3, 15, C("steel", 3))
        cv.rect(lx + 1, 12, lx + 2, 13, C("steel", 6))  # butterfly wing key

    # Center Recessed Spring-Loaded Flip Carry Handle (x=13..18, y=18..21)
    cv.rect(13, 18, 18, 21, C("kuro", 0))
    cv.frame(13, 18, 18, 21, C("steel", 2))
    cv.hline(14, 17, 19, C("steel", 5))

    # --- Colorful Concert Touring Stickers & Stencils ---
    # 1) Yellow/black diagonal hazard tour sticker (bottom-left x=6..10, y=18..21)
    cv.rect(6, 18, 10, 21, C("yellow", 4))
    cv.px(7, 18, C("kuro", 0))
    cv.px(6, 19, C("kuro", 0))
    cv.px(9, 18, C("kuro", 0))
    cv.px(8, 19, C("kuro", 0))
    cv.px(10, 20, C("kuro", 0))
    cv.px(9, 21, C("kuro", 0))

    # 2) Neon cyan/magenta VIP All-Access pass sticker (top-center x=13..18, y=14..16)
    cv.rect(13, 14, 18, 16, C("glass", 5))
    cv.hline(13, 18, 14, C("pink", 4))
    cv.px(15, 15, C("white", 6))
    cv.px(17, 15, C("white", 6))

    # 3) Crimson & white "FRAGILE / ROCK" sticker (bottom-right x=20..25, y=17..20)
    cv.rect(20, 17, 25, 20, C("red", 3))
    cv.hline(21, 24, 18, C("white", 6))
    cv.px(22, 19, C("yellow", 5))

    # 4) White stenciled "A1" tour cargo mark (x=21..24, y=22)
    cv.px(21, 22, C("white", 4))
    cv.px(23, 22, C("white", 4))
    cv.px(24, 22, C("white", 4))

    return cv


ITEMS = [
    ("mo2k-c15-dj-booth-neon", "B", 4, 2, "클럽 네온 DJ 부스", build_dj_booth_neon),
    ("mo2k-c15-line-array-spk", "A", 2, 3, "대형 PA 서브우퍼 스택", build_line_array_spk),
    ("mo2k-c15-stage-truss-lt", "C", 4, 3, "무대 트러스 & 조명", build_stage_truss_lt),
    ("mo2k-c15-guitar-amp-stack", "A", 2, 3, "기타 앰프 풀스택 & 기타", build_guitar_amp_stack),
    ("mo2k-c15-stage-synth-key", "C", 3, 2, "2단 신디사이저 스탠드", build_stage_synth_key),
    ("mo2k-c15-stage-monitor-w", "C", 3, 2, "무대 모니터 & 마이크", build_stage_monitor_w),
    ("mo2k-c15-foh-mixer-desk", "B", 4, 2, "FOH 음향·조명 콘솔", build_foh_mixer_desk),
    ("mo2k-c15-merch-booth-live", "A", 3, 3, "콘서트 굿즈 판매부스", build_merch_booth_live),
    ("mo2k-c15-backstage-mirror", "B", 3, 3, "대기실 전구 분장거울", build_backstage_mirror),
    ("mo2k-c15-flight-case-st", "A", 2, 2, "알루미늄 로드케이스", build_flight_case_st),
]


def render_preview_sheet(built: list[tuple[str, str, int, int, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 300
    cell_h = 256
    pad = 20
    header_h = 54
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 22, 34, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c15_b07 (Live Club / Concert Stage / DJ / Venue 10)  |  4x QA Sheet + 1x Inset  |  Palette: fable-city",
        fill=(236, 232, 244, 255),
        font=font,
    )
    draw.line((pad, 40, sheet_w - pad, 40), fill=(68, 64, 88, 255), width=1)

    class_colors = {
        "A": (92, 184, 116, 255),
        "B": (88, 168, 224, 255),
        "C": (228, 164, 72, 255),
    }

    for idx, (item_id, fclass, tw, th, label_ko, im) in enumerate(built):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = header_h + row * cell_h

        # Card box
        draw.rectangle(
            (cx + 6, cy + 6, cx + cell_w - 6, cy + cell_h - 6),
            fill=(34, 32, 48, 255),
            outline=(70, 66, 92, 255),
            width=1,
        )

        # Header label & Form-Class badge
        short_id = item_id.replace("mo2k-c15-", "")
        draw.text((cx + 14, cy + 12), f"{idx+1:02d}. {short_id}", fill=(242, 238, 248, 255), font=font)
        badge_col = class_colors.get(fclass, (180, 180, 180, 255))
        draw.rectangle((cx + cell_w - 88, cy + 11, cx + cell_w - 14, cy + 26), fill=badge_col)
        draw.text((cx + cell_w - 83, cy + 13), f"Class {fclass} {tw}x{th}", fill=(20, 18, 28, 255), font=font)

        # 4x Checkerboard viewport with 16px*4 = 64px tile grid
        up_w, up_h = im.width * scale, im.height * scale
        vx = cx + (cell_w - 36 - up_w) // 2 + 8
        vy = cy + 36 + (cell_h - 52 - up_h) // 2

        chk = 8
        for yy in range(0, up_h, chk):
            for xx in range(0, up_w, chk):
                cc = (48, 46, 64, 255) if ((xx // chk) + (yy // chk)) % 2 == 0 else (58, 56, 76, 255)
                draw.rectangle((vx + xx, vy + yy, vx + min(up_w, xx + chk) - 1, vy + min(up_h, yy + chk) - 1), fill=cc)

        # Subtle tile boundary lines
        for gx in range(0, up_w + 1, 16 * scale):
            draw.line((vx + gx, vy, vx + gx, vy + up_h), fill=(86, 82, 112, 255), width=1)
        for gy in range(0, up_h + 1, 16 * scale):
            draw.line((vx, vy + gy, vx + up_w, vy + gy), fill=(86, 82, 112, 255), width=1)

        up_im = im.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up_im, (vx, vy))

        # Left pixel ruler ticks every 4px (16 screen px)
        for py in range(0, im.height + 1, 4):
            ry = vy + py * scale
            draw.line((vx - 5, ry, vx - 1, ry), fill=(150, 146, 174, 255), width=1)

        # 1x actual-size preview inset at bottom-right of card
        ix = cx + cell_w - 14 - im.width
        iy = cy + cell_h - 14 - im.height
        draw.rectangle((ix - 3, iy - 3, ix + im.width + 2, iy + im.height + 2), fill=(46, 44, 62, 255), outline=(92, 88, 118, 255))
        sheet.alpha_composite(im, (ix, iy))
        draw.text((cx + 14, cy + cell_h - 22), f"{im.width}x{im.height}px", fill=(164, 160, 186, 255), font=font)

    sheet.save(PREVIEW_PATH, "PNG")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    built: list[tuple[str, str, int, int, str, Image.Image]] = []
    for item_id, fclass, tw, th, label_ko, fn in ITEMS:
        cv = fn()
        assert cv.w == tw * 16 and cv.h == th * 16, f"Size mismatch for {item_id}"
        out_file = PIECES_DIR / f"{item_id}.png"
        cv.save(out_file)
        built.append((item_id, fclass, tw, th, label_ko, cv.im))
        print(f"[OK] {item_id}.png ({cv.w}x{cv.h}, Class {fclass})")

    render_preview_sheet(built)
    print(f"[OK] Preview sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
