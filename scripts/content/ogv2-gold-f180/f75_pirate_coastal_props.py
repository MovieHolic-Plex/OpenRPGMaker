#!/usr/bin/env python3
"""F75 — Authentic object-gen-v2 Gold Standard Pirate-Isles Coastal Cannons, Palms & Smuggler Props.

Produces ONLY these 5 strict 3/4 top-down pixel-art sprites for `pirate-isles`:
  1. pi-f18-prop-coastal-cannon-battery.png   (4x3 = 64x48px, type: "prop")
     Coral-Limestone Parapet Naval Cannon Battery — heavy cast-iron 24-pounder
     cannon on wheeled teak carriage, pyramid of iron cannonballs, powder keg & ramrod.
  2. pi-f18-tree-twin-coconut-palm-hammock.png (5x5 = 80x80px, type: "prop")
     Twin Curved Tropical Coconut Palm Trees slung with a woven rope pirate hammock,
     green/brown coconuts & beached sea-star shell.
  3. pi-f18-prop-buried-treasure-dig-site.png (4x3 = 64x48px, type: "prop")
     Dug-Up Sandy Cove Pit revealing a half-unearthed brass-bound Spanish Doubloon
     Chest overflowing with gold coins, ruby chalice, shovel & skull lantern.
  4. pi-f18-prop-rum-smuggler-market-stall.png (4x3 = 64x48px, type: "prop")
     Striped Crimson-and-Canvas Port Market Stall stacked with oak rum casks,
     netted glass demijohns, spiced fruit crate & perched colorful macaw parrot (zero text).
  5. pi-f18-prop-harbor-bell-gallows-post.png (3x4 = 48x64px, type: "prop")
     Salt-Weathered Ship-Mast Harbor Watch Post suspending a gleaming brass ship's
     warning bell, coiled hawser & iron cage lantern.

Strict Art & Engineering Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/pirate-isles.json`
    (pv=0, av=0, #000000=0).
  - Zero text/letters/digits anywhere on any sprite.
  - Material-colored [0] ramp contours (`kuro[0]`, `steel[0]`, `wood[0]`,
    `darkwood[0]`, `cream[0]`, `foliage[0]`, `red[0]`, `cha[0]`, `soil[0]`).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "pirate-isles" / "ogv2-f180" / "pieces"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Binary-Alpha 3/4 Pirate-Isles Pixel Canvas
# ===========================================================================


class PaletteBank:
    """Typed ramp lookup around pirate-isles.json returning exact opaque RGBA colors."""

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
    """Integer-grid RGBA pixel canvas with crisp binary-alpha 3/4 coastal helpers."""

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

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, brush: int = 1) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            if brush <= 1:
                self.px(x, y, color)
            else:
                r = brush // 2
                self.rect(x - r, y - r, x + brush - 1 - r, y + brush - 1 - r, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, color: RGBA, *, only_empty: bool = False) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, color, only_empty=only_empty)

    def poly(self, pts: list[tuple[float, float]], color: RGBA, *, only_empty: bool = False) -> None:
        if len(pts) < 3:
            return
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
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.px(x, y, color, only_empty=only_empty)

    def shadow_base(self, cx: float, cy: float, rx: float, ry: float, outer: RGBA, inner: RGBA) -> None:
        self.ellipse(cx, cy, rx, ry, outer, only_empty=True)
        self.ellipse(cx - 0.5, cy - 0.5, max(1.5, rx - 2.0), max(1.0, ry - 1.0), inner, only_empty=False)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# Sprite 1 — pi-f18-prop-coastal-cannon-battery.png (64x48px, 4x3 prop)
# Coral-Limestone Parapet Naval Cannon Battery: heavy cast-iron 24-pounder
# cannon on wheeled teak carriage, pyramid of iron cannonballs, powder keg & ramrod
# ===========================================================================


def _draw_battery_parapet_and_gun_deck(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asph = pal.ramp("asphalt")
    cream = pal.ramp("cream")
    kinari = pal.ramp("kinari")
    stone = pal.ramp("stone")
    moss = pal.ramp("moss")
    wood = pal.ramp("wood")
    floor = pal.ramp("floorwood")
    kuro = pal.ramp("kuro")

    # Grounded 2-tone coastal battery contact shadow
    cv.shadow_base(32.5, 41.5, 29.5, 5.2, asph[1], ink[0])
    cv.ellipse(50.0, 39.5, 11.5, 4.8, ink[0])

    # 3/4 Timber & Flagstone Gun Recoil Platform (x=5..58, y=24..43)
    cv.poly([(7, 25), (53, 25), (59, 39), (4, 39)], floor[3])
    cv.poly([(4, 39), (59, 39), (58, 43), (5, 43)], wood[2])
    cv.hline(5, 58, 39, floor[4])
    cv.hline(5, 58, 43, wood[0])
    cv.vline(4, 38, 42, wood[0])
    cv.vline(59, 38, 42, wood[0])

    # Recoil deck plank seams, grain highlights & iron deck nails
    for py in (28, 31, 34, 37):
        x_l = 6 - (py - 25) // 6
        x_r = 54 + (py - 25) // 3
        cv.hline(x_l, x_r, py, wood[2])
        cv.hline(x_l + 1, x_r - 2, py + 1, floor[4] if py < 35 else floor[2])
    for gx in (13, 24, 35, 46):
        cv.vline(gx, 26, 38, wood[2])
        cv.px(gx + 1, 30, kuro[1])
        cv.px(gx + 1, 36, kuro[1])
    # Front timber curb joints
    for jx in (14, 26, 38, 50):
        cv.vline(jx, 40, 42, wood[0])
        cv.px(jx + 1, 40, floor[5])

    # Coral-Limestone Fortified Parapet Wall across North/Left (x=3..51, y=5..26)
    # Left bastion merlon (x=3..18, y=6..26) + Embrasure throat (x=19..34) + Right merlon (x=35..51, y=6..26)
    # Left Merlon 3/4 Top Plane (y=6..14)
    cv.poly([(5, 6), (19, 6), (18, 14), (3, 14)], cream[5])
    cv.hline(5, 18, 7, cream[6])
    cv.hline(4, 18, 13, cream[4])
    cv.line(5, 6, 3, 14, cream[0])
    cv.hline(5, 19, 6, cream[0])
    cv.line(19, 6, 18, 14, cream[1])
    # Left Merlon Front Ashlar Face (y=14..26)
    cv.rect(3, 14, 18, 25, cream[3])
    cv.hline(3, 18, 14, cream[0])
    cv.hline(3, 18, 25, cream[0])
    cv.vline(3, 14, 25, cream[0])
    cv.vline(18, 14, 25, cream[0])
    for by in (18, 22):
        cv.hline(4, 17, by, cream[1])
        cv.hline(4, 17, by + 1, cream[4])
    cv.vline(9, 15, 17, cream[1])
    cv.vline(14, 19, 21, cream[1])
    cv.vline(8, 23, 24, cream[1])
    # Pitted coral fossil pores & sea-moss at wall foot
    for px_x, px_y, pc in [(6, 9, kinari[3]), (12, 10, cream[3]), (7, 16, kinari[2]), (15, 16, cream[2]), (11, 20, stone[3])]:
        cv.px(px_x, px_y, pc)
    cv.hline(4, 11, 24, moss[2])
    cv.hline(5, 8, 23, moss[3])
    cv.px(6, 22, moss[4])

    # Central Splayed Embrasure Sill (x=18..35, y=12..25)
    cv.poly([(19, 12), (35, 12), (35, 17), (18, 17)], cream[4])
    cv.hline(19, 34, 12, cream[0])
    cv.rect(18, 17, 35, 25, cream[2])
    cv.frame(18, 17, 35, 25, cream[0])
    cv.hline(19, 34, 21, cream[1])
    cv.poly([(18, 7), (21, 12), (21, 17), (18, 14)], kinari[2])
    cv.poly([(35, 7), (32, 12), (32, 17), (35, 14)], cream[5])
    cv.line(19, 6, 21, 12, cream[0])
    cv.line(35, 6, 32, 12, cream[0])

    # Right Merlon 3/4 Top Plane (x=35..51, y=6..14) + Front Face (y=14..26)
    cv.poly([(35, 6), (49, 6), (51, 14), (35, 14)], cream[5])
    cv.hline(36, 48, 7, cream[6])
    cv.hline(36, 50, 13, cream[4])
    cv.hline(35, 49, 6, cream[0])
    cv.line(49, 6, 51, 14, cream[0])
    cv.rect(35, 14, 51, 25, cream[3])
    cv.frame(35, 14, 51, 25, cream[0])
    for by in (18, 22):
        cv.hline(36, 50, by, cream[1])
        cv.hline(36, 50, by + 1, cream[4])
    for vx, vy0, vy1 in [(41, 15, 17), (46, 19, 21), (40, 23, 24)]:
        cv.vline(vx, vy0, vy1, cream[1])
    cv.hline(43, 50, 24, moss[2])
    cv.px(46, 23, moss[3])
    cv.px(41, 9, kinari[3])

    # Heavy Wrought-Iron Breeching Ringbolts anchored in both parapet merlons
    for rx in (14, 39):
        cv.rect(rx, 20, rx + 2, 22, kuro[1])
        cv.px(rx + 1, 20, kuro[5])
        cv.frame(rx - 1, 21, rx + 3, 24, kuro[0])
        cv.px(rx, 22, kuro[4])


def _draw_cannon_carriage_and_ordnance(cv: PixelCanvas, pal: PaletteBank) -> None:
    kuro, steel = pal.ramp("kuro"), pal.ramp("steel")
    cha, wood, darkwood, cedar = pal.ramp("cha"), pal.ramp("wood"), pal.ramp("darkwood"), pal.ramp("cedar")
    yellow, orange, rooftile, cream = pal.ramp("yellow"), pal.ramp("orange"), pal.ramp("rooftile"), pal.ramp("cream")

    # 4 heavy iron-tyred wooden naval truck wheels (front y=23..28, rear y=33..39)
    for wx, wy in [(16, 23), (35, 23), (15, 33), (36, 33)]:
        cv.rect(wx, wy, wx + 3, wy + 6, kuro[0])
        cv.rect(wx + 1, wy + 1, wx + 2, wy + 5, cha[3])
        cv.px(wx + 1, wy + 1, cha[5])
        cv.px(wx + 1, wy + 3, kuro[4])
        cv.px(wx + 2, wy + 3, steel[5])

    # Stepped Teak Side Cheeks & Transom Bed (x=19..35, y=20..39)
    for cx0, c_main, c_hi, c_step in [(19, cha[4], cha[6], cha[3]), (32, cha[3], cha[5], cha[2])]:
        cv.rect(cx0, 20, cx0 + 3, 38, c_main)
        cv.frame(cx0, 20, cx0 + 3, 38, cha[0])
        cv.vline(cx0 + 1, 21, 37, c_hi)
        cv.rect(cx0, 33, cx0 + 3, 38, c_step)
        cv.hline(cx0, cx0 + 3, 33, cha[0])
        cv.hline(cx0 + 1, cx0 + 2, 34, c_hi)

    # Carriage bed, wooden quoin elevation wedge & rear axletree beam
    cv.rect(23, 24, 31, 38, cha[2])
    cv.hline(18, 36, 37, cha[1])
    cv.hline(19, 35, 36, cha[4])
    cv.rect(24, 33, 30, 36, cedar[4])
    cv.hline(24, 30, 33, wood[0])
    cv.px(27, 35, orange[4])

    # Thick Hemp Breeching Hawser looped from parapet ringbolts through cascabel!
    for x0, y0, x1, y1, rc in [(15, 23, 18, 32, yellow[3]), (18, 32, 27, 38, yellow[4]), (27, 38, 36, 32, yellow[3]), (36, 32, 40, 23, yellow[2])]:
        cv.line(x0, y0, x1, y1, rc, brush=2)
    for rx, ry in [(16, 26), (19, 33), (23, 36), (31, 36), (36, 31)]:
        cv.px(rx, ry, yellow[5])

    # Heavy Cast-Iron 24-Pounder Cannon Barrel (aiming North through embrasure, x=22..32, y=2..36)
    cv.rect(24, 2, 30, 6, kuro[2])
    cv.frame(24, 2, 30, 6, kuro[0])
    cv.rect(26, 2, 28, 4, kuro[0])
    cv.vline(25, 3, 6, kuro[6])
    cv.px(25, 3, steel[6])
    cv.vline(29, 3, 6, kuro[3])
    # Muzzle neck & chase cylindrical shading (y=7..17)
    cv.rect(24, 7, 30, 17, kuro[2])
    cv.vline(23, 9, 17, kuro[0])
    cv.vline(31, 9, 17, kuro[0])
    cv.vline(24, 7, 8, kuro[0])
    cv.vline(30, 7, 8, kuro[0])
    for dx_off, col in enumerate([kuro[4], kuro[6], steel[6], kuro[5], kuro[3], kuro[2], kuro[1]]):
        cv.vline(24 + dx_off, 8 if 0 < dx_off < 6 else 9, 17, col)
    cv.hline(24, 30, 9, kuro[5])

    # Heavy Trunnions & Brass Cap-Squares locking barrel to teak cheeks (y=21..24)
    cv.rect(19, 21, 35, 24, kuro[1])
    cv.rect(19, 21, 22, 23, orange[3])
    cv.px(20, 21, yellow[5])
    cv.rect(32, 21, 35, 23, orange[3])
    cv.px(33, 21, orange[5])

    # Thick Breech & Reinforce section (x=22..32, y=18..33) + Cascabel (y=34..37)
    cv.rect(22, 18, 32, 33, kuro[2])
    cv.vline(22, 18, 33, kuro[0])
    cv.vline(32, 18, 33, kuro[0])
    cv.hline(23, 31, 33, kuro[0])
    for dx_off, col in enumerate([kuro[4], kuro[6], steel[6], kuro[5], kuro[4], kuro[3], kuro[2], kuro[1], kuro[1]]):
        cv.vline(23 + dx_off, 18, 32, col)
    for ry in (18, 25, 31):
        cv.hline(23, 31, ry, kuro[5])
        cv.px(25, ry, kuro[7])
    cv.vline(25, 20, 23, orange[4])
    cv.px(25, 21, yellow[5])
    cv.vline(29, 20, 23, orange[3])
    cv.rect(26, 29, 28, 30, orange[3])
    cv.px(27, 29, kuro[0])
    cv.rect(25, 34, 29, 36, kuro[1])
    cv.frame(25, 34, 29, 37, kuro[0])
    cv.rect(26, 34, 27, 35, kuro[6])
    cv.px(26, 34, steel[6])

    # Long Wooden Sponge & Ramrod Staff resting diagonally across left parapet/deck (x=5..17, y=12..42)
    cv.line(7, 15, 15, 41, cha[0], brush=2)
    cv.line(7, 15, 15, 40, cedar[5], brush=1)
    cv.ellipse(7.0, 14.5, 2.6, 3.0, cream[1])
    cv.ellipse(7.0, 14.5, 1.8, 2.2, cream[5])
    cv.px(6, 13, cream[6])
    cv.rect(14, 39, 16, 42, kuro[1])
    cv.px(15, 40, steel[5])

    # Banded Black-Powder Keg standing on right deck (x=48..59, y=16..30)
    cv.ellipse(53.5, 29.0, 5.5, 2.2, darkwood[0])
    cv.rect(49, 18, 58, 29, darkwood[2])
    cv.vline(48, 19, 28, darkwood[0])
    cv.vline(59, 19, 28, darkwood[0])
    cv.vline(50, 19, 28, darkwood[4])
    cv.vline(51, 19, 28, wood[4])
    cv.vline(56, 19, 28, darkwood[1])
    for hy in (20, 24, 27):
        cv.hline(49, 58, hy, orange[3])
        cv.hline(50, 53, hy, orange[5])
        cv.px(51, hy, yellow[5])
    cv.ellipse(53.5, 17.5, 5.2, 2.2, darkwood[0])
    cv.ellipse(53.5, 17.5, 4.2, 1.5, wood[4])
    cv.hline(51, 55, 17, wood[5])
    cv.rect(53, 16, 54, 17, rooftile[5])

    # Pyramid of Heavy Cast-Iron Cannonballs in Timber Shot Garland Tray (x=42..57, y=28..42)
    cv.rect(42, 38, 56, 42, cha[2])
    cv.frame(42, 38, 56, 42, cha[0])
    cv.hline(43, 55, 39, cha[5])
    for bx, by in [(45, 37), (49, 37), (53, 37), (47, 35), (51, 35), (47, 33), (51, 33), (49, 30)]:
        cv.ellipse(bx, by, 2.6, 2.6, kuro[0])
        cv.ellipse(bx, by, 1.9, 1.9, kuro[2])
        cv.rect(bx - 1, by - 1, bx, by, kuro[4])
        cv.px(bx - 1, by - 1, steel[6])
        cv.px(bx, by + 1, kuro[1])


def build_coastal_cannon_battery(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_battery_parapet_and_gun_deck(cv, pal)
    _draw_cannon_carriage_and_ordnance(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 2 — pi-f18-tree-twin-coconut-palm-hammock.png (80x80px, 5x5 prop)
# Twin Curved Tropical Coconut Palm Trees slung with a woven rope pirate hammock,
# green/brown coconuts & beached sea-star shell
# ===========================================================================


def _draw_sandy_cove_base_and_curved_trunks(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asph = pal.ramp("asphalt")
    yellow = pal.ramp("yellow")
    straw = pal.ramp("straw")
    soil = pal.ramp("soil")
    cha = pal.ramp("cha")
    cedar = pal.ramp("cedar")
    wood = pal.ramp("wood")
    green = pal.ramp("green")
    white = pal.ramp("white")
    aka = pal.ramp("aka")
    orange = pal.ramp("orange")
    kinari = pal.ramp("kinari")
    pink = pal.ramp("pink")

    # Grounded sandy berm + 2-tone dappled palm & hammock shadow
    cv.shadow_base(40.0, 70.5, 34.5, 6.8, asph[1], ink[0])
    # Warm sunlit Caribbean sand berm connecting both palm roots seamlessly
    cv.ellipse(39.5, 68.2, 23.0, 6.4, yellow[2])
    cv.ellipse(39.5, 67.8, 20.5, 5.2, yellow[4])
    for mx, my, top_c in [(21.0, 69.0, yellow[5]), (58.5, 68.0, straw[5])]:
        cv.ellipse(mx, my, 14.5, 5.5, yellow[2])
        cv.ellipse(mx - 0.5, my - 0.5, 12.5, 4.3, yellow[4])
        cv.ellipse(mx - 1.5, my - 1.2, 8.5, 2.8, top_c)
    # Crisp hammock shadow cast directly onto the warm sand beneath!
    cv.ellipse(39.5, 69.0, 12.5, 2.8, soil[2])
    cv.ellipse(39.5, 69.0, 8.5, 1.6, ink[0])

    # Small coastal grass tufts sprouting around palm roots
    for tx, ty in [(9, 68), (29, 65), (67, 66)]:
        cv.line(tx, ty, tx - 2, ty - 4, green[2])
        cv.line(tx + 1, ty, tx + 2, ty - 5, green[4])
        cv.px(tx, ty - 1, green[1])
        cv.px(tx + 2, ty - 5, green[5])

    # Fallen Coconuts at left root base (one husked brown, one cracked showing white meat!)
    cv.ellipse(12.5, 70.5, 2.5, 2.1, soil[0])
    cv.ellipse(12.5, 70.5, 1.7, 1.4, cha[4])
    cv.px(12, 70, cha[6])
    cv.ellipse(16.5, 72.0, 2.4, 1.8, soil[0])
    cv.ellipse(16.5, 71.7, 1.6, 1.1, white[5])
    cv.px(16, 71, white[6])

    # Beached 5-Armed Coral Sea-Star Shell (cx=49, cy=72) & Pink Queen Conch (cx=29, cy=73)
    for ax, ay in [(49, 68), (53, 70), (52, 75), (46, 75), (45, 70)]:
        cv.line(49, 72, ax, ay, aka[1], brush=2)
        cv.line(49, 72, ax, ay, aka[4], brush=1)
    cv.ellipse(49.0, 72.0, 2.0, 1.8, aka[5])
    cv.px(49, 72, kinari[5])
    for ox, oy in [(49, 70), (51, 71), (47, 71)]:
        cv.px(ox, oy, orange[5])
    cv.px(50, 73, aka[6])
    cv.ellipse(29.0, 73.0, 3.0, 1.8, kinari[1])
    cv.ellipse(29.0, 72.8, 2.2, 1.2, kinari[4])
    cv.hline(28, 30, 73, pink[3])
    cv.px(28, 72, kinari[5])

    # Twin Gracefully Curved Ring-Scarred Coconut Palm Trunks!
    trunks = [
        (45, 68, 43, lambda t: 19.5 - 5.2 * math.sin(t * math.pi * 0.92) + 2.2 * t * t, 3.8, 0),
        (51, 67, 49, lambda t: 58.0 + 5.8 * math.sin(t * math.pi * 0.90) - 1.5 * t * t, 4.0, 1),
    ]
    for n_steps, y_base, y_span, cx_fn, hw0, ring_phase in trunks:
        for step in range(n_steps):
            t = step / (n_steps - 1)
            y = int(round(y_base - t * y_span))
            cx = cx_fn(t)
            half_w = hw0 * (1.0 - 0.43 * t) + (1.2 if t < 0.12 else 0.0)
            x0, x1 = int(round(cx - half_w)), int(round(cx + half_w))
            is_ring = (step % 4 == ring_phase)
            cv.px(x0, y, wood[0])
            cv.px(x1, y, wood[0])
            for x in range(x0 + 1, x1):
                rel = (x - (x0 + 1)) / max(1, (x1 - x0 - 2))
                if is_ring:
                    col = cedar[5] if rel < 0.44 else cedar[2]
                else:
                    col = cha[6] if rel < 0.28 else (cha[4] if rel < 0.61 else cha[2])
                cv.px(x, y, col)


def _draw_palm_frond_crown(
    cv: PixelCanvas,
    pal: PaletteBank,
    hx: int,
    hy: int,
    scale: float,
) -> None:
    fol, grn = pal.ramp("foliage"), pal.ramp("green")
    cha, soil, yel = pal.ramp("cha"), pal.ramp("soil"), pal.ramp("yellow")

    def frond(dx: float, dy: float, droop: float, tone: str) -> None:
        steps = int(max(12, math.hypot(dx, dy) * 1.3))
        for i in range(steps + 1):
            u = i / steps
            ix = int(round(hx + dx * u))
            iy = int(round(hy + dy * u + droop * (u * u)))
            if tone == "back":
                spine_c, leaf_dark, leaf_mid = fol[1], fol[0], fol[2]
            elif tone == "mid":
                spine_c, leaf_dark, leaf_mid = grn[3], fol[1], grn[2]
            else:
                spine_c, leaf_dark, leaf_mid = grn[5], grn[1], grn[4]
            leaf_len = int(round((1.0 - 0.45 * abs(u - 0.45)) * 5.2 * scale))
            if i % 2 == 0 and u > 0.12:
                cv.vline(ix, iy + 1, iy + leaf_len, leaf_mid)
                cv.px(ix, iy + leaf_len + 1, leaf_dark)
                off = -1 if dx < 0 else 1
                cv.vline(ix + off, iy + 1, iy + max(1, leaf_len - 1), leaf_dark if tone == "back" else (grn[3] if dx < 0 else fol[4]))
            cv.px(ix, iy, spine_c)
            if tone == "sun" and 0.18 < u < 0.72:
                cv.px(ix, iy - 1, yel[4] if i % 5 == 0 else grn[5])

    # Layer 1 & Layer 2 spreading palm fronds
    for dx, dy, dr in [(-17, 3, 7), (17, 3, 7), (-11, -8, 4), (12, -8, 4)]:
        frond(dx * scale, dy * scale, dr * scale, "back")
    for dx, dy, dr in [(-19, -2, 8), (19, -1, 8), (-8, 5, 7), (9, 5, 7)]:
        frond(dx * scale, dy * scale, dr * scale, "mid")

    # Layer 3 sunlit upper crown fronds
    for dx, dy, dr in [(-15, -6, 6), (15, -6, 6), (-4, -10, 4), (5, -10, 4)]:
        frond(dx * scale, dy * scale, dr * scale, "sun")

    # Plump Cluster of Green & Ripe Brown Coconuts nestled prominently beneath crown hub!
    cv.ellipse(hx, hy + 2, 3.2, 2.0, soil[2])
    for cx, cy, c_base, c_hi in [
        (hx - 3, hy + 4, grn[3], grn[5]),
        (hx + 3, hy + 4, cha[4], cha[6]),
        (hx, hy + 6, grn[4], yel[5]),
        (hx + 1, hy + 3, soil[3], cha[5]),
    ]:
        cv.ellipse(cx, cy, 2.4, 2.3, fol[0])
        cv.ellipse(cx, cy, 1.7, 1.6, c_base)
        cv.px(cx - 1, cy - 1, c_hi)
    cv.ellipse(hx - 1, hy - 1, 2.5, 1.8, grn[4])
    cv.px(hx - 1, hy - 2, grn[5])


def _draw_pirate_woven_hammock(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cha = pal.ramp("cha")
    straw = pal.ramp("straw")
    cream = pal.ramp("cream")
    yellow = pal.ramp("yellow")
    red = pal.ramp("red")

    # Triple-wrapped hemp rope bindings around both curved palm trunks!
    # Left trunk @ (x=12..18, y=44..48), Right trunk @ (x=60..67, y=42..46)
    for ry in range(44, 48):
        cv.hline(11, 18, ry, yellow[2] if ry % 2 else yellow[4])
        cv.px(11, ry, wood[0])
        cv.px(18, ry, wood[0])
        cv.px(13, ry, yellow[5])
    for ry in range(42, 46):
        cv.hline(60, 67, ry, yellow[2] if ry % 2 else yellow[4])
        cv.px(60, ry, wood[0])
        cv.px(67, ry, wood[0])
        cv.px(62, ry, yellow[5])

    # Suspension clew ropes fanning out to wooden spreader bars (x=23 & x=55)
    cv.line(18, 46, 23, 48, yellow[4])
    cv.line(18, 47, 23, 53, yellow[3])
    cv.line(59, 44, 55, 47, yellow[4])
    cv.line(59, 45, 55, 52, yellow[3])

    # Hardwood Spreader Bars (left x=23..24, y=47..54; right x=54..55, y=46..53)
    cv.rect(23, 47, 24, 54, cha[4])
    cv.vline(23, 47, 54, cha[6])
    cv.px(23, 46, wood[0])
    cv.px(23, 55, wood[0])

    cv.rect(54, 46, 55, 53, cha[3])
    cv.vline(54, 46, 53, cha[5])
    cv.px(55, 45, wood[0])
    cv.px(55, 54, wood[0])

    # Sagged 3/4 Woven Rope & Canvas Pirate Hammock Bed (x=24..54, y=47..60)
    for x in range(24, 55):
        u = (x - 24) / 30.0
        sag = 5.6 * math.sin(u * math.pi)
        y_top = int(round(47.2 + sag * 0.72 - u * 0.8))
        y_bot = int(round(53.6 + sag * 1.05 - u * 0.8))

        # Top & bottom braided rope gunwales of hammock
        cv.px(x, y_top - 1, straw[0])
        cv.px(x, y_top, cream[5] if x % 2 == 0 else straw[4])
        cv.px(x, y_bot, straw[1])
        cv.px(x, y_bot + 1, straw[0])

        # Interior diamond-mesh woven cordage + crimson pirate blanket & pillow!
        for y in range(y_top + 1, y_bot):
            if 26 <= x <= 32 and y <= y_top + 3:
                # Striped crimson pirate pillow at left headrest
                cv.px(x, y, red[4] if (x + y) % 3 else cream[5])
            elif 34 <= x <= 46 and y >= y_top + 2:
                # Folded crimson wool blanket draped inside hammock
                cv.px(x, y, red[3] if y < y_bot - 1 else red[1])
            else:
                # Crisscross woven rope netting pattern
                is_knot = ((x + y) % 2 == 0)
                cv.px(x, y, straw[4] if is_knot else straw[2])

    # Hanging rope fringe tassels along lower front hammock edge
    for fx in range(28, 52, 3):
        u = (fx - 24) / 30.0
        yb = int(round(53.6 + 5.6 * math.sin(u * math.pi) * 1.05 - u * 0.8))
        cv.px(fx, yb + 2, yellow[4])
        cv.px(fx, yb + 3, straw[2])


def build_twin_coconut_palm_hammock(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(80, 80)
    _draw_sandy_cove_base_and_curved_trunks(cv, pal)
    _draw_pirate_woven_hammock(cv, pal)
    _draw_palm_frond_crown(cv, pal, 21, 23, 0.96)
    _draw_palm_frond_crown(cv, pal, 57, 16, 1.08)
    return cv.to_image()


# ===========================================================================
# Sprite 3 — pi-f18-prop-buried-treasure-dig-site.png (64x48px, 4x3 prop)
# Dug-Up Sandy Cove Pit revealing a half-unearthed brass-bound Spanish Doubloon
# Chest overflowing with gold coins, ruby chalice, shovel & skull lantern
# ===========================================================================


def _draw_sandy_excavation_pit(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asph = pal.ramp("asphalt")
    yellow = pal.ramp("yellow")
    straw = pal.ramp("straw")
    soil = pal.ramp("soil")
    earth = pal.ramp("earth")
    cream = pal.ramp("cream")

    # Outer cove sand spoil heap base & grounded shadow
    cv.shadow_base(32.5, 38.5, 29.0, 7.5, asph[1], ink[0])

    # Raised Ring of Freshly Dug Golden Cove Sand (x=3..60, y=13..45)
    cv.ellipse(22.0, 22.5, 17.2, 7.2, earth[1])
    cv.ellipse(31.0, 31.5, 27.5, 13.0, soil[2])
    cv.ellipse(30.5, 30.5, 26.5, 12.0, earth[4])
    cv.ellipse(30.0, 29.5, 25.0, 11.0, yellow[3])
    # Sunlit top-left sand rim & large heaped spoil pile on the right (x=40..59, y=17..41)
    cv.ellipse(22.0, 22.5, 16.0, 6.2, yellow[4])
    cv.ellipse(20.0, 21.2, 11.5, 3.8, yellow[5])

    # High shoveled sand mound on right where the spade is driven in
    cv.ellipse(49.5, 31.0, 10.8, 9.2, soil[1])
    cv.ellipse(49.0, 29.5, 9.5, 8.0, yellow[3])
    cv.ellipse(48.0, 27.5, 7.5, 6.0, yellow[4])
    cv.ellipse(46.8, 25.8, 4.8, 3.6, yellow[5])
    cv.px(46, 24, cream[6])

    # Front sandy lip ridge
    cv.ellipse(28.0, 40.5, 18.0, 3.8, yellow[4])
    cv.hline(15, 40, 42, earth[3])

    # Deep 3/4 Sunken Excavation Pit Interior (x=13..43, y=20..39)
    cv.ellipse(28.0, 30.5, 15.2, 8.8, soil[0])
    # Exposed damp vertical north cut-wall of the pit (y=21..29) showing wet sand strata!
    cv.ellipse(28.0, 31.8, 14.0, 7.2, soil[1])
    for x in range(15, 42):
        dx = (x - 28.0) / 14.5
        if abs(dx) <= 1.0:
            y_rim = int(round(22.5 - 2.0 * (1.0 - dx * dx)))
            cv.px(x, y_rim - 1, straw[5])  # bright dry sand rim crest
            cv.vline(x, y_rim, y_rim + 3, earth[1])
            cv.vline(x, y_rim + 4, y_rim + 6, soil[1])
    # Exposed pale rootlet & shell fragments in pit wall
    cv.line(17, 24, 20, 26, straw[3])
    cv.px(39, 25, cream[4])
    cv.px(53, 34, cream[5])
    cv.px(10, 36, straw[5])


def _draw_spanish_doubloon_chest_and_props(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    darkwood = pal.ramp("darkwood")
    cha = pal.ramp("cha")
    cedar = pal.ramp("cedar")
    orange = pal.ramp("orange")
    rooftile = pal.ramp("rooftile")
    yellow = pal.ramp("yellow")
    red = pal.ramp("red")
    fol = pal.ramp("foliage")
    blue = pal.ramp("blue")
    glass = pal.ramp("glass")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    soil = pal.ramp("soil")

    # Half-Unearthed Brass-Bound Spanish Doubloon Chest inside pit (x=17..38, y=13..36)
    # Arched Open Lid tilted back (x=17..37, y=13..23)
    cv.poly([(18, 15), (36, 14), (37, 22), (17, 23)], darkwood[2])
    cv.line(18, 15, 36, 14, darkwood[0])
    cv.line(18, 16, 36, 15, orange[4])  # brass top trim band
    cv.vline(17, 15, 23, darkwood[0])
    cv.vline(37, 14, 22, darkwood[0])
    # Interior crimson velvet / dark oak lining of open lid + 3 brass ribs
    cv.poly([(19, 17), (35, 16), (35, 22), (19, 22)], red[1])
    for bx in (19, 27, 35):
        cv.vline(bx, 15, 22, orange[4])
        cv.px(bx, 16, yellow[5])

    # Chest Lower Box half-buried in damp pit sand (x=17..38, y=23..35)
    cv.poly([(17, 23), (38, 22), (37, 34), (18, 35)], cha[2])
    cv.hline(18, 37, 28, darkwood[1])
    cv.vline(17, 23, 34, darkwood[0])
    cv.vline(38, 22, 33, darkwood[0])
    # Heavy Riveted Spanish Brass Straps & Ornate Escutcheon Keyplate!
    for bx in (19, 27, 35):
        cv.vline(bx, 23, 34, orange[3])
        cv.vline(bx + 1, 23, 33, rooftile[5])
        cv.px(bx + 1, 26, yellow[5])
        cv.px(bx + 1, 31, orange[5])
    # Ornate front brass lockplate (x=26..29, y=26..30)
    cv.rect(26, 26, 29, 30, orange[4])
    cv.px(27, 27, yellow[5])
    cv.vline(27, 28, 29, ink[0])  # keyhole

    # Overflowing Hoard of Sparkling Gold Doubloons & Gems (inside chest + spilling out!)
    cv.ellipse(27.5, 23.5, 8.8, 3.0, orange[3])
    cv.ellipse(27.5, 23.2, 7.6, 2.3, orange[5])
    # Cascade of gold coins spilling over front lip onto damp pit floor (x=21..35, y=24..38)
    cv.poly([(22, 25), (33, 25), (36, 37), (20, 37)], orange[2])
    coins = [
        (21, 23), (23, 22), (25, 22), (28, 21), (30, 22), (32, 23), (34, 23),
        (23, 24), (26, 24), (29, 24), (31, 24),
        (24, 27), (26, 29), (30, 28), (32, 31),
        (22, 34), (25, 35), (28, 36), (31, 35), (34, 36), (27, 38),
    ]
    for cx, cy in coins:
        cv.rect(cx, cy, cx + 1, cy + 1, orange[5])
        cv.px(cx, cy, yellow[5])
    # Pure specular white-gold sparkles + emerald & sapphire jewels!
    for sx, sy in [(24, 22), (29, 21), (26, 28), (31, 34)]:
        cv.px(sx, sy, white[6])
    cv.px(22, 24, fol[5])   # emerald gem
    cv.px(23, 24, fol[6])
    cv.px(31, 23, blue[4])  # sapphire gem
    cv.px(32, 23, blue[5])
    cv.px(25, 33, red[4])   # loose ruby

    # Damp sand banked slightly over chest bottom-left corner to look genuinely unearthed
    cv.poly([(16, 33), (23, 34), (22, 37), (15, 36)], soil[3])
    cv.hline(17, 21, 34, yellow[3])

    # Jeweled Golden Ruby Chalice perched gleaming on right pit floor/chest edge (x=34..41, y=25..35)
    cv.hline(35, 40, 35, cha[0])
    cv.hline(36, 39, 34, orange[5])
    cv.vline(37, 31, 34, rooftile[5])
    cv.vline(38, 31, 34, cha[2])
    cv.poly([(34, 26), (41, 26), (40, 31), (35, 31)], cha[0])
    cv.poly([(35, 27), (40, 27), (39, 30), (36, 30)], orange[4])
    cv.hline(35, 40, 27, yellow[5])
    cv.vline(36, 28, 30, yellow[5])
    # Crimson ruby cabochons set into golden chalice!
    cv.rect(37, 28, 38, 29, red[3])
    cv.px(37, 28, red[5])
    cv.px(39, 28, red[2])

    # Iron-Bladed Digging Shovel Stuck Upright in Right Sand Mound (x=47..55, y=3..29)
    # Pointed steel spade blade half-buried in sand (x=47..53, y=21..28)
    cv.poly([(47, 21), (53, 22), (52, 28), (46, 27)], steel[3])
    cv.line(47, 21, 53, 22, kuro[0])
    cv.vline(46, 22, 26, kuro[0])
    cv.vline(53, 22, 26, kuro[0])
    cv.vline(47, 22, 26, steel[5])
    cv.px(48, 22, steel[6])
    cv.hline(46, 52, 27, yellow[4])
    # Sturdy ash-wood shovel shaft + D-grip handle at top (x=49..55, y=3..21)
    cv.line(50, 21, 52, 9, cha[0], brush=2)
    cv.line(50, 21, 52, 9, cedar[5], brush=1)
    cv.frame(50, 3, 55, 8, cha[0])
    cv.hline(51, 54, 4, cedar[6])
    cv.vline(50, 4, 7, cha[0])
    cv.vline(51, 4, 7, cedar[5])
    cv.vline(54, 4, 7, cha[4])
    cv.rect(52, 5, 53, 7, CLEAR)  # crisp open D-grip hole!

    # Bleached Pirate Skull & Smuggler's Iron Lantern on Front-Left Rim (x=5..16, y=24..41)
    # Wrought-iron lantern sitting at (x=5..11, y=24..35)
    cv.hline(7, 9, 24, kuro[2])  # carry ring
    cv.poly([(6, 25), (10, 25), (11, 27), (5, 27)], kuro[1])
    cv.hline(6, 10, 26, kuro[5])
    cv.rect(5, 27, 11, 33, kuro[0])
    cv.rect(6, 28, 10, 32, orange[4])  # glowing lantern glass chamber
    cv.rect(7, 29, 9, 31, yellow[5])
    cv.px(8, 29, white[6])
    cv.px(6, 28, glass[5])
    cv.vline(8, 27, 33, kuro[1])  # central cage bar
    cv.hline(5, 11, 34, kuro[2])

    # Bleached Pirate Skull resting on sand right beside lantern (x=10..17, y=33..40)
    cv.ellipse(13.5, 36.0, 3.6, 3.2, cream[0])
    cv.ellipse(13.5, 35.8, 2.8, 2.4, cream[5])
    cv.hline(12, 15, 34, cream[6])
    # Dark eye sockets, nasal triangle & tooth row
    cv.px(12, 36, ink[0])
    cv.px(15, 36, ink[0])
    cv.px(13, 37, cream[1])
    cv.hline(12, 15, 39, cream[4])
    cv.px(13, 39, cream[1])
    cv.px(15, 39, orange[5])  # pirate gold tooth glint!


def build_buried_treasure_dig_site(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_sandy_excavation_pit(cv, pal)
    _draw_spanish_doubloon_chest_and_props(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 4 — pi-f18-prop-rum-smuggler-market-stall.png (64x48px, 4x3 prop)
# Striped Crimson-and-Canvas Port Market Stall stacked with oak rum casks,
# netted glass demijohns, spiced fruit crate & perched colorful macaw parrot (zero text)
# ===========================================================================


def _draw_stall_frame_and_striped_awning(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asph = pal.ramp("asphalt")
    wood = pal.ramp("wood")
    cha = pal.ramp("cha")
    floor = pal.ramp("floorwood")
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    cream = pal.ramp("cream")
    straw = pal.ramp("straw")
    yellow = pal.ramp("yellow")

    # Grounded 2-tone harbor quay shadow
    cv.shadow_base(32.5, 41.8, 29.0, 4.8, asph[1], ink[0])

    # Back stall shadow backdrop & back timber posts (x=7..50, y=15..36)
    cv.rect(8, 17, 48, 28, wood[1])
    for px_post in (8, 47):
        cv.rect(px_post, 15, px_post + 2, 38, wood[2])
        cv.vline(px_post, 15, 38, wood[0])
        cv.vline(px_post + 1, 16, 37, cha[4])

    # Front Salt-Weathered Timber Corner Posts (left x=5..7, right x=45..47, y=17..42)
    for px_post in (5, 45):
        cv.rect(px_post, 17, px_post + 2, 42, cha[3])
        cv.vline(px_post, 17, 42, wood[0])
        cv.vline(px_post + 2, 17, 42, wood[0])
        cv.vline(px_post + 1, 18, 41, cha[5])
        # Hemp rope lashing at post top
        cv.hline(px_post, px_post + 2, 20, yellow[4])
        cv.hline(px_post, px_post + 2, 21, straw[3])

    # Projecting Right Timber T-Perch Arm for the Macaw Parrot (x=47..58, y=16..18)
    cv.hline(47, 58, 17, cha[5])
    cv.hline(47, 58, 18, wood[0])
    cv.vline(57, 15, 19, cha[4])

    # Generous 3/4 Sloped Crimson-and-Canvas Striped Awning Roof (x=3..51, y=4..19)
    # 7 crisp alternating stripes across the 48px roof width — zero text or letters!
    for y in range(5, 17):
        t = (y - 5) / 11.0
        x_left = int(round(6 - t * 3))
        x_right = int(round(48 + t * 3))
        for x in range(x_left, x_right + 1):
            stripe_idx = (x - x_left) // 7
            is_crimson = (stripe_idx % 2 == 0)
            if is_crimson:
                col = red[4] if t < 0.28 else (red[3] if t < 0.72 else maple[2])
            else:
                col = cream[6] if t < 0.28 else (cream[5] if t < 0.72 else straw[4])
            # Subtle seam line between stitched sailcloth panels
            if (x - x_left) % 7 == 0 and x > x_left:
                col = red[1] if is_crimson else straw[2]
            cv.px(x, y, col)

    # Top timber ridge pole + awning outline contours
    cv.hline(6, 48, 4, wood[0])
    cv.hline(6, 48, 5, cha[5])
    cv.line(6, 4, 3, 16, red[0])
    cv.line(48, 4, 51, 16, red[0])
    cv.hline(3, 51, 16, red[0])

    # Scalloped Dagged Front Valance Fringe (y=17..20)
    for x in range(3, 52):
        stripe_idx = (x - 3) // 7
        is_crimson = (stripe_idx % 2 == 0)
        in_tab = ((x - 3) % 7) not in (0, 6)
        v_end = 19 if in_tab else 18
        for y in range(17, v_end + 1):
            cv.px(x, y, red[2] if is_crimson else cream[4])
        cv.px(x, v_end + 1, red[0] if is_crimson else straw[1])

    # Sturdy Plank Counter & Front Panel (x=7..45, y=26..42)
    # 3/4 Countertop surface (y=26..30)
    cv.rect(7, 26, 45, 30, floor[4])
    cv.hline(7, 45, 26, wood[0])
    cv.hline(8, 44, 27, floor[5])
    cv.hline(7, 45, 30, wood[0])
    # Front vertical planked apron (y=31..42)
    cv.rect(8, 31, 44, 42, cha[3])
    cv.hline(8, 44, 31, wood[1])
    cv.hline(8, 44, 42, wood[0])
    for vx in range(12, 44, 5):
        cv.vline(vx, 31, 41, wood[1])
        cv.vline(vx + 1, 32, 41, cha[4])
    cv.hline(8, 44, 36, wood[2])


def _draw_rum_casks_demijohns_crate_and_macaw(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    darkwood = pal.ramp("darkwood")
    cha = pal.ramp("cha")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    glass = pal.ramp("glass")
    teal = pal.ramp("teal")
    straw = pal.ramp("straw")
    yellow = pal.ramp("yellow")
    orange = pal.ramp("orange")
    red = pal.ramp("red")
    aka = pal.ramp("aka")
    green = pal.ramp("green")
    blue = pal.ramp("blue")
    cream = pal.ramp("cream")
    white = pal.ramp("white")

    # 1) Horizontal Tapped Oak Rum Dispensing Cask on Left Counter (x=9..21, y=20..28)
    cv.ellipse(15.0, 24.0, 6.2, 4.2, darkwood[0])
    cv.ellipse(15.0, 23.8, 5.4, 3.4, cha[4])
    cv.hline(11, 19, 21, cha[6])
    cv.hline(11, 19, 26, cha[2])
    # Iron barrel hoops
    for hx in (12, 18):
        cv.vline(hx, 20, 27, kuro[2])
        cv.px(hx, 22, steel[5])
    # Front circular head + gleaming brass tap spigot + pewter rum tankard!
    cv.ellipse(20.0, 24.0, 2.0, 3.2, wood[0])
    cv.ellipse(20.0, 24.0, 1.2, 2.3, cha[5])
    cv.hline(21, 23, 25, orange[5])  # brass spigot
    cv.px(23, 26, yellow[5])
    # Pewter rum mug under tap (x=22..25, y=26..29)
    cv.rect(22, 27, 24, 29, steel[4])
    cv.px(23, 27, white[6])  # frothy rum head

    # 2) Two Netted Sea-Glass Demijohn Carboys on Counter (x=26..34 & x=36..43, y=19..29)
    for dx, dy, g_ramp in [(30, 25, glass), (39, 25, teal)]:
        cv.ellipse(dx, dy, 4.2, 3.8, g_ramp[0])
        cv.ellipse(dx, dy, 3.4, 3.0, g_ramp[3])
        cv.ellipse(dx - 0.8, dy - 0.8, 1.8, 1.5, g_ramp[5])
        cv.px(dx - 1, dy - 1, white[6])
        cv.rect(dx - 1, dy - 5, dx + 1, dy - 3, g_ramp[4])
        cv.vline(dx - 2, dy - 5, dy - 3, g_ramp[0])
        cv.vline(dx + 2, dy - 5, dy - 3, g_ramp[0])
        cv.hline(dx - 1, dx + 1, dy - 6, cha[6])
        for nx in range(dx - 3, dx + 4):
            for ny in range(dy, dy + 4):
                if (nx + ny) % 2 == 0 and cv.is_opaque(nx, ny):
                    cv.px(nx, ny, straw[4] if ny == dy else straw[2])

    # 3) Stacked Upright Oak Rum Casks beside Right Stall Post (x=47..60, y=21..43)
    # Bottom twin rum casks (x=47..54 & x=53..60, y=30..43) + Top stacked cask (x=49..58, y=21..32)
    for cx, y_top, y_bot in [(50, 31, 42), (56, 32, 43), (53, 21, 32)]:
        cv.rect(cx - 4, y_top + 1, cx + 4, y_bot - 1, cha[3])
        cv.vline(cx - 4, y_top + 1, y_bot - 1, wood[0])
        cv.vline(cx + 4, y_top + 1, y_bot - 1, wood[0])
        cv.hline(cx - 3, cx + 3, y_bot, wood[0])
        cv.vline(cx - 2, y_top + 2, y_bot - 1, cha[5])
        cv.vline(cx - 1, y_top + 2, y_bot - 1, cha[6])
        cv.vline(cx + 2, y_top + 2, y_bot - 1, cha[2])
        # Iron hoops
        for hy in (y_top + 3, y_bot - 2):
            cv.hline(cx - 3, cx + 3, hy, kuro[2])
            cv.px(cx - 1, hy, steel[5])
        # 3/4 Oak Cask Top Head (zero letters/markings, pure wood + bung)
        cv.ellipse(cx, y_top + 1, 4.2, 1.8, wood[0])
        cv.ellipse(cx, y_top + 1, 3.2, 1.1, cha[5])
        cv.px(cx + 1, y_top + 1, darkwood[1])  # bung dot

    # 4) Open Spiced Tropical Fruit Crate in Front of Counter (x=11..28, y=33..45)
    cv.poly([(11, 35), (27, 35), (28, 39), (12, 39)], wood[1])
    cv.frame(11, 35, 27, 39, wood[0])
    # Golden pineapples with spiky green crowns + limes + blood oranges + spice sticks!
    for px_f, py_f in [(14, 36), (18, 35)]:
        cv.ellipse(px_f, py_f, 2.2, 2.0, orange[4])
        cv.px(px_f - 1, py_f - 1, yellow[5])
        cv.line(px_f, py_f - 2, px_f - 1, py_f - 4, green[4])
        cv.line(px_f, py_f - 2, px_f + 1, py_f - 4, green[5])
    # Limes & spiced oranges
    for fx, fy, fc, fh in [(21, 36, green[3], green[5]), (24, 36, green[4], green[5]), (22, 38, aka[4], orange[5]), (16, 38, aka[5], yellow[5])]:
        cv.ellipse(fx, fy, 1.7, 1.5, fc)
        cv.px(fx, fy - 1, fh)
    # Slatted wooden crate front face (y=39..45)
    cv.rect(12, 39, 28, 44, cha[4])
    cv.frame(12, 39, 28, 44, wood[0])
    cv.hline(13, 27, 41, wood[1])  # slat gap
    cv.hline(13, 27, 40, cha[6])
    cv.hline(13, 27, 42, cha[5])

    # 5) Perched Colorful Scarlet-and-Blue Macaw Parrot on Right T-Perch (x=50..60, y=6..24)
    cv.ellipse(54.5, 8.5, 2.4, 2.3, red[0])
    cv.ellipse(54.5, 8.5, 1.6, 1.5, red[4])
    cv.px(54, 7, aka[5])
    # White cheek patch & dark eye + contoured hooked macaw beak!
    cv.rect(53, 8, 54, 9, white[6])
    cv.px(54, 8, kuro[0])
    cv.hline(51, 52, 7, kuro[1])
    cv.rect(51, 8, 52, 9, cream[6])
    cv.px(50, 8, kuro[1])
    cv.px(50, 9, kuro[1])
    cv.px(51, 10, kuro[1])
    # Plump scarlet breast & golden-yellow/cobalt-blue folded wing (x=53..59, y=10..17)
    cv.ellipse(55.8, 13.2, 2.8, 3.6, red[0])
    cv.ellipse(55.5, 13.0, 2.0, 2.8, red[3])
    cv.vline(54, 11, 15, red[4])
    # Multicolored wing coverts: yellow band -> vivid blue primaries
    cv.vline(56, 11, 13, orange[5])
    cv.px(56, 11, yellow[5])
    cv.vline(57, 12, 16, blue[4])
    cv.vline(58, 13, 16, blue[3])
    cv.px(57, 12, teal[4])
    # Zygodactyl claws gripping the T-perch @ y=17
    cv.px(54, 17, cream[3])
    cv.px(56, 17, cream[3])
    # Long streaming scarlet & cobalt tail feathers hanging below perch (y=18..24)
    cv.line(57, 17, 59, 23, red[3])
    cv.line(58, 17, 60, 24, blue[4])
    cv.px(60, 24, blue[2])


def build_rum_smuggler_market_stall(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_stall_frame_and_striped_awning(cv, pal)
    _draw_rum_casks_demijohns_crate_and_macaw(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 5 — pi-f18-prop-harbor-bell-gallows-post.png (48x64px, 3x4 prop)
# Salt-Weathered Ship-Mast Harbor Watch Post suspending a gleaming brass ship's
# warning bell, coiled hawser & iron cage lantern
# ===========================================================================


def _draw_quay_plinth_and_ship_mast_post(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asph = pal.ramp("asphalt")
    cream = pal.ramp("cream")
    kinari = pal.ramp("kinari")
    stone = pal.ramp("stone")
    moss = pal.ramp("moss")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cha = pal.ramp("cha")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    yellow = pal.ramp("yellow")

    # Grounded 2-tone harbor pier shadow
    cv.shadow_base(25.0, 56.5, 19.5, 5.2, asph[1], ink[0])

    # Stepped Coral-Limestone & Iron-Bolted Quay Plinth (x=8..33, y=45..58)
    # 3/4 Top slab of stone plinth (y=45..50)
    cv.poly([(10, 45), (31, 45), (33, 50), (8, 50)], cream[5])
    cv.hline(11, 30, 46, cream[6])
    cv.hline(9, 32, 49, cream[4])
    cv.hline(10, 31, 45, cream[0])
    cv.line(10, 45, 8, 50, cream[0])
    cv.line(31, 45, 33, 50, cream[0])

    # Plinth Front Ashlar Face with green tidal sea-moss & barnacles (y=50..58)
    cv.rect(8, 50, 33, 57, cream[3])
    cv.frame(8, 50, 33, 57, cream[0])
    cv.hline(9, 32, 53, cream[1])
    cv.hline(9, 32, 54, cream[4])
    cv.vline(16, 51, 53, cream[1])
    cv.vline(25, 51, 53, cream[1])
    cv.vline(21, 54, 56, cream[1])
    # Sea-moss & barnacle crust along plinth base
    cv.hline(9, 19, 56, moss[2])
    cv.hline(10, 15, 55, moss[3])
    cv.px(12, 54, moss[4])
    cv.px(29, 56, moss[2])
    cv.px(13, 47, kinari[3])

    # Heavy Wrought-Iron Mast Shoe Gusset Collar anchoring mast to stone plinth (x=15..25, y=44..49)
    cv.rect(15, 44, 25, 48, kuro[2])
    cv.frame(15, 44, 25, 48, kuro[0])
    cv.hline(16, 24, 45, steel[5])
    for rx in (16, 20, 24):
        cv.px(rx, 47, steel[6])

    # Vertical Salt-Weathered Ship-Mast Watch Post (x=16..24, y=6..45)
    for y in range(6, 45):
        cv.px(16, y, wood[0])
        cv.px(17, y, cedar[5])  # sunlit salt-bleached driftwood highlight
        cv.px(18, y, cha[5] if y % 7 != 0 else cedar[6])
        cv.px(19, y, cha[4])
        cv.px(20, y, wood[4])
        cv.px(21, y, wood[3])
        cv.px(22, y, wood[2])
        cv.px(23, y, wood[1])
        cv.px(24, y, wood[0])

    # Wrought-Iron Mast Hoops & Hemp Rope Woolding Bands along the mast!
    for hy in (16, 28, 39):
        cv.hline(16, 24, hy, kuro[0])
        cv.hline(17, 23, hy + 1, kuro[3])
        cv.hline(17, 19, hy + 1, steel[5])
    # Rope woolding wrap (y=31..34) + wooden belaying cleat on mast front
    for wy in range(31, 35):
        cv.hline(16, 24, wy, yellow[4] if wy % 2 else yellow[2])
        cv.px(16, wy, wood[0])
        cv.px(24, wy, wood[0])
        cv.px(18, wy, yellow[5])

    # Carved Round Masthead Truck Cap & Iron Weather Finial Spike (x=15..25, y=2..7)
    cv.ellipse(20.0, 6.0, 5.2, 2.0, wood[0])
    cv.ellipse(20.0, 5.8, 4.2, 1.3, cedar[5])
    cv.vline(20, 2, 5, kuro[1])
    cv.px(20, 2, steel[6])
    cv.hline(18, 22, 4, kuro[4])

    # Heavy Horizontal Crosstree Gallows Arm projecting Right (x=12..42, y=10..15)
    cv.rect(12, 10, 42, 14, cha[3])
    cv.frame(12, 10, 42, 14, wood[0])
    cv.hline(13, 41, 11, cedar[5])
    cv.hline(13, 41, 12, cha[4])
    cv.hline(13, 41, 13, wood[2])
    # Iron end-cap straps on gallows beam
    for bx in (13, 25, 40):
        cv.vline(bx, 10, 14, kuro[2])
        cv.px(bx, 11, steel[5])

    # Diagonal Timber Knee Brace reinforcing gallows arm (x=24..32, y=14..23)
    cv.line(24, 22, 32, 14, wood[0], brush=4)
    cv.line(24, 21, 31, 14, cha[5], brush=2)
    cv.line(25, 22, 32, 15, wood[3], brush=1)


def _draw_brass_bell_cage_lantern_and_hawser(cv: PixelCanvas, pal: PaletteBank) -> None:
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    orange = pal.ramp("orange")
    rooftile = pal.ramp("rooftile")
    yellow = pal.ramp("yellow")
    straw = pal.ramp("straw")
    cha = pal.ramp("cha")
    wood = pal.ramp("wood")
    glass = pal.ramp("glass")
    cream = pal.ramp("cream")
    white = pal.ramp("white")

    # 1) Gleaming Brass Ship's Warning Bell suspended under Right Gallows Arm (x=29..41, y=15..32)
    # Iron shackle & headstock crown at (x=34..36, y=15..18)
    cv.vline(35, 15, 17, kuro[1])
    cv.px(35, 16, steel[5])
    cv.rect(33, 17, 37, 19, orange[3])
    cv.hline(34, 36, 17, yellow[5])

    # Flared Polished Brass Bell Body (y=19..28) with crisp specular highlight!
    bell_widths = [
        (19, 3), (20, 4), (21, 4), (22, 4), (23, 5), (24, 5), (25, 6), (26, 7), (27, 7),
    ]
    for by, hw in bell_widths:
        x0, x1 = 35 - hw, 35 + hw
        cv.px(x0, by, rooftile[1])
        cv.px(x1, by, rooftile[1])
        for bx in range(x0 + 1, x1):
            rel = (bx - (x0 + 1)) / max(1, (x1 - x0 - 2))
            if rel < 0.22:
                col = orange[4]
            elif rel < 0.42:
                col = yellow[5]  # gleaming brass specular band!
            elif rel < 0.68:
                col = orange[5]
            elif rel < 0.85:
                col = orange[3]
            else:
                col = rooftile[3]
            cv.px(bx, by, col)
    # Pure white-gold specular glint & decorative sound-bow molding rings
    cv.vline(33, 20, 25, white[6])
    cv.hline(30, 40, 25, yellow[5])
    cv.hline(29, 41, 27, orange[5])
    # Dark 3/4 underside mouth of bell + brass clapper ball + braided bell lanyard!
    cv.ellipse(35.0, 28.2, 6.8, 1.8, rooftile[0])
    cv.ellipse(35.0, 28.2, 5.2, 1.0, wood[0])
    cv.rect(34, 28, 36, 30, orange[5])  # brass clapper ball
    cv.px(35, 29, white[6])
    # Braided hemp/cream bell-rope lanyard with monkey's-fist knot (y=31..39)
    cv.vline(34, 31, 36, straw[1])
    cv.vline(35, 31, 36, cream[5])
    cv.px(35, 33, yellow[4])
    cv.px(35, 35, yellow[4])
    cv.ellipse(35.0, 37.5, 2.0, 1.8, straw[0])
    cv.ellipse(35.0, 37.5, 1.3, 1.2, yellow[5])
    cv.px(35, 37, white[6])

    # 2) Wrought-Iron Harbor Cage Lantern on Left Scroll Bracket (x=4..16, y=16..34)
    # Curved wrought-iron bracket bolted to left side of mast
    cv.hline(9, 16, 17, kuro[1])
    cv.hline(9, 15, 16, steel[4])
    cv.line(11, 17, 16, 22, kuro[2])
    cv.px(9, 18, kuro[1])  # suspension hook

    # Domed iron lantern hood + protective iron rib cage (x=5..13, y=19..33)
    cv.poly([(7, 19), (11, 19), (13, 22), (5, 22)], kuro[1])
    cv.hline(7, 11, 20, steel[5])
    cv.rect(5, 22, 13, 31, kuro[0])
    # Warm amber oil flame & sea-glass bevel inside cage!
    cv.rect(6, 23, 12, 30, orange[4])
    cv.rect(7, 24, 11, 29, orange[5])
    cv.rect(8, 25, 10, 28, yellow[5])
    cv.px(9, 26, white[6])
    cv.px(6, 23, glass[5])
    cv.px(6, 24, glass[6])
    # Protective vertical & horizontal iron cage bars over glass
    cv.vline(9, 22, 31, kuro[1])
    cv.hline(5, 13, 27, kuro[1])
    cv.rect(6, 31, 12, 33, kuro[2])
    cv.hline(7, 11, 32, steel[4])

    # 3) Heavy Coiled Hemp Ship's Hawser & Iron Quay Bollard at Base (x=25..44, y=45..59)
    # Cast-iron mooring bollard rising behind/within rope coil (x=37..42, y=44..52)
    cv.rect(38, 45, 41, 52, kuro[2])
    cv.vline(37, 45, 52, kuro[0])
    cv.vline(42, 45, 52, kuro[0])
    cv.ellipse(39.5, 45.0, 3.2, 1.5, kuro[0])
    cv.ellipse(39.5, 44.8, 2.4, 1.0, steel[5])
    cv.hline(36, 43, 47, kuro[4])  # bollard cross-horns

    # Thick 3-tier concentric coiled hemp hawser rope resting on quay beside plinth (x=25..43, y=50..59)
    for tier, (ry_c, rx_w, ry_h) in enumerate([(56.0, 8.8, 3.4), (54.2, 7.6, 2.9), (52.5, 6.2, 2.3)]):
        cv.ellipse(34.0, ry_c, rx_w, ry_h, yellow[0])
        cv.ellipse(34.0, ry_c - 0.3, rx_w - 1.0, ry_h - 0.6, yellow[3] if tier == 0 else yellow[4])
        cv.ellipse(34.0, ry_c - 0.4, rx_w - 2.6, ry_h - 1.2, straw[2])
    # Dark center eye of coiled hawser + diagonal rope twist highlights
    cv.ellipse(34.0, 52.2, 2.8, 1.0, wood[0])
    for hx, hy in [(28, 54), (30, 52), (33, 51), (36, 51), (39, 53), (31, 56), (35, 56), (38, 55)]:
        cv.px(hx, hy, yellow[5])
    # Bitter end of hawser trailing from bollard down to coil
    cv.line(39, 48, 36, 52, yellow[4], brush=2)
    cv.px(38, 49, yellow[5])


def build_harbor_bell_gallows_post(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 64)
    _draw_quay_plinth_and_ship_mast_post(cv, pal)
    _draw_brass_bell_cage_lantern_and_hawser(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("pi-f18-prop-coastal-cannon-battery.png", (64, 48), build_coastal_cannon_battery),
    ("pi-f18-tree-twin-coconut-palm-hammock.png", (80, 80), build_twin_coconut_palm_hammock),
    ("pi-f18-prop-buried-treasure-dig-site.png", (64, 48), build_buried_treasure_dig_site),
    ("pi-f18-prop-rum-smuggler-market-stall.png", (64, 48), build_rum_smuggler_market_stall),
    ("pi-f18-prop-harbor-bell-gallows-post.png", (48, 64), build_harbor_bell_gallows_post),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f75_pirate_coastal_props_") as tmp:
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
                f"[{status}] {filename:44s} {rep.width:3d}x{rep.height:<3d} "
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
            print(f"F75 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F75 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F75 Pirate-Isles Coastal Cannons, Palms & Smuggler Props (5 PNGs)"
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
        help="Locked pirate-isles.json palette path",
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
