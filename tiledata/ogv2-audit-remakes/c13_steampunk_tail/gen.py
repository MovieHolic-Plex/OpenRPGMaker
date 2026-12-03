#!/usr/bin/env python3
"""1-pass Carbon Medium object-gen-v2 generator for c13_steampunk_tail (6 objects).

Strict compliance:
- 100% locked palette from harness/object-gen-v2/palettes/fable-city.json (pv == 0)
- Binary alpha strictly 0 or 255 (av == 0)
- Zero pure black #000000 (0px); material-tinted dark outlines only
- True 3/4 top-down RPG perspective with top-left lighting & opaque ground shadows
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        cols: list[Color] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black found in {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx if rx > 0 else 0.0
                ny = (y - cy) / ry if ry > 0 else 0.0
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def poly_fill(self, pts: list[tuple[float, float]], c: Color) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[i] - 0.5))
                xb = int(math.floor(xs[i + 1] + 0.5))
                self.hline(xa, xb, y, c)

    def save(self, name: str) -> Path:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = [c for row in self.px for c in row]
        im.putdata(flat)
        out = OUT_DIR / name
        im.save(out)
        return out


def draw_spoked_wheel(cv: Canvas, cx: int, cy: int, rad: int = 4) -> None:
    """Draw a crisp flanged 3/4 spoked Victorian iron rail wheel with brass hub."""
    kuro = R["kuro"]
    steel = R["steel"]
    yel = R["yellow"]
    # Far-depth flange shadow
    cv.ellipse_fill(cx + 0.5, cy + 0.5, rad + 0.4, rad + 0.2, kuro[0])
    # Outer steel tire rim
    for y in range(cy - rad, cy + rad + 1):
        for x in range(cx - rad, cx + rad + 1):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= rad * rad + 2:
                if d2 >= (rad - 1) ** 2:
                    # Sunlit top-left steel tire vs shaded lower-right
                    if (x - cx) + (y - cy) < -1:
                        cv.set(x, y, steel[5])
                    elif (x - cx) + (y - cy) <= 2:
                        cv.set(x, y, steel[3])
                    else:
                        cv.set(x, y, steel[1])
                else:
                    # Dark wheel well interior
                    cv.set(x, y, kuro[0])
    # Spokes (+ and x hints)
    for d in range(-(rad - 1), rad):
        cv.set(cx + d, cy, steel[3] if d <= 0 else steel[2])
        cv.set(cx, cy + d, steel[3] if d <= 0 else steel[2])
    for dx, dy in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        if dx * dx + dy * dy < rad * rad:
            cv.set(cx + dx, cy + dy, steel[2])
    # Brass axlebox bearing cap
    cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, yel[2])
    cv.set(cx - 1, cy - 1, yel[4])
    cv.set(cx, cy, yel[3])


# ---------------------------------------------------------------------------
# 1. sp-ogv2-airship-docked.png (128x80, 8x5)
# ---------------------------------------------------------------------------
def build_airship_docked() -> Path:
    cv = Canvas(128, 80)
    kuro = R["kuro"]
    asph = R["asphalt"]
    steel = R["steel"]
    cream = R["cream"]
    straw = R["straw"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    brick = R["brick"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    glass = R["glass"]

    # 1) Opaque dock shadow underneath gondola & overhanging envelope
    cv.ellipse_fill(65.0, 72.5, 54.0, 5.2, asph[0])
    cv.ellipse_fill(64.0, 72.0, 44.0, 3.8, kuro[0])
    cv.ellipse_fill(118.0, 70.5, 6.0, 2.5, asph[0])
    cv.ellipse_fill(118.0, 70.5, 4.0, 1.6, kuro[0])

    # 2) Port (far-side) outrigger nacelle & brass propeller (drawn behind hull/envelope)
    cv.rect(31, 43, 41, 47, steel[2])
    cv.hline(32, 40, 43, steel[4])
    cv.hline(31, 41, 47, kuro[1])
    # Port propeller blades (x=28..31, y=40..49)
    cv.vline(29, 40, 49, yel[2])
    cv.vline(30, 41, 48, yel[4])
    cv.set(29, 40, yel[5])
    cv.rect(28, 44, 30, 46, org[3])

    # 3) Port (far-side) horizontal tail fin (3/4 foreshortened behind tailcone)
    cv.poly_fill([(4, 15), (16, 11), (26, 15), (14, 19)], red[2])
    cv.poly_fill([(6, 15), (16, 12), (24, 15), (14, 18)], red[3])
    cv.line(4, 15, 16, 11, yel[3])
    cv.line(16, 11, 25, 14, yel[2])
    cv.line(4, 16, 14, 19, red[0])

    # 4) Dorsal vertical tail fin (rising above rear spine)
    cv.poly_fill([(9, 16), (13, 3), (27, 6), (31, 16)], red[2])
    cv.poly_fill([(11, 15), (14, 4), (26, 7), (29, 15)], red[3])
    # Ribbing on dorsal fin
    for rx in (16, 20, 24):
        cv.vline(rx, 6, 14, red[4])
        cv.vline(rx + 1, 6, 14, red[1])
    # Brass leading/top frame of dorsal fin
    cv.line(9, 15, 13, 3, yel[4])
    cv.line(10, 15, 14, 4, yel[3])
    cv.line(13, 3, 27, 6, yel[4])
    cv.line(27, 6, 31, 15, red[0])

    # 5) Ventral rudder fin (under tailcone)
    cv.poly_fill([(11, 31), (26, 33), (24, 44), (12, 42)], red[1])
    cv.poly_fill([(12, 32), (24, 34), (22, 42), (13, 41)], red[2])
    cv.vline(17, 33, 42, red[0])
    cv.vline(21, 34, 42, red[0])
    cv.line(11, 31, 12, 42, yel[2])
    cv.hline(12, 24, 43, dwood[0])
    cv.vline(25, 33, 43, dwood[0])

    # 6) Suspension truss struts & cables between gasbag & gondola
    strut_xs = [35, 48, 62, 76, 89]
    for sx in strut_xs:
        # Far-side cable
        cv.line(sx - 2, 37, sx, 47, steel[1])
        # Near-side brass/iron diagonal A-struts
        cv.line(sx - 3, 38, sx - 1, 53, steel[3])
        cv.line(sx + 3, 38, sx + 1, 53, steel[2])
        cv.set(sx - 2, 43, yel[3])

    # 7) Suspended Mahogany-and-Brass Gondola in TRUE 3/4 Top-Down View
    def hull_bounds(y: int) -> tuple[int, int]:
        # Deck top y=46..55, hull side y=56..68
        if y <= 55:
            # Boat-shaped open 3/4 deck planform
            ny = (y - 50.5) / 5.2
            half = math.sqrt(max(0.0, 1.0 - 0.38 * ny * ny))
            x_left = int(round(36 - 9 * half))
            x_right = int(round(90 + 11 * half))
            return x_left, x_right
        else:
            # Tumblehome/keel taper from y=56..68
            t = (y - 55) / 13.0
            x_left = int(round(27 + 9 * (t ** 1.3)))
            x_right = int(round(101 - 11 * (t ** 1.2)))
            return x_left, x_right

    # 7a) Far-side gunwale rail (y=45..47)
    for x in range(32, 96):
        cv.set(x, 45, yel[3] if x % 4 != 0 else yel[4])
        cv.set(x, 46, wood[2])

    # 7b) Visible planked 3/4 upper deck (y=47..55)
    for y in range(47, 56):
        xl, xr = hull_bounds(y)
        for x in range(xl, xr + 1):
            if x <= xl + 1 or x >= xr - 1:
                cv.set(x, y, wood[2])
            elif y == 47:
                cv.set(x, y, wood[3])  # inner shadow of far rail
            else:
                # Warm cedar/oak deck planks
                plank_row = (y - 47) % 2
                if plank_row == 0:
                    c = cedar[5] if x < 68 else cedar[4]
                    if (x + y * 5) % 11 == 0:
                        c = cedar[3]
                else:
                    c = cedar[4] if x < 68 else cedar[3]
                    if y % 4 == 0:
                        c = wood[4]
                cv.set(x, y, c)

    # 7c) Deck structures on the open gondola deck!
    # Aft slatted cargo hatch (x=36..46, y=49..53)
    cv.rect(36, 49, 46, 53, wood[2])
    cv.rect(37, 50, 45, 52, cedar[3])
    for hx in range(38, 45, 2):
        cv.vline(hx, 50, 52, wood[1])
    for cx_h, cy_h in ((36, 49), (46, 49), (36, 53), (46, 53)):
        cv.set(cx_h, cy_h, yel[3])

    # Midship copper steam boiler & twin brass-rimmed smokestacks (x=51..68, y=42..54)
    cv.rect(51, 48, 67, 53, org[2])
    cv.hline(52, 66, 48, org[4])
    cv.hline(52, 66, 49, org[5])
    cv.hline(51, 67, 53, dwood[1])
    for bx in (53, 59, 65):
        cv.vline(bx, 48, 53, yel[3])
        cv.set(bx, 49, yel[5])
    # Twin vertical chimneys with 3/4 dark open mouths!
    for chx in (55, 62):
        cv.rect(chx, 42, chx + 3, 49, steel[2])
        cv.vline(chx, 43, 48, steel[4])
        cv.vline(chx + 3, 43, 48, kuro[1])
        # Brass top collar + dark 3/4 flue opening
        cv.hline(chx, chx + 3, 41, yel[4])
        cv.hline(chx, chx + 3, 43, yel[3])
        cv.set(chx + 1, 42, kuro[0])
        cv.set(chx + 2, 42, kuro[1])

    # Forward pilot wheelhouse cabin with 3/4 copper roof & glass skylight (x=74..90, y=45..54)
    cv.rect(74, 48, 90, 54, wood[3])
    cv.rect(74, 45, 89, 49, org[3])  # 3/4 copper cabin roof top!
    cv.hline(75, 88, 45, yel[4])
    cv.hline(75, 88, 46, org[4])
    cv.hline(74, 89, 49, wood[1])
    # Slanted glass bridge windows + cyan reflection
    cv.rect(86, 48, 90, 52, glass[2])
    cv.set(87, 49, glass[5])
    cv.set(88, 48, glass[6])
    cv.set(89, 50, glass[4])
    cv.rect(77, 50, 83, 52, glass[3])
    cv.set(78, 50, glass[5])
    cv.set(81, 50, glass[5])

    # 7d) Near-side brass stanchion deck rail (y=54..56, clearly framing the open deck!)
    for x in range(29, 99):
        cv.set(x, 54, yel[4] if x < 75 else yel[3])
    for x in range(30, 99, 4):
        cv.set(x, 55, yel[3])
        cv.set(x + 1, 55, wood[2])

    # 7e) Mahogany hull side, brass strakes, portholes & keel skids (y=56..68)
    for y in range(56, 69):
        xl, xr = hull_bounds(y)
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 68:
                cv.set(x, y, dwood[0])
            elif y == 56:
                cv.set(x, y, yel[3] if x < 75 else yel[2])  # Brass sheer strake
            elif y == 63:
                cv.set(x, y, yel[2] if x < 75 else yel[1])  # Lower brass rub-rail
            elif y <= 59:
                cv.set(x, y, brick[3] if x < 68 else wood[3])
            elif y <= 62:
                cv.set(x, y, wood[3] if x < 64 else wood[2])
            elif y <= 65:
                cv.set(x, y, wood[2] if x < 60 else dwood[2])
            else:
                cv.set(x, y, dwood[1])

    # Brass curved bow stem & figurehead scroll (x=96..103, y=49..65)
    for y in range(50, 65):
        _, xr = hull_bounds(y)
        cv.set(xr, y, yel[3] if y < 59 else yel[2])
        cv.set(xr - 1, y, yel[4] if y < 57 else yel[3])
    cv.rect(101, 52, 103, 54, yel[4])
    cv.set(102, 52, yel[5])

    # 5 glowing warm circular cabin portholes along hull (x=40, 50, 60, 70, 80)
    for px in (40, 50, 60, 70, 80):
        cv.rect(px - 1, 58, px + 2, 61, yel[2])
        cv.set(px - 1, 58, yel[4])
        cv.set(px, 58, yel[4])
        # Warm interior lantern glow
        cv.set(px, 59, yel[5])
        cv.set(px + 1, 59, org[4])
        cv.set(px, 60, org[4])
        cv.set(px + 1, 60, org[3])

    # Heavy forged iron landing skids resting on dock shadow
    for kx in (41, 77):
        cv.rect(kx, 68, kx + 1, 71, steel[2])
        cv.rect(kx + 6, 68, kx + 7, 71, steel[2])
        cv.hline(kx - 2, kx + 9, 71, steel[3])
        cv.hline(kx - 2, kx + 9, 72, kuro[1])

    # Aft brass pusher propeller + Starboard outrigger twin propeller pod!
    # Aft stern propeller (x=21..26, y=50..63)
    cv.rect(24, 55, 27, 58, steel[3])
    cv.vline(23, 50, 63, yel[3])
    cv.vline(22, 51, 62, yel[4])
    cv.set(22, 50, yel[5])
    cv.set(23, 63, yel[1])
    cv.rect(21, 55, 23, 57, org[4])
    cv.set(21, 55, yel[5])

    # Starboard (near-side) outrigger nacelle & gleaming 4-blade brass propeller (x=54..69, y=60..70)
    cv.line(62, 58, 64, 62, steel[3])
    cv.line(67, 58, 68, 62, steel[2])
    cv.rect(58, 62, 69, 66, steel[3])
    cv.hline(59, 68, 62, steel[5])
    cv.hline(58, 69, 66, kuro[1])
    cv.vline(63, 62, 66, yel[3])
    cv.rect(68, 63, 70, 65, org[4])
    # Starboard 4-blade propeller at rear of pod (x=54..58, y=58..70)
    cv.vline(56, 58, 70, yel[3])
    cv.vline(55, 59, 69, yel[5])
    cv.hline(53, 59, 64, yel[4])
    cv.hline(54, 58, 65, yel[2])
    cv.rect(55, 63, 57, 65, org[4])
    cv.set(55, 63, yel[5])

    # 8) Ribbed Canvas-and-Copper Dirigible Envelope in TRUE 3/4 Top-Down View
    # Envelope spans x=9..120. Subtle 3/4 pitch/yaw: center y shifts from 22 (stern) to 25 (bow),
    # while the sunlit DORSAL SPINE sits high at ~32% from the top edge!
    env_top: dict[int, int] = {}
    env_bot: dict[int, int] = {}
    env_cy: dict[int, float] = {}
    env_ry: dict[int, float] = {}

    for x in range(9, 121):
        u = (x - 9) / 111.0  # 0.0 stern -> 1.0 bow
        # Asymmetric aerodynamic airship profile (fuller forward, sleek tapered tail)
        if u < 0.58:
            su = u / 0.58
            prof = math.sin(su * math.pi * 0.5) ** 0.72
        else:
            su = (1.0 - u) / 0.42
            prof = math.sin(su * math.pi * 0.5) ** 0.56
        ry = max(2.2, 19.2 * prof)
        cy = 21.5 + 3.2 * u
        y0 = int(round(cy - ry))
        y1 = int(round(cy + ry))
        env_top[x] = y0
        env_bot[x] = y1
        env_cy[x] = cy
        env_ry[x] = ry

        for y in range(y0, y1 + 1):
            # Normalized latitude v in [-1, 1]; dorsal crown pole is at v_pole = -0.38!
            v = (y - cy) / ry
            if y == y0:
                c = cream[1] if u > 0.8 else cream[2]
                cv.set(x, y, c)
                continue
            if y == y1:
                cv.set(x, y, dwood[1] if 0.15 < u < 0.85 else cream[0])
                continue

            # Nose cone & tail cap in riveted copper/brass!
            if u >= 0.90 or u <= 0.06:
                if v < -0.25:
                    c = org[5] if v > -0.6 else org[4]
                elif v < 0.25:
                    c = org[3]
                elif v < 0.65:
                    c = org[2]
                else:
                    c = org[0]
                cv.set(x, y, c)
                continue

            # Canvas cylindrical 3/4 shading around dorsal sun axis v = -0.42
            dv = abs(v - (-0.42))
            if v < -0.42:
                # Far-side dorsal slope curving away
                c = cream[6] if dv < 0.18 else (cream[5] if dv < 0.36 else cream[3])
            else:
                # Near-side broad crown curving down into belly shadow
                if dv < 0.16:
                    c = cream[6]
                elif dv < 0.36:
                    c = cream[5]
                elif dv < 0.62:
                    c = cream[4]
                elif dv < 0.88:
                    c = cream[3]
                elif dv < 1.12:
                    c = cream[2]
                elif dv < 1.30:
                    c = cream[1]
                else:
                    c = cream[0]

            # Crimson & brass equatorial Victorian livery stripe curving in 3D (v in [0.16, 0.30])
            if 0.15 <= v <= 0.30 and 0.12 < u < 0.88:
                if v < 0.19:
                    c = yel[4]
                elif v > 0.27:
                    c = yel[2]
                else:
                    c = red[3] if v < 0.24 else red[2]
            else:
                # Longitudinal ribbed canvas gore seams (7 gores visible across 3/4 top+side)
                for gv in (-0.72, -0.46, -0.18, 0.10, 0.42, 0.72):
                    if abs(v - gv) < (0.55 / ry):
                        # Subtle 1-step gore seam
                        idx = cream.index(c) if c in cream else -1
                        if idx > 0:
                            c = cream[idx - 1]
                        break

                # Diamond rope netting over canvas (gentle 1-step cordage so surface stays clean)
                if -0.82 < v < 0.72 and 0.10 < u < 0.88:
                    net_a = (x + int(round(y * 1.4))) % 9
                    net_b = (x - int(round(y * 1.4))) % 9
                    if net_a == 0 or net_b == 0:
                        if c in (cream[6], cream[5]):
                            c = straw[3]
                        elif c in (cream[4], cream[3]):
                            c = straw[2]
                        elif c == cream[2]:
                            c = straw[1]

            cv.set(x, y, c)

    # 8b) Riveted Dorsal Spine Catwalk & 3 Brass Gas-Valve Domes on Top of the Envelope!
    # Runs along v = -0.42, proving the 3/4 top-down perspective unmistakably!
    for x in range(24, 108):
        cy = env_cy[x]
        ry = env_ry[x]
        sy = int(round(cy - 0.42 * ry))
        cv.set(x, sy - 1, org[3])
        cv.set(x, sy, yel[4] if x % 3 != 0 else yel[5])
        cv.set(x, sy + 1, org[2])

    for dx_dome in (44, 66, 88):
        cy = env_cy[dx_dome]
        ry = env_ry[dx_dome]
        dy = int(round(cy - 0.46 * ry))
        # 3/4 circular brass pressure dome on dorsal crown
        cv.rect(dx_dome - 2, dy - 2, dx_dome + 2, dy + 1, org[2])
        cv.rect(dx_dome - 1, dy - 2, dx_dome + 1, dy, yel[4])
        cv.set(dx_dome - 1, dy - 2, yel[5])
        cv.hline(dx_dome - 2, dx_dome + 2, dy + 1, org[1])

    # 8c) 5 Circumferential Riveted Copper & Brass Hoop Bands (curving in 3D ellipses!)
    for hx in (30, 48, 66, 84, 101):
        y0 = env_top[hx]
        y1 = env_bot[hx]
        cy = env_cy[hx]
        ry = env_ry[hx]
        for y in range(y0 + 1, y1):
            v = (y - cy) / ry
            # Bow +3px forward across mid-latitude so hoop wraps 3D cylinder!
            curve_dx = int(round(3.2 * math.sqrt(max(0.0, 1.0 - v * v))))
            px = hx + curve_dx
            if env_top.get(px, 99) < y < env_bot.get(px, -1):
                if v < -0.15:
                    band_c = org[4]
                    rivet_c = yel[5]
                elif v < 0.35:
                    band_c = org[3]
                    rivet_c = yel[4]
                elif v < 0.75:
                    band_c = org[2]
                    rivet_c = yel[2]
                else:
                    band_c = org[0]
                    rivet_c = org[2]
                cv.set(px - 1, y, org[1] if v > 0 else org[2])
                cv.set(px, y, rivet_c if y % 3 == 0 else band_c)
                cv.set(px + 1, y, org[1] if v > -0.2 else org[3])

    # Copper nose cap tip & brass bowsprit lance (x=118..125)
    cv.rect(119, 23, 122, 27, yel[3])
    cv.hline(119, 123, 24, yel[5])
    cv.hline(120, 125, 25, yel[4])
    cv.hline(120, 124, 26, org[2])

    # 9) Starboard (Near-Side) Horizontal Tail Stabilizer Fin (drawn OVER tailcone!)
    # Shows broad sunlit 3/4 TOP SURFACE + 2px front thickness edge + drop shadow
    cv.poly_fill([(10, 26), (29, 25), (25, 34), (7, 34)], dwood[1])  # cast shadow + thickness
    cv.poly_fill([(9, 24), (29, 24), (24, 32), (6, 31)], red[3])
    cv.poly_fill([(11, 25), (27, 25), (23, 30), (9, 30)], red[4])
    # Fin rib lines across the flat top surface
    for fx in (13, 17, 21, 25):
        cv.line(fx, 25, fx - 2, 31, red[2])
    # Gleaming brass frame around near horizontal fin
    cv.hline(9, 29, 24, yel[4])
    cv.line(6, 31, 24, 32, yel[3])
    cv.line(6, 32, 24, 33, red[0])  # front thickness bevel!

    # 10) Forward Dock Mooring Bollard & Taut Mooring Ropes (docked storytelling!)
    # Rope from nose cone & bow down to dock bollard
    cv.line(122, 27, 118, 64, straw[2])
    cv.line(101, 56, 117, 65, straw[3])
    # Heavy cast-iron dock bollard at x=115..121, y=63..70
    cv.rect(115, 69, 121, 70, kuro[1])
    cv.rect(116, 64, 120, 69, steel[2])
    cv.vline(117, 64, 69, steel[4])
    cv.hline(114, 122, 65, steel[4])  # bollard cross-horns
    cv.hline(116, 120, 63, yel[4])    # brass cap
    # Rope coil wrapped around bollard waist
    cv.hline(116, 120, 66, straw[3])
    cv.hline(116, 120, 67, straw[1])

    return cv.save("sp-ogv2-airship-docked.png")


# ---------------------------------------------------------------------------
# 2. sp-ogv2-wagon-coal.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_wagon_coal() -> Path:
    cv = Canvas(48, 48)
    kuro = R["kuro"]
    asph = R["asphalt"]
    steel = R["steel"]
    tile = R["tile"]
    brick = R["brick"]
    org = R["orange"]
    yel = R["yellow"]

    # 1) Ground shadow (opaque)
    cv.ellipse_fill(24.5, 43.0, 20.5, 2.8, asph[0])
    cv.ellipse_fill(24.0, 42.8, 17.0, 2.0, kuro[0])

    # 2) Far-side rail wheels peeking 2px deeper for 3/4 bogie depth
    cv.ellipse_fill(15.0, 39.0, 3.5, 3.5, kuro[0])
    cv.ellipse_fill(35.0, 39.0, 3.5, 3.5, kuro[0])

    # 3) Iron chassis underframe, leaf springs, brake rigging & side buffers (y=34..39)
    # Left & right Victorian spring buffers
    for bx, dir_s in ((1, 1), (44, -1)):
        cv.rect(bx, 34, bx + 2, 37, steel[2])
        cv.hline(bx, bx + 2, 34, steel[4])
        cv.vline(bx if dir_s == 1 else bx + 2, 33, 38, steel[4])
        cv.vline(bx if dir_s == 1 else bx + 2, 36, 38, kuro[1])

    # Main riveted steel solebar chassis (x=4..43, y=34..37)
    cv.rect(4, 34, 43, 37, kuro[2])
    cv.hline(4, 43, 34, steel[3])
    cv.hline(4, 43, 37, kuro[0])
    # Center brake cylinder & tie-rods under belly
    cv.rect(20, 38, 27, 40, kuro[1])
    cv.hline(21, 26, 38, steel[2])
    # Brass builder's plate on solebar
    cv.rect(22, 35, 25, 36, yel[3])
    cv.set(22, 35, yel[5])

    # 4) Open Hopper Top Interior & Heaped Faceted Coal Cargo (y=5..20 -> ~40% top view!)
    # Back/North steel rim bar of open hopper (x=6..41, y=8..10)
    cv.rect(6, 8, 41, 10, steel[2])
    cv.hline(6, 41, 8, steel[5])
    cv.hline(7, 40, 9, steel[3])
    # Left & Right 3/4 angled end-wall top rims (connecting y=8..20)
    cv.poly_fill([(4, 19), (6, 8), (8, 9), (6, 20)], steel[4])
    cv.poly_fill([(41, 8), (43, 19), (41, 20), (39, 9)], steel[3])
    cv.line(4, 19, 6, 8, steel[1])
    cv.line(41, 8, 43, 19, kuro[1])

    # Dark hopper interior recess before heaping coal nuggets
    cv.poly_fill([(7, 10), (40, 10), (41, 19), (6, 19)], kuro[1])

    # Sculpted 3/4 Mound of Faceted Anthracite Coal Nuggets rising up to y=5!
    # Base coal silhouette inside & mounding above the open hopper rim
    coal_mound = [
        (7, 18), (8, 12), (12, 7), (17, 5), (23, 6),
        (28, 5), (34, 7), (39, 11), (40, 18), (36, 19), (10, 19),
    ]
    cv.poly_fill(coal_mound, kuro[2])

    # Individual crisp multi-pixel faceted coal chunks: (cx, cy, rx, ry, shade_tier)
    chunks = [
        (16, 7, 3, 2, "hi"),
        (27, 7, 4, 2, "hi"),
        (21, 8, 3, 2, "mid"),
        (11, 10, 3, 2, "hi"),
        (33, 9, 3, 2, "mid"),
        (15, 11, 4, 2, "hi"),
        (24, 11, 4, 3, "hi"),
        (31, 12, 3, 2, "mid"),
        (37, 13, 3, 2, "dark"),
        (9, 14, 3, 2, "mid"),
        (18, 14, 4, 2, "hi"),
        (27, 15, 4, 2, "mid"),
        (34, 15, 3, 2, "dark"),
        (13, 16, 4, 2, "mid"),
        (22, 17, 4, 2, "hi"),
        (30, 17, 4, 2, "dark"),
        (38, 17, 2, 2, "dark"),
    ]
    for cx, cy, rx, ry, tier in chunks:
        # Dark crevice shadow under/right of chunk
        cv.rect(cx - rx + 1, cy, cx + rx, cy + ry, kuro[0] if tier == "dark" else kuro[1])
        # Main fracture body
        body_c = kuro[3] if tier == "hi" else (kuro[2] if tier == "mid" else kuro[1])
        top_c = kuro[4] if tier == "hi" else kuro[3]
        cv.rect(cx - rx, cy - ry + 1, cx + rx - 1, cy + ry - 1, body_c)
        # Top-left sunlit facet plane
        cv.rect(cx - rx, cy - ry + 1, cx, cy, top_c)
        if tier == "hi":
            # Crisp cool-steel / slate anthracite specular glint!
            cv.set(cx - rx + 1, cy - ry + 1, tile[5])
            cv.set(cx - rx + 2, cy - ry + 1, tile[4])
        elif tier == "mid":
            cv.set(cx - rx + 1, cy - ry + 1, kuro[5])

    # Subtle warm cinder/rust dust flecks near hopper corners
    for rx_p, ry_p in ((8, 17), (10, 18), (36, 17), (38, 16), (25, 18)):
        cv.set(rx_p, ry_p, brick[2] if rx_p > 20 else org[2])

    # Front/South steel rim bar of open hopper (x=4..43, y=19..20) framing the heaped coal!
    cv.hline(4, 43, 19, steel[5])
    cv.hline(4, 43, 20, steel[2])
    # Brass reinforced corner gussets on the 4 corners of the open hopper top!
    for gx, gy in ((5, 8), (40, 8), (4, 19), (42, 19)):
        cv.rect(gx, gy, gx + 1, gy + 1, yel[3])
        cv.set(gx, gy, yel[5])

    # 5) Riveted Steel Hopper Vertical Side Wall & Tapered Chute Skirt (y=21..33)
    for y in range(21, 34):
        inward = 0 if y <= 30 else (y - 30)
        xl = 4 + inward
        xr = 43 - inward
        for x in range(xl, xr + 1):
            if x == xl:
                cv.set(x, y, steel[1])
            elif x == xr or y == 33:
                cv.set(x, y, kuro[1])
            elif y == 21:
                cv.set(x, y, kuro[2])  # overhang shadow under front rim
            elif y >= 31:
                # Sloped lower hopper chute plate in shadow
                cv.set(x, y, steel[1] if x > 24 else steel[2])
            else:
                # Subtle top-left to bottom-right industrial steel plate shading + rust patina
                if x + y < 44:
                    c = steel[4]
                elif x + y < 58:
                    c = steel[3]
                else:
                    c = steel[2]
                if y == 30 and (x % 7 in (0, 1)):
                    c = brick[1]  # subtle weathered iron oxide at lower seam
                cv.set(x, y, c)

    # Central coal discharge flap door (x=19..28, y=23..30) with brass locking cam bar
    cv.rect(19, 23, 28, 30, steel[2])
    cv.hline(19, 28, 23, steel[4])
    cv.vline(19, 23, 30, steel[4])
    cv.hline(19, 28, 30, kuro[1])
    cv.vline(28, 23, 30, kuro[1])
    # Brass hinge straps & center cam latch
    cv.rect(20, 22, 21, 25, yel[3])
    cv.rect(26, 22, 27, 25, yel[3])
    cv.rect(23, 26, 24, 29, yel[4])
    cv.set(23, 26, yel[5])

    # 4 vertical riveted T-iron bracing stanchions (x=10, 17, 30, 37)
    for sx in (10, 17, 30, 37):
        for y in range(20, 34):
            cv.set(sx, y, steel[5] if y % 3 == 1 else steel[4])
            cv.set(sx + 1, y, kuro[1])

    # 6) Near-side leaf springs & crisp 9x9 spoked flanged rail wheels
    for wx in (12, 35):
        # Leaf spring hanger above wheel
        cv.hline(wx - 5, wx + 5, 35, steel[3])
        cv.hline(wx - 4, wx + 4, 36, org[2])
        draw_spoked_wheel(cv, wx, 39, rad=4)

    return cv.save("sp-ogv2-wagon-coal.png")


# ---------------------------------------------------------------------------
# 3. sp-ogv2-wagon-box.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_wagon_box() -> Path:
    cv = Canvas(48, 48)
    kuro = R["kuro"]
    asph = R["asphalt"]
    steel = R["steel"]
    ibushi = R["ibushi"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    brick = R["brick"]
    org = R["orange"]
    yel = R["yellow"]

    # 1) Ground shadow (opaque)
    cv.ellipse_fill(24.5, 43.0, 21.0, 2.8, asph[0])
    cv.ellipse_fill(24.0, 42.8, 17.5, 2.0, kuro[0])

    # 2) Far-side rail wheels peeking in shadow
    cv.ellipse_fill(15.0, 39.0, 3.5, 3.5, kuro[0])
    cv.ellipse_fill(35.0, 39.0, 3.5, 3.5, kuro[0])

    # 3) Iron underframe, buffers & truss rod (matching wagon-coal gauge!)
    for bx, dir_s in ((1, 1), (44, -1)):
        cv.rect(bx, 34, bx + 2, 37, steel[2])
        cv.hline(bx, bx + 2, 34, steel[4])
        cv.vline(bx if dir_s == 1 else bx + 2, 33, 38, steel[4])
        cv.vline(bx if dir_s == 1 else bx + 2, 36, 38, kuro[1])

    cv.rect(4, 35, 43, 37, kuro[2])
    cv.hline(4, 43, 35, steel[3])
    cv.hline(4, 43, 37, kuro[0])
    # Queenpost truss rod under belly
    cv.line(15, 37, 21, 39, steel[2])
    cv.hline(21, 26, 39, yel[3])
    cv.line(26, 39, 32, 37, steel[2])

    # 4) Broad Arched Iron-Sheathed Roof Top (y=5..17, 13px tall = 38% of body!)
    for y in range(5, 18):
        # Arched barrel roof overhang x=3..44 with curved end eaves
        arch_inset = 2 if y == 5 else (1 if y in (6, 17) else 0)
        xl = 3 + arch_inset
        xr = 44 - arch_inset
        for x in range(xl, xr + 1):
            if y == 5:
                c = ibushi[3]
            elif x == xl:
                c = ibushi[3]
            elif x == xr:
                c = ibushi[1]
            elif y <= 7:
                c = ibushi[5] if x < 30 else ibushi[4]
            elif y <= 10:
                c = ibushi[6] if x < 28 else ibushi[5]
            elif y <= 13:
                c = ibushi[5] if x < 26 else ibushi[4]
            elif y <= 15:
                c = ibushi[4] if x < 24 else ibushi[3]
            elif y == 16:
                c = ibushi[2]
            else:
                # Overhanging brass-trimmed roof eave fascia (y=17)
                c = yel[3] if x % 6 == 0 else kuro[2]
            cv.set(x, y, c)

    # Standing-seam riveted metal roof ribs across the 3/4 arch!
    for rx in (9, 15, 21, 27, 33, 39):
        for y in range(6, 17):
            cv.set(rx, y, ibushi[6] if y <= 12 else ibushi[4])
            cv.set(rx + 1, y, ibushi[2] if y >= 11 else ibushi[3])

    # Timber roof catwalk planks bolted down the center of the roof (x=2..45, y=8..11)
    cv.rect(2, 8, 45, 11, wood[2])
    for x in range(3, 45):
        cv.set(x, 8, cedar[5] if x < 30 else cedar[4])
        cv.set(x, 9, cedar[4] if x < 30 else cedar[3])
        cv.set(x, 10, wood[2])  # gap between the two running boards!
        cv.set(x, 11, cedar[4] if x < 28 else cedar[3])
    # Iron roof-walk cleats across planks
    for cx_w in (6, 14, 22, 30, 38, 43):
        cv.vline(cx_w, 8, 11, steel[2])
        cv.set(cx_w, 8, steel[4])

    # Brass hand-brake wheel rising at the right end of the roof (x=41..45, y=4..8)
    cv.vline(43, 5, 10, steel[2])
    cv.hline(41, 45, 4, yel[4])
    cv.hline(41, 45, 5, yel[2])
    cv.set(41, 4, yel[5])
    cv.set(43, 4, yel[5])

    # 5) Victorian Timber-and-Iron Freight Wall & Sliding Cargo Door (y=18..34)
    for y in range(18, 35):
        for x in range(4, 44):
            if x == 4:
                cv.set(x, y, dwood[1])
                continue
            if x == 43 or y == 34:
                cv.set(x, y, dwood[0])
                continue
            if y == 18:
                cv.set(x, y, dwood[1])  # deep eave shadow under roof overhang
                continue
            # Vertical tongue-and-groove Victorian oxide-mahogany timber boarding
            groove = (x % 3 == 0)
            if groove:
                c = brick[1] if x > 28 else brick[2]
            else:
                if x + y < 44:
                    c = brick[4]
                elif x + y < 60:
                    c = brick[3]
                else:
                    c = brick[2]
            cv.set(x, y, c)

    # Heavy iron corner posts, end straps & diagonal X-bracing on left (x=4..15) & right (x=32..43) bays
    for px in (5, 15, 32, 42):
        cv.vline(px, 18, 34, steel[3] if px < 30 else steel[2])
        for ry in (20, 24, 28, 32):
            cv.set(px, ry, steel[5] if px < 30 else steel[4])
    # Diagonal iron brace straps on side bays
    cv.line(6, 33, 14, 20, steel[2])
    cv.line(6, 32, 14, 19, steel[3])
    cv.line(33, 20, 41, 33, steel[2])
    cv.line(33, 19, 41, 32, steel[3])

    # Louvered brass ventilation grilles high on left & right bays
    for vx in (7, 35):
        cv.rect(vx, 20, vx + 5, 23, yel[2])
        cv.hline(vx, vx + 5, 20, yel[4])
        cv.hline(vx + 1, vx + 4, 21, kuro[1])
        cv.hline(vx + 1, vx + 4, 22, org[2])

    # Central Sliding Planked Cargo Door (x=16..31, y=19..34)
    # Overhead iron roller rail + brass trolley hangers (extending right so door can slide!)
    cv.hline(15, 38, 18, steel[4])
    cv.hline(15, 38, 19, kuro[1])
    for rx in (18, 29):
        cv.rect(rx, 18, rx + 1, 20, yel[4])
    # Cast shadow of proud sliding door on right & bottom
    cv.vline(32, 20, 34, dwood[0])
    # Door frame & recessed vertical oak planks
    cv.rect(16, 20, 31, 33, wood[4])
    cv.hline(16, 31, 20, cedar[5])
    cv.vline(16, 20, 33, cedar[4])
    cv.vline(31, 20, 33, wood[2])
    cv.hline(16, 31, 33, wood[2])
    # Inner door panels (upper & lower framed oak planks separated by mid rail y=26..27)
    for py0, py1 in ((21, 25), (28, 32)):
        for y in range(py0, py1 + 1):
            for x in range(18, 30):
                cv.set(x, y, wood[2] if x % 2 == 0 else (cedar[4] if x < 25 else cedar[3]))
    # Horizontal iron strap hinges across door
    cv.hline(16, 31, 26, wood[5])
    cv.hline(16, 31, 27, wood[2])

    # Gleaming vertical Brass Lock Bar, Handle & Hasp Padlock (x=28..30, y=22..31)
    cv.vline(29, 22, 31, yel[4])
    cv.vline(30, 22, 31, yel[2])
    cv.set(29, 22, yel[5])
    cv.rect(27, 26, 30, 28, yel[3])  # brass hasp plate
    cv.set(28, 26, yel[5])
    cv.rect(28, 28, 29, 30, org[4])  # padlock body

    # 6) Spoked Rail Wheels & Brass Axleboxes
    for wx in (12, 35):
        cv.hline(wx - 5, wx + 5, 35, steel[3])
        cv.hline(wx - 4, wx + 4, 36, org[2])
        draw_spoked_wheel(cv, wx, 39, rad=4)

    return cv.save("sp-ogv2-wagon-box.png")


# ---------------------------------------------------------------------------
# 4. sp-ogv2-coal-heap.png (32x16, 2x1)
# ---------------------------------------------------------------------------
def build_coal_heap() -> Path:
    cv = Canvas(32, 16)
    kuro = R["kuro"]
    asph = R["asphalt"]
    steel = R["steel"]
    tile = R["tile"]
    brick = R["brick"]
    org = R["orange"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]

    # 1) Opaque base shadow with irregular mound silhouette (y=11..15)
    cv.ellipse_fill(15.5, 13.0, 13.5, 2.4, asph[0])
    cv.ellipse_fill(14.5, 12.6, 11.0, 1.8, kuro[0])

    # 2) Base silhouette of asymmetric twin-peak 3/4 coal mound (x=3..26, y=3..14)
    mound_poly = [
        (3, 13), (4, 10), (7, 6), (11, 3), (15, 3),
        (18, 5), (22, 5), (25, 8), (26, 12), (23, 14), (8, 14),
    ]
    cv.poly_fill(mound_poly, kuro[1])

    # 3) Layered dark-slate faceted coal nuggets (back-to-front painter's order!)
    # Each nugget: (x0, y0, w, h, tier)
    nuggets = [
        (10, 3, 5, 3, "peak"),
        (14, 4, 4, 3, "mid"),
        (19, 5, 4, 3, "peak"),
        (6, 6, 5, 3, "peak"),
        (11, 6, 5, 3, "peak"),
        (16, 7, 5, 3, "mid"),
        (21, 7, 4, 3, "dark"),
        (4, 9, 4, 3, "mid"),
        (8, 9, 5, 3, "peak"),
        (13, 9, 5, 3, "peak"),
        (18, 9, 4, 3, "mid"),
        (5, 11, 4, 3, "mid"),
        (9, 11, 5, 3, "mid"),
        (14, 11, 5, 3, "peak"),
        (19, 11, 5, 3, "dark"),
        (2, 12, 2, 2, "mid"),   # stray left coal lump
        (27, 13, 2, 2, "dark"),  # stray right coal lump
    ]
    for nx, ny, nw, nh, tier in nuggets:
        # Deep crevice shadow border (right & bottom) — strictly kuro[0], ZERO #000000
        cv.rect(nx, ny, nx + nw - 1, ny + nh - 1, kuro[0])
        # Steep side facet
        side_c = kuro[3] if tier == "peak" else (kuro[2] if tier == "mid" else kuro[1])
        top_c = kuro[4] if tier == "peak" else (kuro[3] if tier == "mid" else kuro[2])
        cv.rect(nx, ny, nx + nw - 2, ny + nh - 2, side_c)
        # Top-left sunlit cleavage plane
        cv.hline(nx, nx + max(0, nw - 3), ny, top_c)
        if nw >= 4:
            cv.set(nx, ny + 1, top_c)
        # Sharp cool-steel specular glint on sunlit anthracite faces!
        if tier == "peak":
            cv.set(nx + 1, ny, tile[5] if (nx + ny) % 2 == 0 else steel[5])
            cv.set(nx, ny, tile[4])
        elif tier == "mid":
            cv.set(nx, ny, kuro[5])

    # Warm cinder & glowing-rust dust nestled in lower coal crevices!
    for cx_d, cy_d, dc in (
        (6, 13, brick[3]),
        (7, 13, org[2]),
        (12, 13, brick[2]),
        (13, 14, brick[3]),
        (17, 13, org[2]),
        (18, 13, brick[2]),
        (24, 12, brick[2]),
    ):
        cv.set(cx_d, cy_d, dc)

    # 4) Rusted Industrial Shovel Stuck into the Right Slope (x=19..30, y=1..12)
    # 4a) Square-mouth iron scoop blade half-buried in coal (x=19..25, y=7..12)
    cv.poly_fill([(19, 10), (22, 7), (25, 9), (23, 12), (20, 12)], steel[1])
    cv.poly_fill([(20, 10), (22, 8), (24, 9), (22, 11)], steel[3])
    # Sunlit left flange of shovel blade + weathered rust patches
    cv.line(19, 10, 22, 7, steel[4])
    cv.set(21, 9, brick[4])
    cv.set(22, 10, org[2])
    cv.set(23, 10, brick[3])
    # Coal lumps overlapping bottom lip of buried blade so it looks plunged IN!
    cv.set(19, 11, kuro[2])
    cv.set(20, 12, kuro[3])
    cv.set(21, 12, kuro[0])

    # 4b) Iron socket collar + diagonal weathered oak shaft (from (23,8) up to (27,4))
    cv.set(23, 8, steel[4])
    cv.set(24, 8, kuro[1])
    for i in range(4):
        sx = 24 + i
        sy = 7 - i
        cv.set(sx, sy, cedar[4])
        cv.set(sx, sy + 1, dwood[1])

    # 4c) Classic riveted wood-and-iron D-grip handle at top-right (x=26..30, y=1..5)
    cv.line(26, 2, 29, 5, wood[2])
    cv.line(27, 1, 30, 4, cedar[5])
    cv.set(26, 3, steel[3])
    cv.set(28, 5, steel[3])
    cv.set(28, 3, dwood[0])  # inner hole outline of D-grip so handle silhouette pops!
    cv.set(29, 2, cedar[5])
    cv.set(30, 3, wood[3])

    return cv.save("sp-ogv2-coal-heap.png")


# ---------------------------------------------------------------------------
# 5. sp-ogv2-anvil.png (16x16, 1x1)
# ---------------------------------------------------------------------------
def build_anvil() -> Path:
    cv = Canvas(16, 16)
    kuro = R["kuro"]
    asph = R["asphalt"]
    steel = R["steel"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    yel = R["yellow"]

    # 1) Opaque ground shadow (x=2..15, y=13..15)
    cv.hline(3, 14, 13, asph[0])
    cv.hline(2, 15, 14, asph[0])
    cv.hline(4, 14, 15, asph[0])
    cv.rect(4, 13, 12, 14, kuro[0])

    # 2) Weathered Oak Tree-Stump Block in 3/4 View (x=3..12, y=8..14)
    # 3/4 exposed end-grain top surface of oak stump around anvil base (y=8..9)
    cv.hline(4, 11, 8, cedar[4])
    cv.hline(3, 12, 9, cedar[5])
    cv.set(3, 9, wood[2])
    cv.set(12, 9, wood[2])

    # Cylindrical fluted oak stump body + root flare (y=10..14)
    for y in range(10, 15):
        xl = 2 if y == 14 else 3
        xr = 13 if y == 14 else 12
        for x in range(xl, xr + 1):
            if x == xl:
                c = dwood[1]
            elif x == xr or y == 14:
                c = dwood[0]
            elif x <= 5:
                c = wood[6] if x == 4 else wood[5]
            elif x <= 8:
                c = wood[3] if x == 7 and y >= 12 else wood[4]  # bark grain split at x=7
            elif x <= 10:
                c = wood[3]
            else:
                c = wood[2]
            cv.set(x, y, c)

    # Riveted forged iron strap hoop around oak stump waist (y=11, curving to y=12 center!)
    for x in range(3, 13):
        hy = 11 if x in (3, 12) else 11
        if x == 3:
            c = steel[1]
        elif x <= 5:
            c = steel[4]
        elif x <= 9:
            c = steel[3]
        elif x <= 11:
            c = steel[2]
        else:
            c = kuro[1]
        cv.set(x, hy, c)
    # Bright rivets + vertical iron hold-down clamp spiking the anvil foot into the stump
    cv.set(5, 11, yel[4])
    cv.set(10, 11, yel[3])
    cv.vline(8, 8, 11, kuro[2])
    cv.set(8, 10, steel[4])

    # 3) Blacksmith's Forged Steel Anvil in Crisp 3/4 View (x=0..14, y=2..8)
    # 3a) Forged arched base feet sitting on stump top (x=4..12, y=8)
    cv.hline(4, 12, 8, steel[3])
    cv.set(4, 8, steel[1])
    cv.set(5, 8, steel[4])
    cv.set(6, 8, steel[4])
    cv.set(8, 8, dwood[1])  # arched cutout between front & rear toes!
    cv.set(11, 8, steel[2])
    cv.set(12, 8, kuro[1])

    # 3b) Narrow forged waist (x=6..11, y=6..7)
    for y in (6, 7):
        cv.set(6, y, steel[1])
        cv.set(7, y, steel[3])
        cv.set(8, y, steel[3] if y == 7 else steel[2])
        cv.set(9, y, steel[2])
        cv.set(10, y, steel[1])
        if y == 6:
            cv.set(11, y, kuro[1])

    # 3c) Sunlit Flat Steel Top Working Face + Heel + Cutting Step (x=4..14, y=2..5)
    # Far edge & sunlit flat top face (y=2..4: clearly 3px tall 3/4 top plane!)
    cv.hline(5, 13, 2, steel[4])    # crisp steel top-back bevel (material outline steel[2] at corners)
    cv.set(5, 2, steel[2])
    cv.set(14, 2, steel[2])
    cv.hline(5, 14, 3, steel[6])    # brilliant sunlit polished steel face!
    cv.set(13, 3, steel[5])
    cv.set(14, 3, steel[3])
    cv.set(12, 3, kuro[1])          # square hardy hole on top face!
    cv.set(11, 3, steel[5])
    cv.hline(5, 14, 4, steel[5])    # front lip of flat top face
    cv.set(13, 4, steel[4])
    cv.set(14, 4, steel[2])
    # Vertical side thickness of steel face & heel overhang (y=5)
    cv.hline(5, 14, 5, steel[2])
    cv.set(6, 5, steel[3])
    cv.set(7, 5, steel[3])
    cv.set(13, 5, steel[1])
    cv.set(14, 5, kuro[1])

    # Cutting step table between main face and horn (x=4, y=3..5)
    cv.set(4, 3, steel[5])
    cv.set(4, 4, steel[4])
    cv.set(4, 5, steel[2])

    # 3d) Tapered Conical 3/4 Horn projecting left (x=0..3, y=3..6)
    # x=3 (thick root of horn)
    cv.set(3, 3, steel[5])
    cv.set(3, 4, steel[6])
    cv.set(3, 5, steel[3])
    cv.set(3, 6, kuro[1])
    # x=2
    cv.set(2, 3, steel[4])
    cv.set(2, 4, steel[6])
    cv.set(2, 5, steel[2])
    # x=1
    cv.set(1, 4, steel[5])
    cv.set(1, 5, steel[2])
    # x=0 (crisp forged point!)
    cv.set(0, 4, steel[4])

    return cv.save("sp-ogv2-anvil.png")


# ---------------------------------------------------------------------------
# 6. sp-ogv2-barrel.png (16x32, 1x2)
# ---------------------------------------------------------------------------
def build_barrel() -> Path:
    cv = Canvas(16, 32)
    kuro = R["kuro"]
    asph = R["asphalt"]
    steel = R["steel"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    white = R["white"]
    glass = R["glass"]

    # 1) Opaque ground shadow (x=2..15, y=27..30)
    cv.ellipse_fill(8.8, 28.6, 6.2, 1.9, asph[0])
    cv.ellipse_fill(8.0, 28.4, 5.0, 1.3, kuro[0])

    # 2) Tall Bulging Coopered Oak Stave Body (y=8..28)
    # Width bulges from 12px (x=2..13) at top/bottom chimes to 14px (x=1..14) through mid-bilge!
    for y in range(8, 29):
        bulge = (12 <= y <= 24)
        xl = 1 if bulge else 2
        xr = 14 if bulge else 13
        # Bottom ellipse rounding at y=28
        if y == 28:
            xl, xr = 4, 11
        elif y == 27:
            xl, xr = 3, 12

        for x in range(xl, xr + 1):
            if x == xl:
                c = dwood[1]
            elif x == xr or y == 28:
                c = dwood[0]
            elif y == 27 and x in (3, 12):
                c = dwood[0]
            else:
                # Cylindrical top-left sunlit oak stave shading across x
                nx = (x - xl) / float(xr - xl)
                if nx < 0.22:
                    c = wood[5]
                elif nx < 0.42:
                    c = cedar[4]
                elif nx < 0.62:
                    c = wood[4]
                elif nx < 0.80:
                    c = wood[3]
                else:
                    c = wood[2]

                # Vertical coopered stave seams curving subtly with barrel bilge!
                seam_xs = (4, 8, 11) if bulge else (4, 8, 11)
                if x in seam_xs and 11 <= y <= 26:
                    idx = wood.index(c) if c in wood else 4
                    c = wood[max(1, idx - 1)]
            cv.set(x, y, c)

    # 3) 3 Riveted Iron & Brass Pressure Hoops (curving +1px downward across front center!)
    def draw_hoop(y_edge: int, ramp: list[Color], hi_idx: int, mid_idx: int, lo_idx: int, out_c: Color) -> None:
        bulge = (12 <= y_edge <= 24)
        xl = 1 if bulge else 2
        xr = 14 if bulge else 13
        for x in range(xl, xr + 1):
            drop = 1 if (xl + 2 < x < xr - 2) else 0
            hy = y_edge + drop
            if x == xl:
                c = ramp[lo_idx]
            elif x == xr:
                c = out_c
            elif x <= xl + 3:
                c = ramp[hi_idx]
            elif x <= xl + 7:
                c = ramp[mid_idx]
            elif x <= xr - 3:
                c = ramp[lo_idx]
            else:
                c = out_c
            cv.set(x, hy, c)
            cv.set(x, hy + 1, out_c if x > xr - 3 else ramp[max(0, lo_idx - 1)])
        # Crisp rivets on hoop
        cv.set(xl + 2, y_edge, ramp[min(len(ramp) - 1, hi_idx + 1)])
        cv.set(7, y_edge + 1, ramp[min(len(ramp) - 1, hi_idx + 1)])
        cv.set(11, y_edge + 1, ramp[mid_idx])

    # Upper riveted steel hoop (y=12..14)
    draw_hoop(12, steel, 5, 3, 2, kuro[1])
    # Center heavy brass pressure manifold hoop (y=18..20)
    draw_hoop(18, yel, 4, 3, 2, yel[0])
    # Lower riveted steel bilge hoop (y=24..26)
    draw_hoop(24, steel, 4, 3, 2, kuro[1])

    # Vertical Steampunk Sight-Glass & Copper Spigot Tap on Front (x=6..9, y=15..23)
    # Brass mounting bosses + glowing pressurized teal sight-tube!
    cv.rect(6, 15, 7, 22, yel[2])
    cv.set(6, 15, yel[4])
    cv.set(6, 22, yel[3])
    cv.set(6, 16, glass[5])
    cv.set(6, 17, glass[6])
    cv.set(6, 20, glass[4])
    cv.set(6, 21, glass[3])
    # Copper tap valve jutting slightly front-right at center manifold (x=8..10, y=19..21)
    cv.rect(8, 19, 10, 20, org[4])
    cv.set(9, 18, yel[5])   # T-cock handle
    cv.set(9, 21, org[2])   # spigot nozzle

    # 4) 3/4 Elliptical Chime Rim & Sunlit Recessed Circular Top Lid (x=2..13, y=4..11)
    # Outer top iron/wood chime ellipse (x=2..13, y=5..11)
    top_spans = {
        4: (5, 10),
        5: (3, 12),
        6: (2, 13),
        7: (2, 13),
        8: (2, 13),
        9: (2, 13),
        10: (3, 12),
        11: (5, 10),
    }
    for y, (xl, xr) in top_spans.items():
        for x in range(xl, xr + 1):
            if y == 4 or (y == 5 and x in (3, 4, 11, 12)):
                # Back chime rim top edge
                cv.set(x, y, steel[3] if x < 9 else steel[2])
            elif y == 11 or (y == 10 and x in (3, 4, 11, 12)):
                # Near-front chime rim catching bright top-left light!
                cv.set(x, y, steel[5] if x < 9 else steel[3])
            elif x == xl or x == xr:
                cv.set(x, y, steel[2] if x == xl else kuro[1])
            elif y == 5 or (y == 6 and x in (3, 12)):
                # Inner chime wall shadow -> proves the lid is RECESSED!
                cv.set(x, y, wood[2] if x < 9 else wood[1])
            else:
                # Sunlit recessed circular oak lid planks!
                if y == 8:
                    c = cedar[3]  # horizontal lid plank seam
                elif x + y < 15:
                    c = cedar[6]
                elif x + y < 18:
                    c = cedar[5]
                else:
                    c = cedar[4]
                cv.set(x, y, c)

    # 5) Brass Pressure Valve Bung, Relief Wheel & Mini Dial Gauge on Top Lid (y=2..8)
    # Hexagonal brass bung boss seated in center of recessed lid (x=6..9, y=6..8)
    cv.rect(6, 7, 9, 8, yel[2])
    cv.hline(6, 9, 6, yel[4])
    cv.set(6, 6, yel[5])
    # Copper standpipe rising from bung (x=7..8, y=4..6)
    cv.vline(7, 4, 6, org[4])
    cv.vline(8, 4, 6, org[2])
    # Red/brass horizontal relief valve handwheel on top (x=5..10, y=2..3)
    cv.hline(5, 9, 3, red[3])
    cv.set(5, 3, red[4])
    cv.set(7, 2, yel[5])
    cv.set(7, 3, yel[4])
    cv.set(9, 3, red[1])
    # Tiny round brass pressure dial gauge to the right of standpipe (x=10..12, y=4..6)
    cv.rect(10, 4, 12, 6, yel[2])
    cv.set(10, 4, yel[4])
    cv.set(11, 5, white[5])  # bright dial face!
    cv.set(12, 6, dwood[1])

    return cv.save("sp-ogv2-barrel.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    built = [
        build_airship_docked(),
        build_wagon_coal(),
        build_wagon_box(),
        build_coal_heap(),
        build_anvil(),
        build_barrel(),
    ]
    for p in built:
        print(f"Generated: {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
