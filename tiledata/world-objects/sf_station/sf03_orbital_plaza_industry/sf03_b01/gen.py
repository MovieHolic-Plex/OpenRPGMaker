#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF03 batch sf03_b01.

Slug: sf03_orbital_plaza_industry / Batch: sf03_b01
Title: 궤도 시티 공원·전망 광장·분수·조형물 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light; Class C flat decal)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def rrect(self, x0: int, y0: int, x1: int, y1: int, r: float, col: RGBA) -> None:
        """Filled rounded rectangle."""
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                cx = min(max(x, x0 + r), x1 - r)
                cy = min(max(y, y0 + r), y1 - r)
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 0.25:
                    self.px(x, y, col)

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

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx_out: float,
        ry_out: float,
        rx_in: float,
        ry_in: float,
        col: RGBA,
    ) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx_o = (x - cx) / max(rx_out, 0.1)
                dy_o = (y - cy) / max(ry_out, 0.1)
                dx_i = (x - cx) / max(rx_in, 0.1)
                dy_i = (y - cy) / max(ry_in, 0.1)
                if dx_o * dx_o + dy_o * dy_o <= 1.0 and dx_i * dx_i + dy_i * dy_i >= 1.0:
                    self.px(x, y, col)

    def ellipse_shadow(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w03-plz-fnt (4x3 = 64x48, Class A)
# Sleek circular white-and-titanium plaza fountain glowing with illuminated cyan water jets.
# ---------------------------------------------------------------------------
def make_plz_fnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    asp = R["asphalt"]
    pav = R["pavement"]

    cx = 31.5
    # Soft bottom-right contact shadow under circular fountain
    c.ellipse_shadow(cx + 2.0, 33.5, 29.0, 12.5, pav[0])
    c.ellipse_shadow(cx + 1.5, 33.0, 27.5, 11.5, asp[0])

    # Lower cylindrical basin apron (extruded from cy=25..33, rx=28, ry=11.5)
    for dy_step in range(9, -1, -1):
        cy = 24.0 + dy_step
        rx = 28.0 if dy_step < 8 else 27.2
        ry = 11.2
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0 and y >= int(cy - 1):
                    # Outer dark ramp outline
                    if d2 >= 0.90 or dy_step == 9:
                        col = stl[1] if dx < 0 else stl[0]
                    elif dy_step == 8:
                        # Recessed brushed titanium toe-kick plinth
                        col = ibu[4] if dx < -0.2 else (ibu[3] if dx < 0.35 else ibu[2])
                    elif dy_step == 6:
                        # Embedded cyan LED accent ring around fountain apron
                        col = gls[6] if dx < -0.15 else (gls[5] if dx < 0.35 else gls[4])
                    else:
                        # Curved white composite front cylinder shaded left-to-right (top-left light)
                        if dx < -0.55:
                            col = wht[3]
                        elif dx < -0.15:
                            col = wht[5]
                        elif dx < 0.28:
                            col = wht[4]
                        elif dx < 0.65:
                            col = cwh[2]
                        else:
                            col = cwh[1]
                    c.px(x, y, col)

    # Vertical titanium expansion ribs on the front curved basin wall
    for rib_x in (11, 21, 32, 42, 52):
        for y in range(30, 42):
            if c.get_a(rib_x, y) == 255 and y < 43:
                c.px(rib_x, y, stl[2] if rib_x > 31 else stl[3])

    # 3/4 Top Elliptical Fountain Coping Rim (cy=24.0, rx=28.5, ry=11.8)
    for y in range(11, 38):
        for x in range(2, 62):
            dx = (x - cx) / 28.5
            dy = (y - 24.0) / 11.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.89:
                    # Soft outer material outline (top-left lighter steel, bottom-right deeper steel)
                    col = cwh[1] if (dx + dy) < -0.3 else stl[1]
                elif d2 >= 0.72:
                    # Sunlit curved white-composite top coping deck
                    col = wht[6] if (dx + dy * 0.8) < -0.15 else (wht[5] if dx < 0.4 else wht[4])
                elif d2 >= 0.62:
                    # Inner brushed titanium bevel trim ring
                    col = ibu[6] if dy > 0 else ibu[3]
                else:
                    # Inner water basin wall + illuminated cyan water pool
                    # Inner wall shadow visible along top-back arc (dy < -0.25)
                    w_dx = (x - cx) / 22.0
                    w_dy = (y - 24.8) / 8.8
                    wd2 = w_dx * w_dx + w_dy * w_dy
                    if wd2 > 1.0:
                        col = stl[2] if dx < 0 else stl[3]
                    else:
                        # Luminous cyan-sapphire water surface
                        r_pool = math.sqrt(wd2)
                        if r_pool > 0.85:
                            col = gls[2]
                        elif 0.66 <= r_pool <= 0.74:
                            col = gls[5]  # outer ripple ring
                        elif 0.38 <= r_pool <= 0.46:
                            col = tel[5]  # mid glowing cyan ripple
                        elif r_pool < 0.38:
                            col = gls[4]
                        else:
                            col = gls[3] if (x + y) % 3 != 0 else blu[4]
                c.px(x, y, col)

    # Underwater uplight glow spots around emitter base (4 cardinal LED pods)
    for lx, ly in ((17, 24), (46, 24), (24, 29), (39, 29), (24, 20), (39, 20)):
        c.px(lx, ly, wht[6])
        c.px(lx + 1, ly, gls[6])
        c.px(lx - 1, ly, tel[5])

    # Central tiered titanium-and-holo emitter core (cx=31.5, base cy=24 -> upper dish cy=17)
    c.ellipse(cx, 24.5, 7.5, 3.2, stl[2])
    c.rect(27, 17, 36, 24, ibu[3])
    c.vline(27, 18, 24, stl[1])
    c.vline(36, 18, 24, stl[1])
    c.vline(29, 18, 24, ibu[6])
    c.vline(30, 18, 24, ibu[5])
    c.hline(28, 35, 21, gls[5])  # glowing cyan holo-slot on central column

    # Upper floating chrome emitter dish (cy=16.5, rx=9.5, ry=3.8)
    c.ellipse(cx, 17.5, 9.5, 3.8, stl[1])
    c.ellipse(cx, 16.5, 9.5, 3.6, ibu[5])
    c.ellipse(cx - 1.0, 16.2, 7.5, 2.6, wht[5])
    c.ellipse(cx, 16.3, 5.8, 2.0, gls[5])
    c.ellipse(cx, 16.3, 3.5, 1.2, wht[6])

    # Parabolic side glowing cyan water arcs cascading from upper dish into outer pool
    arcs = [
        # (start_x, start_y, peak_x, peak_y, end_x, end_y)
        (27, 15, 20, 9, 15, 24),
        (36, 15, 43, 9, 48, 24),
        (29, 16, 23, 12, 20, 28),
        (34, 16, 40, 12, 43, 28),
    ]
    for sx, sy, px_m, py_m, ex, ey in arcs:
        for step in range(22):
            t = step / 21.0
            u = 1.0 - t
            ax = int(round(u * u * sx + 2 * u * t * px_m + t * t * ex))
            ay = int(round(u * u * sy + 2 * u * t * py_m + t * t * ey))
            col = wht[6] if 0.2 <= t <= 0.6 else (gls[6] if t < 0.85 else tel[5])
            c.px(ax, ay, col)
            if step % 3 == 1:
                c.px(ax, ay + 1, gls[4])
        # Splash crown where arc hits water
        c.px(ex - 1, ey, gls[6])
        c.px(ex + 1, ey, gls[6])
        c.px(ex, ey - 1, wht[6])

    # Central tall holographic water spire jet (y=2..16)
    for y in range(3, 17):
        half_w = 2 if y > 11 else (1 if y > 5 else 0)
        for dx_i in range(-half_w, half_w + 1):
            jx = 31 + dx_i
            if dx_i == 0:
                c.px(jx, y, wht[6])
                c.px(jx + 1, y, gls[6] if y > 4 else tel[5])
            elif dx_i < 0:
                c.px(jx, y, gls[6])
            else:
                c.px(jx + 1, y, gls[4])
    c.px(31, 2, gls[6])
    c.px(32, 2, tel[5])

    # Sparkling mist droplets around central spire & holographic aura rings
    for mx, my, mc in [
        (27, 6, gls[6]), (36, 7, tel[5]), (25, 11, wht[6]), (38, 11, gls[6]),
        (29, 4, tel[5]), (34, 5, wht[6]), (18, 22, wht[6]), (45, 22, wht[6]),
    ]:
        c.px(mx, my, mc)

    return c


# ---------------------------------------------------------------------------
# 2. sf-w03-plz-statue (3x3 = 48x48, Class A)
# Sculpted intersecting chrome orbital rings rotating around a glowing sapphire sphere.
# ---------------------------------------------------------------------------
def make_plz_statue() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    pav = R["pavement"]
    asp = R["asphalt"]

    cx = 23.5

    # Soft bottom-right drop shadow
    c.ellipse_shadow(cx + 2.0, 39.0, 18.5, 7.2, pav[0])
    c.ellipse_shadow(cx + 1.2, 38.5, 17.0, 6.4, asp[0])

    #Monument Plinth Cylinder (cy_top=33.0 -> cy_bot=40.0, rx=16.5, ry=5.8)
    for dy_s in range(7, -1, -1):
        cy = 33.0 + dy_s
        rx = 16.5 if dy_s < 6 else 17.2
        ry = 5.8
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0 and y >= int(cy):
                    if d2 >= 0.87 or dy_s == 7:
                        col = stl[0]
                    elif dy_s == 5:
                        col = gls[5] if abs(dx) < 0.55 else gls[3]
                    elif dy_s >= 6:
                        col = pav[2] if dx < 0 else pav[1]
                    else:
                        col = ibu[5] if dx < -0.25 else (ibu[4] if dx < 0.25 else stl[2])
                    c.px(x, y, col)

    # Metallic commemorative plaque on front pedestal
    c.rect(20, 38, 27, 41, stl[1])
    c.rect(21, 39, 26, 40, gls[5])
    c.px(22, 39, wht[6])

    # 3/4 Top circular plinth deck (cy=33.0, rx=16.5, ry=5.8)
    for y in range(26, 40):
        for x in range(6, 42):
            dx = (x - cx) / 16.5
            dy = (y - 33.0) / 5.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.86:
                    col = stl[1]
                elif 0.52 <= d2 <= 0.68:
                    col = gls[5] if (dx + dy) < 0 else gls[4]  # recessed star-chart ring
                elif d2 < 0.52:
                    col = stl[3] if dx < 0 else stl[2]
                else:
                    col = ibu[6] if (dx + dy) < -0.1 else ibu[4]
                c.px(x, y, col)

    # Sculpted twin chrome cradle struts rising from plinth (y=23..33)
    for sx, dir_sign in ((16, -1), (31, 1)):
        for step in range(11):
            y = 33 - step
            x = sx + int(round(dir_sign * math.sin(step / 10.0 * 1.3) * 2.2))
            c.px(x - 1, y, stl[1])
            c.px(x, y, wht[5] if dir_sign < 0 else ibu[5])
            c.px(x + 1, y, ibu[3] if dir_sign < 0 else stl[1])
    # Central magnetic levitation emitter spire at base
    c.rect(22, 28, 25, 33, stl[2])
    c.vline(23, 28, 32, ibu[6])
    c.hline(22, 25, 28, gls[6])

    # Helper to plot tilted 3D orbital chrome ring segments (back half vs front half)
    scx, scy = 23.5, 17.5

    def draw_orbit_ring(rx: float, ry: float, tilt_deg: float, front: bool, accent_satellite_deg: float | None = None) -> None:
        rad = math.radians(tilt_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        for deg in range(0, 360, 2):
            th = math.radians(deg)
            # sin(th) > 0 is front half (closer to viewer / lower y in unrotated 3/4)
            is_front = math.sin(th) >= 0.0
            if is_front != front:
                continue
            lx = rx * math.cos(th)
            ly = ry * math.sin(th)
            px_f = scx + lx * ca - ly * sa
            py_f = scy + lx * sa + ly * ca
            ix, iy = int(round(px_f)), int(round(py_f))
            # Top-left lighting factor
            light = -(px_f - scx) * 0.6 - (py_f - scy) * 0.8
            if not front:
                core = ibu[4] if light > 0 else stl[3]
                edge = stl[1]
            else:
                core = wht[6] if light > 3.0 else (ibu[7] if light > -2.0 else ibu[5])
                edge = stl[2] if light > 0 else stl[1]
            c.px_if_empty(ix - 1, iy, edge)
            c.px_if_empty(ix + 1, iy, edge)
            c.px_if_empty(ix, iy + 1, edge)
            c.px(ix, iy, core)
            if front and light > 1.0:
                c.px(ix, iy - 1, cwh[4])

        if accent_satellite_deg is not None:
            sth = math.radians(accent_satellite_deg)
            if (math.sin(sth) >= 0.0) == front:
                lx = rx * math.cos(sth)
                ly = ry * math.sin(sth)
                sx_i = int(round(scx + lx * ca - ly * sa))
                sy_i = int(round(scy + lx * sa + ly * ca))
                c.ellipse(sx_i, sy_i, 2.1, 2.1, stl[1])
                c.px(sx_i, sy_i, gls[6])
                c.px(sx_i - 1, sy_i - 1, wht[6])

    # 1) Back halves of the 3 intersecting chrome orbital rings
    draw_orbit_ring(16.5, 6.5, -34.0, front=False, accent_satellite_deg=220.0)
    draw_orbit_ring(15.5, 6.2, 38.0, front=False)
    draw_orbit_ring(18.0, 4.8, 4.0, front=False)

    # 2) Central Glowing Sapphire Celestial Sphere (cx=23.5, cy=17.5, r=6.8)
    for y in range(10, 26):
        for x in range(16, 32):
            dx = (x - scx) / 6.8
            dy = (y - scy) / 6.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Distance from top-left specular focus (-0.35, -0.35)
                sd = math.hypot(dx + 0.35, dy + 0.35)
                if d2 >= 0.82:
                    col = nav[1] if (dx + dy) > 0 else blu[2]
                elif sd < 0.28:
                    col = wht[6]
                elif sd < 0.55:
                    col = gls[6]
                elif sd < 0.85:
                    col = blu[4]
                elif sd < 1.15:
                    col = blu[3]
                else:
                    col = blu[2]
                c.px(x, y, col)

    # Star-chart constellation nodes etched across sapphire sphere
    for nx, ny in ((22, 16), (25, 15), (26, 18), (23, 20), (20, 18)):
        c.px(nx, ny, tel[5])
    c.px(21, 14, wht[6])

    # 3) Front halves of the 3 intersecting chrome orbital rings (overlapping sphere!)
    draw_orbit_ring(15.5, 6.2, 38.0, front=True, accent_satellite_deg=35.0)
    draw_orbit_ring(16.5, 6.5, -34.0, front=True)
    draw_orbit_ring(18.0, 4.8, 4.0, front=True, accent_satellite_deg=145.0)

    return c


# ---------------------------------------------------------------------------
# 3. sf-w03-plz-planter (3x2 = 48x32, Class A)
# Curved modern white composite planter box filled with manicured green shrubs.
# ---------------------------------------------------------------------------
def make_plz_planter() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    soi = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    pnk = R["pink"]
    asp = R["asphalt"]
    pav = R["pavement"]

    # Soft bottom-right ground contact shadow
    c.rrect(5, 22, 46, 29, 7.0, pav[0])
    c.rrect(4, 21, 45, 28, 7.0, asp[0])

    # Pill-curved white composite planter body:
    # Top elliptical/stadium rim at y=10..19, extruded front shell down to y=27
    def pill_dist(x: float, y: float, y_center: float, half_len: float, rx: float, ry: float) -> float:
        clamped_x = min(max(x, 23.5 - half_len), 23.5 + half_len)
        dx = (x - clamped_x) / rx
        dy = (y - y_center) / ry
        return dx * dx + dy * dy

    # Extrude curved planter front elevation from bottom (y_c=22) up to top rim (y_c=14)
    for step in range(8, 0, -1):
        yc = 14.0 + step
        rx = 9.0 if step < 7 else 8.4
        ry = 5.2
        for y in range(int(yc - 1), int(yc + ry + 2)):
            for x in range(1, 47):
                d2 = pill_dist(x, y, yc, 13.5, rx, ry)
                if d2 <= 1.0:
                    norm_x = (x - 23.5) / 22.5
                    if d2 >= 0.84 or step == 8:
                        col = stl[1] if norm_x < 0.3 else stl[0]
                    elif step == 7:
                        # Brushed titanium recessed plinth
                        col = ibu[4] if norm_x < 0.1 else ibu[2]
                    elif step == 5:
                        # Subtle glowing cyan plaza accent channel
                        col = gls[6] if norm_x < -0.1 else (gls[5] if norm_x < 0.45 else gls[3])
                    else:
                        if norm_x < -0.68:
                            col = wht[3]
                        elif norm_x < -0.15:
                            col = wht[6] if step <= 2 else wht[5]
                        elif norm_x < 0.42:
                            col = wht[4]
                        elif norm_x < 0.75:
                            col = cwh[2]
                        else:
                            col = cwh[1]
                    c.px(x, y, col)

    # Vertical sculpted seam grooves on curved white composite front
    for sx in (14, 24, 33):
        c.vline(sx, 19, 25, cwh[1])
        c.vline(sx + 1, 19, 25, wht[5])

    # 3/4 Top curved rim & dark organic soil bed (yc=14.0, half_len=13.5, rx=9.0, ry=5.2)
    for y in range(8, 21):
        for x in range(1, 47):
            d2 = pill_dist(x, y, 14.0, 13.5, 9.0, 5.2)
            if d2 <= 1.0:
                if d2 >= 0.84:
                    col = cwh[1] if y < 14 else stl[1]
                elif d2 >= 0.56:
                    col = wht[6] if (x + y) < 38 else wht[5]
                else:
                    # Rich dark soil bed inside rim
                    col = soi[1] if (x + y) % 2 == 0 else soi[2]
                c.px(x, y, col)

    # Manicured multi-lobed green shrubs (5 overlapping sculpted mounds + 2-4px leaf clusters)
    mounds = [
        (10.0, 12.0, 6.2, 4.8),
        (37.0, 12.2, 6.0, 4.7),
        (17.5, 10.5, 6.8, 5.4),
        (30.0, 10.8, 6.6, 5.2),
        (23.8, 9.8, 7.2, 5.6),
    ]
    # Base foliage dark mass + scalloped peripheral leaf clusters
    clusters: list[tuple[float, float, float, int]] = []
    for mi, (mcx, mcy, mrx, mry) in enumerate(mounds):
        c.ellipse(mcx, mcy + 0.8, mrx, mry, fol[0])
        c.ellipse(mcx, mcy, mrx - 0.5, mry - 0.5, fol[1])
        # Ring of 2-4px overlapping leaf tufts around each shrub mound
        for ang_i in range(8):
            ang = ang_i * (math.pi / 4.0) + mi * 0.35
            lx = mcx + math.cos(ang) * (mrx - 1.2)
            ly = mcy + math.sin(ang) * (mry - 1.0)
            light = -math.cos(ang) * 0.55 - math.sin(ang) * 0.85
            shade = 5 if light > 0.45 else (4 if light > 0.05 else (3 if light > -0.35 else 2))
            clusters.append((lx, ly, 2.1, shade))
        # Crown highlight clusters
        clusters.append((mcx - 1.4, mcy - 1.3, 2.3, 5))
        clusters.append((mcx - 0.6, mcy - 1.8, 1.5, 6))

    # Paint clusters back-to-front / dark-to-bright with crisp leaf texture
    for lx, ly, lr, shade in sorted(clusters, key=lambda t: t[3]):
        col = fol[shade]
        c.ellipse(lx, ly, lr, lr * 0.85, col)
        # Soft dark crease under lower-right of mid clusters for separation
        if shade in (3, 4):
            c.px(int(round(lx + 1)), int(round(ly + 1)), fol[1])

    # Crisp sunlit top-left leaf accents & tiny bio-luminescent orbital park buds
    for hx, hy in ((8, 9), (15, 7), (16, 7), (22, 6), (23, 6), (29, 7), (35, 9)):
        c.px(hx, hy, grn[5])
        c.px(hx + 1, hy + 1, fol[5])
    for bx, by, bc in ((12, 11, tel[5]), (20, 9, pnk[5]), (26, 11, tel[5]), (34, 10, pnk[4]), (23, 8, wht[6])):
        c.px(bx, by, bc)

    return c


# ---------------------------------------------------------------------------
# 4. sf-w03-plz-lamp (1x3 = 16x48, Class A)
# Graceful curved silver streetlamp casting crisp cool-white downward illumination.
# ---------------------------------------------------------------------------
def make_plz_lamp() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    tel = R["teal"]
    pav = R["pavement"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow + subtle cool illumination glint on deck
    c.ellipse_shadow(7.5, 44.0, 5.5, 2.3, pav[0])
    c.ellipse_shadow(6.8, 43.5, 4.5, 1.8, asp[0])

    # Rounded tapered titanium bollard base (x=2..10, y=36..45)
    c.ellipse(6.0, 43.0, 4.2, 2.0, stl[1])
    c.ellipse(6.0, 42.3, 3.6, 1.6, ibu[4])
    # Tapered pedestal cylinder (y=36..42)
    for y in range(36, 43):
        hw = 3 if y >= 39 else 2
        c.px(6 - hw, y, stl[1])
        c.px(6 + hw, y, stl[1])
        for x in range(6 - hw + 1, 6 + hw):
            if y == 39:
                col = gls[6] if x <= 6 else gls[4]  # cyan status ring
            else:
                col = wht[5] if x < 6 else (ibu[5] if x == 6 else stl[3])
            c.px(x, y, col)
    # 3/4 Top collar of bollard base (y=35..36)
    c.hline(4, 8, 35, stl[2])
    c.hline(5, 7, 35, ibu[6])
    c.px(5, 36, wht[6])

    # Slender vertical brushed-silver mast (x=4..7, y=13..35)
    for y in range(13, 36):
        c.px(4, y, stl[1])
        c.px(5, y, wht[5] if y < 26 else ibu[6])
        c.px(6, y, ibu[4])
        c.px(7, y, stl[2])
    # Embedded vertical cyan power waveguide thread along mast
    for y in range(17, 33, 2):
        c.px(6, y, gls[5])

    # Graceful arched cantilever neck curving up and right (y=3..13, x=4..13)
    arch_pts = [
        (5, 12), (5, 11), (5, 10), (6, 9), (6, 8), (7, 7),
        (8, 6), (9, 5), (10, 5), (11, 5), (12, 5),
    ]
    for ax, ay in arch_pts:
        c.px(ax - 1, ay, stl[1])
        c.px(ax, ay - 1, stl[2])
        c.px(ax, ay, wht[6])
        c.px(ax + 1, ay, ibu[5])
        c.px(ax, ay + 1, stl[2])

    # Sleek aerodynamic 3/4 top luminaire head (x=7..14, y=3..9)
    # Visible rounded top silver housing (y=3..6)
    c.hline(8, 13, 3, stl[2])
    c.hline(7, 14, 4, ibu[6])
    c.hline(8, 12, 4, wht[6])  # top-left sunlit crown
    c.hline(7, 14, 5, ibu[5])
    c.px(7, 5, wht[5])
    c.px(14, 4, stl[1])
    c.px(14, 5, stl[1])
    c.px(14, 6, stl[1])

    # Glowing cool-white & cyan LED diffuser underside (y=6..8)
    c.hline(8, 13, 6, stl[3])
    c.hline(8, 13, 7, wht[6])
    c.hline(9, 13, 8, gls[6])
    c.px(8, 8, tel[5])
    c.px(14, 7, stl[2])

    # Subtle crisp downward photon glints under LED diffuser (binary alpha sparkles)
    c.px(10, 10, gls[6])
    c.px(12, 11, tel[5])
    c.px(11, 13, gls[5])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w03-plz-bench (3x2 = 48x32, Class A)
# Contemporary slatted light-wood bench framed in brushed titanium with cyan LED trim.
# ---------------------------------------------------------------------------
def make_plz_bench() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    wod = R["wood"]
    gls = R["glass"]
    tel = R["teal"]
    pav = R["pavement"]
    asp = R["asphalt"]

    # Ground contact shadow under curved titanium legs and floating seat
    c.rrect(5, 25, 45, 29, 3.0, pav[0])
    c.rect(5, 25, 11, 28, asp[0])
    c.rect(38, 25, 44, 28, asp[0])
    c.rect(22, 25, 27, 27, asp[0])

    # Sculpted brushed-titanium support legs (left x=5..9, center x=22..25, right x=38..42, y=22..27)
    for lx0, lx1 in ((5, 9), (22, 25), (38, 42)):
        c.rect(lx0, 22, lx1, 27, stl[1])
        c.rect(lx0 + 1, 22, lx1 - 1, 26, ibu[4])
        c.vline(lx0 + 1, 22, 26, ibu[6])
        c.hline(lx0, lx1, 27, stl[0])
        # Subtle under-bench cyan LED reflection on inner leg edge
        c.px(lx1 - 1, 24, gls[5])

    # Low ergonomic slatted backrest (x=5..42, y=5..12)
    # Rounded titanium top rail of backrest (y=5..7)
    c.hline(7, 40, 5, stl[2])
    c.hline(6, 41, 6, wht[5])
    c.hline(6, 41, 7, ibu[4])
    # Titanium backrest uprights (x=5..7, x=23..24, x=40..42)
    for ux0, ux1 in ((5, 7), (23, 24), (40, 42)):
        c.rect(ux0, 6, ux1, 13, stl[2])
        c.vline(ux0, 6, 13, stl[1])
        if ux1 > ux0:
            c.vline(ux0 + 1, 6, 12, ibu[6])

    # Two warm light-wood backrest slats (y=8..9 and y=11..12) across x=8..39
    for sy in (8, 11):
        c.hline(8, 39, sy, cha[7])      # sunlit top edge of wood slat
        c.hline(8, 39, sy + 1, ced[4])  # warm front face of slat
        for gx in (13, 19, 29, 35):
            c.px(gx, sy, ced[6])
            c.px(gx + 2, sy + 1, flw[3])
    c.hline(8, 39, 10, wod[1])  # gap shadow between backrest slats
    c.hline(7, 40, 13, wod[1])  # shadow crease where backrest meets seat

    # Wide 3/4 Top Slatted Wood Seat Plane (x=3..44, y=14..21 -> 8px deep visible top!)
    c.rrect(2, 13, 45, 23, 3.0, stl[1])
    # Brushed titanium curved side bolsters / armrests (x=3..6 and x=41..44, y=12..22)
    for ax0, ax1, is_left in ((3, 6, True), (41, 44, False)):
        c.rrect(ax0, 11, ax1, 22, 1.5, stl[1])
        c.rect(ax0 + 1, 12, ax1 - 1, 18, wht[5] if is_left else ibu[5])
        c.hline(ax0 + 1, ax1 - 1, 12, wht[6] if is_left else ibu[6])
        c.rect(ax0 + 1, 19, ax1 - 1, 21, ibu[3] if is_left else stl[2])
        # Cyan LED dot on bolster front
        c.px(ax0 + 1, 20, gls[6])
        c.px(ax1 - 1, 20, tel[5])

    # 4 horizontal light-wood seat planks across x=7..40, y=14..20
    plank_rows = [
        (14, cha[7], ced[5]),
        (16, cha[7], ced[5]),
        (18, cha[7], flw[4]),
        (20, wht[5], cha[6]),  # front bullnose plank catching top-left sun
    ]
    for py, top_c, body_c in plank_rows:
        c.hline(7, 40, py, top_c)
        if py < 20:
            c.hline(7, 40, py + 1, wod[2])  # crisp 1px inter-slat groove
        # Wood grain & subtle central titanium tie-strip at x=23..24
        for wx in range(8, 40, 6):
            c.px(wx, py, body_c)
        c.px(23, py, ibu[5])
        c.px(24, py, stl[3])

    # Front brushed-titanium fascia apron with inlaid glowing cyan LED trim (y=21..23)
    c.hline(7, 40, 21, ibu[5])
    c.hline(6, 41, 22, gls[6])  # glowing cyan LED strip
    for cx_tick in range(10, 40, 6):
        c.px(cx_tick, 22, wht[6])
    c.hline(5, 42, 23, stl[1])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w03-plz-kiosk (3x3 = 48x48, Class A)
# Rounded white-and-glass orbital park refreshment kiosk with illuminated menu bar.
# ---------------------------------------------------------------------------
def make_plz_kiosk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    ora = R["orange"]
    ced = R["cedar"]
    cha = R["cha"]
    grn = R["green"]
    pav = R["pavement"]
    asp = R["asphalt"]

    # Soft bottom-right drop shadow under rounded capsule pavilion
    c.rrect(5, 36, 46, 46, 7.0, pav[0])
    c.rrect(4, 35, 45, 45, 7.0, asp[0])

    # Main capsule shell silhouette (x=3..44, y=4..43, rounded corners r=7)
    c.rrect(3, 4, 44, 43, 7.0, stl[1])

    # 1) 3/4 Domed White-and-Titanium Roof Plane (y=4..16 -> 13px visible top = 33% of 40px height!)
    c.rrect(4, 5, 43, 16, 6.5, cwh[3])
    c.rrect(4, 5, 42, 15, 6.0, wht[5])
    c.rrect(5, 5, 36, 13, 5.0, wht[6])  # top-left sunlit dome highlight
    # Recessed brushed-titanium roof utility deck (x=10..37, y=7..12)
    c.rrect(10, 7, 37, 12, 3.0, stl[2])
    c.rrect(11, 8, 36, 11, 2.5, ibu[4])
    # Twin dark solar/ventilation skylights on roof deck
    for sx0 in (13, 26):
        c.rect(sx0, 8, sx0 + 8, 11, gls[1])
        c.hline(sx0 + 1, sx0 + 7, 9, gls[3])
        c.px(sx0 + 2, 9, gls[5])
    # Front roof overhang eave lip + glowing cyan brow trim (y=15..17)
    c.hline(5, 42, 15, wht[6])
    c.hline(4, 43, 16, gls[6])
    c.hline(4, 43, 17, stl[1])

    # Rooftop rounded holographic coffee-cup & beacon sign centered at front brow (x=18..29, y=10..15)
    c.rrect(18, 10, 29, 15, 2.0, stl[1])
    c.rect(19, 11, 28, 14, gls[2])
    # Warm glowing espresso cup icon + cyan steam pixel
    c.rect(22, 12, 25, 14, ora[4])
    c.hline(22, 25, 12, ora[5])
    c.px(26, 13, ora[3])  # cup handle
    c.px(23, 11, gls[6])  # holo steam
    c.px(25, 11, wht[6])

    # 2) Curved White Corner Pilasters & Illuminated Menu Header Bar (y=18..33)
    # Curved white composite side walls (x=4..8 and x=39..43)
    for y in range(18, 42):
        c.hline(4, 8, y, wht[5])
        c.px(4, y, wht[3])
        c.px(6, y, wht[6])
        c.hline(39, 43, y, cwh[2])
        c.px(39, y, cwh[3])
        c.px(43, y, cwh[1])

    # Illuminated menu header band across service bay (x=9..38, y=18..21)
    c.rect(9, 18, 38, 21, gls[1])
    c.hline(9, 38, 18, ibu[5])
    for mx, col_m in ((11, gls[6]), (16, wht[6]), (21, ora[4]), (26, gls[6]), (31, grn[4]), (35, tel[5])):
        c.hline(mx, mx + 3, 19, col_m)
        c.hline(mx, mx + 2, 20, gls[4])

    # Panoramic recessed glass service window & unmanned barista interior (x=9..38, y=22..32)
    c.rect(9, 22, 38, 32, gls[0])
    c.rect(10, 22, 37, 31, gls[1])
    # Back interior illuminated wall panels
    c.rect(11, 23, 22, 30, gls[2])
    c.rect(25, 23, 36, 30, gls[2])
    # Brushed-steel robotic espresso brewer inside left bay (x=12..20, y=24..30)
    c.rect(12, 24, 20, 30, stl[2])
    c.hline(12, 20, 24, ibu[6])
    c.rect(13, 25, 19, 27, ibu[4])
    c.px(14, 26, ora[4])  # amber pressure gauge
    c.px(17, 26, gls[6])  # cyan ready LED
    c.rect(14, 28, 15, 30, wht[6])  # white coffee cup under spout
    c.rect(17, 28, 18, 30, ora[5])  # glowing drink cup

    # Snack & drink display shelves inside right bay (x=26..35, y=24..30)
    c.hline(26, 35, 26, ibu[5])
    c.hline(26, 35, 29, ibu[5])
    for px_s, pc in ((27, ora[4]), (29, gls[6]), (31, wht[5]), (33, grn[4])):
        c.vline(px_s, 24, 25, pc)
        c.vline(px_s + 1, 27, 28, tel[5] if px_s % 4 == 1 else ora[5])

    # Vertical glass mullion & crisp diagonal glass reflection streaks
    c.vline(23, 22, 31, ibu[5])
    c.vline(24, 22, 31, stl[2])
    c.line(11, 29, 16, 24, gls[5])
    c.line(28, 30, 34, 24, gls[5])

    # 3) Projecting 3/4 Service Counter Ledge (x=6..41, y=31..35)
    c.rrect(6, 31, 41, 35, 2.0, stl[1])
    c.hline(7, 40, 32, cha[7])  # warm wood-composite counter top
    c.hline(7, 40, 33, ced[5])
    c.hline(7, 40, 34, wht[6])  # crisp front counter lip
    # Touch-order terminal pad on right end of counter (x=35..38, y=30..33)
    c.rect(35, 30, 38, 33, stl[1])
    c.rect(36, 31, 37, 32, gls[6])

    # 4) Lower Curved White Composite Apron & Titanium Plinth (y=36..43)
    c.rect(8, 36, 39, 40, wht[4])
    c.rect(8, 36, 23, 40, wht[5])
    c.hline(6, 41, 36, stl[2])  # shadow under projecting counter
    # Glowing cyan lower LED trim + recessed titanium toe-kick
    c.hline(6, 41, 39, gls[5])
    c.hline(8, 32, 39, gls[6])
    c.hline(6, 41, 41, ibu[3])
    c.hline(7, 40, 42, stl[2])
    # Re-enforce rounded bottom corners cleanly
    for cx_cut, cy_cut in ((3, 4), (44, 4), (3, 43), (44, 43)):
        c.px(cx_cut, cy_cut, None)

    return c


# ---------------------------------------------------------------------------
# 7. sf-w03-plz-info (3x2 = 48x32, Class A)
# Wide frameless glass wayfinding board displaying station sectors and shuttle times.
# ---------------------------------------------------------------------------
def make_plz_info() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    ora = R["orange"]
    grn = R["green"]
    pav = R["pavement"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rrect(6, 25, 44, 30, 3.5, pav[0])
    c.rrect(5, 24, 43, 29, 3.5, asp[0])

    # Sculpted brushed-titanium projector pedestal base (x=4..43, y=22..28)
    c.rrect(4, 22, 43, 28, 3.0, stl[1])
    # 3/4 Top sloped titanium deck of projector plinth (y=22..25)
    c.hline(6, 41, 22, ibu[5])
    c.hline(5, 42, 23, wht[5])
    c.hline(5, 42, 24, ibu[6])
    # Recessed upward cyan holographic projector slot along plinth center
    c.hline(9, 38, 23, gls[2])
    c.hline(10, 37, 23, gls[6])
    for gx in range(12, 37, 5):
        c.px(gx, 23, wht[6])
    # Front elevation of plinth (y=25..27)
    c.hline(5, 42, 25, ibu[4])
    c.hline(5, 42, 26, stl[3])
    c.hline(11, 36, 26, gls[5])  # front status light bar
    c.hline(6, 41, 27, stl[1])

    # Flanking titanium glass-clamp stanchions (x=6..9 and x=38..41, y=17..25)
    for sx0, sx1, is_l in ((6, 9, True), (38, 41, False)):
        c.rect(sx0, 17, sx1, 25, stl[1])
        c.rect(sx0 + 1, 18, sx1 - 1, 24, wht[5] if is_l else ibu[4])
        c.hline(sx0 + 1, sx1 - 1, 17, wht[6])
        c.px(sx0 + 1, 21, gls[6])

    # Wide Frameless Glass & Holographic Wayfinding Slab (x=7..40, y=2..22)
    # Chamfered upper corners for sleek frameless architectural glass look
    c.rrect(7, 2, 40, 22, 2.2, gls[3])
    # 3/4 Top bevel thickness of twin-pane laminated glass (y=2..3)
    c.hline(9, 38, 2, wht[6])
    c.hline(8, 39, 3, gls[6])
    # Side bevel edges of frameless glass
    c.vline(7, 4, 21, gls[6])
    c.vline(40, 4, 21, gls[4])

    # Deep sapphire-teal translucent display field (x=8..39, y=4..21)
    c.rect(8, 4, 39, 21, nav[1])
    c.rect(9, 5, 38, 20, gls[1])
    # Subtle horizontal scanline texture
    for sy in range(6, 21, 2):
        c.hline(9, 38, sy, nav[1])

    # Top Station Header Bar inside holo glass (y=5..6)
    c.hline(10, 37, 5, gls[4])
    c.hline(10, 18, 5, gls[6])
    c.px(11, 5, wht[6])
    c.hline(33, 37, 5, tel[5])

    # Left Pane (x=10..23, y=7..19): Orbital Station Ring Map & You-Are-Here beacon
    c.ellipse_ring(16.5, 13.5, 5.8, 5.2, 4.2, 3.6, gls[5])
    c.ellipse(16.5, 13.5, 2.0, 1.8, blu[4])
    c.px(16, 13, wht[6])  # station core
    # Sector nodes & docking spokes
    c.hline(10, 22, 13, gls[3])
    c.vline(16, 8, 19, gls[3])
    c.px(16, 8, tel[5])    # North sector
    c.px(22, 13, grn[4])   # East park sector
    c.px(12, 16, ora[5])   # "You Are Here" amber beacon
    c.px(12, 15, wht[6])

    # Vertical divider line
    c.vline(24, 7, 19, gls[3])

    # Right Pane (x=26..37, y=8..19): Shuttle Departure Rows & Sector Directory
    rows = [
        (8, tel[5], gls[6], grn[4]),
        (11, ora[4], wht[6], tel[5]),
        (14, gls[6], gls[5], grn[4]),
        (17, tel[5], wht[5], ora[4]),
    ]
    for ry, badge_c, text_c, stat_c in rows:
        c.rect(26, ry, 27, ry + 1, badge_c)      # shuttle line icon
        c.hline(29, 34, ry, text_c)              # destination glyph bar
        c.hline(29, 32, ry + 1, gls[3])          # sub-caption
        c.hline(36, 37, ry, stat_c)              # boarding status indicator

    # Crisp diagonal frameless glass specular sheen
    c.line(10, 19, 18, 11, gls[4])
    c.line(11, 19, 19, 11, gls[5])
    c.line(31, 19, 37, 13, gls[4])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w03-plz-tree (3x4 = 48x64, Class B)
# Lush manicured ornamental tree growing inside a backlit circular titanium tree grate.
# Multi-lobed overlapping 2-5px leaf clusters (NEVER smooth lollipop oval).
# ---------------------------------------------------------------------------
def make_plz_tree() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    soi = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    pav = R["pavement"]
    asp = R["asphalt"]

    cx = 23.5

    # 1) Ground Contact Shadow + Backlit Circular Titanium Tree Grate (y=47..62)
    c.ellipse_shadow(cx + 2.5, 55.5, 18.5, 6.8, pav[0])
    c.ellipse_shadow(cx + 1.5, 55.0, 17.0, 6.2, asp[0])

    # Low circular titanium curb extrusion (cy=53.5..55.5, rx=16.5, ry=5.8)
    c.ellipse(cx, 55.5, 16.5, 5.8, stl[1])
    c.ellipse(cx, 54.5, 16.5, 5.8, ibu[4])

    # 3/4 Top circular titanium grate with glowing cyan uplight ring (cy=53.5, rx=16.5, ry=5.6)
    for y in range(47, 61):
        for x in range(6, 42):
            dx = (x - cx) / 16.5
            dy = (y - 53.5) / 5.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                ang = math.atan2(dy, dx)
                spoke = abs(math.sin(ang * 4.0)) < 0.22
                if d2 >= 0.85:
                    col = ibu[6] if (dx + dy) < 0 else stl[2]
                elif 0.45 <= d2 < 0.85:
                    if spoke:
                        col = ibu[5] if dx < 0 else stl[3]  # radial titanium grate ribs
                    elif 0.56 <= d2 <= 0.74:
                        col = gls[6] if dy > 0 else tel[4]  # backlit cyan uplight ring!
                    else:
                        col = gls[2]
                elif 0.24 <= d2 < 0.45:
                    col = ibu[5]
                else:
                    col = soi[1] if (x + y) % 2 == 0 else soi[2]
                c.px(x, y, col)

    # Curved low glass protective tree-guard collar around inner well (cx=23.5, cy=52.5, rx=10.5, ry=3.8, height 6px)
    # Back half of glass collar (drawn BEFORE trunk)
    for deg in range(185, 356, 3):
        rad = math.radians(deg)
        gx = int(round(cx + 10.5 * math.cos(rad)))
        gy = int(round(53.0 + 3.6 * math.sin(rad)))
        c.vline(gx, gy - 5, gy, gls[2])
        c.px(gx, gy - 5, gls[5])

    # 2) Organic Sculpted Trunk, Root Flare & Spreading Boughs (y=28..53)
    # Root flare
    c.rect(20, 49, 27, 53, wod[2])
    c.px(19, 52, wod[1])
    c.px(28, 52, dkw[1])
    c.px(21, 51, ced[4])
    c.px(22, 52, ced[3])

    # Main trunk column (x=21..26, y=34..50) with natural slight S-taper & bark ridges
    for y in range(34, 51):
        shift = 0 if y > 41 else -1
        x0 = 21 + shift
        x1 = 26 + (0 if y > 44 else -1)
        c.px(x0, y, dkw[1])
        c.px(x0 + 1, y, ced[4] if y % 3 != 0 else ced[5])  # sunlit left bark
        c.px(x0 + 2, y, wod[4])
        if x0 + 3 < x1:
            c.px(x0 + 3, y, wod[2])
        c.px(x1, y, dkw[0])

    # Forking primary boughs reaching into separate foliage lobes (visible in canopy gaps!)
    for step in range(9):
        # Left ascending bough
        c.px(20 - step, 37 - step // 2, wod[3])
        c.px(20 - step, 36 - step // 2, ced[4])
        # Right ascending bough
        c.px(25 + step, 38 - (step * 2) // 3, wod[2])
        c.px(25 + step, 39 - (step * 2) // 3, dkw[1])
        # Center-top bough
        c.px(22, 34 - step, wod[3])
        c.px(23, 34 - step, dkw[1])

    # Front half of curved glass protective collar + slim titanium stanchions (drawn AFTER trunk!)
    for deg in range(5, 176, 3):
        rad = math.radians(deg)
        gx = int(round(cx + 10.5 * math.cos(rad)))
        gy = int(round(53.0 + 3.6 * math.sin(rad)))
        c.px(gx, gy - 5, wht[6] if deg > 95 else gls[6])  # top rim of curved glass guard
        c.px(gx, gy - 4, gls[4])
        if deg % 9 == 5:
            c.px(gx, gy - 2, gls[5])  # translucent glass reflection
        c.px(gx, gy, ibu[5])
    # 4 slim brushed-titanium glass-guard posts
    for px_g, py_g in ((13, 53), (34, 53), (19, 56), (28, 56)):
        c.vline(px_g, py_g - 6, py_g, ibu[6] if px_g < 24 else stl[3])
        c.px(px_g, py_g - 6, wht[6])

    # 3) Multi-Lobed Sculpted Tree Canopy (y=2..40, x=2..45)
    # Built strictly from 7 distinct asymmetrical bough masses + ~95 overlapping 2-5px leaf clusters
    # so the silhouette is richly scalloped and layered with deep bough crevices (zero lollipop oval!)
    bough_lobes = [
        # (cx, cy, rx, ry, tier_bias)  — back/lower shaded lobes first, upper/front sunlit lobes last
        (33.5, 31.0, 9.5, 6.2, -1),   # lower-right deep shade bough
        (13.5, 30.0, 9.2, 6.0, 0),    # lower-left bough
        (23.5, 33.0, 8.5, 5.2, -1),   # lower-front central skirt bough
        (36.0, 21.5, 9.0, 6.8, 0),    # mid-right bough
        (11.0, 20.0, 9.2, 6.8, 1),    # mid-left sunlit bough
        (28.5, 13.0, 9.5, 6.8, 1),    # upper-right crown bough
        (18.5, 11.5, 10.0, 7.2, 2),   # upper-left primary sunlit crown
        (23.5, 19.5, 9.5, 6.5, 1),    # central heart crown
    ]

    # Stamp deep interior bough under-shadow cores (irregular, inset from edges)
    for lcx, lcy, lrx, lry, _ in bough_lobes:
        c.ellipse(lcx, lcy + 1.0, lrx - 2.2, lry - 1.8, fol[0])

    # Helper to paint an irregular 3-5px pixel-art leaf cluster tuft (non-circular clover/fan tuft!)
    def leaf_tuft(tx: int, ty: int, size: int, main_col: RGBA, hi_col: RGBA | None, sh_col: RGBA) -> None:
        if size <= 2:
            c.rect(tx, ty, tx + 1, ty + 1, main_col)
            c.px(tx, ty, hi_col or main_col)
            c.px(tx + 1, ty + 2, sh_col)
        elif size == 3:
            c.hline(tx, tx + 2, ty, main_col)
            c.hline(tx - 1, tx + 2, ty + 1, main_col)
            c.hline(tx, tx + 1, ty + 2, sh_col)
            if hi_col is not None:
                c.px(tx, ty, hi_col)
                c.px(tx - 1, ty + 1, hi_col)
        else:
            # 4-5px multi-leaf cluster with notched bottom shadow
            c.hline(tx, tx + 2, ty - 1, hi_col or main_col)
            c.hline(tx - 1, tx + 3, ty, main_col)
            c.hline(tx - 1, tx + 3, ty + 1, main_col)
            c.px(tx, ty + 2, sh_col)
            c.px(tx + 2, ty + 2, sh_col)
            c.px(tx + 3, ty + 1, sh_col)
            if hi_col is not None:
                c.px(tx - 1, ty, hi_col)
                c.px(tx + 1, ty - 1, hi_col)

    # Populate scalloped 2-5px leaf clusters across each bough lobe
    for li, (lcx, lcy, lrx, lry, bias) in enumerate(bough_lobes):
        # Deep crease line separating lower lobes from upper lobes
        if li in (3, 4, 5, 6):
            c.ellipse(lcx + 0.8, lcy + 2.2, lrx - 1.6, lry - 1.6, fol[1])

        # Outer ring of 11 irregular protruding leaf tufts -> scalloped silhouette!
        for k in range(11):
            ang = k * (2.0 * math.pi / 11.0) + li * 0.47
            jitter_r = 0.92 + 0.16 * ((k * 3 + li) % 3 - 1)
            tx = int(round(lcx + math.cos(ang) * (lrx - 1.6) * jitter_r))
            ty = int(round(lcy + math.sin(ang) * (lry - 1.2) * jitter_r))
            # Directional top-left sun score
            sun = -math.cos(ang) * 0.55 - math.sin(ang) * 0.85 + bias * 0.25
            sz = 4 if (k + li) % 2 == 0 else 3
            if sun > 0.65:
                leaf_tuft(tx, ty, sz, fol[5], fol[6], fol[3])
            elif sun > 0.18:
                leaf_tuft(tx, ty, sz, fol[4], fol[5], fol[2])
            elif sun > -0.30:
                leaf_tuft(tx, ty, sz, fol[3], lwn[3], fol[1])
            else:
                leaf_tuft(tx, ty, 3, fol[2], None, fol[0])

        # Inner crown overlapping leaf clusters
        for ik, (ox, oy, sz_i, sc) in enumerate([
            (-3, -2, 4, 2 + max(0, bias)),
            (2, -1, 4, 1 + max(0, bias)),
            (-1, 1, 3, 1 + max(0, bias)),
            (3, 2, 3, max(0, bias)),
        ]):
            idx_c = min(5, max(2, sc + 2))
            hi_c = fol[min(6, idx_c + 1)] if (ik < 2 and bias >= 0) else None
            leaf_tuft(int(round(lcx + ox)), int(round(lcy + oy)), sz_i, fol[idx_c], hi_c, fol[idx_c - 2])

    # Deliberate deep bough-separation crevices so individual limbs read crisply in 3/4 view
    crevices = [
        (18, 25), (19, 25), (20, 26),
        (28, 23), (29, 24), (30, 24),
        (22, 15), (23, 15), (24, 16),
        (14, 17), (15, 18),
        (33, 18), (34, 19),
    ]
    for cx_k, cy_k in crevices:
        c.px(cx_k, cy_k, fol[1])
        c.px(cx_k + 1, cy_k + 1, fol[0])

    # Crisp top-left sun-kissed crown leaf clusters (2-4px bright emerald highlights)
    crown_tufts = [
        (13, 7, 3), (17, 5, 4), (22, 6, 3), (9, 14, 3),
        (15, 11, 4), (26, 8, 3), (7, 19, 3), (20, 17, 3),
    ]
    for hx, hy, hsz in crown_tufts:
        leaf_tuft(hx, hy, hsz, fol[5], grn[5], fol[3])

    # Subtle upward cyan grate-light bounce on lowest central under-leaves
    for ux, uy in ((19, 37), (23, 38), (27, 37), (31, 36)):
        if c.get_a(ux, uy) == 255:
            c.px(ux, uy, tel[3])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w03-plz-bot (1x2 = 16x32, Class A)
# Cute dome-shaped white-and-cyan autonomous floor cleaning and guide bot.
# ---------------------------------------------------------------------------
def make_plz_bot() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    ink = R["ink"]
    pav = R["pavement"]
    asp = R["asphalt"]

    cx = 7.5

    # Soft bottom-right ground shadow
    c.ellipse_shadow(8.5, 27.5, 6.2, 2.8, pav[0])
    c.ellipse_shadow(8.0, 27.0, 5.5, 2.4, asp[0])

    # Lower rotary cleaning skirt & rubberized titanium bumper ring (y=21..28)
    c.ellipse(cx, 25.5, 6.2, 2.8, stl[1])
    c.ellipse(cx, 24.6, 6.2, 2.6, ibu[3])
    # Glowing cyan floor-scan / bumper LED strip around front perimeter
    for x in range(3, 13):
        c.px(x, 25 if 4 < x < 11 else 24, gls[6] if x < 9 else tel[4])
    c.px(6, 25, wht[6])

    # Cylindrical glossy white body shell (x=2..13, y=13..24)
    for y in range(13, 25):
        c.px(2, y, stl[2] if y > 19 else cwh[1])
        c.px(13, y, stl[1])
        for x in range(3, 13):
            if x <= 4:
                col = wht[4]
            elif x <= 8:
                col = wht[6] if y < 19 else wht[5]
            elif x <= 10:
                col = cwh[3]
            else:
                col = cwh[2]
            c.px(x, y, col)
    # Curved bottom seam of white shell
    c.hline(4, 11, 24, cwh[2])
    c.hline(5, 10, 24, wht[4])

    # Cute 3/4 Dome Head (cx=7.5, cy=12.5, rx=5.8, ry=5.5 -> y=7..14)
    for y in range(7, 15):
        for x in range(2, 14):
            dx = (x - cx) / 5.8
            dy = (y - 12.8) / 5.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                sd = math.hypot(dx + 0.35, dy + 0.38)
                if d2 >= 0.80:
                    col = cwh[1] if dx < 0 else stl[2]
                elif sd < 0.42:
                    col = wht[6]
                elif sd < 0.85:
                    col = wht[5]
                elif dx < 0.3:
                    col = cwh[4]
                else:
                    col = cwh[2]
                c.px(x, y, col)

    # Tiny top LiDAR / holo-beacon puck on crown of dome (x=6..9, y=5..7)
    c.rect(6, 6, 9, 7, stl[2])
    c.hline(6, 9, 5, ibu[6])
    c.px(7, 5, wht[6])
    c.px(7, 6, gls[6])
    c.px(8, 6, tel[5])

    # Curved dark glass visor across front face (x=3..12, y=13..17)
    c.rrect(3, 13, 12, 17, 1.5, ink[0])
    c.hline(4, 11, 13, gls[1])
    # Expressive cute glowing cyan eyes inside visor!
    # Left eye (x=5..6, y=14..15) & Right eye (x=9..10, y=14..15)
    for ex in (5, 9):
        c.rect(ex, 14, ex + 1, 15, gls[6])
        c.px(ex, 14, wht[6])
    # Tiny happy cyan smile / voice wave pixel between eyes
    c.px(7, 16, tel[5])
    c.px(8, 16, tel[5])

    # Brushed-titanium neck collar seam + front holo-guide chest badge (y=18..22)
    c.hline(3, 12, 18, cwh[2])
    c.rect(5, 20, 10, 22, ibu[3])
    c.rect(6, 20, 9, 21, gls[5])
    c.px(6, 20, wht[6])

    # Cute rounded side bumper pods (x=1, x=14 at y=19..22)
    c.vline(1, 19, 22, ibu[4])
    c.px(1, 19, wht[5])
    c.vline(14, 19, 22, stl[2])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w03-plz-tile-dc (3x3 = 48x48, Class C, decal=True)
# Walkable decorative plaza floor inlay featuring concentric silver and cyan rings.
# Flat on deck: zero vertical wall extrusion, zero drop shadow, low walkable contrast.
# ---------------------------------------------------------------------------
def make_plz_tile_dc() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    pav = R["pavement"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]

    cx, cy = 23.5, 23.5

    # 8 cardinal & diagonal flush anchor lug tabs embedded into plaza deck
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        lx = int(round(cx + 20.5 * math.cos(rad)))
        ly = int(round(cy + 20.5 * math.sin(rad)))
        c.rect(lx - 1, ly - 1, lx + 1, ly + 1, pav[2])
        c.px(lx, ly, ibu[4])

    # Concentric flat circular floor medallion (outer radius 21.2px)
    for y in range(1, 47):
        for x in range(1, 47):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if r > 21.2:
                continue

            ang = math.atan2(dy, dx)  # -pi..pi
            # Subtle top-left planar bevel shift (kept gentle for walkable Class C floor inlay)
            bevel = -(dx + dy) / 30.0
            cardinal = min(abs(dx), abs(dy)) < 0.85
            diag = abs(abs(dx) - abs(dy)) < 0.85

            if r >= 20.0:
                # Flush outer dark-steel expansion seam into deck
                col = pav[2] if bevel > 0 else pav[1]
            elif r >= 18.0:
                # Outer brushed-silver titanium bezel ring with 8 segment joints
                if cardinal or diag:
                    col = stl[2]
                else:
                    col = ibu[5] if bevel > 0.1 else ibu[4]
            elif r >= 16.2:
                # Outer inlaid luminous cyan orbital ring (soft walkable glow)
                col = gls[4] if bevel > 0 else gls[3]
                if abs(r - 17.1) < 0.45 and not cardinal:
                    col = tel[4] if bevel > -0.2 else gls[4]
            elif r >= 15.1:
                # Recessed titanium retaining groove
                col = stl[2]
            elif r >= 9.6:
                # Mid brushed-granite & silver sector ring with etched elliptical orbit track
                # Tilted elliptical orbit line etched across the mid-band
                ux = (dx * 0.78 - dy * 0.62) / 13.6
                uy = (dx * 0.62 + dy * 0.78) / 10.8
                on_orbit = abs(math.hypot(ux, uy) - 1.0) < 0.085
                if cardinal:
                    col = ibu[5] if bevel > 0 else ibu[4]
                elif diag:
                    col = pav[2]
                elif on_orbit:
                    col = gls[4]
                else:
                    col = con[3] if ((x // 4 + y // 4) % 2 == 0) else pav[3]
            elif r >= 7.8:
                # Inner inlaid cyan ring
                col = tel[4] if abs(r - 8.7) < 0.48 else gls[3]
            elif r >= 6.8:
                # Inner silver collar
                col = ibu[5] if bevel > 0 else stl[3]
            elif r >= 2.6:
                # Central brushed-platinum compass star field
                if cardinal:
                    col = ibu[6] if bevel > 0 else ibu[5]
                elif diag:
                    col = gls[3]
                else:
                    col = stl[3]
            else:
                # Central sapphire-cyan orbital core jewel (flush under floor glass)
                col = tel[4] if r < 1.3 else blu[3]

            c.px(x, y, col)

    # 4 orbital satellite inlay nodes along the etched elliptical track
    for nx, ny in ((14, 15), (33, 32), (32, 15), (15, 32)):
        c.rect(nx - 1, ny - 1, nx + 1, ny + 1, stl[2])
        c.px(nx, ny, tel[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w03-plz-fnt", 4, 3, "Class A", make_plz_fnt),
    ("sf-w03-plz-statue", 3, 3, "Class A", make_plz_statue),
    ("sf-w03-plz-planter", 3, 2, "Class A", make_plz_planter),
    ("sf-w03-plz-lamp", 1, 3, "Class A", make_plz_lamp),
    ("sf-w03-plz-bench", 3, 2, "Class A", make_plz_bench),
    ("sf-w03-plz-kiosk", 3, 3, "Class A", make_plz_kiosk),
    ("sf-w03-plz-info", 3, 2, "Class A", make_plz_info),
    ("sf-w03-plz-tree", 3, 4, "Class B", make_plz_tree),
    ("sf-w03-plz-bot", 1, 2, "Class A", make_plz_bot),
    ("sf-w03-plz-tile-dc", 3, 3, "Class C (decal)", make_plz_tile_dc),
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
    cell_w, cell_h = 316, 336
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "SF03 Orbital Plaza & Industry - Batch sf03_b01 Orbital City Park, Fountain & Sculptures (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 35, 48, 255),
            outline=(58, 70, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 52, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(53, 62, 80, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 78, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 78, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 48, 64, 255),
            outline=(88, 104, 130, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 23), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 168, 192, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
