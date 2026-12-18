#!/usr/bin/env python3
"""
Worker F58 — wasteland-ruins Part 2 Vehicles, Railcars & Overpass Ruins (6 Gold Standard 3/4 Sprites)
Target palette: harness/object-gen-v2/palettes/wasteland-ruins.json
Strict invariants: pv=0, av=0, #000000=0, cold fallout ash-grey / gunmetal / oxidized rust, ZERO yellow cast, ZERO text!

Sprites authored (16px grid):
  1. wl-f18-veh-armored-fuel-tanker.png       (8x4 = 128x64 px, vehicle)   — Spiked Raider Armored Fuel-Tanker Rig
  2. wl-f18-veh-rail-pump-handcar.png         (4x3 =  64x48 px, vehicle)   — Survivor Seesaw Rail-Pump Handcar
  3. wl-f18-veh-scrap-chopper-trike.png       (4x2 =  64x32 px, vehicle)   — Welded-Frame Three-Wheel Raider Trike
  4. wl-f18-str-collapsed-overpass-pillar.png (6x5 =  96x80 px, structure) — Shattered Concrete Highway Overpass Pier
  5. wl-f18-str-scrap-plank-bridge-h.png      (6x3 =  96x48 px, structure) — Improvised I-Beam & Guardrail Bridge (H)
  6. wl-f18-str-hazmat-airlock-arch.png       (5x4 =  80x64 px, structure) — Pressurized Decontamination Airlock Gate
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
Palette = Dict[str, List[RGBA]]

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/wasteland-ruins.json"
DEFAULT_OUT = REPO_ROOT / "tiledata/wasteland-ruins/ogv2-f180/pieces"


# =============================================================================
# Locked Palette Loader & Binary-Alpha Pixel Canvas Primitives
# =============================================================================


def load_palette(path: Path) -> Tuple[Palette, set[Tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    pal: Palette = {}
    allowed: set[Tuple[int, int, int]] = set()
    for ramp_name, hex_list in data["ramps"].items():
        ramp_cols: List[RGBA] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black #000000 forbidden in ramp {ramp_name}")
            allowed.add(rgb)
            ramp_cols.append((rgb[0], rgb[1], rgb[2], 255))
        pal[ramp_name] = ramp_cols
    return pal, allowed


def hnoise(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer spatial hash in 0..255 for rust, concrete, and metal grain."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return ((n >> 16) ^ n) & 0xFF


class PixelCanvas:
    """Integer-grid RGBA pixel canvas guaranteeing strict binary alpha (0 or 255)."""

    def __init__(self, width: int, height: int) -> None:
        if width <= 0 or height <= 0 or width % 16 != 0 or height % 16 != 0:
            raise ValueError(f"Dimensions {width}x{height} must be multiples of 16")
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def clear_px(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        for y in range(max(0, min(y0, y1)), min(self.h, max(y0, y1) + 1)):
            for x in range(max(0, min(x0, x1)), min(self.w, max(x0, x1) + 1)):
                self.px[x, y] = (0, 0, 0, 0)

    def put_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def hspan(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if y < 0 or y >= self.h:
            return
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for x in range(xa, xb + 1):
            self.px[x, y] = col

    def vspan(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if x < 0 or x >= self.w:
            return
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            self.px[x, y] = col

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(max(0, min(y0, y1)), min(self.h, max(y0, y1) + 1)):
            for x in range(max(0, min(x0, x1)), min(self.w, max(x0, x1) + 1)):
                self.px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx: int, cy: int, r: float, col: RGBA) -> None:
        ri = int(math.ceil(r))
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                if dx * dx + dy * dy <= r * r:
                    self.put(cx + dx, cy + dy, col)


def verify_canvas(
    canvas: PixelCanvas, allowed_rgb: set[Tuple[int, int, int]], sprite_id: str
) -> Dict[str, int]:
    pv = 0
    av = 0
    pb = 0
    opaque = 0
    for y in range(canvas.h):
        for x in range(canvas.w):
            r, g, b, a = canvas.get(x, y)
            if a == 0:
                continue
            if a != 255:
                av += 1
            else:
                opaque += 1
            if (r, g, b) == (0, 0, 0):
                pb += 1
            if (r, g, b) not in allowed_rgb:
                pv += 1
    if pv or av or pb:
        raise RuntimeError(f"{sprite_id}: failed verification pv={pv} av={av} pb={pb}")
    if opaque == 0:
        raise RuntimeError(f"{sprite_id}: empty canvas")
    return {"opaque": opaque, "pv": pv, "av": av, "pb": pb}


# =============================================================================
# 1. wl-f18-veh-armored-fuel-tanker.png (8x4 = 128x64 px, vehicle)
#    Spiked Raider Armored Fuel-Tanker Rig — riveted cylindrical rusted-steel
#    tank trailer, cow-catcher ram bumper, dual exhaust stacks & welded rebar
#    armor plates.
# =============================================================================


def build_armored_fuel_tanker(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(128, 64)
    ink, kuro, steel, ibushi = pal["ink"], pal["kuro"], pal["steel"], pal["ibushi"]
    asph, conc, white, glass = pal["asphalt"], pal["concrete"], pal["white"], pal["glass"]
    aka, red, brick, yel, midori = pal["aka"], pal["red"], pal["brick"], pal["yellow"], pal["midori"]

    # 1) Cold Ground Contact Shadow & Undercarriage Frame (x=5..124, y=42..60)
    for y in range(52, 61):
        x0, x1 = 6 + abs(y - 56), 124 - max(0, y - 55) * 2
        for x in range(x0, x1 + 1):
            c.put(x, y, asph[1] if (y in (52, 60) or x in (x0, x1)) else (kuro[0] if y >= 57 else ink[0]))
    for y in range(42, 49):
        for x in range(10, 113):
            if y in (42, 48):
                c.put(x, y, steel[0])
            elif y == 43:
                c.put(x, y, steel[3] if x % 6 != 0 else aka[3])
            else:
                c.put(x, y, kuro[1] if (x + y) % 3 else steel[1])
    for x in range(49, 69):
        for y in range(45, 52):
            if y in (45, 51) or x in (49, 58, 68):
                c.put(x, y, steel[2] if y == 45 else kuro[1])
            elif (x + y) % 4 == 0:
                c.put(x, y, aka[3])
            elif y in (48, 49):
                c.put(x, y, red[2] if x < 58 else steel[3])

    # 2) Riveted Cylindrical Rusted-Steel Tank Trailer (x=6..72, y=9..41)
    for x in range(6, 73):
        if x < 12:
            d_cap = (12 - x) / 6.2
            y_top, y_bot = 9 + int(round(4.5 * d_cap * d_cap)), 41 - int(round(3.8 * d_cap * d_cap))
        elif x > 68:
            d_cap = (x - 68) / 4.8
            y_top, y_bot = 9 + int(round(3.5 * d_cap * d_cap)), 41 - int(round(3.0 * d_cap * d_cap))
        else:
            y_top, y_bot = 9, 41
        for y in range(y_top, y_bot + 1):
            hn = hnoise(x, y, 101)
            rel = (y - y_top) / max(1.0, float(y_bot - y_top))
            rust_val = hnoise(x // 2, y // 2, 107) + (28 if rel > 0.52 else 0) + (22 if x % 14 in (0, 1, 13) else 0)
            is_rust = rust_val > 195
            if y in (y_top, y_bot) or x in (6, 72):
                c.put(x, y, kuro[0] if y == y_bot else steel[1])
            elif rel < 0.14:
                c.put(x, y, aka[4] if is_rust else (ibushi[5] if hn < 170 else steel[4]))
            elif rel < 0.34:
                if 0.19 <= rel <= 0.26 and not is_rust:
                    c.put(x, y, steel[6] if hn < 185 else ibushi[7])
                else:
                    c.put(x, y, aka[5] if is_rust else (ibushi[6] if hn < 165 else steel[5]))
            elif rel < 0.62:
                c.put(x, y, aka[3] if is_rust else (steel[4] if hn < 150 else ibushi[4]))
            elif rel < 0.84:
                c.put(x, y, brick[2] if is_rust else (steel[2] if hn < 165 else ibushi[2]))
            else:
                c.put(x, y, aka[1] if is_rust else steel[1])

    # Circumferential riveted stiffener rings, top 3/4 catwalk grating & manway turret domes
    for rx in (13, 27, 41, 55, 67):
        for y in range(9, 42):
            if c.get(rx, y)[3] == 0:
                continue
            rel = (y - 9) / 32.0
            c.put(rx - 1, y, steel[1] if rel > 0.45 else steel[2])
            c.put(rx, y, (white[5] if rel < 0.4 else steel[5]) if y % 3 == 1 else (ibushi[5] if rel < 0.38 else steel[3]))
            if y % 6 == 2 and rel > 0.35 and rx + 1 < 71:
                c.put(rx + 1, y, aka[3])
                if y + 1 < 41:
                    c.put(rx + 1, y + 1, brick[2])
    for x in range(14, 67):
        c.put(x, 8, steel[1])
        c.put(x, 9, steel[5] if x % 2 == 0 else kuro[2])
        c.put(x, 10, ibushi[4] if x % 3 != 0 else kuro[1])
        c.put(x, 11, steel[2])
        if x % 8 == 0:
            c.vspan(x, 6, 8, steel[3])
    c.hspan(14, 66, 6, steel[4])
    for mcx in (22, 48):
        for dy in range(-2, 3):
            for dx in range(-4, 5):
                if (dx * dx) / 18.0 + (dy * dy) / 5.0 <= 1.0:
                    px, py = mcx + dx, 9 + dy
                    if abs(dx) >= 3 or abs(dy) == 2:
                        c.put(px, py, steel[1])
                    else:
                        c.put(px, py, (steel[6] if dx % 2 == 0 else ibushi[5]) if dy <= 0 else (aka[4] if mcx == 48 and dx > 0 else steel[3]))
        c.put(mcx, 6, red[4])
        c.put(mcx + 1, 6, red[2])

    # Rear ladder, caged red tail-lamps & welded Raider flank armor / valve bay / rebar spikes
    c.vspan(8, 13, 40, steel[1])
    c.vspan(11, 13, 40, steel[4])
    for ly in range(15, 40, 4):
        c.hspan(8, 11, ly, steel[5])
    for ty in range(36, 41):
        c.put(5, ty, kuro[1])
        c.put(6, ty, red[4] if ty in (37, 38) else red[2])
    for y in range(24, 38):
        for x in range(15, 29):
            if x in (15, 28) or y in (24, 37):
                c.put(x, y, kuro[1])
            elif x in (17, 26) and y in (26, 35):
                c.put(x, y, steel[6])
            else:
                c.put(x, y, midori[5] if y == 25 else (midori[3] if hnoise(x, y, 121) < 170 else midori[2]))
    c.hspan(19, 24, 29, ink[0])
    c.hspan(19, 24, 30, steel[4])
    for y in range(25, 39):
        for x in range(31, 47):
            if x in (31, 46) or y in (25, 38):
                c.put(x, y, steel[0])
            elif 34 <= y <= 37:
                c.put(x, y, yel[4] if ((x + y) // 2) % 2 == 0 else kuro[1])
            else:
                c.put(x, y, kuro[1] if y < 30 else steel[2])
    c.disc(36, 29, 2.1, red[3])
    c.put(36, 28, red[5])
    c.put(36, 29, steel[6])
    c.fill_rect(41, 27, 44, 31, conc[5])
    c.put(42, 29, red[4])
    c.put(43, 28, kuro[1])
    for y in range(24, 39):
        for x in range(49, 66):
            if x in (49, 65) or y in (24, 38):
                c.put(x, y, brick[0])
            else:
                rib = (x - 50) % 3
                c.put(x, y, aka[4] if rib == 0 else (aka[2] if rib == 1 else brick[2]))
    c.line(50, 25, 64, 37, steel[5])
    c.line(50, 37, 64, 25, steel[4])
    for sx in (11, 17, 25, 33, 41, 55, 63):
        c.line(sx, 8, sx - 2, 4, steel[4])
        c.put(sx - 2, 3, steel[6])
        c.put(sx - 1, 5, aka[3])
    for sy in (22, 27, 32):
        c.hspan(2, 5, sy, steel[4])
        c.put(1, sy, white[5])
        c.hspan(3, 5, sy + 1, aka[2])

    # 3) Dual Exhaust Stacks, Armored Long-Nose Tractor Cab & Supercharged Blower Hood
    for st_x in (74, 78):
        c.hspan(st_x, st_x + 2, 3, kuro[1])
        c.put(st_x + 2, 2, steel[4])
        c.hspan(st_x - 1, st_x + 1, 4, kuro[2])
        for y in range(5, 46):
            c.put(st_x - 1, y, steel[0])
            hole = 14 <= y <= 35 and (y % 3 == 0)
            c.put(st_x, y, kuro[0] if hole else (steel[6] if 14 <= y <= 35 else (steel[5] if y > 8 else kuro[2])))
            c.put(st_x + 1, y, aka[4] if hole else (steel[4] if 14 <= y <= 35 else (aka[3] if y > 36 else steel[3])))
            c.put(st_x + 2, y, steel[1])
    for y in range(12, 20):
        x_end = 96 + (y - 12) // 2
        for x in range(81, x_end + 1):
            if y == 12 or x in (81, x_end):
                c.put(x, y, steel[1])
            else:
                c.put(x, y, (ibushi[6] if x % 5 != 0 else steel[5]) if y <= 14 else (steel[4] if hnoise(x, y, 140) < 165 else aka[3]))
    c.hspan(84, 89, 10, steel[6])
    c.put(89, 9, steel[5])
    c.put(85, 11, steel[3])
    c.put(88, 11, steel[3])
    for lx in (92, 95):
        c.fill_rect(lx, 9, lx + 1, 11, kuro[1])
        c.put(lx + 1, 10, white[6])
        c.put(lx, 10, glass[5])
    for y in range(20, 45):
        w_front = min(103, 98 + (y - 19) // 2)
        for x in range(81, w_front + 1):
            if x == 81 or y == 44:
                c.put(x, y, steel[0])
            elif 83 <= x <= 93 and 21 <= y <= 28:
                if x in (83, 93) or y in (21, 28):
                    c.put(x, y, kuro[0])
                else:
                    c.put(x, y, steel[4] if x in (86, 90) else (glass[5] if (x + y) % 5 == 0 else glass[1]))
            elif x >= 95 and 20 <= y <= 28:
                c.put(x, y, glass[6] if y in (22, 23) and x < w_front else glass[2])
            else:
                is_door_rust = hnoise(x, y, 151) > 192 or (y > 35 and x < 88)
                c.put(x, y, aka[3] if is_door_rust else (steel[3] if y < 33 else ibushi[2]))
    c.hspan(85, 88, 31, steel[6])
    for y in range(21, 28):
        for x in range(101, 109):
            if x in (101, 108) or y == 21:
                c.put(x, y, kuro[1])
            elif x >= 106 and 22 <= y <= 25:
                c.put(x, y, red[3] if y % 2 == 0 else ink[0])
            else:
                c.put(x, y, steel[6] if y <= 23 else steel[4])
    for y in range(27, 45):
        for x in range(96, 116):
            if y == 27 or x == 115:
                c.put(x, y, steel[1])
            elif y <= 30:
                c.put(x, y, ibushi[6] if x < 111 else aka[4])
            elif 100 <= x <= 111 and 33 <= y <= 38:
                c.put(x, y, ink[0] if x % 2 == 0 else steel[4])
            elif x >= 112 and 31 <= y <= 41:
                c.put(x, y, (white[6] if y == 33 else yel[5]) if (32 <= y <= 35 and x >= 113) else (steel[5] if y % 2 == 0 else kuro[0]))
            else:
                c.put(x, y, aka[3] if (x + y) % 7 == 0 else steel[3])

    # 4) Spiked Cow-Catcher Locomotive Ram Bumper & Four Heavy Knobby Truck Wheels
    for y in range(35, 56):
        x_front = 116 + int(round(8.0 * ((y - 35) / 20.0)))
        for x in range(112, x_front + 1):
            if x in (112, x_front) or y in (35, 55):
                c.put(x, y, kuro[0])
            elif x >= x_front - 2:
                c.put(x, y, yel[4] if ((x + y) // 2) % 2 == 0 else kuro[1])
            else:
                c.put(x, y, steel[5] if (y - 35) % 4 == 0 else (steel[2] if (x + y) % 3 else aka[2]))
    for sp_y, sp_len in ((39, 4), (44, 5), (49, 5), (53, 4)):
        base_x = 116 + int(round(8.0 * ((sp_y - 35) / 20.0)))
        for dx in range(1, sp_len + 1):
            px = min(127, base_x + dx)
            c.put(px, sp_y, white[5] if dx == sp_len else steel[5])
            if dx < sp_len:
                c.put(px, sp_y + 1, aka[3] if dx == 1 else steel[2])
    for wcx in (22, 39, 86, 106):
        wcy = 49
        for dx in range(-9, 10):
            fy = wcy - int(round(math.sqrt(max(0.0, 86.0 - dx * dx))))
            c.put(wcx + dx, fy - 1, kuro[0])
            c.put(wcx + dx, fy, steel[5] if dx % 3 == 0 else ibushi[3])
        for dy in range(-7, 8):
            for dx in range(-7, 8):
                r = math.hypot(dx, dy)
                if r <= 7.4:
                    px, py = wcx + dx, wcy + dy
                    if r >= 6.2:
                        c.put(px, py, kuro[0] if ((dx + dy * 2) % 3 == 0) else kuro[2])
                    elif r >= 4.2:
                        c.put(px, py, kuro[1] if dy > 0 else kuro[3])
                    elif r >= 3.1:
                        c.put(px, py, steel[1] if (dx + dy) % 2 else steel[4])
                    elif r <= 1.3:
                        c.put(px, py, white[5] if dx <= 0 and dy <= 0 else aka[4])
                    else:
                        c.put(px, py, steel[5] if dy <= 0 else steel[2])

    return c


# =============================================================================
# 2. wl-f18-veh-rail-pump-handcar.png (4x3 = 64x48 px, vehicle)
#    Survivor Seesaw Rail-Pump Handcar on rusted steel rail section with
#    olive-drab ammo crate & glowing storm lantern.
# =============================================================================


def build_rail_pump_handcar(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 48)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    stone = pal["stone"]
    asph = pal["asphalt"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    fwood = pal["floorwood"]
    cedar = pal["cedar"]
    aka = pal["aka"]
    red = pal["red"]
    brick = pal["brick"]
    cha = pal["cha"]
    midori = pal["midori"]
    moss = pal["moss"]
    white = pal["white"]

    # 1) Crushed Slag Ballast Bed & Contact Shadow (x=1..62, y=31..46)
    for y in range(31, 47):
        inset = 2 if y in (31, 46) else (1 if y in (32, 45) else 0)
        for x in range(1 + inset, 63 - inset):
            hn = hnoise(x, y, 201)
            if y in (31, 46) or x in (1 + inset, 62 - inset):
                c.put(x, y, asph[1])
            elif 12 <= x <= 52 and 34 <= y <= 43:
                # Deep under-car shadow cast onto track ballast
                c.put(x, y, ink[0] if hn < 180 else asph[0])
            else:
                # Angular crushed cold granite/slag ballast stones
                cluster = hnoise(x // 2, y // 2, 203)
                if cluster < 80:
                    c.put(x, y, stone[1])
                elif cluster < 165:
                    c.put(x, y, asph[2] if hn < 140 else stone[2])
                else:
                    c.put(x, y, stone[3] if hn < 160 else asph[3])

    # 2) Eight 3/4 Creosote Timber Railroad Ties (angled subtly for 3/4 perspective)
    for tx_base in (4, 11, 18, 25, 32, 39, 46, 53):
        for y in range(31, 46):
            skew = (y - 38) // 4
            for dx in range(0, 4):
                px = tx_base + dx + skew
                if 1 <= px <= 62:
                    under_car = (13 <= px <= 50 and 33 <= y <= 41)
                    if dx in (0, 3) or y in (31, 45):
                        c.put(px, y, dwood[0])
                    elif under_car:
                        c.put(px, y, dwood[1] if dx == 2 else dwood[2])
                    else:
                        grain = hnoise(px, y, 209)
                        c.put(px, y, wood[3] if (dx == 1 and grain < 170) else wood[2])
        # Rusted iron tie-plates & rail spikes clamping rails to each tie
        for ry_p in (33, 42):
            c.put(tx_base, ry_p, aka[2])
            c.put(tx_base + 3, ry_p, steel[2])

    # 3) Rusted Parallel 3/4 Steel Rails (Far North Rail y=32..34, Near South Rail y=41..44)
    for x in range(0, 64):
        hn = hnoise(x, 33, 215)
        # Far (north) rail: gleaming cold steel running top + oxidized rust web
        c.put(x, 32, steel[5] if hn < 190 else ibushi[6])
        c.put(x, 33, aka[3] if hn < 165 else brick[2])
        c.put(x, 34, kuro[0])
        # Near (south) foreground rail: crisp 3/4 rail crown, rusted web, dark base flange
        c.put(x, 41, steel[6] if x % 9 != 0 else ibushi[7])
        c.put(x, 42, steel[4] if hn < 130 else aka[4])
        c.put(x, 43, aka[2] if hn < 175 else brick[1])
        c.put(x, 44, kuro[1] if x % 7 == 0 else kuro[0])

    # Far-side flanged iron wheel tops peeking above far rail (cx=19, 45, y=28..32)
    for fwx in (19, 45):
        for dy in range(-4, 1):
            for dx in range(-4, 5):
                r = math.hypot(dx, dy)
                if r <= 4.3:
                    c.put(fwx + dx, 32 + dy, steel[4] if r >= 3.2 else kuro[1])

    # 4) 3/4 Weathered Timber & Riveted Scrap-Steel Handcar Platform Deck (x=9..54, y=22..36)
    for y in range(22, 36):
        for x in range(9, 55):
            hn = hnoise(x, y, 222)
            if y == 22 or x in (9, 54):
                c.put(x, y, dwood[0])
            elif y <= 30:
                # Visible 3/4 planked deck surface (transverse oak/ash boards every 4px)
                board_seam = ((x - 10) % 4 == 0)
                if board_seam:
                    c.put(x, y, dwood[2])
                elif y == 23:
                    c.put(x, y, cedar[4] if hn < 165 else fwood[3])
                else:
                    c.put(x, y, wood[4] if hn < 145 else (fwood[2] if hn < 210 else wood[3]))
            elif y == 31:
                # Bolted gunmetal steel side channel sill top highlight
                c.put(x, y, steel[5] if x % 5 == 1 else steel[4])
            elif y <= 34:
                # Riveted rusted-steel side sill frame & corner reinforcement plates
                is_bracket = x < 15 or x > 48 or (28 <= x <= 35)
                if is_bracket and y == 33 and x % 3 == 0:
                    c.put(x, y, steel[6])  # bright rivet
                elif is_bracket:
                    c.put(x, y, steel[2] if hn < 160 else aka[2])
                else:
                    c.put(x, y, aka[3] if hn > 175 else steel[1])
            else:
                c.put(x, y, kuro[0])

    # Front & rear forged-iron push/coupler grab bars (x=6..9 and x=54..57, y=27..33)
    for gx0, gx1 in ((6, 9), (54, 57)):
        c.hspan(gx0, gx1, 28, steel[5])
        c.hspan(gx0, gx1, 32, steel[2])
        c.vspan(gx0 if gx0 == 6 else gx1, 28, 32, steel[4])

    # Exposed undercarriage spur-gear box & crank rod between axles (x=28..35, y=34..39)
    for y in range(34, 40):
        for x in range(28, 36):
            if x in (28, 35) or y == 39:
                c.put(x, y, kuro[0])
            elif (x + y) % 2 == 0:
                c.put(x, y, cha[4] if 30 <= x <= 33 else steel[4])  # greased brass/steel gear teeth
            else:
                c.put(x, y, steel[1])

    # 5) Foreground Spoked Flanged Cast-Iron Rail Wheels Riding on Near Rail (cx=18, 45, cy=38)
    for wcx in (18, 45):
        wcy = 38
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                r = math.hypot(dx, dy)
                if r <= 5.4:
                    px, py = wcx + dx, wcy + dy
                    if r >= 4.3:
                        # Bright cold-steel flanged wheel rim riding rail head
                        c.put(px, py, steel[6] if dy <= 0 else steel[3])
                    elif r >= 3.4:
                        c.put(px, py, aka[3] if (dx + dy) % 3 == 0 else steel[2])
                    elif r <= 1.4:
                        # Greased axle journal box
                        c.put(px, py, steel[5] if dy <= 0 else kuro[1])
                    else:
                        # 4 cast-iron spokes + dark cut-through gaps
                        spoke = (dx == 0 or dy == 0 or abs(dx) == abs(dy))
                        c.put(px, py, (aka[3] if dy > 0 else steel[4]) if spoke else ink[0])

    # 6) Survivor Props on Deck: Olive-Drab Ammo Crate (left) & Glowing Storm Lantern (right)
    # Military olive-drab ammo crate + rolled canvas tarp on rear-left deck (x=11..23, y=15..27)
    for y in range(15, 28):
        for x in range(11, 24):
            if x in (11, 23) or y in (15, 27):
                c.put(x, y, midori[0])
            elif y <= 18:
                # 3/4 ammo box lid top with reinforced slat ribs
                c.put(x, y, midori[5] if (y == 16 or x % 4 == 1) else midori[4])
            elif y == 19:
                c.put(x, y, midori[1])  # lid overhang seam
            elif x in (13, 21) and y in (20, 21):
                c.put(x, y, steel[5])   # steel toggle latches
            else:
                c.put(x, y, midori[3] if hnoise(x, y, 240) < 170 else moss[2])
    # Rope handle on crate front
    c.hspan(15, 19, 23, cha[5])
    c.hspan(15, 19, 24, dwood[1])

    # Vertical iron brake lever on right deck (x=49..51, y=13..28)
    c.vspan(50, 14, 28, steel[4])
    c.vspan(49, 15, 28, steel[1])
    c.hspan(49, 52, 13, red[3])  # red-painted brake grip

    # Lit Caged Storm Lantern on front-right deck corner (x=39..45, y=17..28)
    c.hspan(40, 44, 17, steel[3])  # wire bail handle top
    c.hspan(39, 45, 18, aka[2])    # rusted lantern ventilator cap
    c.hspan(40, 44, 19, steel[4])
    for ly in range(20, 26):
        c.put(39, ly, kuro[1])
        c.put(45, ly, kuro[1])
        for lx in range(40, 45):
            dist_f = math.hypot(lx - 42.0, ly - 22.5)
            if dist_f <= 1.2:
                c.put(lx, ly, white[6])  # bright lantern wick core
            elif dist_f <= 2.2:
                c.put(lx, ly, aka[7] if ly <= 22 else red[5])
            else:
                c.put(lx, ly, red[3])
    # Rusted fount base of storm lantern + subtle warm bounce on adjacent deck planks
    c.fill_rect(39, 26, 45, 27, aka[3])
    c.hspan(40, 44, 26, red[4])
    c.put(38, 27, cha[5])
    c.put(46, 27, cha[5])

    # 7) Central Cast-Iron A-Frame Walking-Beam Tower & Seesaw Pump Handle (x=13..49, y=4..29)
    # Bolted gunmetal A-frame stanchion straddling center of platform (x=26..37, y=11..29)
    for step in range(18):
        py = 11 + step
        lx = 30 - (step * 4) // 17
        rx = 33 + (step * 4) // 17
        c.put(lx - 1, py, kuro[0])
        c.put(lx, py, steel[5] if step % 4 == 1 else steel[4])
        c.put(lx + 1, py, aka[3] if step > 10 else steel[2])
        c.put(rx - 1, py, steel[3])
        c.put(rx, py, steel[2] if step % 4 != 1 else steel[5])
        c.put(rx + 1, py, kuro[0])
        if step in (6, 12):
            c.hspan(lx + 1, rx - 1, py, steel[3])
            c.hspan(lx + 1, rx - 1, py + 1, kuro[1])

    # Vertical pump connecting rod plunging from right side of rocker beam into deck gear slot (x=36..37, y=14..28)
    c.vspan(36, 14, 28, steel[5])
    c.vspan(37, 14, 28, steel[1])

    # Tilted forged-steel seesaw walking beam (high on left x=16, y=7 -> pivot x=31..32, y=11 -> low on right x=46, y=15)
    for x in range(16, 47):
        by = int(round(7.0 + (x - 16) * (8.0 / 30.0)))
        c.put(x, by - 1, steel[1])
        c.put(x, by, steel[6] if x % 5 != 0 else ibushi[5])
        c.put(x, by + 1, aka[3] if 24 <= x <= 39 else steel[3])
        c.put(x, by + 2, kuro[0])

    # Central brass/steel trunnion pivot bearing cap at (31..32, 10..12)
    c.fill_rect(30, 10, 33, 12, steel[2])
    c.fill_rect(31, 10, 32, 11, cha[6])

    # Twin 3/4 Transverse Wooden T-Bar Pump Handles at Left (x=13..18, y=4..9) & Right (x=44..49, y=13..18)
    for hx0, hy0 in ((13, 4), (44, 13)):
        # Angled ash-wood double-hand grip bar in 3/4 perspective
        for k in range(6):
            px, py = hx0 + k, hy0 + (k // 2)
            c.put(px, py - 1, dwood[0])
            c.put(px, py, cedar[5] if k in (1, 4) else fwood[4])
            c.put(px, py + 1, wood[2])
            c.put(px, py + 2, dwood[0])
        # Central iron socket collar clamping wooden handle to walking beam
        c.fill_rect(hx0 + 2, hy0 + 1, hx0 + 3, hy0 + 2, steel[5])

    return c


# =============================================================================
# 3. wl-f18-veh-scrap-chopper-trike.png (4x2 = 64x32 px, vehicle)
#    Heavy Post-Apocalyptic Welded-Frame Three-Wheel Raider Trike with knobby
#    rear tires, twin chrome pipes & stitched scavenger saddlebags.
# =============================================================================


def build_scrap_chopper_trike(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 32)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    asph = pal["asphalt"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    aka = pal["aka"]
    red = pal["red"]
    brick = pal["brick"]
    cha = pal["cha"]
    yel = pal["yellow"]
    glass = pal["glass"]
    white = pal["white"]

    # 1) Ground Contact Shadow Anchoring Wide Rear Dual-Wheel Track & Raked Front Wheel (x=4..60, y=25..30)
    for y in range(25, 31):
        for x in range(5, 60):
            in_rear = 5 <= x <= 26 and 25 <= y <= 30
            in_mid = 24 <= x <= 46 and 26 <= y <= 29
            in_front = 45 <= x <= 60 and 26 <= y <= 30
            if in_rear or in_mid or in_front:
                edge = (y == 30) or (x in (5, 59)) or (y == 25 and x <= 26)
                c.put(x, y, asph[1] if edge else (ink[0] if y <= 28 else kuro[0]))

    # 2) Far (North) Oversized Knobby Rear Tire Peeking in 3/4 Depth (cx=18, cy=16, r=6.2)
    for dy in range(-6, 6):
        for dx in range(-6, 7):
            r = math.hypot(dx, dy)
            if r <= 6.3:
                px, py = 18 + dx, 16 + dy
                if r >= 5.0:
                    lug = ((dx * 2 + dy) % 3 == 0)
                    c.put(px, py, kuro[0] if lug else kuro[2])
                elif r >= 3.2:
                    c.put(px, py, kuro[1])
                else:
                    c.put(px, py, steel[2])
    # Far rear rusted mudguard lip & strapped oxidized-red jerrycan on rear rack (x=7..16, y=7..15)
    for x in range(11, 23):
        c.put(x, 9, aka[3] if x % 2 else steel[3])
    for y in range(7, 15):
        for x in range(7, 13):
            if x in (7, 12) or y in (7, 14):
                c.put(x, y, brick[0])
            elif x in (9, 10) and 9 <= y <= 12:
                c.put(x, y, red[1])  # stamped X-rib recess on jerrycan
            else:
                c.put(x, y, red[4] if y <= 9 else red[2])
    c.put(10, 6, steel[5])  # jerrycan spout cap

    # 3) Welded Tubular Rebar Trike Cradle Frame & Exposed Air-Cooled V-Twin Engine (x=22..45, y=9..25)
    # Lower frame rails + welded diagonal gussets
    c.hspan(20, 42, 23, steel[2])
    c.hspan(20, 42, 24, kuro[0])
    c.line(25, 13, 41, 9, steel[3])
    c.line(39, 9, 43, 22, steel[2])

    # V-Twin finned engine cylinders (rear cylinder x=28..33, front cylinder x=34..39, y=14..22)
    for cyl_x0, cyl_y0 in ((28, 14), (34, 13)):
        for dy in range(0, 7):
            py = cyl_y0 + dy
            fin = (dy % 2 == 0)
            for dx in range(0, 5):
                px = cyl_x0 + dx
                if dx in (0, 4):
                    c.put(px, py, kuro[1])
                else:
                    c.put(px, py, steel[6] if (fin and dx == 2) else (steel[4] if fin else kuro[1]))
        # Chrome rocker box cover atop each cylinder head
        c.hspan(cyl_x0 + 1, cyl_x0 + 3, cyl_y0 - 1, white[5])
    # Crankcase & primary chain drive cover (x=26..37, y=20..24)
    for y in range(20, 25):
        for x in range(26, 38):
            if y in (20, 24) or x in (26, 37):
                c.put(x, y, kuro[0])
            else:
                c.put(x, y, steel[5] if (x in (29, 34) and y == 22) else steel[3])
    # Round chrome air-cleaner pod at V-twin center (33, 16)
    c.disc(33, 16, 1.8, steel[6])
    c.put(33, 16, aka[3])

    # 4) Riveted Rusted-Scallop Teardrop Fuel Tank & Spiked Sissy-Bar Saddle (x=20..42, y=5..16)
    # Tall welded rebar sissy-bar backrest behind rider seat (x=20..22, y=4..15)
    c.vspan(20, 5, 15, steel[1])
    c.vspan(21, 4, 15, steel[5])
    c.put(21, 3, white[5])  # sharpened sissy-bar spike finial

    # Stepped weathered leather chopper saddle (x=21..30, y=11..16)
    for y in range(11, 17):
        x_start = 21 if y <= 13 else 23
        x_stop = 26 if y == 11 else 30
        for x in range(x_start, x_stop + 1):
            if y in (11, 16) or x in (x_start, x_stop):
                c.put(x, y, dwood[0])
            elif y == 12:
                c.put(x, y, cedar[4])
            else:
                c.put(x, y, wood[3] if (x + y) % 2 == 0 else wood[2])

    # Teardrop armored fuel tank (x=31..42, y=8..14)
    for y in range(8, 15):
        for x in range(31, 43):
            dx = (x - 36.8) / 5.8
            dy = (y - 11.2) / 3.4
            if dx * dx + dy * dy <= 1.05:
                if dy < -0.55 or dy > 0.65 or abs(dx) > 0.85:
                    c.put(x, y, kuro[0])
                elif dy < -0.15:
                    c.put(x, y, ibushi[7] if x in (35, 36, 37) else steel[5])
                elif 33 <= x <= 39 and 10 <= y <= 12:
                    # Oxidized crimson-rust Raider scallop stripe (zero text!)
                    c.put(x, y, red[4] if y == 10 else aka[3])
                else:
                    c.put(x, y, steel[3])
    c.put(36, 8, white[6])  # chrome filler cap

    # 5) Spiked Rear Fender, Stitched Scavenger Saddlebag & Twin Upswept Chrome Exhaust Pipes!
    # Spiked sheet-metal rear fender arch over near rear wheel (x=6..22, y=13..18)
    for dx in range(-8, 9):
        fy = 22 - int(round(math.sqrt(max(0.0, 68.0 - dx * dx))))
        fx = 14 + dx
        c.put(fx, fy - 1, kuro[0])
        c.put(fx, fy, ibushi[5] if abs(dx) <= 3 else aka[3])
        c.put(fx, fy + 1, steel[2])
        if dx in (-6, -2, 2):
            c.put(fx, fy - 2, steel[6])  # fender ridge spikes!

    # Foreground Oversized Knobby Raider Rear Tire (cx=14, cy=22, r=6.8)
    for dy in range(-7, 7):
        for dx in range(-7, 8):
            r = math.hypot(dx, dy)
            if r <= 6.9:
                px, py = 14 + dx, 22 + dy
                if r >= 5.5:
                    lug = ((dx + dy * 2) % 3 == 0)
                    c.put(px, py, kuro[0] if lug else kuro[3])
                elif r >= 3.7:
                    c.put(px, py, kuro[1] if dy > 0 else kuro[2])
                elif r >= 2.5:
                    c.put(px, py, steel[5] if (dx + dy) % 2 == 0 else steel[2])
                elif r <= 1.2:
                    c.put(px, py, white[5] if dx <= 0 else aka[4])
                else:
                    c.put(px, py, steel[4] if dy <= 0 else steel[1])

    # Stitched scavenger leather saddlebag + brass/steel buckles slung at x=16..24, y=13..20
    for y in range(13, 21):
        for x in range(16, 25):
            if x in (16, 24) or y in (13, 20):
                c.put(x, y, dwood[0])
            elif y == 14:
                c.put(x, y, cha[5] if x % 2 == 0 else wood[4])  # whip-stitched flap top
            elif x in (18, 22) and y in (16, 17):
                c.put(x, y, steel[6] if y == 16 else cha[6])      # twin strap buckles
            elif y == 16:
                c.put(x, y, dwood[1])                            # flap shadow line
            else:
                c.put(x, y, wood[3] if hnoise(x, y, 330) < 160 else cha[3])

    # Twin Upswept Chrome Exhaust Pipes sweeping from V-twin headers up past rear fender (x=2..38, y=7..25)
    # Header curves from cylinders down to collector at x=25..37, y=21..25, then upswept twin megaphones x=2..25
    c.line(37, 17, 33, 24, aka[4])
    c.line(30, 18, 26, 24, aka[4])
    c.hspan(22, 33, 24, steel[5])
    c.hspan(22, 33, 25, kuro[1])
    for pipe_idx, y_off in enumerate((0, 3)):
        for step in range(20):
            px = 22 - step
            py = 23 - (step * 14) // 19 - y_off
            c.put(px, py - 1, kuro[1])
            c.put(px, py, white[6] if step % 4 == 1 else steel[6])  # bright cold-chrome gleam
            c.put(px, py + 1, steel[3] if step < 15 else kuro[2])
        # Slash-cut blackened muffler mouth at pipe tips (x=2..3)
        tip_y = 9 - y_off
        c.put(2, tip_y, ink[0])
        c.put(3, tip_y - 1, steel[5])

    # 6) Long Raked Girder Chopper Forks, Ape-Hanger Bars, Caged Headlight & Front Wheel (x=37..60, y=3..28)
    # Raked front wheel (cx=53, cy=22, r=5.8) — drawn BEFORE fork blades so girder forks overlap cleanly!
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            r = math.hypot(dx, dy)
            if r <= 5.9:
                px, py = 53 + dx, 22 + dy
                if r >= 4.6:
                    lug = ((dx - dy) % 3 == 0)
                    c.put(px, py, kuro[0] if lug else kuro[2])
                elif r >= 3.2:
                    c.put(px, py, steel[5] if (dx + dy) % 2 == 0 else ink[0])  # drilled disc rotor + spokes
                elif r <= 1.2:
                    c.put(px, py, white[5])
                else:
                    c.put(px, py, steel[3])

    # Bleached-hazard front mudguard hugger + forward rebar tusk spike
    for dx in range(-5, 4):
        fy = 22 - int(round(math.sqrt(max(0.0, 38.0 - dx * dx))))
        c.put(53 + dx, fy, yel[4] if dx % 2 == 0 else kuro[1])
    c.hspan(58, 61, 22, steel[5])
    c.put(62, 22, white[6])  # front axle spike

    # Twin raked steel girder fork legs from steering head (41, 8) down to front hub (53, 22)
    for t_f in range(15):
        fx = 41 + (t_f * 12) // 14
        fy = 8 + t_f
        c.put(fx - 1, fy, kuro[1])
        c.put(fx, fy, steel[6] if t_f % 3 != 0 else steel[4])
        c.put(fx + 1, fy, ibushi[4])
        c.put(fx + 2, fy, steel[1])

    # High welded handlebars + hand-guard & caged round headlight (x=37..47, y=3..11)
    c.line(41, 8, 39, 4, steel[5])
    c.line(40, 8, 38, 4, steel[2])
    c.hspan(36, 40, 3, dwood[1])  # wrapped grip + clutch lever
    c.put(37, 2, steel[6])        # round bar-end mirror glint
    # Caged cyclops headlight at (44..47, 7..10)
    c.fill_rect(43, 7, 46, 10, kuro[1])
    c.put(45, 8, glass[5])
    c.put(46, 8, white[6])
    c.put(46, 9, yel[5])

    return c


# =============================================================================
# 4. wl-f18-str-collapsed-overpass-pillar.png (6x5 = 96x80 px, structure)
#    Shattered Pre-War Concrete Highway Overpass Pier — exposed twisted rebar
#    rods, cracked asphalt deck slab & hanging road-arrow hazard sign
#    (arrow only, ZERO text!).
# =============================================================================


def build_collapsed_overpass_pillar(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(96, 80)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    conc = pal["concrete"]
    pave = pal["pavement"]
    asph = pal["asphalt"]
    tarmac = pal["tarmac"]
    stone = pal["stone"]
    cwhite = pal["coolwhite"]
    white = pal["white"]
    aka = pal["aka"]
    red = pal["red"]
    brick = pal["brick"]
    cha = pal["cha"]
    yel = pal["yellow"]
    moss = pal["moss"]
    teal = pal["teal"]
    fol = pal["foliage"]

    # 1) Sprawling Crushed-Concrete Rubble Apron & Ground Contact Shadow (x=6..90, y=59..78)
    for y in range(59, 79):
        for x in range(6, 91):
            dx = (x - 48.0) / 41.0
            dy = (y - 69.5) / 9.2
            wobble = (hnoise(x // 3, y // 2, 401) - 128) / 520.0
            r2 = dx * dx + dy * dy + wobble
            if r2 <= 1.02:
                if r2 >= 0.86 or y >= 77:
                    c.put(x, y, asph[1] if y == 78 else ink[0])
                elif y >= 74:
                    c.put(x, y, kuro[1] if hnoise(x, y, 402) < 170 else pave[0])
                else:
                    # Fractured fallen concrete & asphalt chunks around pier base
                    chunk = hnoise(x // 4, y // 3, 405)
                    hn = hnoise(x, y, 406)
                    if chunk > 205:
                        c.put(x, y, asph[2] if hn < 160 else asph[3])  # fallen road tarmac chunk
                    elif chunk < 55 and y > 65:
                        c.put(x, y, moss[2] if hn < 150 else moss[1])  # dry wasteland lichen tuft
                    else:
                        c.put(x, y, conc[3] if (hn < 120 and y < 68) else (pave[2] if hn < 195 else stone[1]))

    # Distinct angular fallen concrete slab blocks & jutting rebar stubs in foreground rubble
    for bx0, by0, bw, bh in ((13, 65, 11, 7), (25, 69, 9, 6), (62, 68, 12, 7), (74, 63, 10, 7)):
        for y in range(by0, by0 + bh):
            for x in range(bx0, bx0 + bw):
                if x in (bx0, bx0 + bw - 1) or y == by0 + bh - 1:
                    c.put(x, y, pave[0])
                elif y <= by0 + 1:
                    c.put(x, y, conc[5] if x < bx0 + bw - 3 else conc[4])
                else:
                    c.put(x, y, conc[2] if x < bx0 + bw // 2 else pave[1])
        # Rusted rebar tail poking out of fallen concrete block
        c.line(bx0 + bw, by0 + 2, bx0 + bw + 3, by0, aka[3])
        c.put(bx0 + bw + 3, by0, aka[5])

    # 2) Heavy Hammerhead Reinforced-Concrete Pier Column & Flared Crosshead Bent (x=18..77, y=28..72)
    for y in range(28, 73):
        if y < 41:
            # T-shaped flared hammerhead crosshead beam supporting deck girders
            t_cap = (41 - y) / 13.0
            half_w = int(round(16.0 + 14.0 * t_cap))
        else:
            # Slightly battered reinforced-concrete pier shaft (x=31..64)
            half_w = 16 + (y - 41) // 16
        lx, rx = 48 - half_w, 47 + half_w

        for x in range(lx, rx + 1):
            hn = hnoise(x, y, 412)
            if x in (lx, rx) or y == 72:
                c.put(x, y, pave[0])
            elif y <= 31:
                # Deep cast shadow under overhanging highway deck slab!
                c.put(x, y, ink[0] if y <= 29 else pave[0])
            elif x <= lx + 2:
                # Top-left sunlit concrete bevel
                c.put(x, y, conc[4] if hn < 175 else conc[5])
            elif x >= rx - 3:
                # Right-side shaded concrete bevel
                c.put(x, y, pave[1] if hn < 170 else conc[0])
            else:
                # Vertical architectural form-tie grooves & concrete lift seams
                flute = (x in (38, 39, 56, 57) and y >= 41)
                lift_seam = ((y - 34) % 9 == 0)
                if flute or lift_seam:
                    c.put(x, y, pave[1])
                else:
                    c.put(x, y, conc[3] if (x < 48 and hn < 175) else (conc[2] if hn < 165 else pave[3]))

    # Elastomeric steel girder bearing pads atop hammerhead crosshead (x=23..30, 44..51, 65..72, y=27..30)
    for pad_x in (23, 44, 65):
        c.fill_rect(pad_x, 27, pad_x + 7, 30, kuro[1])
        c.hspan(pad_x + 1, pad_x + 6, 28, steel[4])
        # Rust weep streaks dripping down concrete pier from steel bearings
        for ry_s in range(31, 44):
            if hnoise(pad_x, ry_s, 419) < 165:
                c.put(pad_x + 3, ry_s, aka[2] if ry_s > 36 else aka[3])

    # Deep Spalled Concrete Crater on Pier Shaft Exposing Internal Rusted Rebar Cage! (x=35..46, y=46..61)
    for y in range(46, 62):
        for x in range(35, 47):
            dist = abs(x - 40.5) / 5.8 + abs(y - 53.5) / 7.8 + (hnoise(x, y, 425) - 128) / 380.0
            if dist <= 1.0:
                if dist > 0.78:
                    c.put(x, y, conc[4] if (x < 40 and y < 53) else pave[0])  # fractured concrete rim
                elif x in (37, 40, 43) or y in (49, 53, 57):
                    # Exposed oxidized-rust internal grid rebar cage!
                    c.put(x, y, aka[4] if (x in (37, 40, 43) and y % 2 == 0) else brick[2])
                else:
                    c.put(x, y, ink[0])
    # Branching seismic crack running from spall crater toward right pier edge
    c.line(45, 55, 53, 59, pave[0])
    c.line(53, 59, 59, 66, ink[0])

    # Small diamond pre-war hazard reflector mounted on lower left pier (cx=35, cy=64, zero text!)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 2:
                c.put(35 + dx, 64 + dy, kuro[0] if abs(dx) + abs(dy) == 2 else (yel[5] if (dx + dy) % 2 == 0 else cha[5]))

    # 3) Shattered 3/4 Pre-War Highway Overpass Deck Slab (x=6..89, y=4..29)
    # Jagged sheared-off collapse profiles on left (x=7..16) and right (x=79..88)
    for y in range(5, 29):
        jag_l = 9 + int(round(3.5 * math.sin(y * 0.65))) + (y - 5) // 6
        jag_r = 87 - int(round(3.8 * math.cos(y * 0.58))) - (28 - y) // 7

        for x in range(jag_l, jag_r + 1):
            hn = hnoise(x, y, 435)
            if y <= 9:
                # Crumbling North Concrete Jersey Barrier Parapet along back edge of highway deck!
                gap = (38 <= x <= 45) or (x > 76)  # smashed gap in north barrier
                if gap and y <= 7:
                    continue
                if y == 5 or x in (jag_l, jag_r) or (gap and y == 8):
                    c.put(x, y, pave[1])
                elif y == 6:
                    c.put(x, y, conc[6] if hn < 180 else conc[5])
                else:
                    c.put(x, y, conc[4] if hn < 165 else conc[3])
            elif y <= 21:
                # Visible 3/4 Cracked Pre-War Asphalt Roadway Surface (y=10..21)
                if x in (jag_l, jag_r):
                    c.put(x, y, asph[0])
                elif y in (15, 16) and ((x - 14) % 14 < 8) and 16 <= x <= 78:
                    # Faded dashed white pre-war lane divider line (pure dashes, ZERO text!)
                    c.put(x, y, cwhite[4] if (y == 15 and hn < 180) else cwhite[2])
                elif y == 11 and 14 <= x <= 80:
                    # Faded north shoulder line
                    c.put(x, y, cwhite[1] if hn < 170 else tarmac[4])
                else:
                    c.put(x, y, tarmac[3] if hn < 115 else (asph[3] if hn < 205 else asph[2]))
            elif y == 22:
                # Torn south curb & mangled steel guardrail remnants
                c.put(x, y, steel[5] if (20 <= x <= 58 and x % 4 != 0) else conc[4])
            else:
                # Thick sheared reinforced-concrete box-girder fascia (y=23..28)
                if y == 28 or x in (jag_l, jag_r):
                    c.put(x, y, pave[0])
                elif y == 23:
                    c.put(x, y, conc[5] if hn < 170 else conc[4])
                else:
                    c.put(x, y, conc[3] if hn < 145 else (pave[2] if hn < 210 else aka[2]))

    # Deep jagged fissures across the 3/4 asphalt deck top
    c.line(24, 10, 31, 16, asph[0])
    c.line(31, 16, 28, 21, ink[0])
    c.line(63, 11, 58, 17, asph[0])
    c.line(58, 17, 65, 21, ink[0])

    # Twisted, Jagged Rusted Rebar Rods Bristling from Both Sheared Deck Ends & Broken North Barrier!
    left_rebars = (
        (10, 12, 2, 10),
        (9, 15, 1, 16),
        (11, 18, 3, 21),
        (10, 21, 2, 24),
        (12, 25, 4, 28),
        (13, 27, 6, 32),
    )
    right_rebars = (
        (85, 11, 93, 9),
        (86, 14, 94, 15),
        (85, 18, 93, 20),
        (84, 22, 92, 25),
        (85, 25, 93, 29),
        (83, 27, 90, 33),
    )
    for rx0, ry0, rx1, ry1 in (*left_rebars, *right_rebars):
        c.line(rx0, ry0, rx1, ry1, aka[3])
        c.put(rx1, ry1, aka[5])
        c.put((rx0 + rx1) // 2, (ry0 + ry1) // 2 + 1, brick[1])
    # Rebar stubs poking out of smashed north Jersey barrier gap (x=39..44, y=3..8)
    for bx in (39, 42, 44):
        c.vspan(bx, 4, 8, aka[4])
        c.put(bx + 1, 3, aka[5])

    # 4) Hanging Pre-War Highway Directional Sign Plate (x=48..75, y=31..50) — ARROW ONLY, ZERO TEXT!
    # Left rusted steel hanger bracket still bolted at x=51, y=28..34; right chain snapped at x=71, y=29..36!
    c.vspan(51, 28, 34, steel[4])
    c.vspan(52, 28, 34, kuro[1])
    c.vspan(71, 28, 31, steel[3])  # dangling broken upper chain stub under girder
    c.put(72, 32, aka[4])
    c.vspan(71, 35, 37, steel[4])  # snapped lower bracket ear on tilted sign corner

    # Tilted Highway Exit-Arrow Sign Board (tilts down 3px from left x=48 to right x=74, ZERO letters/digits!)
    for dx in range(0, 27):
        x = 48 + dx
        tilt = dx // 8  # gentle 0..3px downward tilt toward snapped right end
        y0 = 33 + tilt
        y1 = 46 + tilt
        # Cast shadow of sign onto concrete pier where overlapping (x <= 64)
        if x <= 64:
            c.put(x + 1, y1 + 1, pave[0])
        for dy in range(0, 14):
            y = y0 + dy
            hn = hnoise(x, y, 470)
            is_outer = dx in (0, 26) or dy in (0, 13)
            is_border = dx in (1, 25) or dy in (1, 12)
            if is_outer:
                c.put(x, y, kuro[1])
            elif is_border:
                # Reflective white highway sign border with occasional oxidized rust chips
                c.put(x, y, aka[3] if (dx + dy) % 11 == 0 else cwhite[5])
            else:
                # Pre-war dark highway-green enamel background (zero yellow cast, zero text!)
                c.put(x, y, aka[2] if hn > 232 else (teal[1] if hn < 155 else fol[2]))

    # Bold, Unmistakable Graphic Diagonal-Right Exit Arrow Glyph Centered on Sign (dx=6..20, dy=4..10)
    # Pure geometric arrow shaft + triangular chevron head — 100% ZERO letters, ZERO numbers!
    arrow_pixels = set()
    # Thick diagonal shaft from (dx=6, dy=5) down-right to (dx=18, dy=9)
    for s in range(13):
        ax = 6 + s
        ay = 5 + (s * 4) // 12
        for oy in (-1, 0, 1):
            arrow_pixels.add((ax, ay + oy))
    # Bold right-downward arrowhead barb at dx=14..20, dy=4..10
    for head_x in range(15, 21):
        span = 20 - head_x
        for head_y in range(9 - span - 1, 10 + 1):
            if 3 <= head_y <= 10:
                arrow_pixels.add((head_x, head_y))
    for ax, ay in arrow_pixels:
        px = 48 + ax
        py = 33 + (ax // 8) + ay
        c.put(px, py, white[6] if ay <= 7 else cwhite[4])

    return c


# =============================================================================
# 5. wl-f18-str-scrap-plank-bridge-h.png (6x3 = 96x48 px, structure)
#    Improvised Welded I-Beam, Corrugated-Sheet & Guardrail Bridge
#    (horizontal — rusted highway guardrail parapets at ry=0, 2;
#    100% opaque low-contrast passable steel/plank deck at ry=1).
# =============================================================================


def build_scrap_plank_bridge_h(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(96, 48)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    conc = pal["concrete"]
    pave = pal["pavement"]
    tarmac = pal["tarmac"]
    lane = pal["lane"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    fwood = pal["floorwood"]
    earth = pal["earth"]
    aka = pal["aka"]
    red = pal["red"]
    brick = pal["brick"]
    cha = pal["cha"]
    yel = pal["yellow"]

    # 1) North Rusted Highway W-Beam Guardrail Parapet (ry=0, y=0..15)
    # Note: y=0..2 stays mostly transparent so ry=0 cells are NOT fully_opaque -> upper + SOLID!
    post_xs = (5, 23, 41, 55, 73, 90)

    # Corrugated scrap-metal toe kick-plate & angle-iron curb along deck north edge (y=12..15)
    for x in range(0, 96):
        hn = hnoise(x, 14, 501)
        c.put(x, 12, steel[1])
        c.put(x, 13, aka[3] if (x // 4) % 3 == 1 else steel[3])
        c.put(x, 14, ibushi[4] if x % 3 == 0 else steel[2])
        c.put(x, 15, kuro[1] if hn < 180 else aka[1])  # crisp north deck curb joint

    # Double-wave W-beam steel highway guardrail spanning x=0..95, y=5..12
    for y in range(5, 13):
        for x in range(0, 96):
            hn = hnoise(x, y, 505)
            rust_patch = hnoise(x // 3, y // 2, 509) > 188
            if y in (5, 12):
                c.put(x, y, aka[1] if rust_patch else steel[1])
            elif y in (6, 9):
                # Upper & lower sunlit wave crests of W-beam highway guardrail!
                c.put(x, y, aka[5] if rust_patch else (ibushi[6] if hn < 175 else steel[5]))
            elif y == 8:
                # Deep central groove trough of W-beam guardrail
                c.put(x, y, brick[1] if rust_patch else steel[1])
            else:
                c.put(x, y, aka[3] if rust_patch else (steel[4] if hn < 155 else ibushi[3]))

    # Welded scrap-steel patch plates bolted over damaged guardrail sections (x=13..20, 61..69)
    for px0, px1 in ((13, 20), (61, 69)):
        for y in range(6, 12):
            for x in range(px0, px1 + 1):
                if x in (px0, px1) or y in (6, 11):
                    c.put(x, y, kuro[1])
                elif x in (px0 + 1, px1 - 1) and y in (7, 10):
                    c.put(x, y, steel[6])  # corner weld rivets
                else:
                    c.put(x, y, aka[4] if px0 == 13 else ibushi[5])

    # Heavy vertical I-beam guardrail stanchion posts + amber safety reflectors (y=2..15, y=0..1 stays clear!)
    for px in post_xs:
        for y in range(2, 16):
            for dx in range(-2, 3):
                x = px + dx
                if 0 <= x < 96:
                    if abs(dx) == 2 or y == 2:
                        c.put(x, y, steel[0])
                    elif y == 3:
                        c.put(x, y, ibushi[6] if dx <= 0 else steel[4])
                    elif dx == 0 and y in (7, 8):
                        # Amber/red highway post reflector tab (zero text!)
                        c.put(x, y, red[5] if y == 7 else aka[5])
                    else:
                        c.put(x, y, steel[4] if dx < 0 else (aka[3] if y > 11 else steel[2]))

    # Bleached-hazard end-marker chevrons on left & right entrance posts (x=0..4, x=91..95, y=5..12)
    for ex0, ex1 in ((0, 3), (92, 95)):
        for y in range(5, 13):
            for x in range(ex0, ex1 + 1):
                c.put(x, y, yel[4] if ((x + y) // 2) % 2 == 0 else kuro[1])

    # 2) Passable 3/4 Steel-Plate & Weathered-Plank Deck (ry=1, y=16..31)
    # CRITICAL: Every pixel in x=0..95, y=16..31 MUST have alpha=255 so bake_floor180_all puts ry=1 on lower PASS!
    # Also uses smooth low-contrast Beodeul-friendly ground ramps (`tarmac`, `wood[2..4]`, `earth[0..2]`).
    for y in range(16, 32):
        for x in range(0, 96):
            hn = hnoise(x, y, 520)
            if y == 16:
                # Subtle north gutter shadow along guardrail curb
                c.put(x, y, tarmac[0] if hn < 170 else tarmac[1])
            elif y == 31:
                # Subtle south curb line before foreground guardrail
                c.put(x, y, tarmac[0])
            elif x < 4 or x >= 92:
                # Beveled gunmetal steel approach transition ramps at left & right ends
                rib = (y % 2 == 0)
                c.put(x, y, tarmac[4] if (rib and x % 2 == 0) else tarmac[2])
            elif y in (19, 20, 21, 26, 27, 28):
                # Twin longitudinal diamond-tread steel wheel-runner plates bolted across planks!
                plate_joint = (x % 24 == 0)
                tread_glint = ((x + y * 2) % 5 == 0) and y not in (19, 28)
                if plate_joint or y in (19, 28):
                    c.put(x, y, tarmac[1])
                elif tread_glint:
                    c.put(x, y, lane[1] if hn < 160 else tarmac[5])
                else:
                    c.put(x, y, tarmac[3] if hn < 155 else tarmac[2])
            else:
                # Transverse weathered creosote bridge planks (6px board width, low-contrast step!)
                plank_id = x // 6
                in_plank = x % 6
                if in_plank == 0:
                    c.put(x, y, wood[2])  # calm plank joint (never harsh black!)
                elif in_plank in (2, 3) and y in (17, 30):
                    c.put(x, y, tarmac[3])  # recessed lag-bolt heads clamping planks
                else:
                    tone = (plank_id * 3 + (1 if hn > 160 else 0)) % 3
                    if tone == 0:
                        c.put(x, y, wood[3])
                    elif tone == 1:
                        c.put(x, y, earth[0])
                    else:
                        c.put(x, y, fwood[2] if hn < 180 else wood[4])

    # One bolted low-contrast salvaged steel patch plate covering a worn mid-span plank joint (x=43..52, y=21..26)
    for y in range(21, 27):
        for x in range(43, 53):
            if x in (43, 52) or y in (21, 26):
                c.put(x, y, tarmac[1])
            elif x in (44, 51) and y in (22, 25):
                c.put(x, y, lane[2])
            else:
                c.put(x, y, tarmac[3] if (x + y) % 3 else earth[1])

    # 3) South Foreground Highway Guardrail Parapet & Welded I-Beam Girder Truss (ry=2, y=32..47)
    # Note: Keep bottom rows y=45..47 transparent under mid-span (x=14..81) so ry=2 cells go to upper + SOLID!
    # Concrete abutment pads on left (x=0..13, y=38..47) & right (x=82..95, y=38..47)
    for ax0, ax1 in ((0, 13), (82, 95)):
        for y in range(38, 48):
            # Leave bottom corner pixel transparent so abutment cell is also upper + SOLID!
            if y == 47 and (ax0 + 3 <= x <= ax1 - 3 if False else True):
                pass
            for x in range(ax0, ax1 + 1):
                if y == 47 and x in (ax0, ax1):
                    continue
                if x in (ax0, ax1) or y == 47:
                    c.put(x, y, pave[0])
                elif y == 38:
                    c.put(x, y, conc[4])
                else:
                    joint = ((y - 38) % 4 == 0) or ((x + y // 4 * 4) % 7 == 0)
                    c.put(x, y, pave[1] if joint else (conc[2] if hnoise(x, y, 540) < 165 else pave[2]))

    # Heavy Exposed Rusted I-Beam Longitudinal Box Girder (x=0..95, y=38..43)
    for y in range(38, 44):
        for x in range(0, 96):
            hn = hnoise(x, y, 545)
            if y == 38:
                # Top I-beam flange
                c.put(x, y, steel[4] if x % 4 != 0 else aka[4])
            elif y == 43:
                # Bottom I-beam flange
                c.put(x, y, kuro[0] if x % 6 != 0 else aka[2])
            elif x % 12 == 0:
                # Vertical welded web stiffener ribs along I-beam
                c.put(x, y, steel[4])
                if x + 1 < 96:
                    c.put(x + 1, y, ink[0])
            else:
                # Oxidized rust & dark gunmetal I-beam web with rivet line at y=39
                if y == 39 and x % 3 == 1:
                    c.put(x, y, steel[5])
                else:
                    c.put(x, y, aka[2] if hn > 165 else (brick[1] if hn > 110 else steel[1]))

    # Underslung Welded Steel Warren Truss Struts Beneath Mid-Span Girder (x=14..81, y=44..45; y=46..47 transparent!)
    c.hspan(16, 79, 45, steel[2])
    for tx in range(16, 76, 10):
        c.line(tx, 43, tx + 5, 45, aka[3])
        c.line(tx + 5, 45, tx + 10, 43, steel[3])

    # Foreground Corrugated Scrap Splash Apron & W-Beam Highway Guardrail (x=0..95, y=32..38)
    for y in range(32, 39):
        for x in range(0, 96):
            hn = hnoise(x, y, 555)
            rust_fg = hnoise(x // 3, y // 2, 560) > 182
            if y == 32:
                c.put(x, y, steel[1])
            elif y in (33, 36):
                c.put(x, y, aka[5] if rust_fg else (ibushi[6] if hn < 170 else steel[5]))
            elif y == 35:
                c.put(x, y, brick[1] if rust_fg else kuro[1])
            elif y == 38:
                # Corrugated sheet skirt peeking below south guardrail
                c.put(x, y, aka[3] if (x % 3 == 0) else steel[2])
            else:
                c.put(x, y, aka[3] if rust_fg else steel[3])

    # Foreground Stanchion Posts + End Hazard Chevrons (y=32..40)
    for px in post_xs:
        for y in range(32, 41):
            for dx in range(-2, 3):
                x = px + dx
                if 0 <= x < 96:
                    if abs(dx) == 2 or y in (32, 40):
                        c.put(x, y, kuro[0])
                    elif y == 33:
                        c.put(x, y, ibushi[7] if dx <= 0 else steel[5])
                    elif dx == 0 and y == 36:
                        c.put(x, y, cha[6])  # amber safety reflector stud
                    else:
                        c.put(x, y, steel[4] if dx <= 0 else steel[2])
    for ex0, ex1 in ((0, 3), (92, 95)):
        for y in range(32, 38):
            for x in range(ex0, ex1 + 1):
                c.put(x, y, yel[4] if ((x + y) // 2) % 2 == 0 else kuro[1])

    # Final safety invariant: guarantee ry=0 & ry=2 have transparent border row while ry=1 is 100% opaque
    for rx in range(6):
        c.clear_px(rx * 16 + 8, 0)
        c.clear_px(rx * 16 + 8, 47)

    return c


# =============================================================================
# 6. wl-f18-str-hazmat-airlock-arch.png (5x4 = 80x64 px, structure)
#    Heavy Pressurized Yellow/Gunmetal Decontamination Airlock Gate with
#    rotating amber beacon domes & walkable blast doorway (rx=2, ry=2..3 clear!).
# =============================================================================


def build_hazmat_airlock_arch(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(80, 64)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    conc = pal["concrete"]
    pave = pal["pavement"]
    asph = pal["asphalt"]
    aka = pal["aka"]
    red = pal["red"]
    cha = pal["cha"]
    yel = pal["yellow"]
    green = pal["green"]
    glass = pal["glass"]
    white = pal["white"]

    # 1) Twin Flank Pressurized Gunmetal & Bunker-Concrete Bulkhead Piers
    # Left pier: x=2..31, Right pier: x=48..77 (keeping x=32..47, y=32..63 100% open & walkable!)
    for side_idx, (px0, px1) in enumerate(((2, 31), (48, 77))):
        # Ground contact shadow strictly under left & right pier bases (y=60..63)
        sx0 = 1 if side_idx == 0 else 48
        sx1 = 31 if side_idx == 0 else 78
        for sx in range(sx0, sx1 + 1):
            c.put(sx, 61, kuro[0])
            c.put(sx, 62, ink[0])
            if sx0 + 1 <= sx <= sx1 - 1:
                c.put(sx, 63, asph[1])

        # Heavy bolted gunmetal base plinth (y=56..60)
        for y in range(56, 61):
            for x in range(px0, px1 + 1):
                if x in (px0, px1) or y in (56, 60):
                    c.put(x, y, steel[0])
                elif y == 57:
                    c.put(x, y, ibushi[5] if x % 5 != 0 else yel[4])
                elif y == 58 and x % 4 == 2:
                    c.put(x, y, steel[6])  # anchor bolt heads
                else:
                    c.put(x, y, steel[2])

        # Pressurized Ribbed Gunmetal & Cold Bunker-Concrete Pier Body (y=14..55)
        for y in range(14, 56):
            for x in range(px0, px1 + 1):
                hn = hnoise(x, y, 601 + side_idx * 31)
                if x in (px0, px1):
                    c.put(x, y, steel[0])
                elif x in (px0 + 1, px0 + 2):
                    # Outer sunlit armored steel edge rib
                    c.put(x, y, ibushi[5] if side_idx == 0 else steel[4])
                elif x in (px1 - 2, px1 - 1):
                    c.put(x, y, steel[2] if side_idx == 0 else steel[1])
                elif (y - 14) % 10 == 0:
                    c.put(x, y, steel[1])  # horizontal armored bulkhead seam
                elif (y - 14) % 10 == 1:
                    c.put(x, y, ibushi[4] if hn < 170 else steel[4])
                else:
                    # Cold fallout ash-grey concrete & gunmetal armor panel with subtle rust weep
                    rust_w = (x in (px0 + 6, px1 - 6) and 24 <= y <= 40 and hn > 165)
                    c.put(x, y, aka[3] if rust_w else (conc[2] if hn < 120 else (steel[3] if hn < 205 else pave[2])))

    # 2) 3/4 Recessed Overhead Pressurized Airlock Header & HEPA Decon Manifold (x=5..74, y=3..31)
    for y in range(3, 32):
        inset = max(0, (9 - y) // 2)
        lx, rx = 5 + inset, 74 - inset
        for x in range(lx, rx + 1):
            hn = hnoise(x, y, 615)
            if x in (lx, rx) or y in (3, 31):
                c.put(x, y, steel[0])
            elif y <= 11:
                # 3/4 Sloped Top Roof Deck of Airlock Arch (cold brushed steel & concrete slab)
                if y == 4:
                    c.put(x, y, ibushi[6])
                elif 26 <= x <= 53 and 5 <= y <= 10:
                    # Central rooftop HEPA filter louver grill + stainless decon manifold pipe
                    if y in (6, 7):
                        c.put(x, y, steel[6] if x % 4 != 0 else cha[5])  # pressurized header pipe
                    else:
                        c.put(x, y, ink[0] if x % 2 == 0 else steel[4])  # HEPA intake louvers
                else:
                    c.put(x, y, ibushi[5] if hn < 165 else conc[4])
            elif y == 12:
                # Crisp bright 3/4 front cornice lip separating roof plane from vertical lintel!
                c.put(x, y, ibushi[7] if x < 55 else steel[5])
            elif y == 13:
                c.put(x, y, kuro[1])
            elif 15 <= y <= 20 and 24 <= x <= 55:
                # Upper pressurized hazmat header band (yellow/gunmetal diagonal hazard chevrons, zero text!)
                if x in (24, 55) or y in (15, 20):
                    c.put(x, y, kuro[0])
                else:
                    stripe = ((x + y) // 3) % 2 == 0
                    c.put(x, y, (cha[6] if y <= 17 else yel[4]) if stripe else kuro[1])
            elif y >= 21 and 24 <= x <= 55:
                # Heavy chamfered gunmetal blast-arch lintel spanning above open doorway
                c.put(x, y, steel[4] if y <= 24 else (steel[2] if y < 29 else kuro[1]))
            else:
                if y >= 14 and (x < 24 or x > 55):
                    continue  # preserve flank pier detailing below y=14

    # Central Hazmat Trefoil / Pressure Seal Emblem Boss on Arch Crown (cx=39..40, cy=24, zero text!)
    for dy in range(-3, 4):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 11:
                px, py = 40 + dx, 24 + dy
                if dx * dx + dy * dy >= 7:
                    c.put(px, py, kuro[0])
                elif (dx == 0 and dy <= -1) or (abs(dx) == 2 and dy >= 1):
                    c.put(px, py, kuro[1])  # 3-blade radiation/bio seal icon on yellow disc
                else:
                    c.put(px, py, cha[6] if dy <= 0 else yel[4])

    # Overhead stainless decontamination misting nozzles along arch soffit (y=29..31, strictly y<=31!)
    for nx in (34, 38, 42, 45):
        c.put(nx, 29, steel[5])
        c.put(nx, 30, white[5])
        c.put(nx, 31, glass[5])

    # 3) Twin Caged Rotating Amber Beacon Domes on Left & Right Airlock Shoulders!
    # Left beacon cx=15, Right beacon cx=64, y=2..12
    for bcx in (15, 64):
        # Heavy gunmetal mounting pedestal (y=10..12)
        c.fill_rect(bcx - 4, 10, bcx + 4, 12, steel[1])
        c.hspan(bcx - 3, bcx + 3, 10, steel[5])
        # Glowing amber polycarbonate dome + internal rotating reflector hotspot (y=4..9)
        for dy in range(-5, 1):
            py = 9 + dy
            half = 3 if dy >= -3 else (2 if dy == -4 else 1)
            for dx in range(-half, half + 1):
                px = bcx + dx
                if abs(dx) == half or dy == -5:
                    c.put(px, py, red[2])  # deep amber dome contour
                elif dx in (-1, 0) and dy in (-3, -2):
                    c.put(px, py, white[6] if dx == -1 and dy == -3 else aka[7])  # rotating hot beam!
                elif dx <= 1 and dy >= -3:
                    c.put(px, py, red[5])
                else:
                    c.put(px, py, red[4] if dy < -1 else cha[5])
        # Protective gunmetal wire guard cage ribs over beacon dome
        c.vspan(bcx - 4, 5, 9, steel[2])
        c.vspan(bcx + 4, 5, 9, steel[2])
        c.hspan(bcx - 3, bcx + 3, 3, steel[3])
        # Subtle warm amber bounce glint on immediate roof metal beside dome (localized, no overall cast!)
        c.put(bcx - 5, 11, cha[5])
        c.put(bcx + 5, 11, cha[5])

    # 4) Pressurized Yellow/Gunmetal Blast-Door Jambs, Retracted Locking Teeth & Side Decon Gear
    # Inner blast jambs at x=25..31 (left) and x=48..54 (right), y=24..60
    for jx0, jx1, is_left in ((25, 31, True), (48, 54, False)):
        haz_x0, haz_x1 = (25, 27) if is_left else (52, 54)
        tooth_x0, tooth_x1 = (28, 31) if is_left else (48, 51)
        for y in range(25, 60):
            # Vertical yellow/gunmetal pressurized hazard frame strip
            for x in range(haz_x0, haz_x1 + 1):
                if x == (haz_x0 if is_left else haz_x1):
                    c.put(x, y, kuro[0])
                else:
                    stripe = ((y + (x if is_left else -x)) // 3) % 2 == 0
                    c.put(x, y, (cha[5] if y > 44 else yel[4]) if stripe else kuro[1])
            # Retracted interlocking steel gear-tooth blast door edge + side decon spray jets!
            in_tooth = ((y - 28) % 8) < 5
            for x in range(tooth_x0, tooth_x1 + 1):
                if in_tooth:
                    edge_t = (x == 31) if is_left else (x == 48)
                    c.put(x, y, kuro[1] if edge_t else (ibushi[6] if y % 8 == 5 else steel[4]))
                else:
                    # Recessed pneumatic piston & side decontamination mist nozzle
                    if y % 8 == 6 and ((is_left and x == 30) or (not is_left and x == 49)):
                        c.put(x, y, glass[5])  # decon nozzle tip
                    else:
                        c.put(x, y, ink[0] if ((is_left and x == 31) or (not is_left and x == 48)) else steel[1])

    # Left Pier Equipment: Analog Pressure Gauge (cx=13, cy=23) + Twin Hazmat Decon Cylinders (x=7..19, y=33..54)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            r2 = dx * dx + dy * dy
            if r2 <= 16:
                px, py = 13 + dx, 23 + dy
                if r2 >= 10:
                    c.put(px, py, steel[1] if dy > 0 else steel[5])
                elif (dx == 0 and dy == 0) or (dx == 1 and dy == -1) or (dx == 2 and dy == -2):
                    c.put(px, py, red[4])  # analog red pressure needle (zero text!)
                else:
                    c.put(px, py, white[5] if dy <= 0 else conc[5])

    # Twin pressurized yellow/gunmetal decontamination gas cylinders clamped in left alcove (x=7..19, y=33..54)
    c.fill_rect(6, 32, 20, 55, kuro[0])
    c.fill_rect(7, 33, 19, 54, ink[0])
    for cyl_x in (8, 14):
        c.hspan(cyl_x + 1, cyl_x + 3, 34, red[4])    # brass/red shutoff valve
        c.hspan(cyl_x + 1, cyl_x + 3, 35, steel[5])  # cylinder neck collar
        for y in range(36, 54):
            # Gunmetal cylinder body with pressurized hazmat-ochre shoulder band (y=36..41)
            is_band = 36 <= y <= 41
            c.put(cyl_x, y, cha[5] if is_band else steel[4])
            c.put(cyl_x + 1, y, yel[5] if is_band else ibushi[6])
            c.put(cyl_x + 2, y, cha[4] if is_band else steel[3])
            c.put(cyl_x + 3, y, yel[2] if is_band else steel[2])
            c.put(cyl_x + 4, y, kuro[1])
    # Steel retaining strap across both cylinders
    c.hspan(7, 19, 45, steel[5])
    c.hspan(7, 19, 46, kuro[1])

    # Right Pier Equipment: Armored Porthole Viewport (cx=63, cy=23) & Sealed Bio-Lock Panel (x=58..70, y=35..51)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            r2 = dx * dx + dy * dy
            if r2 <= 17:
                px, py = 63 + dx, 23 + dy
                if r2 >= 11:
                    c.put(px, py, steel[5] if (dx + dy) % 2 == 0 else steel[1])
                else:
                    c.put(px, py, glass[6] if (dx + dy == -2) else (glass[4] if dx + dy < 0 else glass[1]))

    # Armored airlock cycle control console & pneumatic hand-wheel on right pier (zero text!)
    for y in range(35, 52):
        for x in range(58, 71):
            if x in (58, 70) or y in (35, 51):
                c.put(x, y, kuro[0])
            elif 60 <= x <= 68 and 37 <= y <= 42:
                # Cold armored CRT status visor + green/amber cycle indicator LEDs
                if y == 38 and x in (61, 63):
                    c.put(x, y, green[4])
                elif y == 38 and x == 66:
                    c.put(x, y, red[4])
                else:
                    c.put(x, y, glass[3] if y == 40 else glass[0])
            elif 61 <= x <= 67 and 45 <= y <= 49:
                # Recessed heavy steel manual pressure-release lever slot
                c.put(x, y, red[4] if (x in (63, 64) and y in (46, 47)) else ink[0])
            else:
                c.put(x, y, steel[3] if x < 65 else steel[2])

    # Final hard invariant: guarantee walkable doorway cells (rx=2, ry=2..3 => x=32..47, y=32..63) are 100% clear!
    c.clear_rect(32, 32, 47, 63)

    return c


# =============================================================================
# CLI Entrypoint — Stage in tempfile.TemporaryDirectory, Verify, and Install
# =============================================================================


SPRITE_BUILDERS: List[Tuple[str, Tuple[int, int], Callable[[Palette], PixelCanvas]]] = [
    ("wl-f18-veh-armored-fuel-tanker", (128, 64), build_armored_fuel_tanker),
    ("wl-f18-veh-rail-pump-handcar", (64, 48), build_rail_pump_handcar),
    ("wl-f18-veh-scrap-chopper-trike", (64, 32), build_scrap_chopper_trike),
    ("wl-f18-str-collapsed-overpass-pillar", (96, 80), build_collapsed_overpass_pillar),
    ("wl-f18-str-scrap-plank-bridge-h", (96, 48), build_scrap_plank_bridge_h),
    ("wl-f18-str-hazmat-airlock-arch", (80, 64), build_hazmat_airlock_arch),
]


def verify_structural_contracts(canvas: PixelCanvas, sprite_id: str) -> None:
    """Verify bridge deck/parapet cell opacity and airlock walkable doorway clearance."""
    if sprite_id == "wl-f18-str-scrap-plank-bridge-h":
        # ry=1 (y=16..31) must be 100% opaque; ry=0 and ry=2 cells must NOT be 100% opaque
        for rx in range(6):
            for y in range(16, 32):
                for x in range(rx * 16, (rx + 1) * 16):
                    if canvas.get(x, y)[3] != 255:
                        raise RuntimeError(f"{sprite_id}: bridge deck gap at ({x},{y})")
            for ry_par in (0, 2):
                all_opaque = all(
                    canvas.get(x, y)[3] == 255
                    for y in range(ry_par * 16, (ry_par + 1) * 16)
                    for x in range(rx * 16, (rx + 1) * 16)
                )
                if all_opaque:
                    raise RuntimeError(f"{sprite_id}: parapet cell ({rx},{ry_par}) must not be 100% opaque")
    elif sprite_id == "wl-f18-str-hazmat-airlock-arch":
        # Walkable blast doorway (rx=2, ry=2..3 => x=32..47, y=32..63) must be 100% transparent
        for y in range(32, 64):
            for x in range(32, 48):
                if canvas.get(x, y)[3] != 0:
                    raise RuntimeError(f"{sprite_id}: doorway pixel ({x},{y}) must be transparent")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F58 wasteland-ruins Part 2 Vehicles, Railcars & Overpass Ruins (6 3/4 sprites)."
    )
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--preview-4x-dir", type=Path, default=None)
    args = parser.parse_args(argv)

    pal, allowed_rgb = load_palette(args.palette)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.preview_4x_dir is not None:
        args.preview_4x_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f58_stage_") as tmp_dir:
        stage_root = Path(tmp_dir)
        staged_files: List[Tuple[str, Path, Dict[str, int], Tuple[int, int]]] = []

        for sprite_id, expected_dim, builder_fn in SPRITE_BUILDERS:
            canvas = builder_fn(pal)
            if (canvas.w, canvas.h) != expected_dim:
                raise RuntimeError(
                    f"{sprite_id}: expected {expected_dim}, got {(canvas.w, canvas.h)}"
                )
            stats = verify_canvas(canvas, allowed_rgb, sprite_id)
            verify_structural_contracts(canvas, sprite_id)

            stage_png = stage_root / f"{sprite_id}.png"
            canvas.img.save(stage_png, format="PNG")

            # Reload staged PNG from disk and re-verify palette/alpha/pure-black 100%
            reloaded = Image.open(stage_png).convert("RGBA")
            rpx = reloaded.load()
            for y in range(reloaded.height):
                for x in range(reloaded.width):
                    r, g, b, a = rpx[x, y]
                    if a == 0:
                        continue
                    if a != 255:
                        raise RuntimeError(f"{sprite_id}: disk reload alpha={a} at ({x},{y})")
                    if (r, g, b) == (0, 0, 0):
                        raise RuntimeError(f"{sprite_id}: disk reload #000000 at ({x},{y})")
                    if (r, g, b) not in allowed_rgb:
                        raise RuntimeError(
                            f"{sprite_id}: disk reload palette violation {(r, g, b)} at ({x},{y})"
                        )
            staged_files.append((sprite_id, stage_png, stats, expected_dim))

        # Copy verified 1x PNGs from tempfile staging directory to final destination
        for sprite_id, stage_png, stats, (w, h) in staged_files:
            dest_png = args.out / f"{sprite_id}.png"
            shutil.copy2(stage_png, dest_png)
            digest = hashlib.sha256(dest_png.read_bytes()).hexdigest()
            fill_pct = 100.0 * stats["opaque"] / (w * h)
            if args.preview_4x_dir is not None:
                im = Image.open(dest_png).convert("RGBA")
                im4 = im.resize((w * 4, h * 4), resample=Image.Resampling.NEAREST)
                im4.save(args.preview_4x_dir / f"{sprite_id}_4x.png", format="PNG")
            print(
                f"[OK] {sprite_id}.png ({w}x{h}) "
                f"opaque={stats['opaque']} ({fill_pct:.1f}%) "
                f"pv={stats['pv']} av={stats['av']} pb={stats['pb']} sha256={digest}"
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
