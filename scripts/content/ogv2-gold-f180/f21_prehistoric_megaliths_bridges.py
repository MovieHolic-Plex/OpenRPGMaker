#!/usr/bin/env python3
"""
Worker F21 — prehistoric Megaliths, Bridges, Palisades & Dugout Canoe (6 Gold Standard 3/4 Sprites)
Target palette: harness/object-gen-v2/palettes/prehistoric.json (strict pv=0, av=0, zero #000000, zero text)

Sprites authored (16px grid):
  1. pr-f18-str-sun-stonehenge-altar.png  (6x5 = 96x80 px, structure) — Primeval Trilithon Standing-Stone Sun Circle
  2. pr-f18-str-log-vine-bridge-h.png     (6x3 = 96x48 px, structure) — Giant Split-Redwood Log & Liana-Vine Rope Bridge
  3. pr-f18-str-bone-palisade-gate.png    (6x4 = 96x64 px, structure) — Sharpened Timber-Stake & Mammoth-Tusk Clan Palisade Gate
  4. pr-f18-str-palisade-wall-h.png       (4x2 = 64x32 px, structure) — Horizontally Seamless Sharpened Log & Rawhide Palisade Fence
  5. pr-f18-veh-dugout-outrigger-canoe.png(5x3 = 80x48 px, vehicle)   — Hollowed Jungle-Cedar Dugout Canoe with Bamboo Outrigger
  6. pr-f18-veh-mammoth-travois-sled.png  (4x3 = 64x48 px, vehicle)   — Heavy Timber & Rawhide A-Frame Hunter Travois Drag-Sled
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
DEFAULT_PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/prehistoric.json"
DEFAULT_OUT = REPO_ROOT / "tiledata/prehistoric/ogv2-f180/pieces"


# =============================================================================
# Palette & Low-Level Pixel Canvas Primitives (Zero Flat Box Macros)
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
                raise ValueError(f"Pure black found in palette ramp {ramp_name}")
            allowed.add(rgb)
            ramp_cols.append((rgb[0], rgb[1], rgb[2], 255))
        pal[ramp_name] = ramp_cols
    return pal, allowed


def hnoise(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer spatial hash in 0..255 for rock/bark/ivory texture."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return ((n >> 16) ^ n) & 0xFF


class PixelCanvas:
    def __init__(self, width: int, height: int) -> None:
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

    def disc(self, cx: int, cy: int, r: int, col: RGBA) -> None:
        r2 = r * r
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= r2:
                    self.put(cx + dx, cy + dy, col)


def verify_canvas(
    canvas: PixelCanvas,
    allowed_rgb: set[Tuple[int, int, int]],
    sprite_id: str,
) -> Dict[str, int]:
    pv = 0
    av = 0
    pb = 0
    opaque = 0
    for y in range(canvas.h):
        for x in range(canvas.w):
            r, g, b, a = canvas.px[x, y]
            if a == 0:
                continue
            if a != 255:
                av += 1
                continue
            opaque += 1
            if (r, g, b) == (0, 0, 0):
                pb += 1
            if (r, g, b) not in allowed_rgb:
                pv += 1
    if pv or av or pb or opaque == 0:
        raise RuntimeError(
            f"{sprite_id}: failed verification pv={pv} av={av} pb={pb} opaque={opaque}"
        )
    return {"pv": pv, "av": av, "pb": pb, "opaque": opaque}


# =============================================================================
# 1. pr-f18-str-sun-stonehenge-altar.png (6x5 = 96x80 px, structure)
#    Primeval Trilithon Standing-Stone Sun Circle with red-ochre spiral carvings
#    & central sacrificial volcanic basalt slab.
# =============================================================================


def build_sun_stonehenge_altar(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(96, 80)
    stone = pal["stone"]
    flag = pal["flagstone"]
    conc = pal["concrete"]
    kuro = pal["kuro"]
    asph = pal["asphalt"]
    moss = pal["moss"]
    fol = pal["foliage"]
    soil = pal["soil"]
    red = pal["red"]
    aka = pal["aka"]
    org = pal["orange"]
    crm = pal["cream"]
    straw = pal["straw"]
    glass = pal["glass"]

    cx, cy = 48, 49

    # 1) Primeval sunken stone ring & mossy sanctuary pavement (elliptical 3/4 ring)
    # Outer shadow skirt offset (+2, +2)
    for y in range(20, 79):
        for x in range(3, 95):
            dx = (x - (cx + 2)) / 43.0
            dy = (y - (cy + 2)) / 27.5
            d = math.hypot(dx, dy)
            if d <= 1.02:
                c.put(x, y, kuro[0])

    # Sanctuary paved stone disk & curbstone ring
    spoke_targets = (
        -math.pi / 2, math.pi / 2, 0.0, math.pi,
        -math.pi / 4, -3 * math.pi / 4, math.pi / 4, 3 * math.pi / 4,
    )
    for y in range(18, 77):
        for x in range(3, 93):
            d = math.hypot((x - cx) / 43.0, (y - cy) / 27.0)
            if d > 1.0:
                continue
            ang = math.atan2(y - cy, x - cx)
            hn = hnoise(x, y, 101)
            if d >= 0.86:
                sector = int((ang + math.pi) / (math.pi / 8.0))
                joint = abs(((ang + math.pi) / (math.pi / 8.0)) - sector) < 0.06
                if d >= 0.96:
                    c.put(x, y, stone[0] if y >= cy else stone[1])
                elif joint:
                    c.put(x, y, flag[1])
                elif y < cy - 4:
                    c.put(x, y, flag[4] if hn < 150 else stone[5])
                elif y > cy + 12 and d > 0.91:
                    c.put(x, y, flag[1] if hn < 140 else flag[2])
                else:
                    c.put(x, y, moss[2] if hn > 220 else (flag[3] if sector % 2 == 0 else stone[3]))
            else:
                spoke = any(abs(((ang - t + math.pi) % (2 * math.pi)) - math.pi) < 0.085 for t in spoke_targets)
                gx, gy = (x + (y // 5) * 3) % 9, y % 6
                if 0.50 <= d <= 0.58:
                    c.put(x, y, soil[1] if (gx == 0 or gy == 0) else (aka[2] if (gx + gy) % 5 == 0 else flag[2]))
                elif spoke:
                    c.put(x, y, flag[3] if (gx != 0 and gy != 0) else flag[1])
                else:
                    cl = hnoise(x // 2, y // 2, 207)
                    if gx == 0 or gy == 0:
                        c.put(x, y, soil[1] if cl < 150 else moss[1])
                    elif cl < 58:
                        c.put(x, y, moss[2] if hn < 170 else moss[3])
                    elif cl < 125:
                        c.put(x, y, soil[2] if hn < 150 else soil[3])
                    else:
                        c.put(x, y, flag[2] if hn < 175 else flag[3])

    # Southern stepped threshold approach stones (cx=48, y=70..77)
    for sy in range(70, 78):
        hw = 13 if sy < 74 else 15
        for sx in range(cx - hw, cx + hw + 1):
            if sx in (cx - hw, cx + hw) or sy == 77:
                c.put(sx, sy, stone[0])
            elif sy in (70, 74):
                c.put(sx, sy, stone[5] if abs(sx - cx) < hw - 2 else stone[4])
            elif sy in (73, 76):
                c.put(sx, sy, stone[1])
            else:
                c.put(sx, sy, stone[3] if (sx // 7) % 2 == 0 else flag[3])

    def draw_menhir(x0: int, x1: int, y_top: int, y_bot: int, top_depth: int, seed: int, moss_side: int = 0) -> None:
        w = x1 - x0 + 1
        for sy in range(y_bot - 2, y_bot + 5):
            for sx in range(x0 + 2, x1 + 6):
                if 0 <= sx < 96 and 0 <= sy < 80 and c.get(sx, sy)[3] == 255:
                    c.put(sx, sy, kuro[0] if sy < y_bot + 3 else kuro[1])
        for y in range(y_top, y_bot + 1):
            lx = x0 + (1 if (y < y_top + 2 or hnoise(seed, y // 4, 11) > 225) else 0)
            rx = x1 - (1 if (y < y_top + 2 or hnoise(seed, y // 4, 29) > 225) else 0)
            for x in range(lx, rx + 1):
                hn = hnoise(x, y, seed)
                if x in (lx, rx) or y in (y_top, y_bot):
                    c.put(x, y, stone[1] if ((y == y_top and lx < x < rx) or (x == lx and y < y_bot - 1)) else stone[0])
                elif y <= y_top + top_depth:
                    if y == y_top + top_depth:
                        c.put(x, y, conc[5] if x < (lx + rx) // 2 + 2 else stone[4])
                    else:
                        c.put(x, y, moss[3] if hn > 215 else (conc[5] if (x - lx < w // 2 and hn < 180) else stone[5]))
                else:
                    rel_x = (x - lx) / max(1, rx - lx)
                    fissure = (hn < 24) or (y % 9 == 0 and 0.25 < rel_x < 0.72 and hn < 95)
                    if rel_x > 0.76:
                        col = stone[1] if hn < 170 else flag[1]
                    elif rel_x < 0.24:
                        col = stone[4] if hn < 165 else conc[4]
                    else:
                        col = stone[3] if hn < 155 else flag[3]
                    if fissure:
                        col = stone[1] if rel_x < 0.7 else stone[0]
                    if y > y_bot - 5 and hn > 125:
                        col = moss[2] if y < y_bot - 2 else moss[1]
                    elif moss_side < 0 and rel_x < 0.35 and hn > 188:
                        col = moss[3] if y < (y_top + y_bot) // 2 else moss[2]
                    elif moss_side > 0 and rel_x > 0.62 and hn > 188:
                        col = moss[2]
                    c.put(x, y, col)

    def draw_lintel(x0: int, x1: int, y_top: int, top_h: int, front_h: int, seed: int) -> None:
        y_mid, y_bot = y_top + top_h, y_top + top_h + front_h
        for y in range(y_top, y_bot + 1):
            notch = 1 if y in (y_top, y_bot) else 0
            lx, rx = x0 + notch, x1 - notch
            for x in range(lx, rx + 1):
                hn = hnoise(x, y, seed)
                if x in (lx, rx) or y in (y_top, y_bot):
                    c.put(x, y, stone[0] if (y == y_bot or x == rx) else stone[1])
                elif y < y_mid:
                    if y == y_mid - 1:
                        c.put(x, y, conc[6] if x < (lx + rx) // 2 + 4 else stone[5])
                    else:
                        col = conc[5] if hn < 150 else stone[5]
                        if hn < 22:
                            col = stone[3]
                        elif hn > 218 and (x < lx + 9 or x > rx - 9):
                            col = moss[3] if hn > 236 else moss[2]
                        c.put(x, y, col)
                else:
                    if y == y_bot - 1:
                        c.put(x, y, stone[1])
                    elif x > rx - 5:
                        c.put(x, y, stone[1] if hn < 170 else stone[2])
                    elif x < lx + 5:
                        c.put(x, y, stone[4])
                    else:
                        c.put(x, y, stone[3] if hn < 165 else flag[3])
        for sx in range(x0 + 2, x1 - 1):
            for sy in range(y_bot + 1, y_bot + 3):
                cur = c.get(sx, sy)
                if cur[3] == 255 and cur != stone[0]:
                    c.put(sx, sy, stone[1] if sy == y_bot + 1 else stone[2])

    # Helper to paint crisp red-ochre spiral & sun-ray petroglyphs onto stone faces
    def paint_ochre_spiral(cx_s: int, cy_s: int, radius: int) -> None:
        # Outer sun-spiral loop in warm prehistoric red-ochre & cream-ochre highlight
        pts_outer = [
            (0, -radius), (1, -radius), (radius, -1), (radius, 0), (radius, 1),
            (1, radius), (0, radius), (-1, radius), (-radius, 1), (-radius, 0),
            (-radius, -1), (-1, -radius + 1), (0, -radius + 2), (radius - 2, 0),
            (0, radius - 2), (-radius + 2, 0), (0, 0),
        ]
        for idx, (dx, dy) in enumerate(pts_outer):
            c.put(cx_s + dx, cy_s + dy, red[4] if idx % 3 == 0 else red[3])
        c.put(cx_s, cy_s, org[4])
        c.put(cx_s - 1, cy_s - 1, red[5])

    # 2) Rear Grand Central Solstice Trilithon (orthostats + huge lintel)
    draw_menhir(29, 40, 13, 39, top_depth=3, seed=301, moss_side=-1)
    draw_menhir(55, 66, 13, 39, top_depth=3, seed=302, moss_side=1)
    draw_lintel(25, 70, 2, top_h=7, front_h=7, seed=303)

    # Grand Sun-Wheel & Twin Spirals painted on rear central lintel & uprights
    # Central lintel sun-disc + rays (cx=48, y=12..14)
    for dx in range(-9, 10):
        if abs(dx) in (4, 7, 9):
            c.put(48 + dx, 12, red[3])
            c.put(48 + dx, 13, aka[5] if abs(dx) == 4 else red[2])
    c.disc(48, 12, 2, red[3])
    c.put(48, 12, org[5])
    c.put(47, 11, red[5])
    c.put(49, 13, red[2])
    paint_ochre_spiral(34, 25, 3)
    paint_ochre_spiral(60, 25, 3)

    # Hanging emerald liana vine draping off left edge of grand lintel
    for vy, vx_off in enumerate((27, 27, 28, 28, 29, 29, 30, 30, 30)):
        py = 8 + vy
        c.put(vx_off, py, fol[4] if vy < 4 else fol[3])
        if vy % 2 == 0:
            c.put(vx_off - 1, py, fol[5] if vy < 3 else fol[2])

    # 3) Left & Right Flanking Curved Trilithon Wings
    # Left wing trilithon (x=5..23, y=16..53)
    draw_menhir(5, 13, 25, 53, top_depth=3, seed=401, moss_side=-1)
    draw_menhir(15, 23, 22, 48, top_depth=3, seed=402, moss_side=1)
    draw_lintel(3, 25, 15, top_h=6, front_h=6, seed=403)
    paint_ochre_spiral(9, 38, 2)
    # Ochre wave-zigzag across left lintel face
    for lx in range(6, 23):
        wy = 23 + ((lx % 4) // 2)
        c.put(lx, wy, red[3] if lx % 2 == 0 else aka[4])

    # Right wing trilithon (x=72..90, y=16..53)
    draw_menhir(72, 80, 22, 48, top_depth=3, seed=501, moss_side=-1)
    draw_menhir(82, 90, 25, 53, top_depth=3, seed=502, moss_side=1)
    draw_lintel(70, 92, 15, top_h=6, front_h=6, seed=503)
    paint_ochre_spiral(86, 38, 2)
    for rx in range(73, 90):
        wy = 23 + (((rx + 2) % 4) // 2)
        c.put(rx, wy, red[3] if rx % 2 == 0 else aka[4])
    # Clinging vine on right upright
    for vy in range(21, 34):
        vx = 89 - ((vy - 21) // 4)
        c.put(vx, vy, fol[3] if vy % 2 else fol[4])
        if vy % 3 == 0:
            c.put(vx + 1, vy, fol[2])

    # 4) Central Sacrificial Volcanic Basalt Altar Slab (x=30..66, y=41..62)
    # Altar base shadow
    for sy in range(56, 65):
        for sx in range(31, 69):
            if abs(sx - 50) + (sy - 56) * 2 < 28:
                c.put(sx, sy, kuro[0])

    # Three stout basalt squat pedestals under the slab (left x=33..39, mid x=45..51, right x=57..63)
    for px0, px1 in ((33, 39), (45, 51), (57, 63)):
        for py in range(53, 62):
            for px in range(px0, px1 + 1):
                if px in (px0, px1) or py == 61:
                    c.put(px, py, kuro[0])
                elif px == px0 + 1:
                    c.put(px, py, kuro[3])
                elif px >= px1 - 1:
                    c.put(px, py, kuro[1])
                else:
                    c.put(px, py, kuro[2] if (px + py) % 3 else asph[2])

    # Massive hexagonal-chamfered 3/4 volcanic basalt altar table slab (y=41..55)
    for y in range(41, 56):
        chamfer = max(0, 44 - y) + (1 if y == 55 else 0)
        lx, rx = 30 + chamfer, 66 - chamfer
        for x in range(lx, rx + 1):
            hn = hnoise(x, y, 606)
            if x in (lx, rx) or y in (41, 55):
                c.put(x, y, kuro[0] if (y == 55 or x == rx) else kuro[1])
            elif y <= 50:
                # 3/4 polished dark basalt top surface
                if y == 50:
                    c.put(x, y, kuro[5] if x < 54 else kuro[4])
                else:
                    col = kuro[3] if hn < 155 else asph[3]
                    if x < lx + 5 and y < 46:
                        col = kuro[4]
                    c.put(x, y, col)
            else:
                # Chiseled vertical columnar basalt front apron (y=51..54)
                flute = (x - 30) % 5 == 0
                if y == 54 or x > rx - 4:
                    c.put(x, y, kuro[1])
                elif flute:
                    c.put(x, y, kuro[1])
                else:
                    c.put(x, y, kuro[2] if hn < 160 else asph[2])

    # Carved red-ochre sacrificial runnel channels & glowing solstice spiral on basalt top
    c.hspan(35, 61, 43, kuro[1])
    c.hspan(35, 61, 48, kuro[1])
    c.vspan(35, 43, 48, kuro[1])
    c.vspan(61, 43, 48, kuro[1])
    # Red-ochre pigment filling runnel & central sun-spiral
    for rx in range(36, 61, 2):
        c.put(rx, 48, red[2])
    c.put(48, 51, red[3])
    c.put(48, 52, red[2])  # ochre drip down front lip
    for dx, dy, col in (
        (0, 0, org[5]), (-1, 0, org[4]), (1, 0, red[4]), (0, -1, red[4]), (0, 1, red[3]),
        (-2, -1, red[3]), (-2, 0, red[4]), (-2, 1, red[2]), (-1, 2, red[2]), (0, 2, red[3]),
        (1, 2, red[3]), (2, 1, red[4]), (2, 0, red[3]), (2, -1, red[4]), (1, -2, red[4]),
        (0, -2, red[5]), (-1, -2, red[4]), (-4, 0, red[3]), (4, 0, red[3]),
    ):
        c.put(48 + dx, 46 + dy, col)

    # Bleached bone offering bowl on left of slab (x=36..40, y=44..47) with ember/ochre
    for bx in range(36, 41):
        c.put(bx, 45, crm[5] if bx < 39 else crm[3])
        c.put(bx, 46, crm[3] if bx in (36, 40) else red[3])
        c.put(bx, 47, crm[1])
    # Knapped black-blue obsidian ritual dagger on right of slab (x=55..60, y=45..47)
    c.put(55, 46, straw[4])  # bone hilt
    c.put(56, 46, red[3])    # sinew wrap
    c.put(57, 46, glass[5])  # obsidian glint
    c.put(58, 46, glass[3])
    c.put(59, 46, kuro[1])
    c.put(58, 45, kuro[2])

    # 5) Foreground Boundary Sentinel Menhirs framing the open south sanctuary entrance
    draw_menhir(14, 24, 53, 74, top_depth=4, seed=701, moss_side=-1)
    draw_menhir(72, 82, 53, 74, top_depth=4, seed=702, moss_side=1)
    paint_ochre_spiral(19, 64, 2)
    paint_ochre_spiral(77, 64, 2)

    return c


# =============================================================================
# 2. pr-f18-str-log-vine-bridge-h.png (6x3 = 96x48 px, structure)
#    Giant Split-Redwood Log & Liana-Vine Rope Bridge (horizontal: side vine
#    rails at ry=0 & ry=2, passable adze-hewn trunk deck at ry=1).
# =============================================================================


def build_log_vine_bridge_h(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(96, 48)
    wood = pal["wood"]
    cedar = pal["cedar"]
    dwood = pal["darkwood"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    straw = pal["straw"]
    soil = pal["soil"]
    fol = pal["foliage"]
    moss = pal["moss"]
    green = pal["green"]
    stone = pal["stone"]
    kuro = pal["kuro"]
    red = pal["red"]

    def arch_shift(x: int) -> int:
        # Subtle 3/4 bridge camber (-2 px at center span x=48, 0 at ends x=0,95)
        u = (x - 47.5) / 47.5
        return -int(round(2.2 * (1.0 - u * u)))

    # 1) Stone & earthen bank abutments at far left (x=0..7) and far right (x=88..95)
    for side_x0, side_x1 in ((0, 8), (87, 95)):
        for y in range(12, 46):
            for x in range(side_x0, side_x1 + 1):
                hn = hnoise(x, y, 811)
                if y >= 43:
                    c.put(x, y, kuro[0])
                elif y < 16:
                    c.put(x, y, moss[2] if hn > 140 else soil[3])
                elif y > 36:
                    c.put(x, y, stone[1] if hn < 145 else kuro[2])
                else:
                    c.put(x, y, stone[3] if hn < 155 else soil[2])

    # 2) Under-bridge ravine drop shadow & cross-lashed support beams (ry=2, y=32..47)
    for x in range(0, 96):
        sh = arch_shift(x)
        belly_top = 31 + sh
        belly_bot = 41 + sh
        # Deep chasm shadow under log arch
        for sy in range(belly_bot + 1, min(48, belly_bot + 6)):
            if 6 < x < 89:
                c.put(x, sy, kuro[0] if sy <= belly_bot + 3 else kuro[1])

        # Giant rough-barked redwood trunk rounded lower side face (y=belly_top..belly_bot)
        for y in range(belly_top, belly_bot + 1):
            rel = (y - belly_top) / max(1, belly_bot - belly_top)
            hn = hnoise(x, y, 822)
            furrow = ((x + (y // 2)) % 9 == 0) or (hn < 34)
            if y == belly_bot:
                c.put(x, y, dwood[0])
            elif rel > 0.72:
                c.put(x, y, dwood[1] if furrow else wood[1])
            elif rel > 0.35:
                c.put(x, y, wood[1] if furrow else (wood[2] if hn < 160 else cedar[1]))
            else:
                c.put(x, y, wood[2] if furrow else (wood[3] if hn < 150 else fwood[1]))
            # Patches of damp ravine moss clinging to redwood bark
            if 14 < x < 82 and hn > 224 and 0.25 < rel < 0.75:
                c.put(x, y, moss[2] if hn > 240 else moss[1])

    # Cross-lashed transverse under-logs protruding slightly below trunk at x=22, 48, 73
    for cx_beam in (22, 48, 73):
        sh = arch_shift(cx_beam)
        by0, by1 = 38 + sh, 44 + sh
        for y in range(by0, by1 + 1):
            for x in range(cx_beam - 3, cx_beam + 4):
                dx = x - cx_beam
                if abs(dx) == 3 or y in (by0, by1):
                    c.put(x, y, dwood[0])
                elif y <= by0 + 2:
                    # Circular cross-cut end-grain face of transverse log
                    ring = abs(dx) + abs(y - (by0 + 2))
                    c.put(x, y, cedar[5] if ring <= 1 else fwood[3])
                else:
                    c.put(x, y, wood[2] if dx < 0 else wood[1])

    # 3) Passable Split-Redwood Hewn Trunk Deck (ry=1, y=16..31) — clear flat 3/4 surface
    for x in range(0, 96):
        sh = arch_shift(x)
        deck_top = 16 + sh
        deck_bot = 31 + sh
        for y in range(deck_top, deck_bot + 1):
            hn = hnoise(x, y, 833)
            # Upper bark curb (north edge of split log)
            if y == deck_top:
                c.put(x, y, wood[1] if hn < 160 else dwood[1])
            elif y == deck_top + 1:
                c.put(x, y, cedar[5] if hn < 170 else fwood[5])  # sunlit chamfered sapwood rim
            # Lower sapwood bevel & bark lip before front face
            elif y == deck_bot - 1:
                c.put(x, y, fwood[4] if hn < 165 else cedar[4])
            elif y == deck_bot:
                c.put(x, y, wood[1] if hn < 175 else fwood[1])
            else:
                # Rich horizontal redwood heartwood grain across walkable center (y=18..29)
                grain_wave = int(1.5 * math.sin(x * 0.11 + (y - deck_top) * 0.45))
                band = (y - deck_top + grain_wave) % 4
                if band == 0:
                    col = fwood[4] if hn < 180 else cedar[4]
                elif band == 1:
                    col = fwood[3] if hn < 190 else cha[4]
                elif band == 2:
                    col = cedar[3] if hn < 165 else fwood[3]
                else:
                    col = fwood[2] if hn < 90 else fwood[3]
                # Occasional adze tool facet glint or knot
                if (x * 7 + y * 13) % 97 == 0 and 20 <= y <= 27:
                    col = fwood[1]
                elif hn > 236:
                    col = fwood[5]
                c.put(x, y, col)

    # Anti-slip split-sapling cross-cleats pegged near deck edges + subtle tread grooves
    for cleat_x in range(8, 90, 10):
        sh = arch_shift(cleat_x)
        y_hi = 17 + sh
        y_lo = 29 + sh
        # Subtle worn cross-groove across hewn redwood surface
        for y in range(y_hi + 2, y_lo - 1):
            c.put(cleat_x, y, fwood[2] if y % 2 == 0 else cedar[2])
            c.put(cleat_x + 1, y, fwood[4] if y % 2 == 0 else cedar[4])
        # Rawhide edge bindings securing log curb at north & south deck margins
        for bx in range(cleat_x - 1, cleat_x + 2):
            c.put(bx, y_hi, straw[4] if bx == cleat_x else cha[3])
            c.put(bx, y_hi + 1, straw[3] if bx == cleat_x else cha[2])
            c.put(bx, y_lo, straw[4] if bx == cleat_x else cha[3])
            c.put(bx, y_lo - 1, straw[3] if bx == cleat_x else cha[2])

    # Helper to draw a gnarled vertical redwood post with 3/4 end-grain top & rawhide wraps
    def draw_vine_post(px0: int, px1: int, y_top: int, y_bot: int, seed: int) -> None:
        cx_p = (px0 + px1) // 2
        # Post contact shadow on deck/abutment
        for sx in range(px1 + 1, px1 + 3):
            for sy in range(y_bot - 3, y_bot + 1):
                if 0 <= sx < 96 and 0 <= sy < 48 and c.get(sx, sy)[3] == 255:
                    c.put(sx, sy, dwood[1])

        for y in range(y_top, y_bot + 1):
            in_cap = y <= y_top + 3
            trim = 1 if y in (y_top, y_bot) else 0
            lx, rx = px0 + trim, px1 - trim
            for x in range(lx, rx + 1):
                hn = hnoise(x, y, seed)
                if x in (lx, rx) or y in (y_top, y_bot):
                    c.put(x, y, dwood[0] if (x == rx or y == y_bot) else wood[0])
                elif in_cap:
                    # Bright 3/4 circular sawn/chopped log top with concentric ring
                    dist = abs(x - cx_p) + abs(y - (y_top + 2))
                    c.put(x, y, cedar[6] if dist <= 1 else (fwood[5] if dist == 2 else cedar[4]))
                else:
                    rel_x = (x - lx) / max(1, rx - lx)
                    if rel_x < 0.34:
                        c.put(x, y, cedar[3] if hn < 170 else fwood[3])
                    elif rel_x < 0.72:
                        c.put(x, y, wood[3] if hn < 165 else wood[2])
                    else:
                        c.put(x, y, wood[1] if hn < 175 else dwood[2])

        # Thick crisscross rawhide & vine collar around post neck
        for wy in range(y_top + 5, y_top + 9):
            for wx in range(px0, px1 + 1):
                if wx in (px0, px1):
                    c.put(wx, wy, wood[0])
                else:
                    diag = ((wx - px0) + (wy - y_top)) % 3 == 0
                    c.put(wx, wy, straw[4] if diag else (cha[4] if wx < cx_p else cha[2]))
        # Red-ochre clan band below collar
        for wx in range(px0 + 1, px1):
            c.put(wx, y_top + 10, red[4] if wx <= cx_p else red[2])

    # Helper to braid a catenary liana-vine cable + vertical vine hangers between two posts
    def draw_braided_liana_span(
        x_start: int,
        x_end: int,
        y_anchor: int,
        sag: float,
        deck_attach_y_fn: Callable[[int], int],
        is_foreground: bool,
    ) -> None:
        span_len = max(1, x_end - x_start)
        for x in range(x_start, x_end + 1):
            t = (x - x_start) / span_len
            cy_rope = int(round(y_anchor + sag * 4.0 * t * (1.0 - t)))
            twist = (x // 2) % 2
            # Vertical knotted vine hanger every 8px dropping to deck curb
            if (x - x_start) in (7, 15, 23, 31):
                y_attach = deck_attach_y_fn(x)
                ya, yb = min(cy_rope + 1, y_attach), max(cy_rope + 1, y_attach)
                for vy in range(ya, yb + 1):
                    c.put(x, vy, fol[2] if vy % 2 == 0 else straw[3])
                    c.put(x + 1, vy, fol[0] if is_foreground else wood[1])
                # Knot where hanger meets main vine
                c.put(x, cy_rope + 2, straw[4])

            # 3px thick braided jungle liana vine rope (emerald vine + fibrous hemp core)
            c.put(x, cy_rope - 1, fol[0])
            c.put(x, cy_rope, fol[5] if twist == 0 else straw[4])
            c.put(x, cy_rope + 1, fol[3] if twist == 0 else fol[2])
            c.put(x, cy_rope + 2, fol[0])

            # Sprouting jungle leaves & hanging liana tendrils
            if x % 11 == 3:
                c.put(x - 1, cy_rope - 1, green[4])
                c.put(x, cy_rope - 2, fol[6])
            if is_foreground and x % 13 == 6:
                for td in range(3, 8):
                    if cy_rope + td < 47:
                        c.put(x, cy_rope + td, fol[4] if td < 5 else fol[2])

    # 4) Rear / North Liana-Vine Guardrail Zone (ry=0, y=0..15)
    # Draw braided spans first, then anchor posts overlapping cleanly
    draw_braided_liana_span(
        9, 44, y_anchor=5, sag=4.2, deck_attach_y_fn=lambda x: 16 + arch_shift(x), is_foreground=False
    )
    draw_braided_liana_span(
        51, 86, y_anchor=5, sag=4.2, deck_attach_y_fn=lambda x: 16 + arch_shift(x), is_foreground=False
    )
    draw_vine_post(2, 9, 2, 17, seed=841)
    draw_vine_post(44, 51, 0, 15, seed=842)
    draw_vine_post(86, 93, 2, 17, seed=843)

    # 5) Foreground / South Liana-Vine Guardrail Zone (ry=2, y=28..45)
    # Posts stand proud in 3/4 front of the south log edge (bottoms in ry=2)
    draw_braided_liana_span(
        9, 44, y_anchor=31, sag=4.0, deck_attach_y_fn=lambda x: 31 + arch_shift(x), is_foreground=True
    )
    draw_braided_liana_span(
        51, 86, y_anchor=31, sag=4.0, deck_attach_y_fn=lambda x: 31 + arch_shift(x), is_foreground=True
    )
    draw_vine_post(2, 9, 27, 43, seed=851)
    draw_vine_post(44, 51, 25, 41, seed=852)
    draw_vine_post(86, 93, 27, 43, seed=853)

    return c


# =============================================================================
# 3. pr-f18-str-bone-palisade-gate.png (6x4 = 96x64 px, structure)
#    Sharpened Timber-Stake & Mammoth-Tusk Clan Village Palisade Gate with
#    giant horned beast skull trophy mounted over the central open archway.
# =============================================================================


def build_bone_palisade_gate(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(96, 64)
    wood = pal["wood"]
    cedar = pal["cedar"]
    dwood = pal["darkwood"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    straw = pal["straw"]
    soil = pal["soil"]
    stone = pal["stone"]
    kuro = pal["kuro"]
    crm = pal["cream"]
    kin = pal["kinari"]
    yel = pal["yellow"]
    red = pal["red"]
    aka = pal["aka"]
    org = pal["orange"]
    moss = pal["moss"]

    # Helper to draw a single sharpened 3/4 timber palisade stake
    def draw_palisade_stake(
        x0: int,
        x1: int,
        y_tip: int,
        y_bot: int,
        cone_h: int,
        ramp_idx: int,
        seed: int,
    ) -> None:
        cx_s = (x0 + x1) / 2.0
        half_w = max(1.0, (x1 - x0) / 2.0)
        bark = [wood, cedar, fwood][ramp_idx % 3]

        for y in range(y_tip, y_bot + 1):
            hn = hnoise(int(cx_s), y, seed)
            if y < y_tip + cone_h:
                # 3/4 axe-hewn conical pale wood point
                frac = (y - y_tip + 1) / cone_h
                span = max(0.6, half_w * frac)
                lx = int(round(cx_s - span))
                rx = int(round(cx_s + span))
                for x in range(lx, rx + 1):
                    if x in (lx, rx) or y == y_tip:
                        c.put(x, y, wood[0] if x == rx else wood[1])
                    elif x <= cx_s:
                        c.put(x, y, cedar[6] if y < y_tip + cone_h - 2 else straw[5])
                    else:
                        c.put(x, y, straw[3] if x < rx - 1 else cedar[3])
            else:
                # Cylindrical bark-covered timber shaft
                for x in range(x0, x1 + 1):
                    hnp = hnoise(x, y, seed)
                    rel = (x - x0) / max(1, x1 - x0)
                    if x == x0:
                        c.put(x, y, dwood[1])
                    elif x == x1 or y == y_bot:
                        c.put(x, y, dwood[0])
                    elif y == y_tip + cone_h:
                        # Jagged bark collar below hewn cone
                        c.put(x, y, cedar[4] if rel < 0.5 else bark[2])
                    elif rel < 0.35:
                        c.put(x, y, bark[4] if hnp < 175 else bark[5 % len(bark)])
                    elif rel < 0.72:
                        c.put(x, y, bark[3] if hnp < 165 else bark[2])
                    else:
                        c.put(x, y, bark[1] if hnp < 180 else dwood[2])

    # 1) Left & Right Palisade Wing Walls (x=0..31 and x=64..95) — leaving central x=36..59, y=32..63 open!
    left_stakes = [
        (0, 6, 19, 60, 7, 0),
        (6, 12, 15, 60, 7, 1),
        (12, 18, 17, 60, 7, 2),
        (18, 25, 13, 61, 8, 0),
        (25, 34, 9, 61, 8, 1),   # massive inner left gatepost
    ]
    right_stakes = [
        (61, 70, 9, 61, 8, 1),   # massive inner right gatepost
        (70, 77, 13, 61, 8, 0),
        (77, 83, 17, 60, 7, 2),
        (83, 89, 15, 60, 7, 1),
        (89, 95, 19, 60, 7, 0),
    ]

    # Ground contact shadows under left & right bastions (never blocking central x=36..59!)
    for sx in range(0, 36):
        for sy in range(59, 64):
            c.put(sx, sy, kuro[0] if sy < 62 else kuro[1])
    for sx in range(60, 96):
        for sy in range(59, 64):
            c.put(sx, sy, kuro[0] if sy < 62 else kuro[1])

    for idx, (x0, x1, yt, yb, ch, ri) in enumerate(left_stakes):
        draw_palisade_stake(x0, x1, yt, yb, ch, ri, seed=900 + idx)
    for idx, (x0, x1, yt, yb, ch, ri) in enumerate(right_stakes):
        draw_palisade_stake(x0, x1, yt, yb, ch, ri, seed=920 + idx)

    # Horizontal split-sapling binding rails + rawhide X-lashings across both wings
    for wing_x0, wing_x1, centers in (
        (0, 34, (3, 9, 15, 21, 29)),
        (61, 95, (65, 73, 80, 86, 92)),
    ):
        for rail_y in (31, 47):
            for x in range(wing_x0, wing_x1 + 1):
                c.put(x, rail_y - 1, dwood[0])
                c.put(x, rail_y, cedar[4] if (x % 7 != 0) else cedar[5])
                c.put(x, rail_y + 1, fwood[3])
                c.put(x, rail_y + 2, wood[1])
                c.put(x, rail_y + 3, dwood[0])
            for cx_l in centers:
                for dy in range(-2, 5):
                    for dx in range(-2, 3):
                        if abs(dx) == abs(dy - 1) or abs(dx) <= 1 and dy in (-1, 3):
                            c.put(cx_l + dx, rail_y + dy, straw[4] if dx <= 0 else cha[3])

        # Red-ochre tribal war-paint bands on stakes between rails
        for x in range(wing_x0 + 1, wing_x1):
            if c.get(x, 38)[3] == 255 and c.get(x, 38) != dwood[0]:
                zig = ((x % 6) - 3)
                py = 38 + (1 if abs(zig) <= 1 else 0)
                c.put(x, py, red[4] if x % 2 == 0 else aka[5])
                c.put(x, py + 1, red[2])

    # Stone-wedged earthen berm & slanted external timber buttresses at base of bastions
    for bx_center, dir_sign in ((11, -1), (84, 1)):
        for t in range(16):
            bx = bx_center + dir_sign * (t // 3)
            by = 44 + t
            for w_off in range(-2, 3):
                if abs(w_off) == 2:
                    c.put(bx + w_off, by, dwood[0])
                elif w_off <= 0:
                    c.put(bx + w_off, by, cedar[4] if w_off == -1 else fwood[3])
                else:
                    c.put(bx + w_off, by, wood[2])

    for rock_cx, rock_cy, rw, rh in (
        (5, 59, 5, 3), (18, 60, 6, 3), (31, 60, 4, 3),
        (64, 60, 4, 3), (77, 60, 6, 3), (90, 59, 5, 3),
    ):
        for y in range(rock_cy - rh, rock_cy + rh + 1):
            for x in range(rock_cx - rw, rock_cx + rw + 1):
                if ((x - rock_cx) / rw) ** 2 + ((y - rock_cy) / rh) ** 2 <= 1.0:
                    if y == rock_cy + rh or x == rock_cx + rw:
                        c.put(x, y, stone[0])
                    elif y < rock_cy:
                        c.put(x, y, stone[4] if x <= rock_cx else stone[3])
                    else:
                        c.put(x, y, stone[2] if (x + y) % 3 else moss[2])

    # 2) Heavy Double-Log Crossbeam Archway Lintel (x=21..74, y=17..29)
    # Upper & lower crossbeam logs spanning over the open gateway (y=30..63 stays open at x=36..59!)
    for beam_top, beam_bot, seed_b in ((17, 23, 940), (23, 29, 941)):
        for y in range(beam_top, beam_bot + 1):
            for x in range(21, 75):
                hn = hnoise(x, y, seed_b)
                if x in (21, 74) or y in (beam_top, beam_bot):
                    c.put(x, y, dwood[0])
                elif x in (22, 23, 72, 73):
                    # Exposed 3/4 cross-cut log ends at left/right overhang
                    c.put(x, y, cedar[5] if y < beam_top + 3 else fwood[4])
                elif y == beam_top + 1:
                    c.put(x, y, cedar[5] if hn < 175 else fwood[5])
                elif y == beam_bot - 1:
                    c.put(x, y, wood[1])
                else:
                    c.put(x, y, fwood[3] if hn < 160 else cedar[3])

    # Clan ochre chevrons painted across lower crossbeam + dangling bone/fang fetishes (y=29..31)
    for x in range(34, 62):
        chev_y = 25 + ((abs(x - 48) % 4) // 2)
        c.put(x, chev_y, red[4] if x % 2 == 0 else org[4])
    for fang_x in (38, 42, 46, 49, 53, 57):
        c.put(fang_x, 29, straw[4])
        c.put(fang_x, 30, crm[5])
        c.put(fang_x, 31, crm[3])  # stays in ry=1 (y<=31), keeping ry=2,3 central doorway clean!

    # 3) Giant Sweeping Bleached Mammoth Tusks Flanking the Gateway Arch (2-pass curve: contour then gleaming ivory!)
    for side in (-1, 1):
        steps = 68
        # Pass A: Outer dark ivory-shadow contour along full sweep
        for i in range(steps + 1):
            t = i / steps
            ty = 58.0 - 52.0 * t
            bow = -5.5 * math.sin(math.pi * t) + 7.5 * (t ** 1.8)
            base_x = 47.5 + side * (16.5 - bow)
            radius = 3.2 * (1.0 - 0.75 * t)
            r_int = max(1, int(round(radius + 1)))
            for dy in range(-r_int, r_int + 1):
                for dx in range(-r_int, r_int + 1):
                    if math.hypot(dx, dy) <= radius + 0.45:
                        c.put(int(round(base_x + dx)), int(round(ty + dy)), crm[0] if dy >= 0 else straw[1])
        # Pass B: Sun-bleached mammoth ivory core + red-ochre leather bindings
        for i in range(steps + 1):
            t = i / steps
            ty = 58.0 - 52.0 * t
            bow = -5.5 * math.sin(math.pi * t) + 7.5 * (t ** 1.8)
            base_x = 47.5 + side * (16.5 - bow)
            core_r = max(0.55, 3.2 * (1.0 - 0.75 * t) - 0.75)
            r_int = max(1, int(round(core_r + 1)))
            is_band = (0.24 < t < 0.30) or (0.56 < t < 0.62)
            for dy in range(-r_int, r_int + 1):
                for dx in range(-r_int, r_int + 1):
                    dist = math.hypot(dx, dy)
                    if dist <= core_r:
                        px, py = int(round(base_x + dx)), int(round(ty + dy))
                        if is_band:
                            c.put(px, py, red[4] if dx <= 0 else red[2])
                        elif dx <= 0 and dy <= 0:
                            c.put(px, py, crm[6] if dist < core_r * 0.55 else crm[5])
                        elif dx <= 0 or dy < 0:
                            c.put(px, py, crm[5])
                        else:
                            c.put(px, py, crm[4] if dist < core_r * 0.65 else yel[3])

    # 4) Centerpiece Giant Prehistoric Horned Skull Trophy over the Arch (cx=48, y=2..23)
    # Two-pass sweeping ribbed steppe-bison horns (x=29..66, y=2..14)
    for side in (-1, 1):
        for i in range(26):
            t = i / 25.0
            hx = 47.5 + side * (6.0 + 13.5 * t)
            hy = 11.0 - 2.0 * math.sin(math.pi * t * 0.6) - 6.5 * (t ** 1.7)
            hr = 2.5 * (1.0 - 0.62 * t)
            ri = max(1, int(round(hr + 1)))
            for dy in range(-ri, ri + 1):
                for dx in range(-ri, ri + 1):
                    if math.hypot(dx, dy) <= hr + 0.35:
                        c.put(int(round(hx + dx)), int(round(hy + dy)), straw[0])
        for i in range(26):
            t = i / 25.0
            hx = 47.5 + side * (6.0 + 13.5 * t)
            hy = 11.0 - 2.0 * math.sin(math.pi * t * 0.6) - 6.5 * (t ** 1.7)
            core_r = max(0.5, 2.5 * (1.0 - 0.62 * t) - 0.75)
            ri = max(1, int(round(core_r + 1)))
            rib = (i % 4 == 0)
            for dy in range(-ri, ri + 1):
                for dx in range(-ri, ri + 1):
                    if math.hypot(dx, dy) <= core_r:
                        px, py = int(round(hx + dx)), int(round(hy + dy))
                        if rib:
                            c.put(px, py, cha[4] if dy < 0 else cha[2])
                        else:
                            c.put(px, py, straw[5] if dy <= 0 else straw[3])

    # Sculpted 3/4 cranium, brow ridge, dark eye sockets, nasal cavity & red-ochre war sun
    for y in range(6, 24):
        rel_y = (y - 6) / 17.0
        # Broad brow at y=10..14, tapering down to snout/maxilla at y=22..23
        if y <= 13:
            hw = int(round(4 + (y - 6) * 0.65))
        else:
            hw = max(2, int(round(8.5 - (y - 13) * 0.62)))
        for dx in range(-hw, hw + 1):
            x = 48 + dx
            if abs(dx) == hw or y in (6, 23):
                c.put(x, y, crm[0] if (y > 14 or dx > 0) else straw[1])
            elif dx < -1 and y < 16:
                c.put(x, y, crm[6])
            elif dx > 2:
                c.put(x, y, crm[3] if y < 17 else crm[2])
            else:
                c.put(x, y, crm[5] if y < 15 else crm[4])

    # Dark eye sockets (left x=42..44, right x=52..54, y=13..15) + nasal cavity (x=47..49, y=18..20)
    for ex0 in (42, 52):
        for ey in range(13, 16):
            for ex in range(ex0, ex0 + 3):
                c.put(ex, ey, dwood[0] if ey < 15 else crm[1])
    for ny in range(18, 21):
        c.put(47, ny, dwood[0])
        c.put(48, ny, dwood[1])
        c.put(49, ny, dwood[0])
    # Upper teeth row along snout tip (y=22, x=45..51)
    for tx in range(45, 52):
        c.put(tx, 22, crm[6] if tx % 2 == 1 else crm[1])
    # Red-ochre clan war diamond on skull forehead (cx=48, y=9..12)
    c.put(48, 9, red[4])
    c.hspan(47, 49, 10, red[4])
    c.put(48, 10, org[5])
    c.hspan(47, 49, 11, red[3])
    c.put(48, 12, red[2])

    # Ensure central walkthrough gateway (x=36..59, y=32..63) is 100% crisp transparent!
    for y in range(32, 64):
        for x in range(36, 60):
            c.clear_px(x, y)

    return c


# =============================================================================
# 4. pr-f18-str-palisade-wall-h.png (4x2 = 64x32 px, structure)
#    Horizontally Seamless Sharpened Log & Rawhide-Lashed Palisade Fence
#    (strict x=0..63 wrap: 8 modular 8px stakes + continuous horizontal rails).
# =============================================================================


def build_palisade_wall_h(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 32)
    wood = pal["wood"]
    cedar = pal["cedar"]
    dwood = pal["darkwood"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    straw = pal["straw"]
    soil = pal["soil"]
    stone = pal["stone"]
    kuro = pal["kuro"]
    moss = pal["moss"]
    fol = pal["foliage"]
    red = pal["red"]
    aka = pal["aka"]
    crm = pal["cream"]

    def put_wrap(x: int, y: int, col: RGBA) -> None:
        if 0 <= y < 32:
            c.put(x % 64, y, col)

    # 1) Continuous horizontally-wrapping ground contact shadow & packed earth berm (y=26..31)
    for x in range(64):
        hn = hnoise(x % 32, 29, 1001)
        c.put(x, 31, kuro[0])
        c.put(x, 30, kuro[0] if hn < 180 else kuro[1])
        c.put(x, 29, soil[0] if hn < 150 else dwood[1])
        c.put(x, 28, soil[2] if hn < 145 else soil[3])
        c.put(x, 27, soil[3] if hn < 160 else moss[2])

    # Interstitial woven liana-wattle backing screen behind stake gaps (y=7..11, seamless mod 64)
    for x in range(64):
        for y in range(7, 12):
            weave = ((x + y) % 3 == 0)
            c.put(x, y, dwood[1] if y == 7 else (cha[2] if weave else dwood[2]))

    # 2) 8 Modular Sharpened 3/4 Timber Stakes (s=0..7, each 8px wide: x = s*8 .. s*8+7)
    # Periodic height & wood-species sequence so s=7 wraps seamlessly into s=0!
    tip_ys = [3, 1, 4, 2, 3, 1, 4, 2]
    cone_hs = [7, 8, 7, 8, 7, 8, 7, 8]
    species = [wood, cedar, fwood, wood, cedar, fwood, cedar, fwood]

    for s in range(8):
        x0 = s * 8
        x1 = x0 + 7
        cx_s = x0 + 3.5
        yt = tip_ys[s]
        ch = cone_hs[s]
        bark = species[s]
        seed = 1010 + s

        # Sharpened 3/4 conical adze-cut sapwood tip (y = yt .. yt + ch - 1)
        for y in range(yt, yt + ch):
            frac = (y - yt + 1) / ch
            half_w = max(0.7, 3.6 * frac)
            lx = max(x0, int(round(cx_s - half_w)))
            rx = min(x1, int(round(cx_s + half_w)))
            for x in range(lx, rx + 1):
                hn = hnoise(x, y, seed)
                if y == yt or x == lx or x == rx:
                    c.put(x, y, dwood[0] if x == rx else wood[1])
                elif x < cx_s - 0.5:
                    # Sunlit top-left sapwood facet
                    c.put(x, y, cedar[6] if y < yt + ch - 2 else straw[5])
                elif x < cx_s + 0.8:
                    c.put(x, y, straw[4] if hn < 170 else fwood[5])
                else:
                    # Shaded right sapwood facet
                    c.put(x, y, cedar[3] if hn < 165 else straw[2])

        # Cylindrical rough-bark log shaft (y = yt + ch .. 28)
        y_collar = yt + ch
        knot_y = 16 if (s % 2 == 0) else 25
        for y in range(y_collar, 29):
            for x in range(x0, x1 + 1):
                hn = hnoise(x, y, seed)
                dx = x - x0
                if dx == 0:
                    c.put(x, y, dwood[1] if y < 27 else dwood[0])
                elif dx == 7:
                    c.put(x, y, dwood[0])
                elif y == y_collar:
                    # V-shaped jagged bark line where axe cuts end
                    v_drop = 1 if dx in (3, 4) else 0
                    c.put(x, y + v_drop, cedar[4] if dx <= 3 else bark[2])
                    if v_drop:
                        c.put(x, y, straw[4] if dx == 3 else straw[3])
                elif abs(y - knot_y) <= 1 and dx in (3, 4) and s in (0, 4):
                    # Sculpted bark knot whorl on primary timber posts
                    c.put(x, y, dwood[1] if (dx == 4 and y == knot_y) else bark[4])
                else:
                    # Vertical bark ridges + lit-left / shaded-right cylinder shading
                    fissure = (dx in (2, 5) and hn < 52)
                    if fissure:
                        col = bark[1] if dx <= 3 else dwood[1]
                    elif dx in (1, 2):
                        col = bark[4] if hn < 170 else bark[5 % len(bark)]
                    elif dx in (3, 4):
                        col = bark[3] if hn < 165 else bark[2]
                    else:
                        col = bark[1] if hn < 175 else dwood[2]
                    c.put(x, y, col)

        # Lashed mammoth-bone spike caps on dominant tall stakes (s=1 and s=5)
        if s in (1, 5):
            c.put(x0 + 3, 0, crm[6])
            c.put(x0 + 4, 0, crm[4])
            c.put(x0 + 3, 1, crm[6])
            c.put(x0 + 4, 1, crm[5])
            c.put(x0 + 2, 2, dwood[0])
            c.put(x0 + 3, 2, red[4])  # red-ochre sinew binding collar
            c.put(x0 + 4, 2, red[3])
            c.put(x0 + 5, 2, dwood[0])

        # Tribal red-ochre war-paint band on alternating stakes (s=1, 3, 5, 7) at y=16..18
        if s % 2 == 1:
            for dx in range(1, 7):
                px = x0 + dx
                zig = 16 + (1 if dx in (3, 4) else 0)
                c.put(px, zig, red[4] if dx <= 3 else red[3])
                c.put(px, zig + 1, aka[5] if dx == 2 else red[2])
        # Small bleached bone fetish hung on stakes s=2 and s=6 at y=15..18
        elif s in (2, 6):
            c.put(x0 + 3, 15, straw[3])
            c.put(x0 + 3, 16, crm[6])
            c.put(x0 + 4, 16, crm[4])
            c.put(x0 + 3, 17, crm[5])
            c.put(x0 + 3, 18, crm[3])

    # 3) Upper & Lower Seamless Horizontal Split-Pole Crossbars (y=11..14 and y=20..23)
    # Runs continuously across x=0..63 so left/right edges match pixel-for-pixel!
    for rail_y, seed_r in ((11, 1050), (20, 1060)):
        for x in range(64):
            hn = hnoise(x % 32, rail_y, seed_r)
            c.put(x, rail_y, dwood[1])
            c.put(x, rail_y + 1, cedar[5] if hn < 130 else fwood[4])
            c.put(x, rail_y + 2, fwood[3] if hn < 165 else cedar[3])
            c.put(x, rail_y + 3, dwood[0])
            if c.get(x, rail_y + 4)[3] == 255 and c.get(x, rail_y + 4) != dwood[0]:
                c.put(x, rail_y + 4, dwood[1])

        # Rawhide X-lashing knots centered on each stake + seamless cord bridge across x=0/x=63
        for s in range(8):
            lc = s * 8 + 3
            for k in range(-2, 4):
                put_wrap(lc + k, rail_y + k, straw[4] if k <= 0 else cha[4])
                put_wrap(lc + 1 - k, rail_y + k, straw[5] if k <= 1 else cha[3])
            put_wrap(s * 8 - 1, rail_y + 1, cha[3])
            put_wrap(s * 8, rail_y + 1, straw[3])
            put_wrap(s * 8 - 1, rail_y + 2, cha[2])
            put_wrap(s * 8, rail_y + 2, cha[3])

    # Creeping jungle liana vine weaving seamlessly along upper rail & wrapping x=63 -> x=0
    for step_x in range(64):
        wave_y = 12 + int(round(math.sin((step_x / 64.0) * 4.0 * math.pi)))
        if step_x % 5 in (0, 1):
            put_wrap(step_x, wave_y, fol[4] if step_x % 2 == 0 else fol[3])
            if step_x % 16 == 0:
                put_wrap(step_x, wave_y + 1, fol[5])
                put_wrap(step_x + 1, wave_y + 2, fol[2])

    # 4) Slanted Front Timber Anchor Pegs & Rawhide Collar Ties Driven into Berm at s=0 and s=4
    for peg_s in (0, 4):
        px_base = peg_s * 8 + 4
        for dy in range(0, 6):
            bx = px_base + (dy // 2)
            by = 24 + dy
            put_wrap(bx - 1, by, dwood[0])
            put_wrap(bx, by, cedar[5] if dy < 3 else cedar[4])
            put_wrap(bx + 1, by, fwood[3])
            put_wrap(bx + 2, by, dwood[0])
        # Rawhide collar tie securing peg head to lower crossbar
        put_wrap(px_base - 1, 24, straw[4])
        put_wrap(px_base, 24, straw[5])
        put_wrap(px_base + 1, 24, cha[3])

    # Small emerald fern / jungle grass sprouts tucked into base berm crevices (wrapping mod 64)
    for sprout_x in (7, 23, 39, 51):
        put_wrap(sprout_x, 27, fol[4])
        put_wrap(sprout_x - 1, 26, fol[5])
        put_wrap(sprout_x + 1, 26, fol[3])
        put_wrap(sprout_x, 28, fol[2])

    # 5) Seamless wedged base stones & jungle moss tufts along footing (y=26..30, wrapped mod 64)
    # Stone at r_cx=0 straddles x=61..63 and x=0..3 so the horizontal tile seam is invisible!
    for r_cx, r_cy, rw, rh, mossy in (
        (0, 28, 3, 2, False),
        (13, 28, 4, 2, True),
        (28, 29, 3, 2, False),
        (45, 28, 4, 2, True),
        (56, 29, 3, 2, False),
    ):
        for dy in range(-rh, rh + 1):
            for dx in range(-rw, rw + 1):
                if (dx / rw) ** 2 + (dy / rh) ** 2 <= 1.0:
                    py = r_cy + dy
                    if dy == rh or dx == rw:
                        put_wrap(r_cx + dx, py, stone[0])
                    elif dy < 0:
                        put_wrap(r_cx + dx, py, moss[3] if (mossy and dx <= 0) else stone[4])
                    else:
                        put_wrap(r_cx + dx, py, stone[2] if dx > 0 else stone[3])

    return c


# =============================================================================
# 5. pr-f18-veh-dugout-outrigger-canoe.png (5x3 = 80x48 px, vehicle)
#    Hollowed Jungle-Cedar Dugout Canoe with foreground bamboo outrigger float,
#    lashed sapling cross-booms, bone-tipped harpoons & broad wooden paddles.
# =============================================================================


def build_dugout_outrigger_canoe(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(80, 48)
    wood = pal["wood"]
    cedar = pal["cedar"]
    dwood = pal["darkwood"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    straw = pal["straw"]
    crm = pal["cream"]
    kin = pal["kinari"]
    red = pal["red"]
    aka = pal["aka"]
    org = pal["orange"]
    mid = pal["midori"]
    fol = pal["foliage"]
    kuro = pal["kuro"]

    # Hull centerline & planform profile (x=4..75, y centered ~20, leaving y=35..46 for bamboo outrigger!)
    def hull_bounds(x: int) -> Optional[Tuple[int, int, int]]:
        if x < 4 or x > 76:
            return None
        # Sheer curve rises gently toward stern (x=4) and sweeping bird-totem prow (x=76)
        u = (x - 38.0) / 36.0
        sheer = -int(round(2.8 * (u * u)))
        if x < 16:
            half_b = 1.5 + 5.0 * ((x - 4) / 12.0) ** 0.75
        elif x > 60:
            half_b = 1.2 + 5.3 * ((76 - x) / 16.0) ** 0.8
        else:
            half_b = 6.5 - 0.4 * abs(x - 38) / 22.0
        yc = 19 + sheer
        y_top = int(round(yc - half_b * 0.78))
        y_rim_s = int(round(yc + half_b * 0.72))
        hull_depth = int(round(5.5 + 1.5 * (1.0 - abs(u))))
        return y_top, y_rim_s, y_rim_s + hull_depth

    # 1) Ground / beach contact shadow under main dugout hull & outrigger float
    for x in range(5, 76):
        hb = hull_bounds(x)
        if hb is not None:
            _, _, y_keel = hb
            for sy in range(y_keel, min(47, y_keel + 3)):
                c.put(x + 1, sy, kuro[0] if sy == y_keel else kuro[1])
    for x in range(15, 67):
        c.put(x + 1, 44, kuro[0])
        c.put(x + 1, 45, kuro[1])

    # Helper to draw a two-pass diagonal carved cedar paddle (outline pass then shaft + ochre blade pass)
    def draw_cedar_paddle(x0: int, y0: int, x1: int, y1: int) -> None:
        steps = 24
        for i in range(steps):
            t = i / (steps - 1.0)
            px, py = int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t))
            if t > 0.60:
                for dy in range(-3, 4):
                    for dx in range(-3, 4):
                        if abs(dx) + abs(dy) <= 3:
                            c.put(px + dx, py + dy, dwood[0])
            else:
                for dy in range(-1, 2):
                    for dx in range(-1, 2):
                        if abs(dx) + abs(dy) <= 1:
                            c.put(px + dx, py + dy, dwood[0])
        for i in range(steps):
            t = i / (steps - 1.0)
            px, py = int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t))
            if t > 0.60:
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        if abs(dx) + abs(dy) <= 2:
                            if 0.72 < t < 0.84:
                                c.put(px + dx, py + dy, red[4] if dy <= 0 else red[2])
                            else:
                                c.put(px + dx, py + dy, cedar[5] if dy <= 0 else fwood[4])
            else:
                c.put(px, py, cedar[6] if t < 0.16 else cedar[5])

    # 2) Rear / Stern Paddle resting diagonally behind stern gunwale
    draw_cedar_paddle(28, 18, 9, 7)

    # 3) Main Hollowed Jungle-Cedar Dugout Hull (3/4 open interior trough + painted starboard hull)
    for x in range(4, 77):
        hb = hull_bounds(x)
        if hb is None:
            continue
        y_top, y_rim_s, y_keel = hb
        hn_col = hnoise(x, 20, 1101)

        # North (far) gunwale rim (2px thick in 3/4 top-down)
        c.put(x, y_top, dwood[0])
        if y_rim_s - y_top >= 3:
            c.put(x, y_top + 1, cedar[5] if hn_col < 175 else fwood[5])
            c.put(x, y_top + 2, wood[2])

        # Hollowed fire-charred & adze-scooped interior cavity (y = y_top+3 .. y_rim_s-2)
        for y in range(y_top + 3, y_rim_s - 1):
            hn = hnoise(x, y, 1102)
            rib = (x in (19, 34, 49, 61))  # carved internal hull frame ribs
            if y == y_top + 3:
                c.put(x, y, dwood[1])  # interior shadow cast by north gunwale
            elif rib:
                c.put(x, y, wood[3] if y > y_top + 4 else wood[2])
            else:
                c.put(x, y, dwood[2] if hn < 150 else wood[1])

        # South (foreground) gunwale rim (bright 3/4 flat lip before vertical hull side)
        if y_rim_s > y_top + 1:
            c.put(x, y_rim_s - 1, cedar[6] if hn_col < 155 else cedar[5])
            c.put(x, y_rim_s, fwood[4] if hn_col < 170 else cedar[4])

        # Exterior 3/4 curved cedar hull side (y = y_rim_s+1 .. y_keel) with red-ochre & cream war-paint!
        for y in range(y_rim_s + 1, y_keel + 1):
            hn = hnoise(x, y, 1103)
            rel = (y - (y_rim_s + 1)) / max(1, y_keel - (y_rim_s + 1))
            if y == y_keel or x in (4, 76):
                c.put(x, y, dwood[0])
            elif 14 <= x <= 66 and y == y_rim_s + 2:
                # Cream & red-ochre shark-tooth / wave war-paint frieze along upper hull!
                tooth = (x % 4)
                if tooth in (0, 1):
                    c.put(x, y, red[4] if tooth == 0 else red[3])
                else:
                    c.put(x, y, crm[5] if tooth == 2 else aka[5])
            elif 14 <= x <= 66 and y == y_rim_s + 3 and (x % 4 == 0):
                c.put(x, y, red[3])
            elif rel < 0.45:
                c.put(x, y, fwood[3] if hn < 165 else cedar[3])
            elif rel < 0.78:
                c.put(x, y, wood[2] if hn < 165 else fwood[2])
            else:
                c.put(x, y, dwood[2] if hn < 170 else wood[1])

    # Carved Prehistoric Sea-Raptor / Serpent Totem Prow Finial at bow (x=71..78, y=9..18)
    prow_pixels = [
        (72, 14, cedar[4]), (73, 13, cedar[5]), (74, 12, cedar[5]), (75, 11, cedar[6]),
        (76, 11, cedar[5]), (77, 12, red[4]),   (74, 13, red[4]),   (75, 12, crm[6]),  # painted totem eye
        (73, 14, fwood[3]), (74, 14, fwood[3]), (75, 13, wood[2]),  (76, 13, dwood[0]),
        (71, 13, dwood[0]), (72, 12, dwood[0]), (73, 11, dwood[0]), (74, 10, dwood[0]),
        (75, 10, dwood[0]), (76, 10, dwood[0]), (77, 11, dwood[0]), (78, 12, dwood[0]),
    ]
    for px, py, col in prow_pixels:
        c.put(px, py, col)

    # Three cross-fitted cedar thwarts (plank seats) inside the hollowed hull (x=21, 39, 55)
    for tx in (21, 39, 55):
        hb = hull_bounds(tx)
        if hb is not None:
            yt, yrs, _ = hb
            for y in range(yt + 2, yrs):
                c.put(tx - 1, y, wood[1])
                c.put(tx, y, cedar[5] if y < yrs - 1 else cedar[4])
                c.put(tx + 1, y, fwood[3])
                c.put(tx + 2, y, dwood[1])

    # Woven reed fish-trap basket + coiled rawhide harpoon rope tucked in stern cavity (x=12..18, y=16..20)
    for by in range(16, 21):
        for bx in range(13, 19):
            if bx in (13, 18) or by in (16, 20):
                c.put(bx, by, straw[1])
            else:
                c.put(bx, by, straw[4] if (bx + by) % 2 == 0 else cha[5])

    # 4) Two Barbed Bone-Tipped Harpoons Stowed Lengthwise Inside/Across Canoe (x=23..66, y=17..22)
    for hy, hx0, hx1 in ((18, 24, 62), (21, 27, 65)):
        # Straight ash/cedar harpoon shaft
        for hx in range(hx0, hx1 - 5):
            c.put(hx, hy, cha[6] if hx % 5 != 0 else cha[4])
        # Red-ochre sinew socket binding
        c.put(hx1 - 5, hy, red[4])
        c.put(hx1 - 4, hy, red[3])
        # Gleaming barbed bleached-bone harpoon head + side barbs!
        for bx in range(hx1 - 3, hx1 + 1):
            c.put(bx, hy, crm[6] if bx < hx1 else crm[5])
        c.put(hx1 - 2, hy - 1, crm[5])  # upper bone barb
        c.put(hx1 - 3, hy + 1, kin[4])  # lower bone barb

    # 5) Curved Sapling Outrigger Cross-Booms (Ako) & Segmented Green-Gold Bamboo Float (Ama)
    # Two arched sapling booms lashed to gunwales at x=26 and x=51, curving forward/down to bamboo float at y=40
    for boom_x in (26, 51):
        hb = hull_bounds(boom_x)
        y_gun_n = hb[0] + 1 if hb else 14
        y_gun_s = hb[1] if hb else 25
        # Boom spans across hull width and arches down to foreground outrigger float (y=40)
        for y in range(y_gun_n, 41):
            curve_dx = int(round(1.5 * math.sin((y - y_gun_n) / 26.0 * math.pi)))
            bx = boom_x + curve_dx
            c.put(bx - 1, y, dwood[0])
            c.put(bx, y, cedar[5] if y < 34 else cedar[4])
            c.put(bx + 1, y, fwood[3])
            c.put(bx + 2, y, dwood[0])
        # Crisscross rawhide lashings where booms cross gunwales
        for ly in (y_gun_n, y_gun_s):
            for dx in range(-1, 3):
                c.put(boom_x + dx, ly, straw[4] if dx <= 0 else cha[3])
                c.put(boom_x + dx, ly + 1, cha[4] if dx <= 0 else straw[2])

    # Sleek Segmented Giant Jungle-Bamboo Outrigger Float (Ama) in foreground (x=13..67, y=38..43)
    for x in range(13, 68):
        # Upturned hydrodynamic pointed bamboo bow & stern tips
        if x < 19:
            tip_shift = (19 - x) // 2
            thick = max(2, (x - 12))
        elif x > 60:
            tip_shift = (x - 60) // 2
            thick = max(2, (68 - x))
        else:
            tip_shift = 0
            thick = 5
        yt_b = 39 - tip_shift
        yb_b = yt_b + thick
        is_node = (x in (21, 30, 39, 48, 57))
        for y in range(yt_b, yb_b + 1):
            if y in (yt_b, yb_b) or x in (13, 67):
                c.put(x, y, mid[0])
            elif is_node:
                # Raised bamboo culm node ring
                c.put(x, y, straw[4] if y == yt_b + 1 else mid[2])
            elif y == yt_b + 1:
                c.put(x, y, mid[6] if (x % 3 != 0) else straw[5])  # glossy sunlit bamboo top
            elif y == yt_b + 2:
                c.put(x, y, mid[4])
            else:
                c.put(x, y, mid[2])

    # Rawhide X-lashings securing cross-booms to the bamboo outrigger float (x=26, 51)
    for lx in (26, 51):
        for dy in range(38, 44):
            for dx in range(-2, 3):
                if abs(dx) == abs(dy - 40) or (abs(dx) <= 1 and dy in (39, 41)):
                    c.put(lx + dx, dy, straw[5] if dy <= 40 else cha[3])

    # 6) Second Broad Carved Cedar Paddle resting diagonally across fore-gunwale (x=39..58, y=21..35)
    draw_cedar_paddle(39, 21, 58, 35)

    return c


# =============================================================================
# 6. pr-f18-veh-mammoth-travois-sled.png (4x3 = 64x48 px, vehicle)
#    Heavy Timber & Rawhide A-Frame Hunter Travois Drag-Sled loaded with
#    lashed shaggy pelts, curved bleached mammoth tusk & woven reed baskets.
# =============================================================================


def build_mammoth_travois_sled(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 48)
    wood = pal["wood"]
    cedar = pal["cedar"]
    dwood = pal["darkwood"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    straw = pal["straw"]
    soil = pal["soil"]
    crm = pal["cream"]
    kin = pal["kinari"]
    yel = pal["yellow"]
    red = pal["red"]
    aka = pal["aka"]
    brick = pal["brick"]
    kuro = pal["kuro"]
    glass = pal["glass"]

    # Geometry of the 3/4 A-Frame Travois:
    # Rear dragging runner tips touch ground at left:
    #   - Far/North pole: (x=5, y=15)  -> converges to raised front hitch apex (x=59, y=21)
    #   - Near/South pole: (x=3, y=42) -> converges to raised front hitch apex (x=60, y=26)
    # Forked wooden prop-leg under front hitch (x=53..56, y=24..37) keeps hitch elevated in 3/4 view!

    def north_pole_y(x: int) -> float:
        return 15.0 + (21.0 - 15.0) * ((x - 5.0) / 54.0)

    def south_pole_y(x: int) -> float:
        return 42.0 + (26.0 - 42.0) * ((x - 3.0) / 57.0)

    # 1) Ground Contact Shadows under rear dragging tips, cargo frame, and front forked prop-leg
    for x in range(4, 15):
        yn = int(round(north_pole_y(x)))
        c.put(x + 1, yn + 1, kuro[0])
        c.put(x + 1, yn + 2, kuro[1])
    for x in range(3, 59):
        # Continuous ground-plane shadow connecting rear runner contact (x=3,y=43) to front prop foot (x=56,y=37)
        yg = int(round(43.5 - 6.5 * ((x - 3.0) / 55.0)))
        c.put(x, yg, kuro[0])
        if yg + 1 < 48:
            c.put(x, yg + 1, kuro[1])
    # Shadow pool beneath loaded central cargo platform (x=13..49, y=25..42)
    for y in range(25, 43):
        for x in range(13, 50):
            yg = 43.0 - 6.5 * ((x - 3.0) / 55.0)
            if north_pole_y(x) + 4 <= y <= yg:
                c.put(x, y, kuro[0] if y < yg - 1 else kuro[1])

    # 2) Front Forked Wooden Rest-Prop supporting the raised A-frame hitch (x=52..56, y=24..37)
    for py in range(24, 38):
        px = 54 + (py - 24) // 5
        c.put(px - 1, py, dwood[0])
        c.put(px, py, cedar[4] if py < 33 else soil[2])
        c.put(px + 1, py, wood[2])
        c.put(px + 2, py, dwood[0])
    c.hspan(53, 58, 37, kuro[0])

    # 3) Far (North) Peeled-Spruce Drag Pole + Cross-Lashed Sapling Rungs + Rawhide Webbing
    for x in range(5, 60):
        yc = int(round(north_pole_y(x)))
        scuffed = x < 11  # mud/stone-burnished dragging runner tail
        c.put(x, yc - 2, dwood[0])
        c.put(x, yc - 1, soil[3] if scuffed else cedar[5])
        c.put(x, yc, soil[2] if scuffed else fwood[3])
        c.put(x, yc + 1, dwood[0])

    # Four sturdy cross-rungs spanning between North & South poles (at x=14, 24, 35, 46)
    for rx_base in (14, 24, 35, 46):
        yn = int(round(north_pole_y(rx_base)))
        ys = int(round(south_pole_y(rx_base)))
        steps = max(1, ys - yn)
        for s in range(steps + 1):
            t = s / steps
            px = int(round(rx_base - 1.5 * t))
            py = yn + s
            c.put(px - 1, py, dwood[0])
            c.put(px, py, cedar[4] if s % 3 != 0 else fwood[4])
            c.put(px + 1, py, wood[2])
            c.put(px + 2, py, dwood[0])

    # Woven crisscross rawhide thong lattice stretched across the A-frame bed (x=15..46)
    for x in range(15, 46):
        yn = int(round(north_pole_y(x))) + 1
        ys = int(round(south_pole_y(x))) - 1
        for y in range(yn, ys + 1):
            if (x + y) % 5 == 0 or (x - y) % 5 == 0:
                c.put(x, y, straw[3] if (x + y) % 2 == 0 else cha[3])

    # 4) Rich 3/4 Expedition Cargo Load Mounted on the Travois Frame!
    # (A) Thick Rolled Shaggy Russet Mammoth Pelt Bundle at rear-left (x=12..33, y=10..30)
    for y in range(10, 31):
        for x in range(12, 34):
            # Tilted 3/4 cylindrical fur roll with visible spiral end-cap on left (x=12..18, y=14..28)
            dx_end = (x - 15.5) / 4.0
            dy_end = (y - 21.0) / 6.8
            d_end = math.hypot(dx_end, dy_end)
            in_body = (
                15 <= x <= 32
                and (11 + (x - 15) * 0.12) <= y <= (28 - (x - 15) * 0.08)
            )
            if d_end <= 1.0 or in_body:
                hn = hnoise(x, y, 1201)
                if d_end <= 1.0 and x <= 19:
                    # 3/4 rolled hide spiral cross-section (warm suede flesh side + dark fur seam)
                    if d_end > 0.84:
                        c.put(x, y, cha[0])
                    elif abs(d_end - 0.52) < 0.14:
                        c.put(x, y, dwood[1])  # spiral hide roll crease
                    else:
                        c.put(x, y, straw[4] if y < 21 else straw[2])
                else:
                    # Shaggy tufted mammoth wool texture (clustered 2-3px fur locks, never 1px salt noise!)
                    tuft = hnoise(x // 2, y // 2, 1202)
                    top_edge = int(round(11 + (x - 15) * 0.12))
                    bot_edge = int(round(28 - (x - 15) * 0.08))
                    if y in (top_edge, bot_edge) or x == 32:
                        c.put(x, y, cha[0] if y == bot_edge else cha[1])
                    elif y <= top_edge + 4:
                        c.put(x, y, cha[5] if tuft > 110 else brick[4])
                    elif y >= bot_edge - 3:
                        c.put(x, y, cha[1] if hn < 160 else wood[1])
                    else:
                        c.put(x, y, cha[3] if tuft > 120 else (cha[4] if hn > 165 else brick[2]))

    # Folded Spotted Saber-Cat / Steppe-Deer Tan Hide draped beside/over fur roll (x=24..38, y=14..32)
    for y in range(15, 32):
        for x in range(25, 38):
            if (x - 31) ** 2 / 42.0 + (y - 23.5) ** 2 / 68.0 <= 1.0:
                hn = hnoise(x, y, 1205)
                edge = (x - 31) ** 2 / 42.0 + (y - 23.5) ** 2 / 68.0 > 0.80
                spot = ((x - 26) % 4 == 1 and (y - 16) % 4 == 1)
                if edge:
                    c.put(x, y, cha[1])
                elif spot:
                    c.put(x, y, cha[2])
                elif y < 22:
                    c.put(x, y, yel[4] if hn < 165 else straw[5])
                else:
                    c.put(x, y, yel[2] if hn < 165 else straw[3])

    # (B) Two Round 3/4 Coiled Reed & Willow Hunter Baskets at mid-front of sled (x=33..48, y=18..34)
    # Basket 1 (upper-right x=36..47, y=17..26): open rim brimming with smoked red meat & flint nodules
    for y in range(17, 27):
        for x in range(36, 48):
            dx, dy = (x - 41.5) / 5.8, (y - 21.5) / 4.8
            d = math.hypot(dx, dy)
            if d <= 1.0:
                if d > 0.82:
                    c.put(x, y, straw[0] if y > 21 else straw[1])
                elif y <= 21 and math.hypot((x - 41.5) / 4.4, (y - 19.5) / 2.4) <= 1.0:
                    # Smoked crimson mammothjerky strips & dark flint cores inside open basket mouth!
                    if x < 42:
                        c.put(x, y, red[4] if (x + y) % 2 == 0 else aka[3])
                    else:
                        c.put(x, y, kuro[4] if y == 19 else kuro[2])
                else:
                    coil = y % 2 == 0
                    c.put(x, y, straw[4] if (coil and x < 43) else (straw[3] if coil else cha[4]))

    # Basket 2 (foreground x=30..42, y=24..34): domed woven lid with red-ochre band
    for y in range(24, 35):
        for x in range(30, 43):
            dx, dy = (x - 36.0) / 6.2, (y - 29.0) / 5.2
            d = math.hypot(dx, dy)
            if d <= 1.0:
                if d > 0.83:
                    c.put(x, y, straw[0] if y > 29 else straw[1])
                elif y == 29:
                    c.put(x, y, red[3] if x < 39 else red[2])  # woven ochre stripe
                elif y < 28:
                    c.put(x, y, straw[5] if x < 37 else straw[4])  # 3/4 domed lid + knob
                else:
                    c.put(x, y, straw[3] if (x + y) % 2 == 0 else cha[3])
    c.put(36, 25, cha[2])  # lid loop handle

    # (C) Gleaming Curved Bleached Mammoth Tusk Lashed Lengthwise Across Top of Cargo! (2-pass ivory curve)
    for i in range(38):
        t = i / 37.0
        tx = 15.0 + 32.0 * t
        ty = 13.5 + 2.2 * math.sin(math.pi * t) - 6.5 * (t ** 2.1)
        tr = 2.6 * (1.0 - 0.68 * t)
        ri = max(1, int(round(tr + 1)))
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                if math.hypot(dx, dy) <= tr + 0.35:
                    c.put(int(round(tx + dx)), int(round(ty + dy)), crm[0] if dy >= 0 else straw[1])
    for i in range(38):
        t = i / 37.0
        tx = 15.0 + 32.0 * t
        ty = 13.5 + 2.2 * math.sin(math.pi * t) - 6.5 * (t ** 2.1)
        core_r = max(0.55, 2.6 * (1.0 - 0.68 * t) - 0.75)
        ri = max(1, int(round(core_r + 1)))
        strap = (0.22 < t < 0.29) or (0.58 < t < 0.65)
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                dist = math.hypot(dx, dy)
                if dist <= core_r:
                    px, py = int(round(tx + dx)), int(round(ty + dy))
                    if strap:
                        c.put(px, py, red[4] if dy <= 0 else red[2])
                    elif dy <= 0:
                        c.put(px, py, crm[6] if dist < core_r * 0.55 else crm[5])
                    else:
                        c.put(px, py, crm[4] if dist < core_r * 0.7 else kin[3])

    # Knapped Obsidian-Tipped Hunter Spear strapped diagonally alongside cargo (x=14..49, y=18..25)
    for i in range(32):
        t = i / 31.0
        sx = int(round(14 + 31 * t))
        sy = int(round(25 - 5 * t))
        c.put(sx, sy, cha[6] if i % 4 != 0 else cha[4])
        c.put(sx, sy + 1, dwood[1])
    # Leaf-shaped dark blue-black obsidian spearhead at front (x=46..51, y=19..21)
    for dx, dy, col in (
        (0, 0, red[4]), (1, -1, glass[5]), (1, 0, glass[3]), (1, 1, kuro[1]),
        (2, -1, glass[4]), (2, 0, kuro[3]), (2, 1, kuro[0]),
        (3, 0, glass[5]), (4, 0, kuro[2]), (5, 0, kuro[0]),
    ):
        c.put(45 + dx, 20 + dy, col)

    # Tightly Cinched Rawhide Tie-Down Ropes Crossing Cargo Bundle down to A-Frame Poles
    for rope_x0, rope_x1 in ((20, 18), (29, 27), (40, 39)):
        y_top_r = 12 if rope_x0 < 35 else 17
        y_bot_r = int(round(south_pole_y(rope_x1))) - 1
        c.line(rope_x0, y_top_r, rope_x1, y_bot_r, straw[4])
        c.line(rope_x0 + 1, y_top_r, rope_x1 + 1, y_bot_r, cha[2])

    # 5) Foreground (South) Peeled-Spruce Drag Pole + Front Rawhide Harness Hitch Apex!
    # Drawn last so foreground pole cleanly overlaps bottom edge of cargo & cross-rungs in 3/4 view!
    for x in range(3, 61):
        yc = int(round(south_pole_y(x)))
        scuffed = x < 10
        c.put(x, yc - 2, dwood[0])
        c.put(x, yc - 1, soil[4] if scuffed else cedar[6])  # bright sunlit 3/4 top edge of pole
        c.put(x, yc, soil[3] if scuffed else fwood[4])
        c.put(x, yc + 1, wood[1])
        c.put(x, yc + 2, dwood[0])
        # Rawhide cross-rung knots along foreground pole
        if x in (13, 23, 34, 45):
            for dx in range(-1, 2):
                c.put(x + dx, yc - 1, straw[5])
                c.put(x + dx, yc, straw[3] if dx <= 0 else cha[3])

    # Heavy Rawhide Nose-Collar & Carved Bone Hitch Toggle at A-Frame Apex (x=54..62, y=19..28)
    for y in range(20, 28):
        for x in range(55, 61):
            if x in (55, 60) or y in (20, 27):
                c.put(x, y, dwood[0])
            else:
                c.put(x, y, straw[4] if (x + y) % 2 == 0 else cha[4])
    # Braided rawhide towing loop + carved bone toggle at far right (x=60..62, y=22..26)
    c.put(61, 22, straw[4])
    c.put(62, 23, straw[3])
    c.put(62, 24, crm[6])  # bone toggle pin
    c.put(62, 25, crm[4])
    c.put(61, 26, cha[3])

    return c


# =============================================================================
# CLI Entrypoint — Stage in tempfile.TemporaryDirectory, Verify, and Install
# =============================================================================


SPRITE_BUILDERS: List[Tuple[str, Tuple[int, int], Callable[[Palette], PixelCanvas]]] = [
    ("pr-f18-str-sun-stonehenge-altar", (96, 80), build_sun_stonehenge_altar),
    ("pr-f18-str-log-vine-bridge-h", (96, 48), build_log_vine_bridge_h),
    ("pr-f18-str-bone-palisade-gate", (96, 64), build_bone_palisade_gate),
    ("pr-f18-str-palisade-wall-h", (64, 32), build_palisade_wall_h),
    ("pr-f18-veh-dugout-outrigger-canoe", (80, 48), build_dugout_outrigger_canoe),
    ("pr-f18-veh-mammoth-travois-sled", (64, 48), build_mammoth_travois_sled),
]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F21 prehistoric megaliths, bridges, palisades & dugout canoe (6 3/4 sprites)."
    )
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--preview-4x-dir", type=Path, default=None)
    args = parser.parse_args(argv)

    pal, allowed_rgb = load_palette(args.palette)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.preview_4x_dir is not None:
        args.preview_4x_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f21_stage_") as tmp_dir:
        stage_root = Path(tmp_dir)
        staged_files: List[Tuple[str, Path, Dict[str, int], Tuple[int, int]]] = []

        for sprite_id, expected_dim, builder_fn in SPRITE_BUILDERS:
            canvas = builder_fn(pal)
            if (canvas.w, canvas.h) != expected_dim:
                raise RuntimeError(
                    f"{sprite_id}: expected {expected_dim}, got {(canvas.w, canvas.h)}"
                )
            stats = verify_canvas(canvas, allowed_rgb, sprite_id)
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
