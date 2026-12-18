#!/usr/bin/env python3
"""
Gold Standard 1-Pass Pixel Art Generator — F74 (`pirate-isles` Ships, Kraken Wreck & Reef Lighthouse).

Target batch: `tiledata/pirate-isles/ogv2-f180` (5 sprites)
Palette lock: `harness/object-gen-v2/palettes/pirate-isles.json`
  - palette_violations == 0
  - alpha_violations == 0 (strictly binary alpha 0 or 255)
  - pure_black_pixels == 0 (zero #000000; material-colored [0] contours)
  - zero text/letters anywhere

Generated Sprites (1x native 16px-grid 3/4 pixel art, ~220-300 lines per sprite):
  1. `pi-f18-veh-crimson-sloop-corsair.png` (8x5 = 128x80px, vehicle)
     Moored Pirate Brigantine/Sloop — weathered teak 3/4 gun-deck with brass helm
     wheel, 4 iron broadside cannons, furled crimson/cream yard sails, gilded
     mermaid bowsprit & skull-crossbones pennant.
  2. `pi-f18-veh-whaler-jolly-boat.png`     (5x3 = 80x48px, vehicle)
     Clinker-Built Ship's Longboat Skiff loaded with brass-bound treasure chest,
     coiled rope, storm lantern & pair of wooden oars.
  3. `pi-f18-str-reef-beacon-lighthouse.png`(4x7 = 64x112px, structure)
     Coral-Limestone & Red-Striped Reef Lighthouse Tower crowned with copper
     lantern cage, blazing golden beacon fire & wooden pier door.
  4. `pi-f18-prop-kraken-shattered-wreck.png`(6x4 = 96x64px, prop)
     Splintered Galleon Stern Wreckage gripped by 2 giant purple-crimson
     suction-cupped Kraken tentacles jutting from reef rocks.
  5. `pi-f18-str-rope-jetty-pier-h.png`     (6x3 = 96x48px, structure)
     Salt-Weathered Ship-Timber & Hemp-Rope Harbor Jetty Bridge (horizontal,
     rope-linked bollard pilings at ry=0, 2, passable plank deck at ry=1).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from PIL import Image

RGBA = Tuple[int, int, int, int]
RGB = Tuple[int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "pirate-isles" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = REPO_ROOT / "tiledata" / "pirate-isles" / "ogv2-f180" / "meta_f74.json"


# =============================================================================
# Locked Palette Loader & Deterministic Integer Helpers
# =============================================================================


class PiratePalette:
    """Strictly locked color lookup against `palettes/pirate-isles.json`."""

    def __init__(self, palette_path: Path = DEFAULT_PALETTE_PATH) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: Dict[str, List[RGBA]] = {}
        self.allowed_rgb: set[RGB] = set()
        for ramp_name, hex_list in raw["ramps"].items():
            parsed: List[RGBA] = []
            for hx in hex_list:
                s = hx.strip()
                r = int(s[1:3], 16)
                g = int(s[3:5], 16)
                b = int(s[5:7], 16)
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 forbidden in ramp {ramp_name}")
                parsed.append((r, g, b, 255))
                self.allowed_rgb.add((r, g, b))
            self.ramps[ramp_name] = parsed

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]


def ihash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic coordinate hash for weathered wood grain, barnacles, and stone."""
    h = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) & 0xFFFFFFFF


class PixelCanvas:
    """Integer-grid RGBA pixel canvas guaranteeing binary alpha (0 or 255) & palette lock."""

    def __init__(self, width: int, height: int, pal: PiratePalette) -> None:
        if width <= 0 or height <= 0 or width % 16 != 0 or height % 16 != 0:
            raise ValueError(f"Invalid dimensions {width}x{height}; must be multiples of 16")
        self.w = width
        self.h = height
        self.pal = pal
        self.px: List[List[RGBA]] = [[TRANSPARENT for _ in range(width)] for _ in range(height)]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def is_opaque(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.px[y][x][3] == 255

    def put(self, x: int, y: int, color: RGBA) -> None:
        if not self.in_bounds(x, y):
            return
        if color[3] == 0:
            self.px[y][x] = TRANSPARENT
            return
        if color[3] != 255:
            raise ValueError(f"Alpha violation at ({x}, {y}): {color}")
        rgb = (color[0], color[1], color[2])
        if rgb not in self.pal.allowed_rgb:
            raise ValueError(f"Palette violation at ({x}, {y}): {rgb}")
        self.px[y][x] = color

    def put_under(self, x: int, y: int, color: RGBA) -> None:
        if self.in_bounds(x, y) and not self.is_opaque(x, y):
            self.put(x, y, color)

    def hline(self, x0: int, x1: int, y: int, color: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, color)

    def hline_under(self, x0: int, x1: int, y: int, color: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put_under(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, color)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, under: bool = False) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            if under:
                self.put_under(x, y, color)
            else:
                self.put(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disk(self, cx: int, cy: int, r: float, color: RGBA, under: bool = False) -> None:
        ri = int(math.ceil(r))
        r2 = r * r
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                if dx * dx + dy * dy <= r2:
                    if under:
                        self.put_under(cx + dx, cy + dy, color)
                    else:
                        self.put(cx + dx, cy + dy, color)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, color: RGBA, under: bool = False) -> None:
        if rx <= 0 or ry <= 0:
            return
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    if under:
                        self.put_under(x, y, color)
                    else:
                        self.put(x, y, color)

    def poly(self, pts: Sequence[Tuple[float, float]], color: RGBA, under: bool = False) -> None:
        if len(pts) < 3:
            return
        miny = max(0, int(math.floor(min(p[1] for p in pts))))
        maxy = min(self.h - 1, int(math.ceil(max(p[1] for p in pts))))
        n = len(pts)
        for y in range(miny, maxy + 1):
            sy = y + 0.5
            xs: List[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= sy < y2) or (y2 <= sy < y1):
                    t = (sy - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    if under:
                        self.put_under(x, y, color)
                    else:
                        self.put(x, y, color)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat: List[RGBA] = [px for row in self.px for px in row]
        im.putdata(flat)
        return im


# =============================================================================
# Sprite 1: pi-f18-veh-crimson-sloop-corsair.png (8x5 = 128x80px, vehicle)
# =============================================================================


def build_crimson_sloop_corsair(pal: PiratePalette) -> PixelCanvas:
    """
    Moored Pirate Brigantine/Sloop (128x80px, 8x5 tiles, facing West/Left):
    - Weathered teak 3/4 gun-deck with recessed cargo hatch, capstan & raised poop deck
    - Polished brass ship's helm wheel + binnacle + stern lantern
    - 4 cast-iron broadside cannons protruding from crimson-lined gunports
    - Twin stepped masts with ratline rigging & furled crimson/cream striped yard sails
    - Gilded mermaid bowsprit figurehead & streaming skull-crossbones corsair pennant
    """
    cv = PixelCanvas(128, 80, pal)

    # 1. Reef Waterline Contact Shadow & Caribbean Lagoon Foam (underlay)
    for y in range(66, 78):
        t = (y - 66) / 11.0
        half_span = math.sin(max(0.02, min(0.98, 1.0 - abs(t - 0.42) * 1.45)) * math.pi * 0.5)
        x_left = int(round(19 + (1.0 - half_span) * 14 + (y - 70) * 0.4))
        x_right = int(round(123 - (1.0 - half_span) * 11))
        for x in range(x_left, x_right + 1):
            edge_d = min(x - x_left, x_right - x, 77 - y)
            h = ihash(x, y, 101)
            if edge_d == 0:
                if (x + y) % 5 in (0, 1):
                    cv.put(x, y, pal.c("white", 4 + (h & 1)))
                else:
                    cv.put(x, y, pal.c("teal", 2 + (h % 2)))
            elif edge_d == 1:
                cv.put(x, y, pal.c("teal", 1 + (h % 2)))
            elif edge_d == 2:
                cv.put(x, y, pal.c("glass", 1 + (h & 1)))
            else:
                cv.put(x, y, pal.c("ink", 0 if y <= 73 else 1))

    # Crisp bow wake & rudder ripple streaks
    for wx, wy in [(16, 68), (17, 68), (18, 69), (32, 75), (33, 75), (61, 76), (62, 76), (95, 75), (122, 72), (123, 72)]:
        cv.put(wx, wy, pal.c("white", 5))
    for wx, wy in [(15, 69), (19, 70), (46, 76), (47, 76), (78, 76), (112, 75), (124, 71)]:
        cv.put(wx, wy, pal.c("teal", 4))

    # 2. Hull Profile Functions (3/4 port-bow moored Brigantine)
    def north_rail_y(x: int) -> int:
        if x < 26:
            return int(round(36 - (26 - x) * 0.35))
        if x <= 88:
            # Gentle sheer curve dipping in waist around x=58
            norm = (x - 58) / 30.0
            return int(round(29.5 - 2.2 * (norm * norm)))
        # Steps up to raised stern quarterdeck
        return int(round(21.5 + (x - 106) * (x - 106) * 0.012))

    def deck_south_y(x: int) -> int:
        if x < 28:
            return int(round(37 + (x - 20) * 1.15))
        if x <= 90:
            norm = (x - 58) / 32.0
            return int(round(47.0 - 1.8 * (norm * norm)))
        return int(round(42.0 - (x - 90) * 0.08))

    def keel_y(x: int) -> int:
        if x < 34:
            u = max(0.0, (34 - x) / 16.0)
            return int(round(70.5 - (u ** 1.65) * 24.0))
        if x <= 98:
            norm = (x - 66) / 34.0
            return int(round(71.2 - 1.2 * (norm * norm)))
        u = (x - 98) / 22.0
        return int(round(70.0 - (u ** 1.35) * 8.0))

    # 3. Far-Side (North) Bulwark & Recessed 3/4 Gun-Deck (x=21..91)
    for x in range(21, 92):
        ny = north_rail_y(x)
        sy = deck_south_y(x)
        # North bulwark top cap & inner crimson wall
        cv.put(x, ny, pal.c("darkwood", 0))
        cv.put(x, ny + 1, pal.c("cha", 5 if (x % 6 != 0) else 3))
        cv.put(x, ny + 2, pal.c("maple", 2 if (x % 4 != 0) else 1))
        cv.put(x, ny + 3, pal.c("darkwood", 1))
        # Teak main gun-deck planks (3/4 visible top surface!)
        for y in range(ny + 4, sy + 1):
            plank_row = (y - 28) // 3
            joint = ((x + plank_row * 11) % 17 == 0)
            seam = ((y - 28) % 3 == 0)
            h = ihash(x, y, 202)
            if y == ny + 4:
                # North bulwark cast shadow onto deck
                cv.put(x, y, pal.c("wood", 2))
            elif seam:
                cv.put(x, y, pal.c("wood", 2 if (h & 1) else 3))
            elif joint:
                cv.put(x, y, pal.c("wood", 2))
            else:
                tone = 3 + ((plank_row + (h & 1)) % 2)
                cv.put(x, y, pal.c("cedar", tone) if (plank_row & 1) else pal.c("floorwood", min(4, tone)))

    # Far-side gunport embrasures & north cannon breeches peeking at north bulwark
    for ncx in (39, 55, 71):
        ny = north_rail_y(ncx)
        cv.rect(ncx - 2, ny - 1, ncx + 1, ny + 1, pal.c("kuro", 1))
        cv.hline(ncx - 1, ncx, ny - 1, pal.c("steel", 3))
        cv.hline(ncx - 2, ncx + 1, ny + 2, pal.c("maple", 3))

    # Main Deck Recessed Timber Grating Cargo Hatch (x=50..66, y=35..43)
    cv.rect(50, 35, 66, 43, pal.c("darkwood", 0))
    cv.rect(51, 36, 65, 42, pal.c("cha", 3))
    cv.hline(51, 65, 36, pal.c("cha", 5))
    for gy in range(37, 42):
        for gx in range(52, 65):
            if (gx - 52) % 2 == 0 and (gy - 37) % 2 == 0:
                cv.put(gx, gy, pal.c("darkwood", 0))
            else:
                cv.put(gx, gy, pal.c("wood", 4 if gy < 40 else 3))

    # Foredeck Brass Capstan, Coiled Hawser & Shot Garland
    cv.ellipse(31, 38, 3.0, 2.2, pal.c("darkwood", 1))
    cv.ellipse(31, 37, 2.5, 1.8, pal.c("yellow", 3))
    cv.put(30, 36, pal.c("yellow", 5))
    cv.hline(28, 34, 37, pal.c("cedar", 5))
    # Coiled hemp rope on foredeck
    cv.ellipse(26, 41, 3.2, 2.2, pal.c("straw", 1))
    cv.ellipse(26, 41, 2.3, 1.5, pal.c("straw", 4))
    cv.put(26, 41, pal.c("straw", 2))
    # Iron cannonball shot rack near mainmast
    cv.rect(69, 40, 75, 43, pal.c("darkwood", 1))
    for sx in (70, 72, 74):
        cv.put(sx, 41, pal.c("kuro", 4))
        cv.put(sx, 42, pal.c("kuro", 2))

    # 4. Raised Stern Quarterdeck / Poop Deck & Captain's Cabin Bulkhead (x=89..121)
    # Break bulkhead wall at x=90..93
    for y in range(24, 46):
        cv.put(90, y, pal.c("darkwood", 0))
        cv.put(91, y, pal.c("wood", 2))
        cv.put(92, y, pal.c("cha", 3))
        cv.put(93, y, pal.c("cha", 4))
    # Twin arched cabin doors & companionway steps up to poop deck
    cv.rect(91, 34, 93, 41, pal.c("darkwood", 1))
    cv.put(92, 37, pal.c("yellow", 4))
    for st in range(5):
        sy_top = 28 + st
        cv.hline(87 + st, 90 + st, sy_top, pal.c("cedar", 4 if st % 2 == 0 else 2))
        cv.hline(87 + st, 90 + st, 41 + (st // 2), pal.c("cedar", 4 if st % 2 == 0 else 2))

    # Quarterdeck 3/4 plank floor (x=93..119, y=22..42)
    for x in range(93, 120):
        q_top = north_rail_y(x)
        q_bot = min(42, int(round(43 - (x - 93) * 0.14)))
        for y in range(q_top + 2, q_bot + 1):
            seam = (y % 3 == 0)
            h = ihash(x, y, 209)
            if seam:
                cv.put(x, y, pal.c("floorwood", 1))
            else:
                cv.put(x, y, pal.c("floorwood", 3 + (h & 1)) if (y // 3) % 2 == 0 else pal.c("cedar", 4 + (h & 1)))

    # Ornate Quarterdeck Turned-Spindle Balustrade (north & stern taffrail)
    for x in range(92, 120):
        ry = north_rail_y(x)
        cv.put(x, ry - 2, pal.c("darkwood", 0))
        cv.put(x, ry - 1, pal.c("cha", 6 if x % 4 != 0 else 4))
        if x % 3 == 0:
            cv.vline(x, ry, ry + 2, pal.c("yellow", 3))
        else:
            cv.put(x, ry + 2, pal.c("darkwood", 1))
    for gy in range(21, 41):
        gx = 119 + (gy - 21) // 8
        cv.put(gx, gy, pal.c("cha", 5))
        cv.put(gx + 1, gy, pal.c("darkwood", 0))

    # Polished Brass Ship's Helm Wheel & Compass Binnacle (x=97..108, y=24..35)
    # Teak wheel stand
    cv.rect(101, 29, 103, 35, pal.c("darkwood", 1))
    cv.vline(102, 29, 34, pal.c("cha", 4))
    # Brass helm wheel rim & 8 spokes
    wheel_cx, wheel_cy = 100, 29
    for wy in range(24, 35):
        for wx in range(95, 106):
            d = math.hypot(wx - wheel_cx, wy - wheel_cy)
            if 3.6 <= d <= 4.7:
                cv.put(wx, wy, pal.c("yellow", 5 if (wy < wheel_cy and wx <= wheel_cx + 1) else 3))
            elif d <= 1.3:
                cv.put(wx, wy, pal.c("yellow", 5))
    for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3), (3, -3), (-3, 3), (3, 3)]:
        cv.line(wheel_cx, wheel_cy, wheel_cx + dx, wheel_cy + dy, pal.c("yellow", 4))
        cv.put(wheel_cx + int(round(dx * 1.25)), wheel_cy + int(round(dy * 1.25)), pal.c("orange", 4))
    cv.put(wheel_cx, wheel_cy, pal.c("orange", 5))
    # Brass compass binnacle pedestal ahead of wheel
    cv.rect(95, 32, 97, 36, pal.c("cha", 3))
    cv.rect(95, 30, 97, 31, pal.c("yellow", 4))
    cv.put(96, 30, pal.c("white", 6))

    # 5. Broadside Weathered Teak Hull, Crimson Riband & Stern Captain's Gallery
    for x in range(18, 121):
        sy = deck_south_y(x) if x <= 91 else int(round(43 - (x - 91) * 0.12))
        ky = keel_y(x)
        if ky <= sy:
            continue
        for y in range(sy, ky + 1):
            rel = y - sy
            depth = max(1, ky - sy)
            frac = rel / depth
            h = ihash(x, y, 303)
            if x <= 20 or y == ky:
                cv.put(x, y, pal.c("darkwood", 0))
            elif rel == 0:
                # Moulded sheer cap rail
                cv.put(x, y, pal.c("cha", 6 if (x % 5 != 0) else 4))
            elif rel == 1:
                cv.put(x, y, pal.c("darkwood", 0))
            elif 2 <= rel <= 5:
                # Bold Corsair Crimson riband stripe along upper hull
                tone = 4 if rel == 2 else (3 if rel in (3, 4) else 1)
                if x > 100:
                    tone = max(1, tone - 1)
                cv.put(x, y, pal.c("maple", tone) if (x + y) % 3 else pal.c("red", min(4, tone)))
            elif rel == 6:
                # Gilded gold pinstripe under crimson riband
                cv.put(x, y, pal.c("yellow", 4 if x < 96 else 2))
            elif frac > 0.78:
                # Dark tarred lower bilge strakes near waterline
                cv.put(x, y, pal.c("darkwood", 1 if (rel % 3 != 0) else 0))
            else:
                # Carvel weathered teak strakes with plank caulking every 3px
                plank = rel // 3
                if rel % 3 == 0:
                    cv.put(x, y, pal.c("darkwood", 1))
                elif (x + plank * 13) % 19 == 0:
                    cv.put(x, y, pal.c("darkwood", 2))
                else:
                    sun = 1 if (x < 72 and frac < 0.55) else 0
                    idx = min(5, 2 + sun + (h & 1))
                    cv.put(x, y, pal.c("wood", idx) if (plank & 1) else pal.c("cha", idx))

    # Ornate Gilded Stern Gallery & Leaded-Glass Captain's Windows (x=98..120, y=42..62)
    cv.poly([(98, 45), (120, 41), (121, 56), (101, 59)], pal.c("darkwood", 1))
    # Gilded baroque moldings
    cv.line(98, 45, 120, 41, pal.c("yellow", 4))
    cv.line(99, 46, 120, 42, pal.c("cha", 6))
    cv.line(101, 58, 121, 55, pal.c("yellow", 4))
    cv.line(101, 59, 121, 56, pal.c("cha", 4))
    # 3 slanted leaded-glass stern gallery windows with sky glints
    for wi, wx in enumerate((101, 107, 113)):
        wy0 = 47 - wi
        cv.rect(wx, wy0, wx + 4, wy0 + 7, pal.c("glass", 2))
        cv.line(wx + 1, wy0 + 5, wx + 3, wy0 + 1, pal.c("glass", 5))
        cv.put(wx + 2, wy0 + 1, pal.c("glass", 6))
        # Gold mullions around each window
        cv.vline(wx - 1, wy0 - 1, wy0 + 8, pal.c("yellow", 3))
        cv.vline(wx + 5, wy0 - 1, wy0 + 8, pal.c("yellow", 4))

    # Heavy Stern Rudder & Iron Pintles (x=118..125, y=50..71)
    cv.poly([(119, 50), (122, 51), (125, 70), (120, 71)], pal.c("wood", 2))
    cv.line(119, 50, 120, 71, pal.c("darkwood", 0))
    cv.line(122, 51, 125, 70, pal.c("darkwood", 0))
    cv.line(121, 52, 123, 69, pal.c("cha", 4))
    for py in (54, 60, 66):
        cv.hline(118, 123, py, pal.c("steel", 3))
        cv.put(121, py, pal.c("steel", 5))

    # Gilded Brass Stern Beacon Lantern (x=119..126, y=16..28)
    cv.line(119, 24, 122, 19, pal.c("kuro", 1))
    cv.rect(121, 18, 125, 25, pal.c("kuro", 1))
    cv.hline(120, 126, 18, pal.c("yellow", 4))
    cv.hline(121, 125, 17, pal.c("orange", 4))
    cv.put(123, 16, pal.c("yellow", 5))
    cv.rect(122, 19, 124, 24, pal.c("orange", 4))
    cv.rect(122, 20, 124, 23, pal.c("yellow", 5))
    cv.put(123, 21, pal.c("white", 6))
    cv.hline(121, 125, 25, pal.c("yellow", 3))

    # 6. 4 Cast-Iron Broadside Cannons & Framed Crimson Gunports (cx = 36, 51, 66, 81)
    for cx in (36, 51, 66, 81):
        sy = deck_south_y(cx)
        # Deck gun carriage visible just inside south bulwark
        cv.rect(cx - 3, sy - 4, cx + 2, sy - 1, pal.c("maple", 2))
        cv.hline(cx - 2, cx + 1, sy - 4, pal.c("maple", 4))
        cv.vline(cx - 1, sy - 5, sy - 1, pal.c("kuro", 2))
        cv.put(cx, sy - 5, pal.c("steel", 4))
        # Open crimson-lined gunport lid raised above port
        cv.rect(cx - 3, sy + 2, cx + 3, sy + 4, pal.c("maple", 3))
        cv.hline(cx - 3, cx + 3, sy + 2, pal.c("yellow", 4))
        # Dark recessed square gunport opening
        cv.rect(cx - 3, sy + 5, cx + 3, sy + 10, pal.c("ink", 0))
        cv.vline(cx - 4, sy + 4, sy + 10, pal.c("darkwood", 0))
        cv.vline(cx + 4, sy + 4, sy + 10, pal.c("darkwood", 0))
        # Heavy tapered cast-iron cannon barrel jutting forward-downward in 3/4
        cv.poly([(cx - 2, sy + 6), (cx + 2, sy + 6), (cx + 1, sy + 14), (cx - 3, sy + 14)], pal.c("kuro", 2))
        cv.line(cx - 2, sy + 6, cx - 3, sy + 14, pal.c("kuro", 0))
        cv.line(cx + 2, sy + 6, cx + 1, sy + 14, pal.c("kuro", 0))
        cv.line(cx - 1, sy + 6, cx - 2, sy + 13, pal.c("steel", 4))
        # Flared muzzle ring & dark cannon bore
        cv.hline(cx - 3, cx + 1, sy + 13, pal.c("steel", 5))
        cv.hline(cx - 3, cx + 1, sy + 14, pal.c("kuro", 0))
        cv.put(cx - 1, sy + 14, pal.c("ink", 0))

    # Cast-Iron Bower Anchor Hanging at Port Bow Cathead (x=23..30, y=46..61)
    cv.rect(25, 45, 28, 47, pal.c("cha", 4))
    cv.vline(26, 47, 59, pal.c("kuro", 1))
    cv.vline(27, 47, 59, pal.c("steel", 4))
    cv.hline(24, 29, 50, pal.c("cedar", 4))  # Wooden anchor stock
    cv.line(23, 56, 26, 60, pal.c("kuro", 1))
    cv.line(30, 56, 27, 60, pal.c("steel", 4))
    cv.put(23, 55, pal.c("steel", 5))
    cv.put(30, 55, pal.c("steel", 5))

    # 7. Bowsprit Spar & Gilded Mermaid Figurehead (x=2..26, y=22..52)
    # Angled bowsprit spar jutting out over the water
    cv.poly([(2, 23), (5, 22), (26, 34), (24, 38)], pal.c("wood", 3))
    cv.line(2, 23, 24, 38, pal.c("darkwood", 0))
    cv.line(5, 22, 26, 34, pal.c("darkwood", 0))
    cv.line(4, 23, 25, 35, pal.c("cha", 6))
    # Iron bowsprit bands & brass end cap
    for bx, by in [(8, 26), (14, 29), (20, 33)]:
        cv.vline(bx, by - 2, by + 1, pal.c("kuro", 2))
        cv.put(bx, by - 2, pal.c("steel", 4))
    cv.rect(2, 22, 4, 24, pal.c("yellow", 4))

    # Gilded Mermaid Figurehead under Bowsprit (x=11..24, y=33..51)
    # Curving emerald-and-gold fishtail scrolling down the cutwater
    cv.poly([(17, 41), (22, 40), (24, 50), (20, 51)], pal.c("teal", 2))
    cv.line(18, 42, 21, 50, pal.c("teal", 4))
    cv.line(17, 42, 20, 51, pal.c("darkwood", 0))
    # Sculpted golden torso, outstretched arms & flowing golden hair
    cv.poly([(12, 35), (17, 34), (20, 41), (15, 42)], pal.c("yellow", 4))
    cv.line(11, 34, 15, 36, pal.c("yellow", 5))  # Forward outstretched arm
    cv.disk(14, 33, 1.8, pal.c("yellow", 5))    # Gilded head
    cv.line(15, 32, 20, 35, pal.c("orange", 4))  # Flowing gilded hair
    cv.line(15, 33, 19, 36, pal.c("yellow", 4))
    cv.put(13, 33, pal.c("white", 6))            # Crown glint

    # 8. Twin Stepped Masts, Crow's Nest, Rigging & Furled Crimson/Cream Yard Sails
    # Standing rigging stays & shrouds drawn cleanly with under/targeted lines
    cv.line(4, 23, 43, 7, pal.c("straw", 2), under=True)    # Forestay
    cv.line(8, 26, 20, 46, pal.c("straw", 2), under=True)   # Bobstay
    cv.line(44, 8, 77, 5, pal.c("straw", 2), under=True)    # Main topmast stay
    cv.line(79, 6, 114, 22, pal.c("straw", 2), under=True)  # Backstay

    # Foremast (x=42..45, y=6..38) & Mainmast (x=76..80, y=3..40)
    for mx, my_top, my_bot, mw in [(42, 6, 38, 3), (76, 3, 40, 4)]:
        cv.rect(mx, my_top, mx + mw - 1, my_bot, pal.c("wood", 3))
        cv.vline(mx, my_top, my_bot, pal.c("darkwood", 0))
        cv.vline(mx + 1, my_top, my_bot, pal.c("cha", 5))
        cv.vline(mx + mw - 1, my_top, my_bot, pal.c("darkwood", 1))
        for wy in range(my_top + 5, my_bot - 2, 6):
            cv.hline(mx, mx + mw - 1, wy, pal.c("kuro", 2))
        # Brass masthead truck
        cv.hline(mx, mx + mw - 1, my_top - 1, pal.c("yellow", 4))

    # Mainmast Wooden Crow's Nest (x=72..83, y=9..14)
    cv.poly([(72, 10), (83, 10), (81, 14), (74, 14)], pal.c("wood", 3))
    cv.hline(72, 83, 9, pal.c("darkwood", 0))
    cv.hline(72, 83, 10, pal.c("cha", 5))
    cv.hline(74, 81, 14, pal.c("darkwood", 0))
    for cx_bar in (74, 77, 80):
        cv.vline(cx_bar, 11, 13, pal.c("darkwood", 1))

    # Ratline Shroud Ladders above Bulwark
    for sx0, sy0, mx_top, my_t in [(36, 28, 42, 11), (49, 28, 45, 11), (69, 28, 75, 14), (86, 27, 80, 14)]:
        cv.line(sx0, sy0, mx_top, my_t, pal.c("straw", 1), under=True)

    # Fore-Yard (x=27..59, y=14..16) & Main-Yard (x=59..97, y=13..15) with Furled Sails!
    for yx0, yx1, yy in [(27, 59, 14), (59, 97, 13)]:
        # Tapered wooden yardarm spar
        cv.hline(yx0, yx1, yy, pal.c("darkwood", 0))
        cv.hline(yx0 + 1, yx1 - 1, yy + 1, pal.c("cha", 5))
        cv.hline(yx0 + 2, yx1 - 2, yy + 2, pal.c("wood", 2))
        # Furled scalloped crimson & cream corsair canvas sail bundles hanging below yardarm
        for sx in range(yx0 + 2, yx1 - 1):
            bunt_phase = (sx - yx0) % 8
            drop = 6 + int(round(2.4 * math.sin(bunt_phase / 8.0 * math.pi)))
            stripe_idx = ((sx - yx0) // 4) % 2
            is_gasket = (bunt_phase == 0)
            for dy in range(3, 3 + drop + 1):
                py = yy + dy
                if dy == 3 + drop:
                    cv.put(sx, py, pal.c("red", 0) if stripe_idx == 0 else pal.c("cream", 0))
                elif is_gasket:
                    # Hemp reef gasket rope cinching the sail roll
                    cv.put(sx, py, pal.c("straw", 4 if dy < 6 else 2))
                elif stripe_idx == 0:
                    # Corsair Crimson sail stripe
                    tone = 4 if dy <= 4 else (3 if dy <= 6 else (2 if dy <= 8 else 1))
                    cv.put(sx, py, pal.c("red", tone) if (sx + dy) % 2 == 0 else pal.c("maple", tone))
                else:
                    # Salt-bleached Cream canvas stripe
                    tone = 6 if dy <= 4 else (5 if dy <= 6 else (4 if dy <= 8 else 2))
                    cv.put(sx, py, pal.c("cream", tone))

    # 9. Streaming Skull-and-Crossbones Corsair Pennant (x=80..107, y=2..11, ZERO text)
    for fx in range(80, 108):
        wave = int(round(1.2 * math.sin((fx - 80) * 0.35)))
        top_y = 2 + wave + (fx - 80) // 18
        bot_y = 9 + wave - (fx - 80) // 22
        if fx >= 101:
            # Swallowtail V-notch cut at pennant tail
            notch = fx - 101
            for fy in range(top_y, bot_y + 1):
                if abs(fy - (top_y + bot_y) // 2) >= max(1, notch // 2):
                    cv.put(fx, fy, pal.c("kuro", 0 if fy in (top_y, bot_y) else 1))
        else:
            for fy in range(top_y, bot_y + 1):
                if fy in (top_y, bot_y):
                    cv.put(fx, fy, pal.c("kuro", 0))
                else:
                    cv.put(fx, fy, pal.c("ink", 1 if (fx + fy) % 3 == 0 else 0))

    # Crisp Pictorial Ivory Skull & Crossed Bones on Pennant (x=85..95, y=3..9)
    # Crossed bones behind skull
    cv.line(85, 4, 93, 8, pal.c("cream", 4))
    cv.line(85, 8, 93, 4, pal.c("cream", 4))
    cv.put(84, 4, pal.c("cream", 5))
    cv.put(94, 4, pal.c("cream", 5))
    cv.put(84, 8, pal.c("cream", 5))
    cv.put(94, 8, pal.c("cream", 5))
    # Skull cranium & jaw
    cv.rect(87, 3, 91, 6, pal.c("cream", 6))
    cv.hline(88, 90, 7, pal.c("cream", 5))
    cv.put(88, 5, pal.c("ink", 0))  # Left eye socket
    cv.put(90, 5, pal.c("ink", 0))  # Right eye socket
    cv.put(89, 6, pal.c("kuro", 1)) # Nasal cavity

    return cv


# =============================================================================
# Sprite 2: pi-f18-veh-whaler-jolly-boat.png (5x3 = 80x48px, vehicle)
# =============================================================================


def build_whaler_jolly_boat(pal: PiratePalette) -> PixelCanvas:
    """
    Clinker-Built Ship's Longboat / Whaler Jolly-Boat Skiff (80x48px, 5x3 tiles):
    - Sweeping clinker-built overlapping teak/oak hull strakes with curved stem & transom rudder
    - Open 3/4 interior boat cavity with curved framing ribs & rowing thwarts
    - Loaded with brass-bound domed treasure chest, coiled hemp rope, rum keg & bow storm lantern
    - Pair of long wooden oars resting in iron oarlocks dipping into turquoise lagoon ripples
    """
    cv = PixelCanvas(80, 48, pal)

    # 1. Reef Waterline Contact Shadow & Turquoise Foam Ripples (underlay)
    for y in range(34, 45):
        for x in range(8, 75):
            nx = (x - 41.0) / 33.0
            ny = (y - 38.5) / 5.5
            d = nx * nx + ny * ny
            if d <= 1.0:
                h = ihash(x, y, 401)
                if d > 0.84:
                    cv.put(x, y, pal.c("white", 4 + (h & 1)) if (x + y) % 4 == 0 else pal.c("teal", 3))
                elif d > 0.68:
                    cv.put(x, y, pal.c("teal", 1 + (h & 1)))
                elif d > 0.50:
                    cv.put(x, y, pal.c("glass", 1))
                else:
                    cv.put(x, y, pal.c("ink", 0 if y < 41 else 1))

    # 2. Skiff Hull Curve Definitions (bow at left x=7, wineglass transom at right x=72)
    def skiff_north_y(x: int) -> int:
        if x < 18:
            return int(round(13 + ((18 - x) / 11.0) ** 1.4 * 5.0))
        if x <= 60:
            norm = (x - 39) / 22.0
            return int(round(13.0 + 1.2 * (norm * norm)))
        return int(round(14.2 + ((x - 60) / 12.0) * 2.5))

    def skiff_gunwale_y(x: int) -> int:
        if x < 18:
            return int(round(27 - ((18 - x) / 11.0) ** 1.3 * 7.5))
        if x <= 60:
            norm = (x - 39) / 22.0
            return int(round(27.5 - 1.5 * (norm * norm)))
        return int(round(26.0 - ((x - 60) / 12.0) * 3.0))

    def skiff_keel_y(x: int) -> int:
        if x < 20:
            return int(round(38 - ((20 - x) / 13.0) ** 1.5 * 14.0))
        if x <= 58:
            norm = (x - 39) / 20.0
            return int(round(39.0 - 1.0 * (norm * norm)))
        return int(round(38.0 - ((x - 58) / 14.0) ** 1.2 * 6.5))

    # 3. Open 3/4 Boat Interior: Far Gunwale, Curved Oak Ribs, Duckboards & Thwarts
    for x in range(8, 72):
        ny = skiff_north_y(x)
        gy = skiff_gunwale_y(x)
        if gy <= ny:
            continue
        # Far-side (north) gunwale rail & inner strakes
        cv.put(x, ny, pal.c("darkwood", 0))
        cv.put(x, ny + 1, pal.c("cha", 5 if x % 5 != 0 else 3))
        if ny + 2 < gy:
            cv.put(x, ny + 2, pal.c("maple", 2))
        for y in range(ny + 3, gy + 1):
            h = ihash(x, y, 409)
            is_rib = ((x - 14) % 7 == 0)
            if y == ny + 3:
                cv.put(x, y, pal.c("darkwood", 1))
            elif is_rib:
                # Curved steam-bent oak boat rib inside cavity
                cv.put(x, y, pal.c("cedar", 3 if y < gy - 2 else 2))
            elif (y % 2 == 0) and y >= gy - 4:
                # Bottom longitudinal duckboard slats
                cv.put(x, y, pal.c("wood", 3 + (h & 1)))
            else:
                cv.put(x, y, pal.c("darkwood", 2 if (h & 1) else 1))

    # Transverse Wooden Rowing Thwarts (benches across interior)
    for tx0, tx1 in [(24, 28), (52, 56)]:
        ny = skiff_north_y((tx0 + tx1) // 2) + 2
        gy = skiff_gunwale_y((tx0 + tx1) // 2)
        cv.rect(tx0, ny, tx1, gy, pal.c("floorwood", 3))
        cv.vline(tx0, ny, gy, pal.c("darkwood", 1))
        cv.vline(tx0 + 1, ny, gy, pal.c("cedar", 5))
        cv.vline(tx1, ny, gy, pal.c("darkwood", 1))

    # 4. Loaded Plunder & Gear Inside the Skiff (Chest, Coiled Rope, Rum Keg)
    # (A) Coiled Hemp Mooring Rope in Bow (x=15..24, y=18..25)
    for ry in range(18, 26):
        for rx in range(15, 25):
            d = math.hypot((rx - 19.5) * 0.85, (ry - 21.5) * 1.25)
            if d <= 3.8:
                ring = int(round(d * 1.7)) % 2
                if d > 3.1:
                    cv.put(rx, ry, pal.c("straw", 0))
                elif ring == 0:
                    cv.put(rx, ry, pal.c("straw", 4 if ry <= 21 else 3))
                else:
                    cv.put(rx, ry, pal.c("yellow", 3 if ry <= 21 else 1))
    cv.put(19, 21, pal.c("darkwood", 1))

    # (B) Small Iron-Hooped Rum Keg in Stern Sheets (x=57..66, y=17..25)
    cv.ellipse(61.5, 21.0, 4.5, 3.6, pal.c("darkwood", 0))
    cv.ellipse(61.5, 21.0, 3.6, 2.8, pal.c("cha", 4))
    cv.hline(59, 64, 19, pal.c("cha", 6))
    cv.vline(59, 18, 24, pal.c("steel", 3))
    cv.vline(64, 18, 24, pal.c("steel", 3))
    cv.put(59, 19, pal.c("steel", 5))
    cv.put(64, 19, pal.c("steel", 5))
    cv.put(61, 20, pal.c("yellow", 4))  # Brass bung plug

    # (C) Brass-Bound Domed Pirate Treasure Chest Amidships (x=31..49, y=10..26)
    # 3/4 angled mahogany chest body + arched lid + gleaming brass straps & lockplate
    cv.rect(31, 13, 49, 25, pal.c("darkwood", 0))
    # Domed chest lid top plane (y=10..16)
    cv.poly([(32, 14), (34, 10), (47, 10), (49, 14)], pal.c("darkwood", 0))
    for ly in range(11, 16):
        for lx in range(32, 49):
            if ly == 11 and (lx < 34 or lx > 47):
                continue
            tone = 5 if ly <= 12 else (4 if ly <= 14 else 2)
            cv.put(lx, ly, pal.c("cha", tone) if (lx + ly) % 3 else pal.c("maple", min(4, tone - 1)))
    # Front vertical chest face (y=16..25)
    for fy in range(16, 25):
        for fx in range(32, 49):
            cv.put(fx, fy, pal.c("cha", 3 if fy < 21 else 2))
    # Gleaming Brass Straps (left, center, right) & Horizontal Rim Band
    cv.hline(31, 49, 16, pal.c("yellow", 4))
    cv.hline(32, 48, 17, pal.c("orange", 3))
    for bx in (32, 33, 40, 47, 48):
        for by in range(11 if 34 <= bx <= 47 else 13, 25):
            cv.put(bx, by, pal.c("yellow", 5 if by <= 15 else 3))
    # Ornate Front Brass Escutcheon Lockplate & Keyhole (x=39..42, y=16..21)
    cv.rect(39, 16, 42, 21, pal.c("yellow", 4))
    cv.rect(39, 16, 41, 19, pal.c("yellow", 5))
    cv.put(40, 18, pal.c("darkwood", 0))
    cv.put(40, 19, pal.c("darkwood", 0))
    # Side brass carry handle ring
    cv.rect(47, 19, 48, 21, pal.c("orange", 4))

    # 5. Near-Side Clinker-Built Overlapping Strakes, Stempost & Transom Rudder
    for x in range(7, 73):
        gy = skiff_gunwale_y(x)
        ky = skiff_keel_y(x)
        if ky < gy:
            continue
        for y in range(gy, ky + 1):
            rel = y - gy
            h = ihash(x, y, 421)
            if x <= 8 or y == ky:
                cv.put(x, y, pal.c("darkwood", 0))
            elif rel == 0:
                # Sunlit teak gunwale cap-rail
                cv.put(x, y, pal.c("cedar", 5 if x < 55 else 4))
            elif rel == 1:
                cv.put(x, y, pal.c("darkwood", 0))
            elif rel in (2, 3):
                # Painted crimson sheer band
                cv.put(x, y, pal.c("maple", 4 if rel == 2 else 2))
            else:
                # Clinker overlapping lapstrake planks (3px per strake with bright top overlap lip!)
                strake = (rel - 4) // 3
                sub = (rel - 4) % 3
                if sub == 0:
                    # Bright top edge of overlapping clinker strake + copper rivet every 5px
                    if (x + strake * 2) % 5 == 0:
                        cv.put(x, y, pal.c("yellow", 4))
                    else:
                        cv.put(x, y, pal.c("cedar", max(2, 4 - strake)))
                elif sub == 1:
                    cv.put(x, y, pal.c("wood", max(1, 4 - strake + (h & 1))))
                else:
                    cv.put(x, y, pal.c("darkwood", 1 if strake < 2 else 0))

    # Curved Oak Stempost & Mooring Painter Ring at Bow (x=6..12, y=13..28)
    cv.poly([(6, 14), (9, 13), (12, 26), (9, 27)], pal.c("cha", 4))
    cv.line(6, 14, 9, 27, pal.c("darkwood", 0))
    cv.line(8, 14, 11, 25, pal.c("cedar", 5))
    cv.put(6, 18, pal.c("steel", 4))
    cv.put(5, 19, pal.c("straw", 4))

    # Stern Transom Board, Rudder & Curved Tiller Arm (x=68..77, y=13..38)
    cv.poly([(69, 17), (73, 19), (72, 34), (68, 35)], pal.c("wood", 2))
    cv.line(73, 19, 72, 34, pal.c("darkwood", 0))
    # Wooden rudder & tiller curving forward over transom
    cv.poly([(72, 20), (75, 21), (76, 37), (72, 37)], pal.c("cha", 3))
    cv.line(75, 21, 76, 37, pal.c("darkwood", 0))
    cv.hline(71, 75, 24, pal.c("steel", 4))
    cv.hline(71, 75, 31, pal.c("steel", 4))
    cv.line(65, 15, 74, 20, pal.c("cedar", 5))
    cv.line(65, 16, 74, 21, pal.c("darkwood", 1))

    # 6. Bow Iron Bracket & Lit Brass Storm Lantern (x=6..14, y=4..16)
    cv.line(8, 14, 8, 6, pal.c("kuro", 1))
    cv.line(8, 6, 12, 5, pal.c("kuro", 1))
    cv.put(9, 6, pal.c("steel", 4))
    # Swinging storm lantern cage & glowing golden wick
    cv.hline(10, 14, 7, pal.c("orange", 3))
    cv.hline(11, 13, 6, pal.c("yellow", 4))
    cv.rect(10, 8, 14, 13, pal.c("kuro", 1))
    cv.rect(11, 8, 13, 12, pal.c("orange", 4))
    cv.rect(11, 9, 13, 11, pal.c("yellow", 5))
    cv.put(12, 10, pal.c("white", 6))
    cv.hline(10, 14, 13, pal.c("yellow", 4))
    cv.put(12, 14, pal.c("orange", 3))

    # 7. Pair of Long Wooden Oars in Iron Oarlocks Dipping into Water (x=21..64, y=22..45)
    for ox0, oy0, ox1, oy1 in [(23, 23, 39, 44), (45, 23, 61, 44)]:
        # Iron U-shaped oarlock on gunwale
        gx = ox0 + 3
        gy = skiff_gunwale_y(gx)
        cv.rect(gx - 1, gy - 2, gx + 1, gy, pal.c("steel", 4))
        # Ash-wood oar loom & shaft
        cv.line(ox0, oy0, ox1 - 3, oy1 - 4, pal.c("darkwood", 1))
        cv.line(ox0 + 1, oy0, ox1 - 2, oy1 - 4, pal.c("cedar", 5))
        cv.line(ox0 + 2, oy0 + 1, ox1 - 1, oy1 - 4, pal.c("wood", 3))
        # Leather oar collar at oarlock
        cv.rect(gx, gy - 1, gx + 1, gy + 1, pal.c("cha", 5))
        # Broad flat crimson-tipped oar blade dipping into white seafoam
        cv.poly([(ox1 - 3, oy1 - 5), (ox1, oy1 - 5), (ox1 + 3, oy1), (ox1 - 1, oy1 + 1)], pal.c("cedar", 4))
        cv.poly([(ox1 - 2, oy1 - 2), (ox1 + 1, oy1 - 2), (ox1 + 3, oy1), (ox1 - 1, oy1 + 1)], pal.c("maple", 3))
        cv.line(ox1 - 3, oy1 - 5, ox1 - 1, oy1 + 1, pal.c("darkwood", 0))
        cv.line(ox1, oy1 - 5, ox1 + 3, oy1, pal.c("darkwood", 0))
        # Seafoam splash around dipped oar blade
        cv.hline(ox1 - 2, ox1 + 4, oy1 + 1, pal.c("white", 5))
        cv.hline(ox1 - 1, ox1 + 3, oy1 + 2, pal.c("teal", 4))

    return cv


# =============================================================================
# Sprite 3: pi-f18-str-reef-beacon-lighthouse.png (4x7 = 64x112px, structure)
# =============================================================================


def build_reef_beacon_lighthouse(pal: PiratePalette) -> PixelCanvas:
    """
    Coral-Limestone & Red-Striped Reef Lighthouse Tower (64x112px, 4x7 tiles):
    - Jagged wave-lashed reef rock & coral-stone foundation ringed by turquoise surf
    - Tapered cylindrical 3/4 masonry shaft with elliptical curved courses:
      alternating fossil-pitted cream coral-limestone & bold maritime crimson stripes
    - Arched iron-studded wooden pier door with stone steps, storm sconce & mooring bollard
    - Corbelled stone watch-gallery with wrought-iron railing
    - Oxidized/burnished copper lantern cage enclosing a blazing golden beacon fire
    """
    cv = PixelCanvas(64, 112, pal)

    # 1. Reef Lagoon Surf & Abyssal Contact Shadow Ring (y=93..110)
    for y in range(93, 111):
        for x in range(2, 62):
            nx = (x - 31.5) / 29.5
            ny = (y - 101.5) / 8.8
            d = nx * nx + ny * ny + 0.08 * math.sin(x * 0.45 + y * 0.3)
            if d <= 1.0:
                h = ihash(x, y, 501)
                if d > 0.85:
                    cv.put(x, y, pal.c("white", 4 + (h % 3)) if (x + y) % 3 != 0 else pal.c("teal", 4))
                elif d > 0.68:
                    cv.put(x, y, pal.c("teal", 2 + (h & 1)))
                elif d > 0.52:
                    cv.put(x, y, pal.c("glass", 1 + (h & 1)))
                else:
                    cv.put(x, y, pal.c("ink", 0))

    # 2. Jagged Reef Rock & Wet Sea-Moss Plinth Outcrop (x=5..59, y=87..106)
    rock_lobes = [
        (14.0, 97.5, 9.5, 5.8),
        (24.0, 99.0, 11.0, 6.2),
        (39.0, 99.0, 11.5, 6.2),
        (50.0, 97.5, 9.2, 5.6),
        (32.0, 95.0, 21.5, 6.5),
    ]
    for y in range(87, 106):
        for x in range(5, 60):
            inside = False
            min_norm = 9.0
            for cx, cy, rx, ry in rock_lobes:
                n = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if n <= 1.0:
                    inside = True
                    if n < min_norm:
                        min_norm = n
            if not inside:
                continue
            h = ihash(x, y, 509)
            if min_norm > 0.82:
                cv.put(x, y, pal.c("stone", 0))
            elif y >= 101 and (h % 3 != 0):
                # Wet tidal kelp & sea-moss clinging to lower reef rocks
                cv.put(x, y, pal.c("foliage", 1 + (h % 3)) if (h & 1) else pal.c("moss", 1 + (h % 2)))
            else:
                # Faceted sunlit top-left vs shadowed bottom-right reef stone
                facet = ((x // 4) * 3 + (y // 3) * 5) % 4
                shade = 3 if (x < 28 and y < 96) else (2 if x < 42 else 1)
                shade = max(1, min(4, shade + (1 if facet == 0 and y < 95 else (-1 if facet == 3 else 0))))
                cv.put(x, y, pal.c("stone", shade) if (h & 1) else pal.c("pavement", shade))

    # 3. Tapered Cylindrical Coral-Limestone & Crimson-Striped Tower Shaft (y=33..97)
    cx_tower = 31.5
    for y in range(33, 98):
        t = (y - 33) / 64.0  # 0.0 at cornice -> 1.0 at flared base
        # Slight entasis + flared battered base below y=80
        flare = ((t - 0.72) / 0.28) ** 2 * 2.2 if t > 0.72 else 0.0
        radius = 14.5 + t * 5.2 + flare
        xl = int(round(cx_tower - radius))
        xr = int(round(cx_tower + radius))
        for x in range(xl, xr + 1):
            nx = (x - cx_tower) / max(1.0, radius)  # -1.0 (left) .. +1.0 (right)
            # 3/4 downward elliptical arc so stripes & stone courses curve around cylinder!
            arc_drop = 2.6 * math.sqrt(max(0.0, 1.0 - nx * nx))
            y_eff = y - arc_drop

            # Determine stripe band from curved y_eff
            if y_eff < 37.5:
                band = "neck"
            elif y_eff < 50.5:
                band = "red_upper"
            elif y_eff < 63.5:
                band = "cream_mid"
            elif y_eff < 77.5:
                band = "red_lower"
            else:
                band = "cream_base"

            # Masonry course seams (every 5px along curved y_eff) & staggered vertical joints
            course = int(math.floor(y_eff / 5.0))
            in_h_mortar = abs(y_eff - course * 5.0) < 0.52
            angle_slot = int(math.floor((math.asin(max(-0.99, min(0.99, nx))) + 1.6) * 4.2 + (course & 1) * 0.5))
            prev_slot = int(math.floor((math.asin(max(-0.99, min(0.99, (x - 1 - cx_tower) / max(1.0, radius)))) + 1.6) * 4.2 + (course & 1) * 0.5))
            in_v_mortar = (x > xl + 1) and (x < xr - 1) and (angle_slot != prev_slot)

            # Cylindrical top-left sunlight (-0.42 peak) -> right core shadow (+0.72) -> faint sea rim (+0.92)
            if nx < -0.88 or nx > 0.90:
                # Material-colored [0] cylindrical contour!
                if band.startswith("red"):
                    cv.put(x, y, pal.c("maple", 0))
                else:
                    cv.put(x, y, pal.c("stone", 0))
                continue

            h = ihash(x, y, 523)
            if nx < -0.58:
                lit = 3
            elif nx < -0.10:
                lit = 5  # Brightest sunlit coral/crimson face
            elif nx < 0.32:
                lit = 4
            elif nx < 0.68:
                lit = 2
            elif nx < 0.84:
                lit = 1  # Core terminator shadow
            else:
                lit = 2  # Subtle turquoise/ambient reflected rim

            if in_h_mortar or in_v_mortar:
                lit = max(0, lit - 2)
            elif (h % 11 == 0):
                lit = max(1, lit - 1)

            if band in ("red_upper", "red_lower"):
                # Sun-weathered crimson lighthouse warning stripe
                cv.put(x, y, pal.c("maple", min(5, lit)) if (course + h) % 3 else pal.c("red", min(4, lit)))
            elif band == "neck":
                cv.put(x, y, pal.c("cream", max(1, lit - 1)))
            else:
                # Warm Caribbean coral-limestone masonry
                cv.put(x, y, pal.c("cream", min(6, lit + 1)) if (h & 1) else pal.c("kinari", min(5, lit)))

    # 4. Vertical Slit Windows & Nautical Brass Compass Medallion on Shaft
    # Upper slit window (x=28..33, y=42..50)
    cv.rect(28, 43, 33, 50, pal.c("maple", 0))
    cv.hline(29, 32, 42, pal.c("maple", 0))
    cv.rect(29, 43, 32, 49, pal.c("orange", 4))
    cv.vline(30, 44, 48, pal.c("yellow", 5))
    cv.put(30, 45, pal.c("white", 6))
    cv.hline(27, 34, 50, pal.c("cream", 5))
    cv.hline(27, 34, 51, pal.c("stone", 1))

    # Middle offset lookout window (x=21..25, y=56..63) + Brass Compass Rose Medallion (x=36..41, y=57..62)
    cv.rect(21, 56, 25, 63, pal.c("stone", 0))
    cv.rect(22, 57, 24, 62, pal.c("orange", 3))
    cv.vline(23, 57, 61, pal.c("yellow", 5))
    cv.hline(20, 26, 63, pal.c("cream", 6))
    # Nautical medallion
    cv.disk(38, 59, 2.6, pal.c("cha", 1))
    cv.disk(38, 59, 1.8, pal.c("teal", 2))
    cv.put(38, 58, pal.c("yellow", 5))
    cv.put(38, 60, pal.c("yellow", 3))
    cv.put(37, 59, pal.c("yellow", 4))
    cv.put(39, 59, pal.c("yellow", 3))

    # 5. Arched Coral-Stone Portal, Wooden Pier Door, Storm Sconce & Mooring Bollard
    # Cut coral-stone entry steps (x=21..42, y=96..105)
    for st, (sx0, sx1, sy) in enumerate([(22, 41, 97), (20, 43, 100), (19, 44, 103)]):
        cv.rect(sx0, sy, sx1, sy + 2, pal.c("stone", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy, pal.c("cream", 5 - st))
        cv.hline(sx0 + 1, sx1 - 1, sy + 1, pal.c("kinari", 3 - min(2, st)))

    # Heavy Voussoir Coral-Limestone Door Arch (x=22..41, y=76..96)
    for y in range(76, 97):
        for x in range(22, 42):
            dx = x - 31.5
            dy = min(0.0, y - 83.0)
            r = math.hypot(dx, dy * 1.15)
            if y < 83 and r > 9.8:
                continue
            if (y < 83 and r >= 7.2) or (y >= 83 and (x <= 24 or x >= 39)):
                # Raised coral-limestone arch stones
                voussoir = int((math.atan2(dy, dx) + 3.2) * 3.5) if y < 83 else (y // 3)
                if r >= 9.0 or x in (22, 41):
                    cv.put(x, y, pal.c("stone", 1))
                elif voussoir % 2 == 0:
                    cv.put(x, y, pal.c("cream", 5 if x < 33 else 3))
                else:
                    cv.put(x, y, pal.c("kinari", 4 if x < 33 else 2))
            else:
                # Iron-studded ship-timber pier door leaves!
                if y < 83 and r >= 6.4:
                    cv.put(x, y, pal.c("darkwood", 0))
                elif x in (25, 31, 38) or y == 96:
                    cv.put(x, y, pal.c("darkwood", 0))
                else:
                    plank_col = (x - 25) % 3
                    cv.put(x, y, pal.c("cha", 4 if x < 32 else 3) if plank_col == 1 else pal.c("wood", 3 if x < 32 else 2))

    # Wrought-iron strap hinges & brass ring handles on pier door
    for hy in (85, 92):
        cv.hline(25, 29, hy, pal.c("kuro", 2))
        cv.hline(34, 38, hy, pal.c("kuro", 2))
        cv.put(28, hy, pal.c("steel", 4))
        cv.put(35, hy, pal.c("steel", 4))
    cv.put(30, 89, pal.c("yellow", 5))
    cv.put(33, 89, pal.c("yellow", 4))

    # Flanking Brass Wall Lantern Sconce (x=16..20, y=80..86) & Reef Mooring Bollard (x=46..52, y=91..99)
    cv.hline(17, 21, 81, pal.c("kuro", 1))
    cv.rect(16, 82, 19, 86, pal.c("kuro", 1))
    cv.rect(17, 83, 18, 85, pal.c("yellow", 5))
    cv.put(17, 84, pal.c("white", 6))
    # Timber mooring bollard with hemp rope coil on right reef ledge
    cv.rect(47, 91, 51, 98, pal.c("darkwood", 0))
    cv.vline(48, 92, 97, pal.c("wood", 4))
    cv.vline(49, 92, 97, pal.c("wood", 3))
    cv.hline(47, 51, 91, pal.c("cedar", 5))
    cv.hline(46, 52, 94, pal.c("straw", 4))
    cv.hline(46, 52, 95, pal.c("straw", 2))

    # 6. Corbelled Stone Watch-Gallery & Wrought-Iron Railing (x=11..52, y=23..36)
    # Stone corbel brackets under overhang (y=32..36)
    for bx in range(15, 49, 4):
        cv.rect(bx, 33, bx + 1, 36, pal.c("stone", 1 if bx > 34 else 3))
        cv.put(bx, 33, pal.c("cream", 4))
    # Circular 3/4 stone gallery platform (x=11..52, y=28..33)
    cv.ellipse(31.5, 30.5, 20.5, 3.2, pal.c("stone", 0))
    cv.ellipse(31.5, 30.0, 19.5, 2.5, pal.c("cream", 4))
    cv.ellipse(31.5, 29.5, 18.0, 1.8, pal.c("pavement", 4))
    # Curved wrought-iron gallery balustrade (x=12..51, y=23..30)
    for x in range(12, 52):
        nx = (x - 31.5) / 19.5
        ry_bot = int(round(29.0 + 2.2 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        ry_top = ry_bot - 5
        cv.put(x, ry_top, pal.c("kuro", 0 if x > 35 else 2))
        if x > 14 and x < 34:
            cv.put(x, ry_top, pal.c("steel", 4))
        if (x - 12) % 4 == 0 or x in (12, 51):
            cv.vline(x, ry_top, ry_bot, pal.c("kuro", 1))
            if x < 34:
                cv.put(x, ry_top - 1, pal.c("yellow", 4))

    # 7. Copper Lantern Cage, Blazing Golden Beacon Fire & Verdigris Dome (y=2..29)
    # Verdigris-patinated copper base drum inside gallery (x=18..45, y=24..29)
    for y in range(24, 30):
        for x in range(18, 46):
            nx = (x - 31.5) / 13.5
            if abs(nx) > 1.0:
                continue
            is_panel_rib = (x in (23, 29, 35, 40))
            if abs(nx) > 0.88 or y in (24, 29):
                cv.put(x, y, pal.c("rooftile", 0))
            elif is_panel_rib:
                cv.put(x, y, pal.c("rooftile", 2 if nx < 0.2 else 1))
            elif y == 25:
                # Oxidized verdigris patina drip rim under lantern sill
                cv.put(x, y, pal.c("teal", 3 if nx < 0.0 else 2) if nx < 0.45 else pal.c("moss", 1))
            elif nx < -0.20:
                cv.put(x, y, pal.c("rooftile", 4))
            elif nx < 0.35:
                cv.put(x, y, pal.c("rooftile", 3))
            else:
                cv.put(x, y, pal.c("rooftile", 1))

    # Glazed Copper Lantern Room (x=19..44, y=11..24) + Blazing Golden Beacon Fire!
    for y in range(11, 25):
        for x in range(19, 45):
            if x in (19, 44):
                cv.put(x, y, pal.c("rooftile", 0))
            else:
                # Teal lantern glass backdrop glowing warm toward center
                dist_c = abs(x - 31.5)
                if dist_c > 9.5:
                    cv.put(x, y, pal.c("glass", 3 if x < 31 else 2))
                else:
                    cv.put(x, y, pal.c("orange", 2))

    # Roaring Multi-Tongued Golden Beacon Fire inside Lantern Cage (x=22..41, y=12..24)
    # Iron brazier basket at base (y=22..24)
    cv.rect(24, 22, 39, 24, pal.c("kuro", 1))
    for bx in range(25, 39, 2):
        cv.put(bx, 23, pal.c("orange", 4))
    # Leaping outer orange-crimson tongues, golden inner body & white-hot beacon core
    for y in range(12, 23):
        vy = (22 - y) / 10.0  # 0 at base -> 1 at flame tips
        for x in range(22, 42):
            dx = (x - 31.5) / (8.8 * (1.05 - 0.55 * vy))
            tongue = 0.22 * math.sin((x - 21) * 1.35 + y * 0.4)
            r = abs(dx) - tongue
            if r <= 1.0:
                if r < 0.32 and y >= 15:
                    cv.put(x, y, pal.c("white", 6))
                elif r < 0.58 and y >= 14:
                    cv.put(x, y, pal.c("yellow", 5))
                elif r < 0.80:
                    cv.put(x, y, pal.c("orange", 5 if y >= 16 else 4))
                else:
                    cv.put(x, y, pal.c("orange", 3 if y >= 15 else 2))

    # Copper-Bronze Lantern Cage Vertical & Diagonal Mullions Over Glass/Fire
    for mx in (19, 24, 31, 38, 44):
        cv.vline(mx, 11, 24, pal.c("rooftile", 1 if mx > 33 else 3))
        if 20 < mx < 43:
            cv.vline(mx + 1, 11, 24, pal.c("rooftile", 5 if mx <= 31 else 2))
    cv.hline(18, 45, 11, pal.c("rooftile", 2))
    cv.hline(18, 45, 24, pal.c("rooftile", 3))

    # Ribbed Verdigris-and-Copper Dome Cupola & Gilded Spire Finial (x=17..46, y=2..11)
    for y in range(5, 12):
        t = (y - 5) / 6.0
        rad = 3.5 + math.sin(t * math.pi * 0.5) * 11.5
        xl = int(round(31.5 - rad))
        xr = int(round(31.5 + rad))
        for x in range(xl, xr + 1):
            nx = (x - 31.5) / max(1.0, rad)
            if abs(nx) > 0.88 or y == 5:
                cv.put(x, y, pal.c("moss", 0))
            elif y == 11:
                # Warm golden firelight bounce under cupola eaves!
                cv.put(x, y, pal.c("rooftile", 5 if abs(nx) < 0.5 else 3))
            elif int(round(nx * 4)) % 2 == 0 and nx < 0.35:
                cv.put(x, y, pal.c("teal", 4 if nx < -0.1 else 3))
            elif nx < 0.25:
                cv.put(x, y, pal.c("moss", 4 if nx < -0.2 else 3))
            else:
                cv.put(x, y, pal.c("moss", 1))

    # Copper vent ball & gilded beacon weathervane spire at y=1..5
    cv.disk(31, 5, 2.0, pal.c("rooftile", 4))
    cv.put(31, 4, pal.c("yellow", 5))
    cv.vline(31, 1, 4, pal.c("yellow", 4))
    cv.hline(29, 34, 3, pal.c("yellow", 5))
    cv.put(34, 2, pal.c("orange", 4))

    return cv


# =============================================================================
# Sprite 4: pi-f18-prop-kraken-shattered-wreck.png (6x4 = 96x64px, prop)
# =============================================================================


def _draw_kraken_tentacle(
    cv: PixelCanvas,
    pal: PiratePalette,
    spine: Sequence[Tuple[float, float, float]],
    sucker_side: int,
) -> None:
    """
    Sculpt a tapered cylindrical purple-crimson Kraken tentacle along `spine`
    `[(x, y, radius), ...]` with wet dorsal sheen and raised fleshy suction cups!
    """
    dense: List[Tuple[float, float, float, float, float]] = []
    for i in range(len(spine) - 1):
        x0, y0, r0 = spine[i]
        x1, y1, r1 = spine[i + 1]
        steps = max(4, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + (1 if i == len(spine) - 2 else 0)):
            t = s / float(steps)
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t
            pr = r0 + (r1 - r0) * t
            tx = x1 - x0
            ty = y1 - y0
            tlen = max(0.001, math.hypot(tx, ty))
            dense.append((px, py, pr, tx / tlen, ty / tlen))

    # Pass 1: Dark abyssal plum-crimson contour
    for px, py, pr, _, _ in dense:
        cv.disk(int(round(px)), int(round(py)), pr + 0.85, pal.c("rooftile", 0))

    # Pass 2: Shaded muscular cephalopod flesh
    for idx, (px, py, pr, tx, ty) in enumerate(dense):
        ri = int(math.ceil(pr + 1))
        cx_i, cy_i = int(round(px)), int(round(py))
        ring_band = (idx // 5) % 2
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                dist = math.hypot(dx, dy)
                if dist > pr:
                    continue
                # Light vector from top-left (-0.65, -0.75)
                dot_light = (-0.65 * dx - 0.75 * dy) / max(1.0, pr)
                if dot_light > 0.52 and dist < pr * 0.78:
                    # Wet slime specular highlight along dorsal ridge
                    col = pal.c("pink", 4 if ring_band == 0 else 5)
                elif dot_light > 0.15:
                    col = pal.c("red", 3 if ring_band == 0 else 4)
                elif dot_light > -0.28:
                    col = pal.c("pink", 2) if ring_band else pal.c("red", 2)
                else:
                    # Deep purple-wine ventral shadow
                    col = pal.c("rooftile", 1) if ring_band else pal.c("red", 0)
                cv.put(cx_i + dx, cy_i + dy, col)

    # Pass 3: Raised fleshy suction cups along ventral curve (`sucker_side` normal)
    last_sx, last_sy = -999.0, -999.0
    for idx, (px, py, pr, tx, ty) in enumerate(dense):
        if idx < 3 or pr < 1.3:
            continue
        nx = -ty * sucker_side
        ny = tx * sucker_side
        sx = px + nx * (pr * 0.88)
        sy = py + ny * (pr * 0.88)
        spacing = max(3.6, pr * 1.25)
        if math.hypot(sx - last_sx, sy - last_sy) < spacing:
            continue
        last_sx, last_sy = sx, sy
        iscx, iscy = int(round(sx)), int(round(sy))
        if pr >= 3.6:
            # Large 3x3 / 4x4 raised suction cup with pale rim & dark hollow pit
            cv.disk(iscx, iscy, 1.9, pal.c("pink", 1))
            cv.disk(iscx, iscy, 1.4, pal.c("kinari", 4))
            cv.put(iscx - 1, iscy - 1, pal.c("kinari", 5))
            cv.put(iscx, iscy, pal.c("red", 0))
        elif pr >= 2.2:
            # Medium 2x2 / 3x3 suction cup
            cv.rect(iscx - 1, iscy - 1, iscx + 1, iscy + 1, pal.c("pink", 4))
            cv.put(iscx - 1, iscy - 1, pal.c("kinari", 5))
            cv.put(iscx, iscy, pal.c("red", 0))
        else:
            # Small tip sucker bud
            cv.put(iscx, iscy, pal.c("kinari", 4))
            cv.put(iscx + (1 if nx >= 0 else -1), iscy, pal.c("pink", 3))


def build_kraken_shattered_wreck(pal: PiratePalette) -> PixelCanvas:
    """
    Splintered Galleon Stern Wreckage Gripped by 2 Giant Kraken Tentacles (96x64px, 6x4):
    - Jagged dark reef crags & churning turquoise/abyssal surf vortex
    - Tilted (~18 deg) splintered galleon stern section: ripped oak ribs, snapped
      mizzenmast with torn crimson banner, shattered helm, breached gunport cannon,
      and gilded baroque stern cabin windows
    - 2 giant purple-crimson suction-cupped Kraken tentacles erupting from the reef
      and crushing the hull & stern gallery
    """
    cv = PixelCanvas(96, 64, pal)

    # 1. Churning Abyssal Reef Vortex & Turquoise Surf Base (y=41..62)
    for y in range(41, 63):
        for x in range(4, 92):
            nx = (x - 48.0) / 43.5
            ny = (y - 52.0) / 10.5
            d = nx * nx + ny * ny + 0.09 * math.sin(x * 0.35 - y * 0.45)
            if d <= 1.0:
                h = ihash(x, y, 601)
                swirl = math.sin(d * 11.0 + math.atan2(ny, nx) * 2.0)
                if d > 0.84:
                    cv.put(x, y, pal.c("white", 4 + (h & 1)) if (x + y) % 3 == 0 else pal.c("teal", 3))
                elif d > 0.66 or swirl > 0.72:
                    cv.put(x, y, pal.c("teal", 2 + (h & 1)))
                elif d > 0.44:
                    cv.put(x, y, pal.c("glass", 1 + (h & 1)))
                else:
                    cv.put(x, y, pal.c("ink", 0))

    # 2. Background Reef Crags (left & center-back) before Wreckage
    def draw_reef_rock(pts: Sequence[Tuple[float, float]], light_bias: int = 0) -> None:
        cv.poly(pts, pal.c("stone", 0))
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        inner = [(cx + (px - cx) * 0.86, cy + (py - cy) * 0.86) for px, py in pts]
        cv.poly(inner, pal.c("stone", 2 + light_bias))
        left_f = [pts[0], pts[1], (cx, cy), pts[-1]]
        cv.poly(left_f, pal.c("stone", min(4, 3 + light_bias)))

    draw_reef_rock([(5, 55), (10, 43), (18, 41), (26, 48), (24, 57), (9, 58)], 0)
    draw_reef_rock([(72, 56), (76, 44), (85, 42), (91, 51), (87, 58)], -1)

    # 3. Left Kraken Tentacle — Lower Rear Coil Behind Wreck Breach
    left_tentacle_lower = [
        (15.0, 52.0, 5.4),
        (11.5, 43.0, 4.9),
        (12.5, 33.0, 4.4),
        (19.0, 26.0, 3.9),
    ]
    _draw_kraken_tentacle(cv, pal, left_tentacle_lower, sucker_side=1)

    # 4. Tilted, Splintered Galleon Stern Wreckage (x=18..78, y=7..53, ~18° port list!)
    # Flooded dark interior bilge cavity at ripped forward end (x=20..44, y=25..48)
    cv.poly([(20, 34), (30, 23), (50, 20), (46, 48), (24, 50)], pal.c("ink", 0))
    cv.poly([(22, 35), (31, 25), (47, 23), (44, 46), (25, 48)], pal.c("darkwood", 1))

    # Exposed Curved Oak Hull Ribs jutting from ripped port/starboard breach
    for ri, rx0 in enumerate((21, 26, 31, 36)):
        ry_top = 28 - ri * 2
        ry_bot = 48 - ri
        cv.line(rx0, ry_bot, rx0 - 2, ry_top, pal.c("darkwood", 0))
        cv.line(rx0 + 1, ry_bot, rx0 - 1, ry_top, pal.c("wood", 4 if ri < 2 else 3))
        cv.put(rx0 - 1, ry_top, pal.c("cedar", 5))  # Pale snapped rib tip

    # Tilted 3/4 Broken Poop / Quarterdeck Planks (x=26..73, y=16..34)
    deck_pts = [(26, 29), (47, 17), (72, 20), (54, 34)]
    cv.poly(deck_pts, pal.c("darkwood", 0))
    for y in range(17, 35):
        for x in range(26, 73):
            if not cv.is_opaque(x, y) or cv.px[y][x] != pal.c("darkwood", 0):
                continue
            # Check interior away from 1px border
            plank_idx = int((x * 0.32 + y * 0.85)) % 3
            h = ihash(x, y, 613)
            if plank_idx == 0:
                cv.put(x, y, pal.c("wood", 2))
            else:
                cv.put(x, y, pal.c("cedar", 3 + (h & 1)) if ((x + y) & 2) else pal.c("wood", 4))

    # Jagged Pale-Wood Deck & Hull Splinters jutting left from the fracture!
    for sx0, sy0, sx1, sy1 in [
        (28, 28, 18, 31),
        (31, 25, 21, 26),
        (36, 22, 27, 22),
        (41, 19, 33, 18),
        (34, 41, 22, 44),
        (37, 45, 25, 49),
    ]:
        cv.line(sx0, sy0, sx1, sy1, pal.c("darkwood", 0))
        cv.line(sx0, sy0 + 1, sx1 + 2, sy1 + 1, pal.c("cedar", 5))
        cv.put(sx1, sy1, pal.c("straw", 4))

    # Snapped Tilted Mizzenmast Stump, Torn Crimson Rag & Tangled Rigging (x=36..54, y=7..26)
    cv.poly([(41, 25), (45, 25), (41, 8), (37, 9)], pal.c("wood", 3))
    cv.line(37, 9, 41, 25, pal.c("darkwood", 0))
    cv.line(41, 8, 45, 25, pal.c("darkwood", 0))
    cv.line(38, 9, 42, 24, pal.c("cha", 5))
    # Jagged pale splintered mast top
    cv.put(38, 7, pal.c("cedar", 5))
    cv.put(40, 6, pal.c("straw", 5))
    cv.put(40, 7, pal.c("cedar", 4))
    # Torn crimson corsair rag hanging from broken cross-spar
    cv.line(33, 13, 52, 11, pal.c("wood", 4))
    cv.line(33, 14, 52, 12, pal.c("darkwood", 0))
    cv.poly([(42, 12), (52, 11), (54, 18), (49, 20), (46, 16), (43, 19)], pal.c("red", 2))
    cv.line(43, 13, 51, 12, pal.c("red", 4))
    cv.line(44, 15, 50, 14, pal.c("maple", 3))
    # Tangled hemp rigging lines
    cv.line(34, 14, 29, 27, pal.c("straw", 3))
    cv.line(51, 12, 58, 22, pal.c("straw", 2))

    # Half-Shattered Brass Ship's Wheel on Tilted Quarterdeck (x=50..57, y=18..25)
    cv.line(53, 20, 54, 25, pal.c("darkwood", 1))
    cv.ellipse(53, 21, 3.2, 2.8, pal.c("yellow", 3))
    cv.ellipse(53, 21, 1.8, 1.5, pal.c("cedar", 3))
    cv.line(50, 21, 56, 21, pal.c("yellow", 5))
    cv.line(53, 18, 53, 23, pal.c("yellow", 4))

    # Tilted Starboard/Stern Galleon Hull & Gilded Baroque Stern Gallery (x=33..78, y=20..52)
    hull_pts = [(32, 38), (52, 29), (74, 20), (78, 39), (56, 51), (36, 50)]
    cv.poly(hull_pts, pal.c("darkwood", 0))
    for y in range(21, 52):
        for x in range(33, 79):
            if not cv.is_opaque(x, y) or cv.px[y][x] != pal.c("darkwood", 0):
                continue
            # Slanted strake coordinate matching 18-deg stern list
            s_coord = int(round((y - 32) + (x - 53) * 0.38))
            h = ihash(x, y, 631)
            if x in (33, 78) or y >= 50:
                cv.put(x, y, pal.c("darkwood", 0))
            elif -1 <= s_coord <= 2:
                # Torn crimson corsair sheer stripe
                cv.put(x, y, pal.c("maple", 3 if s_coord <= 0 else 2))
            elif s_coord == 3:
                cv.put(x, y, pal.c("yellow", 3))
            elif s_coord % 3 == 0:
                cv.put(x, y, pal.c("darkwood", 1))
            else:
                cv.put(x, y, pal.c("wood", 3 + (h & 1)) if x < 60 else pal.c("cha", 3))

    # Ornate Tilted Stern Transom Windows & Cracked Glass (x=57..75, y=23..39)
    cv.poly([(58, 31), (74, 23), (76, 34), (60, 41)], pal.c("cha", 2))
    cv.line(58, 31, 74, 23, pal.c("yellow", 4))
    cv.line(60, 41, 76, 34, pal.c("yellow", 3))
    for wi, (wx, wy) in enumerate([(60, 31), (65, 29), (70, 26)]):
        if wi == 1:
            # Shattered dark cabin window cavity!
            cv.rect(wx, wy, wx + 3, wy + 5, pal.c("ink", 0))
            cv.put(wx, wy, pal.c("glass", 5))
            cv.put(wx + 3, wy + 4, pal.c("glass", 4))
        else:
            cv.rect(wx, wy, wx + 3, wy + 5, pal.c("glass", 2))
            cv.line(wx, wy + 4, wx + 2, wy + 1, pal.c("glass", 5))
        cv.vline(wx - 1, wy - 1, wy + 5, pal.c("yellow", 4))
        cv.vline(wx + 4, wy - 1, wy + 5, pal.c("yellow", 3))

    # Crooked Brass Stern Lantern Hanging Off Corner (x=75..80, y=19..27)
    cv.line(74, 22, 77, 19, pal.c("kuro", 1))
    cv.rect(76, 20, 79, 25, pal.c("yellow", 3))
    cv.rect(77, 21, 78, 24, pal.c("orange", 4))
    cv.put(77, 22, pal.c("yellow", 5))

    # Spilled Cast-Iron Cannon Barrel Jutting from Breached Gunport (x=38..47, y=38..46)
    cv.rect(40, 37, 45, 42, pal.c("ink", 0))
    cv.poly([(41, 39), (44, 39), (41, 46), (37, 45)], pal.c("kuro", 2))
    cv.line(42, 39, 39, 45, pal.c("steel", 4))
    cv.hline(37, 41, 45, pal.c("steel", 5))
    cv.put(39, 46, pal.c("kuro", 0))

    # 5. Giant Purple-Crimson Suction-Cupped Kraken Tentacles Crushing the Wreck!
    # (A) Upper-Foreground Half of Left Tentacle: wraps OVER breached deck & curls high!
    left_tentacle_upper = [
        (19.0, 26.0, 3.9),
        (28.0, 26.5, 3.6),
        (33.5, 22.0, 3.1),
        (31.0, 14.0, 2.5),
        (23.5, 8.0, 1.9),
        (17.0, 5.5, 1.3),
        (14.0, 8.5, 0.9),
    ]
    _draw_kraken_tentacle(cv, pal, left_tentacle_upper, sucker_side=1)

    # (B) Massive Right-Foreground Kraken Tentacle: surges from right reef, grips stern gallery & rears high!
    right_tentacle = [
        (78.0, 53.0, 5.8),
        (72.0, 44.0, 5.2),
        (61.0, 37.5, 4.6),
        (58.0, 30.5, 4.0),
        (65.5, 24.5, 3.4),
        (76.5, 19.0, 2.8),
        (81.5, 12.0, 2.1),
        (76.0, 7.0, 1.5),
        (70.5, 8.5, 1.0),
    ]
    _draw_kraken_tentacle(cv, pal, right_tentacle, sucker_side=-1)

    # 6. Foreground Reef Rock Crags, Wet Kelp & White Surf Splash Over Tentacle Bases
    draw_reef_rock([(41, 59), (45, 50), (53, 49), (58, 55), (55, 60)], 0)
    # Wet emerald kelp fronds draped over rocks
    for kx, ky in [(12, 48), (15, 50), (47, 52), (51, 53), (79, 49), (83, 51)]:
        cv.vline(kx, ky, ky + 5, pal.c("foliage", 2))
        cv.put(kx + 1, ky + 1, pal.c("foliage", 4))
        cv.put(kx, ky + 5, pal.c("foliage", 1))
    # Dynamic white surf spray arcs where Kraken tentacles breach the lagoon
    for fx, fy in [
        (10, 52), (11, 51), (18, 53), (19, 52), (20, 54),
        (72, 53), (73, 52), (74, 54), (82, 53), (83, 52), (84, 54),
        (38, 52), (39, 53), (59, 53), (60, 52),
    ]:
        cv.put(fx, fy, pal.c("white", 5))

    return cv


# =============================================================================
# Sprite 5: pi-f18-str-rope-jetty-pier-h.png (6x3 = 96x48px, structure)
# =============================================================================


def _draw_catenary_rope(
    cv: PixelCanvas,
    pal: PiratePalette,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    sag: float,
) -> None:
    """Draw a 3px braided hemp guard-rope sagging cleanly between two harbor bollards."""
    span = max(1, x1 - x0)
    for x in range(x0, x1 + 1):
        t = (x - x0) / float(span)
        yc = y0 + (y1 - y0) * t + sag * 4.0 * t * (1.0 - t)
        yi = int(round(yc))
        strand = (x + yi) % 3
        cv.put(x, yi - 1, pal.c("straw", 0))
        if strand == 0:
            cv.put(x, yi, pal.c("yellow", 4))
        elif strand == 1:
            cv.put(x, yi, pal.c("straw", 4))
        else:
            cv.put(x, yi, pal.c("straw", 2))
        cv.put(x, yi + 1, pal.c("straw", 1 if strand != 2 else 0))


def _draw_timber_bollard(
    cv: PixelCanvas,
    pal: PiratePalette,
    x0: int,
    y_top: int,
    y_bot: int,
    wet_base: bool,
) -> None:
    """Draw an 8px wide cylindrical weathered ship-timber piling with iron ring & 3/4 top cap."""
    w = 8
    # Vertical cylindrical timber shaft
    for y in range(y_top + 2, y_bot + 1):
        is_band = (y in (y_top + 4, y_top + 5))
        is_wet = wet_base and (y >= y_bot - 4)
        for dx in range(w):
            x = x0 + dx
            h = ihash(x, y, 709)
            if dx in (0, w - 1) or y == y_bot:
                cv.put(x, y, pal.c("kuro", 0) if is_band else pal.c("darkwood", 0))
            elif is_band:
                # Forged iron collar band + bright rivet
                if dx == 2 and y == y_top + 4:
                    cv.put(x, y, pal.c("steel", 5))
                else:
                    cv.put(x, y, pal.c("steel", 4 if dx in (1, 2) else (3 if dx in (3, 4) else 1)))
            elif is_wet and (h % 3 != 0):
                # Wet green sea-moss & barnacles near harbor waterline
                if (x + y) % 4 == 0:
                    cv.put(x, y, pal.c("straw", 3))  # Pale barnacle cluster
                else:
                    cv.put(x, y, pal.c("moss", 3 if dx < 4 else 1) if (h & 1) else pal.c("foliage", 2 if dx < 4 else 1))
            else:
                # Cylindrical sunlit weathered piling grain
                shade = 4 if dx in (1, 2) else (3 if dx in (3, 4) else (2 if dx == 5 else 1))
                if dx == 3 and (y % 4 == 0):
                    shade = max(1, shade - 1)
                cv.put(x, y, pal.c("wood", shade) if (dx & 1) else pal.c("cedar", max(1, shade - 1)))

    # 3/4 Circular End-Grain Timber Cap at top of bollard (y_top .. y_top+2)
    cv.hline(x0 + 1, x0 + w - 2, y_top, pal.c("darkwood", 0))
    cv.hline(x0, x0 + w - 1, y_top + 1, pal.c("cedar", 5))
    cv.put(x0, y_top + 1, pal.c("darkwood", 0))
    cv.put(x0 + w - 1, y_top + 1, pal.c("darkwood", 0))
    cv.hline(x0 + 1, x0 + w - 2, y_top + 2, pal.c("straw", 3))
    cv.put(x0 + 3, y_top + 1, pal.c("straw", 4))
    cv.hline(x0 + 1, x0 + w - 2, y_top + 3, pal.c("darkwood", 1))


def build_rope_jetty_pier_h(pal: PiratePalette) -> PixelCanvas:
    """
    Salt-Weathered Ship-Timber & Hemp-Rope Harbor Jetty Bridge (96x48px, 6x3, horizontal):
    - ry=0 (y=0..15): North rope-linked weathered timber bollard pilings, catenary hemp
      guard-ropes (seamless at x=0 and x=95), brass dock lantern & coiled mooring line.
    - ry=1 (y=16..31): 100% opaque, low-contrast walkable transverse ship-timber plank
      deck with longitudinal curb stringers & recessed iron spike heads.
    - ry=2 (y=32..47): South rope-linked bollard pilings, timber deck fascia & cross-braced
      harbor trestle over dark lagoon shadow, barnacle-moss bases & turquoise ripples.
    """
    cv = PixelCanvas(96, 48, pal)

    bollard_xs = [8, 32, 56, 80]  # Symmetric 24px spacing across 96px (seamless ends!)

    # -------------------------------------------------------------------------
    # 1. ry=0 (y=0..15): North Curb Stringer, Catenary Ropes & Bollard Pilings
    # -------------------------------------------------------------------------
    # Continuous north longitudinal timber stringer curb at y=13..15
    for x in range(96):
        cv.put(x, 13, pal.c("darkwood", 0))
        cv.put(x, 14, pal.c("cedar", 4 if (x % 6 != 0) else 3))
        cv.put(x, 15, pal.c("wood", 2))
        if x % 12 == 5:
            cv.put(x, 14, pal.c("steel", 4))

    # Background north sagging hemp ropes (drawn before bollards so ropes tuck cleanly into iron rings)
    _draw_catenary_rope(cv, pal, 0, 8, 8, 7, sag=1.2)
    _draw_catenary_rope(cv, pal, 15, 7, 32, 7, sag=3.2)
    _draw_catenary_rope(cv, pal, 39, 7, 56, 7, sag=3.2)
    _draw_catenary_rope(cv, pal, 63, 7, 80, 7, sag=3.2)
    _draw_catenary_rope(cv, pal, 87, 7, 95, 8, sag=1.2)

    # 4 North Timber Bollard Pilings (y=3..15)
    for bx in bollard_xs:
        _draw_timber_bollard(cv, pal, bx, y_top=3, y_bot=15, wet_base=False)
        # Hemp rope wrap around iron collar
        cv.hline(bx + 1, bx + 6, 7, pal.c("straw", 4))
        cv.hline(bx + 1, bx + 6, 8, pal.c("yellow", 3))

    # Lit Brass Dock Lantern perched atop 2nd North Bollard (x=33..38, y=0..4)
    cv.hline(34, 37, 0, pal.c("kuro", 1))
    cv.hline(33, 38, 1, pal.c("orange", 3))
    cv.rect(34, 2, 37, 4, pal.c("orange", 4))
    cv.rect(35, 2, 36, 3, pal.c("yellow", 5))
    cv.put(35, 2, pal.c("white", 6))
    cv.vline(33, 2, 4, pal.c("kuro", 1))
    cv.vline(38, 2, 4, pal.c("kuro", 1))

    # Coiled Hemp Mooring Line looped around base of 4th North Bollard (x=79..88, y=11..15)
    cv.hline(79, 88, 12, pal.c("straw", 4))
    cv.hline(79, 88, 13, pal.c("yellow", 3))
    cv.hline(80, 87, 14, pal.c("straw", 1))

    # -------------------------------------------------------------------------
    # 2. ry=1 (y=16..31): 100% Opaque Low-Contrast Walkable Ship-Timber Deck!
    # -------------------------------------------------------------------------
    # Uses close neighbors (wood[3..5], cedar[2..4], floorwood[2..3]) so characters
    # read effortlessly with zero high-contrast scanline moire!
    for y in range(16, 32):
        for x in range(96):
            plank_id = x // 6  # 16 transverse 6px-wide ship timbers across 96px
            px_in_plank = x % 6
            h = ihash(x, y, 733)

            if y == 16:
                # Subtle north curb inner bevel
                cv.put(x, y, pal.c("wood", 3 if px_in_plank != 0 else 2))
            elif y == 31:
                # Subtle south deck edge highlight lip before drop-off
                cv.put(x, y, pal.c("cedar", 4 if px_in_plank != 0 else 2))
            elif px_in_plank == 0:
                # Transverse plank seam (gentle low-contrast recess, never black!)
                cv.put(x, y, pal.c("wood", 3 if (y + plank_id) % 4 == 0 else 2))
            elif (y in (18, 29)) and (px_in_plank in (2, 4)):
                # Recessed weathered iron deck spike head along stringers
                cv.put(x, y, pal.c("pavement", 2))
            elif (y == 23 and (plank_id % 3 == 1)) or (y == 25 and (plank_id % 3 == 2)):
                # Staggered butt-joint across multi-board transverse planking
                cv.put(x, y, pal.c("wood", 3))
            else:
                # Gentle weathered teak & driftwood grain runs
                grain = ((y // 2) + plank_id + (h & 1)) % 3
                if (plank_id & 1) == 0:
                    cv.put(x, y, pal.c("cedar", 3 if grain > 0 else 2))
                else:
                    cv.put(x, y, pal.c("floorwood", 3) if grain == 2 else pal.c("wood", 4))

    # -------------------------------------------------------------------------
    # 3. ry=2 (y=32..47): Under-Deck Fascia, Cross-Braced Water Trestle & South Bollards
    # -------------------------------------------------------------------------
    # Deep harbor water shadow & lagoon ripples beneath the pier trestle (y=36..47)
    for y in range(36, 47):
        for x in range(96):
            h = ihash(x, y, 751)
            if y == 46:
                if (x + h) % 5 == 0:
                    cv.put(x, y, pal.c("teal", 3))
                elif (x + h) % 3 == 0:
                    cv.put(x, y, pal.c("glass", 2))
            elif y >= 44:
                cv.put(x, y, pal.c("glass", 1 if (x + y) % 3 == 0 else 0))
            else:
                cv.put(x, y, pal.c("ink", 0 if y < 41 else 1))

    # Diagonal Timber Cross-Bracing Struts under Deck (between pilings, y=36..44)
    for span_x0, span_x1 in [(15, 32), (39, 56), (63, 80)]:
        cv.line(span_x0, 36, span_x1, 43, pal.c("darkwood", 2))
        cv.line(span_x0, 37, span_x1, 44, pal.c("wood", 2))
        cv.line(span_x1, 36, span_x0, 43, pal.c("darkwood", 1))

    # Heavy Longitudinal Timber Fascia Beam & Joist Ends under South Deck Overhang (y=32..36)
    for x in range(96):
        is_joist = (x % 6 == 0)
        cv.put(x, 32, pal.c("darkwood", 0))
        cv.put(x, 33, pal.c("cha", 4) if not is_joist else pal.c("darkwood", 2))
        cv.put(x, 34, pal.c("wood", 3) if not is_joist else pal.c("darkwood", 1))
        cv.put(x, 35, pal.c("wood", 2))
        cv.put(x, 36, pal.c("darkwood", 0))
        if x % 12 == 3:
            cv.put(x, 34, pal.c("steel", 4))

    # 4 Foreground South Bollard Pilings (y=32..46, strictly inside ry=2 so ry=1 stays 100% open!)
    for bx in bollard_xs:
        _draw_timber_bollard(cv, pal, bx, y_top=32, y_bot=46, wet_base=True)
        # Turquoise water lap & white seafoam around piling base in lagoon
        cv.hline(bx - 2, bx + 9, 46, pal.c("teal", 3))
        cv.put(bx, 46, pal.c("white", 5))
        cv.put(bx + 5, 46, pal.c("white", 4))
        cv.hline(bx - 1, bx + 8, 47, pal.c("teal", 1))

    # Foreground South Catenary Hemp Guard-Ropes slung from piling to piling (y=35..41)
    _draw_catenary_rope(cv, pal, 0, 37, 8, 36, sag=1.2)
    _draw_catenary_rope(cv, pal, 15, 36, 32, 36, sag=3.2)
    _draw_catenary_rope(cv, pal, 39, 36, 56, 36, sag=3.2)
    _draw_catenary_rope(cv, pal, 63, 36, 80, 36, sag=3.2)
    _draw_catenary_rope(cv, pal, 87, 36, 95, 37, sag=1.2)

    # Hemp rope knots wrapped around south bollard collars
    for bx in bollard_xs:
        cv.hline(bx + 1, bx + 6, 36, pal.c("straw", 4))
        cv.hline(bx + 1, bx + 6, 37, pal.c("yellow", 3))

    return cv


# =============================================================================
# Validation, Metadata Catalog & Temporary-Directory Staging Pipeline
# =============================================================================


def validate_image(im: Image.Image, expected_wh: Tuple[int, int], allowed_rgb: set[RGB]) -> dict:
    if im.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {im.mode}")
    if im.size != expected_wh:
        raise ValueError(f"Expected size {expected_wh}, got {im.size}")

    pv = 0
    av = 0
    blk = 0
    opaque = 0
    uniq: set[RGB] = set()
    raw_bytes = im.tobytes()
    for idx in range(0, len(raw_bytes), 4):
        r = raw_bytes[idx]
        g = raw_bytes[idx + 1]
        b = raw_bytes[idx + 2]
        a = raw_bytes[idx + 3]
        if a not in (0, 255):
            av += 1
        if a == 255:
            opaque += 1
            rgb = (r, g, b)
            uniq.add(rgb)
            if rgb == (0, 0, 0):
                blk += 1
            if rgb not in allowed_rgb:
                pv += 1

    total = expected_wh[0] * expected_wh[1]
    return {
        "palette_violations": pv,
        "alpha_violations": av,
        "pure_black_pixels": blk,
        "unique_colors": len(uniq),
        "opaque_pixels": opaque,
        "coverage_pct": round(opaque * 100.0 / total, 1),
    }


SPRITE_SPECS: List[Tuple[str, Tuple[int, int], Callable[[PiratePalette], PixelCanvas], dict]] = [
    (
        "pi-f18-veh-crimson-sloop-corsair",
        (128, 80),
        build_crimson_sloop_corsair,
        {
            "id": "pi-f18-veh-crimson-sloop-corsair",
            "name": "진홍 범포 해적 브리건틴 쾌속 범선",
            "type": "vehicle",
            "w": 8,
            "h": 5,
            "tags": [
                "pirate-isles",
                "pirate",
                "vehicle",
                "ship",
                "sloop",
                "brigantine",
                "corsair",
                "cannon",
                "harbor",
            ],
            "description": "해풍에 바랜 티크 목재 3/4 포갑판과 광택 황동 조타륜, 좌현 포문 밖으로 돌출된 주철 현측 함포 4문, 말아 묶은 진홍·크림 줄무늬 가로 범포, 황금 인어 선수상과 해골 깃발을 갖춘 정박 해적 브리건틴 슬루프.",
        },
    ),
    (
        "pi-f18-veh-whaler-jolly-boat",
        (80, 48),
        build_whaler_jolly_boat,
        {
            "id": "pi-f18-veh-whaler-jolly-boat",
            "name": "보물상자 적재 클링커 해적 단정 보트",
            "type": "vehicle",
            "w": 5,
            "h": 3,
            "tags": [
                "pirate-isles",
                "pirate",
                "vehicle",
                "boat",
                "jolly-boat",
                "longboat",
                "skiff",
                "treasure-chest",
            ],
            "description": "겹판 클링커 목재 선체 내부에 황동 띠로 보강한 돔형 보물상자와 사려 감은 삼베 밧줄, 럼주 오크통, 뱃머리 황동 폭풍 랜턴, 현측 노걸이에 걸친 나무 노 한 쌍을 실은 해적 상륙 단정.",
        },
    ),
    (
        "pi-f18-str-reef-beacon-lighthouse",
        (64, 112),
        build_reef_beacon_lighthouse,
        {
            "id": "pi-f18-str-reef-beacon-lighthouse",
            "name": "산호 석회암 적백 줄무늬 암초 봉화 등대",
            "type": "structure",
            "w": 4,
            "h": 7,
            "tags": [
                "pirate-isles",
                "pirate",
                "structure",
                "lighthouse",
                "beacon",
                "reef",
                "coral-limestone",
                "harbor",
            ],
            "description": "파도가 부서지는 암초 석축 기단 위로 산호 석회암과 진홍 경고 줄무늬가 교차하는 원통형 탑신, 아치형 철징 선박목 출입문, 철제 난간 전망 회랑, 황금 봉화가 타오르는 청동·구리 등롱을 얹은 암초 등대.",
        },
    ),
    (
        "pi-f18-prop-kraken-shattered-wreck",
        (96, 64),
        build_kraken_shattered_wreck,
        {
            "id": "pi-f18-prop-kraken-shattered-wreck",
            "name": "크라켄 거대 촉수에 붙잡힌 난파 갤리온 선미",
            "type": "prop",
            "w": 6,
            "h": 4,
            "tags": [
                "pirate-isles",
                "pirate",
                "prop",
                "shipwreck",
                "galleon",
                "kraken",
                "tentacles",
                "reef",
            ],
            "description": "산호 암초 사이 소용돌이에서 솟구친 빨판 달린 자줏빛·진홍 크라켄 거대 촉수 두 줄기가 부러진 돛대와 금박 선미루 유리창이 부서진 난파 갤리온 선미 잔해를 휘감아 으스러뜨리는 해양 랜드마크 기물.",
        },
    ),
    (
        "pi-f18-str-rope-jetty-pier-h",
        (96, 48),
        build_rope_jetty_pier_h,
        {
            "id": "pi-f18-str-rope-jetty-pier-h",
            "name": "해풍 고재 선박목·삼베밧줄 항구 가로 잔교",
            "type": "structure",
            "w": 6,
            "h": 3,
            "block": [
                [0, 0], [1, 0], [2, 0], [3, 0], [4, 0], [5, 0],
                [0, 2], [1, 2], [2, 2], [3, 2], [4, 2], [5, 2],
            ],
            "tags": [
                "pirate-isles",
                "pirate",
                "structure",
                "bridge",
                "jetty",
                "pier",
                "horizontal",
                "harbor",
                "rope",
            ],
            "description": "상하단(ry=0, 2)에 철테 두른 해풍 고재 계선주 말뚝과 느슨하게 늘어진 굵은 삼베 난간 밧줄·황동 부두등을 배치하고, 중앙(ry=1)에 저대비 보행 가능 선박목 널빤지 상판을 깐 가로형 해적 항구 잔교.",
        },
    ),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate F74 pirate-isles ships, wrecks & lighthouse.")
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE_PATH)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--meta-out", type=Path, default=DEFAULT_META_PATH)
    parser.add_argument("--preview-dir", type=Path, default=None, help="Optional directory for 4x NEAREST previews")
    args = parser.parse_args()

    pal = PiratePalette(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.meta_out.parent.mkdir(parents=True, exist_ok=True)
    if args.preview_dir is not None:
        args.preview_dir.mkdir(parents=True, exist_ok=True)

    meta_entries: List[dict] = []

    with tempfile.TemporaryDirectory(prefix="ogv2_f74_pirate_") as tmp_str:
        tmp_dir = Path(tmp_str)
        tmp_1x = tmp_dir / "x1"
        tmp_4x = tmp_dir / "x4"
        tmp_1x.mkdir(parents=True, exist_ok=True)
        tmp_4x.mkdir(parents=True, exist_ok=True)

        for sid, expected_wh, builder_fn, meta_item in SPRITE_SPECS:
            cv = builder_fn(pal)
            im = cv.to_image()
            stats = validate_image(im, expected_wh, pal.allowed_rgb)
            if (
                stats["palette_violations"] != 0
                or stats["alpha_violations"] != 0
                or stats["pure_black_pixels"] != 0
            ):
                raise RuntimeError(f"Validation failed for {sid}: {stats}")

            p1 = tmp_1x / f"{sid}.png"
            im.save(p1, format="PNG")

            reloaded = Image.open(p1).convert("RGBA")
            re_stats = validate_image(reloaded, expected_wh, pal.allowed_rgb)
            assert re_stats["palette_violations"] == 0, f"{sid} reload pv != 0"
            assert re_stats["alpha_violations"] == 0, f"{sid} reload av != 0"
            assert re_stats["pure_black_pixels"] == 0, f"{sid} reload #000000 != 0"

            w4, h4 = expected_wh[0] * 4, expected_wh[1] * 4
            img_4x = reloaded.resize((w4, h4), resample=Image.Resampling.NEAREST)
            p4 = tmp_4x / f"{sid}_4x.png"
            img_4x.save(p4, format="PNG")

            dest_1x = args.out_dir / f"{sid}.png"
            shutil.copy2(p1, dest_1x)
            if args.preview_dir is not None:
                shutil.copy2(p4, args.preview_dir / f"{sid}_4x.png")

            sha = hashlib.sha256(dest_1x.read_bytes()).hexdigest()[:12]
            print(
                f"[OK] {sid}.png ({expected_wh[0]}x{expected_wh[1]}) "
                f"pv={re_stats['palette_violations']} av={re_stats['alpha_violations']} "
                f"blk={re_stats['pure_black_pixels']} cols={re_stats['unique_colors']} "
                f"cov={re_stats['coverage_pct']}% sha256={sha}"
            )
            meta_entries.append(meta_item)

    args.meta_out.write_text(
        json.dumps(meta_entries, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(meta_entries)} entries -> {args.meta_out}")


if __name__ == "__main__":
    main()
