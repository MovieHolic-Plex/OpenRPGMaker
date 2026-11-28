#!/usr/bin/env python3
"""OGv2 Phase 6 W08: Sci-Fi Station Exterior Modules, Shuttle, Mech Gantry, Rover & Turret.

Pure 1-Pass procedural pixel architect targeting fable-city.json with zero pure black
and strict binary alpha (0 or 255).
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
    """Strict palette-locked RGBA pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int], thick: int = 1) -> None:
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

    def poly(self, pts: list[tuple[float, float]], c: tuple[int, int, int, int]) -> None:
        if len(pts) < 3:
            return
        ymin = max(0, int(math.floor(min(y for _, y in pts))))
        ymax = min(self.h - 1, int(math.ceil(max(y for _, y in pts))))
        n = len(pts)
        for y in range(ymin, ymax + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[i] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[i + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    self.px[y][x] = c

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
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

    def ellipse_ring(
        self, cx: float, cy: float, rx: float, ry: float, inner_ratio: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        r2_min = inner_ratio * inner_ratio
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                d2 = dx * dx + dy * dy
                if r2_min <= d2 <= 1.0:
                    self.px[y][x] = c

    def chamfer_box(self, x0: int, y0: int, x1: int, y1: int, ch: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, ch - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, c)

    def draw_01(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        """Crisp 3x5 numeral '01' emblem (no English letters)."""
        # '0' at x..x+2, y..y+4
        self.hline(x, x + 2, y, c)
        self.hline(x, x + 2, y + 4, c)
        self.vline(x, y, y + 4, c)
        self.vline(x + 2, y, y + 4, c)
        # '1' at x+4..x+5
        self.p(x + 4, y + 1, c)
        self.vline(x + 5, y, y + 4, c)
        self.hline(x + 4, x + 6, y + 4, c)

    def outline_opaque(self, dark: tuple[int, int, int, int]) -> None:
        """Soft inner-safe silhouette outline only on transparent border neighbors where needed."""
        pass

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


def draw_hazard_h(cv: Canvas, x0: int, y0: int, x1: int, y1: int, period: int = 4) -> None:
    y_hi = R["yellow"][4]
    y_md = R["yellow"][3]
    k_dk = R["kuro"][1]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            band = ((x + y) // (period // 2)) % 2
            if band == 0:
                cv.p(x, y, y_hi if y == y0 else y_md)
            else:
                cv.p(x, y, k_dk)


# ==============================================================================
# 1. sf-ogv2-bld-comms-relay-dome.png (96x112, 6x7 tiles)
# ==============================================================================
def build_comms_relay_dome() -> Path:
    cv = Canvas(96, 112)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    kw = R["kawara"]
    gl = R["glass"]
    tl = R["teal"]
    yl = R["yellow"]
    rd = R["red"]
    nv = R["navy"]

    # Ground drop shadow (bottom-right weighted 3/4 footprint + central airlock ramp)
    cv.chamfer_box(6, 98, 93, 108, 8, ink[0])
    cv.chamfer_box(31, 104, 66, 111, 3, ink[0])

    # Main module armored lower plinth & side chamfered buttresses (y=62..105, x=5..90)
    # Outer octagonal lower hull silhouette
    hull_pts = [(13, 30), (82, 30), (90, 38), (90, 97), (82, 105), (13, 105), (5, 97), (5, 38)]
    cv.poly(hull_pts, kuro[0])

    # Front & angled side walls (y=60..104)
    # Left SW angled buttress (x=6..16, y=54..103) - lit mid-bright
    cv.poly([(6, 39), (15, 48), (15, 103), (6, 96)], kw[4])
    cv.poly([(7, 41), (14, 48), (14, 101), (7, 95)], cw[2])
    for sy in (62, 74, 86):
        cv.line(7, sy, 14, sy + 5, kw[2])
        cv.line(7, sy + 1, 14, sy + 6, cw[4])

    # Right SE angled buttress (x=80..89, y=54..103) - shaded side
    cv.poly([(80, 48), (89, 39), (89, 96), (80, 103)], kw[2])
    cv.poly([(81, 48), (88, 41), (88, 95), (81, 101)], kw[3])
    for sy in (62, 74, 86):
        cv.line(81, sy + 5, 88, sy, kuro[1])
        cv.line(81, sy + 6, 88, sy + 1, kw[4])

    # Main South Front Elevation (x=15..80, y=62..104)
    cv.rect(15, 62, 80, 104, kuro[1])
    cv.rect(16, 63, 79, 102, cw[2])
    # Top cornice shadow under 3/4 roof overhang
    cv.rect(16, 63, 79, 65, kw[2])
    cv.hline(16, 79, 66, cw[4])
    # Armor plate horizontal seams & rivets
    for py in (75, 87):
        cv.hline(16, 79, py, kw[3])
        cv.hline(16, 79, py + 1, cw[4])
    # Vertical structural ribs flanking center airlock
    for rx in (16, 29, 66, 79):
        cv.rect(rx, 64, rx + 1, 102, steel[2])
        cv.vline(rx, 64, 102, steel[4])

    # Lower armored foundation skirt & hazard stripes (x=15..80, y=97..104)
    cv.rect(15, 97, 80, 104, steel[1])
    cv.hline(15, 80, 97, steel[4])
    draw_hazard_h(cv, 17, 99, 30, 102, 4)
    draw_hazard_h(cv, 65, 99, 78, 102, 4)

    # Left & Right Recessed Comms Telemetry Bays (x=18..28 and x=68..77, y=68..95)
    # Left bay: numeral '01' + glowing cyan status strips + louver vent
    cv.rect(19, 68, 27, 75, cw[3])
    cv.draw_01(20, 69, nv[2])
    # Glowing cyan status strip bank (left & right symmetrical telemetry bars)
    for bx0, bx1 in ((18, 28), (68, 78)):
        cv.rect(bx0, 77, bx1, 85, kuro[0])
        cv.rect(bx0 + 1, 78, bx1 - 1, 80, gl[4])
        cv.hline(bx0 + 2, bx1 - 2, 79, tl[5])
        cv.p(bx0 + 2, 79, wh[6])
        cv.rect(bx0 + 1, 82, bx1 - 1, 84, gl[3])
        cv.hline(bx0 + 2, bx1 - 3, 83, tl[4])
        # Cooling louver vents below status strip
        cv.rect(bx0, 88, bx1, 95, kuro[1])
        for ly in range(89, 95, 2):
            cv.hline(bx0 + 1, bx1 - 1, ly, steel[3])

    # Right bay upper emblem: clean geometric diamond-cross dish icon (x=69..77, y=68..75)
    cv.rect(69, 68, 77, 75, cw[3])
    cv.line(71, 73, 75, 69, nv[3])
    cv.line(71, 69, 75, 73, tl[3])
    cv.p(73, 71, wh[6])

    # ==========================================================================
    # 3/4 Armored Titanium Roof Deck (x=6..89, y=28..62) — ~34px tall top plane!
    # ==========================================================================
    roof_outer = [(14, 28), (81, 28), (89, 36), (89, 53), (80, 62), (15, 62), (6, 53), (6, 36)]
    cv.poly(roof_outer, steel[1])
    roof_top = [(15, 29), (80, 29), (88, 37), (88, 52), (79, 60), (16, 60), (7, 52), (7, 37)]
    cv.poly(roof_top, cw[3])
    # Top-left bright specular parapet rim
    cv.line(15, 29, 80, 29, wh[6])
    cv.line(7, 37, 15, 29, wh[5])
    cv.line(7, 37, 7, 52, cw[5])
    # Inner recessed titanium equipment deck
    deck_in = [(18, 32), (77, 32), (84, 39), (84, 50), (77, 57), (18, 57), (11, 50), (11, 39)]
    cv.poly(deck_in, kw[5])
    cv.hline(18, 77, 32, steel[2])
    cv.hline(18, 77, 57, cw[5])
    # Armor deck grid seams
    for gx in (28, 48, 66):
        cv.vline(gx, 33, 56, kw[4])
        cv.vline(gx + 1, 33, 56, cw[4])
    cv.hline(12, 83, 45, kw[4])
    cv.hline(12, 83, 46, cw[4])

    # Roof glowing cyan conduit channels feeding the dish & mast
    cv.rect(42, 44, 69, 47, kuro[1])
    cv.hline(43, 68, 45, tl[4])
    cv.hline(43, 68, 46, gl[5])

    # Roof corner exhaust vents & warning strobes
    for vx, vy in ((13, 36), (13, 49)):
        cv.rect(vx, vy, vx + 7, vy + 4, kuro[1])
        cv.hline(vx + 1, vx + 6, vy + 1, steel[3])
        cv.hline(vx + 1, vx + 6, vy + 3, steel[3])
    # Corner navigation beacons
    cv.rect(15, 30, 17, 31, rd[4])
    cv.p(16, 30, rd[5])
    cv.rect(78, 30, 80, 31, rd[4])
    cv.p(79, 30, rd[5])
    cv.rect(16, 58, 18, 59, tl[5])
    cv.rect(77, 58, 79, 59, tl[5])

    # ==========================================================================
    # Central Protruding Airlock Vestibule (dx=2..3 -> x=32..63, y=68..109)
    # ==========================================================================
    # 3/4 Airlock Hood Roof (y=67..75)
    cv.poly([(34, 67), (61, 67), (64, 72), (31, 72)], kuro[0])
    cv.poly([(35, 68), (60, 68), (63, 72), (32, 72)], cw[4])
    cv.hline(35, 60, 68, wh[6])
    cv.rect(39, 69, 56, 71, gl[4])
    cv.hline(41, 54, 70, tl[5])

    # Airlock Front Portal Frame (x=32..63, y=73..107)
    cv.rect(31, 73, 64, 106, kuro[0])
    cv.rect(32, 73, 63, 105, steel[3])
    cv.hline(32, 63, 73, cw[5])
    cv.vline(32, 73, 105, cw[4])
    cv.vline(63, 73, 105, steel[1])
    # Overhead airlock status bar
    cv.rect(36, 75, 59, 78, kuro[1])
    cv.hline(38, 57, 76, tl[5])
    cv.hline(38, 57, 77, gl[4])
    # Recessed blast door pocket (x=36..59, y=80..104)
    cv.rect(36, 80, 59, 104, kuro[1])
    # Twin interlocking blast doors
    cv.rect(37, 81, 47, 103, cw[2])
    cv.rect(48, 81, 58, 103, cw[1])
    cv.vline(47, 81, 103, kuro[0])
    cv.vline(48, 81, 103, cw[4])
    # Interlocking center diamond clasp + cyan window slits
    cv.rect(45, 90, 50, 95, steel[2])
    cv.rect(46, 91, 49, 94, tl[4])
    cv.p(47, 92, wh[6])
    cv.rect(39, 84, 44, 87, gl[2])
    cv.hline(40, 43, 85, gl[5])
    cv.rect(51, 84, 56, 87, gl[2])
    cv.hline(52, 55, 85, gl[5])
    # Biometric access pad on right jamb
    cv.rect(60, 88, 62, 93, kuro[0])
    cv.p(61, 89, tl[5])
    cv.p(61, 91, yl[4])
    # Ribbed steel threshold ramp (x=33..62, y=105..109)
    cv.poly([(33, 105), (62, 105), (64, 109), (31, 109)], kuro[0])
    cv.poly([(34, 105), (61, 105), (63, 108), (32, 108)], steel[3])
    for rx in range(35, 61, 3):
        cv.vline(rx, 106, 108, steel[5])

    # ==========================================================================
    # Crown 1: Steerable White-and-Cyan Parabolic Dish (x=12..62, y=3..53)
    # ==========================================================================
    # Heavy rotary azimuth turret base on roof (cx=37, cy=46)
    cv.ellipse(38, 47, 15, 8, kuro[0])
    cv.ellipse(37, 45, 14, 7, steel[2])
    cv.ellipse(37, 43, 12, 6, steel[4])
    cv.ellipse(37, 42, 9, 4, cw[3])
    # Elevation yoke arms supporting the dish
    cv.rect(31, 30, 35, 43, steel[2])
    cv.vline(32, 30, 42, cw[4])
    cv.rect(40, 30, 44, 43, steel[1])
    cv.vline(41, 30, 42, steel[3])

    # Tilted 3/4 Parabolic Reflector Bowl aimed toward upper-right deep space
    # Back housing shell (lower-left shadow rim)
    cv.ellipse(35, 25, 22, 16, kuro[0])
    cv.ellipse(35, 25, 21, 15, kw[3])
    # Front concave dish face (shifted +2,-2 toward upper-right)
    dcx, dcy, drx, dry = 37.0, 23.0, 21.0, 15.0
    for y in range(6, 41):
        for x in range(14, 61):
            dx = (x - dcx) / drx
            dy = (y - dcy) / dry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.86:
                    # Outer titanium rim (top-left lit, bottom-right shaded)
                    cv.p(x, y, wh[6] if (dx + dy) < 0.1 else cw[3])
                elif 0.52 <= d2 <= 0.62:
                    # Cyan telemetry concentrator ring!
                    cv.p(x, y, tl[5] if (dx + dy) < 0 else gl[4])
                else:
                    # Smooth concave reflector shading
                    illum = -0.55 * dx - 0.55 * dy + 0.25 * d2
                    if illum > 0.22:
                        cv.p(x, y, wh[6])
                    elif illum > 0.02:
                        cv.p(x, y, cw[5])
                    elif illum > -0.18:
                        cv.p(x, y, cw[4])
                    elif illum > -0.36:
                        cv.p(x, y, cw[3])
                    else:
                        cv.p(x, y, cw[2])

    # Radial parabolic rib seams + cyan crosshairs
    for tx, ty in ((37, 9), (37, 37), (17, 23), (57, 23), (23, 13), (51, 33)):
        cv.line(37, 23, tx, ty, cw[2])
    cv.line(23, 33, 51, 13, gl[5])

    # Central dish feed horn hub + tripod struts + sub-reflector tip (upper-right focal point)
    cv.ellipse(37, 23, 4, 3, kuro[1])
    cv.ellipse(37, 23, 2.5, 2, tl[5])
    fx, fy = 46, 14
    cv.line(24, 15, fx, fy, steel[2])
    cv.line(37, 35, fx, fy, steel[2])
    cv.line(50, 28, fx, fy, steel[3])
    cv.line(25, 15, fx - 1, fy, cw[5])
    # Focal sub-reflector & glowing cyan beacon emitter
    cv.ellipse(fx, fy, 3.2, 2.5, kuro[0])
    cv.ellipse(fx, fy, 2.2, 1.6, tl[5])
    cv.p(fx, fy, wh[6])
    cv.p(fx + 1, fy - 1, gl[6])

    # ==========================================================================
    # Crown 2: Phased-Array Radar Mast (x=64..85, y=4..48)
    # ==========================================================================
    # Anchored mast pedestal on roof right (cx=74, cy=44)
    cv.ellipse(74, 45, 7, 4, kuro[0])
    cv.ellipse(74, 44, 6, 3, steel[3])
    cv.ellipse(74, 43, 4, 2, cw[4])
    # Vertical lattice mast spine (x=72..76, y=8..43)
    cv.rect(72, 9, 76, 43, kuro[1])
    cv.vline(73, 9, 43, steel[4])
    cv.vline(75, 9, 43, steel[2])
    for my in range(13, 42, 4):
        cv.line(72, my, 76, my + 2, cw[4])

    # 3 Tiered Horizontal Phased-Array Transceiver Bars (y=13..17, 21..25, 29..33)
    for idx, (ay, hw) in enumerate(((13, 8), (21, 10), (29, 9))):
        ax0, ax1 = 74 - hw, 74 + hw
        cv.rect(ax0 - 1, ay - 1, ax1 + 1, ay + 4, kuro[0])
        cv.rect(ax0, ay, ax1, ay + 3, cw[4])
        cv.hline(ax0, ax1, ay, wh[6])
        # Cyan phased-array emitter cells
        for cxp in range(ax0 + 1, ax1, 3):
            cv.rect(cxp, ay + 1, cxp + 1, ay + 2, gl[4])
            cv.p(cxp, ay + 1, tl[5] if idx != 1 else wh[6])

    # Top omni-antenna spire & red anti-collision beacon (y=3..9)
    cv.vline(74, 4, 9, cw[5])
    cv.rect(73, 3, 75, 5, rd[4])
    cv.p(74, 3, rd[5])
    cv.p(74, 4, wh[6])

    out = OUT_DIR / "sf-ogv2-bld-comms-relay-dome.png"
    cv.save(out)
    return out


# ==============================================================================
# 2. sf-ogv2-bld-terra-biodome.png (96x96, 6x6 tiles)
# ==============================================================================
def build_terra_biodome() -> Path:
    cv = Canvas(96, 96)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    kw = R["kawara"]
    gl = R["glass"]
    tl = R["teal"]
    fol = R["foliage"]
    gr = R["green"]
    og = R["orange"]
    yl = R["yellow"]
    soil = R["soil"]
    pk = R["pink"]

    # Ground shadow (hexagonal base + south airlock vestibule)
    hex_shadow = [(22, 42), (75, 42), (93, 58), (77, 88), (20, 88), (6, 58)]
    cv.poly(hex_shadow, ink[0])
    cv.chamfer_box(31, 86, 66, 94, 3, ink[0])

    # ==========================================================================
    # Hexagonal Pressurized Base Ring (y=52..86, x=5..90)
    # ==========================================================================
    # Base vertices at dome equator (y_eq) and ground floor (y_bot):
    # W=(6,52), SW=(22,67), SE=(73,67), E=(89,52)
    # Left SW angled facet (x=6..22) - top-left lit white-steel
    cv.poly([(6, 52), (22, 67), (22, 85), (6, 70)], kuro[0])
    cv.poly([(7, 54), (21, 67), (21, 83), (7, 70)], cw[3])
    cv.line(7, 54, 21, 67, wh[5])
    # External O2 / hydro tank pods on left facet
    for tx, ty in ((9, 60), (14, 65)):
        cv.rect(tx, ty, tx + 3, ty + 10, kuro[1])
        cv.rect(tx + 1, ty + 1, tx + 2, ty + 9, tl[4])
        cv.p(tx + 1, ty + 2, wh[6])

    # Right SE angled facet (x=73..89) - shaded cool slate
    cv.poly([(73, 67), (89, 52), (89, 70), (73, 85)], kuro[0])
    cv.poly([(74, 67), (88, 54), (88, 70), (74, 83)], kw[3])
    cv.line(74, 67, 88, 54, cw[3])
    # External amber nutrient pump manifold on right facet
    for tx, ty in ((77, 65), (82, 60)):
        cv.rect(tx, ty, tx + 3, ty + 10, kuro[1])
        cv.rect(tx + 1, ty + 1, tx + 2, ty + 9, og[3])
        cv.p(tx + 1, ty + 2, yl[4])

    # South Front Hexagonal Wall (x=22..73, y=67..86)
    cv.rect(22, 67, 73, 86, kuro[0])
    cv.rect(23, 68, 72, 84, cw[2])
    cv.hline(23, 72, 68, wh[5])
    cv.hline(23, 72, 76, kw[3])
    cv.hline(23, 72, 77, cw[4])
    cv.rect(23, 82, 72, 85, steel[2])
    # Flanking illuminated status vents on front wall
    for vx in (25, 65):
        cv.rect(vx, 71, vx + 5, 75, kuro[1])
        cv.hline(vx + 1, vx + 4, 72, tl[5])
        cv.hline(vx + 1, vx + 4, 74, gr[4])

    # ==========================================================================
    # 3/4 Geodesic Tinted Cyan Glass Dome & Lush Interior (x=6..89, y=6..67)
    # ==========================================================================
    # Dome silhouette: wide 3/4 arch rising from hexagonal equator (W=6,52 .. SW=22,67 .. SE=73,67 .. E=89,52)
    # up through NW=(18,22), N_top=(47.5, 6), NE=(77,22).
    cx, cy_eq = 47.5, 48.0
    rx_d, ry_up, ry_dn = 41.5, 41.0, 20.0

    def inside_dome(px: float, py: float) -> float:
        dx = (px - cx) / rx_d
        dy = (py - cy_eq) / (ry_up if py <= cy_eq else ry_dn)
        return dx * dx + dy * dy

    # 1) Base tinted cyan glass interior atmosphere
    for y in range(6, 69):
        for x in range(5, 91):
            d2 = inside_dome(x, y)
            if d2 <= 1.04:
                if d2 > 0.96:
                    cv.p(x, y, gl[0])
                else:
                    # Deep pressurized cyan glass gradient
                    shade = (x - cx) / rx_d * 0.35 + (y - 26) / 40.0 * 0.45
                    if shade < -0.15:
                        cv.p(x, y, gl[3])
                    elif shade < 0.15:
                        cv.p(x, y, gl[2])
                    else:
                        cv.p(x, y, gl[1])

    # 2) Interior Terraced Soil Planter Beds & Central Hydroponic Core (3/4 ellipses)
    # Outer lower terrace ring (cx=48, cy=48, rx=34, ry=14)
    cv.ellipse(48, 49, 34, 14, soil[1])
    cv.ellipse(48, 47, 33, 13, fol[1])
    # Lush outer terraced foliage clusters
    clusters_outer = [
        (19, 45, 5), (25, 51, 6), (33, 55, 6), (42, 57, 6), (53, 57, 6),
        (62, 55, 6), (70, 51, 6), (76, 45, 5), (24, 39, 5), (71, 39, 5),
        (33, 35, 5), (62, 35, 5), (48, 33, 6),
    ]
    for fx, fy, fr in clusters_outer:
        cv.ellipse(fx, fy + 1, fr, fr * 0.72, fol[1])
        cv.ellipse(fx, fy, fr - 0.5, fr * 0.65, fol[3])
        cv.ellipse(fx - 1, fy - 1, fr * 0.65, fr * 0.48, fol[5])
        cv.p(int(fx - 2), int(fy - 2), fol[6])
        cv.p(int(fx + 1), int(fy - 1), gr[4])

    # Amber Irrigation Ring inside mid-dome (cx=48, cy=43, rx=28, ry=11)
    cv.ellipse_ring(48, 44, 28.5, 11.5, 0.84, og[1])
    cv.ellipse_ring(48, 43, 28.0, 11.0, 0.85, og[4])
    cv.ellipse_ring(48, 42.5, 27.5, 10.5, 0.91, yl[4])
    # Irrigation mist nozzles & cyan water droplets around the amber ring
    for ang_deg in range(15, 360, 45):
        rad = math.radians(ang_deg)
        nx = int(round(48 + 27.5 * math.cos(rad)))
        ny = int(round(43 + 10.8 * math.sin(rad)))
        cv.p(nx, ny, yl[5])
        cv.p(nx, ny + 2, gl[6])

    # Second elevated oxygen-plant terrace + central lush canopy tree/fern crown
    cv.ellipse(48, 42, 21, 8.5, soil[2])
    clusters_inner = [
        (33, 41, 5), (40, 44, 5.5), (48, 45, 6), (56, 44, 5.5), (62, 41, 5),
        (38, 36, 5), (58, 36, 5), (48, 35, 7), (44, 31, 5), (52, 31, 5), (48, 28, 5),
    ]
    for i, (fx, fy, fr) in enumerate(clusters_inner):
        cv.ellipse(fx, fy + 1, fr, fr * 0.75, fol[2])
        cv.ellipse(fx, fy, fr * 0.85, fr * 0.65, gr[3] if i % 2 == 0 else fol[4])
        cv.ellipse(fx - 1, fy - 1, fr * 0.55, fr * 0.42, fol[6] if i % 2 == 0 else gr[5])
        if i % 3 == 0:
            cv.p(int(fx + 1), int(fy - 1), yl[5])
        elif i % 3 == 1:
            cv.p(int(fx - 1), int(fy), pk[4])

    # 3) Crisp Tinted Cyan Glass Specular Glare Streaks (pixel-art diagonal sheen)
    glare_lines = [
        (16, 36, 28, 22), (17, 36, 29, 22),
        (26, 54, 42, 36), (27, 54, 43, 36),
        (56, 56, 70, 40),
        (60, 32, 70, 21),
    ]
    for x0, y0, x1, y1 in glare_lines:
        cv.line(x0, y0, x1, y1, gl[5])
    cv.line(18, 33, 26, 24, gl[6])
    cv.line(29, 51, 39, 39, gl[6])
    cv.line(20, 31, 24, 26, wh[6])

    # 4) White-Steel Geodesic Dome Structural Frame & 3/4 Top Crown Cap!
    # Latitude compression rings (upper ring cy=28, mid ring cy=41, equator rim)
    cv.ellipse_ring(47.5, 29, 31.5, 11.0, 0.90, steel[2])
    cv.ellipse_ring(47.5, 28, 31.5, 11.0, 0.91, cw[4])

    # Meridian white-steel ribs radiating from 3/4 top cap (cx=47.5, cy=17) to base vertices
    cap_pts = [(33, 17), (41, 22), (54, 22), (62, 17), (54, 12), (41, 12)]
    eq_pts = [(6, 52), (22, 67), (73, 67), (89, 52), (77, 25), (18, 25)]
    for (cx0, cy0), (ex0, ey0) in zip(cap_pts, eq_pts):
        cv.line(cx0, cy0 + 1, ex0, ey0 + 1, steel[1])
        cv.line(cx0, cy0, ex0, ey0, cw[4] if ex0 < 60 else cw[3])
    # Extra front center meridian split ribs
    cv.line(47, 22, 47, 62, steel[1])
    cv.line(48, 22, 48, 62, cw[4])

    # Outer geodesic arch silhouette rim (white-steel armored arch band)
    for deg in range(0, 360, 1):
        rad = math.radians(deg)
        rx = rx_d
        ry = ry_up if math.sin(rad) < 0 else ry_dn
        px = int(round(cx + rx * math.cos(rad)))
        py = int(round(cy_eq + ry * math.sin(rad)))
        if py <= 67:
            cv.p(px, py, kuro[0])
            in_x = int(round(cx + (rx - 1.3) * math.cos(rad)))
            in_y = int(round(cy_eq + (ry - 1.3) * math.sin(rad)))
            cv.p(in_x, in_y, wh[5] if (px + py) < 88 else cw[3])

    # 3/4 Top Hexagonal Skylight Crown Cap (cx=47.5, cy=17) — unmistakable 3/4 top plane!
    crown_outer = [(31, 17), (40, 23), (55, 23), (64, 17), (55, 11), (40, 11)]
    crown_inner = [(35, 17), (42, 21), (53, 21), (60, 17), (53, 13), (42, 13)]
    cv.poly(crown_outer, steel[1])
    cv.poly([(x, y - 1) for x, y in crown_outer], cw[4])
    cv.line(31, 16, 40, 10, wh[6])
    cv.line(40, 10, 55, 10, wh[6])
    cv.poly(crown_inner, gl[4])
    cv.ellipse(47.5, 16.5, 6, 2.5, tl[5])
    cv.hline(45, 50, 16, wh[6])

    # ==========================================================================
    # Protruding Pressurized Airlock Vestibule (dx=2..3 -> x=32..63, y=60..92)
    # ==========================================================================
    # 3/4 Tunnel Roof Deck (x=33..62, y=60..70)
    cv.poly([(35, 60), (60, 60), (63, 69), (32, 69)], kuro[0])
    cv.poly([(36, 61), (59, 61), (62, 68), (33, 68)], cw[4])
    cv.hline(36, 59, 61, wh[6])
    cv.hline(34, 61, 65, cw[3])
    # Pressurized skylight strip on vestibule roof
    cv.rect(41, 63, 54, 66, gl[3])
    cv.hline(42, 53, 64, tl[5])

    # Airlock Front Frame & Twin Glazed Decontamination Doors (x=32..63, y=69..90)
    cv.rect(32, 69, 63, 90, kuro[0])
    cv.rect(33, 70, 62, 89, cw[3])
    cv.hline(33, 62, 70, wh[5])
    cv.vline(33, 70, 89, cw[5])
    cv.vline(62, 70, 89, steel[2])
    # Bio-safe green overhead beacon bar
    cv.rect(38, 72, 57, 74, kuro[1])
    cv.hline(40, 55, 73, gr[5])
    # Door recess & dual porthole doors
    cv.rect(37, 76, 58, 89, kuro[1])
    cv.rect(38, 77, 47, 88, cw[2])
    cv.rect(48, 77, 57, 88, cw[1])
    cv.vline(47, 77, 88, kuro[0])
    # Cyan/green glazed airlock windows showing plant glow
    cv.rect(40, 79, 45, 84, gl[3])
    cv.rect(41, 80, 44, 83, tl[5])
    cv.p(41, 80, wh[6])
    cv.rect(50, 79, 55, 84, gl[3])
    cv.rect(51, 80, 54, 83, tl[5])
    cv.p(51, 80, wh[6])
    # Steel docking threshold step (y=89..92)
    cv.poly([(34, 89), (61, 89), (63, 92), (32, 92)], kuro[0])
    cv.poly([(35, 89), (60, 89), (62, 91), (33, 91)], steel[4])
    for sx in range(36, 60, 4):
        cv.p(sx, 90, wh[5])

    out = OUT_DIR / "sf-ogv2-bld-terra-biodome.png"
    cv.save(out)
    return out


# ==============================================================================
# 3. sf-ogv2-shuttle-craft-docked.png (96x64, 6x4 tiles)
# ==============================================================================
def build_shuttle_craft_docked() -> Path:
    cv = Canvas(96, 64)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    kw = R["kawara"]
    gl = R["glass"]
    tl = R["teal"]
    nv = R["navy"]
    yl = R["yellow"]
    gr = R["green"]
    rd = R["red"]
    og = R["orange"]

    # Ground shadow under docked shuttle & landing skids (x=8..90, y=45..59)
    cv.ellipse(49, 52, 39, 7, ink[0])
    cv.ellipse(42, 54, 24, 5, ink[0])

    # ==========================================================================
    # Far-side (Port/North) Delta Wing & Twin Canted Tail Fins (y=6..24)
    # ==========================================================================
    # Far-side port stub delta wing peeking behind dorsal spine
    cv.poly([(24, 18), (44, 11), (58, 17), (52, 22)], kuro[0])
    cv.poly([(25, 18), (44, 12), (56, 17), (51, 21)], kw[5])
    cv.line(25, 18, 44, 12, cw[5])
    cv.rect(42, 12, 44, 13, rd[4])  # Port red nav strobe

    # Far-side canted vertical tail stabilizer (x=11..27, y=6..19)
    cv.poly([(11, 8), (20, 6), (29, 18), (16, 19)], kuro[0])
    cv.poly([(12, 8), (19, 7), (27, 17), (16, 18)], cw[3])
    cv.line(12, 8, 19, 7, wh[6])
    cv.line(14, 11, 22, 11, nv[3])

    # ==========================================================================
    # Deployed 3-Point Hydraulic Landing Gear Struts & Skids (y=43..57)
    # ==========================================================================
    for gx, gy_top, gy_pad in ((26, 42, 53), (47, 44, 55), (71, 39, 51)):
        # Oleo strut + diagonal brace
        cv.rect(gx, gy_top, gx + 2, gy_pad, kuro[0])
        cv.vline(gx + 1, gy_top, gy_pad, steel[5])
        cv.line(gx + 4, gy_top, gx + 1, gy_pad - 2, steel[3])
        cv.p(gx + 1, gy_top + 2, yl[4])
        # Flat landing footpad skid
        cv.rect(gx - 3, gy_pad, gx + 5, gy_pad + 2, kuro[0])
        cv.hline(gx - 2, gy_pad + 1, gx + 4, steel[4])

    # ==========================================================================
    # Main Sleek 3/4 Fuselage Facing Right (x=12..92, y=15..45)
    # ==========================================================================
    # Full fuselage silhouette (dark-slate chine & belly outline)
    fuse_sil = [
        (13, 21), (26, 16), (62, 16), (78, 21), (91, 30),
        (92, 34), (84, 40), (66, 43), (22, 43), (12, 38),
    ]
    cv.poly(fuse_sil, kuro[0])

    # 1) Broad 3/4 Dorsal Ceramic-White Top Hull Plane (y=17..30)
    dorsal_top = [
        (15, 22), (27, 17), (61, 17), (76, 22), (84, 27),
        (62, 30), (24, 30), (15, 27),
    ]
    cv.poly(dorsal_top, cw[4])
    # Top-left bright ceramic highlight & panel seams
    cv.line(27, 17, 61, 17, wh[6])
    cv.line(15, 22, 27, 17, wh[5])
    cv.hline(28, 60, 18, wh[5])
    for sx in (34, 48, 59):
        cv.line(sx, 17, sx - 2, 29, cw[2])
        cv.line(sx + 1, 17, sx - 1, 29, wh[5])

    # Dorsal circular orbital docking ring hatch (cx=42, cy=23)
    cv.ellipse(42, 23, 5.5, 3.2, steel[2])
    cv.ellipse(42, 23, 4.0, 2.2, cw[5])
    cv.ellipse(42, 23, 2.0, 1.2, kw[3])
    cv.p(42, 23, tl[4])
    # Crisp '01' hull identification on forward dorsal deck (x=51..57, y=20..24)
    cv.draw_01(51, 20, nv[2])

    # 2) Tinted Angular Armored Cockpit Canopy & Shark Nose Cone (x=61..91, y=19..39)
    canopy_pts = [(61, 20), (74, 21), (84, 27), (81, 33), (65, 33), (60, 28)]
    cv.poly(canopy_pts, kuro[0])
    canopy_glass = [(62, 21), (73, 22), (82, 27), (80, 32), (66, 32), (61, 28)]
    cv.poly(canopy_glass, gl[2])
    # Upper canopy facet lighter cyan + HUD glow + crisp diagonal glare
    cv.poly([(62, 21), (73, 22), (80, 26), (65, 26)], gl[4])
    cv.line(65, 30, 71, 22, gl[6])
    cv.line(66, 30, 72, 22, wh[6])
    cv.line(74, 31, 79, 26, gl[5])
    # Cockpit armored frame struts
    cv.line(69, 21, 68, 32, kuro[1])
    cv.line(76, 23, 75, 32, kuro[1])
    # Internal pilot HUD glow
    cv.hline(73, 77, 30, tl[5])
    cv.p(75, 29, og[4])

    # Sleek nose cone & dark-slate thermal heatshield chine (x=78..92, y=27..39)
    cv.poly([(81, 27), (91, 31), (91, 34), (83, 38), (78, 34)], cw[4])
    cv.line(81, 27, 91, 31, wh[6])
    cv.poly([(78, 34), (91, 33), (91, 35), (83, 39), (74, 39)], kuro[1])
    cv.hline(80, 89, 35, kuro[3])
    # Nose RCS thruster ports & pitot sensor
    cv.p(86, 32, kuro[0])
    cv.p(88, 32, kuro[0])
    cv.hline(91, 93, 32, steel[4])

    # 3) Starboard (Near-Side) Fuselage Cheek, Navy Stripe & Thermal Belly (x=18..82, y=29..43)
    cv.poly([(18, 29), (64, 30), (81, 34), (77, 41), (20, 42)], cw[2])
    # Navy & cyan squadron livery stripe along upper cheek
    cv.line(20, 31, 64, 32, nv[2])
    cv.line(20, 32, 64, 33, nv[3])
    cv.line(54, 33, 76, 35, tl[4])
    # Side crew airlock hatch (x=52..60, y=32..40)
    cv.rect(52, 32, 59, 40, steel[1])
    cv.rect(53, 33, 58, 39, cw[3])
    cv.rect(54, 34, 57, 36, gl[3])
    cv.p(55, 35, gl[6])
    # Dark-slate heatshield belly tiles (y=39..43)
    cv.rect(18, 39, 76, 42, kuro[1])
    for tx in range(20, 75, 5):
        cv.vline(tx, 39, 42, kuro[3])

    # ==========================================================================
    # Near-side Canted Tail Stabilizer & Stub Delta Wing (3/4 Top Plane!)
    # ==========================================================================
    # Near-side vertical/canted tail fin (x=14..30, y=11..28)
    cv.poly([(14, 13), (23, 11), (32, 26), (18, 27)], kuro[0])
    cv.poly([(15, 14), (22, 12), (30, 25), (19, 26)], cw[4])
    cv.line(15, 14, 22, 12, wh[6])
    cv.line(17, 18, 25, 18, nv[2])
    cv.line(17, 19, 26, 19, tl[4])

    # Near-side 3/4 Stub Delta Wing (x=24..62, y=33..50) — wide visible top surface!
    wing_sil = [(25, 34), (58, 35), (62, 39), (47, 50), (28, 50), (23, 45)]
    cv.poly(wing_sil, kuro[0])
    # Wing 3/4 top ceramic surface
    wing_top = [(26, 35), (57, 36), (60, 38), (46, 47), (29, 47), (25, 44)]
    cv.poly(wing_top, cw[4])
    cv.line(26, 35, 57, 36, wh[5])
    # Leading-edge dark-slate thermal armor along front-right edge (60,38 -> 46,49)
    cv.poly([(60, 38), (61, 39), (47, 49), (28, 49), (29, 47), (46, 47)], kuro[2])
    # Navy & yellow wing markings + aileron flap seams
    cv.line(31, 45, 53, 38, nv[3])
    cv.line(32, 46, 54, 39, yl[4])
    cv.line(34, 36, 30, 46, cw[2])
    cv.line(44, 36, 39, 46, cw[2])
    # Starboard green wingtip strobe
    cv.rect(44, 47, 46, 48, gr[4])
    cv.p(45, 47, gr[5])

    # ==========================================================================
    # Glowing Cyan Ion Thrusters at Stern (x=4..22, y=20..42)
    # ==========================================================================
    # Upper-far & lower-near octagonal armored engine nacelles
    for ny, nh in ((20, 9), (29, 12)):
        cv.chamfer_box(7, ny, 22, ny + nh, 2, kuro[0])
        cv.chamfer_box(8, ny + 1, 21, ny + nh - 1, 1, kuro[2])
        cv.hline(9, 20, ny + 1, steel[5])
        cv.hline(9, 20, ny + 2, steel[3])
        # Cooling ribs on nacelle jacket
        for rx in (12, 15, 18):
            cv.vline(rx, ny + 2, ny + nh - 2, kuro[0])

    # Brilliant Cyan Ion Thruster Exhaust Nozzles & Idle Plasma Glow (x=4..10)
    for cy_ion, ry_ion in ((24.5, 3.2), (35.0, 4.2)):
        cv.ellipse(8, cy_ion, 3.2, ry_ion, gl[3])
        cv.ellipse(7.5, cy_ion, 2.4, ry_ion * 0.78, gl[5])
        cv.ellipse(7.0, cy_ion, 1.6, ry_ion * 0.55, tl[5])
        cv.p(7, int(round(cy_ion)), wh[6])
        cv.p(6, int(round(cy_ion)), wh[6])
        cv.p(5, int(round(cy_ion)), gl[6])

    out = OUT_DIR / "sf-ogv2-shuttle-craft-docked.png"
    cv.save(out)
    return out


# ==============================================================================
# 4. sf-ogv2-exo-mech-gantry.png (64x64, 4x4 tiles)
# ==============================================================================
def build_exo_mech_gantry() -> Path:
    cv = Canvas(64, 64)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    kw = R["kawara"]
    gl = R["glass"]
    tl = R["teal"]
    nv = R["navy"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]

    # Ground drop shadow
    cv.chamfer_box(4, 51, 61, 62, 4, ink[0])

    # ==========================================================================
    # 3/4 Octagonal Hangar Maintenance Bay Deck Platform (x=4..59, y=45..60)
    # ==========================================================================
    cv.poly([(10, 45), (53, 45), (59, 50), (59, 57), (54, 60), (9, 60), (4, 57), (4, 50)], kuro[0])
    # 3/4 Top steel grating floor (y=46..56)
    cv.poly([(11, 46), (52, 46), (58, 50), (58, 55), (5, 55), (5, 50)], steel[2])
    cv.hline(11, 52, 46, steel[4])
    for gx in range(9, 56, 4):
        cv.vline(gx, 47, 55, kuro[1])
    cv.hline(7, 56, 51, kuro[1])
    # Front vertical hazard lip (y=56..59)
    draw_hazard_h(cv, 6, 56, 57, 59, 4)

    # ==========================================================================
    # Yellow-and-Slate Service Gantry Scaffold (Back, Towers, Catwalks, Bridge)
    # ==========================================================================
    # Rear cross-braced gantry frame behind mech (x=13..50, y=11..46)
    for gy in (18, 30, 42):
        cv.rect(12, gy, 51, gy + 2, kuro[1])
        cv.hline(12, 51, gy, steel[3])
    cv.line(14, 12, 49, 45, kuro[2])
    cv.line(49, 12, 14, 45, kuro[2])

    # Left & Right Vertical Yellow-and-Slate Gantry Towers (x=5..13 and x=50..58, y=6..54)
    for tx0 in (5, 50):
        cv.rect(tx0, 7, tx0 + 8, 54, kuro[0])
        # Outer & inner yellow box-girder columns
        cv.rect(tx0 + 1, 8, tx0 + 2, 53, yl[3])
        cv.vline(tx0 + 1, 8, 53, yl[4])
        cv.rect(tx0 + 6, 8, tx0 + 7, 53, yl[2])
        # Slate steel truss interior with X-braces
        cv.rect(tx0 + 3, 8, tx0 + 5, 53, steel[1])
        for by in range(10, 50, 8):
            cv.hline(tx0 + 1, tx0 + 7, by, yl[4])
            cv.line(tx0 + 3, by + 1, tx0 + 5, by + 7, steel[4])
            cv.line(tx0 + 5, by + 1, tx0 + 3, by + 7, steel[3])

    # Mid-level 3/4 Service Catwalks wrapping sides (y=29..35)
    for cx0, cx1 in ((6, 19), (44, 57)):
        cv.rect(cx0, 31, cx1, 35, kuro[0])
        # 3/4 top grating of catwalk
        cv.rect(cx0 + 1, 31, cx1 - 1, 33, steel[4])
        # Yellow safety handrail above catwalk
        cv.hline(cx0 + 1, cx1 - 1, 28, yl[4])
        cv.vline(cx0 + 1, 28, 31, yl[3])
        cv.vline(cx1 - 1, 28, 31, yl[3])
        cv.hline(cx0 + 1, cx1 - 1, 34, yl[3])
    # Diagnostic holo-console on right catwalk (x=47..52, y=24..29)
    cv.rect(47, 24, 52, 28, kuro[0])
    cv.rect(48, 25, 51, 27, gl[4])
    cv.hline(48, 50, 25, tl[5])

    # ==========================================================================
    # Unpiloted Heavy White/Navy Bipedal Exo-Mech Chassis (x=15..48, y=12..55)
    # ==========================================================================
    # 1) Heavy Bipedal Legs, Knee Pistons & Planted 3/4 Boots (y=35..55)
    for lx in (20, 35):
        # Hip/thigh joint
        cv.rect(lx + 1, 34, lx + 7, 40, kuro[1])
        cv.rect(lx + 2, 35, lx + 6, 39, cw[3])
        # Armored shin guard (navy + ceramic white) & hydraulic knee piston
        cv.rect(lx, 40, lx + 8, 49, kuro[0])
        cv.rect(lx + 1, 41, lx + 7, 48, nv[2])
        cv.rect(lx + 2, 40, lx + 6, 44, cw[4])
        cv.hline(lx + 2, lx + 6, 40, wh[5])
        cv.vline(lx + 1, 42, 48, steel[5])  # Chrome hydraulic cylinder
        # 3/4 Planted multi-toe mech footpad (y=49..55)
        cv.rect(lx - 1, 49, lx + 9, 55, kuro[0])
        cv.rect(lx, 50, lx + 8, 52, cw[4])  # Top 3/4 toe armor plane
        cv.hline(lx, lx + 8, 50, wh[5])
        cv.rect(lx, 53, lx + 8, 54, nv[1])
        cv.p(lx + 2, 54, yl[4])
        cv.p(lx + 6, 54, yl[4])

    # Pelvis / waist block (x=25..38, y=33..38)
    cv.rect(25, 33, 38, 38, kuro[0])
    cv.rect(26, 34, 37, 37, nv[3])
    cv.rect(29, 34, 34, 37, cw[3])
    cv.hline(30, 33, 35, yl[4])

    # 2) Heavy Torso, Dorsal Carapace & Open Unpiloted Cockpit Hatch (x=21..42, y=14..34)
    cv.chamfer_box(21, 15, 42, 34, 2, kuro[0])
    # 3/4 Top Dorsal Carapace & Reactor Vents (y=15..22)
    cv.rect(22, 16, 41, 22, cw[4])
    cv.hline(23, 40, 16, wh[6])
    cv.rect(23, 17, 26, 20, nv[2])
    cv.rect(37, 17, 40, 20, nv[2])
    # Mech sensor head turret nestled on top carapace (x=28..35, y=12..18)
    cv.rect(28, 12, 35, 18, kuro[0])
    cv.rect(29, 13, 34, 15, cw[5])
    cv.hline(29, 34, 13, wh[6])
    cv.rect(29, 16, 34, 17, gl[3])  # Standby dim cyan optical visor
    cv.p(30, 16, tl[4])

    # Chest armor cheeks flanking open cockpit
    cv.rect(22, 22, 26, 33, cw[3])
    cv.rect(37, 22, 41, 33, cw[2])
    cv.rect(23, 24, 25, 26, nv[3])
    cv.rect(38, 24, 40, 26, nv[3])

    # OPEN UNPILOTED COCKPIT CAVITY (x=26..37, y=22..33) + Raised Hinged Hatch!
    # Raised open hatch canopy above cavity (x=26..37, y=18..22)
    cv.rect(26, 18, 37, 22, kuro[0])
    cv.rect(27, 19, 36, 20, cw[5])
    cv.hline(27, 36, 21, yl[4])  # Open hatch inner hazard rim
    # Deep dark pilot seat recess (unpiloted!)
    cv.rect(26, 22, 37, 33, kuro[0])
    cv.rect(28, 23, 35, 31, kuro[1])
    cv.rect(29, 24, 34, 29, kw[2])  # Empty contoured pilot seatback
    # Empty orange 4-point safety harness straps on seat!
    cv.vline(30, 24, 29, og[4])
    cv.vline(33, 24, 29, og[4])
    cv.hline(30, 33, 28, yl[4])
    # Standby cockpit console telemetry pips at bottom of cavity
    cv.p(28, 31, tl[5])
    cv.p(30, 32, gl[5])
    cv.p(35, 31, og[4])

    # 3) Heavy 3/4 Shoulder Pauldrons & Articulated Arms (x=15..22 and x=41..48)
    for sx0, is_left in ((15, True), (41, False)):
        # Boxy 3/4 shoulder armor pauldron (y=16..27)
        cv.chamfer_box(sx0, 16, sx0 + 7, 27, 1, kuro[0])
        # 3/4 Top plane of shoulder pauldron
        cv.rect(sx0 + 1, 17, sx0 + 6, 21, cw[5] if is_left else cw[4])
        cv.hline(sx0 + 1, sx0 + 6, 17, wh[6] if is_left else cw[5])
        # Front face of pauldron (navy stripe + yellow tab)
        cv.rect(sx0 + 1, 22, sx0 + 6, 26, nv[3] if is_left else nv[2])
        cv.hline(sx0 + 2, sx0 + 5, 25, yl[4])
        # Forearm / heavy manipulator hanging in maintenance lock (y=28..40)
        cv.rect(sx0 + 1, 28, sx0 + 6, 39, kuro[0])
        cv.rect(sx0 + 2, 29, sx0 + 5, 36, cw[3] if is_left else cw[2])
        cv.rect(sx0 + 2, 37, sx0 + 5, 39, steel[3])

    # ==========================================================================
    # Overhead 3/4 Gantry Crane Bridge & Draped Hydraulic Cables!
    # ==========================================================================
    # Overhead crane bridge beam spanning x=4..59, y=3..11
    cv.rect(4, 3, 59, 11, kuro[0])
    # 3/4 Top girder plane (y=4..7)
    cv.rect(5, 4, 58, 7, yl[4])
    cv.hline(5, 58, 4, yl[5])
    for bx in range(9, 56, 6):
        cv.rect(bx, 5, bx + 2, 6, steel[2])
    # Front girder face (y=8..10)
    cv.rect(5, 8, 58, 10, steel[2])
    cv.hline(5, 58, 9, yl[3])
    # Central crane hoist trolley + umbilical clamp above mech head (x=26..37, y=6..13)
    cv.rect(26, 6, 37, 12, kuro[0])
    cv.rect(27, 7, 36, 11, steel[4])
    cv.vline(29, 11, 14, steel[3])
    cv.vline(34, 11, 14, steel[3])
    # Overhead hangar work floodlights shining down
    for lx in (16, 46):
        cv.rect(lx, 10, lx + 3, 12, kuro[0])
        cv.hline(lx + 1, lx + 2, 11, wh[6])
        cv.hline(lx + 1, lx + 2, 12, gl[5])

    # Looping Hydraulic & Power Umbilical Cables from Gantry Towers to Mech!
    # Left cables (dark hydraulic hose + cyan coolant line)
    cv.line(12, 20, 16, 25, kuro[0])
    cv.line(16, 25, 22, 28, kuro[1])
    cv.line(12, 23, 17, 30, tl[3])
    cv.line(17, 30, 24, 32, tl[4])
    # Right cables (dark power umbilical + amber hydraulic line)
    cv.line(51, 20, 47, 25, kuro[0])
    cv.line(47, 25, 41, 28, kuro[1])
    cv.line(51, 23, 46, 30, og[3])
    cv.line(46, 30, 39, 32, og[4])

    out = OUT_DIR / "sf-ogv2-exo-mech-gantry.png"
    cv.save(out)
    return out


# ==============================================================================
# 5. sf-ogv2-cargo-rover-6x6.png (80x48, 5x3 tiles)
# ==============================================================================
def build_cargo_rover_6x6() -> Path:
    cv = Canvas(80, 48)
    ink = R["ink"]
    kuro = R["kuro"]
    asp = R["asphalt"]
    steel = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    kw = R["kawara"]
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    og = R["orange"]

    # Ground contact shadow (x=6..76, y=36..45)
    cv.ellipse(41, 41, 35, 5, ink[0])

    # ==========================================================================
    # Far-side 3 Bogie Wheels (offset +5x, -3y so all 6 wheels read in 3/4!)
    # ==========================================================================
    for wcx in (23, 43, 63):
        cv.ellipse(wcx, 34, 6.2, 5.8, kuro[0])
        cv.ellipse(wcx, 34, 4.8, 4.5, asp[1])
        cv.ellipse(wcx, 34, 2.2, 2.0, steel[2])

    # ==========================================================================
    # Pressurized Rear Cargo Hull & Forward Cab Body (x=8..75, y=9..35)
    # ==========================================================================
    # Lower dark-slate chassis & rocker-bogie frame (x=10..73, y=28..36)
    cv.chamfer_box(10, 28, 73, 36, 2, kuro[0])
    cv.rect(12, 29, 71, 34, kuro[2])

    # 1) Rear Pressurized Cargo & Lab Module (x=8..49, y=10..32)
    cv.chamfer_box(8, 10, 49, 32, 3, kuro[0])
    # Clear 3/4 Roof Deck (x=10..48, y=11..21)
    cv.chamfer_box(9, 11, 48, 21, 2, cw[4])
    cv.hline(11, 46, 11, wh[6])
    cv.vline(9, 13, 19, wh[5])

    # Roof Solar Array on Rear Deck (x=18..45, y=12..19)
    cv.rect(18, 12, 45, 19, kuro[0])
    cv.rect(19, 13, 44, 18, nv[2])
    # Photovoltaic cell grid + specular sky glint
    for sx in range(19, 44, 5):
        cv.rect(sx, 13, sx + 3, 15, bl[3])
        cv.rect(sx, 16, sx + 3, 18, bl[2])
        cv.p(sx, 13, bl[4])
    cv.line(22, 18, 27, 13, bl[5])
    cv.line(34, 18, 39, 13, gl[6])

    # Rear/Starboard Side Armored White Hull (x=9..48, y=21..31)
    cv.rect(9, 21, 48, 31, cw[3])
    cv.hline(9, 48, 21, wh[5])
    cv.hline(9, 48, 30, kw[3])
    # Ribbed cargo lockers + '01' numeral + external cyan O2 pressure spheres
    cv.rect(11, 23, 21, 29, steel[2])
    cv.rect(12, 24, 20, 28, cw[2])
    # Twin spherical cyan O2 tanks recessed in side bay (x=23..33, y=23..29)
    cv.rect(23, 23, 33, 29, kuro[1])
    for ox in (25.5, 30.5):
        cv.ellipse(ox, 26, 2.2, 2.5, tl[3])
        cv.p(int(ox), 25, tl[5])
        cv.p(int(ox), 24, wh[6])
    # Numeral '01' on forward cargo bay (x=36..42, y=23..27)
    cv.draw_01(36, 23, nv[2])
    # Amber side clearance lights
    for lx in (11, 35, 46):
        cv.p(lx, 30, og[4])

    # 2) Articulated Robotic Sample Crane on Rear-Left Roof (x=7..26, y=3..18)
    # Rotary turret mount at (13, 16)
    cv.ellipse(13, 16, 3.5, 2.5, kuro[0])
    cv.ellipse(13, 15, 2.5, 1.8, steel[4])
    # Lower boom rising up-left -> elbow at (9, 7) -> forearm reaching right (23, 5)
    cv.line(13, 15, 9, 7, kuro[0], 3)
    cv.line(13, 15, 9, 7, yl[4], 1)
    cv.line(9, 7, 22, 5, kuro[0], 3)
    cv.line(9, 7, 22, 5, yl[4], 1)
    cv.p(9, 7, steel[5])  # Elbow joint
    # Sample corer claw & cyan optical scanner head at (23..26, 4..8)
    cv.rect(22, 4, 25, 8, kuro[0])
    cv.rect(23, 5, 24, 7, steel[4])
    cv.p(26, 5, steel[5])
    cv.p(26, 7, steel[5])
    cv.p(24, 6, tl[5])

    # 3) Armored White Forward Cab & Panoramic Bubble Canopy (x=47..76, y=10..35)
    # Cab white collar & 3/4 roof arch (x=47..62, y=10..32)
    cv.chamfer_box(47, 10, 64, 32, 3, kuro[0])
    cv.chamfer_box(48, 11, 62, 20, 2, cw[4])
    cv.hline(49, 60, 11, wh[6])
    # Twin roof forward floodlights
    cv.rect(58, 10, 62, 12, kuro[0])
    cv.p(61, 11, wh[6])
    cv.p(62, 11, yl[5])

    # Panoramic 3/4 Tinted Cyan Bubble Canopy (x=53..74, y=12..29)
    cv.ellipse(63, 21, 10.5, 8.5, kuro[0])
    for y in range(13, 30):
        for x in range(54, 74):
            dx = (x - 63.0) / 9.5
            dy = (y - 21.0) / 7.5
            d2 = dx * dx + dy * dy
            if d2 <= 1.0 and x >= 54:
                illum = -0.5 * dx - 0.6 * dy
                if illum > 0.35:
                    cv.p(x, y, gl[5])
                elif illum > 0.0:
                    cv.p(x, y, gl[4])
                elif illum > -0.35:
                    cv.p(x, y, gl[3])
                else:
                    cv.p(x, y, gl[2])

    # Internal cockpit console glow visible inside bubble canopy
    cv.rect(61, 24, 68, 27, gl[1])
    cv.hline(63, 67, 25, tl[5])
    cv.p(65, 26, og[4])
    # Curved white-steel canopy arch frame & crisp bubble specular highlight
    cv.vline(54, 15, 27, cw[4])
    cv.line(58, 15, 65, 14, wh[6])
    cv.line(57, 17, 63, 15, gl[6])
    cv.p(60, 15, wh[6])
    cv.p(68, 17, gl[6])

    # Cab lower white chin & rugged front bullbar/winch bumper (x=48..76, y=27..35)
    cv.poly([(48, 26), (73, 27), (76, 31), (74, 35), (48, 34)], kuro[0])
    cv.poly([(49, 27), (72, 28), (74, 31), (49, 32)], cw[3])
    cv.hline(50, 71, 27, wh[5])
    # Front steel bullbar, headlights & yellow tow shackle
    cv.rect(68, 29, 75, 34, steel[2])
    cv.hline(69, 75, 30, steel[5])
    cv.rect(72, 28, 74, 29, wh[6])  # Headlight
    cv.p(75, 33, yl[4])  # Tow hook

    # ==========================================================================
    # 3 Near-side Rugged Bogie Wheels + Rocker-Bogie Suspension Arms (y=29..44)
    # ==========================================================================
    wheel_xs = (17, 38, 59)
    # Articulated rocker-bogie linkage bars connecting wheels!
    cv.line(17, 37, 28, 32, kuro[0], 3)
    cv.line(38, 37, 28, 32, kuro[0], 3)
    cv.line(17, 37, 28, 32, steel[4], 1)
    cv.line(38, 37, 28, 32, steel[4], 1)
    cv.line(28, 32, 49, 31, steel[3], 1)
    cv.line(49, 31, 59, 37, kuro[0], 3)
    cv.line(49, 31, 59, 37, steel[4], 1)
    cv.p(28, 32, yl[4])
    cv.p(49, 31, yl[4])

    # Foreground chunky treaded planetary wheels (cx=17, 38, 59, cy=37, r=7)
    for wcx in wheel_xs:
        wcy = 37
        # Outer tire rubber + notched planetary cleats
        cv.ellipse(wcx, wcy, 7.2, 6.8, kuro[0])
        cv.ellipse(wcx, wcy, 6.2, 5.8, asp[2])
        cv.ellipse(wcx - 0.5, wcy - 0.5, 5.2, 4.8, asp[3])
        # Tire tread cleat notches around circumference
        for ang in range(0, 360, 45):
            rad = math.radians(ang)
            tx = int(round(wcx + 6.3 * math.cos(rad)))
            ty = int(round(wcy + 5.9 * math.sin(rad)))
            cv.p(tx, ty, kuro[0])
        # Armored white/titanium wheel rim & yellow planetary gear hub
        cv.ellipse(wcx, wcy, 3.6, 3.4, kuro[1])
        cv.ellipse(wcx, wcy, 2.8, 2.6, cw[4])
        cv.p(wcx - 1, wcy - 1, wh[6])
        cv.p(wcx, wcy, yl[4])

    out = OUT_DIR / "sf-ogv2-cargo-rover-6x6.png"
    cv.save(out)
    return out


# ==============================================================================
# 6. sf-ogv2-fusion-pylon-turret.png (48x64, 3x4 tiles)
# ==============================================================================
def build_fusion_pylon_turret() -> Path:
    cv = Canvas(48, 64)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    kw = R["kawara"]
    gl = R["glass"]
    tl = R["teal"]
    nv = R["navy"]
    yl = R["yellow"]
    og = R["orange"]

    # Ground contact shadow (x=4..45, y=51..61)
    cv.chamfer_box(5, 51, 44, 61, 5, ink[0])

    # ==========================================================================
    # Octagonal Anchored Base Pedestal & 4 Hydraulic Ground Claws (y=39..59)
    # ==========================================================================
    # Rear corner outrigger claws (NW & NE)
    for ox0, ox1 in ((6, 13), (34, 41)):
        cv.rect(ox0, 41, ox1, 47, kuro[0])
        cv.rect(ox0 + 1, 42, ox1 - 1, 45, steel[3])
        cv.hline(ox0 + 1, ox1 - 1, 42, cw[4])

    # Main 3/4 Octagonal Armored Base
    base_sil = [(13, 39), (34, 39), (41, 44), (41, 54), (34, 58), (13, 58), (6, 54), (6, 44)]
    cv.poly(base_sil, kuro[0])
    # 3/4 Octagonal Top Deck Plane (y=40..49)
    base_top = [(14, 40), (33, 40), (40, 44), (40, 48), (33, 51), (14, 51), (7, 48), (7, 44)]
    cv.poly(base_top, cw[3])
    cv.line(14, 40, 33, 40, wh[6])
    cv.line(7, 44, 14, 40, wh[5])
    # Recessed energy collar on base top deck
    cv.ellipse(23.5, 45.5, 11, 4, kuro[1])
    cv.ellipse(23.5, 45.5, 9, 3, gl[4])

    # Sloped Armored Front & Side Base Facets (y=50..57)
    cv.poly([(7, 49), (14, 52), (14, 57), (7, 53)], kw[4])
    cv.poly([(33, 52), (40, 49), (40, 53), (33, 57)], kw[2])
    cv.rect(14, 52, 33, 57, kuro[2])
    cv.hline(14, 33, 52, cw[4])
    # Front base cyan shield-grid status strip
    cv.rect(18, 54, 29, 56, kuro[0])
    cv.hline(19, 28, 55, tl[5])

    # Foreground SW & SE Splayed Hydraulic Anchor Claws with Hazard Stripes (y=50..60)
    for ax0, ax1, is_left in ((4, 13, True), (34, 43, False)):
        cv.chamfer_box(ax0, 51, ax1, 59, 1, kuro[0])
        cv.rect(ax0 + 1, 52, ax1 - 1, 55, steel[4] if is_left else steel[3])
        cv.hline(ax0 + 1, ax1 - 1, 52, wh[5] if is_left else cw[4])
        draw_hazard_h(cv, ax0 + 1, 56, ax1 - 1, 58, 4)
        cv.p((ax0 + ax1) // 2, 53, yl[5])  # Anchor bolt

    # ==========================================================================
    # Glowing Cyan Energy-Core Column & Containment Cage (x=12..35, y=21..46)
    # ==========================================================================
    # Back containment shadow
    cv.rect(14, 21, 33, 45, kuro[0])
    # Radiant Cylindrical Cyan Fusion / Shield Core (x=16..31, y=22..44)
    for y in range(22, 45):
        for x in range(16, 32):
            dist = abs(x - 23.5)
            if dist < 1.3:
                cv.p(x, y, wh[6])
            elif dist < 3.0:
                cv.p(x, y, tl[5])
            elif dist < 5.0:
                cv.p(x, y, gl[5])
            elif dist < 6.8:
                cv.p(x, y, gl[4])
            else:
                cv.p(x, y, gl[2])

    # 3 Horizontal Magnetic Toroid Containment Rings (y=26, 33, 40)
    for ry in (26, 33, 40):
        cv.rect(13, ry, 34, ry + 2, kuro[0])
        cv.hline(14, 33, ry, cw[4])
        cv.hline(14, 33, ry + 1, steel[2])
        cv.hline(20, 27, ry + 1, tl[4])

    # Left & Right Vertical Armored Containment Struts (x=12..15 and x=32..35)
    cv.rect(12, 21, 15, 45, kuro[0])
    cv.rect(13, 22, 14, 44, steel[4])
    cv.vline(13, 22, 44, cw[5])
    cv.rect(32, 21, 35, 45, kuro[0])
    cv.rect(33, 22, 34, 44, steel[2])

    # ==========================================================================
    # Sleek 3/4 Turret Housing, Shield Emitter Dish & Twin Plasma Barrels (y=4..23)
    # ==========================================================================
    # Far-side (Port/Upper-Right) Sleek Plasma Barrel (x=27..45, y=10..15)
    cv.poly([(27, 10), (44, 11), (45, 13), (44, 15), (27, 15)], kuro[0])
    cv.hline(28, 43, 11, cw[4])
    cv.hline(28, 43, 12, kuro[2])
    cv.hline(32, 41, 13, tl[5])  # Glowing plasma rail slot
    cv.rect(43, 11, 45, 14, tl[5])
    cv.p(44, 12, wh[6])

    # Main 3/4 Armored Ceramic-White & Navy Turret Head (x=8..35, y=5..22)
    turret_sil = [(12, 5), (30, 5), (35, 9), (35, 18), (30, 22), (11, 22), (7, 18), (7, 9)]
    cv.poly(turret_sil, kuro[0])
    # Broad 3/4 Top Carapace Plane (y=6..15)
    turret_top = [(13, 6), (29, 6), (34, 9), (34, 13), (29, 15), (12, 15), (8, 13), (8, 9)]
    cv.poly(turret_top, cw[4])
    cv.line(13, 6, 29, 6, wh[6])
    cv.line(8, 9, 13, 6, wh[5])
    # Navy dorsal racing stripe + rear heat vents
    cv.rect(9, 9, 13, 13, nv[2])
    cv.rect(28, 8, 32, 13, nv[3])
    # Crown Circular Perimeter Shield-Emitter Dish on Turret Roof (cx=21, cy=10)
    cv.ellipse(21, 10, 5.5, 2.8, steel[1])
    cv.ellipse(21, 10, 4.2, 2.0, tl[4])
    cv.ellipse(21, 10, 2.2, 1.1, tl[5])
    cv.hline(20, 22, 10, wh[6])

    # Turret Front/Side Armored Cheek & Targeting Sensor Pod (y=15..21)
    cv.rect(9, 15, 33, 21, cw[2])
    cv.hline(9, 33, 15, wh[5])
    cv.rect(9, 16, 14, 20, nv[2])
    # Amber/Red optical rangefinder eye at front-left of barrels (x=16..22, y=16..20)
    cv.rect(16, 16, 22, 20, kuro[0])
    cv.rect(17, 17, 21, 19, og[4])
    cv.p(18, 17, yl[5])
    cv.p(17, 17, wh[6])

    # Near-side (Starboard/Lower-Right) Sleek Plasma Barrel (x=24..44, y=16..22)
    cv.poly([(24, 16), (42, 17), (44, 19), (42, 22), (24, 21)], kuro[0])
    cv.hline(25, 41, 17, wh[5])  # Top barrel shroud highlight
    cv.hline(25, 41, 18, cw[3])
    cv.hline(25, 41, 20, kuro[2])
    # Glowing cyan plasma accelerator slots & hot muzzle tip!
    cv.hline(29, 40, 19, gl[5])
    for px_slot in (30, 33, 36, 39):
        cv.p(px_slot, 19, wh[6])
    cv.rect(41, 18, 43, 21, tl[5])
    cv.p(43, 19, wh[6])
    cv.p(44, 19, gl[6])

    out = OUT_DIR / "sf-ogv2-fusion-pylon-turret.png"
    cv.save(out)
    return out


def main() -> None:
    allowed = load_palette(PALETTE_PATH)
    builders = [
        build_comms_relay_dome,
        build_terra_biodome,
        build_shuttle_craft_docked,
        build_exo_mech_gantry,
        build_cargo_rover_6x6,
        build_fusion_pylon_turret,
    ]
    all_ok = True
    for fn in builders:
        path = fn()
        rep = verify_sprite(path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{status} | {path.name} | {rep.width}x{rep.height} | "
            f"opaque={rep.opaque_pixels} | colors={rep.unique_colors} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256}"
        )
        if not rep.ok:
            all_ok = False
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
