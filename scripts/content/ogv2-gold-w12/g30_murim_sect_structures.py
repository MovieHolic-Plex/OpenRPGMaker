#!/usr/bin/env python3
"""
Worker G30 — murim-wuxia Sect & Training Structures (6 Gold Standard 3/4 Sprites)
Target palette: harness/object-gen-v2/palettes/murim-wuxia.json (strict pv=0, av=0, zero #000000)

Sprites authored (16px grid):
  1. mu-w12-demon-blood-altar.png      (6x5 = 96x80 px) — 천마신교 흑요석 혈단
  2. mu-w12-poison-valley-cauldron.png (4x4 = 64x64 px) — 만독곡 백독 대가마솥
  3. mu-w12-sword-graveyard.png        (5x4 = 80x64 px) — 은거지 검총 칼무덤
  4. mu-w12-plum-blossom-poles.png     (4x3 = 64x48 px) — 경공 매화장 말뚝 진법
  5. mu-w12-wooden-dummy-pair.png      (3x2 = 48x32 px) — 무관 목인장 한 쌍
  6. mu-w12-bamboo-bridge-v.png        (3x5 = 48x80 px) — 산곡 청죽 세로 출렁다리
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from PIL import Image

RGBA = Tuple[int, int, int, int]
Palette = Dict[str, List[RGBA]]

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/murim-wuxia.json"
DEFAULT_OUT = REPO_ROOT / "tiledata/murim-wuxia/ogv2-w12/_stage_g30"


# =============================================================================
# Palette & Low-Level Pixel Canvas Primitives (No Flat Box Macros)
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
    """Deterministic integer spatial hash in 0..255 for organic pixel placement."""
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

    def plot_bitmap(
        self,
        ox: int,
        oy: int,
        rows: Sequence[str],
        legend: Dict[str, RGBA],
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in legend:
                    self.put(ox + dx, oy + dy, legend[ch])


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
            r, g, b, a = canvas.get(x, y)
            if a == 0:
                continue
            if a != 255:
                av += 1
            opaque += 1
            if (r, g, b) == (0, 0, 0):
                pb += 1
            if (r, g, b) not in allowed_rgb:
                pv += 1
    if pv or av or pb:
        raise RuntimeError(
            f"{sprite_id} failed self-check: pv={pv}, av={av}, pure_black={pb}"
        )
    return {"opaque": opaque, "pv": pv, "av": av, "pb": pb}


# =============================================================================
# 1. mu-w12-demon-blood-altar.png (6x5 tiles = 96x80 px — 천마신교 흑요석 혈단)
# =============================================================================


def build_demon_blood_altar(pal: Palette) -> PixelCanvas:
    """
    6x5 (96x80) Heavenly Demon Cult Obsidian Blood Altar:
      - Two-tier octagonal dark obsidian dais (kuro/kawara/ink/stone) with 3/4 top planes
        and carved south cliff masonry + demon-fang niches.
      - Central south stone stairway (8 steps) with obsidian dragon-claw cheek balustrades
        and crimson blood-silk runner.
      - Glowing sunken crimson rune circuit carved into the upper 3/4 platform.
      - Sunken elliptical crimson blood-pool basin in center with ripples, bubbles, and
        sacrificial obsidian fang pedestal.
      - 4 corner bronze demon-skull braziers burning with multi-layered crimson-amber flames.
      - Rear demon-stele centerpiece flanked by twin tattered Heavenly Demon silk banners
        bearing golden crescent-flame emblems.
    """
    c = PixelCanvas(96, 80)
    kuro = pal["kuro"]
    kawara = pal["kawara"]
    ink = pal["ink"]
    stone = pal["stone"]
    pave = pal["pavement"]
    red = pal["red"]
    maple = pal["maple"]
    aka = pal["aka"]
    orange = pal["orange"]
    yellow = pal["yellow"]
    pink = pal["pink"]
    rooftile = pal["rooftile"]
    cha = pal["cha"]
    cream = pal["cream"]
    steel = pal["steel"]

    def oct_Span_tier1(y: int) -> Optional[Tuple[int, int]]:
        # Horizontal 3/4 octagonal top of Tier 1: y=39..65, x=5..90 with 12px bevels
        if y < 39 or y > 65:
            return None
        bevel = 0
        if y < 48:
            bevel = (48 - y) * 12 // 9
        elif y > 57:
            bevel = (y - 57) * 12 // 8
        return (5 + bevel, 90 - bevel)

    def oct_Span_tier2(y: int) -> Optional[Tuple[int, int]]:
        # Horizontal 3/4 octagonal top of Tier 2: y=21..52, x=15..80 with 10px bevels
        if y < 21 or y > 52:
            return None
        bevel = 0
        if y < 29:
            bevel = (29 - y) * 10 // 8
        elif y > 45:
            bevel = (y - 45) * 10 // 7
        return (15 + bevel, 80 - bevel)

    # 1. Cast ground shadow beneath octagonal plinth (bottom-right daylight offset)
    for y in range(44, 79):
        y_ref = min(65, max(39, y - 12))
        sp = oct_Span_tier1(y_ref)
        if sp is None:
            continue
        lx, rx = sp
        c.hspan(lx + 2, min(94, rx + 3), y, ink[0])
        if y >= 76:
            c.hspan(lx + 4, min(93, rx + 2), y, kuro[0])
    # Extra shadow under central stair landing
    for y in range(76, 80):
        pad = 79 - y
        c.hspan(32 - pad, 65 + pad, y, kuro[0])

    # 2. Tier 1 South Cliff Wall (y=58..76, vertical extrusion of 10px below front edges)
    wall_h1 = 10
    for x in range(5, 91):
        # Find southernmost top y at this x for Tier 1
        y_front = -1
        for yy in range(65, 38, -1):
            sp = oct_Span_tier1(yy)
            if sp and sp[0] <= x <= sp[1]:
                y_front = yy
                break
        if y_front < 55:
            continue
        y_bot = y_front + wall_h1
        is_left_bevel = x < 17
        is_right_bevel = x > 78
        for y in range(y_front + 1, y_bot + 1):
            dy = y - y_front
            if dy == wall_h1 or x in (5, 90):
                c.put(x, y, kuro[0])
                continue
            # Ashlar course lines every 3px
            course = dy // 3
            mortar_h = (dy % 3 == 0)
            joint_x = ((x + course * 5) % 9 == 0)
            if is_left_bevel:
                col = kawara[3] if not (mortar_h or joint_x) else kuro[1]
                if dy == 1:
                    col = kawara[4]
            elif is_right_bevel:
                col = kuro[1] if not (mortar_h or joint_x) else kuro[0]
                if dy == 1:
                    col = kuro[2]
            else:
                col = kuro[2] if (hnoise(x, y, 11) % 3 != 0) else kawara[2]
                if mortar_h or joint_x:
                    col = kuro[1]
                if dy == 1:
                    col = kuro[4]
                elif dy == wall_h1 - 1:
                    col = ink[0]
            c.put(x, y, col)

    # Carved crimson blood-fang niches on Tier 1 south panels (flanking central stairs)
    for panel_x in (20, 27, 65, 72):
        for nx in range(panel_x, panel_x + 5):
            for ny in range(68, 74):
                if nx in (panel_x, panel_x + 4) or ny in (68, 73):
                    c.put(nx, ny, kuro[0])
                else:
                    glow = red[3] if (nx == panel_x + 2 and ny in (70, 71)) else maple[2]
                    c.put(nx, ny, glow)

    # 3. Tier 1 Horizontal 3/4 Octagonal Apron Surface (y=39..65)
    for y in range(39, 66):
        sp = oct_Span_tier1(y)
        if not sp:
            continue
        lx, rx = sp
        for x in range(lx, rx + 1):
            # Contour & sunlit bevel rim
            sp_prev = oct_Span_tier1(y - 1)
            sp_next = oct_Span_tier1(y + 1)
            on_n = sp_prev is None or x < sp_prev[0] or x > sp_prev[1]
            on_s = sp_next is None or x < sp_next[0] or x > sp_next[1]
            if x == lx or x == rx or on_n:
                if x <= 48 and y <= 52:
                    c.put(x, y, kuro[0] if (x == lx or y == 39) else kawara[4])
                else:
                    c.put(x, y, kuro[0])
                continue
            if x == lx + 1 or (y == 40 and lx + 2 <= x <= rx - 2):
                c.put(x, y, kawara[5] if x < 62 else kawara[3])
                continue
            if on_s:
                c.put(x, y, kuro[5] if x < 55 else kuro[3])
                continue
            # Obsidian flagstone courses on apron
            slab_y = (y - 39) % 5 == 0
            slab_x = ((x + ((y - 39) // 5) * 6) % 11 == 0)
            if slab_y or slab_x:
                c.put(x, y, kuro[1])
            else:
                v = hnoise(x // 2, y // 2, 17) % 5
                if x < 42 and y < 52:
                    c.put(x, y, kawara[3] if v < 2 else kuro[3])
                else:
                    c.put(x, y, kuro[2] if v < 3 else pave[1])

    # Shadow cast by Tier 2 onto Tier 1 apron
    for y in range(25, 63):
        sp2 = oct_Span_tier2(min(52, max(21, y - 9)))
        if not sp2:
            continue
        for x in range(sp2[0] + 2, min(88, sp2[1] + 4)):
            sp1 = oct_Span_tier1(y)
            if sp1 and sp1[0] < x < sp1[1]:
                c.put(x, y, ink[0])

    # 4. Tier 2 South Cliff Wall (y=46..61, vertical height 9px)
    wall_h2 = 9
    for x in range(15, 81):
        y_front = -1
        for yy in range(52, 20, -1):
            sp = oct_Span_tier2(yy)
            if sp and sp[0] <= x <= sp[1]:
                y_front = yy
                break
        if y_front < 44:
            continue
        for y in range(y_front + 1, y_front + wall_h2 + 1):
            dy = y - y_front
            if dy == wall_h2 or x in (15, 80):
                c.put(x, y, kuro[0])
                continue
            mortar = (dy % 3 == 0) or ((x + (dy // 3) * 4) % 8 == 0)
            if x < 25:
                col = kawara[3] if not mortar else kuro[1]
            elif x > 70:
                col = kuro[1] if not mortar else kuro[0]
            else:
                col = kuro[2] if not mortar else kuro[1]
                if dy == 1:
                    col = kawara[4]
                # Glowing blood-rune frieze along Tier 2 front wall
                if 28 <= x <= 67 and dy in (4, 5) and (x % 4 in (1, 2)):
                    col = red[3] if dy == 4 else maple[2]
            c.put(x, y, col)

    # 5. Tier 2 Horizontal 3/4 Sanctum Platform (y=21..52)
    for y in range(21, 53):
        sp = oct_Span_tier2(y)
        if not sp:
            continue
        lx, rx = sp
        sp_prev = oct_Span_tier2(y - 1)
        sp_next = oct_Span_tier2(y + 1)
        for x in range(lx, rx + 1):
            on_n = sp_prev is None or x < sp_prev[0] or x > sp_prev[1]
            on_s = sp_next is None or x < sp_next[0] or x > sp_next[1]
            if x == lx or x == rx or on_n:
                c.put(x, y, kuro[0])
                continue
            if x == lx + 1 or (y == 22 and lx + 2 <= x <= rx - 2):
                c.put(x, y, kuro[6] if x < 54 else kawara[4])
                continue
            if on_s:
                c.put(x, y, kuro[5] if x < 54 else kuro[4])
                continue
            # Fine fitted obsidian ritual slabs
            joint = ((y - 21) % 6 == 0) or (((x + ((y - 21) // 6) * 5) % 10) == 0)
            if joint:
                c.put(x, y, kuro[2])
            else:
                rad = math.hypot((x - 47.5) * 0.75, (y - 36.5) * 1.15)
                if rad < 21:
                    c.put(x, y, kawara[2] if hnoise(x, y, 23) % 3 else kuro[3])
                else:
                    n = hnoise(x, y, 29) % 4
                    c.put(x, y, kuro[3] if n < 2 else (kawara[3] if x < 48 else kuro[2]))

    # 6. Carved Crimson Rune Channels on the 3/4 Sanctum Top (y=23..50)
    cx_p, cy_p = 47.5, 36.5
    for y in range(23, 51):
        sp = oct_Span_tier2(y)
        if not sp:
            continue
        for x in range(sp[0] + 3, sp[1] - 2):
            dx = (x - cx_p) / 23.0
            dy = (y - cy_p) / 12.5
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Outer ritual ring + inner seal ring + 8 cardinal/diagonal blood conduits
            on_outer_ring = 0.88 <= r <= 0.96
            on_mid_ring = 0.64 <= r <= 0.71
            spoke = False
            if 0.50 <= r <= 0.95:
                if abs(y - 36) <= 0 or abs(x - 47) <= 1 or abs(x - 48) <= 0:
                    spoke = True
                # Diagonal conduits scaled for 3/4 foreshortening
                if abs(abs(x - cx_p) * 0.54 - abs(y - cy_p)) < 0.75:
                    spoke = True
            if on_outer_ring or on_mid_ring or spoke:
                # Chiseled dark groove rim + molten crimson blood channel
                pulse = (math.sin(ang * 4.0) > 0.35) or (on_outer_ring and spoke)
                if pulse:
                    c.put(x, y, orange[4] if (x + y) % 3 == 0 else red[4])
                else:
                    c.put(x, y, red[3] if (x + y) % 2 == 0 else maple[3])
                # Subtle dark recessed shadow on north pixel if still plain stone
                if c.get(x, y - 1) in (kuro[3], kawara[3], kawara[2]):
                    c.put(x, y - 1, maple[1])

    #Four arcane rune nodes at E/W/NW/NE of the top platform
    for rx_n, ry_n in ((25, 36), (70, 36), (33, 27), (62, 27), (33, 45), (62, 45)):
        for oy in range(-2, 3):
            for ox in range(-2, 3):
                dist = abs(ox) + abs(oy)
                if dist == 3:
                    c.put(rx_n + ox, ry_n + oy, maple[1])
                elif dist == 2:
                    c.put(rx_n + ox, ry_n + oy, red[2])
                elif dist == 1:
                    c.put(rx_n + ox, ry_n + oy, red[4])
                elif dist == 0:
                    c.put(rx_n, ry_n, orange[5])

    # 7. Sunken Elliptical Crimson Blood-Pool Basin (center cx=47.5, cy=36.0)
    for y in range(26, 47):
        for x in range(30, 66):
            dx = (x - 47.5) / 16.5
            dy = (y - 36.0) / 9.2
            d = math.hypot(dx, dy)
            if d > 1.04:
                continue
            if d >= 0.86:
                # Carved obsidian & dark-bronze sacrificial coping rim
                if d >= 0.97:
                    c.put(x, y, kuro[0])
                elif x + y * 1.5 < 98:
                    c.put(x, y, kuro[6] if d < 0.92 else kawara[4])
                else:
                    c.put(x, y, kuro[3] if d < 0.92 else kuro[1])
            elif d >= 0.76:
                # Inner vertical sunken wall: visible especially along north arc!
                if y < 36:
                    c.put(x, y, maple[0] if y < 31 else brick_col(pal, 1))
                else:
                    c.put(x, y, kuro[1])
            else:
                # Swirling viscous crimson blood pool
                swirl = math.sin(d * 9.5 - math.atan2(dy, dx) * 2.0)
                if d < 0.22:
                    col = maple[1]
                elif swirl > 0.55:
                    col = red[4] if y < 37 else aka[5]
                elif swirl > 0.05:
                    col = red[3]
                elif swirl > -0.45:
                    col = maple[3]
                else:
                    col = maple[1] if y < 35 else red[1]
                c.put(x, y, col)

    # Specular blood-sheen ripples, bubbles, and central obsidian demon-fang spout in pool
    for bx, by, hi in ((39, 34, pink[4]), (42, 39, red[5]), (53, 35, orange[4]), (55, 39, red[4]), (45, 41, red[5])):
        c.put(bx, by, red[3])
        c.put(bx + 1, by, red[4])
        c.put(bx, by - 1, hi)
    # Central sacrificial fang idol rising from middle of blood pool (x=46..49, y=29..36)
    c.vspan(47, 29, 36, kuro[2])
    c.vspan(48, 30, 36, kuro[1])
    c.vspan(46, 31, 35, kawara[4])
    c.put(47, 28, kuro[0])
    c.put(47, 31, red[4])
    c.put(47, 32, orange[4])
    c.hspan(45, 50, 36, red[4])

    # 8. Rear Centerpiece: Horned Obsidian Demon-Stele Altar Backpiece (x=39..56, y=4..25)
    for y in range(7, 25):
        half = 8 if y >= 11 else (5 + (y - 7))
        lx, rx = 47 - half, 48 + half
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 7:
                c.put(x, y, kuro[0])
            elif y == 24:
                c.put(x, y, maple[1] if 43 <= x <= 52 else kuro[1])
            elif x == lx + 1:
                c.put(x, y, kawara[4])
            elif x == rx - 1:
                c.put(x, y, kuro[1])
            else:
                c.put(x, y, kuro[2] if (x + y) % 3 else kawara[2])
    # Sweeping obsidian demon horns crowning the rear stele
    for step in range(6):
        c.put(41 - step // 2, 10 - step, kuro[0])
        c.put(42 - step // 2, 10 - step, kawara[5] if step < 4 else yellow[4])
        c.put(54 + step // 2, 10 - step, kuro[0])
        c.put(53 + step // 2, 10 - step, kuro[4] if step < 4 else yellow[3])
    # Glowing Demon-Eye & Crimson Blood Core inset in the rear stele
    for ox, oy in ((-2, -1), (2, -1)):
        c.put(47 + ox, 14 + oy, red[4])
        c.put(48 + ox, 14 + oy, yellow[4])
    for oy in range(-2, 4):
        w_gem = 2 - abs(oy) // 2
        for ox in range(-w_gem, w_gem + 1):
            col = orange[5] if (ox == 0 and oy == 0) else (red[4] if abs(ox) + abs(oy) <= 2 else maple[2])
            c.put(47 + ox, 18 + oy, col)
            c.put(48 + ox, 18 + oy, red[3] if col == maple[2] else col)

    # 9. Central South Stone Stairway (x=33..62, y=51..78) + Crimson Silk Blood-Runner
    # Stair steps: 9 treads descending from y=52 to y=77
    for idx in range(9):
        ty0 = 52 + idx * 3
        ty1 = ty0 + 1
        ry = ty0 + 2
        half_w = 11 + idx // 3
        sx0, sx1 = 47 - half_w, 48 + half_w
        # Horizontal 3/4 stone tread
        for x in range(sx0, sx1 + 1):
            if 43 <= x <= 52:
                # Ceremonial crimson blood-carpet runner with gold brocade border
                if x in (43, 52):
                    c.put(x, ty0, yellow[3])
                    c.put(x, ty1, yellow[2])
                else:
                    c.put(x, ty0, red[3] if (x + idx) % 2 == 0 else aka[4])
                    c.put(x, ty1, maple[3])
            else:
                c.put(x, ty0, kawara[4] if x < 48 else kuro[4])
                c.put(x, ty1, kuro[3] if x < 48 else kuro[2])
        # Vertical stair riser
        if ry < 79:
            for x in range(sx0, sx1 + 1):
                if 43 <= x <= 52:
                    c.put(x, ry, yellow[1] if x in (43, 52) else maple[1])
                else:
                    c.put(x, ry, kuro[1] if idx < 8 else kuro[0])

    # Stepped Obsidian Cheek-Walls / Balustrades + Bottom Demon-Claw Newel Pillars
    for side, bx in ((-1, 34), (1, 59)):
        for y in range(51, 78):
            step_shift = (y - 51) // 9
            wx = bx + side * step_shift
            # 3px wide stepped balustrade
            c.put(wx, y, kuro[0])
            c.put(wx + 1, y, kawara[5] if side == -1 else kuro[4])
            c.put(wx + 2, y, kuro[3] if side == -1 else kuro[2])
            c.put(wx + 3, y, kuro[0])
            if (y - 51) % 5 == 0:
                c.put(wx + 1, y, stone[4])
        # Carved newel post with glowing ruby orb at stair foot (y=69..78)
        nx = bx + side * 2
        for ny in range(69, 78):
            for dx in range(5):
                px = nx + dx - (1 if side == -1 else 0)
                if ny in (69, 77) or dx in (0, 4):
                    c.put(px, ny, kuro[0])
                elif ny == 70:
                    c.put(px, ny, kawara[5])
                else:
                    c.put(px, ny, kuro[3] if dx < 3 else kuro[1])
        orb_x = nx + (1 if side == -1 else 2)
        c.put(orb_x, 68, red[3])
        c.put(orb_x + 1, 68, red[4])
        c.put(orb_x, 67, orange[4])
        c.put(orb_x + 1, 67, red[5])

    # 10. Twin Tattered Crimson Heavenly Demon Silk Banners (left cx=27, right cx=68)
    emblem_rows = [
        "..##...",
        ".#..#..",
        "#.##.#.",
        "##@@##.",
        "#.@@.#.",
        ".#..#..",
        "..##...",
    ]
    for pole_x, side in ((27, -1), (68, 1)):
        # Tall iron-obsidian halberd mast + base socket on platform
        c.hspan(pole_x - 2, pole_x + 2, 31, kuro[0])
        c.hspan(pole_x - 2, pole_x + 2, 30, kuro[3])
        c.vspan(pole_x - 1, 3, 30, kuro[1])
        c.vspan(pole_x, 2, 30, steel[4])
        c.vspan(pole_x + 1, 3, 30, kuro[0])
        # Crescent-spear finial at mast top (y=1..5)
        c.put(pole_x, 1, yellow[5])
        c.put(pole_x - 2, 3, yellow[4])
        c.put(pole_x + 2, 3, yellow[3])
        c.hspan(pole_x - 2, pole_x + 2, 4, yellow[3])
        # Crossbar (y=6, width 13px) + golden end-tassels
        c.hspan(pole_x - 6, pole_x + 6, 5, kuro[0])
        c.hspan(pole_x - 6, pole_x + 6, 6, cha[5])
        c.put(pole_x - 6, 6, yellow[4])
        c.put(pole_x + 6, 6, yellow[4])
        c.vspan(pole_x - 6, 7, 10, yellow[3])
        c.vspan(pole_x + 6, 7, 10, yellow[2])

        # Draped crimson silk banner cloth (11px wide: pole_x-5 .. pole_x+5, y=7..29)
        bx0 = pole_x - 5
        for y in range(7, 30):
            wind = 1 if (14 <= y <= 23 and side == 1) else 0
            for dx in range(11):
                x = bx0 + dx + wind
                # Tattered swallowtail & torn notches at bottom (y >= 24)
                notch_h = 29
                if dx in (2, 8):
                    notch_h = 26
                elif dx in (4, 5, 6):
                    notch_h = 25 + abs(dx - 5)
                elif dx in (0, 10):
                    notch_h = 28
                if y > notch_h:
                    continue
                if y == notch_h or dx in (0, 10):
                    c.put(x, y, maple[0])
                    continue
                # Vertical silk fold shading + dark plum border
                if dx in (1, 9) or y == 7:
                    col = yellow[2] if (y + dx) % 2 == 0 else maple[2]
                elif dx in (2, 3):
                    col = red[3] if y < 20 else maple[3]
                elif dx in (4, 5, 6):
                    col = aka[4] if y < 18 else red[2]
                else:
                    col = maple[2] if dx == 7 else rooflike_plum(rooftile)
                c.put(x, y, col)

        # Embroidered Gold Heavenly Demon Crescent-Flame Emblem on banner
        ex0 = bx0 + 2
        ey0 = 12
        for ry_e, row in enumerate(emblem_rows):
            wind = 1 if (14 <= ey0 + ry_e <= 23 and side == 1) else 0
            for rx_e, ch in enumerate(row):
                if ch == "#":
                    c.put(ex0 + rx_e + wind, ey0 + ry_e, yellow[4] if rx_e < 4 else yellow[3])
                elif ch == "@":
                    c.put(ex0 + rx_e + wind, ey0 + ry_e, orange[5])

    # 11. Four Corner Bronze Demon-Skull Braziers with Vivid Crimson-Amber Blood Flames
    def draw_skull_brazier(cx_b: int, base_y: int, scale_tall: bool) -> None:
        # Shadow on stone platform
        c.hspan(cx_b - 4, cx_b + 5, base_y + 1, ink[0])
        c.hspan(cx_b - 5, cx_b + 6, base_y, kuro[0])
        # Tripod bronze claw legs (base_y-3 .. base_y)
        for lx_off, col_l in ((-4, cha[4]), (0, cha[3]), (4, cha[2])):
            c.vspan(cx_b + lx_off, base_y - 3, base_y, col_l)
            c.put(cx_b + lx_off + (-1 if lx_off < 0 else 1), base_y, kuro[0])
        # Sculpted bronze demon-skull cauldron bowl (base_y-9 .. base_y-3)
        for by in range(base_y - 9, base_y - 2):
            hw = 5 if by <= base_y - 6 else 4
            for ox in range(-hw, hw + 1):
                px = cx_b + ox
                if abs(ox) == hw or by == base_y - 3:
                    c.put(px, by, cha[0])
                elif ox < -1:
                    c.put(px, by, cream[3] if by < base_y - 5 else cha[5])
                elif ox <= 1:
                    c.put(px, by, cha[4] if by < base_y - 5 else cha[3])
                else:
                    c.put(px, by, cha[2])
        # Curved bronze demon horns on skull sides + glowing crimson eye sockets + teeth
        c.put(cx_b - 6, base_y - 9, kuro[4])
        c.put(cx_b - 6, base_y - 10, cream[4])
        c.put(cx_b + 6, base_y - 9, kuro[3])
        c.put(cx_b + 6, base_y - 10, cream[2])
        c.put(cx_b - 2, base_y - 6, red[4])
        c.put(cx_b + 2, base_y - 6, red[4])
        c.put(cx_b - 1, base_y - 4, kuro[0])
        c.put(cx_b + 1, base_y - 4, kuro[0])
        # 3/4 open firepan rim & glowing coals
        c.hspan(cx_b - 5, cx_b + 5, base_y - 10, cha[5])
        c.hspan(cx_b - 4, cx_b + 4, base_y - 10, red[3])
        c.hspan(cx_b - 3, cx_b + 3, base_y - 11, orange[4])
        # Roaring multi-tongued crimson-amber blood flames
        fh = 10 if scale_tall else 8
        for fy in range(fh):
            yy = base_y - 11 - fy
            t = fy / max(1, fh - 1)
            sway = (1 if (fy // 2) % 2 == 0 else 0)
            hw = max(0, int(round((1.0 - t * 0.85) * 4.2)))
            for ox in range(-hw, hw + 1):
                px = cx_b + ox + (sway if fy >= 4 else 0)
                ad = abs(ox)
                if fy >= fh - 2:
                    col = red[3] if fy == fh - 1 else orange[4]
                elif ad == hw and hw >= 2:
                    col = maple[3] if fy > 3 else red[2]
                elif ad == 0 and fy <= 3:
                    col = yellow[5]
                elif ad <= 1 and fy <= 5:
                    col = yellow[4] if fy <= 3 else orange[5]
                else:
                    col = red[4] if fy > 4 else orange[4]
                c.put(px, yy, col)
        # Floating crimson embers above flame tongues
        c.put(cx_b - 2, base_y - 11 - fh, red[4])
        c.put(cx_b + 2, base_y - 12 - fh, orange[4])

    # Place 4 corner braziers: 2 on rear sanctum corners, 2 on front lower apron corners
    draw_skull_brazier(19, 32, False)
    draw_skull_brazier(76, 32, False)
    draw_skull_brazier(15, 62, True)
    draw_skull_brazier(80, 62, True)

    return c


def brick_col(pal: Palette, idx: int) -> RGBA:
    return pal["brick"][idx]


def rooflike_plum(rooftile: List[RGBA]) -> RGBA:
    return rooftile[1]


# =============================================================================
# 2. mu-w12-poison-valley-cauldron.png (4x4 tiles = 64x64 px — 만독곡 백독 대가마솥)
# =============================================================================


def build_poison_valley_cauldron(pal: Palette) -> PixelCanvas:
    """
    4x4 (64x64) Ten-Thousand Poison Valley Archaic Bronze Giant Cauldron:
      - Ringed mountain-cobble firepit hearth with split firewood logs & glowing coals.
      - Heavy 3-legged archaic verdigris-bronze cauldron (midori/teal/straw/yellow/cha)
        with upright loop ear-handles + side brass ring knockers.
      - Embossed horned bronze skull & twin coiling centipede reliefs on the front belly.
      - Wide 3/4 elliptical open mouth brimming with swirling toxic emerald-chartreuse
        venom broth, bursting bubbles, floating poisonous cap, and rising green miasma.
      - Glazed celadon & dark-violet poison vials + herb mortar & pestle beside hearth.
    """
    c = PixelCanvas(64, 64)
    midori = pal["midori"]
    teal = pal["teal"]
    moss = pal["moss"]
    foliage = pal["foliage"]
    green = pal["green"]
    straw = pal["straw"]
    yellow = pal["yellow"]
    orange = pal["orange"]
    red = pal["red"]
    maple = pal["maple"]
    cha = pal["cha"]
    stone = pal["stone"]
    flag = pal["flagstone"]
    kuro = pal["kuro"]
    ink = pal["ink"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    darkwood = pal["darkwood"]
    cream = pal["cream"]
    pink = pal["pink"]

    # 1. Ground contact shadow under stone firepit & side props
    for y in range(45, 62):
        for x in range(5, 60):
            dx = (x - 32.0) / 25.5
            dy = (y - 53.0) / 8.5
            if math.hypot(dx, dy) <= 1.0:
                c.put(x, y, kuro[0])

    # 2. Stone Firepit Bed: charred ash pit + split firewood logs + glowing coals
    for y in range(44, 59):
        for x in range(10, 54):
            dx = (x - 31.5) / 20.5
            dy = (y - 51.5) / 6.8
            d = math.hypot(dx, dy)
            if d <= 1.0:
                if d > 0.80:
                    c.put(x, y, kuro[1])
                else:
                    # Bed of glowing embers & hot ash
                    v = hnoise(x, y, 41) % 8
                    if d < 0.42:
                        col = yellow[4] if v == 0 else (orange[4] if v < 4 else red[3])
                    elif d < 0.65:
                        col = orange[3] if v < 3 else (red[2] if v < 6 else maple[1])
                    else:
                        col = maple[1] if v < 4 else kuro[1]
                    c.put(x, y, col)

    # Split firewood logs crisscrossing under the cauldron belly
    logs = [
        (16, 54, 30, 48, wood[3], cedar[4]),
        (46, 54, 33, 48, wood[2], cedar[3]),
        (21, 56, 42, 50, darkwood[3], orange[3]),
        (24, 49, 40, 55, wood[2], red[3]),
    ]
    for lx0, ly0, lx1, ly1, c_body, c_hi in logs:
        c.line(lx0, ly0 + 1, lx1, ly1 + 1, darkwood[0])
        c.line(lx0, ly0, lx1, ly1, c_body)
        c.line(lx0, ly0 - 1, lx1, ly1 - 1, c_hi)
    # Bright flame licks rising under cauldron bottom (y=45..52)
    for fx, fy_top in ((25, 45), (29, 44), (32, 43), (35, 44), (38, 46)):
        for yy in range(fy_top, 52):
            c.put(fx, yy, yellow[5] if yy >= 49 else (orange[4] if yy >= 46 else red[3]))
            if yy >= 48:
                c.put(fx - 1, yy, orange[3])
                c.put(fx + 1, yy, red[3])

    # Ring of fire-blackened mountain cobbles around hearth perimeter
    cobble_angles = 16
    for i in range(cobble_angles):
        ang = (i / cobble_angles) * math.tau
        # Leave small gaps at rear-north hidden behind cauldron, emphasize south/side ring
        cx_s = int(round(31.5 + math.cos(ang) * 20.5))
        cy_s = int(round(51.8 + math.sin(ang) * 6.8))
        if cy_s < 47:
            continue
        rx_s, ry_s = (3, 2) if i % 2 == 0 else (4, 3)
        for oy in range(-ry_s, ry_s + 1):
            for ox in range(-rx_s, rx_s + 1):
                if (ox * ox) / (rx_s * rx_s + 0.5) + (oy * oy) / (ry_s * ry_s + 0.5) > 1.0:
                    continue
                px, py = cx_s + ox, cy_s + oy
                on_edge = abs(ox) == rx_s or abs(oy) == ry_s
                if on_edge:
                    c.put(px, py, stone[0] if py < 56 else kuro[0])
                elif oy < 0 and ox <= 0:
                    # Inner side warmed by firelight vs outer mossy stone
                    warm_in = (px - 31.5) * ox + (py - 51.5) * oy < 0
                    c.put(px, py, orange[2] if warm_in and cy_s < 54 else stone[4])
                elif ox > 1 and oy >= 0 and i in (1, 2, 6, 7):
                    c.put(px, py, moss[2])
                else:
                    c.put(px, py, flag[2] if (px + py) % 2 == 0 else stone[2])

    # Rear-center third tripod leg peeking behind firebed (x=29..34, y=44..50)
    for y in range(44, 51):
        c.put(29, y, midori[0])
        c.put(30, y, midori[2])
        c.put(31, y, cha[3] if y > 46 else midori[1])
        c.put(32, y, midori[1])
        c.put(33, y, midori[0])

    # 3. Giant Bulbous Verdigris-Bronze Cauldron Body (cx=31.5, cy=33.5, rx=20.5, ry=14.0)
    for y in range(21, 48):
        for x in range(10, 54):
            dx = (x - 31.5) / 20.5
            dy = (y - 33.5) / 14.0
            r = math.hypot(dx, dy)
            if r > 1.0:
                continue
            if r >= 0.93:
                # Material-colored [0] contour (archaic dark bronze-jade)
                c.put(x, y, midori[0] if dx < 0.3 else teal[0])
                continue
            # 3D spherical lighting: top-left daylight + warm orange firelight from bottom!
            light_tl = (-dx * 0.65 - dy * 0.55)
            fire_glow = dy > 0.52 and abs(dx) < 0.68
            patina = hnoise(x // 2, y // 2, 53) % 6
            if fire_glow:
                if dy > 0.72 and abs(dx) < 0.45:
                    col = orange[3] if patina < 2 else cha[4]
                else:
                    col = cha[3] if dx < 0.2 else straw[1]
            elif light_tl > 0.38:
                col = midori[5] if patina < 4 else straw[4]
            elif light_tl > 0.12:
                col = midori[4] if patina < 4 else moss[3]
            elif light_tl > -0.18:
                col = midori[3] if patina < 3 else teal[2]
            elif light_tl > -0.46:
                col = midori[2] if patina < 4 else straw[1]
            else:
                col = midori[1] if r < 0.86 else teal[1]
            c.put(x, y, col)

    # Horizontal cast-bronze waist band with archaic studs (y=29..31 & y=41)
    for y_band in (29, 41):
        for x in range(12, 52):
            if c.get(x, y_band)[3] == 0:
                continue
            dx = (x - 31.5) / 20.5
            if abs(dx) > 0.88:
                continue
            c.put(x, y_band, midori[1])
            c.put(x, y_band + 1, straw[3] if dx < 0.15 else midori[3])
            if y_band == 29 and (x - 14) % 5 == 0:
                c.put(x, y_band + 1, yellow[3] if dx < 0.2 else straw[2])

    # Embossed Horned Poison-Skull Relief on Front Center Belly (x=27..36, y=31..40)
    skull_map = [
        "#..####..#",
        ".########.",
        ".#@@##@@#.",
        ".#@@##@@#.",
        "..##..##..",
        "..######..",
        "...#.#.#..",
    ]
    skull_pal = {
        "#": straw[3],
        "@": foliage[5],
        ".": midori[2],
    }
    for sy, row in enumerate(skull_map):
        for sx, ch in enumerate(row):
            px, py = 27 + sx, 32 + sy
            if ch == "#":
                c.put(px, py, yellow[3] if sx < 5 and sy < 3 else straw[3])
            elif ch == "@":
                c.put(px, py, foliage[5] if sy == 2 else kuro[0])
            elif sy in (1, 5) and 2 <= sx <= 7:
                c.put(px, py, midori[1])

    # Coiling Bronze Centipede Reliefs flanking the skull (left x=15..25, right x=38..48)
    for seg in range(6):
        # Left centipede curving toward skull
        lx = 16 + seg * 2 - (seg // 4)
        ly = 33 + int(round(math.sin(seg * 0.9) * 2.0))
        c.put(lx, ly, straw[4] if seg < 4 else yellow[3])
        c.put(lx, ly + 1, cha[3])
        c.put(lx - 1, ly - 1, midori[5])
        c.put(lx + 1, ly + 2, midori[1])
        # Right centipede curving toward skull
        rx = 47 - seg * 2 + (seg // 4)
        ry = 33 + int(round(math.sin(seg * 0.9) * 2.0))
        c.put(rx, ry, straw[2] if seg < 4 else straw[3])
        c.put(rx, ry + 1, midori[1])
        c.put(rx + 1, ry - 1, midori[3])
        c.put(rx - 1, ry + 2, teal[0])

    # Side Bronze Monster-Mask Ring Handles (left x=9..14, right x=49..54, y=30..38)
    for side_x, hi_col, sh_col in ((11, yellow[4], straw[2]), (52, yellow[3], cha[2])):
        # Boss plate
        for oy in range(-2, 2):
            for ox in range(-1, 2):
                c.put(side_x + ox, 31 + oy, hi_col if ox <= 0 else sh_col)
        # Hanging bronze ring
        for ang_i in range(12):
            a = (ang_i / 12.0) * math.tau
            rx = int(round(side_x + math.cos(a) * 2.3))
            ry = int(round(35.0 + math.sin(a) * 2.6))
            c.put(rx, ry, hi_col if math.sin(a) < 0 else sh_col)
        c.put(side_x, 38, midori[0])

    # 4. Two Heavy Front Cabriole Beast-Paw Tripod Legs (left x=13..20, right x=43..50, y=41..58)
    for leg_cx, dir_s in ((16, -1), (47, 1)):
        for y in range(41, 58):
            t = (y - 41) / 16.0
            shift = int(round(dir_s * math.sin(t * math.pi) * 1.6))
            hw = 3 if y < 47 else (2 if y < 55 else 3)
            cx_l = leg_cx + shift
            for ox in range(-hw, hw + 1):
                px = cx_l + ox
                if abs(ox) == hw or y == 57:
                    c.put(px, y, midori[0])
                elif y <= 44 and abs(ox) <= 1:
                    # Lion/toad knee mask boss in tarnished brass
                    c.put(px, y, yellow[3] if dir_s == -1 else straw[3])
                elif ox < 0:
                    c.put(px, y, midori[4] if dir_s == -1 else midori[3])
                elif ox == 0:
                    c.put(px, y, straw[2] if y > 52 else midori[3])
                else:
                    c.put(px, y, midori[1])
        # Three bronze talons gripping stone hearth at foot (y=56..58)
        for claw_dx in (-2, 0, 2):
            c.put(leg_cx + claw_dx, 57, straw[3] if claw_dx <= 0 else cha[2])
            c.put(leg_cx + claw_dx, 58, kuro[0])

    # 5. Tall Upright Archaic Ear Loop Handles (`鼎耳`, left x=10..15, right x=48..53, y=13..24)
    for ear_x0, is_left in ((10, True), (48, False)):
        for y in range(13, 25):
            for dx in range(6):
                px = ear_x0 + dx
                # Hollow rectangular loop inside dx=2..3, y=16..21
                if 2 <= dx <= 3 and 16 <= y <= 21:
                    continue
                if dx in (0, 5) or y == 13 or (y in (15, 22) and 2 <= dx <= 3):
                    c.put(px, y, midori[0])
                elif y == 14 or dx == 1:
                    c.put(px, y, yellow[3] if is_left else midori[5])
                else:
                    c.put(px, y, midori[4] if is_left else midori[2])

    # 6. Wide 3/4 Elliptical Open Rim & Swirling Toxic Emerald Venom Broth (cx=31.5, cy=22.5)
    for y in range(14, 32):
        for x in range(11, 53):
            dx = (x - 31.5) / 19.5
            dy = (y - 22.5) / 7.8
            d = math.hypot(dx, dy)
            if d > 1.04:
                continue
            if d >= 0.83:
                # Thick rolled bronze cauldron lip
                if d >= 0.97:
                    c.put(x, y, midori[0])
                elif d <= 0.87:
                    c.put(x, y, midori[0] if y < 23 else straw[4])
                elif dx + dy < 0.0:
                    c.put(x, y, straw[4] if d < 0.93 else midori[5])
                else:
                    c.put(x, y, midori[3] if dy > 0.3 else midori[2])
            else:
                # Inner north cauldron wall above liquid surface (1.5px crescent)
                dx_b = (x - 31.5) / 16.0
                dy_b = (y - 23.4) / 5.9
                db = math.hypot(dx_b, dy_b)
                if db > 1.0:
                    c.put(x, y, midori[1] if x < 32 else teal[0])
                else:
                    # Swirling toxic emerald-chartreuse venom broth!
                    ang = math.atan2(dy_b, dx_b)
                    spiral = math.sin(db * 8.0 + ang * 2.0)
                    if db < 0.20:
                        col = yellow[5] if (x + y) % 2 == 0 else foliage[6]
                    elif spiral > 0.58:
                        col = foliage[6] if db < 0.65 else green[4]
                    elif spiral > 0.12:
                        col = green[4] if (x + y) % 2 == 0 else foliage[5]
                    elif spiral > -0.35:
                        col = foliage[4] if db < 0.7 else teal[3]
                    else:
                        col = green[2] if db < 0.8 else foliage[2]
                    c.put(x, y, col)

    # Bursting toxic bubbles + floating purple-spotted venom mushroom cap in broth
    bubbles = [
        (22, 22, 2),
        (27, 25, 1),
        (36, 21, 2),
        (41, 24, 1),
        (30, 20, 1),
    ]
    for bx, by, br in bubbles:
        if br == 2:
            for oy in range(-1, 2):
                for ox in range(-1, 2):
                    if abs(ox) + abs(oy) <= 2:
                        c.put(bx + ox, by + oy, green[4] if oy >= 0 else foliage[6])
            c.put(bx - 1, by - 1, yellow[5])
        else:
            c.put(bx, by, foliage[5])
            c.put(bx, by - 1, yellow[5])
            c.put(bx + 1, by, green[3])
    # Floating purple-crimson toadstool cap in broth (x=24..27, y=23..25)
    c.hspan(24, 27, 24, pink[2])
    c.hspan(25, 26, 23, maple[4])
    c.put(25, 24, cream[5])
    c.put(27, 24, pink[4])

    # 7. Rising Wisps of Green Poison Miasma (y=2..17, crisp binary-alpha pixel curls)
    wisps = [
        # Center-left main serpentine plume
        [(27, 17), (26, 16), (25, 15), (25, 14), (26, 13), (27, 12), (28, 11), (28, 10), (27, 9), (26, 8), (25, 7), (26, 6), (27, 5), (28, 4)],
        # Center-right curling plume
        [(35, 17), (36, 16), (37, 15), (37, 14), (36, 13), (35, 12), (34, 11), (34, 10), (35, 9), (36, 8), (37, 7), (36, 6), (35, 5), (35, 4), (36, 3)],
        # Outer subtle toxic vapor curl
        [(21, 18), (20, 17), (19, 16), (20, 15), (21, 14), (21, 13), (20, 12)],
        [(42, 18), (43, 17), (43, 16), (42, 15), (41, 14), (41, 13)],
    ]
    for w_idx, pts in enumerate(wisps):
        n_pts = len(pts)
        for i, (wx, wy) in enumerate(pts):
            t = i / max(1, n_pts - 1)
            if t < 0.35:
                c.put(wx, wy, foliage[6])
                c.put(wx + 1, wy, green[4])
                if w_idx < 2:
                    c.put(wx - 1, wy, yellow[4] if i % 2 == 0 else foliage[5])
            elif t < 0.72:
                c.put(wx, wy, foliage[5])
                if i % 2 == 0:
                    c.put(wx + (1 if w_idx % 2 else -1), wy, moss[4])
            else:
                if i % 2 == 0 or i == n_pts - 1:
                    c.put(wx, wy, moss[4] if i < n_pts - 1 else foliage[4])
    # Tiny floating toxic spores around rim
    for sx, sy, scol in ((23, 10, yellow[4]), (31, 7, foliage[6]), (39, 10, green[5]), (30, 14, yellow[5])):
        c.put(sx, sy, scol)

    # 8. Foreground Ceramic Poison Vials (left x=3..12, y=49..61) & Herb Mortar (right x=51..61, y=49..61)
    # Left 1: Celadon double-gourd poison bottle (x=3..8, y=50..60) with crimson cloth stopper
    c.hspan(4, 8, 60, kuro[0])
    for y in range(52, 60):
        hw = 2 if y in (52, 53, 56, 57, 58) else 1
        if y == 59:
            hw = 2
        for ox in range(-hw, hw + 1):
            px = 6 + ox
            if abs(ox) == hw or y == 59:
                c.put(px, y, teal[0])
            elif ox < 0:
                c.put(px, y, teal[5] if y in (53, 57) else teal[4])
            else:
                c.put(px, y, teal[3] if ox == 0 else teal[2])
    # Red talisman cork on gourd bottle
    c.hspan(5, 7, 51, red[2])
    c.put(6, 50, red[4])
    c.put(6, 49, orange[4])

    # Left 2: Dark-violet porcelain skull-labeled vial (x=9..13, y=54..61) + spilled venom drop
    for y in range(55, 61):
        for px in range(9, 14):
            if px in (9, 13) or y == 60:
                c.put(px, y, ink[0])
            elif px == 10:
                c.put(px, y, pink[3] if y == 57 else ink[2])
            elif px == 11 and y in (57, 58):
                c.put(px, y, cream[5])  # tiny white skull label
            else:
                c.put(px, y, ink[1])
    c.hspan(10, 12, 54, straw[4])  # wax cork
    c.hspan(6, 9, 61, foliage[4])   # spilled green venom drop
    c.put(7, 61, yellow[4])

    # Right: Stone poison-grinding mortar & pestle (`약연`, x=51..60, y=51..60)
    c.hspan(52, 61, 60, kuro[0])
    for y in range(53, 60):
        rx_m = 4 if y < 58 else 3
        for ox in range(-rx_m, rx_m + 1):
            px = 56 + ox
            if abs(ox) == rx_m or y == 59:
                c.put(px, y, stone[0])
            elif y <= 54 and abs(ox) <= 2:
                # Crushed purple-emerald toxic herbs inside mortar bowl
                c.put(px, y, foliage[5] if (ox + y) % 2 == 0 else pink[3])
            elif ox < 0:
                c.put(px, y, stone[4])
            else:
                c.put(px, y, stone[2] if ox < 2 else stone[1])
    # Stone pestle handle jutting up-right from mortar (x=57..60, y=49..53)
    c.line(57, 53, 60, 49, stone[5])
    c.line(58, 53, 61, 50, stone[2])
    # Dried crimson scorpion tail on small cedar leaf-mat beside mortar (x=49..53, y=59..61)
    c.hspan(49, 53, 60, cedar[2])
    c.put(50, 59, red[4])
    c.put(51, 59, maple[3])
    c.put(52, 58, red[5])

    return c


# =============================================================================
# 3. mu-w12-sword-graveyard.png (5x4 tiles = 80x64 px — 은거지 검총 칼무덤)
# =============================================================================


def build_sword_graveyard(pal: Palette) -> PixelCanvas:
    """
    5x4 (80x64) Hermit's Sword Graveyard Mound (`은거지 검총`):
      - Multi-ledged craggy mountain granite & mossy boulder mound (stone/kawara/moss/soil).
      - 15 distinct ancient martial blades plunged at varied angles across rear, mid, and
        foreground ledges (rusted broadswords, jade-hilted jian, notched sabers, serpentine
        blade, 9-ring saber, broken spear with red horsehair, fluttering faded tassels).
      - Colossal dark-iron Heavy Xuan-Iron Greatsword (`현철중검`) crowning the summit,
        wrapped in crimson silk cloth with a wind-whipped scarlet streamer.
      - Weathered front stone stele bearing crisp 11x9 pixel Traditional Hanja `劍塚`.
    """
    c = PixelCanvas(80, 64)
    kuro = pal["kuro"]
    kawara = pal["kawara"]
    stone = pal["stone"]
    flag = pal["flagstone"]
    pave = pal["pavement"]
    steel = pal["steel"]
    moss = pal["moss"]
    foliage = pal["foliage"]
    soil = pal["soil"]
    earth = pal["earth"]
    red = pal["red"]
    maple = pal["maple"]
    orange = pal["orange"]
    yellow = pal["yellow"]
    straw = pal["straw"]
    cream = pal["cream"]
    teal = pal["teal"]
    green = pal["green"]
    blue = pal["blue"]
    cha = pal["cha"]
    cedar = pal["cedar"]
    brick = pal["brick"]
    concrete = pal["concrete"]

    def draw_angled_blade(
        tip_x: int,
        tip_y: int,
        hilt_x: int,
        hilt_y: int,
        width: int,
        blade_cols: Tuple[RGBA, RGBA, RGBA],  # (contour, shadow, highlight)
        guard_col: RGBA,
        grip_col: RGBA,
        tassel_col: Optional[RGBA] = None,
        notched: bool = False,
        ringed: bool = False,
    ) -> None:
        # Note: blades are plunged POINT-DOWN into the rock mound!
        # So hilt is at (hilt_x, hilt_y) UP in the air, and buried point is at (tip_x, tip_y) DOWN in rock!
        steps = max(abs(tip_x - hilt_x), abs(tip_y - hilt_y), 1)
        dx_f = (tip_x - hilt_x) / steps
        dy_f = (tip_y - hilt_y) / steps
        # Guard sits 32% of the way down from pommel to buried point
        guard_i = max(4, int(steps * 0.28))

        # Pommel & Grip (0 .. guard_i)
        for i in range(0, guard_i + 1):
            px = int(round(hilt_x + dx_f * i))
            py = int(round(hilt_y + dy_f * i))
            if i == 0:
                c.put(px - 1, py, blade_cols[0])
                c.put(px, py, guard_col)
                c.put(px + 1, py, blade_cols[0])
                if ringed:
                    c.put(px, py - 1, guard_col)
            else:
                c.put(px - 1, py, blade_cols[0])
                c.put(px, py, grip_col if i % 2 == 0 else blade_cols[1])
                c.put(px + 1, py, blade_cols[0])

        # Fluttering sword tassel from pommel
        if tassel_col is not None:
            for ti in range(1, 6):
                tx = hilt_x + (ti // 2 + 1)
                ty = hilt_y + ti
                c.put(tx, ty, tassel_col)
                if ti >= 4:
                    c.put(tx + 1, ty, tassel_col)

        # Crossguard bar perpendicular to blade axis
        gx = int(round(hilt_x + dx_f * guard_i))
        gy = int(round(hilt_y + dy_f * guard_i))
        gw = width + 1
        for ox in range(-gw, gw + 1):
            c.put(gx + ox, gy, blade_cols[0] if abs(ox) == gw else guard_col)
        c.put(gx, gy - 1, guard_col)

        # Exposed Steel/Bronze/Iron Blade Shaft (guard_i+1 .. steps)
        for i in range(guard_i + 1, steps + 1):
            px = int(round(hilt_x + dx_f * i))
            py = int(round(hilt_y + dy_f * i))
            if notched and i in (guard_i + 4, guard_i + 8):
                c.put(px - 1, py, blade_cols[0])
                c.put(px, py, blade_cols[1])
                continue
            c.put(px - width, py, blade_cols[0])
            for w_off in range(-width + 1, width):
                if w_off < 0:
                    c.put(px + w_off, py, blade_cols[2])
                elif w_off == 0:
                    c.put(px, py, blade_cols[2] if width == 1 else blade_cols[1])
                else:
                    c.put(px + w_off, py, blade_cols[1])
            c.put(px + width, py, blade_cols[0])
            if ringed and (i - guard_i) % 3 == 1:
                c.put(px + width + 1, py, yellow[4])

    # 1. Rear Row of Ancient Blades rising behind the upper rock crest (drawn BEFORE main mound)
    # (1) Far-left rusted ring-pommel saber
    draw_angled_blade(17, 36, 9, 15, 2, (kuro[0], brick[3], steel[4]), yellow[3], cedar[3], red[3], notched=True, ringed=True)
    # (2) Left celadon-jade straight jian
    draw_angled_blade(23, 33, 19, 9, 1, (steel[0], steel[3], steel[6]), teal[4], teal[3], teal[4])
    # (3) Left-inner archaic green-bronze jian
    draw_angled_blade(30, 31, 27, 11, 1, (pal["midori"][0], pal["midori"][3], pal["midori"][5]), yellow[3], cha[3])
    # (4) Rear-left broken red-tasseled war spear shaft
    c.line(33, 8, 35, 27, cedar[4])
    c.line(34, 8, 36, 27, wood_col(pal, 1))
    c.put(33, 7, steel[5])
    c.put(33, 6, steel[6])
    for ty in range(9, 14):
        c.put(32, ty, red[3 if ty < 12 else 2])
        c.put(31, ty + 1, maple[3])
    # (5) Rear-right scholar jian with indigo tassel
    draw_angled_blade(49, 31, 52, 8, 1, (steel[0], steel[4], steel[6]), yellow[4], blue[2], blue[4])
    # (6) Right serpentine demon blade (wavy dark-slate steel)
    for si in range(18):
        wy = 12 + si
        wx = 59 - si // 4 + (1 if (si // 2) % 2 == 0 else 0)
        c.put(wx - 1, wy, kuro[0])
        c.put(wx, wy, kawara[5] if si % 2 == 0 else kawara[3])
        c.put(wx + 1, wy, kuro[2])
        c.put(wx + 2, wy, kuro[0])
    c.hspan(57, 63, 12, maple[3])
    c.vspan(60, 8, 11, maple[2])
    c.put(60, 7, yellow[3])
    # (7) Far-right 9-ringed monk broadsword
    draw_angled_blade(64, 37, 71, 14, 2, (steel[0], steel[3], steel[5]), yellow[3], straw[3], orange[3], ringed=True)

    # 2. Ground Shadow beneath the Craggy Mountain Mound
    for y in range(46, 63):
        for x in range(4, 78):
            dx = (x - 41.0) / 36.5
            dy = (y - 54.0) / 8.5
            if math.hypot(dx, dy) <= 1.0:
                c.put(x, y, kuro[0] if y >= 58 else soil[0])

    # 3. Sculpted Multi-Faceted Craggy Mountain Rock & Moss Mound (14 overlapping angular boulders!)
    # Sorted back-to-front so each boulder casts crisp 3/4 horizontal shelf + fissured south cliff!
    boulders = [
        # (cx, cy, rx, ry, style)
        (25, 34, 13, 8, "slate"),
        (54, 34, 14, 8, "slate"),
        (39, 30, 15, 9, "peak"),
        (14, 42, 11, 8, "granite"),
        (65, 42, 12, 8, "granite"),
        (28, 42, 13, 8, "mossy"),
        (51, 43, 13, 8, "mossy"),
        (39, 41, 12, 8, "slate"),
        (11, 51, 9, 6, "scree"),
        (23, 51, 12, 7, "mossy"),
        (57, 51, 12, 7, "granite"),
        (69, 52, 8, 6, "scree"),
        (18, 56, 9, 5, "scree"),
        (61, 57, 10, 5, "mossy"),
    ]
    for b_idx, (bcx, bcy, brx, bry, bstyle) in enumerate(boulders):
        for y in range(bcy - bry - 1, bcy + bry + 2):
            for x in range(bcx - brx - 1, bcx + brx + 2):
                # Faceted angular distance (octagonal rock planes, NOT smooth bubbles!)
                adx = abs(x - bcx) / max(1.0, brx)
                ady = abs(y - bcy) / max(1.0, bry)
                d_oct = max(adx, ady, (adx + ady) * 0.73)
                jitter = ((hnoise(x // 2, y // 2, 70 + b_idx) % 5) - 2) * 0.04
                d = d_oct + jitter
                if d > 1.0:
                    continue
                if d > 0.89:
                    c.put(x, y, stone[0] if y > bcy else kuro[0])
                    continue
                # 3/4 Top Ledge Shelf vs South Vertical Fissured Cliff Face
                rel_y = (y - bcy) / max(1.0, bry)
                rel_x = (x - bcx) / max(1.0, brx)
                crack = ((x + y * 2 + b_idx * 3) % 11 == 0) and rel_y > -0.1
                if rel_y < -0.18:
                    # Sunlit 3/4 horizontal top rock shelf + mountain moss cushions
                    if bstyle == "mossy" or (hnoise(x // 2, y // 2, 99 + b_idx) % 4 == 0 and rel_x < 0.35):
                        c.put(x, y, moss[4] if rel_x < -0.1 else (moss[3] if rel_y < -0.45 else moss[2]))
                    elif bstyle == "peak":
                        c.put(x, y, kawara[5] if rel_x < 0.1 else kawara[4])
                    else:
                        c.put(x, y, stone[5] if rel_x < 0.0 else stone[4])
                elif rel_y < 0.15:
                    # Crisp 3/4 ridge lip between top shelf and south cliff
                    if bstyle == "mossy" and (x + b_idx) % 3 != 0:
                        c.put(x, y, foliage[2] if rel_x > 0.2 else moss[2])
                    else:
                        c.put(x, y, kawara[4] if rel_x < -0.1 else stone[3])
                else:
                    # Fissured vertical south rock face
                    if crack:
                        c.put(x, y, kuro[0])
                    elif bstyle == "scree":
                        c.put(x, y, soil[3] if rel_x < 0 else soil[2])
                    elif rel_x < -0.2:
                        c.put(x, y, stone[3] if bstyle == "granite" else kawara[3])
                    elif rel_x < 0.28:
                        c.put(x, y, stone[2] if bstyle == "granite" else pave[2])
                    else:
                        c.put(x, y, stone[1] if rel_y < 0.65 else kuro[1])

    # 4. Crowned at the Summit: Colossal Heavy Xuan-Iron Greatsword (`현철중검`, x=33..45, y=1..33)
    # Plunged deep into summit boulder cleft (y=31..34 impact cracks & rubble)
    c.hspan(34, 44, 32, kuro[0])
    c.line(34, 32, 31, 35, kuro[0])
    c.line(44, 32, 47, 35, kuro[0])
    c.hspan(35, 43, 33, stone[1])

    # Massive 7px-wide dark meteoric-iron blade (x=36..42, y=13..32)
    for y in range(13, 33):
        c.put(35, y, kuro[0])
        c.put(36, y, kuro[4] if y < 25 else kuro[3])   # blunt heavy sunlit left bevel
        c.put(37, y, kuro[3])
        c.put(38, y, steel[4] if y % 4 != 0 else kuro[5])  # central fuller spine ridge
        c.put(39, y, kuro[2])
        c.put(40, y, kuro[1])
        c.put(41, y, kuro[2] if y < 22 else kuro[1])
        c.put(42, y, kuro[0])

    # Heavy archaic bronze-iron crossguard (x=31..47, y=10..13)
    for x in range(31, 48):
        dy_wing = 1 if x in (31, 32, 46, 47) else 0
        c.put(x, 10 - dy_wing, kuro[0])
        c.put(x, 11 - dy_wing, yellow[3] if 36 <= x <= 41 else (cha[5] if x < 39 else cha[3]))
        c.put(x, 12 - dy_wing, cha[3] if x < 39 else kuro[2])
        c.put(x, 13 - dy_wing, kuro[0])
    # Central demon-beast boss on greatsword guard
    c.put(38, 11, yellow[5])
    c.put(39, 11, orange[4])

    # Two-handed wrapped greatsword grip (x=37..40, y=3..9) + heavy iron ring pommel (y=1..3)
    for y in range(4, 10):
        c.put(37, y, kuro[0])
        c.put(38, y, red[3] if y % 2 == 0 else cha[4])
        c.put(39, y, maple[2] if y % 2 == 0 else cha[2])
        c.put(40, y, kuro[0])
    c.hspan(37, 40, 1, kuro[0])
    c.put(36, 2, kuro[0])
    c.put(37, 2, steel[5])
    c.put(40, 2, kuro[3])
    c.put(41, 2, kuro[0])
    c.hspan(37, 40, 3, yellow[3])

    # Crimson Silk Cloth Wraps bound around the Xuan-Iron Greatsword + Wind-Whipped Streamer
    for band_y in (17, 18, 19, 21, 22):
        for x in range(35, 43):
            if x in (35, 42):
                c.put(x, band_y, maple[0])
            elif x <= 38:
                c.put(x, band_y, red[4] if band_y in (17, 21) else red[3])
            else:
                c.put(x, band_y, maple[3] if band_y in (18, 22) else red[2])
    # Fluttering tattered crimson silk tail streaming right (x=42..55, y=15..21)
    streamer_pts = [
        (42, 18, 3), (43, 18, 3), (44, 17, 3), (45, 17, 3), (46, 16, 3),
        (47, 16, 2), (48, 17, 2), (49, 17, 2), (50, 16, 2), (51, 15, 2),
        (52, 15, 1), (53, 16, 1), (54, 15, 1),
    ]
    for sx, sy, sh in streamer_pts:
        c.put(sx, sy - 1, maple[0])
        c.put(sx, sy, red[4] if sx < 49 else red[3])
        if sh >= 2:
            c.put(sx, sy + 1, maple[3])
        if sh >= 3:
            c.put(sx, sy + 2, maple[1])
        c.put(sx, sy + sh, maple[0])

    # 5. Mid & Foreground Blades Plunged Across the Mound (8 more distinct blades = 15+1=16 total!)
    # (8) Left-mid chipped battle dadao
    draw_angled_blade(13, 47, 6, 27, 2, (kuro[0], kuro[3], steel[4]), cha[4], cedar[3], notched=True)
    c.hspan(11, 15, 47, stone[1])
    # (9) Mid-left-inner willow-leaf saber with pale silk strip
    draw_angled_blade(26, 44, 21, 25, 1, (steel[0], steel[3], steel[5]), yellow[3], wood_col(pal, 3), cream[4])
    c.hspan(24, 28, 44, moss[2])
    # (10) Mid-center-left ancient dark iron sword
    draw_angled_blade(32, 42, 30, 25, 1, (kuro[0], kuro[2], kawara[5]), cha[4], dark_col(pal, 3))
    # (11) Mid-right Wudang emerald-tasseled jian
    draw_angled_blade(52, 43, 56, 24, 1, (steel[0], steel[4], steel[6]), yellow[4], green[2], green[4])
    c.hspan(50, 54, 43, stone[2])
    # (12) Far-right lower heavy notched iron saber
    draw_angled_blade(66, 51, 74, 30, 2, (kuro[0], brick[2], steel[4]), cha[4], straw[3], notched=True)
    c.hspan(64, 68, 51, soil[2])
    # (13) Mid-left snapped rusted blade stub (jagged broken top, no hilt!)
    for bi in range(11):
        bx = 17 + bi // 4
        by = 38 + bi
        c.put(bx - 1, by, kuro[0])
        c.put(bx, by, steel[4] if bi < 5 else orange[2])
        c.put(bx + 1, by, brick[2])
        c.put(bx + 2, by, kuro[0])
    c.put(17, 37, steel[5])  # jagged diagonal break
    c.hspan(16, 21, 49, moss[1])
    # (14) Front-left short dagger-jian in lower mossy boulder
    draw_angled_blade(11, 56, 8, 42, 1, (steel[0], steel[3], steel[5]), yellow[2], red[2])
    c.hspan(9, 13, 56, moss[2])
    # (15) Front-right fallen hero's gold-hilt sword with cream-gold streamer
    draw_angled_blade(61, 56, 66, 38, 1, (steel[0], kawara[4], steel[6]), yellow[4], cha[4], cream[4])
    c.hspan(59, 63, 56, stone[2])

    # 6. Weathered Front Granite Stele Bearing Crisp Pixel Hanja `劍塚` (x=31..49, y=34..62)
    # Stepped lotus/tortoise stone plinth base (x=29..51, y=57..62)
    c.hspan(30, 52, 62, kuro[0])
    for y in range(57, 62):
        for x in range(30, 51):
            if x in (30, 50) or y == 61:
                c.put(x, y, stone[0])
            elif y == 57:
                c.put(x, y, stone[5] if x < 44 else stone[3])
            elif (x - 31) % 4 == 0 and y in (58, 59):
                c.put(x, y, stone[1])  # carved lotus petal grooves
            else:
                c.put(x, y, stone[3] if x < 42 else stone[2])

    # Stele 3/4 Rounded Top Cap (y=34..37) + 2px Left Sunlit Bevel + Right Shadow Thickness
    for y in range(34, 58):
        trim = 2 if y == 34 else (1 if y == 35 else 0)
        lx, rx = 32 + trim, 48 - trim
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 34:
                c.put(x, y, stone[0])
            elif y in (35, 36):
                # 3/4 horizontal top bevel of stele + weathered moss tuft on NW shoulder
                if x <= 36:
                    c.put(x, y, moss[3] if (x + y) % 2 == 0 else moss[4])
                else:
                    c.put(x, y, stone[6] if x < 43 else stone[4])
            elif x == lx + 1:
                c.put(x, y, stone[5] if y > 38 else moss[2])
            elif x == rx - 1:
                c.put(x, y, stone[2])
            else:
                # Pale weathered granite tablet face (x=34..46, 13px wide!) for high-contrast Hanja
                v = hnoise(x, y, 131) % 5
                c.put(x, y, stone[5] if v < 3 else (concrete[5] if v == 3 else stone[4]))

    # Chiseled Ancient Sword & Cloud-Qi Relief (`古劍浮雕`) on Weathered Granite Stele (x=35..45, y=37..56)
    sword_relief = [
        "....dYG....",  # y=37: archaic ring pommel top
        "...dY.Gd...",  # y=38: hollow ring pommel
        "....dYG....",  # y=39: cord-wrapped ancient grip + cinnabar trace
        ".c..dRG..c.",  # y=40: grip + symmetrical cloud-qi curls
        "ccyYYYYGg.c",  # y=41: winged archaic bronze crossguard (`劍格`)!
        ".c.dYYYd.c.",  # y=42: guard collar
        "...dWSsd...",  # y=43: chiseled upright jian blade + central fuller
        ".c.dWRsd.c.",  # y=44: ancient cinnabar/blood-iron fuller groove
        "c..dWSsd..c",  # y=45: sunlit left bevel + shaded right bevel
        ".c.dWRsd.c.",  # y=46: fuller groove
        "...dWSsd...",  # y=47: blade mid-lower
        ".c.dWSsd.c.",  # y=48: cloud-qi engraving flanking blade
        "cc.dWRsd.cc",  # y=49: lower fuller
        "...dWSsd...",  # y=50: blade taper
        "...dWSsd...",  # y=51: blade taper
        "....dWsd...",  # y=52: narrowing ancient sword tip
        "....dWd....",  # y=53: sharp chiseled jian point
        "..ssddss...",  # y=54: carved lotus-rock pedestal wave at stele base
        ".sSSSSSSs..",  # y=55: sunlit chisel relief sill
    ]
    relief_legend = {
        "Y": orange[4],
        "y": cha[6],
        "G": cha[4],
        "R": red[3],
        "W": stone[6],
        "S": steel[5],
        "s": stone[3],
        "d": stone[1],
        "c": stone[2],
    }
    for gy, row in enumerate(sword_relief):
        for gx, ch in enumerate(row):
            if ch in relief_legend:
                c.put(35 + gx, 37 + gy, relief_legend[ch])

    return c


def wood_col(pal: Palette, idx: int) -> RGBA:
    return pal["wood"][idx]


def dark_col(pal: Palette, idx: int) -> RGBA:
    return pal["darkwood"][idx]


# =============================================================================
# 4. mu-w12-plum-blossom-poles.png (4x3 tiles = 64x48 px — 경공 매화장 말뚝 진법)
# =============================================================================


def build_plum_blossom_poles(pal: Palette) -> PixelCanvas:
    """
    4x3 (64x48) Qinggong Plum-Blossom Poles Training Array (`경공 매화장 말뚝 진법`):
      - Authentic 11-post martial training formation: Left 5-pole plum-blossom quincunx
        + Central stepping post + Right 5-pole plum-blossom quincunx at staggered heights.
      - Tamped earth & wedged stone base sockets (soil/earth/stone) + cast bottom-right
        ground shadows proportional to post height.
      - Peeled cedar/pine cylindrical shafts (cedar/wood/floorwood) with vertical bark/grain
        fissures, braided hemp rope collars (straw), and iron reinforcement bands on king-posts.
      - Crisp 3/4 elliptical growth-ring top faces (cream/cedar/kinari) with scuffed chalky
        foot-strike centers + scattered fallen pink plum-blossom petals on ground sockets.
    """
    c = PixelCanvas(64, 48)
    cedar = pal["cedar"]
    wood = pal["wood"]
    darkwood = pal["darkwood"]
    floorwood = pal["floorwood"]
    straw = pal["straw"]
    cream = pal["cream"]
    kinari = pal["kinari"]
    soil = pal["soil"]
    earth = pal["earth"]
    stone = pal["stone"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    pink = pal["pink"]
    moss = pal["moss"]

    # 11 staggered poles: (cx, base_y, shaft_h, rx, has_iron_band)
    # Left 5-pole quincunx + 1 center entry stepping pole + Right 5-pole quincunx
    poles = [
        # Rear row (sorted strictly ascending by base_y for clean painter's order)
        (25, 22, 15, 4, False),  # 1. Left-NE tall post (top y=7)
        (39, 22, 14, 4, False),  # 2. Right-NW mid-tall post (top y=8)
        (10, 23, 13, 4, False),  # 3. Left-NW mid post (top y=10)
        (54, 23, 16, 4, False),  # 4. Right-NE tall post (top y=7)
        # Central king-posts of both plum-blossom quincunxes
        (18, 31, 19, 4, True),   # 5. Left-Center king-post (top y=12)
        (47, 31, 21, 4, True),   # 6. Right-Center grand apex king-post (top y=10)
        # Front row + central stepping bridge post
        (9,  40, 11, 4, False),  # 7. Left-SW entry post (top y=29)
        (24, 41, 14, 4, False),  # 8. Left-SE inner post (top y=27)
        (40, 41, 13, 4, False),  # 9. Right-SW inner post (top y=28)
        (55, 42, 15, 4, False),  # 10. Right-SE front post (top y=27)
        (32, 44, 9,  4, False),  # 11. Center low stepping starter post (top y=35)
    ]

    # Subtle beaten-earth training ring connection pads under each quincunx (purely around bases)
    for cx_p, base_y, shaft_h, rx_p, _ in poles:
        # Cast bottom-right contact & directional shadow on ground
        sh_len = min(6, 3 + shaft_h // 5)
        for sy in range(base_y - 1, min(47, base_y + 4)):
            dy = sy - base_y
            sx0 = cx_p - rx_p + max(0, dy)
            sx1 = min(62, cx_p + rx_p + sh_len - abs(dy))
            for sx in range(sx0, sx1 + 1):
                if sx > cx_p + rx_p:
                    c.put(sx, sy, kuro[0] if sy <= base_y + 1 else soil[0])
                else:
                    c.put(sx, sy, soil[0])

    def draw_single_pole(
        cx_p: int,
        base_y: int,
        shaft_h: int,
        rx_p: int,
        iron_king: bool,
        idx_seed: int,
    ) -> None:
        top_y = base_y - shaft_h

        # A. Tamped Earth & Wedged Stone Base Collar Socket (base_y - 1 .. base_y + 2)
        for oy in range(-1, 3):
            py = base_y + oy
            pad_w = rx_p + (2 if oy in (0, 1) else 1)
            for ox in range(-pad_w, pad_w + 1):
                px = cx_p + ox
                if abs(ox) == pad_w or oy == 2:
                    c.put(px, py, soil[0])
                elif oy == -1:
                    c.put(px, py, earth[2] if ox < 0 else soil[2])
                else:
                    # Wedged stabilizing river stones on left/right of socket
                    if abs(ox) in (rx_p, rx_p + 1) and (ox + idx_seed) % 2 == 0:
                        c.put(px, py, stone[3] if ox < 0 else stone[1])
                    else:
                        c.put(px, py, soil[3] if ox < 0 else soil[2])
        # Tiny tuft of moss at damp north-left base of select poles
        if idx_seed % 3 == 0:
            c.put(cx_p - rx_p, base_y, moss[3])
            c.put(cx_p - rx_p + 1, base_y + 1, moss[2])

        # B. Cylindrical Peeled Cedar/Pine Timber Shaft (top_y + 2 .. base_y)
        for y in range(top_y + 2, base_y + 1):
            is_base_lip = (y == base_y)
            for ox in range(-rx_p, rx_p + 1):
                px = cx_p + ox
                if ox == -rx_p:
                    c.put(px, y, cedar[0])
                    continue
                if ox == rx_p:
                    c.put(px, y, wood[0])
                    continue
                if is_base_lip:
                    c.put(px, y, wood[1] if ox >= 0 else cedar[2])
                    continue
                # Cylindrical 3/4 wood shading with subtle vertical grain & knot checks
                grain = hnoise(px, y // 3, 200 + idx_seed) % 6
                if ox == -rx_p + 1:
                    col = cedar[4] if grain else floorwood[3]
                elif ox == -rx_p + 2:
                    col = cedar[5] if grain < 4 else cedar[6]
                elif ox == 0:
                    col = cedar[4] if grain < 4 else cedar[3]
                elif ox == 1:
                    col = cedar[3] if grain < 4 else wood[3]
                elif ox == 2:
                    col = wood[2] if grain < 5 else wood[1]
                else:
                    col = cedar[2]  # subtle reflected bounce on far right
                # Vertical seasoned check split on front-right of taller poles
                if ox == 1 and (top_y + 6 <= y <= base_y - 4) and (idx_seed % 2 == 1) and (y % 3 != 0):
                    col = wood[1]
                c.put(px, y, col)

        # C. Braided Hemp Rope Anti-Split Binding Collar below top cap (top_y + 3 .. top_y + 5)
        rope_y0 = top_y + 3
        for ry_c in (rope_y0, rope_y0 + 1):
            if ry_c >= base_y:
                continue
            for ox in range(-rx_p, rx_p + 1):
                px = cx_p + ox
                if abs(ox) == rx_p:
                    c.put(px, ry_c, wood[0])
                elif ox < 0:
                    c.put(px, ry_c, straw[4] if (ox + ry_c) % 2 == 0 else straw[3])
                elif ox <= 1:
                    c.put(px, ry_c, straw[3] if (ox + ry_c) % 2 == 0 else straw[2])
                else:
                    c.put(px, ry_c, straw[1])

        # Iron reinforcement band + rivet on the two tall central king-posts
        if iron_king:
            band_y = base_y - shaft_h // 2
            for ox in range(-rx_p, rx_p + 1):
                px = cx_p + ox
                if abs(ox) == rx_p:
                    c.put(px, band_y, steel[0])
                elif ox < 0:
                    c.put(px, band_y, steel[4])
                elif ox == 0:
                    c.put(px, band_y, cream[4])  # glinting iron rivet head
                else:
                    c.put(px, band_y, steel[2] if ox == 1 else steel[1])

        # D. Crisp 3/4 Circular Growth-Ring End-Grain Top Cap (top_y - 2 .. top_y + 2)
        # 9px wide x 5px tall ellipse showing unmistakable 3/4 horizontal top plane!
        for oy in range(-2, 3):
            hw = rx_p if abs(oy) <= 1 else rx_p - 1
            py = top_y + oy
            for ox in range(-hw, hw + 1):
                px = cx_p + ox
                on_border = (abs(oy) == 2) or (abs(ox) == hw)
                if on_border:
                    if oy == -2:
                        c.put(px, py, cedar[1])
                    elif oy == 2:
                        # Bright sunlit front bevel separating horizontal top from vertical shaft
                        c.put(px, py, cedar[6] if ox <= 0 else cedar[4])
                    else:
                        c.put(px, py, cedar[0] if ox < 0 else wood[0])
                else:
                    # Concentric growth ring + chalky scuffed qinggong foot-strike center!
                    ring_d = abs(ox) + abs(oy) * 2
                    if ox == 0 and oy == 0:
                        c.put(px, py, kinari[5])  # chalk/sole strike scuff mark
                    elif ring_d <= 2:
                        c.put(px, py, cream[5] if ox <= 0 else cream[4])
                    elif ring_d == 3:
                        c.put(px, py, cedar[4])  # darker heartwood growth ring
                    else:
                        c.put(px, py, cream[4] if ox < 0 else cream[3])

    for i_p, (cx_p, base_y, shaft_h, rx_p, iron_k) in enumerate(poles):
        draw_single_pole(cx_p, base_y, shaft_h, rx_p, iron_k, i_p)

    # Fallen pink plum-blossom petals (`매화 꽃잎`) on sockets & pole tops for signature Murim charm
    petals = [
        (13, 24, pink[4]),
        (21, 32, pink[5]),
        (44, 32, pink[4]),
        (35, 44, pink[5]),
        (51, 43, pink[3]),
        (17, 12, pink[4]),  # single petal resting on left king-post top!
    ]
    for px, py, pcol in petals:
        c.put(px, py, pcol)

    return c


# =============================================================================
# 5. mu-w12-wooden-dummy-pair.png (3x2 tiles = 48x32 px — 무관 목인장 한 쌍)
# =============================================================================


def build_wooden_dummy_pair(pal: Palette) -> PixelCanvas:
    """
    3x2 (48x32) Wuxia Martial Hall Wooden Training Dummy Pair (`무관 목인장 한 쌍`):
      - Left Dummy (x=2..22): Polished golden cedar dummy mounted on a heavy mortised
        cross-frame base, featuring 3/4 cylindrical end-grain cap, 3 staggered pegged
        jutting wooden arms with rear tenon pins, bent lower kicking leg, and braided
        hemp-rope torso striking zone with pale palm-strike scuffs.
      - Right Dummy (x=25..46): Iron-reinforced dark hardwood conditioning dummy mounted
        on an iron-bracketed cross-frame base, featuring steel collar bands, glinting
        brass bolts, quilted canvas sandbag torso pad with knuckle-impact wear, iron-capped
        jutting arms, and steel-shod bent kicking leg.
    """
    c = PixelCanvas(48, 32)
    wood = pal["wood"]
    cedar = pal["cedar"]
    darkwood = pal["darkwood"]
    floorwood = pal["floorwood"]
    cha = pal["cha"]
    straw = pal["straw"]
    cream = pal["cream"]
    kinari = pal["kinari"]
    steel = pal["steel"]
    yellow = pal["yellow"]
    orange = pal["orange"]
    brick = pal["brick"]
    red = pal["red"]
    kuro = pal["kuro"]
    stone = pal["stone"]

    def draw_cross_frame_base(cx_d: int, iron_clamped: bool) -> None:
        # Contact shadow under 3/4 X-shaped / H-mortised heavy timber cross-frame (y=25..31)
        c.hspan(cx_d - 9, cx_d + 10, 30, kuro[0])
        c.hspan(cx_d - 7, cx_d + 8, 31, darkwood[0])

        # Rear transverse beam (y=24..26, x=cx_d-8 .. cx_d+8) in 3/4 perspective
        for x in range(cx_d - 8, cx_d + 9):
            if x in (cx_d - 8, cx_d + 8):
                c.put(x, 24, darkwood[0])
                c.put(x, 25, darkwood[0])
                c.put(x, 26, darkwood[0])
            else:
                c.put(x, 24, cedar[4] if not iron_clamped else wood[4])  # 3/4 beam top
                c.put(x, 25, wood[3] if not iron_clamped else darkwood[3])
                c.put(x, 26, darkwood[1])

        # Diagonal/front-to-back mortised runner legs jutting NW->SE and NE->SW (y=23..30)
        for step in range(-4, 5):
            # Left runner leg (front-left foot at cx_d-8, y=29)
            lx = cx_d - 4 - (step if step > 0 else step // 2)
            ly = 26 + step // 2 + (1 if step > 1 else 0)
            c.hspan(lx - 2, lx + 1, ly - 1, cedar[4] if not iron_clamped else wood[3])
            c.hspan(lx - 2, lx + 1, ly, wood[2] if not iron_clamped else darkwood[2])
            c.put(lx - 3, ly, darkwood[0])
            c.put(lx + 2, ly, darkwood[0])
            # Right runner leg (front-right foot at cx_d+8, y=29)
            rx = cx_d + 4 + (step if step > 0 else step // 2)
            ry = 26 + step // 2 + (1 if step > 1 else 0)
            c.hspan(rx - 1, rx + 2, ry - 1, cedar[3] if not iron_clamped else wood[3])
            c.hspan(rx - 1, rx + 2, ry, wood[1] if not iron_clamped else darkwood[1])
            c.put(rx - 2, ry, darkwood[0])
            c.put(rx + 3, ry, darkwood[0])

        # Front horizontal cross-tie beam (y=27..29, x=cx_d-9 .. cx_d+9)
        for x in range(cx_d - 9, cx_d + 10):
            if x in (cx_d - 9, cx_d + 9):
                c.vspan(x, 27, 29, darkwood[0])
            else:
                c.put(x, 27, cedar[5] if (not iron_clamped and x < cx_d) else wood[4])
                c.put(x, 28, wood[3] if x < cx_d else wood[2])
                c.put(x, 29, darkwood[0])

        # Mortise pegs or iron corner brackets + stone stabilizer weights
        if iron_clamped:
            for bx in (cx_d - 6, cx_d + 5):
                c.hspan(bx, bx + 1, 27, steel[4])
                c.hspan(bx, bx + 1, 28, steel[2])
                c.put(bx, 27, yellow[4])  # brass bolt on base bracket
            # Heavy grey granite anchor blocks on rear beam ends
            for sx in (cx_d - 7, cx_d + 6):
                c.hspan(sx, sx + 1, 23, stone[4])
                c.hspan(sx, sx + 1, 24, stone[2])
        else:
            c.put(cx_d - 6, 28, straw[4])  # wooden dowel peg
            c.put(cx_d + 6, 28, straw[3])
            # Rear angled timber strut bracing the cedar trunk (y=19..25)
            c.line(cx_d - 2, 19, cx_d - 5, 24, wood[3])
            c.line(cx_d + 2, 19, cx_d + 5, 24, wood[2])

    # =========================================================================
    # LEFT DUMMY (cx=12): Polished Golden Cedar Dummy (`금삼목 목인장`)
    # =========================================================================
    draw_cross_frame_base(12, iron_clamped=False)
    cx1 = 12

    # Rear tenon pegs protruding behind trunk (x=7..8 and x=16..17 at y=8..9)
    c.hspan(7, 8, 9, wood[2])
    c.put(7, 8, cedar[4])
    c.hspan(16, 17, 8, wood[1])

    # Cylindrical Golden Cedar Trunk (x=9..15, width=7px, y=4..27)
    for y in range(4, 28):
        for ox in range(-3, 4):
            px = cx1 + ox
            if ox == -3:
                c.put(px, y, cedar[0])
            elif ox == 3:
                c.put(px, y, wood[0])
            elif y == 27:
                c.put(px, y, darkwood[1])
            elif y == 7:
                # Turned neck groove ring
                c.put(px, y, wood[2] if ox < 0 else wood[1])
            else:
                if ox == -2:
                    col = floorwood[4]
                elif ox == -1:
                    col = cedar[6] if y < 14 else cedar[5]
                elif ox == 0:
                    col = floorwood[4] if (y % 4 != 0) else cedar[4]
                elif ox == 1:
                    col = cedar[3]
                else:
                    col = wood[2]
                c.put(px, y, col)

    # 3/4 Cylindrical Growth-Ring Top Cap of Left Dummy (x=9..15, y=2..4)
    c.hspan(10, 14, 1, cedar[0])
    c.put(9, 2, cedar[0])
    c.hspan(10, 14, 2, cream[5])
    c.put(12, 2, cedar[4])  # heartwood pith dot
    c.put(15, 2, wood[0])
    c.put(9, 3, cedar[0])
    c.hspan(10, 14, 3, cream[4])
    c.put(15, 3, wood[0])
    c.hspan(10, 14, 4, cedar[6])  # crisp sunlit 3/4 front rim

    # Rope-Wrapped Torso Target Zone (y=13..19) + Scuffed Palm-Strike Marks
    for y in range(13, 20):
        for ox in range(-3, 4):
            px = cx1 + ox
            if abs(ox) == 3:
                c.put(px, y, wood[0])
            elif ox <= -1:
                c.put(px, y, straw[4] if (ox + y) % 2 == 0 else straw[3])
            elif ox <= 1:
                c.put(px, y, straw[3] if (ox + y) % 2 == 0 else cedar[4])
            else:
                c.put(px, y, straw[1])
    # Scuffed pale palm-strike marks on rope pad
    c.put(11, 15, cream[6])
    c.put(12, 16, cream[5])
    c.put(11, 17, kinari[4])

    # 3 Staggered Pegged Jutting Wooden Arms (Left Dummy)
    # 1) Upper-left high arm jutting SW (from socket x=10,y=9 out to x=5,y=11)
    c.put(10, 9, darkwood[0])  # mortise socket
    for i in range(6):
        ax, ay = 10 - i, 9 + (i // 2)
        c.put(ax, ay - 1, cedar[0])
        c.put(ax, ay, cedar[6] if i < 4 else cream[5])
        c.put(ax, ay + 1, cedar[3] if i < 5 else cream[4])
        c.put(ax, ay + 2, wood[0])
    c.vspan(4, 10, 12, cedar[0])

    # 2) Upper-right staggered arm jutting SE (from socket x=14,y=8 out to x=20,y=11)
    c.put(14, 8, darkwood[0])
    for i in range(6):
        ax, ay = 14 + i, 8 + (i // 2)
        c.put(ax, ay - 1, cedar[0])
        c.put(ax, ay, cedar[5] if i < 5 else cream[5])
        c.put(ax, ay + 1, wood[3] if i < 5 else cream[3])
        c.put(ax, ay + 2, wood[0])
    c.vspan(20, 10, 11, wood[0])

    # 3) Middle center-line arm thrusting forward-south (x=11..15, y=14..17)
    c.hspan(11, 13, 13, darkwood[0])
    for step in range(4):
        ax, ay = 12 + step // 2, 14 + step
        c.put(ax - 1, ay, wood[0])
        c.put(ax, ay, cedar[6] if step < 3 else cream[6])
        c.put(ax + 1, ay, cedar[4] if step < 3 else cream[4])
        c.put(ax + 2, ay, wood[0])
    c.hspan(13, 14, 18, wood[0])

    # Lower Bent Wooden Kicking Leg (`하단 목각`, knee jutting forward at y=21..26)
    for step in range(6):
        kx = 12 + (step if step < 3 else 2)
        ky = 21 + step
        c.put(kx - 1, ky, wood[0])
        c.put(kx, ky, straw[4] if step in (3, 4) else cedar[5])
        c.put(kx + 1, ky, straw[2] if step in (3, 4) else wood[3])
        c.put(kx + 2, ky, wood[0])
    c.hspan(14, 15, 27, darkwood[0])

    # =========================================================================
    # RIGHT DUMMY (cx=36): Iron-Banded Conditioning Dummy (`철갑 사대 목인장`)
    # =========================================================================
    draw_cross_frame_base(36, iron_clamped=True)
    cx2 = 36

    # Cylindrical Dark Ironwood Trunk (x=33..39, width=7px, y=4..27)
    for y in range(4, 28):
        for ox in range(-3, 4):
            px = cx2 + ox
            if ox == -3:
                c.put(px, y, darkwood[0])
            elif ox == 3:
                c.put(px, y, kuro[0])
            elif y == 27:
                c.put(px, y, darkwood[0])
            else:
                if ox == -2:
                    col = cha[4]
                elif ox == -1:
                    col = cha[5] if y < 12 else wood[4]
                elif ox == 0:
                    col = wood[3]
                elif ox == 1:
                    col = darkwood[3]
                else:
                    col = darkwood[2]
                c.put(px, y, col)

    # 3/4 Cylindrical Top Cap with Riveted Iron Rim Collar (x=33..39, y=1..5)
    c.hspan(34, 38, 1, steel[0])
    c.put(33, 2, steel[0])
    c.hspan(34, 38, 2, cream[4])
    c.put(36, 2, wood[3])
    c.put(39, 2, steel[0])
    c.put(33, 3, steel[0])
    c.hspan(34, 38, 3, cream[3])
    c.put(39, 3, steel[0])
    # Upper steel collar band + brass bolts (y=4..6) and lower steel waist band (y=20..21)
    for band_y in (4, 5, 20, 21):
        for ox in range(-3, 4):
            px = cx2 + ox
            if abs(ox) == 3:
                c.put(px, band_y, steel[0])
            elif ox < 0:
                c.put(px, band_y, steel[5] if band_y in (4, 20) else steel[4])
            elif ox == 0:
                c.put(px, band_y, steel[3])
            else:
                c.put(px, band_y, steel[2] if ox == 1 else steel[1])
    # Glinting brass bolts on iron bands
    for bx, by in ((34, 5), (38, 5), (34, 20), (38, 20)):
        c.put(bx, by, yellow[5] if bx < 36 else yellow[3])

    # Quilted Off-White Canvas Sandbag Torso Pad (`사대 복대`, x=32..40, y=12..19)
    for y in range(12, 20):
        for ox in range(-4, 5):
            px = cx2 + ox
            if abs(ox) == 4 or y in (12, 19):
                c.put(px, y, cream[0] if ox < 2 else darkwood[0])
            elif ox == -3:
                c.put(px, y, cream[5])
            elif ox in (-2, -1):
                c.put(px, y, cream[6] if (ox + y) % 2 == 0 else cream[4])
            elif ox in (0, 1):
                c.put(px, y, kinari[4] if (ox + y) % 2 == 0 else cream[3])
            else:
                c.put(px, y, cream[2] if ox == 2 else cream[1])
    # Laced side cord stitches & bloodied iron-palm strike mark at solar plexus!
    c.put(35, 15, brick[4])
    c.put(36, 15, red[3])
    c.put(36, 16, brick[3])
    c.put(35, 16, kinari[3])

    # 3 Iron-Capped Pegged Jutting Arms (Right Dummy)
    # 1) Upper-left arm (x=29..34, y=8..11) with steel striking sleeve & brass rivet
    for i in range(6):
        ax, ay = 34 - i, 8 + (i // 2)
        c.put(ax, ay - 1, kuro[0])
        c.put(ax, ay, steel[5] if i >= 3 else cha[5])
        c.put(ax, ay + 1, steel[3] if i >= 3 else wood[3])
        c.put(ax, ay + 2, kuro[0])
    c.put(30, 9, yellow[4])
    c.vspan(28, 9, 11, steel[0])

    # 2) Upper-right arm (x=38..44, y=9..12) with steel striking sleeve
    for i in range(6):
        ax, ay = 38 + i, 9 + (i // 2)
        c.put(ax, ay - 1, kuro[0])
        c.put(ax, ay, steel[4] if i >= 3 else cha[4])
        c.put(ax, ay + 1, steel[2] if i >= 3 else darkwood[2])
        c.put(ax, ay + 2, kuro[0])
    c.put(42, 10, yellow[4])
    c.vspan(44, 11, 12, steel[0])

    # 3) Middle iron-shod thrusting arm jutting forward over canvas sandbag (x=35..39, y=14..18)
    for step in range(4):
        ax, ay = 36 + step // 2, 14 + step
        c.put(ax - 1, ay, steel[0])
        c.put(ax, ay, steel[6] if step == 3 else steel[4])
        c.put(ax + 1, ay, steel[5] if step == 3 else steel[2])
        c.put(ax + 2, ay, steel[0])
    c.hspan(37, 38, 18, steel[0])

    # Lower Bent Iron-Shod Kicking Leg (x=35..40, y=21..27)
    for step in range(6):
        kx = 36 + (step if step < 3 else 2)
        ky = 21 + step
        c.put(kx - 1, ky, kuro[0])
        c.put(kx, ky, steel[5] if step >= 2 else wood[4])
        c.put(kx + 1, ky, steel[3] if step >= 2 else darkwood[2])
        c.put(kx + 2, ky, kuro[0])
    c.put(38, 24, yellow[4])
    c.hspan(38, 39, 27, kuro[0])

    return c


# =============================================================================
# 6. mu-w12-bamboo-bridge-v.png (3x5 tiles = 48x80 px — 산곡 청죽 세로 출렁다리)
# =============================================================================


def build_bamboo_bridge_v(pal: Palette) -> PixelCanvas:
    """
    3x5 (48x80) North-South Mountain-Gorge Green Bamboo Suspension Bridge:
      - North (ry=0, y=0..15) and South (ry=4, y=64..79) cut-granite & mossy masonry
        abutment piers with carved stone mooring bollards wrapped in thick hemp cables.
      - Center column (rx=1, x=16..31): continuous walkable suspension deck of horizontal
        lashed green mountain bamboo (foliage/green/midori) & sun-cured golden bamboo
        (straw/cedar) poles with staggered bamboo nodes and twin hemp X-lashing rails.
      - Left (rx=0, x=0..15) and Right (rx=2, x=32..47) columns: 4 pairs of upright green
        bamboo stanchion posts, sagging braided hemp handrail cables, open-mesh woven
        bamboo diamond safety netting (transparent chasm gaps), and sect warning ribbons.
    """
    c = PixelCanvas(48, 80)
    foliage = pal["foliage"]
    green = pal["green"]
    moss = pal["moss"]
    midori = pal["midori"]
    straw = pal["straw"]
    cedar = pal["cedar"]
    wood = pal["wood"]
    darkwood = pal["darkwood"]
    cream = pal["cream"]
    stone = pal["stone"]
    flag = pal["flagstone"]
    pave = pal["pavement"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    red = pal["red"]
    maple = pal["maple"]
    yellow = pal["yellow"]

    # 1. North Stone Masonry Abutment Pier (`ry=0`, y=0..15, x=4..43)
    for y in range(1, 16):
        trim = 2 if y <= 2 else (1 if y <= 4 else 0)
        lx, rx = 4 + trim, 43 - trim
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 1:
                c.put(x, y, stone[0])
            elif y >= 13:
                # 3/4 south vertical stone cliff overhang of the north pier above the gorge!
                mortar = (x % 6 == 0) or (y == 15)
                if y == 15:
                    c.put(x, y, kuro[0])
                elif 15 <= x <= 32:
                    c.put(x, y, wood[1] if y == 14 else stone[2])
                else:
                    c.put(x, y, stone[1] if mortar else pave[2])
            else:
                # Horizontal 3/4 stone pier apron + beveled central threshold ramp (x=16..31)
                if 16 <= x <= 31:
                    if y in (5, 9):
                        c.put(x, y, stone[2])
                    elif y in (6, 10):
                        c.put(x, y, stone[5] if x < 26 else stone[4])
                    else:
                        c.put(x, y, flag[4] if (x + y) % 3 else stone[4])
                else:
                    joint = (y % 4 == 0) or (((x + (y // 4) * 3) % 7) == 0)
                    if joint:
                        c.put(x, y, stone[2])
                    elif hnoise(x, y, 301) % 4 == 0:
                        c.put(x, y, moss[3] if x < 24 else moss[2])
                    else:
                        c.put(x, y, stone[4] if x < 24 else stone[3])

    # 2. South Stone Masonry Abutment Pier (`ry=4`, y=64..79, x=4..43)
    c.hspan(5, 44, 79, kuro[0])
    for y in range(64, 79):
        trim = 1 if y >= 77 else 0
        lx, rx = 4 + trim, 43 - trim
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 78:
                c.put(x, y, stone[0] if y < 78 else kuro[0])
            elif y == 64:
                c.put(x, y, stone[5] if x < 28 else stone[4])
            elif y >= 73 and not (16 <= x <= 31):
                # South vertical dressed-ashlar pier face (y=73..77)
                mortar = (y == 75) or ((x + (y // 3) * 4) % 7 == 0)
                if y == 73:
                    c.put(x, y, stone[5] if x < 24 else stone[3])
                elif mortar:
                    c.put(x, y, stone[1])
                elif hnoise(x, y, 307) % 5 == 0:
                    c.put(x, y, moss[2])
                else:
                    c.put(x, y, stone[3] if x < 24 else pave[2])
            elif 16 <= x <= 31:
                # Central stepped granite threshold stairs (y=70..77)
                if y in (71, 74, 77):
                    c.put(x, y, stone[2] if y < 77 else stone[1])
                elif y in (72, 75):
                    c.put(x, y, stone[5] if x < 26 else stone[4])
                else:
                    c.put(x, y, flag[4] if (x + y) % 2 == 0 else stone[4])
            else:
                joint = (y % 4 == 0) or ((x % 6) == 0)
                if joint:
                    c.put(x, y, stone[2])
                elif hnoise(x, y, 311) % 4 == 0:
                    c.put(x, y, moss[3] if x < 24 else moss[2])
                else:
                    c.put(x, y, stone[4] if x < 24 else flag[3])

    # 3. Under-Deck Main Bamboo Stringers & Heavy Hemp Suspension Cables (y=11..70)
    for y in range(11, 71):
        # Slight suspension curve inward by 1px near mid-span (y=34..46)
        sag_in = 1 if 30 <= y <= 50 else 0
        lx_s = 14 + sag_in
        rx_s = 33 - sag_in
        # Left & right under-deck bamboo girder + deep chasm drop shadow
        c.put(lx_s - 1, y, foliage[0])
        c.put(lx_s, y, straw[3] if y % 2 == 0 else straw[2])
        c.put(rx_s, y, straw[2] if y % 2 == 0 else wood[2])
        c.put(rx_s + 1, y, kuro[0])

    # 4. Continuous Center Walkable Bamboo Slat Deck (`rx=1`, x=15..32, y=11..70)
    # 20 horizontal round bamboo poles (3px each: sunlit upper rim, round belly, dark gap)
    for slat_idx in range(20):
        y0 = 11 + slat_idx * 3
        # Alternate fresh emerald-green mountain bamboo (2 slats) & cured golden bamboo (1 slat)
        is_golden = (slat_idx % 3 == 2)
        sag_in = 1 if 30 <= y0 <= 50 else 0
        x_left = 15 + sag_in
        x_right = 32 - sag_in
        # Staggered vertical bamboo node ring positions (`대나무 마디`)
        node_x1 = 19 + ((slat_idx * 5) % 5)
        node_x2 = 25 + ((slat_idx * 3) % 5)

        for dy_s in range(3):
            y = y0 + dy_s
            for x in range(x_left, x_right + 1):
                if x == x_left:
                    c.put(x, y, wood[0] if is_golden else foliage[0])
                    continue
                if x == x_right:
                    c.put(x, y, darkwood[0] if is_golden else foliage[0])
                    continue
                if dy_s == 2:
                    # Narrow shadow crevice between round bamboo poles (with under-cable peek)
                    if x in (17, 18, 29, 30):
                        c.put(x, y, wood[1])
                    else:
                        c.put(x, y, foliage[0] if not is_golden else darkwood[1])
                    continue

                is_node = x in (node_x1, node_x2)
                is_worn_center = (22 <= x <= 25) and (hnoise(x, slat_idx, 331) % 3 == 0)
                if is_golden:
                    if is_node:
                        col = cream[5] if dy_s == 0 else cedar[3]
                    elif dy_s == 0:
                        col = cream[4] if is_worn_center else (straw[4] if x < 25 else cedar[5])
                    else:
                        col = straw[3] if x < 25 else cedar[3]
                else:
                    if is_node:
                        col = moss[5] if dy_s == 0 else foliage[2]
                    elif dy_s == 0:
                        col = moss[4] if is_worn_center else (foliage[5] if x < 25 else green[4])
                    else:
                        col = foliage[4] if x < 22 else (green[3] if x < 27 else midori[3])
                c.put(x, y, col)

        # Twin continuous braided hemp X-lashing rails binding deck edges (x=17..18 & x=29..30)
        for lx_lash in (17, 29):
            c.put(lx_lash, y0, straw[4] if lx_lash == 17 else straw[3])
            c.put(lx_lash + 1, y0 + 1, straw[3] if lx_lash == 17 else cedar[3])
            c.put(lx_lash, y0 + 1, cedar[4])
            c.put(lx_lash + 1, y0, wood[2])

    # 5. Left (`rx=0`, x=3..15) & Right (`rx=2`, x=32..44) Woven Safety Netting, Ropes & Posts
    def rail_top_x(y: int, is_left: bool) -> int:
        # Gentle inward catenary curve of upper handrail in 3/4 view across rx=0 and rx=2
        t = (y - 40.0) / 34.0
        curve = int(round((1.0 - min(1.0, t * t)) * 1.6))
        return (5 + curve) if is_left else (42 - curve)

    def deck_edge_x(y: int, is_left: bool) -> int:
        sag_in = 1 if 30 <= y <= 50 else 0
        return (14 + sag_in) if is_left else (33 - sag_in)

    # A. Open-Mesh Woven Split-Bamboo & Hemp Diamond Safety Netting (`편죽 안전망`)
    # Fills between outer handrail rope and inner deck edge while leaving crisp alpha=0 holes!
    for y in range(8, 70):
        for is_left in (True, False):
            rx_outer = rail_top_x(y, is_left)
            rx_inner = deck_edge_x(y, is_left)
            xa, xb = (rx_outer + 2, rx_inner - 1) if is_left else (rx_inner + 1, rx_outer - 2)
            for x in range(xa, xb + 1):
                # Crisp diagonal lattice mesh (period 4) -> open diamond holes stay transparent!
                d1 = (x + y) % 4 == 0
                d2 = (x - y) % 4 == 0
                if d1 and d2:
                    # Knotted hemp/bamboo intersection node
                    c.put_if_empty(x, y, straw[4] if is_left else straw[3])
                elif d1:
                    c.put_if_empty(x, y, foliage[4] if is_left else moss[3])
                elif d2:
                    c.put_if_empty(x, y, moss[3] if is_left else foliage[3])

    # B. Four Carved Stone Mooring Bollards at North & South Piers (`석주`, wrapped in hemp coils)
    bollards = [
        (7, 2, 12, True),
        (40, 2, 12, False),
        (7, 63, 74, True),
        (40, 63, 74, False),
    ]
    for bx_c, y_top_b, y_bot_b, is_left in bollards:
        for y in range(y_top_b, y_bot_b + 1):
            for ox in range(-2, 3):
                px = bx_c + ox
                if abs(ox) == 2 or y in (y_top_b, y_bot_b):
                    c.put(px, y, stone[0])
                elif y == y_top_b + 1:
                    c.put(px, y, stone[6] if ox <= 0 else stone[4])  # 3/4 bollard cap
                elif y_top_b + 4 <= y <= y_top_b + 7:
                    # Thick coiled hemp mooring cable wrapped around stone bollard
                    c.put(px, y, straw[4] if (ox + y) % 2 == 0 else cedar[3])
                else:
                    c.put(px, y, stone[4] if ox < 0 else stone[2])
        # Iron mooring ring on south bollards
        if y_top_b > 50:
            c.put(bx_c, y_bot_b - 2, steel[5])
            c.put(bx_c + 1, y_bot_b - 2, steel[2])

    # C. Continuous Thick Braided Hemp Handrail Ropes + Secondary Mid-Guard Cables (y=6..69)
    for y in range(6, 70):
        for is_left in (True, False):
            hx = rail_top_x(y, is_left)
            # Main thick braided top handrail rope (3px wide: contour, sunlit twist, shadow twist)
            twist = (y % 3 == 0)
            c.put(hx - 1, y, wood[0])
            c.put(hx, y, cream[4] if twist else straw[4])
            c.put(hx + 1, y, straw[3] if twist else cedar[3])
            c.put(hx + 2, y, wood[0])
            # Secondary mid-height tension cable 4px inward/below
            mx = hx + (4 if is_left else -3)
            if 10 <= y <= 66:
                c.put(mx, y, straw[3] if (y % 2 == 0) else cedar[2])

    # D. Four Pairs of Upright Green Bamboo Stanchion Posts (`청죽 난간 기둥`, drawn crisp in foreground!)
    post_bases_y = (23, 37, 51, 63)
    for p_idx, by in enumerate(post_bases_y):
        ty = by - 10
        for is_left in (True, False):
            bx = deck_edge_x(by, is_left) + (-1 if is_left else 0)
            tx = rail_top_x(ty + 2, is_left)
            # Draw angled-upright 4px-thick green bamboo culm from deck socket (bx, by) to top (tx, ty)
            for step in range(11):
                py = by - step
                px = int(round(bx + (tx - bx) * (step / 10.0)))
                is_node = step in (3, 7)
                c.put(px - 1, py, foliage[0])
                if is_node:
                    c.put(px, py, moss[5])
                    c.put(px + 1, py, moss[3])
                else:
                    c.put(px, py, foliage[5] if is_left else green[4])
                    c.put(px + 1, py, foliage[3] if is_left else green[2])
                c.put(px + 2, py, foliage[0])
            # Hemp lashing knot binding handrail cable to bamboo post + 3/4 hollow bamboo culm cap!
            c.hspan(tx - 1, tx + 2, ty + 2, straw[4])
            c.hspan(tx - 1, tx + 2, ty + 3, cedar[3])
            c.put(tx - 1, ty, foliage[0])
            c.put(tx, ty, cream[5])
            c.put(tx + 1, ty, cream[4])
            c.put(tx + 2, ty, foliage[0])
            c.hspan(tx, tx + 1, ty - 1, foliage[0])

            # Tied crimson wuxia mountain-sect wind ribbons on mid-span posts
            if (p_idx == 1 and is_left) or (p_idx == 2 and not is_left):
                dir_r = -1 if is_left else 1
                for ri in range(1, 5):
                    rx_rib = tx + dir_r * (ri + 1)
                    ry_rib = ty + 2 + (ri // 2)
                    c.put(rx_rib, ry_rib, red[4] if ri < 3 else red[3])
                    c.put(rx_rib, ry_rib + 1, maple[2])

    return c


# =============================================================================
# CLI Entrypoint — Build, Self-Audit (pv=0, av=0, pb=0), and Emit Summary
# =============================================================================


SPRITE_BUILDERS = [
    ("mu-w12-demon-blood-altar", (96, 80), build_demon_blood_altar),
    ("mu-w12-poison-valley-cauldron", (64, 64), build_poison_valley_cauldron),
    ("mu-w12-sword-graveyard", (80, 64), build_sword_graveyard),
    ("mu-w12-plum-blossom-poles", (64, 48), build_plum_blossom_poles),
    ("mu-w12-wooden-dummy-pair", (48, 32), build_wooden_dummy_pair),
    ("mu-w12-bamboo-bridge-v", (48, 80), build_bamboo_bridge_v),
]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate G30 murim-wuxia sect & training structure sprites."
    )
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)

    pal, allowed_rgb = load_palette(args.palette)
    args.out.mkdir(parents=True, exist_ok=True)

    for sprite_id, expected_dim, builder_fn in SPRITE_BUILDERS:
        canvas = builder_fn(pal)
        if (canvas.w, canvas.h) != expected_dim:
            raise RuntimeError(
                f"{sprite_id}: expected {expected_dim}, got {(canvas.w, canvas.h)}"
            )
        stats = verify_canvas(canvas, allowed_rgb, sprite_id)
        out_path = args.out / f"{sprite_id}.png"
        canvas.img.save(out_path, format="PNG")
        digest = hashlib.sha256(out_path.read_bytes()).hexdigest()
        fill_pct = 100.0 * stats["opaque"] / (canvas.w * canvas.h)
        print(
            f"[OK] {sprite_id}.png ({canvas.w}x{canvas.h}) "
            f"opaque={stats['opaque']} ({fill_pct:.1f}%) "
            f"pv={stats['pv']} av={stats['av']} sha256={digest}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
