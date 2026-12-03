#!/usr/bin/env python3
"""1-pass Carbon Medium object-gen-v2 generator for c06_sky_gothic (6 pieces).

Generates:
  1. si-ogv2-airship.png        (128x96, 8x6)
  2. si-ogv2-cart.png           (32x32,  2x2)
  3. si-ogv2-stall.png          (48x48,  3x3)
  4. si-ogv2-orrery.png         (16x32,  1x2)
  5. si-ogv2-crop-wheat.png     (16x16,  1x1)
  6. gm-ogv2-wm-n-fireplace.png (48x64,  3x4)

All pixels strictly adhere to harness/object-gen-v2/palettes/fable-city.json,
binary alpha (0 or 255), and zero #000000 pixels.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in palette {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = R[ramp]
    if idx < 0:
        idx = 0
    elif idx >= len(arr):
        idx = len(arr) - 1
    return arr[idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y][3]
        return 0

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        ix0 = int(math.floor(cx - rx - 1))
        ix1 = int(math.ceil(cx + rx + 1))
        iy0 = int(math.floor(cy - ry - 1))
        iy1 = int(math.ceil(cy + ry + 1))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, col)

    def poly_fill(self, pts: list[tuple[float, float]], col: tuple[int, int, int, int]) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            scan_y = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= scan_y < y2) or (y2 <= scan_y < y1):
                    t = (scan_y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[i] - 0.5))
                xb = int(math.floor(xs[i + 1] - 0.5))
                for x in range(xa, xb + 1):
                    self.set(x, y, col)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / name
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. si-ogv2-airship.png (128x96, 8x6)
# =============================================================================
def gen_airship() -> Path:
    c = Canvas(128, 96)

    # --- 1) Compact Dock / Ground Shadow (y=85..94) ---
    c.ellipse_fill(66, 89.5, 45, 4.8, C("pavement", 0))
    c.ellipse_fill(66, 89.5, 41, 3.6, C("asphalt", 0))
    # Outrigger shadow lobes
    c.ellipse_fill(44, 91, 8, 2.2, C("asphalt", 0))
    c.ellipse_fill(72, 91, 8, 2.2, C("asphalt", 0))

    # --- 2) Far-side (Port) Tail Fin & Far Outrigger Propeller (3/4 depth cues) ---
    # Far horizontal stabilizer peeking on upper-right of gasbag
    c.poly_fill([(98, 10), (114, 3), (121, 5), (110, 13)], C("cream", 0))
    c.poly_fill([(99, 10), (114, 4), (119, 5), (109, 12)], C("blue", 3))
    c.line(101, 9, 115, 4, C("yellow", 4))
    c.line(105, 10, 118, 5, C("cream", 5))

    # Far-side port propeller outrigger peeking above far hull rail (x=46..58, y=44..51)
    c.rect(49, 46, 56, 51, C("wood", 0))
    c.rect(50, 47, 55, 50, C("yellow", 2))
    c.hline(50, 55, 47, C("yellow", 4))
    # Port spinning blades peeking at north
    c.line(46, 45, 51, 48, C("yellow", 4))
    c.line(47, 44, 51, 47, C("yellow", 5))
    c.line(54, 48, 58, 44, C("yellow", 3))
    c.set(51, 47, C("white", 6))

    # --- 3) Huge Ribbed Cream & Azure Dirigible Gasbag in 3/4 Top-Down View ---
    # Envelope spans x=12..113, y=3..41.
    # Spine runs along y_spine(x) = 12 + curve toward nose/tail so top dorsal plane (y=3..12)
    # and front curved flank (y=13..41) both read with unmistakable 3D volume.
    cx_env = 62.5
    rx_env = 50.5
    for x in range(12, 114):
        nx = (x - cx_env) / rx_env
        if abs(nx) > 1.0:
            continue
        # Asymmetric blimp profile: fuller forward, sleek tapered tail
        taper = math.sqrt(max(0.0, 1.0 - nx * nx))
        if nx > 0.2:
            taper *= 1.0 - 0.14 * ((nx - 0.2) / 0.8) ** 1.4
        half_h = 18.8 * taper
        cy_x = 22.2 + 1.2 * (nx * nx)
        y_top = int(round(cy_x - half_h))
        y_bot = int(round(cy_x + half_h))
        if y_bot <= y_top:
            continue

        # 3/4 dorsal spine position (~28% down from top edge)
        y_spine = y_top + max(1, int(round((y_bot - y_top) * 0.27)))

        for y in range(y_top, y_bot + 1):
            rel = (y - y_top) / max(1, (y_bot - y_top))
            # Material-tinted outline
            if y == y_top:
                c.set(x, y, C("cream", 1) if nx < 0.35 else C("cream", 0))
                continue
            if y == y_bot:
                c.set(x, y, C("ink", 1))
                continue

            # Dorsal brass spine catwalk ridge (2px wide)
            if y in (y_spine, y_spine + 1) and abs(nx) < 0.88:
                c.set(x, y, C("yellow", 4 if y == y_spine else 2))
                continue

            # Royal azure heraldic band along mid-flank (rel 0.48..0.68)
            if 0.46 <= rel <= 0.69:
                if rel < 0.49 or rel > 0.66:
                    # Gold pinstripe border
                    c.set(x, y, C("yellow", 4 if nx < 0.25 else 3))
                else:
                    # Azure fabric shaded left-top to right-bottom
                    b_idx = 5 if (rel < 0.54 and nx < -0.05) else (4 if rel < 0.59 and nx < 0.4 else (3 if rel < 0.64 else 2))
                    c.set(x, y, C("blue", b_idx))
                continue

            # Longitudinal gore seam lines for rich airship fabric panels
            if abs(rel - 0.14) < 0.025:
                c.set(x, y, C("cream", 4 if nx < 0.2 else 3))
                continue
            if abs(rel - 0.82) < 0.025:
                c.set(x, y, C("cream", 1))
                continue

            # Cream gasbag shading: sunlit top-left dorsal lobe -> warm mid -> shadowed underside
            light_bias = -0.14 * nx
            v = rel - light_bias
            if v < 0.18:
                col = C("cream", 6)
            elif v < 0.36:
                col = C("cream", 5)
            elif v < 0.74:
                col = C("cream", 4)
            elif v < 0.86:
                col = C("cream", 3)
            elif v < 0.94:
                col = C("cream", 2)
            else:
                col = C("cream", 1)
            c.set(x, y, col)

    # 7 Curved 3D Meridian Brass Harness Straps wrapping over top dorsal plane & down flank
    rib_xs = [25, 37, 49, 62, 75, 87, 99]
    for rx0 in rib_xs:
        nx = (rx0 - cx_env) / rx_env
        taper = math.sqrt(max(0.0, 1.0 - nx * nx))
        if nx > 0.2:
            taper *= 1.0 - 0.14 * ((nx - 0.2) / 0.8) ** 1.4
        half_h = 18.8 * taper
        cy_x = 22.2 + 1.2 * (nx * nx)
        y_top = int(round(cy_x - half_h))
        y_bot = int(round(cy_x + half_h))
        for y in range(y_top + 1, y_bot):
            rel = (y - y_top) / max(1, (y_bot - y_top))
            # 3D elliptical arc offset: curves inward/left over dorsal crown, forward on mid-belly
            arc = int(round(-3.2 * math.sin(rel * math.pi)))
            px_x = rx0 + arc
            if c.get_a(px_x, y) == 255:
                hi = C("yellow", 5 if rel < 0.35 else (4 if rel < 0.72 else 2))
                sh = C("yellow", 2 if rel < 0.45 else 1)
                c.set(px_x, y, hi)
                if c.get_a(px_x + 1, y) == 255:
                    c.set(px_x + 1, y, sh)
                # Brass buckle plate on azure stripe
                if abs(rel - 0.57) < 0.04:
                    c.set(px_x - 1, y, C("yellow", 3))
                    c.set(px_x, y, C("white", 6))

    # Golden Winged-Sun Emblem centered on azure midship band (x=54..61, y=22..27)
    c.ellipse_fill(56.5, 24.5, 2.2, 2.2, C("yellow", 5))
    c.set(56, 24, C("white", 6))
    for dx in range(3, 7):
        c.set(56 - dx, 24 - (dx // 3), C("yellow", 4))
        c.set(57 + dx, 24 - (dx // 3), C("yellow", 4))
        c.set(56 - dx, 25, C("yellow", 3))
        c.set(57 + dx, 25, C("yellow", 3))

    # Gilded Brass Nose Cone (x=8..19, y=16..28) with 3D collar ring
    c.poly_fill([(8, 22), (17, 16), (19, 17), (19, 28), (17, 28), (8, 23)], C("yellow", 0))
    c.poly_fill([(10, 22), (17, 17), (18, 18), (18, 27), (17, 27), (10, 23)], C("yellow", 3))
    c.line(11, 21, 17, 18, C("yellow", 5))
    c.line(12, 22, 17, 19, C("white", 6))
    c.line(11, 23, 17, 26, C("orange", 2))
    c.vline(18, 17, 27, C("yellow", 4))
    c.hline(6, 9, 22, C("yellow", 4))
    c.hline(6, 9, 23, C("yellow", 1))

    # Brass Belly Keel Gondola Beam under gasbag (x=24..98, y=39..42)
    for x in range(25, 98):
        if c.get_a(x, 38) == 255 or (34 <= x <= 90):
            c.set(x, 39, C("yellow", 4))
            c.set(x, 40, C("yellow", 2))
            c.set(x, 41, C("yellow", 0))
            if x % 6 == 0:
                c.set(x, 39, C("white", 6))

    # Tail Vertical Rudder & Near 3/4 Horizontal Stabilizer Fin (x=99..124, y=8..35)
    # Dorsal vertical fin
    c.poly_fill([(103, 17), (118, 7), (124, 9), (122, 23), (108, 23)], C("wood", 0))
    c.poly_fill([(104, 17), (118, 8), (123, 10), (121, 22), (108, 22)], C("cream", 4))
    c.poly_fill([(108, 15), (119, 9), (122, 10), (121, 15)], C("blue", 4))
    c.line(104, 17, 118, 8, C("yellow", 4))
    c.line(112, 13, 113, 22, C("yellow", 2))
    c.line(118, 9, 118, 22, C("yellow", 2))
    # Near starboard horizontal fin showing wide sunlit 3/4 TOP PLANE (y=23..32)
    c.poly_fill([(97, 25), (113, 22), (125, 26), (118, 33), (99, 30)], C("wood", 0))
    c.poly_fill([(98, 25), (113, 23), (124, 26), (117, 31), (99, 28)], C("cream", 5))
    c.poly_fill([(103, 25), (114, 24), (121, 26), (115, 29)], C("blue", 4))
    # Front 2px fin thickness edge
    c.line(99, 29, 117, 32, C("yellow", 3))
    c.line(117, 32, 124, 27, C("yellow", 2))

    # --- 4) Suspension Ropes & Heavy Aether Struts (y=41..55, open sky between!) ---
    # Far-rail suspension cables (landing on north bulwark y=50)
    far_ropes = [(27, 40, 24, 52), (39, 41, 36, 50), (51, 41, 49, 49), (75, 41, 74, 49), (87, 40, 88, 48)]
    for x0, y0, x1, y1 in far_ropes:
        c.line(x0, y0, x1, y1, C("wood", 2))

    # Heavy twin timber/brass V-struts & glowing aether feed pipes
    for sx in (43, 69):
        c.line(sx, 41, sx - 2, 54, C("wood", 0))
        c.line(sx + 1, 41, sx - 1, 54, C("yellow", 3))
        c.line(sx + 2, 41, sx, 54, C("wood", 1))
    # Glowing aether conduit pipe into central crystal core
    c.line(57, 41, 57, 53, C("blue", 1))
    c.line(56, 41, 56, 53, C("glass", 5))

    # --- 5) Wooden Ship Hull with Wide 3/4 Planked Upper Deck (x=2..121, y=43..84) ---
    # Bowsprit spar extending forward-left (x=2..17, y=54..60)
    c.line(2, 55, 17, 58, C("wood", 0))
    c.line(3, 54, 17, 57, C("cedar", 5))
    c.line(2, 56, 17, 59, C("wood", 2))
    c.hline(2, 5, 54, C("yellow", 5))
    c.line(6, 56, 16, 67, C("straw", 2))  # bobstay rigging rope

    # Compute hull deck top-plane bounds per X (x=13..116)
    deck_top: dict[int, int] = {}
    deck_bot: dict[int, int] = {}
    hull_bot: dict[int, int] = {}
    for x in range(13, 117):
        if x < 34:
            t = (x - 13) / 21.0
            s = t ** 0.72
            yt = int(round(58 - 9.0 * s))
            yb = int(round(59 + 8.0 * s))
            hb = int(round(68 + 15.0 * (t ** 0.8)))
        elif x <= 92:
            yt = 49
            yb = 67
            hb = 83
        else:
            t = (x - 92) / 24.0
            yt = int(round(49 - 1.5 * t + 3.5 * (t * t)))
            yb = int(round(67 - 3.5 * (t ** 1.3)))
            hb = int(round(83 - 9.0 * (t ** 1.4)))
        deck_top[x] = yt
        deck_bot[x] = yb
        hull_bot[x] = hb

    # Fill 3/4 Planked Upper Deck (clear top plane ~18px tall!)
    for x in range(13, 117):
        yt = deck_top[x]
        yb = deck_bot[x]
        for y in range(yt, yb + 1):
            if y == yt:
                c.set(x, y, C("wood", 0))
            elif y == yt + 1:
                # Far (north) cap rail in sunlit brass/cedar
                c.set(x, y, C("yellow", 4) if x % 5 == 0 else C("cedar", 5))
            elif y == yt + 2:
                # Far inner bulwark shadow wall
                c.set(x, y, C("wood", 2))
            elif y >= yb - 1:
                # Near (south) raised cap rail (drawn brighter after hull flank)
                c.set(x, y, C("cedar", 5))
            else:
                # Horizontal deck planking with seams & staggered butt joints
                plank_row = (y - 51) % 3
                if plank_row == 0:
                    c.set(x, y, C("wood", 3))
                else:
                    joint = ((x + (y // 3) * 11) % 19 == 0)
                    if joint:
                        c.set(x, y, C("wood", 2))
                    else:
                        shade = 5 if (x < 75 and plank_row == 1) else 4
                        c.set(x, y, C("cedar", shade))

    # Raised Forecastle Deck at Bow (x=14..29) with Brass Capstan & Coiled Rope
    for x in range(15, 29):
        yt = deck_top[x] + 1
        yb = deck_bot[x] - 1
        for y in range(yt + 1, yb):
            c.set(x, y, C("floorwood", 4 if (y % 2 == 0) else 5))
    c.vline(29, deck_top[29] + 2, deck_bot[29] - 2, C("wood", 1))
    # Brass capstan at (22..25, 56..60)
    c.rect(22, 56, 25, 59, C("yellow", 2))
    c.rect(22, 56, 24, 58, C("yellow", 4))
    c.set(23, 56, C("white", 6))
    # Coiled rope at (26..28, 60..62)
    c.rect(26, 60, 28, 62, C("straw", 4))
    c.set(27, 61, C("straw", 2))

    # Raised Stern Quarterdeck & Aft Cabin (x=86..115, y=43..64)
    # Cabin 3/4 Roof Top Plane (x=88..114, y=43..52 -> 10px deep roof plane!)
    c.poly_fill([(88, 45), (112, 43), (115, 50), (90, 52)], C("wood", 0))
    c.poly_fill([(89, 46), (111, 44), (114, 50), (90, 51)], C("blue", 3))
    c.hline(90, 111, 45, C("blue", 4))
    c.hline(90, 112, 46, C("blue", 4))
    # Brass roof balustrade rail around stern cabin roof
    c.line(89, 45, 112, 43, C("yellow", 4))
    c.line(90, 51, 114, 50, C("yellow", 4))
    # Glowing skylight hatch on cabin 3/4 roof (x=97..105, y=46..49)
    c.rect(97, 46, 105, 49, C("yellow", 2))
    c.rect(98, 47, 104, 48, C("glass", 5))
    c.hline(98, 101, 47, C("white", 6))

    # Cabin Front Bulkhead (x=87..91, y=51..63) & Side Wall (x=91..114, y=51..63)
    c.rect(88, 52, 114, 63, C("wood", 2))
    c.rect(88, 52, 91, 63, C("wood", 3))  # front wall with Cabin Door
    c.rect(89, 55, 91, 62, C("darkwood", 2))
    c.set(90, 58, C("yellow", 4))
    c.rect(92, 52, 113, 62, C("cedar", 3))
    c.hline(92, 113, 52, C("wood", 1))
    # Three warm-lit arched brass cabin windows on side wall
    for wx in (95, 101, 107):
        c.rect(wx, 54, wx + 3, 59, C("yellow", 2))
        c.rect(wx + 1, 55, wx + 2, 58, C("yellow", 5))
        c.set(wx + 1, 55, C("white", 6))
        c.set(wx + 2, 58, C("orange", 4))

    # Wooden Ship's Helm Wheel on Quarterdeck in front of Cabin (x=81..86, y=49..58)
    c.rect(83, 54, 85, 59, C("wood", 1))  # binnacle stand
    c.set(84, 54, C("yellow", 4))
    # Wheel rim & spokes
    c.ellipse_fill(82.5, 53.5, 2.6, 3.6, C("wood", 0))
    c.ellipse_fill(82.5, 53.5, 1.7, 2.6, C("cedar", 4))
    c.set(82, 53, C("yellow", 5))
    c.set(82, 49, C("yellow", 4))
    c.set(82, 58, C("yellow", 3))
    c.set(79, 53, C("yellow", 4))

    # Central Glowing Aether Crystal Core on Midship Deck (x=49..64, y=52..63)
    # Cast cyan glow on surrounding deck planks
    c.ellipse_fill(56.5, 58, 9.5, 5.5, C("blue", 4))
    c.ellipse_fill(56.5, 57.5, 7.5, 4.5, C("yellow", 1))
    c.ellipse_fill(56.5, 57.5, 6.5, 3.8, C("yellow", 4))  # brass octagonal housing
    # Faceted glowing sky-crystal prism jutting out of core
    c.poly_fill([(52, 58), (55, 51), (59, 51), (62, 57), (59, 61), (54, 61)], C("blue", 1))
    c.poly_fill([(53, 58), (55, 52), (58, 52), (61, 57), (58, 60), (54, 60)], C("glass", 4))
    c.poly_fill([(54, 57), (55, 53), (58, 53), (59, 57), (57, 59)], C("glass", 6))
    c.poly_fill([(55, 54), (57, 54), (57, 57), (55, 57)], C("white", 6))
    c.set(59, 56, C("teal", 5))
    c.set(54, 59, C("teal", 4))

    # --- 6) Curved 3/4 Wooden Hull Flank Below Near Bulwark Rail ---
    for x in range(13, 117):
        yb = deck_bot[x]
        hb = hull_bot[x]
        # Crisp Near (South) Bulwark Rail separating deck top plane from vertical hull side
        c.set(x, yb - 2, C("wood", 1))
        c.set(x, yb - 1, C("yellow", 4) if x % 6 == 0 else C("cedar", 6))
        c.set(x, yb, C("wood", 1))
        for y in range(yb + 1, hb + 1):
            rel = (y - yb) / max(1, (hb - yb))
            if y == hb or x in (13, 116):
                c.set(x, y, C("wood", 0))
            elif rel < 0.22:
                # Decorative gilded rub-strake wale
                c.set(x, y, C("yellow", 4 if x < 80 else 3))
            elif rel < 0.48:
                c.set(x, y, C("wood", 5 if (y % 3 != 0 and x < 85) else 3))
            elif rel < 0.76:
                c.set(x, y, C("wood", 3 if (y % 3 != 0) else 2))
            else:
                c.set(x, y, C("wood", 1))

    # Near-rail suspension ropes (drawn OVER deck edge to land on near rail y=65..66!)
    near_ropes = [(26, 40, 22, 63), (38, 41, 35, 65), (50, 41, 47, 65), (63, 41, 65, 65), (76, 41, 78, 65), (88, 40, 92, 64)]
    for x0, y0, x1, y1 in near_ropes:
        c.line(x0, y0, x1, y1, C("straw", 3))

    # Gilded Bow Figurehead Scroll (x=11..20, y=59..68)
    c.line(11, 60, 17, 65, C("yellow", 5))
    c.line(12, 61, 19, 67, C("yellow", 3))
    c.set(11, 59, C("white", 6))

    # Brass Portholes along hull flank
    for px_x in (29, 52, 82, 96, 105):
        py = deck_bot[px_x] + 5
        if py + 3 < hull_bot[px_x]:
            c.rect(px_x, py, px_x + 3, py + 3, C("yellow", 2))
            c.set(px_x + 1, py, C("yellow", 5))
            c.rect(px_x + 1, py + 1, px_x + 2, py + 2, C("glass", 5))
            c.set(px_x + 1, py + 1, C("white", 6))

    # Stern Brass Aether Exhaust Thruster (x=113..123, y=64..73)
    c.rect(113, 65, 118, 72, C("yellow", 0))
    c.rect(114, 66, 118, 71, C("yellow", 3))
    c.hline(114, 118, 66, C("yellow", 5))
    c.poly_fill([(118, 66), (123, 65), (124, 68), (123, 72), (118, 71)], C("glass", 4))
    c.poly_fill([(118, 67), (122, 67), (122, 70), (118, 70)], C("glass", 6))
    c.hline(118, 120, 68, C("white", 6))

    # --- 7) Twin Brass Side Propellers on Outrigger Pods (x=37..49 & x=64..76, y=68..84) ---
    for ox in (38, 65):
        # Outrigger timber/iron bracket bolted to hull
        c.rect(ox + 2, 67, ox + 7, 73, C("wood", 0))
        c.rect(ox + 3, 68, ox + 6, 72, C("steel", 3))
        # Cylindrical brass engine nacelle (3/4 view)
        c.rect(ox, 72, ox + 9, 79, C("yellow", 0))
        c.rect(ox + 1, 73, ox + 8, 78, C("yellow", 3))
        c.hline(ox + 1, ox + 8, 73, C("yellow", 5))
        c.hline(ox + 1, ox + 8, 74, C("yellow", 4))
        c.hline(ox + 1, ox + 8, 78, C("orange", 2))
        # Glowing blue aether vent slot on nacelle
        c.hline(ox + 4, ox + 7, 75, C("teal", 5))
        c.set(ox + 5, 75, C("white", 6))
        # 3-blade Brass Propeller at front of nacelle (ox-3 .. ox+4, y=69..83)
        hx, hy = ox + 1, 75
        # Upper-left blade
        c.line(hx, hy, hx - 3, hy - 6, C("yellow", 0))
        c.line(hx, hy - 1, hx - 2, hy - 6, C("yellow", 5))
        # Lower-left blade
        c.line(hx, hy, hx - 3, hy + 7, C("yellow", 0))
        c.line(hx - 1, hy + 1, hx - 2, hy + 7, C("yellow", 4))
        # Right-swept 3rd blade
        c.line(hx + 1, hy, hx + 5, hy + 5, C("yellow", 0))
        c.line(hx + 1, hy + 1, hx + 4, hy + 5, C("yellow", 4))
        # Propeller spinner cone
        c.rect(hx - 1, hy - 1, hx + 1, hy + 1, C("yellow", 5))
        c.set(hx, hy, C("white", 6))

    return c.save("si-ogv2-airship.png")


# =============================================================================
# 2. si-ogv2-cart.png (32x32, 2x2)
# =============================================================================
def gen_cart() -> Path:
    c = Canvas(32, 32)

    # 1) Opaque Ground Shadow (y=25..30, x=3..29)
    c.ellipse_fill(17.5, 28, 12.0, 2.6, C("pavement", 0))
    c.ellipse_fill(17.5, 28, 10.2, 1.9, C("asphalt", 0))
    c.hline(3, 9, 24, C("pavement", 0))

    # 2) Far-side Wheel peeking under left/front undercarriage (x=8..15, y=19..26)
    c.ellipse_fill(11.5, 22.5, 3.6, 3.6, C("wood", 0))
    c.ellipse_fill(11.5, 22.5, 2.5, 2.5, C("wood", 2))
    c.set(11, 22, C("yellow", 3))

    # 3) Pulling Shafts extending forward-left in 3/4 view (x=1..8, y=14..22)
    # Far shaft (upper)
    c.line(2, 15, 8, 14, C("wood", 0))
    c.line(2, 16, 8, 15, C("cedar", 4))
    c.set(2, 15, C("yellow", 4))  # brass tip ring
    # Crossbar
    c.line(4, 16, 4, 20, C("wood", 2))
    # Near shaft (lower, brighter)
    c.line(1, 20, 8, 18, C("wood", 0))
    c.line(1, 21, 8, 19, C("cedar", 5))
    c.line(1, 22, 8, 20, C("wood", 2))
    c.rect(1, 20, 2, 21, C("yellow", 5))  # brass hitch cap

    # 4) Open Timber Cart Bed in True 3/4 Top-Down View (x=6..29, y=5..21)
    # Far (north) rim & interior floor visible from above (y=6..15 -> 9px top plane!)
    c.poly_fill([(8, 6), (29, 6), (28, 15), (6, 15)], C("wood", 0))
    # Far rail cap (y=7)
    c.hline(9, 28, 7, C("cedar", 4))
    c.set(8, 7, C("yellow", 4))
    c.set(28, 7, C("yellow", 4))
    # Interior bed planks (y=8..14)
    c.poly_fill([(8, 8), (28, 8), (27, 14), (7, 14)], C("wood", 2))
    c.hline(8, 27, 10, C("wood", 3))
    c.hline(7, 27, 12, C("wood", 3))

    # --- Cargo Item A: Glowing Blue Sky-Crystals (left/center of open bed, x=8..18, y=2..14) ---
    # Tall main crystal prism
    c.poly_fill([(11, 13), (10, 5), (13, 2), (16, 5), (15, 13)], C("blue", 0))
    c.poly_fill([(12, 13), (11, 5), (13, 3), (15, 5), (14, 13)], C("glass", 4))
    c.poly_fill([(12, 11), (11, 5), (13, 3), (13, 11)], C("glass", 6))
    c.vline(13, 3, 7, C("white", 6))
    c.vline(14, 6, 12, C("teal", 4))
    # Left angled secondary shard
    c.poly_fill([(8, 13), (7, 8), (9, 6), (11, 9), (11, 13)], C("blue", 1))
    c.poly_fill([(9, 13), (8, 8), (9, 7), (10, 9), (10, 13)], C("glass", 5))
    c.set(9, 7, C("white", 6))
    # Right crystal cluster shard
    c.poly_fill([(15, 14), (15, 8), (17, 6), (19, 9), (18, 14)], C("blue", 1))
    c.poly_fill([(16, 13), (16, 8), (17, 7), (18, 9), (17, 13)], C("teal", 5))
    c.set(17, 7, C("white", 6))

    # --- Cargo Item B: Tied Cloth Parcels (right side of open bed, x=18..27, y=5..14) ---
    # Upper cream canvas parcel
    c.rect(19, 5, 26, 11, C("cream", 0))
    c.rect(20, 6, 25, 10, C("cream", 5))
    c.hline(20, 25, 6, C("cream", 6))
    c.hline(20, 25, 10, C("cream", 3))
    c.vline(25, 7, 10, C("cream", 3))
    # Criss-cross twine rope + knot on parcel
    c.vline(22, 6, 10, C("orange", 2))
    c.hline(20, 25, 8, C("straw", 2))
    c.set(22, 8, C("yellow", 4))
    # Tucked lower azure cloth roll at front-right of bed
    c.rect(20, 11, 27, 14, C("blue", 1))
    c.rect(21, 11, 26, 13, C("blue", 4))
    c.hline(21, 25, 11, C("blue", 5))
    c.vline(24, 11, 13, C("yellow", 4))

    # 5) Near (South) Wooden Side-Board & Brass Trim (x=6..28, y=14..21)
    c.rect(6, 14, 28, 21, C("wood", 0))
    # Top rail bevel of near side-board
    c.hline(7, 27, 14, C("cedar", 6))
    # Planked side face (y=15..20)
    c.rect(7, 15, 27, 17, C("cedar", 4))
    c.hline(7, 27, 17, C("wood", 1))
    c.rect(7, 18, 27, 20, C("wood", 4))
    # Brass corner brackets & vertical stake straps
    for bx in (6, 27):
        c.rect(bx, 14, bx + 1, 16, C("yellow", 4))
        c.set(bx, 14, C("white", 6))
        c.rect(bx, 19, bx + 1, 20, C("yellow", 3))
    for sx in (13, 21):
        c.vline(sx, 15, 20, C("yellow", 2))
        c.set(sx, 15, C("yellow", 5))

    # 6) Prominent Spoked Wooden Wheel with 3D Depth Band (x=14..25, y=17..28)
    # 2px dark iron/wood 3D tire depth on left/bottom
    c.ellipse_fill(18.8, 23.2, 5.2, 5.2, C("steel", 0))
    c.ellipse_fill(19.6, 22.8, 5.0, 5.0, C("wood", 0))
    # Wooden felloe rim
    c.ellipse_fill(19.6, 22.8, 4.1, 4.1, C("cedar", 4))
    c.ellipse_fill(19.3, 22.5, 3.8, 3.8, C("cedar", 5))
    # Cut out inner spoke window to dark undercarriage shadow
    c.ellipse_fill(19.6, 22.8, 2.7, 2.7, C("asphalt", 0))
    # Crisp 8-way wooden spokes
    cx_w, cy_w = 20, 23
    for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2), (2, -2), (-2, 2), (2, 2), (-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)]:
        c.set(cx_w + dx, cy_w + dy, C("cedar", 4 if dy <= 0 else 2))
    # Gleaming brass axle hubcap
    c.rect(cx_w - 1, cy_w - 1, cx_w + 1, cy_w + 1, C("yellow", 3))
    c.set(cx_w - 1, cy_w - 1, C("yellow", 5))
    c.set(cx_w, cy_w, C("white", 6))

    return c.save("si-ogv2-cart.png")


# =============================================================================
# 3. si-ogv2-stall.png (48x48, 3x3)
# =============================================================================
def gen_stall() -> Path:
    c = Canvas(48, 48)

    # 1) Opaque Ground Shadow (y=41..46, x=1..47)
    c.rect(4, 42, 45, 45, C("asphalt", 0))
    c.hline(5, 44, 46, C("pavement", 0))
    c.hline(2, 46, 43, C("asphalt", 0))
    c.vline(46, 39, 44, C("pavement", 0))

    # 2) Back Timber Posts & Shadowed Bazaar Interior (x=7..40, y=18..30)
    c.rect(8, 18, 39, 29, C("ink", 0))
    c.rect(10, 19, 37, 28, C("navy", 0))
    # Draped royal-blue cloth backdrop with gold trim
    c.rect(12, 20, 35, 27, C("blue", 1))
    c.hline(12, 35, 21, C("yellow", 2))
    # Hanging brass bazaar lantern & back shelf glints
    c.vline(24, 19, 21, C("yellow", 3))
    c.rect(23, 21, 25, 24, C("yellow", 4))
    c.set(24, 22, C("white", 6))

    # Front left & right sturdy turned cedar canopy posts (x=6..8 & x=39..41, y=18..31)
    for px_x in (6, 39):
        c.rect(px_x, 18, px_x + 2, 30, C("wood", 0))
        c.vline(px_x, 19, 29, C("cedar", 4))
        c.vline(px_x + 1, 19, 29, C("cedar", 2))
        c.hline(px_x, px_x + 2, 23, C("yellow", 3))  # brass post band

    # 3) Fluttering Pennants on Gilded Finials (top corners & festive bunting)
    # Left brass mast + fluttering sky pennant (x=4..10, y=1..6)
    c.vline(5, 1, 5, C("yellow", 4))
    c.set(5, 1, C("white", 6))
    c.poly_fill([(6, 1), (11, 2), (7, 4)], C("red", 4))
    c.set(7, 2, C("yellow", 5))
    # Right brass mast + fluttering pennant (x=42..47, y=1..6)
    c.vline(42, 1, 5, C("yellow", 4))
    c.set(42, 1, C("white", 6))
    c.poly_fill([(43, 1), (47, 2), (43, 4)], C("red", 4))
    c.set(44, 2, C("yellow", 5))

    # 4) Grand 3/4 Sloped Azure & Cream Draped Cloth Canopy Roof (y=4..21, x=3..44)
    # Gilded ridge bar at y=4..5 (x=5..42)
    c.rect(5, 4, 42, 5, C("yellow", 1))
    c.hline(6, 41, 4, C("yellow", 5))

    # Sloped 3/4 Canopy Top Surface (y=5..16 -> 12px deep roof plane!)
    # 7 alternating perspective stripes of Azure & Cream fanning slightly outward from ridge to eaves
    for y in range(5, 17):
        t = (y - 5) / 11.0
        xl = int(round(6 - 3.0 * t))
        xr = int(round(41 + 3.0 * t))
        c.set(xl - 1, y, C("blue", 0))
        c.set(xr + 1, y, C("blue", 0))
        span = max(1, xr - xl + 1)
        for x in range(xl, xr + 1):
            u = (x - xl) / span
            stripe = int(u * 7.0)
            if stripe > 6:
                stripe = 6
            in_u = (u * 7.0) - stripe
            # Subtle cloth sag curve in each stripe
            sag = 1 if (0.25 < in_u < 0.75 and y in (10, 15)) else 0
            is_azure = (stripe % 2 == 0)
            if is_azure:
                shade = 5 if (t < 0.35 and u < 0.55) else (4 if t < 0.72 else 3)
                if in_u < 0.12 or in_u > 0.88:
                    shade = max(2, shade - 1)
                c.set(x, y, C("blue", shade - sag if shade - sag >= 2 else 2))
            else:
                shade = 6 if (t < 0.35 and u < 0.55) else (5 if t < 0.75 else 4)
                if in_u < 0.12 or in_u > 0.88:
                    shade = max(3, shade - 1)
                c.set(x, y, C("cream", shade))

    # Gold braid cord separating roof slope from front scalloped valance (y=16)
    c.hline(3, 44, 16, C("yellow", 4))
    c.hline(4, 24, 16, C("yellow", 5))

    # Scalloped Front Valance (7 rounded lobes across x=3..44, y=17..21) + Gold Tassels!
    for s_idx in range(7):
        sx0 = 3 + s_idx * 6
        sx1 = sx0 + 5
        is_azure = (s_idx % 2 == 0)
        for x in range(sx0, sx1 + 1):
            dx_c = abs((x - sx0) - 2.5)
            bot_y = 20 if dx_c < 1.6 else (19 if dx_c < 2.3 else 18)
            for y in range(17, bot_y + 1):
                if y == bot_y:
                    c.set(x, y, C("blue", 1) if is_azure else C("cream", 2))
                else:
                    c.set(x, y, C("blue", 3 if y == 17 else 2) if is_azure else C("cream", 5 if y == 17 else 4))
        # Hanging Gold Tassel from bottom tip of each scallop!
        tx = sx0 + 2
        c.set(tx, 21, C("yellow", 5))
        c.set(tx + 1, 21, C("yellow", 3))
        c.set(tx, 22, C("orange", 3))

    # 5) Wide 3/4 Wooden Counter (x=6..41, y=27..42)
    # Counter 3/4 Top Plane (y=27..33 -> 7px deep tabletop!)
    c.rect(6, 27, 41, 33, C("wood", 0))
    c.rect(7, 28, 40, 32, C("cedar", 4))
    c.hline(7, 40, 28, C("cedar", 5))
    c.hline(7, 40, 30, C("cedar", 3))
    c.hline(7, 40, 32, C("cedar", 6))  # bright front lip of countertop

    # Counter Front Vertical Apron (y=33..42)
    c.rect(6, 33, 41, 42, C("wood", 0))
    c.rect(7, 34, 40, 41, C("wood", 3))
    # Recessed wooden side panels
    for px0, px1 in [(8, 16), (31, 39)]:
        c.rect(px0, 35, px1, 40, C("wood", 1))
        c.rect(px0 + 1, 36, px1 - 1, 39, C("cedar", 3))
        c.hline(px0 + 1, px1 - 1, 36, C("cedar", 4))
    # Ornate Azure & Gold Sky-Merchant Front Banner Cloth (x=18..29, y=33..41)
    c.rect(18, 33, 29, 40, C("blue", 0))
    c.rect(19, 33, 28, 39, C("blue", 3))
    c.vline(19, 33, 39, C("yellow", 4))
    c.vline(28, 33, 39, C("yellow", 3))
    c.hline(19, 28, 39, C("yellow", 4))
    # Golden sun/diamond crest on front cloth
    c.rect(22, 35, 25, 37, C("yellow", 4))
    c.rect(23, 35, 24, 36, C("white", 6))
    c.set(21, 36, C("yellow", 5))
    c.set(26, 36, C("yellow", 5))

    # --- Countertop Display Wares (4 distinct sky-bazaar items!) ---
    # (A) Glowing Sky-Crystal Shards on dark velvet pad (x=8..15, y=23..31)
    c.rect(8, 29, 15, 31, C("navy", 1))
    c.poly_fill([(10, 30), (9, 25), (11, 23), (13, 26), (13, 30)], C("blue", 1))
    c.poly_fill([(10, 29), (10, 25), (11, 24), (12, 26), (12, 29)], C("glass", 6))
    c.set(11, 24, C("white", 6))
    c.poly_fill([(12, 30), (13, 26), (15, 25), (15, 30)], C("teal", 4))
    c.set(14, 26, C("white", 6))

    # (B) Potion Flasks — ruby red & aether emerald bottles (x=17..24, y=24..31)
    # Ruby flask (x=17..20, y=25..30)
    c.rect(18, 24, 19, 25, C("straw", 4))  # cork
    c.rect(17, 26, 20, 30, C("red", 1))
    c.rect(18, 26, 19, 29, C("red", 4))
    c.set(18, 27, C("white", 6))
    # Teal aether flask (x=21..24, y=25..31)
    c.rect(22, 25, 23, 26, C("straw", 4))
    c.rect(21, 27, 24, 31, C("teal", 1))
    c.rect(22, 27, 23, 30, C("teal", 5))
    c.set(22, 28, C("white", 6))

    # (C) Rolled Sky-Maps / Parchment Scrolls with red ribbon (x=25..32, y=26..31)
    c.rect(25, 27, 31, 31, C("cream", 1))
    c.rect(26, 27, 31, 29, C("cream", 6))
    c.hline(26, 31, 30, C("cream", 4))
    c.vline(28, 27, 30, C("red", 4))  # red wax seal ribbon
    c.set(25, 28, C("wood", 2))       # spiral scroll end
    c.rect(27, 25, 32, 27, C("cream", 5))
    c.vline(29, 25, 27, C("blue", 4))

    # (D) Ornate Brass Astrolabe standing on right counter (x=33..39, y=22..31)
    c.hline(34, 38, 31, C("wood", 1))
    c.hline(35, 37, 30, C("yellow", 3))
    c.vline(36, 28, 30, C("yellow", 4))
    c.ellipse_fill(36, 25.5, 3.0, 3.0, C("yellow", 1))
    c.ellipse_fill(36, 25.5, 2.3, 2.3, C("yellow", 5))
    c.ellipse_fill(36, 25.5, 1.3, 1.3, C("navy", 1))
    c.line(34, 24, 38, 27, C("yellow", 4))
    c.set(36, 25, C("glass", 6))  # glowing core gem
    c.set(35, 23, C("white", 6))

    # 6) Side Cargo Crates in 3/4 Top-Down View (left barrel/box x=1..6, right crate x=40..46)
    # Left small wooden parcel crate (x=1..6, y=34..42)
    c.rect(1, 34, 6, 42, C("wood", 0))
    c.rect(2, 35, 5, 37, C("cedar", 5))  # 3/4 lid top plane
    c.hline(2, 5, 37, C("wood", 1))
    c.rect(2, 38, 5, 41, C("wood", 4))
    c.set(2, 35, C("yellow", 4))

    # Right sky-cargo crate with 3/4 top lid & brass corners (x=40..46, y=32..43)
    c.rect(40, 32, 46, 43, C("wood", 0))
    c.rect(41, 33, 45, 36, C("cedar", 5))  # 3/4 top plane
    c.hline(41, 45, 33, C("cedar", 6))
    c.hline(41, 45, 36, C("wood", 1))
    c.rect(41, 37, 45, 42, C("cedar", 3))
    c.line(41, 37, 45, 42, C("cedar", 4))  # diagonal crate brace
    c.set(41, 33, C("yellow", 4))
    c.set(45, 33, C("yellow", 4))
    # Tiny glowing crystal peeking on top of crate
    c.rect(42, 30, 44, 33, C("blue", 1))
    c.vline(43, 30, 33, C("glass", 6))
    c.set(43, 30, C("white", 6))

    return c.save("si-ogv2-stall.png")


# =============================================================================
# 4. si-ogv2-orrery.png (16x32, 1x2)
# =============================================================================
def gen_orrery() -> Path:
    c = Canvas(16, 32)

    # 1) Opaque Ground Shadow (y=28..31, x=2..14)
    c.ellipse_fill(8.5, 29.5, 5.8, 1.8, C("pavement", 0))
    c.ellipse_fill(8.2, 29.5, 4.6, 1.3, C("asphalt", 0))

    # 2) Turned Walnut & Marble 3/4 Column Pedestal Base (y=18..29, x=3..12)
    # Stepped Marble Plinth Base (y=25..29, x=3..12)
    c.rect(3, 25, 12, 29, C("stone", 0))
    # 3/4 Marble plinth top step (y=25..26)
    c.hline(4, 11, 25, C("white", 5))
    c.hline(4, 8, 25, C("white", 6))
    c.hline(4, 11, 26, C("white", 3))
    # Walnut & brass lower base molding (y=27..28)
    c.hline(4, 11, 27, C("darkwood", 3))
    c.hline(4, 11, 28, C("darkwood", 1))
    c.set(4, 28, C("yellow", 4))
    c.set(11, 28, C("yellow", 3))

    # Turned Walnut Column Shaft (y=20..25, x=5..10)
    c.rect(5, 20, 10, 25, C("darkwood", 0))
    c.vline(6, 20, 24, C("cedar", 4))     # sunlit left column highlight
    c.vline(7, 20, 24, C("wood", 4))
    c.vline(8, 20, 24, C("wood", 2))
    c.vline(9, 20, 24, C("darkwood", 2))
    # Brass waist ring at y=22
    c.hline(5, 10, 22, C("yellow", 2))
    c.hline(6, 8, 22, C("yellow", 5))

    # 3/4 Marble Column Capital Top Ledge (y=18..20, x=4..11)
    c.rect(4, 18, 11, 20, C("stone", 1))
    c.hline(5, 10, 18, C("white", 6))     # clear 3/4 marble top face!
    c.hline(5, 10, 19, C("white", 4))

    # Brass Cradle Yoke & Gear Collar (y=15..18, x=4..11)
    c.vline(7, 16, 18, C("yellow", 4))
    c.vline(8, 16, 18, C("yellow", 2))
    c.hline(6, 9, 17, C("yellow", 5))     # tiny brass gear wheel

    # 3) Concentric Gilded Brass Armillary/Orrery Rings (y=1..16, x=1..14)
    cx_o, cy_o = 7.5, 9.0
    # Outer brass meridian ring (rx=6.0, ry=6.5)
    for y in range(2, 17):
        for x in range(1, 15):
            dist = math.hypot((x - cx_o) / 6.0, (y - cy_o) / 6.5)
            if 0.78 <= dist <= 1.06:
                if dist > 0.96:
                    c.set(x, y, C("yellow", 0) if (x > 8 or y > 10) else C("yellow", 2))
                else:
                    c.set(x, y, C("yellow", 5) if (x + y < 16) else C("yellow", 3))

    # Top brass finial spire (x=7..8, y=0..2)
    c.set(7, 1, C("yellow", 5))
    c.set(8, 1, C("yellow", 2))

    # Inner brass orbital ring (rx=3.8, ry=3.8)
    for y in range(5, 14):
        for x in range(3, 13):
            dist = math.hypot(x - cx_o, y - cy_o)
            if 3.1 <= dist <= 4.1:
                c.set(x, y, C("yellow", 4) if (x <= 8 and y <= 9) else C("orange", 2))

    # Tilted 3/4 Ecliptic Brass Band crossing diagonally across rings
    c.line(2, 11, 13, 7, C("yellow", 2))
    c.line(2, 10, 13, 6, C("yellow", 5))

    # 4) Central Glowing Golden Sun Sphere (x=6..9, y=7..10)
    c.rect(6, 7, 9, 10, C("orange", 3))
    c.rect(6, 7, 8, 9, C("yellow", 5))
    c.set(7, 8, C("white", 6))
    c.set(6, 7, C("white", 6))

    # 5) Tiny Orbiting Azure & Pearl Planet Spheres
    # Azure sky-planet at upper-left orbit (x=2..4, y=5..7)
    c.rect(2, 5, 4, 7, C("blue", 1))
    c.rect(2, 5, 3, 6, C("blue", 4))
    c.set(2, 5, C("glass", 6))

    # Pearl moon/planet at lower-right orbit (x=11..13, y=10..12)
    c.rect(11, 10, 13, 12, C("coolwhite", 1))
    c.rect(11, 10, 12, 11, C("coolwhite", 5))
    c.set(11, 10, C("white", 6))

    # Tiny teal satellite on inner ring (x=4..5, y=12..13)
    c.rect(4, 12, 5, 13, C("teal", 3))
    c.set(4, 12, C("teal", 5))

    return c.save("si-ogv2-orrery.png")


# =============================================================================
# 5. si-ogv2-crop-wheat.png (16x16, 1x1)
# =============================================================================
def gen_crop_wheat() -> Path:
    c = Canvas(16, 16)

    # 1) Warm Tilled 3/4 Soil Patch at Base (y=11..15, x=1..14)
    c.ellipse_fill(7.5, 13.3, 6.6, 2.3, C("soil", 0))
    c.ellipse_fill(7.5, 13.0, 5.8, 1.9, C("soil", 2))
    # Two 3/4 tilled soil furrow ridges with warm sunlit clods
    c.hline(3, 12, 12, C("soil", 3))
    c.hline(4, 9, 12, C("soil", 4))
    c.hline(3, 11, 14, C("soil", 3))
    c.set(5, 14, C("soil", 4))
    c.set(9, 13, C("soil", 1))
    c.set(6, 13, C("soil", 1))

    # 2) Dense Golden Stalk Bundle & Base Shadow Pockets (y=5..13, x=2..13)
    # Deep interior cluster shadow so plump wheat heads pop in 3/4 relief
    c.poly_fill([(3, 12), (2, 6), (7, 3), (13, 5), (13, 12)], C("yellow", 0))
    c.poly_fill([(4, 12), (3, 7), (7, 4), (12, 6), (12, 12)], C("straw", 1))

    # Swaying golden stalks rooted into tilled soil (arching slightly right)
    stalks = [
        (4, 12, 3, 7),
        (5, 13, 5, 6),
        (7, 13, 7, 5),
        (8, 13, 9, 6),
        (10, 13, 11, 7),
        (11, 12, 13, 8),
    ]
    for x0, y0, x1, y1 in stalks:
        c.line(x0, y0, x1, y1, C("yellow", 2))
    # Sunlit front stalks & two warm olive-gold leaf blades near base
    c.line(5, 12, 5, 8, C("yellow", 3))
    c.line(8, 13, 8, 8, C("straw", 4))
    c.line(10, 12, 11, 9, C("yellow", 3))
    c.set(3, 11, C("moss", 3))
    c.set(4, 11, C("moss", 4))
    c.set(12, 11, C("moss", 3))

    # 3) Plump Drooping Golden Wheat Heads (2 depth tiers in 3/4 top-down view!)
    # Helper for one plump drooping ear of wheat arching slightly right
    def wheat_ear(ex: int, ey: int, bright: bool = True) -> None:
        # Outline / crevice shadow under ear
        c.rect(ex, ey, ex + 2, ey + 3, C("yellow", 1))
        c.set(ex + 3, ey + 2, C("orange", 2))
        # Plump grain kernels (2x3 + drooping tip)
        c.set(ex, ey, C("cream", 6) if bright else C("yellow", 4))
        c.set(ex + 1, ey, C("yellow", 5) if bright else C("yellow", 4))
        c.set(ex, ey + 1, C("yellow", 5) if bright else C("yellow", 3))
        c.set(ex + 1, ey + 1, C("yellow", 4))
        c.set(ex + 2, ey + 1, C("yellow", 5) if bright else C("yellow", 3))
        c.set(ex + 1, ey + 2, C("yellow", 3))
        c.set(ex + 2, ey + 2, C("yellow", 4))
        c.set(ex + 3, ey + 3, C("yellow", 3))  # drooping awn tip!
        # Golden awn whisker at top-right
        c.set(ex + 1, ey - 1, C("straw", 5) if bright else C("straw", 3))

    # Back/Upper Crown of Wheat Heads (y=1..5)
    wheat_ear(2, 3, bright=True)
    wheat_ear(6, 1, bright=True)
    wheat_ear(10, 2, bright=True)

    # Front/Mid Overlapping Tier of Plump Wheat Heads (y=5..9)
    wheat_ear(1, 7, bright=True)
    wheat_ear(5, 5, bright=True)
    wheat_ear(9, 6, bright=False)
    wheat_ear(11, 8, bright=False)

    # Extra crisp sunlit grain glints on crown
    c.set(6, 1, C("white", 6))
    c.set(2, 3, C("cream", 6))
    c.set(5, 5, C("cream", 6))

    return c.save("si-ogv2-crop-wheat.png")


# =============================================================================
# 6. gm-ogv2-wm-n-fireplace.png (48x64, 3x4)
# =============================================================================
def gen_fireplace() -> Path:
    c = Canvas(48, 64)

    # 1) Opaque Ground Shadow around Hearthstone Apron (y=58..63, x=2..46)
    c.rect(3, 60, 45, 62, C("ink", 0))
    c.hline(4, 44, 63, C("pavement", 0))
    c.vline(45, 56, 62, C("pavement", 0))
    c.vline(43, 24, 55, C("ink", 0))  # subtle right wall-projection shadow

    # 2) Upper Carved Dark-Stone Chimney Breast (x=6..41, y=1..22)
    c.rect(6, 1, 41, 22, C("kuro", 0))
    c.rect(7, 2, 40, 22, C("kuro", 2))
    # Top gothic cornice molding (y=1..3)
    c.hline(6, 41, 1, C("kuro", 0))
    c.hline(7, 40, 2, C("ibushi", 4))
    c.hline(7, 24, 2, C("ibushi", 5))
    c.hline(7, 40, 3, C("kuro", 1))
    # Ashlar dark-stone block courses & stepped side chamfers
    for by in (7, 12, 17):
        c.hline(7, 40, by, C("kuro", 1))
    for bx in (12, 35):
        c.vline(bx, 4, 21, C("kuro", 1))
    c.vline(7, 3, 21, C("ibushi", 3))   # left top-left lit stone edge
    c.vline(40, 3, 21, C("kuro", 1))

    # --- Ornate Gilded Crest Frame on Overmantel (x=14..33, y=3..20) ---
    # Gothic arched crest crown at y=3..4
    c.rect(20, 3, 27, 4, C("yellow", 1))
    c.hline(21, 26, 3, C("yellow", 5))
    c.set(23, 2, C("yellow", 5))
    c.set(24, 2, C("yellow", 3))
    # Outer baroque gold frame (x=14..33, y=4..20)
    c.rect(14, 4, 33, 20, C("yellow", 0))
    c.rect(15, 5, 32, 19, C("yellow", 3))
    c.hline(15, 31, 5, C("yellow", 5))
    c.vline(15, 5, 18, C("yellow", 5))
    c.hline(16, 32, 19, C("orange", 2))
    c.vline(32, 6, 19, C("orange", 2))
    # Corner gold rosettes
    for rx, ry in [(14, 4), (33, 4), (14, 20), (33, 20)]:
        c.set(rx, ry, C("yellow", 4))
    c.set(15, 5, C("white", 6))

    # Recessed Noble Gothic Heraldic Painting/Crest Inside Frame (x=17..30, y=7..17)
    c.rect(16, 6, 31, 18, C("kuro", 0))
    c.rect(17, 7, 30, 17, C("navy", 1))
    # Quartered crimson & midnight-blue heraldic shield (x=20..27, y=8..16)
    c.poly_fill([(20, 8), (27, 8), (27, 13), (23.5, 16.5), (20, 13)], C("yellow", 2))
    c.rect(21, 9, 23, 11, C("maple", 4))
    c.rect(24, 9, 26, 11, C("navy", 2))
    c.rect(21, 12, 23, 14, C("navy", 2))
    c.rect(24, 12, 26, 14, C("maple", 3))
    # Golden cross/fleur emblem in shield center
    c.vline(23, 9, 15, C("yellow", 4))
    c.hline(21, 26, 11, C("yellow", 5))
    c.set(23, 11, C("white", 6))

    # 3) Heavy 3/4 Projecting Stone Mantelpiece Ledge (x=2..45, y=22..32)
    # CRITICAL 3/4 TOP PLANE (y=22..27 -> 6px deep projecting stone slab!)
    c.poly_fill([(4, 22), (43, 22), (45, 27), (2, 27)], C("kuro", 0))
    c.poly_fill([(5, 23), (42, 23), (44, 26), (3, 26)], C("ibushi", 4))
    # Sunlit top-left slab highlights & stone joint lines on top plane
    c.hline(5, 34, 23, C("ibushi", 5))
    c.hline(4, 28, 24, C("ibushi", 5))
    c.hline(3, 44, 27, C("ibushi", 6))  # crisp front arris highlight of mantel slab!
    for jx in (14, 25, 35):
        c.line(jx, 23, jx + (1 if jx > 24 else -1), 26, C("kuro", 3))

    # --- Ornate Brass Candlesticks Sitting ON the 3/4 Mantelpiece Top Plane ---
    for cx_c in (8, 39):
        # Candlestick base resting squarely at y=24..25 inside top plane
        c.hline(cx_c - 2, cx_c + 2, 25, C("kuro", 1))
        c.hline(cx_c - 1, cx_c + 1, 24, C("yellow", 4))
        c.set(cx_c - 1, 24, C("yellow", 5))
        # Turned brass stem & drip pan (y=19..23)
        c.vline(cx_c, 19, 23, C("yellow", 4))
        c.vline(cx_c + 1, 20, 23, C("orange", 2))
        c.hline(cx_c - 2, cx_c + 2, 19, C("yellow", 4))  # branched/ornate drip cup
        c.set(cx_c - 2, 18, C("yellow", 5))
        c.set(cx_c + 2, 18, C("yellow", 3))
        # Cream wax taper (y=16..18)
        c.vline(cx_c, 16, 18, C("cream", 6))
        # Glowing candle flame (y=13..15)
        c.set(cx_c, 13, C("orange", 4))
        c.set(cx_c, 14, C("yellow", 5))
        c.set(cx_c + 1, 14, C("orange", 3))
        c.set(cx_c, 15, C("white", 6))

    # Small brass gothic chalice/urn centerpiece on mantel (x=22..25, y=20..25)
    c.hline(22, 25, 25, C("kuro", 1))
    c.rect(23, 21, 24, 24, C("yellow", 4))
    c.hline(22, 25, 21, C("yellow", 5))
    c.set(23, 21, C("white", 6))

    # Carved Mantel Front Molding, Gothic Frieze & Corbels (y=28..33, x=2..45)
    c.rect(2, 28, 45, 30, C("kuro", 0))
    c.hline(3, 44, 28, C("ibushi", 3))
    c.hline(3, 44, 29, C("kuro", 2))
    # Frieze band (y=30..33, x=4..43)
    c.rect(4, 30, 43, 33, C("kuro", 0))
    c.rect(5, 31, 42, 32, C("kuro", 2))
    # Carved gothic quatrefoil indentations across frieze + central keystone
    for fx in range(7, 40, 5):
        c.rect(fx, 31, fx + 2, 32, C("kuro", 1))
        c.set(fx, 31, C("ibushi", 3))
    c.rect(22, 30, 25, 33, C("ibushi", 4))
    c.rect(23, 31, 24, 32, C("ibushi", 5))

    # 4) Carved Dark-Stone Pilaster Jambs & Recessed Gothic Arched Hearth (y=33..54)
    c.rect(4, 33, 43, 54, C("kuro", 0))

    # Left Pilaster Jamb (x=5..12, y=34..54) & Right Pilaster Jamb (x=35..42, y=34..54)
    for jx0, jx1, is_left in [(5, 12, True), (35, 42, False)]:
        c.rect(jx0, 34, jx1, 53, C("kuro", 2))
        # Scrolled stone corbel bracket at top (y=34..37)
        c.rect(jx0, 34, jx1, 37, C("ibushi", 3 if is_left else 2))
        c.hline(jx0, jx1, 34, C("ibushi", 4))
        # Recessed gothic lancet flute panel on pilaster shaft (y=39..49)
        c.rect(jx0 + 2, 39, jx1 - 2, 49, C("kuro", 1))
        c.vline(jx0 + 1, 38, 50, C("ibushi", 4 if is_left else 3))
        c.vline(jx0, 34, 53, C("ibushi", 3 if is_left else 2))
        # Carved pilaster plinth base (y=51..54)
        c.rect(jx0, 51, jx1, 54, C("ibushi", 3))
        c.hline(jx0, jx1, 51, C("ibushi", 5 if is_left else 4))
        # Warm orange firelight bounce along inner stone chamfer facing the hearth!
        inner_x = jx1 if is_left else jx0
        c.vline(inner_x, 38, 53, C("brick", 3))
        c.vline(inner_x, 42, 51, C("orange", 2))

    # Recessed Gothic Tudor Arch & Sooted Firebrick Chamber (x=13..34, y=34..54)
    c.rect(13, 34, 34, 54, C("kuro", 0))
    # Deep fireback herringbone dark brick (x=14..33, y=36..53)
    for y in range(36, 54):
        for x in range(14, 34):
            dist_fire = math.hypot((x - 23.5) / 9.0, (y - 47.0) / 9.0)
            if dist_fire < 1.15:
                c.set(x, y, C("brick", 1 if (x + y) % 3 != 0 else 2))
            else:
                c.set(x, y, C("kuro", 1 if (x + y) % 4 == 0 else 0))

    # Carved Stone Gothic Arch Voussoirs across top of hearth opening (x=12..35, y=33..40)
    for x in range(12, 36):
        dx = abs(x - 23.5)
        arch_y = int(round(34 + (dx / 11.5) ** 2.0 * 5.0))
        for y in range(33, arch_y + 1):
            if y == arch_y:
                # Fire-warmed underside bevel of stone arch
                c.set(x, y, C("orange", 2) if dx < 6 else C("brick", 2))
            elif x % 4 == 0:
                c.set(x, y, C("kuro", 1))
            else:
                c.set(x, y, C("ibushi", 3 if x < 24 else 2))

    # --- Blazing Layered Amber-Orange Fire (x=16..31, y=37..51) ---
    # Outer crimson-red flame silhouette (organic multi-tongued gothic fire)
    c.poly_fill([(16, 51), (15, 45), (18, 40), (20, 43), (23, 36), (25, 37), (27, 42), (30, 39), (32, 45), (31, 51)], C("red", 2))
    c.poly_fill([(17, 51), (16, 45), (19, 41), (21, 44), (23, 37), (25, 38), (27, 43), (29, 40), (31, 46), (30, 51)], C("red", 3))
    # Mid amber-orange flames
    c.poly_fill([(18, 51), (17, 46), (19, 42), (21, 45), (23.5, 38), (26, 44), (29, 42), (30, 47), (29, 51)], C("orange", 3))
    c.poly_fill([(19, 51), (18, 47), (20, 43), (22, 45), (23.5, 40), (26, 45), (28, 43), (29, 48), (28, 51)], C("orange", 4))
    # Bright golden-yellow inner tongues
    c.poly_fill([(20, 51), (20, 45), (22, 46), (23.5, 41.5), (25, 46), (27, 45), (27, 51)], C("yellow", 4))
    c.poly_fill([(21, 50), (21, 46), (23.5, 43), (26, 46), (26, 50)], C("yellow", 5))
    # White-hot heart of the blaze + rising sparks!
    c.rect(22, 46, 25, 49, C("cream", 6))
    c.rect(23, 47, 24, 49, C("white", 6))
    c.set(20, 38, C("orange", 4))
    c.set(24, 35, C("yellow", 5))
    c.set(28, 37, C("orange", 3))
    c.set(17, 42, C("red", 4))

    # --- Charred Logs with Glowing Ember Cracks (x=15..32, y=49..53) ---
    # Crossed dark charred oak logs
    c.poly_fill([(15, 51), (25, 49), (26, 51), (16, 53)], C("darkwood", 0))
    c.poly_fill([(21, 49), (32, 51), (31, 53), (20, 51)], C("darkwood", 1))
    c.hline(17, 30, 52, C("kuro", 0))
    # Glowing ember fissures along the logs
    for ex, ey, ecol in [(18, 51, C("red", 4)), (20, 50, C("orange", 4)), (22, 51, C("yellow", 5)),
                         (24, 50, C("white", 6)), (26, 51, C("orange", 4)), (28, 51, C("red", 4)),
                         (23, 52, C("orange", 3)), (25, 52, C("yellow", 4))]:
        c.set(ex, ey, ecol)

    # --- Wrought-Iron Grate & Andirons in Front of Fire (x=14..33, y=46..55) ---
    # Left & right tall gothic wrought-iron andiron posts with brass/steel finials
    for ax in (15, 32):
        c.vline(ax, 46, 54, C("kuro", 0))
        c.vline(ax + (1 if ax == 15 else -1), 47, 54, C("steel", 2))
        c.set(ax, 45, C("yellow", 4))  # brass andiron finial!
    # Horizontal wrought-iron basket bars & vertical grate teeth
    c.hline(15, 32, 49, C("kuro", 1))
    c.hline(15, 32, 53, C("kuro", 0))
    for gx in range(17, 31, 3):
        c.vline(gx, 48, 53, C("kuro", 1))
        c.set(gx, 48, C("orange", 2))  # warm fire rim-glint on iron bar tip!

    # 5) Projecting 3/4 Stone Hearthstone Apron (x=2..44, y=54..60)
    # 3/4 Flagstone Apron Top Plane (y=54..58 -> 5px deep stone floor ledge!)
    c.poly_fill([(4, 54), (43, 54), (44, 58), (2, 58)], C("kuro", 0))
    for y in range(55, 59):
        for x in range(3, 44):
            # Warm golden-amber firelight pool cast onto center of stone hearth apron!
            dx_f = abs(x - 23.5)
            if dx_f < 6.5 and y <= 57:
                c.set(x, y, C("cream", 3) if y == 55 else C("stone", 4))
            elif dx_f < 11.5:
                c.set(x, y, C("stone", 3) if y < 58 else C("ibushi", 4))
            else:
                c.set(x, y, C("ibushi", 3 if x < 24 else 2))
    # Cut stone slab joints on hearth apron top plane
    for sx in (11, 19, 28, 36):
        c.vline(sx, 55, 58, C("kuro", 2))
    c.hline(3, 43, 58, C("ibushi", 5))  # sunlit/firelit front arris edge of apron!
    c.hline(17, 30, 58, C("cream", 4))

    # Front vertical 2px stone step riser of hearthstone apron (y=59..60)
    c.hline(2, 44, 59, C("kuro", 2))
    c.hline(17, 30, 59, C("stone", 2))
    c.hline(2, 44, 60, C("kuro", 0))

    # Tiny brass fire-poker resting on right hearthstone apron (x=37..42, y=55..57)
    c.line(37, 57, 42, 55, C("steel", 3))
    c.set(42, 55, C("yellow", 5))

    return c.save("gm-ogv2-wm-n-fireplace.png")


def main() -> None:
    paths = [
        gen_airship(),
        gen_cart(),
        gen_stall(),
        gen_orrery(),
        gen_crop_wheat(),
        gen_fireplace(),
    ]
    for p in paths:
        print(f"Generated {p.name}")


if __name__ == "__main__":
    main()
