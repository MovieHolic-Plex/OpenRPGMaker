#!/usr/bin/env python3
"""OGv2 Pirate Isles Ship Deck — Batch 2: 6 Modular Galleon Hull & Bulwark Pieces.

Pure 1-Pass Carbon Medium procedural pixel-art generator targeting
harness/object-gen-v2/palettes/pirate-isles.json with:
- Unmistakable 3/4 top-down carved timber gunwales, cannon gunport, and curved dark-teak hull
- Material-tinted outlines with ZERO #000000 pure black (black == 0)
- 100% palette-locked opaque pixels (pv == 0)
- Strict binary alpha 0 or 255 (av == 0)
- Mathematically locked horizontal & vertical seamless joins across modular pieces
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
OUT_DIR = ROOT / "tiledata" / "pirate-isles" / "ship-deck-ogv2" / "pieces"
SHEET_PATH = ROOT / "tiledata" / "pirate-isles" / "ship-deck-ogv2" / "sheet_b2_4x.png"

CLEAR = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Strict palette-locked RGBA pixel canvas with binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [CLEAR for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[y][x] = c

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.px for px in row])
        return im

    def save(self, path: Path) -> None:
        im = self.to_image()
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


# ==============================================================================
# Periodic Wave & Grain Helpers (Mod-32 / Mod-16 Seamless)
# ==============================================================================
def hgrain32(x: int, y: int, salt: int = 0) -> int:
    """Deterministic horizontally-periodic (period 32) wood grain hash."""
    xm = x % 32
    return ((xm * 13 + (xm // 4) * 7 + y * 29 + salt * 17) ^ (xm * 3)) & 15


def vgrain32(x: int, y: int, salt: int = 0) -> int:
    """Deterministic vertically-periodic (period 32) wood grain hash."""
    ym = y % 32
    return ((ym * 13 + (ym // 4) * 7 + x * 29 + salt * 17) ^ (ym * 3)) & 15


def foam_wave32(x: int) -> float:
    """Smooth period-32 organic ocean wave crest offset (-1.1 .. +1.2)."""
    a = 2.0 * math.pi * (x % 32) / 32.0
    return 0.75 * math.sin(a + 0.6) + 0.45 * math.cos(2.0 * a - 0.4)


def draw_stanchion_cap_h(cv: Canvas, x0: int, y_top: int, y_bot: int) -> None:
    """4px-wide 3/4 square oak stanchion post cap mortised through a horizontal cap-rail."""
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    yl = R["yellow"]
    rt = R["rooftile"]

    # Top outer silhouette lip
    cv.hline(x0, x0 + 3, y_top, dw[1])
    # Bright top-left sunlit chamfer
    cv.p(x0, y_top + 1, cd[6])
    cv.p(x0 + 1, y_top + 1, cd[6])
    cv.p(x0 + 2, y_top + 1, cd[5])
    cv.p(x0 + 3, y_top + 1, cd[3])

    # End-grain oak top plane
    for y in range(y_top + 2, y_bot - 1):
        cv.p(x0, y, cd[5])
        cv.p(x0 + 1, y, cd[4])
        cv.p(x0 + 2, y, wd[6] if y % 2 == 0 else cd[3])
        cv.p(x0 + 3, y, wd[4])

    # Central brass drift-bolt head
    ym = (y_top + y_bot) // 2
    cv.p(x0 + 1, ym, yl[5])
    cv.p(x0 + 2, ym, rt[4])

    # Proud front chamfer & short vertical front lip
    cv.p(x0, y_bot - 1, cd[5])
    cv.p(x0 + 1, y_bot - 1, cd[4])
    cv.p(x0 + 2, y_bot - 1, cd[4])
    cv.p(x0 + 3, y_bot - 1, wd[3])

    cv.p(x0, y_bot, wd[4])
    cv.p(x0 + 1, y_bot, wd[3])
    cv.p(x0 + 2, y_bot, wd[2])
    cv.p(x0 + 3, y_bot, dw[2])


# ==============================================================================
# 1. pi-ship-bulwark-n.png (32x32, horizontally seamless x=0 <-> x=31)
# ==============================================================================
def build_bulwark_n() -> Canvas:
    """North (port/top edge) 3/4 wooden gunwale bulwark with stanchions, knee-braces & pinrail."""
    cv = Canvas(32, 32)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    sl = R["soil"]
    ch = R["cha"]
    kr = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    rt = R["rooftile"]
    sw = R["straw"]

    # y=0..4 strictly transparent (stormy sea shows cleanly behind top rail)

    # y=5..13: thick beveled oak cap-rail top plane
    for x in range(32):
        g = hgrain32(x, 7, 1)
        cv.p(x, 5, dw[1] if g % 5 != 0 else wd[1])  # outer mahogany lip against ocean
        cv.p(x, 6, cd[6] if g in (2, 3, 11) else cd[5])  # bright sunlit outer top bevel
        cv.p(x, 7, cd[4] if g < 10 else fw[4])
        cv.p(x, 8, wd[6] if g % 4 != 0 else cd[3])
        cv.p(x, 9, fw[4] if (g + x) % 5 != 0 else cd[3])
        cv.p(x, 10, cd[3] if g < 9 else wd[5])
        cv.p(x, 11, cd[4] if g % 3 != 0 else wd[5])  # inner front top lip highlight
        cv.p(x, 12, ch[2] if g % 4 == 0 else wd[2])  # rounded front nose of cap-rail
        cv.p(x, 13, dw[0] if x % 2 == 0 else dw[1])  # deep overhang shadow under cap-rail

    # Subtle diagonal timber scarf joint on cap-rail at x=14..15
    cv.p(14, 7, wd[4])
    cv.p(14, 8, wd[3])
    cv.p(15, 9, wd[3])
    cv.p(15, 10, wd[4])
    cv.p(13, 8, yl[3])  # tiny brass scarf pin

    # Wooden rail stanchion caps at x=4..7 and x=20..23
    for sx in (4, 20):
        draw_stanchion_cap_h(cv, sx, 5, 12)
        cv.hline(sx, sx + 3, 13, dw[0])
        cv.p(sx + 4, 12, dw[1])

    # y=14..29: inner facing timber bulwark planking (4 plank courses x 4px)
    for y in range(14, 30):
        course = (y - 14) // 4
        ry = (y - 14) % 4
        ao = 1 if course == 3 else 0
        for x in range(32):
            g = hgrain32(x, y, course + 3)
            if ry == 0:
                # Caulked plank seam (slightly darker under cap-rail & near bottom)
                c = dw[1] if course < 3 else dw[0]
            elif ry == 1:
                # Top-lit inner plank bevel
                if ao:
                    c = wd[3] if g < 11 else sl[2]
                else:
                    c = wd[4] if g < 10 else fw[3]
            elif ry == 2:
                # Warm oak plank core
                if ao:
                    c = wd[2] if g < 9 else dw[4]
                else:
                    c = wd[3] if g < 9 else sl[2]
            else:
                # Lower plank bevel
                c = dw[3] if ao else (wd[2] if g < 12 else dw[4])
            cv.p(x, y, c)

    # Staggered vertical plank butt-joints away from x=0/31 seam & stanchions
    for course, jx in ((0, 15), (1, 28), (2, 12), (3, 27)):
        yb = 14 + course * 4
        cv.vline(jx, yb + 1, yb + 3, dw[1])
        cv.p(jx - 1, yb + 2, dw[2])
        cv.p(jx + 1, yb + 2, wd[4] if course < 3 else wd[3])

    # Vertical oak knee-braces aligned under stanchions (x=4..7 and x=20..23, y=14..29)
    for sx in (4, 20):
        for y in range(14, 30):
            flare = y >= 24  # 3/4 knee-brace flares forward toward the deck foot
            if y == 14:
                cv.p(sx, y, dw[2])
                cv.p(sx + 1, y, dw[1])
                cv.p(sx + 2, y, dw[1])
                cv.p(sx + 3, y, dw[0])
            elif y == 24:
                # Sunlit sloped knee shoulder catching top-left light
                cv.p(sx, y, cd[5])
                cv.p(sx + 1, y, cd[4])
                cv.p(sx + 2, y, wd[5])
                cv.p(sx + 3, y, wd[3])
            else:
                cv.p(sx, y, cd[3] if flare else wd[5])
                cv.p(sx + 1, y, fw[3] if flare else wd[4])
                cv.p(sx + 2, y, sl[3] if flare else wd[3])
                cv.p(sx + 3, y, dw[3] if flare else wd[1])
            # Cast shadow to the right of the knee-brace (x = sx + 4)
            cv.p(sx + 4, y, dw[1] if y < 25 else dw[0])

        # Forged iron bolt heads fastening the knee-brace
        for by in (17, 22, 27):
            cv.p(sx + 1, by, st[4])
            cv.p(sx + 2, by, kr[1])

    # Iron & oak belaying pin rail (fife rail) between knee-braces (x=9..18, y=17..20)
    cv.hline(9, 18, 18, ch[5])   # sunlit oak pinrail top bar
    cv.hline(9, 18, 19, sl[2])   # pinrail front face
    cv.p(9, 18, st[4])           # left iron mounting bracket
    cv.p(9, 19, kr[2])
    cv.p(18, 18, st[3])          # right iron mounting bracket
    cv.p(18, 19, kr[1])
    cv.hline(9, 18, 20, dw[0])   # cast shadow below pinrail bar

    # Three brass-headed belaying pins at x=11, 14, 17
    for px_x in (11, 14, 17):
        cv.p(px_x, 16, yl[5])    # brass finial head above rail
        cv.p(px_x, 17, rt[4])    # brass neck
        cv.p(px_x, 20, wd[4])    # wooden peg tip below rail

    # Coiled hemp rope loop hanging from center-right belaying pins (x=12..17, y=20..27)
    rope_pts = [
        (13, 20, sw[4]), (14, 20, yl[4]), (15, 20, sw[3]),
        (12, 21, sw[5]), (13, 21, sw[4]), (16, 21, sw[3]), (17, 21, sw[2]),
        (12, 22, sw[4]), (13, 22, sw[2]), (16, 22, sw[2]), (17, 22, sw[1]),
        (12, 23, sw[4]), (17, 23, sw[2]),
        (12, 24, sw[3]), (13, 24, sw[4]), (16, 24, sw[3]), (17, 24, sw[1]),
        (12, 25, sw[3]), (13, 25, sw[3]), (16, 25, sw[2]), (17, 25, sw[1]),
        (13, 26, sw[3]), (14, 26, sw[4]), (15, 26, sw[2]), (16, 26, sw[1]),
    ]
    for rx, ry, rc in rope_pts:
        cv.p(rx, ry, rc)
    # Dark shadow inside & beneath rope coil
    cv.rect(14, 22, 15, 24, dw[1])
    cv.hline(13, 16, 27, dw[0])

    # Forged iron mooring ringbolt in outer bay (x=27..29, y=19..22 — away from x=31 seam)
    cv.p(28, 19, st[5])
    cv.p(29, 19, kr[3])
    cv.p(27, 20, st[4])
    cv.p(29, 20, kr[2])
    cv.p(27, 21, kr[3])
    cv.p(28, 21, st[3])
    cv.p(28, 22, dw[0])
    cv.p(29, 22, dw[0])

    # y=30..31: soft darkwood deck-contact base edge (waterway timber + scupper slots)
    for x in range(32):
        cv.p(x, 30, dw[3] if (x + 1) % 3 != 0 else wd[2])
        cv.p(x, 31, dw[1] if x % 4 == 0 else dw[2])

    # Scupper drainage slots at x=1..2 and x=17..18
    for scx in (1, 2, 17, 18):
        cv.p(scx, 30, dw[0])
        cv.p(scx, 31, dw[1])

    # Protruding knee-brace toes grounded onto y=30..31
    for sx in (4, 20):
        cv.p(sx, 30, wd[4])
        cv.p(sx + 1, 30, wd[3])
        cv.p(sx + 2, 30, dw[3])
        cv.p(sx + 3, 30, dw[2])
        cv.hline(sx, sx + 3, 31, dw[1])

    return cv


# ==============================================================================
# Shared South Hull Row-Profile Helper (used by hull-s, corner-sw, corner-se)
# ==============================================================================
def hull_s_column_pixel(x: int, y: int) -> tuple[int, int, int, int]:
    """Base horizontally-periodic (period 32) South gunwale + curved dark-teak hull + foam."""
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    sl = R["soil"]
    ch = R["cha"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]

    xm = x % 32
    g = hgrain32(xm, y, 5)

    # Row 0 (y=0..15): clean top lip + sunlit teak cap-rail + thick oak rubbing strake
    if y <= 1:
        return CLEAR
    if y == 2:
        return dw[2] if g % 4 != 0 else wd[1]
    if y == 3:
        return cd[6] if g in (1, 6, 12) else cd[5]
    if 4 <= y <= 7:
        if y == 4:
            return cd[4] if g < 11 else fw[4]
        if y == 5:
            return wd[6] if g % 5 != 0 else cd[3]
        if y == 6:
            return fw[4] if (g + xm) % 4 != 0 else cd[3]
        return cd[3] if g < 10 else wd[5]
    if y == 8:
        return cd[4] if g % 3 != 0 else wd[5]
    if y == 9:
        return ch[2] if g % 4 == 0 else wd[2]
    if y == 10:
        return dw[0]  # deep overhang shadow under cap-rail
    if y == 11:
        # Sunlit top bevel of thick outer rubbing-strake oak molding
        return ch[5] if g < 10 else sl[4]
    if y in (12, 13):
        # Thick rounded oak rubbing-strake body
        if y == 12:
            return sl[3] if g < 9 else ch[4]
        return ch[3] if g < 10 else wd[3]
    if y == 14:
        return wd[2] if g < 10 else dw[3]
    if y == 15:
        return dw[0]  # deep shadow groove beneath rubbing strake

    # Row 1 (y=16..31): curved dark-teak exterior ship hull planking (4 strakes x 4px)
    if 16 <= y <= 31:
        course = (y - 16) // 4  # 0..3 curving downward into shadow
        ry = (y - 16) % 4
        if course == 0:  # y=16..19 upper teak strake
            if ry == 0:
                return wd[4] if g < 10 else sl[2]
            if ry == 1:
                return wd[3] if g < 11 else dw[5]
            if ry == 2:
                return dw[4] if g < 10 else wd[2]
            return dw[1]  # caulked plank seam
        if course == 1:  # y=20..23 upper-mid teak strake
            if ry == 0:
                return dw[5] if g < 9 else wd[3]
            if ry == 1:
                return dw[4] if g < 11 else wd[2]
            if ry == 2:
                return dw[3] if g < 11 else dw[4]
            return dw[1]
        if course == 2:  # y=24..27 heavy main wale strake
            if ry == 0:
                return dw[4] if g < 10 else wd[2]
            if ry == 1:
                return dw[3] if g < 10 else dw[2]
            if ry == 2:
                return dw[2]
            return dw[0]
        # course == 3: y=28..31 lower bilge curve
        if ry == 0:
            return dw[3] if g < 9 else dw[2]
        if ry == 1:
            return dw[2]
        if ry == 2:
            return dw[1] if g < 11 else dw[2]
        return dw[0]

    # Row 2 (y=32..47): lower dark-waterline strakes + moss/salt tint + ocean foam splash
    w = foam_wave32(xm)
    crest_y = 40 + int(round(w))  # 39..41 periodic wave crest

    if 32 <= y <= 35:
        if y == 32:
            return dw[2] if g < 10 else ms[1]
        if y == 33:
            return dw[1] if g < 9 else ms[0]
        if y == 34:
            return ms[0] if g < 7 else dw[1]
        return dw[0]

    # Wet salt/teal moss transition right above wave crest (y=36 .. crest_y-1)
    if y < crest_y - 1:
        if y == 36:
            return ms[1] if g < 8 else (tl[0] if g < 12 else dw[1])
        return tl[1] if g % 3 == 0 else (ms[2] if g % 4 == 1 else ms[0])

    if y == crest_y - 1:
        # Splash droplets & wet turquoise-moss lip lapping onto timber
        if (xm + g) % 3 == 0:
            return cw[4]
        return tl[2] if g < 8 else ms[2]

    if y == crest_y:
        # Bright breaking white foam crest
        return wh[6] if (xm % 5 != 2) else cw[5]

    if y == crest_y + 1:
        # Dense frothy white/ice-blue foam band
        return cw[5] if g < 9 else (cw[4] if g < 13 else gl[6])

    if y == crest_y + 2:
        # Bubbly turquoise-white aerated wake
        return gl[6] if g < 7 else (tl[5] if g < 12 else cw[3])

    if y == crest_y + 3:
        # Luminous Caribbean turquoise foam skirt
        return tl[4] if g < 6 else (gl[5] if g < 11 else gl[4])

    if y == crest_y + 4 and y <= 45:
        # Broken scalloped trailing sea-ripples (never goes past y=45)
        if xm % 4 == 3 and g < 6:
            return CLEAR
        return gl[3] if g < 8 else tl[2]

    if y == 45 and crest_y + 4 < 45:
        # Occasional delicate wavelet tip at y=45 when crest is high
        if xm in (5, 6, 21, 22):
            return gl[2]
        return CLEAR

    # y=46..47 strictly transparent
    return CLEAR


# ==============================================================================
# 2. pi-ship-hull-s.png (32x48, horizontally seamless x=0 <-> x=31)
# ==============================================================================
def build_hull_s() -> Canvas:
    """South gunwale + curved dark-teak exterior hull wall + recessed cannon gunport + foam."""
    cv = Canvas(32, 48)
    wd = R["wood"]
    dw = R["darkwood"]
    ch = R["cha"]
    sl = R["soil"]
    kr = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    rt = R["rooftile"]
    br = R["brick"]
    rd = R["red"]
    sw = R["straw"]

    for y in range(48):
        for x in range(32):
            cv.p(x, y, hull_s_column_pixel(x, y))

    # Stanchion tenon caps on cap-rail at x=3..6 and x=25..28 (away from x=0/31 seam)
    for sx in (3, 25):
        draw_stanchion_cap_h(cv, sx, 2, 9)

    # Brass-headed iron bolts along the rubbing-strake oak molding (y=12..13)
    for bx in (3, 9, 21, 27):
        cv.p(bx, 12, yl[5])
        cv.p(bx + 1, 12, rt[4])
        cv.p(bx, 13, kr[3])
        cv.p(bx + 1, 13, dw[0])

    # Staggered vertical plank butt-joints + treenails (away from x=0/31 and gunport x=11..20)
    for jx, y0 in ((6, 16), (25, 20), (4, 24), (26, 28)):
        cv.vline(jx, y0, y0 + 2, dw[1])
        cv.p(jx - 1, y0 + 1, dw[0])
        cv.p(jx + 1, y0 + 1, dw[4] if y0 < 26 else dw[3])

    # Recessed square hinged CANNON GUNPORT (x=11..20, y=18..27) + raised timber lid prop
    # 1) Raised hinged timber gunport lid overhanging at x=10..21, y=15..18
    cv.hline(11, 20, 15, dw[1])         # upper lid bevel under rubbing strake
    cv.hline(11, 20, 16, ch[6])         # bright sunlit tilted oak lid top plane
    cv.hline(11, 20, 17, ch[4])         # mid oak lid plane
    cv.p(10, 17, dw[2])                 # lid left ear
    cv.p(21, 17, dw[2])                 # lid right ear
    # Classic naval crimson-red inner edge along front lip of open gunport lid (y=18)
    cv.p(10, 18, dw[1])
    cv.hline(11, 20, 18, br[4])
    cv.p(11, 18, rd[3])
    cv.p(20, 18, rd[2])
    cv.p(21, 18, dw[0])

    # Forged iron hinge straps (x=12 and x=19) & hemp rope lid-lanyards (x=11 and x=20)
    for hx in (12, 19):
        cv.p(hx, 15, kr[3])
        cv.p(hx, 16, st[4])
        cv.p(hx, 17, yl[4])
    cv.p(11, 15, sw[4])
    cv.p(11, 16, sw[3])
    cv.p(20, 15, sw[3])
    cv.p(20, 16, sw[2])

    # 2) Recessed gunport jambs, sill & deep dark gun-deck opening (x=11..20, y=19..27)
    cv.rect(12, 19, 19, 26, dw[0])      # deep mahogany shadow interior (ZERO #000000)
    cv.rect(13, 20, 18, 25, kr[0])      # deepest gun-deck shadow cavity (#0b1521)

    # Left shaded jamb (x=11) & right top-left-lit inner jamb (x=19..20)
    cv.vline(11, 19, 26, dw[1])
    cv.vline(12, 20, 25, dw[0])
    cv.vline(19, 20, 25, rd[1])         # subtle crimson rabbet catching oblique light
    cv.vline(20, 19, 26, wd[3])         # lit right oak frame jamb
    cv.vline(21, 19, 27, dw[1])         # exterior frame seam

    # Sunlit bottom oak gunport sill (y=27) + cast shadow beneath sill (y=28)
    cv.p(11, 27, dw[2])
    cv.hline(12, 19, 27, ch[4])
    cv.hline(13, 17, 27, sl[4])         # top-lit sill highlight
    cv.p(20, 27, wd[2])
    cv.hline(11, 20, 28, dw[0])         # crisp sill drop shadow

    # 3) Heavy cast-iron cannon muzzle peeking out of the dark recessed gunport (x=14..17, y=21..25)
    cv.p(15, 21, st[3])
    cv.p(16, 21, kr[3])
    cv.p(14, 22, st[4])                 # top-left metallic muzzle ring highlight
    cv.p(15, 22, kr[4])
    cv.p(16, 22, kr[2])
    cv.p(17, 22, kr[1])
    cv.p(14, 23, kr[3])
    cv.p(15, 23, kr[0])                 # dark cannon bore
    cv.p(16, 23, kr[0])
    cv.p(17, 23, kr[2])
    cv.p(14, 24, kr[2])
    cv.p(15, 24, kr[0])
    cv.p(16, 24, kr[0])
    cv.p(17, 24, kr[1])
    cv.p(15, 25, kr[2])
    cv.p(16, 25, kr[1])

    return cv


# ==============================================================================
# 5. pi-ship-bulwark-w.png (16x32, vertically seamless y=0 <-> y=31)
# ==============================================================================
def build_bulwark_w() -> Canvas:
    """West (stern/left edge) vertical wooden gunwale bulwark (vertically seamless)."""
    cv = Canvas(16, 32)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    sl = R["soil"]
    kr = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    rt = R["rooftile"]
    sw = R["straw"]

    # x=0..1 transparent outer sea edge
    for y in range(32):
        g = vgrain32(6, y, 2)
        # x=2..4: outer darkwood hull lip & steep rubbing-wale bevel
        cv.p(2, y, dw[0] if y % 4 == 0 else dw[1])
        cv.p(3, y, dw[3] if g < 10 else wd[2])
        cv.p(4, y, dw[2] if g < 9 else dw[1])

        # x=5..10: sunlit bevel teak cap-rail running vertically
        cv.p(5, y, cd[6] if g in (2, 9, 14) else cd[5])  # bright sunlit left bevel
        cv.p(6, y, cd[4] if g < 11 else fw[4])
        cv.p(7, y, wd[6] if g % 4 != 0 else cd[3])
        cv.p(8, y, fw[4] if (g + y) % 5 != 0 else cd[3])
        cv.p(9, y, cd[3] if g < 9 else wd[5])
        cv.p(10, y, wd[2] if g % 3 != 0 else dw[3])      # inner cap-rail lip

        # x=11..14: inner knee-brace planking (shaded east-facing inner wall)
        seam = (y % 4 == 0)
        cv.p(11, y, dw[0] if seam else dw[1])            # cap-rail overhang shadow
        cv.p(12, y, dw[1] if seam else (wd[3] if g < 9 else wd[2]))
        cv.p(13, y, dw[1] if seam else (wd[2] if g < 11 else dw[4]))
        cv.p(14, y, dw[1] if seam else dw[3])

        # x=15: soft darkwood inner deck-contact edge
        cv.p(15, y, dw[1] if y % 4 == 0 else dw[2])

    # Outer wale bolt gleams every 8px on x=3
    for by in (2, 10, 18, 26):
        cv.p(3, by, yl[3])
        cv.p(3, by + 1, kr[1])

    # Horizontal timber scarf seam on vertical cap-rail at y=15
    cv.hline(6, 9, 15, wd[3])
    cv.p(7, 14, yl[3])

    # Stanchion caps & aligned inner oak knee-braces at y=4..7 and y=20..23
    for sy in (4, 20):
        # Cap-rail stanchion post head (x=5..10)
        cv.p(5, sy, cd[6])
        cv.hline(6, 9, sy, cd[5])
        cv.p(10, sy, wd[3])
        for yy in (sy + 1, sy + 2):
            cv.p(5, yy, cd[5])
            cv.p(6, yy, cd[4])
            cv.p(7, yy, cd[4])
            cv.p(8, yy, wd[5])
            cv.p(9, yy, cd[3])
            cv.p(10, yy, wd[2])
        cv.p(7, sy + 1, yl[5])
        cv.p(8, sy + 1, rt[4])
        cv.p(5, sy + 3, cd[3])
        cv.hline(6, 9, sy + 3, wd[3])
        cv.p(10, sy + 3, dw[2])

        # Aligned inner oak knee-brace projecting to x=15 (y=sy..sy+3) + drop shadow (sy+4)
        cv.hline(11, 14, sy, cd[4])
        cv.p(15, sy, wd[3])
        for yy in (sy + 1, sy + 2):
            cv.p(11, yy, wd[3])
            cv.p(12, yy, wd[4])
            cv.p(13, yy, sl[3])
            cv.p(14, yy, wd[3])
            cv.p(15, yy, dw[3])
        cv.hline(11, 14, sy + 3, wd[2])
        cv.p(15, sy + 3, dw[2])
        cv.hline(11, 14, sy + 4, dw[0])  # downward cast shadow

    # Inner maritime details between braces (coiled line at y=11..14, iron ringbolt at y=27..29)
    cv.p(12, 11, yl[4])
    cv.p(12, 12, sw[4])
    cv.p(13, 12, sw[3])
    cv.p(12, 13, sw[3])
    cv.p(13, 13, sw[2])
    cv.p(14, 13, sw[1])
    cv.p(12, 14, dw[0])
    cv.p(13, 14, dw[0])

    cv.p(12, 27, st[4])
    cv.p(13, 27, kr[2])
    cv.p(12, 28, kr[3])
    cv.p(13, 28, st[3])
    cv.p(12, 29, dw[0])

    # Scupper notch at x=15, y=16
    cv.p(15, 16, dw[0])

    return cv


# ==============================================================================
# 6. pi-ship-bulwark-e.png (16x32, vertically seamless y=0 <-> y=31)
# ==============================================================================
def build_bulwark_e() -> Canvas:
    """East (bow/right edge) vertical wooden gunwale bulwark (mirror geometry, top-left lit)."""
    cv = Canvas(16, 32)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    sl = R["soil"]
    kr = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    rt = R["rooftile"]
    sw = R["straw"]

    # x=14..15 transparent outer sea edge
    for y in range(32):
        g = vgrain32(8, y, 6)
        # x=0: soft darkwood inner deck-contact edge
        cv.p(0, y, dw[1] if y % 4 == 0 else dw[2])

        # x=1..4: inner planking (west-facing, catching warm oblique top-left sunlight!)
        seam = (y % 4 == 0)
        cv.p(1, y, dw[2] if seam else (wd[3] if g < 10 else dw[4]))
        cv.p(2, y, dw[1] if seam else (fw[3] if g < 8 else wd[4]))
        cv.p(3, y, dw[1] if seam else (wd[4] if g < 11 else sl[3]))
        cv.p(4, y, dw[1] if seam else wd[2])

        # x=5..10: sunlit bevel teak cap-rail running vertically
        cv.p(5, y, cd[6] if g in (1, 8, 13) else cd[5])  # sunlit left bevel
        cv.p(6, y, cd[4] if g < 10 else fw[4])
        cv.p(7, y, wd[6] if g % 4 != 0 else cd[3])
        cv.p(8, y, fw[4] if (g + y) % 5 != 0 else cd[3])
        cv.p(9, y, wd[5] if g < 10 else cd[3])
        cv.p(10, y, wd[2] if g % 3 != 0 else dw[3])      # outer right cap-rail lip

        # x=11..13: shaded outer darkwood hull bevel
        cv.p(11, y, dw[0] if y % 2 == 0 else dw[1])      # overhang shadow under outer lip
        cv.p(12, y, dw[2] if g < 10 else dw[3])          # shaded outer rubbing strake
        cv.p(13, y, dw[0] if y % 4 == 0 else dw[1])      # crisp outer darkwood silhouette

    # Outer wale bolt heads on x=12
    for by in (2, 10, 18, 26):
        cv.p(12, by, yl[2])
        cv.p(12, by + 1, kr[1])

    # Horizontal scarf seam on vertical cap-rail at y=15
    cv.hline(6, 9, 15, wd[3])
    cv.p(8, 14, yl[3])

    # Stanchion caps & aligned inner oak knee-braces at y=4..7 and y=20..23
    for sy in (4, 20):
        # Cap-rail stanchion post head (x=5..10)
        cv.p(5, sy, cd[6])
        cv.hline(6, 9, sy, cd[5])
        cv.p(10, sy, wd[3])
        for yy in (sy + 1, sy + 2):
            cv.p(5, yy, cd[5])
            cv.p(6, yy, cd[4])
            cv.p(7, yy, cd[4])
            cv.p(8, yy, wd[5])
            cv.p(9, yy, cd[3])
            cv.p(10, yy, wd[2])
        cv.p(7, sy + 1, yl[5])
        cv.p(8, sy + 1, rt[4])
        cv.p(5, sy + 3, cd[3])
        cv.hline(6, 9, sy + 3, wd[3])
        cv.p(10, sy + 3, dw[2])

        # Aligned inner oak knee-brace (x=0..4, y=sy..sy+3) + drop shadow (sy+4)
        cv.p(0, sy, wd[4])
        cv.hline(1, 4, sy, cd[5])
        for yy in (sy + 1, sy + 2):
            cv.p(0, yy, wd[3])
            cv.p(1, yy, cd[3])
            cv.p(2, yy, fw[3])
            cv.p(3, yy, wd[4])
            cv.p(4, yy, wd[3])
        cv.p(0, sy + 3, dw[3])
        cv.hline(1, 4, sy + 3, wd[2])
        cv.hline(1, 4, sy + 4, dw[1])

    # Inner rope coil & iron ringbolt between braces
    cv.p(3, 11, yl[4])
    cv.p(2, 12, sw[4])
    cv.p(3, 12, sw[3])
    cv.p(1, 13, sw[4])
    cv.p(2, 13, sw[3])
    cv.p(3, 13, sw[2])
    cv.p(2, 14, dw[1])
    cv.p(3, 14, dw[1])

    cv.p(2, 27, st[4])
    cv.p(3, 27, kr[3])
    cv.p(2, 28, kr[2])
    cv.p(3, 28, st[3])
    cv.p(3, 29, dw[1])

    cv.p(0, 16, dw[0])

    return cv


# ==============================================================================
# 3. pi-ship-hull-corner-sw.png (32x48, right edge x=31 matches hull-s x=0!)
# ==============================================================================
def build_corner_sw(hull_s: Canvas, bulwark_w: Canvas) -> Canvas:
    """Rounded-curved Southwest (stern-starboard) hull corner with gilded scroll & foam."""
    cv = Canvas(32, 48)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    sl = R["soil"]
    ch = R["cha"]
    kr = R["kuro"]
    yl = R["yellow"]
    rt = R["rooftile"]
    og = R["orange"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]

    # 1) Upward sheer lift as x approaches the stern rail (0 for x >= 23 so x=23..31 joins flat)
    def stern_sheer(x: int) -> float:
        if x >= 23:
            return 0.0
        u = (23.0 - x) / 21.0
        return 7.2 * (u ** 1.55)

    # 2) Rounded outer left timber boundary hull_left(y) for y=0..38
    def hull_left(y: int) -> int:
        if y <= 8:
            return 2
        t = min(1.0, (y - 8.0) / 30.0)
        return 2 + int(round(13.0 * (t ** 2.05)))

    # 3) Smooth waterline curve lift (0 for x >= 22 so foam matches hull-s height 100%)
    def waterline_lift(x: int) -> int:
        if x >= 22:
            return 0
        u = (22.0 - x) / 14.0
        return int(round(4.5 * (u ** 1.65)))

    # Step A: Paint curved lower hull, sheer-lifted strakes, rubbing strake & right seam blend
    for x in range(2, 32):
        sh = stern_sheer(x)
        wl_lift = waterline_lift(x)
        yb_max = 38 - wl_lift
        # Phase-aligned column index so x=31 -> (31 - 31) % 32 == 0 (exact match to hull-s x=0!)
        xm_phase = x - 31

        for y in range(0, 48):
            xl = hull_left(y)

            # Top-right deck cutout (x >= 16, y <= 1) stays transparent just like hull-s
            if x >= 16 and y <= 1:
                continue

            # For x >= 23, use exact phase-aligned hull-s column profile (100% seamless!)
            if x >= 23:
                cv.p(x, y, hull_s_column_pixel(xm_phase, y))
                continue

            if x < xl:
                continue

            if 2 <= y <= yb_max:
                ys = int(round(y + sh * (1.0 - max(0.0, (y - 14.0) / 28.0) * 0.45)))
                ys = max(2, min(37, ys))
                base_c = hull_s_column_pixel(xm_phase, ys)

                # 3D cylindrical stern-quarter lighting (top-left light grazing rounded stern)
                dx = x - xl
                if dx == 0:
                    c = dw[0] if y > 16 else dw[1]
                elif dx == 1 and y >= 10:
                    c = dw[2] if y > 26 else (wd[2] if y > 18 else ch[3])
                elif dx in (2, 3) and 11 <= y <= 31:
                    if ys <= 15:
                        c = ch[5] if dx == 2 else sl[4]
                    elif ys <= 22:
                        c = wd[4] if dx == 2 else wd[3]
                    else:
                        c = dw[4] if dx == 2 else dw[3]
                else:
                    c = base_c

                if y >= yb_max - 2 or (y >= 26 and 0 < dx <= 2):
                    if (x + y) % 3 == 0:
                        c = ms[1] if y < 34 else tl[0]
                    elif y == yb_max:
                        c = ms[0]
                cv.p(x, y, c)

    # Step B: Seamless top-left vertical quarter rail junction (y=0..1 matches bulwark-w bottom)
    for y in range(0, 2):
        for x in range(0, 16):
            cv.p(x, y, bulwark_w.get(x, 30 + y))

    # Smooth 90-degree corner cap-rail connecting vertical rail (x=5..10, y=0..1)
    # into horizontal South rail (x=11..23, y=2..9) with zero inner notch!
    for y in range(2, 10):
        for x in range(5, 24):
            g = hgrain32(x, y, 9)
            if y == 2:
                if x <= 10:
                    cv.p(x, y, bulwark_w.get(x, 30))
                else:
                    cv.p(x, y, dw[2])  # crisp straight inner deck-side rail lip
            elif y == 9:
                cv.p(x, y, wd[2])      # outer cap-rail nose
            elif x == 5:
                cv.p(x, y, cd[6] if y <= 5 else cd[5])  # sunlit left outer chamfer
            elif y == 3:
                cv.p(x, y, cd[6] if g in (2, 7, 13) else cd[5])  # sunlit top-inner chamfer
            elif y == 8:
                cv.p(x, y, cd[4] if g % 3 != 0 else wd[5])
            else:
                cv.p(x, y, cd[4] if (x + y) % 3 != 0 else fw[4])
    # Outer darkwood lip on x=2..4, y=2..8 + overhang shadow y=10
    for y in range(2, 9):
        cv.p(2, y, dw[1])
        cv.p(3, y, dw[3])
        cv.p(4, y, dw[2])
    for x in range(4, 24):
        if x >= hull_left(10) + 1:
            cv.p(x, 10, dw[0])

    # Carved corner bollard post cap (x=6..10, y=3..8) with brass finial + rail stanchion (x=19..22)
    cv.rect(6, 3, 10, 7, cd[4])
    cv.hline(6, 9, 3, cd[6])
    cv.vline(6, 3, 6, cd[5])
    cv.hline(6, 10, 8, wd[2])
    cv.vline(10, 4, 7, wd[3])
    cv.p(8, 5, yl[5])
    cv.p(9, 5, rt[5])
    cv.p(8, 6, rt[4])
    cv.p(9, 6, ch[2])

    draw_stanchion_cap_h(cv, 19, 2, 9)

    # Step C: Two curved dark-teak fashion ribs wrapping down the rounded stern hull
    for rib_x0 in (11, 18):
        for y in range(15, 36):
            rx = rib_x0 + int(round(((y - 15) / 20.0) ** 1.7 * (4.2 if rib_x0 == 11 else 2.4)))
            yb_r = 38 - waterline_lift(rx)
            if hull_left(y) + 1 < rx < 23 and y <= yb_r - 1:
                cv.p(rx - 1, y, wd[3] if y < 25 else dw[4])
                cv.p(rx, y, dw[3] if y < 27 else dw[2])
                cv.p(rx + 1, y, dw[0])

    # Step D: Ornate Brass/Gold Stern Scroll Molding flowing seamlessly into oak rubbing strake!
    scroll_bright = [
        (7, 10), (8, 9), (9, 9), (10, 10), (11, 11),
        (8, 12), (9, 12), (7, 13), (8, 15), (9, 15), (10, 15),
        (12, 13), (13, 13), (14, 12), (15, 12), (16, 12), (17, 11), (18, 11),
        (19, 12), (20, 12), (21, 12), (22, 11), (23, 12),
    ]
    scroll_mid = [
        (6, 11), (6, 12), (6, 13), (7, 14), (11, 12), (11, 14),
        (9, 13), (12, 14), (13, 14), (14, 13), (15, 13), (16, 13),
        (17, 12), (18, 12), (19, 13), (20, 13), (21, 13), (22, 12), (23, 13), (24, 12),
    ]
    scroll_shadow = [
        (7, 11), (8, 10), (9, 10), (10, 11), (8, 13), (8, 16), (9, 16), (10, 16),
        (12, 15), (13, 15), (14, 14), (15, 14), (16, 14), (17, 13), (18, 13),
        (19, 14), (20, 14), (21, 14), (22, 13), (23, 14),
    ]
    for sx, sy in scroll_shadow:
        cv.p(sx, sy, dw[0])
    for sx, sy in scroll_mid:
        cv.p(sx, sy, rt[4] if (sx + sy) % 2 == 0 else og[3])
    for i, (sx, sy) in enumerate(scroll_bright):
        cv.p(sx, sy, yl[5] if i % 3 == 0 else (rt[6] if i % 2 == 0 else rt[5]))

    # Brass rubbing-strake bolt at x=27..28 matching hull-s bolt cadence
    cv.p(27, 12, yl[5])
    cv.p(28, 12, rt[4])
    cv.p(27, 13, kr[3])
    cv.p(28, 13, dw[0])

    # Step E: Wrapping white-and-turquoise ocean foam around the curved stern waterline
    # 1) Left-quarter splash hugging hull_left(y) from y=25 down to y=38
    for y in range(25, 39):
        xl = hull_left(y)
        t = (y - 25) / 13.0
        w_thick = 1 + int(round(2.5 * t))
        for k in range(1, w_thick + 2):
            fx = xl - k
            if fx < 1:
                continue
            if k == 1:
                cv.p(fx, y, wh[6] if y >= 29 and y % 3 != 0 else cw[5])
            elif k == 2 and y >= 27:
                cv.p(fx, y, cw[4] if y % 2 == 0 else gl[6])
            elif k == 3 and y >= 30:
                cv.p(fx, y, tl[4] if y % 2 == 0 else gl[4])
            elif k == 4 and y >= 34 and y % 2 == 1:
                cv.p(fx, y, gl[3])

    # 2) Bottom curved foam band (x=9..22) meeting x=23..31 crest_y=40+wave with ZERO step!
    for x in range(9, 23):
        xm_phase = x - 31
        wl_lift = waterline_lift(x)
        crest_y = 40 - wl_lift + int(round(foam_wave32(xm_phase)))
        g = hgrain32(xm_phase, crest_y, 5)

        if x >= 12:
            cv.p(x, crest_y - 1, cw[4] if ((xm_phase % 32) + g) % 3 == 0 else tl[2])
        cv.p(x, crest_y, wh[6] if (xm_phase % 5 != 2) else cw[5])
        if crest_y + 1 <= 45:
            cv.p(x, crest_y + 1, cw[5] if g < 9 else (cw[4] if g < 13 else gl[6]))
        if crest_y + 2 <= 45 and x >= 10:
            cv.p(x, crest_y + 2, gl[6] if g < 7 else (tl[5] if g < 12 else cw[3]))
        if crest_y + 3 <= 45 and x >= 11:
            cv.p(x, crest_y + 3, tl[4] if g < 6 else (gl[5] if g < 11 else gl[4]))
        if crest_y + 4 <= 45 and x >= 13 and ((xm_phase % 4 != 3) or g >= 6):
            cv.p(x, crest_y + 4, gl[3] if g < 8 else tl[2])

    # Ensure y=46..47 strictly transparent and x=31 matches hull_s x=0 row-for-row!
    cv.rect(0, 46, 31, 47, CLEAR)
    for y in range(48):
        cv.p(31, y, hull_s.get(0, y))

    return cv


# ==============================================================================
# 4. pi-ship-hull-corner-se.png (32x48, left edge x=0 matches hull-s x=31!)
# ==============================================================================
def build_corner_se(hull_s: Canvas, bulwark_e: Canvas) -> Canvas:
    """Swept Southeast (bow-starboard) curved hull corner with brass hawsehole & bow wave."""
    cv = Canvas(32, 48)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    sl = R["soil"]
    ch = R["cha"]
    kr = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    rt = R["rooftile"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]

    # 1) Upward bow sheer lift for x > 8 (0 for x <= 8 so x=0..8 joins hull-s flat & seamless!)
    def bow_sheer(x: int) -> float:
        if x <= 8:
            return 0.0
        u = (x - 8.0) / 21.0
        return 7.6 * (u ** 1.45)

    # 2) Sleek raked bow cutwater outer right boundary hull_right(y) for y=0..38
    def hull_right(y: int) -> int:
        if y <= 6:
            return 29
        t = min(1.0, (y - 6.0) / 32.0)
        return 29 - int(round(18.0 * (t ** 1.42)))

    # 3) Bottom timber keel/waterline boundary hull_bot(x)
    def hull_bot(x: int) -> int:
        if x <= 9:
            return 38
        u = min(1.0, (x - 9.0) / 10.0)
        return int(round(38.0 - 3.0 * (u ** 1.4)))

    # Step A: Paint swept dark-teak bow planking, sweeping rubbing strake & left seam blend
    for x in range(0, 30):
        sh = bow_sheer(x)
        yb_max = hull_bot(x)
        # Phase-aligned column index so x=0 -> (0 + 31) % 32 == 31 (exact match to hull-s x=31!)
        xm_phase = x + 31

        for y in range(0, 48):
            xr = hull_right(y)

            # Top-left deck cutout (x <= 15, y <= 1) stays transparent just like hull-s
            if x <= 15 and y <= 1:
                continue

            # For x <= 8, use pure phase-aligned hull-s column profile (no ghost stanchion!)
            if x <= 8:
                cv.p(x, y, hull_s_column_pixel(xm_phase, y))
                continue

            if x > xr:
                continue

            if 2 <= y <= yb_max:
                ys = int(round(y + sh * (1.0 - max(0.0, (y - 14.0) / 28.0) * 0.40)))
                ys = max(2, min(37, ys))
                base_c = hull_s_column_pixel(xm_phase, ys)

                dx = xr - x
                if dx == 0:
                    c = dw[0] if y > 12 else dw[1]
                elif dx == 1:
                    c = rt[4] if y in (7, 8, 14, 15) else (dw[2] if y < 24 else dw[1])
                elif dx == 2 and y >= 12:
                    c = dw[2] if y > 22 else dw[3]
                else:
                    c = base_c

                if y >= yb_max - 2 or (y >= 24 and 1 <= dx <= 3):
                    if (x + y) % 3 == 0:
                        c = ms[1] if y < 33 else tl[0]
                    elif y == yb_max:
                        c = ms[0]
                cv.p(x, y, c)

    # Step B: Seamless top-right vertical bow rail junction (y=0..1 matches bulwark-e shifted +16)
    for y in range(0, 2):
        for x in range(16, 32):
            cv.p(x, y, bulwark_e.get(x - 16, 30 + y))

    # Clean sweeping bow teak cap-rail from (x=9..20, y=2..9) into vertical rail (x=21..26, y=0..9)
    for y in range(2, 10):
        xr_cap = min(26, hull_right(y) - 1)
        for x in range(8, xr_cap + 1):
            g = hgrain32(x, y, 12)
            if y == 2:
                if x >= 21:
                    cv.p(x, y, bulwark_e.get(x - 16, 30))
                else:
                    cv.p(x, y, dw[2])  # crisp straight inner deck-side rail lip
            elif y == 9:
                cv.p(x, y, wd[2])
            elif x == xr_cap:
                cv.p(x, y, wd[2])
            elif y == 3:
                cv.p(x, y, cd[6] if g in (1, 5, 11) else cd[5])
            elif y == 8:
                cv.p(x, y, cd[4] if g % 3 != 0 else wd[5])
            else:
                cv.p(x, y, cd[4] if (x + y) % 3 != 0 else fw[4])
    for y in range(2, 7):
        cv.p(27, y, dw[1])
        cv.p(28, y, dw[2])
        cv.p(29, y, dw[0])
    for x in range(8, 27):
        if x <= hull_right(10) - 1:
            cv.p(x, 10, dw[0])

    # Rail stanchion at x=5..8 and sturdy oak bow knighthead post at (x=21..25, y=2..7)
    draw_stanchion_cap_h(cv, 5, 2, 9)

    cv.rect(21, 2, 25, 6, cd[4])
    cv.hline(21, 24, 2, cd[6])
    cv.vline(21, 2, 5, cd[5])
    cv.hline(21, 25, 5, rt[5])  # gleaming brass reinforcement strap
    cv.p(25, 5, rt[4])
    cv.hline(21, 25, 7, wd[2])
    cv.vline(25, 3, 6, wd[3])

    # Brass-headed iron bolts following the sweeping teak rubbing strake up toward the bow!
    for bx in (3, 9, 15, 21, 25):
        by = int(round(12.0 - bow_sheer(bx) * 0.80))
        if bx <= hull_right(by) - 2:
            cv.p(bx, by, yl[5])
            cv.p(bx + 1, by, rt[4])
            cv.p(bx, by + 1, kr[3])
            cv.p(bx + 1, by + 1, dw[0])

    # Step C: Brass-Rimmed Iron Anchor Hawsehole (x=10..18, y=16..24)
    cv.hline(11, 17, 24, dw[0])
    cv.vline(18, 18, 23, dw[0])
    brass_outer = [
        (12, 16, yl[5]), (13, 16, yl[5]), (14, 16, rt[6]), (15, 16, rt[5]), (16, 16, rt[4]),
        (11, 17, yl[5]), (17, 17, rt[4]),
        (10, 18, yl[4]), (18, 18, ch[3]),
        (10, 19, rt[5]), (18, 19, ch[3]),
        (10, 20, rt[4]), (18, 20, yl[1]),
        (10, 21, yl[2]), (18, 21, yl[0]),
        (11, 22, rt[4]), (17, 22, yl[1]),
        (12, 23, rt[4]), (13, 23, yl[2]), (14, 23, yl[2]), (15, 23, yl[1]), (16, 23, yl[0]),
    ]
    for hx, hy, hc in brass_outer:
        cv.p(hx, hy, hc)

    cv.hline(12, 16, 17, st[4])
    cv.hline(12, 16, 22, kr[3])
    cv.vline(11, 18, 21, st[3])
    cv.vline(17, 18, 21, kr[2])

    cv.rect(12, 18, 16, 21, kr[0])
    cv.p(12, 18, dw[0])
    cv.p(16, 18, dw[0])

    # Heavy forged iron anchor-chain links & green sea-salt streak
    cv.p(13, 20, st[4])
    cv.p(14, 20, kr[4])
    cv.p(13, 21, kr[3])
    cv.p(14, 22, st[4])
    cv.p(15, 22, kr[2])
    cv.p(14, 23, kr[3])
    cv.p(14, 24, st[3])
    cv.p(15, 24, kr[1])
    cv.p(13, 25, ms[2])
    cv.p(14, 25, kr[2])
    cv.p(14, 26, ms[1])

    # Step D: Energetic curling white-and-turquoise ocean BOW-WAVE FOAM
    for y in range(24, 39):
        xr = hull_right(y)
        t = (y - 24) / 14.0
        spray_w = 1 + int(round(3.4 * (t ** 1.15)))
        for k in range(1, spray_w + 2):
            fx = xr + k
            if fx >= 31:
                continue
            if k == 1:
                cv.p(fx, y, wh[6] if y >= 27 else cw[5])
            elif k == 2 and y >= 26:
                cv.p(fx, y, wh[6] if y >= 32 and y % 2 == 0 else cw[4])
            elif k == 3 and y >= 29:
                cv.p(fx, y, gl[6] if y % 2 == 0 else tl[5])
            elif k == 4 and y >= 32:
                cv.p(fx, y, tl[4] if y % 2 == 0 else gl[4])
            elif k == 5 and y >= 35 and y % 2 == 0:
                cv.p(fx, y, gl[3])

    for x in range(9, 22):
        xm_phase = x + 31
        if x <= 11:
            yb = hull_bot(x)
        else:
            yb = max(29, 36 - (x - 11))
        w_off = int(round(foam_wave32(xm_phase) * max(0.0, 1.0 - (x - 9) / 12.0)))
        cy = yb + 2 + w_off
        g = hgrain32(xm_phase, cy, 5)

        if x <= 15:
            cv.p(x, cy - 1, cw[4] if ((xm_phase % 32) + g) % 3 == 0 else tl[2])
        cv.p(x, cy, wh[6] if (xm_phase % 5 != 2) else cw[5])
        if cy + 1 <= 45:
            cv.p(x, cy + 1, cw[5] if g < 9 else gl[6])
        if cy + 2 <= 45 and x <= 19:
            cv.p(x, cy + 2, gl[6] if g < 8 else tl[5])
        if cy + 3 <= 45 and x <= 17:
            cv.p(x, cy + 3, tl[4] if g < 7 else gl[5])
        if cy + 4 <= 45 and x <= 15 and ((xm_phase % 4 != 3) or g >= 6):
            cv.p(x, cy + 4, gl[3] if g < 8 else tl[2])

    # Ensure y=46..47 strictly transparent and x=0 matches hull_s x=31 row-for-row!
    cv.rect(0, 46, 31, 47, CLEAR)
    for y in range(48):
        cv.p(0, y, hull_s.get(31, y))

    return cv


# ==============================================================================
# 4x Seam-Proof Composite Preview Sheet (sheet_b2_4x.png)
# ==============================================================================
def make_ocean_bg(w: int, h: int) -> Image.Image:
    """Deep Caribbean sea-blue background with subtle low-contrast horizontal wavelets."""
    gl = R["glass"]
    bl = R["blue"]
    im = Image.new("RGBA", (w, h), gl[1])
    px = im.load()
    for y in range(h):
        for x in range(w):
            v = ((x // 4) * 7 + (y // 3) * 13) % 17
            if y % 8 == 0 and (x + (y // 8) * 5) % 11 < 4:
                px[x, y] = gl[2]
            elif v == 0:
                px[x, y] = bl[1]
    return im


def make_deck_fill(w: int, h: int) -> Image.Image:
    """Warm weathered ship deck planks for the wrapped hull assembly preview."""
    fw = R["floorwood"]
    wd = R["wood"]
    im = Image.new("RGBA", (w, h), fw[2])
    px = im.load()
    for y in range(h):
        ry = y % 4
        for x in range(w):
            g = ((x * 11 + (y // 4) * 19) % 9)
            if ry == 0:
                px[x, y] = wd[2]
            elif (x + (y // 4) * 9) % 16 == 0:
                px[x, y] = wd[2]
            elif g < 3:
                px[x, y] = fw[3]
            elif g == 8:
                px[x, y] = wd[3]
    return im


def build_preview_sheet(pieces: dict[str, Image.Image]) -> None:
    """Build 4x seam-proof composite preview showing individual pieces + tiled ship strips."""
    w1, h1 = 212, 246
    canvas_1x = make_ocean_bg(w1, h1)

    def paste_alpha(dst: Image.Image, src: Image.Image, x: int, y: int) -> None:
        dst.alpha_composite(src, (x, y))

    # Draw subtle 1px frame boxes around individual showcase slots so exact tile bounds are visible
    frame_c = R["glass"][3]
    slots = [
        ("pi-ship-bulwark-n.png", 8, 8),
        ("pi-ship-bulwark-w.png", 46, 8),
        ("pi-ship-bulwark-e.png", 68, 8),
        ("pi-ship-hull-corner-sw.png", 92, 8),
        ("pi-ship-hull-s.png", 130, 8),
        ("pi-ship-hull-corner-se.png", 168, 8),
    ]
    cpx = canvas_1x.load()
    for name, sx, sy in slots:
        im = pieces[name]
        sw, sh = im.size
        for bx in range(sx - 1, sx + sw + 1):
            if 0 <= bx < w1:
                cpx[bx, sy - 1] = frame_c
                cpx[bx, sy + sh] = frame_c
        for by in range(sy - 1, sy + sh + 1):
            if 0 <= by < h1:
                cpx[sx - 1, by] = frame_c
                cpx[sx + sw, by] = frame_c
        paste_alpha(canvas_1x, im, sx, sy)

    # Strip A (y=64..111, x=42..169): Required tiled hull strip
    # [corner-sw + hull-s + hull-s + corner-se] directly over sea blue!
    sx0, sy0 = 42, 64
    paste_alpha(canvas_1x, pieces["pi-ship-hull-corner-sw.png"], sx0, sy0)
    paste_alpha(canvas_1x, pieces["pi-ship-hull-s.png"], sx0 + 32, sy0)
    paste_alpha(canvas_1x, pieces["pi-ship-hull-s.png"], sx0 + 64, sy0)
    paste_alpha(canvas_1x, pieces["pi-ship-hull-corner-se.png"], sx0 + 96, sy0)

    # Strip B (y=120..216, x=42..169): Complete 3/4 Galleon Deck Wrap Assembly!
    # Tests bulwark-n H-seams (3x), bulwark-w V-seams (2x), bulwark-e V-seams (2x),
    # and full corner-sw + hull-s + hull-s + corner-se deck wrap!
    ax0, ay0 = 42, 120
    deck_im = make_deck_fill(96, 64)
    paste_alpha(canvas_1x, deck_im, ax0 + 16, ay0 + 12)

    # North bulwark tiled 3x horizontally across inner span (96px)
    paste_alpha(canvas_1x, pieces["pi-ship-bulwark-n.png"], ax0 + 16, ay0 - 4)
    paste_alpha(canvas_1x, pieces["pi-ship-bulwark-n.png"], ax0 + 48, ay0 - 4)
    paste_alpha(canvas_1x, pieces["pi-ship-bulwark-n.png"], ax0 + 80, ay0 - 4)

    # West & East vertical bulwarks stacked 2x vertically (64px)
    paste_alpha(canvas_1x, pieces["pi-ship-bulwark-w.png"], ax0, ay0 + 4)
    paste_alpha(canvas_1x, pieces["pi-ship-bulwark-w.png"], ax0, ay0 + 36)
    paste_alpha(canvas_1x, pieces["pi-ship-bulwark-e.png"], ax0 + 112, ay0 + 4)
    paste_alpha(canvas_1x, pieces["pi-ship-bulwark-e.png"], ax0 + 112, ay0 + 36)

    # South curved exterior hull + corners wrapping the deck bottom (y = ay0 + 68 .. ay0 + 115)
    paste_alpha(canvas_1x, pieces["pi-ship-hull-corner-sw.png"], ax0, ay0 + 68)
    paste_alpha(canvas_1x, pieces["pi-ship-hull-s.png"], ax0 + 32, ay0 + 68)
    paste_alpha(canvas_1x, pieces["pi-ship-hull-s.png"], ax0 + 64, ay0 + 68)
    paste_alpha(canvas_1x, pieces["pi-ship-hull-corner-se.png"], ax0 + 96, ay0 + 68)

    sheet_4x = canvas_1x.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet_4x.save(SHEET_PATH)


def main() -> None:
    pal = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    bulwark_n = build_bulwark_n()
    hull_s = build_hull_s()
    bulwark_w = build_bulwark_w()
    bulwark_e = build_bulwark_e()
    corner_sw = build_corner_sw(hull_s, bulwark_w)
    corner_se = build_corner_se(hull_s, bulwark_e)

    # Enforce hard mathematical seam invariants before saving
    for y in range(48):
        assert corner_sw.get(31, y) == hull_s.get(0, y), f"SW right seam mismatch at y={y}"
        assert corner_se.get(0, y) == hull_s.get(31, y), f"SE left seam mismatch at y={y}"

    outputs = [
        ("pi-ship-bulwark-n.png", bulwark_n, (32, 32)),
        ("pi-ship-hull-s.png", hull_s, (32, 48)),
        ("pi-ship-hull-corner-sw.png", corner_sw, (32, 48)),
        ("pi-ship-hull-corner-se.png", corner_se, (32, 48)),
        ("pi-ship-bulwark-w.png", bulwark_w, (16, 32)),
        ("pi-ship-bulwark-e.png", bulwark_e, (16, 32)),
    ]

    rendered_imgs: dict[str, Image.Image] = {}
    for filename, cv, expected_size in outputs:
        out_path = OUT_DIR / filename
        cv.save(out_path)
        assert (cv.w, cv.h) == expected_size, f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
        res = verify_sprite(out_path, pal, forbid_pure_black=True)
        print(
            f"[OK] {filename:28s} size={cv.w}x{cv.h} "
            f"pv={res.palette_violations} av={res.alpha_violations} black={res.pure_black_pixels}"
        )
        assert res.palette_violations == 0, f"Palette violation in {filename}"
        assert res.alpha_violations == 0, f"Alpha violation in {filename}"
        assert res.pure_black_pixels == 0, f"Pure black pixel in {filename}"
        rendered_imgs[filename] = cv.to_image()

    build_preview_sheet(rendered_imgs)
    print(f"[SHEET] {SHEET_PATH}")


if __name__ == "__main__":
    main()
