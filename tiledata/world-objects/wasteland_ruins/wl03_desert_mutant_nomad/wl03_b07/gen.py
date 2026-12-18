#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl03_b07.

World: wasteland_ruins / Wave: wl03_desert_mutant_nomad / Batch: wl03_b07
Title: 인공위성 추락지·우주 잔해 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def polygon(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    xs.append(x1 + (py - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wl-w03-sat-dsh — 64x48px (4x3, Class A)
# 추락한 대형 위성 안테나 — Scorched gold-foil satellite dish embedded at an angle in dirt.
# ---------------------------------------------------------------------------
def make_sat_dsh() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    cha = R["cha"]
    aka = R["aka"]
    kur = R["kuro"]
    soil = R["soil"]
    ert = R["earth"]
    red = R["red"]

    # Scorched impact dirt berm & crater shadow at bottom (x=4..59, y=31..45)
    c.ellipse(32, 39, 27, 6.5, ink[1])
    c.ellipse(31, 38, 25, 5.5, soil[1])

    # Outer crinkled GOLD-FOIL Kapton thermal backing visible under tilted left/bottom rim of dish!
    # Tilted ellipse centered at (30, 24), rotated ~-18 degrees
    ca, sa = math.cos(-0.30), math.sin(-0.30)
    for y in range(5, 42):
        for x in range(6, 57):
            dx = x - 30.0
            dy = y - 24.0
            rx_b = (dx * ca + dy * sa) / 23.5
            ry_b = (-dx * sa + dy * ca) / 14.5
            d_back = rx_b * rx_b + ry_b * ry_b
            if d_back <= 1.0:
                if d_back > 0.88:
                    col = ink[0]
                else:
                    # Crinkled metallic gold Kapton foil facets
                    facet = (x * 3 + y * 5) % 6
                    if rx_b < -0.2:
                        col = aka[7] if facet == 0 else cha[7]
                    elif facet in (0, 1):
                        col = cha[6]
                    elif facet in (2, 3):
                        col = aka[5]
                    else:
                        col = cha[4]
                c.px(x, y, col)

    # Concave inner white-titanium reflector bowl shifted up-right (center 32.5, 21.5)
    for y in range(4, 39):
        for x in range(9, 58):
            # Missing shattered notch on upper-right edge!
            if x > 49 and y < 17 and (x - 49) + (17 - y) > 6:
                continue
            dx = x - 32.5
            dy = y - 21.5
            u = (dx * ca + dy * sa) / 21.5
            v = (-dx * sa + dy * ca) / 12.8
            d = u * u + v * v
            if d <= 1.0:
                if d > 0.89:
                    col = ink[0]
                elif d > 0.79:
                    col = stl[5] if u + v < 0 else stl[3]  # outer aluminum dish rim
                else:
                    # Re-entry char/scorch burn streaming across lower-right quadrant
                    scorch = u * 0.6 + v * 0.8
                    ang = math.atan2(v, u)
                    is_rib = abs((ang * 4.0 / math.pi) - round(ang * 4.0 / math.pi)) < 0.07
                    if scorch > 0.45:
                        col = kur[1] if (x + y) % 2 == 0 else cha[2]
                    elif scorch > 0.22:
                        col = cha[3] if (x * 3 + y) % 3 == 0 else kur[3]
                    elif is_rib:
                        col = stl[3]
                    elif u + v > 0.05:
                        # Concave bowl catches top-left sunlight on its far inner wall!
                        col = wht[5] if d > 0.35 else cwh[4]
                    else:
                        col = cwh[3] if d < 0.45 else cwh[2]
                c.px(x, y, col)

    # Central gold-wrapped hub ring inside dish concavity (32, 22)
    c.ellipse(32, 22, 4.2, 2.8, ink[0])
    c.ellipse(32, 22, 3.2, 1.9, cha[6])
    c.px(31, 21, aka[7])

    # Three carbon-steel tripod feed struts converging up-right to LNB horn at (39, 10)
    c.line(18, 17, 38, 10, ink[0])
    c.line(18, 18, 38, 11, stl[5])
    c.line(31, 31, 39, 11, ink[0])
    c.line(32, 31, 40, 11, stl[4])
    c.line(45, 22, 40, 10, ink[0])
    # LNB feed horn canister at apex (37..42, 8..12) + snapped red wire
    c.rect(37, 8, 42, 12, ink[0])
    c.rect(38, 9, 41, 11, cha[6])
    c.px(38, 9, wht[5])
    c.line(40, 12, 42, 18, red[4])

    # Foreground plowed desert earth mound overlapping the buried lower edge of the dish (y=32..45)!
    for sx, sy, rx_m, ry_m in ((19, 38, 11, 4.2), (31, 40, 13, 4.5), (44, 39, 10, 3.8)):
        c.ellipse(sx, sy, rx_m, ry_m, ink[0])
        for y in range(int(sy - ry_m), int(sy + ry_m) + 1):
            for x in range(int(sx - rx_m), int(sx + rx_m) + 1):
                dx_m = (x - sx) / (rx_m - 0.8)
                dy_m = (y - sy) / (ry_m - 0.8)
                if dx_m * dx_m + dy_m * dy_m <= 1.0:
                    if dy_m < -0.3:
                        col = ert[4] if (x + y) % 3 != 0 else ert[5]
                    elif dy_m < 0.25:
                        col = ert[2] if (x * 3 + y) % 4 != 0 else kur[2]
                    else:
                        col = soil[1]
                    c.px(x, y, col)

    return c


# ---------------------------------------------------------------------------
# 2. wl-w03-sat-cap — 48x48px (3x3, Class A)
# 그을린 귀환 우주 캡슐 — Charred conical re-entry capsule with heat shield and open hatch.
# ---------------------------------------------------------------------------
def make_sat_cap() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    blu = R["blue"]
    tel = R["teal"]
    soil = R["soil"]
    ert = R["earth"]

    # Ground crater berm & shadow beneath crashed capsule (y=32..45)
    c.ellipse(24, 39, 19.5, 5.8, ink[1])
    c.ellipse(22, 38, 17.5, 4.5, soil[1])

    # Blunt conical re-entry capsule tilted up-right:
    # Wide charred ablative heat-shield dome at bottom-left (cx=17, cy=28) -> docking nose at top-right (36, 10)
    # 1) Conical fuselage shell polygon + top-left lit titanium curvature
    c.polygon([(8, 22), (32, 6), (41, 15), (25, 39)], ink[0])
    for y in range(7, 39):
        for x in range(9, 41):
            if c.buf[y, x, 3] == 255:
                # Distance across cone axis (axis goes from (16.5, 30.5) to (36.5, 10.5), normal (-0.707, -0.707))
                along = ((x - 16.5) * 0.707 - (y - 30.5) * 0.707) / 28.0  # 0 at base, 1 at nose
                across = ((x - 16.5) * (-0.707) + (y - 30.5) * (-0.707)) / 12.0  # + is top-left lit, - is bottom-right shaded
                # Keep 1px outline
                if (
                    c.buf[y - 1, x, 3] == 0
                    or c.buf[y + 1, x, 3] == 0
                    or c.buf[y, x - 1, 3] == 0
                    or c.buf[y, x + 1, 3] == 0
                ):
                    c.px(x, y, ink[0])
                else:
                    # Red/blue orbital agency band near nose (0.68 <= along <= 0.78)
                    if 0.68 <= along <= 0.75:
                        col = red[4] if across > 0 else red[2]
                    elif 0.75 < along <= 0.81:
                        col = blu[4] if across > 0 else blu[2]
                    elif along < 0.22 or (along < 0.42 and (x * 5 + y * 3) % 4 == 0):
                        # Heavy atmospheric re-entry soot streaming back from heat shield!
                        col = kur[2] if across > 0.1 else kur[1]
                    elif across > 0.32:
                        col = cwh[5]
                    elif across > -0.10:
                        col = cwh[4] if (x + y) % 6 != 0 else stl[4]
                    elif across > -0.48:
                        col = stl[3]
                    else:
                        col = stl[1]
                    c.px(x, y, col)

    # Cylindrical docking collar nose cap at upper-right (cx=36.5, cy=10.5)
    c.polygon([(32, 6), (36, 4), (43, 11), (41, 15)], ink[0])
    c.polygon([(33, 6), (36, 5), (42, 11), (40, 13)], stl[4])
    c.ellipse(38.5, 8.0, 3.2, 2.0, ink[0])
    c.ellipse(38.5, 8.0, 2.2, 1.2, kur[2])
    c.px(37, 7, cha[6])

    # Blunt rounded charred ablative HEAT SHIELD facing lower-left (cx=16, cy=30, tilted ellipse)
    for y in range(19, 41):
        for x in range(6, 27):
            dx = x - 16.0
            dy = y - 30.5
            u = (dx * 0.707 + dy * 0.707) / 11.8
            v = (-dx * 0.707 + dy * 0.707) / 5.5
            d = u * u + v * v
            if d <= 1.0:
                if d > 0.84:
                    col = ink[0]
                elif (x + y) % 3 == 0:
                    col = cha[2] if u < 0 else cha[1]  # honeycomb ablative char crust
                else:
                    col = kur[2] if u < -0.2 else kur[1]
                c.px(x, y, col)

    # Popped-open side CREW HATCH doorway (x=21..29, y=17..26) + swung-open orange thermal hatch door!
    c.rect(21, 17, 29, 26, ink[0])
    c.rect(22, 18, 28, 25, kur[0])
    # Glowing teal flight-computer console lights deep inside dark cabin!
    c.px(24, 20, tel[4])
    c.px(25, 20, tel[5])
    c.px(24, 22, red[4])
    # Heavy hatch door swung open to lower-right (x=29..36, y=21..30) showing orange thermal inner pad
    c.rect(29, 21, 36, 30, ink[0])
    c.rect(30, 22, 35, 29, aka[5])
    c.hline(30, 35, 22, aka[6])
    c.frame(31, 23, 34, 28, cha[3])

    # Foreground plowed dirt furrow & scorched rocks packed against heat shield base (y=35..44)
    for mx, my, rx_d in ((13, 39, 7.5), (23, 41, 8.5), (33, 39, 6.0)):
        c.ellipse(mx, my, rx_d, 2.8, ink[0])
        c.ellipse(mx, my - 0.3, rx_d - 1.0, 1.9, ert[3])
        c.hline(int(mx - rx_d + 2), int(mx + rx_d - 2), my - 1, ert[4])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w03-sat-wng — 64x32px (4x2, Class B)
# 부러진 태양전지 날개 — Shattered blue-black satellite solar wing panel half-buried.
# ---------------------------------------------------------------------------
def make_sat_wng() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    cha = R["cha"]
    aka = R["aka"]
    ert = R["earth"]
    soil = R["soil"]

    # Ground contact shadow
    c.rect(4, 23, 59, 28, ink[1])

    # Snapped titanium deployment yoke & gold Kapton hinge on left (x=2..12, y=12..23)
    c.line(3, 18, 11, 13, ink[0])
    c.line(3, 19, 11, 14, stl[5])
    c.line(3, 19, 11, 23, ink[0])
    c.line(4, 19, 11, 22, stl[4])
    c.rect(2, 16, 6, 21, ink[0])
    c.rect(3, 17, 5, 20, cha[6])
    c.px(3, 17, aka[7])

    # Angled aerospace solar wing plank tilting into sand on right (x=10..53, y=5..26)
    c.polygon([(13, 5), (52, 8), (49, 25), (10, 22)], ink[0])
    # Distinct 2px front aluminum honeycomb thickness edge along bottom
    c.line(10, 23, 49, 26, ink[0])
    c.line(11, 22, 48, 25, stl[4])

    for y in range(6, 25):
        for x in range(11, 52):
            if c.buf[y, x, 3] == 255 and tuple(c.buf[y, x, :3]) == ink[0][:3]:
                if (
                    c.buf[y - 1, x, 3] == 255
                    and c.buf[y + 1, x, 3] == 255
                    and c.buf[y, x - 1, 3] == 255
                    and c.buf[y, x + 1, 3] == 255
                ):
                    # Jagged shattered hole punched out of top-center of wing (x=27..35, y=6..14)!
                    if 28 <= x <= 35 and y <= 13 - abs(x - 31):
                        c.px(x, y, None)
                        continue
                    if 27 <= x <= 36 and y == 14 - abs(x - 31):
                        c.px(x, y, gls[5])  # bright fractured glass edge
                        continue
                    # Gold foil folding-hinge seams dividing wing into 3 sub-arrays (x=23, x=38)
                    if x in (23, 24, 38, 39):
                        col = cha[6] if x % 2 == 1 else stl[5]
                    elif (x + y * 2) % 9 == 0:
                        col = cha[5]  # fine gold interconnects on orbital solar cells!
                    elif (x - y) in (6, 7, 22, 23):
                        col = blu[4] if y < 14 else blu[3]
                    else:
                        col = nav[2] if (x + y) % 3 == 0 else nav[1]
                    c.px(x, y, col)

    # Restore crisp 1px dark outline around the shattered gap
    for x in range(27, 37):
        yb = 14 - abs(x - 31)
        if 6 <= yb - 1 < 25:
            c.px(x, yb - 1, ink[0])

    # Shattered loose blue solar glass shards lying on ground in front (x=27..35, y=25..29)
    c.polygon([(27, 26), (32, 25), (30, 29)], ink[0])
    c.px(29, 27, blu[4])
    c.px(30, 27, gls[5])

    # Heaped desert sand drift burying the right end of the solar wing (x=42..61, y=11..29)!
    c.polygon([(46, 12), (57, 11), (61, 22), (58, 28), (41, 28), (43, 20)], ink[0])
    for y in range(12, 28):
        for x in range(42, 61):
            if c.buf[y, x, 3] == 255 and tuple(c.buf[y, x, :3]) == ink[0][:3]:
                if (
                    c.buf[y - 1, x, 3] == 255
                    and c.buf[y + 1, x, 3] == 255
                    and c.buf[y, x - 1, 3] == 255
                    and c.buf[y, x + 1, 3] == 255
                ):
                    if y < 17:
                        col = ert[5] if (x + y) % 3 != 0 else ert[4]
                    elif y < 23:
                        col = ert[3] if (x * 3 + y) % 4 != 0 else ert[4]
                    else:
                        col = soil[2] if (x + y) % 2 == 0 else ert[1]
                    c.px(x, y, col)

    return c


# ---------------------------------------------------------------------------
# 4. wl-w03-sat-hul — 48x48px (3x3, Class A)
# 티타늄 선체 파편 벽 — Curved scorched aerospace hull plating with stenciled serial digits.
# ---------------------------------------------------------------------------
def make_sat_hul() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    red = R["red"]
    nav = R["navy"]
    cha = R["cha"]
    kur = R["kuro"]
    ert = R["earth"]
    soil = R["soil"]
    stn = R["stone"]

    # Ground crater dirt & rocks anchoring torn hull fragment (y=36..45)
    c.ellipse(24, 41, 19, 4.5, ink[1])

    # Curved aerospace titanium hull shell jutting upright out of desert dirt (x=6..41, y=5..42)
    # Left edge shows 3/4 inner concave structural ribs + gold foil (x=6..13)
    c.polygon([(11, 7), (16, 5), (15, 39), (7, 37), (6, 18)], ink[0])
    for y in range(7, 38):
        for x in range(7, 15):
            if c.buf[y, x, 3] == 255 and tuple(c.buf[y, x, :3]) == ink[0][:3]:
                if (
                    c.buf[y - 1, x, 3] == 255
                    and c.buf[y + 1, x, 3] == 255
                    and c.buf[y, x - 1, 3] == 255
                ):
                    if y % 6 == 0:
                        col = stl[4]  # horizontal titanium ring frame rib
                    else:
                        col = cha[5] if (x + y) % 3 != 0 else cha[3]  # inner gold thermal blanket
                    c.px(x, y, col)

    # Outer convex titanium hull plate with jagged torn top silhouette (x=13..41, y=5..41)
    hull_pts = [
        (14, 6), (21, 9), (27, 5), (34, 8), (41, 13),
        (40, 39), (13, 40),
    ]
    c.polygon(hull_pts, ink[0])
    for y in range(6, 40):
        for x in range(14, 41):
            if c.buf[y, x, 3] == 255 and tuple(c.buf[y, x, :3]) == ink[0][:3]:
                if (
                    c.buf[y - 1, x, 3] == 255
                    and c.buf[y + 1, x, 3] == 255
                    and c.buf[y, x - 1, 3] == 255
                    and c.buf[y, x + 1, 3] == 255
                ):
                    nx = (x - 14.0) / 26.0  # 0 (left lit curve) -> 1 (right shaded curve)
                    scorch = (x - 24) * 0.6 + (y - 25) * 0.8
                    if scorch > 10.5:
                        col = kur[1] if (x + y) % 2 == 0 else cha[2]
                    elif scorch > 6.5:
                        col = kur[3] if (x * 3 + y) % 3 == 0 else stl[2]
                    elif x == 27 or y == 23:
                        col = stl[3]  # riveted panel seam
                    elif nx < 0.25:
                        col = wht[5]
                    elif nx < 0.58:
                        col = cwh[4]
                    elif nx < 0.82:
                        col = cwh[2]
                    else:
                        col = stl[2]
                    c.px(x, y, col)

    # Bold stenciled aerospace agency navy stripe & red serial digits "07" on convex hull!
    c.rect(17, 13, 25, 15, nav[3])
    c.hline(17, 25, 13, nav[4])
    # Digit '0' (x=18..21, y=17..22)
    c.frame(18, 17, 21, 22, red[3])
    c.hline(18, 20, 17, red[4])
    # Digit '7' (x=23..26, y=17..22)
    c.hline(23, 26, 17, red[4])
    c.line(26, 18, 24, 22, red[3])

    # Rivet dots along vertical panel seam x=28
    for ry in range(11, 35, 4):
        c.px(28, ry, stl[5])

    # Upturned rubble stones & desert earth mound around buried bottom edge (y=36..44)
    for mx, my, rx_r in ((14, 40, 8.0), (26, 41, 9.0), (36, 40, 7.0)):
        c.ellipse(mx, my, rx_r, 2.8, ink[0])
        c.ellipse(mx, my - 0.3, rx_r - 1.0, 1.9, ert[3] if mx != 26 else stn[3])
        c.hline(int(mx - rx_r + 2), int(mx + rx_r - 2), my - 1, ert[4] if mx != 26 else stn[4])
    c.px(20, 42, soil[1])
    c.px(31, 42, soil[1])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w03-sat-bcn — 32x48px (2x3, Class A)
# 점멸 비상 비콘 기둥 — Deployed telemetry beacon mast blinking a bright amber signal.
# ---------------------------------------------------------------------------
def make_sat_bcn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    kur = R["kuro"]
    gls = R["glass"]

    # Ground shadow & 3 deployed aerospace landing pads (left, right, front-center)
    c.ellipse(16, 42, 11.5, 3.2, ink[1])

    # Three splayed gold-foil landing struts from canister bottom (y=34) to footpads
    legs = [
        (12, 34, 5, 42),
        (19, 34, 26, 42),
        (15, 36, 15, 44),
    ]
    for x0, y0, x1, y1 in legs:
        c.line(x0, y0, x1, y1, ink[0])
        c.line(x0 + 1, y0, x1 + 1, y1, cha[6])
        c.ellipse(x1, y1, 2.8, 1.4, ink[0])
        c.ellipse(x1, y1, 1.8, 0.8, stl[4])

    # Cylindrical white & gold-Kapton telemetry canister body (x=10..21, y=21..36)
    c.rect(10, 21, 21, 36, ink[0])
    # Distinct 3/4 elliptical top deck of canister
    c.ellipse(15.5, 21.5, 5.6, 2.2, ink[0])
    c.ellipse(15.5, 21.5, 4.6, 1.4, cwh[5])
    for y in range(23, 36):
        for x in range(11, 21):
            nx = (x - 15.5) / 5.0
            if 27 <= y <= 31:
                # Crinkled gold Kapton thermal belt
                col = aka[7] if nx < -0.2 else (cha[6] if nx < 0.35 else cha[4])
            elif y in (33, 34):
                # Black-and-yellow aerospace caution stripe
                col = yel[4] if (x + y) % 2 == 0 else kur[1]
            else:
                col = cwh[5] if nx < -0.2 else (cwh[4] if nx < 0.35 else stl[3])
            c.px(x, y, col)
    # Small blue telemetry status LED on front of canister + side whip dipole rods
    c.px(15, 25, gls[5])
    c.line(10, 25, 4, 21, stl[4])
    c.line(21, 25, 27, 21, stl[3])

    # Telescoping chrome mast rising from canister center (x=14..17, y=11..21)
    c.rect(14, 11, 17, 21, ink[0])
    c.vline(15, 12, 20, cwh[5])
    c.vline(16, 12, 20, stl[3])
    c.hline(13, 18, 16, stl[4])

    # Caged blinking AMBER emergency strobe beacon head at top (cx=15.5, cy=8)
    c.rect(12, 5, 19, 12, ink[0])
    c.rect(13, 6, 18, 11, aka[5])
    c.rect(14, 7, 17, 10, aka[7])
    c.rect(15, 7, 16, 9, yel[5])  # hot bright blinking core!
    # Protective wire cage bars over dome
    c.hline(12, 19, 5, stl[5])
    c.hline(12, 19, 11, stl[4])

    # Crisp 1-pass pixel-art strobe signal rays (100% binary alpha 255!)
    for rx0, ry0, rx1, ry1 in (
        (9, 8, 6, 8),
        (22, 8, 25, 8),
        (10, 4, 8, 2),
        (21, 4, 23, 2),
        (15, 3, 15, 1),
    ):
        c.line(rx0, ry0, rx1, ry1, aka[6])
    c.px(7, 8, yel[5])
    c.px(24, 8, yel[5])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w03-sat-rck — 48x32px (3x2, Class C)
# 운석 충돌구 바위 턱 — Scorched upturned crater-rim boulders and melted glass slag.
# ---------------------------------------------------------------------------
def make_sat_rck() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    stn = R["stone"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    gls = R["glass"]
    tel = R["teal"]
    ert = R["earth"]

    # Ground shadow
    c.ellipse(24, 25, 20, 4.5, ink[1])

    # Three jagged upturned impact-crater rim boulders (left, tall center-left, right)
    boulders = [
        # (outer polygon, lit top-left facet polygon, scorched inner cliff polygon)
        (
            [(3, 23), (6, 12), (14, 9), (19, 16), (17, 26), (5, 26)],
            [(6, 13), (13, 10), (15, 15), (7, 19)],
            [(14, 11), (18, 16), (16, 25), (8, 25), (8, 19)],
        ),
        (
            [(14, 25), (18, 7), (26, 4), (32, 13), (30, 27), (16, 28)],
            [(19, 7), (25, 5), (27, 12), (18, 17)],
            [(26, 6), (31, 13), (29, 26), (18, 27), (19, 17)],
        ),
        (
            [(28, 26), (33, 11), (41, 9), (45, 18), (43, 27), (30, 28)],
            [(33, 12), (40, 10), (40, 16), (32, 19)],
            [(40, 11), (44, 18), (42, 26), (31, 27), (32, 19)],
        ),
    ]
    for poly_all, poly_lit, poly_scorch in boulders:
        c.polygon(poly_all, ink[0])
        c.polygon(poly_lit, stn[4])
        c.polygon(poly_scorch, kur[2])

    # Crisp rock strata highlights, desert dust, and charred blast soot
    c.line(19, 7, 25, 5, stn[5])
    c.line(7, 13, 13, 10, stn[5])
    c.line(34, 12, 40, 10, stn[5])
    for rx, ry in ((22, 18), (24, 21), (26, 16), (12, 21), (37, 20)):
        c.px(rx, ry, kur[1])
        c.px(rx + 1, ry + 1, cha[2])

    # Fused pools & glowing veins of translucent teal-green melted desert GLASS SLAG (trinitite)!
    slag_pools = [
        (22, 24, 5.5, 2.2),
        (33, 25, 4.5, 1.8),
        (13, 24, 3.5, 1.5),
    ]
    for sx, sy, rx_s, ry_s in slag_pools:
        c.ellipse(sx, sy, rx_s, ry_s, ink[0])
        c.ellipse(sx, sy, rx_s - 0.8, ry_s - 0.6, tel[3])
        c.ellipse(sx - 0.6, sy - 0.3, rx_s - 2.0, ry_s - 1.0, gls[5])
        c.px(int(sx - 1), int(sy - 1), gls[6])

    # Dripping glassy slag veins & residual smoldering ember fissure in central rock
    c.line(25, 13, 23, 22, tel[4])
    c.px(24, 16, gls[5])
    c.line(20, 19, 21, 22, red[4])
    c.px(20, 20, aka[6])

    # Sandy dust apron at base
    for ex in range(6, 42, 5):
        c.px(ex, 27, ert[3])
        c.px(ex + 1, 27, ert[2])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w03-sat-thr — 48x32px (3x2, Class B)
# 녹아내린 로켓 노즐 벨 — Large blackened aerospace thruster bell lying on its side.
# ---------------------------------------------------------------------------
def make_sat_thr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    ert = R["earth"]
    soil = R["soil"]

    # Ground crater dirt bed & contact shadow (y=22..29)
    c.ellipse(25, 26, 20, 3.8, ink[1])

    # Left end: Complex turbopump combustion chamber & copper/steel propellant plumbing (x=4..16, y=11..24)
    c.rect(4, 13, 15, 23, ink[0])
    c.rect(5, 14, 14, 17, stl[4])
    c.hline(5, 14, 14, stl[5])
    c.rect(5, 18, 14, 22, ibu[2])
    # Curved copper regenerative-cooling manifold pipes wrapping throat
    c.line(6, 12, 16, 12, ink[0])
    c.line(6, 13, 16, 13, cha[6])
    c.line(7, 21, 16, 19, cha[5])
    c.ellipse(5, 18, 2.0, 4.2, ink[0])
    c.ellipse(5, 18, 1.2, 3.2, cha[4])

    # Massive flaring parabolic rocket nozzle bell expanding from throat (x=15) to mouth (x=41)
    for x in range(15, 41):
        t = (x - 15) / 25.0
        half_h = 4.5 + 6.8 * (t ** 0.78)
        cy = 16.5
        # Slight melted sag/warp at top lip near mouth (x >= 34)
        warp = 1.3 * math.sin((x - 33) * 0.6) if x >= 34 else 0.0
        yt = int(round(cy - half_h + warp))
        yb = int(round(cy + half_h))
        is_hoop = (x - 15) % 4 == 0
        c.px(x, yt, ink[0])
        c.px(x, yb, ink[0])
        for y in range(yt + 1, yb):
            ny = (y - cy) / max(half_h, 1.0)
            # Heat-oxidized / melted bronze-orange glow near warped upper-right rim!
            if x >= 33 and ny < -0.25:
                col = aka[5] if ny < -0.6 else cha[4]
            else:
                if ny < -0.55:
                    lvl = 4
                elif ny < -0.15:
                    lvl = 5
                elif ny < 0.30:
                    lvl = 3
                elif ny < 0.68:
                    lvl = 2
                else:
                    lvl = 1
                if is_hoop:
                    lvl = min(6, lvl + 1)
                col = kur[lvl] if x > 24 else ibu[lvl]
            c.px(x, y, col)

    # 3/4 elliptical dark cavernous exhaust mouth on right end (cx=40, cy=16.5, rx=4.2, ry=10.8)
    c.ellipse(40, 16.5, 4.2, 10.8, ink[0])
    c.ellipse(40, 16.5, 3.2, 9.6, kur[3])
    c.ellipse(39.6, 16.5, 2.4, 8.4, kur[1])
    c.ellipse(39.2, 16.5, 1.6, 6.8, ink[0])
    # Melted slag drip hanging from lower nozzle rim
    c.vline(38, 25, 28, cha[3])
    c.px(38, 27, aka[5])

    # Desert sand drift & scorched earth banking over bottom belly of nozzle (y=24..29)
    for mx, my, rx_s in ((15, 26, 7.0), (27, 27, 8.5)):
        c.ellipse(mx, my, rx_s, 2.3, ink[0])
        c.ellipse(mx, my - 0.3, rx_s - 1.0, 1.5, ert[3])
        c.hline(int(mx - rx_s + 2), int(mx + rx_s - 2), my - 1, soil[3])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w03-sat-rig — 48x48px (3x3, Class A)
# 잔해 인양 삼각 크레인 — Salvager tripod hoist rig lifting a metallic satellite core.
# ---------------------------------------------------------------------------
def make_sat_rig() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    gls = R["glass"]
    kur = R["kuro"]

    # Ground shadow directly beneath suspended satellite core + tripod foot pads!
    c.ellipse(23, 42, 8.5, 2.6, ink[1])

    # Rear third tripod pipe leg (drawn behind suspended core for crisp 3D depth: (23, 5) -> (26, 37))
    c.line(23, 5, 26, 37, ink[0])
    c.line(24, 5, 27, 37, stl[2])
    c.rect(24, 36, 29, 38, ink[0])
    c.hline(25, 28, 37, stl[3])

    # Hoist chain descending from apex pulley block (x=23, y=6..19)
    c.rect(21, 5, 25, 9, ink[0])
    c.rect(22, 6, 24, 8, cha[5])
    for cy in range(9, 19):
        c.px(22, cy, ink[0])
        c.px(23, cy, stl[5] if cy % 2 == 0 else stl[3])
        c.px(24, cy, ink[0])

    # Suspended octagonal gold-and-titanium SATELLITE CORE MODULE hovering mid-air (x=15..31, y=18..33)!
    c.polygon([(18, 18), (28, 18), (31, 21), (31, 31), (28, 33), (18, 33), (15, 31), (15, 21)], ink[0])
    # 1) Distinct 3/4 octagonal top plate (y=19..23) with lifting eye ring
    c.polygon([(18, 19), (28, 19), (30, 21), (28, 23), (18, 23), (16, 21)], cwh[4])
    c.hline(18, 28, 19, cwh[5])
    c.rect(21, 18, 25, 21, ink[0])
    c.rect(22, 19, 24, 20, stl[5])

    # 2) Front & side vertical core bays (y=24..32): crinkled gold Kapton panels + glowing cyan-blue optical core!
    c.hline(16, 30, 23, ink[0])
    for y in range(24, 33):
        for x in range(16, 31):
            if c.buf[y, x, 3] == 255 and (x, y) not in ((15, 31), (31, 31)):
                if x in (19, 27):
                    col = stl[4]  # titanium corner mullions
                elif x < 19:
                    col = aka[6] if (x + y) % 2 == 0 else cha[6]
                elif x > 27:
                    col = cha[4] if (x + y) % 2 == 0 else cha[3]
                else:
                    col = kur[2]
                c.px(x, y, col)
    # Glowing blue-teal quantum/telemetry lens in center front bay (cx=23, cy=28)
    c.ellipse(23, 28, 3.0, 3.0, ink[0])
    c.ellipse(23, 28, 2.0, 2.0, gls[4])
    c.px(22, 27, gls[6])
    c.px(23, 28, gls[5])

    # Foreground Left & Right heavy salvaged steel pipe tripod legs ((22, 4) -> (5, 43) and (24, 4) -> (41, 43))
    for x_top, x_bot, is_left in ((22, 5, True), (24, 41, False)):
        c.line(x_top - 1, 4, x_bot - 1, 43, ink[0])
        c.line(x_top + 1, 4, x_bot + 1, 43, ink[0])
        c.line(x_top, 4, x_bot, 43, stl[5] if is_left else stl[3])
        # Rust patch mid-leg
        mx = (x_top + x_bot) // 2
        c.rect(mx - 1, 23, mx + 1, 25, cha[4])
        # Footplate staked on ground
        c.rect(x_bot - 3, 42, x_bot + 3, 45, ink[0])
        c.hline(x_bot - 2, x_bot + 2, 43, stl[4])

    # Apex shackle crown at (21..25, 2..6)
    c.rect(20, 2, 26, 6, ink[0])
    c.rect(21, 3, 25, 5, aka[5])
    c.hline(21, 25, 3, aka[6])

    # Red hand-crank winch drum bolted to left tripod leg (x=8..14, y=27..33) + taut cable up to apex!
    c.line(12, 28, 21, 6, stl[4])
    c.ellipse(11, 30, 3.2, 3.2, ink[0])
    c.ellipse(11, 30, 2.2, 2.2, red[4])
    c.px(10, 29, red[5])
    c.line(11, 30, 7, 32, stl[5])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w03-sat-tap — 48x32px (3x2, Class B)
# 방사선 통제 폴·테이프 — Pair of hazard stakes strung with tattered yellow caution tape.
# ---------------------------------------------------------------------------
def make_sat_tap() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    red = R["red"]
    kur = R["kuro"]
    ert = R["earth"]
    stn = R["stone"]

    # Ground shadows under stakes & tape
    c.ellipse(9, 28, 5.5, 2.0, ink[1])
    c.ellipse(39, 28, 5.5, 2.0, ink[1])
    c.hline(13, 35, 28, ink[1])

    # Stone & dirt anchor mounds at left (x=9) and right (x=39) hazard stakes
    for sx in (9, 39):
        c.ellipse(sx, 27, 4.5, 2.0, ink[0])
        c.ellipse(sx, 26.7, 3.5, 1.3, ert[3])
        c.px(sx - 1, 26, stn[4])

    # Two catenary ribbons of bright yellow-and-black CAUTION TAPE strung between x=9 and x=39!
    for base_y, sag_amp in ((12, 3.2), (19, 2.8)):
        for x in range(10, 39):
            t = (x - 10) / 28.0
            # Lower ribbon is snapped/torn at x=26..29!
            if base_y == 19 and 25 <= x <= 28:
                continue
            cy = int(round(base_y + sag_amp * math.sin(math.pi * t)))
            c.px(x, cy - 1, ink[0])
            c.px(x, cy + 2, ink[0])
            is_blk = ((x + base_y) // 2) % 2 == 0
            c.px(x, cy, kur[1] if is_blk else yel[5])
            c.px(x, cy + 1, kur[1] if ((x + 1 + base_y) // 2) % 2 == 0 else aka[7])

    # Torn fluttering tape tails hanging down from the snapped lower ribbon at x=24 & x=29!
    for tx, ty0, dx_s in ((24, 21, -1), (29, 21, 1)):
        for step in range(5):
            px_t = tx + (step // 2) * dx_s
            py_t = ty0 + step
            c.rect(px_t - 1, py_t, px_t + 1, py_t, ink[0])
            c.px(px_t, py_t, yel[5] if step % 2 == 0 else kur[1])

    # Left & right vertical orange-painted rebar hazard stakes (x=8..10, x=38..40, y=5..27)
    for sx in (8, 38):
        c.rect(sx, 5, sx + 2, 27, ink[0])
        for y in range(6, 27):
            c.px(sx + 1, y, aka[5] if (y // 3) % 2 == 0 else stl[5])

    # Diamond yellow/red radiation hazard placard bolted atop left stake (cx=9, cy=8)
    c.polygon([(9, 2), (15, 8), (9, 14), (3, 8)], ink[0])
    c.polygon([(9, 3), (14, 8), (9, 13), (4, 8)], yel[5])
    # Radiation trefoil pixels inside diamond sign
    c.px(9, 8, kur[1])
    c.px(8, 6, red[4])
    c.px(10, 6, red[4])
    c.px(9, 10, red[4])

    # Small red reflector cap atop right stake
    c.rect(37, 4, 41, 7, ink[0])
    c.rect(38, 5, 40, 6, red[4])
    c.px(38, 5, red[5])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w03-sat-crt — 64x32px (4x2, Class D, decal=True)
# 추락 충격 그을음 흔적 — Flat scorched impact crater gouge decal on wasteland sand.
# ---------------------------------------------------------------------------
def make_sat_crt() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ert = R["earth"]
    soil = R["soil"]
    asp = R["asphalt"]
    kur = R["kuro"]
    cha = R["cha"]
    gls = R["glass"]

    # Elongated directional skid-gouge impact crater (left narrow entry -> right deeper crater bowl, NO box border)
    for y in range(2, 30):
        for x in range(3, 61):
            # Tapered teardrop shape widening toward right impact head (cx=40, cy=16)
            t_x = (x - 6.0) / 52.0
            ry_local = 6.0 + 7.5 * max(0.0, min(1.0, t_x)) ** 0.65
            dx = (x - 33.5) / 27.5
            dy = (y - 15.5) / ry_local
            wob = 0.08 * math.sin(x * 0.6 + y * 0.7) + 0.06 * math.cos(x * 0.35 - y * 0.9)
            dist = dx * dx + dy * dy + wob
            if dist <= 0.98:
                if dist > 0.76:
                    # Raised sandy ejecta berm (top rim sun-lit, bottom rim shaded)
                    if y < 15:
                        col = ert[4] if (x + y) % 2 == 0 else ert[3]
                    else:
                        col = ert[3] if (x + y) % 2 == 0 else ert[1]
                elif dist > 0.48:
                    # Scorched brown-rust blast zone
                    col = soil[2] if (x * 3 + y) % 3 != 0 else cha[2]
                elif dist > 0.22:
                    # Charred asphalt-ash inner trench
                    col = asp[2] if (x + y) % 2 == 0 else asp[1]
                else:
                    # Deep scorched skid core
                    col = kur[1] if (x + y) % 3 != 0 else asp[0]
                c.px(x, y, col)

    # Horizontal skid furrow drag grooves leading into main crater pit on right
    for gy in (13, 16, 19):
        c.hline(12, 44, gy, asp[1])
    c.hline(15, 40, 14, soil[2])

    # Tiny glinting gold-foil & fused glass flecks scattered inside crater trench
    for fx, fy, col_f in (
        (24, 15, cha[6]),
        (35, 13, gls[4]),
        (42, 17, cha[5]),
        (46, 15, gls[5]),
        (31, 18, ert[4]),
    ):
        c.px(fx, fy, col_f)

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w03-sat-dsh", 4, 3, "Class A", make_sat_dsh),
    ("wl-w03-sat-cap", 3, 3, "Class A", make_sat_cap),
    ("wl-w03-sat-wng", 4, 2, "Class B", make_sat_wng),
    ("wl-w03-sat-hul", 3, 3, "Class A", make_sat_hul),
    ("wl-w03-sat-bcn", 2, 3, "Class A", make_sat_bcn),
    ("wl-w03-sat-rck", 3, 2, "Class C", make_sat_rck),
    ("wl-w03-sat-thr", 3, 2, "Class B", make_sat_thr),
    ("wl-w03-sat-rig", 3, 3, "Class A", make_sat_rig),
    ("wl-w03-sat-tap", 3, 2, "Class B", make_sat_tap),
    ("wl-w03-sat-crt", 4, 2, "Class D (decal)", make_sat_crt),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl03_desert_mutant_nomad - Batch wl03_b07 Satellite Crash & Space Wreckage (4x QA + 1x | wasteland-ruins.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(62, 72, 87, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(36, 43, 54, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(161, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id}: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
