#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-Pass generator for c04_farm_gothic (6 sprites).

Targets:
  1. fm-ogv2-veh-farm-tractor.png     (64x32, 4x2)
  2. fm-ogv2-veh-harvest-pickup.png   (80x32, 5x2)
  3. fm-ogv2-prop-milk-churn-cart.png (48x32, 3x2)
  4. gm-ogv2-hearse.png               (64x48, 4x3)
  5. gm-ogv2-stove.png                (32x32, 2x2)
  6. gm-ogv2-lantern-pillar.png       (16x32, 1x2)

Strictly adheres to harness/object-gen-v2/palettes/fable-city.json (pv == 0),
binary alpha 0 or 255 (av == 0), and material-tinted outlines (#000000 == 0px).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def _load_ramps() -> tuple[dict[str, list[tuple[int, int, int]]], set[tuple[int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int]] = []
        for hx in hexes:
            rgb = (int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            cols.append(rgb)
            allowed.add(rgb)
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = _load_ramps()
Color = tuple[int, int, int]


class Canvas:
    """Strict palette-locked, binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[tuple[int, int, int, int]] = [(0, 0, 0, 0)] * (w * h)

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c not in ALLOWED_RGB or c == (0, 0, 0):
                raise ValueError(f"Illegal color {c}")
            self.buf[y * self.w + x] = (c[0], c[1], c[2], 255)

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y * self.w + x] = (0, 0, 0, 0)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y * self.w + x]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.p(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def rrect(self, x0: int, y0: int, x1: int, y1: int, c: Color, cut: int = 1) -> None:
        for y in range(y0, y1 + 1):
            dy = min(y - y0, y1 - y)
            inset = max(0, cut - dy)
            self.hline(x0 + inset, x1 - inset, y, c)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        ix0 = int(math.floor(cx - rx - 1))
        ix1 = int(math.ceil(cx + rx + 1))
        iy0 = int(math.floor(cy - ry - 1))
        iy1 = int(math.ceil(cy + ry + 1))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.p(x, y, c)

    def shadow_band(self, x0: int, x1: int, y_top: int, y_bot: int) -> None:
        """Opaque 2-tone ground shadow shifted down-right."""
        c_deep = R["ink"][0]
        c_edge = R["asphalt"][0]
        for y in range(y_top, y_bot + 1):
            dy = min(y - y_top, y_bot - y)
            inset = 2 if dy == 0 else (1 if dy == 1 and (y_bot - y_top) >= 3 else 0)
            self.hline(x0 + inset, x1 - inset, y, c_edge)
            if x0 + inset + 2 <= x1 - inset - 1:
                self.hline(x0 + inset + 2, x1 - inset - 1, y, c_deep)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        out = OUT_DIR / name
        im.save(out)
        return out


# ============================================================================
# 1. fm-ogv2-veh-farm-tractor.png (64x32, 4x2)
# ============================================================================
def build_farm_tractor() -> Path:
    cv = Canvas(64, 32)
    red = R["red"]
    crm = R["cream"]
    gls = R["glass"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]
    wd = R["wood"]
    ylw = R["yellow"]
    org = R["orange"]

    # 1) Ground shadow (shifted down-right under wheels & chassis)
    cv.shadow_band(6, 60, 26, 30)
    cv.hline(9, 25, 30, R["ink"][0])
    cv.hline(45, 58, 30, R["ink"][0])

    # 2) Far-side 3/4 wheels peeking behind hood & cab
    # Far-left rear tire top shoulder
    cv.rrect(8, 9, 19, 14, kur[0], cut=2)
    cv.rrect(9, 10, 18, 13, kur[2], cut=1)
    for lx in range(10, 18, 2):
        cv.p(lx, 10, kur[3])
        cv.p(lx + 1, 11, kur[1])
    # Far-right front tire shoulder peeking above front axle/nose
    cv.rrect(46, 9, 54, 13, kur[0], cut=1)
    cv.hline(47, 53, 10, kur[2])
    cv.p(49, 10, kur[3])
    cv.p(51, 10, kur[3])

    # 3) Rear 3-point hitch & heavy drawbar (left side x=2..9)
    cv.hline(3, 9, 22, stl[1])
    cv.hline(2, 9, 23, stl[3])
    cv.hline(3, 9, 24, stl[0])
    cv.line(5, 19, 9, 21, stl[2])
    cv.p(2, 22, stl[4])
    cv.p(3, 21, ylw[3])  # hitch pin

    # 4) Cab interior (visible through 3/4 glass cab)
    cv.rect(14, 8, 33, 18, gls[0])
    # Padded brown leather tractor seat
    cv.rect(16, 11, 20, 16, wd[2])
    cv.rect(17, 11, 19, 14, wd[4])
    cv.hline(17, 22, 16, wd[3])
    cv.p(17, 11, wd[5])
    # Steering column & tilted wheel
    cv.line(28, 16, 25, 12, stl[2])
    cv.hline(24, 27, 12, kur[3])
    cv.p(25, 11, stl[4])

    # 5) Angled Glass Cab Windows & Frame (x=13..34, y=8..18)
    # Side window pane (x=15..24, y=9..16)
    cv.rect(15, 9, 24, 16, gls[1])
    cv.rect(15, 9, 24, 11, gls[2])
    # Crisp 45-deg sky reflection bands on side glass
    cv.line(16, 15, 21, 10, gls[4])
    cv.line(17, 15, 22, 10, gls[5])
    cv.p(20, 11, gls[6])
    cv.line(20, 16, 24, 12, gls[3])

    # Front/side slanted windshield pane (x=26..33, y=8..16)
    for y in range(8, 17):
        x_end = 31 + (y - 8) // 2
        cv.hline(26, x_end - 1, y, gls[2] if y < 12 else gls[1])
        # Outer slanted A-pillar frame
        cv.p(x_end, y, red[1])
        cv.p(x_end - 1, y, kur[1])
    # Windshield diagonal reflection
    cv.line(27, 14, 31, 10, gls[5])
    cv.line(28, 15, 32, 11, gls[4])
    cv.p(29, 11, gls[6])

    # Vertical cab mullions (rear post x=13..14, B-pillar x=24..25)
    cv.vline(13, 8, 18, red[0])
    cv.vline(14, 8, 18, red[2])
    cv.vline(24, 8, 17, kur[1])
    cv.vline(25, 8, 17, red[2])
    # Side wing mirror on front A-pillar
    cv.rect(32, 11, 33, 14, kur[0])
    cv.vline(33, 11, 13, stl[4])

    # Lower cab red cowl & chassis frame (x=13..48, y=17..24)
    cv.rect(13, 17, 34, 21, red[2])
    cv.hline(14, 33, 17, red[3])
    cv.hline(14, 33, 21, red[0])
    # Dark cast-iron engine sump / transmission belly (x=25..47, y=20..25)
    cv.rect(25, 20, 47, 24, kur[1])
    cv.hline(26, 46, 21, stl[2])
    cv.hline(26, 46, 24, kur[0])
    for gx in range(34, 45, 3):
        cv.vline(gx, 21, 23, kur[2])
        cv.p(gx + 1, 22, stl[3])

    # 6) Cream Cab Roof TOP PLANE (3/4 top surface, x=11..32, y=2..8)
    cv.rrect(11, 2, 32, 8, crm[0], cut=2)
    cv.rrect(12, 3, 31, 7, crm[4], cut=1)
    cv.hline(13, 30, 3, crm[6])  # bright top-left edge
    cv.hline(12, 31, 4, crm[5])
    # Stamped longitudinal roof ribs
    cv.hline(14, 29, 5, crm[3])
    cv.hline(14, 29, 6, crm[5])
    cv.hline(12, 31, 7, crm[2])
    cv.hline(12, 31, 8, crm[1])
    # Amber roof work-beacon at front-top corner
    cv.rect(28, 1, 30, 2, org[2])
    cv.p(29, 1, ylw[5])
    cv.p(29, 2, org[4])

    # 7) Curved Red Engine Hood in True 3/4 Top-Down (x=33..58, y=9..21)
    # Visible TOP PLANE of engine hood (y=9..15, ~35% of body height!)
    cv.rrect(33, 9, 56, 15, red[0], cut=2)
    cv.rrect(34, 10, 55, 14, red[3], cut=1)
    cv.hline(35, 53, 10, red[4])
    # Raised center hood ridge & upper-left specular highlight
    cv.hline(35, 53, 11, red[5])
    cv.hline(36, 50, 12, red[4])
    cv.p(41, 11, crm[5])
    cv.p(42, 11, red[5])
    # Silver radiator filler cap on top-front of hood
    cv.rect(51, 9, 52, 10, stl[2])
    cv.p(51, 9, stl[6])
    cv.p(52, 9, stl[4])

    # Engine hood side cowling (y=15..20, x=33..56)
    cv.rect(33, 15, 56, 20, red[2])
    # Heritage cream side stripe + badge
    cv.hline(34, 54, 15, crm[5])
    cv.hline(34, 53, 16, crm[3])
    cv.p(37, 15, ylw[4])
    cv.p(39, 15, red[3])
    # Recessed dark engine louvers
    cv.rect(37, 17, 48, 19, red[0])
    for vx in range(38, 48, 2):
        cv.vline(vx, 17, 19, stl[2])
        cv.p(vx, 17, stl[3])
    cv.hline(34, 55, 20, red[0])

    # Slanted 3/4 Cream Nose Grille & Twin Protruding Headlights (x=54..60, y=11..23)
    cv.rrect(54, 11, 58, 20, crm[1], cut=1)
    cv.rect(55, 12, 57, 19, crm[4])
    for gy in (13, 15, 17, 18):
        cv.hline(55, 57, gy, kur[1])
    # Far-right headlight peeking on nose corner
    cv.rect(58, 12, 60, 14, stl[1])
    cv.p(59, 13, ylw[4])
    cv.p(60, 13, ylw[5])
    # Near-side round headlight on stalk
    cv.rect(53, 16, 56, 19, stl[1])
    cv.p(54, 16, stl[5])
    cv.rect(55, 17, 56, 18, ylw[5])
    cv.p(54, 17, ylw[3])
    # Heavy front iron bumper & weights
    cv.rect(55, 20, 60, 23, stl[0])
    cv.hline(56, 59, 21, stl[3])
    cv.hline(56, 59, 22, stl[2])

    # 8) Vertical Exhaust Stack rising out of the hood top (x=37..40, y=2..13)
    cv.rect(37, 11, 40, 13, kur[0])  # hood collar
    cv.vline(38, 3, 12, stl[4])
    cv.vline(39, 3, 12, stl[1])
    # Muffler barrel with heat-shield perforations
    cv.rect(37, 5, 40, 10, stl[1])
    cv.vline(38, 5, 10, stl[5])
    cv.vline(37, 5, 10, stl[3])
    for my in (6, 8, 9):
        cv.p(39, my, kur[0])
    # Curved top pipe & rain flap cap
    cv.hline(36, 39, 2, stl[5])
    cv.p(36, 3, stl[3])
    cv.p(40, 2, stl[2])

    # 9) Broad 3/4 Curved Rear Fender Arch (x=6..25, y=13..20)
    for x in range(6, 26):
        dx = (x - 16) / 9.5
        arch_y = int(round(13 + 3.2 * dx * dx))
        # 3px thick 3/4 top fender plane
        cv.p(x, arch_y, red[0])
        cv.p(x, arch_y + 1, red[5] if x < 18 else red[4])
        cv.p(x, arch_y + 2, red[3])
        cv.p(x, arch_y + 3, red[1])
        cv.p(x, arch_y + 4, kur[0])
    # Rear safety reflector on fender tail
    cv.p(6, 17, org[4])
    cv.p(6, 18, ylw[4])

    # Cab steel step ladder (between front & rear wheels, x=26..30, y=21..26)
    cv.vline(26, 21, 26, stl[1])
    cv.vline(30, 21, 26, stl[1])
    cv.hline(26, 30, 23, stl[4])
    cv.hline(26, 30, 25, stl[4])

    # 10) Massive Chunky Treaded Rear Wheel (x=8..24, y=15..29, 3/4 cylinder!)
    # Recessed wheel well shadow
    cv.ellipse(16.5, 22.0, 8.2, 7.2, kur[0])
    # 3/4 left tire tread width + outer tire ring
    cv.ellipse(15.5, 22.2, 7.5, 6.8, kur[1])
    cv.ellipse(16.8, 22.2, 6.8, 6.6, kur[2])
    # Alternating chunky chevron lugs along outer circumference
    for deg in range(0, 360, 28):
        rad = math.radians(deg)
        lx = int(round(16.2 + 6.9 * math.cos(rad)))
        ly = int(round(22.2 + 6.4 * math.sin(rad)))
        cv.p(lx, ly, asp[3] if (deg // 28) % 2 == 0 else kur[0])
        if math.cos(rad) < -0.2:
            cv.p(lx - 1, ly, kur[3])
    # Deep cream dish wheel rim
    cv.ellipse(17.0, 22.3, 4.3, 4.2, crm[2])
    cv.ellipse(17.2, 22.3, 3.6, 3.5, crm[5])
    cv.ellipse(17.3, 22.3, 2.7, 2.6, crm[3])
    # Heavy cast-iron/red axle hub + lug bolts
    cv.rect(16, 21, 18, 23, red[2])
    cv.p(17, 22, stl[5])
    for bx, by in ((15, 20), (19, 20), (15, 24), (19, 24)):
        cv.p(bx, by, kur[1])

    # 11) Smaller 3/4 Front Wheel (x=45..56, y=20..29)
    cv.ellipse(50.5, 24.5, 5.6, 4.8, kur[0])
    cv.ellipse(50.0, 24.5, 5.0, 4.4, kur[2])
    cv.ellipse(51.0, 24.5, 4.5, 4.2, kur[1])
    # Ribbed front steering tread notches
    for tx, ty in ((46, 22), (48, 20), (51, 20), (54, 21), (46, 26), (54, 27)):
        cv.p(tx, ty, asp[3])
    cv.ellipse(51.0, 24.6, 2.6, 2.5, crm[4])
    cv.p(50, 24, crm[6])
    cv.rect(50, 24, 51, 25, red[2])
    cv.p(51, 24, stl[5])

    return cv.save("fm-ogv2-veh-farm-tractor.png")


# ============================================================================
# 2. fm-ogv2-veh-harvest-pickup.png (80x32, 5x2)
# ============================================================================
def build_harvest_pickup() -> Path:
    cv = Canvas(80, 32)
    grn = R["green"]
    mid = R["midori"]
    fol = R["foliage"]
    wd = R["wood"]
    ced = R["cedar"]
    stw = R["straw"]
    ylw = R["yellow"]
    org = R["orange"]
    red = R["red"]
    gls = R["glass"]
    stl = R["steel"]
    kur = R["kuro"]
    crm = R["cream"]

    # 1) Ground shadow (anchored to mc-prop-kr-porter-blue-r 80x32)
    cv.shadow_band(4, 77, 26, 30)
    cv.hline(13, 27, 30, R["ink"][0])
    cv.hline(56, 70, 30, R["ink"][0])

    # 2) Far-side wooden stake bed rail (visible behind cargo at y=6..11, x=5..45)
    cv.hline(5, 45, 6, wd[1])
    cv.hline(5, 45, 7, ced[3])
    cv.hline(5, 45, 9, ced[2])
    for sx in (6, 16, 26, 36, 44):
        cv.vline(sx, 6, 12, wd[2])
    # Dark interior bed floor depth
    cv.rect(5, 10, 45, 16, wd[0])

    # 3) Cargo Left: 3 Wooden Harvest Crates Brimming with Apples (x=6..22, y=6..15)
    # Back-left crate (red apples, x=6..14, y=7..14)
    cv.rect(6, 7, 14, 14, ced[1])
    cv.rect(7, 8, 13, 10, red[1])  # open crate top filled with apples
    for ax, ay, ac in (
        (7, 8, red[3]), (8, 7, red[4]), (9, 8, red[5]), (10, 7, red[3]),
        (11, 8, red[4]), (12, 7, fol[5]), (13, 8, red[3]), (8, 9, red[5]),
        (10, 9, red[4]), (12, 9, red[5]), (9, 7, R["rooftile"][6]),
    ):
        cv.p(ax, ay, ac)
    cv.hline(7, 13, 11, ced[4])
    cv.hline(7, 13, 13, ced[3])

    # Front-right crate (mixed green & red orchard apples, x=13..22, y=6..15)
    cv.rect(13, 6, 22, 15, wd[1])
    cv.rect(14, 6, 21, 9, fol[2])
    for ax, ay, ac in (
        (14, 7, fol[5]), (15, 6, fol[6]), (16, 7, fol[4]), (17, 6, red[4]),
        (18, 7, red[5]), (19, 6, fol[5]), (20, 7, fol[6]), (21, 7, fol[4]),
        (15, 8, fol[6]), (17, 8, red[5]), (19, 8, fol[5]), (20, 8, red[4]),
    ):
        cv.p(ax, ay, ac)
    # Slatted wooden crate front face
    cv.hline(14, 21, 10, ced[5])
    cv.hline(14, 21, 11, ced[3])
    cv.hline(14, 21, 12, wd[1])
    cv.hline(14, 21, 13, ced[4])
    cv.vline(14, 9, 14, ced[2])
    cv.vline(21, 9, 14, ced[2])

    # 4) Cargo Right: Golden Bound Hay Bales in 3/4 Top-Down (x=22..45, y=4..15)
    bales = [
        (22, 5, 33, 14),  # left bale
        (33, 4, 45, 14),  # right tall bale against cab bulkhead
        (26, 8, 38, 15),  # front-overlapping bale for rich 3D stack
    ]
    for bx0, by0, bx1, by1 in bales:
        cv.rrect(bx0, by0, bx1, by1, stw[0], cut=1)
        # Bright 3/4 top face of hay bale
        top_h = by0 + 4
        cv.rect(bx0 + 1, by0 + 1, bx1 - 1, top_h, stw[4])
        cv.hline(bx0 + 2, bx1 - 2, by0 + 1, stw[5])
        # Textured golden straw stalks on top
        for sx in range(bx0 + 2, bx1 - 1, 2):
            cv.p(sx, by0 + 2, ylw[4] if sx % 4 == 0 else stw[5])
            cv.p(sx, by0 + 3, stw[3])
        # Shaded front vertical face of bale
        cv.rect(bx0 + 1, top_h + 1, bx1 - 1, by1 - 1, stw[2])
        for sx in range(bx0 + 1, bx1, 2):
            cv.p(sx, top_h + 1, ylw[3])
            cv.p(sx, by1 - 2, stw[1])
        # Twin orange twine bindings wrapping across top + front!
        for tx in (bx0 + 3, bx1 - 3):
            cv.vline(tx, by0 + 1, top_h, org[4])
            cv.vline(tx, top_h + 1, by1 - 1, org[2])
            cv.p(tx, top_h, org[5])

    # 5) Near-Side Wooden Stake-Side Slats (x=4..46, y=12..16)
    cv.hline(4, 45, 12, wd[1])
    cv.hline(5, 45, 13, ced[5])  # upper slat top highlight
    cv.hline(5, 45, 14, ced[3])
    # y=15 leaves subtle dark slat gap with cargo peeking, then lower rail at y=15..16
    for sx in range(5, 45):
        if sx % 3 != 0:
            cv.p(sx, 15, wd[1])
    for post_x in (5, 14, 24, 34, 44):
        cv.vline(post_x, 11, 16, wd[1])
        cv.vline(post_x + 1, 11, 16, ced[4])
        cv.p(post_x + 1, 13, stl[5])  # iron bolt head

    # 6) Vintage Forest-Green Steel Pickup Bed Side (x=4..46, y=16..23)
    cv.rect(4, 16, 46, 23, grn[0])
    cv.hline(5, 45, 16, mid[5])  # rolled upper bed lip highlight!
    cv.hline(5, 45, 17, grn[3])
    cv.rect(5, 18, 45, 20, mid[3])
    cv.hline(5, 45, 19, mid[4])  # stamped horizontal molding rib
    cv.rect(5, 21, 45, 22, mid[1])
    cv.hline(5, 45, 23, grn[0])
    # Ruby tail light & rear chrome bumperette (left end x=2..5)
    cv.rect(3, 18, 4, 20, red[1])
    cv.p(3, 18, red[5])
    cv.p(3, 19, red[3])
    cv.rect(2, 22, 5, 24, stl[1])
    cv.hline(2, 4, 22, stl[5])
    cv.p(3, 23, stl[3])
    # Undercarriage spare-tire / differential detail between wheels (x=28..45, y=24..25)
    cv.rect(29, 24, 43, 25, kur[1])
    cv.hline(31, 39, 24, stl[2])

    # Flared vintage rounded rear fender over rear wheel (x=12..27, y=17..23)
    for x in range(12, 28):
        dx = (x - 19.5) / 7.5
        fy = int(round(17 + 2.5 * dx * dx))
        cv.p(x, fy, mid[5])
        cv.p(x, fy + 1, grn[3])
        cv.p(x, fy + 2, mid[2])

    # 7) Vintage Forest-Green Cab & Rounded Alligator Hood (x=46..77, y=3..25)
    # Cab vertical back seam
    cv.vline(46, 5, 23, mid[0])

    # Cab Roof TOP PLANE (x=46..61, y=3..10 -> clear 32% top surface!)
    cv.rrect(46, 3, 61, 10, grn[0], cut=2)
    cv.rrect(47, 4, 60, 9, mid[4], cut=1)
    cv.hline(48, 59, 4, mid[6])  # bright top-left highlight
    cv.hline(48, 59, 5, grn[4])
    # Stamped roof ribs
    cv.hline(48, 58, 6, mid[3])
    cv.hline(48, 58, 7, mid[5])
    cv.hline(47, 60, 8, grn[2])
    cv.hline(47, 61, 9, mid[2])

    # Slanted Windshield & Side Door Window (x=48..67, y=8..16)
    cv.rect(48, 10, 58, 16, gls[0])
    cv.rect(49, 10, 57, 15, gls[1])
    # Side window diagonal reflection streaks
    cv.line(50, 15, 54, 11, gls[5])
    cv.line(51, 15, 55, 11, gls[4])
    cv.p(53, 11, gls[6])
    cv.line(54, 15, 57, 12, gls[3])
    # Chrome window divider & A-pillar
    cv.vline(58, 9, 16, mid[2])
    cv.vline(59, 9, 16, stl[4])
    # Slanted 3/4 front windshield (x=60..67, y=8..15)
    for y in range(8, 16):
        wx_end = 62 + (y - 8) * 5 // 7
        cv.hline(60, wx_end, y, gls[2] if y < 12 else gls[1])
        cv.p(wx_end + 1, y, stl[4])
        cv.p(wx_end + 2, y, grn[0])
    cv.line(61, 14, 64, 10, gls[6])
    cv.line(62, 14, 65, 11, gls[4])
    # Chrome round side wing mirror
    cv.rect(58, 14, 60, 16, kur[1])
    cv.p(59, 14, stl[6])
    cv.p(59, 15, stl[4])

    # Far-right front fender crown peeking above hood nose (x=68..75, y=10..12)
    cv.rrect(68, 10, 75, 12, grn[0], cut=1)
    cv.hline(69, 74, 11, mid[4])

    # Rounded Vintage Alligator Hood TOP PLANE (x=61..76, y=11..17)
    cv.rrect(61, 11, 76, 17, grn[0], cut=2)
    cv.rrect(62, 12, 75, 16, mid[4], cut=1)
    cv.hline(62, 74, 12, mid[5])
    cv.hline(62, 75, 13, grn[3])
    # Chrome center hood spear ornament!
    cv.hline(64, 74, 13, stl[5])
    cv.p(74, 13, stl[6])
    cv.hline(62, 75, 14, mid[4])
    cv.hline(62, 75, 15, grn[2])

    # Cab door lower body & bulbous front fender (x=47..74, y=16..24)
    cv.rect(47, 16, 61, 23, mid[3])
    cv.hline(47, 61, 16, mid[5])  # beltline highlight
    cv.hline(47, 60, 17, grn[3])
    cv.vline(58, 16, 22, mid[1])  # door shutline
    cv.hline(49, 51, 18, stl[5])  # chrome door handle
    cv.p(63, 16, crm[5])          # vintage side hood emblem
    cv.p(64, 16, ylw[4])
    cv.rect(47, 21, 56, 22, mid[1])
    # Steel running board step between cab & rear fender (x=45..56, y=23..24)
    cv.rect(45, 23, 56, 24, stl[1])
    cv.hline(46, 55, 23, stl[4])

    # Sweeping bulbous front fender over front wheel (x=55..73, y=16..23)
    for x in range(55, 73):
        dx = (x - 63.5) / 8.5
        fy = int(round(16 + 2.8 * dx * dx))
        cv.p(x, fy, mid[5] if x < 67 else mid[4])
        cv.p(x, fy + 1, grn[3])
        cv.p(x, fy + 2, mid[2])
        if fy + 3 <= 23:
            cv.p(x, fy + 3, mid[1])

    # 8) Chrome Horizontal-Bar Grille, Twin Vintage Headlights & Chrome Bumper (x=71..78)
    cv.rrect(72, 14, 77, 22, stl[1], cut=1)
    for gy in (15, 17, 19, 21):
        cv.hline(73, 76, gy, stl[5])
        cv.p(74, gy, stl[6])
    for gy in (16, 18, 20):
        cv.hline(73, 76, gy, kur[1])
    # Far headlight (right corner x=76..78, y=13..15)
    cv.rect(76, 13, 78, 15, stl[2])
    cv.p(77, 14, ylw[5])
    cv.p(78, 14, ylw[4])
    # Near round headlight in chrome bezel + amber parking light (x=70..73, y=16..20)
    cv.rect(70, 16, 73, 19, stl[2])
    cv.p(71, 16, stl[6])
    cv.rect(71, 17, 72, 18, ylw[5])
    cv.p(71, 20, org[4])  # amber turn lamp
    # Gleaming wrap-around chrome front bumper (x=70..78, y=22..24)
    cv.rect(70, 22, 78, 24, stl[1])
    cv.hline(71, 78, 22, R["coolwhite"][5])
    cv.hline(71, 78, 23, stl[5])
    cv.p(72, 22, stl[6])
    cv.p(76, 22, stl[6])

    # 9) Vintage Cream-Rimmed Wheels in Dark Wheel Wells (rear cx=19.5, front cx=62.5)
    for wcx in (19.5, 62.5):
        cv.ellipse(wcx, 24.0, 6.2, 5.2, kur[0])
        cv.ellipse(wcx - 0.4, 24.3, 5.3, 4.6, kur[2])
        cv.ellipse(wcx + 0.3, 24.3, 4.7, 4.4, kur[1])
        # Tire top-left tread highlight
        cv.p(int(wcx - 4), 21, R["asphalt"][3])
        cv.p(int(wcx - 3), 20, R["asphalt"][3])
        # Cream artillery wheel ring + chrome baby-moon hubcap
        cv.ellipse(wcx + 0.3, 24.4, 2.8, 2.7, crm[5])
        cv.ellipse(wcx + 0.3, 24.4, 1.9, 1.8, grn[2])
        cv.p(int(wcx), 24, stl[6])
        cv.p(int(wcx + 1), 24, stl[4])

    return cv.save("fm-ogv2-veh-harvest-pickup.png")


# ============================================================================
# 3. fm-ogv2-prop-milk-churn-cart.png (48x32, 3x2)
# ============================================================================
def _draw_milk_churn(cv: Canvas, cx: int, y_top: int) -> None:
    """Draw one gleaming 3/4 steel milk churn can with round lid top & handles."""
    stl = R["steel"]
    cw = R["coolwhite"]
    ylw = R["yellow"]

    # Cylindrical body (width 6: cx-2..cx+3, height y_top+3..y_top+9)
    cv.rect(cx - 2, y_top + 3, cx + 3, y_top + 9, stl[0])
    for y in range(y_top + 4, y_top + 9):
        cv.p(cx - 1, y, stl[4])
        cv.p(cx, y, cw[5] if y < y_top + 7 else stl[6])  # bright vertical specular band
        cv.p(cx + 1, y, stl[4])
        cv.p(cx + 2, y, stl[2])
    # Conical shoulder & neck collar
    cv.hline(cx - 1, cx + 2, y_top + 3, stl[5])
    cv.p(cx + 2, y_top + 3, stl[3])
    cv.hline(cx - 2, cx + 3, y_top + 5, stl[3])  # shoulder hoop seam
    cv.p(cx, y_top + 5, cw[5])
    # Side handles on shoulder
    cv.p(cx - 3, y_top + 4, stl[2])
    cv.p(cx - 3, y_top + 5, stl[4])
    cv.p(cx + 4, y_top + 4, stl[1])
    # Brass dairy tag on chest
    cv.p(cx + 1, y_top + 6, ylw[4])
    cv.p(cx + 2, y_top + 6, ylw[2])
    # Round 3/4 LID TOP (clearly visible flat circular top disc!)
    cv.hline(cx - 1, cx + 2, y_top, stl[1])
    cv.hline(cx - 2, cx + 3, y_top + 1, stl[1])
    cv.hline(cx - 1, cx + 2, y_top + 1, cw[5])  # gleaming round lid top surface!
    cv.p(cx + 2, y_top + 1, stl[5])
    cv.hline(cx - 1, cx + 2, y_top + 2, stl[2])  # dark neck lip under lid
    cv.p(cx, y_top, cw[5])                      # top mushroom handle knob
    cv.p(cx + 1, y_top, stl[5])


def build_milk_churn_cart() -> Path:
    cv = Canvas(48, 32)
    wd = R["wood"]
    ced = R["cedar"]
    stl = R["steel"]
    stw = R["straw"]
    ylw = R["yellow"]
    org = R["orange"]
    kur = R["kuro"]

    # 1) Ground shadow under cart & pulling shafts
    cv.shadow_band(4, 44, 26, 30)
    cv.hline(6, 17, 30, R["ink"][0])
    cv.hline(23, 33, 30, R["ink"][0])

    # 2) Far-side spoked wheel tops peeking behind the timber bed (3/4 depth!)
    for fx0, fx1, fy in ((8, 15, 6), (24, 30, 7)):
        cv.hline(fx0 + 1, fx1 - 1, fy, stl[1])
        cv.hline(fx0, fx1, fy + 1, wd[2])
        cv.p((fx0 + fx1) // 2, fy + 1, ced[4])

    # 3) Visible 3/4 Timber Wagon Flatbed & Far Sideboard (x=3..35, y=8..20)
    # Far-side low wooden rail (y=7..9)
    cv.hline(4, 34, 7, wd[1])
    cv.hline(4, 34, 8, ced[3])
    # Visible planked wooden flatbed floor (y=9..17 -> clear 3/4 horizontal deck!)
    cv.rrect(3, 9, 35, 18, wd[0], cut=1)
    for py in range(9, 18):
        plank_c = ced[4] if py % 2 == 0 else ced[3]
        cv.hline(4, 34, py, plank_c)
        if py in (11, 14):
            cv.hline(4, 34, py, wd[2])  # horizontal plank seam
    # Left tailboard & right front headboard (3/4 angled ends)
    cv.rect(3, 8, 5, 19, wd[2])
    cv.vline(4, 8, 18, ced[4])
    cv.rect(33, 8, 35, 19, wd[1])
    cv.vline(34, 9, 18, ced[3])

    # 4) Golden Straw Bundles on Rear-Left of Flatbed (x=4..13, y=6..16)
    cv.rrect(5, 6, 13, 15, stw[1], cut=1)
    cv.rect(6, 7, 12, 10, stw[5])
    cv.rect(6, 11, 12, 14, stw[3])
    for sx, sy, sc in (
        (6, 7, ylw[4]), (8, 6, stw[5]), (10, 7, ylw[5]), (11, 8, stw[4]),
        (7, 9, ylw[3]), (9, 11, ylw[4]), (11, 12, stw[4]),
        (3, 10, stw[4]), (4, 11, ylw[4]), (3, 13, stw[3]),  # overhanging straw wisps
    ):
        cv.p(sx, sy, sc)
    # Twine tie around straw sheaf
    cv.vline(9, 7, 14, org[3])
    cv.p(9, 8, org[4])

    # 5) 6 Gleaming Steel Milk Churn Cans (2 staggered rows of 3 -> all 6 round lids visible!)
    # Back row (3 cans: cx=15, 22, 29 at y_top=2)
    for cx in (15, 22, 29):
        _draw_milk_churn(cv, cx, 2)
    # Front row (3 cans: cx=17, 24, 31 at y_top=6)
    for cx in (17, 24, 31):
        _draw_milk_churn(cv, cx, 6)

    # 6) Near-Side Low Timber Sideboard & Iron Corner Straps (x=3..35, y=15..21)
    # Drawn over the bottom 2px of front churns so they sit *inside* the flatbed!
    cv.hline(3, 35, 15, wd[1])
    cv.hline(4, 34, 16, ced[5])  # bright top edge of near sideboard
    cv.hline(4, 34, 17, ced[3])
    cv.hline(4, 34, 18, wd[2])
    cv.hline(3, 35, 19, wd[0])
    # Vertical oak stakes + iron corner brackets
    for sx in (4, 12, 20, 28, 34):
        cv.vline(sx, 14, 19, wd[1])
        cv.p(sx, 14, ced[5])
        cv.p(sx, 17, stl[4])
    # Dark wooden axle beam under bed
    cv.rect(6, 20, 32, 21, wd[0])
    cv.hline(17, 23, 20, wd[2])

    # 7) Twin Wooden Pulling Shafts Extending Forward-Right in 3/4 (x=34..46, y=13..23)
    # Far shaft (higher, y=13..16)
    cv.line(34, 13, 44, 15, wd[1])
    cv.line(34, 14, 44, 16, ced[4])
    cv.p(45, 15, stl[4])  # iron harness tip
    cv.p(45, 16, stl[2])
    # Singletree wooden crossbar connecting the two shafts (x=36..37, y=14..20)
    cv.vline(36, 14, 20, wd[1])
    cv.vline(37, 14, 20, ced[3])
    cv.p(37, 17, stl[4])
    # Near shaft (lower, y=18..22)
    cv.line(34, 18, 45, 20, wd[0])
    cv.line(34, 19, 45, 21, ced[5])
    cv.line(34, 20, 45, 22, wd[2])
    cv.rect(45, 20, 46, 22, stl[2])  # iron harness ring & cap
    cv.p(46, 20, stl[5])

    # 8) Spoked Timber Wheels with 3/4 Iron Rim Thickness
    # Rear wheel (cx=11.5, cy=23.0, rx=5.5, ry=5.8) & Front wheel (cx=28.0, cy=23.5, rx=5.0, ry=5.2)
    for wcx, wcy, wrx, wry in ((11.5, 23.0, 5.4, 5.6), (28.0, 23.5, 4.8, 5.0)):
        icx, icy = int(round(wcx)), int(round(wcy))
        # Dark recessed shadow inside wheel spokes
        cv.ellipse(wcx, wcy, wrx, wry, R["ink"][0])
        # 8 crisp wooden spokes
        for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3), (3, -3), (-3, 3), (3, 3)):
            cv.line(icx, icy, icx + dx, icy + dy, ced[3])
        # Outer iron tire rim + 3/4 left rim thickness + warm oak felloe ring
        for deg in range(0, 360, 8):
            rad = math.radians(deg)
            ox = int(round(wcx + wrx * math.cos(rad)))
            oy = int(round(wcy + wry * math.sin(rad)))
            fx = int(round(wcx + (wrx - 1.1) * math.cos(rad)))
            fy = int(round(wcy + (wry - 1.1) * math.sin(rad)))
            cv.p(fx, fy, ced[4] if math.sin(rad) < 0 else wd[3])
            cv.p(ox, oy, stl[2] if math.sin(rad) < 0 else stl[0])
            # Extra 1px left rim thickness for 3/4 wheel depth
            if math.cos(rad) < -0.35:
                cv.p(ox - 1, oy, stl[3] if math.sin(rad) < 0 else kur[1])
        # Protruding wooden/iron wheel hub
        cv.rect(icx - 1, icy - 1, icx + 1, icy + 1, wd[2])
        cv.p(icx, icy, stl[5])
        cv.p(icx + 1, icy, stl[3])

    return cv.save("fm-ogv2-prop-milk-churn-cart.png")


# ============================================================================
# 4. gm-ogv2-hearse.png (64x48, 4x3)
# ============================================================================
def _draw_finial(cv: Canvas, x: int, y_base: int) -> None:
    ylw = R["yellow"]
    org = R["orange"]
    cv.p(x, y_base - 3, ylw[5])
    cv.hline(x - 1, x + 1, y_base - 2, ylw[3])
    cv.p(x, y_base - 2, ylw[5])
    cv.p(x, y_base - 1, org[3])
    cv.hline(x - 1, x + 1, y_base, ylw[2])


def build_gothic_hearse() -> Path:
    cv = Canvas(64, 48)
    kur = R["kuro"]
    ink = R["ink"]
    nvy = R["navy"]
    ylw = R["yellow"]
    org = R["orange"]
    mpl = R["maple"]
    red = R["red"]
    gls = R["glass"]
    dwd = R["darkwood"]
    wd = R["wood"]
    stl = R["steel"]

    # 1) Ground shadow under full carriage & wheels
    cv.shadow_band(5, 59, 40, 45)
    cv.hline(7, 22, 45, ink[0])
    cv.hline(40, 54, 45, ink[0])

    # 2) Far-side carriage wheel silhouettes & steel C-springs (3/4 undercarriage depth)
    cv.ellipse(16.0, 34.0, 5.5, 5.5, ink[0])
    cv.ellipse(48.0, 35.5, 4.5, 4.5, ink[0])
    # Leaf springs & wrought-iron undercarriage struts
    cv.line(21, 35, 39, 36, kur[1])
    cv.line(22, 36, 39, 37, stl[2])
    cv.line(6, 34, 11, 37, stl[2])  # rear C-spring scroll
    cv.p(5, 34, ylw[3])

    # 3) Ornate Curved Dark Lacquered Roof TOP PLANE (x=6..41, y=4..16 -> ~32% height!)
    cv.rrect(6, 4, 41, 16, kur[0], cut=2)
    cv.rrect(7, 5, 40, 15, kur[2], cut=2)
    # Domed midnight-lacquer longitudinal sheen bands
    cv.hline(9, 38, 5, nvy[2])
    cv.hline(8, 39, 6, kur[4])  # bright lacquer specular highlight!
    cv.hline(8, 39, 7, kur[3])
    # Recessed gothic roof coffer panel bordered in gold filigree
    cv.rect(11, 8, 36, 12, ink[1])
    cv.hline(11, 36, 8, ylw[2])
    cv.hline(11, 36, 12, ylw[3])
    cv.vline(11, 8, 12, ylw[2])
    cv.vline(36, 8, 12, ylw[2])
    cv.hline(14, 33, 10, kur[2])
    # Near-side curved roof eave & carved gold cornice molding (y=13..16)
    cv.hline(7, 40, 13, kur[3])
    cv.hline(7, 40, 14, kur[1])
    cv.hline(6, 41, 15, ylw[3])
    for gx in range(7, 41, 2):
        cv.p(gx, 15, ylw[4])
        cv.p(gx + 1, 4, ylw[3])  # far-edge gold roof cresting rail!
    cv.hline(6, 41, 16, kur[0])

    # 6 Sculpted Brass Roof Finials (3 on far roof ridge, 3 on near roof eave!)
    for fx in (8, 23, 39):
        _draw_finial(cv, fx, 4)
    for nx in (8, 24, 39):
        _draw_finial(cv, nx, 14)

    # 4) Glass-Sided Viewing Cabin with Burgundy Curtains & Inner Coffin (x=7..41, y=17..30)
    cv.rect(7, 17, 41, 30, gls[0])
    cv.hline(9, 39, 28, mpl[0])  # velvet catafalque deck

    # Inner 3/4 Polished Mahogany Coffin Silhouette (x=12..36, y=22..28)
    # Visible beveled coffin lid top + darker side panel + gleaming gold cross!
    cv.rrect(12, 22, 36, 28, dwd[1], cut=1)
    cv.hline(13, 35, 22, wd[4])   # lit top coffin lid bevel
    cv.hline(13, 35, 23, wd[5])
    cv.hline(13, 35, 24, wd[3])
    cv.rect(13, 25, 35, 27, dwd[3])  # coffin side face
    # Tiny gold cross on coffin top lid + brass pallbearer handles
    cv.hline(19, 25, 23, ylw[4])
    cv.vline(21, 22, 24, ylw[5])
    for hx in (15, 22, 31):
        cv.hline(hx, hx + 1, 26, ylw[3])

    # Subtle diagonal gothic glass reflection streaks across both viewing bays
    for rx0, ry0 in ((11, 27), (15, 28), (27, 27), (31, 28)):
        cv.line(rx0, ry0, rx0 + 5, ry0 - 6, gls[3])
    cv.p(15, 22, gls[5])
    cv.p(31, 22, gls[5])

    # Deep Burgundy Swagged Velvet Curtains inside the 2 viewing bays!
    for bay_x0, bay_x1 in ((9, 22), (25, 38)):
        mid_x = (bay_x0 + bay_x1) // 2
        for x in range(bay_x0, bay_x1 + 1):
            dist_edge = min(x - bay_x0, bay_x1 - x)
            # Curtain drapes deep down at the colonnette corners, swags high in center
            drape_h = 26 if dist_edge <= 1 else (22 if dist_edge <= 3 else (19 if x != mid_x else 18))
            for y in range(17, drape_h + 1):
                shade = mpl[3] if (x + y) % 3 == 0 else (mpl[2] if dist_edge >= 2 else mpl[1])
                if y == 17:
                    shade = red[2]
                cv.p(x, y, shade)
            # Gold velvet fringe & tassels along curtain hem
            cv.p(x, drape_h, ylw[3] if x % 2 == 0 else org[2])

    # 3 Carved Ebony Gothic Colonnettes framing the viewing glass (x=7..8, 23..24, 39..40)
    for col_x in (7, 23, 39):
        cv.vline(col_x, 16, 30, kur[0])
        cv.vline(col_x + 1, 16, 30, kur[3])
        # Gilded Corinthian capital & base
        cv.hline(col_x, col_x + 1, 17, ylw[3])
        cv.p(col_x + 1, 18, ylw[2])
        cv.hline(col_x, col_x + 1, 29, ylw[3])

    # 5) Carved Lower Rocker Skirt & Gold Gothic Scrollwork (x=6..42, y=30..35)
    cv.rect(6, 30, 42, 34, kur[0])
    cv.hline(7, 41, 30, kur[3])
    cv.rect(7, 31, 41, 33, kur[1])
    for sx in range(9, 39, 4):
        cv.p(sx, 32, ylw[3])
        cv.p(sx + 1, 31, ylw[2])
        cv.p(sx + 2, 32, ylw[4])
    # Scalloped under-arch & rear iron footman step (x=3..6, y=32..35)
    cv.rect(3, 33, 6, 35, kur[1])
    cv.hline(3, 5, 33, stl[3])

    # 6) Elevated Driver Box Seat, Dashboard & Gilded Carriage Lamps (x=41..61, y=10..36)
    # Far-side gilded carriage lantern peeking at top-right of bulkhead (x=43..46, y=9..14)
    cv.p(44, 9, ylw[4])
    cv.rect(43, 10, 46, 13, ylw[2])
    cv.rect(44, 11, 45, 12, ylw[5])

    # Driver seat pedestal box (x=41..51, y=20..33)
    cv.rect(41, 20, 51, 33, kur[0])
    cv.rect(42, 21, 50, 31, kur[2])
    cv.vline(50, 21, 31, kur[3])
    cv.rect(44, 24, 48, 28, ink[1])
    cv.p(46, 26, ylw[3])  # gold gothic crest on driver box

    # 3/4 Tufted Burgundy Velvet Driver Bench Seat (x=42..50, y=14..20)
    cv.rrect(42, 14, 49, 20, mpl[0], cut=1)
    cv.rect(43, 15, 48, 17, mpl[3])  # visible 3/4 seat back & cushion top!
    cv.hline(43, 49, 18, mpl[4])
    cv.hline(43, 49, 19, mpl[2])
    # Wrought-iron scroll armrest
    cv.line(44, 17, 49, 17, kur[4])
    cv.p(49, 18, ylw[3])

    # Angled footboard & curved leather front dash apron (x=50..57, y=20..32)
    cv.line(50, 31, 55, 27, kur[3])
    cv.line(51, 32, 56, 28, kur[1])
    cv.vline(55, 20, 27, kur[3])
    cv.vline(56, 20, 28, kur[0])
    cv.p(55, 20, ylw[4])  # brass rein rail knob

    # Horse hitch drawbar & shaft tips extending forward-right (x=52..61, y=31..35)
    cv.line(51, 32, 60, 33, kur[2])
    cv.line(51, 33, 60, 34, kur[0])
    cv.p(60, 33, ylw[4])
    cv.p(61, 33, ylw[2])

    # Near-Side Ornate Gilded Carriage Lantern (x=40..45, y=15..24)
    cv.p(42, 15, ylw[5])            # brass lantern finial
    cv.hline(41, 44, 16, ylw[3])    # pitched brass cap
    cv.rect(40, 17, 45, 21, ylw[1])
    cv.rect(41, 18, 44, 20, org[4])
    cv.rect(42, 18, 43, 19, ylw[5]) # glowing warm flame core!
    cv.hline(41, 44, 22, ylw[3])
    cv.vline(42, 23, 24, ylw[2])    # tapered brass drop finial

    # 7) Ornate Spoked Gothic Wheels (Large rear cx=14.0, cy=36.5; Front cx=47.0, cy=37.5)
    for wcx, wcy, wrx, wry in ((14.0, 36.5, 7.0, 7.2), (47.0, 37.5, 5.8, 6.0)):
        icx, icy = int(round(wcx)), int(round(wcy))
        cv.ellipse(wcx, wcy, wrx, wry, ink[0])
        # 8 slender gothic spokes
        s_len = int(wrx - 1)
        d_len = max(2, int(round(s_len * 0.7)))
        for dx, dy in (
            (-s_len, 0), (s_len, 0), (0, -s_len), (0, s_len),
            (-d_len, -d_len), (d_len, -d_len), (-d_len, d_len), (d_len, d_len),
        ):
            cv.line(icx, icy, icx + dx, icy + dy, dwd[3])
        # Outer iron tire + 3/4 left thickness + gold pinstripe felloe!
        for deg in range(0, 360, 6):
            rad = math.radians(deg)
            ox = int(round(wcx + wrx * math.cos(rad)))
            oy = int(round(wcy + wry * math.sin(rad)))
            fx = int(round(wcx + (wrx - 1.1) * math.cos(rad)))
            fy = int(round(wcy + (wry - 1.1) * math.sin(rad)))
            cv.p(fx, fy, ylw[3] if (deg // 18) % 2 == 0 else mpl[2])
            cv.p(ox, oy, kur[3] if math.sin(rad) < -0.2 else kur[0])
            if math.cos(rad) < -0.3:
                cv.p(ox - 1, oy, kur[2])
        # Gleaming brass axle hubcap
        cv.rect(icx - 1, icy - 1, icx + 1, icy + 1, ylw[2])
        cv.p(icx, icy, ylw[5])
        cv.p(icx - 1, icy, ylw[4])

    return cv.save("gm-ogv2-hearse.png")


# ============================================================================
# 5. gm-ogv2-stove.png (32x32, 2x2)
# ============================================================================
def build_gothic_stove() -> Path:
    cv = Canvas(32, 32)
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    ylw = R["yellow"]
    org = R["orange"]
    red = R["red"]
    brk = R["brick"]
    ink = R["ink"]

    # 1) Ground shadow + warm ember hearth reflection on floor
    cv.shadow_band(3, 29, 26, 30)
    cv.hline(10, 18, 28, brk[0])
    cv.hline(11, 17, 29, brk[1])
    cv.hline(12, 15, 28, org[1])

    # 2) Rear Cast-Iron Flue Pipe rising behind stove top (x=19..24, y=1..9)
    cv.rect(19, 2, 24, 9, kur[0])
    for y in range(2, 9):
        cv.p(20, y, stl[3])
        cv.p(21, y, ibu[4])  # metallic cylindrical highlight
        cv.p(22, y, kur[2])
        cv.p(23, y, kur[1])
    # Riveted flue joint ring at y=5
    cv.hline(19, 24, 5, stl[2])
    cv.p(21, 5, stl[5])
    # 3/4 elliptical pipe opening at top (y=1..2)
    cv.hline(20, 23, 1, stl[4])
    cv.hline(20, 23, 2, ink[0])
    cv.p(19, 2, stl[2])
    cv.p(24, 2, kur[2])

    # 3) Gothic Cast-Iron Stove Body (Front face x=5..22, 3/4 right return x=23..26, y=14..25)
    cv.rect(5, 14, 26, 25, kur[0])
    # Lit front iron framing
    cv.rect(6, 15, 22, 24, kur[2])
    cv.vline(6, 15, 24, stl[3])   # left gothic pilaster highlight
    cv.vline(22, 15, 24, stl[2])  # front-right corner pilaster
    # Shaded 3/4 right side return panel (x=23..25)
    cv.rect(23, 14, 25, 23, kur[1])
    cv.vline(24, 16, 21, ibu[2])  # embossed side gothic arch rib

    # Arched Gothic Firebox Grate Glowing Warmly with Ember Fire! (x=8..20, y=16..23)
    # Pointed/rounded gothic arch top
    cv.hline(10, 18, 16, stl[3])
    cv.hline(9, 19, 17, stl[2])
    # Blazing interior fire bed (x=9..19, y=17..23)
    cv.rect(9, 18, 19, 23, red[2])
    cv.rect(10, 18, 18, 22, org[3])
    cv.rect(11, 19, 17, 22, org[4])
    cv.rect(12, 20, 16, 22, ylw[4])
    # Flickering flame tongues & white-hot core
    for fx, fy, fc in (
        (11, 18, org[4]), (13, 17, org[5]), (14, 18, ylw[5]), (16, 18, org[4]),
        (13, 20, ylw[5]), (14, 21, ylw[5]), (15, 20, ylw[5]), (12, 22, org[5]),
        (17, 22, red[4]), (10, 22, red[3]),
    ):
        cv.p(fx, fy, fc)
    # Vertical gothic cast-iron firebox grate bars over the fire!
    for gx in (9, 12, 15, 18, 19):
        y_start = 18 if gx in (9, 19) else 17
        cv.vline(gx, y_start, 23, kur[0])
    cv.hline(9, 19, 20, kur[1])  # horizontal crossbar
    cv.p(13, 20, ylw[4])         # fire peeking brightly between bars
    cv.p(16, 20, org[5])
    # Brass latch handle on firebox door (x=20..21, y=19..20)
    cv.p(20, 19, ylw[5])
    cv.p(20, 20, ylw[3])

    # Protruding front ash-catcher lip warmed by firelight (y=24..25)
    cv.hline(5, 23, 24, stl[2])
    cv.hline(9, 18, 24, org[2])
    cv.hline(11, 16, 24, org[3])
    cv.hline(5, 23, 25, kur[0])

    # 4) Visible Cast-Iron Stove TOP PLATE in True 3/4 View (x=4..27, y=6..14 -> ~32% top!)
    # Beveled 3/4 polygon (stepped slightly for angled right depth)
    cv.rrect(4, 7, 27, 14, kur[0], cut=1)
    cv.rect(5, 8, 25, 13, kur[2])
    cv.hline(5, 25, 7, stl[4])    # bright beveled rear-left top rim
    cv.hline(5, 25, 8, ibu[3])
    cv.vline(5, 8, 13, stl[4])    # left bevel highlight
    cv.hline(5, 25, 13, stl[3])   # front molded stove-top bullnose
    cv.hline(4, 26, 14, kur[0])   # crisp overhang shadow under top plate
    # Brass corner accents on front stove-top corners
    cv.p(5, 13, ylw[4])
    cv.p(24, 13, ylw[3])

    # Exposed Right Cast-Iron Burner Ring on Top Plate (x=17..24, y=9..12)
    cv.rrect(17, 9, 24, 12, kur[0], cut=1)
    cv.rect(18, 10, 23, 11, stl[2])
    cv.p(19, 10, stl[4])
    cv.p(20, 10, org[3])  # subtle hot ember seam glow around burner lid!
    cv.p(22, 11, org[2])

    # 5) Gleaming Brass Kettle on Front-Left Burner + Steam Wisp (x=6..16, y=3..12)
    # Tiny pale steam puffs rising from spout
    cv.p(5, 4, R["coolwhite"][4])
    cv.p(6, 5, R["coolwhite"][3])
    # Arched wrought-iron & brass kettle handle (x=9..14, y=3..6)
    cv.hline(10, 13, 3, kur[2])
    cv.hline(11, 12, 3, ylw[4])
    cv.vline(9, 4, 6, kur[1])
    cv.vline(14, 4, 6, kur[1])
    # Kettle spout on left (x=6..8, y=7..9)
    cv.line(6, 7, 8, 9, ylw[4])
    cv.p(6, 8, ylw[2])
    # Plump 3/4 rounded brass kettle body (x=8..15, y=6..12)
    cv.rrect(8, 6, 15, 12, ylw[0], cut=1)
    cv.rrect(9, 7, 14, 11, ylw[3], cut=1)
    cv.hline(9, 13, 8, ylw[4])
    cv.rect(10, 8, 11, 9, ylw[5])  # bright specular brass gleam!
    cv.hline(9, 14, 11, org[2])    # warm copper-gold lower belly reflection
    # Round lid & brass finial knob on top of kettle
    cv.hline(10, 13, 6, ylw[4])
    cv.p(11, 5, ylw[5])
    cv.p(12, 5, ylw[3])

    # 6) 4 Curved Gothic Lion-Claw Feet (front-left, front-right, rear-right)
    # Front-left lion-claw foot (x=4..8, y=25..29)
    cv.rect(5, 25, 7, 27, kur[1])
    cv.p(5, 26, stl[3])
    cv.hline(4, 7, 28, kur[3])
    cv.p(4, 29, stl[4])
    cv.p(6, 29, stl[3])
    cv.p(7, 29, kur[0])
    # Front-right lion-claw foot (x=20..24, y=25..29)
    cv.rect(20, 25, 22, 27, kur[1])
    cv.p(21, 26, stl[3])
    cv.hline(20, 23, 28, kur[3])
    cv.p(21, 29, stl[3])
    cv.p(23, 29, stl[4])
    cv.p(20, 29, kur[0])
    # Rear-right 3/4 lion-claw foot (x=25..27, y=23..27)
    cv.rect(25, 23, 26, 26, kur[1])
    cv.hline(25, 27, 26, kur[2])
    cv.p(27, 27, stl[2])

    return cv.save("gm-ogv2-stove.png")


# ============================================================================
# 6. gm-ogv2-lantern-pillar.png (16x32, 1x2)
# ============================================================================
def build_gothic_lantern_pillar() -> Path:
    cv = Canvas(16, 32)
    stn = R["stone"]
    cnc = R["concrete"]
    mss = R["moss"]
    kur = R["kuro"]
    stl = R["steel"]
    ylw = R["yellow"]
    org = R["orange"]
    crm = R["cream"]

    # 1) Ground shadow (shifted right & bottom, strictly within 16x32)
    cv.shadow_band(2, 15, 28, 31)
    cv.hline(12, 15, 27, R["asphalt"][0])
    cv.hline(3, 14, 30, R["ink"][0])

    # 2) Stepped Gothic Stone Plinth (x=2..13, y=25..29)
    # 3/4 beveled top ledge of plinth (y=25..26)
    cv.hline(2, 12, 25, stn[5])
    cv.hline(10, 13, 25, stn[3])
    cv.hline(2, 9, 26, stn[4])
    cv.hline(10, 13, 26, stn[2])
    # Heavy plinth base block (x=2..13, y=27..29)
    cv.rect(2, 27, 13, 29, stn[0])
    cv.rect(3, 27, 9, 28, stn[3])
    cv.p(3, 27, stn[5])
    cv.vline(7, 27, 28, stn[1])   # mortar joint
    cv.rect(10, 27, 12, 28, stn[1])  # shaded 3/4 right face
    # Moss tufts creeping up plinth base
    for mx, my, mc in (
        (3, 28, mss[2]), (4, 28, mss[4]), (5, 28, mss[3]), (4, 29, mss[1]),
        (10, 26, mss[3]), (11, 27, mss[2]),
    ):
        cv.p(mx, my, mc)

    # 3) Mossy Ashlar Carved Stone Shaft (x=3..12, y=16..24)
    cv.rect(3, 16, 12, 24, stn[0])
    # Lit front stone face (x=4..9) + shaded 3/4 right return face (x=10..11)
    cv.rect(4, 16, 9, 24, stn[4])
    cv.vline(4, 16, 24, stn[5])   # crisp left sunlight arris
    cv.rect(10, 16, 11, 24, cnc[1])
    cv.vline(10, 16, 24, stn[2])
    # Carved gothic recessed lancet panel on front face (x=5..8, y=17..23)
    cv.rect(5, 18, 8, 23, stn[2])
    cv.hline(6, 7, 17, stn[2])    # pointed lancet arch top
    cv.vline(6, 18, 23, stn[3])
    cv.vline(8, 18, 23, stn[5])   # inner right bevel catching top-left light!
    # Horizontal ashlar stone mortar joints
    cv.hline(3, 9, 20, stn[1])
    cv.hline(10, 12, 19, stn[0])
    cv.hline(10, 12, 22, stn[0])
    # Weathered moss patches in mortar crevices
    for mx, my, mc in (
        (4, 19, mss[3]), (4, 20, mss[2]), (5, 20, mss[4]),
        (8, 22, mss[3]), (9, 22, mss[4]), (9, 23, mss[2]), (10, 22, mss[1]),
    ):
        cv.p(mx, my, mc)

    # 4) Clear 3/4 Beveled Stone Cap (x=2..13, y=11..16)
    # Visible TOP HORIZONTAL STONE PLANE (y=11..13, warmed by amber lantern glow!)
    cv.hline(3, 12, 11, stn[2])
    cv.rect(3, 12, 12, 13, stn[5])
    cv.hline(3, 6, 12, stn[6])
    # Warm golden-amber lantern light spilling onto the stone cap top!
    cv.hline(5, 10, 12, crm[5])
    cv.hline(6, 9, 12, ylw[4])
    cv.hline(6, 9, 13, crm[4])
    cv.vline(12, 12, 13, stn[3])
    # Overhanging front & 3/4 right stone fascia (y=14..15) + deep under-cap shadow (y=16)
    cv.hline(2, 9, 14, stn[5])
    cv.hline(10, 13, 14, stn[2])
    cv.p(2, 14, stn[6])
    cv.hline(2, 9, 15, stn[3])
    cv.hline(10, 13, 15, stn[1])
    cv.p(3, 15, mss[3])           # tiny moss fleck on cap corner
    cv.hline(3, 12, 16, stn[0])   # crisp overhang shadow under cap

    # 5) Wrought-Iron Four-Sided Gothic Lantern Glowing Warm Amber (x=4..11, y=1..11)
    # Pointed iron finial spire (y=1..2)
    cv.p(7, 1, stl[4])
    cv.hline(7, 8, 2, kur[2])
    cv.p(7, 2, stl[3])
    # 4-sided pitched iron roof (y=3..5)
    cv.hline(6, 9, 3, kur[2])
    cv.p(6, 3, stl[4])
    cv.hline(5, 10, 4, kur[1])
    cv.hline(5, 7, 4, stl[3])     # left roof slope lit
    cv.hline(4, 11, 5, kur[0])    # overhanging iron eaves
    cv.p(4, 5, stl[3])

    # 4-sided glazed lantern cage (y=6..9):
    #   Front glass pane (x=5..7) + Center iron bar (x=8) + 3/4 Right glass pane (x=9..10)
    for y in range(6, 10):
        cv.p(4, y, kur[1])        # left wrought-iron corner bar
        cv.p(8, y, kur[0])        # front-right wrought-iron corner bar (proves 4-sided 3/4!)
        cv.p(11, y, kur[0])       # far-right wrought-iron corner bar
    # Front amber glass pane with bright flame core
    cv.rect(5, 6, 7, 9, org[4])
    cv.rect(5, 7, 7, 8, ylw[4])
    cv.p(6, 7, ylw[5])            # white-hot candle/oil flame core!
    cv.p(6, 8, ylw[5])
    cv.p(6, 6, ylw[4])
    # 3/4 Angled right amber glass pane (slightly warmer/deeper tone for 3D facet separation)
    cv.rect(9, 6, 10, 9, org[3])
    cv.vline(9, 7, 8, ylw[3])

    # Molded wrought-iron lantern base & pedestal anchored into the stone cap (y=10..11)
    cv.hline(5, 10, 10, kur[1])
    cv.p(5, 10, stl[3])
    cv.hline(6, 9, 11, kur[0])
    cv.p(6, 11, stl[2])

    return cv.save("gm-ogv2-lantern-pillar.png")


def main() -> None:
    paths = [
        build_farm_tractor(),
        build_harvest_pickup(),
        build_milk_churn_cart(),
        build_gothic_hearse(),
        build_gothic_stove(),
        build_gothic_lantern_pillar(),
    ]
    for p in paths:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
