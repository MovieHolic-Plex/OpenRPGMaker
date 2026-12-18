#!/usr/bin/env python3
"""
Worker F35 — snow-north Viking Longship, Sleds, Bridges & Gates (6 Gold Standard 3/4 Sprites)
Target palette: harness/object-gen-v2/palettes/snow-north.json (strict pv=0, av=0, #000000=0, zero text)

Sprites authored (16px grid):
  1. sn-f18-veh-viking-drakkar-longship.png (8x4 = 128x64 px, vehicle)   — Moored Nordic Drakkar Longship
  2. sn-f18-veh-expedition-dog-sled.png     (5x3 = 80x48 px, vehicle)    — Arctic Expedition Cargo Sled
  3. sn-f18-veh-reindeer-sleigh.png         (4x3 = 64x48 px, vehicle)    — Carved Crimson-and-Spruce Northern Sleigh
  4. sn-f18-str-fjord-stone-bridge-h.png    (6x3 = 96x48 px, structure)  — Snow-Capped Fjord Granite Arch Bridge
  5. sn-f18-str-nordic-fort-gate.png        (6x5 = 96x80 px, structure)  — Clan Spruce & Iron Fortress Gatehouse
  6. sn-f18-str-snow-palisade-wall-h.png    (4x2 = 64x32 px, structure)  — Seamless Snow-Drifted Spruce Palisade Wall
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
DEFAULT_PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/snow-north.json"
DEFAULT_OUT = REPO_ROOT / "tiledata/snow-north/ogv2-f180/pieces"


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
    """Deterministic integer spatial hash in 0..255 for timber, granite & snow grain."""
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
# 1. sn-f18-veh-viking-drakkar-longship.png (8x4 = 128x64 px, vehicle)
#    Moored Nordic Drakkar Longship — clinker-built dark spruce hull, carved
#    dragon figurehead prow, furled red-and-white striped sail on mast, row of
#    painted round shields & oars.
# =============================================================================


def build_viking_drakkar_longship(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(128, 64)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    straw = pal["straw"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    glass = pal["glass"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    crm = pal["cream"]
    red = pal["red"]
    org = pal["orange"]
    yel = pal["yellow"]
    blue = pal["blue"]
    teal = pal["teal"]

    # Hull longitudinal profile from bow stem (x=18) to sternpost (x=114)
    def hull_profile(x: int) -> Tuple[int, int, int]:
        # Returns (north_gunwale_y, south_gunwale_y, keel_bottom_y)
        u = (x - 66.0) / 49.0
        u2 = min(1.35, u * u)
        sheer = int(round(-7.5 * (u2 ** 1.15)))
        beam_half = max(1.5, 9.2 * (1.0 - 0.80 * (u2 ** 1.08)))
        mid_y = 31 + sheer
        ny = int(round(mid_y - beam_half))
        sy = int(round(mid_y + beam_half))
        freeboard = int(round(12.5 * (1.0 - 0.50 * u2)))
        ky = sy + max(4, freeboard)
        return ny, sy, ky

    # 1) Cold Fjord Waterline Shadow & Crushed Ice-Foam Wake (x=16..116, y=44..59)
    for x in range(17, 116):
        _, _, ky = hull_profile(x)
        for wy in range(ky - 1, min(61, ky + 5)):
            dy = wy - ky
            hn = hnoise(x, wy, 101)
            if dy <= 0:
                c.put(x, wy, kuro[0])
            elif dy == 1:
                # Ice-slush & cold water ripple lip hugging clinker keel
                c.put(x, wy, glass[5] if (x + hn) % 7 == 0 else (cwhite[3] if hn > 210 else glass[1]))
            elif dy == 2:
                c.put(x, wy, glass[2] if hn > 165 else kuro[1])
            elif dy == 3 and 24 < x < 108 and hn < 170:
                c.put(x, wy, glass[0])

    # 2) Far (North) Shield Rim Hints & Far-Side Oar Tips behind North Gunwale
    for fsh_x in (33, 45, 57, 73, 85, 97):
        ny_f, _, _ = hull_profile(fsh_x)
        for dx in range(-3, 4):
            arch = 1 if abs(dx) <= 1 else 0
            c.put(fsh_x + dx, ny_f - 1 - arch, steel[1])
            c.put(fsh_x + dx, ny_f - arch, red[2] if (fsh_x // 12) % 2 == 0 else blue[2])

    # 3) Recessed 3/4 Spruce Planked Deck, Rowing Thwarts & Sea Cargo (x=19..113)
    for x in range(19, 114):
        ny, sy, _ = hull_profile(x)
        # North gunwale rail (sunlit top cap + dark inner shadow under rail)
        c.put(x, ny - 1, dwood[0])
        c.put(x, ny, cwhite[4] if (x % 9 in (1, 2) and 28 < x < 102) else cedar[5])
        c.put(x, ny + 1, wood[2])
        c.put(x, ny + 2, dwood[1])

        # Visible 3/4 planked deck interior (ny+3 .. sy-1)
        for y in range(ny + 3, sy):
            hn = hnoise(x, y, 112)
            plank_row = (y - 24) % 3
            if plank_row == 0:
                col = dwood[2] if hn < 150 else wood[1]  # caulked tarred seam
            elif plank_row == 1:
                col = fwood[3] if hn < 175 else cedar[4]
            else:
                col = wood[3] if hn < 165 else fwood[2]
            if (x % 14 == 0) and plank_row != 0:
                col = dwood[2]  # butt joint
            c.put(x, y, col)

    # Transverse rowing thwarts (benches) + central oak mast-partner block
    for tx in (30, 39, 48, 57, 75, 84, 93, 102):
        ny, sy, _ = hull_profile(tx)
        for y in range(ny + 3, sy):
            c.put(tx - 1, y, dwood[1])
            c.put(tx, y, cedar[4] if y < (ny + sy) // 2 else fwood[3])
            c.put(tx + 1, y, wood[2])

    # Coiled mooring rope near bow deck (x=24..29, y=26..30) & water barrels aft (x=95..101, y=26..32)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            r = abs(dx) + abs(dy)
            if r <= 3:
                c.put(26 + dx, 28 + dy, straw[5] if (dx + dy) < 0 else (yel[3] if r == 2 else straw[3]))
    for bx, by in ((96, 27), (100, 29)):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 or abs(dy) == 2:
                    c.put(bx + dx, by + dy, dwood[0])
                elif dy == 0:
                    c.put(bx + dx, by + dy, steel[4])  # iron barrel hoop
                else:
                    c.put(bx + dx, by + dy, cha[5] if dx <= 0 else cha[3])

    # Heavy oak mast-step partner timber at deck center (x=61..70, y=26..35)
    for y in range(26, 36):
        for x in range(61, 71):
            if x in (61, 70) or y in (26, 35):
                c.put(x, y, dwood[0])
            else:
                c.put(x, y, cha[4] if y < 30 else wood[2])

    # 4) Near (South) Overlapping Clinker Hull Strakes + Iron Rivets (x=18..114)
    for x in range(18, 115):
        _, sy, ky = hull_profile(x)
        # Near gunwale rail cap with light frost patches
        c.put(x, sy - 1, dwood[0])
        c.put(x, sy, white[5] if (x % 11 in (0, 1, 2) and 25 < x < 105) else cha[6])
        c.put(x, sy + 1, cha[4])

        hull_h = max(1, ky - (sy + 2))
        for y in range(sy + 2, ky + 1):
            rel = (y - (sy + 2)) / hull_h
            strake_pos = (y - sy) % 3
            hn = hnoise(x, y, 130)
            if y == ky:
                c.put(x, y, dwood[0])
            elif strake_pos == 0:
                # Sunlit upper clinker lapstrake overlap edge + periodic iron clench rivet
                if x % 5 == 0 and rel < 0.78:
                    c.put(x, y, steel[4] if rel < 0.45 else steel[3])
                else:
                    c.put(x, y, wood[4] if rel < 0.45 else (wood[3] if rel < 0.75 else dwood[3]))
            elif strake_pos == 1:
                if rel < 0.38:
                    c.put(x, y, wood[3] if hn < 170 else cha[3])
                elif rel < 0.72:
                    c.put(x, y, dwood[3] if hn < 165 else wood[2])
                else:
                    c.put(x, y, dwood[2] if hn < 170 else dwood[1])
            else:
                # Deep shadow under each overlapping lapstrake plank
                c.put(x, y, dwood[1] if rel < 0.6 else dwood[0])

    # Starboard Steering Rudder (Steerboard) Mounted Aft-Right (x=103..110, y=35..56)
    for i in range(21):
        rx_c = 105 + (i // 5)
        ry_c = 35 + i
        half_b = 1 if i < 7 else (2 if i < 14 else 3)
        for dx in range(-half_b, half_b + 1):
            if abs(dx) == half_b or i in (0, 20):
                c.put(rx_c + dx, ry_c, dwood[0])
            elif i in (5, 12):
                c.put(rx_c + dx, ry_c, steel[4] if dx <= 0 else steel[2])  # iron rudder strap
            else:
                c.put(rx_c + dx, ry_c, cha[5] if dx < 0 else (cha[4] if dx == 0 else wood[2]))
    # Tiller arm reaching inboard onto stern deck
    c.line(99, 33, 105, 35, cedar[5])
    c.line(99, 34, 105, 36, dwood[1])

    # 5) High S-Curved Carved Dragon Figurehead Prow (x=2..23, y=4..45) — 2-pass contour + carved wood core!
    for pass_i in (0, 1):
        for step in range(48):
            t = step / 47.0
            sx = 21.5 - 10.5 * math.sin(t * math.pi * 0.72) - 1.5 * t
            sy = 44.0 - 31.0 * (t ** 0.92)
            rad = (3.1 - 1.0 * t) if pass_i == 0 else (2.15 - 0.75 * t)
            ri = int(math.ceil(rad + 0.5))
            for dy in range(-ri, ri + 1):
                for dx in range(-ri, ri + 1):
                    if math.hypot(dx, dy) <= rad:
                        px, py = int(round(sx + dx)), int(round(sy + dy))
                        if pass_i == 0:
                            c.put(px, py, dwood[0])
                        elif step % 5 == 0 and dx > 0:
                            c.put(px, py, yel[4] if dy <= 0 else cha[5])  # gilded neck spines
                        elif dx <= 0:
                            c.put(px, py, cha[5] if step % 3 != 0 else wood[4])
                        else:
                            c.put(px, py, wood[3] if (px + py) % 2 == 0 else dwood[3])

    # Sculpted Fierce Nordic Dragon Head at Prow Peak (x=2..19, y=3..20, facing left)
    for i in range(10):
        hy = 8 - (i * 4) // 9
        c.put(10 + i, hy - 1, cwhite[1] if i < 5 else dwood[0])
        c.put(10 + i, hy, white[6] if i < 4 else (yel[5] if i < 7 else yel[4]))
        c.put(10 + i, hy + 1, cha[5])
        c.put(10 + i, hy + 2, dwood[0])

    for y in range(8, 15):
        x_left = 3 if y >= 10 else (5 if y == 9 else 7)
        for x in range(x_left, 16):
            if x == x_left or y == 8 or (y == 14 and x < 12):
                c.put(x, y, dwood[0])
            elif y == 9:
                c.put(x, y, white[5] if x > 9 else cha[6])
            elif y <= 11:
                c.put(x, y, cha[5] if x < 10 else cha[4])
            else:
                c.put(x, y, red[3] if x < 8 else wood[3])
    c.put(9, 10, org[5])
    c.put(10, 10, yel[5])
    c.put(4, 11, red[4])
    for x in range(4, 14):
        jy = 16 + (x - 4) // 5
        c.put(x, jy, cha[4])
        c.put(x, jy + 1, wood[2])
        c.put(x, jy + 2, dwood[0])
    for fx in (5, 7, 9):
        c.put(fx, 14, white[6])
        c.put(fx + 1, 15, crm[5])

    # 6) High Spiraling Serpent-Tail Sternpost (x=109..125, y=7..43) — 2-pass contour + carved spruce/gold!
    for pass_i in (0, 1):
        for step in range(54):
            t = step / 53.0
            if t < 0.62:
                u = t / 0.62
                tx = 111.0 + 10.5 * math.sin(u * math.pi * 0.68)
                ty = 42.0 - 27.0 * (u ** 0.92)
            else:
                ang = (t - 0.62) / 0.38 * 2.25 * math.pi
                r_sp = 5.8 * (1.0 - 0.65 * ((t - 0.62) / 0.38))
                tx = 116.5 + r_sp * math.cos(ang)
                ty = 13.5 - r_sp * math.sin(ang)
            rad = max(0.85, (2.6 if pass_i == 0 else 1.65) * (1.0 - 0.45 * t))
            ri = int(math.ceil(rad + 0.5))
            for dy in range(-ri, ri + 1):
                for dx in range(-ri, ri + 1):
                    if math.hypot(dx, dy) <= rad:
                        px, py = int(round(tx + dx)), int(round(ty + dy))
                        if pass_i == 0:
                            c.put(px, py, dwood[0])
                        elif t > 0.66:
                            c.put(px, py, yel[5] if dy <= 0 else cha[5])
                        else:
                            c.put(px, py, cha[5] if dx <= 0 else wood[3])

    # 7) Row of 7 Painted Round Shields & 6 Angled Pale-Ash Oars Along Near Gunwale
    shield_xs = [29, 40, 51, 62, 73, 84, 95]
    # Draw oars first so shield rims overlap oarport roots cleanly in 3/4!
    for ox in (34, 45, 56, 68, 79, 90):
        _, sy_o, _ = hull_profile(ox)
        y_port = sy_o + 2
        for step in range(18):
            px = ox + (step * 7) // 17
            py = y_port + step
            if step >= 13:
                # Widened flat wet ash oar blade dipping toward water
                for bdx in (-1, 0, 1):
                    if bdx == 1:
                        c.put(px + bdx, py, wood[0])
                    elif step == 17:
                        c.put(px + bdx, py, glass[5] if bdx == 0 else glass[3])  # cold fjord drip
                    else:
                        c.put(px + bdx, py, cedar[5] if bdx <= 0 else fwood[3])
            else:
                c.put(px, py, cedar[6] if step < 8 else cedar[4])
                c.put(px + 1, py, wood[1])

    for idx, scx in enumerate(shield_xs):
        _, sy_s, _ = hull_profile(scx)
        scy, scheme = sy_s + 1, idx % 3
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                d = math.hypot(dx, dy)
                if d <= 5.1:
                    px, py = scx + dx, scy + dy
                    if d >= 4.15:
                        c.put(px, py, steel[0] if (dx > 1 or dy > 1) else steel[4])
                    elif d <= 1.55:
                        c.put(px, py, steel[6] if (dx <= 0 and dy <= 0) else steel[3])
                    else:
                        q_alt, shade = (dx >= 0) ^ (dy >= 0), (1 if (dx > 1 or dy > 1) else 0)
                        pal_hi = (red, blue, teal)[scheme]
                        pal_lo = (crm, white, yel)[scheme]
                        lo_base = (6, 5, 4)[scheme]
                        c.put(px, py, pal_hi[4 - shade] if q_alt else pal_lo[lo_base - shade])

    # 8) Central Spruce Mast, Shroud Rigging & Furled Red-and-White Striped Wool Sail
    c.line(65, 5, 22, 27, straw[3])
    c.line(66, 5, 110, 27, straw[3])
    c.line(64, 9, 46, 36, wood[2])
    c.line(66, 9, 84, 36, wood[2])
    for y in range(3, 34):
        for x in range(63, 68):
            col_m = dwood[0] if x in (63, 67) else (
                (cedar[5] if y % 6 != 0 else steel[4]) if x == 64 else
                ((fwood[4] if y % 6 != 0 else steel[3]) if x == 65 else wood[2])
            )
            c.put(x, y, col_m)
    c.hspan(64, 66, 2, yel[5])
    for px_off in range(1, 9):
        wy = 2 + (1 if px_off in (4, 5) else 0)
        c.put(66 + px_off, wy, red[4] if px_off < 6 else red[3])
        if px_off < 7:
            c.put(66 + px_off, wy + 1, yel[4] if px_off < 3 else red[2])

    # Tilted Spruce Yardarm & Plump Furled Red-and-White Striped Square Sail (x=34..96, y=9..23)
    for x in range(34, 97):
        u = (x - 65.0) / 31.0
        yc = int(round(13.0 + 1.8 * u))  # slight 3/4 yard rake
        # Tapering spruce yard spar above furled sail bundle
        c.put(x, yc - 3, dwood[0])
        c.put(x, yc - 2, white[6] if abs(u) < 0.82 and (x % 5 != 0) else cedar[5])  # snow dust on yard
        c.put(x, yc - 1, fwood[3])

        # Plump scalloped/cinched furled wool sail bundle hanging under yard
        if 37 <= x <= 93:
            gasket = (x - 41) % 10 == 0
            puff = 0 if gasket else (2 if (x - 41) % 10 in (4, 5, 6) else 1)
            b_top = yc
            b_bot = yc + 4 + puff
            stripe_red = ((x - 37) // 5) % 2 == 0
            for y in range(b_top, b_bot + 1):
                if y == b_bot or x in (37, 93):
                    c.put(x, y, red[0] if stripe_red else kuro[2])
                elif gasket:
                    # Hemp gasket rope cinching the furled sail every 10px
                    c.put(x, y, straw[5] if y <= b_top + 2 else straw[2])
                else:
                    rel_s = (y - b_top) / max(1, b_bot - b_top)
                    if stripe_red:
                        col = red[4] if rel_s < 0.38 else (red[3] if rel_s < 0.75 else red[1])
                    else:
                        col = white[6] if rel_s < 0.38 else (crm[5] if rel_s < 0.75 else crm[3])
                    c.put(x, y, col)

    return c


# =============================================================================
# 2. sn-f18-veh-expedition-dog-sled.png (5x3 = 80x48 px, vehicle)
#    Arctic Expedition Cargo Sled — curved ash/steel runners, lashed fur-wrapped
#    supply bundles, brass lantern, coiled rope & snow-pick.
# =============================================================================


def build_expedition_dog_sled(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(80, 48)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    straw = pal["straw"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    tile = pal["tile"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    crm = pal["cream"]
    kin = pal["kinari"]
    red = pal["red"]
    org = pal["orange"]
    yel = pal["yellow"]

    # 1) Cold Snow-Track Runner Shadows & Far (North) Ash/Steel Runner (y=20..45)
    for x in range(4, 73):
        c.put(x, 43, cwhite[0] if 8 < x < 67 else cwhite[1])
        if 7 < x < 68:
            c.put(x, 44, cwhite[1] if x % 2 == 0 else cwhite[2])
            c.put(x, 34, kuro[1])  # under-sled deep shadow between twin runners

    # Far (North) curved runner visible at rear heel (x=5..16) and upturned front scroll (x=58..74)
    for x in range(6, 73):
        rise = 0 if x <= 57 else int(round(((x - 57) / 15.0) ** 1.75 * 9.0))
        ry_n = 32 - rise
        c.put(x, ry_n - 1, wood[0])
        c.put(x, ry_n, cedar[4] if x < 62 else cedar[5])
        c.put(x, ry_n + 1, steel[3])

    # 2) Slatted Spruce Cargo Platform & Curved Front Brush-Bow Bumper (x=11..76, y=24..36)
    for y in range(25, 36):
        left_x = 11 + (35 - y) // 3
        right_x = 66 + (y - 25) // 2
        for x in range(left_x, right_x + 1):
            if y in (25, 35) or x in (left_x, right_x):
                c.put(x, y, dwood[0])
            elif (y - 25) % 2 == 1:
                # Lengthwise ash deck slats
                c.put(x, y, cedar[5] if x % 9 != 0 else fwood[3])
            else:
                c.put(x, y, dwood[2])

    # Curved steamed-ash horizontal brush-bow arch at sled nose + iron dog-team tow ring (x=64..77)
    for step in range(25):
        ang = -0.48 * math.pi + (step / 24.0) * 0.96 * math.pi
        bx = int(round(65.0 + 10.5 * math.cos(ang)))
        by = int(round(30.5 + 5.0 * math.sin(ang)))
        c.put(bx, by - 1, dwood[0])
        c.put(bx, by, cedar[6] if by <= 30 else cedar[4])
        c.put(bx + 1, by, wood[1])
        c.put(bx, by + 1, dwood[0])
    # Braided rawhide gangline hitch loop & forged iron ring at nose tip (x=75..78, y=29..33)
    for dx, dy, col in (
        (75, 30, red[3]), (76, 30, steel[5]), (77, 30, steel[4]),
        (78, 31, steel[2]), (77, 32, steel[3]), (76, 32, steel[1]),
    ):
        c.put(dx, dy, col)

    # 3) Rear Musher Standing Footboards, Handlebar Arch & Steel Snow-Anchor Claw (x=3..18)
    # Rear upright bent-ash handlebar stanchions (far post x=11..13, near post x=6..9)
    for px0, y_top, y_bot, is_near in ((11, 8, 28, False), (6, 11, 39, True)):
        for y in range(y_top, y_bot + 1):
            lean = (y_bot - y) // 7  # slight graceful forward curve
            x = px0 + lean
            c.put(x - 1, y, dwood[0])
            if y <= y_top + 3:
                # Leather-wrapped musher handgrip
                c.put(x, y, red[4] if is_near else red[3])
                c.put(x + 1, y, cha[3])
            else:
                c.put(x, y, cedar[5] if is_near else cedar[3])
                c.put(x + 1, y, fwood[3] if is_near else wood[2])
            c.put(x + 2, y, dwood[0])
    # Top musher handlebar crossbar connecting far & near posts (x=8..15, y=8..12)
    c.line(9, 11, 14, 8, cha[5])
    c.line(9, 12, 14, 9, red[3])
    c.line(9, 13, 14, 10, dwood[0])

    # Forged steel double-pronged snow brake/anchor hooked at rear (x=3..7, y=32..42)
    c.line(5, 32, 3, 40, steel[4])
    c.line(6, 32, 4, 41, steel[1])
    c.put(2, 39, steel[5])
    c.put(5, 41, steel[5])

    # 4) Multi-Layer Lashed Fur-Wrapped Arctic Expedition Cargo Pile (x=14..63, y=9..34)
    # (A) Rear-left Waxed Slate-Blue Canvas Tent Crate + Plush Wolf-Fur Bedroll on Top (x=15..35, y=9..32)
    for y in range(16, 33):
        for x in range(15, 36):
            hn = hnoise(x, y, 210)
            if x in (15, 35) or y in (16, 32):
                c.put(x, y, tile[0])
            elif y < 21:
                # 3/4 top face of waxed expedition tarpaulin pack
                c.put(x, y, tile[5] if hn < 165 else tile[4])
            else:
                # Front canvas side with fold creases
                crease = ((x - 15) % 6 == 0)
                c.put(x, y, tile[2] if crease else (tile[3] if hn < 170 else tile[4]))

    # Thick fluffy grey-and-white Arctic wolf pelt bedroll strapped atop rear pack (x=16..34, y=9..18)
    for y in range(9, 19):
        for x in range(16, 35):
            dx_e = (x - 25.0) / 9.8
            dy_e = (y - 13.5) / 4.8
            d2 = dx_e * dx_e + dy_e * dy_e
            if d2 <= 1.08:
                hn = hnoise(x, y, 215)
                tuft = ((x * 3 + y * 5) % 7 == 0)
                if d2 > 0.80 and not tuft:
                    c.put(x, y, kin[0] if y > 14 else cwhite[1])
                elif x >= 31:
                    # Rolled spiral end of wolf pelt on right face
                    ring = abs(x - 32) + abs(y - 14)
                    c.put(x, y, cha[3] if ring == 1 else white[5])
                elif y <= 12:
                    c.put(x, y, white[6] if hn < 180 else cwhite[5])
                elif y <= 15:
                    c.put(x, y, crm[5] if hn < 155 else kin[4])
                else:
                    c.put(x, y, kin[2] if hn < 165 else crm[3])

    # (B) Center Oiled-Leather & Iron-Bound Oak Provision Chest + Fur Cover (x=33..52, y=12..34)
    for y in range(13, 34):
        for x in range(33, 53):
            hn = hnoise(x, y, 220)
            is_iron = x in (35, 49)
            if x in (33, 52) or y in (13, 33):
                c.put(x, y, dwood[0] if not is_iron else steel[0])
            elif y <= 19:
                # 3/4 domed lid draped with warm brown/cream reindeer hide & snow dust
                if y <= 15 and 37 <= x <= 46 and hn > 95:
                    c.put(x, y, white[6] if y == 14 else cwhite[4])  # drifted snow on chest
                elif is_iron:
                    c.put(x, y, steel[5] if y < 17 else steel[4])
                else:
                    c.put(x, y, cha[6] if hn < 165 else cha[5])
            elif y == 20:
                c.put(x, y, steel[4] if is_iron else dwood[1])  # lid seam
            else:
                if is_iron:
                    c.put(x, y, steel[4] if y % 3 != 0 else steel[5])
                elif 41 <= x <= 44 and 21 <= y <= 24:
                    # Brass padlock hasp plate on chest front
                    c.put(x, y, yel[5] if y == 21 else yel[3])
                else:
                    c.put(x, y, cha[4] if (y % 4 != 0 and hn < 175) else cha[3])

    # (C) Front Waxed Cream Canvas Ration Sack & Seal-Fur Bundle (x=50..64, y=18..33)
    for y in range(18, 34):
        for x in range(50, 65):
            dx_s = (x - 57.0) / 7.5
            dy_s = (y - 25.5) / 7.8
            if dx_s * dx_s + dy_s * dy_s <= 1.0:
                hn = hnoise(x, y, 230)
                if dx_s * dx_s + dy_s * dy_s > 0.76:
                    c.put(x, y, crm[0] if y > 26 else straw[1])
                elif y < 23:
                    c.put(x, y, crm[6] if hn < 170 else white[5])
                elif y < 28:
                    c.put(x, y, crm[4] if hn < 165 else straw[4])
                else:
                    c.put(x, y, crm[2] if hn < 170 else straw[2])

    # Crisscrossing Diamond Hemp & Red-Leather Cargo Tie-Down Ropes (x=17..62, y=13..34)
    for rx_top, rx_bot in ((19, 23), (28, 22), (38, 43), (47, 40), (55, 59)):
        c.line(rx_top, 14 if rx_top < 50 else 19, rx_bot, 34, straw[4])
        c.line(rx_top + 1, 14 if rx_top < 50 else 19, rx_bot + 1, 34, red[2] if rx_top % 2 else cha[2])

    # 5) Signature Expedition Gear: Coiled Rope, Diagonal Steel Snow-Pick & Glowing Brass Lantern!
    # Thick Coiled Hemp Climbing Rope Hung on Left Cargo Pack (cx=25, cy=24, r=5)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d = math.hypot(dx, dy)
            if 1.8 <= d <= 5.0:
                px, py = 25 + dx, 24 + dy
                ring = int(round(d * 1.6)) % 2
                if d > 4.2:
                    c.put(px, py, cha[1])
                elif dy <= 0 and dx <= 1:
                    c.put(px, py, yel[5] if ring == 0 else straw[4])
                else:
                    c.put(px, py, straw[4] if ring == 0 else yel[2])
    # Crimson leather strap buckling the coiled rope at top
    c.vspan(25, 18, 21, red[4])
    c.vspan(26, 18, 21, red[2])

    # Strapped Diagonal Ash & Forged-Steel Mountaineer Snow-Pick / Ice-Axe (x=35..58, y=13..24)
    for i in range(21):
        sx = 35 + i
        sy = 23 - (i * 8) // 20
        c.put(sx, sy - 1, dwood[0])
        c.put(sx, sy, cedar[6] if i % 6 != 3 else red[4])  # ash shaft + leather grip wrap
        c.put(sx, sy + 1, cha[4])
        c.put(sx, sy + 2, dwood[0])
    # Curved forged-steel pick spike & adze blade at head (x=52..59, y=11..20)
    for step in range(9):
        px = 54 + (step - 4) // 2
        py = 11 + step
        c.put(px - 1, py, steel[0])
        c.put(px, py, steel[6] if step < 5 else steel[4])
        c.put(px + 1, py, steel[3] if step < 6 else steel[1])
        c.put(px + 2, py, steel[0])
    c.put(52, 11, steel[6])  # sharp curved ice-pick point!
    c.put(53, 11, steel[5])

    # Curved Iron Front Bracket & Blazing Burnished-Brass Storm Lantern (x=60..69, y=10..24)
    c.vspan(62, 12, 25, steel[1])
    c.hspan(62, 65, 11, steel[3])
    c.put(65, 12, yel[4])  # brass bail ring
    # Brass lantern dome cap (x=63..67, y=13..14), glowing flame glass (y=15..19), brass font base (y=20..21)
    c.hspan(63, 67, 13, yel[2])
    c.hspan(62, 68, 14, yel[5])
    c.put(68, 14, yel[2])
    for ly in range(15, 20):
        c.put(62, ly, yel[1])
        c.put(68, ly, yel[1])
        for lx in range(63, 68):
            dist_f = abs(lx - 65) + abs(ly - 17)
            if dist_f == 0:
                c.put(lx, ly, white[6])  # white-hot wick core
            elif dist_f == 1:
                c.put(lx, ly, org[5])
            elif dist_f == 2:
                c.put(lx, ly, org[4])
            else:
                c.put(lx, ly, org[2])
    c.hspan(62, 68, 20, yel[4])
    c.hspan(63, 67, 21, yel[1])
    # Subtle warm lantern light glints kissed onto front canvas sack
    c.put(60, 19, org[5])
    c.put(61, 20, yel[5])

    # 6) Foreground (South) Curved Bent-Ash & Forged-Steel Runner + Stanchions (drawn last for crisp 3/4 overlap!)
    # 4 vertical ash stanchion posts + rawhide X-lashings from cargo rail (y=34) down to runner (y=41)
    for st_x in (15, 29, 44, 58):
        for y in range(34, 41):
            c.put(st_x - 1, y, dwood[0])
            c.put(st_x, y, cedar[5] if y != 37 else straw[5])
            c.put(st_x + 1, y, cha[4] if y != 37 else red[3])
            c.put(st_x + 2, y, dwood[0])

    # Continuous foreground runner beam curving gracefully upward into gooseneck scroll at x=60..76
    for x in range(4, 76):
        if x <= 58:
            ry = 41
        else:
            t_r = (x - 58) / 17.0
            ry = int(round(41.0 - 12.0 * (t_r ** 1.65)))
        c.put(x, ry - 2, dwood[0])
        c.put(x, ry - 1, cedar[6] if x > 8 else fwood[4])  # sunlit ash runner top
        c.put(x, ry, cha[4])
        c.put(x, ry + 1, steel[5] if x % 6 != 0 else steel[6])  # gleaming steel runner blade!
        c.put(x, ry + 2, steel[1])

    # Curled gooseneck scroll tip where front runner meets brush-bow (x=72..76, y=26..30)
    c.disc(73, 28, 2.1, dwood[0])
    c.disc(73, 28, 1.3, yel[4])

    return c


# =============================================================================
# 3. sn-f18-veh-reindeer-sleigh.png (4x3 = 64x48 px, vehicle)
#    Carved Crimson-and-Spruce Northern Sleigh lined with plush white wolf/sheep
#    pelts & brass bells.
# =============================================================================


def build_reindeer_sleigh(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 48)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    crm = pal["cream"]
    kin = pal["kinari"]
    red = pal["red"]
    maple = pal["maple"]
    org = pal["orange"]
    yel = pal["yellow"]

    # 1) Packed-Snow Contact Shadow & Far (North) Swan-Neck Iron Runner (y=24..45)
    for x in range(5, 58):
        c.put(x, 44, cwhite[0] if 10 < x < 52 else cwhite[1])
        if 9 < x < 51:
            c.put(x, 45, cwhite[2])
            c.put(x, 37, kuro[0])  # deep shadow under sleigh belly

    # Far runner peeking behind sleigh floor & curling at front nose (x=48..59)
    for x in range(8, 58):
        rise = 0 if x <= 46 else int(round(((x - 46) / 11.0) ** 1.7 * 12.0))
        fy = 36 - rise
        c.put(x, fy - 1, steel[0])
        c.put(x, fy, wood[3] if x < 48 else yel[3])
        c.put(x, fy + 1, steel[3])

    # 2) 3/4 Interior Cabin Backwall, Dark-Spruce Floor & Plush White Wolf/Sheep Pelts
    # Sleigh profile helper: top rim y of near side wall from high rear scroll (x=7) to swan dashboard (x=53)
    def sleigh_rim_y(x: int) -> int:
        if x < 18:
            # High swept-back royal backrest crest
            return int(round(10.0 + ((x - 10.0) ** 2) * 0.14))
        if x <= 38:
            # Graceful curved passenger entry dip
            u = (x - 28.0) / 10.0
            return int(round(22.0 - 4.0 * (u * u)))
        # Sweeping high curved front dashboard apron
        u = (x - 38.0) / 15.0
        return int(round(18.0 - 5.5 * math.sin(u * math.pi * 0.78)))

    # Far (North) inner sleigh rim & deep crimson interior wall visible in 3/4 above near side (x=9..51)
    for x in range(9, 52):
        far_top = sleigh_rim_y(x) - 5
        near_top = sleigh_rim_y(x)
        for y in range(max(5, far_top), near_top + 2):
            if y == max(5, far_top):
                c.put(x, y, dwood[0])
            elif y == max(5, far_top) + 1:
                c.put(x, y, cha[6] if x > 38 else white[6])  # sunlit carved spruce dashboard / fur crest
            else:
                c.put(x, y, maple[2] if x > 36 else crm[4])

    # Dark-spruce footwell floor & crimson bench inside passenger well (x=22..43, y=16..24)
    for y in range(16, 25):
        for x in range(25, 43):
            if y < sleigh_rim_y(x):
                c.put(x, y, dwood[2] if x > 33 else red[2])

    # Thick Plush Multi-Tufted White Sheep & Silver-Wolf Pelts Lining Seat & Draping Over Rim!
    # 2-pass fur sculpting: Pass A soft cool-silver fur contour -> Pass B fluffy sunlit white/cream tufts!
    pelt_blobs = [
        (13, 10, 4.5, 3.5), (18, 12, 4.8, 3.8), (15, 16, 5.2, 4.0),
        (21, 17, 5.0, 3.8), (26, 19, 4.8, 3.4), (31, 20, 4.2, 3.0),
        (17, 22, 4.6, 4.2), (23, 23, 4.4, 3.8),
    ]
    for bcx, bcy, rx_p, ry_p in pelt_blobs:
        for dy in range(-int(ry_p) - 1, int(ry_p) + 2):
            for dx in range(-int(rx_p) - 1, int(rx_p) + 2):
                if (dx / rx_p) ** 2 + (dy / ry_p) ** 2 <= 1.05:
                    c.put(bcx + dx, bcy + dy, kin[0] if dy > 0 else cwhite[1])
    for bcx, bcy, rx_p, ry_p in pelt_blobs:
        for dy in range(-int(ry_p), int(ry_p) + 1):
            for dx in range(-int(rx_p), int(rx_p) + 1):
                d2 = (dx / rx_p) ** 2 + (dy / ry_p) ** 2
                if d2 <= 0.78:
                    px, py = bcx + dx, bcy + dy
                    hn = hnoise(px, py, 310)
                    if dy < -1 or (dx < 0 and dy <= 0):
                        c.put(px, py, white[6] if hn < 185 else cwhite[5])
                    elif dy <= 1:
                        c.put(px, py, crm[6] if hn < 165 else white[4])
                    else:
                        c.put(px, py, kin[3] if hn < 160 else crm[4])

    # 3) Carved Crimson-Lacquer & Dark-Spruce Curved Sleigh Body Hull (x=6..55, y=9..36)
    for x in range(6, 55):
        top_y = sleigh_rim_y(x)
        if x < 14:
            bot_y = 35 - (14 - x) * 2
        elif x > 43:
            bot_y = 35 - int(round(((x - 43) / 11.0) ** 1.45 * 11.0))
        else:
            bot_y = 35

        start_y = max(top_y, 26) if (15 <= x <= 25) else top_y
        for y in range(start_y, bot_y + 1):
            hn = hnoise(x, y, 325)
            rel_v = (y - top_y) / max(1, bot_y - top_y)
            if x in (6, 54) or y == bot_y:
                c.put(x, y, dwood[0])
            elif y == top_y:
                c.put(x, y, dwood[1])
            elif y == top_y + 1:
                c.put(x, y, white[6] if x <= 12 else (yel[4] if x % 5 == 0 else cha[6]))
            elif y == bot_y - 1:
                c.put(x, y, wood[2] if hn < 165 else dwood[3])
            elif abs(y - (bot_y - 4)) == 0 and 13 < x < 48:
                c.put(x, y, yel[4] if (x % 3 != 0) else cha[4])
            else:
                # Deep sculpted crimson lacquer side panels with carved gilded diamond relief
                d_manhattan = abs(((x - 16) % 10) - 5) + abs(y - (top_y + 5))
                if 16 <= x <= 46 and y < bot_y - 5 and d_manhattan == 2:
                    c.put(x, y, yel[4] if rel_v < 0.55 else cha[5])
                elif 16 <= x <= 46 and y < bot_y - 5 and d_manhattan < 2:
                    c.put(x, y, maple[3] if d_manhattan == 1 else yel[5])
                elif rel_v < 0.38:
                    c.put(x, y, red[4] if hn < 175 else red[5])
                elif rel_v < 0.72:
                    c.put(x, y, red[3] if hn < 165 else maple[4])
                else:
                    c.put(x, y, maple[2] if hn < 175 else red[1])

    # Re-touch hanging wolf-fur tufts overlapping cleanly onto top of crimson panel (x=15..26, y=24..27)
    for tx, ty_f in ((15, 25), (18, 26), (21, 26), (24, 25)):
        c.put(tx, ty_f - 1, white[6])
        c.put(tx, ty_f, crm[5])
        c.put(tx + 1, ty_f, kin[3])
        c.put(tx, ty_f + 1, maple[1])  # soft contact shadow of fur tuft on crimson lacquer!

    # 4) Foreground Swan-Scroll Forged Iron & Dark-Spruce Runner + Ornate S-Struts (x=3..61, y=18..43)
    # Forged iron S-scroll struts supporting sleigh body above runner at x=15, 29, 43
    for st_x in (15, 29, 43):
        for y in range(35, 42):
            off = 1 if y in (36, 37) else (-1 if y in (39, 40) else 0)
            c.put(st_x + off - 1, y, steel[0])
            c.put(st_x + off, y, steel[5] if y < 39 else steel[4])
            c.put(st_x + off + 1, y, steel[2])
            c.put(st_x + off + 2, y, steel[0])
        c.put(st_x, 38, yel[4])  # brass central strut rivet

    # Continuous foreground spruce-and-steel runner with rear heel curl (x=3..8) & high front swan scroll (x=45..60)
    for x in range(4, 59):
        if x < 9:
            ry = 42 - (9 - x)
        elif x <= 44:
            ry = 42
        else:
            t_s = (x - 44) / 14.0
            ry = int(round(42.0 - 18.0 * (t_s ** 1.55)))
        c.put(x, ry - 2, dwood[0])
        c.put(x, ry - 1, cha[5] if 8 <= x <= 52 else yel[4])
        c.put(x, ry, wood[2])
        c.put(x, ry + 1, steel[6] if x % 7 != 0 else steel[4])
        c.put(x, ry + 2, steel[1])

    #Tight gilded swan-neck scroll finial at prow tip (cx=56, cy=21) + carved spruce reindeer hitch bar (x=54..62)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            r = math.hypot(dx, dy)
            if r <= 2.9:
                px, py = 56 + dx, 21 + dy
                if r > 2.0:
                    c.put(px, py, dwood[0])
                elif r <= 1.0:
                    c.put(px, py, red[4])
                else:
                    c.put(px, py, yel[5] if dy <= 0 else yel[3])
    # Reindeer harness shaft socket extending forward at x=55..62, y=28..32
    c.line(53, 30, 61, 28, cedar[5])
    c.line(53, 31, 61, 29, wood[2])
    c.line(53, 32, 61, 30, dwood[0])
    c.put(62, 28, yel[5])  # brass hitch ring

    # 5) Gleaming Burnished Brass Sleigh Bells Along Side Strap & Under Front Swan Scroll!
    for bx in (15, 22, 29, 36, 43, 49):
        by = sleigh_rim_y(bx) + 3
        if by >= 26 or not (15 <= bx <= 25):
            c.put(bx, by - 1, yel[2])
            c.put(bx - 1, by, yel[4])
            c.put(bx, by, yel[5])      # bright brass bell specular
            c.put(bx + 1, by, org[3])
            c.put(bx, by + 1, dwood[0])  # bell clapper slit
    # Large twin brass chime bells dangling beneath front swan scroll (x=53, 57, y=24..27)
    for bcx, bcy in ((53, 25), (57, 25)):
        c.put(bcx, bcy - 1, red[4])  # crimson ribbon mount
        for dy in (0, 1):
            c.put(bcx - 1, bcy + dy, yel[4] if dy == 0 else org[3])
            c.put(bcx, bcy + dy, white[6] if dy == 0 else yel[4])
            c.put(bcx + 1, bcy + dy, yel[2])
        c.put(bcx, bcy + 2, dwood[0])

    # Carved Brass & Amber Side Coach-Lamp Mounted at Dashboard Shoulder (x=47..51, y=13..18)
    c.hspan(48, 50, 13, yel[2])
    c.hspan(47, 51, 14, yel[5])
    for ly in (15, 16):
        c.put(47, ly, dwood[0])
        c.put(48, ly, org[5])
        c.put(49, ly, white[6] if ly == 15 else yel[5])
        c.put(50, ly, org[4])
        c.put(51, ly, dwood[0])
    c.hspan(48, 50, 17, yel[3])

    return c


# =============================================================================
# 4. sn-f18-str-fjord-stone-bridge-h.png (6x3 = 96x48 px, structure)
#    Snow-Capped Fjord Granite Arch Bridge (horizontal: snow-dusted top/bottom
#    parapets + icicles at ry=0, 2, passable low-contrast cobbled deck at ry=1).
# =============================================================================


def build_fjord_stone_bridge_h(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(96, 48)
    stone = pal["stone"]
    flag = pal["flagstone"]
    lane = pal["lane"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    glass = pal["glass"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    crm = pal["cream"]

    def camber(x: int) -> int:
        # Gentle 2px upward arch crown toward x=48
        u = (x - 47.5) / 47.5
        return -int(round(2.0 * (1.0 - u * u)))

    # Helper to hang sharp glistening glacier-blue icicle spikes
    def draw_icicle(ix: int, y_start: int, length: int) -> None:
        for k in range(length):
            py = y_start + k
            if py >= 48:
                break
            if k == 0:
                c.put(ix - 1, py, cwhite[3])
                c.put(ix, py, white[6])
                c.put(ix + 1, py, glass[4])
            elif k < length // 2:
                c.put(ix, py, white[6] if k == 1 else glass[6])
                c.put(ix + 1, py, glass[3])
            elif k < length - 1:
                c.put(ix, py, glass[5])
            else:
                c.put(ix, py, glass[4])  # sharp crystalline tip

    # 1) North Granite Parapet Wall + Sculpted Snow Cap + Outer/Inner Icicles (ry=0, y=0..15)
    for x in range(96):
        sh = camber(x)
        top_snow = 4 + sh + (1 if ((x // 7) % 2 == 1 and x not in range(43, 53)) else 0)
        wall_bot = 15  # strictly stays inside ry=0 so ry=1 (y=16..31) is 100% clear walkable deck!

        for y in range(max(1, top_snow - 1), wall_bot + 1):
            hn = hnoise(x, y, 405)
            if y == max(1, top_snow - 1):
                c.put(x, y, cwhite[1])  # soft snow-sky contour (never black!)
            elif y <= top_snow + 2:
                # Plump 3/4 snowdrift cushion piled atop north granite coping
                c.put(x, y, white[6] if y <= top_snow + 1 else (white[5] if hn < 170 else cwhite[4]))
            elif y == top_snow + 3:
                # Underside blue snow lip overhanging stone coping
                c.put(x, y, cwhite[3] if (x % 5 != 0) else stone[4])
            elif y == wall_bot:
                # Crisp curb joint where north parapet meets cobbled deck
                c.put(x, y, stone[1])
            else:
                # Coursed fjord granite ashlar inner parapet face (y = top_snow+4 .. 14)
                course = (y - 7) // 3
                mortar_h = ((y - 7) % 3 == 0)
                mortar_v = ((x + course * 6) % 12 == 0)
                if mortar_h or mortar_v:
                    c.put(x, y, stone[1])
                else:
                    c.put(x, y, stone[3] if hn < 160 else (stone[4] if hn < 220 else flag[3]))

    # Carved Granite Pier Bollards on North Parapet (x=2..10, x=44..51, x=85..93)
    for px0, px1, py_top in ((2, 10, 2), (44, 51, 0), (85, 93, 2)):
        for y in range(py_top, 16):
            for x in range(px0, px1 + 1):
                if x in (px0, px1) or y == py_top:
                    c.put(x, y, cwhite[1] if y <= py_top + 3 else stone[0])
                elif y <= py_top + 3:
                    # Snow-crowned bollard cap
                    c.put(x, y, white[6] if y <= py_top + 2 else cwhite[4])
                elif y == py_top + 4:
                    c.put(x, y, stone[5] if x < (px0 + px1) // 2 else stone[3])
                else:
                    # Vertical carved Nordic interlace groove on granite pier
                    mid = (px0 + px1) // 2
                    if x == mid and y % 2 == 0:
                        c.put(x, y, stone[1])
                    else:
                        c.put(x, y, stone[4] if x <= mid else stone[2])

    # Small frost icicles dripping down north parapet coping onto inner wall (staying inside y<=14)
    for ix, ilen in ((15, 4), (24, 3), (35, 5), (58, 4), (69, 5), (79, 3)):
        draw_icicle(ix, 8 + camber(ix), ilen)

    # 2) Passable 3/4 Cobbled Fjord Granite Deck (ry=1, y=16..31) — Low-Contrast Beodeul Standard!
    for y in range(16, 32):
        for x in range(96):
            hn = hnoise(x, y, 420)
            if y == 16:
                # Subtle frost-kissed north gutter along parapet base
                c.put(x, y, cwhite[3] if (x + hn) % 6 == 0 else lane[1])
            elif y == 31:
                # South curb shadow line before south parapet
                c.put(x, y, lane[0])
            else:
                # Staggered 8x4 Beodeul-scale granite cobbles using low-contrast `lane[0..5]`
                row_idx = (y - 17) // 4
                in_row = (y - 17) % 4
                brick_x = (x + (row_idx % 2) * 4) % 8
                if in_row == 0 or brick_x == 0:
                    # Subtle low-contrast mortar joint (never harsh black/white!)
                    col = lane[1] if hn < 180 else lane[0]
                elif in_row == 1 and brick_x in (1, 2, 3):
                    col = lane[5] if hn < 150 else lane[4]
                else:
                    col = lane[3] if hn < 145 else (lane[4] if hn < 215 else lane[2])
                # Occasional tiny drifted snow fleck only right against north/south gutters (y=17 or y=30)
                if y in (17, 30) and (x * 5 + y) % 13 == 0:
                    col = crm[3]
                c.put(x, y, col)

    # 3) South Foreground Snow-Capped Parapet, Granite Voussoir Arch & Chasm Icicles (ry=2, y=32..47)
    # Note: Keep y<=31 untouched so ry=1 stays 100% low-contrast walkable cobbled road!
    for x in range(96):
        # Arch intrados curve across central fjord channel (x=15..80)
        if 15 <= x <= 80:
            u_a = (x - 47.5) / 33.0
            arch_ceil_y = int(round(40.0 + 7.5 * (u_a * u_a)))  # y=40 at keystone crown, y=47 at springings
        else:
            arch_ceil_y = 48  # solid granite abutment piers on banks (x=0..14 and x=81..95)

        for y in range(32, 48):
            hn = hnoise(x, y, 440)
            if y >= arch_ceil_y:
                # Deep dark-blue fjord water/chasm shadow beneath stone arch!
                if y == arch_ceil_y:
                    c.put(x, y, stone[0])
                elif y <= 45:
                    c.put(x, y, kuro[0] if hn < 190 else glass[0])
                else:
                    # Frozen fjord ice/water glint under bridge span
                    c.put(x, y, glass[2] if (x + y) % 7 == 0 else glass[0])
                continue

            # Foreground south parapet snow cap (y=32..35)
            snow_dip = 1 if ((x // 8) % 2 == 1) else 0
            if y == 32:
                c.put(x, y, cwhite[2])
            elif y <= 34 + snow_dip:
                c.put(x, y, white[6] if y <= 33 else (white[5] if hn < 175 else cwhite[4]))
            elif y == 35 + snow_dip:
                c.put(x, y, cwhite[3] if hn < 170 else stone[5])
            elif 15 <= x <= 80 and y >= arch_ceil_y - 3:
                # Radial wedge voussoir arch stones + proud central keystone (x=45..50)
                if 45 <= x <= 50:
                    c.put(x, y, stone[5] if x <= 47 else stone[3])
                else:
                    joint = ((x - 15) % 5 == 0)
                    c.put(x, y, stone[1] if joint else (stone[4] if y == arch_ceil_y - 3 else stone[3]))
            else:
                # Heavy coursed fjord granite spandrel & abutment masonry
                course = (y - 35) // 4
                if (y - 35) % 4 == 0 or ((x + course * 5) % 10 == 0):
                    c.put(x, y, stone[1])
                elif x < 15 or x > 80:
                    c.put(x, y, stone[3] if hn < 165 else flag[2])
                else:
                    c.put(x, y, stone[4] if hn < 155 else stone[2])

    # Foreground Carved Granite Pier Bollards on South Parapet (x=2..10, x=44..51, x=85..93)
    for px0, px1 in ((2, 10), (44, 51), (85, 93)):
        mid = (px0 + px1) // 2
        y_end = 41 if px0 == 44 else 47
        for y in range(32, y_end + 1):
            for x in range(px0, px1 + 1):
                if x in (px0, px1) or y == y_end:
                    c.put(x, y, stone[0] if y > 34 else cwhite[1])
                elif y <= 34:
                    c.put(x, y, white[6] if y == 32 else cwhite[5])
                elif x == mid and y in (37, 38, 39):
                    # Forged iron mooring/ice ring bolt on pier front
                    c.put(x, y, steel[5] if y == 37 else steel[2])
                else:
                    c.put(x, y, stone[5] if x < mid else (stone[3] if x == mid else stone[2]))

    # Sculpted Stepped Granite Cutwater Buttresses on Left & Right Bank Piers (x=10..15, 80..85, y=38..47)
    for bx0, bx1, lean_dir in ((10, 15, -1), (80, 85, 1)):
        for y in range(38, 48):
            for x in range(bx0, bx1 + 1):
                if y in (38, 47) or x in (bx0, bx1):
                    c.put(x, y, stone[0])
                elif y == 39:
                    c.put(x, y, white[5] if (x + y) % 2 == 0 else cwhite[3])  # snow shelf on cutwater
                else:
                    lit = (x <= (bx0 + bx1) // 2) if lean_dir < 0 else (x < (bx0 + bx1) // 2)
                    c.put(x, y, stone[4] if lit else flag[2])

    # Carved Nordic Shield-Boss Keystone Medallion at Crown of Granite Arch (x=45..50, y=36..41)
    for y in range(36, 42):
        for x in range(45, 51):
            if x in (45, 50) or y in (36, 41):
                c.put(x, y, stone[1])
            elif x in (47, 48) and y in (38, 39):
                c.put(x, y, steel[5] if y == 38 else steel[3])  # iron boss on keystone
            else:
                c.put(x, y, stone[5] if x <= 47 else stone[3])

    # Rich Curtain of Glistening Glacier Icicles Hanging from South Parapet & Arch Intrados (ry=2)
    parapet_icicles = [
        (13, 35, 7), (19, 36, 5), (26, 35, 6), (33, 36, 5), (39, 35, 6),
        (55, 35, 6), (62, 36, 5), (69, 35, 6), (76, 36, 5), (82, 35, 7),
    ]
    for ix, iy, ilen in parapet_icicles:
        draw_icicle(ix, iy, ilen)
    # Shorter icicles hanging directly beneath the central stone arch keystone into the dark chasm!
    for ix, iy, ilen in ((36, 41, 5), (42, 40, 5), (48, 41, 5), (53, 40, 4), (59, 41, 5)):
        draw_icicle(ix, iy, ilen)

    return c


# =============================================================================
# 5. sn-f18-str-nordic-fort-gate.png (6x5 = 96x80 px, structure)
#    Heavy Snow-Capped Spruce Log & Iron-Banded Clan Fortress Gatehouse with
#    twin horn braziers & walkable 2x2 central archway (x=32..63, y=48..79).
# =============================================================================


def build_nordic_fort_gate(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(96, 80)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    straw = pal["straw"]
    stone = pal["stone"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    glass = pal["glass"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    crm = pal["cream"]
    red = pal["red"]
    org = pal["orange"]
    yel = pal["yellow"]
    blue = pal["blue"]

    # 1) Twin Flank Log-Bastion Towers (Left: x=2..31, Right: x=64..93, y=8..78)
    # Central 2x2 tile archway (rx=2..3, ry=3..4 -> x=32..63, y=48..79) stays 100% open & walkable!
    for side_idx, (tx0, tx1) in enumerate(((2, 31), (64, 93))):
        seed_t = 500 + side_idx * 50

        # Cold ground contact shadow under each bastion base (strictly outside x=32..63!)
        sx_min = 0 if side_idx == 0 else 64
        sx_max = 31 if side_idx == 0 else 95
        for sx in range(sx_min, sx_max + 1):
            c.put(sx, 77, kuro[0])
            c.put(sx, 78, kuro[1])
            if 2 <= sx <= 30 or 65 <= sx <= 93:
                c.put(sx, 79, cwhite[0])

        # Heavy Fjord Granite Ashlar Plinth Foundation (y=64..76) + Banked Base Snowdrifts
        for y in range(64, 77):
            for x in range(tx0, tx1 + 1):
                hn = hnoise(x, y, seed_t + 1)
                if x in (tx0, tx1) or y in (64, 76):
                    c.put(x, y, stone[0])
                elif y == 65:
                    c.put(x, y, stone[5] if x < (tx0 + tx1) // 2 else stone[4])
                else:
                    course = (y - 65) // 4
                    joint = ((y - 65) % 4 == 0) or ((x + course * 6) % 9 == 0)
                    c.put(x, y, stone[1] if joint else (stone[3] if hn < 165 else stone[4]))

        # Banked wind-drifted snow against granite plinth (y=72..77)
        for x in range(tx0, tx1 + 1):
            drift_h = 2 + int(round(1.4 * math.sin((x - tx0) * 0.28 + side_idx)))
            for y in range(77 - drift_h, 78):
                c.put(x, y, white[6] if y == 77 - drift_h else (cwhite[4] if y < 77 else cwhite[2]))

        # Stacked Horizontal Saddle-Notched Dark-Spruce Fortress Logs (y=24..64, 5px log courses)
        for y in range(24, 65):
            log_idx = (y - 24) // 5
            in_log = (y - 24) % 5
            for x in range(tx0 + 1, tx1):
                hn = hnoise(x, y, seed_t + 2)
                if x in (tx0 + 1, tx1 - 1):
                    c.put(x, y, dwood[0])
                elif in_log == 0:
                    c.put(x, y, dwood[0])  # deep shadow chink between round logs
                elif in_log == 1:
                    c.put(x, y, wood[4] if hn < 165 else fwood[3])  # sunlit upper log curve
                elif in_log in (2, 3):
                    c.put(x, y, wood[3] if (hn < 160 and in_log == 2) else wood[2])
                else:
                    c.put(x, y, dwood[2])

            # Protruding circular cross-cut saddle-notched log ends at bastion corners!
            if in_log in (1, 2, 3, 4):
                for end_cx in (tx0 + 2, tx1 - 2):
                    for dx in range(-2, 3):
                        px = end_cx + dx
                        if sx_min <= px <= sx_max:
                            if abs(dx) == 2 or in_log in (1, 4):
                                c.put(px, y, dwood[0])
                            else:
                                c.put(px, y, cedar[5] if (dx == 0 and in_log == 2) else fwood[4])

        # Heavy Vertical Forged-Iron Bastion Strap Bands + Steel Rivets
        for strap_x in (tx0 + 6, tx1 - 6):
            for y in range(25, 65):
                c.put(strap_x - 1, y, steel[0])
                c.put(strap_x, y, steel[5] if y % 5 == 2 else steel[3])
                c.put(strap_x + 1, y, steel[2])
                c.put(strap_x + 2, y, steel[0])

        # Narrow Defensive Bastion Embrasure Slit (centered on each tower at y=33..41)
        mid_t = (tx0 + tx1) // 2
        for y in range(33, 42):
            c.hspan(mid_t - 2, mid_t + 2, y, dwood[0])
            c.hspan(mid_t - 1, mid_t + 1, y, kuro[0])
        c.hspan(mid_t - 3, mid_t + 3, 32, steel[4])  # iron lintel over arrow slit
        c.hspan(mid_t - 3, mid_t + 3, 42, white[5])  # snow on embrasure sill

        # Sharpened Rooftop Palisade Battlements & Snow-Blanketed Bastion Roof (y=7..25)
        for p_idx in range(5):
            px0_s = tx0 + 1 + p_idx * 6
            px1_s = min(tx1 - 1, px0_s + 5)
            yt_s = 7 if p_idx % 2 == 1 else 9
            mc = (px0_s + px1_s) // 2
            for y in range(yt_s, 25):
                for x in range(px0_s, px1_s + 1):
                    if y < yt_s + 5:
                        # Crisp soft-outlined snow-capped sharpened stake merlon
                        half = max(0, (y - yt_s) // 2 + 1)
                        if abs(x - mc) == half or y == yt_s:
                            c.put(x, y, cwhite[1] if y <= yt_s + 2 else dwood[0])
                        elif abs(x - mc) < half:
                            c.put(x, y, white[6] if y <= yt_s + 2 else (cedar[5] if x <= mc else wood[2]))
                    elif y == 12:
                        c.put(x, y, cwhite[1] if c.get(x, y - 1)[3] == 0 else white[6])
                    elif y <= 17:
                        c.put(x, y, white[6] if y <= 14 else cwhite[4])
                    else:
                        c.put(x, y, white[5] if y == 23 else (wood[3] if (x + y) % 3 else dwood[2]))
        c.vspan(tx0, 12, 24, dwood[0])
        c.vspan(tx1, 12, 24, dwood[0])
        # Bastion eave icicles
        for ix in (tx0 + 5, tx0 + 13, tx0 + 22):
            for k in range(4):
                c.put(ix, 24 + k, white[6] if k == 0 else glass[5 - min(2, k)])

    # 2) Overhead Fortified Gatehouse Gallery, Steep Snow-Capped Stave Gable & Portcullis (x=21..74, y=0..47)
    # Steeply pitched Nordic stave gable roof (apex at x=47..48, y=2, eaves at x=21..74, y=21)
    for y in range(2, 22):
        half_span = int(round(3.0 + (y - 2) * 1.28))
        lx, rx = 48 - half_span, 47 + half_span
        for x in range(lx, rx + 1):
            hn = hnoise(x, y, 560)
            dist_edge = min(x - lx, rx - x)
            if dist_edge == 0:
                # Carved dark-spruce & bronze gable bargeboards framing snow roof
                c.put(x, y, dwood[0])
            elif dist_edge <= 2:
                c.put(x, y, cha[6] if x < 48 else cha[4])
            elif y >= 19:
                # Overhanging snow cornice lip along gatehouse eave
                c.put(x, y, white[6] if y == 19 else cwhite[3])
            else:
                # Deep sculpted snow blanket with subtle spruce-shingle courses peeking near ridge
                if y < 8 and abs(x - 47.5) < 3.5 and y % 2 == 1:
                    c.put(x, y, wood[3])
                elif x < 48:
                    c.put(x, y, white[6] if hn < 195 else cwhite[5])
                else:
                    c.put(x, y, white[5] if hn < 165 else cwhite[4])

    # Crossed Carved Dragon-Crest Finials at Gatehouse Gable Peak (x=42..53, y=0..6)
    for side in (-1, 1):
        for k in range(6):
            fx = 47 + (1 if side > 0 else 0) + side * k
            fy = 5 - k
            c.put(fx, fy, yel[5] if k >= 3 else cha[6])
            c.put(fx, fy + 1, dwood[0])
            if k == 5:
                c.put(fx + side, fy, org[5])  # carved dragon snout tip

    # Gatehouse Watch-Gallery Timber Wall + Mounted Clan Shields (x=26..69, y=22..35)
    for y in range(22, 36):
        for x in range(26, 70):
            hn = hnoise(x, y, 570)
            if x in (26, 69) or y in (22, 35):
                c.put(x, y, dwood[0])
            elif y in (23, 34):
                # Horizontal forged-iron tie beams across gatehouse gallery
                c.put(x, y, steel[5] if x % 6 == 0 else steel[3])
            elif 26 <= y <= 31 and x in (43, 44, 51, 52):
                # Twin watchman murder-holes / arrow loops above gate
                c.put(x, y, kuro[0])
            else:
                c.put(x, y, wood[3] if (y % 4 == 1 and hn < 170) else wood[2])

    # Icicles hanging from gatehouse eave (y=21..26) + Two Painted Clan Shields at x=35 & x=60, y=28
    for ix, ilen in ((29, 4), (39, 5), (48, 4), (56, 5), (66, 4)):
        for k in range(ilen):
            c.put(ix, 21 + k, white[6] if k == 0 else glass[5 if k < 3 else 4])
    for sh_x, col_hi, col_lo in ((35, red[4], crm[5]), (60, blue[4], white[5])):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                d = math.hypot(dx, dy)
                if d <= 4.2:
                    if d > 3.2:
                        c.put(sh_x + dx, 29 + dy, steel[2])
                    elif d <= 1.3:
                        c.put(sh_x + dx, 29 + dy, steel[6])
                    else:
                        c.put(sh_x + dx, 29 + dy, col_hi if (dx * dy >= 0) else col_lo)

    # Massive Iron-Banded Archway Lintel, Curved Timber Spandrels & Raised Portcullis Teeth (y=36..47)
    # Every pixel of overhead arch & portcullis stops strictly at y <= 47 so y=48..79 (ry=3,4) is 100% clear!
    for y in range(36, 48):
        for x in range(28, 68):
            # Arch opening curve rises from y=47 at jambs (x=32, 63) up to y=41 at crown (x=47..48)
            if 32 <= x <= 63:
                u_g = (x - 47.5) / 16.0
                arch_open_y = int(round(41.0 + 6.5 * (u_g * u_g)))
            else:
                arch_open_y = 48

            if y < arch_open_y:
                if y in (36, 40) or x in (28, 31, 64, 67):
                    c.put(x, y, steel[0] if y == 36 else steel[3])
                elif y in (37, 38):
                    c.put(x, y, cha[5] if x % 8 != 0 else steel[5])
                else:
                    c.put(x, y, wood[2] if y < arch_open_y - 1 else dwood[0])
            elif 33 <= x <= 62 and (x - 34) % 5 in (0, 1) and y <= min(47, arch_open_y + 4):
                # Heavy forged-iron portcullis spikes poised in the upper arch!
                is_tip = y == min(47, arch_open_y + 4)
                c.put(x, y, steel[5] if (x - 34) % 5 == 0 and not is_tip else steel[1])

    # Hinged Open Iron-Studded Inner Gate Jambs inside rx=1 (x=28..31) & rx=4 (x=64..67), y=48..75
    for jx0, jx1 in ((28, 31), (64, 67)):
        for y in range(48, 76):
            for x in range(jx0, jx1 + 1):
                if x in (jx0, jx1) or y == 75:
                    c.put(x, y, dwood[0])
                elif y in (52, 62, 71):
                    c.put(x, y, steel[4])  # heavy iron hinge bands
                else:
                    c.put(x, y, wood[2] if x == jx0 + 1 else dwood[2])

    # 3) Twin Blazing Curved-Horn Clan Braziers Flanking the Open Archway!
    # Left brazier centered at x=22 (inside rx=1), Right brazier centered at x=73 (inside rx=4), y=45..74
    for bcx in (22, 73):
        # Forged iron tripod pedestal standing on snow-dusted plinth (y=60..74)
        for leg_dx in (-3, 0, 3):
            c.line(bcx + leg_dx // 2, 60, bcx + leg_dx, 73, steel[2] if leg_dx <= 0 else steel[0])
            c.put(bcx + leg_dx, 73, steel[4])
        c.hspan(bcx - 3, bcx + 3, 66, steel[3])  # tripod iron ring stretcher

        # Sweeping Twin Pale Ox/Ram Horns Mounting Each Hammered-Iron Fire Bowl!
        for h_dir in (-1, 1):
            for pass_h in (0, 1):
                for step in range(12):
                    t_h = step / 11.0
                    hx = int(round(bcx + h_dir * (4.0 + 5.2 * t_h)))
                    hy = int(round(58.0 - 8.5 * (t_h ** 1.45)))
                    if 0 <= hx < 32 or 64 <= hx < 96:
                        if pass_h == 0:
                            for dy_h in (-1, 0, 1):
                                c.put(hx, hy + dy_h, straw[0])
                        elif step < 3:
                            c.put(hx, hy, yel[5])  # gilded bronze horn collar
                        else:
                            c.put(hx, hy, white[6] if step > 7 else crm[6])
                            if step < 8:
                                c.put(hx - h_dir, hy, crm[4])

        # Wide Hammered-Iron Fire Bowl (x = bcx-5 .. bcx+5, y=56..60)
        for y in range(56, 61):
            hw = 5 if y <= 58 else (4 if y == 59 else 2)
            for dx in range(-hw, hw + 1):
                px = bcx + dx
                if abs(dx) == hw or y == 60:
                    c.put(px, y, steel[0])
                elif y == 56:
                    # Bed of glowing red-orange embers inside bowl rim
                    c.put(px, y, org[5] if abs(dx) <= 2 else red[4])
                elif y == 57:
                    c.put(px, y, steel[5] if dx < 0 else steel[3])
                else:
                    c.put(px, y, steel[3] if dx < 0 else steel[1])

        # Roaring Multi-Tongue Clan Watch-Fire Leaping Above Bowl (y=45..55)
        flame_rows = [
            (55, -4, 4), (54, -4, 4), (53, -3, 4), (52, -3, 3), (51, -3, 3),
            (50, -2, 3), (49, -2, 2), (48, -2, 1), (47, -1, 1), (46, -1, 0), (45, 0, 0),
        ]
        for fy, dx0, dx1 in flame_rows:
            for dx in range(dx0, dx1 + 1):
                px = bcx + dx
                core_d = abs(dx) + max(0, 52 - fy) // 2
                if core_d == 0 and fy >= 51:
                    c.put(px, fy, white[6])
                elif core_d <= 1 and fy >= 49:
                    c.put(px, fy, yel[5])
                elif core_d <= 2:
                    c.put(px, fy, org[5] if fy >= 49 else org[4])
                else:
                    c.put(px, fy, red[4] if fy >= 51 else org[3])
        # Floating bright ember sparks above fire
        c.put(bcx - 2, 44, org[5])
        c.put(bcx + 2, 46, yel[5])

    # Final safety guarantee: central 2x2 tile archway (rx=2..3, ry=3..4 -> x=32..63, y=48..79) is 100% transparent!
    for y in range(48, 80):
        for x in range(32, 64):
            c.clear_px(x, y)

    return c


# =============================================================================
# 6. sn-f18-str-snow-palisade-wall-h.png (4x2 = 64x32 px, structure)
#    Horizontally Seamless (x=0..63 wrap) Snow-Drifted Sharpened Spruce Timber
#    Palisade Wall with forged iron bindings & frost icicles.
# =============================================================================


def build_snow_palisade_wall_h(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    stone = pal["stone"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    glass = pal["glass"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    straw = pal["straw"]

    def put_wrap(x: int, y: int, col: RGBA) -> None:
        if 0 <= y < 32:
            c.put(x % 64, y, col)

    # 1) Dark Spruce Backing Chink Screen Behind Stake Gaps (y=7..26, periodic mod 64)
    for x in range(64):
        for y in range(7, 27):
            c.put(x, y, dwood[0] if y in (7, 26) else dwood[1])

    # 2) 8 Modular Sharpened 3/4 Dark-Spruce Timber Stakes (s=0..7, each 8px wide: x = s*8 .. s*8+7)
    # Periodic height & wood-ramp pattern (period 4 repeated twice -> seamless across x=63 -> x=0!)
    tip_ys = [2, 4, 1, 3, 2, 4, 1, 3]
    cone_hs = [7, 6, 7, 6, 7, 6, 7, 6]
    bark_ramps = [wood, fwood, wood, cedar, wood, fwood, wood, cedar]

    for s in range(8):
        x0 = s * 8
        x1 = x0 + 7
        cx_s = x0 + 3.5
        yt = tip_ys[s]
        ch = cone_hs[s]
        bark = bark_ramps[s]
        seed = 610 + (s % 4)  # periodic seed mod 4 reinforces crisp modular harmony!

        # (A) Sharpened 3/4 Conical Axe-Hewn Sapwood Point (y = yt .. yt + ch - 1)
        for y in range(yt, yt + ch):
            frac = (y - yt + 1) / ch
            half_w = max(0.7, 3.6 * frac)
            lx = max(x0, int(round(cx_s - half_w)))
            rx = min(x1, int(round(cx_s + half_w)))
            for x in range(lx, rx + 1):
                hn = hnoise(x % 32, y, seed)
                if y == yt or x in (lx, rx):
                    c.put(x, y, dwood[0] if x == rx else wood[1])
                elif x < cx_s - 0.4:
                    # Sunlit top-left pale spruce sapwood facet + rime snow on upper shoulder
                    if y <= yt + 2:
                        c.put(x, y, white[6])
                    else:
                        c.put(x, y, cedar[6] if hn < 180 else straw[5])
                elif x < cx_s + 0.8:
                    c.put(x, y, straw[4] if hn < 170 else cedar[4])
                else:
                    c.put(x, y, cedar[3] if hn < 165 else wood[3])

        # Sculpted fresh snow cap perched on stake shoulder / V-notch (y = yt + ch - 2 .. yt + ch + 1)
        y_collar = yt + ch
        for dx_s in (1, 2, 3, 4):
            c.put(x0 + dx_s, y_collar - 1, white[6] if dx_s <= 3 else cwhite[4])
            if dx_s in (2, 3):
                c.put(x0 + dx_s, y_collar, cwhite[4] if dx_s == 2 else cwhite[3])

        # (B) Cylindrical Rough-Barked Dark-Spruce Log Shaft (y = y_collar .. 27)
        knot_y = 16 if (s % 2 == 0) else 17
        for y in range(y_collar, 28):
            for x in range(x0, x1 + 1):
                if y == y_collar and (x - x0) in (2, 3):
                    continue  # preserve overhanging snow tuft!
                hn = hnoise(x % 32, y, seed + 20)
                dx = x - x0
                if dx == 0:
                    c.put(x, y, dwood[1])
                elif dx == 7:
                    c.put(x, y, dwood[0])
                elif y == y_collar:
                    c.put(x, y, cedar[4] if dx <= 3 else bark[2])
                elif y == knot_y and dx in (3, 4) and (s % 4 in (0, 2)):
                    # Spruce branch knot whorl
                    c.put(x, y, dwood[1] if dx == 4 else bark[4])
                else:
                    fissure = (dx in (2, 5) and hn < 54)
                    if fissure:
                        col = dwood[2] if dx <= 3 else dwood[1]
                    elif dx in (1, 2):
                        col = bark[4] if hn < 170 else bark[5]
                    elif dx in (3, 4):
                        col = bark[3] if hn < 165 else bark[2]
                    else:
                        col = bark[1] if hn < 175 else dwood[2]
                    c.put(x, y, col)

    # Forged-Iron Spike Caps on Tall King-Stakes s=2 and s=6 (x=16..23, x=48..55, y=0..3)
    for ks in (2, 6):
        kx0 = ks * 8
        c.put(kx0 + 3, 0, steel[5])
        c.put(kx0 + 4, 0, steel[2])
        c.put(kx0 + 3, 1, steel[6])
        c.put(kx0 + 4, 1, steel[3])
        for dx_c in (2, 3, 4, 5):
            c.put(kx0 + dx_c, 2, steel[0] if dx_c in (2, 5) else steel[4])

    # Inter-stake glacier icicles dripping in the crevices between logs (x = s*8 + 7 / s*8)
    for s in range(8):
        seam_x = (s * 8 + 7) % 64
        icy_y = 7 + (s % 2)
        ilen = 3 if (s % 2 == 0) else 4
        for k in range(ilen):
            put_wrap(seam_x, icy_y + k, white[6] if k == 0 else glass[5 - min(2, k)])

    # 3) Twin Seamless Forged-Iron Binding Straps + Riveted Clamp Plates (y=11..14 & y=20..23)
    # Runs continuously across x=0..63 with periodic x%32 texture so x=0 & x=63 match seamlessly!
    for band_idx, rail_y in enumerate((11, 20)):
        for x in range(64):
            hn = hnoise(x % 32, rail_y, 650 + band_idx)
            c.put(x, rail_y, steel[0])
            c.put(x, rail_y + 1, steel[4] if hn < 165 else steel[5])  # sunlit upper bevel of iron strap
            c.put(x, rail_y + 2, steel[2] if hn < 170 else kuro[3])
            c.put(x, rail_y + 3, steel[0])
            # Drop shadow of protruding iron strap onto spruce bark below
            if rail_y + 4 < 28:
                c.put(x, rail_y + 4, dwood[0] if x % 8 == 7 else dwood[1])

        # Raised square forged-iron clamp brackets + gleaming steel dome rivets on every stake
        for s in range(8):
            cx_i = s * 8 + 3
            for dy in range(0, 4):
                put_wrap(cx_i - 1, rail_y + dy, steel[1] if dy in (0, 3) else steel[3])
                put_wrap(cx_i + 2, rail_y + dy, steel[0])
            # Bright specular rivet head
            put_wrap(cx_i, rail_y + 1, steel[6])
            put_wrap(cx_i + 1, rail_y + 1, steel[4])
            put_wrap(cx_i, rail_y + 2, steel[3])
            put_wrap(cx_i + 1, rail_y + 2, steel[1])

        # Frost & snow rime clinging seamlessly atop the upper iron strap (rail_y = 11)
        if band_idx == 0:
            for x in range(64):
                if ((x + 2) % 8) in (0, 1, 2):
                    put_wrap(x, rail_y, white[5] if (x % 2 == 0) else cwhite[4])

    # Diagonal Forged-Iron Cross-Brace Straps Between Upper & Lower Bands (repeating every 32px -> seamless!)
    for brace_base_x in (4, 36):
        for step in range(6):
            bx_l = brace_base_x + step * 2
            bx_r = brace_base_x + 20 - step * 2
            by = 15 + step
            for bx in (bx_l, bx_r):
                put_wrap(bx - 1, by, steel[0])
                put_wrap(bx, by, steel[4] if step < 3 else steel[3])
                put_wrap(bx + 1, by, steel[1])
        # Central iron X-intersection rivet boss at y=17..18
        for dy_x in (0, 1):
            for dx_x in (-1, 0, 1):
                put_wrap(brace_base_x + 10 + dx_x, 17 + dy_x, steel[6] if (dx_x == 0 and dy_x == 0) else steel[2])

    # Carved Iron Ring-Bolts on Major King-Stakes s=0 and s=4 (x=3..4 and x=35..36, y=16..18)
    for kx in (3, 35):
        put_wrap(kx, 16, steel[5])
        put_wrap(kx + 1, 16, steel[3])
        put_wrap(kx, 17, dwood[0])
        put_wrap(kx + 1, 17, steel[4])
        put_wrap(kx, 18, steel[2])

    # 4) Seamless Wind-Sculpted Snowdrift Bank & Peeping Granite Wedges at Base (y=24..31)
    # Periodic 2-cycle cosine wave over 64px ensures exact height & shading wrap across x=63 -> x=0!
    for x in range(64):
        ang = (x / 64.0) * 4.0 * math.pi
        drift_top = 26 - int(round(1.35 * math.cos(ang)))  # oscillates cleanly between y=25 and y=27
        hn = hnoise(x % 32, 28, 680)

        # Soft snow-crust separation rim against dark spruce timber
        c.put(x, drift_top - 1, cwhite[2] if drift_top <= 25 else dwood[0])
        for y in range(drift_top, 32):
            if y == 31:
                c.put(x, y, cwhite[0])  # crisp cold snow-shadow base contour (zero #000000!)
            elif y == 30:
                c.put(x, y, cwhite[1] if hn < 170 else cwhite[2])
            elif y == drift_top:
                c.put(x, y, white[6])   # sunlit crest of wind-blown snowdrift
            elif y == drift_top + 1:
                c.put(x, y, white[5] if hn < 180 else white[6])
            else:
                c.put(x, y, cwhite[4] if hn < 155 else cwhite[3])

    # Periodic wedged fjord-granite anchor stones + ice glints peeking through snowdrift at s=1 & s=5
    for rx0 in (10, 42):
        for y in range(27, 30):
            for x in range(rx0, rx0 + 4):
                if x in (rx0, rx0 + 3) or y == 29:
                    c.put(x, y, stone[1])
                elif y == 27:
                    c.put(x, y, white[6] if x == rx0 + 1 else stone[4])
                else:
                    c.put(x, y, stone[3])
        # Subtle blue-ice glaze pocket beside anchor stone
        put_wrap(rx0 + 4, 29, glass[4])
        put_wrap(rx0 + 5, 29, glass[5])

    return c


# =============================================================================
# CLI Entrypoint — Stage in tempfile.TemporaryDirectory, Verify, and Install
# =============================================================================


SPRITE_BUILDERS: List[Tuple[str, Tuple[int, int], Callable[[Palette], PixelCanvas]]] = [
    ("sn-f18-veh-viking-drakkar-longship", (128, 64), build_viking_drakkar_longship),
    ("sn-f18-veh-expedition-dog-sled", (80, 48), build_expedition_dog_sled),
    ("sn-f18-veh-reindeer-sleigh", (64, 48), build_reindeer_sleigh),
    ("sn-f18-str-fjord-stone-bridge-h", (96, 48), build_fjord_stone_bridge_h),
    ("sn-f18-str-nordic-fort-gate", (96, 80), build_nordic_fort_gate),
    ("sn-f18-str-snow-palisade-wall-h", (64, 32), build_snow_palisade_wall_h),
]


def verify_horizontal_wrap(canvas: PixelCanvas, sprite_id: str) -> None:
    """Ensure horizontal seamless palisade has matching opaque coverage across x=0 and x=63."""
    mismatch_alpha = 0
    for y in range(canvas.h):
        a0 = canvas.get(0, y)[3]
        a63 = canvas.get(canvas.w - 1, y)[3]
        if (a0 == 255) != (a63 == 255) and y >= 8:
            mismatch_alpha += 1
    if mismatch_alpha > 0:
        raise RuntimeError(f"{sprite_id}: horizontal seam alpha mismatch rows={mismatch_alpha}")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F35 snow-north Viking Longship, Sleds, Bridges & Gates (6 3/4 sprites)."
    )
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--preview-4x-dir", type=Path, default=None)
    args = parser.parse_args(argv)

    pal, allowed_rgb = load_palette(args.palette)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.preview_4x_dir is not None:
        args.preview_4x_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f35_stage_") as tmp_dir:
        stage_root = Path(tmp_dir)
        staged_files: List[Tuple[str, Path, Dict[str, int], Tuple[int, int]]] = []

        for sprite_id, expected_dim, builder_fn in SPRITE_BUILDERS:
            canvas = builder_fn(pal)
            if (canvas.w, canvas.h) != expected_dim:
                raise RuntimeError(
                    f"{sprite_id}: expected {expected_dim}, got {(canvas.w, canvas.h)}"
                )
            stats = verify_canvas(canvas, allowed_rgb, sprite_id)
            if sprite_id == "sn-f18-str-snow-palisade-wall-h":
                verify_horizontal_wrap(canvas, sprite_id)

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
