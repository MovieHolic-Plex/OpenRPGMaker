#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W04 batch w04_b01.

Slug: w04_arcane_observatory_duel_vault / Batch: w04_b01
Title: 천문탑 대형 황동 천체망원경·성좌구의·별자리 지도 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left lighting)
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

PALETTE_PATH = HARNESS_ROOT / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
            self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w04-ast-tel (3x4 = 48x64, formClass C)
# Ornate brass-and-mahogany wizard observatory refractor telescope mounted on geared iron pier.
# ---------------------------------------------------------------------------
def make_ast_tel() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    wht = R["white"]

    # Stepped 3/4 octagonal dark-iron & slate pedestal base (y=49..60)
    c.ellipse(24, 57, 15, 4.2, kur[1])
    c.ellipse(24, 55.5, 14, 3.6, kur[3])
    c.ellipse(24, 54.5, 12, 3.0, stl[2])
    # Three flared cast-iron claw buttress legs with brass floor bolts
    for lx_off, ly_off in ((-11, 56), (0, 58), (11, 56)):
        bx = 24 + lx_off
        c.rect(bx - 2, ly_off - 2, bx + 2, ly_off + 1, kur[2])
        c.px(bx - 1, ly_off - 2, stl[4])
        c.px(bx, ly_off, yel[4])

    # Heavy fluted cast-iron vertical observatory pier (x=19..28, y=32..54)
    c.poly([(20, 32), (27, 32), (30, 54), (17, 54)], kur[2])
    c.poly([(20, 32), (23, 32), (23, 54), (18, 54)], stl[3])
    c.vline(20, 33, 53, stl[4])
    c.vline(25, 33, 53, kur[1])
    # Brass collar bands & setting dial plate on pier
    for by in (34, 43, 52):
        c.hline(19, 28, by, yel[3])
        c.px(20, by, yel[4])
    # Handwheel crank on pier left side
    c.ellipse_ring(16, 44, 2.5, 3.0, yel[3], 24)
    c.hline(17, 19, 44, stl[3])

    # Equatorial mount yoke & large brass setting gear wheel (cx=24, cy=27)
    c.ellipse(24, 28, 6.5, 5.5, ora[2])
    c.ellipse_ring(24, 28, 6.5, 5.5, yel[4], 32)
    # Gear teeth around brass wheel
    for gi in range(12):
        ang = 2.0 * math.pi * gi / 12.0
        gx = int(round(24 + 7.4 * math.cos(ang)))
        gy = int(round(28 + 6.3 * math.sin(ang)))
        c.px(gx, gy, yel[4] if gx <= 24 else ora[3])
    c.rect(21, 25, 27, 31, kur[2])
    c.rect(22, 26, 25, 30, stl[3])

    # Counterweight shaft & brass balance weights extending down-left (x=10..21, y=29..39)
    c.line(22, 29, 11, 38, stl[3])
    c.line(22, 30, 12, 39, kur[1])
    c.poly([(12, 34), (15, 32), (18, 36), (15, 38)], yel[3])
    c.line(12, 34, 15, 32, yel[4])

    # Main Refracting Telescope Tube angled up-left (from eyepiece (39,34) to objective hood (7,8))
    # Draw cylindrical mahogany & brass optical barrel via perpendicular thickness
    x_obj, y_obj = 9.0, 9.0
    x_eye, y_eye = 38.0, 33.0
    steps = 64
    for i in range(steps + 1):
        t = i / steps
        cx_t = x_obj + (x_eye - x_obj) * t
        cy_t = y_obj + (y_eye - y_obj) * t
        # Taper slightly from wide objective hood (r=4.6) to rear brass focuser (r=2.6)
        if t < 0.16:
            rad = 4.8  # Brass dew shield / objective hood
            is_brass = True
        elif t < 0.22 or (0.46 <= t <= 0.54) or t > 0.80:
            rad = 3.9 if t < 0.6 else 3.0
            is_brass = True
        else:
            rad = 3.8 - 0.8 * t  # Polished mahogany main barrel
            is_brass = False

        # Perpendicular vector (-dy, dx) normalized: tube goes (+29, +24), perp up-right is (+0.63, -0.77)
        nx, ny = 0.64, -0.77
        for s_off in range(-int(rad * 2) - 1, int(rad * 2) + 2):
            d = s_off * 0.5
            if abs(d) <= rad:
                px_i = int(round(cx_t + nx * d))
                py_i = int(round(cy_t + ny * d))
                # Top-left / upper edge sunlit (d > 0 is upper-right edge, d < 0 is lower-left)
                # Wait: nx=+0.64, ny=-0.77 means d>0 has smaller y (upper edge!), d<0 has larger y (bottom shadow!)
                if is_brass:
                    if d > rad * 0.35:
                        col = yel[4]
                    elif d > -rad * 0.25:
                        col = yel[3]
                    else:
                        col = ora[2]
                else:
                    if d > rad * 0.35:
                        col = ced[4]
                    elif d > -rad * 0.25:
                        col = wod[3]
                    else:
                        col = dkw[2]
                c.px(px_i, py_i, col)

    # Objective Glass Lens inside front hood opening at top-left (cx=8.5, cy=9.0)
    c.ellipse(8.0, 9.5, 2.8, 3.6, gls[2])
    c.ellipse(7.8, 9.0, 2.0, 2.6, gls[4])
    c.ellipse(7.5, 8.5, 1.2, 1.5, gls[5])

    # Parallel Brass Finder Scope mounted above main barrel (from (17,9) to (32,21))
    c.line(18, 12, 20, 10, kur[2])
    c.line(29, 21, 31, 19, kur[2])
    for i in range(28):
        t = i / 27.0
        fx = int(round(18 + 14 * t))
        fy = int(round(9 + 11 * t))
        c.px(fx, fy, yel[4])
        c.px(fx, fy + 1, ora[3])

    # Brass star-diagonal & eyepiece at bottom-right (x=37..42, y=31..36)
    c.rect(38, 32, 41, 35, yel[3])
    c.rect(40, 30, 42, 32, yel[4])
    c.px(41, 30, gls[5])

    c.shadow_ellipse(24, 59, 15, 3.2, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline starlight lens specular & polished brass glints
    c.px_if_opaque(7, 8, wht[6])
    c.px_if_opaque(8, 8, gls[6])
    c.px_if_opaque(8, 10, R["teal"][5])
    c.px_if_opaque(11, 7, yel[5])
    c.px_if_opaque(24, 18, yel[5])
    c.px_if_opaque(22, 24, yel[5])
    c.px_if_opaque(41, 30, cwh[5])
    return c


# ---------------------------------------------------------------------------
# 2. wz-w04-ast-orr (3x3 = 48x48, formClass B)
# Enchanted rotating brass planetary orrery on oak pedestal with luminous gold-and-cyan orbs.
# ---------------------------------------------------------------------------
def make_ast_orr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]
    tea = R["teal"]
    red = R["red"]
    nav = R["navy"]
    wht = R["white"]

    # 3/4 Octagonal dark-oak pedestal stand (y=31..44)
    c.ellipse(24, 42, 13, 3.5, dkw[2])
    c.ellipse(24, 41, 12, 3.0, wod[3])
    c.rect(16, 33, 31, 41, wod[2])
    c.rect(17, 33, 23, 41, wod[4])
    c.vline(17, 33, 41, ced[4])
    # Recessed gothic panel with brass gear window on pedestal front
    c.rect(19, 35, 28, 39, dkw[1])
    c.ellipse(23.5, 37, 2.5, 1.8, ora[3])
    c.px(23, 37, yel[4])

    # 3/4 Pedestal tabletop & dark-indigo geared celestial dial plate (cx=24, cy=30)
    c.ellipse(24, 31, 15, 5.5, wod[3])
    c.ellipse(24, 30, 14.5, 5.0, ced[4])
    c.ellipse(24, 30, 12.5, 4.2, nav[1])
    c.ellipse_ring(24, 30, 12.5, 4.2, yel[3], 48)

    # Outer brass meridian cradle & armillary arc framing the orrery (cx=24, cy=19)
    c.ellipse_ring(24, 19, 17, 12, ora[2], 72)
    c.ellipse_ring(24, 19, 16, 11, yel[3], 72)
    # Three Concentric 3/4 Horizontal Brass Orbital Tracks
    c.ellipse_ring(24, 21, 16, 6.2, yel[3], 64)
    c.ellipse_ring(24, 20, 11.5, 4.5, yel[4], 56)
    c.ellipse_ring(24, 19, 7.0, 2.8, ora[3], 40)

    # Central vertical brass spindle & gear train
    c.vline(24, 18, 30, yel[3])
    c.vline(23, 22, 30, yel[4])
    c.ellipse(24, 26, 4.0, 1.5, yel[4])

    # Orbiting Brass Support Arms + Magical Planets
    # 1) Central Blazing Golden Sun Sphere (cx=24, cy=17, r=3.8)
    c.ellipse(24, 17, 4.0, 4.0, ora[3])
    c.ellipse(23.5, 16.5, 3.0, 3.0, yel[4])
    c.ellipse(23.0, 16.0, 1.8, 1.8, yel[5])

    # 2) Outer left-front Cyan Ringed Gas Giant (cx=10, cy=23)
    c.vline(10, 23, 25, yel[3])
    c.ellipse_ring(10, 22, 4.5, 1.6, yel[4], 24)
    c.ellipse(10, 22, 2.6, 2.6, gls[3])
    c.ellipse(9.5, 21.5, 1.8, 1.8, gls[5])

    # 3) Mid right-front Emerald-Teal Terra World + Tiny Silver Moon (cx=35, cy=21)
    c.vline(35, 21, 24, ora[3])
    c.ellipse(35, 20, 2.3, 2.3, tea[3])
    c.ellipse(34.5, 19.5, 1.4, 1.4, tea[5])
    c.px(38, 17, R["coolwhite"][5])

    # 4) Inner upper-left Crimson Mars Orb (cx=17, cy=17)
    c.ellipse(17, 17, 1.7, 1.7, red[3])
    c.px(16, 16, red[5])

    # 5) Outer back-right Sapphire Ice Planet (cx=36, cy=14)
    c.ellipse(36, 14, 2.0, 2.0, R["blue"][3])
    c.px(35, 13, R["blue"][5])

    c.shadow_ellipse(24, 44, 13, 2.5, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline glowing sun core, planet auras, and floating starlight motes
    c.px_if_opaque(23, 16, wht[6])
    c.px_if_opaque(24, 16, yel[5])
    c.px_if_opaque(9, 21, wht[6])
    c.px_if_opaque(10, 21, gls[6])
    c.px_if_opaque(34, 19, tea[5])
    c.px_if_opaque(14, 11, yel[5])
    c.px_if_opaque(31, 10, gls[6])
    c.px_if_opaque(24, 7, yel[5])
    return c


# ---------------------------------------------------------------------------
# 3. wz-w04-ast-glb (2x2 = 32x32, formClass B)
# Midnight-blue celestial star globe etched with glowing golden zodiac constellations in brass cradle.
# ---------------------------------------------------------------------------
def make_ast_glb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    nav = R["navy"]
    blu = R["blue"]
    wht = R["white"]

    # Turned 3/4 mahogany 4-legged cradle stand (y=19..29)
    c.ellipse(16, 27, 7.5, 2.2, wod[2])
    c.ellipse(16, 26.5, 6.0, 1.6, ced[3])
    for lx in (9, 13, 19, 22):
        c.vline(lx, 17, 27, wod[4] if lx < 16 else dkw[2])
    c.rect(15, 21, 17, 27, wod[3])

    # Midnight-blue spherical celestial globe (cx=16, cy=13, r=8.2)
    c.ellipse(16, 13, 8.2, 8.2, nav[0])
    c.ellipse(15.5, 12.5, 7.4, 7.4, nav[1])
    c.ellipse(14.5, 11.5, 5.8, 5.8, nav[2])
    c.ellipse(13.2, 10.2, 3.5, 3.5, blu[2])

    # Diagonal golden ecliptic band across globe
    c.line(9, 16, 22, 10, ora[3])
    c.line(9, 15, 22, 9, yel[3])

    # Horizontal 3/4 brass horizon ring & tilted brass meridian arc
    c.ellipse_ring(16, 15, 10.5, 3.6, ora[3], 48)
    c.ellipse_ring(16, 14.5, 10.5, 3.4, yel[4], 48)
    # Vertical tilted meridian half-ring passing over top-right to bottom-left
    for i in range(36):
        ang = -0.65 * math.pi + 1.3 * math.pi * (i / 35.0)
        mx = int(round(16 + 9.2 * math.cos(ang)))
        my = int(round(13 + 9.2 * math.sin(ang)))
        c.px(mx, my, yel[4] if my < 14 else ora[3])
    # Top brass finial knob
    c.rect(15, 2, 16, 3, yel[4])

    c.shadow_ellipse(16, 29, 8.0, 1.8, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline glowing golden constellations & starlight points on midnight globe
    for sx, sy, scol in (
        (12, 9, wht[6]),
        (14, 8, yel[5]),
        (17, 9, yel[4]),
        (13, 12, yel[5]),
        (16, 13, wht[6]),
        (19, 12, yel[4]),
        (15, 16, R["glass"][6]),
        (18, 16, yel[5]),
        (11, 14, R["glass"][5]),
    ):
        c.px_if_opaque(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 4. wz-w04-ast-dsk (3x2 = 48x32, formClass B)
# Dark-oak astronomer desk covered with rolled star charts, brass dividers, quill, and crystal inkpot.
# ---------------------------------------------------------------------------
def make_ast_dsk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cre = R["cream"]
    nav = R["navy"]
    blu = R["blue"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]
    red = R["red"]
    wht = R["white"]

    # 3/4 Dark-oak astronomer desk: top plane y=5..15, front drawers & kneehole y=16..28
    c.poly([(5, 5), (42, 5), (45, 15), (2, 15)], wod[3])
    c.poly([(6, 6), (41, 6), (44, 14), (3, 14)], wod[4])
    c.hline(5, 42, 5, ced[4])
    c.hline(2, 45, 15, ced[5])
    c.hline(3, 44, 16, dkw[1])
    # Brass corner protectors on tabletop
    for cx_b, cy_b in ((5, 5), (42, 5), (3, 15), (44, 15)):
        c.px(cx_b, cy_b, yel[4])

    # Left & right drawer pedestals + center arched kneehole (y=17..28)
    for px0 in (4, 31):
        c.rect(px0, 17, px0 + 12, 27, dkw[2])
        c.vline(px0, 17, 28, wod[4])
        c.vline(px0 + 12, 17, 28, dkw[1])
        # Two drawers per pedestal with brass drop pulls
        for dy0 in (18, 23):
            c.rect(px0 + 2, dy0, px0 + 10, dy0 + 3, wod[2])
            c.hline(px0 + 2, px0 + 10, dy0, wod[3])
            c.hline(px0 + 5, px0 + 7, dy0 + 1, yel[4])
        # Pedestal feet
        c.rect(px0, 27, px0 + 3, 29, wod[3])
        c.rect(px0 + 9, 27, px0 + 12, 29, wod[2])

    # Center kneehole modesty back panel & upper pencil drawer
    c.rect(17, 17, 30, 20, wod[2])
    c.hline(22, 25, 18, yel[4])
    c.rect(17, 21, 30, 25, dkw[0])

    # Props atop 3/4 desk surface:
    # 1) Unrolled indigo star chart on center tabletop (x=15..32, y=7..14)
    c.poly([(16, 7), (31, 7), (32, 13), (15, 13)], cre[4])
    c.poly([(17, 8), (30, 8), (31, 12), (16, 12)], nav[1])
    c.ellipse_ring(23.5, 10, 4.5, 2.0, blu[3], 24)

    # 2) Rolled parchment scroll tubes tied with crimson ribbon on left (x=6..13, y=7..12)
    c.rect(7, 7, 13, 9, cre[5])
    c.hline(7, 13, 9, cre[3])
    c.vline(10, 7, 9, red[3])
    c.rect(6, 11, 12, 13, cre[4])
    c.vline(9, 11, 13, blu[3])

    # 3) Brass compass dividers resting near bottom-left of chart
    c.line(13, 13, 15, 10, yel[4])
    c.line(16, 13, 15, 10, ora[3])

    # 4) Glowing cyan crystal inkpot + tall white feather quill on right (x=34..41, y=3..12)
    c.rect(35, 10, 38, 13, gls[3])
    c.hline(35, 38, 10, yel[4])
    # Sweeping white goose-feather quill rising above desk top
    c.line(37, 10, 41, 3, wht[5])
    c.line(38, 9, 42, 4, R["coolwhite"][4])
    c.px(40, 4, wht[6])

    # 5) Small brass sand hourglass at back-right (x=33..35, y=5..9)
    c.hline(33, 35, 5, yel[4])
    c.hline(33, 35, 9, yel[3])
    c.px(34, 6, gls[5])
    c.px(34, 7, yel[5])
    c.px(34, 8, ora[4])

    c.shadow_under(4, 17, 29, 30, R["stone"][1])
    c.shadow_under(31, 44, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline glowing star chart constellations & cyan inkpot gleam
    c.px_if_opaque(21, 10, yel[5])
    c.px_if_opaque(24, 9, wht[6])
    c.px_if_opaque(26, 11, gls[6])
    c.px_if_opaque(36, 11, gls[6])
    c.px_if_opaque(36, 12, R["teal"][4])
    return c


# ---------------------------------------------------------------------------
# 5. wz-w04-ast-chr (2x2 = 32x32, formClass B)
# Carved walnut wizard observatory chair upholstered in navy star-patterned velvet.
# ---------------------------------------------------------------------------
def make_ast_chr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    nav = R["navy"]
    blu = R["blue"]
    yel = R["yellow"]
    ora = R["orange"]

    # 4-legged walnut swivel spider base with brass casters (y=22..29)
    c.rect(14, 21, 17, 26, wod[3])
    c.hline(14, 17, 23, yel[3])
    c.line(14, 25, 8, 28, wod[4])
    c.line(17, 25, 23, 28, dkw[2])
    c.line(14, 24, 10, 26, wod[2])
    c.line(17, 24, 21, 26, dkw[1])
    for cx_c, cy_c in ((8, 29), (23, 29), (10, 27), (21, 27)):
        c.px(cx_c, cy_c, yel[4])

    # High arched carved walnut backrest frame (x=8..23, y=3..18)
    c.rect(9, 4, 22, 18, wod[3])
    c.hline(11, 20, 3, ced[4])
    c.vline(9, 5, 18, ced[4])
    c.vline(22, 5, 18, dkw[2])
    # Brass crescent moon finial atop chair crest
    c.px(15, 2, yel[4])
    c.px(16, 2, yel[5])

    # Plush tufted midnight-navy velvet backrest cushion (x=11..20, y=5..16)
    c.rect(11, 5, 20, 16, nav[2])
    c.vline(11, 5, 16, blu[3])
    c.vline(20, 5, 16, nav[0])
    # Diamond button tufting
    for bx, by in ((13, 8), (18, 8), (15, 11), (13, 14), (18, 14)):
        c.px(bx, by, nav[0])

    # 3/4 Padded navy velvet seat cushion & carved walnut seat rail (x=7..24, y=16..22)
    c.poly([(8, 16), (23, 16), (25, 20), (6, 20)], nav[2])
    c.hline(8, 22, 16, blu[3])
    c.rect(7, 20, 24, 22, wod[3])
    c.hline(7, 24, 20, ced[4])
    # Brass upholstery tacks along front rail
    for tx in range(9, 23, 3):
        c.px(tx, 21, yel[4])

    # Curved walnut armrests on left and right (y=12..19)
    c.line(8, 13, 6, 16, ced[4])
    c.vline(7, 16, 19, wod[3])
    c.line(23, 13, 25, 16, wod[3])
    c.vline(24, 16, 19, dkw[2])

    c.shadow_ellipse(16, 29, 8.5, 1.6, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline golden embroidered star motifs on navy velvet
    c.px_if_opaque(15, 7, yel[5])
    c.px_if_opaque(13, 11, yel[4])
    c.px_if_opaque(18, 11, ora[4])
    c.px_if_opaque(15, 18, yel[5])
    c.px_if_opaque(12, 18, yel[4])
    return c


# ---------------------------------------------------------------------------
# 6. wz-w04-ast-map (3x2 = 48x32, formClass B, hang=true)
# Framed deep-indigo celestial wall map glittering with golden constellation lines.
# ---------------------------------------------------------------------------
def make_ast_map() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cre = R["cream"]
    nav = R["navy"]
    blu = R["blue"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]
    wht = R["white"]

    # Wall-mounted ornate gilded mahogany frame (x=3..44, y=3..28) — NO floor shadow (hang=true)
    c.rect(3, 3, 44, 28, wod[3])
    c.hline(3, 44, 3, ced[5])
    c.vline(3, 3, 28, ced[4])
    c.hline(3, 44, 28, dkw[1])
    c.vline(44, 3, 28, dkw[1])
    # Inner gilt brass molding frame
    c.frame(5, 5, 42, 26, yel[3])
    c.hline(5, 42, 5, yel[4])
    # Four ornate embossed brass corner brackets
    for cx0, cy0 in ((3, 3), (42, 3), (3, 26), (42, 26)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 2, yel[4])
        c.px(cx0 + 1, cy0 + 1, ora[3])

    # Antique parchment spandrel background inside frame (x=6..41, y=6..25)
    c.rect(6, 6, 41, 25, cre[4])
    c.hline(6, 41, 6, cre[2])
    # Corner sun & crescent-moon spandrel illustrations
    c.rect(7, 7, 8, 8, ora[4])
    c.rect(39, 7, 40, 8, blu[3])
    c.rect(7, 23, 8, 24, blu[3])
    c.rect(39, 23, 40, 24, ora[4])

    # Twin Northern & Southern Deep-Indigo Planisphere Hemispheres (cx=16.5 and cx=30.5, cy=15.5, r=8.2)
    for hcx in (16.5, 30.5):
        c.ellipse(hcx, 15.5, 8.2, 8.2, nav[0])
        c.ellipse(hcx, 15.5, 7.2, 7.2, nav[1])
        c.ellipse_ring(hcx, 15.5, 8.2, 8.2, ora[3], 48)
        # Celestial equator & meridian grid hairlines
        c.hline(int(hcx - 7), int(hcx + 7), 15, nav[2])
        c.vline(int(hcx), 9, 22, nav[2])
        c.ellipse_ring(hcx, 15.5, 4.8, 4.8, blu[2], 32)

    # Golden ecliptic sine wave bridging both hemispheres
    for x in range(10, 38):
        ey = int(round(15.5 + 3.2 * math.sin((x - 10) * 2.0 * math.pi / 28.0)))
        c.px(x, ey, ora[3])

    c.outline_silhouette(ink)

    # Post-outline glittering golden constellation lines & bright stars
    constellations = [
        ((13, 12), (15, 11), (18, 13), (17, 16)),
        ((13, 18), (16, 19), (19, 18)),
        ((28, 11), (31, 12), (33, 10), (34, 14)),
        ((27, 18), (30, 17), (32, 20), (35, 18)),
    ]
    for pts in constellations:
        for i in range(len(pts) - 1):
            c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], yel[3])
        for idx_p, (sx, sy) in enumerate(pts):
            c.px_if_opaque(sx, sy, wht[6] if idx_p == 0 else yel[5])

    for sx, sy in ((11, 15), (20, 14), (26, 14), (36, 15)):
        c.px_if_opaque(sx, sy, gls[6])
    return c


# ---------------------------------------------------------------------------
# 7. wz-w04-ast-clk (2x3 = 32x48, formClass B)
# Tall dark-wood magical astronomical clock showing glowing silver lunar phases and brass pendulum.
# ---------------------------------------------------------------------------
def make_ast_clk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    wht = R["white"]

    # Molded dark-walnut plinth base & bracket feet (x=6..25, y=38..45)
    c.rect(6, 39, 25, 44, wod[2])
    c.hline(6, 25, 39, ced[4])
    c.vline(6, 39, 44, wod[4])
    c.rect(8, 40, 23, 43, dkw[2])
    c.rect(6, 44, 9, 45, wod[3])
    c.rect(22, 44, 25, 45, dkw[1])

    # Waist trunk cabinet with glazed pendulum window (x=8..23, y=23..38)
    c.rect(8, 23, 23, 38, wod[3])
    c.vline(8, 23, 38, ced[4])
    c.vline(23, 23, 38, dkw[1])
    # Dark interior glass pendulum window (x=11..20, y=25..36)
    c.rect(11, 25, 20, 36, gls[0])
    c.frame(10, 24, 21, 37, dkw[2])
    # Vertical glass reflection streak
    c.vline(12, 26, 34, gls[3])
    # Swinging brass rod & sunburst pendulum bob inside window
    c.vline(16, 25, 32, yel[3])
    c.ellipse(16, 33, 2.5, 2.5, ora[3])
    c.ellipse(15.5, 32.5, 1.6, 1.6, yel[4])

    # Upper clock hood with 3/4 top deck & gothic arched pediment (x=6..25, y=4..22)
    c.poly([(8, 5), (23, 5), (25, 8), (6, 8)], wod[4])
    c.hline(8, 23, 5, ced[5])
    # Three brass spire finials crowning clock hood
    for fx, fy in ((7, 4), (15, 2), (24, 4)):
        c.vline(fx, fy, fy + 2, yel[4])
    c.rect(6, 8, 25, 22, wod[3])
    c.vline(6, 8, 22, ced[4])
    c.vline(25, 8, 22, dkw[1])
    c.hline(6, 25, 22, ced[4])

    # Lunar phase arch at top of dial (x=11..20, y=9..12)
    c.rect(11, 9, 20, 12, nav[0])
    c.hline(12, 19, 8, nav[1])
    # Astrolabe circular brass & cream dial below lunar arch (cx=15.5, cy=16.5, r=5.0)
    c.ellipse(15.5, 16.5, 5.2, 5.0, yel[3])
    c.ellipse(15.5, 16.5, 4.0, 3.8, R["cream"][5])
    c.ellipse_ring(15.5, 16.5, 2.5, 2.5, blu[3], 20)
    # Clock hands
    c.line(15, 16, 15, 13, ink)
    c.line(15, 16, 18, 17, ink)

    c.shadow_under(6, 25, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline glowing silver crescent moon in lunar arch & pendulum glint
    c.px_if_opaque(14, 9, wht[6])
    c.px_if_opaque(13, 10, wht[6])
    c.px_if_opaque(14, 11, cwh[5])
    c.px_if_opaque(17, 10, yel[5])
    c.px_if_opaque(15, 32, yel[5])
    c.px_if_opaque(15, 2, yel[5])
    return c


# ---------------------------------------------------------------------------
# 8. wz-w04-ast-lnt (1x3 = 16x48, formClass A)
# Twisted wrought-iron lamp stand suspending a floating glowing cyan starlight glass orb.
# ---------------------------------------------------------------------------
def make_ast_lnt() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    gls = R["glass"]
    tea = R["teal"]
    wht = R["white"]

    # Wrought-iron scrolled tripod base (x=3..12, y=38..45)
    c.line(7, 38, 3, 44, stl[3])
    c.line(8, 38, 12, 44, kur[2])
    c.vline(7, 38, 45, stl[4])
    c.vline(8, 38, 45, kur[1])
    c.px(3, 44, yel[3])
    c.px(12, 44, yel[3])

    # Twisted helical wrought-iron slender shaft (x=6..8, y=18..38)
    for y in range(18, 39):
        off = (y // 2) % 2
        c.px(6 + off, y, stl[4])
        c.px(7 + off, y, kur[2])
    # Brass collar rings
    for by in (20, 29, 38):
        c.hline(6, 9, by, yel[4])

    # Upper iron crescent cradle / shepherd's hook framing the floating orb (x=3..12, y=4..18)
    for i in range(36):
        ang = 0.25 * math.pi + 1.55 * math.pi * (i / 35.0)
        cx_a = int(round(8.0 + 5.2 * math.cos(ang)))
        cy_a = int(round(11.0 + 6.0 * math.sin(ang)))
        c.px(cx_a, cy_a, stl[4] if cx_a < 8 else kur[2])
    c.px(11, 6, yel[4])  # Upper tip brass finial

    # Floating Glowing Cyan Starlight Glass Orb hovering untethered at (cx=8, cy=11, r=3.4)
    c.ellipse(8.0, 11.0, 3.3, 3.3, gls[3])
    c.ellipse(7.7, 10.7, 2.4, 2.4, tea[4])
    c.ellipse(7.4, 10.4, 1.5, 1.5, gls[6])

    c.shadow_ellipse(8, 45, 5.0, 1.4, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline radiant starlight core & magic motes
    c.px_if_opaque(7, 10, wht[6])
    c.px_if_opaque(8, 10, wht[6])
    c.px_if_opaque(8, 11, gls[6])
    c.px_if_opaque(7, 11, tea[5])
    c.px_if_opaque(11, 6, yel[5])
    return c


# ---------------------------------------------------------------------------
# 9. wz-w04-ast-shf (3x3 = 48x48, formClass B)
# Tall carved astronomy bookshelf packed with scroll tubes, brass spyglasses, and star almanacs.
# ---------------------------------------------------------------------------
def make_ast_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cre = R["cream"]
    yel = R["yellow"]
    ora = R["orange"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    tea = R["teal"]
    gls = R["glass"]

    # 3/4 Top roof plane & carved celestial pediment (x=4..43, y=3..10)
    c.poly([(6, 4), (41, 4), (43, 8), (4, 8)], wod[4])
    c.hline(6, 41, 4, ced[5])
    c.hline(4, 43, 8, ced[4])
    # Pediment brass sun-and-crescent crest at center top (x=20..27, y=2..6)
    c.rect(20, 3, 27, 7, wod[3])
    c.ellipse(23.5, 5, 2.2, 2.0, yel[4])

    # Main bookcase cabinet body (x=5..42, y=9..44)
    c.rect(5, 9, 42, 44, wod[3])
    c.vline(5, 9, 44, ced[4])
    c.vline(6, 9, 44, wod[4])
    c.vline(42, 9, 44, dkw[1])
    # Interior dark-oak recess & shelves (x=8..39, y=10..36)
    c.rect(8, 10, 39, 36, dkw[1])
    c.vline(23, 10, 36, wod[3])  # Center vertical stile divider
    c.vline(24, 10, 36, dkw[2])
    for sy in (18, 27, 36):
        c.hline(7, 40, sy, ced[4])
        c.hline(7, 40, sy + 1, dkw[2])

    # Shelf 1 Left (x=9..22, y=11..17): Pigeonhole scroll grid stuffed with rolled star charts!
    c.vline(13, 10, 17, wod[2])
    c.vline(18, 10, 17, wod[2])
    c.hline(8, 22, 14, wod[2])
    for sx, sy, col_s in (
        (10, 11, cre[5]), (11, 12, cre[4]),
        (15, 11, cre[6]), (16, 12, yel[4]),
        (20, 11, cre[4]),
        (10, 15, cre[6]), (15, 15, blu[4]), (20, 15, cre[5]),
    ):
        c.rect(sx, sy, sx + 1, sy + 1, col_s)

    # Shelf 1 Right (x=25..38, y=11..17): Brass astrolabe disc & miniature spyglass on tripod
    c.ellipse(29, 14, 2.6, 2.6, yel[3])
    c.ellipse(29, 14, 1.5, 1.5, nav[2])
    # Mini brass spyglass angled up-right
    c.line(33, 16, 38, 12, yel[4])
    c.line(35, 15, 34, 17, wod[4])
    c.line(35, 15, 37, 17, wod[3])

    # Shelf 2 Left & Right (y=20..26): Heavy Star Almanacs & Celestial Folios
    books_s2 = [
        (9, 2, nav), (11, 3, red), (14, 2, tea), (16, 3, blu), (19, 3, R["maple"]),
        (25, 3, blu), (28, 2, cre), (30, 3, nav), (33, 2, red), (35, 3, tea),
    ]
    for bx, bw, br in books_s2:
        top_y = 20 + (bx % 2)
        c.rect(bx, top_y, bx + bw - 1, 26, br[2])
        c.vline(bx, top_y, 26, br[3])
        c.hline(bx, bx + bw - 1, top_y + 1, yel[4])

    # Shelf 3 Left (x=9..22, y=29..35): Glass star-jar & stacked oversized folio atlases
    c.rect(9, 33, 16, 35, nav[2])
    c.hline(9, 16, 34, cre[5])
    c.rect(10, 30, 15, 32, red[2])
    c.hline(10, 15, 31, yel[4])
    # Glowing cyan star-mote specimen jar
    c.rect(18, 30, 21, 35, gls[3])
    c.hline(18, 21, 30, yel[4])

    # Shelf 3 Right (x=25..38, y=29..35): Tall almanacs + leaning scroll tube
    for bx, bw, br in ((25, 2, tea), (27, 3, nav), (30, 2, ora), (32, 2, blu)):
        c.rect(bx, 29, bx + bw - 1, 35, br[2])
        c.px(bx, 31, yel[4])
    c.line(35, 35, 38, 30, cre[5])
    c.px(36, 33, red[3])

    # Lower closed drawer base & bracket feet (y=38..45)
    for dx0 in (8, 25):
        c.rect(dx0, 39, dx0 + 14, 42, dkw[2])
        c.hline(dx0, dx0 + 14, 39, wod[4])
        c.hline(dx0 + 6, dx0 + 8, 40, yel[4])
    c.rect(5, 44, 9, 45, wod[3])
    c.rect(38, 44, 42, 45, dkw[1])

    c.shadow_under(5, 42, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline glowing starlight jar & brass astrolabe glints
    c.px_if_opaque(23, 5, R["white"][6])
    c.px_if_opaque(19, 32, gls[6])
    c.px_if_opaque(20, 33, tea[5])
    c.px_if_opaque(29, 13, yel[5])
    c.px_if_opaque(38, 12, gls[6])
    return c


# ---------------------------------------------------------------------------
# 10. wz-w04-ast-flr (4x3 = 64x48, formClass C, decal=true)
# Flat dark-slate observatory floor inlaid with gleaming brass celestial zodiac rings.
# ---------------------------------------------------------------------------
def make_ast_flr() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    asp = R["asphalt"]
    pav = R["pavement"]
    kur = R["kuro"]
    nav = R["navy"]
    yel = R["yellow"]
    ora = R["orange"]
    strw = R["straw"]
    gls = R["glass"]
    tea = R["teal"]

    cx, cy = 31.5, 23.5
    # Flat 3/4 foreshortened elliptical dark-slate observatory floor medallion (rx=29, ry=20)
    c.ellipse(cx, cy, 29.5, 20.5, kur[0])
    c.ellipse(cx, cy, 28.5, 19.5, asp[1])
    c.ellipse(cx, cy, 24.5, 16.8, nav[0])
    c.ellipse(cx, cy, 17.5, 12.0, asp[1])
    c.ellipse(cx, cy, 10.0, 6.8, nav[1])

    # Subtle radial slate tile joints across outer stone ring
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        x_in = int(round(cx + 10.5 * math.cos(ang)))
        y_in = int(round(cy + 7.2 * math.sin(ang)))
        x_out = int(round(cx + 27.5 * math.cos(ang)))
        y_out = int(round(cy + 18.8 * math.sin(ang)))
        c.line(x_in, y_in, x_out, y_out, kur[1])

    # Concentric inlaid polished brass zodiac rings (foreshortened 3/4 ground plane)
    c.ellipse_ring(cx, cy, 28.0, 19.2, ora[2], 120)
    c.ellipse_ring(cx, cy, 24.5, 16.8, yel[3], 108)
    c.ellipse_ring(cx, cy, 17.5, 12.0, yel[4], 96)
    c.ellipse_ring(cx, cy, 10.0, 6.8, strw[4], 64)

    # 12 Brass Zodiac Rune Glyphs & Cyan Starlight Jewels in the zodiac track (r = 21 / 14.4)
    for i in range(12):
        ang = 2.0 * math.pi * (i + 0.5) / 12.0
        zx = int(round(cx + 21.0 * math.cos(ang)))
        zy = int(round(cy + 14.4 * math.sin(ang)))
        col_g = yel[4] if zy <= cy else ora[3]
        c.px(zx, zy, col_g)
        c.px(zx - 1, zy, strw[3])
        c.px(zx + 1, zy, ora[3])
        if i % 3 == 0:
            c.px(zx, zy - 1 if zy > cy else zy + 1, gls[5])
        else:
            c.px(zx, zy - 1 if zy <= cy else zy + 1, yel[3])

    # Inner cardinal & ordinal 8-point brass compass rose star
    c.hline(int(cx - 15), int(cx + 15), int(cy), yel[4])
    c.vline(int(cx), int(cy - 10), int(cy + 10), yel[4])
    c.line(int(cx - 9), int(cy - 6), int(cx + 9), int(cy + 6), ora[3])
    c.line(int(cx - 9), int(cy + 6), int(cx + 9), int(cy - 6), ora[3])

    # Central inlaid golden sun & cyan starlight jewel core (no vertical protrusion)
    c.ellipse(cx, cy, 3.8, 2.6, ora[3])
    c.ellipse(cx, cy, 2.4, 1.6, yel[4])
    c.px(31, 23, yel[5])
    c.px(32, 23, gls[6])
    c.px(31, 24, tea[4])
    c.px(32, 24, yel[4])

    # Soft stone floor bevel highlights on top-left arc
    for i in range(28):
        ang = math.pi + 0.55 * math.pi * (i / 27.0)
        bx = int(round(cx + 28.5 * math.cos(ang)))
        by = int(round(cy + 19.5 * math.sin(ang)))
        c.px(bx, by, pav[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w04-ast-tel", 3, 4, "formClass C", make_ast_tel),
    ("wz-w04-ast-orr", 3, 3, "formClass B", make_ast_orr),
    ("wz-w04-ast-glb", 2, 2, "formClass B", make_ast_glb),
    ("wz-w04-ast-dsk", 3, 2, "formClass B", make_ast_dsk),
    ("wz-w04-ast-chr", 2, 2, "formClass B", make_ast_chr),
    ("wz-w04-ast-map", 3, 2, "formClass B (hang)", make_ast_map),
    ("wz-w04-ast-clk", 2, 3, "formClass B", make_ast_clk),
    ("wz-w04-ast-lnt", 1, 3, "formClass A", make_ast_lnt),
    ("wz-w04-ast-shf", 3, 3, "formClass B", make_ast_shf),
    ("wz-w04-ast-flr", 4, 3, "formClass C (decal)", make_ast_flr),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 320, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W04 Arcane Observatory, Duel & Vault - Batch w04_b01 Astronomy Observatory (4x QA | fable-city.json)",
        fill=(242, 238, 234, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(31, 28, 46, 255),
            outline=(70, 69, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 42, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 52, 82, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(84, 76, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(84, 76, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(112, 106, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(42, 38, 64, 255), outline=(112, 106, 128, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(242, 238, 234, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(173, 179, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {rep.unique_colors} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("w04_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
