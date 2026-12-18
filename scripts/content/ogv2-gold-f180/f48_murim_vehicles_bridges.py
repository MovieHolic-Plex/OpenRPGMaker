#!/usr/bin/env python3
"""
Worker F48 — murim-wuxia Part 2 Carriages, Rafts, Bridges & Courtyard Walls (6 Sprites)
Target palette: harness/object-gen-v2/palettes/murim-wuxia.json (pv=0, av=0, #000000=0, zero text)

Sprites authored (16px grid):
  1. mu-f18-veh-escort-treasure-wagon.png (6x3 = 96x48 px, vehicle)   — Armed Escort Bureau Heavy Treasure Wagon
  2. mu-f18-veh-sect-noble-carriage.png   (5x3 = 80x48 px, vehicle)   — Ornate Upturned-Roof Sect Master Carriage
  3. mu-f18-veh-jiangnan-bamboo-raft.png  (5x3 = 80x48 px, vehicle)   — Lashed Green-Bamboo River Raft
  4. mu-f18-str-moon-arch-bridge-h.png    (6x3 = 96x48 px, structure) — Jiangnan Carved White-Marble Moon Bridge
  5. mu-f18-str-cliff-chain-bridge-v.png  (3x6 = 48x96 px, structure) — Mount Hua Iron-Chain & Cedar-Plank Bridge
  6. mu-f18-str-huizhou-moon-gate-wall.png(6x4 = 96x64 px, structure) — Huizhou Whitewash & Celadon Moon-Gate Wall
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
DEFAULT_PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/murim-wuxia.json"
DEFAULT_OUT = REPO_ROOT / "tiledata/murim-wuxia/ogv2-f180/pieces"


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
    """Deterministic integer spatial hash in 0..255 for timber, marble & bamboo grain."""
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
# 1. mu-f18-veh-escort-treasure-wagon.png (6x3 = 96x48 px, vehicle)
#    Armed Escort Bureau Heavy Treasure Wagon (표국 중마차) — spoked iron-rimmed
#    darkwood wheels, iron-bound strongbox chests under crimson silk
#    dragon-crest pennant & spear rack.
# =============================================================================


def build_escort_treasure_wagon(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(96, 48)
    dwood, wood, cedar, fwood = pal["darkwood"], pal["wood"], pal["cedar"], pal["floorwood"]
    steel, kuro, ink = pal["steel"], pal["kuro"], pal["ink"]
    cha, org, red, maple = pal["cha"], pal["orange"], pal["red"], pal["maple"]
    navy, earth, white, crm = pal["navy"], pal["earth"], pal["white"], pal["cream"]

    def draw_strongbox(bx: int, by: int, bw: int, bh: int, talisman: bool) -> None:
        """Sculpted 3/4 iron-strapped escort strongbox chest with brass lock."""
        top_h = 5
        for y in range(by, by + bh):
            for x in range(bx, bx + bw):
                if x in (bx, bx + bw - 1) or y in (by, by + bh - 1):
                    c.put(x, y, steel[0] if x in (bx, bx + bw - 1, bx + 1, bx + bw - 2) else dwood[0])
                elif y < by + top_h:
                    hn = hnoise(x, y, 11)
                    c.put(x, y, (wood[5] if hn < 170 else cedar[4]) if y == by + 1 else (wood[4] if hn < 155 else wood[3]))
                elif y == by + top_h:
                    c.put(x, y, steel[4] if (x - bx) % 4 == 1 else steel[2])
                else:
                    hn = hnoise(x, y, 17)
                    c.put(x, y, dwood[1] if (y - by - top_h) == 4 else (wood[2] if hn < 140 else dwood[3]))

        for sx in (bx + 1, bx + bw - 2, bx + bw // 2 - 3, bx + bw // 2 + 3):
            if bx < sx < bx + bw - 1:
                for y in range(by + 1, by + bh - 1):
                    c.put(sx, y, steel[5] if by + top_h - 1 <= y <= by + top_h + 1 else (steel[4] if y < by + top_h else steel[3]))
                c.put(sx, by + 2, steel[6])
                c.put(sx, by + bh - 3, steel[5])

        lx, ly = bx + bw // 2, by + top_h + 1
        c.hspan(lx - 1, lx + 1, ly - 1, steel[5])
        for dy in range(0, 4):
            for dx in (-2, -1, 0, 1):
                col = cha[2] if (dx == 1 or dy == 3) else (org[5] if (dx == -2 and dy == 0) else (dwood[0] if (dx == -1 and dy == 1) else (cha[6] if dy <= 1 else cha[4])))
                c.put(lx + dx, ly + dy, col)

        if talisman:
            for step in range(5):
                c.put(bx + 3 + step, by + 1 + step, crm[5])
                c.put(bx + 4 + step, by + 1 + step, white[5] if step % 2 == 0 else red[3])

    def draw_spoked_wheel(cx: int, cy: int, rx: int, ry: int) -> None:
        """3/4 foreshortened iron-rimmed darkwood spoked wagon wheel."""
        for dy in range(-ry - 1, ry + 2):
            for dx in range(-rx - 1, rx + 2):
                d2 = (dx / float(rx)) ** 2 + (dy / float(ry)) ** 2
                if 0.72 <= d2 <= 1.12:
                    c.put(cx + dx + 1, cy + dy, kuro[0])

        for dy in range(-ry - 1, ry + 2):
            for dx in range(-rx - 1, rx + 2):
                d = math.sqrt((dx / float(rx)) ** 2 + (dy / float(ry)) ** 2)
                if 0.88 <= d <= 1.08:
                    col = steel[5] if dx + dy < -rx // 2 else (steel[3] if dx + dy < 2 else steel[1])
                    c.put(cx + dx, cy + dy, col)
                elif 0.66 <= d < 0.88:
                    stud = ((dx * 3 + dy * 5) % 7 == 0)
                    col = steel[5] if (stud and d > 0.74) else (wood[4] if dx + dy < 0 else (dwood[2] if dx + dy > 3 else wood[2]))
                    c.put(cx + dx, cy + dy, col)

        for i in range(8):
            ang = i * (math.pi / 4.0)
            for r_step in range(2, max(rx, ry) - 1):
                sx = cx + int(round(math.cos(ang) * r_step * (rx / float(max(rx, ry)))))
                sy = cy + int(round(math.sin(ang) * r_step * (ry / float(max(rx, ry)))))
                c.put(sx, sy, cedar[4] if math.sin(ang) + math.cos(ang) < 0.2 else wood[2])

        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 3:
                    col = steel[1] if abs(dx) + abs(dy) == 3 else ((org[5] if (dx == -1 and dy == -1) else cha[6]) if (dx <= 0 and dy <= 0) else cha[3])
                    c.put(cx + dx, cy + dy, col)
        c.put(cx, cy, steel[5])

    # 1) Ground Contact Shadow & Far-Side Wheel Rims (y=40..46 & y=38..42)
    for y in range(41, 47):
        inset = (y - 41) * 2
        for x in range(11 + inset, 80 - inset):
            c.put(x, y, ink[0] if y <= 44 else kuro[1])
    # Far-side (north) iron wheel bottoms peeking under axle
    for fcx in (29, 64):
        for dx in range(-6, 7):
            c.put(fcx + dx, 40, steel[0])
            if abs(dx) <= 4:
                c.put(fcx + dx, 41, kuro[1])

    # 2) Twin Draft-Horse Hitching Shafts, Yoke Crossbar & Harness Chains (x=72..94, y=26..36)
    # Far (north) shaft
    for step in range(20):
        sx = 73 + step
        sy = 26 + (step // 6)
        c.put(sx, sy - 1, dwood[0])
        c.put(sx, sy, wood[4] if step < 14 else steel[4])
        c.put(sx, sy + 1, dwood[2])
    # Near (south) shaft
    for step in range(21):
        sx = 73 + step
        sy = 33 + (step // 7)
        c.put(sx, sy - 1, dwood[1])
        c.put(sx, sy, cedar[4] if step < 16 else cha[6])
        c.put(sx, sy + 1, wood[2])
        c.put(sx, sy + 2, dwood[0])
    # Transverse iron-bound whiffletree / yoke crossbar & brass hitch rings
    for y in range(25, 37):
        c.put(87, y, dwood[1])
        c.put(88, y, cedar[4] if y % 3 != 0 else steel[4])
        c.put(89, y, dwood[0])
    for ry_ring in (27, 35):
        c.put(93, ry_ring, cha[6])
        c.put(94, ry_ring, org[4])
        c.put(94, ry_ring + 1, cha[3])
    # Slack forged-iron trace chain hanging under front shaft
    for dx_c, dy_c in ((76, 36), (78, 37), (80, 37), (82, 37), (84, 36), (86, 35)):
        c.put(dx_c, dy_c, steel[3])
        c.put(dx_c + 1, dy_c, steel[1])

    # 3) Far (North) Wagon Sideboard Rail & Recessed 3/4 Cargo Bed Floor (x=9..74, y=14..27)
    for x in range(9, 75):
        c.put(x, 14, dwood[0])
        c.put(x, 15, steel[4] if x % 10 in (0, 1) else cedar[4])  # top-lit north rail cap
        c.put(x, 16, wood[2])
        c.put(x, 17, dwood[1])
        for y in range(18, 28):
            hn = hnoise(x, y, 23)
            plank = (y - 18) % 3 == 0
            c.put(x, y, dwood[1] if plank else (fwood[2] if hn < 150 else wood[3]))

    # 4) Rolled Crimson Oilcloth Tarp + Packed Iron-Bound Escort Strongboxes in Bed!
    # Rolled crimson silk-canvas weather tarp strapped at rear-left (x=11..18, y=15..26)
    for y in range(15, 27):
        for x in range(11, 19):
            if x in (11, 18) or y in (15, 26):
                c.put(x, y, maple[0])
            elif x in (13, 16):
                c.put(x, y, earth[4] if y < 21 else earth[2])  # leather tie straps
            elif y <= 17:
                c.put(x, y, red[4] if (x + y) % 2 == 0 else red[3])
            else:
                c.put(x, y, maple[3] if y < 22 else maple[2])

    # Three armored escort treasure chests staggered in 3/4 depth
    draw_strongbox(20, 13, 18, 13, talisman=True)   # Rear-center master gold chest
    draw_strongbox(39, 12, 17, 13, talisman=False)  # North-mid silver bullion chest
    draw_strongbox(31, 17, 19, 12, talisman=True)   # Foreground south-mid strongbox

    # 5) Armed Escort Vertical Spear & Halberd Rack Behind Driver Bench (x=57..65, y=2..26)
    # Darkwood weapon rack frame
    c.hspan(57, 65, 14, dwood[1])
    c.hspan(57, 65, 15, wood[4])
    c.hspan(57, 65, 21, wood[3])
    for sx_idx, sp_x in enumerate((58, 61, 64)):
        tip_y = 2 if sx_idx == 1 else (4 if sx_idx == 0 else 3)
        # Waxwood spear shaft
        for y in range(tip_y + 5, 26):
            c.put(sp_x, y, cha[6] if y % 4 != 0 else cha[4])
            c.put(sp_x + 1, y, dwood[1])
        # Gleaming leaf-shaped steel spearhead + crescent halberd blade on middle polearm
        for dy_b in range(0, 5):
            c.put(sp_x, tip_y + dy_b, white[6] if dy_b <= 2 else steel[5])
            c.put(sp_x + 1, tip_y + dy_b, steel[3] if dy_b >= 2 else steel[4])
        if sx_idx == 1:
            # Ji halberd side crescent moon blade
            c.put(sp_x + 2, tip_y + 2, steel[6])
            c.put(sp_x + 3, tip_y + 1, white[5])
            c.put(sp_x + 3, tip_y + 2, steel[5])
            c.put(sp_x + 3, tip_y + 3, steel[4])
            c.put(sp_x + 2, tip_y + 4, steel[5])
        # Flowing red horsehair spear tassel below collar
        for ty_t in range(tip_y + 5, tip_y + 9):
            c.put(sp_x - 1, ty_t, red[4] if ty_t == tip_y + 5 else red[3])
            if ty_t >= tip_y + 6:
                c.put(sp_x - 2, ty_t, maple[3])

    # 6) Elevated Driver's Bench, Crimson Seat Cushion, Coiled Rope & Storm Lantern (x=63..76)
    for y in range(18, 33):
        for x in range(65, 75):
            if x in (65, 74) or y in (18, 32):
                c.put(x, y, dwood[0])
            elif y <= 21:
                # Quilted crimson seat cushion on bench top
                c.put(x, y, red[4] if y == 19 else (red[3] if (x + y) % 2 == 0 else maple[3]))
            else:
                c.put(x, y, wood[3] if (y % 3) != 0 else dwood[2])
    # Angled iron-shod footboard at front of driver box (x=74..79, y=27..32)
    for step in range(5):
        c.hspan(74, 77 + step // 2, 27 + step, wood[4] if step == 0 else dwood[2])
    # Hanging brass storm lantern on front corner bracket (x=75..79, y=19..26)
    c.hspan(74, 78, 18, steel[3])
    c.put(77, 19, cha[6])
    for ly in range(20, 25):
        for lx in range(76, 80):
            if lx in (76, 79) or ly in (20, 24):
                c.put(lx, ly, cha[3] if lx == 79 else cha[5])
            else:
                c.put(lx, ly, org[5] if (lx == 77 and ly == 21) else org[4])
    c.put(77, 25, red[3])  # tiny crimson lantern tassel

    # 7) Near (South) Heavy Armored Wagon Sidewall, Iron Straps & Undercarriage (x=8..75, y=26..38)
    for y in range(26, 37):
        for x in range(8, 75):
            hn = hnoise(x, y, 41)
            if y == 26:
                c.put(x, y, dwood[0])
            elif y == 27:
                # Sunlit bevel of near oak gunwale rail
                c.put(x, y, cedar[5] if hn < 175 else fwood[4])
            elif y == 36:
                c.put(x, y, dwood[0])
            elif y == 35:
                # Heavy iron-bound chassis sill beam
                c.put(x, y, steel[2] if x % 6 != 0 else steel[5])
            else:
                plank_seam = y in (30, 33)
                c.put(x, y, dwood[1] if plank_seam else (wood[3] if hn < 145 else wood[2]))

    # Vertical forged-iron stake brackets + dome rivets along near wagon body
    for post_x in (10, 21, 33, 45, 56, 66, 73):
        for y in range(26, 37):
            c.put(post_x - 1, y, dwood[0])
            c.put(post_x, y, steel[4] if y in (27, 31, 35) else steel[3])
            c.put(post_x + 1, y, steel[1])
        c.put(post_x, 28, steel[6])
        c.put(post_x, 34, steel[5])

    # Coiled hemp tow-rope hung on rear-mid side hook (x=47..53, y=28..34)
    for dy_r in range(-2, 4):
        for dx_r in range(-3, 4):
            d_r = abs(dx_r) + abs(dy_r)
            if 2 <= d_r <= 4:
                c.put(50 + dx_r, 31 + dy_r, earth[4] if dy_r <= 0 else earth[2])
    c.put(50, 28, steel[5])

    # 8) Tall Fluttering Crimson Silk Escort Pennant with Golden Coiled-Dragon Crest (ZERO TEXT!)
    # Brass-mounted flagpole rising from rear-left corner socket (x=13..14, y=1..27)
    for y in range(3, 28):
        c.put(13, y, cha[6] if y % 5 == 0 else cedar[5])
        c.put(14, y, dwood[1])
    # Spear-point brass finial + crimson tassel at masthead (y=0..4)
    c.put(13, 0, white[6])
    c.hspan(12, 14, 1, org[5])
    c.hspan(12, 14, 2, cha[5])
    c.hspan(11, 15, 3, red[4])
    # Horizontal bamboo crossbar arm holding banner top (x=14..35, y=4)
    c.hspan(14, 35, 4, cha[6])
    c.hspan(14, 35, 5, dwood[1])

    # Swallowtail crimson silk banner with golden border & navy-backed Dragon/Sword Crest (x=15..36, y=5..20)
    for y in range(5, 20):
        wave_dy = 1 if (21 <= y + 10 <= 26) else 0
        # Swallowtail V-notch on right fly edge (x=31..36)
        notch = max(0, 4 - abs(y - 12))
        x_end = 35 - notch + (1 if y % 5 in (1, 2) else 0)
        for x in range(15, x_end + 1):
            is_border = y in (5, 19) or x == 15 or x >= x_end - 1
            if is_border:
                col = org[4] if (x + y) % 2 == 0 else cha[5]
            else:
                ripple = (x + y) % 5
                col = red[4] if ripple == 0 else (red[3] if ripple <= 2 else maple[3])
            c.put(x, y + wave_dy, col)

    # Circular navy roundel (cx=23, cy=12, r=5.2) + golden coiled dragon / flame-pearl crest (NO text!)
    rcx, rcy = 23, 12
    for dy_m in range(-5, 6):
        for dx_m in range(-5, 6):
            dm = math.sqrt(dx_m * dx_m + dy_m * dy_m)
            if dm <= 5.3:
                if dm >= 4.2:
                    c.put(rcx + dx_m, rcy + dy_m, cha[6] if dx_m + dy_m <= 0 else cha[4])
                else:
                    c.put(rcx + dx_m, rcy + dy_m, navy[1] if dx_m + dy_m > 0 else navy[2])
    # Crisp S-curved golden dragon silhouette + crimson pearl inside roundel (zero glyph strokes!)
    dragon_gold = [
        (-2, -3), (-1, -3), (0, -3), (1, -2),           # horned dragon head & snout
        (-2, -2), (-3, -1), (-2, 0), (-1, 0), (0, 0),   # S-coil upper neck & body
        (1, 1), (2, 2), (1, 3), (0, 3), (-1, 3), (-2, 2)  # sweeping lower tail coil
    ]
    for ddx, ddy in dragon_gold:
        c.put(rcx + ddx, rcy + ddy, org[5] if ddx + ddy <= -1 else org[4])
    # Flaming crimson pearl under dragon's jaw
    c.put(rcx + 2, rcy - 1, red[4])
    c.put(rcx + 2, rcy, org[5])

    # 9) Foreground Spoked Iron-Rimmed Darkwood Wheels (Rear cx=25,cy=37; Front cx=61,cy=38)
    draw_spoked_wheel(25, 37, rx=10, ry=8)
    draw_spoked_wheel(61, 38, rx=9, ry=7)

    return c


# =============================================================================
# 2. mu-f18-veh-sect-noble-carriage.png (5x3 = 80x48 px, vehicle)
#    Ornate Upturned-Roof Sect Master Palanquin Carriage (강호 사륜마차) —
#    celadon-curtained rosewood cabin, brass lanterns & gilded lotus finial.
# =============================================================================


def build_sect_noble_carriage(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(80, 48)
    kaw = pal["kawara"]
    tile = pal["tile"]
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    maple = pal["maple"]
    red = pal["red"]
    brick = pal["brick"]
    cha = pal["cha"]
    org = pal["orange"]
    aka = pal["aka"]
    teal = pal["teal"]
    glass = pal["glass"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    ink = pal["ink"]
    white = pal["white"]
    crm = pal["cream"]

    def draw_noble_wheel(cx: int, cy: int, rx: int, ry: int) -> None:
        """Gilded-spoke crimson-lacquer & iron-tired noble carriage wheel."""
        for dy in range(-ry - 1, ry + 2):
            for dx in range(-rx - 1, rx + 2):
                d = math.sqrt((dx / float(rx)) ** 2 + (dy / float(ry)) ** 2)
                if 0.86 <= d <= 1.08:
                    c.put(cx + dx + 1, cy + dy, kuro[0])
                    col = steel[4] if dx + dy < -1 else (steel[2] if dx + dy < 3 else steel[0])
                    c.put(cx + dx, cy + dy, col)
                elif 0.64 <= d < 0.86:
                    # Crimson-lacquered felloe rim with gilded studs
                    stud = ((dx * 5 + dy * 3) % 6 == 0)
                    col = cha[6] if stud else (maple[4] if dx + dy < 0 else maple[2])
                    c.put(cx + dx, cy + dy, col)

        for i in range(8):
            ang = i * (math.pi / 4.0)
            for r_s in range(2, max(rx, ry) - 1):
                sx = cx + int(round(math.cos(ang) * r_s * (rx / float(max(rx, ry)))))
                sy = cy + int(round(math.sin(ang) * r_s * (ry / float(max(rx, ry)))))
                c.put(sx, sy, cha[6] if math.cos(ang) + math.sin(ang) <= 0 else maple[3])

        # Sculpted lotus-boss gilded brass hub
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 2:
                    c.put(cx + dx, cy + dy, org[5] if dx <= 0 and dy <= 0 else cha[4])
        c.put(cx, cy, white[6])

    def draw_brass_palace_lantern(lx: int, ly: int) -> None:
        """Hexagonal gilded-brass Jianghu carriage lantern with silk tassel."""
        c.put(lx, ly - 1, cha[5])
        c.hspan(lx - 2, lx + 2, ly, cha[6])
        c.hspan(lx - 3, lx + 3, ly + 1, dwood[1])
        for dy in range(2, 6):
            for dx in range(-2, 3):
                if abs(dx) == 2:
                    col = cha[3] if dx > 0 else cha[5]
                elif dx == 0 and dy in (3, 4):
                    col = white[6] if dy == 3 else org[5]
                else:
                    col = org[5] if dy <= 3 else aka[6]
                c.put(lx + dx, ly + dy, col)
        c.hspan(lx - 2, lx + 2, ly + 6, cha[4])
        # Crimson silk hanging tassel
        c.put(lx, ly + 7, org[4])
        c.put(lx, ly + 8, red[4])
        c.put(lx - 1, ly + 9, red[3])
        c.put(lx, ly + 9, maple[3])

    # 1) Ground Contact Shadow & Far-Side Axle/Wheel Hints (y=41..46)
    for y in range(41, 47):
        ins = (y - 41) * 2
        for x in range(10 + ins, 68 - ins):
            c.put(x, y, ink[0] if y <= 44 else kuro[1])
    for fcx in (23, 53):
        for dx in range(-5, 6):
            c.put(fcx + dx, 40, steel[0])

    # 2) Curved Rosewood Carriage Hitching Shafts & Gilded Dragon-Tip Yoke (x=59..77, y=26..36)
    for step in range(17):
        sx = 60 + step
        curve = -1 if step >= 13 else (1 if 5 <= step <= 10 else 0)
        # Far shaft
        fy = 27 + curve
        c.put(sx, fy - 1, dwood[0])
        c.put(sx, fy, maple[3] if step < 13 else cha[6])
        # Near shaft
        ny = 33 + curve
        c.put(sx, ny - 1, dwood[1])
        c.put(sx, ny, brick[4] if step < 13 else org[4])
        c.put(sx, ny + 1, maple[1])
    # Upturned gilded lotus-scroll shaft tips at x=76..77
    c.put(77, 25, org[5])
    c.put(77, 31, org[5])
    c.put(76, 31, cha[6])
    # Transverse harness bar
    c.vspan(72, 26, 33, cha[5])
    c.vspan(73, 26, 33, dwood[1])

    # 3) Sweeping Upturned Celadon-Slate Palanquin Roof (x=5..62, y=5..19)
    # 3/4 visible curved roof deck with concave sweep & flying upturned corner eaves (처마 귀솟음)
    for y in range(6, 19):
        t = (y - 6) / 12.0
        half_span = int(round(17 + 11.5 * (t ** 0.85)))
        cx_r = 33
        x0 = cx_r - half_span
        x1 = cx_r + half_span
        for x in range(x0, x1 + 1):
            dist_edge = min(x - x0, x1 - x)
            # Flying eave upturn at outer 5 pixels
            upturn = 0
            if dist_edge < 5 and y >= 13:
                upturn = (5 - dist_edge) // 2
            py = y - upturn

            if y == 6:
                # Celadon-and-gold main roof ridge beam
                col = cha[6] if x % 6 == 0 else (kaw[6] if x < cx_r else kaw[5])
            elif dist_edge == 0:
                col = kaw[0]
            elif dist_edge == 1:
                col = tile[5] if x < cx_r else kaw[4]  # glazed celadon gable verge
            elif y >= 17:
                # Drip-edge roundel tiles (막새기와) alternating with gold eave bells
                if (x - x0) % 3 == 1:
                    col = tile[6] if x < cx_r + 6 else tile[4]
                else:
                    col = kaw[1]
            else:
                # Rhythmic cylindrical roof-tile flutes (3px pitch)
                rib = (x - cx_r) % 3
                sun_bias = 1 if (x < cx_r + 4 and y < 13) else 0
                if rib == 0:
                    col = tile[4 + sun_bias] if (x + y) % 4 != 0 else kaw[5 + sun_bias]
                elif rib == 1:
                    col = tile[3 + sun_bias]
                else:
                    col = kaw[2] if y > 11 else kaw[3]
            c.put(x, py, col)

    # Dramatic upturned corner horn finials (치미/처마 끝) on all 4 visible eave tips
    for ex, ey, dir_x in ((5, 14, -1), (61, 14, 1), (14, 6, -1), (52, 6, 1)):
        c.put(ex, ey, tile[6])
        c.put(ex + dir_x, ey - 1, org[5])
        c.put(ex, ey - 1, cha[6])
        c.put(ex + dir_x, ey, kaw[2])

    # 4) Sculpted Gilded Lotus Roof Finial (황금 연꽃 보주, cx=33, y=1..6)
    c.put(33, 1, white[6])
    c.hspan(32, 34, 2, org[5])
    c.hspan(31, 35, 3, org[4])
    c.put(32, 3, org[5])
    # Open golden lotus petals cradling the finial jewel
    for dx_l, col_l in ((-3, cha[5]), (-2, org[5]), (-1, org[4]), (0, cha[6]), (1, org[4]), (2, cha[5]), (3, cha[3])):
        c.put(33 + dx_l, 4, col_l)
    c.hspan(30, 36, 5, cha[4])
    c.hspan(29, 37, 6, kaw[1])

    # 5) Rosewood & Crimson-Lacquer Palanquin Cabin + Flowing Celadon Silk Curtains (x=13..54, y=18..36)
    # Dark under-eave shadow & gilded cloud-fret frieze band (y=18..20)
    c.hspan(12, 55, 18, dwood[0])
    for x in range(13, 55):
        c.put(x, 19, cha[6] if (x % 4 in (1, 2)) else maple[2])
        c.put(x, 20, dwood[1])

    # Cabin walls, carved rosewood corner pillars & side panels (y=21..36)
    for y in range(21, 37):
        for x in range(13, 54):
            if x in (13, 53) or y == 36:
                c.put(x, y, dwood[0])
            elif x in (14, 15, 51, 52):
                # Crimson-lacquered rosewood corner pillars
                c.put(x, y, red[3] if x in (14, 51) else maple[2])
            elif y >= 31:
                # Lower carved wainscot skirt with recessed rosewood panels & gold trim
                if y == 31:
                    c.put(x, y, cha[5] if x % 3 != 0 else cha[3])
                elif y == 35:
                    c.put(x, y, cha[4])
                else:
                    in_bevel = (18 <= x <= 28) or (38 <= x <= 48)
                    c.put(x, y, maple[3] if in_bevel and y == 32 else (maple[2] if in_bevel else dwood[2]))
            else:
                # Recessed interior lattice window glow behind curtains (x=16..50, y=21..30)
                if 26 <= x <= 40:
                    grid = ((x - 26) % 4 == 0) or ((y - 21) % 3 == 0)
                    c.put(x, y, wood[3] if grid else (crm[5] if y < 26 else crm[4]))
                else:
                    c.put(x, y, dwood[2])

    # Flowing Celadon-Jade Silk Curtains (청자색 비단 주렴) draped Left (x=16..28) & Right (x=38..50)
    # Plus overhead scalloped celadon valance along y=21..23!
    for x in range(16, 51):
        scallop = 23 if ((x - 16) % 6 in (2, 3)) else 22
        for y in range(21, scallop + 1):
            c.put(x, y, glass[5] if y == 21 else (teal[4] if (x + y) % 2 == 0 else teal[3]))
        c.put(x, scallop + 1, org[4] if (x - 16) % 6 in (2, 3) else teal[1])

    # Left & right gathered celadon silk curtain drapes pulled back with golden cord sashes
    for side in (-1, 1):
        base_x = 21 if side == -1 else 45
        for y in range(22, 31):
            dy = y - 22
            # Curtain narrows toward waist tie-back at y=27, then flares slightly into pleated hem
            waist = abs(dy - 5)
            half_w = 2 + (waist // 2)
            for dx in range(-half_w, half_w + 1):
                px = base_x + dx
                if 16 <= px <= 50:
                    if dy == 5:
                        # Golden silk tie-back cord & knot
                        col = org[5] if dx <= 0 else cha[5]
                    elif abs(dx) == half_w:
                        col = teal[1]
                    elif (dx + 4) % 2 == 0:
                        col = glass[6] if dy < 4 and dx < 0 else teal[4]
                    else:
                        col = teal[3] if dy < 6 else teal[2]
                    c.put(px, y, col)

    # Central gilded lotus-emblem medallion on lower wainscot panel (cx=33, cy=33, zero text!)
    for dx_e in range(-2, 3):
        c.put(33 + dx_e, 33, org[5] if abs(dx_e) <= 1 else cha[5])
    c.put(33, 32, org[5])
    c.put(33, 34, cha[6])

    # 6) Front Cushioned Coachman Footbox, Stepped Boarding Stirrup & Twin Brass Palace Lanterns
    for y in range(25, 36):
        for x in range(54, 62):
            if x == 61 or y in (25, 35):
                c.put(x, y, dwood[0])
            elif y <= 27:
                c.put(x, y, teal[4] if y == 26 else teal[2])  # celadon brocade coachman cushion
            else:
                c.put(x, y, maple[2] if (x + y) % 3 != 0 else dwood[3])
    # Gilded boarding step stirrup below cabin door (x=31..36, y=37..39)
    c.hspan(31, 36, 37, cha[3])
    c.hspan(30, 37, 38, cha[6])
    c.hspan(30, 37, 39, dwood[0])

    # Twin Hanging Brass Palace Lanterns under Rear & Front Upturned Eaves
    draw_brass_palace_lantern(9, 17)
    draw_brass_palace_lantern(58, 17)

    # 7) Foreground Ornate Crimson & Gilded Four-Wheeled Running Gear
    draw_noble_wheel(21, 38, rx=8, ry=7)
    draw_noble_wheel(50, 38, rx=7, ry=6)

    return c


# =============================================================================
# 3. mu-f18-veh-jiangnan-bamboo-raft.png (5x3 = 80x48 px, vehicle)
#    Lashed Green-Bamboo River Raft (강남 죽방우) — upturned bamboo bow, woven
#    canopy awning, wine jars, bamboo pole & cormorant basket.
# =============================================================================


def build_jiangnan_bamboo_raft(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(80, 48)
    grn = pal["green"]
    fol = pal["foliage"]
    mid = pal["midori"]
    teal = pal["teal"]
    glass = pal["glass"]
    earth = pal["earth"]
    cha = pal["cha"]
    org = pal["orange"]
    aka = pal["aka"]
    red = pal["red"]
    maple = pal["maple"]
    brick = pal["brick"]
    soil = pal["soil"]
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    steel = pal["steel"]
    white = pal["white"]

    def bow_sheer(x: int) -> int:
        """Characteristic Jiangnan upturned scorched-bent green-bamboo bow on right."""
        if x <= 54:
            return 0
        u = (x - 54) / 20.0
        return int(round(6.5 * (u ** 1.35)))

    # 1) Misty Jiangnan Jade-River Waterline Shadow & Ripples (y=26..45, zero grass!)
    for row_i in range(8):
        base_y = 23 + row_i * 2
        x_start = 5 + (row_i % 2) * 2
        x_end = 73 - abs(row_i - 3)
        for x in range(x_start - 2, x_end + 4):
            py = base_y - bow_sheer(x)
            # Submerged bamboo underside & water reflection below outer log & stern/bow
            if row_i == 7:
                for wy in range(py + 2, py + 6):
                    dy_w = wy - (py + 2)
                    hn = hnoise(x, wy, 301)
                    if dy_w == 0:
                        c.put(x, wy, teal[0])
                    elif dy_w == 1:
                        c.put(x, wy, glass[5] if (x + hn) % 9 == 0 else teal[1])
                    elif dy_w == 2 and hn < 185:
                        c.put(x, wy, glass[2] if hn > 120 else teal[0])
                    elif dy_w == 3 and (x % 11 in (2, 3, 4)):
                        c.put(x, wy, glass[4])  # delicate river ripple glint

    # Trailing stern & bow water wake glints
    for wx, wy in ((3, 36), (4, 39), (68, 35), (71, 33), (74, 31), (75, 32)):
        c.put(wx, wy, glass[5])
        c.put(wx + 1, wy, teal[3])

    # 2) 8 Parallel Lashed Green-Bamboo Culm Logs Forming 3/4 Raft Hull (y=21..39)
    for row_i in range(8):
        base_y = 22 + row_i * 2
        x_start = 6 + (1 if row_i in (0, 7) else 0)
        x_end = 73 - (2 if row_i in (0, 7) else (1 if row_i in (1, 6) else 0))
        node_offset = (row_i * 5) % 10

        for x in range(x_start, x_end + 1):
            py = base_y - bow_sheer(x)
            hn = hnoise(x, row_i, 313)
            is_node = ((x + node_offset) % 10 == 0) and (x_start + 2 < x < x_end - 2)

            if x == x_start:
                # Cut hollow bamboo culm ring at stern
                c.put(x, py, mid[1])
                c.put(x, py + 1, cha[6])
            elif x >= x_end - 1:
                # Upturned bow culm end-cap ring (pale pith ring + dark hollow center)
                c.put(x, py, cha[7] if x == x_end - 1 else mid[2])
                c.put(x, py + 1, dwood[1] if x == x_end else cha[5])
            elif is_node:
                # Characteristic pale bamboo culm node ridge + dark ring crease
                c.put(x - 1, py, fol[1])
                c.put(x, py, mid[7] if row_i < 6 else mid[6])
                c.put(x, py + 1, mid[4])
            else:
                # Cylindrical sunlit top pixel + shaded lower pixel of each green bamboo culm
                if row_i == 0:
                    top_col = mid[2]
                    bot_col = grn[3]
                elif row_i == 7:
                    # Near foreground culm side face (3px thick for strong 3/4 slab thickness!)
                    top_col = grn[4] if hn < 170 else grn[5]
                    bot_col = grn[2]
                    c.put(x, py + 2, fol[0])
                else:
                    top_col = grn[4] if hn < 150 else (grn[5] if hn > 210 else mid[5])
                    bot_col = fol[2] if hn < 165 else grn[2]
                c.put(x, py, top_col)
                c.put(x, py + 1, bot_col)

    # 3) Four Transverse Rosewood Cross-Beams & Braided Hemp X-Lashings
    for bx in (13, 28, 45, 59):
        for row_i in range(8):
            py = 22 + row_i * 2 - bow_sheer(bx)
            # Darkwood cross-bar + warm braided hemp lashing knot over every culm
            c.put(bx - 1, py, wood[1])
            c.put(bx, py, earth[5] if row_i % 2 == 0 else cha[6])
            c.put(bx + 1, py, earth[3])
            c.put(bx, py + 1, earth[2])

    # Raised dry bamboo slatted platform boards under central canopy (x=19..47, y=23..33)
    for y in range(24, 34):
        for x in range(20, 47):
            if (y - 24) % 2 == 0:
                c.put(x, y, cha[6] if hnoise(x, y, 321) < 165 else earth[4])
            else:
                c.put(x, y, earth[2])

    # 4) Arched Woven-Bamboo Mat Canopy Awning (오봉선 죽석 차양, x=19..48, y=8..29)
    # First fill recessed dark shaded interior cavity visible from front-right opening
    for y in range(13, 29):
        arch_dx = int(round(math.sqrt(max(0.0, 1.0 - ((y - 21) / 9.0) ** 2)) * 5))
        for x in range(41 - arch_dx, 48):
            if y < 27:
                c.put(x, y, dwood[0] if x < 45 else dwood[1])
    # Rolled sleeping mat & blue porcelain tea bowl peeking inside shaded canopy
    c.hspan(41, 45, 25, cha[5])
    c.hspan(41, 45, 26, earth[3])
    c.put(43, 24, glass[6])
    c.put(44, 24, teal[4])

    # Sculpt 3/4 Barrel-Vaulted Herringbone Bamboo-Mat Roof (x=19..45, y=9..27 — 100% solid!)
    for vy in range(9, 28):
        rel = (vy - 18.0) / 9.0
        arch_inset = 2 if vy in (9, 27) else (1 if vy in (10, 26) else 0)
        x_l = 19 + arch_inset
        x_r = 45 - (arch_inset if vy < 14 else 0)
        for vx in range(x_l, x_r + 1):
            is_rib = vx in (x_l, 27, 36, x_r)
            weave = ((vx + vy) % 4 in (0, 1)) if (vy % 2 == 0) else ((vx - vy) % 4 in (0, 1))
            if vy in (9, 27) or vx == x_l:
                col = dwood[1] if vy == 27 or vx == x_l else cha[5]
            elif is_rib:
                # Bent seasoned bamboo structural hoop ribs over barrel vault
                col = cha[7] if -0.55 <= rel <= 0.10 else (cha[5] if rel < 0.65 else earth[2])
            elif rel < -0.55:
                col = earth[3] if weave else earth[2]  # receding north curve
            elif rel <= 0.15:
                # Broad sunlit 3/4 top crown of herringbone woven bamboo mat
                col = cha[7] if weave else (cha[6] if (vx + vy) % 2 == 0 else earth[5])
            elif rel <= 0.65:
                col = cha[5] if weave else earth[3]
            else:
                col = earth[2] if weave else soil[2]
            c.put(vx, vy, col)

    # Curved bamboo arch rim framing the shaded front-right cabin entrance (x=45..48, y=10..27)
    for vy in range(10, 28):
        dx_rim = 0 if vy <= 12 else (1 if vy <= 16 else 2)
        c.put(45 + dx_rim, vy, cha[6] if vy < 21 else cha[4])
        c.put(46 + dx_rim, vy, dwood[1])

    # 5) Twin Glazed Stoneware Shaoxing Wine Jars Sealed with Red Cloth at Stern (x=8..19, y=16..31)
    for jx, jy, j_r in ((11, 23, 4), (16, 26, 3)):
        # Plump glazed brown-terracotta belly
        for dy in range(-j_r, j_r + 2):
            w_row = j_r - (abs(dy) // 2)
            for dx in range(-w_row, w_row + 1):
                if abs(dx) == w_row or dy == j_r + 1:
                    col = dwood[0]
                elif dx < 0 and dy <= 0:
                    col = brick[5] if (dx == -1 and dy == -1) else brick[4]
                else:
                    col = soil[2] if dx <= 0 else dwood[2]
                c.put(jx + dx, jy + dy, col)
        # Crimson silk cloth lid cover tied with hemp cord (zero characters!)
        c.hspan(jx - 2, jx + 2, jy - j_r - 1, red[4])
        c.hspan(jx - 3, jx + 3, jy - j_r, red[3])
        c.put(jx - 1, jy - j_r, red[5])
        c.hspan(jx - 2, jx + 2, jy - j_r + 1, cha[6])  # hemp neck tie
        # Blank diamond red seal patch on jar belly (pure color diamond, NO glyphs!)
        c.put(jx, jy, red[4])
        c.put(jx - 1, jy + 1, red[3])
        c.put(jx, jy + 1, aka[6])
        c.put(jx + 1, jy + 1, maple[3])
        c.put(jx, jy + 2, red[3])

    # 6) Woven Cormorant Basket on Bow Deck (x=51..59, y=18..28) & Bow River Lantern (x=63..69, y=7..21)
    for dy in range(-4, 5):
        bw = 4 - (1 if dy in (-4, 4) else 0)
        for dx in range(-bw, bw + 1):
            px, py = 55 + dx, 23 + dy
            if abs(dx) == bw or dy == 4:
                col = soil[1]
            elif dy == -4:
                col = cha[6]  # domed wicker lid top
            elif dy == -2:
                col = dwood[2]  # lid rim shadow
            else:
                lattice = (dx + dy) % 2 == 0
                col = cha[6] if (lattice and dx < 1) else (earth[4] if lattice else earth[2])
            c.put(px, py, col)

    # Curved green-bamboo lantern crook at upturned bow + warm glowing river lantern
    for y in range(9, 25):
        bx_p = 63 + (1 if y < 14 else 0) + (1 if y < 11 else 0)
        c.put(bx_p, y, grn[4] if y > 12 else mid[5])
        c.put(bx_p + 1, y, fol[1])
    c.hspan(65, 68, 9, grn[3])
    # Hanging oiled-paper & brass river lantern at (68, 10..16)
    c.hspan(67, 69, 10, cha[5])
    for ly in range(11, 15):
        c.put(66, ly, cha[3])
        c.put(67, ly, white[6] if ly == 12 else org[5])
        c.put(68, ly, org[5] if ly <= 12 else org[4])
        c.put(69, ly, org[3])
    c.hspan(67, 69, 15, cha[4])
    c.put(68, 16, red[4])

    # 7) Long Seasoned-Bamboo Punting Pole (삿대) Resting Diagonally Across Near Gunwale (x=5..68)
    for step in range(62):
        px = 6 + step
        py = 36 - (step // 9)
        c.put(px, py - 1, dwood[1])
        # Pale golden bamboo pole with dark node rings every 11px + iron-shod punt tip
        if step >= 59:
            col = steel[5]
        elif step % 11 == 0:
            col = soil[3]
        else:
            col = cha[7] if step % 3 != 0 else cha[6]
        c.put(px, py, col)

    return c


# =============================================================================
# 4. mu-f18-str-moon-arch-bridge-h.png (6x3 = 96x48 px, structure)
#    Jiangnan Carved White-Marble Moon Bridge (강남 홍교/석교, horizontal —
#    carved lotus-post balustrades at ry=0, 2, passable stepped stone deck ry=1).
# =============================================================================


def build_moon_arch_bridge_h(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(96, 48)
    white = pal["white"]
    cool = pal["coolwhite"]
    crm = pal["cream"]
    stone = pal["stone"]
    flag = pal["flagstone"]
    conc = pal["concrete"]
    pave = pal["pavement"]
    kaw = pal["kawara"]
    teal = pal["teal"]
    glass = pal["glass"]
    cha = pal["cha"]
    org = pal["orange"]

    def arch_camber(x: int) -> int:
        """Graceful Jiangnan moon-bridge rise (0px at center crown, +4px at ends)."""
        u = abs(x - 47.5) / 47.5
        return int(round(4.0 * (u ** 1.45)))

    def draw_lotus_newel_post(cx: int, y_top: int, y_bot: int, is_crown: bool) -> None:
        """Sculpted white-marble balustrade post crowned with a carved lotus-bud finial."""
        # Carved lotus bud finial (연꽃 망주석 머리)
        bud_w = 2 if is_crown else 1
        c.put(cx, y_top - 2, white[6])
        for dx in range(-bud_w, bud_w + 1):
            c.put(cx + dx, y_top - 1, white[6] if dx <= 0 else cool[4])
        # Flared lotus-petal collar beneath bud (subtle celadon/gilt accent on crown post)
        for dx in range(-2, 3):
            if abs(dx) == 2:
                col = stone[2]
            elif is_crown and dx in (-1, 0):
                col = org[4] if dx == -1 else cha[6]
            else:
                col = white[5] if dx <= 0 else cool[3]
            c.put(cx + dx, y_top, col)
        c.hspan(cx - 2, cx + 2, y_top + 1, stone[2])

        # Square fluted white-marble post shaft
        for y in range(y_top + 2, y_bot + 1):
            c.put(cx - 2, y, stone[2])
            c.put(cx - 1, y, white[6] if y < y_bot - 1 else white[5])
            c.put(cx, y, white[5] if (y - y_top) % 3 != 0 else cool[4])
            c.put(cx + 1, y, cool[3])
            c.put(cx + 2, y, stone[1])

    def draw_balustrade_run(y_base_crown: int, is_south: bool) -> None:
        """Continuous curved white-marble handrail, pierced ruyi-cloud panels & plinth."""
        for x in range(0, 96):
            cam = arch_camber(x)
            yt = y_base_crown + cam
            # Top moulded marble handrail (3px tall: soft top edge, sunlit top plane, lower lip)
            c.put(x, yt, stone[2])
            c.put(x, yt + 1, white[6])
            c.put(x, yt + 2, cool[4] if x % 8 != 0 else stone[3])
            c.put(x, yt + 3, stone[2])

            # Carved Jiangnan openwork balustrade panel (yt+4 .. yt+8)
            seg = x % 12
            for dy in range(4, 9):
                py = yt + dy
                # Pierced ruyi-cloud lattice window in middle of each panel bay
                is_frame = seg in (0, 1, 10, 11) or dy in (4, 8)
                is_medallion = seg in (5, 6) and dy in (5, 6, 7)
                if is_frame:
                    col = white[5] if dy == 4 or seg == 1 else cool[3]
                    c.put(x, py, col)
                elif is_medallion:
                    # Carved stone lotus/cloud medallion suspended inside panel
                    col = white[6] if (seg == 5 and dy == 5) else cool[4]
                    c.put(x, py, col)
                else:
                    # Deep recessed shadow slot (solid stone[1] on south to frame arch, transparent on north ry=0!)
                    if is_south:
                        c.put(x, py, stone[1])
                    else:
                        if py >= 16:
                            c.put(x, py, cool[2])

            # Bottom marble curb beam (yt+9 .. yt+10)
            c.put(x, yt + 9, white[5])
            c.put(x, yt + 10, stone[2] if is_south else cool[2])

        # Five pairs of sculpted lotus-bud marble posts along span
        for px_c in (4, 24, 47, 71, 91):
            cam = arch_camber(px_c)
            yt = y_base_crown + cam
            draw_lotus_newel_post(px_c, yt - 1, yt + 10, is_crown=(px_c == 47))

    # -------------------------------------------------------------------------
    # 1) Passable Stepped White-Marble & Bluestone Deck (ry=1: y=16..31, 100% opaque!)
    #    Every pixel in x=0..95, y=16..31 is strictly opaque & low-contrast so
    #    bake_floor180_all.py places ry=1 on "lower" with PASS!
    # -------------------------------------------------------------------------
    step_xs_left = {8, 15, 22, 29, 36}
    step_xs_right = {59, 66, 73, 80, 87}
    for y in range(16, 32):
        for x in range(0, 96):
            hn = hnoise(x // 2, y // 2, 409)
            if y == 16:
                # Soft north parapet curb shadow along deck north edge
                col = cool[2] if x % 6 != 0 else stone[3]
            elif y == 31:
                col = cool[3]
            elif y in (18, 29):
                # Subtle celadon-slate runner inlay border along both sides of walkway
                col = kaw[5] if (x % 4 != 0) else cool[4]
            elif x in step_xs_left:
                # Sunlit west-ascending marble step riser + soft tread shadow
                col = white[5]
            elif (x - 1) in step_xs_left:
                col = cool[2]
            elif x in step_xs_right:
                col = cool[2]
            elif (x + 1) in step_xs_right:
                col = white[5]
            elif 39 <= x <= 56 and 20 <= y <= 27:
                # Central crown carved low-contrast 8-petal white-marble lotus pavement medallion!
                dx_m = x - 47.5
                dy_m = (y - 23.5) * 1.35
                rm = math.sqrt(dx_m * dx_m + dy_m * dy_m)
                if 5.2 <= rm <= 6.8:
                    col = cool[3]
                elif rm < 5.2:
                    ang_m = math.atan2(dy_m, dx_m)
                    petal = int(round((ang_m + math.pi) / (math.pi / 4.0))) % 2 == 0
                    col = white[5] if (rm < 2.0 or petal) else cool[4]
                else:
                    col = white[4] if hn < 160 else cool[4]
            else:
                # Low-contrast staggered Jiangnan ashlar stone slabs
                h_joint = (y in (21, 25))
                v_joint = ((x + (6 if y >= 23 else 0)) % 14 == 0) and (36 < x < 59)
                if h_joint or v_joint:
                    col = cool[3]
                else:
                    col = white[4] if hn < 135 else (cool[4] if hn < 215 else crm[5])
            c.put(x, y, col)

    # -------------------------------------------------------------------------
    # 2) North Carved Lotus-Post Balustrade (ry=0: y=2..16, leaving sky at y=0..5!)
    # -------------------------------------------------------------------------
    draw_balustrade_run(y_base_crown=4, is_south=False)

    # Re-ensure ry=1 (y=16..31) remains 100% opaque where north curb meets deck
    for x in range(96):
        if c.get(x, 16)[3] == 0:
            c.put(x, 16, cool[2])

    # -------------------------------------------------------------------------
    # 3) South Foreground Lotus Balustrade + Semicircular Moon-Arch Spandrel (ry=2)
    # -------------------------------------------------------------------------
    # First sculpt the iconic Jiangnan high semicircular white-marble arch & abutments (y=32..47)
    arch_cx = 47.5
    arch_cy = 48.5
    rx_open = 24.0
    ry_open = 11.5
    rx_ring = 28.5
    ry_ring = 14.5

    for y in range(32, 48):
        for x in range(0, 96):
            # Leave 2px outer bottom-corner cutouts at x in (0,95), y>=46 so end cells of ry=2 stay upper!
            if (x in (0, 95) and y >= 45) or (x in (1, 94) and y == 47):
                continue

            dx_a = (x - arch_cx) / rx_open
            dy_a = (y - arch_cy) / ry_open
            d_open = math.sqrt(dx_a * dx_a + dy_a * dy_a)

            dx_r = (x - arch_cx) / rx_ring
            dy_r = (y - arch_cy) / ry_ring
            d_ring = math.sqrt(dx_r * dx_r + dy_r * dy_r)

            if d_open < 0.96 and y >= 38:
                # Crisp transparent semicircular moon-arch waterway opening (river shows underneath!)
                # Add a 1px deep soffit thickness shadow inside the left/top vault curve for 3/4 depth!
                dx_in = (x - (arch_cx + 2.5)) / (rx_open - 1.5)
                dy_in = (y - (arch_cy + 1.0)) / (ry_open - 1.0)
                if math.sqrt(dx_in * dx_in + dy_in * dy_in) >= 0.96 and x < 54:
                    c.put(x, y, stone[0])
                continue

            if d_ring <= 1.02 and d_open >= 0.96:
                # Radial carved white-marble arch voussoir ring (홍교 반원 무지개돌)
                ang_v = math.atan2(y - arch_cy, (x - arch_cx) * 0.55)
                joint_v = int(abs(ang_v * 11.0)) % 2 == 0
                if d_open < 1.05:
                    col = stone[1]  # crisp arch intrados contour
                elif d_ring > 0.95:
                    col = stone[2]  # extrados molding
                else:
                    col = white[6] if (joint_v and x < 52) else (white[4] if joint_v else cool[3])
                c.put(x, y, col)
            else:
                # Ashlar marble spandrel masonry & end abutment piers
                hn = hnoise(x, y, 433)
                if y == 47 and (x < 24 or x > 71):
                    # Misty Jiangnan waterline stone base contour
                    col = teal[1] if (x % 5 == 0) else stone[0]
                elif x in (0, 95):
                    col = stone[1]
                else:
                    course = (y - 32) // 4
                    joint = ((y - 32) % 4 == 0) or ((x + (5 if course % 2 else 0)) % 10 == 0)
                    if joint:
                        col = stone[2]
                    elif x < 16 or x > 79:
                        # End abutment pier relief panel
                        col = white[5] if x < 16 else cool[3]
                    else:
                        col = white[4] if hn < 155 else cool[3]
                c.put(x, y, col)

    # Draw South Foreground Balustrade over y=27..41 (arches cleanly across ry=1/ry=2 boundary)
    draw_balustrade_run(y_base_crown=26, is_south=True)

    # Sculpted Carved Dragon-Pearl / Lotus Keystone Relief at Crown of South Arch (x=45..50, y=35..40)
    for dy_k in range(0, 5):
        for dx_k in range(-2, 3):
            px_k, py_k = 47 + dx_k, 35 + dy_k
            if abs(dx_k) == 2 or dy_k == 4:
                c.put(px_k, py_k, stone[1])
            elif dx_k == 0 and dy_k == 2:
                c.put(px_k, py_k, teal[4])  # celadon-jade river pearl boss
            elif dx_k <= 0 and dy_k <= 1:
                c.put(px_k, py_k, white[6])
            else:
                c.put(px_k, py_k, cool[4])

    # Final check: guarantee every pixel in ry=1 (y=16..31, x=0..95) is 100% opaque!
    for y in range(16, 32):
        for x in range(96):
            if c.get(x, y)[3] == 0:
                c.put(x, y, white[4])

    return c


# =============================================================================
# 5. mu-f18-str-cliff-chain-bridge-v.png (3x6 = 48x96 px, structure)
#    Mount Hua Iron-Chain & Cedar-Plank Abyss Suspension Bridge (vertical —
#    stone lion anchor bollards, twin iron chains at rx=0, 2, plank walkway rx=1).
# =============================================================================


def build_cliff_chain_bridge_v(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 96)
    stone = pal["stone"]
    conc = pal["concrete"]
    pave = pal["pavement"]
    white = pal["white"]
    cool = pal["coolwhite"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    ink = pal["ink"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cha = pal["cha"]
    org = pal["orange"]
    red = pal["red"]
    maple = pal["maple"]

    def waist_inset(y: int) -> int:
        """Subtle 2px inward catenary tension narrowing across the Mount Hua chasm."""
        d = abs(y - 47.5)
        if d < 18:
            return 2
        if d < 32:
            return 1
        return 0

    def draw_cliff_abutment(y0: int, y1: int, is_north: bool) -> None:
        """Hewn Mount Hua granite cliff-ledge abutment & stepped stone sill."""
        for y in range(y0, y1 + 1):
            ry = y - y0
            # Craggy rock edge taper at outer left/right
            rock_in = 1 if ry in (0, y1 - y0) else 0
            for x in range(3 + rock_in, 45 - rock_in):
                hn = hnoise(x, y, 503)
                if x in (3 + rock_in, 44 - rock_in) or y in (y0, y1):
                    col = stone[0] if (y == y1 or x == 44 - rock_in) else stone[1]
                elif ry in (1, 2):
                    col = cool[5] if (x < 26 and ry == 1) else stone[5]
                elif 15 <= x <= 32:
                    # Worn stepped granite threshold leading onto central cedar planks (rx=1)
                    step_line = ry in (4, 7)
                    col = stone[2] if step_line else (stone[5] if hn < 150 else conc[4])
                else:
                    joint = (x % 9 == 0) or (ry == 5)
                    col = stone[1] if joint else (stone[4] if x < 24 else stone[3])
                c.put(x, y, col)

        # Forged-iron chain-anchor sill bar inlaid across threshold edge
        bar_y = y1 - 1 if is_north else y0 + 1
        c.hspan(13, 34, bar_y, steel[2])
        for bx in (15, 20, 27, 32):
            c.put(bx, bar_y, steel[5])

    def draw_stone_lion_bollard(cx: int, y_base: int) -> Tuple[int, int]:
        """Sculpted 3/4 guardian stone-lion anchor bollard (석사자 철쇄 기둥)."""
        # 1) Beveled square bluestone pedestal (9x5 at y_base-3 .. y_base+1)
        for dy in range(-3, 2):
            for dx in range(-4, 5):
                px, py = cx + dx, y_base + dy
                if abs(dx) == 4 or dy == 1:
                    col = stone[0]
                elif dy == -3:
                    col = white[5] if dx <= 0 else stone[4]
                else:
                    col = stone[4] if dx < 0 else stone[2]
                c.put(px, py, col)

        # 2) Heavy forged-iron chain collar wrapped around pillar waist (y_base-6 .. y_base-4)
        for y in range(y_base - 6, y_base - 3):
            c.put(cx - 3, y, steel[0])
            c.put(cx - 2, y, steel[5] if y % 2 == 0 else steel[3])
            c.put(cx - 1, y, steel[6] if y == y_base - 6 else steel[4])
            c.put(cx, y, steel[3])
            c.put(cx + 1, y, steel[4] if y % 2 == 1 else steel[2])
            c.put(cx + 2, y, steel[1])
            c.put(cx + 3, y, steel[0])

        # 3) Seated Carved White-Marble Guardian Lion Torso, Curly Mane & Brass Chest Bell (y_base-13 .. y_base-7)
        y_head = y_base - 13
        # Lion ears & curled crown mane (y_head .. y_head+1)
        c.hspan(cx - 2, cx + 2, y_head, stone[2])
        c.put(cx - 2, y_head + 1, white[6])  # sunlit left ear
        c.put(cx - 1, y_head + 1, white[5])
        c.put(cx, y_head + 1, cool[4])
        c.put(cx + 1, y_head + 1, white[5])  # right ear
        c.put(cx + 2, y_head + 1, stone[2])

        # Lion brow, deep-set fierce eyes & broad muzzle (y_head+2 .. y_head+4)
        for dy_l in (2, 3, 4):
            py = y_head + dy_l
            c.put(cx - 3, py, stone[2])
            c.put(cx + 3, py, stone[1])
            for dx_l in range(-2, 3):
                if dy_l == 2 and dx_l in (-1, 1):
                    col = ink[1]  # fierce carved stone eyes
                elif dy_l == 3 and dx_l == 0:
                    col = white[6]  # broad nose bridge
                elif dy_l == 4 and abs(dx_l) <= 1:
                    col = stone[2] if dx_l == 0 else cool[4]  # roaring jaw/jowls
                else:
                    col = white[5] if dx_l <= 0 else cool[3]
                c.put(cx + dx_l, py, col)

        # Crimson collar ribbon + golden brass bell on lion's chest (y_head+5 .. y_head+6)
        c.hspan(cx - 2, cx + 2, y_head + 5, red[3])
        c.put(cx, y_head + 5, org[5])
        c.hspan(cx - 3, cx + 3, y_head + 6, stone[3])
        c.put(cx - 2, y_head + 6, white[5])  # planted left front paw
        c.put(cx + 1, y_head + 6, cool[4])   # planted right front paw
        c.put(cx, y_head + 6, cha[5])        # lower brass bell rim
        return cx, y_base - 5

    # 1) North (y=2..11) & South (y=84..94) Mount Hua Granite Cliff Abutments
    draw_cliff_abutment(2, 11, is_north=True)
    draw_cliff_abutment(84, 94, is_north=False)

    # 2) Twin Heavy Under-Deck Forged-Iron Load Chains (y=10..85, x~15 & x~32)
    for y in range(10, 86):
        ins = waist_inset(y)
        lx_c = 15 + ins
        rx_c = 32 - ins
        link_phase = y % 3
        for cx_load in (lx_c, rx_c):
            c.put(cx_load - 1, y, kuro[0])
            if link_phase == 0:
                c.put(cx_load, y, steel[5])
                c.put(cx_load + 1, y, steel[2])
            elif link_phase == 1:
                c.put(cx_load, y, steel[3])
                c.put(cx_load + 1, y, kuro[1])
            else:
                c.put(cx_load, y, steel[4])
                c.put(cx_load + 1, y, steel[1])

    # 3) 15 Hand-Hewn Mount Hua Cedar Planks Spanning rx=1 (x=12..35, y=12..82)
    plank_ys = list(range(12, 83, 5))
    for p_idx, py in enumerate(plank_ys):
        ins = waist_inset(py)
        jit_l = -1 if (p_idx % 4 == 1) else 0
        jit_r = 1 if (p_idx % 4 == 3) else 0
        x0 = 12 + ins + jit_l
        x1 = 35 - ins + jit_r

        # Authentic battle-scarred / weathered notch on plank 7
        scar_x = 25 if p_idx == 7 else -1

        # North top contour of plank
        c.hspan(x0 + 1, x1 - 1, py, dwood[1])
        # 2px sunlit 3/4 cedar plank top surface
        for dy in (1, 2):
            for x in range(x0, x1 + 1):
                if x == scar_x and dy == 1:
                    c.put(x, py + dy, dwood[0])
                    continue
                if x == x0:
                    col = dwood[1]
                elif x == x1:
                    col = dwood[0]
                else:
                    hn = hnoise(x, p_idx * 5 + dy, 521)
                    if dy == 1 and x < x0 + 6:
                        col = cedar[5]
                    elif hn < 65:
                        col = wood[4]
                    elif hn < 165:
                        col = cedar[4]
                    else:
                        col = fwood[4] if dy == 1 else fwood[3]
                c.put(x, py + dy, col)
        # 1px south front-edge thickness of cedar plank
        c.hspan(x0, x1, py + 3, dwood[0])
        c.hspan(x0 + 1, x1 - 1, py + 3, wood[2])

        # Forged-iron U-clamp brackets & bright steel rivets bolting plank to load chains
        for kx in (15 + ins, 32 - ins):
            c.put(kx - 1, py + 1, steel[2])
            c.put(kx, py + 1, steel[6])
            c.put(kx + 1, py + 1, steel[3])
            c.put(kx, py + 2, steel[3])

    # 4) North Stone-Lion Anchor Bollards (drawn before handrail chains!)
    nl_x, nl_y = draw_stone_lion_bollard(8, 13)
    nr_x, nr_y = draw_stone_lion_bollard(39, 13)

    def chain_rail_xy(t: float, is_left: bool) -> Tuple[int, int]:
        """Catenary iron handrail chain path in rx=0 (x=6..11) and rx=2 (x=36..41)."""
        y = int(round(nl_y + t * (85 - nl_y)))
        sag_in = int(round(3.2 * math.sin(math.pi * t)))
        x = (7 + sag_in) if is_left else (40 - sag_in)
        return x, y

    # 5) Vertical Iron Dropper Chains & Mid-Span Iron Outrigger Stanchions with Crimson Ribbons
    for step_i in range(1, 14):
        t = step_i / 14.0
        for is_left in (True, False):
            hx, hy = chain_rail_xy(t, is_left)
            deck_y = min(82, max(13, hy + 6))
            ins_d = waist_inset(deck_y)
            dx_end = (13 + ins_d) if is_left else (34 - ins_d)
            # Crisp 1px vertical/diagonal iron hanger chain links
            steps_l = max(1, abs(deck_y - hy))
            for k in range(1, steps_l + 1):
                lx = int(round(hx + (dx_end - hx) * (k / float(steps_l))))
                ly = hy + k
                c.put(lx, ly, steel[4] if (ly % 2 == 0) else steel[1])

    # Forged-iron mid-span stanchion posts at y=37 and y=62 + fluttering Wuxia crimson silk ribbons!
    for st_idx, st_y in enumerate((37, 62)):
        ins = waist_inset(st_y)
        for is_left in (True, False):
            bx_s = (12 + ins) if is_left else (35 - ins)
            tx_s = bx_s + (-2 if is_left else 2)
            ty_s = st_y - 8
            for k in range(9):
                yk = st_y - k
                xk = int(round(bx_s + (tx_s - bx_s) * (k / 8.0)))
                c.put(xk - 1, yk, kuro[0])
                c.put(xk, yk, steel[5] if k >= 6 else steel[3])
                c.put(xk + 1, yk, steel[1])
            # Fluttering crimson cliff-wind silk talisman ribbon tied to stanchion ring!
            if (st_idx == 0 and is_left) or (st_idx == 1 and not is_left):
                dir_r = -1 if is_left else 1
                for r_step in range(1, 7):
                    rx_f = tx_s + dir_r * r_step
                    ry_f = ty_s + 1 + (r_step // 2)
                    c.put(rx_f, ry_f, red[4] if r_step <= 3 else red[3])
                    c.put(rx_f, ry_f + 1, red[3] if r_step <= 2 else maple[3])

    # 6) Heavy Interlocking Oval-Link Forged-Iron Handrail Chains Along rx=0 & rx=2
    for hy in range(nl_y, 85):
        t = (hy - nl_y) / float(max(1, 84 - nl_y))
        for is_left in (True, False):
            hx, _ = chain_rail_xy(t, is_left)
            phase = (hy + (0 if is_left else 2)) % 5
            if phase in (0, 4):
                # Narrow edge-on iron connector link
                c.put(hx - 1, hy, steel[1])
                c.put(hx, hy, steel[5] if phase == 0 else steel[4])
                c.put(hx + 1, hy, kuro[1])
            elif phase in (1, 3):
                # Top/bottom shoulder of oval forged-iron link
                c.put(hx - 1, hy, steel[4])
                c.put(hx, hy, steel[3])
                c.put(hx + 1, hy, steel[1])
            else:
                # Center eye of oval forged-iron link
                c.put(hx - 2, hy, steel[2])
                c.put(hx - 1, hy, steel[5])
                c.put(hx, hy, kuro[1])
                c.put(hx + 1, hy, steel[3])
                c.put(hx + 2, hy, kuro[1])

    # 7) South Foreground Stone-Lion Anchor Bollards (overlap chain ends cleanly in 3/4 view!)
    draw_stone_lion_bollard(8, 91)
    draw_stone_lion_bollard(39, 91)

    return c


# =============================================================================
# 6. mu-f18-str-huizhou-moon-gate-wall.png (6x4 = 96x64 px, structure)
#    Crisp Whitewash & Celadon-Tile Huizhou Courtyard Wall with Circular
#    Moon-Gate (월문) & flanking emerald bamboo clumps.
# =============================================================================


def build_huizhou_moon_gate_wall(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(96, 64)
    white = pal["white"]
    cool = pal["coolwhite"]
    crm = pal["cream"]
    stone = pal["stone"]
    pave = pal["pavement"]
    kaw = pal["kawara"]
    tile = pal["tile"]
    ibushi = pal["ibushi"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    maple = pal["maple"]
    grn = pal["green"]
    fol = pal["foliage"]
    mid = pal["midori"]
    moss = pal["moss"]
    ink = pal["ink"]
    cha = pal["cha"]

    # Moon-gate geometry: centered at (47.5, 38.5), clear circular courtyard doorway!
    mg_cx = 47.5
    mg_cy = 38.5
    r_clear = 13.4   # Crisp transparent doorway opening inside circular frame
    r_inner = 15.2   # Warm rosewood/celadon inner architrave liner
    r_outer = 18.2   # Moulded dark-slate brick circular moon-gate ring

    def draw_roof_tier(x0: int, x1: int, y_top: int, y_eave: int) -> None:
        """3/4 Huizhou celadon-and-slate tiled wall coping with upturned flying eaves."""
        # Ridge ornament + pale lime-mortar ridge line
        for x in range(x0 + 2, x1 - 1):
            c.put(x, y_top, kaw[0])
            c.put(x, y_top + 1, tile[6] if x % 6 != 0 else white[5])
            c.put(x, y_top + 2, kaw[3])

        # Upturned corner horn finials (마두장/처마 귀솟음)
        for ex, dir_x in ((x0 + 1, -1), (x1 - 1, 1)):
            c.put(ex + dir_x, y_top - 1, tile[6])
            c.put(ex, y_top, tile[5])
            c.put(ex + dir_x, y_top, kaw[2])
            c.put(ex + dir_x * 2, y_top - 2, white[5])

        # Sloping cylindrical celadon/kawara roof-tile flutes (3px rib pitch)
        for y in range(y_top + 3, y_eave):
            flare = (y - (y_top + 3)) // 2
            rx0 = max(0, x0 - flare)
            rx1 = min(95, x1 + flare)
            for x in range(rx0, rx1 + 1):
                if x in (rx0, rx1):
                    col = kaw[0]
                else:
                    rib = x % 3
                    if rib == 0:
                        col = tile[5] if y < y_top + 6 else tile[4]
                    elif rib == 1:
                        col = kaw[4] if x < 48 else tile[3]
                    else:
                        col = kaw[2]
                c.put(x, y, col)

        # Drip-edge roundel tiles (막새기와) + crisp under-eave shadow band
        eave_l = max(0, x0 - 2)
        eave_r = min(95, x1 + 2)
        for x in range(eave_l, eave_r + 1):
            is_roundel = (x % 3 == 1)
            c.put(x, y_eave, tile[6] if is_roundel else kaw[1])
            c.put(x, y_eave + 1, kaw[0] if is_roundel else stone[1])

    def draw_lattice_window(wx: int, wy: int, r_w: int) -> None:
        """Huizhou octagonal/circular pierced dark-tile floral lattice window (화창)."""
        for dy in range(-r_w, r_w + 1):
            for dx in range(-r_w, r_w + 1):
                d = math.sqrt(dx * dx + dy * dy)
                if d <= r_w + 0.4:
                    px, py = wx + dx, wy + dy
                    if d >= r_w - 0.9:
                        # Carved dark-slate tile circular frame
                        c.put(px, py, kaw[4] if dx + dy < 0 else kaw[1])
                    elif dx == 0 or dy == 0 or abs(dx) == abs(dy):
                        # Delicate celadon-grey geometric lattice mullions
                        c.put(px, py, tile[4] if (dx == 0 and dy == 0) else kaw[3])
                    else:
                        # Deep courtyard shadow slot inside pierced lattice
                        c.put(px, py, ink[0])

    def draw_bamboo_clump(culms: List[Tuple[int, int, int]], is_left: bool) -> None:
        """Multi-culm emerald Jiangnan bamboo stand rising from Taihu scholar rocks."""
        # Soft dappled bamboo-leaf cast shadows on whitewash wall first
        for bx, y_top, _ in culms:
            for sy_off in (4, 9, 15, 22):
                sh_y = y_top + sy_off
                sh_x = bx + (3 if is_left else -3)
                if 18 <= sh_y <= 47 and 4 <= sh_x <= 91:
                    c.hspan(sh_x - 1, sh_x + 2, sh_y, cool[3])

        # Segmented green bamboo culms with pale nodal rings
        for c_idx, (bx, y_top, y_bot) in enumerate(culms):
            lean_dir = 1 if (c_idx % 2 == 0 and is_left) else (-1 if c_idx % 2 == 0 else 0)
            for y in range(y_top, y_bot + 1):
                sx = bx + (lean_dir if y < (y_top + y_bot) // 2 else 0)
                is_node = ((y - y_top) % 7 == 0) and (y_top + 2 < y < y_bot - 1)
                if is_node:
                    c.put(sx - 1, y, mid[6])
                    c.put(sx, y, mid[7])
                    c.put(sx + 1, y, grn[2])
                else:
                    c.put(sx - 1, y, fol[1])
                    c.put(sx, y, grn[4] if c_idx != 1 else grn[5])
                    c.put(sx + 1, y, fol[2])

        # Multi-lobed pointed bamboo leaf sprays (3–5px lance clusters, zero round blobs!)
        leaf_centers = [
            (culms[0][0] - 2, culms[0][1] + 2),
            (culms[1][0] + 1, culms[1][1] + 1),
            (culms[2][0] + (3 if is_left else -3), culms[2][1] + 4),
            (culms[0][0] + (4 if is_left else -4), culms[0][1] + 11),
            (culms[1][0] - 2, culms[1][1] + 16),
        ]
        lance_offsets = [
            [(-4, 1), (-3, 0), (-2, 0), (-1, -1), (0, -1)],
            [(1, -1), (2, 0), (3, 0), (4, 1), (5, 2)],
            [(-2, 1), (-1, 1), (0, 2), (1, 3)],
            [(0, -2), (1, -2), (2, -1), (3, 0)],
            [(-3, 2), (-2, 2), (-1, 3)],
        ]
        for l_idx, (lcx, lcy) in enumerate(leaf_centers):
            for s_idx, lance in enumerate(lance_offsets):
                for p_i, (ldx, ldy) in enumerate(lance):
                    px, py = lcx + ldx, lcy + ldy
                    if p_i == 0 and s_idx in (0, 3):
                        col = grn[5] if (l_idx + s_idx) % 2 == 0 else fol[6]
                    elif p_i <= 2:
                        col = grn[4] if s_idx % 2 == 0 else fol[4]
                    else:
                        col = fol[2] if p_i == 3 else fol[1]
                    c.put(px, py, col)

        # Porous Jiangnan Taihu scholar rock & moss mound at bamboo roots (y=50..61)
        rcx = culms[1][0]
        for dy in range(-5, 6):
            rw = 8 - abs(dy) // 2 - (1 if dy < -2 else 0)
            for dx in range(-rw, rw + 1):
                px, py = rcx + dx, 56 + dy
                # Taihu rock hollow pore
                if (dx, dy) in ((-2, 0), (-1, 0), (3, 1)):
                    c.put(px, py, stone[0])
                elif abs(dx) == rw or dy == 5:
                    c.put(px, py, stone[0])
                elif dy <= -3:
                    c.put(px, py, moss[4] if (dx + dy) % 2 == 0 else stone[5])
                elif dx < 0 and dy <= 1:
                    c.put(px, py, stone[4] if (dx + dy) % 3 != 0 else moss[3])
                else:
                    c.put(px, py, stone[2] if dy < 3 else stone[1])

    # -------------------------------------------------------------------------
    # 1) Huizhou Lime-Whitewash Wall Body & Carved Bluestone Dado Plinth (y=16..60)
    # -------------------------------------------------------------------------
    # Ground contact shadow along wall foot (y=60..62)
    for x in range(3, 93):
        if not (35 <= x <= 60):
            c.put(x, 60, ink[0])
            c.put(x, 61, stone[0])

    for y in range(13, 60):
        in_center_tier = y < 18
        x_min = 24 if in_center_tier else 3
        x_max = 71 if in_center_tier else 92
        for x in range(x_min, x_max + 1):
            # Distance from Moon-Gate center
            dx_m = x - mg_cx
            dy_m = y - mg_cy
            rm = math.sqrt(dx_m * dx_m + dy_m * dy_m)

            # Clear circular Moon-Gate doorway above stepped stone threshold (y < 52)
            if rm <= r_clear and y < 52:
                # 3/4 wall-thickness inner reveal crescent on left/top of doorway!
                reveal_d = math.sqrt((x - (mg_cx + 2.6)) ** 2 + (y - (mg_cy + 1.4)) ** 2)
                if reveal_d >= r_clear and (x < 53 or y < 34):
                    c.put(x, y, cool[3] if x < 42 and y > 35 else cool[1])
                continue

            # Circular Moon-Gate Moulded Architrave Ring (r_clear < rm <= r_outer, y < 55)
            if r_clear < rm <= r_outer and y < 55:
                if rm <= r_inner:
                    # Warm crimson-rosewood inner circular liner
                    col = maple[3] if (dx_m + dy_m) < 0 else dwood[2]
                elif rm >= r_outer - 1.0:
                    col = kaw[1] if (dx_m + dy_m) > 0 else kaw[3]
                else:
                    # Radial celadon-brick voussoir segments around moon-gate ring
                    ang = math.atan2(dy_m, dx_m)
                    seg = int(round((ang + math.pi) * 9.0)) % 3 == 0
                    if seg:
                        col = kaw[2]
                    else:
                        col = tile[5] if (dx_m + dy_m) < -4 else (kaw[5] if (dx_m + dy_m) < 6 else kaw[3])
                c.put(x, y, col)
                continue

            # Stepped Horse-Head End Pilasters (마두장 벽기둥) at x=3..5, x=24..25, x=70..71, x=90..92
            if x in (3, 92):
                c.put(x, y, stone[1])
                continue
            if x in (4, 91):
                c.put(x, y, kaw[4] if x == 4 else kaw[2])
                continue

            # Carved Bluestone Dado Plinth along base of wall (y=49..59)
            if y >= 49:
                if 32 <= x <= 63 and y >= 52:
                    # Stepped White-Marble Moon-Gate Threshold Sill (월문 석계, passable visual cue!)
                    if y in (52, 56):
                        col = white[6] if y == 52 else white[5]
                    elif y in (53, 57):
                        col = cool[4]
                    elif y == 59:
                        col = stone[1]
                    else:
                        col = stone[3] if (x % 8 == 0) else cool[3]
                elif y == 49:
                    col = stone[4]  # sunlit top bevel of bluestone plinth
                elif y == 50:
                    col = stone[1]
                elif y == 59:
                    col = stone[0]
                else:
                    joint = ((y - 50) % 4 == 0) or ((x + (4 if y >= 55 else 0)) % 9 == 0)
                    col = pave[1] if joint else (stone[3] if x < 48 else stone[2])
                c.put(x, y, col)
                continue

            # Crisp Huizhou Lime-Whitewash Plaster Wall (백회벽, y=16..48)
            hn = hnoise(x // 2, y // 2, 607)
            # Subtle decorative plaster frieze line below eaves
            if (y == 19 and (x < 24 or x > 71)) or (y == 15 and 24 <= x <= 71):
                col = kaw[3] if x % 4 != 0 else white[4]
            elif hn < 45:
                col = cool[4]
            elif hn < 170:
                col = white[5]
            elif hn < 230:
                col = white[6]
            else:
                col = crm[5]
            c.put(x, y, col)

    # -------------------------------------------------------------------------
    # 2) Flanking Pierced Floral Lattice Windows on Left & Right Courtyard Wings
    # -------------------------------------------------------------------------
    draw_lattice_window(16, 32, r_w=5)
    draw_lattice_window(79, 32, r_w=5)

    # -------------------------------------------------------------------------
    # 3) Stepped Three-Tier Celadon-Slate Wall Coping Roofs (청기와 마두장 지붕)
    # -------------------------------------------------------------------------
    draw_roof_tier(2, 25, y_top=10, y_eave=17)    # Left lower courtyard wall wing
    draw_roof_tier(70, 93, y_top=10, y_eave=17)   # Right lower courtyard wall wing
    draw_roof_tier(22, 73, y_top=5, y_eave=13)    # Raised central Moon-Gate gable canopy!

    # Carved auspicious celadon lotus finial perched at center of Moon-Gate roof ridge (cx=47..48, y=2..5)
    c.put(47, 2, white[6])
    c.hspan(46, 49, 3, tile[6])
    c.hspan(45, 50, 4, kaw[4])
    c.put(47, 4, cha[6])

    # -------------------------------------------------------------------------
    # 4) Flanking Emerald Jiangnan Bamboo Clumps & Taihu Rocks (Left & Right)
    # -------------------------------------------------------------------------
    draw_bamboo_clump([(6, 17, 54), (9, 13, 55), (12, 20, 54)], is_left=True)
    draw_bamboo_clump([(83, 21, 54), (86, 12, 55), (89, 16, 54)], is_left=False)

    return c


# =============================================================================
# CLI Entrypoint — Stage in tempfile.TemporaryDirectory, Verify, and Install
# =============================================================================


SPRITE_BUILDERS: List[Tuple[str, Tuple[int, int], Callable[[Palette], PixelCanvas]]] = [
    ("mu-f18-veh-escort-treasure-wagon", (96, 48), build_escort_treasure_wagon),
    ("mu-f18-veh-sect-noble-carriage", (80, 48), build_sect_noble_carriage),
    ("mu-f18-veh-jiangnan-bamboo-raft", (80, 48), build_jiangnan_bamboo_raft),
    ("mu-f18-str-moon-arch-bridge-h", (96, 48), build_moon_arch_bridge_h),
    ("mu-f18-str-cliff-chain-bridge-v", (48, 96), build_cliff_chain_bridge_v),
    ("mu-f18-str-huizhou-moon-gate-wall", (96, 64), build_huizhou_moon_gate_wall),
]


def verify_bridge_deck_opacity(canvas: PixelCanvas, sprite_id: str) -> None:
    """Ensure horizontal moon-bridge ry=1 (y=16..31) is 100% opaque and ry=0,2 have sky/water alpha."""
    for y in range(16, 32):
        for x in range(canvas.w):
            if canvas.get(x, y)[3] != 255:
                raise RuntimeError(f"{sprite_id}: ry=1 deck pixel ({x},{y}) must be 100% opaque")
    for ry in (0, 2):
        for rx in range(canvas.w // 16):
            has_trans = any(
                canvas.get(rx * 16 + dx, ry * 16 + dy)[3] == 0
                for dy in range(16)
                for dx in range(16)
            )
            if not has_trans:
                raise RuntimeError(f"{sprite_id}: parapet cell ({rx},{ry}) should keep sky/arch alpha")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F48 murim-wuxia Carriages, Rafts, Bridges & Courtyard Walls (6 sprites)."
    )
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--preview-4x-dir", type=Path, default=None)
    args = parser.parse_args(argv)

    pal, allowed_rgb = load_palette(args.palette)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.preview_4x_dir is not None:
        args.preview_4x_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f48_stage_") as tmp_dir:
        stage_root = Path(tmp_dir)
        staged_files: List[Tuple[str, Path, Dict[str, int], Tuple[int, int]]] = []

        for sprite_id, expected_dim, builder_fn in SPRITE_BUILDERS:
            canvas = builder_fn(pal)
            if (canvas.w, canvas.h) != expected_dim:
                raise RuntimeError(
                    f"{sprite_id}: expected {expected_dim}, got {(canvas.w, canvas.h)}"
                )
            stats = verify_canvas(canvas, allowed_rgb, sprite_id)
            if sprite_id == "mu-f18-str-moon-arch-bridge-h":
                verify_bridge_deck_opacity(canvas, sprite_id)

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
