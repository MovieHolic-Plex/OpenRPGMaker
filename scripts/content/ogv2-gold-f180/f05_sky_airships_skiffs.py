#!/usr/bin/env python3
"""Gold Standard 1-Pass Pixel Art Generator — F05 (`sky-island` Airships & Sky-Vehicles).

Target batch: `tiledata/sky-island/ogv2-f180` (6 sprites)
Palette lock: `harness/object-gen-v2/palettes/sky-island.json`
  - palette_violations == 0
  - alpha_violations == 0 (strictly binary alpha 0 or 255)
  - pure_black_pixels == 0 (zero #000000; material-colored [0] contours)
  - zero text/letters anywhere

Generated Sprites (1x native 16px-grid pixel art):
  1. `si-f18-veh-corvette-airship.png`  (8x5 = 128x80px, vehicle)
     Moored Sky-Corvette Airship — teak 3/4 deck with brass helm wheel, twin side
     aether-crystalusters & cream/blue outrigger sails, bronze bow ram.
  2. `si-f18-veh-cloud-skiff-h.png`     (5x3 = 80x48px, vehicle)
     Two-Seat Wind-Skiff Gondola (horizontal) — polished sky-cedar hull, glowing
     cyan levitation rune-core under keel, folded wing-fins.
  3. `si-f18-veh-cargo-barge.png`       (6x4 = 96x64px, vehicle)
     Heavy Floating Ore & Crystal Barge — iron-strapped deck loaded with netted
     crates & glowing cyan crystal geodes, twin stern propellers.
  4. `si-f18-veh-balloon-cruiser.png`   (5x6 = 80x96px, vehicle)
     Striped Celeste-and-Cream Hot-Aether Balloon Gondola — spherical pleated
     envelope, brass burner ring, wicker-and-mahogany basket.
  5. `si-f18-veh-glider-rack.png`       (4x3 = 64x48px, prop)
     Sky-Scout Wing-Glider Launch Rack — twin canvas/bronze delta gliders resting
     on tilted timber trestle.
  6. `si-f18-str-mooring-gangplank.png` (4x3 = 64x48px, structure)
     Retractable Brass-and-Cedar Airship Boarding Gangway Bridge with rope bollards
     & mooring cleats.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Sequence

from PIL import Image

Color = tuple[int, int, int, int]
RGB = tuple[int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "sky-island" / "ogv2-f180" / "pieces"


# =============================================================================
# Locked Palette Loader & Integer Pixel Canvas
# =============================================================================


class SkyPalette:
    """Strictly locked color lookup against `palettes/sky-island.json`."""

    def __init__(self, palette_path: Path = DEFAULT_PALETTE_PATH) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[Color]] = {}
        self.allowed_rgb: set[RGB] = set()
        for ramp_name, hex_list in raw["ramps"].items():
            parsed: list[Color] = []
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

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.ramps[ramp]
        if idx < 0 or idx >= len(arr):
            raise IndexError(f"Ramp {ramp!r} index {idx} out of range 0..{len(arr) - 1}")
        return arr[idx]


class PixelCanvas:
    """Integer-grid RGBA pixel canvas guaranteeing binary alpha (0 or 255)."""

    def __init__(self, width: int, height: int, pal: SkyPalette) -> None:
        if width <= 0 or height <= 0 or width % 16 != 0 or height % 16 != 0:
            raise ValueError(f"Invalid sprite dimensions {width}x{height}; must be multiples of 16")
        self.w = width
        self.h = height
        self.pal = pal
        self.px: list[list[Color]] = [[TRANSPARENT for _ in range(width)] for _ in range(height)]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def is_opaque(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.px[y][x][3] == 255

    def put(self, x: int, y: int, color: Color) -> None:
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

    def put_under(self, x: int, y: int, color: Color) -> None:
        if self.in_bounds(x, y) and not self.is_opaque(x, y):
            self.put(x, y, color)

    def hline(self, x0: int, x1: int, y: int, color: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, color)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, color: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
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

    def paint_pattern(self, x0: int, y0: int, rows: Sequence[str], cmap: Mapping[str, Color]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in (".", " "):
                    continue
                self.put(x0 + dx, y0 + dy, cmap[ch])

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        img.putdata(flat)
        return img

    def save(self, path: Path, x4_path: Path | None = None) -> None:
        img = self.to_image()
        path.parent.mkdir(parents=True, exist_ok=True)
        img.save(path, format="PNG")
        if x4_path is not None:
            x4_path.parent.mkdir(parents=True, exist_ok=True)
            img.resize((self.w * 4, self.h * 4), resample=Image.Resampling.NEAREST).save(
                x4_path, format="PNG"
            )


def draw_hover_shadow(
    cv: PixelCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    aether_rx: float = 0.0,
) -> None:
    """Sculpt a soft 3-step beneath-hull hover shadow with optional cyan aether reflection."""
    p = cv.pal
    sh_outer = p.c("asphalt", 2)
    sh_mid = p.c("asphalt", 1)
    sh_core = p.c("asphalt", 0)
    gl_outer = p.c("glass", 1)
    gl_core = p.c("teal", 1)

    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(cv.w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(cv.h - 1, int(math.ceil(cy + ry + 1)))

    for y in range(y0, y1 + 1):
        ny = (y - cy) / max(0.5, ry)
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(0.5, rx)
            d = math.sqrt(nx * nx + ny * ny)
            if d > 1.0:
                continue
            if aether_rx > 0.0 and abs(y - cy) <= max(1.2, ry * 0.48):
                ax = abs(x - cx) / aether_rx
                if ax < 0.45:
                    cv.put_under(x, y, gl_core)
                    continue
                if ax < 0.85:
                    cv.put_under(x, y, gl_outer)
                    continue
            if d > 0.82:
                cv.put_under(x, y, sh_outer)
            elif d > 0.54:
                cv.put_under(x, y, sh_mid)
            else:
                cv.put_under(x, y, sh_core)


# =============================================================================
# 1. `si-f18-veh-corvette-airship.png` (8x5 tiles = 128x80px, vehicle)
# =============================================================================


def _corvette_hull_halfwidth(x: int) -> float:
    if x < 8 or x > 116:
        return 0.0
    if x <= 20:
        return 7.5 + 4.5 * math.sin(((x - 8) / 12.0) * math.pi * 0.5)
    if x <= 74:
        return 12.0 + 0.8 * math.sin(((x - 20) / 54.0) * math.pi)
    return 12.0 * ((1.0 - (x - 74) / 42.0) ** 0.78)


def _draw_corvette_far_outrigger(cv: PixelCanvas) -> None:
    """Draw port/far outrigger booms, far aether thruster pod, and cream/blue wing-sail."""
    p = cv.pal
    ch0, ch2, ch4, ch6 = p.c("cha", 0), p.c("cha", 2), p.c("cha", 4), p.c("cha", 6)
    yl2, yl4, yl5 = p.c("yellow", 2), p.c("yellow", 4), p.c("yellow", 5)
    cr2, cr4, cr5, cr6 = p.c("cream", 2), p.c("cream", 4), p.c("cream", 5), p.c("cream", 6)
    bl1, bl3, bl5 = p.c("blue", 1), p.c("blue", 3), p.c("blue", 5)
    tl2, tl4, tl5 = p.c("teal", 2), p.c("teal", 4), p.c("teal", 5)
    gl4, gl6, wh6 = p.c("glass", 4), p.c("glass", 6), p.c("white", 6)
    st1, st3, st5 = p.c("steel", 1), p.c("steel", 3), p.c("steel", 5)

    for step in range(12):
        for base_x in (46, 70):
            sx, sy = base_x - (step // 2), 19 - step
            cv.put(sx - 1, sy, ch0)
            cv.put(sx, sy, yl4 if step % 3 == 0 else ch6)
            cv.put(sx + 1, sy, ch2)

    for x in range(34, 87):
        t = (x - 34) / 52.0
        y_top = int(round(4 + (t - 0.65) * 16)) if t > 0.65 else (int(round(4 + (0.35 - t) * 5)) if t < 0.35 else 4)
        y_bot = int(round(14 - max(0.0, (t - 0.72) * 18)))
        for y in range(y_top, y_bot + 1):
            is_batten = (x - 38) % 11 == 0
            if y == y_top:
                col = ch0 if x > 76 else yl4
            elif y == y_top + 1:
                col = yl5 if x <= 76 else ch4
            elif y == y_bot:
                col = bl1 if y_bot - y_top >= 3 else ch0
            elif y >= y_bot - 2:
                col = bl5 if y == y_bot - 2 else bl3
            elif is_batten:
                col = ch4 if y > y_top + 3 else ch6
            else:
                col = cr2 if x <= 36 else (cr6 if y <= y_top + 4 else (cr5 if y <= y_top + 7 else cr4))
            cv.put(x, y, col)

    for y in range(10, 18):
        for x in range(25, 41):
            if y in (10, 17) and x in (25, 40):
                continue
            if y in (10, 17) or x == 40:
                col = st1
            elif y == 11:
                col = yl5 if x in (29, 30, 36, 37) else st5
            elif y <= 14:
                col = yl4 if x in (29, 36) else st3
            else:
                col = yl2 if x in (29, 36) else st1
            cv.put(x, y, col)

    for y in range(11, 17):
        for x in range(18, 27):
            dist = abs(y - 13.5)
            if x >= 23:
                cv.put(x, y, wh6 if dist < 1.0 else (gl6 if dist < 2.0 else tl4))
            elif x >= 20 and dist <= 2.2:
                cv.put(x, y, tl5 if dist < 1.2 else tl2)
            elif dist <= 1.2:
                cv.put(x, y, gl4)


def _draw_corvette_hull_and_deck(cv: PixelCanvas) -> None:
    """Sculpt 3/4 teak main deck, raised quarterdeck, stern castle, side hull, and bronze bow ram."""
    p = cv.pal
    wd0, wd1, wd2 = p.c("wood", 0), p.c("wood", 1), p.c("wood", 2)
    ch0, ch1, ch2, ch3, ch4, ch5, ch6, ch7 = [p.c("cha", i) for i in range(8)]
    fw1, fw2, fw3, fw4, fw5 = [p.c("floorwood", i) for i in range(1, 6)]
    yl2, yl3, yl4, yl5 = p.c("yellow", 2), p.c("yellow", 3), p.c("yellow", 4), p.c("yellow", 5)
    or1, or2, or3, or4, or5 = [p.c("orange", i) for i in range(1, 6)]
    bl0, bl3, bl4 = p.c("blue", 0), p.c("blue", 3), p.c("blue", 4)
    cr5 = p.c("cream", 5)
    tl1, tl3, tl5 = p.c("teal", 1), p.c("teal", 3), p.c("teal", 5)
    gl4, gl5, gl6, wh6 = p.c("glass", 4), p.c("glass", 5), p.c("glass", 6), p.c("white", 6)
    st3, st5 = p.c("steel", 3), p.c("steel", 5)
    sw3, sw5 = p.c("straw", 3), p.c("straw", 5)

    for y in range(34, 56):
        x_left = 4 + max(0, (42 - y) // 2) + max(0, (y - 50))
        for x in range(x_left, 13):
            col = wd0 if (x == x_left or y in (34, 55)) else (yl4 if y in (39, 47) and x < 10 else (ch4 if x < 9 else ch2))
            cv.put(x, y, col)

    for x in range(8, 117):
        hw = _corvette_hull_halfwidth(x)
        if hw < 1.0:
            continue
        elev = 3 if x <= 38 else (2 if x >= 96 else 0)
        cy = 30 - elev
        y_top, y_gun = int(round(cy - hw)), int(round(cy + hw))
        hull_depth = int(round(15.0 - 0.06 * abs(x - 58)))
        if x > 98:
            hull_depth = max(7, int(round(14.0 * (1.0 - (x - 98) / 22.0))))
        elif x < 16:
            hull_depth = max(9, 11 + (x - 8) // 2)
        y_keel = y_gun + hull_depth

        for y in range(y_top, y_gun + 1):
            plank_row = (y - y_top) % 3
            butt_joint = ((x + (y // 3) * 11) % 17 == 0)
            sunlit = (y - y_top) < (y_gun - y_top) * 0.55
            if y == y_top:
                col = ch0
            elif y == y_top + 1:
                col = yl4 if (x <= 38 or x >= 98) and x % 4 == 0 else ch6
            elif y == y_top + 2:
                col = wd2
            elif y == y_gun - 1:
                col = yl5 if (x <= 38 or x >= 96 or x % 6 == 0) else ch7
            elif y == y_gun:
                col = ch1
            elif plank_row == 0:
                col = fw2
            elif butt_joint:
                col = fw1
            elif x <= 38:
                col = ch7 if (sunlit and plank_row == 1) else (fw5 if sunlit else fw4)
            else:
                col = fw5 if (sunlit and (x + y) % 5 != 0) else (fw4 if sunlit else fw3)
            cv.put(x, y, col)

        if x in (38, 39, 96):
            for y in range(y_top + 2, y_gun):
                cv.put(x, y, yl4 if (x in (38, 96) and y % 4 == 0) else ch2)

        for y in range(y_gun + 1, y_keel + 1):
            dy = y - (y_gun + 1)
            rib = (x % 12 == 0) and (18 <= x <= 102)
            if y == y_keel:
                col = tl3 if (30 <= x <= 94 and x % 3 != 0) else wd0
            elif y == y_keel - 1 and 30 <= x <= 94:
                col = gl6 if x % 8 == 0 else (tl5 if x % 2 == 0 else tl1)
            elif dy == 0:
                col = yl4 if x % 2 == 0 else yl3
            elif dy in (1, 2):
                col = yl3 if rib else (cr5 if dy == 1 and x % 8 not in (0, 1) else (bl4 if dy == 1 else bl3))
            elif dy == 3:
                col = bl0
            elif rib:
                col = ch4 if dy < hull_depth - 4 else ch2
            elif dy % 3 == 0:
                col = wd1 if dy > hull_depth - 5 else ch2
            elif dy < hull_depth * 0.55:
                col = ch5 if (x + dy) % 7 != 0 else ch4
            elif dy < hull_depth * 0.80:
                col = ch3
            else:
                col = wd2 if dy < hull_depth - 2 else wd1
            cv.put(x, y, col)

    for px in (48, 60, 72, 84):
        py = int(round(30 + _corvette_hull_halfwidth(px))) + 6
        cv.paint_pattern(px - 1, py - 1, [".yy.", "yGWy", "ygty", ".oo."], {"y": yl4, "o": or2, "G": gl6, "W": wh6, "g": gl4, "t": tl3})

    # Recessed brass-lattice Aether Core Skylight Hatch (`x=53..75, y=25..34`)
    for y in range(25, 35):
        for x in range(53, 76):
            if y in (25, 34) or x in (53, 75):
                col = ch1 if (y == 34 or x == 75) else yl4
            elif y in (26, 33) or x in (54, 74):
                col = yl5 if (x + y) % 2 == 0 else yl3
            elif (x - 54) % 4 == 0 or y == 29:
                col = yl4 if y <= 29 else yl2
            else:
                dist = abs(x - 64) + abs(y - 29.5) * 1.5
                col = wh6 if dist < 4.5 else (gl6 if dist < 8.0 else (tl5 if dist < 11.5 else gl4))
            cv.put(x, y, col)

    cv.paint_pattern(84, 26, [".yyyy.", "yYYYYy", ".yssy.", ".ySSy.", "yooooy", ".wwww."], {"y": yl3, "Y": yl5, "s": st3, "S": st5, "o": or2, "w": wd0})
    cv.paint_pattern(43, 31, [".ssss.", "sSSSSs", "sSwSss", "ssSSss", ".wwww."], {"s": sw3, "S": sw5, "w": wd1})

    # Ship's Brass Helm Wheel & Binnacle (`x=24..33, y=19..27`)
    helm = ["...y..y...", "..yYYYYy..", ".yYwWWwYy.", "..yYTGy...", ".yYYccYYy.", "..yYccYy..", "...wCCw...", "...wccw...", "..wwccww.."]
    cv.paint_pattern(24, 19, helm, {"y": yl2, "Y": yl5, "W": wh6, "T": tl5, "G": gl5, "c": ch3, "C": ch6, "w": wd0})

    for x in range(9, 24, 3):
        ry = int(round(27 - _corvette_hull_halfwidth(x))) - 2
        cv.vline(x, ry, ry + 2, yl4)
        cv.put(x, ry, yl5)
    for lx, ly in ((7, 17), (7, 34)):
        cv.paint_pattern(lx, ly, [".yy.", "yWWy", "yOOy", ".oo."], {"y": yl4, "W": wh6, "O": or5, "o": or2})

    # Sleek Bowsprit Spar & Fierce Hooked Bronze Trireme Bow Ram (`x=108..126, y=25..47`)
    for x in range(110, 126):
        sy = 28 - (x - 110) // 5
        cv.put(x, sy - 1, ch0)
        cv.put(x, sy, yl5 if x % 4 == 0 else ch6)
        cv.put(x, sy + 1, or3 if x > 118 else ch3)

    for y in range(32, 48):
        t = (y - 32) / 15.0
        # Sweeps out to a sharp hooked trireme spur at (x=125, y=38)
        spur_profile = math.sin(t * math.pi) ** 0.65
        x_start = 108 - int(round(3.5 * spur_profile))
        x_tip = 110 + int(round(15.0 * spur_profile)) + (2 if 36 <= y <= 39 else 0)
        for x in range(x_start, x_tip + 1):
            if x == x_tip or y in (32, 47):
                col = or1 if y >= 39 else ch1
            elif x >= x_tip - 2 and 36 <= y <= 40:
                col = wh6 if (x == x_tip - 1 and y == 37) else (yl5 if y <= 38 else or5)
            elif y in (35, 39, 43):
                col = yl5 if y <= 39 else or4
            elif y < 39:
                col = or5 if x > 114 else or4
            else:
                col = or3 if x > x_start + 3 else or2
            cv.put(x, y, col)
    cv.paint_pattern(112, 36, ["yWT", "ygg"], {"y": yl5, "W": wh6, "T": tl5, "g": gl5})


def _draw_corvette_near_thruster_and_sail(cv: PixelCanvas) -> None:
    """Draw foreground starboard outrigger wing-sail and twin aether-crystaluster pod."""
    p = cv.pal
    ch0, ch2, ch4, ch6 = p.c("cha", 0), p.c("cha", 2), p.c("cha", 4), p.c("cha", 6)
    yl2, yl3, yl4, yl5 = p.c("yellow", 2), p.c("yellow", 3), p.c("yellow", 4), p.c("yellow", 5)
    or2, or4 = p.c("orange", 2), p.c("orange", 4)
    cr2, cr3, cr5, cr6 = p.c("cream", 2), p.c("cream", 3), p.c("cream", 5), p.c("cream", 6)
    bl1, bl2, bl4, bl5 = p.c("blue", 1), p.c("blue", 2), p.c("blue", 4), p.c("blue", 5)
    tl1, tl3, tl4 = p.c("teal", 1), p.c("teal", 3), p.c("teal", 4)
    gl3, gl6, wh6 = p.c("glass", 3), p.c("glass", 6), p.c("white", 6)
    st0, st2, st4, st6 = p.c("steel", 0), p.c("steel", 2), p.c("steel", 4), p.c("steel", 6)

    for step in range(13):
        for bx in (44, 72):
            sx, sy = bx - (step // 3), 42 + step
            cv.put(sx - 1, sy, ch0)
            cv.put(sx, sy, yl5 if step % 3 == 0 else ch6)
            cv.put(sx + 1, sy, or4 if step % 3 == 0 else ch2)
            cv.put(sx + 2, sy, ch0)

    for x in range(42, 91):
        t = (x - 42) / 48.0
        y_top = 51 + int(round(3.0 * t))
        y_bot = (61 + (x - 42)) if x < 46 else (65 - int(round(9.0 * (t ** 1.6))))
        for y in range(y_top, y_bot + 1):
            is_batten = (x - 45) % 10 == 0
            if y == y_top:
                col = yl5 if x < 84 else ch0
            elif y == y_top + 1:
                col = yl3 if x % 4 == 0 else cr6
            elif y == y_bot:
                col = bl1 if y_bot - y_top >= 3 else ch0
            elif y >= y_bot - 3 and y_bot - y_top >= 5:
                col = bl5 if y == y_bot - 3 else (bl4 if y == y_bot - 2 else bl2)
            elif is_batten:
                col = ch6 if y <= y_top + 4 else ch4
            else:
                col = cr2 if x == 42 else (cr6 if y <= y_top + 4 else (cr5 if y <= y_top + 8 else cr3))
            cv.put(x, y, col)

    for y in range(46, 60):
        for x in range(25, 45):
            if y in (46, 59) and x in (25, 44):
                continue
            if y in (46, 59) or x == 44:
                col = st0
            elif x in (29, 30, 38, 39):
                col = yl5 if y <= 50 else (yl4 if y <= 54 else or2)
            elif y <= 49:
                col = st6 if (x + y) % 3 == 0 else st4
            elif y <= 54:
                col = st4 if x % 2 == 0 else st2
            else:
                col = st2 if y < 58 else st0
            cv.put(x, y, col)

    crystal_rows = [
        "......ttTTGG......",
        "....ttGGGGWWWWt...",
        "..ggTTGGWWWWWWGT..",
        ".gTTTTGWWWWWWWWGT.",
        "gttTTGGWWWWWWGGGTt",
        ".gTTTTGWWWWWWGGGT.",
        "..ggTTGGGGGGGGTT..",
        "....ttTTGGGGTTt...",
        "......tttttttt....",
    ]
    cv.paint_pattern(13, 48, crystal_rows, {"t": tl1, "T": tl4, "g": gl3, "G": gl6, "W": wh6})
    cv.paint_pattern(43, 50, ["yyYY..", "yYGGWt", "yYGGWt", "ooTT.."], {"y": yl3, "Y": yl5, "o": or2, "G": gl6, "W": wh6, "T": tl4, "t": tl3})


def build_si_f18_veh_corvette_airship(pal: SkyPalette) -> PixelCanvas:
    """Build `si-f18-veh-corvette-airship.png` (8x5 tiles = 128x80px)."""
    cv = PixelCanvas(128, 80, pal)
    draw_hover_shadow(cv, cx=63.0, cy=70.0, rx=51.0, ry=6.0, aether_rx=28.0)
    _draw_corvette_far_outrigger(cv)
    _draw_corvette_hull_and_deck(cv)
    _draw_corvette_near_thruster_and_sail(cv)
    return cv


# =============================================================================
# 2. `si-f18-veh-cloud-skiff-h.png` (5x3 tiles = 80x48px, vehicle)
# =============================================================================


def _skiff_halfwidth(x: int) -> float:
    """Return 3/4 gondola deck half-width for x in 7..74."""
    if x < 7 or x > 74:
        return 0.0
    if x <= 18:
        t = (x - 7) / 11.0
        return 2.5 + 5.5 * (t ** 0.75)
    if x <= 52:
        return 8.0 + 0.6 * math.sin(((x - 18) / 34.0) * math.pi)
    t = (x - 52) / 22.0
    return 8.0 * ((1.0 - t) ** 0.82)


def _draw_skiff_far_wing_and_tail(cv: PixelCanvas) -> None:
    """Draw folded port wing-fin and stern twin-vane brass stabilizer."""
    p = cv.pal
    ch0, ch3, ch5 = p.c("cha", 0), p.c("cha", 3), p.c("cha", 5)
    yl3, yl4, yl5 = p.c("yellow", 3), p.c("yellow", 4), p.c("yellow", 5)
    cr3, cr5, cr6 = p.c("cream", 3), p.c("cream", 5), p.c("cream", 6)
    bl2, bl4, bl5 = p.c("blue", 2), p.c("blue", 4), p.c("blue", 5)

    # Folded far/port wing-fin tucked sleekly along port gunwale (`x=14..52, y=5..12`)
    for x in range(14, 53):
        t = (x - 14) / 38.0
        y_top = 5 + int(round(4.0 * ((1.0 - t) if t < 0.3 else (t - 0.3) * 1.1)))
        y_bot = 12
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = yl5 if x >= 26 else ch0
            elif (x - 18) % 8 == 0:
                col = ch5 if y <= y_top + 2 else ch3
            elif y == y_top + 1:
                col = cr6
            elif y >= y_bot - 1:
                col = bl4 if x % 2 == 0 else bl2
            else:
                col = cr5 if x > 22 else cr3
            cv.put(x, y, col)

    # Graceful stern brass stabilizer tailfin (`x=3..13, y=8..19`)
    tail_rows = [
        "..yyyy....",
        ".yYYYYy...",
        "yYBBBBcy..",
        ".yYbbcccy.",
        "..yycccccy",
        "....wccccw",
    ]
    cv.paint_pattern(
        3,
        9,
        tail_rows,
        {
            "y": yl3,
            "Y": yl5,
            "B": bl5,
            "b": bl2,
            "c": ch5,
            "w": ch0,
        },
    )


def _draw_skiff_cedar_hull_and_cockpit(cv: PixelCanvas) -> None:
    """Sculpt polished sky-cedar 3/4 deck, two-seat cockpit, crystal windscreen, and side hull."""
    p = cv.pal
    wd0, wd1, wd2, wd3 = p.c("wood", 0), p.c("wood", 1), p.c("wood", 2), p.c("wood", 3)
    cd1, cd2, cd3, cd4, cd5, cd6 = [p.c("cedar", i) for i in range(1, 7)]
    ch1, ch2, ch3, ch4, ch5, ch6, ch7 = [p.c("cha", i) for i in range(1, 8)]
    yl2, yl3, yl4, yl5 = p.c("yellow", 2), p.c("yellow", 3), p.c("yellow", 4), p.c("yellow", 5)
    or3, or4 = p.c("orange", 3), p.c("orange", 4)
    bl1, bl2, bl3, bl4, bl5 = [p.c("blue", i) for i in range(1, 6)]
    gl2, gl4, gl5, gl6 = p.c("glass", 2), p.c("glass", 4), p.c("glass", 5), p.c("glass", 6)
    wh6 = p.c("white", 6)

    for x in range(7, 75):
        hw = _skiff_halfwidth(x)
        if hw < 0.8:
            continue
        cy = 18 - (1 if x >= 56 or x <= 15 else 0)
        y_top = int(round(cy - hw))
        y_gun = int(round(cy + hw))
        hull_h = int(round(9.5 - 0.05 * abs(x - 40)))
        if x > 60:
            hull_h = max(4, int(round(8.5 * (1.0 - (x - 60) / 16.0))))
        if x < 15:
            hull_h = max(5, 5 + (x - 7) // 2)
        y_keel = y_gun + hull_h

        in_cockpit = 19 <= x <= 51
        for y in range(y_top, y_gun + 1):
            if y == y_top:
                col = wd0
            elif y == y_top + 1:
                col = yl4 if x % 5 == 0 else cd6
            elif y == y_gun:
                col = wd1
            elif y == y_gun - 1:
                col = yl5 if x % 4 == 0 else ch7
            elif in_cockpit and (y_top + 2 <= y <= y_gun - 2):
                # Recessed dark timber cockpit floor planks
                if y == y_top + 2:
                    col = wd1
                else:
                    col = wd2 if (y % 2 == 0) else wd3
            else:
                # Satin polished sky-cedar foredeck & stern deck
                plank = (y - y_top) % 3
                if plank == 0:
                    col = cd3
                elif (y - y_top) < (y_gun - y_top) * 0.55:
                    col = cd6 if (x + y) % 4 != 0 else ch7
                else:
                    col = cd5 if x < 64 else cd4
            cv.put(x, y, col)

        # Smooth lapstrake sky-cedar & oiled mahogany side hull (`y_gun + 1 .. y_keel`)
        for y in range(y_gun + 1, y_keel + 1):
            dy = y - (y_gun + 1)
            if y == y_keel:
                col = wd0
            elif dy == 0:
                # Continuous burnished brass rub-rail
                col = yl5 if x % 3 != 0 else yl3
            elif dy == 1:
                col = ch6 if x < 62 else ch5
            elif dy <= 3:
                col = cd5 if dy == 2 else cd4
            elif dy <= 5:
                col = cd3 if (x + dy) % 5 != 0 else ch4
            else:
                col = ch2 if dy < hull_h - 1 else wd1
            cv.put(x, y, col)

    # Brass bow sprit cap & mooring ring (`x=71..77, y=15..22`)
    bow_cap = [
        "..yy..",
        ".yYYy.",
        "yYOOYy",
        ".yooy.",
        "..ww..",
    ]
    cv.paint_pattern(72, 15, bow_cap, {"y": yl3, "Y": yl5, "O": or4, "o": or3, "w": wd0})

    # Two Sculpted Celeste-Cushion Gondola Seats + Brass Pilot Tiller (`x=21..49, y=13..23`)
    for sx in (22, 38):
        # Backrest (`sx..sx+3`) + seat cushion (`sx+3..sx+8`)
        for y in range(13, 23):
            for x in range(sx, sx + 9):
                if y in (13, 22) or x == sx:
                    col = bl1 if x >= sx + 2 else wd0
                elif x <= sx + 2:
                    # Quilted backrest
                    col = bl5 if y <= 16 else (bl4 if y <= 19 else bl3)
                elif x == sx + 3:
                    col = bl2
                else:
                    # Sunlit 3/4 horizontal seat cushion
                    col = bl5 if (y <= 17 and (x + y) % 3 != 0) else (bl4 if y <= 20 else bl2)
                cv.put(x, y, col)

    # Brass pilot control column & twin levers in front of rear seat (`x=32..35, y=15..21`)
    cv.vline(33, 15, 21, yl4)
    cv.put(33, 14, yl5)
    cv.put(34, 15, or4)
    cv.put(32, 16, yl3)

    # Angled Crystal Windscreen with Brass Frame (`x=50..57, y=9..23`)
    for y in range(9, 24):
        wx = 51 + abs(y - 16) // 2
        cv.put(wx - 1, y, yl5 if y <= 16 else yl3)
        for dx in range(4):
            gx = wx + dx
            if y in (9, 23) or dx == 3:
                col = yl4 if y < 18 else yl2
            elif (gx + y) % 5 in (0, 1):
                col = wh6 if dx <= 1 else gl6
            else:
                col = gl5 if y < 16 else (gl4 if dx < 2 else gl2)
            cv.put(gx, y, col)


def _draw_skiff_folded_wing_and_rune_keel(cv: PixelCanvas) -> None:
    """Sculpt near folded wing-fin and glowing cyan levitation rune-core under keel."""
    p = cv.pal
    wd0 = p.c("wood", 0)
    ch1, ch3, ch5 = p.c("cha", 1), p.c("cha", 3), p.c("cha", 5)
    yl2, yl3, yl4, yl5 = p.c("yellow", 2), p.c("yellow", 3), p.c("yellow", 4), p.c("yellow", 5)
    or2, or4, or5 = p.c("orange", 2), p.c("orange", 4), p.c("orange", 5)
    cr3, cr4, cr5, cr6 = p.c("cream", 3), p.c("cream", 4), p.c("cream", 5), p.c("cream", 6)
    bl1, bl3, bl4, bl5 = p.c("blue", 1), p.c("blue", 3), p.c("blue", 4), p.c("blue", 5)
    tl1, tl3, tl4, tl5 = p.c("teal", 1), p.c("teal", 3), p.c("teal", 4), p.c("teal", 5)
    gl3, gl5, gl6 = p.c("glass", 3), p.c("glass", 5), p.c("glass", 6)
    wh6 = p.c("white", 6)

    # Folded Starboard Wing-Fin along hull flank (`x=14..54, y=26..34`), sweeping back to left
    # Bronze articulated pivot hinge at front (`x=49..54, y=26..30`)
    hinge = [
        ".yyyy.",
        "yYOOYy",
        "yYooyy",
        ".wwww.",
    ]
    cv.paint_pattern(49, 26, hinge, {"y": yl3, "Y": yl5, "O": or5, "o": or2, "w": wd0})

    for x in range(13, 50):
        t = (x - 13) / 36.0  # 0 at swept rear tip (x=13), 1 at front hinge (x=49)
        y_top = 27 - int(round(1.0 * (1.0 - t)))
        y_bot = 33 - int(round(2.5 * ((1.0 - t) ** 1.4)))
        if x < 18:
            y_top = 27 + (18 - x) // 2
        if y_top > y_bot:
            continue
        for y in range(y_top, y_bot + 1):
            rib = (x - 16) % 7 == 0
            if y == y_top:
                col = yl5 if x > 20 else or4
            elif y == y_bot:
                col = bl1 if x > 18 else ch1
            elif y == y_bot - 1:
                col = bl5 if x % 3 != 0 else bl3
            elif rib:
                col = ch5 if y == y_top + 1 else ch3
            else:
                col = cr6 if y == y_top + 1 else (cr5 if t > 0.35 else cr4)
                if x <= 16:
                    col = cr3
            cv.put(x, y, col)

    # Glowing Cyan Levitation Rune-Core Cradle Under Keel (`x=23..57, y=33..40`)
    for x in range(23, 58):
        dx = abs(x - 40)
        if dx > 17:
            continue
        y_top = 34 if dx < 12 else 33
        y_bot = 39 if dx < 8 else (38 if dx < 14 else 36)
        for y in range(y_top, y_bot + 1):
            if y == y_top and dx >= 10:
                col = yl3
            elif dx in (16, 17) or (y == y_bot and dx >= 13):
                col = or2 if y == y_bot else yl4
            elif dx in (11, 12) and y <= 36:
                # Brass rune-clamp brackets
                col = yl5 if y == 34 else or4
            else:
                # Luminous cyan levitation core + flanking rune nodes (`x=29, 40, 51`)
                node_d = min(abs(x - 29), abs(x - 40) * 0.75, abs(x - 51)) + abs(y - 36.2) * 1.4
                if node_d < 1.9:
                    col = wh6
                elif node_d < 3.4:
                    col = gl6 if y <= 36 else tl5
                elif node_d < 5.2:
                    col = tl4 if (x + y) % 2 == 0 else gl5
                else:
                    col = tl3 if y < y_bot else tl1
            cv.put(x, y, col)

    # Subtle levitation rune sparks suspended in air gap (`y=40..41`)
    for rx, ry, rcol in ((32, 40, gl5), (37, 41, tl5), (40, 40, wh6), (43, 41, tl5), (48, 40, gl3)):
        cv.put(rx, ry, rcol)


def build_si_f18_veh_cloud_skiff_h(pal: SkyPalette) -> PixelCanvas:
    """Build `si-f18-veh-cloud-skiff-h.png` (5x3 tiles = 80x48px)."""
    cv = PixelCanvas(80, 48, pal)
    # 1. Soft beneath-hull shadow + cyan levitation core reflection (`y=39..46`)
    draw_hover_shadow(cv, cx=41.0, cy=43.0, rx=29.0, ry=3.6, aether_rx=18.0)
    # 2. Far folded wing-fin & stern stabilizer vane
    _draw_skiff_far_wing_and_tail(cv)
    # 3. Polished sky-cedar 3/4 hull, tandem 2-seat cockpit & crystal windscreen
    _draw_skiff_cedar_hull_and_cockpit(cv)
    # 4. Near folded wing-fin & glowing cyan levitation rune-core under keel
    _draw_skiff_folded_wing_and_rune_keel(cv)
    return cv


# =============================================================================
# 3. `si-f18-veh-cargo-barge.png` (6x4 tiles = 96x64px, vehicle)
# =============================================================================


def _draw_barge_iron_hull_and_deck(cv: PixelCanvas) -> None:
    """Sculpt heavy bluff-bowed 3/4 barge deck, riveted iron straps, and side hull."""
    p = cv.pal
    ku0, ku1, ku2, ku3 = p.c("kuro", 0), p.c("kuro", 1), p.c("kuro", 2), p.c("kuro", 3)
    st1, st2, st3, st4, st5, st6 = [p.c("steel", i) for i in range(1, 7)]
    wd0, wd1, wd2, wd3 = p.c("wood", 0), p.c("wood", 1), p.c("wood", 2), p.c("wood", 3)
    fw2, fw3, fw4, fw5 = p.c("floorwood", 2), p.c("floorwood", 3), p.c("floorwood", 4), p.c("floorwood", 5)
    ch2, ch3, ch4 = p.c("cha", 2), p.c("cha", 3), p.c("cha", 4)
    yl3, yl4, yl5 = p.c("yellow", 3), p.c("yellow", 4), p.c("yellow", 5)
    tl2, tl4, tl5 = p.c("teal", 2), p.c("teal", 4), p.c("teal", 5)
    gl5, gl6 = p.c("glass", 5), p.c("glass", 6)
    sw2, sw3, sw4 = p.c("straw", 2), p.c("straw", 3), p.c("straw", 4)

    for x in range(14, 91):
        # Bluff industrial barge taper at stern (`x=14..20`) and blunt armored bow (`x=78..90`)
        if x < 20:
            chamfer = (20 - x) * 1.1
        elif x > 78:
            chamfer = (x - 78) * 0.85
        else:
            chamfer = 0.0
        y_top = int(round(15 + chamfer * 0.85))
        y_gun = int(round(38 - chamfer * 0.75))
        hull_h = 13 if 20 <= x <= 80 else max(8, 13 - int(chamfer * 0.45))
        y_keel = y_gun + hull_h

        iron_strap_x = x in (16, 17, 32, 33, 49, 50, 66, 67, 82, 83, 89, 90)

        # 1) 3/4 Iron-Strapped Timber Cargo Deck (`y_top .. y_gun`)
        for y in range(y_top, y_gun + 1):
            if y == y_top:
                col = ku0
            elif y == y_top + 1:
                col = st5 if (iron_strap_x or x % 6 == 0) else st4
            elif y == y_top + 2:
                col = ku2
            elif y == y_gun - 1:
                col = st6 if iron_strap_x else st4
            elif y == y_gun:
                col = ku1
            elif iron_strap_x:
                # Heavy riveted iron cross-straps across barge deck
                col = st5 if (y % 4 == 0) else (st3 if y < 28 else st2)
            else:
                plank = (y - y_top) % 3
                if plank == 0:
                    col = fw2
                elif y < 27:
                    col = fw5 if (x + y) % 5 != 0 else fw4
                else:
                    col = fw4 if (x + y) % 4 != 0 else fw3
            cv.put(x, y, col)

        # 2) Heavy Iron-Ribbed Side Hull (`y_gun + 1 .. y_keel`)
        for y in range(y_gun + 1, y_keel + 1):
            dy = y - (y_gun + 1)
            if y == y_keel:
                col = ku0
            elif dy == 0:
                # Riveted steel coaming bumper bar
                col = st6 if x % 4 == 0 else st4
            elif dy == 1:
                col = st2
            elif y == y_keel - 1:
                col = st1 if iron_strap_x else wd0
            elif iron_strap_x:
                # Vertical iron hull rib strapping
                col = st5 if dy % 3 == 1 else (st3 if dy < 8 else st2)
            else:
                strake = dy % 3
                if strake == 0:
                    col = wd1
                elif dy <= 5:
                    col = ch4 if (x + dy) % 6 != 0 else ch3
                elif dy <= 9:
                    col = ch2 if (x + dy) % 3 != 0 else wd2
                else:
                    col = wd1
            cv.put(x, y, col)

    # 3 Glowing Cyan Buoyancy-Stone Vents along lower hull (`x=24..28, 41..45, 58..62`)
    for vx in (25, 41, 58):
        vy = 45
        vent = [
            "ksssk",
            "sTGWs",
            "sttts",
            "kkkkk",
        ]
        cv.paint_pattern(vx, vy, vent, {"k": ku0, "s": st4, "T": tl5, "G": gl6, "W": p.c("white", 6), "t": tl2})

    # Rope dock fenders hanging over starboard gunwale (`x=36..38, 72..74`)
    for fx in (36, 72):
        fender = [
            ".y.",
            "sSs",
            "sSs",
            "sss",
            ".w.",
        ]
        cv.paint_pattern(fx, 38, fender, {"y": yl4, "s": sw2, "S": sw4, "w": wd0})

    # Heavy twin iron towing bollards on blunt bow (`x=83..88, y=21..31`)
    for by in (21, 28):
        bollard = [
            "kSSk",
            "sSSs",
            "kkkk",
        ]
        cv.paint_pattern(84, by, bollard, {"k": ku0, "S": st6, "s": st3})
    cv.put(86, 25, yl5)
    cv.put(86, 26, yl3)


def _draw_barge_cargo_crates_and_geodes(cv: PixelCanvas) -> None:
    """Sculpt netted 3/4 timber cargo crates and glowing cyan crystal geodes on deck."""
    p = cv.pal
    wd0, wd1, wd2 = p.c("wood", 0), p.c("wood", 1), p.c("wood", 2)
    ch2, ch3, ch4, ch5, ch6, ch7 = [p.c("cha", i) for i in range(2, 8)]
    cd3, cd4, cd5, cd6 = p.c("cedar", 3), p.c("cedar", 4), p.c("cedar", 5), p.c("cedar", 6)
    sw1, sw3, sw4, sw5 = p.c("straw", 1), p.c("straw", 3), p.c("straw", 4), p.c("straw", 5)
    st0, st2, st3, st5 = p.c("steel", 0), p.c("steel", 2), p.c("steel", 3), p.c("steel", 5)
    sn0, sn1, sn2, sn3 = p.c("stone", 0), p.c("stone", 1), p.c("stone", 2), p.c("stone", 3)
    tl1, tl2, tl3, tl4, tl5 = [p.c("teal", i) for i in range(1, 6)]
    gl3, gl4, gl5, gl6 = p.c("glass", 3), p.c("glass", 4), p.c("glass", 5), p.c("glass", 6)
    fl5, fl6 = p.c("foliage", 5), p.c("foliage", 6)
    wh5, wh6 = p.c("white", 5), p.c("white", 6)
    or3, or4, or5 = p.c("orange", 3), p.c("orange", 4), p.c("orange", 5)
    yl4, yl5 = p.c("yellow", 4), p.c("yellow", 5)

    def draw_crate_34(x0: int, y0: int, w: int, h: int, warm: bool = True) -> None:
        x1, y1 = x0 + w - 1, y0 + h - 1
        top_h = max(4, int(round(h * 0.38)))
        side_x = x1 - 3
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y in (y0, y1) or y == y0 + top_h or x == side_x:
                    col = wd0 if (y == y1 or x == x1) else wd1
                    if x in (x0, x1) and y in (y0, y0 + top_h, y1):
                        col = st3  # iron crate corner brackets
                elif y < y0 + top_h:
                    col = (ch7 if warm else cd6) if (y - y0) % 2 == 1 else (ch6 if warm else cd5)
                elif x > side_x:
                    col = ch3 if warm else cd3
                else:
                    # Front crate face with diagonal cross-brace
                    fx = x - (x0 + 1)
                    fy = y - (y0 + top_h + 1)
                    fw_i = max(1, side_x - x0 - 1)
                    fh_i = max(1, y1 - (y0 + top_h) - 1)
                    diag = abs(fx * fh_i - fy * fw_i) <= max(fw_i, fh_i)
                    if diag:
                        col = ch6 if warm else cd5
                    else:
                        col = (ch5 if fy % 2 == 0 else ch4) if warm else (cd4 if fy % 2 == 0 else cd3)
                cv.put(x, y, col)

    # 1) Three stacked 3/4 wooden crates on left-mid deck (`x=21..51, y=7..33`)
    draw_crate_34(22, 13, 15, 13, warm=True)   # rear-left crate
    draw_crate_34(36, 14, 15, 14, warm=False)  # rear-right crate
    draw_crate_34(26, 20, 15, 13, warm=True)   # front-lower crate
    draw_crate_34(28, 7, 13, 11, warm=False)   # top stacked crate

    # Criss-cross Hemp Cargo Netting draped tightly over the crate stack (`x=21..51, y=7..34`)
    for y in range(7, 34):
        for x in range(21, 52):
            if not cv.is_opaque(x, y):
                continue
            if 22 <= x <= 50 and 8 <= y <= 32 and ((x + y) % 6 == 0 or (x - y) % 6 == 0):
                # Only paint net over crate pixels (keep top sunlit highlights crisp)
                cv.put(x, y, sw5 if y < 18 else (sw4 if y < 27 else sw3))
    # Iron deck tie-down rings anchoring net corners
    for nx, ny in ((21, 27), (25, 33), (41, 33), (51, 28)):
        cv.put(nx, ny, st5)
        cv.put(nx, ny - 1, sw3)
        cv.put(nx, ny + 1, sw1)

    # 2) Iron-Rimmed Ore Hopper & Glowing Cyan Crystal Geodes (`x=52..81, y=6..34`)
    # Low riveted iron ore tray (`x=52..81, y=21..34`)
    for y in range(21, 35):
        for x in range(52, 82):
            if y in (21, 34) or x in (52, 81):
                col = st0
            elif y >= 31:
                col = st5 if (x % 5 == 0 and y == 32) else (st3 if y == 31 else st2)
            else:
                # Crushed sky-stone matrix & golden-bronze ore nuggets inside hopper
                h = (x * 7 + y * 13) % 11
                if h == 0:
                    col = or5
                elif h == 1:
                    col = yl4
                elif h in (2, 3):
                    col = or3
                elif h in (4, 5, 6):
                    col = sn2
                else:
                    col = sn1 if y > 26 else sn3
            cv.put(x, y, col)

    # Cracked dark geode rock shell around crystal cluster (`x=54..79, y=18..29`)
    for y in range(18, 30):
        for x in range(54, 80):
            dx = (x - 66.5) / 12.5
            dy = (y - 24.5) / 6.0
            if dx * dx + dy * dy <= 1.0:
                col = sn0 if dy > 0.55 else (sn2 if (x + y) % 3 == 0 else sn1)
                cv.put(x, y, col)

    # Multi-spired Glowing Cyan Crystal Geodes erupting at 3/4 angles (`x=56..78, y=5..28`)
    # Each tuple: (base_x, base_y, tip_x, tip_y, half_w)
    spires = [
        (60, 24, 57, 11, 2.4),  # left-tilted spire
        (73, 25, 77, 12, 2.4),  # right-tilted spire
        (64, 23, 63, 6, 3.0),   # tall primary monarch crystal spire!
        (69, 25, 71, 8, 2.7),   # tall twin spire
        (58, 27, 55, 19, 2.0),  # front-left shard
        (66, 27, 66, 15, 2.5),  # bright center-front shard
        (74, 27, 78, 19, 2.0),  # front-right shard
    ]
    for bx, by, tx, ty, hw in spires:
        steps = max(abs(tx - bx), abs(ty - by), 1)
        for s in range(steps + 1):
            u = s / steps
            cx = bx + (tx - bx) * u
            cy = by + (ty - by) * u
            cur_hw = hw * (1.0 - 0.72 * (u ** 1.35))
            ix0 = int(math.floor(cx - cur_hw))
            ix1 = int(math.ceil(cx + cur_hw))
            iy = int(round(cy))
            for px in range(ix0, ix1 + 1):
                rel = (px - cx) / max(0.6, cur_hw)
                if abs(rel) > 0.88:
                    col = tl1 if rel > 0 else gl3
                elif u > 0.78:
                    col = wh6
                elif rel < -0.15:
                    # Sunlit left crystal facet
                    col = wh6 if u > 0.42 else (gl6 if u > 0.18 else fl6)
                elif rel < 0.35:
                    # Luminous aqua center facet
                    col = wh5 if u > 0.6 else (fl5 if (px + iy) % 3 == 0 else tl5)
                else:
                    # Deeper refracted right crystal facet
                    col = gl4 if u > 0.45 else (tl4 if u > 0.2 else tl2)
                cv.put(px, iy, col)
    # Crisp brass lantern on bow post (`x=79..82, y=13..18`)
    cv.paint_pattern(79, 13, [".yy.", "yWWy", "yOOy", ".ww."], {"y": yl5, "W": wh6, "O": or5, "w": wd0})


def _draw_barge_twin_stern_propellers(cv: PixelCanvas) -> None:
    """Sculpt twin stern propeller nacelles and 4-blade bronze airscrews (`x=2..21, y=15..50`)."""
    p = cv.pal
    ku0, ku1 = p.c("kuro", 0), p.c("kuro", 1)
    st1, st2, st4, st5, st6 = p.c("steel", 1), p.c("steel", 2), p.c("steel", 4), p.c("steel", 5), p.c("steel", 6)
    yl2, yl3, yl4, yl5 = p.c("yellow", 2), p.c("yellow", 3), p.c("yellow", 4), p.c("yellow", 5)
    or2, or3, or4, or5 = p.c("orange", 2), p.c("orange", 3), p.c("orange", 4), p.c("orange", 5)

    def draw_prop_unit(nx: int, ny: int) -> None:
        # Steel/brass cylindrical motor nacelle (`nx+4..nx+13, ny+3..ny+10`)
        for y in range(ny + 3, ny + 11):
            for x in range(nx + 4, nx + 14):
                if y in (ny + 3, ny + 10) or x == nx + 13:
                    col = ku0
                elif x in (nx + 7, nx + 11):
                    col = yl5 if y <= ny + 6 else yl3
                elif y <= ny + 5:
                    col = st6 if x % 2 == 0 else st5
                elif y <= ny + 8:
                    col = st4
                else:
                    col = st2
                cv.put(x, y, col)

        # 4-Blade Bronze Airscrew Propeller at stern (`nx..nx+6, ny..ny+13`)
        prop_rows = [
            "..oo...",
            ".oYYo..",
            ".oYYo..",
            "..oo...",
            "ooYYYYo",
            "YOOOOYy",
            "yoYYYYo",
            "..oo...",
            ".oOOo..",
            ".oOOo..",
            "..kk...",
        ]
        cv.paint_pattern(
            nx,
            ny + 1,
            prop_rows,
            {
                "k": ku0,
                "o": or2,
                "O": or4,
                "y": yl3,
                "Y": yl5,
            },
        )
        # Gleaming spinner cone hub
        cv.put(nx + 2, ny + 6, p.c("white", 6))
        cv.put(nx + 3, ny + 6, or5)

    # Far/port stern propeller (`x=5..19, y=15..29`) & near/starboard stern propeller (`x=2..17, y=31..46`)
    draw_prop_unit(5, 15)
    draw_prop_unit(2, 31)

    # Stern iron mounting gantry bar connecting both nacelles (`x=14..18, y=22..38`)
    for y in range(22, 39):
        cv.put(15, y, st5 if y % 3 != 0 else yl4)
        cv.put(16, y, st1 if y % 2 == 0 else ku1)


def build_si_f18_veh_cargo_barge(pal: SkyPalette) -> PixelCanvas:
    """Build `si-f18-veh-cargo-barge.png` (6x4 tiles = 96x64px)."""
    cv = PixelCanvas(96, 64, pal)
    # 1. Broad beneath-hull hover shadow + faint cyan buoyancy glow (`y=51..61`)
    draw_hover_shadow(cv, cx=51.0, cy=56.0, rx=40.0, ry=5.0, aether_rx=22.0)
    # 2. Bluff-bowed iron-strapped 3/4 barge deck & heavy ribbed side hull
    _draw_barge_iron_hull_and_deck(cv)
    # 3. Loaded deck cargo: netted 3/4 crates + glowing cyan crystal geodes
    _draw_barge_cargo_crates_and_geodes(cv)
    # 4. Twin stern brass/steel airscrew propellers
    _draw_barge_twin_stern_propellers(cv)
    return cv


# =============================================================================
# 4. `si-f18-veh-balloon-cruiser.png` (5x6 tiles = 80x96px, vehicle)
# =============================================================================


def _draw_balloon_pleated_envelope(cv: PixelCanvas) -> None:
    """Sculpt 3/4 spherical pleated celeste-and-cream balloon envelope (`x=6..74, y=2..57`)."""
    p = cv.pal
    nv0, nv1, nv2, nv4 = p.c("navy", 0), p.c("navy", 1), p.c("navy", 2), p.c("navy", 4)
    bl0, bl1, bl2, bl3, bl4, bl5 = [p.c("blue", i) for i in range(6)]
    cr1, cr2, cr3, cr4, cr5, cr6 = [p.c("cream", i) for i in range(1, 7)]
    wh5, wh6 = p.c("white", 5), p.c("white", 6)
    gl5, gl6 = p.c("glass", 5), p.c("glass", 6)
    yl1, yl2, yl3, yl4, yl5 = [p.c("yellow", i) for i in range(1, 6)]
    or2, or3, or4, or5 = p.c("orange", 2), p.c("orange", 3), p.c("orange", 4), p.c("orange", 5)
    sw2, sw4 = p.c("straw", 2), p.c("straw", 4)
    ch0, ch2 = p.c("cha", 0), p.c("cha", 2)

    cx = 40.0
    crown_x, crown_y = 40.0, 11.5  # Tilted forward-up so 3/4 top dome plane is clearly visible!

    for y in range(3, 57):
        # Upper hemisphere (`y=3..29`) is full spherical dome; lower (`y=30..56`) tapers into teardrop throat
        if y <= 29:
            ny = (y - 29.0) / 26.0  # -1.0 .. 0.0
            base_hw = 33.0 * math.sqrt(max(0.0, 1.0 - ny * ny))
        else:
            t = (y - 29.0) / 27.0  # 0.0 .. 1.0
            base_hw = 11.0 + 22.0 * ((1.0 - t) ** 0.78) * math.cos(t * 0.52)

        # 3D longitude & latitude relative to tilted crown pole `(40, 11.5)`
        for x in range(5, 76):
            dx = x - cx
            if abs(dx) > base_hw + 1.2:
                continue

            # Compute meridian gore index (11 visible vertical pleats across front + top)
            u = dx / max(1.0, base_hw)  # -1 .. 1
            u_clamped = max(-1.0, min(1.0, u))
            lon = math.asin(u_clamped)  # -pi/2 .. pi/2
            gore_f = (lon + math.pi * 0.5) / math.pi * 9.0  # 0.0 .. 9.0 (9 front gores!)
            gore_idx = int(math.floor(gore_f))
            gore_pos = gore_f - gore_idx  # 0..1 across single pleated gore
            pleat_bulge = math.sin(gore_pos * math.pi)  # 0 at seam crease, 1 at gore belly

            # Scalloped outer silhouette from inflated pleats!
            eff_hw = base_hw - 0.85 * (1.0 - pleat_bulge)
            if abs(dx) > eff_hw:
                continue

            is_seam = gore_pos < 0.11 or gore_pos > 0.89
            is_blue_gore = (gore_idx % 2 == 0)

            # 3D surface normal lighting (top-left sunlit crown `(-0.42, -0.58, 0.70)`)
            nz = math.sqrt(max(0.05, 1.0 - u_clamped * u_clamped))
            ny_3d = (y - 27.0) / 29.0
            light = (-0.42 * u_clamped) + (-0.58 * ny_3d) + (0.68 * nz) + 0.14 * pleat_bulge

            # Outer contour pixel
            on_border = (abs(dx) >= eff_hw - 0.95) or (y == 3) or (y == 4 and abs(dx) > eff_hw - 2.2)

            # Equatorial Brass & Royal-Navy Girdle Band (`y=26..31`, curved 3/4 downward!)
            x_norm = dx / 33.0
            eq_y = 26.2 + 3.1 * math.sqrt(max(0.0, 1.0 - x_norm * x_norm))
            in_girdle = abs(y - eq_y) <= 2.1

            # Crown Rosette Cap (`r <= 6.2` around `(40, 11.5)`)
            crown_r = math.hypot(dx * 0.85, (y - crown_y) * 1.35)

            if on_border:
                if in_girdle:
                    col = ch0
                elif is_blue_gore:
                    col = nv0 if dx > 0 or y > 32 else bl1
                else:
                    col = cr1 if (dx > 0 or y > 34) else cr2
            elif crown_r <= 6.2:
                # Brass crown pressure-valve rosette on top 3/4 dome plane!
                if crown_r <= 2.0:
                    col = wh6 if dx <= 0 else gl6
                elif crown_r <= 3.8:
                    col = yl5 if (dx + y <= 11) else or4
                elif crown_r <= 5.2:
                    col = or3 if (x + y) % 2 == 0 else yl3
                else:
                    col = ch2
            elif in_girdle:
                # Ornate brass-and-navy equatorial band with diamond rivets
                if abs(y - eq_y) > 1.35:
                    col = yl5 if (y < eq_y and dx < 12) else (yl4 if dx < 18 else or3)
                elif gore_pos > 0.38 and gore_pos < 0.62 and abs(y - eq_y) < 0.85:
                    col = wh6 if (gore_idx % 2 == 0 and dx < 14) else yl5
                else:
                    col = nv4 if light > 0.45 else (nv2 if light > 0.1 else nv1)
            elif 2.1 < (y - eq_y) <= 3.6 and pleat_bulge > 0.42:
                # Continuous symmetrical scalloped gold valance fringe below girdle!
                col = yl5 if dx < 8 else (yl4 if dx < 20 else or4)
            elif is_seam:
                # Crisp continuous indented pleat crease + braided load cord
                if y > 33:
                    col = sw4 if dx < 6 else sw2
                elif is_blue_gore:
                    col = bl1 if light > 0.2 else bl0
                else:
                    col = cr3 if light > 0.35 else cr2
            elif is_blue_gore:
                # Celeste Sky-Blue pleated gore
                if light > 0.68:
                    col = gl6 if pleat_bulge > 0.72 else bl5
                elif light > 0.44:
                    col = bl5
                elif light > 0.18:
                    col = bl4
                elif light > -0.06:
                    col = bl3
                elif light > -0.28:
                    col = bl2
                else:
                    col = bl1
            else:
                # Cloud-Cream pleated gore
                if light > 0.66:
                    col = wh6 if pleat_bulge > 0.65 else wh5
                elif light > 0.40:
                    col = cr6
                elif light > 0.15:
                    col = cr5
                elif light > -0.08:
                    col = cr4
                elif light > -0.30:
                    col = cr3
                else:
                    col = cr2

            cv.put(x, y, col)


def _draw_balloon_burner_and_rigging(cv: PixelCanvas) -> None:
    """Sculpt brass throat collar, diagonal rigging cables, and hot-aether burner ring (`y=54..70`)."""
    p = cv.pal
    ch0, ch2 = p.c("cha", 0), p.c("cha", 2)
    yl2, yl3, yl4, yl5 = p.c("yellow", 2), p.c("yellow", 3), p.c("yellow", 4), p.c("yellow", 5)
    or2, or3, or4, or5 = p.c("orange", 2), p.c("orange", 3), p.c("orange", 4), p.c("orange", 5)
    sw2, sw4 = p.c("straw", 2), p.c("straw", 4)
    tl3, tl4, tl5 = p.c("teal", 3), p.c("teal", 4), p.c("teal", 5)
    gl5, gl6 = p.c("glass", 5), p.c("glass", 6)
    wh6 = p.c("white", 6)

    # Outer rigging cords from lower balloon skirt (`y=46..56`) to throat ring & basket corners
    cv.line(21, 47, 25, 68, sw2)
    cv.line(22, 48, 26, 68, sw4)
    cv.line(59, 47, 55, 68, sw2)
    cv.line(58, 48, 54, 68, sw4)

    # Heavy Polished Brass Throat Collar (`x=27..53, y=55..58`)
    for y in range(55, 59):
        for x in range(27, 54):
            if y in (55, 58) and x in (27, 53):
                continue
            if x in (27, 53) or y == 58:
                col = ch0
            elif y == 55:
                col = yl5 if x < 45 else yl4
            elif y == 56:
                col = wh6 if x in (34, 35) else (yl5 if x % 3 != 0 else or4)
            else:
                col = or3 if x < 44 else or2
            cv.put(x, y, col)

    # Four Brass Burner Struts (`y=59..68`) framing central hot-aether plasma flame
    for top_x, bot_x, bright in ((29, 24, True), (34, 31, True), (46, 49, False), (51, 56, False)):
        for s in range(10):
            sx = int(round(top_x + (bot_x - top_x) * (s / 9.0)))
            sy = 59 + s
            cv.put(sx, sy, yl5 if bright else yl3)
            cv.put(sx + (1 if bot_x < 40 else -1), sy, ch2)

    # Brass Burner Gimbal Ring (`x=33..47, y=63..66`) + Radiant Cyan-Gold Hot-Aether Flame (`y=58..64`)
    flame_rows = [
        "....tWWt....",
        "...tGWWGt...",
        "..tGGWWGGt..",
        "..TGGWWGGT..",
        ".yYYOOOOYYy.",
        "yYYYYooYYYYy",
        ".oooooooooo.",
    ]
    cv.paint_pattern(
        34,
        59,
        flame_rows,
        {
            "t": tl3,
            "T": tl5,
            "G": gl6,
            "W": wh6,
            "y": yl3,
            "Y": yl5,
            "O": or5,
            "o": or2,
        },
    )
    # Extra top flame tongue licking into envelope throat (`x=39..41, y=57..58`)
    cv.put(40, 57, wh6)
    cv.put(39, 58, gl5)
    cv.put(40, 58, wh6)
    cv.put(41, 58, tl4)


def _draw_balloon_wicker_basket(cv: PixelCanvas) -> None:
    """Sculpt 3/4 mahogany-rimmed woven wicker gondola basket & mooring sandbags (`x=20..60, y=67..88`)."""
    p = cv.pal
    wd0, wd1, wd2 = p.c("wood", 0), p.c("wood", 1), p.c("wood", 2)
    ch1, ch2, ch3, ch4, ch5, ch6 = [p.c("cha", i) for i in range(1, 7)]
    br2, br4 = p.c("brick", 2), p.c("brick", 4)
    so2, so3, so4, so5 = p.c("soil", 2), p.c("soil", 3), p.c("soil", 4), p.c("soil", 5)
    sw2, sw3, sw4, sw5 = p.c("straw", 2), p.c("straw", 3), p.c("straw", 4), p.c("straw", 5)
    cr3, cr4, cr5 = p.c("cream", 3), p.c("cream", 4), p.c("cream", 5)
    yl3, yl4, yl5 = p.c("yellow", 3), p.c("yellow", 4), p.c("yellow", 5)
    tl5 = p.c("teal", 5)
    wh6 = p.c("white", 6)

    # 1) 3/4 Open Top Rim & Recessed Gondola Interior (`x=22..58, y=67..74`)
    for y in range(67, 75):
        cham = 2 if y in (67, 74) else (1 if y in (68, 73) else 0)
        x0, x1 = 22 + cham, 58 - cham
        for x in range(x0, x1 + 1):
            if y == 67 or x in (x0, x1):
                col = wd0
            elif y == 68:
                # Far padded mahogany/russet leather coaming rail
                col = ch6 if x % 5 != 0 else yl5
            elif y in (73, 74):
                # Near sunlit padded mahogany rim (`y=73` bright top lip, `y=74` russet bumper)
                col = (ch6 if x < 50 else ch5) if y == 73 else (br4 if x < 48 else br2)
            elif x in (x0 + 1, x1 - 1):
                col = ch4 if x < 40 else ch2
            else:
                # Dark recessed basket interior + brass altimeter/compass bar (`x=36..44, y=70..71`)
                if y == 70 and 36 <= x <= 44:
                    col = wh6 if x == 40 else (tl5 if x in (39, 41) else yl4)
                elif y == 71 and 35 <= x <= 45:
                    col = yl3
                else:
                    col = wd1 if y <= 70 else wd2
            cv.put(x, y, col)

    # 2) Woven Wicker & Mahogany Framed Basket Body (`x=23..57, y=75..86`)
    side_crease_x = 50  # 3/4 right side-face crease
    for y in range(75, 87):
        taper = 1 if y >= 83 else 0
        x0, x1 = 23 + taper, 57 - taper
        for x in range(x0, x1 + 1):
            is_frame_post = x in (x0, x0 + 1, 36, side_crease_x, x1 - 1, x1)
            is_mid_rail = y in (80, 86)
            if x in (x0, x1) or y == 86:
                col = wd0
            elif is_mid_rail:
                col = ch4 if x < side_crease_x else ch2
            elif is_frame_post:
                # Polished dark mahogany corner & divider posts with brass corner studs
                if y in (76, 84) and x in (x0 + 1, side_crease_x):
                    col = yl5 if x == x0 + 1 else yl3
                else:
                    col = ch3 if x < side_crease_x else ch1
            elif x > side_crease_x:
                # Shaded 3/4 right wicker face
                weave = (x + y) % 2 == 0
                col = so3 if weave else so2
            else:
                # Sunlit front woven wicker basketwork (2px alternating horizontal/vertical cane!)
                cane = ((x // 2) + y) % 2 == 0
                if y == 75:
                    col = so2  # crisp under-rim shadow
                elif cane:
                    col = sw5 if (x < 36 and y < 82) else sw4
                else:
                    col = so5 if x < 42 else so4
            cv.put(x, y, col)

    # 3) Heavy Mahogany & Brass Landing Skids (`x=24..56, y=87..88`)
    for sx0, sx1 in ((25, 32), (37, 44), (48, 55)):
        cv.hline(sx0, sx1, 87, ch3)
        cv.hline(sx0, sx1, 88, wd0)
        cv.put(sx0 + 1, 87, yl4)

    # 4) Four Plump Cream/Canvas Ballast Sandbags hanging on hemp cords (`x=19..60, y=73..82`)
    sandbag_xs = (19, 29, 43, 56)
    for idx, bx in enumerate(sandbag_xs):
        shaded = idx == 3
        bag = [
            ".ss.",
            ".yy.",
            "sCCs",
            "sCcs",
            "sccs",
            ".ww.",
        ]
        cv.paint_pattern(
            bx,
            74 + (1 if idx in (1, 2) else 0),
            bag,
            {
                "s": sw3 if not shaded else sw2,
                "y": yl4 if not shaded else yl3,
                "C": cr5 if not shaded else cr4,
                "c": cr4 if not shaded else cr3,
                "w": wd0,
            },
        )


def build_si_f18_veh_balloon_cruiser(pal: SkyPalette) -> PixelCanvas:
    """Build `si-f18-veh-balloon-cruiser.png` (5x6 tiles = 80x96px)."""
    cv = PixelCanvas(80, 96, pal)
    # 1. Soft ground shadow beneath gondola basket (`y=86..93`)
    draw_hover_shadow(cv, cx=40.5, cy=89.5, rx=20.5, ry=3.8, aether_rx=0.0)
    # 2. Spherical pleated celeste-and-cream 3/4 balloon envelope (`y=3..56`)
    _draw_balloon_pleated_envelope(cv)
    # 3. Brass throat collar, rigging struts & radiant hot-aether burner ring (`y=55..68`)
    _draw_balloon_burner_and_rigging(cv)
    # 4. 3/4 mahogany-and-wicker gondola basket + ballast sandbags (`y=67..88`)
    _draw_balloon_wicker_basket(cv)
    return cv


# =============================================================================
# 5. `si-f18-veh-glider-rack.png` (4x3 tiles = 64x48px, prop)
# =============================================================================


def _draw_glider_timber_trestle_base(cv: PixelCanvas) -> None:
    """Sculpt tilted 3/4 sky-cedar & oak A-frame launch rack trestle (`x=8..56, y=19..42`)."""
    p = cv.pal
    wd0, wd1, wd2 = p.c("wood", 0), p.c("wood", 1), p.c("wood", 2)
    ch2, ch3, ch4, ch5, ch6 = [p.c("cha", i) for i in range(2, 7)]
    cd3, cd5 = p.c("cedar", 3), p.c("cedar", 5)
    st1, st3, st5 = p.c("steel", 1), p.c("steel", 3), p.c("steel", 5)
    yl3, yl4, yl5 = p.c("yellow", 3), p.c("yellow", 4), p.c("yellow", 5)
    sw3, sw4, sw5 = p.c("straw", 3), p.c("straw", 4), p.c("straw", 5)

    # Lower horizontal timber tie-beam (`x=10..54, y=36..38`)
    for x in range(10, 55):
        cv.put(x, 36, cd5 if x % 5 != 0 else yl4)
        cv.put(x, 37, ch4)
        cv.put(x, 38, wd0)

    # Three sturdy 3/4 A-frame trestle standards (`px = 12, 31, 50`)
    # Rear upright post is tall (`y=20..41`), front angled leg slopes forward-right (`y=25..42`)
    for px in (12, 31, 50):
        # Tall rear post (`px..px+2, y=20..41`)
        for y in range(20, 42):
            cv.put(px - 1, y, wd0)
            cv.put(px, y, ch6 if y < 32 else ch4)
            cv.put(px + 1, y, ch3)
            cv.put(px + 2, y, wd0)
        # Iron base shoe on rear leg
        cv.fill_rect(px - 1, 40, px + 2, 41, st3)
        cv.hline(px - 1, px + 2, 41, st1)

        # Front angled A-leg + slanted launch cradle rail (`y=24..42`)
        for s in range(18):
            lx = px + 2 + (s // 3)
            ly = 25 + s
            cv.put(lx - 1, ly, wd0)
            cv.put(lx, ly, cd5 if s < 10 else cd3)
            cv.put(lx + 1, ly, ch2)
            cv.put(lx + 2, ly, wd0)
        cv.fill_rect(px + 6, 41, px + 9, 42, st3)
        cv.put(px + 7, 41, st5)

    # Coiled bungee launch rope & brass ratchet spool on tie-beam (`x=20..28, y=33..39`)
    winch = [
        ".yyyyyy.",
        "yYssssYy",
        "yYSWWSYy",
        "yYssssYy",
        ".wwwwww.",
    ]
    cv.paint_pattern(20, 34, winch, {"y": yl3, "Y": yl5, "s": sw3, "S": sw5, "W": sw4, "w": wd1})

    # Upper horizontal timber support bar connecting the three A-frames (`x=9..53, y=21..23`)
    for x in range(9, 54):
        cv.put(x, 21, ch6)
        cv.put(x, 22, ch3)
        cv.put(x, 23, wd1)


def _draw_delta_wing_glider(
    cv: PixelCanvas,
    nose_x: int,
    nose_y: int,
    left_x: int,
    left_y: int,
    right_x: int,
    right_y: int,
    tail_x: int,
    tail_y: int,
    accent_stripe: str,
    draw_trapeze: bool,
) -> None:
    """Sculpt a 3/4 swept delta wing-glider with bronze leading spars, cream canvas, and blue chevrons."""
    p = cv.pal
    wd0 = p.c("wood", 0)
    ch1, ch3, ch5 = p.c("cha", 1), p.c("cha", 3), p.c("cha", 5)
    yl3, yl4, yl5 = p.c("yellow", 3), p.c("yellow", 4), p.c("yellow", 5)
    or2, or3, or4, or5 = p.c("orange", 2), p.c("orange", 3), p.c("orange", 4), p.c("orange", 5)
    cr2, cr3, cr4, cr5, cr6 = [p.c("cream", i) for i in range(2, 7)]
    wh5, wh6 = p.c("white", 5), p.c("white", 6)
    bl1, bl2, bl3, bl4, bl5 = [p.c("blue", i) for i in range(1, 6)]
    tl3, tl5 = p.c("teal", 3), p.c("teal", 5)
    st2, st4 = p.c("steel", 2), p.c("steel", 4)

    # Optional pilot trapeze control triangle hanging below foreground glider BEFORE wing top draws over
    if draw_trapeze:
        cv.line(tail_x + 2, tail_y + 2, tail_x - 2, tail_y + 9, st4)
        cv.line(tail_x + 7, tail_y + 1, tail_x + 6, tail_y + 9, st2)
        cv.hline(tail_x - 2, tail_x + 6, tail_y + 9, yl5)
        cv.hline(tail_x - 2, tail_x + 6, tail_y + 10, wd0)

    def edge_fn(ax: float, ay: float, bx: float, by: float, px: float, py: float) -> float:
        return (px - ax) * (by - ay) - (py - ay) * (bx - ax)

    def in_tri(ax: float, ay: float, bx: float, by: float, cx_: float, cy_: float, px: float, py: float) -> bool:
        e0 = edge_fn(ax, ay, bx, by, px, py)
        e1 = edge_fn(bx, by, cx_, cy_, px, py)
        e2 = edge_fn(cx_, cy_, ax, ay, px, py)
        return (e0 >= -0.5 and e1 >= -0.5 and e2 >= -0.5) or (e0 <= 0.5 and e1 <= 0.5 and e2 <= 0.5)

    x_min = max(0, min(nose_x, left_x, right_x, tail_x) - 1)
    x_max = min(cv.w - 1, max(nose_x, left_x, right_x, tail_x) + 1)
    y_min = max(0, min(nose_y, left_y, right_y, tail_y) - 1)
    y_max = min(cv.h - 1, max(nose_y, left_y, right_y, tail_y) + 2)

    # Distance helper to line segment
    def seg_dist(ax: float, ay: float, bx: float, by: float, px: float, py: float) -> float:
        vx, vy = bx - ax, by - ay
        wx, wy = px - ax, py - ay
        l2 = vx * vx + vy * vy
        if l2 <= 0.01:
            return math.hypot(wx, wy)
        t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
        return math.hypot(px - (ax + t * vx), py - (ay + t * vy))

    # Paint full 3/4 swept delta wing surface (two half-wings meeting along central keel `nose -> tail`)
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            in_left = in_tri(nose_x, nose_y, left_x, left_y, tail_x, tail_y, x, y)
            in_right = in_tri(nose_x, nose_y, tail_x, tail_y, right_x, right_y, x, y)
            if not (in_left or in_right):
                continue

            d_lead_l = seg_dist(nose_x, nose_y, left_x, left_y, x, y)
            d_lead_r = seg_dist(nose_x, nose_y, right_x, right_y, x, y)
            d_keel = seg_dist(nose_x, nose_y, tail_x, tail_y, x, y)
            d_trail = min(
                seg_dist(left_x, left_y, tail_x, tail_y, x, y),
                seg_dist(right_x, right_y, tail_x, tail_y, x, y),
            )

            # Structural bronze wing-rib battens radiating from leading spar to trailing edge
            d_rib_l1 = seg_dist(
                int(round(nose_x * 0.65 + left_x * 0.35)),
                int(round(nose_y * 0.65 + left_y * 0.35)),
                int(round(tail_x * 0.65 + left_x * 0.35)),
                int(round(tail_y * 0.65 + left_y * 0.35)),
                x,
                y,
            )
            d_rib_l2 = seg_dist(
                int(round(nose_x * 0.35 + left_x * 0.65)),
                int(round(nose_y * 0.35 + left_y * 0.65)),
                int(round(tail_x * 0.35 + left_x * 0.65)),
                int(round(tail_y * 0.35 + left_y * 0.65)),
                x,
                y,
            )
            d_rib_r1 = seg_dist(
                int(round(nose_x * 0.65 + right_x * 0.35)),
                int(round(nose_y * 0.65 + right_y * 0.35)),
                int(round(tail_x * 0.65 + right_x * 0.35)),
                int(round(tail_y * 0.65 + right_y * 0.35)),
                x,
                y,
            )
            d_rib_r2 = seg_dist(
                int(round(nose_x * 0.35 + right_x * 0.65)),
                int(round(nose_y * 0.35 + right_y * 0.65)),
                int(round(tail_x * 0.35 + right_x * 0.65)),
                int(round(tail_y * 0.35 + right_y * 0.65)),
                x,
                y,
            )
            batten = (
                (in_left and min(d_rib_l1, d_rib_l2) <= 0.52)
                or (in_right and min(d_rib_r1, d_rib_r2) <= 0.52)
            ) and d_trail > 1.0

            if d_lead_l <= 1.25 or d_lead_r <= 1.25:
                # Burnished bronze leading-edge spar tubes!
                if d_lead_l <= 0.55 or d_lead_r <= 0.55:
                    col = yl5 if in_left else or5
                else:
                    col = or4 if in_left else or2
                if y == y_min or x in (left_x, right_x):
                    col = ch1
            elif d_keel <= 0.85:
                # Central bronze keel spar
                col = yl4 if d_keel <= 0.4 else or3
            elif d_trail <= 0.9:
                # Crisp dark trailing-edge hem
                col = bl1 if d_trail <= 0.45 else cr2
            elif 1.3 < d_trail <= 3.8:
                # Bold aerodynamic chevron stripe along trailing wing!
                if accent_stripe == "teal":
                    col = tl5 if in_left else tl3
                else:
                    col = bl5 if (in_left and d_trail > 2.2) else (bl4 if in_left else bl3)
            elif batten:
                col = ch5 if in_left else ch3
            else:
                # Sunlit port half-wing (`in_left`) vs subtly angled starboard half-wing (`in_right`)
                if in_left:
                    col = wh6 if y < nose_y + 8 else cr6
                else:
                    col = cr5 if y < nose_y + 9 else cr4

            cv.put(x, y, col)

    # Gleaming brass nose cone + cyan wind-sensor gem + bronze Swallowtail keel tip
    nose_pat = [
        ".yy.",
        "yWWy",
        "yTTy",
        ".oo.",
    ]
    cv.paint_pattern(nose_x - 1, nose_y - 1, nose_pat, {"y": yl5, "W": wh6, "T": tl5, "o": or3})
    cv.put(tail_x, tail_y, yl4)
    cv.put(tail_x, tail_y + 1, or2)
    # Brass wingtip end-caps
    for tx, ty in ((left_x, left_y), (right_x, right_y)):
        cv.put(tx, ty, yl5)
        cv.put(tx, ty + 1, or3)


def build_si_f18_veh_glider_rack(pal: SkyPalette) -> PixelCanvas:
    """Build `si-f18-veh-glider-rack.png` (4x3 tiles = 64x48px)."""
    cv = PixelCanvas(64, 48, pal)
    # 1. Soft 2-tone ground contact shadow beneath trestle & overhanging wings (`y=38..45`)
    draw_hover_shadow(cv, cx=33.0, cy=41.5, rx=27.5, ry=3.8, aether_rx=0.0)
    # 2. Tilted timber & brass launch trestle base + coiled bungee winch
    _draw_glider_timber_trestle_base(cv)
    # 3. Upper/rear canvas-and-bronze delta glider (`nose=(25, 4)`, wide 3/4 wing span `x=4..51`)
    _draw_delta_wing_glider(
        cv,
        nose_x=25,
        nose_y=4,
        left_x=4,
        left_y=19,
        right_x=51,
        right_y=16,
        tail_x=29,
        tail_y=21,
        accent_stripe="blue",
        draw_trapeze=False,
    )
    # 4. Foreground/lower canvas-and-bronze delta glider (`nose=(33, 14)`, span `x=11..59`)
    _draw_delta_wing_glider(
        cv,
        nose_x=33,
        nose_y=14,
        left_x=11,
        left_y=30,
        right_x=59,
        right_y=27,
        tail_x=37,
        tail_y=31,
        accent_stripe="blue",
        draw_trapeze=True,
    )
    # Padded leather/brass hold-down straps clamping foreground wing spars onto rack
    cv.put(22, 23, pal.c("yellow", 5))
    cv.put(46, 22, pal.c("yellow", 5))
    return cv


# =============================================================================
# 6. `si-f18-str-mooring-gangplank.png` (4x3 tiles = 64x48px, structure)
# =============================================================================


def _draw_gangplank_stone_pier_and_bollards(cv: PixelCanvas) -> None:
    """Sculpt 3/4 celeste sky-stone pier anchor plinth, winch gear, rope bollards & cleats (`x=2..24`)."""
    p = cv.pal
    sn0, sn1, sn2, sn3, sn4, sn5, sn6 = [p.c("stone", i) for i in range(7)]
    wh4, wh5, wh6 = p.c("white", 4), p.c("white", 5), p.c("white", 6)
    ku0, ku2 = p.c("kuro", 0), p.c("kuro", 2)
    st2, st4, st6 = p.c("steel", 2), p.c("steel", 4), p.c("steel", 6)
    yl2, yl3, yl4, yl5 = p.c("yellow", 2), p.c("yellow", 3), p.c("yellow", 4), p.c("yellow", 5)
    or2, or3, or4, or5 = p.c("orange", 2), p.c("orange", 3), p.c("orange", 4), p.c("orange", 5)
    sw2, sw3, sw4, sw5 = p.c("straw", 2), p.c("straw", 3), p.c("straw", 4), p.c("straw", 5)
    tl3, tl5 = p.c("teal", 3), p.c("teal", 5)

    # 3/4 Sky-Marble & Ashlar Pier Anchor Block (`x=3..24, y=13..41`)
    # Top stone deck (`y=13..32`) + front stone ashlar fascia (`y=33..41`)
    for y in range(13, 42):
        for x in range(3, 25):
            if (x in (3, 24) and y in (13, 41)):
                continue
            if x == 3 or x == 24 or y in (13, 41):
                col = sn0
            elif y < 32:
                # 3/4 sunlit celeste marble pier slab with subtle flagstone joints
                joint = (y == 22) or (x == 14 and y < 22) or (x == 11 and y > 22)
                if y == 14:
                    col = wh5
                elif joint:
                    col = sn3
                else:
                    col = wh4 if (x + y) % 5 == 0 else (sn6 if y < 24 else sn5)
            elif y == 32:
                col = wh5 if x < 21 else sn4  # crisp 3/4 stone front-edge lip
            else:
                # Front vertical stone ashlar courses (`y=33..40`) with cyan rune inlay
                if y in (36, 37) and 8 <= x <= 14:
                    col = tl5 if x % 2 == 0 else tl3
                elif y == 36:
                    col = sn1
                elif (x in (9, 17) and y < 36) or (x == 13 and y > 36):
                    col = sn1
                else:
                    col = sn3 if y < 36 else sn2
            cv.put(x, y, col)

    # Geared Brass Retraction Winch Drum & Ratchet Wheel (`x=14..23, y=9..18`)
    winch_rows = [
        "..yyyy..",
        ".yYssYy.",
        "yYSWWSYy",
        "yYssssYy",
        "kYYYYYYk",
        "koooooOk",
    ]
    cv.paint_pattern(
        14,
        10,
        winch_rows,
        {
            "k": ku0,
            "y": yl3,
            "Y": yl5,
            "s": st2,
            "S": st4,
            "W": st6,
            "o": or2,
            "O": or4,
        },
    )

    # Twin Brass Rope Bollards wrapped in heavy figure-eight hemp mooring hawsers!
    # Far bollard (`x=5..11, y=9..18`) & Foreground bollard (`x=5..12, y=27..37`)
    bollard_rows = [
        "..yyyy..",
        ".yYWWYy.",
        ".yYOOYy.",
        "sSSSSSSs",
        "sSwSSwSs",
        "ssSSSSss",
        ".kYYYYk.",
        ".koooOk.",
    ]
    for bx, by in ((5, 9), (5, 27)):
        cv.paint_pattern(
            bx,
            by,
            bollard_rows,
            {
                "k": ku0,
                "y": yl3,
                "Y": yl5,
                "W": wh6,
                "O": or4,
                "o": or2,
                "s": sw2,
                "S": sw5,
                "w": sw3,
            },
        )

    # Forged Twin-Horn Brass Mooring Cleat bolted on front-right pier lip (`x=15..23, y=29..33`)
    cleat_rows = [
        "yYYYYYYYYy",
        ".koYYYYok.",
        "..kYssYk..",
        "..kkkkkk..",
    ]
    cv.paint_pattern(
        14,
        29,
        cleat_rows,
        {"y": yl3, "Y": yl5, "o": or3, "s": st4, "k": ku2},
    )


def _draw_gangplank_telescoping_bridge(cv: PixelCanvas) -> None:
    """Sculpt retractable brass-and-cedar gangway walkway, stanchion rope rails, and boarding hooks (`x=19..62`)."""
    p = cv.pal
    wd0, wd1 = p.c("wood", 0), p.c("wood", 1)
    cd2, cd3, cd4, cd5, cd6 = [p.c("cedar", i) for i in range(2, 7)]
    fw3, fw4, fw5 = p.c("floorwood", 3), p.c("floorwood", 4), p.c("floorwood", 5)
    ch2, ch4, ch6 = p.c("cha", 2), p.c("cha", 4), p.c("cha", 6)
    ku0, ku1 = p.c("kuro", 0), p.c("kuro", 1)
    st1, st2, st3, st4, st5, st6 = [p.c("steel", i) for i in range(1, 7)]
    yl2, yl3, yl4, yl5 = p.c("yellow", 2), p.c("yellow", 3), p.c("yellow", 4), p.c("yellow", 5)
    or2, or3, or4, or5 = p.c("orange", 2), p.c("orange", 3), p.c("orange", 4), p.c("orange", 5)
    sw2, sw3, sw4, sw5 = p.c("straw", 2), p.c("straw", 3), p.c("straw", 4), p.c("straw", 5)
    tl3, tl5 = p.c("teal", 3), p.c("teal", 5)
    gl6 = p.c("glass", 6)
    wh6 = p.c("white", 6)

    # 1) Far Brass Stanchion Posts & Draped Safety Rope (`x=21..57, y=10..18`)
    stanchion_xs = (22, 32, 42, 53)
    for idx, sx in enumerate(stanchion_xs):
        for y in range(11, 19):
            cv.put(sx, y, yl5 if y < 15 else yl3)
            cv.put(sx + 1, y, or2 if y > 13 else ch2)
        if idx in (0, 3):
            # Glowing cyan dock-guide finial globes at bridge entrance & boarding tip!
            cv.put(sx, 9, wh6)
            cv.put(sx + 1, 9, gl6)
            cv.put(sx, 10, tl5)
            cv.put(sx + 1, 10, tl3)
        else:
            cv.put(sx, 10, yl5)
            cv.put(sx + 1, 10, or4)

    # Taut brass top rail (`y=11`) & sagging hemp safety rope (`y=13..15`) along far side
    for x in range(22, 54):
        if x not in stanchion_xs:
            cv.put(x, 11, yl5 if x % 2 == 0 else yl4)
            cv.put(x, 12, or2)
            sag = 14 + (1 if (x - 22) % 10 in (3, 4, 5, 6, 7) else 0)
            cv.put(x, sag, sw5 if x < 42 else sw4)
            cv.put(x, sag + 1, sw2)

    # 2) Telescoping 2-Stage Brass & Sky-Cedar Gangway Deck (`x=19..58, y=17..30`)
    # Stage 1 (outer wide housing `x=19..41, y=17..30`), Stage 2 (sliding inner extension `x=41..58, y=18..29`)
    for x in range(19, 59):
        in_stage2 = x >= 41
        y_top = 18 if in_stage2 else 17
        y_bot = 29 if in_stage2 else 30
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = ku0
            elif y == y_top + 1:
                # Brass telescoping slide-rail channel!
                col = st6 if in_stage2 and x % 3 == 0 else (yl5 if not in_stage2 else yl4)
            elif y == y_bot:
                col = wd0
            elif y == y_bot - 1:
                col = st5 if in_stage2 and x % 3 == 0 else (yl5 if x % 4 != 0 else yl3)
            elif x == 40:
                # Crisp telescoping stage collar joint (`x=40..41`)
                col = yl5 if y < 24 else or4
            elif x == 41:
                col = wd1
            else:
                # Cross-planked sky-cedar deck boards (`3px` wide boards) + brass anti-slip cleats
                board_mod = (x - 19) % 4
                if board_mod == 0:
                    col = cd2
                elif board_mod == 2 and y in (21, 23, 25, 27):
                    # Raised brass anti-slip tread strip!
                    col = yl5 if y <= 23 else yl3
                else:
                    sunlit = y <= 23
                    if in_stage2:
                        col = cd6 if sunlit else cd4
                    else:
                        col = fw5 if (sunlit and (x + y) % 4 != 0) else (cd5 if sunlit else fw3)
            cv.put(x, y, col)

    # 3) Riveted Brass-and-Steel Lattice Side Truss Girder (`x=20..58, y=31..37`)
    for y in range(31, 38):
        y_end = 58 if y <= 35 else 55
        for x in range(20, y_end + 1):
            in_stage2 = x >= 41
            if in_stage2 and y == 37:
                continue
            if y == 31:
                col = or3 if not in_stage2 else st2
            elif (y == 37 and not in_stage2) or (y == 36 and in_stage2) or x == y_end:
                col = ku0
            elif (y == 36 and not in_stage2) or (y == 35 and in_stage2):
                # Lower brass/steel flange chord
                col = yl4 if not in_stage2 else st5
            elif x in (20, 30, 40, 49, 57):
                # Vertical girder gusset plates with rivets
                col = yl5 if y == 33 else (yl3 if not in_stage2 else st4)
            else:
                # Crisp diagonal steel truss web (`X` bracing inside side girder)
                dx = (x - 20) % 10
                dy = y - 32
                if dx in (dy * 2, dy * 2 + 1, 9 - dy * 2, 8 - dy * 2):
                    col = st5 if dy <= 1 else st3
                else:
                    col = ku1 if (x + y) % 2 == 0 else st1
            cv.put(x, y, col)

    # 4) Hinged Bronze Boarding Flap & Airship Gunwale Grappling Hooks at Right Tip (`x=55..62, y=19..35`)
    for y in range(19, 34):
        for x in range(56, 62):
            if y in (19, 33) and x == 61:
                continue
            if x == 61 or y in (19, 33):
                col = wd0
            elif x == 56:
                col = yl5 if y % 3 == 0 else or3  # piano hinge knuckles
            elif x == 60:
                col = yl5 if y < 27 else yl3
            else:
                col = ch6 if (y % 2 == 0 and y < 27) else ch4
            cv.put(x, y, col)

    # Twin curved bronze airship-locking hooks at tip (`y=20..22` & `y=29..32`, `x=60..62`)
    for hy in (20, 29):
        cv.put(61, hy, yl5)
        cv.put(62, hy, yl4)
        cv.put(62, hy + 1, or4)
        cv.put(62, hy + 2, ku0)

    # 5) Foreground/Near Brass Stanchions & Draped Hemp Rope Rail (`x=22..54, y=22..32`)
    for idx, sx in enumerate(stanchion_xs):
        for y in range(23, 31):
            cv.put(sx, y, yl5 if y < 27 else yl4)
            cv.put(sx + 1, y, or3 if y < 28 else wd0)
        if idx in (0, 3):
            cv.put(sx, 21, wh6)
            cv.put(sx + 1, 21, gl6)
            cv.put(sx, 22, tl5)
            cv.put(sx + 1, 22, tl3)
        else:
            cv.put(sx, 22, yl5)
            cv.put(sx + 1, 22, or5)

    for x in range(22, 54):
        if x not in stanchion_xs and (x - 1) not in stanchion_xs:
            cv.put(x, 23, yl5)
            cv.put(x, 24, or2)
            sag = 26 + (1 if (x - 22) % 10 in (3, 4, 5, 6, 7) else 0)
            cv.put(x, sag, sw5)
            cv.put(x, sag + 1, sw3)


def build_si_f18_str_mooring_gangplank(pal: SkyPalette) -> PixelCanvas:
    """Build `si-f18-str-mooring-gangplank.png` (4x3 tiles = 64x48px)."""
    cv = PixelCanvas(64, 48, pal)
    # 1. Ground contact shadow under left stone pier + cantilevered drop shadow under gangway
    draw_hover_shadow(cv, cx=13.5, cy=41.5, rx=11.5, ry=3.2, aether_rx=0.0)
    draw_hover_shadow(cv, cx=41.0, cy=41.0, rx=19.5, ry=3.0, aether_rx=0.0)
    # 2. Celeste sky-stone pier plinth, geared winch, twin rope bollards & brass cleat
    _draw_gangplank_stone_pier_and_bollards(cv)
    # 3. Retractable brass-and-cedar gangway bridge, stanchion handrails & grappling hooks
    _draw_gangplank_telescoping_bridge(cv)
    return cv


# =============================================================================
# Manifest, Temporary Staging Verification & Output Installer
# =============================================================================


@dataclass(frozen=True)
class SpriteEntry:
    sprite_id: str
    filename: str
    kind: str
    tiles_w: int
    tiles_h: int


MANIFEST: tuple[SpriteEntry, ...] = (
    SpriteEntry("si-f18-veh-corvette-airship", "si-f18-veh-corvette-airship.png", "vehicle", 8, 5),
    SpriteEntry("si-f18-veh-cloud-skiff-h", "si-f18-veh-cloud-skiff-h.png", "vehicle", 5, 3),
    SpriteEntry("si-f18-veh-cargo-barge", "si-f18-veh-cargo-barge.png", "vehicle", 6, 4),
    SpriteEntry("si-f18-veh-balloon-cruiser", "si-f18-veh-balloon-cruiser.png", "vehicle", 5, 6),
    SpriteEntry("si-f18-veh-glider-rack", "si-f18-veh-glider-rack.png", "prop", 4, 3),
    SpriteEntry("si-f18-str-mooring-gangplank", "si-f18-str-mooring-gangplank.png", "structure", 4, 3),
)


def verify_png_file(png_path: Path, expected_w: int, expected_h: int, pal: SkyPalette) -> dict[str, int]:
    """Reload saved PNG from disk and verify exact dimensions, pv=0, av=0, #000000=0."""
    with Image.open(png_path) as im:
        rgba = im.convert("RGBA")
        if rgba.size != (expected_w, expected_h):
            raise AssertionError(f"{png_path.name}: expected {expected_w}x{expected_h}, got {rgba.size}")
        pv = 0
        av = 0
        pure_black = 0
        opaque = 0
        raw = rgba.tobytes()
        for off in range(0, len(raw), 4):
            r, g, b, a = raw[off], raw[off + 1], raw[off + 2], raw[off + 3]
            if a not in (0, 255):
                av += 1
            elif a == 255:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    pure_black += 1
                if (r, g, b) not in pal.allowed_rgb:
                    pv += 1
        if pv != 0 or av != 0 or pure_black != 0 or opaque == 0:
            raise AssertionError(
                f"{png_path.name} failed verification: pv={pv}, av={av}, black={pure_black}, opaque={opaque}"
            )
        return {"pv": pv, "av": av, "pure_black": pure_black, "opaque": opaque}


def generate_all(out_dir: Path, palette_path: Path, x4_dir: Path | None = None) -> list[Path]:
    """Stage all 6 F05 PNGs in `tempfile.TemporaryDirectory`, verify `pv=0, av=0, #000000=0`, and install."""
    pal = SkyPalette(palette_path)
    builders = {
        "si-f18-veh-corvette-airship.png": build_si_f18_veh_corvette_airship,
        "si-f18-veh-cloud-skiff-h.png": build_si_f18_veh_cloud_skiff_h,
        "si-f18-veh-cargo-barge.png": build_si_f18_veh_cargo_barge,
        "si-f18-veh-balloon-cruiser.png": build_si_f18_veh_balloon_cruiser,
        "si-f18-veh-glider-rack.png": build_si_f18_veh_glider_rack,
        "si-f18-str-mooring-gangplank.png": build_si_f18_str_mooring_gangplank,
    }

    written: list[Path] = []
    with tempfile.TemporaryDirectory(prefix="ogv2_f05_stage_") as tmp_str:
        stage_dir = Path(tmp_str)
        for entry in MANIFEST:
            pw, ph = entry.tiles_w * 16, entry.tiles_h * 16
            cv = builders[entry.filename](pal)
            staged_png = stage_dir / entry.filename
            x4_target = (x4_dir / f"{entry.sprite_id}-x4.png") if x4_dir is not None else None
            cv.save(staged_png, x4_path=x4_target)
            stats = verify_png_file(staged_png, pw, ph, pal)
            out_dir.mkdir(parents=True, exist_ok=True)
            dst = out_dir / entry.filename
            shutil.copy2(staged_png, dst)
            written.append(dst)
            print(
                f"[F05] Verified & installed {entry.filename} ({pw}x{ph}) "
                f"pv={stats['pv']} av={stats['av']} #000000={stats['pure_black']} opaque={stats['opaque']}"
            )
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate F05 sky-island airships & sky-vehicles (6 PNGs).")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE_PATH)
    parser.add_argument("--x4-dir", type=Path, default=None, help="Optional directory for 4x preview PNGs")
    args = parser.parse_args()
    generate_all(args.out_dir, args.palette, x4_dir=args.x4_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
