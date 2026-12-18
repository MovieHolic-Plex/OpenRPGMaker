#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J16 Japanese Vehicles — Batch j16_b09
(주차 타워·세차장·드라이브스루·어선 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective (deep rectangular 3/4 roof/top planes,
    vertical non-trapezoid side edges, front/back post depth offsets, elliptical 3/4
    steel turntable & lifebuoy/wheel arcs, and calm low-contrast walkable road decal)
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


# ---------------------------------------------------------------------------
# 1. jp-j16-mech-park-gate (4x3 = 64x48, Class A)
# Iconic Japanese urban mechanical multi-story parking-tower entrance with
# glowing green IN indicator, turntable and folding gate. NO people.
# ---------------------------------------------------------------------------
def gen_mech_park_gate() -> None:
    c = PixelCanvas(64, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    pv = P["pavement"]
    co = P["concrete"]
    gn = P["green"]
    fl = P["foliage"]
    yl = P["yellow"]
    og = P["orange"]
    bl = P["blue"]
    gl = P["glass"]
    rd = P["red"]

    # Ground shadow & concrete driveway apron (x=4..60, y=34..46)
    c.hline(6, 59, 46, pv[0])
    c.hline(8, 58, 47, kr[1])
    c.rect(5, 34, 58, 45, co[3])
    c.hline(5, 58, 34, co[2])
    c.hline(5, 58, 44, co[4])
    c.hline(5, 58, 45, co[1])
    c.vline(5, 34, 45, co[1])
    c.vline(58, 34, 45, co[1])
    # Subtle apron expansion joints & bevel highlights
    c.hline(6, 57, 35, co[4])
    c.vline(13, 35, 44, co[2])
    c.vline(50, 35, 44, co[2])

    # 3/4 Elliptical Brushed-Steel Vehicle Turntable (cx=31.5, cy=40.0, rx=18.5, ry=5.2)
    c.ellipse_fill(31.5, 40.0, 19.2, 5.6, st[1])
    c.ellipse_fill(31.5, 40.0, 17.8, 4.7, st[3])
    # Radial pie-wedge plates and top-left metallic sheen on turntable
    for y in range(35, 46):
        for x in range(13, 51):
            nx = (x - 31.5) / 17.6
            ny = (y - 40.0) / 4.5
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                ang = math.atan2(ny, nx)
                # Brushed steel sheen bands
                if nx + ny < -0.45:
                    col = st[5]
                elif nx + ny < 0.15:
                    col = st[4]
                elif nx + ny < 0.65:
                    col = st[3]
                else:
                    col = st[2]
                # Radial seam lines (8 segments)
                if abs(nx) < 0.05 or abs(ny) < 0.10 or abs(abs(nx) - abs(ny)) < 0.08:
                    col = st[2] if col in (st[4], st[5]) else st[1]
                c.px(x, y, col)

    # Parallel yellow tire-guide tracks across turntable + central pivot hub
    c.hline(21, 24, 38, yl[3])
    c.hline(21, 24, 42, yl[3])
    c.hline(39, 42, 38, yl[3])
    c.hline(39, 42, 42, yl[3])
    for gx in range(22, 24):
        c.vline(gx, 37, 43, st[2])
    for gx in range(40, 42):
        c.vline(gx, 37, 43, st[2])
    c.rect(20, 37, 20, 43, yl[4])
    c.rect(43, 37, 43, 43, yl[4])
    # Center turntable hub plate
    c.rect(30, 39, 33, 41, st[2])
    c.hline(30, 33, 39, st[5])
    c.px(31, 40, st[1])
    c.px(32, 40, st[4])

    # Mechanical Tower Portal Structure (x=5..58, y=2..35)
    # 1) Deep 3/4 flat roof deck (y=2..9, 8px deep!)
    c.rect(5, 2, 58, 9, cw[3])
    c.box(5, 2, 58, 9, st[1])
    c.hline(6, 57, 3, cw[5])
    c.hline(6, 57, 4, cw[4])
    c.hline(6, 57, 8, cw[2])
    # Roof transverse structural seams & motor service hatch on roof
    for rx in (16, 31, 47):
        c.vline(rx, 3, 8, cw[2])
        c.vline(rx + 1, 3, 8, cw[4])
    c.rect(21, 4, 28, 7, st[3])
    c.hline(21, 28, 4, st[5])
    c.hline(21, 28, 7, st[1])
    c.rect(35, 4, 43, 7, st[3])
    c.hline(35, 43, 4, st[5])
    c.hline(35, 43, 7, st[1])
    # Small amber warning beacon on top-right roof corner
    c.rect(53, 1, 55, 3, og[4])
    c.px(54, 1, yl[5])
    c.hline(52, 56, 4, st[2])

    # Front roof overhang lip & eave shadow
    c.hline(5, 58, 9, wh[5])
    c.hline(5, 58, 10, st[1])

    # 2) Upper Electronic Fascia Header (y=11..18)
    c.rect(5, 11, 58, 18, cw[4])
    c.vline(5, 11, 35, st[1])
    c.vline(58, 11, 35, st[1])
    c.vline(6, 11, 34, wh[5])
    c.vline(57, 11, 34, cw[2])
    c.hline(6, 57, 18, st[1])

    # Left Blue 'P' Parking Badge (x=8..14, y=12..17)
    c.rect(8, 12, 14, 17, bl[3])
    c.box(8, 12, 14, 17, bl[1])
    c.hline(9, 13, 12, bl[4])
    # Crisp white 'P' glyph inside badge
    c.vline(10, 13, 16, wh[6])
    c.hline(10, 12, 13, wh[6])
    c.hline(10, 12, 15, wh[6])
    c.px(12, 14, wh[6])

    # Center Glowing LED Matrix Box: Green 'IN' + Down Arrow (x=17..41, y=12..17)
    c.rect(17, 12, 41, 17, kr[0])
    c.hline(17, 41, 17, st[3])
    # 'I' (x=20..22, y=13..16)
    c.hline(20, 22, 13, gn[5])
    c.vline(21, 13, 16, fl[6])
    c.hline(20, 22, 16, gn[5])
    # 'N' (x=24..28, y=13..16)
    c.vline(24, 13, 16, fl[6])
    c.px(25, 14, gn[5])
    c.px(26, 15, gn[5])
    c.vline(27, 13, 16, fl[6])
    # Glowing Green '空' / Down-Arrow indicator on right side of LED screen (x=32..38)
    c.rect(31, 13, 39, 16, gn[1])
    c.vline(35, 13, 16, fl[6])
    c.px(34, 15, gn[5])
    c.px(36, 15, gn[5])
    c.hline(33, 37, 14, gn[4])

    # Right Height-Clearance Warning Plate '1.55M' (x=44..55, y=12..17)
    c.rect(44, 12, 55, 17, yl[4])
    c.box(44, 12, 55, 17, kr[1])
    for hx in (45, 48, 51, 54):
        c.px(hx, 13, kr[0])
        c.px(hx, 15, kr[0])
    c.hline(46, 53, 14, yl[5])
    c.px(47, 14, rd[3])
    c.px(50, 14, kr[0])
    c.px(52, 14, kr[0])

    # 3) Twin Heavy Portal Jamb Columns (x=5..13 and x=50..58, y=19..35)
    c.rect(6, 19, 13, 35, cw[3])
    c.vline(6, 19, 35, cw[5])
    c.vline(13, 19, 35, st[1])
    c.rect(50, 19, 57, 35, cw[3])
    c.vline(50, 19, 35, st[1])
    c.vline(57, 19, 35, cw[1])
    # Column base plinths & hazard yellow-black bumper guards on inner jambs
    c.rect(5, 33, 13, 35, st[2])
    c.rect(50, 33, 58, 35, st[2])
    for sy in range(25, 34):
        stripe_col = yl[4] if (sy % 2 == 0) else kr[1]
        c.px(12, sy, stripe_col)
        c.px(13, sy, stripe_col)
        c.px(50, sy, stripe_col)
        c.px(51, sy, stripe_col)

    # Left Pillar Driver Ticket / Operation Control Kiosk Box (x=7..11, y=22..31)
    c.rect(7, 22, 11, 31, st[4])
    c.box(7, 22, 11, 31, st[1])
    c.hline(8, 10, 23, gl[4])  # small screen
    c.px(8, 25, gn[4])         # start button
    c.px(10, 25, rd[4])        # emergency stop
    c.hline(8, 10, 28, kr[1])  # card slot

    # Right Pillar Mirror & Photoelectric Sensor Eye
    c.rect(53, 21, 56, 25, kr[1])
    c.rect(54, 22, 55, 24, gl[5])
    c.px(51, 29, rd[4])  # laser sensor LED
    c.px(12, 29, rd[4])

    # 4) Recessed Mechanical Lift Bay & Bi-Fold Stainless Safety Gate (x=14..49, y=19..34)
    # Deep dark mechanical lift bay interior
    c.rect(14, 19, 49, 34, kr[0])
    c.hline(14, 49, 19, kr[1])
    # Interior elevator steel pallet rails, chains, and wheel troughs visible inside
    c.rect(15, 31, 48, 34, kr[1])
    c.hline(15, 48, 32, st[2])
    # Steel pallet tire tracks receding inside bay
    c.rect(20, 31, 25, 34, st[2])
    c.hline(21, 24, 33, yl[3])
    c.rect(38, 31, 43, 34, st[2])
    c.hline(39, 42, 33, yl[3])
    # Vertical lift guide beams & overhead pallet chains in dark bay
    c.vline(26, 20, 30, kr[2])
    c.vline(37, 20, 30, kr[2])
    c.hline(25, 38, 22, kr[2])
    c.px(31, 21, rd[3])  # internal stop sensor lamp
    c.px(32, 21, rd[4])

    # Half-open Accordion Bi-Fold Stainless Gate Panels on Left (x=14..23) & Right (x=40..49)
    # Left 2 folded panels
    for px0, shade in ((14, st[4]), (19, st[3])):
        c.rect(px0, 19, px0 + 4, 34, shade)
        c.vline(px0, 19, 34, st[5])
        c.vline(px0 + 4, 19, 34, st[1])
        # Vertical glass vision slit & lower ventilation grille
        c.rect(px0 + 1, 21, px0 + 3, 26, gl[2])
        c.vline(px0 + 2, 21, 25, gl[5])
        for gy in (29, 31):
            c.hline(px0 + 1, px0 + 3, gy, st[1])
    # Right 2 folded panels
    for px0, shade in ((40, st[3]), (45, st[4])):
        c.rect(px0, 19, px0 + 4, 34, shade)
        c.vline(px0, 19, 34, st[5])
        c.vline(px0 + 4, 19, 34, st[1])
        c.rect(px0 + 1, 21, px0 + 3, 26, gl[2])
        c.vline(px0 + 2, 21, 25, gl[4])
        for gy in (29, 31):
            c.hline(px0 + 1, px0 + 3, gy, st[1])

    # Threshold steel sill strip at bay mouth (y=34)
    c.hline(14, 49, 34, st[3])
    c.hline(24, 39, 34, yl[3])

    c.save("jp-j16-mech-park-gate")


# ---------------------------------------------------------------------------
# 2. jp-j16-carport-roof-jp (4x3 = 64x48, Class A)
# Clean silver aluminum Japanese suburban residential single-carport canopy
# frame with translucent polycarbonate curved roof.
# ---------------------------------------------------------------------------
def gen_carport_roof_jp() -> None:
    c = PixelCanvas(64, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    tl = P["tile"]
    co = P["concrete"]
    pv = P["pavement"]
    kr = P["kuro"]
    yl = P["yellow"]

    # Ground contact elements: clean 3/4 depth offset between rear structure (y=38)
    # and front aluminum columns (y=45), plus subtle rear concrete wheel-stoppers
    # so the carport sits cleanly on any residential driveway tile!

    # Projected soft opaque canopy ground shadow bar along rear anchor line & post bases
    c.rect(6, 37, 57, 40, pv[1])
    c.hline(7, 56, 37, pv[2])
    c.hline(7, 56, 40, pv[0])

    # Twin Rear Concrete Car Wheel-Stopper Blocks (車止め) on parking pad (y=35..38)
    for wx in (17, 37):
        c.rect(wx, 35, wx + 9, 38, co[4])
        c.hline(wx, wx + 9, 35, co[6])
        c.hline(wx, wx + 9, 38, co[1])
        c.vline(wx, 35, 38, co[2])
        c.vline(wx + 9, 35, 38, co[1])
        # Yellow safety reflectors embedded in wheel stopper
        c.px(wx + 2, 36, yl[4])
        c.px(wx + 7, 36, yl[4])

    # Rear Support Aluminum Columns (higher Y=38 & slightly darker for 3/4 depth!)
    for rx in (10, 50):
        # Base footplate + shadow
        c.rect(rx - 1, 37, rx + 4, 39, pv[0])
        c.rect(rx - 1, 36, rx + 3, 38, st[2])
        c.hline(rx - 1, rx + 3, 36, st[4])
        # Vertical anodized aluminum rear column (y=22..36)
        c.vline(rx, 22, 36, st[1])
        c.vline(rx + 1, 22, 36, st[4])
        c.vline(rx + 2, 22, 36, st[3])
        c.vline(rx + 3, 22, 36, st[1])

    # Rear Longitudinal Tie-Beam & Rain Downspout along Left Rear Post
    c.hline(13, 49, 24, st[2])
    c.hline(13, 49, 25, st[1])
    # PVC / aluminum rainwater downpipe hugging left rear column
    c.vline(9, 23, 37, cw[3])
    c.vline(8, 23, 37, st[2])
    c.px(8, 37, cw[4])  # drain shoe elbow

    # Front Support Aluminum Columns (lower Y=45 & brighter silver for 3/4 foreground depth!)
    for fx in (5, 55):
        # Ground foot shadow
        c.rect(fx - 1, 45, fx + 5, 46, pv[0])
        c.hline(fx, fx + 4, 47, kr[1])
        # Bolted aluminum base flange
        c.rect(fx - 1, 43, fx + 4, 45, st[3])
        c.hline(fx - 1, fx + 4, 43, cw[4])
        c.px(fx, 44, st[1])
        c.px(fx + 3, 44, st[1])
        # Crisp foreground anodized silver H-column (y=23..43)
        c.vline(fx, 23, 43, st[2])
        c.vline(fx + 1, 23, 43, cw[5])
        c.vline(fx + 2, 23, 43, cw[3])
        c.vline(fx + 3, 23, 43, st[1])
        # Diagonal knee-brace haunch bracket at top (y=23..28)
        if fx < 30:
            c.line(fx + 3, 27, fx + 8, 23, st[3])
            c.line(fx + 3, 28, fx + 9, 23, st[1])
        else:
            c.line(fx, 27, fx - 5, 23, st[3])
            c.line(fx, 28, fx - 6, 23, st[1])

    # Deep 3/4 Curved Translucent Polycarbonate Roof Canopy (x=3..60, y=3..23 — 21px deep!)
    # Gentle Japanese residential arched profile: slightly arched side gables & 5 glazed bays
    # Outer rear aluminum purlin bar (y=3..4)
    c.hline(5, 58, 3, st[2])
    c.hline(4, 59, 4, cw[4])

    # Fill 5 smoky-cyan translucent polycarbonate roof bays (y=5..20)
    bay_ranges = [(5, 14), (16, 25), (27, 36), (38, 47), (49, 58)]
    for bx1, bx2 in bay_ranges:
        for y in range(5, 21):
            # Curved roof vertical shading: bright sky-lit crown at y=6..10, deeper smoky blue toward eaves
            if y in (5, 6):
                base = tl[4]
            elif y in (7, 8, 9):
                base = gl[5]
            elif y in (10, 11, 12):
                base = gl[4]
            elif y in (13, 14, 15, 16):
                base = gl[3]
            elif y in (17, 18):
                base = tl[3]
            else:
                base = gl[2]
            for x in range(bx1, bx2 + 1):
                col = base
                # Subtle horizontal sub-purlin shadow lines visible through translucent sheet (y=10, y=15)
                if y in (10, 15):
                    col = tl[3] if base in (gl[4], gl[5]) else tl[2]
                # Crisp diagonal sun-reflection streaks across each polycarbonate panel
                rel_x = x - bx1
                rel_y = y - 5
                if rel_x + rel_y in (6, 7):
                    col = gl[6] if y <= 14 else gl[5]
                elif rel_x + rel_y == 8:
                    col = cw[5] if y <= 10 else gl[4]
                elif rel_x + rel_y == 12 and y <= 15:
                    col = gl[5]
                c.px(x, y, col)

    # Transverse Anodized Aluminum Rafter Ribs dividing the 5 bays (x=3..4, 15, 26, 37, 48, 59..60)
    c.vline(3, 5, 21, st[2])
    c.vline(4, 4, 21, cw[5])
    for rx in (15, 26, 37, 48):
        c.vline(rx, 4, 20, cw[4])
        c.px(rx, 4, cw[5])
        c.px(rx, 20, st[3])
    c.vline(59, 4, 21, cw[3])
    c.vline(60, 5, 21, st[1])

    # Front Extruded Silver Aluminum Gutter Fascia & Drip Edge (y=21..23)
    c.hline(3, 60, 21, wh[6])   # crisp top-front specular ridge
    c.hline(3, 60, 22, cw[3])   # anodized fascia face
    c.hline(3, 60, 23, st[1])   # crisp underside shadow lip
    # End-cap bolts & gutter spout nozzle on left
    c.px(4, 22, st[2])
    c.px(59, 22, st[2])
    c.rect(5, 23, 7, 24, st[3])

    c.save("jp-j16-carport-roof-jp")


# ---------------------------------------------------------------------------
# 3. jp-j16-coin-wash-bay (3x3 = 48x48, Class A)
# Japanese self-service coin car-wash pressure-washer control kiosk with
# hanging high-pressure foam wand and coin slot.
# ---------------------------------------------------------------------------
def gen_coin_wash_bay() -> None:
    c = PixelCanvas(48, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    bl = P["blue"]
    nv = P["navy"]
    kr = P["kuro"]
    co = P["concrete"]
    pv = P["pavement"]
    rd = P["red"]
    yl = P["yellow"]
    og = P["orange"]
    gn = P["green"]
    pk = P["pink"]
    gl = P["glass"]

    # Ground shadow & concrete car-wash equipment island curb (x=5..43, y=38..46)
    c.hline(6, 43, 46, pv[0])
    c.hline(8, 42, 47, kr[1])
    c.rect(5, 38, 42, 45, co[3])
    c.hline(5, 42, 38, co[5])
    c.hline(5, 42, 44, co[2])
    c.hline(5, 42, 45, co[0])
    c.vline(5, 38, 45, co[1])
    c.vline(42, 38, 45, co[0])
    # Yellow/dark rubber corner bumper guards on concrete island front corners
    for bx in (5, 6, 41, 42):
        c.px(bx, 42, yl[4])
        c.px(bx, 43, kr[1])
        c.px(bx, 44, yl[3])
    # Small steel wash-water drain grate set into front-right of concrete pad
    c.rect(31, 41, 39, 43, st[1])
    for gx in (32, 34, 36, 38):
        c.vline(gx, 41, 43, st[3])

    # Main Self-Service Coin Car-Wash Control Kiosk Cabinet (x=8..31, y=7..40)
    # 1) Deep 3/4 Sloped Stainless Weather Hood & Top Cap (y=7..14 — 8px deep!)
    c.rect(8, 7, 31, 14, cw[4])
    c.box(8, 7, 31, 14, st[1])
    c.hline(9, 30, 8, wh[6])
    c.hline(9, 30, 9, cw[5])
    c.hline(9, 30, 13, cw[3])
    # Top seam & small blue beacon dome on top
    c.vline(19, 8, 13, cw[3])
    c.vline(20, 8, 13, cw[5])
    c.rect(18, 5, 21, 7, bl[4])
    c.px(19, 5, gl[6])
    c.hline(17, 22, 7, st[2])
    # Protruding weather visor lip (y=14) & 1px under-hood shadow (y=15)
    c.hline(7, 32, 14, wh[5])
    c.px(7, 14, st[2])
    c.px(32, 14, st[2])
    c.hline(8, 31, 15, nv[0])

    # 2) Kiosk Front Cabinet Body (x=8..31, y=16..40)
    c.rect(8, 16, 31, 40, cw[4])
    c.vline(8, 16, 40, st[1])
    c.vline(9, 16, 39, wh[5])
    c.vline(30, 16, 39, cw[2])
    c.vline(31, 16, 40, st[1])
    c.hline(8, 31, 40, st[1])

    # Vivid Blue Header Sign Panel 'コイン洗車' + Red LED Digital Countdown Timer (y=16..22)
    c.rect(10, 16, 29, 22, bl[3])
    c.hline(10, 29, 16, bl[4])
    c.hline(10, 29, 22, bl[1])
    # White title bars on left of blue header
    c.hline(11, 16, 18, wh[6])
    c.hline(11, 15, 20, yl[4])
    # Recessed dark LED timer window (x=18..28, y=17..21) glowing red '05'
    c.rect(18, 17, 28, 21, kr[0])
    # Red LED digit '0' & '5'
    c.box(20, 18, 22, 20, rd[4])
    c.px(21, 19, kr[0])
    c.hline(24, 26, 18, rd[5])
    c.px(24, 19, rd[4])
    c.hline(24, 26, 20, rd[5])

    # Course Selection Button Matrix & Coin Acceptor Panel (y=23..32)
    c.rect(10, 23, 29, 32, st[5])
    c.box(10, 23, 29, 32, st[2])
    # Left column: 4 colorful wash-mode push buttons (Water, Foam, Wax, Pause)
    c.rect(12, 24, 15, 25, bl[4])   # 水洗 Water
    c.rect(17, 24, 20, 25, pk[4])   # 泡 Foam
    c.rect(12, 27, 15, 28, yl[4])   # ワックス Wax
    c.rect(17, 27, 20, 28, rd[4])   # 一時停止 Stop
    # Tiny status LEDs beside buttons
    c.px(12, 30, gn[4])
    c.px(15, 30, gn[5])
    c.px(18, 30, og[4])

    # Right side of control plate: 100-yen Coin Slot & Coin Return Cup (x=22..28, y=24..31)
    c.rect(22, 24, 28, 31, cw[3])
    c.box(22, 24, 28, 31, st[2])
    c.vline(25, 25, 26, kr[0])      # vertical coin insertion slit
    c.px(26, 25, yl[4])             # 100-yen label dot
    c.rect(23, 28, 27, 30, kr[1])   # recessed coin return cup
    c.hline(23, 27, 30, st[4])

    # Lower Service Access Door with Blue Wave Stripe & Louvers (y=33..39)
    c.rect(10, 33, 29, 39, cw[3])
    c.hline(10, 29, 34, bl[4])
    c.hline(10, 29, 35, gl[5])
    for ly in (37, 38):
        c.hline(13, 20, ly, st[2])
    c.px(27, 36, st[1])  # key lock cylinder

    # Right Side High-Pressure Foam Wand, Spring Boom & Hose Quiver (x=32..43, y=4..41)
    # Side mounting brackets & vertical stainless wand quiver holster tube (x=34..38, y=25..40)
    c.rect(31, 21, 34, 23, st[2])
    c.rect(31, 34, 34, 36, st[2])
    # Cylindrical stainless holster quiver with 3/4 elliptical opening
    c.rect(34, 26, 38, 40, st[3])
    c.vline(34, 26, 40, st[1])
    c.vline(35, 26, 39, st[5])
    c.vline(38, 26, 40, st[1])
    c.hline(34, 38, 40, st[1])
    c.hline(34, 38, 25, st[5])
    c.hline(35, 37, 26, kr[0])  # dark hollow quiver mouth

    # Overhead spring-loaded hose mast & coiled high-pressure black rubber hose (y=4..29)
    c.vline(33, 6, 22, st[2])
    c.vline(34, 5, 22, st[5])
    c.hline(34, 39, 4, st[4])
    c.hline(34, 40, 5, st[2])
    # Helical spring coil guard at top boom tip (x=39..41, y=5..9)
    for sy in range(5, 10):
        c.px(40, sy, st[4] if sy % 2 == 0 else st[1])
        c.px(41, sy, st[2])

    # Thick looped black high-pressure rubber hose drooping from boom to wand trigger
    hose_pts = [
        (40, 10), (41, 11), (42, 12), (42, 13), (42, 14), (43, 15), (43, 16),
        (43, 17), (43, 18), (42, 19), (42, 20), (41, 21), (40, 22), (39, 21),
        (39, 19), (40, 17),
    ]
    for hx, hy in hose_pts:
        c.px(hx, hy, kr[0])
        c.px_under(hx - 1, hy, kr[2])

    # High-Pressure Trigger Spray Lance Wand resting angled in quiver!
    # Red insulated pistol trigger grip (x=37..40, y=18..22)
    c.rect(37, 18, 40, 21, rd[3])
    c.hline(37, 39, 18, rd[5])
    c.px(38, 20, kr[0])  # trigger guard hole
    # Stainless lance barrel descending into quiver + protruding top foam nozzle wand
    c.line(38, 18, 36, 26, st[5])
    c.line(39, 18, 37, 26, st[2])
    # Upper angled stainless spray barrel & yellow wide-fan foam nozzle tip (x=38..42, y=11..17)
    c.line(38, 17, 41, 12, cw[5])
    c.line(39, 17, 42, 12, st[2])
    c.rect(41, 10, 43, 12, yl[4])
    c.px(42, 10, yl[5])
    c.px(43, 11, og[3])

    # Blue Foam-Brush Bucket Stand tucked beside quiver (x=39..42, y=32..39)
    c.rect(39, 32, 42, 39, bl[3])
    c.vline(39, 32, 39, bl[4])
    c.vline(42, 32, 39, bl[1])
    c.hline(39, 42, 32, wh[6])  # soapy foam rim!
    c.px(40, 31, wh[5])
    # Foam brush handle sticking up
    c.vline(41, 26, 31, yl[4])
    c.px(41, 25, pk[4])

    c.save("jp-j16-coin-wash-bay")


# ---------------------------------------------------------------------------
# 4. jp-j16-highway-pa-sign (3x3 = 48x48, Class A)
# Warm green-and-brown Japanese expressway Service Area entrance monument
# sign with coffee-cup and restroom pictograms.
# ---------------------------------------------------------------------------
def gen_highway_pa_sign() -> None:
    c = PixelCanvas(48, 48)
    gn = P["green"]
    md = P["midori"]
    ch = P["cha"]
    wd = P["wood"]
    cd = P["cedar"]
    sn = P["stone"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    fl = P["foliage"]
    ln = P["lawn"]
    bl = P["blue"]
    rd = P["red"]
    yl = P["yellow"]
    pv = P["pavement"]
    kr = P["kuro"]

    # Ground contact shadow (y=45..46)
    c.hline(5, 43, 45, pv[0])
    c.hline(7, 42, 46, kr[1])

    # Landscaped Ashlar Stone & Cedar Planter Monument Plinth (x=4..43, y=35..44)
    # 3/4 Cedar & stone coping ledge around top of planter (y=35..37)
    c.rect(4, 35, 43, 37, sn[5])
    c.hline(4, 43, 35, sn[6])
    c.hline(4, 43, 37, sn[2])
    # Cut stone masonry blocks on front plinth wall (y=38..44)
    c.rect(4, 38, 43, 44, sn[3])
    c.box(4, 38, 43, 44, sn[0])
    c.hline(5, 42, 38, sn[4])
    c.hline(5, 42, 41, sn[1])
    for sx in (11, 20, 29, 37):
        c.vline(sx, 38, 40, sn[1])
        c.vline(sx + 1, 38, 40, sn[4])
    for sx in (8, 16, 25, 34):
        c.vline(sx, 42, 44, sn[1])
        c.vline(sx + 1, 42, 44, sn[4])

    # Trimmed Japanese Expressway Azalea / Boxwood Shrub Clusters along planter top (y=33..39)
    shrub_blobs = [
        (6, 35, 11, 38), (11, 34, 17, 38), (30, 34, 36, 38), (36, 35, 41, 38),
    ]
    for x1, y1, x2, y2 in shrub_blobs:
        c.rect(x1, y1, x2, y2, fl[2])
        c.hline(x1 + 1, x2 - 1, y1, fl[5])
        c.hline(x1, x2 - 1, y1 + 1, fl[4])
        c.hline(x1 + 1, x2, y2, fl[1])
        c.px(x1 + 2, y1, fl[6])

    # Warm Brown Architectural Timber-Clad Monument Frame (x=6..41, y=4..35)
    # 1) Deep 3/4 Monument Top Cap (y=4..10 — 7px deep rectangular 3/4 top plane!)
    c.rect(6, 4, 41, 10, ch[4])
    c.box(6, 4, 41, 10, wd[0])
    c.hline(7, 40, 5, cd[5])
    c.hline(7, 40, 6, ch[5])
    c.hline(7, 40, 9, ch[3])
    # Architectural metal flashing seams on top deck
    for tx in (15, 24, 32):
        c.vline(tx, 5, 9, ch[3])
        c.vline(tx + 1, 5, 9, cd[5])
    # Twin overhead LED sign floodlight hoods projecting slightly at y=10..11
    for lx in (13, 31):
        c.rect(lx, 9, lx + 4, 11, st[3])
        c.hline(lx, lx + 4, 9, st[5])
        c.hline(lx + 1, lx + 3, 11, yl[5])  # warm downlight glow

    # Front lip & eave shadow under brown monument crown
    c.hline(6, 41, 10, cd[6])
    c.hline(6, 41, 11, wd[0])

    # 2) Warm Cedar/Brown Side Pillars & Monument Casing (x=6..41, y=12..35)
    c.rect(6, 12, 41, 35, ch[3])
    c.vline(6, 12, 35, wd[0])
    c.vline(7, 12, 34, ch[5])
    c.vline(8, 12, 34, ch[4])
    c.vline(39, 12, 34, ch[2])
    c.vline(40, 12, 34, ch[1])
    c.vline(41, 12, 35, wd[0])
    # Horizontal timber cladding joints on side pillars
    for ty in (17, 23, 29):
        c.hline(7, 8, ty, wd[1])
        c.hline(39, 40, ty, wd[1])

    # 3) Iconic NEXCO Expressway Green Signboard Face (x=9..38, y=12..34)
    c.rect(9, 12, 38, 34, gn[2])
    c.box(9, 12, 38, 34, md[0])
    # Crisp white highway reflector border around sign face (x=10..37, y=13..33)
    c.box(10, 13, 37, 33, wh[6])
    # Subtle top-left warm light sheen across green sign enamel
    c.rect(11, 14, 36, 20, gn[3])
    c.hline(11, 26, 14, gn[4])
    c.hline(11, 36, 21, wh[5])  # crisp white horizontal divider bar!

    # Upper Header Band (y=14..20): Bold White 'P' + 'A' & Right-Up Entrance Arrow '↱'
    # 'P' (x=13..16, y=15..19)
    c.vline(13, 15, 19, wh[6])
    c.hline(13, 15, 15, wh[6])
    c.hline(13, 15, 17, wh[6])
    c.px(16, 16, wh[6])
    # 'A' (x=18..22, y=15..19)
    c.hline(19, 21, 15, wh[6])
    c.vline(18, 16, 19, wh[6])
    c.vline(22, 16, 19, wh[6])
    c.hline(19, 21, 17, wh[6])
    # Crisp Expressway Entrance Arrow '↗' / '↱' on right (x=29..35, y=15..19)
    c.vline(30, 16, 19, wh[6])
    c.hline(30, 34, 16, wh[6])
    c.px(33, 15, wh[6])
    c.px(35, 16, wh[6])
    c.px(33, 17, wh[6])

    # Lower Pictogram Section (y=22..32): Two crisp white 11x9 ISO highway pictogram badges!
    # Left Pictogram Tile: Coffee Cup & Steam (x=12..22, y=23..31)
    c.rect(12, 23, 22, 31, wh[6])
    c.hline(12, 22, 31, cw[3])
    # Dark brown/green coffee cup icon inside white badge
    c.px(16, 24, ch[3])  # steam wisp 1
    c.px(18, 24, ch[3])  # steam wisp 2
    c.rect(14, 26, 19, 28, ch[2])  # coffee cup body
    c.hline(15, 18, 29, ch[2])     # tapered cup base
    c.px(20, 26, ch[2])            # cup handle
    c.px(20, 27, ch[2])
    c.hline(13, 20, 30, gn[2])     # saucer line

    # Right Pictogram Tile: Restroom Man / Woman ISO Symbol (x=25..35, y=23..31)
    c.rect(25, 23, 35, 31, wh[6])
    c.hline(25, 35, 31, cw[3])
    # Center divider line
    c.vline(30, 24, 30, cw[2])
    # Left blue figure pictogram (geometric highway icon, NOT a person in world)
    c.px(27, 24, bl[2])            # icon dot head
    c.hline(26, 28, 26, bl[3])     # icon shoulders
    c.vline(27, 26, 30, bl[2])     # icon torso/legs
    # Right red/coral skirt pictogram
    c.px(33, 24, rd[3])            # icon dot head
    c.px(33, 26, rd[3])
    c.hline(32, 34, 27, rd[3])     # icon triangle skirt
    c.hline(32, 34, 28, rd[4])
    c.px(33, 29, rd[2])
    c.px(33, 30, rd[2])

    c.save("jp-j16-highway-pa-sign")


# ---------------------------------------------------------------------------
# 5. jp-j16-drivethru-menu (3x3 = 48x48, Class A)
# Illuminated Japanese roadside fast-food drive-thru order menu board with
# speaker grille and small rain awning.
# ---------------------------------------------------------------------------
def gen_drivethru_menu() -> None:
    c = PixelCanvas(48, 48)
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    st = P["steel"]
    co = P["concrete"]
    pv = P["pavement"]
    gn = P["green"]
    gl = P["glass"]
    bl = P["blue"]

    # Ground contact shadow & concrete drive-thru lane curb island (x=5..43, y=38..46)
    c.hline(6, 43, 46, pv[0])
    c.hline(8, 42, 47, kr[1])
    c.rect(5, 38, 42, 45, co[3])
    c.hline(5, 42, 38, co[5])
    c.hline(5, 42, 44, co[2])
    c.hline(5, 42, 45, co[0])
    c.vline(5, 38, 45, co[1])
    c.vline(42, 38, 45, co[0])

    # Heavy Dark-Grey Central Pedestal Support Leg (x=21..31, y=33..41)
    c.rect(19, 40, 33, 42, st[2])
    c.hline(19, 33, 40, st[4])
    c.rect(21, 33, 31, 40, kr[2])
    c.vline(21, 33, 40, kr[0])
    c.vline(22, 33, 40, kr[4])
    c.vline(30, 33, 40, kr[1])
    c.vline(31, 33, 40, kr[0])

    # Protective Yellow Steel U-Bollard Bumper Guard on Front-Left of Curb (x=7..14, y=30..43)
    # Prevents cars pulling up to speaker from hitting the menu board!
    c.rect(7, 42, 9, 43, pv[0])
    c.rect(13, 42, 15, 43, pv[0])
    c.vline(7, 32, 42, yl[2])
    c.vline(8, 31, 42, yl[5])
    c.vline(13, 32, 42, yl[4])
    c.vline(14, 32, 42, yl[2])
    c.hline(8, 13, 31, yl[5])
    c.hline(8, 13, 32, yl[3])
    # Black/red reflective hazard band on bollard legs
    c.hline(7, 8, 36, kr[1])
    c.hline(13, 14, 36, kr[1])
    c.px(8, 35, rd[4])
    c.px(13, 35, rd[4])

    # Small Projecting Fast-Food Rain Awning Canopy (x=8..43, y=3..12 — 10px deep 3/4 roof!)
    # Classic Japanese burger-chain crimson-and-white ribbed metal rain hood
    c.rect(9, 3, 42, 10, rd[3])
    c.box(9, 3, 42, 10, rd[0])
    c.hline(10, 41, 4, rd[5])
    c.hline(10, 41, 5, rd[4])
    # Crisp white-and-crimson standing-seam ribs on 3/4 canopy top!
    for ax in range(12, 41, 4):
        c.vline(ax, 4, 9, wh[5])
        c.vline(ax + 1, 4, 9, cw[3])
    # Front awning scalloped/striped fascia trim (y=10..11) + warm LED under-canopy light strip (y=12)
    c.hline(8, 43, 10, wh[6])
    for ax in range(8, 44):
        c.px(ax, 11, rd[4] if ((ax // 2) % 2 == 0) else wh[5])
    c.px(8, 10, rd[1])
    c.px(43, 10, rd[1])
    c.hline(10, 41, 12, yl[5])  # warm LED downlight illuminating menu board

    # Thick 3/4 Menu Cabinet Housing (x=10..41, y=13..34)
    c.rect(10, 13, 41, 34, kr[1])
    c.box(10, 13, 41, 34, kr[0])
    c.vline(11, 13, 33, kr[3])
    c.hline(11, 40, 33, kr[2])

    # Left Column (x=12..24): Top Promo Combo Lightbox (y=14..24) + Lower Speaker Intercom (y=25..32)
    # 1) Backlit Burger & Drink Set Promo Screen (x=12..24, y=14..24)
    c.rect(12, 14, 24, 24, cr[6])
    c.hline(12, 24, 14, rd[4])
    c.hline(12, 24, 15, rd[3])
    c.px(13, 14, yl[5])
    c.px(15, 14, wh[6])
    # Tiny appetizing pixel burger (x=13..18, y=18..22)
    c.hline(14, 17, 18, og[4])  # top bun
    c.hline(13, 18, 19, og[5])
    c.hline(13, 18, 20, gn[4])  # crisp lettuce
    c.hline(13, 18, 21, rd[2])  # patty & cheese
    c.px(15, 21, yl[4])
    c.hline(14, 17, 22, og[4])  # bottom bun
    # Tiny red soda cup with straw beside burger (x=20..22, y=17..22)
    c.px(21, 16, wh[6])         # straw
    c.hline(20, 22, 17, wh[6])  # lid
    c.rect(20, 18, 22, 22, rd[4])
    c.hline(20, 22, 20, wh[5])
    # Yellow price pill
    c.hline(13, 19, 23, yl[4])

    # 2) Drive-Thru Order Speaker Grille & Confirmation LCD Module (x=12..24, y=25..32)
    c.rect(12, 25, 24, 32, st[4])
    c.hline(12, 24, 25, st[6])
    c.hline(12, 24, 32, st[2])
    # Order total blue/cyan mini-LCD on left + glowing green MIC LED
    c.rect(13, 26, 18, 28, gl[1])
    c.hline(14, 17, 27, gl[5])
    c.px(14, 30, gn[5])  # glowing green "READY / ORDER" light
    c.px(15, 30, gn[4])
    # Perforated speaker microphone grille on right (x=19..23, y=26..31)
    for gy in (26, 28, 30):
        for gx in (20, 22):
            c.px(gx, gy, kr[0])
            c.px(gx + 1, gy + 1, st[2])

    # Right Column (x=26..39, y=14..32): Backlit Itemized Fast-Food Menu Board
    c.rect(26, 14, 39, 32, wh[6])
    c.hline(26, 39, 14, og[4])
    c.hline(26, 39, 15, og[3])
    c.hline(28, 33, 14, wh[6])
    # 4 tidy illuminated menu item cards + price bars
    menu_rows = [
        (17, og[4], yl[4]),
        (21, rd[4], gn[4]),
        (25, og[3], bl[4]),
        (29, yl[4], rd[3]),
    ]
    for ry, thumb_c1, thumb_c2 in menu_rows:
        # Food thumbnail square (x=27..29, y=ry..ry+2)
        c.rect(27, ry, 29, ry + 1, thumb_c1)
        c.px(28, ry + 1, thumb_c2)
        # Item name text bars & right-aligned price tag
        c.hline(31, 35, ry, kr[2])
        c.hline(31, 34, ry + 1, st[4])
        c.hline(37, 38, ry, rd[4])
        if ry < 29:
            c.hline(27, 38, ry + 2, cr[4])

    c.save("jp-j16-drivethru-menu")


# ---------------------------------------------------------------------------
# 6. jp-j16-ev-charger-jp (2x3 = 32x48, Class A)
# Sleek white-and-cyan Japanese fast EV-charging pedestal with coiled thick
# black charging cable and green status light.
# ---------------------------------------------------------------------------
def gen_ev_charger_jp() -> None:
    c = PixelCanvas(32, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    tl = P["teal"]
    gl = P["glass"]
    bl = P["blue"]
    gn = P["green"]
    fl = P["foliage"]
    st = P["steel"]
    kr = P["kuro"]
    co = P["concrete"]
    pv = P["pavement"]
    yl = P["yellow"]
    rd = P["red"]

    # Ground shadow & concrete mounting plinth (x=3..28, y=39..46)
    c.hline(4, 28, 46, pv[0])
    c.hline(6, 27, 47, kr[1])
    c.rect(3, 39, 27, 45, co[3])
    c.hline(3, 27, 39, co[5])
    c.hline(3, 27, 44, co[2])
    c.hline(3, 27, 45, co[0])
    c.vline(3, 39, 45, co[1])
    c.vline(27, 39, 45, co[0])

    # Low yellow steel bumper guard rail along front of EV pedestal (x=4..22, y=41..44)
    c.hline(5, 21, 41, yl[5])
    c.hline(5, 21, 42, yl[3])
    c.vline(5, 41, 44, yl[4])
    c.vline(21, 41, 44, yl[3])
    c.px(5, 44, st[1])
    c.px(21, 44, st[1])

    # Sleek White-and-Cyan CHAdeMO Fast EV-Charger Pedestal (x=6..22, y=5..40)
    # 1) Deep 3/4 Rectangular Top Cap (y=5..11 — 7px deep!)
    c.rect(6, 5, 22, 11, cw[4])
    c.box(6, 5, 22, 11, cw[0])
    c.hline(7, 21, 6, wh[6])
    c.hline(7, 21, 7, cw[5])
    c.hline(7, 21, 10, cw[3])
    # Top inspection seam & subtle cyan rear trim
    c.hline(8, 20, 8, cw[3])

    # Glowing Emerald-Green LED Status Crown Bar (y=11..12)
    c.hline(6, 22, 11, gn[3])
    c.hline(7, 21, 11, fl[6])  # bright glowing green center
    c.hline(6, 22, 12, gn[2])
    c.px(6, 11, gn[1])
    c.px(22, 11, gn[1])

    # 2) Cyan CHAdeMO Header Fascia (y=13..17)
    c.rect(6, 13, 22, 17, tl[3])
    c.vline(6, 13, 40, cw[0])
    c.vline(22, 13, 40, cw[0])
    c.hline(7, 21, 13, tl[5])
    c.hline(7, 21, 17, tl[1])
    # Crisp white EV lightning bolt / plug emblem in cyan header
    c.px(14, 14, wh[6])
    c.hline(13, 15, 15, wh[6])
    c.px(14, 16, wh[6])
    c.px(9, 15, tl[5])
    c.px(19, 15, tl[5])

    # 3) Main Pearl-White Front Body with Cyan Side Fin Accents (y=18..40)
    c.rect(7, 18, 21, 40, cw[5])
    c.vline(7, 18, 39, tl[4])   # sleek left cyan accent strip
    c.vline(8, 18, 39, wh[6])   # bright left bevel highlight
    c.vline(20, 18, 39, cw[3])  # right body shade
    c.vline(21, 18, 39, tl[2])  # sleek right cyan accent strip
    c.hline(6, 22, 40, st[1])

    # Recessed Dark Touch-Screen LCD Display (x=10..18, y=19..24)
    c.rect(10, 19, 18, 24, gl[0])
    c.hline(10, 18, 24, cw[3])
    # Bright cyan EV battery charging bar graphic on LCD
    c.rect(11, 20, 16, 22, gl[3])
    c.rect(11, 20, 14, 22, tl[5])
    c.px(17, 21, wh[6])
    c.hline(11, 17, 23, gl[5])

    # IC Card Reader Pad & Red Emergency Stop Mushroom Button (y=26..28)
    c.rect(10, 26, 14, 28, bl[3])
    c.hline(11, 13, 27, gl[6])  # contactless wave icon
    # Yellow safety collar + red E-stop button on right
    c.rect(16, 26, 18, 28, yl[4])
    c.px(17, 27, rd[4])

    # Front CHAdeMO Connector Holster Dock & Docked Cyan/Dark Fast-Charge Gun (x=10..16, y=30..35)
    c.rect(10, 30, 16, 35, st[2])
    c.box(10, 30, 16, 35, kr[1])
    # Chunky CHAdeMO charging nozzle docked inside holster
    c.rect(11, 31, 15, 34, tl[4])
    c.hline(11, 15, 31, wh[6])
    c.rect(12, 32, 14, 34, kr[2])
    c.px(13, 33, tl[5])

    # Lower Cooling Louver Vents (y=36..39)
    for vy in (36, 38):
        c.hline(10, 18, vy, cw[2])

    # Coiled Thick Black High-Voltage Charging Cable on Right Side Hanger (x=22..29, y=19..40)
    # Stainless side cable saddle bracket (x=23..26, y=19..22)
    c.rect(23, 19, 25, 22, st[4])
    c.hline(23, 25, 19, st[6])
    c.px(26, 20, st[3])

    # 3 heavy loops of thick HV black rubber cable hanging on side & feeding front gun
    # Outer loop (x=23..29, y=21..39)
    for y in range(21, 38):
        c.px(28, y, kr[1])
        c.px(29, y, kr[0])
    c.px(27, 21, kr[3])
    c.px(26, 20, kr[2])
    # Specular rubber highlight along upper-left curve of coils
    for y in range(22, 35):
        c.px(24, y, kr[2])
        c.px(25, y, kr[0])
        if y % 3 == 0:
            c.px(24, y, kr[4])
        c.px(27, y, kr[3] if y < 29 else kr[1])
    # Bottom sweep of coiled loops + thick lead curving across to front CHAdeMO gun (y=35..40)
    c.hline(24, 28, 38, kr[1])
    c.hline(25, 28, 39, kr[0])
    # Lead cable looping from front gun (x=13, y=35) down and around to right coil
    c.line(13, 35, 16, 39, kr[1])
    c.line(14, 35, 17, 39, kr[0])
    c.hline(16, 24, 39, kr[0])
    c.hline(17, 24, 38, kr[2])

    c.save("jp-j16-ev-charger-jp")


# ---------------------------------------------------------------------------
# 7. jp-j16-fishing-boat-jp (5x3 = 80x48, Class A, bus-side)
# Classic white-and-blue Japanese coastal fiberglass fishing boat with
# wheelhouse cabin, green netting and mast flags. NO people.
# ---------------------------------------------------------------------------
def gen_fishing_boat_jp() -> None:
    c = PixelCanvas(80, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["tile"]
    gl = P["glass"]
    gn = P["green"]
    fl = P["foliage"]
    og = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    sw = P["straw"]
    st = P["steel"]
    kr = P["kuro"]

    # Calm dark-navy waterline contact shadow beneath hull (y=41..45, binary alpha 255!)
    c.hline(7, 68, 43, nv[0])
    c.hline(5, 71, 44, nv[1])
    c.hline(8, 66, 45, nv[0])
    # Subtle crisp white bow/stern waterline foam accents
    for fx in (10, 15, 28, 45, 61, 67, 70):
        c.px(fx, 43, tl[5])
    c.hline(68, 72, 42, wh[5])

    # 1) True 3/4 Interior Open Work Deck & Far Gunwale (drawn first so near gunwale & cabin overlap!)
    # Far-side (port) gunwale rail curving from stern x=5 up to high flared bow x=76
    def bow_top_y(x: int) -> int:
        if x <= 50:
            return 22
        # High flared Japanese gyosen bow sheer rising smoothly from y=22 up to y=16 at x=77!
        t = (x - 50) / 27.0
        return int(round(22 - 6.0 * (t ** 1.25)))

    def near_gunwale_y(x: int) -> int:
        if x <= 50:
            return 31
        t = (x - 50) / 27.0
        return int(round(31 - 13.0 * (t ** 1.35)))

    def keel_y(x: int) -> int:
        if x < 7:
            return 40 + (x - 5)
        if x <= 56:
            return 42
        # Raked fiberglass bow stem cutting down to water
        t = (x - 56) / 21.0
        if x <= 71:
            return int(round(42 - 4.0 * t))
        # Upper overhanging bow flare above waterline (x=72..77)
        t2 = (x - 71) / 6.0
        return int(round(38 - 19.0 * t2))

    # Fill 3/4 interior fiberglass work deck plane between far gunwale and near gunwale!
    for x in range(5, 76):
        yt = bow_top_y(x)
        yb = near_gunwale_y(x)
        if yb >= yt:
            # Far bulwark coaming wall visible inside boat (2px thick!)
            c.px(x, yt, nv[1])
            c.px(x, yt + 1, wh[5])
            if yt + 2 <= yb:
                c.px(x, yt + 2, bl[4])
            # Non-slip light grey-blue FRP deck floor (yt+3 .. yb)
            for y in range(yt + 3, yb + 1):
                c.px(x, y, cw[3] if (x + y) % 4 != 0 else cw[2])

    # Stern Transom Bulkhead on left (x=4..7, y=22..41) + Twin Exhaust / Rudder Guard
    c.rect(5, 23, 7, 41, cw[3])
    c.vline(4, 24, 39, nv[1])
    c.vline(5, 23, 40, wh[5])
    # Stern stainless work roller frame (x=3..6, y=20..24)
    c.rect(3, 21, 5, 23, st[4])
    c.hline(3, 6, 20, st[5])

    # Foredeck Details (x=53..74): Raised bow anchor hatch (3/4 box), coiled rope & bow pulpit rail!
    c.rect(56, 21, 63, 25, wh[5])
    c.box(56, 21, 63, 25, cw[1])
    c.hline(57, 62, 22, wh[6])
    # Coiled tan anchor hawser rope on foredeck (x=64..68, y=20..23)
    c.rect(64, 20, 68, 23, sw[3])
    c.hline(65, 67, 20, sw[5])
    c.px(66, 21, sw[1])
    # Stainless steel bow pulpit safety rail & anchor roller at nose tip (x=66..78, y=12..18)
    c.line(66, 15, 76, 13, st[5])
    c.vline(67, 15, 19, st[3])
    c.vline(72, 14, 17, st[4])
    c.vline(76, 13, 16, st[4])
    c.rect(76, 16, 78, 18, st[3])  # bow anchor roller

    # Aft Work Deck Cargo (x=8..31, y=23..31): Green Coastal Fishing Nets, Orange Buoys & Fish Crates!
    # Stacked blue plastic fish crates against cabin rear (x=25..30, y=23..29)
    c.rect(25, 23, 30, 29, bl[3])
    c.hline(25, 30, 23, bl[5])
    c.hline(25, 30, 26, bl[1])
    c.vline(25, 23, 29, bl[4])
    # Mound of emerald-green nylon gill-netting piled across aft deck (x=8..25, y=23..31)
    net_rows = [
        (23, 11, 23),
        (24, 9, 24),
        (25, 8, 25),
        (26, 8, 25),
        (27, 8, 25),
        (28, 9, 25),
        (29, 9, 24),
        (30, 10, 23),
    ]
    for ny, nx1, nx2 in net_rows:
        for nx in range(nx1, nx2 + 1):
            # Woven mesh texture using green & foliage ramps
            if ny <= 24:
                ncol = gn[4] if (nx + ny) % 2 == 0 else fl[4]
            elif ny <= 27:
                ncol = gn[3] if (nx * 3 + ny) % 3 != 0 else gn[4]
            else:
                ncol = gn[2] if (nx + ny) % 2 == 0 else fl[2]
            c.px(nx, ny, ncol)
    # Bright orange spherical fishing floats/buoys nestled in the green net!
    for bx, by in ((11, 25), (16, 24), (21, 27), (14, 28)):
        c.rect(bx, by, bx + 1, by + 1, og[4])
        c.px(bx, by, yl[5])
        c.px(bx + 1, by + 1, rd[3])

    # 2) Central Fiberglass Wheelhouse Cabin (x=31..53, y=10..31 — NO people!)
    # Deep 3/4 rectangular flat cabin roof (x=31..50, y=10..16 — 7px deep!)
    c.rect(31, 10, 50, 16, wh[5])
    c.box(31, 10, 50, 16, cw[1])
    c.hline(32, 49, 11, wh[6])
    c.hline(32, 49, 12, wh[6])
    c.hline(32, 49, 15, cw[4])
    # Overhanging cabin brow visor extending over front windshields (x=50..52, y=14..16)
    c.rect(50, 14, 52, 16, wh[6])
    c.hline(31, 52, 16, cw[2])

    # White Marine Furuno-style Radar Dome, Brass Horn & Navigation Lights on Cabin Roof!
    c.rect(39, 7, 45, 10, wh[6])
    c.hline(40, 44, 6, wh[5])
    c.hline(39, 45, 10, cw[2])
    c.hline(40, 44, 8, bl[4])  # classic blue marine radar stripe!
    # Navigation light masthead & horn on front of cabin roof
    c.rect(47, 8, 49, 9, st[4])  # marine air horn
    c.px(49, 12, gn[4])          # starboard green nav lamp
    c.px(33, 11, og[4])          # amber work beacon

    # Cabin Lower Structure & Sliding Marine Windows (x=32..53, y=17..30)
    c.rect(32, 17, 51, 30, wh[5])
    c.vline(32, 17, 30, cw[1])
    c.vline(33, 17, 29, wh[6])
    # Sloped forward wheelhouse nose & panoramic front marine windshield (x=48..53, y=17..29)
    c.line(50, 17, 53, 23, cw[4])
    c.line(51, 17, 54, 23, nv[1])
    c.rect(50, 23, 53, 29, cw[4])
    c.vline(54, 23, 29, nv[1])
    # Front slanted marine glass windshields (x=48..52, y=18..22)
    for wy in range(18, 23):
        wx_end = 50 + (wy - 18) // 2
        c.hline(48, wx_end, wy, gl[2])
        c.px(49, wy, gl[5] if wy <= 20 else gl[4])
    # Side sliding cabin windows (2 dark marine glass panes with crisp diagonal reflections!)
    c.rect(35, 18, 40, 22, gl[1])
    c.line(36, 21, 39, 18, gl[5])
    c.px(37, 21, gl[4])
    c.rect(42, 18, 46, 22, gl[1])
    c.line(43, 21, 46, 18, gl[6])
    # Blue cabin waist stripe & sliding door seam (y=24..26)
    c.hline(33, 53, 25, bl[3])
    c.hline(33, 53, 26, bl[4])
    c.box(35, 23, 39, 29, cw[2])
    c.px(38, 26, st[1])  # door latch

    # 3) Aft A-Frame Aluminum Mast & Fluttering Maritime Flags (x=20..32, y=1..22)
    # Main mast pole & stay strut rising behind wheelhouse
    c.vline(28, 2, 22, cw[5])
    c.vline(29, 2, 22, st[2])
    c.line(25, 22, 28, 10, st[3])  # aft A-frame leg
    c.hline(26, 31, 9, st[4])      # yardarm crossbar
    c.px(31, 10, yl[5])            # deck floodlight
    # Rigging stay cables to bow and stern
    c.line(27, 4, 14, 20, st[3])
    c.line(30, 5, 39, 10, st[4])
    # Two fluttering maritime / Tairyo pennant flags waving left in sea breeze!
    # Top flag: vibrant crimson & white sun-ray Tairyo pennant (x=19..27, y=2..5)
    c.rect(21, 2, 27, 5, rd[4])
    c.hline(19, 23, 3, rd[3])
    c.hline(20, 22, 4, yl[4])
    c.px(25, 3, wh[6])
    c.px(26, 4, wh[6])
    c.px(24, 2, yl[5])
    # Lower flag: maritime blue-and-orange safety pennant (x=21..27, y=7..9)
    c.hline(22, 27, 7, bl[4])
    c.hline(21, 27, 8, wh[6])
    c.hline(23, 26, 9, og[4])

    # 4) Near-Side (Starboard) White-and-Blue Fiberglass Hull Exterior (x=5..77, y=16..42)
    for x in range(5, 78):
        yg = near_gunwale_y(x)
        yk = keel_y(x)
        if yk < yg:
            continue
        # Black rubber rubbing-strake fender along gunwale top edge
        c.px(x, yg, kr[1])
        if yg + 1 <= yk:
            c.px(x, yg + 1, wh[6])
        for y in range(yg + 2, yk + 1):
            rel = y - yg
            # Classic Japanese coastal boat livery: bright white upper topsides + bold ocean-blue band + dark red waterline boot-top
            if y >= 41:
                col = rd[2] if x < 64 else nv[1]
            elif rel in (4, 5, 6):
                col = bl[4] if (rel == 4 or x > 56) else bl[3]
            elif rel == 7:
                col = bl[2]
            else:
                col = wh[5] if x >= 45 or rel <= 3 else cw[4]
            c.px(x, y, col)
        # Crisp dark hull bottom/stem outline (navy[0] — zero pure black!)
        c.px(x, yk, nv[0])

    # Registration number plate painted on bow side (x=60..66, y=24..26)
    c.hline(60, 65, 24, nv[2])
    c.px(62, 24, wh[6])
    c.px(64, 24, wh[6])

    # 3 Hanging Black Rubber Tire Fenders chained along near hull side (x=17, 36, 52)
    for tx, ty in ((17, 33), (36, 33), (52, 32)):
        c.px(tx + 1, ty - 1, st[3])  # rope lanyard
        c.rect(tx, ty, tx + 3, ty + 3, kr[1])
        c.px(tx, ty, kr[3])
        c.px(tx + 1, ty + 1, bl[3])  # hollow tire center showing blue hull!
        c.px(tx + 2, ty + 2, kr[0])

    c.save("jp-j16-fishing-boat-jp")


# ---------------------------------------------------------------------------
# 8. jp-j16-ferry-ramp-gate (4x3 = 64x48, Class A)
# Maritime blue-and-white Japanese island-ferry boarding dock ramp arch with
# lifebuoy ring and amber warning beacon. NO people.
# ---------------------------------------------------------------------------
def gen_ferry_ramp_gate() -> None:
    c = PixelCanvas(64, 48)
    bl = P["blue"]
    nv = P["navy"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    co = P["concrete"]
    pv = P["pavement"]
    kr = P["kuro"]
    og = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    gn = P["green"]
    fl = P["foliage"]
    gl = P["glass"]

    # Ground quay shadow & maritime concrete dock apron (x=4..59, y=33..46)
    c.hline(5, 58, 46, pv[0])
    c.hline(7, 57, 47, kr[1])
    c.rect(4, 34, 59, 45, co[3])
    c.hline(4, 59, 34, co[4])
    c.hline(4, 59, 45, co[0])
    c.vline(4, 34, 45, co[1])
    c.vline(59, 34, 45, co[0])

    # Hinged Ribbed-Steel Island-Ferry Boarding Ramp in Center Lane (x=16..47, y=32..45)
    c.rect(16, 32, 47, 45, st[3])
    c.vline(16, 32, 45, st[1])
    c.vline(47, 32, 45, st[1])
    # Yellow-and-dark diagonal hazard curb rails along both edges of steel boarding ramp
    for ry in range(32, 46):
        hc = yl[4] if (ry % 2 == 0) else kr[1]
        c.px(17, ry, hc)
        c.px(18, ry, hc)
        c.px(45, ry, hc)
        c.px(46, ry, hc)
    # Anti-slip horizontal steel tread ribs & central lane divider arrow on ramp
    for ry in range(33, 45, 2):
        c.hline(19, 44, ry, st[4])
        c.hline(19, 44, ry + 1, st[2])
    # Crisp white painted boarding centerline dashes on ramp
    for ry in (34, 35, 39, 40, 43):
        c.hline(31, 32, ry, wh[5])
    # Heavy steel hinge knuckles along top threshold of ramp (y=32)
    for hx in (21, 28, 35, 42):
        c.rect(hx, 32, hx + 1, 33, st[1])

    # Cast-Iron Quay Mooring Bollards (係船柱) on Outer Left & Right Dock Apron (x=6..9, x=54..57)
    for mx in (6, 54):
        c.rect(mx, 42, mx + 3, 44, co[1])
        c.rect(mx + 1, 38, mx + 2, 42, kr[2])
        c.hline(mx, mx + 3, 38, kr[4])  # T-head mooring horn!
        c.hline(mx, mx + 3, 39, kr[1])

    # Maritime Blue-and-White Gantry Arch Structure (x=7..56, y=5..41)
    # 1) Amber Rotating Warning Beacon & PA Horn on Arch Roof (y=1..5)
    # Left marine PA horn speaker (x=11..14, y=2..5)
    c.rect(11, 2, 13, 4, cw[4])
    c.vline(10, 2, 4, st[2])
    c.px(12, 5, st[2])
    # Right glowing amber rotating warning beacon (x=49..53, y=1..5)
    c.hline(49, 53, 5, st[2])
    c.rect(50, 2, 52, 4, og[4])
    c.hline(50, 52, 1, og[3])
    c.px(51, 2, yl[5])  # bright rotating filament core
    c.px(50, 3, yl[4])

    # 2) Deep 3/4 Rectangular Gantry Roof Deck (x=7..56, y=5..12 — 8px deep!)
    c.rect(7, 5, 56, 12, cw[5])
    c.box(7, 5, 56, 12, nv[1])
    c.hline(8, 55, 6, wh[6])
    # Twin ocean-blue structural deck panels inset on top plane
    c.rect(10, 7, 30, 10, bl[4])
    c.hline(10, 30, 7, bl[5])
    c.rect(33, 7, 53, 10, bl[4])
    c.hline(33, 53, 7, bl[5])
    c.hline(8, 55, 11, cw[4])
    # Front roof overhang lip & crisp 1px eave shadow
    c.hline(6, 57, 12, wh[6])
    c.px(6, 12, nv[1])
    c.px(57, 12, nv[1])
    c.hline(7, 56, 13, nv[0])

    # 3) Maritime Blue-and-White Boarding Fascia Signboard (x=7..56, y=14..21)
    c.rect(7, 14, 56, 21, bl[3])
    c.vline(7, 14, 41, nv[0])
    c.vline(56, 14, 41, nv[0])
    c.vline(8, 14, 40, wh[5])
    c.vline(55, 14, 40, bl[1])
    c.hline(7, 56, 21, nv[0])
    # Crisp white inner maritime signboard frame (x=10..53, y=15..20)
    c.box(10, 15, 53, 20, wh[6])
    c.rect(11, 16, 42, 19, bl[2])
    # Crisp white pixel Ferry Ship icon + ocean wave motif on signboard (x=13..24, y=16..19)
    c.hline(15, 20, 16, wh[6])   # ferry upper deck
    c.px(17, 15, og[4])          # tiny ferry funnel
    c.hline(13, 22, 17, wh[6])   # ferry hull
    c.hline(14, 21, 18, gl[5])   # blue-white wave line under ferry
    # Bold white Japanese boarding label bars ('フェリー乗場') (x=25..40, y=16..18)
    for tx in (25, 28, 32, 36, 39):
        c.hline(tx, tx + 1, 17, wh[6])
        c.px(tx, 18, cw[4])
    # Glowing Green Boarding Lane Arrow Box on right of fascia (x=44..52, y=16..19)
    c.rect(44, 16, 52, 19, kr[0])
    c.vline(48, 16, 19, fl[6])
    c.px(47, 18, gn[5])
    c.px(49, 18, gn[5])

    # 4) Twin Two-Tone White & Maritime-Blue Gantry Pillars (x=7..15 & x=48..56, y=22..41)
    # Left Pillar
    c.rect(8, 22, 14, 31, wh[5])
    c.rect(8, 32, 14, 40, bl[3])
    c.hline(8, 14, 31, og[4])    # crisp maritime orange accent stripe!
    c.vline(8, 22, 30, wh[6])
    c.vline(8, 32, 40, bl[4])
    c.vline(14, 22, 40, cw[2])
    c.vline(15, 22, 41, nv[0])
    c.rect(6, 40, 15, 41, st[2])  # bolted base plate

    # Right Pillar
    c.rect(49, 22, 55, 31, wh[5])
    c.rect(49, 32, 55, 40, bl[3])
    c.hline(49, 55, 31, og[4])
    c.vline(48, 22, 41, nv[0])
    c.vline(49, 22, 30, wh[6])
    c.vline(49, 32, 40, bl[4])
    c.vline(55, 22, 40, bl[1])
    c.rect(48, 40, 57, 41, st[2])

    # Iconic Orange-and-White Ring Lifebuoy (救命浮環) mounted on Left Pillar! (cx=11, cy=27, r=4)
    lifebuoy_ring = [
        (10, 23, wh[6]), (11, 23, wh[6]), (12, 23, wh[5]),
        (9, 24, og[5]), (10, 24, og[4]), (12, 24, og[4]), (13, 24, og[4]),
        (8, 25, og[5]), (9, 25, og[4]), (13, 25, og[3]), (14, 25, og[3]),
        (8, 26, wh[6]), (9, 26, wh[5]), (13, 26, wh[5]), (14, 26, wh[4]),
        (8, 27, wh[6]), (9, 27, wh[5]), (13, 27, wh[5]), (14, 27, wh[4]),
        (8, 28, og[4]), (9, 28, og[4]), (13, 28, og[3]), (14, 28, og[2]),
        (9, 29, og[4]), (10, 29, og[3]), (12, 29, og[3]), (13, 29, og[2]),
        (10, 30, wh[5]), (11, 30, wh[5]), (12, 30, wh[4]),
    ]
    # Dark bracket shadow behind lifebuoy
    c.ellipse_fill(11.0, 27.0, 4.2, 4.2, nv[1])
    # Hollow center showing white pillar behind ring
    c.rect(10, 25, 12, 28, wh[4])
    for lx, ly, lcol in lifebuoy_ring:
        c.px(lx, ly, lcol)

    # Raised Red-and-White Striped Boarding Safety Boom Arm on Right Pillar (open for boarding!)
    c.rect(45, 32, 48, 36, yl[4])
    c.box(45, 32, 48, 36, kr[1])
    # Diagonal raised barrier arm pointing up-left (x=40..46, y=23..32) keeping center clear
    for i in range(10):
        bx = 46 - (i * 2) // 3
        by = 32 - i
        bcol = rd[4] if (i // 2) % 2 == 0 else wh[6]
        c.px(bx, by, bcol)
        c.px(bx - 1, by, bcol)

    c.save("jp-j16-ferry-ramp-gate")


# ---------------------------------------------------------------------------
# 9. jp-j16-bike-cage-rack (4x2 = 64x32, Class B)
# Row of tidy white-painted Japanese sidewalk bicycle parking slots with
# metal front-wheel clamps and blue P sign.
# ---------------------------------------------------------------------------
def gen_bike_cage_rack() -> None:
    c = PixelCanvas(64, 32)
    pv = P["pavement"]
    co = P["concrete"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    bl = P["blue"]
    nv = P["navy"]
    og = P["orange"]
    yl = P["yellow"]
    gn = P["green"]
    rd = P["red"]
    kr = P["kuro"]
    gl = P["glass"]

    # Ground contact shadow & tidy sidewalk bicycle-parking bay strip (x=3..61, y=13..30)
    c.hline(4, 61, 30, pv[0])
    c.rect(3, 14, 60, 29, pv[2])
    c.hline(3, 60, 14, pv[3])
    c.hline(3, 60, 29, pv[0])
    c.vline(3, 14, 29, pv[1])
    c.vline(60, 14, 29, pv[0])

    # Crisp White-Painted Japanese Sidewalk Bicycle Parking Stall Lines (x=14..59, y=15..28)
    c.hline(14, 59, 15, wh[5])   # rear stall header line
    c.hline(14, 59, 28, wh[4])   # front stall boundary line (dashed entry ticks)
    for gx in (19, 20, 28, 29, 37, 38, 46, 47, 55, 56):
        c.px(gx, 28, pv[2])      # entry openings in front white line for each wheel slot!
    # 6 crisp vertical white stall divider lines forming 5 numbered bicycle slots!
    stall_x = [15, 24, 33, 42, 51, 59]
    for sx in stall_x:
        c.vline(sx, 15, 28, wh[5])
    # Tiny white/yellow stall number marks on asphalt inside each bay
    for idx, sx in enumerate(stall_x[:-1]):
        c.px(sx + 2, 26, yl[4])
        if idx % 2 == 1:
            c.px(sx + 3, 26, yl[4])

    # Continuous Galvanized Steel Anchor Rail Bolted across Rear of Stalls (x=14..59, y=12..15)
    c.rect(14, 12, 59, 15, st[3])
    c.hline(14, 59, 12, cw[5])
    c.hline(14, 59, 15, st[1])
    for bx in range(16, 59, 9):
        c.px(bx, 13, st[1])

    # 5 Staggered High/Low Japanese Electromagnetic Front-Wheel Clamp Units (駐輪ラック)
    # Alternating High (odd) & Low (even) handlebars clearance — iconic Japanese駐輪場 engineering!
    slot_centers = [19, 28, 37, 46, 55]
    for i, cx in enumerate(slot_centers):
        is_high = (i % 2 == 0)
        top_y = 6 if is_high else 9

        # Cast shadow on pavement to bottom-right of wheel chute
        c.vline(cx + 3, 16, 27, pv[1])

        # Upper U-shaped galvanized wheel cradle hoop rising in 3/4 view (y=top_y..15)
        c.vline(cx - 2, top_y + 1, 15, st[2])
        c.vline(cx - 1, top_y, 15, cw[5])
        c.vline(cx + 2, top_y, 15, st[4])
        c.vline(cx + 3, top_y + 1, 15, st[1])
        c.hline(cx - 1, cx + 2, top_y, cw[5])
        c.hline(cx - 1, cx + 2, top_y + 1, st[2])

        # Twin parallel 3/4 tubular steel front-wheel guide rails extending forward (y=15..26)
        c.vline(cx - 1, 15, 26, cw[4])
        c.vline(cx, 15, 26, st[1])      # dark wheel channel slot
        c.vline(cx + 1, 15, 26, st[1])
        c.vline(cx + 2, 15, 26, st[4])
        c.hline(cx - 1, cx + 2, 26, st[5])
        c.hline(cx - 1, cx + 2, 27, st[1])

        # Orange/Yellow Electromagnetic Front-Wheel Lock Housing & Vacant Green LED! (y=16..20)
        lock_y = 16 if is_high else 17
        c.rect(cx - 2, lock_y, cx + 3, lock_y + 3, og[4])
        c.hline(cx - 2, cx + 3, lock_y, yl[5])
        c.hline(cx - 2, cx + 3, lock_y + 3, og[1])
        c.px(cx - 1, lock_y + 1, gn[5])  # glowing green "VACANT" indicator LED
        c.px(cx + 2, lock_y + 1, kr[1])  # lock lever pivot

    # Left-End Blue 'P' Sidewalk Bicycle Sign & Coin/IC Payment Kiosk Post (x=4..12, y=2..28)
    # 1) Blue 'P + Bike' Sign Plate at Top (x=4..12, y=2..10)
    c.rect(4, 2, 12, 10, bl[3])
    c.box(4, 2, 12, 10, nv[1])
    c.hline(5, 11, 2, cw[5])   # 2px 3/4 slim top bezel
    c.hline(5, 11, 3, bl[4])
    # Crisp white 'P' on left (x=5..7, y=4..8) + tiny white 2-wheel bike icon on right (x=9..11)
    c.vline(5, 4, 8, wh[6])
    c.hline(5, 7, 4, wh[6])
    c.hline(5, 7, 6, wh[6])
    c.px(7, 5, wh[6])
    c.px(9, 8, wh[6])          # rear wheel dot
    c.px(11, 8, wh[6])         # front wheel dot
    c.hline(9, 11, 7, gl[6])   # frame bar
    c.px(10, 6, wh[6])         # handlebar dot

    # Steel support neck (y=11..12)
    c.rect(7, 11, 9, 12, st[3])

    # 2) Compact Payment & Unlocking Terminal Box (精算機) (x=4..12, y=13..28)
    # 4px 3/4 top cap (y=13..16)
    c.rect(4, 13, 12, 16, cw[5])
    c.box(4, 13, 12, 16, st[1])
    c.hline(5, 11, 14, wh[6])
    # Front body (y=17..28)
    c.rect(4, 17, 12, 28, cw[4])
    c.box(4, 17, 12, 28, st[1])
    c.vline(5, 17, 27, wh[5])
    # Orange header stripe, LCD screen, numbered keypad & IC tap pad
    c.hline(5, 11, 17, og[4])
    c.rect(6, 19, 10, 21, gl[1])
    c.hline(7, 9, 20, gl[5])
    c.px(6, 23, bl[4])         # IC card reader
    c.px(7, 23, bl[4])
    c.px(9, 23, gn[4])         # unlock button
    c.px(10, 23, rd[4])        # cancel button
    c.hline(6, 10, 25, st[2])  # receipt/coin slot

    c.save("jp-j16-bike-cage-rack")


# ---------------------------------------------------------------------------
# 10. jp-j16-asphalt-tire-sk (4x2 = 64x32, Class C)
# Walkable ground decal of dramatic curved dark tire skid marks and faded
# yellow centerline on Japanese mountain touge asphalt.
# ---------------------------------------------------------------------------
def gen_asphalt_tire_sk() -> None:
    c = PixelCanvas(64, 32)
    tm = P["tarmac"]
    ap = P["asphalt"]
    kr = P["kuro"]
    yl = P["yellow"]
    sw = P["straw"]
    og = P["orange"]
    st = P["steel"]

    # 1) Low-Contrast Organic Feathered Mountain-Pass Asphalt Patch (x=2..61, y=2..29)
    # Uses calm tarmac[1..4] & asphalt[2..4] clusters (zero harsh box outline, walkable ground decal!)
    for y in range(2, 30):
        # Softly tapered organic road-patch silhouette
        if y in (2, 29):
            x1, x2 = 12, 53
        elif y in (3, 28):
            x1, x2 = 7, 57
        elif y in (4, 27):
            x1, x2 = 4, 59
        elif y in (5, 26):
            x1, x2 = 3, 60
        else:
            x1, x2 = 2, 61

        for x in range(x1, x2 + 1):
            # Smooth 3~5px weathered mountain asphalt aggregate clusters (no 1px noise!)
            bx = x // 4
            by = y // 3
            h = (bx * 7 + by * 13 + (x // 2)) % 7
            if x <= x1 + 1 or x >= x2 - 1 or y in (2, 29):
                col = tm[2] if h < 4 else tm[3]
            elif h in (0, 1):
                col = tm[2]
            elif h in (2, 3, 4):
                col = tm[3]
            elif h == 5:
                col = tm[4]
            else:
                col = tm[1]
            c.px(x, y, col)

    # Subtle weathered touge road crack meandering gently across left asphalt
    crack_pts = [(9, 8), (10, 9), (12, 9), (13, 10), (15, 11), (16, 11), (18, 12)]
    for cx, cy in crack_pts:
        c.px(cx, cy, ap[1])

    # 2) Faded Amber-Yellow Japanese Touge No-Passing Centerline (追越禁止黄色センターライン)
    # Runs across y=15..17 with realistic weathered paint wear & chipped aggregate spots
    for x in range(4, 60):
        # Gentle mountain-curve crown in the centerline
        cy = 16 if 16 <= x <= 48 else 17
        for dy in (-1, 0, 1):
            py = cy + dy
            # Faded/chipped gaps along edges and worn spots
            wear = (x * 5 + dy * 11) % 9
            if wear == 0:
                continue
            if dy == 0:
                pcol = yl[3] if wear < 6 else sw[3]
            else:
                pcol = sw[2] if wear < 5 else yl[2]
            c.px(x, py, pcol)

    # Embedded Highway Amber Cat's-Eye Reflector Stud (チャッターバー / キャッツアイ) at x=13..15, y=15..17
    c.rect(13, 15, 15, 17, st[3])
    c.px(13, 15, st[4])
    c.px(14, 16, og[4])
    c.px(15, 16, yl[5])

    # 3) Faint Older Ghost Drift Arc sweeping shallowly across background (tarmac[0] / asphalt[1])
    for t in range(52):
        u = t / 51.0
        gx = int(round(6 + 48 * u))
        gy = int(round(25 - 16 * (u ** 0.82)))
        if c.get(gx, gy)[3] == 255:
            c.px(gx, gy, tm[0])
            if c.get(gx, gy + 1)[3] == 255:
                c.px(gx, gy + 1, ap[2])

    # 4) Dramatic Twin Parallel Curved Dark Tire Skid / Drift Marks!
    # Sweeping S/C-curve touge drift arc across the faded yellow centerline (left + right tire pair!)
    # Left tire arc & Right tire arc offset by ~13px horizontal / ~4px vertical 3/4 track gauge
    for track_idx, (x_start, y_start, x_end, y_end, bend) in enumerate([
        (7.0, 27.5, 47.0, 4.5, -4.8),   # Upper-left outer front/rear drift tire arc
        (19.0, 28.5, 58.0, 7.5, -4.5),  # Lower-right parallel partner drift tire arc
    ]):
        steps = 90
        for s in range(steps + 1):
            u = s / steps
            # Quadratic Bezier curve for authentic sweeping cornering drift trajectory
            mid_x = 0.5 * (x_start + x_end) + bend * 1.3
            mid_y = 0.5 * (y_start + y_end) + bend
            fx = ((1 - u) ** 2) * x_start + 2 * (1 - u) * u * mid_x + (u ** 2) * x_end
            fy = ((1 - u) ** 2) * y_start + 2 * (1 - u) * u * mid_y + (u ** 2) * y_end
            ix, iy = int(round(fx)), int(round(fy))

            # Fade slightly at entry/exit tips, intense scorched rubber in middle apex!
            at_ends = (u < 0.08 or u > 0.92)
            # Twin tire-shoulder tread ribs (3px wide tire footprint with center tread groove!)
            if c.get(ix, iy)[3] == 255:
                if at_ends:
                    c.px(ix, iy, ap[1])
                else:
                    # Intense dark burnt rubber shoulder 1 (zero pure black: kuro[0] / asphalt[0]!)
                    c.px(ix, iy, kr[0] if (s % 5 != 0) else ap[0])
            if c.get(ix + 1, iy)[3] == 255 and not at_ends:
                # Subtle center tire sipes / rubber scrub gradient
                c.px(ix + 1, iy, ap[1] if (s % 3 == 0) else ap[0])
            if c.get(ix + 2, iy + 1)[3] == 255:
                # Tire outer shoulder 2 (heavy cornering load!)
                if at_ends:
                    c.px(ix + 2, iy + 1, tm[0])
                else:
                    c.px(ix + 2, iy + 1, kr[0] if (s % 4 != 0) else ap[0])
            # Soft rubber dust feathering on outside of drift arc
            if not at_ends and (s % 2 == 0) and c.get(ix - 1, iy)[3] == 255:
                if c.get(ix - 1, iy) not in (kr[0], ap[0]):
                    c.px(ix - 1, iy, tm[0])

    c.save("jp-j16-asphalt-tire-sk")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j16-mech-park-gate", 4, 3, "A"),
    ("jp-j16-carport-roof-jp", 4, 3, "A"),
    ("jp-j16-coin-wash-bay", 3, 3, "A"),
    ("jp-j16-highway-pa-sign", 3, 3, "A"),
    ("jp-j16-drivethru-menu", 3, 3, "A"),
    ("jp-j16-ev-charger-jp", 2, 3, "A"),
    ("jp-j16-fishing-boat-jp", 5, 3, "A"),
    ("jp-j16-ferry-ramp-gate", 4, 3, "A"),
    ("jp-j16-bike-cage-rack", 4, 2, "B"),
    ("jp-j16-asphalt-tire-sk", 4, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 340
    cell_h = 280
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J16 Japanese Vehicles - Batch j16_b09 Parking Tower, Car Wash, Drive-Thru, EV, Gyosen & Ferry (4x QA + 1x | fable-city.json)",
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
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 14 + (196 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j16-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_mech_park_gate()
    gen_carport_roof_jp()
    gen_coin_wash_bay()
    gen_highway_pa_sign()
    gen_drivethru_menu()
    gen_ev_charger_jp()
    gen_fishing_boat_jp()
    gen_ferry_ramp_gate()
    gen_bike_cage_rack()
    gen_asphalt_tire_sk()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
