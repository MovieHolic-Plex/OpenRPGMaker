#!/usr/bin/env python3
"""
Worker F69 — sengoku-edo Siege Yagura, Torii, Bridges & Sakura (6 Sprites)
Target palette: harness/object-gen-v2/palettes/sengoku-edo.json (pv=0, av=0, #000000=0, zero text)

Sprites authored (16px grid):
  1. se-f18-str-siege-yagura-watchtower.png (4x6 = 64x96 px, structure) — Sengoku Timber Battlefield Watch & Taiko Tower
  2. se-f18-str-vermilion-myojin-torii.png  (6x5 = 96x80 px, structure) — Grand Vermilion Lacquer Shrine Myojin Torii Gate
  3. se-f18-str-taiko-drum-bridge-h.png     (6x3 = 96x48 px, structure) — Arched Vermilion-and-Hinoki Edo Garden Drum Bridge
  4. se-f18-veh-daimyo-norimono-palanquin.png(5x3 = 80x48 px, vehicle)  — Black-and-Gold Lacquer Daimyo Norimono Palanquin
  5. se-f18-tree-weeping-shidarezakura.png  (5x6 = 80x96 px, prop)      — Majestic Edo Weeping Cherry Blossom Tree
  6. se-f18-prop-bamboo-tate-barricade.png  (4x2 = 64x32 px, prop)      — Sengoku Bundled Green-Bamboo & Tate Palisade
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
DEFAULT_PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
DEFAULT_OUT = REPO_ROOT / "tiledata/sengoku-edo/ogv2-f180/pieces"
DEFAULT_META = REPO_ROOT / "tiledata/sengoku-edo/ogv2-f180/meta_f69.json"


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
    """Deterministic integer spatial hash in 0..255 for hinoki, stone & lacquer grain."""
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
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, cols: Sequence[RGBA], vertical_bias: bool = False) -> None:
        """Draw multi-pixel shaded timber/brace strut along Bresenham spine."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        half = len(cols) // 2
        while True:
            for i, col in enumerate(cols):
                off = i - half
                if vertical_bias:
                    self.put(x + off, y, col)
                else:
                    self.put(x, y + off, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy


# =============================================================================
# 1. se-f18-str-siege-yagura-watchtower.png (4x6 = 64x96 px, structure)
#    Sengoku Timber Battlefield Watch & Taiko Tower (井楼櫓 — lashed hinoki
#    scaffolding, wooden shield-parapet deck, war taiko drum & Kamon sashimono).
# =============================================================================


def build_siege_yagura_watchtower(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 96)
    ink, kuro, stone, steel = pal["ink"], pal["kuro"], pal["stone"], pal["steel"]
    wood, dwood, cedar, fwood = pal["wood"], pal["darkwood"], pal["cedar"], pal["floorwood"]
    cha, yel, org = pal["cha"], pal["yellow"], pal["orange"]
    maple, navy, white, crm, mid = pal["maple"], pal["navy"], pal["white"], pal["cream"], pal["midori"]

    def draw_rope_lashing(cx: int, cy: int, w_half: int = 2, h_half: int = 2) -> None:
        for dy in range(-h_half, h_half + 1):
            for dx in range(-w_half, w_half + 1):
                if abs(dx) == w_half and abs(dy) == h_half:
                    col = cha[2]
                elif (dx + dy) % 2 == 0:
                    col = yel[4] if dy <= 0 else cha[6]
                else:
                    col = cha[4] if dy > 0 else yel[3]
                c.put(cx + dx, cy + dy, col)

    def post_x(x_top: float, x_bot: float, y: int, y0: int = 36, y1: int = 89) -> int:
        t = max(0.0, min(1.0, (y - y0) / float(max(1, y1 - y0))))
        return int(round(x_top + (x_bot - x_top) * t))

    # 1) Ground Contact Shadow & Dressed Fieldstone Sills (土台石, y=83..94)
    for y in range(88, 95):
        pad = min(2, (y - 88) // 2)
        for x in range(5 - pad, 59 + pad):
            if not (y == 94 and (x < 9 or x > 54)):
                c.put(x, y, ink[0] if y < 93 else kuro[1])

    for sx0, sx1, sy0, sy1, is_rear in ((13, 20, 83, 87, True), (43, 50, 83, 87, True), (5, 13, 87, 92, False), (50, 58, 87, 92, False)):
        for y in range(sy0, sy1 + 1):
            for x in range(sx0, sx1 + 1):
                if x in (sx0, sx1) or y == sy1:
                    col = stone[0]
                elif y <= sy0 + 1:
                    col = (stone[3] if y == sy0 else stone[2]) if is_rear else (stone[5] if y == sy0 else stone[4])
                else:
                    col = stone[1] if is_rear else (stone[3] if x < (sx0 + sx1) // 2 else stone[2])
                c.put(x, y, col)

    # 2) Recessed Rear Scaffolding Columns, Braces & Side 3/4 Ledgers (y=36..85)
    for y in range(36, 85):
        for bx in (post_x(17.0, 15.0, y, 36, 84), post_x(46.0, 48.0, y, 36, 84)):
            c.put(bx - 1, y, dwood[0])
            c.put(bx, y, wood[3] if y % 5 != 0 else wood[2])
            c.put(bx + 1, y, wood[2])
            c.put(bx + 2, y, dwood[1])

    for x0, y0, x1, y1 in ((17, 42, 47, 64), (46, 42, 16, 64), (16, 65, 48, 82), (47, 65, 15, 82)):
        c.thick_line(x0, y0, x1, y1, [dwood[1], wood[2], dwood[1]])

    for ry_bar in (49, 65, 80):
        lx, rx = post_x(17.0, 15.0, ry_bar, 36, 84), post_x(46.0, 48.0, ry_bar, 36, 84)
        c.hspan(lx - 1, rx + 2, ry_bar, dwood[1])
        c.hspan(lx - 1, rx + 2, ry_bar + 1, wood[3])
        c.hspan(lx - 1, rx + 2, ry_bar + 2, dwood[2])

    for front_y, rear_y in ((53, 49), (69, 65), (84, 80)):
        c.thick_line(post_x(11.0, 8.0, front_y) + 1, front_y, post_x(17.0, 15.0, rear_y, 36, 84), rear_y, [dwood[1], cha[4], wood[2]])
        c.thick_line(post_x(52.0, 55.0, front_y), front_y, post_x(46.0, 48.0, rear_y, 36, 84) + 1, rear_y, [dwood[1], cha[3], wood[1]])

    # 3) Central Steep Battlefield Hinoki Ladder (梯子, x=25..36, y=38..89)
    for y in range(38, 90):
        lx_r = 27 - (y - 38) // 18
        rx_r = lx_r + 8
        for ox, col_l, col_r in ((-1, dwood[1], cha[5]), (0, cha[6], cha[3]), (1, cha[4], dwood[1])):
            c.put(lx_r + ox, y, col_l)
            c.put(rx_r + ox, y, col_r)
        if (y - 40) % 5 == 0 and y < 88:
            c.hspan(lx_r + 1, rx_r - 1, y - 1, cha[7])
            c.hspan(lx_r + 1, rx_r - 1, y, cha[5])
            c.hspan(lx_r + 1, rx_r - 1, y + 1, dwood[2])

    # 4) Front Battered Hinoki Columns, X-Braces, Lashings & Hanging Kagaribi Brazier
    for x0, y0, x1, y1, hi in (
        (11, 39, 53, 53, cha[5]), (52, 39, 10, 53, cha[6]),
        (10, 55, 54, 69, cha[5]), (53, 55, 9, 69, cha[6]),
        (9, 71, 55, 84, cha[5]), (54, 71, 8, 84, cha[6]),
    ):
        c.thick_line(x0, y0, x1, y1, [dwood[1], hi, cha[4], dwood[2]])

    for y in range(36, 89):
        fl_x, fr_x = post_x(11.0, 8.0, y), post_x(52.0, 55.0, y)
        hn = hnoise(fl_x, y, 71)
        for cx_p, is_l in ((fl_x, True), (fr_x, False)):
            c.put(cx_p - 2, y, dwood[0])
            c.put(cx_p - 1, y, cha[6] if is_l else cha[5])
            c.put(cx_p, y, cha[7] if (hn < 85 and is_l) else cha[5])
            c.put(cx_p + 1, y, cha[4] if is_l else cha[3])
            c.put(cx_p + 2, y, dwood[1])

    for fy_bar in (38, 53, 69, 84):
        fl_x, fr_x = post_x(11.0, 8.0, fy_bar), post_x(52.0, 55.0, fy_bar)
        x_a, x_b = fl_x - 4, fr_x + 4
        for dy_b, col_b in ((-1, dwood[1]), (0, cha[6]), (1, cha[4]), (2, dwood[1])):
            c.hspan(x_a, x_b, fy_bar + dy_b, col_b)
        for tip_x, in_dx in ((x_a, 1), (x_b, -1)):
            c.vspan(tip_x, fy_bar - 1, fy_bar + 2, dwood[0])
            c.put(tip_x + in_dx, fy_bar, yel[4])
            c.put(tip_x + in_dx, fy_bar + 1, cha[5])
        draw_rope_lashing(fl_x, fy_bar, 2, 2)
        draw_rope_lashing(fr_x, fy_bar, 2, 2)

    for cy_x in (46, 62, 77):
        draw_rope_lashing(31, cy_x, 2, 1)

    c.hspan(2, 8, 54, cha[5])
    c.vspan(4, 55, 58, steel[2])
    for dy_b, bw in ((58, 3), (59, 3), (60, 2), (61, 2), (62, 1)):
        for dx_b in range(-bw, bw + 1):
            col = steel[1] if (abs(dx_b) == bw or dy_b == 62) else (steel[3] if (dx_b % 2 == 0 and dy_b >= 59) else (org[5] if dy_b <= 59 else org[3]))
            c.put(4 + dx_b, dy_b, col)
    c.put(4, 57, yel[5])
    c.put(3, 57, org[4])
    c.put(5, 58, yel[5])

    # 5) Upper 3/4 Watch Platform Deck & North/Side Tate Parapets (y=8..30)
    for y in range(14, 29):
        for x in range(9, 55):
            hn = hnoise(x, y, 109)
            col = fwood[2] if (y - 14) % 3 == 0 else (cha[3] if x % 9 == 0 else (cha[6] if hn < 95 else (fwood[4] if hn < 190 else cedar[4])))
            c.put(x, y, col)

    for y in range(8, 16):
        for x in range(9, 55):
            seg, lx_s = (x - 9) // 9, (x - 9) % 9
            if y == 8:
                col = dwood[1] if lx_s == 0 else cha[6]
            elif y in (10, 14):
                col = steel[2] if x % 4 != 0 else steel[4]
            elif lx_s == 0 or x in (9, 54):
                col = dwood[1]
            elif y in (11, 12) and lx_s == 4:
                col = kuro[0]
            else:
                col = cha[4] if seg % 2 == 0 else fwood[3]
            c.put(x, y, col)

    for y in range(11, 31):
        c.put(7, y, dwood[0])
        c.put(8, y, cha[6] if y < 14 else cha[5])
        c.put(9, y, cha[4])
        c.put(54, y, cha[4])
        c.put(55, y, cha[5] if y < 14 else cha[3])
        c.put(56, y, dwood[0])

    # 6) Giant War Taiko Drum (陣太鼓) & Bachi Drumsticks on Platform (x=15..41, y=11..27)
    c.thick_line(17, 22, 24, 27, [dwood[1], cha[6], dwood[2]])
    c.thick_line(33, 22, 26, 27, [dwood[1], cha[5], dwood[2]])
    for y in range(11, 25):
        ry_d = (y - 17.5) / 6.8
        x_right = 31 + int(round(math.sqrt(max(0.0, 1.0 - ry_d * ry_d)) * 3.0))
        for x in range(21, x_right + 1):
            if y in (11, 24) or x == x_right:
                col = maple[0]
            elif x >= x_right - 1:
                col = kuro[2]
            elif y in (13, 17, 21):
                col = maple[4] if y < 18 else maple[3]
            else:
                col = maple[3] if y < 17 else (maple[2] if y < 21 else maple[1])
            c.put(x, y, col)

    for y in range(11, 25):
        for x in range(15, 26):
            dx_t, dy_t = (x - 20.0) / 5.0, (y - 17.5) / 6.6
            r_t = math.sqrt(dx_t * dx_t + dy_t * dy_t)
            if r_t <= 1.04:
                if r_t >= 0.86:
                    c.put(x, y, yel[5] if (x + y) % 2 == 0 else kuro[1])
                elif 0.18 < r_t < 0.68 and math.sin(math.atan2(dy_t, dx_t) * 3.0 + r_t * 4.2) > 0.35:
                    c.put(x, y, kuro[1] if r_t < 0.52 else maple[3])
                else:
                    c.put(x, y, yel[5] if (dx_t + dy_t) < 0 else crm[5])

    c.line(35, 24, 40, 19, yel[5])
    c.line(36, 25, 41, 20, crm[5])
    c.vspan(37, 22, 26, dwood[1])

    # 7) Tall Indigo Sashimono Banner with Golden Takeda-Bishi Crest (zero text!)
    c.vspan(45, 2, 30, mid[6])
    c.vspan(46, 2, 30, mid[3])
    c.hspan(45, 58, 3, mid[6])
    c.put(45, 2, org[5])
    for y in range(4, 24):
        wave = 1 if (8 <= y <= 14) else (0 if y < 8 else -1)
        bx1 = 57 + (1 if wave > 0 else 0)
        if y in (5, 9, 13, 17, 21):
            c.put(46, y, white[6])
            c.put(47, y, white[5])
        for x in range(47, bx1 + 1):
            col = navy[0] if (x == bx1 or y in (4, 23)) else (navy[3] if x == 48 else (navy[2] if (x + wave) < 54 else navy[1]))
            c.put(x, y, col)

    for oy_c, ox_c in ((-3, 0), (3, 0), (0, -3), (0, 3)):
        mcx, mcy = 52 + ox_c, 13 + oy_c
        c.put(mcx, mcy, yel[5])
        for ddx, ddy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            c.put(mcx + ddx, mcy + ddy, org[4])

    # 8) Foreground 5-Shield Wooden Tate Battlement Parapet & Corbels (x=7..56, y=26..39)
    for y in range(26, 38):
        for x in range(7, 57):
            panel, lx_p = (x - 7) // 10, (x - 7) % 10
            if y == 26:
                col = dwood[1] if lx_p == 0 else cha[7]
            elif y == 27:
                col = cha[5]
            elif y == 37 or x in (7, 56) or lx_p == 0:
                col = dwood[0]
            elif y in (29, 35):
                col = yel[4] if lx_p in (2, 7) else (steel[3] if y == 29 else steel[1])
            elif lx_p == 5 and y in (31, 32, 33) and panel in (0, 1, 3, 4):
                col = kuro[0]
            else:
                col = cha[5] if (lx_p in (1, 2) and hnoise(x, y, 131) < 180) else (cha[4] if panel % 2 == 0 else fwood[3])
            c.put(x, y, col)

    for dy_m in range(-2, 3):
        for dx_m in range(-2, 3):
            if abs(dx_m) + abs(dy_m) <= 3:
                c.put(32 + dx_m, 32 + dy_m, yel[5] if (dx_m == 0 and dy_m == 0) else (org[4] if abs(dx_m) + abs(dy_m) == 1 else maple[4]))

    for jx in (11, 19, 27, 36, 44, 52):
        c.fill_rect(jx - 1, 38, jx + 1, 39, cha[6])
        c.put(jx + 1, 39, dwood[1])

    return c


# =============================================================================
# 2. se-f18-str-vermilion-myojin-torii.png (6x5 = 96x80 px, structure)
#    Grand Vermilion Lacquer Shrine Torii Gate (明神鳥居 — curved black kasagi,
#    shimenawa rope + white shide zigzags & radiant sun-mirror plaque, zero text).
# =============================================================================


def build_vermilion_myojin_torii(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(96, 80)
    ink = pal["ink"]
    kuro = pal["kuro"]
    kaw = pal["kawara"]
    ibu = pal["ibushi"]
    stone = pal["stone"]
    maple = pal["maple"]
    aka = pal["aka"]
    brick = pal["brick"]
    red = pal["red"]
    org = pal["orange"]
    yel = pal["yellow"]
    cha = pal["cha"]
    white = pal["white"]
    cool = pal["coolwhite"]
    moss = pal["moss"]
    navy = pal["navy"]

    def sori_lift(x: int) -> int:
        """Classic Myojin torii upward wing curve (反り増し: 0px center -> 6px upturned tips)."""
        dist = abs(x - 47.5)
        if dist <= 22.0:
            return 0
        u = (dist - 22.0) / 23.5
        return int(round(6.0 * (u ** 1.65)))

    # 1) Ground Shadows & Carved Granite Kamebara Pedestals + Low Shrine Lantern Bollards
    #    Keep central sacred archway x=30..65, y=45..79 100% transparent for clean player passage!
    for cx_p in (22, 73):
        # Soft elliptical contact shadow under pillar & flank lantern (stays outside x=31..64)
        sh_l = 4 if cx_p < 48 else 66
        sh_r = 29 if cx_p < 48 else 91
        for y in range(74, 79):
            pad = abs(y - 76)
            for x in range(sh_l + pad, sh_r - pad + 1):
                c.put(x, y, ink[0] if y < 78 else kuro[1])

        # Sculpted Tortoise-Belly Granite Base Drum (亀腹 / kamebara, cx_p-6 .. cx_p+6, y=71..76)
        for y in range(71, 77):
            hw = 5 if y in (71, 76) else 6
            for dx in range(-hw, hw + 1):
                px = cx_p + dx
                if abs(dx) == hw or y == 76:
                    col = stone[0]
                elif y == 71:
                    col = stone[5] if dx <= 1 else stone[4]
                elif y == 72:
                    col = stone[6] if dx < -1 else (stone[4] if dx <= 2 else stone[3])
                else:
                    col = moss[3] if (y == 75 and dx in (-3, 2)) else (stone[3] if dx < 0 else stone[2])
                c.put(px, y, col)

    # Flanking Low Granite Shrine Boundary Lanterns (石灯籠) in outer tiles rx=0 and rx=5 (x=6..14, x=81..89)
    for lx_c in (10, 85):
        # Pedestal base (y=71..75)
        c.fill_rect(lx_c - 4, 73, lx_c + 4, 75, stone[2])
        c.hspan(lx_c - 4, lx_c + 4, 73, stone[4])
        c.hspan(lx_c - 4, lx_c + 4, 75, stone[0])
        # Shaft (y=65..72)
        for y in range(65, 73):
            c.put(lx_c - 2, y, stone[1])
            c.put(lx_c - 1, y, stone[4])
            c.put(lx_c, y, stone[3])
            c.put(lx_c + 1, y, stone[2])
            c.put(lx_c + 2, y, stone[0])
        # Middle platform + warm glowing paper firebox (火袋, y=59..64)
        c.hspan(lx_c - 3, lx_c + 3, 64, stone[4])
        for y in range(60, 64):
            c.put(lx_c - 2, y, stone[1])
            c.put(lx_c - 1, y, yel[5] if y in (61, 62) else org[4])
            c.put(lx_c, y, org[5] if y == 61 else yel[4])
            c.put(lx_c + 1, y, org[3])
            c.put(lx_c + 2, y, stone[1])
        # Curved stone kasa roof + hoju jewel finial (y=54..59)
        c.hspan(lx_c - 4, lx_c + 4, 59, stone[1])
        c.hspan(lx_c - 4, lx_c + 4, 58, stone[4])
        c.hspan(lx_c - 3, lx_c + 3, 57, moss[4] if lx_c == 10 else stone[5])
        c.hspan(lx_c - 2, lx_c + 2, 56, stone[3])
        c.put(lx_c, 54, stone[5])
        c.put(lx_c, 55, stone[2])

    # 2) Twin Cylindrical Vermilion Pillars (柱 / hashira) with Korobi Inward Batter & Black Nemaki Sleeves
    for is_left, base_cx, top_cx in ((True, 22.0, 23.5), (False, 73.0, 71.5)):
        for y in range(16, 72):
            t = (y - 16) / 55.0
            cx_f = top_cx + (base_cx - top_cx) * t
            cx_i = int(round(cx_f))
            in_nemaki = y >= 61
            for dx in range(-4, 5):
                px = cx_i + dx
                if in_nemaki:
                    # Glossy black urushi nemaki protective base collar + gilt bronze band
                    if y == 61:
                        col = org[4] if abs(dx) < 4 else cha[2]
                    elif y == 62:
                        col = yel[5] if dx in (-2, -1) else (org[3] if abs(dx) < 4 else kuro[0])
                    elif abs(dx) == 4:
                        col = kuro[0]
                    elif dx == -2:
                        col = kuro[5]  # crisp vertical urushi specular highlight
                    elif dx in (-3, -1):
                        col = kuro[3]
                    elif dx <= 1:
                        col = kuro[2]
                    else:
                        col = kuro[1]
                else:
                    # Cylindrical shu-nuri vermilion lacquer shading
                    if abs(dx) == 4:
                        col = maple[0]
                    elif y in (19, 20, 33, 34):
                        # Cast shadow rings directly beneath shimaki and nuki crossbeams
                        col = maple[1] if dx in (-2, -1) else maple[0]
                    elif dx == -2:
                        col = aka[6] if y % 9 != 0 else aka[5]  # bright vermilion cylindrical sheen
                    elif dx in (-3, -1):
                        col = aka[5] if dx == -1 else maple[4]
                    elif dx in (0, 1):
                        col = maple[4] if dx == 0 else brick[3]
                    elif dx == 2:
                        col = maple[2]
                    else:
                        col = maple[1]
                c.put(px, y, col)

    # 3) Lower Vermilion Nuki Tie-Beam (貫, x=9..86, y=26..32) + Black Kusabi Wedges (楔)
    for x in range(9, 87):
        for y in range(26, 33):
            if x in (9, 86):
                col = kuro[1] if y > 26 else org[4]
            elif x in (10, 85):
                col = org[4] if y < 30 else cha[3]  # gilt bronze end-cap trim
            elif y == 26:
                col = maple[1]
            elif y == 27:
                # 3/4 visible sunlit top plane of nuki beam
                col = aka[6] if x < 64 else aka[5]
            elif y == 28:
                col = aka[5]
            elif y in (29, 30):
                col = maple[4] if y == 29 else maple[3]
            elif y == 31:
                col = maple[2]
            else:
                col = maple[0]
            c.put(x, y, col)

    # Stepped black wooden Kusabi wedges locking pillars to Nuki beam
    for wx in (17, 28, 67, 78):
        c.fill_rect(wx - 1, 24, wx + 1, 26, kuro[2])
        c.put(wx - 1, 24, kuro[4])
        c.put(wx + 1, 25, kuro[0])
        c.hspan(wx - 1, wx + 1, 33, kuro[1])

    # 4) Curved Vermilion Shimaki Sub-Lintel (島木, x=6..89) + Curved Black Kasagi Top Lintel (笠木, x=2..93)
    # First draw Shimaki (vermilion lower lintel curving upward at tips)
    for x in range(6, 90):
        lift = sori_lift(x)
        ys_top = 14 - lift
        ys_bot = 18 - lift
        # Slanted beveled ends matching Myojin profile
        if (x == 6 and True) or (x == 89):
            c.vspan(x, ys_top, ys_top + 2, maple[1])
            continue
        for y in range(ys_top, ys_bot + 1):
            dy = y - ys_top
            if dy == 0:
                col = aka[5]
            elif dy in (1, 2):
                col = maple[4] if dy == 1 else maple[3]
            elif dy == 3:
                col = maple[2]
            else:
                col = maple[0]
            c.put(x, y, col)

    # Grand Black-and-Copper Curved Kasagi Roof Lintel (x=2..93) with rich 3/4 top plane!
    for x in range(2, 94):
        lift = sori_lift(x)
        yk_top = 9 - lift
        yk_bot = 14 - lift
        # Sharp upturned flying-wing bevel at extreme left/right tips
        dist_edge = min(x - 2, 93 - x)
        if dist_edge < 3:
            yk_bot -= (3 - dist_edge) // 2
        for y in range(yk_top, yk_bot + 1):
            dy = y - yk_top
            if dist_edge == 0:
                col = org[5] if dy <= 1 else cha[3]  # gleaming gilt-bronze wing tip cap
            elif dist_edge == 1:
                col = yel[5] if dy == 1 else org[4]
            elif dy == 0:
                col = kuro[1]
            elif dy == 1:
                # Sunlit 3/4 top copper/ibushi roof plane of kasagi
                col = ibu[6] if (x % 7 != 0 and x < 70) else ibu[5]
            elif dy == 2:
                col = kaw[4] if x % 7 != 0 else kuro[2]  # subtle copper sheet seam every 7px
            elif dy == 3:
                col = kuro[3]  # crisp ridge lip between top plane and front fascia
            elif dy == 4:
                col = kuro[1]
            else:
                col = kuro[0]
            c.put(x, y, col)

    # 5) Central Gakuzuka Strut & Radiant Sacred Sun-Mirror Plaque (神鏡扁額, x=41..54, y=15..30 — ZERO TEXT!)
    for y in range(15, 31):
        for x in range(41, 55):
            if x in (41, 54) or y in (15, 30):
                col = kuro[0]
            elif x in (42, 53) or y in (16, 29):
                # Ornate gilded lacquer border frame with corner studs
                is_corner = x in (42, 53) and y in (16, 29)
                col = yel[5] if is_corner else (org[4] if (x + y) < 69 else cha[5])
            else:
                # Deep indigo-lacquer field + embossed golden 8-ray Sacred Mirror (八咫鏡)
                dx_m = x - 47.5
                dy_m = y - 22.5
                rm = math.sqrt(dx_m * dx_m + dy_m * dy_m)
                if rm <= 3.3:
                    if rm <= 1.6:
                        col = white[6] if (dx_m < 0 and dy_m < 0) else yel[5]
                    elif rm <= 2.5:
                        col = org[5] if (dx_m + dy_m) < 0 else org[4]
                    else:
                        col = cha[5]
                elif rm <= 4.6 and (abs(dx_m) < 0.8 or abs(dy_m) < 0.8 or abs(abs(dx_m) - abs(dy_m)) < 0.8):
                    col = org[4]
                else:
                    col = navy[1] if y < 23 else navy[0]
            c.put(x, y, col)

    # 6) Heavy Braided Shimenawa Sacred Straw Rope & Four White Shide Zigzags (注連縄・紙垂, y=33..44)
    #    Strictly stays at y <= 44 so central passable doorway y=48..79 is 100% unobstructed!
    for x in range(25, 71):
        u_s = (x - 47.5) / 22.5
        sag = int(round(2.2 * (1.0 - u_s * u_s)))
        thick = 3 if abs(u_s) < 0.45 else (2 if abs(u_s) < 0.82 else 1)
        cy_s = 34 + sag
        for dy in range(-thick // 2, thick // 2 + 2):
            py = cy_s + dy
            twist = (x + dy * 2) % 4
            if dy == -thick // 2:
                col = cha[2]
            elif dy == thick // 2 + 1:
                col = cha[2]
            elif twist == 0:
                col = cha[4]  # diagonal braided rope groove
            elif dy <= 0:
                col = yel[5] if twist == 2 else cha[7]
            else:
                col = cha[6] if twist == 1 else yel[3]
            c.put(x, py, col)

    # Central sacred straw tassel & crimson cord knot (x=46..49, y=35..42)
    c.hspan(46, 49, 36, red[3])
    for ty in range(37, 43):
        c.put(46, ty, cha[6])
        c.put(47, ty, yel[4] if ty < 41 else cha[5])
        c.put(48, ty, cha[5])
        c.put(49, ty, cha[3])

    # Four crisp lightning-fold white paper Shide streamers (紙垂) at x=31, 40, 55, 64 (y=36..44)
    shide_offsets = [
        (0, 0), (1, 0),
        (-1, 1), (0, 1),
        (0, 2), (1, 2), (2, 2),
        (-2, 3), (-1, 3), (0, 3),
        (-1, 4), (0, 4), (1, 4),
        (-2, 5), (-1, 5),
        (-1, 6), (0, 6),
        (-2, 7),
    ]
    for sx_c in (32, 41, 55, 64):
        for ox, oy in shide_offsets:
            px, py = sx_c + ox, 36 + oy
            col = white[6] if oy % 2 == 0 else (cool[4] if ox > 0 else white[5])
            c.put(px, py, col)
            c.put_if_empty(px + 1, py, cool[2])

    return c


# =============================================================================
# 3. se-f18-str-taiko-drum-bridge-h.png (6x3 = 96x48 px, structure)
#    Arched Vermilion-and-Hinoki Edo Garden Drum Bridge (太鼓橋, horizontal —
#    gilt giboshi handrails at ry=0, 2, 100% opaque passable plank deck ry=1).
# =============================================================================


def build_taiko_drum_bridge_h(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(96, 48)
    kuro = pal["kuro"]
    stone = pal["stone"]
    moss = pal["moss"]
    maple = pal["maple"]
    aka = pal["aka"]
    brick = pal["brick"]
    cha = pal["cha"]
    yel = pal["yellow"]
    org = pal["orange"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    teal = pal["teal"]

    def drum_camber(x: int) -> int:
        """Smooth Edo Taiko-bashi arch rise (0px at center crown, +5px toward ends)."""
        u = abs(x - 47.5) / 47.5
        return int(round(5.0 * (u ** 1.45)))

    def draw_giboshi_post(cx: int, y_top: int, y_bot: int, is_crown: bool) -> None:
        """Vermilion bridge post topped with an onion-shaped gilt-bronze Giboshi finial (擬宝珠)."""
        # Gilt-bronze onion bulb tip & jewel point
        c.put(cx, y_top - 3, yel[5])
        for dx in range(-1, 2):
            c.put(cx + dx, y_top - 2, yel[5] if dx <= 0 else org[4])
        bulb_w = 2
        for dx in range(-bulb_w, bulb_w + 1):
            if abs(dx) == 2:
                col = cha[3]
            elif dx == -1:
                col = yel[5]
            elif dx == 0:
                col = org[5] if is_crown else org[4]
            else:
                col = org[3]
            c.put(cx + dx, y_top - 1, col)
        # Flared hexagonal bronze collar ring (胴輪)
        for dx in range(-2, 3):
            c.put(cx + dx, y_top, cha[2] if abs(dx) == 2 else (yel[4] if dx <= 0 else cha[5]))
        # Vermilion square post shaft (親柱)
        for y in range(y_top + 1, y_bot + 1):
            c.put(cx - 2, y, maple[0])
            c.put(cx - 1, y, aka[6] if y < y_bot - 1 else aka[5])
            c.put(cx, y, maple[4])
            c.put(cx + 1, y, maple[2])
            c.put(cx + 2, y, maple[0])

    def draw_koran_railing(y_crown: int, is_south: bool) -> None:
        """Arched vermilion lacquer Koran balustrade (架木・平桁・地覆) with bronze fittings."""
        for x in range(0, 96):
            cam = drum_camber(x)
            yt = y_crown + cam
            # Cylindrical curved top handrail (架木 / hoko-gi, 3px tall with 3/4 top highlight)
            if x in (0, 95):
                # Upturned black-and-gold end-cap ferrule
                c.vspan(x, yt - 1, yt + 2, org[4])
                c.put(x, yt - 1, yel[5])
            else:
                c.put(x, yt, maple[1])
                c.put(x, yt + 1, aka[6] if x % 9 != 0 else org[4])
                c.put(x, yt + 2, maple[4])
                c.put(x, yt + 3, maple[1])

            # Openwork rail bay with middle Hirageta rail & vertical balusters (yt+4 .. yt+8)
            bay = x % 9
            for dy in range(4, 9):
                py = yt + dy
                if dy == 6:
                    # Middle horizontal vermilion rail (平桁)
                    c.put(x, py, aka[5] if bay != 0 else org[4])
                elif bay in (0, 4):
                    # Vertical vermilion baluster strut (斗束)
                    c.put(x, py, maple[4] if bay == 4 else maple[2])
                elif is_south:
                    # Solid dark timber shadow backing behind south railing so arch silhouette stays crisp
                    c.put(x, py, dwood[1] if dy < 6 else wood[1])
                else:
                    # North railing stays open above y=16 so sky/water peeks through ry=0!
                    if py >= 16:
                        c.put(x, py, fwood[2])

            # Bottom vermilion sill beam (地覆 / jifuku, yt+9 .. yt+10)
            c.put(x, yt + 9, aka[5])
            c.put(x, yt + 10, maple[1] if is_south else fwood[2])

        # Six pairs of gilt-bronze Giboshi newel posts along span
        for px_g in (4, 21, 39, 56, 74, 91):
            cam = drum_camber(px_g)
            yt = y_crown + cam
            draw_giboshi_post(px_g, yt, yt + 10, is_crown=px_g in (39, 56))

    # 1) Passable Arched Hinoki Plank Deck (ry=1: y=16..31, 100% opaque & low-contrast!)
    #    Every pixel in x=0..95, y=16..31 MUST have alpha=255 so bake_floor180_all.py
    #    places ry=1 on "lower" with PASS!
    cleat_left = {7, 13, 19, 25, 31, 37}
    cleat_right = {58, 64, 70, 76, 82, 88}
    for y in range(16, 32):
        for x in range(0, 96):
            hn = hnoise(x // 2, y // 2, 311)
            if y in (16, 31):
                # Low-contrast vermilion-cedar curb edge along deck borders
                col = brick[3] if x % 8 != 0 else cedar[3]
            elif y in (17, 30):
                col = fwood[2]
            elif x in cleat_left:
                # Sunlit west-ascending hinoki anti-slip foot cleat (桟)
                col = cedar[4]
            elif (x - 1) in cleat_left:
                col = fwood[2]
            elif x in cleat_right:
                col = fwood[2]
            elif (x + 1) in cleat_right:
                col = cedar[4]
            else:
                # Warm low-contrast longitudinal hinoki planks (ΔL kept gentle for crisp actors)
                plank_seam = y in (20, 24, 27)
                butt_joint = ((x + (5 if y >= 24 else 0)) % 16 == 0) and (37 < x < 58)
                if plank_seam or butt_joint:
                    col = fwood[2]
                else:
                    col = fwood[3] if hn < 120 else (cedar[3] if hn < 205 else fwood[4])
            c.put(x, y, col)

    # 2) North Koran Handrail with Gilt Giboshi Bulbs (ry=0: y=1..16, leaving sky at y=0..3!)
    draw_koran_railing(y_crown=4, is_south=False)
    for x in range(96):
        if c.get(x, 16)[3] == 0:
            c.put(x, 16, brick[3])

    # 3) South Semicircular Taiko Drum Arch Ribbing & Edo Ishigaki Stone Abutments (ry=2: y=32..47)
    arch_cx = 47.5
    arch_cy = 48.5
    rx_open = 26.5
    ry_open = 11.2
    rx_rib = 31.5
    ry_rib = 14.4

    for y in range(32, 48):
        for x in range(0, 96):
            # Keep 2px bottom outer corner cutouts at x in (0,1,94,95), y>=46 so end cells of ry=2 stay upper!
            if (x in (0, 95) and y >= 45) or (x in (1, 94) and y == 47):
                continue

            dx_o = (x - arch_cx) / rx_open
            dy_o = (y - arch_cy) / ry_open
            d_open = math.sqrt(dx_o * dx_o + dy_o * dy_o)

            dx_r = (x - arch_cx) / rx_rib
            dy_r = (y - arch_cy) / ry_rib
            d_rib = math.sqrt(dx_r * dx_r + dy_r * dy_r)

            if d_open < 0.96 and y >= 38:
                # Transparent arched waterway beneath drum bridge + 3/4 inner timber vault soffit on left!
                dx_in = (x - (arch_cx + 3.0)) / (rx_open - 1.5)
                dy_in = (y - (arch_cy + 1.0)) / (ry_open - 0.9)
                if math.sqrt(dx_in * dx_in + dy_in * dy_in) >= 0.96 and x < 54:
                    c.put(x, y, dwood[1] if (x + y) % 3 != 0 else wood[2])
                continue

            if d_rib <= 1.03 and d_open >= 0.96:
                # Curved heavy vermilion & bronze-studded Taiko arch rib (太鼓虹梁)
                ang = math.atan2(y - arch_cy, (x - arch_cx) * 0.5)
                bolt = int(abs(ang * 10.0)) % 3 == 0
                if d_open < 1.05:
                    col = maple[0]
                elif d_rib > 0.95:
                    col = dwood[1]
                elif bolt and 1.08 < d_open < 1.22:
                    col = org[4]  # bronze bolt boss along arch ring
                else:
                    col = aka[5] if x < 48 else maple[3]
                c.put(x, y, col)
            elif x < 20 or x > 75:
                # Polygonal Edo Ishigaki granite bridge abutments with pond moss at waterline
                hn = hnoise(x, y, 353)
                if y == 47:
                    col = teal[2] if x % 4 == 0 else stone[0]
                elif x in (0, 95, 19, 76):
                    col = stone[0]
                else:
                    course = (y - 34) // 4
                    joint = ((y - 34) % 4 == 0) or ((x + course * 4) % 7 == 0)
                    if joint:
                        col = stone[1]
                    elif y >= 44 and hn < 95:
                        col = moss[3]
                    else:
                        col = stone[4] if (x < 20 and hn < 150) else (stone[3] if hn < 190 else stone[2])
                c.put(x, y, col)
            else:
                # Recessed hinoki timber spandrel framing between arch rib and south deck sill
                if x % 8 == 0:
                    col = cha[5]  # vertical timber spandrel post
                elif (x - 1) % 8 == 0:
                    col = dwood[1]
                else:
                    col = wood[2] if y < 37 else dwood[2]
                c.put(x, y, col)

    # Overlay foreground South Koran Handrail & Giboshi posts (arches across y=26..41)
    draw_koran_railing(y_crown=26, is_south=True)

    # Guarantee 100% opacity across every pixel of passable deck row ry=1 (y=16..31)
    for y in range(16, 32):
        for x in range(96):
            if c.get(x, y)[3] == 0:
                c.put(x, y, fwood[3])

    return c


# =============================================================================
# 4. se-f18-veh-daimyo-norimono-palanquin.png (5x3 = 80x48 px, vehicle)
#    Black-and-Gold Lacquer Daimyo Palanquin (大名乗物 — long carrying pole,
#    urushi-black cabin, sliding bamboo-blind door & golden Kamon crests).
# =============================================================================


def build_daimyo_norimono_palanquin(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(80, 48)
    ink = pal["ink"]
    kuro = pal["kuro"]
    cha = pal["cha"]
    yel = pal["yellow"]
    org = pal["orange"]
    maple = pal["maple"]
    aka = pal["aka"]
    red = pal["red"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    fwood = pal["floorwood"]
    navy = pal["navy"]
    white = pal["white"]

    def draw_gold_kamon(cx: int, cy: int, radius: int = 3) -> None:
        """Crisp circular gold-leaf Tokugawa/Kuyo-style geometric Kamon medallion (zero text!)."""
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                d2 = dx * dx + dy * dy
                if d2 <= radius * radius + 1:
                    px, py = cx + dx, cy + dy
                    if d2 >= (radius - 1) * (radius - 1) + 1:
                        # Outer gold ring (丸輪)
                        c.put(px, py, yel[5] if (dx + dy) <= 0 else org[4])
                    elif (dx == 0 and dy == 0) or (abs(dx) == 1 and abs(dy) == 1):
                        # 3-leaf / 5-dot radial gold crest petals inside dark urushi ring
                        c.put(px, py, yel[5] if dy <= 0 else org[5])
                    else:
                        c.put(px, py, kuro[0])

    # 1) Ground Contact Shadow & Wooden Resting Trestles (駕籠台 / uma, y=38..45)
    for y in range(41, 46):
        pad = abs(y - 43) * 2
        for x in range(16 + pad, 65 - pad):
            c.put(x, y, ink[0] if y < 45 else kuro[1])
    # Faint cast shadow hints directly beneath long carrying pole ends
    for sx0, sx1 in ((4, 15), (65, 75)):
        c.hspan(sx0, sx1, 43, kuro[1])

    # Two sturdy carpenter-jointed hinoki resting trestle horses under chassis ends
    for tx in (23, 53):
        c.hspan(tx - 3, tx + 3, 39, cha[6])
        c.line(tx - 2, 39, tx - 3, 44, cha[5])
        c.line(tx - 1, 39, tx - 2, 44, dwood[1])
        c.line(tx + 2, 39, tx + 3, 44, cha[4])
        c.line(tx + 1, 39, tx + 2, 44, dwood[1])
        c.hspan(tx - 3, tx + 3, 42, cha[3])

    # 2) 3/4 Urushi-Black Lacquer Palanquin Cabin & Angled Right Side-Wall (x=20..59, y=12..39)
    # Gently arched 3/4 visible urushi roof top plane (y=12..20, x=20..58)
    for y in range(12, 21):
        arch_inset = (15 - y) if y < 15 else 0
        x_l = 20 + arch_inset
        x_r = 58 - (arch_inset // 2)
        for x in range(x_l, x_r + 1):
            if y == 12 or x in (x_l, x_r):
                col = kuro[0]
            elif y in (13, 19) and x % 5 == 0:
                # Delicate gold karakusa maki-e trim dots along roof perimeter
                col = org[4]
            elif y == 20:
                # Gilded bronze eave drip molding separating roof top from front wall
                col = yel[5] if x < 42 else org[4]
            else:
                # Glossy roiro-nuri black lacquer roof with diagonal specular sky reflection!
                refl = (x - y * 2)
                if 6 <= refl <= 10:
                    col = kuro[5]
                elif 3 <= refl <= 13:
                    col = kuro[4]
                elif x > 52:
                    col = kuro[2]  # receding 3/4 right slope
                else:
                    col = kuro[3] if y < 16 else kuro[2]
            c.put(x, y, col)

    # Cabin Front Facade (x=21..52, y=21..38) + 3/4 Right End-Wall (x=53..58, y=18..37)
    for y in range(21, 39):
        # Slight elegant flared samurai norimono waist taper toward base
        taper = (y - 30) // 5 if y > 30 else 0
        xl = 21 + taper
        xr_front = 52
        xr_side = 58 - taper
        for x in range(xl, xr_side + 1):
            if x > xr_front:
                # 3/4 Right Side-Wall (shows unmistakable 3D box depth + small barred side window)
                sy_off = (x - xr_front) // 2
                if y < 21 - sy_off or y > 38 - sy_off:
                    continue
                if x == xr_side or y == 38 - sy_off:
                    col = kuro[0]
                elif 54 <= x <= 56 and 23 <= y <= 28:
                    # Side lattice peep-window with gold bars
                    col = cha[5] if y % 2 == 0 else kuro[1]
                elif y in (21, 36 - sy_off):
                    col = cha[5]
                else:
                    col = kuro[1] if x > 55 else kuro[2]
                c.put(x, y, col)
                continue

            # Front Cabin Facade (xl .. xr_front)
            if x in (xl, xr_front) or y == 38:
                col = kuro[0]
            elif y == 37:
                # Heavy gold-inlaid lower chassis base rail (腰板金具)
                col = org[4] if x % 4 != 0 else yel[5]
            elif y == 36:
                col = kuro[1]
            elif x in (xl + 1, xr_front - 1) and y in (21, 22, 34, 35):
                # Engraved gilt-bronze corner kanagu L-brackets
                col = yel[5] if x == xl + 1 else org[4]
            elif x == 29 or x == 44:
                # Sliding hikido door vertical frame stiles in vermilion-gold lacquer
                col = maple[4] if x == 29 else maple[3]
            elif 30 <= x <= 43 and 22 <= y <= 34:
                # Central Sliding Door: Woven Sudare Bamboo Blind (御簾, y=22..29) + Maki-e Dado (y=30..34)
                if y <= 29:
                    if x in (31, 42):
                        # Crimson brocade vertical blind ribbons (縁布)
                        col = red[4] if y % 2 == 0 else maple[3]
                    elif y % 2 == 0:
                        # Fine golden-bamboo horizontal slats
                        col = yel[4] if x < 38 else yel[3]
                    else:
                        # Warm shadowed silk interior glimpsed between bamboo slats
                        col = dwood[1] if x != 36 else aka[2]
                elif y == 30:
                    col = org[4]  # gilt window sill rail
                else:
                    # Gold maki-e diamond lattice dado panel below blind
                    col = org[4] if (x + y) % 4 == 0 else kuro[1]
            else:
                # Flanking glossy black urushi cheek panels (x=22..28 & x=45..51)
                if y == 31:
                    col = cha[5]  # horizontal gold waist molding
                elif (x - y) in (-1, 0):
                    col = kuro[3]  # subtle diagonal lacquer sheen
                else:
                    col = kuro[1] if x < 45 else kuro[2]
            c.put(x, y, col)

    # Scarlet silk tassel cord (総) hanging from center of bamboo blind (x=36..37, y=25..29)
    c.put(36, 25, yel[5])
    c.vspan(36, 26, 28, red[4])
    c.put(37, 27, red[3])

    # Twin Golden Daimyo Kamon Crests on left & right urushi panels!
    draw_gold_kamon(25, 26, radius=2)
    draw_gold_kamon(48, 26, radius=2)

    # Small Lacquered Attendant Tea/Document Chest (挟箱) strapped at rear right (x=59..65, y=30..38)
    for y in range(30, 39):
        for x in range(59, 66):
            if x in (59, 65) or y in (30, 38):
                c.put(x, y, kuro[0])
            elif y == 31:
                c.put(x, y, kuro[3])
            elif y == 34 or x == 62:
                c.put(x, y, org[4])  # gilt carrying cord & lock plate
            else:
                c.put(x, y, kuro[1])

    # 3) Long Overhead Laminated Carrying Pole (担ぎ棒 / nagae, x=2..77, y=7..12) + Gilt Hangers
    # Twin ornate gilt-bronze roof stirrup brackets (吊り金具) clamping pole to roof at x=26..29, x=49..52
    for hx in (27, 50):
        for y in range(6, 15):
            c.put(hx - 1, y, cha[3])
            c.put(hx, y, yel[5] if y < 11 else org[4])
            c.put(hx + 1, y, org[4] if y < 11 else cha[5])
            c.put(hx + 2, y, kuro[0])

    # Massive 76px horizontal carrying beam with 3/4 top bevel & engraved gold end-caps
    for x in range(2, 78):
        # Slight upward camber at center for authentic heavy laminated hinoki pole
        cam_p = 0 if 20 <= x <= 59 else (1 if 10 <= x <= 69 else 2)
        py0 = 7 + cam_p
        in_ferrule = (x <= 9) or (x >= 70)
        in_pad = (12 <= x <= 18) or (61 <= x <= 67)
        for dy in range(5):
            py = py0 + dy
            if x in (2, 77) or dy in (0, 4):
                col = cha[2] if in_ferrule else kuro[0]
            elif in_ferrule:
                # Engraved gilt-bronze pole-end kanagu sleeve with rivet highlight
                if dy == 1:
                    col = yel[5] if x % 2 == 0 else org[5]
                elif dy == 2:
                    col = org[4]
                else:
                    col = cha[5]
            elif in_pad:
                # Indigo braided cloth shoulder-cushion wrap for palanquin bearers
                col = navy[4] if dy == 1 else (navy[3] if (x + dy) % 2 == 0 else navy[2])
            else:
                # Glossy black-lacquered hinoki beam with crisp top edge highlight
                col = kuro[4] if dy == 1 else (kuro[2] if dy == 2 else kuro[1])
            c.put(x, py, col)

    # Re-stamp crisp hanger cap rivets on top of pole at x=27..28, 50..51
    for hx in (27, 50):
        c.hspan(hx - 1, hx + 1, 6, yel[5])
        c.hspan(hx - 1, hx + 1, 7, org[5])

    return c


# =============================================================================
# 5. se-f18-tree-weeping-shidarezakura.png (5x6 = 80x96 px, prop)
#    Majestic Edo Weeping Cherry Blossom Tree (枝垂れ桜 — multi-domed sakura
#    crown, cascading blossom curtains, crutch prop, mossy rock & fallen petals).
# =============================================================================


def build_weeping_shidarezakura(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(80, 96)
    ink = pal["ink"]
    kuro = pal["kuro"]
    stone = pal["stone"]
    moss = pal["moss"]
    lawn = pal["lawn"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cha = pal["cha"]
    yel = pal["yellow"]
    pink = pal["pink"]
    red = pal["red"]
    maple = pal["maple"]
    white = pal["white"]
    crm = pal["cream"]

    # 1) Ground Contact Shadow, Mossy Garden Boulder & Fallen Sakura Petal Carpet (y=77..94)
    for y in range(82, 94):
        rx_s = 31 - abs(y - 88) * 2
        for x in range(40 - rx_s, 41 + rx_s):
            if 0 <= x < 80:
                c.put(x, y, ink[0] if (abs(x - 40) < rx_s - 3 and y < 92) else kuro[1])

    # Edo Garden Mossy Granite Rock (庭石, x=12..32, y=75..90)
    for y in range(75, 91):
        dy = y - 83
        xl = 13 + max(0, -dy // 2) + (2 if dy > 5 else 0)
        xr = 31 - max(0, -dy // 2) - (1 if dy > 5 else 0)
        for x in range(xl, xr + 1):
            hn = hnoise(x, y, 503)
            if x in (xl, xr) or y == 90:
                col = stone[0]
            elif y <= 78 or (y <= 81 and hn < 150 and x < 26):
                # Lush velvet garden moss cap on top-left face of boulder
                col = moss[5] if (y <= 77 and x < 23) else (moss[4] if hn < 120 else moss[3])
            elif x < 21 and y < 86:
                col = stone[4] if hn < 140 else stone[3]
            elif (x + y) % 7 == 0:
                col = stone[1]  # natural granite facet fissure
            else:
                col = stone[2] if y < 87 else stone[1]
            c.put(x, y, col)

    # 2) Gnarled Ancient Cherry Bark Trunk, Flared Roots & Gardener's Wooden Crutch (添え木, y=42..89)
    # Sweeping ancient sakura trunk rising from x=38 (base) -> curving left to x=35 -> forking into crown
    for y in range(44, 89):
        sway = int(round(2.5 * math.sin((y - 44) / 13.0)))
        tcx = 38 - sway + (1 if y > 80 else 0)
        half_w = 4 if y < 60 else (5 if y < 78 else 6 + (y - 78) // 2)
        for dx in range(-half_w, half_w + 1):
            px = tcx + dx
            # Carve organic root clefts at bottom (y >= 84)
            if y >= 85 and dx in (-2, 2):
                continue
            hn = hnoise(px, y, 521)
            if abs(dx) == half_w or (y == 88 and abs(dx) > 1):
                col = dwood[0]
            elif y % 5 == 0 and -half_w + 1 < dx < 2:
                # Characteristic horizontal cherry-bark lenticel band (桜皮)
                col = wood[5] if dx < 0 else wood[3]
            elif dx <= -half_w // 2:
                col = wood[4] if hn < 140 else dwood[4]
            elif dx <= 1:
                col = dwood[3] if hn < 165 else wood[3]
            else:
                col = dwood[2] if dx < half_w - 1 else dwood[1]
            c.put(px, y, col)

    # Major spreading cherry boughs reaching left & right into weeping canopy (y=28..54)
    c.thick_line(36, 50, 18, 34, [dwood[0], wood[4], dwood[3], dwood[1]])
    c.thick_line(39, 48, 60, 38, [dwood[0], wood[3], dwood[2], dwood[1]])
    c.thick_line(41, 52, 62, 55, [dwood[0], wood[4], dwood[2]])  # low heavy weeping bough resting on crutch!
    c.thick_line(37, 46, 39, 25, [dwood[0], wood[4], dwood[2]])

    # Traditional Edo Gardener's T-Crutch Timber Prop (添え木 / 支柱, x=56..63, y=54..88) supporting right bough!
    c.hspan(56, 63, 54, cha[6])
    c.hspan(57, 62, 55, cha[4])
    for y in range(55, 89):
        c.put(59, y, dwood[1])
        c.put(60, y, cha[6] if y % 6 != 0 else yel[4])
        c.put(61, y, cha[4])
        c.put(62, y, dwood[1])
    # Straw-rope pad tying bough onto T-crutch saddle
    c.fill_rect(58, 53, 61, 55, yel[4])
    c.put(61, 55, cha[3])

    # 3) Back-Layer Deep Rose Shadow Canopy & Inner Weeping Strands (creates rich 3D interior hollow)
    back_lobes = [
        (39, 19, 16, 10),
        (24, 24, 14, 10),
        (54, 25, 15, 10),
        (16, 33, 12, 10),
        (63, 34, 13, 10),
        (38, 30, 18, 11),
    ]
    for lcx, lcy, rx_l, ry_l in back_lobes:
        for y in range(lcy - ry_l, lcy + ry_l + 1):
            for x in range(lcx - rx_l, lcx + rx_l + 1):
                dx_n = (x - lcx) / float(rx_l)
                dy_n = (y - lcy) / float(ry_l)
                # Scalloped multi-tuft edge modulation (never a smooth oval!)
                ang = math.atan2(dy_n, dx_n)
                scallop = 0.90 + 0.14 * math.sin(ang * 5.0 + lcx)
                if dx_n * dx_n + dy_n * dy_n <= scallop * scallop:
                    hn = hnoise(x // 2, y // 2, 547)
                    col = pink[0] if dy_n > 0.45 else (pink[1] if hn < 150 else red[2])
                    c.put(x, y, col)

    # 4) Signature Cascading Weeping Blossom Curtains (枝垂れ花簾, 23 pendulous strands!)
    #    Parted slightly around x=33..45 below y=52 so gnarled trunk & roots shine clearly!
    strands = [
        (8, 32, 65, True), (11, 28, 72, True), (14, 24, 68, True), (17, 22, 75, True),
        (20, 20, 64, True), (23, 19, 71, True), (26, 21, 61, True), (29, 24, 56, True),
        (32, 22, 49, True), (36, 20, 45, True), (41, 21, 46, False), (45, 22, 51, False),
        (48, 21, 62, False), (51, 20, 70, False), (54, 22, 66, False), (57, 24, 74, False),
        (60, 25, 63, False), (63, 27, 71, False), (66, 29, 68, False), (69, 32, 73, False),
        (72, 35, 64, False),
    ]
    for s_idx, (sx, y_start, y_end, is_sunlit_side) in enumerate(strands):
        for y in range(y_start, y_end + 1):
            # Gentle spring breeze rightward-graceful droop near tips
            breeze = 1 if (y > y_end - 8 and s_idx % 2 == 0) else 0
            px = sx + breeze
            t_s = (y - y_start) / float(max(1, y_end - y_start))
            tuft = ((y + s_idx * 2) % 5)
            if tuft == 0 and t_s > 0.25:
                # Delicate dark cherry twig glimpsed between blossom clusters on weeping vine
                c.put(px, y, pink[1] if is_sunlit_side else pink[0])
            else:
                # 2–3px clustered sakura flower florets along pendulous strand
                w_cl = 1 if (t_s < 0.72 and tuft in (1, 2, 3)) else 0
                for dx_c in range(-w_cl, w_cl + 1):
                    qx = px + dx_c
                    if dx_c == -1:
                        col = white[6] if (is_sunlit_side and tuft == 2 and t_s < 0.5) else pink[5]
                    elif dx_c == 0:
                        if t_s > 0.85:
                            col = pink[5] if is_sunlit_side else pink[4]  # luminous blossom tipbud
                        elif is_sunlit_side:
                            col = white[6] if (tuft == 1 and t_s < 0.45) else (pink[5] if tuft <= 2 else pink[4])
                        else:
                            col = pink[4] if tuft == 1 else (pink[3] if tuft <= 3 else red[3])
                    else:
                        col = pink[3] if is_sunlit_side else pink[2]
                    c.put(qx, y, col)

    # 5) Sculpted Multi-Clustered 3/4 Upper Sakura Crown (9 overlapping blossom domes, zero smooth balls!)
    crown_clusters = [
        (38, 12, 13, 8, True),
        (26, 16, 12, 8, True),
        (51, 17, 12, 8, False),
        (17, 24, 11, 8, True),
        (34, 22, 13, 9, True),
        (47, 24, 12, 8, False),
        (62, 26, 11, 8, False),
        (24, 30, 10, 7, True),
        (55, 31, 10, 7, False),
    ]
    for ccx, ccy, crx, cry, bright_bias in crown_clusters:
        for y in range(ccy - cry, ccy + cry + 1):
            for x in range(ccx - crx, ccx + crx + 1):
                dx_f = (x - ccx) / float(crx)
                dy_f = (y - ccy) / float(cry)
                ang = math.atan2(dy_f, dx_f)
                lobe_r = 0.88 + 0.15 * math.cos(ang * 6.0 + ccx * 0.7)
                r2 = dx_f * dx_f + dy_f * dy_f
                if r2 <= lobe_r * lobe_r:
                    #Clustered 2x2 floret texture (zero 1px salt noise!)
                    hn = hnoise(x // 2, y // 2, 577 + ccx)
                    illum = -dx_f * 0.45 - dy_f * 0.65 + (0.18 if bright_bias else -0.08)
                    if r2 > (lobe_r - 0.17) ** 2 and dy_f > 0.25:
                        # Deep petal-pocket separation under each crown bough lobe!
                        col = pink[1] if dy_f < 0.65 else pink[0]
                    elif illum > 0.36:
                        col = white[6] if hn < 130 else (crm[6] if hn < 190 else pink[5])
                    elif illum > 0.08:
                        col = pink[5] if hn < 165 else pink[4]
                    elif illum > -0.22:
                        col = pink[4] if hn < 150 else red[4]
                    else:
                        col = pink[3] if hn < 140 else pink[2]
                    c.put(x, y, col)

    # 6) Drifting & Fallen Sakura Petals (花吹雪・花筵) in air, on mossy boulder, and around roots
    air_petals = [(10, 75), (15, 79), (25, 68), (52, 74), (66, 77), (73, 70)]
    for px_a, py_a in air_petals:
        c.put(px_a, py_a, pink[5])
        c.put(px_a + 1, py_a, white[6])

    ground_petals = [
        (16, 79), (19, 77), (22, 80), (25, 84), (14, 88), (20, 90), (29, 89),
        (35, 89), (42, 88), (47, 86), (51, 90), (56, 87), (63, 89), (45, 91),
    ]
    for gx, gy in ground_petals:
        c.put(gx, gy, pink[5] if (gx + gy) % 2 == 0 else white[6])
        c.put(gx + 1, gy, pink[4])

    return c


# =============================================================================
# 6. se-f18-prop-bamboo-tate-barricade.png (4x2 = 64x32 px, prop)
#    Sengoku Battlefield Bundled Green-Bamboo & Wooden Tate Shield Palisade
#    (竹束・置楯・逆茂木 — 3 green taketaba bundles, 2 iron-bound tate shields
#    with clan Mon diamonds & forward iron-spiked stakes).
# =============================================================================


def build_bamboo_tate_barricade(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 32)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    soil = pal["soil"]
    stone = pal["stone"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    yel = pal["yellow"]
    org = pal["orange"]
    maple = pal["maple"]
    aka = pal["aka"]
    grn = pal["green"]
    mid = pal["midori"]
    fol = pal["foliage"]

    def draw_forged_spike(x_base: int, y_base: int, x_tip: int, y_tip: int) -> None:
        """Sculpt an angled timber anti-cavalry stake shod with a glinting forged-steel point."""
        c.thick_line(x_base, y_base, x_tip, y_tip, [dwood[0], cha[6], cha[4]])
        # Iron ferrule collar + bright beveled steel spearhead at tip
        dx_step = 1 if x_tip > x_base else (-1 if x_tip < x_base else 0)
        dy_step = 1 if y_tip > y_base else -1
        fx, fy = x_tip - dx_step, y_tip - dy_step
        c.put(fx - 1, fy, steel[1])
        c.put(fx, fy, steel[4])
        c.put(fx + 1, fy, steel[2])
        c.put(x_tip - 1, y_tip, steel[2])
        c.put(x_tip, y_tip, steel[6])
        c.put(x_tip + 1, y_tip, steel[3])
        c.put(x_tip, y_tip + dy_step, steel[5])

    # 1) Ground Contact Shadow, Earth Berm & Notched Timber Base Sill (土台丸太, y=23..30)
    for y in range(26, 31):
        pad = 2 if y == 30 else 0
        for x in range(2 + pad, 62 - pad):
            c.put(x, y, ink[0] if y < 30 else kuro[1])

    # Rear diagonal wooden prop struts peeking behind top & side edges (支え棒)
    for rx_prop in (10, 21, 32, 43, 54):
        c.line(rx_prop, 5, rx_prop + 3, 2, wood[3])
        c.line(rx_prop + 1, 5, rx_prop + 4, 2, dwood[1])

    # Low battlefield tamped-earth & gravel toe-berm + heavy horizontal base sleeper log (x=3..60, y=24..27)
    for x in range(3, 61):
        if x in (3, 60):
            c.vspan(x, 24, 27, dwood[0])
            c.put(x + (1 if x == 3 else -1), 25, yel[4])
        else:
            c.put(x, 24, dwood[1])
            c.put(x, 25, cha[6] if x % 6 != 0 else cha[4])
            c.put(x, 26, wood[3] if x % 5 != 0 else soil[3])
            c.put(x, 27, dwood[0])

    # 2) Three Bundled Green-Bamboo Arquebus-Shield Fascines (竹束 / taketaba)
    #    Placed at x=5..16, x=27..37, x=48..59 with 3/4 cut hollow bamboo ring tops!
    bamboo_bundles = [(5, 16), (27, 37), (48, 59)]
    for bx0, bx1 in bamboo_bundles:
        for idx_c, cx_b in enumerate(range(bx0, bx1, 2)):
            culm_top = 5 if idx_c in (1, 2, 3) else 6
            for y in range(culm_top, 25):
                is_node = ((y + idx_c * 2) % 6 == 0) and (y > culm_top + 2)
                if cx_b == bx0:
                    c.put(cx_b, y, grn[0])
                    c.put(cx_b + 1, y, mid[6] if is_node else grn[4])
                elif cx_b + 1 >= bx1:
                    c.put(cx_b, y, mid[5] if is_node else grn[3])
                    c.put(cx_b + 1, y, grn[0])
                elif is_node:
                    c.put(cx_b, y, mid[7])
                    c.put(cx_b + 1, y, mid[5])
                else:
                    bright = grn[5] if idx_c in (1, 2) else grn[4]
                    shade = grn[2] if idx_c < 3 else fol[2]
                    c.put(cx_b, y, bright)
                    c.put(cx_b + 1, y, shade)

            # 3/4 Top-Down Cut Bamboo Hollow Culm Rings (y=1..5) — crisp 3/4 top plane!
            c.put(cx_b, culm_top - 2, mid[6])
            c.put(cx_b + 1, culm_top - 2, yel[4])
            c.put(cx_b, culm_top - 1, grn[0])
            c.put(cx_b + 1, culm_top - 1, mid[7])
            if idx_c in (1, 2, 3):
                c.put(cx_b, culm_top - 3, mid[5])
                c.put(cx_b + 1, culm_top - 3, grn[0])
                c.put(cx_b + 1, culm_top - 4, mid[6])

        # Three tight horizontal twisted straw-rope bindings (荒縄) around each bamboo bundle
        for ry_rope in (9, 15, 21):
            for x in range(bx0, bx1 + 1):
                if x in (bx0, bx1):
                    c.put(x, ry_rope, cha[2])
                    c.put(x, ry_rope + 1, cha[1])
                else:
                    twist = (x + ry_rope) % 3 == 0
                    c.put(x, ry_rope, yel[5] if not twist else cha[5])
                    c.put(x, ry_rope + 1, cha[6] if twist else cha[4])
            mid_x = (bx0 + bx1) // 2
            c.fill_rect(mid_x - 1, ry_rope - 1, mid_x + 1, ry_rope + 1, yel[4])
            c.put(mid_x, ry_rope, yel[5])

    # 3) Two Interlocked Heavy Hinoki Standing Tate Shields (置楯, x=16..27 & x=37..48, y=4..25)
    for sx0, sx1 in ((16, 27), (37, 48)):
        for y in range(4, 26):
            for x in range(sx0, sx1 + 1):
                if y == 4:
                    col = dwood[0]
                elif y == 5:
                    col = cha[7] if x not in (sx0, sx1) else dwood[1]
                elif y == 6:
                    col = cha[5] if x not in (sx0, sx1) else dwood[1]
                elif x in (sx0, sx1) or y == 25:
                    col = dwood[0]
                elif y in (8, 21):
                    is_rivet = (x - sx0) in (2, 6, 9)
                    col = steel[5] if is_rivet else steel[2]
                elif y in (9, 22):
                    col = steel[0]
                else:
                    hn = hnoise(x, y, 619)
                    if (x - sx0) in (4, 8):
                        col = wood[2]
                    else:
                        col = cha[5] if (x - sx0 <= 4 and hn < 170) else (cha[4] if hn < 185 else fwood[3])
                c.put(x, y, col)

        # Unobstructed Vermilion-and-Gold Samurai Clan Diamond Mon Crest (zero text!) + Gun Slit
        mcx = (sx0 + sx1) // 2
        c.hspan(mcx - 2, mcx + 2, 11, kuro[0])
        for dy_m in range(-3, 4):
            w_m = 3 - abs(dy_m)
            for dx_m in range(-w_m, w_m + 1):
                px_m, py_m = mcx + dx_m, 16 + dy_m
                if dx_m == 0 and dy_m == 0:
                    col = yel[5]
                elif abs(dx_m) + abs(dy_m) == 1:
                    col = org[4]
                elif abs(dx_m) + abs(dy_m) == 3:
                    col = maple[2]
                else:
                    col = aka[5] if dy_m <= 0 else maple[4]
                c.put(px_m, py_m, col)

    # 4) Forward-Jutting Iron-Spiked Anti-Cavalry Stakes (逆茂木・鉄尖杭)
    #    Lower row of 7 forward-downward iron-shod stakes + flanking/joint upper iron pikes
    #    (kept clear of the 2 clan diamond crests at x=21 & x=42 so every detail reads crisply!)
    lower_stakes = [
        (8, 23, 6, 28),
        (15, 23, 14, 28),
        (22, 24, 22, 28),
        (32, 23, 32, 28),
        (42, 24, 42, 28),
        (49, 23, 50, 28),
        (56, 23, 58, 28),
    ]
    for xb, yb, xt, yt in lower_stakes:
        draw_forged_spike(xb, yb, xt, yt)
        c.hspan(xb - 1, xb + 1, 24, yel[4])
        c.put(xb, 25, cha[6])

    # Angled upper iron-tipped bamboo/pike stakes bristling from the 3 bamboo bundles & outer flanks!
    upper_stakes = [
        (5, 16, 2, 12),
        (11, 16, 10, 11),
        (32, 16, 32, 11),
        (53, 16, 54, 11),
        (59, 16, 61, 12),
    ]
    for xb, yb, xt, yt in upper_stakes:
        c.line(xb, yb, xt, yt, cha[5])
        c.line(xb + 1, yb, xt + 1, yt, dwood[1])
        c.put(xt, yt, steel[6])
        c.put(xt, yt - 1, steel[5])
        c.put(xt + 1, yt, steel[3])
        c.put(xb, yb, yel[5])

    # Fresh green bamboo leaf twigs sprouting from freshly-felled taketaba culms & lead musket-ball dents
    leaf_sprigs = [
        (4, 7, -1),
        (36, 6, 1),
        (60, 8, 1),
    ]
    for lx_b, ly_b, dir_x in leaf_sprigs:
        c.put(lx_b, ly_b, grn[5])
        c.put(lx_b + dir_x, ly_b - 1, grn[5])
        c.put(lx_b + dir_x * 2, ly_b - 1, mid[6])
        c.put(lx_b + dir_x, ly_b + 1, grn[3])

    for bx_dent, by_dent in ((18, 14), (25, 19), (40, 13), (46, 18)):
        c.put(bx_dent, by_dent, dwood[1])
        c.put(bx_dent + 1, by_dent, cha[6])

    return c


# =============================================================================
# Metadata, Strict Palette/Alpha Verification & Staging Pipeline
# =============================================================================


SPRITE_SPECS: List[Tuple[str, Tuple[int, int], Callable[[Palette], PixelCanvas], dict]] = [
    (
        "se-f18-str-siege-yagura-watchtower",
        (64, 96),
        build_siege_yagura_watchtower,
        {
            "id": "se-f18-str-siege-yagura-watchtower",
            "name": "전국 진중 노송나무 결속 북루 망루",
            "type": "structure",
            "w": 4,
            "h": 6,
            "tags": [
                "sengoku-edo",
                "sengoku",
                "structure",
                "watchtower",
                "yagura",
                "siege-tower",
                "taiko",
                "battlefield",
            ],
            "description": "새끼줄로 결속한 통노송나무 X자 비계와 급경사 사다리 위로 총안이 뚫린 목제 방패(楯) 난간 전망대, 삼파문 대형 진중 북(陣太鼓), 가문 문장 사시모노 군기와 화톳불 걸이를 갖춘 전국시대 진중 망루.",
        },
    ),
    (
        "se-f18-str-vermilion-myojin-torii",
        (96, 80),
        build_vermilion_myojin_torii,
        {
            "id": "se-f18-str-vermilion-myojin-torii",
            "name": "주칠 흑립 신사 대명신 도리이",
            "type": "structure",
            "w": 6,
            "h": 5,
            "block": [
                [0, 1], [1, 1], [2, 1], [3, 1], [4, 1], [5, 1],
                [0, 2], [1, 2], [2, 2], [3, 2], [4, 2], [5, 2],
                [0, 3], [1, 3], [4, 3], [5, 3],
                [0, 4], [1, 4], [4, 4], [5, 4],
            ],
            "tags": [
                "sengoku-edo",
                "edo",
                "shrine",
                "structure",
                "torii",
                "myojin-torii",
                "vermilion",
                "shimenawa",
            ],
            "description": "양끝이 날렵하게 치켜올라간 흑칠 가사기(笠木) 상부 보와 주칠 시마키·누키 횡목, 글자 없는 황금 신경(神鏡) 편액, 굵은 금줄 시메나와와 순백 시데 종이장식, 거북배 화강석 주춧돌과 석등을 갖춘 대명신 도리이.",
        },
    ),
    (
        "se-f18-str-taiko-drum-bridge-h",
        (96, 48),
        build_taiko_drum_bridge_h,
        {
            "id": "se-f18-str-taiko-drum-bridge-h",
            "name": "에도 정원 주칠·노송나무 태고교 (가로)",
            "type": "structure",
            "w": 6,
            "h": 3,
            "block": [
                [0, 0], [1, 0], [2, 0], [3, 0], [4, 0], [5, 0],
                [0, 2], [1, 2], [2, 2], [3, 2], [4, 2], [5, 2],
            ],
            "tags": [
                "sengoku-edo",
                "edo",
                "garden",
                "structure",
                "bridge",
                "horizontal",
                "taiko-bridge",
                "drum-bridge",
                "vermilion",
            ],
            "description": "청동 금도금 기보시(擬宝珠) 보주 난간 기둥과 주칠 고란 난간(ry=0, 2), 미끄럼 방지 목재 디딤살이 놓인 노송나무 보행 상판(ry=1), 반원 아치 홍량과 이시가키 석축 교대를 갖춘 에도 정원 태고교.",
        },
    ),
    (
        "se-f18-veh-daimyo-norimono-palanquin",
        (80, 48),
        build_daimyo_norimono_palanquin,
        {
            "id": "se-f18-veh-daimyo-norimono-palanquin",
            "name": "흑칠 금장 다이묘 노리모노 가마",
            "type": "vehicle",
            "w": 5,
            "h": 3,
            "tags": [
                "sengoku-edo",
                "edo",
                "daimyo",
                "vehicle",
                "palanquin",
                "norimono",
                "lacquer",
                "kamon",
            ],
            "description": "조각 금구로 장식된 긴 흑칠 어깨 메기 장대와 윤기 나는 흑옻칠(黒漆) 지붕·객실, 진홍 비단 테두리 대나무 발(御簾) 미닫이문, 황금 가문 문장(家紋)과 받침틀·협상을 갖춘 다이묘 행차용 노리모노 가마.",
        },
    ),
    (
        "se-f18-tree-weeping-shidarezakura",
        (80, 96),
        build_weeping_shidarezakura,
        {
            "id": "se-f18-tree-weeping-shidarezakura",
            "name": "수양벚나무 시다레자쿠라와 낙화 이끼 정원석",
            "type": "prop",
            "w": 5,
            "h": 6,
            "tags": [
                "sengoku-edo",
                "edo",
                "prop",
                "flora",
                "tree",
                "sakura",
                "shidarezakura",
                "weeping-cherry",
                "garden",
            ],
            "description": "다층 구름 송이로 피어난 연분홍·순백 벚꽃 수관 아래로 폭포처럼 길게 드리워진 수양벚꽃 꽃발과 가로 결 벚나무 고목 줄기, 통나무 버팀목(添え木), 이끼 낀 에도 정원석과 흩뿌려진 낙화 꽃잎.",
        },
    ),
    (
        "se-f18-prop-bamboo-tate-barricade",
        (64, 32),
        build_bamboo_tate_barricade,
        {
            "id": "se-f18-prop-bamboo-tate-barricade",
            "name": "전국 전장 청죽 다케타바·목제 방패 철첨책",
            "type": "prop",
            "w": 4,
            "h": 2,
            "tags": [
                "sengoku-edo",
                "sengoku",
                "prop",
                "barricade",
                "palisade",
                "taketaba",
                "tate",
                "bamboo",
                "battlefield",
            ],
            "description": "새끼줄로 단단히 묶은 푸른 대나무 총알받이 다발(竹束) 3조와 철띠·가문 마름모 문장이 박힌 노송나무 세움 방패(置楯) 2기, 앞으로 삐죽하게 뻗은 단조 철침 말목(逆茂木)을 결합한 전국시대 야전 방어책.",
        },
    ),
]


def validate_image(
    img: Image.Image,
    expected_size: Tuple[int, int],
    allowed_rgbs: set[Tuple[int, int, int]],
) -> dict:
    if img.size != expected_size:
        raise AssertionError(f"Size mismatch: got {img.size}, expected {expected_size}")
    w, h = img.size
    px = img.load()
    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    unique_cols: set[Tuple[int, int, int]] = set()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                av += 1
            if a == 255:
                opaque += 1
                rgb = (r, g, b)
                unique_cols.add(rgb)
                if rgb == (0, 0, 0):
                    pure_black += 1
                if rgb not in allowed_rgbs:
                    pv += 1
    return {
        "width": w,
        "height": h,
        "opaque_pixels": opaque,
        "coverage_pct": round(opaque * 100.0 / (w * h), 1),
        "unique_colors": len(unique_cols),
        "palette_violations": pv,
        "alpha_violations": av,
        "pure_black_pixels": pure_black,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate F69 Sengoku-Edo structures, vehicle & flora.")
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--meta-out", type=Path, default=DEFAULT_META)
    parser.add_argument("--preview-dir", type=Path, default=None, help="Optional dir to save 4x NEAREST previews")
    args = parser.parse_args()

    pal, allowed_rgbs = load_palette(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.meta_out.parent.mkdir(parents=True, exist_ok=True)
    if args.preview_dir is not None:
        args.preview_dir.mkdir(parents=True, exist_ok=True)

    meta_entries: List[dict] = []

    with tempfile.TemporaryDirectory(prefix="ogv2_f69_sengoku_") as tmp_str:
        tmp_dir = Path(tmp_str)
        tmp_1x = tmp_dir / "x1"
        tmp_4x = tmp_dir / "x4"
        tmp_1x.mkdir(parents=True, exist_ok=True)
        tmp_4x.mkdir(parents=True, exist_ok=True)

        for sid, expected_wh, builder_fn, meta_item in SPRITE_SPECS:
            canvas = builder_fn(pal)
            stats = validate_image(canvas.img, expected_wh, allowed_rgbs)
            if (
                stats["palette_violations"] != 0
                or stats["alpha_violations"] != 0
                or stats["pure_black_pixels"] != 0
            ):
                raise RuntimeError(f"Validation failed for {sid}: {stats}")

            p1 = tmp_1x / f"{sid}.png"
            canvas.img.save(p1, format="PNG")
            # Re-open saved PNG from disk and re-verify binary alpha + locked palette
            reloaded = Image.open(p1).convert("RGBA")
            re_stats = validate_image(reloaded, expected_wh, allowed_rgbs)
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
