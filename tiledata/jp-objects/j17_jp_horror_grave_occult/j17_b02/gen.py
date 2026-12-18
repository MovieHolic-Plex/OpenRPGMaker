#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J17 Japanese Horror, Grave & Occult — Batch j17_b02
(저주받은 신사·부적(오후다)·봉인·요괴 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective (deep 3/4 top planes, elliptical column/well
    caps, open walkthrough torii arch, crisp non-black material outlines, atmospheric twilight
    shrine & J-horror mood)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {name: [hex_to_rgba(c) for c in ramp] for name, ramp in data["ramps"].items()}


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class PixelCanvas:
    """Strict palette-locked, binary-alpha pixel canvas for 1-pass pixel authoring."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Alpha violation: {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 violation"
                assert c[:3] in ALLOWED_RGB, f"Palette violation: {c}"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def px_under(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.px(x, y, c)

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def line(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.px(x, y, c)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, c)

    def box(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, c)

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


def draw_ofuda_vertical(
    c: PixelCanvas, x: int, y: int, h: int = 6, bright: bool = True, flutter: int = 0
) -> None:
    """Crisp vertical Japanese yellow exorcism talisman (ofuda) with red seal & ink kanji."""
    yl = P["yellow"]
    rd = P["red"]
    ik = P["ink"]
    paper_hi = yl[5] if bright else yl[4]
    paper_mid = yl[4] if bright else yl[3]
    paper_lo = yl[2]

    for dy in range(h):
        ox = flutter if dy >= h - 2 else 0
        py = y + dy
        c.px(x + ox, py, paper_hi if dy < h - 1 else paper_mid)
        c.px(x + 1 + ox, py, paper_mid)
        c.px(x + 2 + ox, py, paper_lo)
    # Red cinnabar stamp at top + dark brush stroke down center
    c.px(x + 1, y + 1, rd[3])
    for dy in range(2, h - 1):
        ox = flutter if dy >= h - 2 else 0
        if dy % 2 == 0:
            c.px(x + 1 + ox, y + dy, ik[0])
        else:
            c.px(x + 1 + ox, y + dy, rd[2])


def draw_ofuda_horizontal(
    c: PixelCanvas, x: int, y: int, w: int = 7, bright: bool = True
) -> None:
    """Crisp horizontal sealing talisman pasted across doors, cracks, or pillars."""
    yl = P["yellow"]
    rd = P["red"]
    ik = P["ink"]
    hi = yl[5] if bright else yl[4]
    mid = yl[4] if bright else yl[3]
    lo = yl[2]
    c.hline(x, x + w - 1, y, hi)
    c.hline(x, x + w - 1, y + 1, mid)
    c.hline(x, x + w - 1, y + 2, lo)
    c.px(x + 1, y + 1, rd[3])
    for dx in range(2, w - 1):
        c.px(x + dx, y + 1, ik[0] if dx % 2 == 1 else rd[2])


def draw_shide(c: PixelCanvas, x: int, y: int, length: int = 4) -> None:
    """Crisp white lightning-zigzag paper shide hanging from shimenawa."""
    wh = P["white"]
    cw = P["coolwhite"]
    zig = [(0, 0), (-1, 1), (0, 2), (1, 2), (0, 3), (-1, 4), (0, 5)]
    for idx, (dx, dy) in enumerate(zig):
        if dy > length:
            break
        col = wh[6] if idx < 3 else (wh[5] if idx < 5 else cw[3])
        c.px(x + dx, y + dy, col)
        c.px(x + dx + 1, y + dy, wh[4] if idx < 4 else cw[2])


# ---------------------------------------------------------------------------
# 1. jp-j17-cursed-torii-rk (4x3 = 64x48, Class A)
# Weathered peeling vermilion Japanese mountain torii gate wrapped in frayed
# shimenawa rope and fluttering yellow exorcism ofuda slips. Open walkthrough, NO people.
# ---------------------------------------------------------------------------
def gen_cursed_torii_rk() -> None:
    c = PixelCanvas(64, 48)
    rd = P["red"]
    mp = P["maple"]
    ak = P["aka"]
    dw = P["darkwood"]
    wd = P["wood"]
    ib = P["ibushi"]
    kr = P["kuro"]
    pv = P["pavement"]
    sn = P["stone"]
    ms = P["moss"]
    sw = P["straw"]
    yl = P["yellow"]
    ik = P["ink"]

    # Individual pillar ground shadows & Kamebara stone plinths ONLY around left & right posts
    # Center walkthrough (x=21..42, y=22..47) stays 100% open & transparent!
    for px_center in (13, 50):
        # Opaque ground contact shadow shifted slightly down-right
        c.ellipse_fill(px_center + 1.0, 44.5, 7.2, 2.3, kr[0])
        c.ellipse_fill(px_center + 0.5, 44.0, 6.2, 2.0, pv[0])
        # Stone Kamebara pedestal cylinder + 3/4 elliptical top collar (y=39..45)
        c.rect(px_center - 5, 41, px_center + 5, 44, pv[2])
        c.vline(px_center - 5, 41, 44, pv[0])
        c.vline(px_center - 4, 41, 44, pv[3])
        c.vline(px_center + 4, 41, 44, pv[1])
        c.vline(px_center + 5, 41, 44, kr[0])
        c.hline(px_center - 4, px_center + 4, 45, kr[0])
        # 3/4 elliptical stone top cap around pillar base
        c.ellipse_fill(px_center, 40.5, 5.4, 2.1, pv[1])
        c.ellipse_fill(px_center, 40.2, 4.6, 1.6, sn[4])
        # Creeping dark mountain moss on stone plinth
        c.px(px_center - 3, 42, ms[2])
        c.px(px_center - 2, 43, ms[3])
        c.px(px_center + 2, 43, ms[1])
        c.px(px_center + 3, 42, ms[2])

    # Twin Tall Cylindrical Vermilion Hashira Pillars (x=10..16 and x=47..53, y=10..41)
    for is_right, x0 in ((False, 10), (True, 47)):
        for y in range(10, 42):
            # Cylindrical vermilion shading from top-left
            c.px(x0, y, mp[0])
            c.px(x0 + 1, y, rd[3])
            c.px(x0 + 2, y, rd[4])
            c.px(x0 + 3, y, rd[2])
            c.px(x0 + 4, y, rd[1])
            c.px(x0 + 5, y, mp[1])
            c.px(x0 + 6, y, dw[0])

            # Peeling vermilion paint exposing raw weathered dark cedar underneath!
            peel_hash = (y * 7 + (13 if is_right else 3)) % 11
            if peel_hash in (0, 1) and 13 <= y <= 38:
                c.px(x0 + 2, y, dw[3])
                c.px(x0 + 3, y, dw[2])
            elif peel_hash == 4 and 15 <= y <= 37:
                c.px(x0 + 1, y, wd[3])
                c.px(x0 + 4, y, dw[1])
            # Lower damp moss creeping up from stone plinth (y=36..41)
            if y >= 37 and (y + int(is_right)) % 2 == 0:
                c.px(x0 + 1, y, ms[2])
                c.px(x0 + 4, y, ms[1])
            # Under-beam cast shadows at y=11..12 and y=21..22
            if y in (11, 12, 21):
                c.px(x0 + 1, y, mp[1])
                c.px(x0 + 2, y, rd[1])
                c.px(x0 + 3, y, mp[1])
                c.px(x0 + 4, y, mp[0])

    # Lower Nuki Crossbeam (貫) piercing both pillars at y=16..20 (with 3/4 top edge!)
    # Protruding end tenons with dark kusabi wedges (x=5..9 and x=54..58)
    c.rect(5, 16, 58, 20, rd[2])
    c.hline(5, 58, 16, dw[0])
    c.hline(6, 57, 17, rd[4])   # 3/4 top surface of nuki beam!
    c.hline(6, 57, 18, rd[3])   # front face upper
    c.hline(6, 57, 19, mp[2])   # front face lower
    c.hline(5, 58, 20, dw[0])   # underside outline
    c.vline(5, 16, 20, dw[0])
    c.vline(58, 16, 20, dw[0])
    # Peeling raw wood spots along Nuki crossbeam
    for wx in (19, 20, 26, 37, 38, 43):
        c.px(wx, 17, wd[3])
        c.px(wx, 18, dw[3])
    # Dark cedar Kusabi wedges locking the pillar joints
    for kx in (8, 9, 17, 46, 54, 55):
        c.vline(kx, 15, 17, dw[2])
        c.px(kx, 15, dw[4])

    # Center Gakuzuka Strut & Cracked Shrine Name Plaque (額束, x=28..35, y=9..19)
    c.rect(29, 10, 34, 19, dw[1])
    c.rect(28, 9, 35, 17, dw[0])
    c.rect(29, 10, 34, 16, dw[3])
    c.box(29, 10, 34, 16, wd[4])
    # Faded gold/ochre calligraphy & diagonal crack across plaque
    c.vline(31, 11, 15, yl[3])
    c.px(32, 12, yl[4])
    c.line(30, 11, 33, 15, ik[0])

    # Upper Curved Kasagi & Shimaki Lintel Beam (笠木・島木, x=2..61, y=1..10)
    # Deep 5px 3/4 top slate-copper weathered cap + upturned sorimashi wing tips!
    for x in range(2, 62):
        # Gentle traditional sorimashi upward curve at ends
        if x in (2, 61):
            lift = -2
        elif x in (3, 4, 59, 60):
            lift = -1
        elif 18 <= x <= 45:
            lift = 1
        else:
            lift = 0
        yt = 3 + lift
        # 3/4 Top plane of Kasagi (4px deep dark weathered copper-slate / charred wood cap)
        c.px(x, yt, kr[0])
        c.px(x, yt + 1, ib[4] if (x % 7 != 0) else ms[3])
        c.px(x, yt + 2, ib[3] if (x % 5 != 0) else ib[2])
        c.px(x, yt + 3, ib[2] if (x % 6 != 0) else ms[2])
        # Crisp bright front bevel lip of Kasagi
        c.px(x, yt + 4, ib[5] if 5 <= x <= 58 else ib[4])
        # Shimaki vermilion lower lintel (3px tall, tapered at wing tips)
        if 4 <= x <= 59:
            peel = (x * 9) % 13 in (0, 1)
            c.px(x, yt + 5, dw[3] if peel else rd[4])
            c.px(x, yt + 6, dw[2] if peel else rd[2])
            c.px(x, yt + 7, dw[0])
        else:
            c.px(x, yt + 5, dw[0])

    #Moss cushions resting atop weathered Kasagi lintel
    for mx in (11, 12, 13, 23, 24, 41, 42, 43, 51, 52):
        my = 5 if 18 <= mx <= 45 else 4
        c.px(mx, my, ms[3])
        c.px(mx + 1, my + 1, ms[2])

    # Frayed Twisted Shimenawa Sacred Straw Rope slung between pillars (x=10..53, y=19..25)
    # Wraps around left pillar (y=21..24), sags across center walkthrough top (y=20..23), wraps right pillar
    for x in range(9, 55):
        if x <= 16 or x >= 47:
            ry = 23
        else:
            # Catenery sag peaking at y=22..23 in center, staying high above open walkthrough!
            norm = (x - 31.5) / 16.0
            ry = int(round(23.2 - 1.6 * (norm * norm)))
        twist = (x // 2) % 2
        c.px(x, ry - 1, sw[1])
        c.px(x, ry, sw[5] if twist == 0 else sw[4])
        c.px(x, ry + 1, sw[3] if twist == 0 else sw[2])
        c.px(x, ry + 2, sw[0])

    # Frayed broken straw strands dangling ominously from shimenawa
    for fx, fy_len in ((18, 4), (25, 3), (35, 5), (44, 3)):
        for dy in range(fy_len):
            c.px(fx + (dy % 2), 24 + dy, sw[3] if dy < 2 else sw[2])

    # Torn White Shide Zigzags & Hanging Ofuda along the Shimenawa
    draw_shide(c, 21, 24, length=4)
    draw_shide(c, 39, 24, length=4)
    draw_ofuda_vertical(c, 29, 23, h=6, bright=True, flutter=-1)

    # Heavy Sealing Hemp Cord & Fluttering Yellow Exorcism Ofuda wrapped around both pillars!
    # Left pillar bindings & fluttering talismans
    for ry in (28, 29, 34):
        c.hline(9, 17, ry, sw[3] if ry != 29 else sw[2])
        c.px(9, ry, sw[1])
        c.px(17, ry, sw[0])
    draw_ofuda_vertical(c, 11, 25, h=6, bright=True, flutter=0)
    draw_ofuda_vertical(c, 8, 30, h=6, bright=True, flutter=-1)   # fluttering outward left!
    draw_ofuda_vertical(c, 14, 32, h=6, bright=False, flutter=1)  # fluttering inward!
    draw_ofuda_horizontal(c, 10, 13, w=6, bright=True)

    # Right pillar bindings & fluttering talismans
    for ry in (27, 32, 33):
        c.hline(46, 54, ry, sw[3] if ry != 33 else sw[2])
        c.px(46, ry, sw[1])
        c.px(54, ry, sw[0])
    draw_ofuda_vertical(c, 49, 24, h=6, bright=True, flutter=0)
    draw_ofuda_vertical(c, 53, 29, h=6, bright=True, flutter=1)   # fluttering outward right!
    draw_ofuda_vertical(c, 46, 33, h=6, bright=False, flutter=-1)
    draw_ofuda_horizontal(c, 48, 13, w=6, bright=False)
    # Extra diagonal sealing ofuda slapped on upper Kasagi/Nuki joint
    c.line(18, 16, 22, 19, yl[4])
    c.line(18, 17, 22, 20, yl[3])
    c.px(19, 17, rd[3])
    c.px(21, 18, ik[0])

    c.save("jp-j17-cursed-torii-rk")


# ---------------------------------------------------------------------------
# 2. jp-j17-ofuda-sealed-dr (3x3 = 48x48, Class A)
# Dark aged Japanese wooden sanctuary sliding door heavily crisscrossed with
# layers of yellow-and-red brush-written sealing ofuda talismans.
# ---------------------------------------------------------------------------
def gen_ofuda_sealed_dr() -> None:
    c = PixelCanvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    pv = P["pavement"]
    sn = P["stone"]
    ms = P["moss"]
    sw = P["straw"]
    yl = P["yellow"]
    rd = P["red"]
    mp = P["maple"]
    cr = P["cream"]
    ik = P["ink"]
    st = P["steel"]

    # Ground shadow & 3/4 weathered granite sanctuary threshold sill (x=3..44, y=40..46)
    c.hline(5, 44, 46, kr[0])
    c.hline(4, 43, 45, pv[0])
    # 3/4 Stone threshold step top plane (y=40..42) + front stone face (y=43..44)
    c.rect(3, 40, 44, 42, pv[3])
    c.hline(3, 44, 40, sn[4])
    c.rect(3, 43, 44, 44, pv[1])
    c.box(3, 40, 44, 44, kr[0])
    c.hline(4, 43, 42, sn[5])  # front threshold step lip
    # Wooden sliding door bottom rail track (敷居, shikii) at y=40..41
    c.hline(8, 39, 40, dw[2])
    c.hline(8, 39, 41, dw[0])
    # Damp moss on stone corners
    c.rect(4, 42, 7, 43, ms[2])
    c.rect(40, 42, 43, 43, ms[1])

    # Deep 3/4 Sanctuary Timber Lintel & Eave Hood (x=3..44, y=2..10 — 6px top plane!)
    c.rect(3, 2, 44, 7, dw[4])
    c.box(3, 2, 44, 8, dw[0])
    c.hline(4, 43, 3, wd[4])
    c.hline(4, 43, 5, dw[3])
    # Wood plank grain & joints across 3/4 top beam
    for gx in (12, 24, 35):
        c.vline(gx, 3, 7, dw[2])
        c.vline(gx + 1, 3, 7, wd[4])
    c.px(8, 4, ms[2])
    c.px(39, 6, ms[2])
    # Bright 1px front timber lip (y=8) + 2px deep eave shadow (y=9..10)
    c.hline(3, 44, 8, cd[4])
    c.px(3, 8, dw[1])
    c.px(44, 8, dw[1])
    c.hline(4, 43, 9, dw[0])
    c.hline(4, 43, 10, dw[1])

    # Heavy Left & Right Aged Cedar Jamb Pillars (x=4..8 and x=39..43, y=9..41)
    for px0, is_right in ((4, False), (39, True)):
        c.rect(px0, 9, px0 + 4, 41, dw[3])
        c.vline(px0, 9, 41, dw[0])
        c.vline(px0 + 1, 10, 40, wd[3] if not is_right else dw[4])
        c.vline(px0 + 3, 10, 40, dw[1])
        c.vline(px0 + 4, 9, 41, dw[0])
        # Oxidized iron corner brackets (金具)
        for by in (12, 37):
            c.rect(px0 + 1, by, px0 + 3, by + 1, st[1])
            c.px(px0 + 2, by, st[3])

    # Twin Dark Wooden Sanctuary Sliding Doors (舞良戸, x=9..23 and x=24..38, y=11..40)
    for dx0, dx1 in ((9, 22), (25, 38)):
        c.rect(dx0, 11, dx1, 40, dw[2])
        # Inner door stiles
        c.vline(dx0, 11, 40, dw[3])
        c.vline(dx1, 11, 40, dw[1])
        # Horizontal mairado wooden battens (桟) across aged cedar panels
        for by in (14, 19, 24, 29, 34, 38):
            c.hline(dx0 + 1, dx1 - 1, by, dw[4])
            c.hline(dx0 + 1, dx1 - 1, by + 1, dw[0])
        # Subtle vertical aged wood grain
        for vx in range(dx0 + 2, dx1 - 1, 3):
            for vy in range(12, 39):
                if vy not in (14, 15, 19, 20, 24, 25, 29, 30, 34, 35, 38, 39):
                    c.px(vx, vy, dw[3] if (vx + vy) % 2 == 0 else wd[1])

    # Recessed Bronze Door Pull Cups (引手)
    c.rect(19, 25, 20, 28, st[1])
    c.px(19, 26, st[3])
    c.rect(27, 25, 28, 28, st[1])
    c.px(27, 26, st[3])

    # Ominous 2px Slightly-Ajar Center Door Crack (x=23..24, y=11..40) leaking dark curse miasma!
    c.vline(23, 11, 40, ik[0])
    c.vline(24, 11, 40, kr[0])
    # Eerie faint crimson/violet curse seep inside the dark crack
    for cy in (17, 22, 23, 31, 32):
        c.px(23, cy, mp[1])
        c.px(24, cy, ik[1])

    # Thick Braided Shimenawa Sealing Rope & Rusted Iron Chain stretched across the doors (y=21..23)
    for x in range(6, 42):
        twist = (x // 2) % 2
        c.px(x, 21, sw[4] if twist == 0 else sw[3])
        c.px(x, 22, sw[2] if twist == 0 else sw[1])
    # Padlocked iron hasp right across center seam at y=25..27
    c.rect(21, 25, 26, 27, st[2])
    c.hline(21, 26, 25, st[4])
    c.rect(23, 27, 24, 29, yl[2])  # tarnished brass padlock

    # Dense, Frantic Crisscrossing Layers of Yellow & Cream Brush-Written Exorcism Ofuda!
    # 1) Diagonal X-cross talisman strips sealing the center crack (upper & lower X-seals!)
    diag_strips = [
        # (x_start, y_start, x_end, y_end, paper_ramp)
        (15, 13, 31, 20, yl),
        (32, 13, 16, 20, cr),
        (14, 29, 32, 37, yl),
        (33, 28, 15, 36, yl),
    ]
    for xs, ys, xe, ye, ramp in diag_strips:
        steps = max(abs(xe - xs), abs(ye - ys))
        for s in range(steps + 1):
            u = s / steps
            ix = int(round(xs + (xe - xs) * u))
            iy = int(round(ys + (ye - ys) * u))
            c.px(ix, iy, ramp[5])
            c.px(ix, iy + 1, ramp[4])
            c.px(ix, iy + 2, ramp[2])
            if s in (2, steps - 2):
                c.px(ix, iy + 1, rd[3])
            elif s % 2 == 1:
                c.px(ix, iy + 1, ik[0] if (s % 4 == 1) else rd[2])

    # 2) Horizontal sealing talismans bridging the center crack & jambs
    draw_ofuda_horizontal(c, 19, 12, w=10, bright=True)
    draw_ofuda_horizontal(c, 18, 23, w=12, bright=True)
    draw_ofuda_horizontal(c, 20, 36, w=9, bright=False)
    draw_ofuda_horizontal(c, 7, 17, w=7, bright=False)
    draw_ofuda_horizontal(c, 34, 25, w=7, bright=True)

    # 3) Vertical talismans hanging along panels, lintel, and peeling near bottom sill
    draw_ofuda_vertical(c, 11, 13, h=6, bright=True, flutter=0)
    draw_ofuda_vertical(c, 34, 13, h=6, bright=False, flutter=0)
    draw_ofuda_vertical(c, 12, 26, h=7, bright=True, flutter=-1)
    draw_ofuda_vertical(c, 33, 30, h=7, bright=True, flutter=1)
    draw_ofuda_vertical(c, 22, 18, h=6, bright=True, flutter=0)
    # One half-fallen torn talisman resting on the stone threshold sill!
    c.rect(15, 41, 19, 42, yl[4])
    c.px(16, 41, rd[3])
    c.px(18, 42, ik[0])

    c.save("jp-j17-ofuda-sealed-dr")


# ---------------------------------------------------------------------------
# 3. jp-j17-ofuda-pillar-bd (2x4 = 32x64, Class A)
# Tall weathered dark-cedar shrine pillar bound tightly with thick hemp
# shimenawa rope, white paper shide and yellow sealing talismans.
# ---------------------------------------------------------------------------
def gen_ofuda_pillar_bd() -> None:
    c = PixelCanvas(32, 64)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    pv = P["pavement"]
    sn = P["stone"]
    ms = P["moss"]
    sw = P["straw"]
    wh = P["white"]
    yl = P["yellow"]
    rd = P["red"]
    ik = P["ink"]

    # Ground contact shadow & Carved Granite Soseki Pedestal Base (x=5..26, y=53..62)
    c.ellipse_fill(16.5, 60.5, 11.2, 2.8, kr[0])
    c.ellipse_fill(16.0, 59.8, 10.2, 2.5, pv[0])
    # Stone plinth body + 3/4 elliptical stone top collar (y=53..60)
    c.rect(6, 55, 25, 59, pv[2])
    c.vline(6, 55, 59, pv[0])
    c.vline(7, 55, 59, sn[4])
    c.vline(24, 55, 59, pv[1])
    c.vline(25, 55, 59, kr[0])
    c.hline(7, 24, 60, kr[0])
    c.ellipse_fill(15.5, 54.8, 9.8, 3.0, pv[1])
    c.ellipse_fill(15.5, 54.5, 8.8, 2.4, sn[4])
    # Moss patches on granite soseki base
    for mx, my in ((8, 57), (9, 58), (10, 58), (21, 58), (22, 57), (23, 58)):
        c.px(mx, my, ms[2] if (mx + my) % 2 == 0 else ms[3])

    # Tall Cylindrical Dark-Cedar Shrine Pillar Shaft (x=9..22, y=7..55)
    for y in range(7, 56):
        c.px(9, y, dw[0])
        c.px(10, y, dw[3])
        c.px(11, y, wd[3])
        c.px(12, y, wd[4])   # top-left cylindrical wood highlight
        c.px(13, y, wd[3])
        c.px(14, y, dw[4])
        c.px(15, y, dw[3])
        c.px(16, y, dw[3])
        c.px(17, y, dw[2])
        c.px(18, y, dw[2])
        c.px(19, y, dw[1])   # core shadow
        c.px(20, y, dw[1])
        c.px(21, y, dw[2])   # subtle rim bounce
        c.px(22, y, dw[0])

        # Aged vertical cedar split cracks & bark grain
        if 11 <= y <= 52:
            if y % 6 in (0, 1, 2) and y < 44:
                c.px(15, y, dw[1])
            if y % 8 in (3, 4, 5):
                c.px(18, y, dw[0])
            if y >= 48 and (y % 2 == 0):
                c.px(11, y, ms[2])
                c.px(19, y, ms[1])

    # True 3/4 Elliptical Wood Cross-Section Top Cap! (cx=15.5, cy=6.8, rx=6.8, ry=3.2 — 7px tall!)
    c.ellipse_fill(15.5, 6.8, 7.0, 3.4, dw[0])
    c.ellipse_fill(15.5, 6.8, 6.0, 2.6, cd[4])
    c.ellipse_fill(15.5, 6.8, 4.2, 1.8, wd[4])
    c.ellipse_fill(15.5, 6.8, 2.2, 1.0, cd[5])
    c.px(15, 7, dw[3])  # heartwood pith center
    # Radial drying check split in wood top face + front bevel highlight
    c.line(15, 7, 20, 8, dw[2])
    c.hline(12, 18, 9, cd[5])
    c.px(11, 5, ms[3])
    c.px(12, 5, ms[2])

    # Upper & Lower Multi-Coil Thick Hemp Shimenawa Bindings (3/4 curved elliptical wraps!)
    def draw_rope_band(y_top: int, coils: int) -> None:
        for coil in range(coils):
            yc = y_top + coil * 3
            for x in range(8, 24):
                # 3/4 downward front curve on cylinder
                dx_norm = (x - 15.5) / 7.5
                curve = int(round(1.4 * (1.0 - dx_norm * dx_norm)))
                ry = yc + curve
                twist = ((x + coil) // 2) % 2
                if x in (8, 23):
                    c.px(x, ry, sw[0])
                    c.px(x, ry + 1, sw[0])
                else:
                    hi = sw[5] if x <= 16 else sw[4]
                    lo = sw[3] if x <= 16 else sw[2]
                    c.px(x, ry - 1, sw[1])
                    c.px(x, ry, hi if twist == 0 else lo)
                    c.px(x, ry + 1, lo if twist == 0 else sw[1])
                    c.px(x, ry + 2, dw[0])

    # Upper thick 3-coil shimenawa wrap (y=17..26) + heavy knot
    draw_rope_band(17, 3)
    # Prominent braided sacred knot (結び) on front-center of upper shimenawa (x=14..18, y=21..26)
    c.rect(14, 21, 17, 25, sw[4])
    c.box(14, 21, 17, 25, sw[1])
    c.px(15, 22, sw[5])
    c.px(16, 23, sw[5])
    # Frayed straw tails hanging from knot
    c.line(14, 26, 12, 30, sw[4])
    c.line(17, 26, 19, 30, sw[3])

    # Lower 2-coil shimenawa wrap (y=38..44)
    draw_rope_band(38, 2)

    # Crisp White Paper Shide Zigzags tucked into the upper & lower shimenawa coils
    draw_shide(c, 9, 25, length=5)
    draw_shide(c, 21, 25, length=5)
    draw_shide(c, 15, 44, length=4)

    # Layered Yellow-and-Red Sealing Ofuda Talismans tucked under ropes & nailed to cedar shaft!
    draw_ofuda_vertical(c, 11, 11, h=6, bright=True, flutter=0)
    draw_ofuda_vertical(c, 17, 12, h=6, bright=False, flutter=0)
    draw_ofuda_vertical(c, 11, 29, h=7, bright=True, flutter=-1)
    draw_ofuda_vertical(c, 17, 30, h=7, bright=True, flutter=1)
    draw_ofuda_horizontal(c, 12, 34, w=8, bright=True)
    draw_ofuda_vertical(c, 10, 45, h=7, bright=True, flutter=-1)
    draw_ofuda_vertical(c, 19, 46, h=6, bright=False, flutter=0)

    c.save("jp-j17-ofuda-pillar-bd")


# ---------------------------------------------------------------------------
# 4. jp-j17-cursed-mirror-j (2x3 = 32x48, Class A)
# Ornate antique Japanese pedestal shrine mirror with cracked misty glass
# and torn crimson silk cover.
# ---------------------------------------------------------------------------
def gen_cursed_mirror_j() -> None:
    c = PixelCanvas(32, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    yl = P["yellow"]
    sw = P["straw"]
    gl = P["glass"]
    tl = P["tile"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    mp = P["maple"]
    kr = P["kuro"]
    pv = P["pavement"]
    ik = P["ink"]

    # Ground contact shadow (y=44..46)
    c.hline(6, 26, 46, kr[0])
    c.rect(5, 44, 26, 45, pv[0])

    # Class A Ornate Tiered Black-Lacquer & Tarnished-Gilt Shrine Stand (台座, x=4..27, y=31..44)
    # 1) 5px Deep 3/4 Pedestal Tabletop Platform (y=31..35)
    c.rect(5, 31, 26, 35, dw[3])
    c.box(5, 31, 26, 35, dw[0])
    c.hline(6, 25, 32, wd[3])
    c.hline(6, 25, 34, dw[2])
    # Tarnished gold corner inlays & front lip (y=35)
    c.hline(5, 26, 35, sw[3])
    c.px(6, 32, yl[3])
    c.px(25, 32, yl[2])
    c.hline(5, 26, 36, dw[0])  # under-lip shadow

    # 2) Carved Front Apron & Auspicious Cutout Legs (y=37..44)
    c.rect(6, 37, 25, 41, dw[2])
    c.vline(6, 37, 43, dw[0])
    c.vline(25, 37, 43, dw[0])
    # Tarnished bronze cloud emblem on front apron
    c.hline(13, 18, 38, yl[3])
    c.hline(14, 17, 39, sw[2])
    # Cutout arched opening under apron + bottom base runner bar
    c.rect(10, 41, 21, 42, kr[0])
    c.hline(4, 27, 43, dw[3])
    c.hline(4, 27, 44, dw[0])
    c.px(5, 43, yl[3])
    c.px(26, 43, yl[2])

    # Carved Cloud/Wave Bronze Cradle Arms holding the circular Shinkyo mirror (x=8..23, y=26..33)
    c.rect(9, 28, 12, 33, dw[2])
    c.vline(9, 28, 33, dw[0])
    c.vline(10, 27, 32, sw[3])
    c.rect(19, 28, 22, 33, dw[1])
    c.vline(22, 28, 33, dw[0])
    c.vline(21, 27, 32, sw[2])

    # Ornate Eight-Lobed Antique Bronze & Lacquer Shrine Mirror Frame (神鏡, cx=15.5, cy=18.5)
    # 3/4 Top rim thickness shifted 2px up in dark bronze so upper rim depth is clearly visible!
    c.ellipse_fill(15.5, 17.2, 10.6, 11.2, dw[0])
    c.ellipse_fill(15.5, 17.5, 9.8, 10.4, sw[3])
    c.ellipse_fill(15.5, 18.8, 10.6, 11.0, dw[0])
    c.ellipse_fill(15.5, 18.8, 9.6, 10.0, sw[2])
    # Metallic antique bronze outer bezel highlights (top-left bright gilt, bottom-right tarnished)
    for y in range(7, 30):
        for x in range(5, 27):
            nx = (x - 15.5) / 9.6
            ny = (y - 18.8) / 10.0
            r2 = nx * nx + ny * ny
            if 0.64 < r2 <= 1.0:
                if nx + ny < -0.35:
                    c.px(x, y, yl[4])
                elif nx + ny < 0.2:
                    c.px(x, y, sw[3])
                else:
                    c.px(x, y, sw[1])

    # Inner Dark Rim & Cracked Misty Shrine Mirror Glass (cx=15.5, cy=19.0, rx=7.5, ry=8.0)
    c.ellipse_fill(15.5, 19.0, 7.7, 8.2, ik[0])
    for y in range(11, 28):
        for x in range(8, 24):
            nx = (x - 15.5) / 7.2
            ny = (y - 19.0) / 7.7
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                # Misty twilight blue-grey glass with eerie pale fog swirl in center!
                dist_center = math.sqrt((nx + 0.1) ** 2 + (ny - 0.05) ** 2)
                if dist_center < 0.35:
                    col = gl[1]  # eerie shadowy silhouette smudge deep in mist!
                elif dist_center < 0.62:
                    col = tl[4] if (x + y) % 2 == 0 else gl[4]
                elif nx + ny < -0.2:
                    col = gl[5]
                else:
                    col = tl[2]
                c.px(x, y, col)

    # Sharp Spiderweb Fracture Cracks cutting across the misty mirror glass!
    c.line(10, 14, 21, 24, ik[0])
    c.line(10, 13, 21, 23, cw[5])
    c.line(15, 18, 20, 14, ik[0])
    c.line(15, 17, 20, 13, wh[6])
    c.line(15, 19, 12, 24, cw[4])
    c.px(15, 18, wh[6])  # bright impact fracture node

    # Torn Crimson Silk Cover draped over top-right crown & trailing down right side! (x=11..28, y=4..34)
    # 1) 3/4 Top crimson silk hood resting across upper mirror rim (x=11..25, y=4..12)
    for y in range(4, 13):
        x1 = 13 if y == 4 else (11 if y <= 9 else 14 + (y - 9) * 2)
        x2 = 22 if y == 4 else (25 if y <= 8 else 27)
        for x in range(x1, x2 + 1):
            if y == 4 or x == x1:
                col = mp[0]
            elif y <= 6:
                col = rd[4] if (x + y) % 5 != 0 else yl[3]  # subtle gold brocade fleck
            elif y <= 9:
                col = rd[3] if x < 23 else rd[2]
            else:
                col = mp[2]
            c.px(x, y, col)

    # 2) Hanging tattered crimson silk drapery & torn jagged ribbons on right side (x=20..28, y=11..34)
    for y in range(11, 31):
        w_left = 20 if y <= 16 else (21 if y <= 22 else 22)
        w_right = 27 if y <= 25 else 26
        for x in range(w_left, w_right + 1):
            if x == w_left or x == w_right:
                col = mp[0]
            elif x == w_left + 1:
                col = rd[3]
            elif x == w_left + 2:
                col = rd[2] if (y % 4 != 0) else yl[2]
            elif x == w_left + 3:
                col = mp[2]
            else:
                col = mp[1]
            c.px(x, y, col)

    # Jagged torn silk tails & loose crimson threads hanging down to y=34
    c.vline(22, 30, 33, rd[2])
    c.vline(23, 30, 34, mp[1])
    c.vline(25, 29, 32, rd[3])
    c.vline(26, 29, 33, mp[0])
    # Small yellow sealing ofuda pasted at bottom-left of mirror frame!
    draw_ofuda_vertical(c, 6, 24, h=6, bright=True, flutter=-1)

    c.save("jp-j17-cursed-mirror-j")


# ---------------------------------------------------------------------------
# 5. jp-j17-warainingyo-tree (3x4 = 48x64, Class A)
# Ancient dark knotted Japanese shrine cedar tree trunk with a folklore straw
# curse doll (warainingyo) nailed to the bark in midnight gloom.
# ---------------------------------------------------------------------------
def gen_warainingyo_tree() -> None:
    c = PixelCanvas(48, 64)
    dw = P["darkwood"]
    wd = P["wood"]
    fl = P["foliage"]
    md = P["midori"]
    gn = P["green"]
    ms = P["moss"]
    sw = P["straw"]
    cr = P["cream"]
    rd = P["red"]
    mp = P["maple"]
    st = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]
    ik = P["ink"]

    # 2-Step Opaque Ground Contact Shadow & Mossy Forest Roots Bed (x=5..43, y=54..62)
    c.ellipse_fill(24.5, 59.0, 18.5, 3.8, kr[0])
    c.ellipse_fill(24.0, 58.0, 16.5, 3.3, pv[0])
    # Mossy forest stones tucked between gnarled cedar roots
    for sx, sy in ((9, 57), (10, 58), (36, 58), (37, 57), (18, 60), (29, 60)):
        c.rect(sx, sy, sx + 2, sy + 1, ms[1])
        c.px(sx, sy, ms[3])

    # Gnarled Ancient Shrine Cedar Trunk & Splayed Buttress Roots (神木, x=7..40, y=20..60)
    # Draw flared buttress roots first (y=48..60)
    root_arms = [
        # (x_top, y_top, x_bot, y_bot, half_w, bright_side)
        (17, 48, 7, 58, 2, True),
        (20, 50, 14, 60, 2, True),
        (24, 51, 24, 61, 3, True),
        (28, 50, 34, 60, 2, False),
        (31, 48, 40, 58, 2, False),
    ]
    for xt, yt, xb, yb, hw, bright in root_arms:
        steps = max(abs(xb - xt), abs(yb - yt))
        for s in range(steps + 1):
            u = s / steps
            cx = int(round(xt + (xb - xt) * u))
            cy = int(round(yt + (yb - yt) * u))
            for dx in range(-hw, hw + 1):
                if dx == -hw or dx == hw:
                    col = dw[0]
                elif dx < 0:
                    col = wd[2] if bright else dw[3]
                elif dx == 0:
                    col = dw[3] if bright else dw[2]
                else:
                    col = dw[1]
                c.px(cx + dx, cy, col)
        # Moss dusting along upper root ridges
        c.px((xt + xb) // 2 - 1, (yt + yb) // 2, ms[2])

    # Main Knotted Ancient Cedar Trunk (x=14..33, y=20..53)
    for y in range(20, 54):
        # Organic gnarled trunk taper widening toward roots
        spread = 0 if y < 34 else (y - 34) // 5
        x_left = 15 - spread
        x_right = 32 + spread
        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right:
                col = dw[0]
            else:
                rel = x - x_left
                span = x_right - x_left
                # Deep vertical furrowed cedar bark ridges (no smooth flat fills!)
                ridge = (x * 3 + (y // 4)) % 4
                if rel <= 2:
                    col = wd[2] if ridge != 0 else dw[4]
                elif rel <= span * 0.45:
                    col = dw[4] if ridge in (0, 1) else (wd[2] if ridge == 2 else dw[2])
                elif rel <= span * 0.75:
                    col = dw[2] if ridge != 0 else dw[1]
                else:
                    col = dw[1] if ridge != 0 else dw[0]
                # Under-canopy deep midnight gloom at y=20..25
                if y <= 25 and col in (wd[2], dw[4]):
                    col = dw[2]
                # Creeping moss streaks along left & lower bark crevices
                if y >= 45 and ridge == 1 and rel in (2, 3, span - 3):
                    col = ms[1] if y % 2 == 0 else ms[2]
            c.px(x, y, col)

    # Dark Gnarled Bark Hollow / Scar Knot on upper-left trunk (x=16..19, y=29..33)
    c.rect(16, 30, 18, 32, ik[0])
    c.px(16, 29, dw[4])
    c.px(17, 29, wd[2])
    c.px(19, 31, dw[1])

    # Old Frayed Torn Shimenawa Rope Remnant still clinging high around trunk (x=14..33, y=26..28)
    for x in range(14, 34):
        if 23 <= x <= 26:
            continue  # snapped/rotted gap in the old sacred rope!
        twist = (x // 2) % 2
        c.px(x, 26, sw[3] if twist == 0 else sw[2])
        c.px(x, 27, sw[1])
    c.vline(22, 27, 30, sw[2])  # frayed hanging rope end
    c.vline(27, 27, 29, sw[1])

    # Multi-Cluster Midnight Shrine Cedar Canopy (6~8 layered pine/cedar needle clusters, NO circle!)
    canopy_clusters = [
        # (cx, cy, rx, ry, tier) — tier 0=back/deep gloom, 1=mid midnight boughs, 2=moonlit top-left crowns
        (11, 16, 8.5, 5.5, 0),
        (36, 17, 9.0, 5.5, 0),
        (24, 19, 12.5, 5.5, 0),
        (8, 11, 6.8, 4.8, 1),
        (39, 12, 7.2, 4.8, 1),
        (18, 12, 8.5, 5.5, 1),
        (30, 13, 8.5, 5.2, 1),
        (14, 6, 7.5, 4.5, 2),
        (25, 5, 8.5, 4.5, 2),
        (34, 7, 6.8, 4.2, 1),
    ]
    for cx, cy, rx, ry, tier in canopy_clusters:
        x0, x1 = int(cx - rx - 1), int(cx + rx + 1)
        y0, y1 = int(cy - ry - 1), int(cy + ry + 1)
        for y in range(max(1, y0), min(25, y1 + 1)):
            for x in range(max(1, x0), min(46, x1 + 1)):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                # Jagged cedar needle cluster silhouette (organic 2~4px bough tufts)
                jag = 0.14 * (((x // 2) * 5 + (y // 2) * 9) % 3 - 1)
                if nx * nx + ny * ny <= 1.0 + jag:
                    if ny > 0.55 or nx > 0.65:
                        col = fl[0] if tier == 0 else md[0]
                    elif tier == 2 and (nx + ny < -0.25):
                        # Cool moonlit midnight pine-needle rim highlight!
                        col = md[4] if (nx + ny < -0.75) else md[3]
                    elif nx + ny < 0.05:
                        col = md[2] if tier >= 1 else md[1]
                    else:
                        col = fl[1] if tier >= 1 else fl[0]
                    c.px(x, y, col)

    # Previous Old Iron Nail Scars driven into right bark (丑の刻参り repeated curse marks!)
    c.px(29, 34, ik[0])
    c.px(30, 34, st[4])
    c.px(29, 37, ik[0])
    c.px(30, 37, st[3])

    # CENTERPIECE: Folklore Straw Curse Doll (藁人形 Warainingyo) Nailed to Trunk! (x=18..29, y=32..48)
    # Cast shadow of straw doll against dark cedar bark
    c.rect(22, 34, 25, 45, dw[0])
    c.hline(19, 28, 38, dw[0])
    c.line(22, 44, 20, 48, dw[0])
    c.line(25, 44, 27, 48, dw[0])

    # 1) Woven Straw Head (x=22..25, y=32..35)
    c.rect(22, 32, 25, 35, sw[4])
    c.px(22, 32, sw[5])
    c.px(23, 32, cr[5])
    c.px(25, 35, sw[2])
    # Twine neck tie
    c.hline(22, 25, 35, rd[2])

    # 2) Outstretched Woven Straw Arms (x=18..29, y=36..38)
    c.rect(18, 36, 29, 37, sw[4])
    c.hline(19, 28, 36, sw[5])
    c.hline(19, 28, 38, sw[2])
    # Frayed straw bundle wrist ends
    c.px(17, 36, sw[5])
    c.px(17, 37, sw[3])
    c.px(30, 36, sw[4])
    c.px(30, 37, sw[2])

    # 3) Bundled Straw Torso & Red Curse Paper Strip (x=21..26, y=36..43)
    c.rect(21, 36, 26, 43, sw[4])
    c.vline(21, 36, 43, sw[5])
    c.vline(26, 36, 43, sw[2])
    # Red curse paper / heart mark bound at chest
    c.rect(22, 38, 25, 41, rd[3])
    c.px(22, 38, rd[4])
    c.px(25, 41, mp[1])

    # 4) Splayed Woven Straw Legs (y=43..48)
    # Left leg
    c.line(22, 43, 20, 47, sw[5])
    c.line(23, 43, 21, 48, sw[3])
    c.px(19, 48, sw[4])
    # Right leg
    c.line(24, 43, 26, 48, sw[4])
    c.line(25, 43, 27, 47, sw[2])
    c.px(27, 48, sw[3])

    # 5) Heavy 5-Inch Iron Spike (五寸釘 Gosunkugi) Driven Straight Through the Doll's Chest!
    c.px(23, 39, ik[0])      # deep puncture hole shadow
    c.px(24, 39, st[3])      # iron spike shaft
    c.rect(23, 37, 24, 38, st[5])  # protruding forged iron nail head (angled 3/4 up-left)
    c.px(23, 37, cw_col := P["coolwhite"][5])  # cold moonlight metallic glint on spike head!
    c.px(24, 40, mp[0])      # dark curse stain beneath spike

    c.save("jp-j17-warainingyo-tree")


# ---------------------------------------------------------------------------
# 6. jp-j17-cursed-well-st (3x3 = 48x48, Class A)
# Iconic J-horror mossy circular grey-stone forest well covered partly by
# rotting wooden planks and tangled rope.
# ---------------------------------------------------------------------------
def gen_cursed_well_st() -> None:
    c = PixelCanvas(48, 48)
    sn = P["stone"]
    pv = P["pavement"]
    fg = P["flagstone"]
    kr = P["kuro"]
    ms = P["moss"]
    fl = P["foliage"]
    dw = P["darkwood"]
    wd = P["wood"]
    sw = P["straw"]
    ik = P["ink"]
    gl = P["glass"]

    # Damp Mossy Forest Stone Apron & Ground Shadow around Well Base (cx=23.5, cy=38.5)
    c.ellipse_fill(24.5, 40.2, 20.5, 6.2, kr[0])
    c.ellipse_fill(23.5, 39.2, 19.5, 5.8, fg[0])
    c.ellipse_fill(23.5, 38.8, 18.2, 5.2, fg[1])
    # Scattered damp flagstones & forest moss clumps around base
    for mx, my in ((6, 39), (7, 40), (9, 42), (38, 41), (40, 39), (15, 44), (32, 44)):
        c.rect(mx, my, mx + 2, my + 1, ms[2])
        c.px(mx, my, ms[3])

    # Cylindrical Mortar-and-Cobble Grey-Stone Well Body (x=7..40, y=18..42)
    # Front curved masonry wall below the elliptical rim (y=19..41)
    for y in range(19, 43):
        for x in range(7, 41):
            dx = (x - 23.5) / 16.5
            if abs(dx) > 1.0:
                continue
            # Bottom elliptical contour of the stone well cylinder (cy_bot=36.5, ry_bot=5.6)
            y_bot = 36.5 + 5.6 * math.sqrt(max(0.0, 1.0 - dx * dx))
            y_top_front = 18.5 + 6.5 * math.sqrt(max(0.0, 1.0 - dx * dx))
            if y > y_bot:
                continue
            if y < y_top_front - 1.0 and y > 20:
                continue

            # Cylindrical lighting + staggered curved cobble stone courses (4px course height)
            course = (y - int(2.2 * math.sqrt(max(0.0, 1.0 - dx * dx)))) // 4
            joint_y = ((y - int(2.2 * math.sqrt(max(0.0, 1.0 - dx * dx)))) % 4) == 0
            stagger = (course % 2) * 4
            joint_x = ((x + stagger) % 7) == 0

            if abs(dx) > 0.92 or y >= y_bot - 0.9:
                col = kr[0]
            elif joint_y or joint_x:
                col = kr[1] if dx < 0.3 else kr[0]
            else:
                if dx < -0.45:
                    col = pv[4]
                elif dx < 0.05:
                    col = pv[3] if (course + x) % 3 != 0 else sn[3]
                elif dx < 0.55:
                    col = pv[2]
                else:
                    col = pv[1]

            # Heavy creeping forest moss & damp dark water seepage streaks down stones!
            moss_seed = (x * 5 + y * 3) % 13
            if moss_seed in (0, 1) and abs(dx) < 0.85 and not (joint_y and dx > 0.4):
                col = ms[3] if dx < -0.1 else (ms[2] if dx < 0.4 else ms[1])
            elif x in (28, 29) and y >= 26:
                # Damp dark seep stain under the open right side of the well
                col = kr[1] if col != kr[0] else kr[0]

            c.px(x, y, col)

    # True 3/4 Elliptical Stone Well Rim Top (cx=23.5, cy=18.5, rx=16.5, ry=6.8 — 14px tall ellipse!)
    for y in range(11, 27):
        for x in range(7, 41):
            nx_out = (x - 23.5) / 16.5
            ny_out = (y - 18.5) / 6.8
            r2_out = nx_out * nx_out + ny_out * ny_out
            if r2_out <= 1.0:
                nx_in = (x - 23.5) / 11.8
                ny_in = (y - 18.7) / 4.4
                r2_in = nx_in * nx_in + ny_in * ny_in
                if r2_in > 1.0:
                    # Thick 4~5px 3/4 stone coping ring!
                    ang_joint = int((math.atan2(ny_out, nx_out) + math.pi) * 5.5)
                    is_seam = abs((math.atan2(ny_out, nx_out) + math.pi) * 5.5 - ang_joint) < 0.08
                    if r2_out > 0.90:
                        col = kr[0]
                    elif r2_in < 1.18:
                        col = pv[1] if ny_out < 0 else pv[5]  # crisp inner rim edge highlight on front lip!
                    elif is_seam:
                        col = pv[1]
                    elif nx_out + ny_out < -0.2:
                        col = sn[5] if (x + y) % 5 != 0 else ms[3]
                    elif nx_out + ny_out < 0.4:
                        col = pv[4] if (x * 3 + y) % 6 != 0 else ms[2]
                    else:
                        col = pv[3]
                    c.px(x, y, col)
                else:
                    # Pitch-dark abyssal J-horror well mouth interior!
                    # Back inner curved wet stone wall (y=14..18) fading into bottomless ink[0] void!
                    depth = y - (18.7 - 4.4 * math.sqrt(max(0.0, 1.0 - nx_in * nx_in)))
                    if depth < 1.6:
                        col = ms[1] if (x % 3 == 0) else pv[1]
                    elif depth < 3.0:
                        col = kr[1] if (x % 4 != 0) else gl[0]
                    else:
                        col = ik[0]  # deep pitch darkness (non-black #1a1226!)
                    c.px(x, y, col)

    # Partly Covering Rotting Dark Wooden Planks laid across Left/Rear 2/3 of Well Mouth!
    # Leaves an eerie gaping dark crescent opening on the front-right (x=25..35, y=18..22)!
    planks = [
        # (x1, y1, x2, y2, w_thick) — 3 weathered, split timber boards angled slightly across rim
        (7, 15, 36, 13, 3),   # Rear rotting plank spanning across back of rim
        (5, 19, 31, 16, 3),   # Middle broken plank (splintered right end at x=31!)
        (8, 23, 25, 20, 3),   # Front-left half-plank leaving front-right abyss exposed!
    ]
    for x1, y1, x2, y2, th in planks:
        steps = abs(x2 - x1)
        for s in range(steps + 1):
            u = s / steps
            px = int(round(x1 + (x2 - x1) * u))
            py = int(round(y1 + (y2 - y1) * u))
            # Jagged splintered right tip on middle & front planks
            if x2 <= 31 and s >= steps - 2 and (s % 2 == 1):
                continue
            c.px(px, py - 1, dw[0])
            # 3/4 Plank top face (2px) with wood grain & damp green rot moss
            grain = (px * 3 + py) % 7
            top_c1 = ms[2] if grain == 0 else (wd[3] if px < 22 else dw[4])
            top_c2 = dw[3] if grain != 2 else dw[2]
            c.px(px, py, top_c1)
            c.px(px, py + 1, top_c2)
            # 1px Plank front edge thickness + 1px cast shadow onto stone/abyss
            c.px(px, py + 2, dw[1])
            c.px(px, py + 3, dw[0])
        # End-grain caps
        c.vline(x1, y1, y1 + 2, dw[0])

    # Tangled Coiled Hemp Well Rope draped across rotting planks & trailing down front stone wall!
    # Coiled tangle on middle-left planks (x=13..22, y=15..20)
    c.ellipse_fill(17.5, 17.8, 4.2, 2.0, sw[1])
    c.ellipse_fill(17.5, 17.6, 3.4, 1.4, sw[4])
    c.ellipse_fill(17.5, 17.7, 1.8, 0.7, dw[2])
    # Rope trailing over front well lip into the dark gap AND spilling down front stones onto ground
    rope_trail_1 = [(20, 18), (22, 19), (24, 19), (26, 20), (27, 21)]  # disappears into dark abyss!
    for rx, ry in rope_trail_1:
        c.px(rx, ry, sw[3] if rx < 26 else sw[1])
    rope_trail_2 = [
        (21, 19), (22, 21), (23, 23), (24, 25), (24, 27), (25, 29),
        (26, 31), (26, 33), (27, 35), (28, 37), (29, 39), (31, 41), (33, 42), (35, 42),
    ]
    for idx, (rx, ry) in enumerate(rope_trail_2):
        c.px(rx, ry, sw[4] if idx % 2 == 0 else sw[3])
        c.px(rx + 1, ry, sw[1])

    # Half-peeling soaked yellow sealing ofuda stuck to front-left stone wall of the well
    draw_ofuda_vertical(c, 15, 27, h=6, bright=False, flutter=-1)

    c.save("jp-j17-cursed-well-st")


# ---------------------------------------------------------------------------
# 7. jp-j17-shimenawa-rock (4x3 = 64x48, Class A)
# Towering cracked dark granite sacred sealing boulder bound with heavy white
# shimenawa rope, shide zigzags and yellow talismans.
# ---------------------------------------------------------------------------
def gen_shimenawa_rock() -> None:
    c = PixelCanvas(64, 48)
    kr = P["kuro"]
    pv = P["pavement"]
    st = P["steel"]
    sn = P["stone"]
    ms = P["moss"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    sw = P["straw"]
    yl = P["yellow"]
    rd = P["red"]
    mp = P["maple"]
    ik = P["ink"]

    # Ground Contact Shadow & Mossy Sacred Gravel / Wedged Base Stones (x=4..59, y=36..46)
    c.ellipse_fill(32.5, 41.5, 26.5, 5.0, kr[0])
    c.ellipse_fill(31.5, 40.5, 24.8, 4.4, pv[0])

    # Towering Faceted Dark Granite Sacred Sealing Boulder (殺生石 / 磐座, x=8..55, y=3..43)
    # Sculpted via angular craggy polygon height-profile + faceted 3/4 top planes & steep front cliffs!
    top_profile = {}
    for x in range(8, 56):
        if x < 14:
            ty = 26 - (x - 8) * 3          # steep left shoulder rising y=26->11
        elif x < 22:
            ty = 11 - (x - 14) * 0.85      # upper-left ridge rising y=11->4
        elif x < 29:
            ty = 4 + (x - 22) * 0.35       # left summit plateau y=4..6
        elif x < 33:
            ty = 7 + abs(x - 30)           # cleft notch at the great crack! y=7..9
        elif x < 42:
            ty = 5 + (x - 33) * 0.55       # right summit ridge y=5..10
        elif x < 50:
            ty = 10 + (x - 42) * 1.6       # right craggy slope y=10->23
        else:
            ty = 23 + (x - 50) * 2.4       # far-right boulder base y=23->35
        top_profile[x] = int(round(ty))

    for x in range(8, 56):
        yt = top_profile[x]
        dx_norm = (x - 31.5) / 24.0
        yb = int(round(39.0 + 4.2 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))
        # Top-plane thickness (7~10px deep 3/4 upper rock crown facet!)
        crown_y = yt + (8 if 18 <= x <= 44 else 5)

        for y in range(yt, yb + 1):
            if y == yt or y == yb or x in (8, 55):
                col = kr[0]
            elif y <= crown_y:
                # 3/4 Upper Granite Crown Facets (lit from top-left sky)
                facet = (x // 4 + y // 3) % 4
                if x < 29:
                    col = kr[5] if facet in (0, 1) else (st[4] if facet == 2 else kr[4])
                elif x < 43:
                    col = kr[4] if facet != 0 else kr[3]
                else:
                    col = kr[3] if facet != 0 else kr[2]
                # Crisp front ridge highlight separating 3/4 crown plane from vertical cliff face
                if y == crown_y and 14 <= x <= 47:
                    col = kr[6] if x < 29 else kr[4]
            else:
                # Steep Front & Right Craggy Granite Cliff Planes
                crag = ((x + (y // 2)) // 5 + (y // 4)) % 5
                if x < 20:
                    col = kr[3] if crag in (0, 1) else kr[2]
                elif x < 33:
                    col = kr[2] if crag in (0, 1, 2) else (pv[2] if crag == 3 else kr[1])
                elif x < 45:
                    col = kr[1] if crag != 0 else kr[2]
                else:
                    col = kr[0] if crag in (0, 1) else kr[1]

            # Ancient forest moss blankets hugging upper crown ledges & damp lower base!
            if (yt + 1 <= y <= yt + 3 and (x * 3 + y) % 5 in (0, 1) and 13 <= x <= 48) or (
                y >= yb - 3 and (x + y) % 3 == 0
            ):
                col = ms[3] if (x < 30 and y < 20) else (ms[2] if x < 42 else ms[1])

            c.px(x, y, col)

    # Diagonal Secondary Fracture Lines & Crag Ridges for sharp monolithic rock sculpture
    c.line(15, 16, 23, 28, kr[1])
    c.line(16, 16, 24, 28, kr[4])
    c.line(43, 14, 38, 30, kr[0])
    c.line(42, 14, 37, 30, kr[3])

    # Small Wedged Anchor Rocks around base of monolith
    for bx, by, bw, bh in ((6, 36, 6, 5), (13, 39, 7, 5), (45, 39, 8, 5), (52, 35, 6, 6)):
        c.rect(bx, by, bx + bw, by + bh, kr[2])
        c.box(bx, by, bx + bw, by + bh, kr[0])
        c.hline(bx + 1, bx + bw - 1, by + 1, kr[4] if bx < 30 else kr[3])
        c.px(bx + 2, by + 1, ms[2])

    # GREAT JAGGED SEALING FISSURE splitting the dark monolith! (x=29..34, y=7..41)
    fissure_path = [
        (30, 7), (30, 8), (31, 9), (31, 10), (30, 11), (30, 12), (29, 13), (29, 14),
        (30, 15), (31, 16), (31, 17), (32, 18), (32, 19), (31, 20), (31, 21), (30, 22),
        (30, 23), (31, 24), (32, 25), (32, 26), (33, 27), (32, 28), (31, 29), (31, 30),
        (30, 31), (30, 32), (31, 33), (32, 34), (32, 35), (31, 36), (31, 37), (31, 38),
        (32, 39), (32, 40),
    ]
    for fx, fy in fissure_path:
        c.px(fx, fy, ik[0])
        c.px(fx + 1, fy, ik[0])
        # Subtle ominous crimson-violet sealed yokai miasma glinting deep inside the split!
        if fy in (12, 13, 17, 28, 29, 34):
            c.px(fx, fy, mp[2] if fy % 2 == 0 else rd[2])
        # Sharp broken granite highlight on right edge of fissure
        c.px(fx + 2, fy, kr[4] if fy < 22 else kr[3])
        c.px(fx - 1, fy, kr[1])

    # Heavy Sacred White Hemp Shimenawa Rope Binding the Monolith Shut!
    # 1) Secondary diagonal cross-strap rope over upper-left to mid-right shoulder
    for s in range(30):
        u = s / 29.0
        rx = int(round(16 + 29 * u))
        ry = int(round(12 + 13 * u))
        twist = (s // 2) % 2
        c.px(rx, ry - 1, kr[0])
        c.px(rx, ry, wh[5] if twist == 0 else cr[4])
        c.px(rx, ry + 1, cw[3] if twist == 0 else wh[3])

    # 2) Massive Primary Horizontal 3/4 Curved White Shimenawa Belt (x=9..54, y=20..26)
    for x in range(9, 55):
        dx_n = (x - 31.5) / 22.5
        ry = int(round(20.5 + 3.8 * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))))
        twist = (x // 3) % 2
        c.px(x, ry - 1, kr[0])
        if x < 44:
            c.px(x, ry, wh[6] if twist == 0 else wh[5])
            c.px(x, ry + 1, wh[5] if twist == 0 else cr[4])
            c.px(x, ry + 2, cw[2])
        else:
            c.px(x, ry, wh[4] if twist == 0 else cw[3])
            c.px(x, ry + 1, cw[2])
            c.px(x, ry + 2, wh[1])
        c.px(x, ry + 3, kr[0])

    # Huge Sacred Tie-Knot (大注連縄結び) Directly Over the Fissure (x=28..35, y=21..27)
    c.rect(28, 21, 35, 26, wh[5])
    c.box(28, 21, 35, 26, cw[1])
    c.hline(29, 34, 22, wh[6])
    c.vline(31, 22, 25, cw[3])
    c.vline(32, 22, 25, wh[6])
    # Thick tasseled white rope tails hanging from central knot
    c.line(29, 27, 27, 32, wh[5])
    c.line(30, 27, 28, 32, cw[3])
    c.line(33, 27, 35, 32, wh[5])
    c.line(34, 27, 36, 32, cw[2])

    # Five Crisp White Paper Shide Zigzags Hanging Along the Main Shimenawa
    for sx, sy in ((15, 24), (22, 26), (31, 27), (40, 26), (48, 24)):
        draw_shide(c, sx, sy, length=5)

    # Yellow-and-Red Sealing Ofuda Talismans Plastered Directly Across the Fissure & Rope!
    draw_ofuda_horizontal(c, 27, 14, w=9, bright=True)
    draw_ofuda_horizontal(c, 27, 32, w=9, bright=True)
    draw_ofuda_vertical(c, 18, 25, h=6, bright=True, flutter=-1)
    draw_ofuda_vertical(c, 36, 16, h=6, bright=True, flutter=0)
    draw_ofuda_vertical(c, 43, 25, h=6, bright=False, flutter=1)

    c.save("jp-j17-shimenawa-rock")


# ---------------------------------------------------------------------------
# 8. jp-j17-fox-statue-crk (2x3 = 32x48, Class A)
# Eerie cracked mossy stone Japanese kitsune fox guardian statue wearing a
# frayed crimson scarf and gripping a scroll.
# ---------------------------------------------------------------------------
def gen_fox_statue_crk() -> None:
    c = PixelCanvas(32, 48)
    pv = P["pavement"]
    sn = P["stone"]
    kr = P["kuro"]
    ms = P["moss"]
    rd = P["red"]
    mp = P["maple"]
    cr = P["cream"]
    yl = P["yellow"]
    ik = P["ink"]

    # Ground Contact Shadow (y=45..46)
    c.hline(6, 27, 46, kr[0])
    c.rect(5, 44, 26, 45, pv[0])

    # Class A Stepped Mossy Granite Pedestal Plinth (台座, x=5..26, y=31..45)
    # 1) 5px Deep 3/4 Top Pedestal Surface (y=31..35)
    c.rect(5, 31, 26, 35, pv[4])
    c.box(5, 31, 26, 35, kr[0])
    c.hline(6, 25, 32, sn[5])
    c.hline(6, 25, 34, pv[3])
    c.hline(5, 26, 35, sn[5])  # crisp front edge highlight lip
    c.hline(6, 25, 36, pv[0])  # 1px under-collar shadow
    # Moss patches on top pedestal slab
    c.rect(6, 32, 9, 34, ms[3])
    c.px(7, 34, ms[2])
    c.rect(22, 33, 25, 34, ms[2])

    # 2) Pedestal Front Block & Stepped Footing (y=37..45)
    c.rect(6, 37, 25, 42, pv[2])
    c.vline(6, 37, 42, kr[0])
    c.vline(7, 37, 42, pv[3])
    c.vline(24, 37, 42, pv[1])
    c.vline(25, 37, 42, kr[0])
    # Recessed front carving panel + weathering crack & moss
    c.rect(9, 38, 22, 41, pv[1])
    c.hline(9, 22, 41, pv[3])
    c.line(17, 35, 19, 42, ik[0])  # crack continuing down pedestal!
    c.px(18, 38, pv[4])
    c.rect(7, 40, 11, 42, ms[2])
    c.px(8, 41, ms[3])
    # Base slab (y=43..45)
    c.rect(4, 43, 27, 45, pv[3])
    c.box(4, 43, 27, 45, kr[0])
    c.hline(5, 26, 44, pv[2])
    c.rect(21, 43, 25, 44, ms[1])

    # Sweeping Bushy Upright Stone Kitsune Tail rising behind right haunch (x=20..26, y=13..32)
    for y in range(13, 33):
        if y <= 15:
            x1, x2 = 22, 24
        elif y <= 20:
            x1, x2 = 21, 26
        elif y <= 27:
            x1, x2 = 20, 26
        else:
            x1, x2 = 19, 24
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 13:
                col = kr[0]
            elif x <= x1 + 2 and y <= 24:
                col = pv[4] if y > 16 else ms[3]  # mossy stone tail tip!
            else:
                col = pv[2] if x < x2 - 1 else pv[1]
            c.px(x, y, col)
    c.px(23, 14, ms[3])
    c.px(24, 15, ms[2])

    # Seated Stone Kitsune Body, Haunches & Planted Forelegs (x=9..21, y=18..33)
    # Rear haunches sitting on pedestal (x=9..21, y=25..33)
    c.rect(9, 25, 21, 32, pv[2])
    c.vline(9, 26, 32, kr[0])
    c.vline(21, 26, 32, kr[0])
    c.hline(10, 20, 33, kr[0])
    # Seated left & right stone forelegs + paws planted proudly at front (x=10..13 and x=17..20, y=23..33)
    for px0, hi in ((10, pv[4]), (17, pv[3])):
        c.rect(px0, 23, px0 + 3, 32, hi)
        c.vline(px0, 23, 32, kr[0])
        c.vline(px0 + 3, 23, 32, pv[1])
        # Stone paw toes at y=32..33
        c.rect(px0, 31, px0 + 3, 33, sn[4] if px0 == 10 else pv[3])
        c.px(px0 + 1, 32, kr[1])
        c.px(px0 + 2, 33, kr[0])
    # Shadowed hollow between forelegs
    c.rect(14, 25, 16, 32, pv[1])
    c.vline(15, 27, 32, kr[1])

    # Diagonal Eerie Crack Across Stone Chest & Right Foreleg!
    c.line(12, 23, 18, 30, ik[0])
    c.px(13, 25, sn[5])
    c.px(17, 28, pv[4])

    # Frayed Crimson Votive Bib / Scarf (前掛け) Tied Around Kitsune's Neck (x=9..21, y=17..25)
    for y in range(17, 25):
        x1 = 9 if y <= 20 else 10 + (y - 20)
        x2 = 21 if y <= 20 else 20 - (y - 20)
        for x in range(x1, x2 + 1):
            # Ragged frayed notches along bottom edge
            if y >= 23 and (x % 2 == 1):
                continue
            if x == x1 or x == x2:
                col = mp[0]
            elif y <= 18:
                col = rd[4] if x < 17 else rd[3]
            elif x < 16:
                col = rd[3]
            else:
                col = mp[2]
            c.px(x, y, col)
    # Frayed scarf knot tail fluttering on left shoulder (x=7..9, y=18..22)
    c.line(9, 18, 7, 21, rd[3])
    c.line(9, 19, 8, 22, mp[1])

    # Angular Sculpted Stone Kitsune Head, Tall Pointed Vulpine Ears & Tapered Snout (x=9..21, y=2..16)
    # Left ear (x=9..12, y=3..9 — chipped broken tip!) & Right ear (x=18..21, y=2..9 — tall sharp fox ear!)
    c.hline(10, 11, 4, kr[0])   # jagged broken left ear tip
    c.rect(9, 5, 12, 9, pv[3])
    c.vline(9, 5, 9, kr[0])
    c.vline(12, 5, 8, kr[0])
    c.px(10, 5, sn[5])
    c.vline(11, 6, 8, kr[1])    # inner ear hollow

    c.px(20, 2, kr[0])          # tall needle-sharp right fox ear tip
    c.rect(19, 3, 20, 4, pv[4])
    c.px(19, 3, kr[0])
    c.px(21, 3, kr[0])
    c.rect(18, 5, 21, 9, pv[3])
    c.vline(18, 5, 8, kr[0])
    c.vline(21, 4, 9, kr[0])
    c.vline(19, 6, 8, kr[1])
    c.px(20, 5, ms[2])

    # Vulpine Diamond Cheekbones & Forehead tapering toward pointed fox muzzle (y=8..13)
    c.hline(12, 18, 7, kr[0])
    c.rect(11, 8, 19, 9, pv[4])
    c.vline(10, 9, 11, kr[0])
    c.vline(20, 9, 11, kr[0])
    c.rect(10, 10, 20, 11, pv[4])
    c.rect(11, 12, 19, 12, pv[3])
    c.px(10, 12, kr[0])
    c.px(20, 12, kr[0])
    c.hline(12, 18, 13, pv[3])
    c.px(11, 13, kr[0])
    c.px(19, 13, kr[0])
    # Moss patch & weathering fracture on stone forehead
    c.rect(12, 8, 14, 9, ms[3])
    c.line(16, 8, 15, 10, ik[0])
    # Eerie Narrow Slanted Kitsune Eyes (y=10..11)
    c.px(11, 10, ik[0])
    c.px(12, 11, yl[4])
    c.px(13, 11, ik[0])
    c.px(17, 11, ik[0])
    c.px(18, 11, yl[4])
    c.px(19, 10, ik[0])

    # Stone Scroll (巻物 Makimono) Clenched Tightly in Kitsune's Jaws! (x=8..22, y=14..16)
    c.rect(8, 14, 22, 16, cr[4])
    c.hline(9, 21, 14, cr[5])
    c.hline(9, 21, 16, pv[2])
    c.vline(8, 14, 16, kr[0])
    c.vline(22, 14, 16, kr[0])
    # Red scroll spindle cores visible at both rolled ends
    c.px(9, 15, rd[3])
    c.px(21, 15, rd[2])

    # Pointed Vulpine Upper Snout & Nose Overlapping Top Center of the Clenched Scroll!
    c.rect(14, 11, 16, 13, sn[5])
    c.hline(14, 16, 14, pv[4])
    c.px(15, 14, kr[0])  # sharp carved fox nose tip biting down over scroll center!

    c.save("jp-j17-fox-statue-crk")


# ---------------------------------------------------------------------------
# 9. jp-j17-blood-offering-a (3x2 = 48x32, Class B)
# Ominous deep-crimson lacquered ritual offering stand topped with flickering
# tall white candles, brass bell and dark sake bowl.
# ---------------------------------------------------------------------------
def gen_blood_offering_a() -> None:
    c = PixelCanvas(48, 32)
    rd = P["red"]
    mp = P["maple"]
    dw = P["darkwood"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    og = P["orange"]
    sw = P["straw"]
    st = P["steel"]
    pk = P["pink"]
    kr = P["kuro"]
    pv = P["pavement"]
    ik = P["ink"]

    # Ground Contact Shadow beneath ritual offering stand legs (y=28..30)
    c.rect(6, 28, 42, 29, pv[0])
    c.hline(8, 41, 30, kr[0])

    # Class B Deep-Crimson Lacquered Ritual Offering Table (朱塗り経机・供物台, x=4..43, y=13..29)
    # 1) Rear legs first (3/4 depth offset: rear feet end higher at y=26, darker crimson!)
    for rx in (9, 36):
        c.rect(rx, 21, rx + 2, 26, mp[1])
        c.vline(rx, 21, 26, mp[0])
        c.vline(rx + 2, 21, 26, ik[0])

    # 2) Deep 6px 3/4 Crimson Urushi-Lacquered Tabletop (x=5..42, y=13..18)
    c.rect(5, 13, 42, 18, mp[3])
    c.box(5, 13, 42, 18, mp[0])
    # Upturned traditional fudegaeshi scroll wing ends on left (x=4..5) & right (x=42..43)
    c.rect(4, 12, 5, 18, rd[3])
    c.vline(4, 12, 18, mp[0])
    c.px(5, 12, yl[3])   # gilt bronze end-cap fitting
    c.rect(42, 12, 43, 18, mp[2])
    c.vline(43, 12, 18, mp[0])
    c.px(42, 12, yl[2])
    # Glossy crimson lacquer sheen across 3/4 tabletop + subtle blood-dark center stain
    c.hline(6, 41, 14, rd[3])
    c.hline(8, 28, 15, mp[4])
    c.ellipse_fill(23.5, 16.5, 8.5, 1.8, mp[2])

    # Crisp 1px front tabletop edge lip (y=19) + 1px under-lip shadow (y=20)
    c.hline(4, 43, 19, rd[4])
    c.px(4, 19, yl[4])
    c.px(23, 19, yl[3])
    c.px(24, 19, yl[3])
    c.px(43, 19, yl[2])
    c.hline(5, 42, 20, mp[0])

    # 3) Carved Crimson Waist Apron & Foreground Legs with Floor Runners (y=21..29)
    c.rect(6, 21, 41, 22, mp[2])
    c.hline(6, 41, 23, mp[0])
    # Tarnished gilt decorative金具 (kanagu) fittings on apron
    for gx in (13, 23, 24, 34):
        c.px(gx, 21, yl[3])
    # Foreground curved cabriole/temple legs + bottom runner feet at y=28..29
    for fx in (6, 39):
        c.rect(fx, 21, fx + 2, 28, mp[3] if fx == 6 else mp[2])
        c.vline(fx, 21, 28, mp[0])
        c.vline(fx + 1, 22, 27, rd[3] if fx == 6 else mp[3])
        c.vline(fx + 2, 21, 28, mp[0])
        # Foot runner pad + gilt toe cap
        c.rect(fx - 1, 28, fx + 3, 29, mp[1])
        c.px(fx, 28, yl[3])
        c.hline(fx - 1, fx + 3, 29, ik[0])

    # RITUAL OFFERINGS ATOP THE CRIMSON ALTAR:
    # A) Folded White/Yellow Ritual Paper (敷紙 / 御札) under center offering bowl (x=17..29, y=15..18)
    c.rect(18, 15, 29, 17, wh[5])
    c.hline(17, 28, 16, wh[6])
    c.px(19, 17, rd[3])  # small red droplet stain on white ritual paper!

    # B) Center Dark Earthenware / Black-Lacquer Sake Bowl filled with Ominous Dark-Crimson Liquid (x=19..28, y=10..16)
    # Bowl pedestal foot & dark curved body (y=13..16)
    c.rect(21, 15, 26, 16, ik[0])
    c.ellipse_fill(23.5, 13.5, 4.8, 2.5, dw[0])
    c.ellipse_fill(23.5, 13.2, 4.3, 2.1, dw[2])
    # 3/4 Elliptical Rim & Dark Blood/Crimson Ritual Sake Surface (y=10..13)
    c.ellipse_fill(23.5, 11.8, 4.6, 1.9, dw[3])
    c.ellipse_fill(23.5, 11.8, 3.7, 1.3, mp[1])
    c.hline(21, 25, 12, rd[2])
    c.px(22, 11, pk[4])  # eerie specular liquid glint!

    # C) Gleaming Antique Brass Kagura / Orin Ritual Bell on Right of Tabletop (x=30..34, y=11..17)
    # Red silk cushion under bell (y=16..17)
    c.rect(30, 16, 34, 17, rd[3])
    c.hline(30, 34, 17, mp[1])
    # Brass bell dome / bowl + handle stem (y=11..15)
    c.rect(30, 13, 34, 15, yl[3])
    c.hline(31, 33, 12, yl[4])
    c.vline(32, 10, 12, sw[4])  # vertical brass handle
    c.px(32, 10, yl[5])
    c.px(31, 14, yl[5])         # bright brass gleam
    c.px(34, 14, yl[1])
    # Tiny wooden striker stick (りん棒) lying beside bell (x=31..34, y=18)
    c.hline(31, 34, 18, dw[4])

    # D) Twin Tall Flickering White Warosoku Ritual Candles on Left (x=10..13) & Right (x=36..39)!
    for cx, flame_tilt in ((11, -1), (37, -1)):
        # Dark wrought-iron saucer candlestick base on tabletop (y=14..17)
        c.ellipse_fill(cx + 0.5, 16.2, 2.6, 1.2, st[0])
        c.hline(cx - 1, cx + 2, 16, st[3])
        c.vline(cx, 14, 16, st[2])
        c.vline(cx + 1, 14, 16, st[1])

        # Tall Japanese tapered white wax candle (和蝋燭, wider at top, y=6..14) + dripping wax!
        for cy in range(6, 15):
            c.px(cx - 1 if cy <= 9 else cx, cy, wh[6])
            c.px(cx, cy, wh[6])
            c.px(cx + 1, cy, wh[4] if cy > 8 else wh[5])
            if cy <= 9:
                c.px(cx + 2, cy, cw[3])
        # Melted wax drips down sides
        c.vline(cx - 1, 10, 12, wh[5])
        c.px(cx + 2, 11, cw[4])
        # Black charred wick at y=5
        c.px(cx, 5, ik[0])

        # Tall Flickering Warm Amber-White Candle Flame (y=1..5, tilted by eerie draft!)
        c.px(cx, 4, yl[5])
        c.px(cx + 1, 4, og[4])
        c.px(cx + flame_tilt, 3, wh[6])
        c.px(cx, 3, yl[5])
        c.px(cx + 1, 3, og[3])
        c.px(cx + flame_tilt, 2, yl[5])
        c.px(cx + flame_tilt + 1, 2, og[4])
        c.px(cx + flame_tilt, 1, rd[4])

    # Small yellow sealing talisman hanging off front-left apron of the crimson stand!
    draw_ofuda_vertical(c, 13, 20, h=6, bright=True, flutter=0)

    c.save("jp-j17-blood-offering-a")


# ---------------------------------------------------------------------------
# 10. jp-j17-salt-circle-dc (3x2 = 48x32, Class C)
# Walkable ground decal of a crisp protective white purification salt ring
# poured across dark wooden floorboards.
# ---------------------------------------------------------------------------
def gen_salt_circle_dc() -> None:
    c = PixelCanvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    wh = P["white"]
    cw = P["coolwhite"]

    # 1) Calm, Low-Contrast Aged Dark Wooden Floorboards Patch (x=2..45, y=2..29)
    # Feathered organic wooden plank silhouette (zero harsh dark box border, character-friendly!)
    plank_rows = [2, 7, 13, 19, 25, 30]  # 5~6px horizontal wooden floorboard courses
    butt_joints = {0: (16, 35), 1: (27,), 2: (12, 33), 3: (23, 39), 4: (15, 31)}

    for y in range(2, 30):
        if y in (2, 29):
            x1, x2 = 10, 37
        elif y in (3, 28):
            x1, x2 = 6, 41
        elif y in (4, 27):
            x1, x2 = 4, 43
        elif y in (5, 26):
            x1, x2 = 3, 44
        else:
            x1, x2 = 2, 45

        # Identify which horizontal plank course this y belongs to
        p_idx = 0
        for idx in range(len(plank_rows) - 1):
            if plank_rows[idx] <= y < plank_rows[idx + 1]:
                p_idx = idx
                break
        is_seam_y = y in (7, 13, 19, 25)

        for x in range(x1, x2 + 1):
            is_butt_x = x in butt_joints.get(p_idx, ())
            # Calm low-contrast darkwood[2..4] + wood[2] plank grain (no noisy speckles!)
            grain = ((x // 4) * 5 + p_idx * 7 + (y % 3)) % 6
            if is_seam_y or is_butt_x:
                col = dw[2]
            elif (p_idx % 2) == 0:
                col = dw[3] if grain in (0, 1, 2) else (dw[4] if grain in (3, 4) else wd[2])
            else:
                col = dw[4] if grain in (0, 1) else (dw[3] if grain in (2, 3, 4) else dw[2])
            c.px(x, y, col)

    # 2) Crisp 3/4 Foreshortened Protective White Purification Salt Ring (塩の結界)
    # Centered at (23.5, 15.5) with rx=17.2, ry=9.6 so an RPG character stands cleanly inside!
    cx_ring, cy_ring = 23.5, 15.5
    rx_ring, ry_ring = 17.2, 9.6

    for y in range(4, 28):
        for x in range(4, 44):
            dx = (x - cx_ring) / rx_ring
            dy = (y - cy_ring) / ry_ring
            r = math.sqrt(dx * dx + dy * dy)
            # Normalized ring band around r == 1.0 (thickness ~2.5px in screen space)
            band = abs(r - 1.0)
            if band <= 0.145:
                # 3D poured salt-ridge shading: bright pure white crest, cool shadow on lower-outer slope
                is_crest = band <= 0.055
                on_south_slope = (r > 1.0 and dy > 0.15) or (r < 1.0 and dy < -0.15)
                grain_mod = (x * 7 + y * 11) % 5
                if is_crest:
                    col = wh[6] if grain_mod != 0 else wh[5]
                elif on_south_slope:
                    col = cw[3] if band <= 0.105 else wh[2]
                else:
                    col = wh[5] if band <= 0.10 else cw[4]
                c.px(x, y, col)
            elif 0.145 < band <= 0.21:
                # Crisp scattered salt grains feathered lightly along inner & outer edges of poured ring!
                scatter = (x * 13 + y * 19) % 11
                if scatter == 0 and c.get(x, y)[3] == 255:
                    c.px(x, y, wh[5] if (x + y) % 2 == 0 else cw[3])

    # 3) Four Cardinal Conical Mori-jio (盛り塩) Salt Pinch Peaks at N, S, W, E of the Ring!
    cardinal_mounds = [
        (23, 5),   # North pinch mound
        (23, 24),  # South pinch mound
        (6, 15),   # West pinch mound
        (40, 15),  # East pinch mound
    ]
    for mx, my in cardinal_mounds:
        # Tiny 3/4 conical white salt pyramid peak (3~4px wide, 3px tall)
        c.hline(mx, mx + 1, my - 1, wh[6])
        c.px(mx - 1, my, wh[5])
        c.px(mx, my, wh[6])
        c.px(mx + 1, my, wh[5])
        c.px(mx + 2, my, cw[3])
        c.hline(mx - 1, mx + 2, my + 1, cw[2])
        c.px(mx, my + 1, wh[4])

    c.save("jp-j17-salt-circle-dc")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j17-cursed-torii-rk", 4, 3, "A"),
    ("jp-j17-ofuda-sealed-dr", 3, 3, "A"),
    ("jp-j17-ofuda-pillar-bd", 2, 4, "A"),
    ("jp-j17-cursed-mirror-j", 2, 3, "A"),
    ("jp-j17-warainingyo-tree", 3, 4, "A"),
    ("jp-j17-cursed-well-st", 3, 3, "A"),
    ("jp-j17-shimenawa-rock", 4, 3, "A"),
    ("jp-j17-fox-statue-crk", 2, 3, "A"),
    ("jp-j17-blood-offering-a", 3, 2, "B"),
    ("jp-j17-salt-circle-dc", 3, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 340
    cell_h = 320
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 26, 34, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J17 Japanese Horror & Occult - Batch j17_b02 Cursed Shrine, Ofuda, Seals & Yokai (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(38, 42, 54, 255),
            outline=(72, 80, 96, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (256 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 70, 84, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (54, 60, 74, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 98, 114, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 98, 114, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(126, 138, 154, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(98, 110, 124, 255))

        short_label = name.replace("jp-j17-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_cursed_torii_rk()
    gen_ofuda_sealed_dr()
    gen_ofuda_pillar_bd()
    gen_cursed_mirror_j()
    gen_warainingyo_tree()
    gen_cursed_well_st()
    gen_shimenawa_rock()
    gen_fox_statue_crk()
    gen_blood_offering_a()
    gen_salt_circle_dc()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
