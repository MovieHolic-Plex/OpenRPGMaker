#!/usr/bin/env python3
"""OGv2 Phase-6 Wave 06 (P6-06): Steampunk Steam Carriage, Sky-Skiff, Gaslamp, Steam Grate, Coal Cart & Kiosk.

Pure 1-Pass procedural pixel-art generator locked to harness/object-gen-v2/palettes/fable-city.json:
  1. sp-ogv2-steam-carriage-r.png     (80x48) - Victorian brass & mahogany horseless steam carriage (right 3/4)
  2. sp-ogv2-mini-airship-skiff.png   (80x64) - Moored Steampunk sky-skiff with stitched gasbag & propellers
  3. sp-ogv2-gaslamp-gauge-pillar.png (16x48) - Ornate Victorian cast-iron & brass double gaslamp with pressure dial
  4. sp-ogv2-steam-vent-manhole.png   (32x32) - Octagonal brass-rimmed iron steam exhaust grate with curling wisps
  5. sp-ogv2-coal-hopper-cart.png     (48x32) - Riveted dark-iron coal hopper cart with coal heap & brass shovel
  6. sp-ogv2-newsboy-kiosk-brass.png  (48x48) - Octagonal patinated copper-domed street telegraph & broadsheet kiosk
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

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "scifi-ogv2-phase6" / "pieces"

Color = tuple[int, int, int, int]
CLEAR: Color = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


P = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def dot(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.dot(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        ya = max(0, int(math.floor(cy - ry - 1)))
        yb = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        xa = max(0, int(math.floor(cx - rx - 1)))
        xb = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.px[x, y] = c

    def poly(self, pts: list[tuple[float, float]], c: Color) -> None:
        ys = [p[1] for p in pts]
        ya = max(0, int(math.floor(min(ys))))
        yb = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(ya, yb + 1):
            yc = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[i])))
                xb = min(self.w - 1, int(math.floor(xs[i + 1])))
                for x in range(xa, xb + 1):
                    self.px[x, y] = c


def draw_spoked_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    r: int,
    *,
    dark_back: bool = False,
) -> None:
    """Draw a Victorian iron-tired wooden & brass spoked wheel."""
    if dark_back:
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if (r - 1.4) ** 2 <= d2 <= (r + 0.45) ** 2:
                    cv.dot(x, y, P["kuro"][0] if y >= cy else P["kuro"][1])
                elif d2 < (r - 1.4) ** 2:
                    if x == cx or y == cy or abs(x - cx) == abs(y - cy):
                        cv.dot(x, y, P["wood"][1])
        cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, P["yellow"][1])
        return

    # Spokes first (cardinal + 45-degree diagonals)
    for step in range(-r + 1, r):
        sc = P["wood"][5] if step < 0 else P["wood"][3]
        cv.dot(cx + step, cy, sc)
        cv.dot(cx, cy + step, sc)
    diag = int(round((r - 1) * 0.7))
    for step in range(-diag, diag + 1):
        cv.dot(cx + step, cy + step, P["wood"][4])
        cv.dot(cx + step, cy - step, P["wood"][4])

    # Outer iron tire + inner mahogany/brass felloe rim
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = math.hypot(x - cx, y - cy)
            if r - 0.85 <= d <= r + 0.45:
                if x < cx and y < cy:
                    cv.dot(x, y, P["kuro"][3])
                elif y > cy + 1:
                    cv.dot(x, y, P["kuro"][0])
                else:
                    cv.dot(x, y, P["kuro"][1])
            elif r - 1.85 <= d < r - 0.85:
                cv.dot(x, y, P["yellow"][3] if (x + y < cx + cy) else P["wood"][4])

    # Brass hubcap
    cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, P["yellow"][2])
    cv.dot(cx - 1, cy - 1, P["yellow"][4])
    cv.dot(cx, cy, P["yellow"][5])
    cv.dot(cx + 1, cy + 1, P["yellow"][1])


# =============================================================================
# 1. sp-ogv2-steam-carriage-r.png (80x48, 5x3 tiles)
# =============================================================================
def gen_steam_carriage_r() -> Canvas:
    cv = Canvas(80, 48)

    # 1) Ground contact shadow (3/4 bottom-right offset, strictly opaque)
    cv.ellipse(41, 42, 34, 4.2, P["pavement"][0])
    cv.ellipse(42, 42, 29, 3.0, P["asphalt"][0])
    cv.ellipse(27, 43, 8.5, 2.2, P["asphalt"][0])
    cv.ellipse(61, 43, 7.5, 2.2, P["asphalt"][0])

    # 2) Far-side (north) wheels & undercarriage axle peeking in 3/4 perspective
    draw_spoked_wheel(cv, 23, 33, 6, dark_back=True)
    draw_spoked_wheel(cv, 57, 34, 5, dark_back=True)
    # Undercarriage cast-iron steam piston & leaf springs
    cv.rect(20, 34, 62, 37, P["kuro"][1])
    cv.hline(25, 55, 36, P["kuro"][2])
    cv.rect(31, 35, 42, 38, P["steel"][1])
    cv.hline(32, 41, 36, P["orange"][2])  # horizontal copper steam cylinder
    cv.hline(42, 52, 36, P["steel"][4])   # gleaming piston rod

    # 3) Far-side brass stanchions & interior carriage wall (3/4 depth)
    cv.vline(23, 12, 25, P["yellow"][2])
    cv.vline(37, 12, 24, P["yellow"][1])
    cv.vline(50, 12, 23, P["yellow"][2])
    cv.rect(23, 21, 51, 27, P["darkwood"][1])

    # 4) Rear Riveted Copper Steam Boiler & Brass Smokestack (x=5..22, y=3..35)
    # Crisp white steam puffs trailing back-left from smokestack
    cv.ellipse(5.5, 3.0, 2.3, 1.6, P["coolwhite"][3])
    cv.ellipse(6.0, 2.6, 1.6, 1.2, P["white"][5])
    cv.dot(3, 2, P["coolwhite"][2])
    cv.dot(8, 4, P["white"][6])
    cv.dot(9, 3, P["white"][4])

    # Brass smokestack with flared Victorian crown & visible 3/4 flue opening
    cv.rect(10, 6, 14, 16, P["yellow"][2])
    cv.vline(10, 6, 16, P["yellow"][1])
    cv.vline(11, 6, 16, P["yellow"][4])
    cv.vline(12, 6, 16, P["yellow"][5])
    cv.vline(14, 6, 16, P["orange"][1])
    cv.hline(9, 15, 11, P["orange"][3])  # copper collar ring
    cv.dot(11, 11, P["yellow"][5])
    # Crown flare (y=4..6) with dark 3/4 oval bore on y=4
    cv.rect(8, 4, 16, 6, P["yellow"][3])
    cv.hline(9, 15, 4, P["kuro"][0])
    cv.hline(8, 16, 5, P["yellow"][4])
    cv.dot(9, 5, P["yellow"][5])
    cv.hline(9, 15, 6, P["yellow"][1])

    # Rear boiler support deck
    cv.rect(5, 32, 22, 35, P["kuro"][1])
    cv.hline(5, 21, 32, P["yellow"][2])
    cv.vline(5, 32, 35, P["kuro"][2])

    # Vertical riveted copper boiler drum with 3/4 domed top cap (x=7..20, y=15..32)
    cv.rect(7, 18, 20, 32, P["orange"][2])
    # Cylindrical shading across copper drum
    cv.vline(7, 18, 32, P["brick"][1])
    cv.vline(8, 18, 32, P["orange"][3])
    cv.vline(9, 18, 32, P["orange"][4])
    cv.rect(10, 18, 12, 32, P["orange"][4])
    cv.vline(11, 19, 31, P["orange"][5])
    cv.rect(13, 18, 15, 32, P["orange"][3])
    cv.rect(16, 18, 18, 32, P["orange"][2])
    cv.vline(19, 18, 32, P["orange"][1])
    cv.vline(20, 18, 32, P["brick"][0])

    # 3/4 Elliptical domed copper boiler top plane (y=15..19)
    cv.ellipse(13.5, 17.5, 6.6, 2.6, P["orange"][3])
    cv.ellipse(13.0, 17.0, 5.2, 1.9, P["orange"][4])
    cv.hline(10, 15, 16, P["orange"][5])
    cv.hline(8, 19, 19, P["yellow"][2])  # upper brass boiler strap
    cv.hline(7, 20, 25, P["yellow"][2])  # mid brass boiler strap
    cv.hline(7, 20, 31, P["yellow"][1])  # lower brass boiler strap
    for rx in (8, 11, 14, 17, 19):
        cv.dot(rx, 19, P["yellow"][5] if rx < 15 else P["yellow"][3])
        cv.dot(rx, 25, P["yellow"][5] if rx < 15 else P["yellow"][3])
        cv.dot(rx, 31, P["yellow"][4] if rx < 15 else P["yellow"][2])

    # Small brass pressure gauge & relief whistle on boiler shoulder
    cv.rect(16, 13, 18, 16, P["yellow"][3])
    cv.dot(17, 14, P["white"][6])
    cv.dot(17, 12, P["yellow"][5])
    # Glowing coal firebox grate window on lower boiler
    cv.rect(9, 27, 13, 30, P["kuro"][0])
    cv.dot(10, 28, P["yellow"][5])
    cv.dot(11, 28, P["orange"][4])
    cv.dot(12, 29, P["red"][3])
    cv.vline(11, 27, 30, P["kuro"][1])  # grate bar
    # Curved copper steam feed pipe from boiler to chassis
    cv.line(18, 28, 23, 34, P["orange"][3])
    cv.line(19, 28, 24, 34, P["yellow"][4])

    # 5) Tufted Burgundy Velvet Passenger Seat & Brass Steering Column (x=23..51)
    # Seat backrest (3/4 angled) & wide cushion top plane
    cv.rect(24, 17, 31, 27, P["maple"][2])
    cv.rect(25, 17, 30, 19, P["maple"][4])  # top roll of burgundy leather
    cv.hline(25, 30, 17, P["red"][4])
    # Diamond button tufting on backrest
    for ty in (20, 23):
        for tx in (26, 29):
            cv.dot(tx, ty, P["maple"][0])
            cv.dot(tx, ty - 1, P["red"][3])
    # Visible 3/4 seat cushion top surface (x=29..41, y=23..27)
    cv.poly([(29, 23), (39, 23), (41, 26), (29, 26)], P["maple"][3])
    cv.hline(30, 38, 24, P["red"][3])
    cv.dot(33, 24, P["maple"][0])
    cv.dot(36, 24, P["maple"][0])
    cv.hline(29, 41, 27, P["maple"][1])
    # Curved brass armrest
    cv.hline(29, 37, 22, P["yellow"][4])
    cv.vline(37, 22, 26, P["yellow"][3])

    # Brass steering column & mahogany helm wheel
    cv.line(45, 29, 48, 20, P["yellow"][3])
    cv.line(46, 29, 49, 20, P["yellow"][4])
    cv.line(46, 19, 50, 22, P["wood"][5])  # angled wheel rim
    cv.dot(47, 19, P["wood"][6])
    # Brass & copper control levers beside seat
    cv.vline(42, 21, 28, P["steel"][4])
    cv.dot(42, 20, P["yellow"][5])

    # 6) 3/4 Leather Canopy Roof (broad 9px top plane y=5..13 + scalloped valance y=14..15)
    # Slanted 3/4 parallelogram top surface (far north edge y=5, near south edge y=13)
    cv.poly([(22, 5), (52, 5), (55, 13), (19, 13)], P["darkwood"][3])
    cv.poly([(23, 6), (51, 6), (53, 11), (21, 11)], P["cha"][3])
    cv.hline(23, 51, 6, P["cha"][5])       # sunlit north-west canopy highlight
    cv.hline(22, 52, 7, P["cha"][4])
    # Stitched leather roof ribs across 3/4 top plane
    for rx in (28, 35, 42, 48):
        cv.line(rx, 6, rx - 1, 13, P["darkwood"][2])
        cv.line(rx + 1, 6, rx, 13, P["cha"][4])
    # Brass roof perimeter rail & corner finials
    cv.hline(22, 52, 5, P["yellow"][3])
    cv.hline(19, 55, 13, P["yellow"][4])
    cv.dot(22, 4, P["yellow"][5])
    cv.dot(52, 4, P["yellow"][5])
    cv.dot(19, 12, P["yellow"][5])
    cv.dot(55, 12, P["yellow"][5])
    # Burgundy & dark-leather scalloped valance fringe along near roof edge (y=14..15)
    for vx in range(19, 56):
        cv.dot(vx, 14, P["maple"][2] if vx % 2 == 0 else P["darkwood"][2])
        if vx % 3 != 1:
            cv.dot(vx, 15, P["maple"][0] if vx % 2 == 0 else P["yellow"][2])

    # Near-side brass canopy stanchion posts (framing open cab)
    cv.vline(21, 15, 27, P["yellow"][4])
    cv.vline(22, 15, 27, P["yellow"][2])
    cv.vline(52, 15, 26, P["yellow"][4])
    cv.vline(53, 15, 26, P["yellow"][2])

    # 7) Mahogany & Brass Coachwork Body + Curved 3/4 Front Bonnet (x=19..71, y=20..36)
    # Front 3/4 curved mahogany hood TOP plane (x=51..69, y=20..26)
    cv.poly([(50, 20), (66, 21), (69, 26), (52, 26)], P["cha"][4])
    cv.hline(51, 65, 21, P["cha"][6])      # bright polished mahogany top highlight
    cv.hline(52, 67, 22, P["cha"][5])
    cv.hline(52, 68, 23, P["yellow"][4])   # central brass hood hinge strap
    # Louvered copper/brass side vents & radiator nose cap (x=66..71, y=21..33)
    cv.rect(67, 22, 70, 33, P["yellow"][3])
    cv.vline(67, 22, 33, P["yellow"][5])
    cv.vline(70, 23, 33, P["yellow"][1])
    for gy in range(24, 32, 2):
        cv.hline(68, 69, gy, P["kuro"][1])  # brass radiator grille louvers
    cv.rect(67, 19, 69, 21, P["yellow"][4]) # ornate brass radiator cap ornament
    cv.dot(68, 19, P["yellow"][5])

    # Carriage side mahogany panels (cab tub + lower door + bonnet side)
    cv.rect(20, 26, 67, 34, P["wood"][2])
    cv.rect(21, 27, 34, 33, P["wood"][3])   # rear quarter mahogany panel
    cv.rect(36, 29, 49, 34, P["wood"][3])   # low stepped entry door
    cv.rect(51, 26, 66, 33, P["wood"][4])   # front bonnet side panel
    for lx in (55, 58, 61):
        cv.vline(lx, 27, 31, P["darkwood"][1])  # hood brass/darkwood cooling louvers
        cv.vline(lx + 1, 27, 31, P["yellow"][2])
    # Brass filigree pinstripes & door handle
    cv.hline(20, 35, 26, P["yellow"][4])
    cv.hline(35, 50, 28, P["yellow"][4])
    cv.hline(50, 67, 26, P["yellow"][4])
    cv.hline(20, 67, 34, P["yellow"][2])
    cv.box_pts = [(22, 28, 33, 32), (37, 30, 48, 33)]
    for bx0, by0, bx1, by1 in cv.box_pts:
        cv.hline(bx0, bx1, by0, P["yellow"][2])
        cv.hline(bx0, bx1, by1, P["darkwood"][0])
    cv.hline(46, 48, 29, P["yellow"][5])    # brass door latch
    # Stepped brass passenger running board
    cv.hline(35, 50, 36, P["yellow"][4])
    cv.hline(35, 50, 37, P["yellow"][1])

    # 8) Twin Brass Headlamps (far-right & near-right proving 3/4 nose!) + Front Bumper
    # Far-right headlamp (higher at y=18..22)
    cv.rect(69, 18, 72, 21, P["yellow"][2])
    cv.hline(69, 71, 18, P["yellow"][4])
    cv.vline(72, 19, 20, P["yellow"][5])
    cv.dot(73, 19, P["white"][6])
    # Near-right large brass bell headlamp (y=24..29)
    cv.rect(69, 24, 74, 29, P["yellow"][3])
    cv.hline(70, 74, 24, P["yellow"][5])
    cv.hline(70, 74, 29, P["yellow"][1])
    cv.vline(74, 25, 28, P["yellow"][5])
    cv.vline(75, 25, 28, P["white"][6])     # glowing convex glass lens
    cv.dot(75, 25, P["yellow"][5])
    # Curved brass front bumper bar
    cv.vline(73, 31, 35, P["yellow"][3])
    cv.vline(74, 32, 35, P["yellow"][5])
    cv.hline(70, 73, 34, P["yellow"][2])

    # 9) Sweeping Curved Mahogany & Brass Fenders + Near-Side Spoked Wheels
    # Rear fender arch
    for fx in range(17, 36):
        fy = 29 + int(round(((fx - 26) / 4.2) ** 2))
        if fy <= 35:
            cv.dot(fx, fy - 1, P["yellow"][4])
            cv.dot(fx, fy, P["darkwood"][2])
    # Front sweeping fender arch
    for fx in range(52, 70):
        fy = 30 + int(round(((fx - 60) / 4.0) ** 2))
        if fy <= 36:
            cv.dot(fx, fy - 1, P["yellow"][4])
            cv.dot(fx, fy, P["darkwood"][2])

    draw_spoked_wheel(cv, 26, 36, 7, dark_back=False)
    draw_spoked_wheel(cv, 60, 37, 6, dark_back=False)

    return cv


# =============================================================================
# 2. sp-ogv2-mini-airship-skiff.png (80x64, 5x4 tiles)
# =============================================================================
def gen_mini_airship_skiff() -> Canvas:
    cv = Canvas(80, 64)

    # 1) Ground contact shadow & iron mooring bollard (moored 3/4 view)
    cv.ellipse(42, 59, 26, 3.6, P["pavement"][0])
    cv.ellipse(42, 59, 20, 2.4, P["asphalt"][0])
    cv.ellipse(65, 59, 5.5, 2.0, P["asphalt"][0])

    # Far-side brass tail fin peeking behind gasbag (x=3..13, y=9..14)
    cv.poly([(3, 11), (12, 9), (14, 14), (4, 14)], P["orange"][1])
    cv.line(3, 11, 12, 9, P["yellow"][2])

    # Upper dorsal brass-framed copper-canvas stabilizer fin (x=6..20, y=2..10)
    cv.poly([(7, 3), (15, 2), (20, 9), (9, 10)], P["rooftile"][3])
    cv.poly([(8, 4), (14, 3), (18, 8), (10, 9)], P["rooftile"][4])
    cv.line(7, 3, 15, 2, P["yellow"][4])
    cv.line(15, 2, 20, 9, P["yellow"][3])
    cv.line(7, 3, 9, 10, P["yellow"][2])
    cv.line(11, 3, 13, 9, P["yellow"][2])  # fin rib

    # Lower ventral rudder fin (x=8..18, y=23..30)
    cv.poly([(9, 23), (18, 24), (16, 30), (8, 28)], P["rooftile"][2])
    cv.line(8, 28, 16, 30, P["yellow"][2])
    cv.line(16, 30, 18, 24, P["yellow"][3])

    # 2) Plump Stitched Cream & Copper Cigar Gas Envelope (x=7..75, y=4..29)
    cx_env, cy_env = 40.5, 16.5
    rx_env, ry_env = 33.5, 11.8
    for y in range(4, 30):
        for x in range(7, 75):
            # Asymmetric cigar taper (sleeker stern left, full bow right)
            dx = (x - cx_env) / (rx_env if x >= cx_env else rx_env * 0.98)
            dy = (y - cy_env) / ry_env
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                # Soft material contour at outer edge
                if r2 > 0.87:
                    cv.dot(x, y, P["cream"][1] if dy < 0 else P["cha"][1])
                    continue
                # Top-left sun lighting across 3D cylinder
                lit = -dy * 0.82 - dx * 0.18
                if lit > 0.52:
                    c = P["cream"][6]
                elif lit > 0.24:
                    c = P["cream"][5]
                elif lit > -0.05:
                    c = P["cream"][4]
                elif lit > -0.34:
                    c = P["cream"][3]
                elif lit > -0.60:
                    c = P["cream"][2]
                else:
                    c = P["cream"][1]
                cv.dot(x, y, c)

    # Stitched longitudinal gore seams curving across envelope + cross-stitches
    for seam_k, seam_col, stitch_col in [
        (-0.52, P["cream"][4], P["cream"][3]),
        (-0.10, P["cream"][3], P["cream"][2]),
        (0.35, P["cream"][2], P["cream"][1]),
        (0.68, P["cream"][1], P["cream"][0]),
    ]:
        for x in range(12, 68):
            dx = (x - cx_env) / rx_env
            if abs(dx) < 0.93:
                span = math.sqrt(max(0.0, 1.0 - dx * dx)) * ry_env
                sy = int(round(cy_env + seam_k * span))
                cv.dot(x, sy, seam_col)
                if x % 4 == 0:
                    cv.dot(x, sy + 1, stitch_col)

    # Riveted copper bow nose-cone & brass bowsprit lance (x=66..78, y=11..22)
    for y in range(10, 24):
        for x in range(66, 75):
            if cv.get(x, y)[3] == 255:
                dy = (y - 16.5) / 6.5
                if dy < -0.35:
                    cv.dot(x, y, P["orange"][5])
                elif dy < 0.05:
                    cv.dot(x, y, P["orange"][4])
                elif dy < 0.45:
                    cv.dot(x, y, P["orange"][3])
                else:
                    cv.dot(x, y, P["orange"][1])
    cv.vline(66, 11, 22, P["yellow"][3])
    for ry in (12, 15, 18, 21):
        cv.dot(67, ry, P["yellow"][5])
    # Pointed brass nose cone tip
    cv.hline(74, 77, 16, P["yellow"][4])
    cv.hline(74, 76, 17, P["yellow"][2])
    cv.dot(78, 16, P["yellow"][5])

    # Copper stern cap (x=7..12, y=13..20)
    for y in range(12, 22):
        for x in range(7, 12):
            if cv.get(x, y)[3] == 255:
                cv.dot(x, y, P["orange"][3] if y < 17 else P["orange"][1])

    # Three curved riveted copper & brass belly harness bands (x=25, 41, 56)
    for bx in (25, 41, 56):
        for y in range(5, 29):
            # Slight 3D rightward bow around cylinder
            curve_x = bx + int(round(1.4 * math.sin(((y - 5) / 24.0) * math.pi)))
            if cv.get(curve_x, y)[3] == 255:
                c_band = P["orange"][4] if y < 13 else (P["orange"][3] if y < 21 else P["orange"][1])
                cv.dot(curve_x - 1, y, P["brick"][1] if y > 20 else P["orange"][2])
                cv.dot(curve_x, y, c_band)
                cv.dot(curve_x + 1, y, P["yellow"][3] if y % 3 == 0 else P["orange"][2])
        # Brass D-ring suspension buckle under belly
        cv.rect(bx - 1, 26, bx + 1, 28, P["yellow"][3])
        cv.dot(bx, 27, P["yellow"][5])

    # Near-side 3/4 horizontal stabilizer fin showing flat sunlit top plane (x=4..18, y=16..22)
    cv.poly([(4, 18), (16, 16), (19, 20), (6, 22)], P["orange"][3])
    cv.poly([(5, 18), (15, 17), (17, 19), (7, 20)], P["orange"][4])
    cv.line(4, 18, 16, 16, P["yellow"][5])
    cv.line(6, 22, 19, 20, P["yellow"][2])

    # 3) Taut Rigging Cables, Far-Side Propeller & Vertical Copper Steam Riser (y=28..39)
    for sx, dx0, dx1 in [(25, 21, 29), (41, 36, 45), (56, 51, 60)]:
        cv.line(sx, 28, dx0, 38, P["steel"][3])
        cv.line(sx, 28, dx1, 39, P["steel"][4])
    # Central insulated copper steam pipe connecting engine to envelope heater
    cv.vline(32, 28, 37, P["orange"][3])
    cv.vline(33, 28, 37, P["yellow"][4])

    # Far-side brass propeller peeking above far starboard gunwale (x=44..49, y=31..36)
    cv.rect(44, 33, 47, 35, P["orange"][2])
    cv.vline(48, 30, 36, P["yellow"][3])
    cv.dot(48, 30, P["yellow"][5])

    # 4) Suspended Wooden Boat Gondola (x=17..65, y=35..55) — Wide 3/4 Open Deck!
    # Open boat deck 3/4 top plane (y=36..43)
    cv.poly(
        [(20, 36), (54, 36), (65, 40), (56, 44), (19, 44), (17, 40)],
        P["floorwood"][2],
    )
    # Sunlit far gunwale rail (north edge y=36..37)
    cv.line(20, 36, 54, 36, P["yellow"][4])
    cv.line(54, 36, 65, 40, P["yellow"][5])
    cv.hline(21, 53, 37, P["cedar"][4])
    # Planked deck lines & recessed cockpit
    cv.rect(24, 38, 51, 43, P["darkwood"][2])
    for py in (39, 41):
        cv.hline(25, 50, py, P["wood"][2])

    # Aft compact copper steam boiler & brass exhaust stack inside gondola (x=20..27, y=33..43)
    cv.rect(21, 35, 26, 42, P["orange"][3])
    cv.vline(22, 35, 42, P["orange"][4])
    cv.hline(21, 26, 35, P["yellow"][4])
    cv.rect(22, 31, 24, 35, P["yellow"][3])  # brass boiler flue
    cv.vline(23, 31, 35, P["yellow"][5])
    cv.dot(21, 30, P["white"][5])            # tiny steam wisp

    # Tufted burgundy pilot seat (x=29..35, y=37..42) & brass helm wheel (x=45..49)
    cv.rect(29, 37, 34, 42, P["maple"][3])
    cv.hline(29, 34, 37, P["red"][4])
    cv.dot(31, 39, P["maple"][0])
    cv.vline(46, 37, 42, P["yellow"][4])     # brass binnacle stand
    cv.vline(45, 36, 40, P["wood"][5])       # helm wheel
    cv.dot(47, 37, P["white"][6])            # compass dial glint
    # Forward tapered cedar foredeck & brass bow lantern
    cv.poly([(52, 37), (64, 40), (55, 43), (52, 43)], P["cedar"][4])
    cv.line(53, 38, 62, 40, P["cedar"][6])
    cv.rect(64, 39, 67, 42, P["yellow"][4])  # bow brass headlamp
    cv.dot(67, 40, P["white"][6])
    cv.dot(66, 40, P["yellow"][5])

    # Clinker-planked mahogany hull side (y=43..54)
    cv.poly(
        [(17, 41), (19, 44), (56, 44), (65, 41), (60, 52), (51, 54), (23, 54), (19, 50)],
        P["wood"][2],
    )
    # Near gunwale gleaming brass rub-rail
    cv.line(17, 40, 19, 43, P["yellow"][3])
    cv.hline(19, 56, 43, P["yellow"][4])
    cv.line(56, 43, 65, 40, P["yellow"][4])
    cv.hline(19, 56, 44, P["wood"][5])
    # Horizontal clinker hull strakes & shadow keel
    cv.hline(20, 59, 47, P["wood"][4])
    cv.hline(20, 58, 48, P["darkwood"][1])
    cv.hline(21, 56, 51, P["wood"][3])
    cv.hline(23, 52, 53, P["darkwood"][1])
    cv.hline(24, 51, 54, P["darkwood"][0])

    # Three round brass portholes with cyan glass glint
    for px in (27, 49, 55):
        cv.rect(px - 1, 46, px + 1, 48, P["yellow"][3])
        cv.dot(px - 1, 46, P["yellow"][5])
        cv.dot(px, 47, P["glass"][5])

    # 5) Prominent Near-Side Outrigger Copper Nacelle & Twin Brass Propeller (x=34..45, y=44..57)
    cv.line(35, 44, 37, 49, P["kuro"][2])    # iron outrigger strut
    cv.line(40, 44, 39, 49, P["kuro"][3])
    # Torpedo copper nacelle (x=34..42, y=48..52)
    cv.rect(35, 48, 41, 52, P["orange"][3])
    cv.hline(35, 41, 48, P["orange"][5])
    cv.hline(35, 41, 52, P["orange"][1])
    cv.vline(34, 49, 51, P["orange"][2])
    cv.vline(38, 48, 52, P["yellow"][3])     # brass nacelle band
    # Brass spinner cone & gleaming upper/lower propeller blades
    cv.rect(42, 49, 44, 51, P["yellow"][4])
    cv.dot(44, 50, P["yellow"][5])
    # Upper blade (y=43..48)
    cv.poly([(42, 49), (41, 44), (43, 43), (44, 48)], P["yellow"][4])
    cv.vline(42, 44, 48, P["yellow"][5])
    cv.dot(42, 43, P["white"][6])
    # Lower blade (y=52..57)
    cv.poly([(42, 51), (44, 52), (43, 57), (41, 56)], P["yellow"][3])
    cv.vline(42, 52, 56, P["yellow"][4])
    cv.dot(42, 57, P["yellow"][2])

    # 6) Wrought-Iron Landing Skids + Mooring Post & Rope
    cv.hline(25, 51, 57, P["kuro"][3])
    cv.hline(24, 52, 58, P["kuro"][1])
    cv.dot(23, 56, P["kuro"][4])             # upturned skid toe
    cv.dot(53, 56, P["kuro"][4])
    for lx in (28, 48):
        cv.vline(lx, 54, 57, P["kuro"][2])

    # Cast-iron & brass mooring bollard at bottom-right (x=63..67, y=52..59) + taut rope
    cv.line(63, 42, 65, 53, P["straw"][4])
    cv.line(63, 43, 65, 54, P["straw"][2])
    cv.rect(64, 53, 66, 58, P["kuro"][2])
    cv.vline(64, 53, 58, P["kuro"][4])
    cv.hline(63, 67, 52, P["yellow"][4])     # brass bollard cap
    cv.hline(63, 67, 55, P["straw"][3])      # wrapped mooring hawser
    cv.hline(63, 67, 58, P["kuro"][1])

    return cv


# =============================================================================
# 3. sp-ogv2-gaslamp-gauge-pillar.png (16x48, 1x3 tiles)
# =============================================================================
def gen_gaslamp_gauge_pillar() -> Canvas:
    cv = Canvas(16, 48)

    # 1) Ground contact shadow & octagonal stone/iron foot collar (y=44..47)
    cv.hline(4, 14, 46, P["pavement"][0])
    cv.hline(5, 13, 47, P["asphalt"][0])
    cv.hline(3, 12, 44, P["kuro"][3])
    cv.hline(3, 6, 44, P["kuro"][5])
    cv.hline(3, 12, 45, P["kuro"][1])
    cv.dot(12, 45, P["kuro"][0])

    # 2) Fluted 3/4 Victorian cast-iron plinth (x=4..11, y=37..43)
    cv.hline(5, 10, 37, P["yellow"][3])      # brass torus collar ring
    cv.dot(5, 37, P["yellow"][5])
    cv.dot(6, 37, P["yellow"][4])
    cv.dot(10, 37, P["yellow"][1])
    # 3/4 sloped top shoulder of base
    cv.hline(4, 11, 38, P["kuro"][4])
    cv.hline(4, 7, 38, P["kuro"][6])
    cv.hline(4, 11, 39, P["kuro"][2])
    # Fluted vertical ribs (y=40..43)
    flute_cols = [
        P["kuro"][4], P["kuro"][5], P["kuro"][1], P["kuro"][4],
        P["kuro"][1], P["kuro"][3], P["kuro"][1], P["kuro"][0],
    ]
    for dx, fc in enumerate(flute_cols):
        cv.vline(4 + dx, 40, 43, fc)

    # 3) Central Cast-Iron Pillar + Side Copper Steam/Gas Riser Pipe (y=6..36)
    for y in range(7, 37):
        cv.dot(6, y, P["kuro"][4])
        cv.dot(7, y, P["kuro"][3])
        cv.dot(8, y, P["kuro"][1])
        cv.dot(9, y, P["kuro"][0])
    # Side burnished copper pressure tube with brass clamps along right of post
    cv.vline(10, 17, 36, P["orange"][3])
    for cy in (19, 31, 35):
        cv.hline(6, 10, cy, P["yellow"][3])
        cv.dot(6, cy, P["yellow"][5])

    # Central brass spire finial at top of post (x=7..8, y=1..7)
    cv.vline(7, 1, 5, P["yellow"][5])
    cv.vline(8, 2, 5, P["yellow"][3])
    cv.hline(6, 9, 6, P["yellow"][4])
    cv.dot(9, 6, P["yellow"][2])

    # 4) Ornate Wrought-Iron & Brass Scrollwork Crossbar Arms (y=13..18)
    # Left S-scroll bracket (x=2..5) & right S-scroll bracket (x=10..13)
    cv.hline(2, 13, 14, P["kuro"][2])
    cv.hline(2, 6, 14, P["kuro"][4])
    cv.line(3, 15, 6, 18, P["kuro"][3])
    cv.line(12, 15, 9, 18, P["kuro"][1])
    cv.dot(4, 16, P["yellow"][4])            # brass scroll rosette
    cv.dot(11, 16, P["yellow"][3])
    cv.hline(6, 9, 14, P["yellow"][4])       # central brass cross-junction collar
    cv.dot(6, 14, P["yellow"][5])

    # 5) Twin Glowing Warm Amber Gas Lanterns (left x=0..5, right x=10..15, y=2..13)
    for lx in (0, 10):
        # Brass lantern finial
        cv.dot(lx + 2, 2, P["yellow"][5])
        cv.dot(lx + 3, 2, P["yellow"][3])
        # 3/4 Stepped copper & brass pagoda roof cap (y=3..6)
        cv.hline(lx + 1, lx + 4, 3, P["orange"][4])
        cv.dot(lx + 1, 3, P["orange"][5])
        cv.hline(lx + 1, lx + 4, 4, P["orange"][3])
        cv.hline(lx, lx + 5, 5, P["yellow"][4])
        cv.dot(lx, 5, P["yellow"][5])
        cv.dot(lx + 5, 5, P["yellow"][2])
        cv.hline(lx, lx + 5, 6, P["kuro"][1])
        # Warm glowing amber glass lantern cage (y=7..11)
        cv.rect(lx + 1, 7, lx + 4, 11, P["orange"][4])
        cv.rect(lx + 1, 8, lx + 4, 10, P["yellow"][4])
        cv.rect(lx + 2, 8, lx + 3, 10, P["yellow"][5])
        cv.dot(lx + 2, 9, P["white"][6])     # incandescent gas mantle core!
        cv.dot(lx + 3, 7, P["orange"][5])
        # Delicate dark iron corner mullions
        cv.vline(lx, 7, 11, P["kuro"][2])
        cv.vline(lx + 5, 7, 11, P["kuro"][0])
        # Tapered brass lantern cup (y=12..13)
        cv.hline(lx + 1, lx + 4, 12, P["yellow"][3])
        cv.dot(lx + 1, 12, P["yellow"][5])
        cv.hline(lx + 2, lx + 3, 13, P["yellow"][2])

    # 6) Round Brass Steam-Pressure Dial Mid-Post (x=3..11, y=21..29) + Red Valve Wheel
    # 1px 3/4 brass casing depth on right
    cv.vline(11, 23, 27, P["yellow"][1])
    cv.dot(10, 28, P["yellow"][0])
    # Octagonal/round polished brass bezel (7x7 at x=4..10, y=22..28)
    cv.hline(5, 9, 21, P["yellow"][4])
    cv.dot(5, 21, P["yellow"][5])
    cv.hline(5, 9, 29, P["yellow"][1])
    cv.vline(3, 23, 27, P["yellow"][4])
    cv.vline(10, 23, 27, P["yellow"][2])
    cv.dot(4, 22, P["yellow"][5])
    cv.dot(9, 22, P["yellow"][3])
    cv.dot(4, 28, P["yellow"][2])
    cv.dot(9, 28, P["yellow"][1])

    # Ivory porcelain dial face (x=4..9, y=22..28 inner)
    cv.rect(4, 23, 9, 27, P["cream"][6])
    cv.hline(5, 8, 22, P["white"][6])
    cv.hline(5, 8, 28, P["cream"][4])
    # Scale ticks, red high-pressure arc & crisp pressure needle (zero letters)
    cv.dot(5, 23, P["kuro"][2])
    cv.dot(8, 23, P["red"][3])               # red danger zone tick
    cv.dot(9, 24, P["red"][4])
    cv.dot(4, 26, P["kuro"][2])
    cv.dot(6, 25, P["kuro"][0])              # needle pivot
    cv.dot(7, 24, P["maple"][1])             # diagonal needle pointing to high pressure
    cv.dot(8, 24, P["maple"][2])
    cv.dot(6, 26, P["yellow"][3])            # brass center cap

    # Small red-enameled steam shutoff handwheel on left pipe elbow (x=2..4, y=29..31)
    cv.hline(4, 5, 30, P["orange"][3])
    cv.vline(3, 29, 31, P["red"][3])
    cv.dot(3, 29, P["red"][4])
    cv.dot(2, 30, P["red"][2])

    return cv


# =============================================================================
# 4. sp-ogv2-steam-vent-manhole.png (32x32, 2x2 tiles)
# =============================================================================
def gen_steam_vent_manhole() -> Canvas:
    cv = Canvas(32, 32)

    # 1) Ground shadow & 3/4 raised octagonal stone street collar (x=2..29, y=10..30)
    cv.poly(
        [(8, 30), (24, 30), (30, 26), (30, 21), (24, 13), (8, 13), (3, 18), (3, 26)],
        P["pavement"][0],
    )
    # 2px front vertical curb wall of stone collar (y=26..29) proving 3/4 slab thickness
    cv.poly(
        [(2, 19), (2, 24), (8, 29), (23, 29), (29, 24), (29, 19), (23, 14), (8, 14)],
        P["stone"][1],
    )
    cv.hline(8, 16, 28, P["stone"][2])
    cv.line(2, 23, 8, 28, P["stone"][2])

    # Foreshortened octagonal stone collar top plane (x=2..29, y=10..27)
    stone_top = [
        (8, 10), (23, 10), (29, 15), (29, 22),
        (23, 27), (8, 27), (2, 22), (2, 15),
    ]
    cv.poly(stone_top, P["stone"][4])
    # Top-left sunlit stone bevels & masoned block joints
    cv.line(8, 10, 23, 10, P["stone"][6])
    cv.line(2, 15, 8, 10, P["stone"][6])
    cv.line(2, 15, 2, 22, P["stone"][5])
    cv.line(8, 27, 23, 27, P["stone"][3])
    cv.line(23, 27, 29, 22, P["stone"][2])
    # Mortar joint seams across stone collar
    for jx, jy0, jy1 in [(15, 10, 12), (16, 25, 27)]:
        cv.vline(jx, jy0, jy1, P["stone"][1])
    cv.hline(2, 5, 18, P["stone"][2])
    cv.hline(26, 29, 18, P["stone"][1])

    # 2) Octagonal Riveted Brass Rim Bezel (x=5..26, y=12..25)
    brass_outer = [
        (10, 12), (21, 12), (26, 16), (26, 21),
        (21, 25), (10, 25), (5, 21), (5, 16),
    ]
    cv.poly(brass_outer, P["yellow"][3])
    # Top-left bright brass sheen & bottom-right warm bronze shade
    cv.line(10, 12, 21, 12, P["yellow"][5])
    cv.line(5, 16, 10, 12, P["yellow"][5])
    cv.line(5, 16, 5, 21, P["yellow"][4])
    cv.line(10, 25, 21, 25, P["yellow"][2])
    cv.line(21, 25, 26, 21, P["yellow"][1])
    cv.line(26, 16, 26, 21, P["orange"][2])

    # 3) Recessed Dark Cast-Iron Grating & Subterranean Boiler Glow (x=8..23, y=14..23)
    iron_inner = [
        (11, 14), (20, 14), (23, 17), (23, 20),
        (20, 23), (11, 23), (8, 20), (8, 17),
    ]
    cv.poly(iron_inner, P["kuro"][0])
    # 1px inner recessed brass wall on north edge (3/4 depth inside rim!)
    cv.hline(11, 20, 14, P["orange"][1])
    cv.line(8, 17, 11, 14, P["orange"][2])
    cv.line(20, 14, 23, 17, P["yellow"][0])

    # Subtle warm amber furnace glow deep under central grate slots
    for gx, gy, gc in [
        (13, 18, P["orange"][2]), (14, 19, P["orange"][3]),
        (17, 18, P["orange"][3]), (18, 19, P["orange"][2]),
        (12, 21, P["rooftile"][2]), (19, 16, P["rooftile"][2]),
    ]:
        cv.dot(gx, gy, gc)

    # Heavy cast-iron grate bars (vertical & cross ribs)
    for bx in (10, 13, 18, 21):
        for by in range(15, 23):
            if cv.get(bx, by) != P["orange"][1] and 8 <= bx <= 23:
                cv.dot(bx, by, P["kuro"][3] if by < 19 else P["kuro"][2])
        cv.dot(bx, 16, P["steel"][4])
    cv.hline(9, 22, 18, P["kuro"][3])
    cv.hline(9, 22, 19, P["kuro"][1])
    # Central round brass-and-iron valve medallion in grate center
    cv.rect(14, 17, 17, 20, P["kuro"][3])
    cv.rect(15, 18, 16, 19, P["yellow"][3])
    cv.dot(15, 18, P["yellow"][5])

    # 8 Prominent copper/brass rivet studs around the octagonal brass bezel
    rivets = [
        (10, 13), (15, 12), (21, 13), (25, 16),
        (25, 21), (21, 24), (15, 25), (10, 24), (6, 18),
    ]
    for rx, ry in rivets:
        cv.dot(rx, ry, P["yellow"][5] if rx + ry < 35 else P["yellow"][4])
        cv.dot(rx + 1, ry, P["orange"][2])

    # Auxiliary copper pressure-relief pipe elbow on upper-left collar (x=4..9, y=8..14)
    cv.rect(5, 9, 7, 14, P["orange"][3])
    cv.vline(5, 9, 14, P["orange"][5])
    cv.vline(7, 9, 14, P["orange"][1])
    cv.hline(4, 8, 14, P["yellow"][3])       # base flange on stone collar
    cv.hline(5, 9, 8, P["yellow"][4])        # upper elbow nozzle pointing up-right
    cv.dot(5, 8, P["yellow"][5])
    cv.dot(9, 9, P["kuro"][0])               # nozzle bore

    # 4) Curling White Pixel Steam Wisps (100% binary alpha=255, shaded white/coolwhite)
    # Main central S-curling steam plume rising from (16, 17) up to (15, 1)
    main_plume = [
        # (x0, x1, y, left_hi, mid_col, right_shade)
        (16, 17, 17, P["coolwhite"][2], P["coolwhite"][2], P["white"][0]),
        (15, 17, 16, P["coolwhite"][4], P["coolwhite"][3], P["coolwhite"][1]),
        (14, 17, 15, P["white"][5], P["white"][4], P["coolwhite"][2]),
        (13, 16, 14, P["white"][6], P["white"][4], P["coolwhite"][2]),
        (13, 16, 13, P["white"][6], P["white"][5], P["coolwhite"][3]),
        (14, 17, 12, P["white"][5], P["white"][4], P["coolwhite"][2]),
        (15, 19, 11, P["white"][6], P["white"][5], P["coolwhite"][3]),
        (16, 20, 10, P["white"][6], P["white"][5], P["coolwhite"][2]),
        (16, 20, 9, P["white"][6], P["white"][4], P["coolwhite"][2]),
        (15, 19, 8, P["white"][6], P["white"][5], P["coolwhite"][3]),
        (13, 17, 7, P["white"][6], P["white"][5], P["coolwhite"][3]),
        (12, 16, 6, P["white"][6], P["white"][4], P["coolwhite"][2]),
        (12, 15, 5, P["white"][6], P["white"][5], P["coolwhite"][3]),
        (13, 16, 4, P["white"][6], P["white"][4], P["coolwhite"][2]),
        (14, 16, 3, P["white"][6], P["white"][5], P["coolwhite"][3]),
        (15, 16, 2, P["white"][6], P["coolwhite"][4], P["coolwhite"][3]),
    ]
    for x0, x1, sy, c_hi, c_mid, c_sh in main_plume:
        for sx in range(x0, x1 + 1):
            if sx == x0:
                cv.dot(sx, sy, c_hi)
            elif sx == x1:
                cv.dot(sx, sy, c_sh)
            else:
                cv.dot(sx, sy, c_mid)
    cv.dot(16, 1, P["white"][5])
    cv.dot(18, 2, P["coolwhite"][4])

    # Left curling wisp puffing from the copper relief nozzle (9, 8) -> (7..10, 3..8)
    for sx, sy, sc in [
        (9, 7, P["white"][5]), (10, 7, P["coolwhite"][3]),
        (8, 6, P["white"][6]), (9, 6, P["white"][4]), (10, 6, P["coolwhite"][2]),
        (7, 5, P["white"][6]), (8, 5, P["white"][5]), (9, 5, P["coolwhite"][3]),
        (7, 4, P["white"][5]), (8, 4, P["coolwhite"][3]),
        (8, 3, P["white"][6]),
    ]:
        cv.dot(sx, sy, sc)

    # Right secondary wisp curling from right grate slot (20, 19) -> (22..25, 10..18)
    for sx, sy, sc in [
        (20, 19, P["coolwhite"][2]),
        (20, 18, P["coolwhite"][4]), (21, 18, P["coolwhite"][1]),
        (21, 17, P["white"][5]), (22, 17, P["coolwhite"][3]),
        (22, 16, P["white"][6]), (23, 16, P["white"][4]), (24, 16, P["coolwhite"][2]),
        (22, 15, P["white"][6]), (23, 15, P["white"][5]), (24, 15, P["coolwhite"][2]),
        (23, 14, P["white"][5]), (24, 14, P["coolwhite"][3]),
        (23, 12, P["white"][6]), (24, 12, P["coolwhite"][3]),
        (24, 11, P["coolwhite"][4]),
    ]:
        cv.dot(sx, sy, sc)

    return cv


# =============================================================================
# 5. sp-ogv2-coal-hopper-cart.png (48x32, 3x2 tiles)
# =============================================================================
def gen_coal_hopper_cart() -> Canvas:
    cv = Canvas(48, 32)

    # 1) Ground contact shadow & spilled coal chunks
    cv.ellipse(24, 28.5, 19, 2.5, P["pavement"][0])
    cv.ellipse(25, 28.5, 14, 1.8, P["asphalt"][0])
    cv.ellipse(42, 29.0, 4.0, 1.6, P["asphalt"][0])

    # Far-side flanged iron wheels peeking higher in 3/4 perspective
    for fcx in (14, 28):
        cv.ellipse(fcx, 23, 3.2, 3.2, P["kuro"][0])
        cv.dot(fcx, 23, P["yellow"][1])

    # Heavy cast-iron chassis undercarriage beam & coupling hook (y=22..25)
    cv.rect(8, 22, 36, 25, P["kuro"][1])
    cv.hline(8, 35, 23, P["kuro"][3])
    cv.hline(5, 8, 23, P["steel"][4])        # left iron coupling ring
    cv.dot(5, 24, P["kuro"][2])
    cv.hline(36, 38, 23, P["steel"][3])      # right coupling pin

    # 2) Heaped Dark-Slate Anthracite Coal Chunks & 3/4 Open Hopper Rim (x=5..37, y=2..13)
    # Back/far rim of trapezoidal iron hopper (y=6..8)
    cv.line(7, 6, 35, 6, P["steel"][5])
    cv.line(5, 11, 7, 6, P["steel"][5])
    cv.line(35, 6, 38, 10, P["steel"][3])
    cv.poly([(7, 7), (35, 7), (37, 11), (6, 12)], P["kuro"][0])

    # Mounded faceted dark-slate coal chunks rising above rim (y=2..12)
    coal_mound = [
        (8, 11), (10, 7), (13, 4), (17, 3), (21, 2), (25, 3),
        (29, 4), (33, 6), (35, 10), (33, 12), (8, 12),
    ]
    cv.poly(coal_mound, P["tile"][0])
    # Individual faceted anthracite coal lumps (cool slate-blue & glossy kuro facets, zero pure black)
    lumps = [
        # (cx, cy, rx, ry, base_c, facet_hi, facet_mid)
        (12, 8, 3.2, 2.3, P["kuro"][0], P["tile"][3], P["tile"][1]),
        (16, 6, 3.4, 2.5, P["asphalt"][0], P["kuro"][5], P["tile"][2]),
        (21, 5, 3.8, 2.7, P["kuro"][0], P["tile"][4], P["kuro"][3]),
        (26, 6, 3.5, 2.5, P["asphalt"][0], P["tile"][3], P["kuro"][2]),
        (30, 8, 3.2, 2.2, P["kuro"][0], P["kuro"][4], P["tile"][1]),
        (14, 10, 3.2, 2.0, P["kuro"][0], P["tile"][3], P["kuro"][2]),
        (19, 9, 3.6, 2.2, P["asphalt"][0], P["kuro"][5], P["tile"][2]),
        (24, 10, 3.5, 2.0, P["kuro"][0], P["tile"][3], P["kuro"][3]),
        (29, 10, 3.0, 1.9, P["asphalt"][0], P["kuro"][4], P["tile"][1]),
    ]
    for lcx, lcy, lrx, lry, c_base, c_hi, c_mid in lumps:
        cv.ellipse(lcx, lcy, lrx, lry, c_base)
        cv.rect(lcx - 2, lcy - 1, lcx, lcy, c_mid)
        cv.hline(lcx - 2, lcx - 1, lcy - 1, c_hi)  # crisp glossy anthracite cleavage plane

    # 3) Trapezoidal Riveted Dark-Iron Hopper Tub (front face x=5..33, right 3/4 wall x=33..38)
    # Front sloped trapezoidal plate (top x=5..33 at y=12, bottom x=9..31 at y=22)
    cv.poly([(5, 12), (33, 12), (31, 22), (9, 22)], P["kuro"][3])
    # Top-left lit plate gradient across the 3 hopper panels
    cv.poly([(6, 13), (15, 13), (15, 21), (9, 21)], P["kuro"][4])
    cv.poly([(16, 13), (24, 13), (24, 21), (16, 21)], P["kuro"][3])
    cv.poly([(25, 13), (32, 13), (30, 21), (25, 21)], P["kuro"][2])

    # Right 3/4 sloped hopper end-wall (x=33..38, y=10..22)
    cv.poly([(33, 12), (38, 10), (35, 20), (31, 22)], P["kuro"][1])
    cv.line(33, 12, 31, 22, P["kuro"][4])    # crisp 3/4 corner ridge
    cv.line(38, 10, 35, 20, P["kuro"][2])

    # Thick rolled iron & brass near hopper lip (y=11..12) + brass corner gussets
    cv.hline(5, 33, 11, P["steel"][5])
    cv.hline(5, 33, 12, P["kuro"][1])
    cv.line(33, 11, 38, 9, P["steel"][4])
    # Brass corner reinforcement brackets
    cv.rect(5, 11, 7, 13, P["yellow"][4])
    cv.dot(5, 11, P["yellow"][5])
    cv.rect(32, 11, 34, 13, P["yellow"][3])
    cv.dot(33, 11, P["yellow"][5])

    # Vertical T-rib reinforcement straps & riveted copper/steel studs
    for rx_top, rx_bot in [(15, 16), (24, 23)]:
        cv.line(rx_top, 12, rx_bot, 22, P["kuro"][5])
        cv.line(rx_top + 1, 12, rx_bot + 1, 22, P["kuro"][1])
    for ry in (14, 17, 20):
        cv.dot(8 + (ry - 13) // 3, ry, P["steel"][5])
        cv.dot(15, ry, P["yellow"][4])
        cv.dot(24, ry, P["yellow"][4])
        cv.dot(31 - (ry - 13) // 4, ry, P["steel"][4])
    # Forged brass push-handle bar on right 3/4 end wall
    cv.line(37, 12, 40, 11, P["yellow"][3])
    cv.vline(40, 11, 14, P["yellow"][4])
    cv.line(36, 15, 40, 14, P["yellow"][2])

    # 4) Near-Side Heavy Flanged Cast-Iron Wheels (centers (14, 25) & (28, 25), r=4)
    for wcx in (14, 28):
        for y in range(21, 30):
            for x in range(wcx - 4, wcx + 5):
                d = math.hypot(x - wcx, y - 25)
                if 3.2 <= d <= 4.3:
                    # Bright machined steel flange edge on top-left, dark iron bottom
                    cv.dot(x, y, P["steel"][5] if (x <= wcx and y <= 25) else P["kuro"][2])
                elif d < 3.2:
                    cv.dot(x, y, P["kuro"][1] if (x + y) % 2 == 0 else P["kuro"][2])
        # Brass axle journal box & center hub
        cv.rect(wcx - 1, 24, wcx + 1, 26, P["yellow"][3])
        cv.dot(wcx - 1, 24, P["yellow"][5])
        cv.dot(wcx, 25, P["yellow"][4])

    # Small spilled coal chunks by left wheel
    cv.rect(6, 27, 8, 28, P["kuro"][0])
    cv.dot(6, 27, P["tile"][3])
    cv.rect(9, 28, 10, 29, P["asphalt"][0])
    cv.dot(9, 28, P["kuro"][4])

    # 5) Leaning Brass Coal Shovel on Right (x=36..45, y=4..29)
    # Wooden D-grip handle at top (x=35..39, y=4..7)
    cv.hline(35, 38, 4, P["wood"][6])
    cv.vline(35, 4, 6, P["wood"][5])
    cv.vline(38, 4, 6, P["wood"][3])
    cv.hline(36, 38, 6, P["yellow"][4])      # brass handle ferrule
    # Ash/mahogany diagonal shaft leaning down-right (x=37..41, y=7..20)
    cv.line(37, 7, 41, 20, P["cedar"][5])
    cv.line(38, 7, 42, 20, P["wood"][2])
    cv.hline(40, 42, 20, P["orange"][3])     # copper blade socket

    # Broad 3/4 scooped polished brass shovel pan resting on ground (x=39..45, y=21..29)
    cv.poly([(39, 21), (44, 21), (45, 28), (39, 29)], P["yellow"][3])
    cv.vline(39, 21, 28, P["yellow"][5])     # sunlit upturned left flange
    cv.hline(40, 43, 21, P["yellow"][4])
    cv.rect(40, 23, 43, 27, P["yellow"][4])  # gleaming brass scoop interior
    cv.vline(41, 23, 26, P["yellow"][5])
    cv.vline(45, 22, 28, P["yellow"][1])     # shaded right flange
    cv.hline(39, 45, 29, P["orange"][2])     # beveled cutting lip
    # Pinch of dark coal dust inside the brass scoop
    cv.rect(41, 26, 43, 27, P["kuro"][1])
    cv.dot(42, 26, P["tile"][3])

    return cv


# =============================================================================
# 6. sp-ogv2-newsboy-kiosk-brass.png (48x48, 3x3 tiles)
# =============================================================================
def gen_newsboy_kiosk_brass() -> Canvas:
    cv = Canvas(48, 48)

    # 1) Ground contact shadow & octagonal stone/cast-iron base plinth (y=42..47)
    cv.ellipse(24, 45.0, 20, 2.5, P["pavement"][0])
    cv.ellipse(23, 45.0, 15, 1.8, P["asphalt"][0])

    # Stepped octagonal stone & iron plinth (x=8..37, y=42..45)
    cv.poly([(9, 42), (36, 42), (38, 44), (34, 45), (11, 45), (8, 44)], P["kuro"][2])
    cv.hline(11, 33, 43, P["stone"][4])
    cv.hline(11, 22, 43, P["stone"][5])
    cv.hline(11, 34, 45, P["kuro"][0])

    # 2) Telegraph Insulator Spire & Patinated Verdigris Copper Octagonal Dome (y=1..19)
    # Brass telegraph spire & twin white/teal ceramic insulators (x=18..28, y=1..5)
    cv.vline(23, 1, 5, P["yellow"][5])
    cv.vline(22, 2, 5, P["yellow"][3])
    cv.hline(18, 28, 3, P["yellow"][4])
    for ix in (18, 20, 26, 28):
        cv.dot(ix, 2, P["white"][6])
        cv.dot(ix, 3, P["teal"][4])
    cv.rect(21, 5, 25, 6, P["orange"][4])    # copper dome crown collar
    cv.hline(21, 24, 5, P["yellow"][5])

    # Octagonal Patinated Verdigris Copper Bell-Dome (3 visible facets, y=6..17)
    for dy in range(12):
        y = 6 + dy
        t = dy / 11.0
        # Curved bell flare from half-width 4 at crown to 16 at eaves
        hw = int(round(3.5 + 12.5 * (t ** 0.72)))
        xl = 23 - hw
        xr = 23 + hw
        # Facet boundaries (~30% / 40% / 30%)
        s1 = xl + max(2, int(round((xr - xl) * 0.28)))
        s2 = xr - max(2, int(round((xr - xl) * 0.28)))

        for x in range(xl, xr + 1):
            if x == xl:
                cv.dot(x, y, P["teal"][4] if dy < 8 else P["teal"][3])
            elif x == xr:
                cv.dot(x, y, P["teal"][0])
            elif x < s1:
                # Sunlit left-front verdigris copper facet
                c = P["teal"][5] if (dy < 5 or x < xl + 3) else P["teal"][4]
                if (x + dy) % 5 == 0:
                    c = P["midori"][6]
                cv.dot(x, y, c)
            elif x == s1:
                # Burnished copper & brass left rib seam
                cv.dot(x, y, P["yellow"][4] if dy < 6 else P["orange"][4])
            elif x < s2:
                # Broad center verdigris facet with subtle warm copper patina flecks
                c = P["teal"][4] if dy < 4 else (P["teal"][3] if dy < 9 else P["teal"][2])
                if (x * 3 + dy * 2) % 11 == 0:
                    c = P["orange"][3]
                elif (x + dy) % 4 == 0:
                    c = P["midori"][4]
                cv.dot(x, y, c)
            elif x == s2:
                # Burnished copper right rib seam
                cv.dot(x, y, P["orange"][3] if dy < 7 else P["orange"][2])
            else:
                # Shaded right-front verdigris facet
                c = P["teal"][2] if dy < 5 else P["teal"][1]
                if x == xr - 1:
                    c = P["teal"][0]
                cv.dot(x, y, c)

    # Overhanging Octagonal Brass & Copper Cornice + Telegraph Emblem Medallion (y=17..20)
    cv.hline(6, 40, 17, P["yellow"][4])
    cv.hline(6, 22, 17, P["yellow"][5])
    cv.hline(6, 40, 18, P["orange"][3])
    cv.hline(7, 39, 19, P["yellow"][2])
    # Scalloped brass dentils under eaves
    for dx in range(8, 39, 2):
        cv.dot(dx, 19, P["yellow"][4] if dx < 26 else P["yellow"][3])
        cv.dot(dx + 1, 19, P["darkwood"][1])
    # Central circular brass crest medallion (x=20..26, y=14..19) with pixel lightning/gear icon
    cv.rect(21, 14, 25, 19, P["yellow"][3])
    cv.hline(22, 24, 13, P["yellow"][5])
    cv.rect(22, 15, 24, 18, P["teal"][1])
    cv.dot(23, 15, P["yellow"][5])           # tiny brass lightning/telegraph spark icon
    cv.dot(22, 16, P["yellow"][5])
    cv.dot(23, 16, P["white"][6])
    cv.dot(24, 17, P["yellow"][5])
    cv.dot(23, 18, P["yellow"][4])

    # 3) Octagonal Walnut & Brass Body (Left Facet x=9..14, Front x=15..31, Right x=32..37, y=20..42)
    # Walnut timber framing
    cv.rect(9, 20, 14, 42, P["wood"][3])     # left angled facet
    cv.rect(15, 20, 31, 42, P["wood"][2])    # front main facet
    cv.rect(32, 20, 37, 42, P["darkwood"][2])  # right shaded angled facet
    cv.vline(9, 20, 42, P["wood"][4])
    cv.vline(37, 20, 42, P["darkwood"][0])

    # Four vertical gleaming brass corner pilasters separating octagonal facets
    for px, p_hi, p_sh in [
        (9, P["yellow"][4], P["yellow"][2]),
        (15, P["yellow"][5], P["yellow"][3]),
        (31, P["yellow"][4], P["yellow"][2]),
        (36, P["yellow"][2], P["yellow"][1]),
    ]:
        cv.vline(px, 20, 42, p_hi)
        if px in (15, 31):
            cv.vline(px + 1, 20, 42, p_sh)

    # Left & Right Mullioned Glass Side Windows (y=21..31)
    cv.rect(10, 21, 14, 31, P["glass"][3])
    cv.line(10, 24, 13, 21, P["glass"][6])   # crisp diagonal window reflection
    cv.line(10, 29, 14, 25, P["glass"][5])
    cv.hline(10, 14, 26, P["yellow"][3])     # brass window mullion

    cv.rect(33, 21, 35, 31, P["glass"][1])
    cv.line(33, 25, 35, 23, P["glass"][4])
    cv.hline(33, 35, 26, P["yellow"][2])

    # Front Gaslit Service Window + Brass Mullion Transom + Telegraph Ticker Inside (x=17..30, y=21..31)
    # Upper arched/mullioned transom panes (y=21..24)
    cv.rect(17, 21, 30, 24, P["orange"][4])
    cv.rect(18, 22, 29, 23, P["yellow"][5])  # warm interior gaslight ceiling glow
    for mx in (20, 23, 26):
        cv.vline(mx, 21, 24, P["yellow"][2]) # brass transom mullions
    cv.hline(17, 30, 24, P["wood"][1])

    # Open service counter interior (y=25..31)
    cv.rect(17, 25, 30, 31, P["cha"][2])
    cv.rect(18, 25, 29, 27, P["orange"][3])  # warm back-wall glow
    # Brass clockwork telegraph ticker under glass dome on counter (x=20..24, y=26..31)
    cv.rect(20, 29, 24, 31, P["wood"][4])
    cv.rect(21, 26, 23, 29, P["glass"][5])   # glass bell jar
    cv.dot(21, 26, P["white"][6])
    cv.dot(22, 28, P["yellow"][5])           # brass ticker wheel
    cv.line(24, 29, 27, 31, P["cream"][6])   # curling white telegraph paper tape!
    # Interior hanging broadsheets on back rack (x=26..29, y=26..30)
    cv.rect(26, 26, 29, 30, P["cream"][5])
    cv.hline(27, 28, 27, P["kuro"][2])       # layout rule (no letters)
    cv.hline(27, 28, 29, P["cream"][3])

    # 4) Projecting Brass Counter Ledge & Walnut Wainscot Panels (y=32..42)
    cv.hline(13, 33, 32, P["yellow"][5])
    cv.hline(13, 33, 33, P["yellow"][3])
    cv.hline(14, 32, 34, P["darkwood"][1])

    # Carved walnut lower panels with inset brass decorative frames
    cv.rect(17, 35, 29, 41, P["darkwood"][2])
    cv.hline(18, 28, 36, P["yellow"][3])
    cv.hline(18, 28, 40, P["yellow"][1])
    cv.vline(18, 36, 40, P["yellow"][3])
    cv.vline(28, 36, 40, P["yellow"][1])
    cv.vline(23, 36, 40, P["yellow"][2])     # twin brass panel divider
    # Side facet brass wainscot accents
    cv.rect(11, 35, 13, 40, P["yellow"][2])
    cv.rect(33, 35, 35, 40, P["yellow"][1])

    # 5) Hanging Warm Brass Street Lamp on Right Bracket (x=37..43, y=21..29)
    cv.hline(37, 41, 21, P["kuro"][2])
    cv.dot(39, 22, P["yellow"][3])
    cv.dot(41, 22, P["orange"][4])
    cv.hline(39, 43, 23, P["orange"][4])     # copper lantern cap
    cv.dot(40, 23, P["yellow"][5])
    cv.rect(40, 24, 42, 27, P["yellow"][4])  # glowing amber lantern glass
    cv.dot(41, 25, P["white"][6])            # bright gas flame core
    cv.dot(41, 26, P["yellow"][5])
    cv.hline(40, 42, 28, P["yellow"][2])
    cv.dot(41, 29, P["yellow"][1])

    # 6) Stacked Broadsheet Newspaper Bundles (Front-Left Rack x=3..14 & Right Bundle x=34..42)
    # Wrought-iron sidewalk broadsheet stand on front-left (x=3..14, y=34..45)
    cv.rect(3, 35, 13, 44, P["kuro"][2])
    cv.vline(3, 35, 45, P["kuro"][4])
    cv.vline(13, 35, 45, P["kuro"][1])
    # Two thick 3/4 stacks of broadsheet newspapers tied with red/hemp twine
    # Left stack (x=4..12, y=33..43): visible 3/4 top sheet (y=33..36) + layered page edges (y=37..43)
    cv.poly([(5, 33), (13, 33), (12, 36), (4, 36)], P["cream"][6])
    cv.hline(6, 11, 34, P["kuro"][2])        # pixel masthead bar (zero letters!)
    cv.dot(6, 35, P["red"][3])               # tiny red stamp block
    cv.hline(8, 11, 35, P["cream"][3])       # column rule
    cv.rect(4, 37, 12, 43, P["cream"][4])    # layered paper stack front
    for py in (38, 40, 42):
        cv.hline(4, 12, py, P["cream"][2])   # crisp paper bundle strata
    # Crossed twine tying the bundle
    cv.vline(8, 33, 43, P["maple"][3])
    cv.hline(4, 12, 39, P["maple"][2])

    # Second smaller broadsheet bundle stacked beside kiosk right plinth (x=34..42, y=38..45)
    cv.poly([(35, 38), (42, 38), (41, 40), (34, 40)], P["cream"][6])
    cv.hline(36, 40, 39, P["kuro"][2])       # masthead rule
    cv.rect(34, 41, 41, 44, P["cream"][4])
    cv.hline(34, 41, 42, P["cream"][2])
    cv.hline(34, 41, 44, P["cream"][1])
    cv.vline(38, 38, 44, P["cha"][4])        # hemp twine wrap

    # Tiny folded newspaper resting on brass counter ledge (x=15..19, y=31..32)
    cv.hline(15, 19, 31, P["cream"][6])
    cv.dot(16, 31, P["kuro"][2])

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("sp-ogv2-steam-carriage-r.png", gen_steam_carriage_r),
        ("sp-ogv2-mini-airship-skiff.png", gen_mini_airship_skiff),
        ("sp-ogv2-gaslamp-gauge-pillar.png", gen_gaslamp_gauge_pillar),
        ("sp-ogv2-steam-vent-manhole.png", gen_steam_vent_manhole),
        ("sp-ogv2-coal-hopper-cart.png", gen_coal_hopper_cart),
        ("sp-ogv2-newsboy-kiosk-brass.png", gen_newsboy_kiosk_brass),
    ]

    failed = False
    print(
        f"{'Sprite':<34} {'Size':<8} {'Opaque':>7} {'Colors':>7} "
        f"{'PV':>4} {'AV':>4} {'Black':>6}  {'Status':<6}  {'SHA256'}"
    )
    print("-" * 144)
    for filename, fn in specs:
        cv = fn()
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<34} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>7} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>6}  {status:<6}  {rep.pixel_sha256}"
        )
        if not rep.ok:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
