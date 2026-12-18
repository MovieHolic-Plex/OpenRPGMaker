#!/usr/bin/env python3
"""Stepped 3/4 Top-Down 16-Bit JRPG Pirate Galleon Hull Assembly Generator v3.

Carbon Medium (`gemini-4-carbon`, `thought_level: "medium"`) procedural pixel-art
generator for OpenRPGMaker (`pirate_isles`), strictly locked to:
  `harness/building-gen/palettes/pirate-isles.json` (`pv=0`, `av=0`, `#000000=0px`).

Redesigned V3 Tall-Ship Architecture (`y_rel = 0..15`, `256px` master coordinate grid):
  1. Sleek 3.2:1 Galleon Proportions:
     - Midship waist has a tight, athletic 7-row walkable deck (`y_rel = 5..11`),
       flanked by `pi-ship-bulwark-n` (`y_rel = 3..4`) and `pi-ship-hull-s` (`y_rel = 12..14`)
       for a 12-tile (`192px`) midship exterior thickness across a 38-tile overall length.
  2. True +2-Tile (`32px`) 3/4 Stepped Stern Castle / Quarterdeck (`y_rel = 1..15`):
     - Quarterdeck North Taffrail (`pi-gal-qd-rail-n`, `y_rel = 1..2`) sits 2 full tiles
       HIGHER than the midship waist north bulwark (`y_rel = 3..4`).
     - Quarterdeck South Balustrade (`y_rel = 10`) sits 2 full tiles HIGHER than the
       midship waist south rail (`y_rel = 12`), revealing a towering 5-tile (`80px`)
       Stern Castle Exterior Hull (`pi-gal-qd-hull-s`, `y_rel = 10..15`) with crimson &
       gilded frieze, glowing candlelit leaded Captain's Gallery windows, lower gundeck
       cannon ports, copper/moss waterline, and churning white ocean wake.
     - Tapered Curved Stern Transom (`dx = 0..3`, `64x240`, sliced into `pi-gal-stern-nw`,
       `pi-gal-stern-mid`, `pi-gal-stern-sw`) with 3 overhanging wrought-iron & gold
       Stern Lanterns, carved golden transom crest, bronze-strapped rudder, and V-plume
       rudder wake.
  3. True +1-Tile (`16px`) Stepped Forecastle, Razor-Sleek Parabolic Cutwater Bow,
     Golden Sea-Lion Figurehead & Long Angled Bowsprit (`dx = 0..9`, `160x208`,
     `y_rel = 2..14`, sliced into `pi-gal-bow-north`, `pi-gal-bow-prow`, `pi-gal-bow-south`):
     - Steps UP 1 tile at `dx = 0` on both North (`y_rel = 3..4 -> 2..3`) and South
       (`y_rel = 12 -> 11`) with walkable central forecastle steps (`dx = 0, y_rel = 6..8`).
     - Smooth parabolic bow bulwarks converging to a sharp prow stem (`x = 104, y_rel = 7`),
       raked cutwater waterline sweeping upward with gilded trailboard scrollwork,
       hanging forged-iron bower anchor, sculpted golden figurehead, 4.5-tile angled
       bowsprit + spritsail yardarm + stays, and curling V-shaped white bow-wave spray.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "building-gen"))

from building_gen.palette import (  # noqa: E402
    load_palette,
    pixel_sha256,
    verify_part_image,
)

PALETTE_PATH = ROOT / "harness" / "building-gen" / "palettes" / "pirate-isles.json"
REF_DIR = ROOT / "tiledata" / "pirate-isles" / "ship-deck-ogv2" / "pieces"
OUT_ROOT = ROOT / "tiledata" / "pirate-isles" / "galleon-hull-v2"
PARTS_DIR = OUT_ROOT / "parts"
SHEET_PARTS_PATH = OUT_ROOT / "sheet_parts_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)
T = 16


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Strict palette-locked RGBA pixel canvas with binary alpha (0 or 255)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def p(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[y][x] = c

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA, thick: int = 1) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            if thick <= 1:
                self.p(x0, y0, c)
            else:
                r = thick // 2
                self.rect(x0 - r, y0 - r, x0 + (thick - 1 - r), y0 + (thick - 1 - r), c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.px[y][x] = c

    def crop(self, x0: int, y0: int, w: int, h: int) -> "Canvas":
        sub = Canvas(w, h)
        for y in range(h):
            for x in range(w):
                sub.px[y][x] = self.get(x0 + x, y0 + y)
        return sub

    def paste(self, im: Image.Image | "Canvas", ox: int, oy: int) -> None:
        if isinstance(im, Canvas):
            for y in range(im.h):
                for x in range(im.w):
                    c = im.px[y][x]
                    if c[3] == 255:
                        self.p(ox + x, oy + y, c)
        else:
            arr = np.asarray(im.convert("RGBA"))
            h, w, _ = arr.shape
            for y in range(h):
                for x in range(w):
                    if arr[y, x, 3] == 255:
                        self.p(
                            ox + x,
                            oy + y,
                            (int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), 255),
                        )

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.px for px in row])
        return im

    def save(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_image().save(path)
        return path


# ==============================================================================
# Exact Reference Textures (Phase-locked to `(x - x0) % 64, (y - yBase) % 64`)
# ==============================================================================
DECK_ARR = np.asarray(Image.open(REF_DIR / "pi-ship-deck-terrain.png").convert("RGBA"))
BULWARK_N_ARR = np.asarray(Image.open(REF_DIR / "pi-ship-bulwark-n.png").convert("RGBA"))
HULL_S_ARR = np.asarray(Image.open(REF_DIR / "pi-ship-hull-s.png").convert("RGBA"))


def deck_px(ship_x: int, master_y: int) -> RGBA:
    """Exact 64x64 seamless teak deck pixel phase-locked to (x0, yBase)."""
    p = DECK_ARR[master_y % 64, ship_x % 64]
    return (int(p[0]), int(p[1]), int(p[2]), 255)


def bulwark_n_px(xm: int, y_local: int) -> RGBA:
    """Exact pixel from `pi-ship-bulwark-n.png` (`32x32`)."""
    p = BULWARK_N_ARR[max(0, min(31, y_local)), xm % 32]
    return (int(p[0]), int(p[1]), int(p[2]), int(p[3]))


def hull_s_px(xm: int, y_local: int) -> RGBA:
    """Exact pixel from `pi-ship-hull-s.png` (`32x48`)."""
    p = HULL_S_ARR[max(0, min(47, y_local)), xm % 32]
    return (int(p[0]), int(p[1]), int(p[2]), int(p[3]))


def hgrain(x: int, y: int, salt: int = 0) -> int:
    xm = x % 32
    return ((xm * 13 + (xm // 4) * 7 + y * 29 + salt * 17) ^ (xm * 3)) & 15


def wake_wave(x: int, period: int = 32) -> float:
    a = 2.0 * math.pi * (x % period) / float(period)
    return 0.75 * math.sin(a + 0.6) + 0.45 * math.cos(2.0 * a - 0.4)


# ==============================================================================
# 1. Repeatable Quarterdeck North Taffrail (`pi-gal-qd-rail-n.png`, `32x32`, `y_rel=1..2`)
# ==============================================================================
def qd_rail_n_col(xm: int, y: int) -> RGBA:
    """Base column profile for Raised Quarterdeck North Taffrail (y=0..31)."""
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    ch = R["cha"]
    rd = R["red"]
    yl = R["yellow"]
    g = hgrain(xm, y, 11)

    if y <= 3:
        return CLEAR
    if y == 4:
        return dw[1]
    if y == 5:
        return cd[6] if g % 4 != 0 else yl[4]
    if y == 6:
        return cd[5] if g < 11 else fw[5]
    if y == 7:
        return fw[4] if g % 3 != 0 else cd[4]
    if y == 8:
        return cd[3] if g < 10 else wd[5]
    if y == 9:
        return dw[2]
    # Royal crimson & gold frieze strip under top taffrail cap (y=10..13)
    if y == 10:
        return ch[6] if (xm % 4 != 0) else yl[4]
    if y == 11:
        return rd[3] if g < 11 else rd[2]
    if y == 12:
        return rd[1] if g < 12 else rd[0]
    if y == 13:
        return dw[1]
    # Turned mahogany balustrade & recessed dark oak panelling (y=14..26)
    in_baluster = (xm % 8) in (2, 3, 4)
    if 14 <= y <= 25:
        if in_baluster:
            bx = (xm % 8) - 2
            if y in (14, 25):
                return ch[4]
            if bx == 0:
                return fw[4] if y not in (18, 19) else yl[4]
            if bx == 1:
                return cd[3] if y not in (18, 19) else ch[6]
            return wd[2]
        # Recessed dark wood panel behind balusters
        if y in (14, 21):
            return dw[1]
        if y in (15, 22):
            return wd[3] if g < 10 else wd[2]
        return dw[3] if g < 10 else dw[2]
    # Heavy waterway timber & deck seam (y=26..31)
    if y == 26:
        return dw[1]
    if y == 27:
        return cd[4] if g < 10 else fw[3]
    if y == 28:
        return wd[4] if g < 11 else wd[3]
    if y == 29:
        return wd[2]
    if y == 30:
        return dw[1]
    return dw[2]


def build_qd_rail_n() -> Canvas:
    c = Canvas(32, 32)
    ch = R["cha"]
    yl = R["yellow"]
    dw = R["darkwood"]
    st = R["steel"]

    for y in range(32):
        for x in range(32):
            c.p(x, y, qd_rail_n_col(x, y))

    # Carved brass-capped stanchion posts at x=0..2 / x=15..17 / x=30..31 (tileable!)
    for px in (0, 16):
        # Brass finial ball rising to y=2..4
        c.rect(px, 3, px + 2, 4, ch[5])
        c.p(px + 1, 2, yl[4])
        c.p(px + 1, 3, yl[5])
        c.p(px, 2, dw[1])
        c.p(px + 2, 2, dw[1])
        # Heavy oak post down through bulwark
        for py in range(5, 30):
            c.p(px, py, ch[4] if py < 10 else R["wood"][4])
            c.p(px + 1, py, yl[3] if py in (5, 10) else R["cedar"][4])
            c.p(px + 2, py, dw[2])

    # Swivel gun bronze Pintle & Belaying Ring at x=8..11
    c.rect(8, 7, 11, 9, st[2])
    c.rect(9, 6, 10, 8, st[4])
    c.p(9, 6, st[5])
    # Brass mooring ring on lower panel at x=23..25
    c.rect(23, 19, 25, 22, dw[1])
    c.p(24, 19, yl[4])
    c.p(23, 20, ch[5])
    c.p(25, 20, ch[4])
    c.p(24, 21, ch[5])
    return c


# ==============================================================================
# 2. Repeatable Stern Castle Gallery South Hull (`pi-gal-qd-hull-s.png`, `32x96`, `y_rel=10..15`)
# ==============================================================================
def qd_hull_s_col(xm: int, y: int) -> RGBA:
    """Base column profile for 6-tile-tall (`96px`) Stern Castle South Gallery Hull."""
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    ch = R["cha"]
    rd = R["red"]
    yl = R["yellow"]
    sl = R["soil"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    g = hgrain(xm, y, 23)

    # Row y_rel=10 (y=0..15): Raised Quarterdeck South Balustrade Rail
    if y <= 1:
        return CLEAR
    if y == 2:
        return dw[2]
    if y == 3:
        return cd[6] if g % 4 != 0 else yl[5]
    if y == 4:
        return cd[5] if g < 11 else fw[5]
    if y == 5:
        return fw[4] if g < 10 else cd[4]
    if y == 6:
        return dw[1]
    # Short turned gallery rail slots (y=7..11)
    if 7 <= y <= 11:
        if (xm % 4) in (1, 2):
            return cd[4] if (xm % 4) == 1 else wd[4]
        return dw[1] if y in (7, 11) else dw[2]
    if y == 12:
        return ch[6] if (xm % 3 != 0) else yl[4]
    if y == 13:
        return ch[4] if g < 10 else sl[3]
    if y == 14:
        return dw[1]
    if y == 15:
        return dw[0]

    # Rows y_rel=11..12 (y=16..47): Royal Crimson Frieze & Illuminated Captain's Gallery Band
    if 16 <= y <= 20:
        if y == 16:
            return rd[3] if g < 10 else rd[4]
        if y in (17, 18):
            return rd[2] if g < 11 else rd[1]
        if y == 19:
            return rd[0]
        return ch[5] if (xm % 2 == 0) else ch[4]
    if 21 <= y <= 41:
        # Carved teak gallery wall between leaded windows
        plank_ry = (y - 21) % 5
        if plank_ry == 4:
            return dw[1]
        if plank_ry == 0:
            return wd[5] if g < 10 else cd[3]
        if plank_ry in (1, 2):
            return wd[4] if g < 11 else wd[3]
        return dw[4]
    if y == 42:
        return dw[0]
    if y == 43:
        return yl[4] if (xm % 4 != 0) else ch[6]
    if y == 44:
        return ch[5] if g < 10 else ch[4]
    if y == 45:
        return ch[3]
    if y in (46, 47):
        return dw[0] if y == 46 else dw[1]

    # Rows y_rel=13..14 (y=48..79): Heavy Tumblehome Lower Gundeck Clinker Strakes
    if 48 <= y <= 79:
        course = (y - 48) // 4
        ry = (y - 48) % 4
        if ry == 3:
            return dw[0] if course >= 4 else dw[1]
        if course <= 1:
            if ry == 0:
                return wd[4] if g < 10 else sl[2]
            return wd[3] if ry == 1 else dw[4]
        if course <= 4:
            if ry == 0:
                return dw[5] if g < 10 else wd[3]
            return dw[4] if ry == 1 else dw[3]
        # Deep lower hull curving into shadow (course 5..7)
        if ry == 0:
            return dw[4] if g < 9 else dw[3]
        return dw[2] if ry == 1 else dw[1]

    # Row y_rel=15 (y=80..95): Copper/Moss Waterline + Frothy White Stern-Quarter Wake
    w = wake_wave(xm, 32)
    if 80 <= y <= 84:
        if y == 80:
            return ms[0] if g < 9 else dw[1]
        if y in (81, 82):
            return tl[1] if (g + xm) % 3 == 0 else ms[1]
        if y == 83:
            return tl[2] if g < 9 else ms[2]
        return ms[3] if w > 0.1 else tl[2]
    foam_top = 85 + int(round(w * 0.8))
    foam_bot = 92 + int(round(w * 1.1))
    if y < foam_top:
        return tl[2]
    if y == foam_top:
        return wh[6]
    if y == foam_top + 1:
        return cw[5] if (xm + y) % 3 != 0 else wh[6]
    if y <= foam_bot - 3:
        return gl[6] if (g < 10) else cw[4]
    if y == foam_bot - 2:
        return gl[5] if (xm % 2 == 0) else tl[4]
    if y == foam_bot - 1:
        return gl[3] if (xm % 3 != 2) else CLEAR
    if y == foam_bot and (xm % 4 in (0, 1)):
        return gl[2]
    return CLEAR


def stamp_gallery_window(c: Canvas, x0: int, y0: int, w: int = 11, h: int = 18) -> None:
    """Ornate arched gilded Captain's Gallery window with warm candlelit leaded panes."""
    dw = R["darkwood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]

    # Outer carved gilt arch & frame
    for dy in range(h):
        for dx in range(w):
            is_top_corner = (dy == 0 and dx in (0, 1, w - 2, w - 1)) or (dy == 1 and dx in (0, w - 1))
            if is_top_corner:
                continue
            c.p(x0 + dx, y0 + dy, dw[0])

    # Golden pilaster border
    for dy in range(1, h - 1):
        for dx in range(1, w - 1):
            if dy == 1 and dx in (1, w - 2):
                continue
            is_border = (
                dx in (1, w - 2)
                or dy in (1, h - 2)
                or (dy == 2 and dx in (2, w - 3))
            )
            if is_border:
                col = yl[4] if (dy < 5 or dx == 1) else ch[5]
                c.p(x0 + dx, y0 + dy, col)
            else:
                # Warm glowing amber lantern interior + diamond/cross muntins
                gx = dx - 2
                gy = dy - 2
                cx = (w - 5) / 2.0
                cy = (h - 6) / 2.0
                dist = math.hypot((gx - cx) / max(1.0, cx), (gy - cy) / max(1.0, cy))
                if gx == int(round(cx)) or gy in (4, 9):
                    # Dark lead muntin bar
                    c.p(x0 + dx, y0 + dy, dw[2] if gy < 6 else dw[1])
                elif dist < 0.42:
                    c.p(x0 + dx, y0 + dy, rt[6])
                elif dist < 0.72:
                    c.p(x0 + dx, y0 + dy, og[5])
                elif dist < 0.98:
                    c.p(x0 + dx, y0 + dy, og[4])
                else:
                    c.p(x0 + dx, y0 + dy, og[3])

    # Keystone ornament at arch crown
    mid = x0 + w // 2
    c.p(mid, y0, yl[5])
    c.p(mid, y0 + 1, yl[5])
    # Sill brackets
    c.p(x0 + 1, y0 + h, ch[5])
    c.p(x0 + 2, y0 + h, yl[4])
    c.p(x0 + w - 3, y0 + h, yl[4])
    c.p(x0 + w - 2, y0 + h, ch[4])


def stamp_lower_gunport(c: Canvas, x0: int, y0: int) -> None:
    """12x12 recessed iron-bound lower gundeck port with gleaming bronze/steel muzzle."""
    dw = R["darkwood"]
    rd = R["red"]
    st = R["steel"]
    ch = R["cha"]
    yl = R["yellow"]

    # Crimson-lined open gunport lid hinged at top (y0..y0+3)
    c.rect(x0, y0, x0 + 11, y0 + 11, dw[0])
    c.rect(x0 + 1, y0 + 1, x0 + 10, y0 + 2, rd[2])
    c.hline(x0 + 1, x0 + 10, y0, ch[5])
    c.p(x0 + 2, y0 - 1, yl[4])
    c.p(x0 + 9, y0 - 1, yl[4])
    # Dark interior recess (y0+3..y0+10)
    c.rect(x0 + 1, y0 + 3, x0 + 10, y0 + 10, st[0])
    c.hline(x0 + 1, x0 + 10, y0 + 10, rd[1])
    # Cannon muzzle ring centered in port
    c.rect(x0 + 4, y0 + 5, x0 + 7, y0 + 8, st[2])
    c.p(x0 + 5, y0 + 5, st[5])
    c.p(x0 + 6, y0 + 5, st[4])
    c.rect(x0 + 5, y0 + 6, x0 + 6, y0 + 7, dw[0])


def stamp_panoramic_gallery_window(c: Canvas, x0: int = 3, y0: int = 21, w: int = 26, h: int = 20) -> None:
    """Wide, regal 4-pane Captain's State-Room Gallery Bay Window with crimson valance & gilt mullions."""
    dw = R["darkwood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    rd = R["red"]

    # Outer carved dark-oak & gilded frame (`26x20`)
    for dy in range(h):
        for dx in range(w):
            if dy == 0 and dx in (0, 1, w - 2, w - 1):
                continue
            c.p(x0 + dx, y0 + dy, dw[0])

    for dy in range(1, h - 1):
        for dx in range(1, w - 1):
            if dy == 1 and dx in (1, w - 2):
                continue
            is_frame = dx in (1, w - 2) or dy in (1, h - 2)
            is_mullion = dx in (7, 12, 13, 18)
            if is_frame:
                c.p(x0 + dx, y0 + dy, yl[4] if (dy <= 3 or dx == 1) else ch[5])
            elif is_mullion:
                # Central double gilt pilaster (12..13) + side mullions (7, 18)
                c.p(x0 + dx, y0 + dy, yl[4] if dx == 12 else (ch[5] if dx == 13 else dw[1]))
            elif dy in (2, 3):
                # Draped crimson velvet valance inside top of gallery window!
                c.p(x0 + dx, y0 + dy, rd[3] if dy == 2 else (yl[4] if dx % 3 == 0 else rd[1]))
            elif dy in (9, 14):
                # Horizontal lead glazing bars
                c.p(x0 + dx, y0 + dy, dw[2])
            else:
                # Warm glowing candlelit interior gradient
                pane_cx = 4.5 if dx < 7 else (9.5 if dx < 12 else (15.5 if dx < 18 else 21.0))
                dist_x = abs(dx - pane_cx) / 3.0
                dist_y = abs(dy - 10.5) / 7.5
                rad = math.hypot(dist_x * 0.7, dist_y * 0.85)
                if rad < 0.45:
                    c.p(x0 + dx, y0 + dy, rt[6])
                elif rad < 0.78:
                    c.p(x0 + dx, y0 + dy, og[5])
                else:
                    c.p(x0 + dx, y0 + dy, og[4])

    # Carved golden crown crest & sill corbels
    mid = x0 + w // 2
    c.rect(mid - 1, y0, mid, y0 + 1, yl[5])
    for sx in (x0 + 3, x0 + 12, x0 + w - 4):
        c.p(sx, y0 + h, yl[4])
        c.p(sx + 1, y0 + h, ch[5])


def build_qd_hull_s() -> Canvas:
    c = Canvas(32, 96)
    ch = R["cha"]
    yl = R["yellow"]
    dw = R["darkwood"]

    for y in range(96):
        for x in range(32):
            c.p(x, y, qd_hull_s_col(x, y))

    # Gilded end pilasters at x=0..1 and x=30..31
    for px in (0, 30):
        for py in range(16, 43):
            c.p(px, py, yl[4] if py in (16, 20, 41) else ch[5])
            if px + 1 < 32:
                c.p(px + 1, py, dw[1] if py not in (16, 41) else ch[4])

    # Wide panoramic 4-pane Captain's State-Room Gallery Bay Window!
    stamp_panoramic_gallery_window(c, 3, 21, 26, 20)

    # Lower gundeck port centered at x=10..21, y=56..67
    stamp_lower_gunport(c, 10, 56)
    return c


# ==============================================================================
# 3. Sculpted Tapered Stern Castle Transom & 3 Golden Lanterns (`64x240`, `y_rel=1..15`)
# ==============================================================================
def draw_stern_lantern(c: Canvas, cx: int, cy: int, grand: bool = False) -> None:
    """Wrought-iron & gilded brass hexagonal stern lantern overhanging the wake."""
    dw = R["darkwood"]
    st = R["steel"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]

    rx = 5 if grand else 4
    ry = 7 if grand else 5

    # Wrought-iron curved goose-neck bracket attaching rightward to transom
    c.line(cx + rx - 1, cy + 2, cx + rx + 8, cy + 4, st[1], 2)
    c.line(cx + rx, cy + 1, cx + rx + 7, cy + 3, st[3], 1)
    c.line(cx + 1, cy + ry, cx + rx + 7, cy + ry - 1, st[2], 1)

    # Conical gilded brass dome roof & finial spire
    c.p(cx, cy - ry - 3, yl[5])
    c.vline(cx, cy - ry - 2, cy - ry, ch[6])
    for dy in range(3):
        hw = 1 + dy + (1 if grand and dy == 2 else 0)
        c.hline(cx - hw, cx + hw, cy - ry + dy, yl[4] if dy == 1 else ch[5])
        c.p(cx - hw, cy - ry + dy, dw[1])
        c.p(cx + hw, cy - ry + dy, dw[1])

    # Glowing tapered glass body
    y_top = cy - ry + 3
    y_bot = cy + ry - 2
    for py in range(y_top, y_bot + 1):
        t = (py - y_top) / max(1.0, float(y_bot - y_top))
        hw = int(round(rx - t * 1.2))
        for px in range(cx - hw, cx + hw + 1):
            if px in (cx - hw, cx + hw):
                c.p(px, py, dw[0])
            elif px == cx:
                # Central brass mullion bar
                c.p(px, py, ch[5] if py % 3 != 0 else yl[5])
            else:
                d = abs(px - cx) / max(1.0, float(hw))
                dy_n = abs(py - (y_top + y_bot) * 0.45) / max(1.0, (y_bot - y_top) * 0.55)
                rad = math.hypot(d * 0.8, dy_n * 0.85)
                if rad < 0.48:
                    c.p(px, py, rt[6])
                elif rad < 0.78:
                    c.p(px, py, og[5])
                else:
                    c.p(px, py, og[4])

    # Gilded base cup & pendant drop
    c.hline(cx - (rx - 1), cx + (rx - 1), y_bot + 1, ch[5])
    c.hline(cx - (rx - 2), cx + (rx - 2), y_bot + 2, dw[1])
    c.p(cx, y_bot + 2, yl[4])
    c.p(cx, y_bot + 3, ch[5])


def build_master_stern() -> Canvas:
    """Master Stern Canvas (`64x240`, `dx=0..3`, `y_rel=1..15`, local `y = master_y - 16`)."""
    W, H = 64, 240
    c = Canvas(W, H)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    ch = R["cha"]
    rd = R["red"]
    yl = R["yellow"]
    st = R["steel"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Quarterdeck planform curves inward toward the stern (tapered Spanish galleon round-tuck):
    # At x=63 (east join to qd_mid):
    #   North rail spans y=4..31 (y_rel=1..2)
    #   Walkable Quarterdeck spans y=32..145 (y_rel=3..9 + top 2px of y_rel=10)
    #   South balustrade + gallery hull spans y=146..236 (y_rel=10..15)
    def n_outer(x: int) -> float:
        if x >= 58:
            return 4.0
        u = (58.0 - x) / 38.0
        return 4.0 + 25.0 * (u ** 2.05)

    def s_rail_top(x: int) -> float:
        if x >= 58:
            return 146.0
        u = (58.0 - x) / 38.0
        return 146.0 - 22.0 * (u ** 2.05)

    def hull_bot(x: int) -> float:
        if x >= 58:
            return 228.0
        u = (58.0 - x) / 38.0
        return 228.0 - 18.0 * (u ** 1.85)

    # 1) Churning trailing V-plume stern rudder wake (x=2..63, y=196..238)
    for x in range(2, W):
        if x >= 18:
            hb = int(round(hull_bot(x)))
        else:
            hb = int(round(hull_bot(18) - (18 - x) * 0.4))
        w = wake_wave(x, 32)
        wake_top = hb - 2 + int(round(w * 0.8))
        spread = 8 if x >= 28 else int(round(8 + (28 - x) * 0.32))
        wake_bot = min(H - 2, hb + spread + int(round(w * 1.1)))
        for y in range(max(188, wake_top), wake_bot + 1):
            t = (y - wake_top) / max(1.0, float(wake_bot - wake_top))
            h = hgrain(x, y, 41)
            # Break up western trailing plume organically
            if x < 18 and ((x + y * 3) % 5 >= int(1 + (x / 4.5))):
                continue
            if t < 0.22:
                c.p(x, y, wh[6] if (x + y) % 3 != 0 else cw[5])
            elif t < 0.48:
                c.p(x, y, cw[5] if h < 9 else gl[6])
            elif t < 0.72:
                c.p(x, y, gl[5] if (x + y) % 2 == 0 else tl[4])
            elif t < 0.88:
                if (x + y) % 2 == 0:
                    c.p(x, y, gl[3])
            else:
                if (x + y) % 3 == 0:
                    c.p(x, y, gl[2])

    # 2) Paint column-by-column curved Quarterdeck, North/West Taffrail & South Gallery Hull (x=18..63)
    for x in range(18, W):
        xm = x % 32
        no = int(round(n_outer(x)))
        ni = no + 27  # inner base of north bulwark (31 at x>=56 -> exact match to qd_rail_n!)
        sr = int(round(s_rail_top(x)))
        hb = int(round(hull_bot(x)))

        # West transom rail closure thickness (at x=18..29, closes north-to-south!)
        west_inner_x = 30
        for y in range(no, hb + 1):
            master_y = y + 16
            if x >= 58:
                # Pure 0px seam transition band to `qd-rail-n`, deck, and `qd-hull-s`!
                if y <= 31:
                    px = qd_rail_n_col(xm, y)
                    if px[3] == 255:
                        c.p(x, y, px)
                elif y <= 145:
                    c.p(x, y, deck_px(x, master_y))
                else:
                    hy = y - 144
                    if 0 <= hy < 96:
                        px = qd_hull_s_col(xm, hy)
                        if px[3] == 255:
                            c.p(x, y, px)
                continue

            # Curved western transom outer boundary across full height (no .. hb)
            y_mid = 88.0
            dy_norm = abs(y - y_mid) / 76.0
            x_outer_curve = 18.0 + 7.5 * (max(0.0, dy_norm - 0.35) ** 1.8)
            if x < int(round(x_outer_curve)):
                continue

            # North curved taffrail (no .. ni)
            if y <= ni:
                ry = int(round((y - no) * 27.0 / max(1.0, float(ni - no)))) + 4
                px = qd_rail_n_col(xm, max(4, min(31, ry)))
                if px[3] == 255:
                    c.p(x, y, px)
            # South raised rail + Stern Castle Gallery exterior (sr .. hb)
            elif y >= sr:
                hy = 2 + int(round((y - sr) * 82.0 / max(1.0, float(hb - sr))))
                px = qd_hull_s_col(xm, max(2, min(85, hy)))
                if px[3] == 255:
                    c.p(x, y, px)
            # Between ni and sr: curved West Transom Taffrail Wall or Walkable Quarterdeck!
            else:
                x_transom_outer = x_outer_curve
                x_transom_inner = x_transom_outer + 11.0
                if x <= int(round(x_transom_inner)):
                    dx_w = x - int(round(x_transom_outer))
                    g = hgrain(x, y, 53)
                    if dx_w == 0:
                        c.p(x, y, dw[0])
                    elif dx_w in (1, 2):
                        # Carved golden transom crest border
                        c.p(x, y, yl[4] if (y % 6 != 0) else ch[6])
                    elif dx_w in (3, 4):
                        # Crimson royal stern panel
                        c.p(x, y, rd[2] if g < 10 else rd[3])
                    elif dx_w in (5, 6, 7, 8):
                        # Sunlit mahogany taffrail cap
                        c.p(x, y, cd[5] if dx_w in (5, 6) else fw[4])
                    elif dx_w == 9:
                        c.p(x, y, wd[3])
                    else:
                        # Crisp 2px inner shadow onto aft quarterdeck planks
                        c.p(x, y, dw[2])
                else:
                    c.p(x, y, deck_px(x, master_y))

    # 3) Heavy Oak Rudder Post, Bronze Pintle Straps & Carved SW Stern Gallery Window
    # Rudder emerging under the SW stern counter (x=15..22, y=184..220)
    for ry in range(184, 218):
        rx0 = 15 + (ry - 184) // 10
        c.p(rx0, ry, dw[0])
        c.p(rx0 + 1, ry, wd[3])
        c.p(rx0 + 2, ry, wd[4])
        c.p(rx0 + 3, ry, dw[3])
        c.p(rx0 + 4, ry, dw[1])
        if ry in (190, 200, 210):
            # Bronze rudder gudgeon & pintle strap extending right onto hull
            c.hline(rx0 + 1, rx0 + 12, ry, ch[5])
            c.hline(rx0 + 2, rx0 + 11, ry + 1, dw[1])
            c.p(rx0 + 5, ry, yl[4])
            c.p(rx0 + 9, ry, yl[4])

    # Angled glowing Stern-Quarter Captain's Gallery windows (`x=32..42` & `x=47..57`)
    stamp_gallery_window(c, 32, 165, 10, 17)
    stamp_gallery_window(c, 46, 166, 11, 18)
    # Lower stern-quarter gunport at x=40..51, y=198
    stamp_lower_gunport(c, 40, 198)

    # 4) Carved Golden Winged Transom Crest on West Taffrail (`x=19..25, y=76..102`)
    for py in range(80, 98):
        c.p(20, py, yl[4])
        c.p(21, py, yl[5] if 85 <= py <= 92 else ch[6])
        c.p(22, py, rd[3] if 84 <= py <= 93 else ch[5])

    # 5) Three Overhanging Wrought-Iron & Gold Stern Lanterns (`x=5..19`)
    draw_stern_lantern(c, 16, 29, grand=False)   # Port NW stern lantern
    draw_stern_lantern(c, 8, 88, grand=True)     # Grand Central Admiral's Stern Beacon
    draw_stern_lantern(c, 16, 139, grand=False)  # Starboard SW stern lantern

    # 6) Aft Raked Mahogany Ensign Flagstaff & Wind-Whipped Pirate Stern Flag (`x=22..50, y=1..22`)
    # Rises cleanly from the upper NW stern taffrail (`26, 20`) up into open ocean sky (`20, 2`),
    # flying a proud Charcoal & Crimson Pirate Stern Ensign above the rail with ZERO transom clutter!
    c.rect(24, 18, 27, 21, dw[0])
    c.rect(25, 19, 26, 20, yl[4])
    kr = R["kuro"]
    for dx in range(0, 22):
        u = dx / 21.0
        wave = int(round(1.4 * math.sin(u * math.pi * 2.2)))
        fy0 = 3 + wave + int(round(u * 1.2))
        fh = 9 - int(round(2.2 * u))
        fx = 22 + dx
        for dy in range(fh + 1):
            fy = fy0 + dy
            if dy in (0, fh) or dx == 21:
                c.p(fx, fy, dw[0])
            elif dy in (1, fh - 1):
                c.p(fx, fy, rd[3] if dy == 1 else rd[2])
            elif 6 <= dx <= 11 and 3 <= dy <= 5:
                c.p(fx, fy, dw[0] if (dx in (7, 10) and dy == 4) else wh[6])
            else:
                c.p(fx, fy, kr[3] if dy <= 4 else kr[2])
    c.line(25, 20, 20, 2, dw[0], 2)
    c.line(25, 19, 21, 2, cd[5], 1)
    c.rect(19, 1, 21, 2, yl[5])

    return c


# ==============================================================================
# 4. Stepped Forecastle, Parabolic Cutwater Bow, Figurehead & Bowsprit (`160x208`, `y_rel=2..14`)
# ==============================================================================
def build_master_bow() -> Canvas:
    """Master Bow Canvas (`160x208`, `dx=0..9`, `y_rel=2..14`, local `y = master_y - 32`).

    Local y mapping (`master_y = y + 32`):
      y_rel = 2  -> y =   0..15   (Forecastle stepped North rail top!)
      y_rel = 3  -> y =  16..31   (Waist North bulwark top at x=0!)
      y_rel = 4  -> y =  32..47   (Waist North bulwark inner wall at x=0!)
      y_rel = 5..11 -> y = 48..159 (Waist walkable deck at x=0; center y_rel=8 -> y=96..111)
      y_rel = 12 -> y = 160..175  (Waist South rail at x=0!)
      y_rel = 13 -> y = 176..191  (Waist South gunport hull at x=0!)
      y_rel = 14 -> y = 192..207  (Waist South waterline & foam at x=0!)
    """
    W, H = 160, 208
    c = Canvas(W, H)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    ch = R["cha"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]
    cr = R["cream"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Exact seam lock at x=0..3:
    # Waist North Bulwark is at local y=16..47 (`bulwark_n_px(x, y - 16)`).
    # At dx=0 (x=0..15), Forecastle Hance Scroll steps North Rail UP by 16px (from y=21 to y=5)
    # and South Rail UP by 16px (from y=162 to y=146)!
    PROW_X = 104  # Sharp prow stempost tip at dx=6.5, local y=86 (y_rel=7)
    PROW_Y = 86.0

    def n_rail_outer(x: int) -> float:
        if x <= 3:
            return 21.0
        if x <= 14:
            # Smooth 16px upward S-curve hance step onto Forecastle!
            t = (x - 3) / 11.0
            s = t * t * (3.0 - 2.0 * t)
            return 21.0 - 16.0 * s
        # Parabolic sleek galleon bow taper from (x=14, y=5) to (x=PROW_X, y=PROW_Y - 6)
        u = (x - 14) / float(PROW_X - 14)
        return 5.0 + (PROW_Y - 11.0) * (u ** 1.85)

    def n_rail_thick(x: int) -> float:
        if x <= 14:
            return 26.0 - 4.0 * max(0.0, (x - 3) / 11.0)
        u = (x - 14) / float(PROW_X - 14)
        return 22.0 * (1.0 - 0.52 * (u ** 1.3))

    def s_rail_outer(x: int) -> float:
        if x <= 3:
            return 162.0
        if x <= 14:
            # Smooth 16px upward hance step onto Forecastle South Rail!
            t = (x - 3) / 11.0
            s = t * t * (3.0 - 2.0 * t)
            return 162.0 - 16.0 * s
        # Parabolic sleek bow taper from (x=14, y=146) up to (x=PROW_X, y=PROW_Y + 6)
        u = (x - 14) / float(PROW_X - 14)
        return 146.0 - (146.0 - (PROW_Y + 6.0)) * (u ** 1.72)

    def cutwater_bot(x: int) -> float:
        """Sleek raked galleon cutwater waterline locked to y=200 (0px foam seam with hull-s y=41!)"""
        if x <= 3:
            return 200.0
        u = (x - 3) / float(PROW_X + 6 - 3)
        return 200.0 - 94.0 * (u ** 1.78)

    # 1) Paint Waist-to-Forecastle Left Seam + Curved Bow Deck + North Bulwark + South Raked Cutwater Hull
    for x in range(0, PROW_X + 8):
        # Exact 0px Waist seam on x=0..2!
        if x <= 2:
            for y in range(16, 48):
                px = bulwark_n_px(x, y - 16)
                if px[3] == 255:
                    c.p(x, y, px)
            for y in range(48, 162):
                c.p(x, y, deck_px(x, y + 32))
            for y in range(160, 208):
                px = hull_s_px(x, y - 160)
                if px[3] == 255:
                    c.p(x, y, px)
            continue

        no = int(round(n_rail_outer(x)))
        nth = int(round(n_rail_thick(x)))
        ni = no + nth
        sr = int(round(s_rail_outer(x)))
        cb = int(round(cutwater_bot(x)))

        # Past PROW_X, the solid oak cutwater stem tapers into a sharp beakhead knee
        if x > PROW_X:
            stem_half = max(1, 8 - (x - PROW_X))
            y_top_stem = int(round(PROW_Y - stem_half))
            y_bot_stem = max(y_top_stem + 3, cb)
            for y in range(y_top_stem, y_bot_stem + 1):
                if y in (y_top_stem, y_bot_stem) or x == PROW_X + 7:
                    c.p(x, y, dw[0])
                elif y < y_top_stem + 4:
                    c.p(x, y, yl[4] if (x + y) % 2 == 0 else ch[5])
                else:
                    c.p(x, y, wd[3] if (y % 3 != 0) else dw[3])
            continue

        # A) North Curved Forecastle Bulwark (y = no .. min(ni, sr))
        for y in range(no, min(ni + 1, sr + 1)):
            ry = (y - no) / max(1.0, float(nth))
            g = hgrain(x, y, 61)
            if y == no:
                c.p(x, y, dw[1])
            elif ry < 0.14:
                c.p(x, y, cd[6] if g % 4 != 0 else fw[5])
            elif ry < 0.30:
                c.p(x, y, fw[4] if g < 10 else cd[4])
            elif ry < 0.40:
                c.p(x, y, dw[1])
            elif ry < 0.55:
                # Crimson & brass bow molding inside forecastle bulwark
                c.p(x, y, ch[5] if (x % 6 == 0) else rd[2])
            elif ry < 0.90:
                plank = int((y - no) // 4) % 2
                c.p(x, y, wd[3] if plank == 0 else dw[4])
            else:
                c.p(x, y, dw[1])

        # B) Walkable Forecastle Teak Deck / Beakhead Grating (`ni + 1 .. sr - 1`)
        if ni + 1 <= sr - 1:
            for y in range(ni + 1, sr):
                master_y = y + 32
                if x >= 76:
                    # Open wooden beakhead grating near the prow peak
                    gx = x % 4
                    gy = y % 4
                    if gx == 0 or gy == 0:
                        c.p(x, y, ch[5] if (gx == 0 and gy == 0) else wd[5])
                    else:
                        c.p(x, y, dw[1])
                else:
                    c.p(x, y, deck_px(x, master_y))

        # C) South Curved Forecastle Rail + Raked Cutwater Exterior Hull (`sr .. cb`)
        hull_h = max(6, cb - sr)
        for y in range(sr, cb + 1):
            dy = y - sr
            g = hgrain(x, y, 71)
            if dy == 0:
                c.p(x, y, dw[1])
            elif dy == 1:
                c.p(x, y, cd[6])
            elif dy <= 5:
                c.p(x, y, fw[4] if dy <= 3 else cd[3])
            elif dy == 6:
                c.p(x, y, dw[0])
            elif dy in (7, 8):
                # Gilded trailboard molding sweeping up to the figurehead!
                c.p(x, y, yl[4] if dy == 7 and (x % 3 != 0) else ch[5])
            elif dy in (9, 10) and x >= 44:
                # Royal crimson trailboard filigree ribbon near bow!
                c.p(x, y, rd[3] if dy == 9 else rd[1])
            elif dy == 11 and x >= 44:
                c.p(x, y, yl[3] if (x % 4 < 2) else ch[4])
            elif y >= cb - 4:
                # Sea-moss waterline along cutwater
                wy = cb - y
                if wy >= 3:
                    c.p(x, y, ms[0])
                elif wy == 2:
                    c.p(x, y, tl[1] if (x + y) % 2 == 0 else ms[1])
                else:
                    c.p(x, y, tl[2])
            else:
                # Curved clinker hull strakes following the upward bow sheer!
                sheer_y = dy - 9
                ry = sheer_y % 4
                tier = sheer_y // 4
                if ry == 3:
                    c.p(x, y, dw[0] if tier >= 3 else dw[1])
                elif tier <= 1:
                    c.p(x, y, wd[4] if ry == 0 else (wd[3] if ry == 1 else dw[4]))
                else:
                    c.p(x, y, dw[5] if ry == 0 else (dw[4] if ry == 1 else dw[2]))

        # D) Crisp Curling White & Turquoise Bow-Wave Spray (`cb + 1 .. cb + 7`)
        w = wake_wave(x, 24)
        spray_extra = 2 if 56 <= x <= 104 else 0
        foam_h = 5 + spray_extra + int(round(w * 0.9))
        for fy in range(1, foam_h + 1):
            py = cb + fy
            if py >= H:
                break
            if fy <= 2:
                c.p(x, py, wh[6] if (x + fy) % 4 != 0 else cw[5])
            elif fy <= 3 + (1 if spray_extra else 0):
                c.p(x, py, gl[6] if (x + py) % 2 == 0 else cw[4])
            elif fy == foam_h - 1:
                if (x + py) % 2 == 0:
                    c.p(x, py, gl[4])
            elif fy == foam_h and (x % 3 == 0):
                c.p(x, py, gl[2])

    # 2) Sculpted 3/4 West-Facing Forecastle Step Bulkhead & Centered Carved Oak Stairs (`x=4..15`)
    # Strictly within `rx=0` (`x=0..15`) so `rx=1` (`x=16..31`) stays a wide open Forecastle Promenade!
    for y_start, y_end in ((26, 80), (110, 149)):
        for y in range(y_start, y_end):
            c.p(4, y, dw[2])
            c.p(5, y, dw[0])
            stave_band = (y // 4) % 2
            c.p(6, y, wd[2])
            c.p(7, y, wd[3] if stave_band == 0 else dw[4])
            c.p(8, y, wd[4] if stave_band == 0 else wd[3])
            c.p(9, y, rd[2] if (y % 6 != 0) else yl[4])
            c.p(10, y, dw[1])
            c.p(11, y, ch[5] if (y % 4 == 0) else wd[3])
            c.p(12, y, cd[6])
            c.p(13, y, fw[4])
            c.p(14, y, cd[4])
            c.p(15, y, dw[1])

    # Crisp 4-Tread 3/4 Climbing Oak Forecastle Companionway Stairs (`x=4..19, y=80..109`)
    # Climbs visibly UP-AND-EAST (`-6px` in Y!) from Waist (`x=4`) onto Raised Forecastle (`x=19`)!
    for sx in range(4, 20):
        step_i = (sx - 4) // 4
        pos_s = (sx - 4) % 4
        y_shift = -step_i * 2
        yt_s = 87 + y_shift
        yb_s = 107 + y_shift
        c.p(sx, yt_s - 2, dw[0])
        c.p(sx, yt_s - 1, cd[6] if sx % 4 != 0 else yl[4])
        c.p(sx, yt_s, wd[3])
        c.p(sx, yb_s, wd[3])
        c.p(sx, yb_s + 1, cd[5] if sx % 4 != 0 else yl[4])
        c.p(sx, yb_s + 2, dw[0])
        for sy in range(yt_s + 1, yb_s):
            if pos_s == 0:
                c.p(sx, sy, dw[0])
            elif pos_s == 1:
                c.p(sx, sy, cd[6] if sy % 4 != 0 else yl[4])
            elif pos_s == 2:
                c.p(sx, sy, fw[4])
            else:
                c.p(sx, sy, cd[4])

    # Brass Newel Posts framing Forecastle Stairs (`x=4..6` West & `x=13..15` East)
    for nx, ny_top, ny_bot in ((4, 84, 106), (13, 80, 102)):
        for ny in (ny_top, ny_bot):
            c.rect(nx, ny, nx + 2, ny + 3, dw[0])
            c.p(nx + 1, ny, yl[5])
            c.p(nx + 1, ny + 1, ch[5])

    # 3) Carved Timberheads along Curved Bow Rails
    for tx in (22, 36, 50, 64, 78, 90):
        nty = int(round(n_rail_outer(tx)))
        sty = int(round(s_rail_outer(tx)))
        c.rect(tx, nty - 1, tx + 2, nty + 3, dw[1])
        c.rect(tx + 1, nty, tx + 1, nty + 2, ch[5])
        c.rect(tx, sty - 1, tx + 2, sty + 3, dw[1])
        c.rect(tx + 1, sty, tx + 1, sty + 2, ch[5])

    # 4) Forward Bow Gunport (`x=18..28, y=162..172`) & Hanging Forged-Iron Bower Anchor (`x=42..56`)
    stamp_lower_gunport(c, 18, 161)

    # Brass-rimmed Hawsehole + Iron Chain + Heavy Forged Anchor at x=44..56, y=144..172
    c.ellipse(48, 147, 3.2, 2.5, dw[0])
    c.ellipse(48, 147, 2.2, 1.6, ch[5])
    c.p(48, 147, dw[0])
    # Anchor chain & shank
    c.vline(48, 149, 167, st[1])
    c.vline(49, 149, 167, st[4])
    c.vline(50, 150, 166, dw[0])
    # Wooden anchor stock crossbar (y=153..155)
    c.rect(43, 153, 54, 155, dw[1])
    c.hline(44, 53, 154, ch[5])
    # Curved iron flukes (y=163..170)
    c.line(43, 162, 48, 168, st[3], 2)
    c.line(49, 168, 54, 162, st[4], 2)
    c.p(42, 161, st[5])
    c.p(55, 161, st[5])

    # 5) Sculpted Golden Sea-Dragon / Lion Figurehead (`x=96..121, y=75..103`)
    # Curved S-shaped gilded neck & swept fin rising out of the raked cutwater stem!
    for i in range(18):
        t = i / 17.0
        cx_f = 99.0 + 14.0 * (t ** 0.85)
        cy_f = 99.0 - 17.0 * t
        rad = 3.6 - 0.8 * abs(t - 0.55)
        c.ellipse(cx_f, cy_f, rad + 1.0, rad + 0.8, dw[0])
    for i in range(18):
        t = i / 17.0
        cx_f = 99.0 + 14.0 * (t ** 0.85)
        cy_f = 99.0 - 17.0 * t
        rad = 3.4 - 0.8 * abs(t - 0.55)
        c.ellipse(cx_f, cy_f, rad, rad * 0.85, og[4] if i % 2 == 0 else ch[6])
        c.ellipse(cx_f - 0.5, cy_f - 0.8, max(1.0, rad - 1.2), max(1.0, rad * 0.65 - 0.8), yl[5])
    # Swept golden mane / wing scroll trailing back onto the bow trailboard (x=93..105, y=88..96)
    c.line(93, 94, 106, 87, dw[0], 3)
    c.line(94, 93, 106, 87, yl[4], 1)
    c.line(95, 95, 105, 89, og[4], 1)
    # Fierce Sea-Dragon / Lion Head & Open Snout facing East -> (`x=111..121, y=76..86`)
    c.ellipse(114, 81, 4.5, 3.8, dw[0])
    c.ellipse(114, 81, 3.5, 2.8, og[4])
    c.ellipse(114, 80, 2.3, 1.8, yl[5])
    # Upper & lower roaring jaws facing East
    c.rect(116, 79, 121, 82, dw[0])
    c.hline(116, 120, 80, yl[5])
    c.hline(116, 119, 81, og[4])
    c.rect(116, 83, 120, 85, dw[0])
    c.hline(116, 119, 84, ch[6])
    # Ruby eye & swept golden horns/crest
    c.p(115, 80, rd[3])
    c.line(109, 77, 113, 79, yl[5], 1)
    c.line(108, 79, 112, 80, og[5], 1)

    # 6) Heroic 4.5-Tile Angled Bowsprit, Jibboom, Spritsail Yardarm & Rigging Stays
    # Rises from knighthead heel (`x=68, y=85`, aligned cleanly to `rx=4`!) out to tip (`x=156, y=38`)!
    bx0, by0 = 68, 85
    bx1, by1 = 156, 38

    # Bobstay chain & martingale stays under bowsprit (drawn BEFORE spar so spar sits in front)
    # Dolphin striker spar dropping down at x=122, y=56..72
    c.line(122, 56, 124, 72, dw[1], 2)
    c.line(122, 56, 123, 71, ch[5], 1)
    # Martingale stays from tip (155,39) -> dolphin striker tip (124,72) -> cutwater (105,89)
    c.line(155, 39, 124, 72, cr[2], 1)
    c.line(124, 72, 106, 90, cr[2], 1)
    # Upper Bobstay from mid-bowsprit (132, 51) -> figurehead chest (110, 94)
    c.line(132, 51, 110, 94, st[3], 1)
    # Taut Bow Headstays & Whisker Shrouds anchored 100% onto physical Forecastle Timberheads (ZERO sky cutoffs!)
    c.line(153, 39, 37, 8, cr[3], 1)   # Outer jibboom stay -> North Forecastle Timberhead (37, 8)
    c.line(138, 47, 65, 25, cr[2], 1)  # Inner headstay -> Bow Timberhead (65, 25)
    c.line(78, 36, 130, 51, cr[2], 1)  # Port whisker stay
    c.line(82, 118, 130, 53, cr[2], 1) # Starboard whisker stay

    # Sleek Wind-Caught Triangular Charcoal & Crimson Flying Jib Sail slung along Outer Stay (`x=68..151`)!
    kr = R["kuro"]
    jA = (151.0, 40.0)  # Tack at bowsprit tip
    jB = (58.0, 14.0)   # Head near North Forecastle stay
    jC = (84.0, 48.0)   # Clew sheeted toward bow rail
    for jy in range(14, 50):
        for jx in range(58, 152):
            # Barycentric coordinates in triangle (jA, jB, jC) with gentle wind belly curve
            den = (jB[1] - jC[1]) * (jA[0] - jC[0]) + (jC[0] - jB[0]) * (jA[1] - jC[1])
            w1 = ((jB[1] - jC[1]) * (jx - jC[0]) + (jC[0] - jB[0]) * (jy - jC[1])) / den
            w2 = ((jC[1] - jA[1]) * (jx - jC[0]) + (jA[0] - jC[0]) * (jy - jC[1])) / den
            w3 = 1.0 - w1 - w2
            # Concave catenary arch along the foot/leech (`w3` margin)
            arch = 0.08 * math.sin(max(0.0, min(1.0, w1 + 0.5 * w2)) * math.pi)
            if w1 >= 0.0 and w2 >= 0.0 and w3 >= arch:
                min_w = min(w1, w2, w3 - arch)
                if min_w < 0.032:
                    c.p(jx, jy, dw[0])
                elif min_w < 0.068:
                    c.p(jx, jy, rd[3] if w1 > 0.35 else rd[2])
                else:
                    c.p(jx, jy, kr[4] if (w1 > 0.35 and w2 < 0.35) else (kr[3] if w2 < 0.5 else kr[2]))
    # Taut jib sheet line from clew (84, 48) down to bow rail (79, 58)
    c.line(84, 48, 79, 58, cr[3], 1)

    # Bowsprit Heel & Bitts on Forecastle Deck (`x=64..72, y=80..91`, strictly inside `rx=4`!)
    c.rect(64, 80, 72, 91, dw[0])
    c.rect(65, 81, 71, 90, wd[3])
    c.rect(66, 82, 70, 88, cd[4])
    c.vline(67, 79, 91, ch[5])
    c.p(67, 79, yl[4])

    # Tapered Cylindrical Bowsprit & Jibboom Spar (`x=66..156`)
    steps = bx1 - bx0
    for i in range(steps + 1):
        t = i / float(steps)
        px = bx0 + i
        py = int(round(by0 + (by1 - by0) * t))
        half_r = int(round(4.2 * (1.0 - 0.58 * t)))
        is_band = (i in (12, 28, 46, 64, 80))
        for dy in range(-half_r - 1, half_r + 2):
            yy = py + dy
            if dy in (-half_r - 1, half_r + 1):
                c.p(px, yy, dw[0])
            elif is_band:
                c.p(px, yy, st[4] if dy < 0 else st[1])
            elif dy == -half_r:
                c.p(px, yy, cd[6])
            elif dy < 0:
                c.p(px, yy, fw[4])
            elif dy == 0:
                c.p(px, yy, cd[3])
            else:
                c.p(px, yy, wd[2])
    # Brass cap at bowsprit tip (`156, 38`)
    c.rect(155, 37, 157, 39, yl[5])
    c.p(158, 38, dw[0])

    # 3/4 Angled Spritsail Yardarm + Gasket-Furled Canvas Roll crossing bowsprit at `(124, 55)`
    yx0, yy0 = 113, 35
    yx1, yy1 = 135, 75
    yd_steps = yy1 - yy0
    for j in range(yd_steps + 1):
        u = j / float(yd_steps)
        yx = int(round(yx0 + (yx1 - yx0) * u))
        yy = yy0 + j
        # Tapered dark-oak yardarm
        c.p(yx - 1, yy, dw[0])
        c.p(yx, yy, cd[5])
        c.p(yx + 1, yy, wd[3])
        c.p(yx + 2, yy, dw[1])
        # Plump furled charcoal/cream spritsail canvas bundle slung along East side of yard
        if 4 <= j <= yd_steps - 4:
            gasket = (j % 7 == 0)
            c.p(yx + 2, yy, yl[4] if gasket else R["kuro"][5])
            c.p(yx + 3, yy, ch[5] if gasket else R["kuro"][3])
            c.p(yx + 4, yy, dw[0])

    return c


# ==============================================================================
# 5. QA Contact Sheet & Verification (`pv=0`, `av=0`, `#000000=0px`)
# ==============================================================================
def scale_nn(im: Image.Image, factor: int) -> Image.Image:
    return im.resize((im.width * factor, im.height * factor), Image.Resampling.NEAREST)


def main() -> None:
    pal = load_palette(PALETTE_PATH)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    qd_rail_n = build_qd_rail_n()
    qd_hull_s = build_qd_hull_s()
    master_stern = build_master_stern()
    master_bow = build_master_bow()

    # Slice Stern (`64x240`, `y_rel = 1..15`) into 3 zero-clip modular parts:
    #   nw:  y_rel = 1..4  (4x4 = 64x64,  local y = 0..63)
    #   mid: y_rel = 5..9  (4x5 = 64x80,  local y = 64..143)
    #   sw:  y_rel = 10..15(4x6 = 64x96,  local y = 144..239)
    stern_nw = master_stern.crop(0, 0, 64, 64)
    stern_mid = master_stern.crop(0, 64, 64, 80)
    stern_sw = master_stern.crop(0, 144, 64, 96)

    # Slice Bow (`160x208`, `y_rel = 2..14`) into 3 zero-clip modular parts:
    #   north: dx=0..9, y_rel = 2..5  (10x4 = 160x64, local y = 0..63)
    #   prow:  dx=0..9, y_rel = 6..9  (10x4 = 160x64, local y = 64..127)
    #   south: dx=0..7, y_rel = 10..14( 8x5 = 128x80, local y = 128..207)
    bow_north = master_bow.crop(0, 0, 160, 64)
    bow_prow = master_bow.crop(0, 64, 160, 64)
    bow_south = master_bow.crop(0, 128, 128, 80)

    parts: list[tuple[str, Canvas]] = [
        ("pi-gal-stern-nw", stern_nw),
        ("pi-gal-stern-mid", stern_mid),
        ("pi-gal-stern-sw", stern_sw),
        ("pi-gal-qd-rail-n", qd_rail_n),
        ("pi-gal-qd-hull-s", qd_hull_s),
        ("pi-gal-bow-north", bow_north),
        ("pi-gal-bow-prow", bow_prow),
        ("pi-gal-bow-south", bow_south),
    ]

    manifest_items = []
    for name, cv in parts:
        out_p = cv.save(PARTS_DIR / f"{name}.png")
        im = Image.open(out_p).convert("RGBA")
        v = verify_part_image(out_p, pal)
        assert v.palette_violations == 0, f"{name}: pv={v.palette_violations}"
        assert v.alpha_violations == 0, f"{name}: av={v.alpha_violations}"
        assert v.pure_black_pixels == 0, f"{name}: pure_black={v.pure_black_pixels}"
        assert v.ok, f"{name}: {v.errors}"
        sha = pixel_sha256(im)
        manifest_items.append({
            "id": name,
            "size": [im.width, im.height],
            "sha256": sha,
            "pv": v.palette_violations,
            "av": v.alpha_violations,
            "black": v.pure_black_pixels,
            "dark0": round(v.interior_dark0_ratio, 4),
        })
        print(
            f"[hull-v3] {name:20s} {im.width:3d}x{im.height:<3d} "
            f"pv=0 av=0 black=0 dark0={v.interior_dark0_ratio:.3f} sha={sha[:12]}"
        )

    (OUT_ROOT / "manifest.json").write_text(
        json.dumps({"version": 3, "parts": manifest_items}, indent=2) + "\n",
        encoding="utf-8",
    )

    # Render 2x full-hull silhouette preview sheet on royal ocean blue
    prev = Image.new("RGBA", (360, 260), (23, 90, 140, 255))
    prev.alpha_composite(stern_nw.to_image(), (8, 16))
    prev.alpha_composite(stern_mid.to_image(), (8, 80))
    prev.alpha_composite(stern_sw.to_image(), (8, 160))
    for k in range(2):
        ox = 72 + k * 32
        for ty in range(48, 163):
            for tx in range(32):
                prev.putpixel((ox + tx, ty), deck_px(64 + k * 32 + tx, ty))
        prev.alpha_composite(qd_rail_n.to_image(), (ox, 16))
        prev.alpha_composite(qd_hull_s.to_image(), (ox, 160))
    prev.alpha_composite(bow_north.to_image(), (168, 32))
    prev.alpha_composite(bow_prow.to_image(), (168, 96))
    prev.alpha_composite(bow_south.to_image(), (168, 160))
    scale_nn(prev, 2).save(SHEET_PARTS_PATH)
    print(f"[hull-v3] wrote preview -> {SHEET_PARTS_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
