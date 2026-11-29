#!/usr/bin/env python3
"""
1-Pass Carbon Medium generator for Fallen Star P1 Wave 1 (Observatory Hero Landmarks & Displays).
Produces 5 crisp 3/4 pixel-art RGBA PNGs locked strictly to fable-city.json:
  1. fs-p1-great-telescope.png (80x96 = 5x6 tiles)
  2. fs-p1-star-lens.png       (64x80 = 4x5 tiles)
  3. fs-p1-lens-bench.png      (48x32 = 3x2 tiles)
  4. fs-p1-map-case.png        (32x16 = 2x1 tiles)
  5. fs-p1-case-scroll.png     (32x32 = 2x2 tiles)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-21e49eb0-3f143b003b1db009")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/ogv2-fallen-p1/pieces"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def load_palette(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols = [hex_to_rgba(h) for h in hex_list]
        ramps[name] = cols
        for c in cols:
            allowed.add((c[0], c[1], c[2]))
    return ramps, allowed


R, ALLOWED_RGB = load_palette(PALETTE_PATH)
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        flat = [c for row in self.px for c in row]
        img.putdata(flat)
        return img


def oct_norm(dx: float, dy: float) -> float:
    """Normalized 3/4 octagon distance (<= 1.0 is inside)."""
    ax = abs(dx)
    ay = abs(dy)
    return max(ax, ay, (ax + ay) * 0.72)


# ---------------------------------------------------------------------------
# 1. fs-p1-great-telescope.png (80x96 = 5x6 tiles)
# ---------------------------------------------------------------------------
def make_great_telescope() -> Image.Image:
    cv = Canvas(80, 96)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    st = R["stone"]
    cn = R["concrete"]
    pv = R["pavement"]
    sl = R["steel"]
    gl = R["glass"]
    bl = R["blue"]
    wh = R["white"]
    ik = R["ink"]
    sw = R["straw"]

    # --- A. Lower 2-tile Stepped Octagonal Dais & Stone Pier (y = 50..94) ---
    cx_dais, cy_dais = 40.0, 82.0
    rx_dais, ry_dais = 35.5, 9.5
    riser_h = 5

    # 1px bottom-right contact shadow under octagonal dais
    for y in range(74, 95):
        for x in range(4, 77):
            d = oct_norm((x - (cx_dais + 1.0)) / rx_dais, (y - (cy_dais + riser_h + 0.6)) / ry_dais)
            if d <= 1.0 and x >= 32 and y >= 87:
                cv.set(x, y, dw[0])

    # Dais vertical wooden step riser (extruded down from top octagon)
    for dy_step in range(riser_h, 0, -1):
        for y in range(70, 95):
            for x in range(3, 77):
                d = oct_norm((x - cx_dais) / rx_dais, (y - (cy_dais + dy_step)) / ry_dais)
                if d <= 1.0:
                    if d > 0.94 or dy_step == riser_h:
                        cv.set(x, y, dw[0])
                    elif dy_step == 1:
                        cv.set(x, y, wd[5] if x < 42 else wd[3])
                    else:
                        if x < 24:
                            c = wd[5] if (x % 5 != 0) else wd[3]
                        elif x <= 56:
                            c = wd[4] if (x % 5 != 0) else dw[3]
                            if dy_step == riser_h - 1:
                                c = dw[2]
                        else:
                            c = dw[3] if (x % 5 != 0) else dw[1]
                        cv.set(x, y, c)

    # Dais 3/4 elliptical-octagonal top deck + radial planks + brass degree ring
    for y in range(71, 93):
        for x in range(3, 77):
            dx = (x - cx_dais) / rx_dais
            dy = (y - cy_dais) / ry_dais
            d = oct_norm(dx, dy)
            if d <= 1.0:
                ell_r = math.hypot(dx, dy)
                if d > 0.95:
                    c = dw[0]
                elif d > 0.89:
                    c = cd[5] if (dx + dy < 0.0) else wd[4]
                elif 0.74 <= ell_r <= 0.83:
                    # Inlaid brass azimuth degree ring with tick markings
                    ang = math.atan2(dy, dx)
                    deg_idx = int(round((ang + math.pi) * 18.0 / math.pi))
                    is_tick = (deg_idx % 2 == 0) and (0.76 <= ell_r <= 0.81)
                    if is_tick:
                        c = yl[5] if (dx + dy < -0.1) else yl[3]
                    else:
                        c = yl[3] if (dx + dy < 0.0) else yl[1]
                else:
                    # Radial/parallel warm mahogany-oak planks
                    plank_seam = ((x - 4) % 6 == 0)
                    in_pier_shadow = (x > 42 and y > 78 and ell_r < 0.68)
                    if plank_seam:
                        c = dw[2] if in_pier_shadow else dw[3]
                    elif in_pier_shadow:
                        c = dw[3] if ((x + y) % 4 != 0) else wd[2]
                    else:
                        if dx + dy < -0.35:
                            c = cd[4] if ((x * 3 + y) % 7 != 0) else wd[5]
                        elif dx + dy < 0.25:
                            c = wd[5] if ((x * 5 + y) % 7 != 0) else wd[4]
                        else:
                            c = wd[4] if ((x + y) % 5 != 0) else wd[3]
                cv.set(x, y, c)

    # Stepped Octagonal Stone Pier Base Plinth (cx=40, y=75..83)
    cx_pier = 40.0
    for dy_s in range(4, -1, -1):
        for y in range(74, 85):
            for x in range(21, 60):
                d = oct_norm((x - cx_pier) / 16.5, (y - (78.5 + dy_s * 0.8)) / 4.5)
                if d <= 1.0:
                    if d > 0.91 or dy_s == 4:
                        cv.set(x, y, ik[0])
                    elif dy_s == 0:
                        cv.set(x, y, cn[5] if x < 40 else st[4])
                    else:
                        cv.set(x, y, st[5] if x < 33 else (st[3] if x <= 47 else pv[2]))

    # Main Octagonal Carved Ashlar Stone Pier Shaft (x=27..53, y=55..79)
    for y in range(55, 80):
        yc = 55.0 + (y - 55)
        for x in range(26, 55):
            # Bottom curve follows octagon at y~77
            dx = (x - cx_pier) / 13.5
            bot_lim = 76.5 + 3.2 * max(0.0, 1.0 - abs(dx) * 0.75)
            if y <= bot_lim and abs(dx) <= 1.0:
                if abs(dx) > 0.92 or y >= bot_lim - 0.8:
                    c = ik[0]
                elif 70 <= y <= 71:
                    # Brass retaining band with rivets
                    if y == 70 and (x in (30, 36, 44, 50)):
                        c = yl[5] if x < 42 else yl[3]
                    elif x < 34:
                        c = yl[4] if y == 70 else yl[3]
                    elif x <= 46:
                        c = yl[3] if y == 70 else yl[2]
                    else:
                        c = yl[2] if y == 70 else yl[1]
                else:
                    # 3 octagonal visible stone facets + ashlar block courses
                    course = (y - 55) // 4
                    mortar_h = ((y - 55) % 4 == 0)
                    joint_x = (x + (course % 2) * 4) % 8 == 0
                    if x < 33:
                        # Left lit facet
                        c = st[3] if (mortar_h or joint_x) else (cn[5] if (y % 4 == 1) else st[5])
                    elif x <= 47:
                        # Front facet
                        if x == 33:
                            c = cn[5]
                        elif x == 47:
                            c = pv[2]
                        elif mortar_h or joint_x:
                            c = pv[2]
                        else:
                            c = st[5] if (y % 4 == 1 and x < 42) else st[4]
                    else:
                        # Right shaded facet
                        c = pv[1] if (mortar_h or joint_x) else pv[2]
                cv.set(x, y, c)

    # Pier Top 3/4 Octagonal Stone Cornice Platform (cx=40, cy=54, rx=15.5, ry=4.8)
    for dy_c in (3, 2, 1):
        for y in range(49, 63):
            for x in range(23, 58):
                d = oct_norm((x - cx_pier) / 15.5, (y - (54.0 + dy_c)) / 4.8)
                if d <= 1.0:
                    if d > 0.92 or dy_c == 3:
                        cv.set(x, y, ik[0])
                    else:
                        cv.set(x, y, st[5] if x < 34 else (st[4] if x <= 46 else pv[2]))

    for y in range(48, 60):
        for x in range(23, 58):
            dx = (x - cx_pier) / 15.5
            dy = (y - 54.0) / 4.8
            d = oct_norm(dx, dy)
            if d <= 1.0:
                ell = math.hypot(dx, dy)
                if d > 0.92:
                    c = ik[0]
                elif 0.56 <= ell <= 0.74:
                    # Brass setting ring on top of pier platform
                    c = yl[4] if (dx + dy < 0.0) else yl[2]
                else:
                    c = cn[6] if (dx + dy < -0.3) else (cn[5] if (dx + dy < 0.2) else st[5])
                cv.set(x, y, c)

    # --- B. Heavy Cast-Iron & Brass Equatorial Gear Mount (y = 33..55) ---
    # Cast-iron flanged pier foot
    for y in range(51, 56):
        hw = 6 if y >= 53 else 5
        for x in range(40 - hw, 40 + hw + 1):
            dx = x - 40
            if abs(dx) == hw or y == 55:
                c = sl[0]
            elif dx < -1:
                c = sl[4]
            elif dx <= 2:
                c = sl[3]
            else:
                c = sl[1]
            cv.set(x, y, c)

    # Brass & cast-iron vertical pillar + equatorial housing (y = 37..52)
    for y in range(38, 53):
        for x in range(36, 45):
            dx = x - 40
            if x in (36, 44):
                c = yl[0]
            elif dx == -3:
                c = yl[4]
            elif dx in (-2, -1):
                c = yl[5] if dx == -2 else yl[4]
            elif dx in (0, 1):
                c = yl[3]
            else:
                c = yl[1]
            cv.set(x, y, c)

    # Counterweight shaft & brass counterweight disc extending down-right to (53, 46)
    for step in range(0, 16):
        sx = int(round(40 + step * 0.85))
        sy = int(round(37 + step * 0.62))
        cv.set(sx, sy - 1, sl[4])
        cv.set(sx, sy, sl[2])
        cv.set(sx, sy + 1, sl[0])

    # Brass counterweight cylinder around (51, 45)
    for y in range(41, 50):
        for x in range(47, 56):
            r = math.hypot((x - 51.0) / 3.8, (y - 45.0) / 3.8)
            if r <= 1.0:
                if r > 0.78:
                    c = yl[0]
                elif (x - 51) + (y - 45) < -1:
                    c = yl[5]
                elif (x - 51) + (y - 45) < 1:
                    c = yl[3]
                else:
                    c = yl[1]
                cv.set(x, y, c)

    # Toothed Brass Equatorial Gear Wheel at (45, 41)
    for y in range(37, 46):
        for x in range(41, 50):
            r = math.hypot(x - 45.0, y - 41.0)
            if r <= 3.6:
                if r > 2.7:
                    ang_i = int(round(math.atan2(y - 41.0, x - 45.0) * 6.0))
                    c = yl[0] if (ang_i % 2 == 0) else yl[3]
                elif r < 1.2:
                    c = sl[4]
                else:
                    c = yl[4] if (x + y < 86) else yl[2]
                cv.set(x, y, c)

    # Cast-iron equatorial saddle block at (36..44, 34..40)
    for y in range(34, 41):
        for x in range(35, 45):
            if x in (35, 44) or y in (34, 40):
                cv.set(x, y, sl[0])
            else:
                cv.set(x, y, sl[4] if (x < 39) else (sl[3] if x < 42 else sl[2]))

    # --- C. Grand Tapered Brass & Mahogany Optical Tube ---
    # Axis from ocular base P0=(11, 61) to objective mouth P1=(65, 13)
    p0x, p0y = 11.0, 61.0
    p1x, p1y = 65.0, 13.0
    dx_axis = p1x - p0x
    dy_axis = p1y - p0y
    L = math.hypot(dx_axis, dy_axis)
    ux, uy = dx_axis / L, dy_axis / L
    # v points up-left (toward light source!)
    vx, vy = uy, -ux  # uy < 0 -> vx < 0, -ux < 0 -> vy < 0! Wait: uy = -48/L < 0, -ux = -54/L < 0 -> both negative = UP-LEFT!

    def tube_radius(t: float) -> float:
        if t < 0.0:
            return 0.0
        if t < 0.06:
            return 2.6
        if t < 0.14:
            return 3.6
        if t < 0.22:
            return 4.8
        if t < 0.26:
            return 7.0  # rear brass flange
        if t < 0.72:
            # smooth mahogany taper 6.5 -> 9.2
            f = (t - 0.26) / (0.72 - 0.26)
            return 6.5 + 2.7 * f + (0.5 if (0.45 <= t <= 0.49 or 0.52 <= t <= 0.56) else 0.0)
        if t < 0.76:
            return 9.9  # front brass collar
        if t <= 1.00:
            # brass objective dew hood
            f = (t - 0.76) / 0.24
            return 10.1 + 0.6 * f
        return 0.0

    # Brass focus knob wheel below drawtube around (17, 63)
    for y in range(60, 67):
        for x in range(14, 21):
            r = math.hypot(x - 17.0, y - 63.0)
            if r <= 2.6:
                cv.set(x, y, yl[0] if r > 1.8 else (yl[5] if x + y < 80 else yl[3]))

    # Render main tapered tube body
    for y in range(1, 72):
        for x in range(4, 78):
            rx_p = x - p0x
            ry_p = y - p0y
            u_coord = rx_p * ux + ry_p * uy
            v_coord = rx_p * vx + ry_p * vy
            t = u_coord / L

            # Skip past the front elliptical cap center (handled right after for crisp 3/4 mouth)
            if -0.02 <= t <= 1.00:
                rad = tube_radius(max(0.0, t))
                if rad > 0.0 and abs(v_coord) <= rad:
                    s = v_coord / rad  # +1 is UP-LEFT (lit!), -1 is DOWN-RIGHT (shadow!)
                    # Wait: vx < 0 and vy < 0, so for a pixel UP-LEFT of axis, rx_p < 0 and ry_p < 0 -> rx_p*vx + ry_p*vy > 0!
                    # Yes! s > 0 is UP-LEFT (sunlit side), s < 0 is DOWN-RIGHT (shadow side)!
                    is_brass = (
                        t < 0.26
                        or (0.45 <= t <= 0.49)
                        or (0.52 <= t <= 0.56)
                        or t >= 0.72
                    )
                    if abs(s) >= 0.87 or t < 0.005:
                        c = yl[0] if is_brass else dw[0]
                    elif is_brass:
                        if s > 0.55:
                            c = yl[4]
                        elif s > 0.22:
                            c = yl[5]  # crisp cylindrical specular stripe!
                        elif s > -0.15:
                            c = yl[3]
                        elif s > -0.55:
                            c = yl[2]
                        else:
                            c = yl[1]
                        # Subtle brass ring seam dark line
                        if abs(t - 0.26) < 0.012 or abs(t - 0.76) < 0.012:
                            c = yl[1] if s > 0 else yl[0]
                    else:
                        # Rich polished mahogany barrel with subtle grain + highlight ridge
                        grain = ((int(round(u_coord)) // 3 + int(round(v_coord))) % 5 == 0)
                        if s > 0.58:
                            c = ch[5]
                        elif s > 0.28:
                            c = cd[5] if not grain else ch[6]  # bright cylindrical highlight along upper barrel
                        elif s > -0.08:
                            c = ch[4] if not grain else wd[5]
                        elif s > -0.48:
                            c = ch[3] if not grain else dw[4]
                        else:
                            c = dw[2] if s > -0.72 else dw[1]
                    cv.set(x, y, c)

    # 3/4 Elliptical Front Objective Hood Opening & Sapphire Lens around P1=(65, 13)
    ru_mouth = 4.3
    rv_mouth = 10.7
    for y in range(1, 29):
        for x in range(52, 79):
            du = (x - p1x) * ux + (y - p1y) * uy
            dv = (x - p1x) * vx + (y - p1y) * vy
            ell = math.hypot(du / ru_mouth, dv / rv_mouth)
            if ell <= 1.0:
                if ell >= 0.86:
                    c = yl[0]
                elif ell >= 0.70:
                    c = yl[5] if dv > 2.0 else (yl[3] if dv > -3.0 else yl[2])
                elif ell >= 0.58:
                    # Recessed inner brass hood shadow wall
                    c = yl[0] if dv > 0 else yl[1]
                else:
                    # Curved blue-tinted glass objective lens!
                    # Shift lens gradient slightly up-left for starlight refraction
                    gn = (dv / (rv_mouth * 0.58)) * 0.65 - (du / (ru_mouth * 0.58)) * 0.35
                    if 0.15 <= dv / (rv_mouth * 0.58) <= 0.68 and -0.45 <= du / (ru_mouth * 0.58) <= 0.25:
                        c = wh[6] if dv / (rv_mouth * 0.58) > 0.36 else gl[6]
                    elif gn > 0.35:
                        c = gl[5]
                    elif gn > 0.0:
                        c = bl[4]
                    elif gn > -0.35:
                        c = bl[3]
                    else:
                        c = gl[2]
                cv.set(x, y, c)

    # Ocular Eyepiece Cup & Tiny Lens at Lower-Left P0=(9.5, 62.5)
    for y in range(58, 67):
        for x in range(6, 15):
            r = math.hypot(x - 9.5, y - 62.5)
            if r <= 3.1:
                if r >= 2.2:
                    c = dw[0]
                elif r >= 1.3:
                    c = yl[4] if (x + y < 72) else yl[2]
                else:
                    c = wh[6] if (x == 9 and y == 62) else bl[3]
                cv.set(x, y, c)

    # Parallel Brass Finder Scope above-left of main barrel (t = 0.29..0.63, v_offset = +10.8)
    for stalk_t in (0.36, 0.55):
        su = stalk_t * L
        for sv in range(6, 11):
            px_i = int(round(p0x + su * ux + sv * vx))
            py_i = int(round(p0y + su * uy + sv * vy))
            cv.set(px_i, py_i, sl[1])
            cv.set(px_i + 1, py_i, sl[3])

    for y in range(14, 52):
        for x in range(14, 52):
            rx_p = x - p0x
            ry_p = y - p0y
            u_coord = rx_p * ux + ry_p * uy
            v_coord = (rx_p * vx + ry_p * vy) - 10.8
            t = u_coord / L
            if 0.28 <= t <= 0.63 and abs(v_coord) <= 2.3:
                if abs(v_coord) >= 1.55 or t < 0.29 or t > 0.62:
                    if t > 0.615 and abs(v_coord) < 1.3:
                        c = gl[5]  # tiny blue lens glint at tip of finder scope
                    else:
                        c = yl[0]
                elif v_coord > 0.35:
                    c = yl[5]
                elif v_coord > -0.45:
                    c = yl[3]
                else:
                    c = yl[2]
                cv.set(x, y, c)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 2. fs-p1-star-lens.png (64x80 = 4x5 tiles)
# ---------------------------------------------------------------------------
def make_star_lens() -> Image.Image:
    cv = Canvas(64, 80)
    dw = R["darkwood"]
    yl = R["yellow"]
    st = R["stone"]
    cn = R["concrete"]
    pv = R["pavement"]
    sl = R["steel"]
    gl = R["glass"]
    bl = R["blue"]
    nv = R["navy"]
    cw = R["coolwhite"]
    wh = R["white"]
    ik = R["ink"]

    cx = 32.0

    # --- A. Lower 2-tile Carved Marble & Bronze Octagonal Pedestal (y = 47..78) ---
    # 1px bottom-right contact shadow
    for y in range(69, 79):
        for x in range(6, 59):
            d = oct_norm((x - (cx + 1.0)) / 26.0, (y - 71.8) / 6.8)
            if d <= 1.0 and x >= 26 and y >= 74:
                cv.set(x, y, ik[0])

    # Stepped Bronze Lower Plinth Molding (y = 66..77)
    for dy_b in range(5, -1, -1):
        for y in range(64, 78):
            for x in range(5, 59):
                d = oct_norm((x - cx) / 26.0, (y - (70.5 + dy_b)) / 6.5)
                if d <= 1.0:
                    if d > 0.93 or dy_b == 5:
                        c = yl[0] if dy_b < 5 else ik[0]
                    elif dy_b in (3, 4):
                        # Sculpted antique bronze base band with corner bosses
                        is_boss = (x in (14, 23, 32, 41, 50)) and dy_b == 3
                        if is_boss:
                            c = yl[5] if x < 36 else yl[4]
                        elif x < 21:
                            c = yl[4] if dy_b == 3 else yl[3]
                        elif x <= 43:
                            c = yl[3] if dy_b == 3 else yl[2]
                        else:
                            c = yl[2] if dy_b == 3 else yl[1]
                    else:
                        c = cn[5] if x < 24 else (st[5] if x <= 40 else st[3])
                    cv.set(x, y, c)

    # Carved Marble Octagonal Drum (y = 54..72, rx=23, ry=6.5)
    for y in range(54, 73):
        for x in range(8, 57):
            dx = (x - cx) / 23.0
            bot_y = 68.5 + 4.5 * max(0.0, 1.0 - abs(dx) * 0.72)
            if abs(dx) <= 1.0 and y <= bot_y:
                if abs(dx) > 0.93 or y >= bot_y - 0.8:
                    c = ik[0]
                elif x < 20:
                    # Left sunlit marble facet
                    vein = ((x + y * 2) % 11 == 0)
                    c = cn[4] if vein else (cn[6] if x < 15 else cn[5])
                elif x <= 44:
                    # Front center marble facet with vertical recessed pilaster grooves
                    if x in (20, 44):
                        c = st[3] if x == 20 else pv[2]
                    elif y == 59 or y == 69:
                        c = st[4]
                    else:
                        vein = ((x * 2 - y) % 13 == 0)
                        c = st[5] if vein else (cn[5] if x < 33 else cn[4])
                else:
                    # Right shaded marble facet
                    vein = ((x + y) % 9 == 0)
                    c = pv[2] if vein else st[3]
                cv.set(x, y, c)

    # Inlaid Golden Star Motifs on Front & Side Marble Facets
    # Center 4-pointed golden sanctuary star around (32, 64)
    star_center = (32, 64)
    sx0, sy0 = star_center
    for dy_s in range(-3, 4):
        for dx_s in range(-4, 5):
            ax, ay = abs(dx_s), abs(dy_s)
            if (ax == 0 and ay <= 3) or (ay == 0 and ax <= 4) or (ax == 1 and ay == 1):
                if ax == 0 and ay == 0:
                    sc = wh[6]
                elif ax + ay <= 2:
                    sc = yl[5]
                else:
                    sc = yl[3]
                cv.set(sx0 + dx_s, sy0 + dy_s, sc)
            elif (ax == 1 and ay == 2) or (ax == 2 and ay == 1):
                cv.set(sx0 + dx_s, sy0 + dy_s, yl[1])

    # Left & Right smaller inlaid bronze star diamonds at (15, 63) and (49, 63)
    for fx, fy, bright in ((15, 63, True), (49, 63, False)):
        cv.set(fx, fy, yl[5] if bright else yl[4])
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.set(fx + ox, fy + oy, yl[3] if bright else yl[2])
        cv.set(fx, fy - 2, yl[2] if bright else yl[1])
        cv.set(fx, fy + 2, yl[2] if bright else yl[1])

    # Top 3/4 Octagonal Carved Marble Platform (cx=32, cy=54, rx=24, ry=7.2)
    for dy_p in (2, 1):
        for y in range(47, 64):
            for x in range(7, 58):
                d = oct_norm((x - cx) / 24.0, (y - (54.0 + dy_p)) / 7.2)
                if d <= 1.0:
                    cv.set(x, y, ik[0] if d > 0.93 else (cn[4] if x < 34 else st[3]))

    for y in range(46, 62):
        for x in range(7, 58):
            dx = (x - cx) / 24.0
            dy = (y - 54.0) / 7.2
            d = oct_norm(dx, dy)
            if d <= 1.0:
                ell = math.hypot(dx, dy)
                if d > 0.93:
                    c = ik[0]
                elif d > 0.86:
                    c = cn[6] if (dx + dy < 0.1) else st[5]
                elif 0.64 <= ell <= 0.75:
                    # Inlaid golden astrolabe ring on top marble face
                    ang_i = int(round(math.atan2(dy, dx) * 8.0))
                    c = yl[4] if (dx + dy < 0.0) else yl[2]
                    if ang_i % 2 == 0 and 0.67 <= ell <= 0.72:
                        c = yl[5] if (dx + dy < 0.0) else yl[3]
                else:
                    # Cast shadow from lens & gimbal on right-lower marble top
                    if x > 30 and y > 54 and ell < 0.62:
                        c = st[4]
                    else:
                        c = cn[6] if (dx + dy < -0.25) else (cn[5] if (dx + dy < 0.25) else st[5])
                cv.set(x, y, c)

    # Central Heavy Bronze Gimbal Base Socket (cx=32, cy=53.5, rx=7.5, ry=3.0)
    for dy_g in (2, 1, 0):
        for y in range(50, 59):
            for x in range(23, 42):
                r = math.hypot((x - cx) / 7.5, (y - (53.0 + dy_g)) / 2.8)
                if r <= 1.0:
                    if r > 0.82 or dy_g == 2:
                        c = yl[0]
                    elif dy_g == 0:
                        c = yl[5] if x < 32 else yl[3]
                    else:
                        c = yl[4] if x < 30 else (yl[3] if x <= 35 else yl[1])
                    cv.set(x, y, c)

    # --- B. Ornate Twin Brass Gimbal Arms (y = 19..53) ---
    # Curved arm centerline x_arm(y) from y=53 (at x=27 / 37) to y=23 (at x=8 / 56)
    def arm_offset(y_val: float) -> float:
        t = max(0.0, min(1.0, (53.0 - y_val) / 30.0))
        # Smooth bowed harp-like curve
        return 5.0 + 19.0 * (t ** 0.82) + 1.4 * math.sin(t * math.pi * 2.0)

    for y in range(22, 54):
        off = arm_offset(float(y))
        is_collar = y in (32, 33, 42, 43)
        half_w = 2.6 if is_collar else 2.1
        # Left arm (centered at cx - off)
        lc = cx - off
        for x in range(int(lc - 4), int(lc + 5)):
            d = x - lc
            if abs(d) <= half_w:
                if abs(d) >= half_w - 0.85:
                    c = yl[0]
                elif d < -0.5:
                    c = yl[5]
                elif d < 0.5:
                    c = yl[4] if is_collar else yl[3]
                else:
                    c = yl[2] if is_collar else yl[1]
                cv.set(x, y, c)
        # Right arm (centered at cx + off)
        rc = cx + off
        for x in range(int(rc - 4), int(rc + 5)):
            d = x - rc
            if abs(d) <= half_w:
                if abs(d) >= half_w - 0.85:
                    c = yl[0]
                elif d < -0.5:
                    c = yl[4]
                elif d < 0.5:
                    c = yl[3] if is_collar else yl[2]
                else:
                    c = yl[1]
                cv.set(x, y, c)

    # Left & Right Ornate Brass Trunnion Pivot Blocks at y=18..25
    for bx0, bx1, is_left in ((5, 11, True), (53, 59, False)):
        for y in range(18, 26):
            for x in range(bx0, bx1 + 1):
                if x in (bx0, bx1) or y in (18, 25):
                    c = yl[0]
                elif (x in (bx0 + 2, bx0 + 3)) and (y in (21, 22)):
                    c = sl[4] if is_left else sl[3]  # steel pivot pin
                elif y == 19 or x == bx0 + 1:
                    c = yl[5] if is_left else yl[4]
                elif y == 24 or x == bx1 - 1:
                    c = yl[1]
                else:
                    c = yl[3] if is_left else yl[2]
                cv.set(x, y, c)

    # --- C. Large Tilted Circular Sapphire-Crystal Focusing Lens (y = 5..39) ---
    cy_lens = 20.0
    rx_bezel, ry_bezel = 21.5, 13.0

    # 3D Lower Golden Brass Bezel Rim Thickness (extruded 5px down from tilted top ring)
    for dy_e in range(5, 0, -1):
        for y in range(16, 40):
            for x in range(9, 55):
                r = math.hypot((x - cx) / rx_bezel, (y - (cy_lens + dy_e)) / ry_bezel)
                if r <= 1.0:
                    if r > 0.93 or dy_e == 5:
                        c = yl[0]
                    else:
                        flute = ((x - 10) % 4 == 0)
                        if x < 22:
                            c = yl[3] if flute else yl[4]
                        elif x <= 34:
                            c = yl[2] if flute else yl[3]
                        elif x <= 44:
                            c = yl[1] if flute else yl[2]
                        else:
                            c = yl[1]
                    cv.set(x, y, c)

    # Top Tilted Concentric Brass Bezel + Sapphire-Crystal Focusing Lens
    for y in range(6, 35):
        for x in range(9, 55):
            dx = (x - cx) / rx_bezel
            dy = (y - cy_lens) / ry_bezel
            r = math.hypot(dx, dy)
            if r <= 1.0:
                if r >= 0.93:
                    c = dw[0] if (dx + dy > 0.2) else yl[0]
                elif r >= 0.77:
                    # Sculpted outer golden bezel with 8 cardinal rivets
                    ang = math.atan2(dy, dx)
                    deg8 = abs(((ang + math.pi) * 4.0 / math.pi) - round((ang + math.pi) * 4.0 / math.pi))
                    is_rivet = (deg8 < 0.08) and (0.82 <= r <= 0.88)
                    if is_rivet:
                        c = wh[6] if (dx + dy < -0.2) else yl[5]
                    elif dx + dy < -0.45:
                        c = yl[5]
                    elif dx + dy < 0.05:
                        c = yl[4]
                    elif dx + dy < 0.55:
                        c = yl[3]
                    else:
                        c = yl[2]
                elif r >= 0.70:
                    # Recessed inner brass bezel step (inverted lighting: dark top-left, lit bottom-right!)
                    c = yl[1] if (dx + dy < 0.0) else yl[4]
                else:
                    # Sapphire-Crystal Focusing Lens (r < 0.70)
                    lx = dx / 0.70
                    ly = dy / 0.70
                    lr = math.hypot(lx, ly)
                    # Light gradient from upper-left (-lx - ly)
                    lit = (-lx * 0.62 - ly * 0.78)
                    if lr > 0.90:
                        c = nv[1] if lit < 0 else bl[2]
                    elif 0.50 <= lr <= 0.58:
                        # Concentric ground crystal focusing ring
                        c = gl[6] if lit > 0.15 else (bl[5] if lit > -0.25 else bl[4])
                    else:
                        if lit > 0.52:
                            c = cw[5]
                        elif lit > 0.24:
                            c = gl[5]
                        elif lit > -0.05:
                            c = bl[4]
                        elif lit > -0.38:
                            c = gl[3] if ((x + y) % 2 == 0) else bl[3]
                        else:
                            c = bl[2] if lr < 0.72 else bl[1]

                    # Sweeping upper-left curved specular reflection arc
                    if 0.60 <= lr <= 0.80 and lx < -0.15 and ly < -0.15:
                        c = wh[6] if (0.66 <= lr <= 0.74 and lx + ly < -0.85) else gl[6]

                cv.set(x, y, c)

    # Crisp Central Starburst Specular Glint at (31, 19) + secondary starlight sparkles
    gx, gy = 31, 19
    cv.set(gx, gy, wh[6])
    for step in (1, 2, 3):
        col = wh[6] if step == 1 else (cw[5] if step == 2 else gl[6])
        cv.set(gx - step, gy, col)
        cv.set(gx + step, gy, col)
        if step <= 2:
            cv.set(gx, gy - step, wh[6] if step == 1 else cw[5])
            cv.set(gx, gy + step, wh[6] if step == 1 else cw[5])
    for ox, oy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        cv.set(gx + ox, gy + oy, cw[5])

    # Secondary tiny starlight sparkles inside sapphire crystal
    cv.set(24, 16, wh[6])
    cv.set(25, 16, gl[6])
    cv.set(39, 22, wh[6])
    cv.set(38, 22, gl[5])
    cv.set(36, 15, cw[5])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. fs-p1-lens-bench.png (48x32 = 3x2 tiles)
# ---------------------------------------------------------------------------
def make_lens_bench() -> Image.Image:
    cv = Canvas(48, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    sl = R["steel"]
    st = R["stone"]
    cn = R["concrete"]
    pv = R["pavement"]
    gl = R["glass"]
    bl = R["blue"]
    wh = R["white"]
    cr = R["cream"]
    mp = R["maple"]
    ik = R["ink"]

    # --- A. Warm Oak 3/4 Workbench Frame, Apron, Drawers & Sturdy Legs ---
    # Back raised tool-stop rail (y = 6..7, x = 2..45)
    cv.hline(3, 44, 6, dw[0])
    cv.set(2, 7, dw[0])
    cv.set(45, 7, dw[0])
    for x in range(3, 45):
        cv.set(x, 7, cd[5] if x < 28 else cd[4])

    # 3/4 Oak Tabletop Work Surface (y = 8..16, x = 2..45)
    for y in range(8, 17):
        cv.set(2, y, dw[0])
        cv.set(45, y, dw[0])
        cv.set(3, y, cd[5] if y < 14 else cd[4])
        cv.set(44, y, wd[4])
        for x in range(4, 44):
            if y == 8:
                c = wd[4]  # shadow right below raised back rail
            elif y in (11, 14):
                # Subtle horizontal oak plank joints
                c = wd[4] if ((x + y) % 9 != 0) else wd[3]
            else:
                grain = ((x * 3 + y * 5) % 11 == 0)
                if x + y < 34:
                    c = cd[5] if grain else cd[4]
                else:
                    c = cd[4] if not grain else wd[5]
            cv.set(x, y, c)

    # Bevelled Front Oak Lip (y = 17..18)
    cv.set(2, 17, dw[0])
    cv.set(45, 17, dw[0])
    for x in range(3, 45):
        cv.set(x, 17, cd[6] if x < 20 else (cd[5] if x < 36 else cd[4]))
    cv.set(2, 18, dw[0])
    cv.set(45, 18, dw[0])
    for x in range(3, 45):
        cv.set(x, 18, wd[5] if x < 26 else wd[4])

    # Overhang shadow under tabletop lip (y = 19)
    cv.hline(3, 44, 19, dw[0])

    # Front Apron, 3 Tool Drawers & 4 Timber Legs (y = 20..31)
    # Main front apron block (y = 20..27, x = 3..44)
    for y in range(20, 28):
        for x in range(3, 45):
            if x in (3, 44) or y == 27:
                c = dw[0]
            elif x in (4, 5):
                c = wd[5] if x == 4 else wd[4]
            elif x in (42, 43):
                c = wd[3] if x == 42 else dw[2]
            elif y == 26:
                c = wd[4] if x < 28 else wd[3]
            else:
                c = dw[3]
            cv.set(x, y, c)

    # Three Optician Tool Drawers: Left (7..16), Center (19..28), Right (31..40), y=20..25
    for dx0, dx1 in ((7, 16), (19, 28), (31, 40)):
        # Vertical rail dividers beside drawers
        cv.vline(dx0 - 1, 20, 25, wd[3])
        cv.vline(dx1 + 1, 20, 25, dw[2])
        for y in range(20, 26):
            for x in range(dx0, dx1 + 1):
                if y == 20:
                    c = wd[4]  # top bevel
                elif y == 25 or x == dx1:
                    c = dw[1]  # bottom/right recessed groove
                elif x == dx0:
                    c = wd[3]
                else:
                    c = dw[4] if y < 23 else dw[3]
                cv.set(x, y, c)
        # Gleaming 2px brass pull handle + shadow
        mx = (dx0 + dx1) // 2
        cv.set(mx, 22, yl[5])
        cv.set(mx + 1, 22, yl[4])
        cv.set(mx, 23, dw[0])
        cv.set(mx + 1, 23, dw[0])

    # Sturdy Front Timber Legs (x=3..6 and x=41..44, y=27..31) + Rear glimpsed legs + Bracket corners
    for lx0, lx1, is_left in ((3, 6, True), (41, 44, False)):
        for y in range(27, 32):
            for x in range(lx0, lx1 + 1):
                if x in (lx0, lx1) or y == 31:
                    c = dw[0]
                elif x == lx0 + 1:
                    c = wd[5] if is_left else wd[4]
                else:
                    c = wd[3] if is_left else dw[2]
                cv.set(x, y, c)

    # Carved corner brackets & recessed rear legs (leaves clean arched floor cutout!)
    for x, y, c in (
        (7, 28, dw[2]), (8, 28, dw[0]), (7, 29, dw[0]),
        (39, 28, dw[0]), (40, 28, dw[2]), (40, 29, dw[0]),
        (8, 29, dw[1]), (8, 30, dw[0]),
        (39, 29, dw[1]), (39, 30, dw[0]),
    ):
        cv.set(x, y, c)

    # --- B. Optician Workshop Props on Tabletop ---
    # 1) Crimson Velvet Cloth (x = 5..17, y = 9..15) + Two Polished Crystal Lenses
    for y in range(9, 16):
        for x in range(5, 18):
            if x == 17 or y == 15:
                c = mp[0]  # dark edge shadow on oak
            elif x == 5 or y == 9:
                c = mp[3]
            else:
                c = mp[2] if ((x + y) % 3 != 0) else mp[1]
            cv.set(x, y, c)
    # Tiny gold corner stitches on velvet cloth
    for vx, vy in ((5, 9), (16, 9), (5, 14), (16, 14)):
        cv.set(vx, vy, yl[3])

    # Larger convex sapphire-crystal lens at (8..12, 10..13)
    for ox, oy, col in (
        (1, 0, bl[2]), (2, 0, gl[5]), (3, 0, bl[3]),
        (0, 1, bl[2]), (1, 1, wh[6]), (2, 1, gl[6]), (3, 1, bl[4]), (4, 1, bl[1]),
        (0, 2, bl[1]), (1, 2, gl[5]), (2, 2, bl[4]), (3, 2, bl[3]), (4, 2, mp[0]),
        (1, 3, mp[0]), (2, 3, bl[2]), (3, 3, mp[0]),
    ):
        cv.set(7 + ox, 10 + oy, col)

    # Smaller polished crystal lens at (13..16, 11..14)
    for ox, oy, col in (
        (1, 0, gl[5]), (2, 0, bl[3]),
        (0, 1, bl[2]), (1, 1, wh[6]), (2, 1, gl[5]), (3, 1, bl[2]),
        (1, 2, bl[3]), (2, 2, mp[0]),
    ):
        cv.set(13 + ox, 11 + oy, col)

    # 2) Brass Lens-Caliper (x = 19..24, y = 9..15)
    caliper_pts = [
        (21, 9, yl[5]), (22, 9, yl[3]),
        (20, 10, yl[5]), (22, 10, yl[4]),
        (19, 11, yl[4]), (23, 11, yl[3]),
        (19, 12, yl[4]), (23, 12, yl[3]),
        (20, 13, yl[3]), (22, 13, yl[2]),
        (20, 14, yl[4]), (22, 14, yl[3]),
        (21, 10, wd[3]), (20, 15, wd[3]), (23, 13, wd[3]),
    ]
    for px_i, py_i, col in caliper_pts:
        cv.set(px_i, py_i, col)

    # 3) Parchment Optical Ray Diagram (x = 26..35, y = 9..15)
    for y in range(9, 16):
        for x in range(26, 36):
            if x == 35 or y == 15:
                c = wd[3]  # 1px paper shadow on bench
            elif x == 26 or y == 9:
                c = cr[6]
            elif x == 34 or y == 14:
                c = cr[3]
            else:
                c = cr[5] if ((x + y) % 4 != 0) else cr[6]
            cv.set(x, y, c)
    # Drawn blue lens & converging crimson/ink focal rays on parchment
    for y in range(10, 14):
        cv.set(30, y, bl[3] if y in (11, 12) else bl[4])
    for px_i, py_i, col in (
        (27, 10, ik[1]), (28, 10, ik[1]), (29, 11, ik[1]),
        (27, 13, ik[1]), (28, 13, ik[1]), (29, 12, ik[1]),
        (31, 11, mp[3]), (32, 12, mp[4]), (33, 12, mp[3]),
        (31, 12, mp[3]),
        (33, 10, yl[4]),  # tiny brass paperweight dot
    ):
        cv.set(px_i, py_i, col)

    # 4) Miniature Benchtop Grinding Wheel (x = 37..44, y = 2..15)
    # Cast-iron water trough base (x = 37..42, y = 12..15)
    cv.rect(37, 12, 42, 15, sl[1])
    cv.hline(37, 42, 12, sl[3])
    cv.set(37, 15, sl[0])
    cv.set(42, 15, sl[0])
    cv.set(38, 14, yl[4])  # brass bolt
    cv.set(41, 14, yl[3])

    # Vertical pale-stone grinding wheel disc (x = 38..41, y = 2..12)
    wheel_pixels = [
        (39, 2, ik[0]), (40, 2, ik[0]),
        (38, 3, ik[0]), (39, 3, cn[6]), (40, 3, cn[5]), (41, 3, ik[0]),
        (38, 4, ik[0]), (39, 4, cn[6]), (40, 4, st[5]), (41, 4, pv[1]),
        (38, 5, ik[0]), (39, 5, cn[5]), (40, 5, st[4]), (41, 5, pv[1]),
        (38, 6, ik[0]), (39, 6, st[5]), (40, 6, st[4]), (41, 6, pv[1]),
        (38, 7, ik[0]), (39, 7, sl[5]), (40, 7, sl[3]), (41, 7, sl[1]),  # iron axle hub
        (38, 8, ik[0]), (39, 8, st[5]), (40, 8, st[3]), (41, 8, pv[1]),
        (38, 9, ik[0]), (39, 9, st[4]), (40, 9, st[3]), (41, 9, pv[1]),
        (38, 10, ik[0]), (39, 10, st[4]), (40, 10, pv[2]), (41, 10, pv[1]),
        (38, 11, sl[2]), (39, 11, st[3]), (40, 11, pv[2]), (41, 11, sl[1]),
    ]
    for px_i, py_i, col in wheel_pixels:
        cv.set(px_i, py_i, col)

    # Left iron stanchion & right brass hand-crank (x = 37 & 42..44)
    for y in range(7, 13):
        cv.set(37, y, sl[3] if y < 10 else sl[2])
    cv.set(42, 7, sl[4])
    cv.set(43, 7, yl[4])
    cv.set(43, 8, yl[4])
    cv.set(43, 9, yl[3])
    cv.set(44, 9, yl[5])  # brass crank handle knob
    cv.set(44, 10, yl[2])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 4. fs-p1-map-case.png (32x16 = 2x1 tiles)
# ---------------------------------------------------------------------------
def make_map_case() -> Image.Image:
    cv = Canvas(32, 16)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    cr = R["cream"]
    tl = R["teal"]
    fl = R["foliage"]
    md = R["midori"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    rd = R["red"]

    # --- A. 3/4 Walnut Frame & Recessed Vitrine Top (y = 0..10) ---
    # Top contour (y = 0)
    cv.hline(2, 29, 0, dw[0])

    # Upper walnut frame rail (y = 1)
    cv.set(1, 1, dw[0])
    cv.set(30, 1, dw[0])
    cv.set(2, 1, wd[3])
    cv.set(29, 1, wd[3])
    for x in range(3, 29):
        cv.set(x, 1, cd[5] if x < 17 else wd[5])

    # Left & Right walnut stiles + inner brass bezel (y = 2..8)
    for y in range(2, 9):
        cv.set(1, y, dw[0])
        cv.set(2, y, cd[4] if y < 6 else wd[5])
        cv.set(3, y, yl[4] if y < 6 else yl[3])  # left inner brass bezel
        cv.set(28, y, yl[3] if y < 6 else yl[2])  # right inner brass bezel
        cv.set(29, y, wd[4])
        cv.set(30, y, dw[0])

    # Recessed Vitrine Bed & Unfurled Cream Parchment World/Star Map (x = 4..27, y = 2..8)
    for y in range(2, 9):
        cv.set(4, y, dw[1])   # inner left recess shadow
        cv.set(27, y, dw[1])  # inner right recess shadow
        for x in range(5, 27):
            # Parchment scroll margin vs inner teal sea
            if x in (5, 26) or y in (2, 8):
                c = cr[4] if (y == 2 or x == 26) else cr[5]
            else:
                # Teal sea base
                c = tl[3] if ((x + y) % 3 != 0) else tl[4]
                if y == 3:
                    c = tl[2]
            cv.set(x, y, c)

    # Charted Green Continents, Sandy Coastlines & Crimson Landmark on Map (x = 6..25, y = 3..7)
    # Western continent (x = 8..13, y = 3..6)
    west_land = [
        (9, 3, cr[5]), (10, 3, fl[3]), (11, 3, fl[4]), (12, 3, cr[5]),
        (8, 4, cr[5]), (9, 4, fl[4]), (10, 4, fl[5]), (11, 4, wd[4]), (12, 4, fl[3]), (13, 4, cr[5]),
        (8, 5, cr[4]), (9, 5, md[4]), (10, 5, fl[4]), (11, 5, fl[3]), (12, 5, cr[5]),
        (10, 6, cr[5]), (11, 6, fl[4]),
    ]
    # Eastern continent & island (x = 17..24, y = 3..7)
    east_land = [
        (19, 3, cr[5]), (20, 3, fl[3]), (21, 3, cr[4]),
        (18, 4, cr[5]), (19, 4, fl[4]), (20, 4, fl[4]), (21, 4, md[4]), (22, 4, fl[3]), (23, 4, cr[5]),
        (17, 5, cr[5]), (18, 5, fl[3]), (19, 5, cr[6]), (20, 5, rd[3]), (21, 5, fl[4]), (22, 5, fl[3]), (23, 5, cr[4]),
        (18, 6, cr[4]), (19, 6, md[4]), (20, 6, fl[3]), (21, 6, cr[5]),
        (23, 6, fl[4]), (24, 6, cr[5]),
    ]
    for px_i, py_i, col in west_land + east_land:
        cv.set(px_i, py_i, col)

    # Golden compass rose / rhumb cross in central sea (x = 15..16, y = 5..6)
    cv.set(15, 5, yl[4])
    cv.set(15, 4, cr[5])
    cv.set(15, 6, cr[4])
    cv.set(14, 5, cr[5])
    cv.set(16, 5, cr[5])

    # Four Gleaming Brass Corner Tacks at (5,2), (26,2), (5,8), (26,8)
    cv.set(5, 2, yl[5])
    cv.set(26, 2, yl[4])
    cv.set(5, 8, yl[5])
    cv.set(26, 8, yl[4])

    # Crisp Opaque Diagonal Glass Reflection Streaks across Vitrine (y = 2..8, x = 5..26)
    for y in range(2, 9):
        for x in range(5, 27):
            s = x + y
            if s == 16:
                cv.set(x, y, wh[6])  # bright primary glass streak
            elif s == 17 and 2 <= y <= 7:
                cv.set(x, y, gl[6])  # crisp cyan-glass edge of streak
            elif s == 21 and 3 <= y <= 7:
                cv.set(x, y, cw[5])  # thinner secondary parallel glass glint
    # Subtle top-left inner glass rim highlight
    cv.hline(6, 11, 2, gl[6])

    # --- B. Bevelled Front Wood Lip, Apron & Short Sturdy Legs (y = 9..15) ---
    # Bevelled front walnut/oak bullnose top edge (y = 9)
    cv.set(1, 9, dw[0])
    cv.set(30, 9, dw[0])
    for x in range(2, 30):
        cv.set(x, 9, cd[5] if x < 18 else wd[5])

    # Front bevelled wood lip face (y = 10)
    cv.set(1, 10, dw[0])
    cv.set(30, 10, dw[0])
    for x in range(2, 30):
        cv.set(x, 10, wd[4] if x < 20 else wd[3])

    # Molded darkwood apron + central brass plaque (y = 11..12)
    cv.set(2, 11, dw[0])
    cv.set(29, 11, dw[0])
    for x in range(3, 29):
        cv.set(x, 11, dw[2])
    cv.set(15, 11, yl[5])
    cv.set(16, 11, yl[3])
    cv.hline(2, 29, 12, dw[0])

    # Short sturdy legs at left (x = 2..5) & right (x = 26..29), y = 12..15
    for lx0, is_left in ((2, True), (26, False)):
        for y in range(12, 16):
            cv.set(lx0, y, dw[0])
            cv.set(lx0 + 3, y, dw[0])
            if y == 15:
                cv.set(lx0 + 1, y, dw[0])
                cv.set(lx0 + 2, y, dw[0])
            elif y == 14:
                # Brass foot ferrule
                cv.set(lx0 + 1, y, yl[4] if is_left else yl[3])
                cv.set(lx0 + 2, y, yl[2])
            else:
                cv.set(lx0 + 1, y, wd[5] if is_left else wd[4])
                cv.set(lx0 + 2, y, dw[3] if is_left else dw[2])

    # Glimpsed recessed rear legs for 3/4 depth
    cv.set(6, 13, dw[1])
    cv.set(6, 14, dw[0])
    cv.set(7, 13, dw[0])
    cv.set(24, 13, dw[0])
    cv.set(25, 13, dw[1])
    cv.set(25, 14, dw[0])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 5. fs-p1-case-scroll.png (32x32 = 2x2 tiles)
# ---------------------------------------------------------------------------
def make_case_scroll() -> Image.Image:
    cv = Canvas(32, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    cr = R["cream"]
    nv = R["navy"]
    bl = R["blue"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    rd = R["red"]
    mp = R["maple"]
    sl = R["steel"]
    ik = R["ink"]

    # --- A. Upper 3/4 Slanted Glass Vitrine Display Case (y = 2..16) ---
    # Top mahogany crest rail (y = 2..4, x = 4..27)
    cv.hline(5, 26, 2, dw[0])
    cv.set(4, 3, dw[0])
    cv.set(27, 3, dw[0])
    for x in range(5, 27):
        cv.set(x, 3, cd[5] if x < 16 else ch[5])
    cv.set(4, 4, dw[0])
    cv.set(27, 4, dw[0])
    for x in range(5, 27):
        cv.set(x, 4, yl[5] if x < 14 else (yl[4] if x < 22 else yl[3]))

    # Slanted vitrine walls & royal dark-indigo velvet bed (y = 5..14)
    for y in range(5, 15):
        flare = (y - 5) // 4  # 0 at y=5..8, 1 at y=9..12, 2 at y=13..14 -> clear slanted trapezoid!
        xl = 4 - flare
        xr = 27 + flare
        cv.set(xl, y, dw[0])
        cv.set(xr, y, dw[0])
        # Mahogany cheek & slanted brass mullions
        cv.set(xl + 1, y, yl[5] if y < 11 else yl[4])
        cv.set(xr - 1, y, yl[3] if y < 11 else yl[2])
        for x in range(xl + 2, xr - 1):
            if y == 5:
                c = ik[0]  # recessed shadow under top brass rail
            else:
                c = nv[0] if ((x + y) % 3 == 0) else nv[1]
            cv.set(x, y, c)

    # Sacred Unrolled Cream Astronomical Scroll inside Vitrine (x = 6..19, y = 6..13)
    # Top & bottom wooden scroll rollers + golden end finials
    for ry_bar in (6, 13):
        cv.set(5, ry_bar, yl[5])   # left gold finial
        cv.set(20, ry_bar, yl[4])  # right gold finial
        for x in range(6, 20):
            cv.set(x, ry_bar, cd[4] if x < 14 else wd[4])

    # Unrolled cream parchment body (x = 7..18, y = 7..12)
    for y in range(7, 13):
        for x in range(7, 19):
            if y in (7, 12):
                c = cr[4]
            elif x == 18:
                c = cr[4]
            else:
                c = cr[6] if (x + y < 24) else cr[5]
            cv.set(x, y, c)

    # Astronomical star chart diagram & runes on scroll
    scroll_marks = [
        (9, 8, bl[3]), (10, 9, bl[2]), (11, 8, bl[3]), (12, 9, yl[4]), (13, 8, bl[3]),
        (8, 10, cr[2]), (9, 10, cr[2]), (11, 10, bl[3]), (12, 10, bl[2]),
        (8, 11, cr[2]), (9, 11, cr[2]), (10, 11, cr[2]), (12, 11, cr[2]),
    ]
    for px_i, py_i, col in scroll_marks:
        cv.set(px_i, py_i, col)

    # Crimson Wax Seal + Ribbon Tail at (15..17, 10..13)
    wax_pts = [
        (16, 10, rd[4]),
        (15, 11, rd[3]), (16, 11, rd[5]), (17, 11, mp[3]),
        (15, 12, mp[3]), (16, 12, rd[3]), (17, 12, mp[2]),
        (15, 13, rd[2]), (17, 13, mp[2]),  # twin crimson ribbon tails over lower roller
    ]
    for px_i, py_i, col in wax_pts:
        cv.set(px_i, py_i, col)

    # Golden Astronomical Compass Divider beside Scroll (x = 21..26, y = 7..13)
    divider_pts = [
        (23, 7, yl[5]), (24, 7, yl[4]),          # top circular brass hinge
        (23, 8, yl[5]), (24, 8, yl[3]),
        (22, 9, yl[5]), (25, 9, yl[4]),
        (22, 10, yl[4]), (23, 10, yl[2]), (24, 10, yl[2]), (25, 10, yl[3]),  # brass arc bar
        (21, 11, yl[4]), (25, 11, yl[3]),
        (21, 12, sl[5]), (26, 12, sl[4]),        # steel needle tips
    ]
    for px_i, py_i, col in divider_pts:
        cv.set(px_i, py_i, col)

    # Crisp Opaque Glass Sheen Lines across Slanted Vitrine (y = 5..13)
    for y in range(5, 14):
        for x in range(4, 28):
            s = x + y
            if s == 15 and 5 <= y <= 11:
                cv.set(x, y, wh[6])
            elif s == 16 and 5 <= y <= 9:
                cv.set(x, y, gl[6])
            elif s == 25 and 5 <= y <= 9:
                cv.set(x, y, gl[6] if y < 7 else cw[5])

    # Front Brass Vitrine Sill (y = 15) & Mahogany Ledge Overhang (y = 16)
    cv.set(2, 15, dw[0])
    cv.set(29, 15, dw[0])
    for x in range(3, 29):
        cv.set(x, 15, yl[5] if x < 15 else (yl[4] if x < 23 else yl[3]))

    cv.set(1, 16, dw[0])
    cv.set(30, 16, dw[0])
    for x in range(2, 30):
        cv.set(x, 16, cd[5] if x < 16 else ch[5])

    # --- B. Lower Carved Darkwood 2-Door Storage Cabinet (y = 17..31) ---
    # Ledge overhang shadow (y = 17)
    cv.set(2, 17, dw[0])
    cv.set(29, 17, dw[0])
    cv.hline(3, 28, 17, dw[0])

    # Cabinet pilasters & 2 carved panelled doors (y = 18..27, x = 2..29)
    for y in range(18, 28):
        cv.set(2, y, dw[0])
        cv.set(29, y, dw[0])
        # Left & right fluted corner pilasters
        cv.set(3, y, wd[5] if y < 25 else wd[4])
        cv.set(4, y, wd[3])
        cv.set(27, y, wd[4] if y < 24 else wd[3])
        cv.set(28, y, dw[2])
        # Center door meeting seam
        cv.set(15, y, dw[1])
        cv.set(16, y, dw[0])

    # Left Door (x = 5..14) & Right Door (x = 17..26), y = 18..27
    for dx0, dx1 in ((5, 14), (17, 26)):
        for y in range(18, 28):
            for x in range(dx0, dx1 + 1):
                if y == 18 or x == dx0:
                    c = wd[4]  # sunlit door stile/rail bevel
                elif y == 27 or x == dx1:
                    c = dw[1]  # shadow edge
                elif y == 19 or x == dx0 + 1 or y == 26 or x == dx1 - 1:
                    c = wd[3] if (y == 19 or x == dx0 + 1) else dw[2]
                elif y == 20 or x == dx0 + 2:
                    c = dw[1]  # inner panel recessed shadow groove
                elif y == 25 or x == dx1 - 2:
                    c = ch[3]  # inner panel lower/right warm bevel
                else:
                    c = dw[3] if ((x + y) % 3 != 0) else ch[2]
                cv.set(x, y, c)

    # Twin Gleaming Brass Door Knobs + Drop Shadows
    cv.set(13, 22, yl[5])
    cv.set(13, 23, dw[0])
    cv.set(18, 22, yl[4])
    cv.set(18, 23, dw[0])

    # Molded Base Plinth (y = 28..29) & Carved Bracket Feet (y = 30..31)
    cv.set(2, 28, dw[0])
    cv.set(29, 28, dw[0])
    for x in range(3, 29):
        cv.set(x, 28, cd[4] if x < 16 else wd[4])

    cv.set(2, 29, dw[0])
    cv.set(29, 29, dw[0])
    for x in range(3, 29):
        cv.set(x, 29, dw[2])

    # Left & Right Bracket Feet (x = 2..7 and x = 24..29, y = 30..31) with clean arched floor cutout
    for fx0, fx1, is_left in ((2, 7, True), (24, 29, False)):
        for y in range(30, 32):
            for x in range(fx0, fx1 + 1):
                if y == 31 and ((is_left and x >= 6) or (not is_left and x <= 25)):
                    continue  # inner arch step
                if x in (fx0, fx1) or y == 31 or (is_left and x == 5 and y == 31) or (not is_left and x == 26 and y == 31):
                    c = dw[0]
                elif x == fx0 + 1:
                    c = wd[4] if is_left else wd[3]
                else:
                    c = dw[3] if is_left else dw[2]
                cv.set(x, y, c)
    # 1px recessed arch shadow under cabinet center
    cv.set(8, 30, dw[0])
    cv.set(23, 30, dw[0])

    return cv.to_image()


# ---------------------------------------------------------------------------
# Verification & Main
# ---------------------------------------------------------------------------
def verify_image(img: Image.Image, expected_w: int, expected_h: int) -> dict[str, int]:
    assert img.mode == "RGBA", f"Expected RGBA, got {img.mode}"
    w, h = img.size
    assert (w, h) == (expected_w, expected_h), f"Expected {(expected_w, expected_h)}, got {(w, h)}"

    palette_violations = 0
    alpha_violations = 0
    pure_black = 0
    opaque_pixels = 0

    for r, g, b, a in img.getdata():
        if a not in (0, 255):
            alpha_violations += 1
        if a > 0:
            opaque_pixels += 1
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
            if (r, g, b) not in ALLOWED_RGB:
                palette_violations += 1

    assert palette_violations == 0, f"palette_violations={palette_violations}"
    assert alpha_violations == 0, f"alpha_violations={alpha_violations}"
    assert pure_black == 0, f"pure_black={pure_black}"
    return {
        "w": w,
        "h": h,
        "opaque_pixels": opaque_pixels,
        "palette_violations": palette_violations,
        "alpha_violations": alpha_violations,
        "pure_black": pure_black,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("fs-p1-great-telescope.png", 80, 96, make_great_telescope),
        ("fs-p1-star-lens.png", 64, 80, make_star_lens),
        ("fs-p1-lens-bench.png", 48, 32, make_lens_bench),
        ("fs-p1-map-case.png", 32, 16, make_map_case),
        ("fs-p1-case-scroll.png", 32, 32, make_case_scroll),
    ]
    for filename, ew, eh, builder in specs:
        img = builder()
        stats = verify_image(img, ew, eh)
        out_path = OUT_DIR / filename
        img.save(out_path, format="PNG")
        print(
            f"{out_path} | {stats['w']}x{stats['h']} | opaque={stats['opaque_pixels']} "
            f"| pv={stats['palette_violations']} | av={stats['alpha_violations']} | pb={stats['pure_black']}"
        )


if __name__ == "__main__":
    main()
