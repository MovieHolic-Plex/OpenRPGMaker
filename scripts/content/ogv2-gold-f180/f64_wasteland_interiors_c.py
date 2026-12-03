#!/usr/bin/env python3
"""F64 — Authentic object-gen-v2 Gold Standard Wasteland-Ruins Indoor Furniture C.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `wasteland-ruins`
(Part 2 Indoor Greenhouse, Clinic and Raider Furniture C):
  1. wl-f18-in-uv-hydroponic-planter.png  (4x3 = 64x48px, type: "furniture")
     Two-tier galvanized steel indoor hydroponic crop rack under glowing
     cyan-violet UV grow-tubes, lush green tomato/lettuce rows and nutrient tank.
  2. wl-f18-in-rad-surgical-autodoc.png   (4x3 = 64x48px, type: "furniture")
     Retrofitted pre-war Trauma/Rad-Purge Autodoc operating chair-bed with
     articulated steel surgical arms, CRT vitals monitor and emerald medical
     cross badge (green[3..4] — ZERO red-on-white cross).
  3. wl-f18-in-warlord-scrap-throne.png   (3x4 = 48x64px, type: "furniture")
     Raider Warlord Throne welded from truck exhaust pipes, V8 cylinder block
     armrests, road-sign plates and horned beast skull crown on tire dais.
  4. wl-f18-in-mushroom-protein-vat.png   (3x3 = 48x48px, type: "furniture")
     Cut stainless brewing vat cultivating edible glowing pale-cyan/tan cave
     mushrooms with humidity gauge and harvest crate.
  5. wl-f18-in-salvage-electronics-desk.png (4x3 = 64x48px, type: "furniture")
     Tinkerer workbench cluttered with green CRT oscilloscope, soldering iron,
     circuit boards, copper wire spools and magnifying lamp.
  6. wl-f18-in-tire-chandelier-hang.png   (3x3 = 48x48px, type: "furniture", hang: true)
     Hanging Raider Chandelier made from a chain-suspended truck tire rim
     rigged with 5 glowing filament cage bulbs and scrap blades.

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/wasteland-ruins.json`
    (pv=0, av=0, #000000=0).
  - Zero text, letters, numbers, or readable glyphs anywhere.
  - Emerald/teal medical cross ONLY (`green[3..4]`) — zero red-on-white cross.
  - Material-colored [0] ramp contours (`steel[0]`, `kuro[0]`, `wood[0]`,
    `soil[0]`, `cha[0]`, `foliage[0]`, `glass[0]`).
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
# Locked Palette Bank, Deterministic Hash & Binary-Alpha 3/4 Pixel Canvas
# ===========================================================================


def dhash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for organic rust/wood/metal grain."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class PaletteBank:
    """Typed ramp lookup around wasteland-ruins.json returning exact opaque RGBA."""

    def __init__(self, json_path: Path = PALETTE_PATH) -> None:
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            cols = [self._hex_to_rgba(h) for h in hex_list]
            for r, g, b, _ in cols:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black detected in palette ramp {name}")
            self.ramps[name] = cols

    @staticmethod
    def _hex_to_rgba(h: str) -> RGBA:
        s = h.strip().lstrip("#")
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]


class PixelCanvas:
    """Integer-grid RGBA pixel canvas with binary-alpha 3/4 drawing primitives."""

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
        for y in range(y0, y1 + 1):
            ny = (y - cy) / max(0.001, ry)
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.001, rx)
                if nx * nx + ny * ny <= 1.0:
                    col = shader(x, y, nx, ny)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# 1. wl-f18-in-uv-hydroponic-planter.png (64x48, 4x3, furniture)
#    Two-tier galvanized steel indoor hydroponic crop rack under glowing
#    cyan-violet UV grow-tubes, lush green tomato/lettuce rows & nutrient tank.
# ===========================================================================


def build_uv_hydroponic_planter(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    c = pal.c

    # 1A. Grounded 2-Step Contact Shadow under Rack & Side Nutrient Tank (y=43..47)
    cv.rect(4, 44, 60, 46, c("asphalt", 0))
    cv.hline(6, 59, 47, c("pavement", 0))
    cv.hline(3, 61, 45, c("pavement", 0), only_empty=True)
    cv.rect(5, 43, 45, 44, c("asphalt", 0))

    # 1B. Dark Interior Grow-Bay Cavity & Rear Slotted Posts (x=6..43, y=10..42)
    cv.rect(6, 10, 43, 42, c("ink", 0))
    for rx in (8, 24, 41):
        cv.vline(rx, 10, 42, c("steel", 1))
        for ry in range(12, 42, 3):
            cv.px(rx, ry, c("ink", 0))
    # Reflective aluminum mylar back-baffle panels catching faint UV/cyan light
    for y in range(11, 41):
        for x in range(9, 41):
            if x == 24:
                continue
            h = dhash(x, y, 6401)
            if y in (14, 15, 29, 30):
                cv.px(x, y, c("navy", 2 if (h & 1) else 1))
            elif (x + y) % 7 == 0:
                cv.px(x, y, c("tile", 1))

    # 1C. 3/4 Top Galvanized Steel Canopy Hood (x=3..46, y=2..10)
    # Angled 3/4 top deck y=2..7 + front fascia lip y=8..10
    cv.hline(5, 44, 2, c("steel", 0))
    for y in range(3, 8):
        inset = max(0, 6 - y) // 2
        x0, x1 = 4 + inset, 45 - inset
        cv.px(x0 - 1, y, c("steel", 0))
        cv.px(x1 + 1, y, c("steel", 0))
        for x in range(x0, x1 + 1):
            h = dhash(x, y, 6402)
            if y == 3:
                col = c("coolwhite", 5 if x < 28 else 4)
            elif y == 7:
                col = c("steel", 6 if x < 32 else 5)
            else:
                col = c("steel", 5 if ((x + y) % 5 != 0 and (h & 3) != 0) else 4)
            cv.px(x, y, col)
    # Recessed cooling louver grilles & central UV ballast status module on canopy top
    for lx0, lx1 in ((8, 18), (31, 41)):
        cv.rect(lx0, 4, lx1, 6, c("steel", 1))
        cv.hline(lx0 + 1, lx1 - 1, 5, c("steel", 3))
    cv.rect(21, 3, 28, 6, c("steel", 1))
    cv.rect(22, 4, 27, 5, c("ink", 0))
    cv.px(23, 4, c("green", 4))
    cv.px(25, 4, c("glass", 5))
    cv.px(26, 4, c("pink", 4))
    # Canopy front lip (y=8..10)
    cv.rect(3, 8, 46, 9, c("steel", 4))
    cv.hline(4, 45, 8, c("coolwhite", 4))
    cv.hline(3, 46, 10, c("steel", 0))
    for bx in (6, 16, 33, 43):
        cv.px(bx, 9, c("steel", 2))

    # 1D. Upper Tier: Dual Cyan-Violet UV Grow-Tubes + Lush Lettuce Row + Trough (y=11..26)
    # Top violet-pink actinic UV tube (y=11..12) + cyan spectrum UV tube (y=13)
    cv.hline(6, 43, 11, c("pink", 3))
    for x in range(7, 43):
        cv.px(x, 11, c("pink", 5 if (x % 4 != 0) else 4))
        cv.px(x, 12, c("pink", 4 if (x % 3 == 0) else 3))
        cv.px(x, 13, c("glass", 6 if (x % 5 != 0) else 4))
    # Fixture end-caps
    cv.rect(6, 11, 7, 13, c("steel", 2))
    cv.rect(42, 11, 43, 13, c("steel", 2))

    # 5 Crisp Multi-Lobed Hydroponic Butterhead Lettuces (cx = 10, 17, 24, 31, 38; y=14..21)
    for idx, lcx in enumerate((10, 17, 24, 31, 38)):
        # Outer dark foliage contour & curled leaf lobes
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                dist = abs(dx) + abs(dy)
                if dist > 4 or (abs(dx) == 3 and abs(dy) == 2):
                    continue
                px_x, px_y = lcx + dx, 18 + dy
                if dist == 4 or dy == 3:
                    col = c("foliage", 1)
                elif dy == -3:
                    # UV violet-cyan rim highlight kissing upper leaf tips
                    col = c("teal", 5) if (dx + idx) % 2 == 0 else c("green", 5)
                elif dx <= -1 and dy <= 0:
                    col = c("green", 5 if (dx == -1 and dy == -1) else 4)
                elif dx == 0 and dy == 0:
                    col = c("lawn", 5)
                elif dx >= 1 and dy >= 1:
                    col = c("green", 2)
                else:
                    col = c("lawn", 4 if ((dx + dy + idx) & 1) == 0 else 3)
                cv.px(px_x, px_y, col)
        # Leaf rib highlights & UV reflection dot
        cv.px(lcx - 1, 16, c("green", 5))
        cv.px(lcx + 1, 16, c("pink", 4))

    # Upper 3/4 Galvanized Blue-Steel Nutrient Channel Trough (x=6..43, y=21..25)
    cv.hline(6, 43, 21, c("teal", 3))  # Nutrient water surface glint between net-cups
    for ncx in (10, 17, 24, 31, 38):
        cv.hline(ncx - 2, ncx + 2, 21, c("kuro", 1))
    cv.hline(6, 43, 22, c("tile", 5))
    cv.hline(6, 43, 23, c("tile", 3))
    cv.hline(6, 43, 24, c("tile", 2))
    cv.hline(6, 43, 25, c("steel", 0))
    # Level sight-gauge & status LED on upper trough left
    cv.hline(8, 12, 23, c("coolwhite", 5))
    cv.px(14, 23, c("green", 4))

    # 1E. Lower Tier: Dual UV Grow-Tubes + Bush Tomato Vines + Trough (y=26..42)
    for x in range(7, 43):
        cv.px(x, 26, c("pink", 5 if (x % 4 != 1) else 4))
        cv.px(x, 27, c("glass", 6 if (x % 4 != 2) else 4))
        cv.px(x, 28, c("navy", 3))
    cv.rect(6, 26, 7, 28, c("steel", 2))
    cv.rect(42, 26, 43, 28, c("steel", 2))

    # 5 Hydroponic Dwarf Tomato Bushes with Red/Orange Fruit Clusters (y=29..37)
    for idx, tcx in enumerate((10, 17, 24, 31, 38)):
        # Wire trellis stake behind plant
        cv.vline(tcx, 29, 37, c("steel", 3))
        for dy in range(-4, 4):
            for dx in range(-3, 4):
                if abs(dx) == 3 and abs(dy) >= 2:
                    continue
                if abs(dx) >= 2 and dy == -4:
                    continue
                px_x, px_y = tcx + dx, 33 + dy
                h = dhash(px_x, px_y, 6405 + idx)
                if abs(dx) == 3 or dy == 3 or (abs(dx) == 2 and dy == -3):
                    col = c("foliage", 1)
                elif dy <= -2 and (h & 3) == 0:
                    col = c("teal", 4)
                elif dx <= 0 and dy <= 0:
                    col = c("green", 4 if (h & 1) else 3)
                else:
                    col = c("foliage", 4 if (h & 1) else 3)
                cv.px(px_x, px_y, col)
        # Ripe heirloom cherry tomatoes (2-3 bright clusters per bush)
        cv.rect(tcx - 1, 32, tcx, 33, c("red", 4))
        cv.px(tcx - 1, 32, c("red", 5))
        cv.px(tcx + 2, 34, c("orange", 4))
        cv.px(tcx + 1, 35, c("red", 3))
        cv.px(tcx - 2, 35, c("red", 4))

    # Lower 3/4 Galvanized Nutrient Trough & Rack Plinth (x=6..43, y=37..43)
    cv.hline(6, 43, 37, c("teal", 3))
    for ncx in (10, 17, 24, 31, 38):
        cv.hline(ncx - 2, ncx + 2, 37, c("kuro", 1))
    cv.hline(6, 43, 38, c("tile", 5))
    cv.hline(6, 43, 39, c("tile", 3))
    cv.hline(6, 43, 40, c("tile", 2))
    cv.hline(6, 43, 41, c("steel", 0))
    cv.hline(8, 12, 39, c("coolwhite", 5))
    cv.px(14, 39, c("green", 4))
    # Bottom galvanized cross-apron
    cv.hline(6, 43, 42, c("steel", 3))
    cv.hline(6, 43, 43, c("steel", 0))

    # 1F. Front Slotted Galvanized Steel Uprights & Rubber Leveling Feet
    for ux in (4, 44):
        cv.vline(ux - 1 if ux == 4 else ux + 2, 8, 44, c("steel", 0))
        cv.vline(ux, 8, 44, c("steel", 5 if ux == 4 else 4))
        cv.vline(ux + 1, 8, 44, c("steel", 3 if ux == 4 else 2))
        if ux == 4:
            cv.vline(ux + 2, 10, 43, c("steel", 0))
        else:
            cv.vline(ux - 1, 10, 43, c("steel", 0))
        for sy in range(12, 43, 3):
            cv.px(ux + (1 if ux == 4 else 0), sy, c("steel", 1))
        # Wide steel footpad
        cv.rect(ux - 1, 44, ux + 2, 45, c("kuro", 1))
        cv.hline(ux - 1, ux + 2, 44, c("steel", 4))

    # 1G. Right-Side Glass Nutrient Tank, Copper Feed Manifold & Pump Plinth (x=47..60, y=12..45)
    # Feed & return manifold pipes linking tank to upper & lower troughs
    for py in (22, 38):
        cv.hline(46, 50, py, c("steel", 5))
        cv.hline(46, 50, py + 1, c("steel", 2))
        cv.hline(46, 50, py + 2, c("steel", 0))
        cv.rect(47, py - 1, 48, py + 2, c("cha", 4))  # Brass union valve
        cv.px(47, py - 1, c("cha", 6))

    # Domed galvanized tank lid + brass pressure dial (x=50..59, y=12..17)
    cv.hline(53, 56, 12, c("cha", 5))
    cv.px(54, 11, c("cha", 6))
    cv.hline(51, 58, 13, c("steel", 0))
    cv.hline(50, 59, 14, c("steel", 5))
    cv.hline(50, 59, 15, c("steel", 3))
    cv.hline(49, 60, 16, c("steel", 0))

    # Clear cylindrical acrylic/glass tank filled with bubbling emerald-teal nutrient solution (y=17..35)
    for y in range(17, 36):
        cv.px(49, y, c("glass", 0))
        cv.px(60, y, c("glass", 0))
        in_liquid = y >= 20
        for x in range(50, 60):
            if not in_liquid:
                # Upper air headspace in glass cylinder
                col = c("glass", 5 if x in (51, 52) else 3 if x < 56 else 1)
            elif y == 20:
                # Bright 3/4 meniscus ring of nutrient solution
                col = c("teal", 5 if x < 57 else 4)
            else:
                if x == 50:
                    col = c("teal", 3)
                elif x in (51, 52):
                    col = c("teal", 5 if x == 51 else 4)
                elif x in (53, 54, 55):
                    col = c("foliage", 5 if y < 27 else 4)
                elif x in (56, 57):
                    col = c("teal", 2)
                else:
                    col = c("teal", 1)
            cv.px(x, y, col)
    # Rising oxygen aeration bubbles inside nutrient column
    for bx, by in ((53, 33), (55, 31), (54, 28), (56, 26), (53, 24), (55, 22)):
        cv.px(bx, by, c("white", 6))
    # Specular vertical glass reflection streak
    cv.vline(51, 17, 34, c("glass", 6))

    # Dosing pump base housing (x=48..61, y=36..45)
    cv.hline(48, 61, 36, c("steel", 0))
    cv.rect(48, 37, 61, 44, c("steel", 0))
    cv.rect(49, 37, 60, 43, c("blue", 2))
    cv.hline(49, 60, 37, c("steel", 5))
    cv.rect(50, 39, 54, 42, c("blue", 4))
    cv.rect(51, 39, 52, 40, c("white", 6))  # Sight window (no text)
    cv.px(53, 41, c("green", 4))
    for vy in (39, 41, 43):
        cv.hline(56, 59, vy, c("steel", 4))
        cv.hline(56, 59, vy - 1, c("steel", 1))
    cv.hline(48, 61, 45, c("kuro", 0))

    return cv.to_image()


# ===========================================================================
# 2. wl-f18-in-rad-surgical-autodoc.png (64x48, 4x3, furniture)
#    Retrofitted pre-war Trauma/Rad-Purge Autodoc operating chair-bed with
#    articulated steel surgical arms, CRT vitals monitor and emerald medical
#    cross badge (green[3..4] — ZERO red-on-white cross!).
# ===========================================================================


def build_rad_surgical_autodoc(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    c = pal.c

    # 2A. Grounded 2-Step Contact Shadow under Console & Autodoc Plinth (y=42..47)
    cv.rect(3, 44, 60, 46, c("asphalt", 0))
    cv.hline(5, 58, 47, c("pavement", 0))
    cv.rect(18, 42, 58, 44, c("asphalt", 0))
    cv.hline(2, 61, 45, c("pavement", 0), only_empty=True)

    # 2B. Twin Retrofitted Rad-Purge & Chelation Serum Canisters behind Console (x=12..23, y=3..16)
    cv.vline(17, 3, 17, c("steel", 4))
    cv.vline(18, 3, 17, c("steel", 1))
    cv.hline(12, 23, 3, c("steel", 5))
    cv.hline(12, 23, 4, c("steel", 0))
    # Left canister: glowing emerald-cyan Rad-Purge fluid
    cv.rect(12, 5, 16, 14, c("glass", 0))
    cv.rect(13, 6, 15, 13, c("teal", 4))
    cv.vline(13, 6, 12, c("teal", 5))
    cv.px(13, 6, c("white", 6))
    cv.vline(15, 7, 13, c("teal", 2))
    # Right canister: amber electrolyte chelation serum (amber/gold, NOT red!)
    cv.rect(19, 5, 23, 14, c("cha", 0))
    cv.rect(20, 6, 22, 13, c("cha", 5))
    cv.vline(20, 6, 12, c("cha", 7))
    cv.px(20, 6, c("white", 6))
    cv.vline(22, 7, 13, c("cha", 3))

    # 2C. Left Pre-War CRT Vitals & Rad-Purge Control Tower (x=3..18, y=10..44)
    # 3/4 sloped cream-enamel top hood (y=10..14)
    cv.hline(5, 16, 10, c("steel", 0))
    cv.hline(4, 17, 11, c("cream", 6))
    cv.hline(4, 17, 12, c("cream", 5))
    cv.hline(3, 18, 13, c("cream", 4))
    cv.px(3, 11, c("steel", 0))
    cv.px(18, 11, c("steel", 0))
    cv.px(15, 11, c("green", 4))  # Active beacon LED
    # Main tower chassis (x=3..18, y=14..44)
    cv.rect(3, 14, 18, 44, c("steel", 0))
    cv.rect(4, 14, 17, 43, c("cream", 3))
    cv.vline(4, 14, 42, c("cream", 5))
    cv.vline(17, 14, 42, c("cream", 1))
    # Recessed green phosphor CRT vitals screen (x=5..16, y=15..25)
    cv.rect(5, 15, 16, 25, c("kuro", 0))
    cv.rect(6, 16, 15, 24, c("ink", 0))
    # Subtle phosphor scanline grid + bright ECG QRS heartbeat spike
    cv.hline(6, 15, 21, c("green", 1))
    cv.vline(10, 16, 24, c("green", 1))
    ecg_pts = [(6, 21), (7, 21), (8, 20), (9, 22), (10, 17), (11, 23), (12, 20), (13, 21), (14, 21)]
    for ex, ey in ecg_pts:
        cv.px(ex, ey, c("green", 4))
    cv.px(10, 17, c("white", 6))
    cv.px(10, 18, c("green", 5))
    cv.px(15, 17, c("green", 4))
    cv.px(15, 19, c("yellow", 4))
    cv.px(15, 22, c("teal", 4))

    # Lower control bay: analog rad-purge dial + rotary switches + power plinth
    cv.hline(4, 17, 26, c("steel", 2))
    cv.rect(6, 28, 11, 32, c("steel", 1))
    cv.rect(7, 29, 10, 31, c("white", 5))
    cv.px(8, 30, c("green", 3))
    cv.px(9, 29, c("kuro", 0))  # Crisp gauge needle, zero text
    cv.px(13, 29, c("green", 4))
    cv.px(15, 29, c("teal", 4))
    cv.px(13, 31, c("yellow", 4))
    cv.px(15, 31, c("cha", 5))
    cv.rect(6, 34, 15, 39, c("kuro", 1))
    for gy in (35, 37):
        cv.hline(7, 14, gy, c("steel", 3))
    cv.rect(3, 41, 18, 44, c("kuro", 1))
    cv.hline(4, 17, 41, c("steel", 4))
    cv.hline(3, 18, 44, c("kuro", 0))

    # Umbilical braided hoses connecting console to Autodoc bed (x=18..22, y=31..38)
    cv.line(18, 31, 22, 33, c("teal", 3))
    cv.line(18, 35, 22, 37, c("cha", 4))
    cv.line(18, 36, 22, 38, c("kuro", 0))

    # 2D. Overhead Arched Surgical Gantry, Shadowless Lamp & 2 Articulated Servo Arms
    # Dorsal steel spine arch behind head/mid-bed (x=25..53, y=3..22)
    cv.rect(25, 8, 28, 23, c("steel", 0))
    cv.vline(26, 9, 22, c("steel", 5))
    cv.vline(27, 9, 22, c("steel", 3))
    # Upper horizontal gantry boom (x=26..50, y=3..7)
    cv.rect(26, 3, 50, 7, c("steel", 0))
    cv.hline(27, 49, 4, c("coolwhite", 5))
    cv.hline(27, 49, 5, c("steel", 4))
    cv.hline(27, 49, 6, c("steel", 2))
    for gx in (30, 38, 46):
        cv.rect(gx, 4, gx + 1, 6, c("cha", 5))  # Servo shoulder joints

    # Central circular multi-lens surgical shadowless lamp (x=35..43, y=7..12)
    cv.vline(39, 7, 8, c("steel", 4))
    cv.rect(35, 9, 43, 11, c("steel", 0))
    cv.hline(36, 42, 9, c("coolwhite", 5))
    cv.hline(36, 42, 10, c("glass", 6))
    cv.hline(37, 41, 11, c("teal", 5))
    cv.px(39, 10, c("white", 6))

    # Left articulated servo arm: laser cautery / rad-scanner head (x=28..35, y=7..19)
    cv.line(30, 7, 28, 12, c("steel", 5))
    cv.line(31, 7, 29, 12, c("steel", 1))
    cv.rect(27, 12, 29, 13, c("cha", 5))  # Brass elbow joint
    cv.line(28, 13, 32, 17, c("steel", 5))
    cv.line(29, 13, 33, 17, c("steel", 0))
    cv.rect(32, 17, 34, 18, c("steel", 2))
    cv.px(33, 19, c("teal", 5))  # Cyan-emerald laser emitter tip
    cv.px(34, 19, c("green", 5))

    # Right articulated servo arm: circular bone-saw & micro-forceps (x=44..55, y=7..20)
    cv.line(47, 7, 52, 12, c("steel", 5))
    cv.line(48, 7, 53, 12, c("steel", 1))
    cv.rect(52, 12, 54, 13, c("cha", 5))  # Brass elbow joint
    cv.line(52, 14, 48, 18, c("steel", 5))
    cv.line(53, 14, 49, 18, c("steel", 0))
    # Micro circular surgical saw / forceps claw
    cv.rect(46, 17, 48, 19, c("steel", 6))
    cv.px(47, 18, c("cha", 4))
    cv.px(45, 19, c("steel", 4))
    cv.px(47, 20, c("steel", 4))

    # 2E. 3/4 Reclined Operating Chair-Bed Cushion & Headrest (x=20..60, y=17..33)
    # Inclined padded headrest on left (x=20..29, y=17..28)
    for y in range(17, 29):
        x0 = 20 + (y - 17) // 3
        x1 = 29 + (y - 17) // 3
        cv.px(x0 - 1, y, c("teal", 0))
        cv.px(x1 + 1, y, c("teal", 0))
        for x in range(x0, x1 + 1):
            if y in (17, 18):
                col = c("teal", 4)
            elif x <= x0 + 1:
                col = c("teal", 4)
            elif y in (22, 26):
                col = c("teal", 1)  # Ribbed cushion seam
            else:
                col = c("teal", 3 if x < (x0 + x1) // 2 + 1 else 2)
            cv.px(x, y, col)
    # White sterile pillow on headrest
    cv.rect(22, 19, 27, 23, c("white", 5))
    cv.hline(22, 27, 19, c("white", 6))
    cv.hline(22, 27, 23, c("coolwhite", 2))

    # Horizontal 3/4 bed mattress & sterile foot-drape (x=23..59, y=22..32)
    cv.hline(24, 58, 22, c("teal", 0))
    for y in range(23, 32):
        cv.px(22, y, c("teal", 0))
        cv.px(59, y, c("steel", 0))
        for x in range(23, 59):
            if x < 44:
                # Contoured teal-vinyl trauma cushion segments
                if y == 23:
                    col = c("teal", 4)
                elif y == 31:
                    col = c("teal", 1)
                elif x in (30, 37):
                    col = c("teal", 1)
                else:
                    col = c("teal", 3 if y < 28 else 2)
            else:
                # Crisp white sterile surgical sheet over foot section + emerald stripe
                if x in (44, 45):
                    col = c("coolwhite", 2)
                elif x in (54, 55):
                    col = c("green", 4 if y < 28 else 3)
                elif y == 23:
                    col = c("white", 6)
                elif y >= 30:
                    col = c("coolwhite", 3)
                else:
                    col = c("white", 5 if (x + y) % 5 != 0 else 4)
            cv.px(x, y, col)

    # Leather trauma restraint straps across mid-cushion (brown leather, NOT red)
    for sx in (33, 41):
        cv.vline(sx, 23, 31, c("cha", 2))
        cv.vline(sx + 1, 23, 31, c("cha", 4))
        cv.rect(sx, 26, sx + 1, 27, c("steel", 6))  # Chrome buckle

    # 2F. Heavy Enamel-White & Steel Autodoc Side Cowling + EMERALD Medical Cross (y=32..44)
    # Bed rail rim
    cv.hline(21, 60, 32, c("steel", 5))
    cv.hline(21, 60, 33, c("steel", 2))
    cv.px(20, 32, c("steel", 0))
    cv.px(60, 33, c("steel", 0))

    # Recessed hydraulic pedestal & armored enamel cowling (x=23..57, y=34..44)
    cv.rect(23, 34, 57, 43, c("steel", 0))
    cv.rect(24, 34, 56, 42, c("cream", 3))
    cv.hline(24, 56, 34, c("cream", 5))
    cv.hline(24, 56, 42, c("cream", 1))
    # Left & right hydraulic cylinder recesses
    for hx0, hx1 in ((25, 32), (48, 55)):
        cv.rect(hx0, 35, hx1, 41, c("kuro", 1))
        cv.vline(hx0 + 2, 35, 41, c("steel", 5))
        cv.vline(hx0 + 3, 35, 41, c("steel", 3))
        cv.vline(hx0 + 5, 35, 41, c("cha", 4))
        cv.hline(hx0 + 1, hx1 - 1, 38, c("steel", 4))

    # Center Beveled White Badge Panel with EMERALD Medical Cross (green[3..4] ONLY!)
    # Badge frame: x=35..45, y=34..42 (width 11, height 9 -> center at x=40, y=38)
    cv.rect(35, 34, 45, 42, c("steel", 1))
    cv.rect(36, 35, 44, 41, c("white", 6))
    cv.hline(36, 44, 41, c("coolwhite", 4))
    cv.vline(44, 35, 41, c("coolwhite", 4))
    # Symmetrical 5x5 Emerald Cross centered at (40, 38) using green[3..4] + green[5] glint
    cv.rect(39, 36, 41, 40, c("green", 3))
    cv.rect(38, 37, 42, 39, c("green", 3))
    cv.hline(38, 41, 37, c("green", 4))
    cv.vline(39, 36, 39, c("green", 4))
    cv.px(39, 36, c("green", 5))

    # Heavy bolted steel floor skids (y=43..45)
    cv.rect(21, 43, 59, 44, c("kuro", 2))
    cv.hline(21, 59, 43, c("steel", 4))
    cv.hline(21, 59, 45, c("kuro", 0))
    for bx in (24, 34, 46, 56):
        cv.px(bx, 44, c("steel", 5))

    return cv.to_image()


# ===========================================================================
# 3. wl-f18-in-warlord-scrap-throne.png (48x64, 3x4, furniture)
#    Raider Warlord Throne welded from truck exhaust pipes, V8 cylinder block
#    armrests, road-sign plates and horned beast skull crown on tire dais.
# ===========================================================================


def build_warlord_scrap_throne(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 64)
    c = pal.c

    # 3A. Grounded 2-Step Contact Shadow beneath Dual-Tire Dais (y=57..63)
    cv.fill_ellipse(
        23.5,
        59.5,
        21.5,
        3.8,
        lambda x, y, nx, ny: c("asphalt", 0) if (nx * nx + ny * ny) < 0.78 else c("pavement", 0),
    )

    # 3B. Heavy Off-Road Truck Tire & Diamond-Plate Dais Base (x=3..44, y=46..60)
    # Lower chunky rubber off-road tire (3/4 cylinder: top deck y=46..53, tread wall y=51..60)
    for y in range(51, 61):
        dy = y - 51
        rx = 20.5 - (0.8 if y >= 59 else 0.0)
        x0 = int(round(23.5 - rx))
        x1 = int(round(23.5 + rx))
        for x in range(x0, x1 + 1):
            nx = (x - 23.5) / rx
            # Deep off-road lug tread blocks every 4px around front curve
            lug = ((x + (y // 3)) % 4) in (0, 1)
            if abs(nx) > 0.92 or y == 60:
                col = c("kuro", 0)
            elif dy <= 1:
                col = c("kuro", 3 if nx < 0.2 else 2)
            elif lug:
                col = c("kuro", 3 if nx < -0.15 else 2 if nx < 0.45 else 1)
            else:
                col = c("kuro", 1 if nx < 0.3 else 0)
            cv.px(x, y, col)

    # 3/4 Top Tire Sidewall & Welded Diamond-Plate Steel Platform Deck (y=45..53)
    def _dais_top(x: int, y: int, nx: float, ny: float) -> RGBA:
        r2 = nx * nx + ny * ny
        if r2 > 0.88:
            return c("kuro", 0)
        if r2 > 0.62:
            # Rubber tire shoulder ring with bolted steel cleats
            if (x + y) % 7 == 0:
                return c("steel", 4)
            return c("kuro", 3 if ny < 0 else 2)
        # Welded diamond-plate steel deck inside tire rim
        checker = ((x % 3 == 0) and (y % 2 == 0))
        if checker:
            return c("steel", 5 if nx < 0.2 else 4)
        return c("steel", 3 if ny < 0.2 else 2)

    cv.fill_ellipse(23.5, 49.5, 20.0, 4.6, _dais_top)
    # Rusted chain & iron spikes welded to front of tire dais
    for sx in (9, 16, 24, 31, 38):
        cv.vline(sx, 53, 56, c("steel", 5 if sx < 25 else 4))
        cv.px(sx + 1, 55, c("kuro", 0))
    for cx_link in range(11, 37, 2):
        cy_link = 55 + int(round(1.5 * math.sin((cx_link - 11) / 26.0 * math.pi)))
        cv.px(cx_link, cy_link, c("cha", 4 if (cx_link % 4 == 1) else 2))

    # 3C. 6 Welded Diesel Truck Exhaust Stacks Fan-Backrest (x=8..39, y=4..38)
    # Pipes at x_centers: 10, 14, 19, 28, 33, 37 with slash-cut tops & perforated heat shields
    pipe_specs = [
        (10, 11, 35, False),
        (14, 6, 36, True),
        (19, 3, 36, False),
        (28, 3, 36, False),
        (33, 6, 36, True),
        (37, 11, 35, False),
    ]
    for px_c, y_top, y_bot, heat_blued in pipe_specs:
        # Angled slash-cut dark exhaust mouth at top
        cv.rect(px_c - 1, y_top, px_c + 1, y_top + 2, c("kuro", 0))
        cv.px(px_c - 1, y_top, c("steel", 5))
        cv.px(px_c, y_top + 1, c("ink", 0))
        for y in range(y_top + 2, y_bot + 1):
            cv.px(px_c - 2, y, c("kuro", 0))
            cv.px(px_c + 2, y, c("kuro", 0))
            # Perforated muffler heat-shield middle band
            in_shield = (y_top + 8) <= y <= (y_top + 20)
            if heat_blued and y < y_top + 10:
                c_hi, c_mid, c_sh = c("tile", 5), c("tile", 3), c("tile", 1)
            elif (y + px_c) % 9 in (0, 1):
                c_hi, c_mid, c_sh = c("cha", 5), c("cha", 3), c("cha", 1)
            else:
                c_hi, c_mid, c_sh = c("steel", 6), c("steel", 4), c("steel", 2)
            cv.px(px_c - 1, y, c_hi)
            cv.px(px_c, y, c("kuro", 1) if (in_shield and y % 2 == 0) else c_mid)
            cv.px(px_c + 1, y, c_sh)

    # 3D. Welded Road-Sign Armor Backrest & Tattered Crimson War-Cloth (x=11..36, y=17..39)
    cv.rect(11, 18, 36, 38, c("kuro", 0))
    # Left & right angled yellow-ochre hazard diamond sign plates (pure chevron stripes, ZERO text!)
    for y in range(19, 36):
        for x in range(12, 36):
            if x < 24:
                # Salvaged highway hazard plate: yellow-ochre + diagonal dark chevron bands
                stripe = ((x + y) % 5) in (0, 1)
                col = c("kuro", 1) if stripe else c("yellow", 4 if y < 28 else 3)
            else:
                # Oxidized rust-red stop/yield scrap plate (solid weathered metal + rivets, NO text!)
                h = dhash(x, y, 6431)
                col = c("aka", 4 if (h & 3) == 0 else 3) if y < 28 else c("aka", 2)
            cv.px(x, y, col)
    # Welded steel cross-brace & rivets across backrest
    cv.hline(11, 36, 26, c("steel", 4))
    cv.hline(11, 36, 27, c("steel", 1))
    for rx in (13, 18, 23, 29, 34):
        cv.px(rx, 20, c("steel", 6))
        cv.px(rx, 26, c("steel", 6))

    # 3E. Horned Wasteland Beast Skull Crown at Backrest Crest (x=5..42, y=5..22)
    # Sweeping ridged curved horns (left horn x=5..18, right horn x=29..42)
    left_horn = [(18, 12), (14, 11), (10, 9), (7, 6), (5, 4), (6, 3)]
    right_horn = [(29, 12), (33, 11), (37, 9), (40, 6), (42, 4), (41, 3)]
    for i in range(len(left_horn) - 1):
        x0, y0 = left_horn[i]
        x1, y1 = left_horn[i + 1]
        cv.line(x0, y0 - 1, x1, y1 - 1, c("soil", 0))
        cv.line(x0, y0 + 2, x1, y1 + 2, c("soil", 0))
        cv.line(x0, y0, x1, y1, c("yellow", 5 if i < 3 else 4))
        cv.line(x0, y0 + 1, x1, y1 + 1, c("cha", 4 if i < 3 else 3))
    for i in range(len(right_horn) - 1):
        x0, y0 = right_horn[i]
        x1, y1 = right_horn[i + 1]
        cv.line(x0, y0 - 1, x1, y1 - 1, c("soil", 0))
        cv.line(x0, y0 + 2, x1, y1 + 2, c("soil", 0))
        cv.line(x0, y0, x1, y1, c("yellow", 4 if i < 3 else 3))
        cv.line(x0, y0 + 1, x1, y1 + 1, c("cha", 3 if i < 3 else 2))

    # Bleached mutant beast cranium, brow ridges, dark eye sockets & jagged snout (x=18..29, y=8..22)
    cv.rect(19, 8, 28, 16, c("soil", 0))
    cv.rect(20, 9, 27, 15, c("yellow", 5))
    cv.hline(20, 27, 9, c("cream", 6))
    cv.vline(23, 9, 15, c("yellow", 3))  # Cranial suture line
    # Hollow eye sockets with menacing warm ember LED glint wired inside
    cv.rect(19, 12, 21, 14, c("ink", 0))
    cv.rect(26, 12, 28, 14, c("ink", 0))
    cv.px(20, 13, c("orange", 4))
    cv.px(27, 13, c("orange", 4))
    # Narrowed snout, nasal cavity & teeth (x=21..26, y=16..22)
    cv.rect(20, 16, 27, 21, c("soil", 0))
    cv.rect(21, 16, 26, 19, c("yellow", 4))
    cv.rect(23, 17, 24, 18, c("ink", 0))  # Nasal cavity
    for tx in (21, 23, 25):
        cv.vline(tx, 20, 21, c("cream", 5))

    # 3F. Patched Car-Seat Leather Cushion & Seat Apron (x=14..33, y=34..49)
    # 3/4 top stitched brown leather seat cushion (y=34..41)
    cv.rect(14, 34, 33, 42, c("wood", 0))
    for y in range(35, 42):
        for x in range(15, 33):
            tuft = ((x - 15) % 5 == 2) and ((y - 35) % 3 == 1)
            if tuft:
                col = c("cha", 1)
            elif y <= 36:
                col = c("cha", 5 if x < 26 else 4)
            elif y == 41:
                col = c("cha", 2)
            else:
                col = c("cha", 4 if (x + y) % 4 != 0 else 3)
            cv.px(x, y, col)
    # Heavy welded iron seat front skirt & hanging tattered crimson war-tabard (y=42..50)
    cv.rect(14, 42, 33, 48, c("kuro", 1))
    cv.hline(15, 32, 42, c("steel", 4))
    # Tattered crimson/rust cloth loin-banner draped down center of throne front
    for y in range(42, 51):
        w_half = 4 if y < 48 else (3 if y == 48 else 2)
        for x in range(24 - w_half, 24 + w_half):
            if y >= 49 and (x % 2 == 0):
                continue
            cv.px(x, y, c("maple", 4 if x < 24 else 3) if y < 48 else c("maple", 1))

    # 3G. Twin V8 Cast-Iron Cylinder Block Armrests (Left x=5..15, Right x=32..42, y=30..49)
    for is_left, ax0 in ((True, 5), (False, 32)):
        ax1 = ax0 + 10
        # 3/4 Top Cylinder Deck Bank showing 4 exposed piston bores!
        cv.rect(ax0, 30, ax1, 38, c("kuro", 0))
        cv.rect(ax0 + 1, 31, ax1 - 1, 37, c("steel", 4 if is_left else 3))
        cv.hline(ax0 + 1, ax1 - 1, 31, c("steel", 6 if is_left else 5))
        # 2x2 grid of dark cylinder bores with gleaming piston tops
        for bx in (ax0 + 2, ax0 + 6):
            for by in (32, 35):
                cv.rect(bx, by, bx + 2, by + 1, c("ink", 0))
                cv.px(bx + 1, by, c("steel", 5))
        # Cast-iron V8 engine block front/side ribs & coil-spring support column (y=38..49)
        cv.rect(ax0, 38, ax1, 48, c("kuro", 0))
        cv.rect(ax0 + 1, 39, ax1 - 1, 47, c("kuro", 2))
        # Rusted exhaust manifold stubs protruding outward
        stub_x = ax0 - 1 if is_left else ax1 + 1
        for sy in (34, 37, 40):
            cv.px(stub_x, sy, c("cha", 4))
            cv.px(stub_x, sy + 1, c("cha", 1))
        # Heavy truck suspension coil spring ribs under block
        for cy_s in (40, 42, 44, 46):
            cv.hline(ax0 + 2, ax1 - 2, cy_s, c("cha", 4 if is_left else 3))
            cv.hline(ax0 + 2, ax1 - 2, cy_s + 1, c("kuro", 0))

    return cv.to_image()


# ===========================================================================
# 4. wl-f18-in-mushroom-protein-vat.png (48x48, 3x3, furniture)
#    Cut stainless brewing vat cultivating edible glowing pale-cyan/tan cave
#    mushrooms with humidity gauge and harvest crate.
# ===========================================================================


def build_mushroom_protein_vat(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    c = pal.c

    # 4A. Grounded 2-Step Contact Shadow beneath Brewing Vat & Harvest Crate (y=41..47)
    cv.fill_ellipse(
        19.5,
        43.0,
        15.0,
        3.2,
        lambda x, y, nx, ny: c("asphalt", 0) if (nx * nx + ny * ny) < 0.78 else c("pavement", 0),
    )
    cv.rect(28, 43, 45, 46, c("asphalt", 0))
    cv.hline(30, 44, 47, c("pavement", 0))

    # 4B. Torch-Cut Stainless Steel Brewing Vat Body (cx=19.0, x=4..34, y=15..43)
    # 3 short steel I-beam legs under vat bottom
    for lx in (7, 18, 29):
        cv.rect(lx, 40, lx + 2, 44, c("kuro", 0))
        cv.vline(lx + 1, 40, 43, c("steel", 4))

    # Cylindrical brushed-stainless wall (y=18..41) with cylindrical shading & welded hoops
    vcx, vrx = 19.0, 15.0
    for y in range(18, 42):
        curve_drop = int(round(3.2 * math.sqrt(max(0.0, 1.0 - 0.0))))
        for x in range(4, 35):
            nx = (x - vcx) / vrx
            if abs(nx) > 1.0:
                continue
            y_rim_bot = 38 + int(round(3.2 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if y > y_rim_bot:
                continue
            if abs(nx) > 0.92 or y == y_rim_bot:
                col = c("steel", 0)
            elif y in (26, 35) + (tuple() if curve_drop < 0 else ()):
                # Welded horizontal stainless reinforcement bands following 3/4 cylinder curve
                band_y1 = 25 + int(round(2.4 * math.sqrt(max(0.0, 1.0 - nx * nx))))
                band_y2 = 33 + int(round(2.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
                col = c("steel", 4)
                _ = (band_y1, band_y2)
            else:
                col = c("steel", 3)

            # Compute curved hoop coordinates cleanly per column
            b1 = 25 + int(round(2.3 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            b2 = 33 + int(round(2.5 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if abs(nx) > 0.92 or y == y_rim_bot:
                col = c("steel", 0)
            elif y in (b1, b2):
                col = c("coolwhite", 5) if -0.65 < nx < -0.2 else c("steel", 5 if nx < 0.2 else 2)
            elif y in (b1 + 1, b2 + 1):
                col = c("steel", 1)
            else:
                # Cylindrical brushed stainless steel specular sheen + subtle rust/weld tint near cut rim
                h = dhash(x, y, 6441)
                if y <= 20 + int(round(2.0 * math.sqrt(max(0.0, 1.0 - nx * nx)))) and (h & 3) == 0:
                    col = c("cha", 3 if nx > 0 else 4)  # Plasma-torch heat tint along cut top edge
                elif -0.62 <= nx <= -0.32:
                    col = c("coolwhite", 5 if (h & 3) != 0 else 4)
                elif -0.82 <= nx < -0.62:
                    col = c("steel", 4)
                elif -0.32 < nx <= 0.15:
                    col = c("steel", 5 if (h & 1) else 4)
                elif 0.15 < nx <= 0.60:
                    col = c("steel", 3 if (h & 1) else 2)
                else:
                    col = c("steel", 1)
            cv.px(x, y, col)

    # 4C. 3/4 Open Torch-Cut Vat Mouth & Rich Mycelium Substrate Bed (cx=19.0, cy=18.0, rx=15, ry=4.8)
    def _substrate_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        r2 = nx * nx + ny * ny
        if r2 > 0.86:
            # Jagged torch-cut stainless steel rim + brass weld beads
            return c("cha", 4) if ((x + y) % 5 == 0) else c("steel", 5 if ny < 0 else 6)
        if r2 > 0.72:
            return c("steel", 0)
        # Damp dark compost laced with pale-cyan glowing mycelium threads
        h = dhash(x, y, 6442)
        if (h & 7) == 0:
            return c("teal", 3)
        if (h & 3) == 0:
            return c("soil", 2)
        return c("soil", 1 if ny > 0 else 0)

    cv.fill_ellipse(19.0, 18.0, 15.0, 4.8, _substrate_shader)

    # Copper misting pipe climbing left side of vat and arching over substrate
    cv.vline(3, 15, 34, c("cha", 5))
    cv.vline(4, 15, 34, c("cha", 2))
    cv.hline(4, 8, 14, c("cha", 5))
    cv.px(8, 15, c("teal", 5))  # Fine mist droplet glint

    # 4D. Cultivated Edible Pale-Cyan & Savory Tan Cave Mushroom Cluster (y=4..21)
    def _draw_cave_mushroom(
        mcx: int,
        mcy: int,
        rx: int,
        ry: int,
        stem_h: int,
        *,
        cyan_dominant: bool = False,
    ) -> None:
        # Plump cream/tan edible stalk with pale-cyan bioluminescent gill under-glow
        s_w = 1 if rx <= 3 else 2
        for sy in range(mcy + 1, mcy + stem_h + 1):
            for sx in range(mcx - s_w, mcx + s_w + 1):
                if sx in (mcx - s_w, mcx + s_w):
                    cv.px(sx, sy, c("soil", 1))
                elif sy == mcy + 1:
                    cv.px(sx, sy, c("teal", 4))  # Glowing cyan gill shadow on top of stalk
                else:
                    cv.px(sx, sy, c("cream", 5 if sx <= mcx else 3))

        # Sculpted 3/4 domed mushroom cap: crisp dark separation contour + tan/cyan dome
        for dy in range(-ry, 2):
            for dx in range(-rx, rx + 1):
                nx = dx / max(1.0, float(rx))
                ny = dy / max(1.0, float(ry))
                if dy <= 0 and (nx * nx + ny * ny) > 1.08:
                    continue
                if dy == 1 and abs(dx) >= rx:
                    continue
                px_x, px_y = mcx + dx, mcy + dy
                edge = (dy == -ry) or (abs(dx) == rx) or (nx * nx + ny * ny > 0.74)
                if dy == 1:
                    # Glowing bioluminescent pale-cyan gill rim underneath cap!
                    col = c("teal", 1) if abs(dx) == rx - 1 else (c("glass", 6) if abs(dx) <= rx // 2 else c("teal", 5))
                elif edge and dy < 0:
                    col = c("soil", 0) if not cyan_dominant else c("teal", 0)
                elif dy == 0 and abs(dx) == rx:
                    col = c("soil", 0) if not cyan_dominant else c("teal", 0)
                elif dy == 0:
                    col = c("teal", 5 if dx <= 0 else 4)
                elif cyan_dominant:
                    if dx <= -1 and dy <= -1:
                        col = c("glass", 6)
                    else:
                        col = c("teal", 5 if (dx + dy) % 2 == 0 else 3)
                else:
                    # Savory golden-tan dome with glowing cyan-mint bioluminescent flecks
                    if dx == 0 and dy == -ry + 1:
                        col = c("glass", 6)
                    elif dx <= -1 and dy <= -1:
                        col = c("cedar", 6)
                    elif dx <= 1 and dy <= 0:
                        col = c("cha", 6)
                    else:
                        col = c("cha", 4 if dy < 0 else 3)
                cv.px(px_x, px_y, col)

    # Back-to-front painter's order of 7 cultivated cave mushrooms inside vat
    _draw_cave_mushroom(15, 11, 4, 3, 6, cyan_dominant=False)
    _draw_cave_mushroom(24, 10, 5, 4, 7, cyan_dominant=False)
    _draw_cave_mushroom(10, 14, 3, 2, 5, cyan_dominant=True)
    _draw_cave_mushroom(29, 14, 3, 2, 5, cyan_dominant=True)
    _draw_cave_mushroom(19, 8, 5, 4, 9, cyan_dominant=False)
    _draw_cave_mushroom(14, 16, 4, 3, 4, cyan_dominant=True)
    _draw_cave_mushroom(24, 16, 4, 3, 4, cyan_dominant=False)
    # Tiny glowing pale-cyan spore pins & front stainless rim overlap at y=21..22
    for px_pin, py_pin in ((9, 18), (18, 19), (28, 19), (21, 18)):
        cv.px(px_pin, py_pin, c("glass", 6))
        cv.px(px_pin, py_pin + 1, c("teal", 4))
    # Re-assert front-most cut stainless lip so mushrooms clearly emerge from INSIDE the vat
    for x in range(6, 33):
        nx = (x - 19.0) / 15.0
        fy = 18 + int(round(4.4 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        cv.px(x, fy, c("steel", 6 if nx < 0.2 else 4))
        cv.px(x, fy + 1, c("steel", 0))

    # 4E. Front Brass-Rimmed Humidity Hygrometer Gauge & Drain Spigot on Vat (y=26..39)
    # Circular brass humidity gauge centered at (17, 30), radius 4 (ZERO text/numbers!)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            r2 = dx * dx + dy * dy
            if r2 > 18:
                continue
            gx, gy = 17 + dx, 30 + dy
            if r2 >= 11:
                col = c("cha", 0) if r2 > 15 else c("cha", 5 if (dx + dy) < 0 else 3)
            else:
                col = c("white", 6 if dy <= 0 else 4)
            cv.px(gx, gy, col)
    # Green/cyan optimal humidity arc + dark gauge pointer needle
    cv.px(18, 28, c("teal", 4))
    cv.px(19, 29, c("green", 4))
    cv.px(17, 30, c("kuro", 0))
    cv.px(18, 29, c("kuro", 0))
    # Brass condensate drain valve spigot on lower left-front (x=9..12, y=36..39)
    cv.rect(9, 36, 11, 38, c("cha", 4))
    cv.hline(9, 11, 35, c("red", 4))  # Small round valve wheel
    cv.px(10, 39, c("teal", 5))

    # 4F. Foreground Slatted Wooden Harvest Crate Heaped with Cave Mushrooms (x=28..45, y=28..45)
    # Harvested mushrooms heaped inside crate top (y=26..33)
    cv.rect(29, 30, 44, 34, c("wood", 0))
    _draw_cave_mushroom(33, 29, 3, 2, 3, cyan_dominant=False)
    _draw_cave_mushroom(40, 29, 3, 2, 3, cyan_dominant=True)
    _draw_cave_mushroom(37, 31, 3, 2, 2, cyan_dominant=False)

    # 3/4 slatted wooden crate front & right-angled side (x=28..45, y=32..45)
    cv.rect(28, 32, 45, 45, c("wood", 0))
    # Crate top lip
    cv.hline(29, 44, 32, c("cedar", 5))
    cv.hline(29, 41, 33, c("cedar", 6))
    cv.hline(42, 44, 33, c("cedar", 4))
    # 3 horizontal crate slats with dark air gaps showing cyan mushroom glow inside
    for sy in (35, 39, 43):
        cv.hline(29, 41, sy, c("cha", 5))
        cv.hline(29, 41, sy + 1, c("cha", 4))
        cv.hline(42, 44, sy, c("cha", 3))
        cv.hline(42, 44, sy + 1, c("cha", 2))
        if sy < 43:
            cv.hline(30, 40, sy + 2, c("wood", 0))
            cv.px(33, sy + 2, c("teal", 4))
            cv.px(38, sy + 2, c("cedar", 4))
    # Vertical steel corner Reinforcements on crate
    for cx_post in (29, 41, 44):
        cv.vline(cx_post, 33, 44, c("steel", 4 if cx_post < 44 else 2))
        cv.px(cx_post, 35, c("kuro", 0))
        cv.px(cx_post, 43, c("kuro", 0))

    return cv.to_image()


# ===========================================================================
# 5. wl-f18-in-salvage-electronics-desk.png (64x48, 4x3, furniture)
#    Tinkerer workbench cluttered with green CRT oscilloscope, soldering iron,
#    circuit boards, copper wire spools and magnifying lamp.
# ===========================================================================


def build_salvage_electronics_desk(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    c = pal.c

    # 5A. Grounded 2-Step Contact Shadow beneath Workbench Legs & Under-Shelf (y=43..47)
    cv.rect(3, 44, 60, 46, c("asphalt", 0))
    cv.hline(5, 58, 47, c("pavement", 0))
    cv.hline(2, 61, 45, c("pavement", 0), only_empty=True)

    # 5B. Heavy Angle-Iron Legs, Under-Desk Shelf, Car Battery & Parts Bins (y=31..45)
    # Rear legs & dark knee-space shadow
    cv.rect(7, 32, 56, 42, c("ink", 0))
    cv.rect(7, 39, 56, 41, c("steel", 2))  # Steel lower shelf bar
    cv.hline(7, 56, 39, c("steel", 4))

    # Left under-shelf: salvaged 12V lead-acid car battery with red/blue terminals (x=10..21, y=34..42)
    cv.rect(10, 34, 21, 42, c("kuro", 0))
    cv.rect(11, 35, 20, 41, c("kuro", 2))
    cv.hline(11, 20, 35, c("kuro", 4))
    cv.rect(12, 34, 13, 35, c("red", 4))   # Positive terminal cap
    cv.rect(18, 34, 19, 35, c("blue", 4))  # Negative terminal cap
    cv.rect(13, 37, 18, 40, c("yellow", 4))  # Hazard voltage label block (zero text!)
    cv.px(15, 38, c("kuro", 0))
    cv.px(16, 39, c("kuro", 0))

    # Right under-shelf: stacked salvage plastic component bins & coiled cable (x=39..53, y=34..42)
    cv.rect(39, 35, 45, 41, c("kuro", 0))
    cv.rect(40, 36, 44, 40, c("orange", 4))
    cv.hline(40, 44, 36, c("orange", 5))
    cv.rect(46, 35, 53, 41, c("kuro", 0))
    cv.rect(47, 36, 52, 40, c("teal", 3))
    cv.hline(47, 52, 36, c("teal", 5))

    # Front Heavy Angle-Iron Legs (left x=4..7, right x=56..59, y=32..45)
    for lx in (4, 56):
        cv.rect(lx, 32, lx + 3, 45, c("steel", 0))
        cv.vline(lx + 1, 32, 44, c("steel", 5 if lx == 4 else 4))
        cv.vline(lx + 2, 32, 44, c("steel", 3 if lx == 4 else 2))
        for ry in (34, 38, 42):
            cv.px(lx + 1, ry, c("steel", 1))
        cv.hline(lx - 1, lx + 4, 44, c("kuro", 2))
        cv.hline(lx - 1, lx + 4, 45, c("kuro", 0))

    # 5C. Scarred Salvaged Plank Tabletop, ESD Mat & Riveted Steel Front Apron (x=2..61, y=18..33)
    # 3/4 Top Plank Surface (x=3..60, y=18..28)
    for y in range(18, 29):
        inset = max(0, (26 - y) // 3)
        x0, x1 = 3 + inset, 60 - inset
        cv.px(x0 - 1, y, c("wood", 0))
        cv.px(x1 + 1, y, c("wood", 0))
        for x in range(x0, x1 + 1):
            h = dhash(x, y, 6451)
            if y in (21, 25):
                col = c("floorwood", 2)  # Horizontal plank seam
            elif 23 <= x <= 44 and 20 <= y <= 27:
                # Anti-static dark-teal ESD soldering mat in center workspace
                if x in (23, 44) or y in (20, 27):
                    col = c("teal", 3)
                else:
                    col = c("teal", 1 if (h & 3) == 0 else 0)
            else:
                # Warm oiled salvage timber with illuminated zone under magnifying lamp (x=38..52)
                lit = 36 <= x <= 53 and y >= 20
                if lit:
                    col = c("floorwood", 5 if (h & 3) != 0 else 4)
                else:
                    col = c("floorwood", 4 if (h & 1) else 3)
            cv.px(x, y, col)

    # Riveted Steel Front Edge Apron & Center Tool Drawer (x=2..61, y=29..33)
    cv.rect(2, 29, 61, 33, c("steel", 0))
    cv.hline(3, 60, 29, c("steel", 5))
    cv.hline(3, 60, 30, c("steel", 4))
    cv.hline(3, 60, 31, c("steel", 2))
    cv.hline(3, 60, 32, c("steel", 1))
    for rx in (6, 15, 48, 57):
        cv.px(rx, 30, c("coolwhite", 5))
    # Center shallow tweezers/multimeter drawer face
    cv.rect(24, 30, 39, 32, c("tile", 2))
    cv.hline(29, 34, 31, c("steel", 6))

    # 5D. Green CRT Oscilloscope on Left Bench (x=6..23, y=6..23)
    # 3/4 Top Vented Olive-Steel Instrument Housing (y=6..10)
    cv.hline(8, 21, 6, c("steel", 0))
    for y in range(7, 11):
        ix0 = 7 if y < 9 else 6
        ix1 = 22 if y < 9 else 23
        cv.px(ix0 - 1, y, c("steel", 0))
        cv.px(ix1 + 1, y, c("steel", 0))
        for x in range(ix0, ix1 + 1):
            cv.px(x, y, c("moss", 4 if y == 7 else 3))
    for vx in (9, 12, 15, 18):
        cv.hline(vx, vx + 1, 8, c("moss", 1))

    # Oscilloscope Front Bezel, Phosphor Waveform CRT & Rotary Dials (x=6..23, y=11..23)
    cv.rect(6, 11, 23, 23, c("steel", 0))
    cv.rect(7, 11, 22, 22, c("steel", 3))
    cv.hline(7, 22, 11, c("steel", 5))
    # Dark phosphor CRT screen (x=8..17, y=13..21)
    cv.rect(8, 12, 17, 21, c("kuro", 0))
    cv.rect(9, 13, 16, 20, c("ink", 0))
    cv.hline(9, 16, 17, c("green", 1))
    cv.vline(12, 13, 20, c("green", 1))
    # Crisp continuous glowing green sine-wave trace across phosphor CRT
    wave_pts = [
        (9, 17),
        (10, 15),
        (10, 16),
        (11, 14),
        (12, 16),
        (12, 17),
        (13, 19),
        (13, 18),
        (14, 18),
        (15, 16),
        (15, 15),
        (16, 16),
    ]
    for wx, wy in wave_pts:
        cv.px(wx, wy, c("green", 4))
    cv.px(11, 14, c("white", 6))
    cv.px(15, 15, c("green", 5))
    # Right-column rotary knobs & BNC jack
    for ky in (13, 16, 19):
        cv.px(19, ky, c("steel", 6))
        cv.px(21, ky, c("steel", 5))
    cv.px(19, 21, c("green", 4))
    cv.px(21, 21, c("orange", 4))
    # Probe test lead snaking from BNC jack onto circuit board
    cv.line(21, 22, 26, 24, c("kuro", 0))
    cv.px(26, 24, c("red", 4))

    # 5E. Etched Circuit Boards, Soldering Station & Hot Soldering Iron (x=25..44, y=15..27)
    # Compact blue-steel temperature-controlled soldering station at rear-center (x=25..32, y=14..20)
    cv.rect(25, 14, 32, 20, c("steel", 0))
    cv.hline(26, 31, 14, c("tile", 5))
    cv.rect(26, 15, 31, 19, c("tile", 3))
    cv.rect(27, 16, 29, 17, c("ink", 0))
    cv.px(28, 16, c("green", 4))
    cv.px(30, 18, c("orange", 4))

    # Green PCB motherboard on ESD mat (x=26..39, y=21..26) with copper traces, IC chips & caps
    cv.rect(26, 21, 39, 26, c("foliage", 1))
    cv.rect(27, 22, 38, 25, c("green", 2))
    # Gold/copper etched edge connector & traces
    cv.hline(27, 38, 25, c("yellow", 5))
    cv.hline(28, 33, 23, c("cha", 6))
    # Dual-inline black IC chip + blue/orange electrolytic capacitors
    cv.rect(29, 22, 32, 23, c("kuro", 0))
    cv.px(35, 22, c("blue", 4))
    cv.px(37, 23, c("orange", 4))
    # Secondary small daughterboard on right (x=40..44, y=23..26)
    cv.rect(40, 23, 44, 26, c("teal", 3))
    cv.px(42, 24, c("cha", 6))

    # Angled Pencil Soldering Iron resting on stand / touching solder joint (x=34..42, y=17..24)
    cv.line(39, 18, 36, 21, c("orange", 4))  # Insulated orange handle
    cv.line(40, 18, 37, 21, c("orange", 5))
    cv.line(36, 21, 34, 23, c("steel", 6))   # Hot stainless barrel & tip
    cv.px(34, 23, c("white", 6))             # Bright molten solder spark glint!
    cv.px(34, 21, c("coolwhite", 4))         # Tiny wisp of rosin flux smoke
    cv.px(35, 19, c("coolwhite", 5))

    # 5F. Twin Copper Wire Spools & Articulated Magnifying Ring-Lamp (x=44..59, y=3..27)
    # 2 upright spools wound with gleaming copper & red hookup wire (x=45..53, y=18..26)
    for sx, wire_ramp in ((45, "cha"), (50, "red")):
        cv.rect(sx, 19, sx + 3, 25, c("wood", 0))
        cv.hline(sx, sx + 3, 19, c("cedar", 5))  # Top wooden spool flange
        cv.hline(sx, sx + 3, 25, c("cedar", 3))  # Bottom spool flange
        cv.rect(sx + 1, 20, sx + 2, 24, c(wire_ramp, 5 if wire_ramp == "cha" else 4))
        cv.vline(sx + 1, 20, 24, c("cha", 6) if wire_ramp == "cha" else c("orange", 4))

    # Articulated Swing-Arm Magnifying Lamp clamped to right rear corner (x=40..59, y=3..21)
    # Desk clamp at (56..58, 17..21)
    cv.rect(56, 17, 58, 21, c("steel", 1))
    cv.px(57, 18, c("steel", 5))
    # Lower & upper spring-balanced pantograph steel arms
    cv.line(57, 17, 59, 10, c("steel", 5))
    cv.line(56, 17, 58, 10, c("steel", 1))
    cv.rect(57, 9, 59, 10, c("cha", 5))  # Elbow tension knob
    cv.line(58, 9, 49, 4, c("steel", 6))
    cv.line(58, 10, 49, 5, c("steel", 2))
    # Circular fluorescent magnifying lens head hovering at (40..50, y=4..10)
    cv.fill_ellipse(
        45.0,
        7.0,
        5.2,
        3.2,
        lambda x, y, nx, ny: (
            c("steel", 0)
            if (nx * nx + ny * ny) > 0.80
            else c("white", 6)
            if (nx * nx + ny * ny) > 0.45
            else c("glass", 6 if nx + ny < 0 else 4)
        ),
    )

    return cv.to_image()


# ===========================================================================
# 6. wl-f18-in-tire-chandelier-hang.png (48x48, 3x3, furniture, hang: true)
#    Hanging Raider Chandelier made from a chain-suspended truck tire rim
#    rigged with 5 glowing filament cage bulbs and scrap blades.
#    ("hang": true -> suspended ceiling fixture, ZERO floor shadow!)
# ===========================================================================


def _draw_cage_bulb(cv: PixelCanvas, pal: PaletteBank, bcx: int, bcy: int, *, large: bool = False) -> None:
    """Draw a rusted brass socket + warm glowing filament bulb inside a dark wire guard cage."""
    c = pal.c
    # Brass/rusted lamp socket collar & porcelain insulator ring at top (bcy - 2 .. bcy - 1)
    cv.hline(bcx - 1, bcx + 1, bcy - 3, c("kuro", 0))
    cv.rect(bcx - 1, bcy - 2, bcx + 1, bcy - 1, c("cha", 4))
    cv.px(bcx - 1, bcy - 2, c("cha", 6))
    cv.px(bcx + 1, bcy - 1, c("cha", 1))
    cv.px(bcx - 2, bcy - 1, c("kuro", 0))
    cv.px(bcx + 2, bcy - 1, c("kuro", 0))

    # Glowing glass bulb core + contiguous protective wire cage ribs (zero detached dust pixels!)
    h_bulb = 4 if large else 3
    for dy in range(0, h_bulb + 1):
        w_half = 2 if dy <= h_bulb - 1 else 1
        for dx in range(-w_half, w_half + 1):
            px_x, px_y = bcx + dx, bcy + dy
            if abs(dx) == 2:
                # Contiguous iron wire guard ribs catching warm incandescent amber light
                col = c("kuro", 0) if dy in (0, h_bulb - 1) else (c("cha", 3) if dy % 2 == 1 else c("orange", 4))
            elif dx == 0 and dy in (1, 2):
                # Incandescent white-hot vertical tungsten filament!
                col = c("white", 6) if dy == 1 else c("yellow", 5)
            elif abs(dx) <= 1 and dy == 0:
                col = c("yellow", 5)
            elif dy == h_bulb:
                col = c("orange", 4 if dx == 0 else 3)
            else:
                col = c("orange", 5 if dy <= 2 else 4)
            cv.px(px_x, px_y, col)
    # Protective wire cage bottom ring & finial hook
    cv.hline(bcx - 1, bcx + 1, bcy + h_bulb + 1, c("kuro", 0))
    cv.px(bcx, bcy + h_bulb + 1, c("cha", 3))
    if large:
        cv.px(bcx, bcy + h_bulb + 2, c("kuro", 0))


def _draw_serrated_cleaver_blade(
    cv: PixelCanvas,
    pal: PaletteBank,
    anchor_x: int,
    anchor_y: int,
    lean: int,
    length: int,
) -> None:
    """Draw a wide serrated Raider scrap machete/saw-fin welded below the tire rim."""
    c = pal.c
    for step in range(length):
        by = anchor_y + step
        bx = anchor_x + (step * lean) // max(1, length - 1)
        w_blade = 2 if step < length - 2 else 1
        # Dark steel spine + honed bright serrated edge + rust stains
        if lean <= 0:
            cv.px(bx - w_blade, by, c("kuro", 0))
            cv.px(bx - w_blade + 1, by, c("coolwhite", 5) if step % 2 == 1 else c("steel", 5))
            cv.px(bx, by, c("cha", 3) if step < 2 else c("steel", 3))
            cv.px(bx + 1, by, c("kuro", 0))
        else:
            cv.px(bx - 1, by, c("kuro", 0))
            cv.px(bx, by, c("cha", 3) if step < 2 else c("steel", 3))
            cv.px(bx + w_blade - 1, by, c("coolwhite", 5) if step % 2 == 1 else c("steel", 5))
            cv.px(bx + w_blade, by, c("kuro", 0))
    # Welded bolt plate at tire rim root
    cv.px(anchor_x, anchor_y, c("cha", 5))


def build_tire_chandelier_hang(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    c = pal.c

    # 6A. Bolted Ceiling Canopy Plate, Romex Power Cord & 3 Heavy Suspension Chains (y=0..22)
    cv.hline(19, 28, 0, c("kuro", 0))
    cv.hline(18, 29, 1, c("steel", 4))
    cv.hline(19, 28, 2, c("steel", 2))
    cv.hline(20, 27, 3, c("kuro", 0))
    cv.px(20, 1, c("steel", 6))
    cv.px(27, 1, c("steel", 6))
    # Central iron swivel shackle (x=22..25, y=4..6)
    cv.rect(22, 4, 25, 6, c("kuro", 1))
    cv.rect(23, 4, 24, 5, c("steel", 5))

    # 3 Heavy Alternating-Link Rusted Iron Chains fanning to Tire Rim (left, back-center, right)
    chain_targets = [(10, 20), (24, 17), (37, 20)]
    for tx, ty in chain_targets:
        steps = max(abs(tx - 23), abs(ty - 6))
        for s in range(steps + 1):
            t = s / float(max(1, steps))
            lx = int(round(23.5 + (tx - 23.5) * t))
            ly = int(round(6.0 + (ty - 6.0) * t))
            open_link = (s % 3) == 1
            cv.px(lx, ly, c("steel", 4) if open_link else c("kuro", 1))
            cv.px(lx + (1 if tx >= 24 else -1), ly, c("cha", 2) if open_link else c("kuro", 0))

    # Braided insulated copper power cable spiraling down to central hub junction box
    for y in range(6, 24):
        wx = 23 + int(round(1.4 * math.sin(y * 0.7)))
        cv.px(wx, y, c("cha", 4 if (y % 2 == 0) else 2))

    # 6B. Back Half of 3/4 Suspended Heavy Truck Tire & Steel Wheel Rim (cy=25.0, rx=18.0, ry=8.0)
    rcx, rcy, rx, ry = 23.5, 25.0, 18.0, 8.0

    # Back radial scrap saw-tooth blades protruding behind upper rim
    for bx in (13, 20, 27, 34):
        cv.line(bx, 16, bx + (-1 if bx < 24 else 1), 13, c("steel", 4))
        cv.px(bx, 15, c("cha", 3))

    # Back half of rubber truck tire & inner steel wheel dish (y=16..26)
    for y in range(16, 26):
        for x in range(4, 44):
            nx = (x - rcx) / rx
            ny = (y - rcy) / ry
            r2 = nx * nx + ny * ny
            if ny > 0.05 or r2 > 1.06 or r2 < 0.30:
                continue
            if r2 > 0.90:
                col = c("kuro", 0)
            elif r2 > 0.62:
                # Chunky rubber tire upper tread shoulder
                lug = ((x + y) % 4) in (0, 1)
                col = c("kuro", 3 if lug else 2)
            elif r2 > 0.52:
                col = c("kuro", 0)
            else:
                # Rusted deep-dish steel truck rim flange
                col = c("cha", 3) if (x % 5 == 0) else c("steel", 3 if nx < 0 else 2)
            cv.px(x, y, col)

    # 2 Upper-Back Glowing Filament Cage Bulbs rigged on brackets (angles ~215° and ~325°)
    _draw_cage_bulb(cv, pal, 9, 19, large=False)
    _draw_cage_bulb(cv, pal, 38, 19, large=False)

    # 6C. Central 5-Lug Steel Wheel Hub, Wiring Junction Box & Spokes (x=13..34, y=22..29)
    for sx, sy in ((13, 24), (34, 24), (15, 28), (32, 28), (24, 20)):
        cv.line(23, 25, sx, sy, c("steel", 3))
        cv.line(24, 26, sx, sy + 1, c("kuro", 0))
    # Rusted steel wheel hub + spliced junction cap + hanging center chain drop
    cv.fill_ellipse(
        23.5,
        25.5,
        4.6,
        2.6,
        lambda x, y, nx, ny: (
            c("kuro", 0)
            if (nx * nx + ny * ny) > 0.78
            else c("cha", 5)
            if (abs(x - 23) <= 1 and abs(y - 25) <= 1)
            else c("steel", 4 if ny < 0 else 2)
        ),
    )

    # 6D. Front Half of 3/4 Truck Tire Wall, Tread Blocks & Welded Raider Scrap Blades (y=25..38)
    for y in range(25, 36):
        for x in range(4, 44):
            nx = (x - rcx) / rx
            ny = (y - rcy) / ry
            # Front 3/4 tire has 3px vertical sidewall thickness below the ellipse curve
            y_curve = rcy + ry * math.sqrt(max(0.0, 1.0 - nx * nx))
            if abs(nx) > 1.02:
                continue
            # Top visible front rim & rubber bead (between inner rim r=0.55 and outer r=1.0)
            r2 = nx * nx + ny * ny
            if ny >= -0.05 and 0.50 <= r2 <= 1.02:
                if r2 < 0.62:
                    col = c("steel", 5 if nx < 0.1 else 3)
                elif r2 > 0.92:
                    col = c("kuro", 0)
                else:
                    col = c("kuro", 4 if nx < 0.0 else 3)
                cv.px(x, y, col)
            elif y_curve < y <= y_curve + 3.4 and abs(nx) <= 1.0:
                # Vertical front tire tread wall with molded lug notches
                lug = (x % 4) in (0, 1)
                if y >= y_curve + 2.5 or abs(nx) > 0.95:
                    col = c("kuro", 0)
                elif lug:
                    col = c("kuro", 3 if nx < 0.1 else 2)
                else:
                    col = c("kuro", 1)
                cv.px(x, y, col)

    # Menacing Raider Serrated Scrap Cleaver-Blades & Saw-Fins bolted under front/side rim!
    _draw_serrated_cleaver_blade(cv, pal, 10, 31, -2, 7)
    _draw_serrated_cleaver_blade(cv, pal, 16, 34, -1, 8)
    _draw_serrated_cleaver_blade(cv, pal, 31, 34, +1, 8)
    _draw_serrated_cleaver_blade(cv, pal, 37, 31, +2, 7)

    # Warm bulb rim-light glints kissing nearby rubber tread & steel spokes
    for gx, gy in ((11, 23), (36, 23), (7, 27), (40, 27), (22, 35), (26, 35)):
        cv.px(gx, gy, c("cha", 5))

    # 6E. 3 Foreground & Flank Glowing Filament Cage Bulbs (= 5 Total Distinct Cage Bulbs!)
    # Outrigger iron brackets on far left (x=4) & far right (x=43), plus front-center drop (x=24)
    cv.hline(4, 7, 24, c("kuro", 0))
    cv.hline(4, 7, 25, c("steel", 4))
    cv.hline(40, 43, 24, c("kuro", 0))
    cv.hline(40, 43, 25, c("steel", 3))
    _draw_cage_bulb(cv, pal, 4, 28, large=False)
    _draw_cage_bulb(cv, pal, 43, 28, large=False)
    # Prominent center-front drop cage bulb hanging on short chain at (24, 38)
    cv.vline(23, 35, 36, c("kuro", 0))
    cv.vline(24, 35, 36, c("steel", 4))
    _draw_cage_bulb(cv, pal, 24, 39, large=True)

    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("wl-f18-in-uv-hydroponic-planter.png", (64, 48), build_uv_hydroponic_planter),
    ("wl-f18-in-rad-surgical-autodoc.png", (64, 48), build_rad_surgical_autodoc),
    ("wl-f18-in-warlord-scrap-throne.png", (48, 64), build_warlord_scrap_throne),
    ("wl-f18-in-mushroom-protein-vat.png", (48, 48), build_mushroom_protein_vat),
    ("wl-f18-in-salvage-electronics-desk.png", (64, 48), build_salvage_electronics_desk),
    ("wl-f18-in-tire-chandelier-hang.png", (48, 48), build_tire_chandelier_hang),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f64_wasteland_interiors_c_") as tmp:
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
            print(f"F64 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F64 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F64 Wasteland-Ruins Indoor Greenhouse, Clinic & Raider Furniture C (6 PNGs)"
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
        help="Locked JSON palette path (wasteland-ruins.json)",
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
