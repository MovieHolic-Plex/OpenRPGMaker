#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for W01 batch w01_b05.

Slug: w01_academy_classrooms_library / Batch: w01_b05
Title: 천문탑·점성술 망원경·천구의·수정구 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked RGBA, pv=0, av=0, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane 25-45%, detailed front elevation, top-left daylight)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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
            rgb: RGBA = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden in palette: {name}"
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

    def px_under(self, x: int, y: int, col: RGBA) -> None:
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

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px_under(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_under(x, y, col)

    def ring(
        self,
        cx: float,
        cy: float,
        rx_out: float,
        ry_out: float,
        rx_in: float,
        ry_in: float,
        col: RGBA,
        y_min_clip: int | None = None,
        y_max_clip: int | None = None,
    ) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        if y_min_clip is not None:
            y_min = max(y_min, y_min_clip)
        if y_max_clip is not None:
            y_max = min(y_max, y_max_clip)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dxo = (x - cx) / max(rx_out, 0.1)
                dyo = (y - cy) / max(ry_out, 0.1)
                dxi = (x - cx) / max(rx_in, 0.1)
                dyi = (y - cy) / max(ry_in, 0.1)
                if dxo * dxo + dyo * dyo <= 1.0 and dxi * dxi + dyi * dyi > 1.0:
                    self.px(x, y, col)

    def sphere(
        self,
        cx: float,
        cy: float,
        r: float,
        tones: list[RGBA],
        outline: RGBA,
        spec: RGBA | None = None,
    ) -> None:
        """Render a crisp 3D sphere shaded under top-left daylight using locked palette tones."""
        x_min = max(0, int(cx - r - 1))
        x_max = min(self.w - 1, int(cx + r + 1))
        y_min = max(0, int(cy - r - 1))
        y_max = min(self.h - 1, int(cy + r + 1))
        lx, ly, lz = -0.52, -0.60, 0.61
        n = len(tones)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(r, 0.1)
                dy = (y - cy) / max(r, 0.1)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    dist = math.sqrt(d2)
                    if dist >= max(0.76, 1.0 - 0.95 / max(r, 1.0)):
                        self.px(x, y, outline)
                    else:
                        nz = math.sqrt(max(0.0, 1.0 - d2))
                        ndotl = dx * lx + dy * ly + nz * lz
                        t = max(0.0, min(0.999, (ndotl + 0.35) / 1.32))
                        idx = int(t * n)
                        self.px(x, y, tones[idx])
        if spec is not None and r >= 2.0:
            sx = int(round(cx - r * 0.36))
            sy = int(round(cy - r * 0.38))
            self.px(sx, sy, spec)
            if r >= 4.5:
                self.px(sx + 1, sy, spec)
                self.px(sx, sy + 1, spec)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w01-ast-telescope (3x3 = 48x48, formClass A)
# Gleaming brass refractor telescope mounted on a geared wooden tripod pointed skyward.
# ---------------------------------------------------------------------------
def make_ast_telescope() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    asp = R["asphalt"]
    pav = R["pavement"]

    # Soft bottom-right ground contact shadow under splayed tripod & tray
    c.shadow_ellipse(24.5, 42.5, 16.0, 4.2, asp[0])
    c.shadow_ellipse(24.0, 42.0, 13.5, 3.0, pav[0])

    # --- Rear-Center Tripod Leg (foreshortened in 3/4 perspective, x=23..26, y=25..40) ---
    for i, ty in enumerate(range(26, 40)):
        lx = 23 + (i // 5)
        c.px(lx, ty, dkw[1])
        c.px(lx + 1, ty, wod[2])
        c.px(lx + 2, ty, dkw[0])
    # Brass ferrule spike on rear leg
    c.rect(25, 39, 26, 40, yel[2])
    c.px(25, 39, yel[4])

    # --- 3/4 Elliptical Brass Accessory Spreader Tray (cx=23.0, cy=35.0, rx=7.8, ry=3.3) ---
    # Radial brass stretcher struts connecting legs to tray
    c.line(15, 36, 23, 35, yel[2])
    c.line(31, 36, 23, 35, yel[2])
    c.line(25, 34, 23, 35, yel[1])
    # Tray rim & sunlit 3/4 flat top dish
    c.ellipse(23.0, 35.6, 7.2, 3.0, yel[0])
    c.ellipse(23.0, 35.0, 7.0, 2.8, yel[3])
    c.ellipse(22.8, 34.8, 5.6, 2.0, yel[2])
    c.ring(23.0, 35.0, 7.0, 2.8, 5.6, 2.0, yel[4], y_max_clip=35)
    c.hline(19, 27, 37, yel[4])  # front lip gleam
    # Spare brass & steel ocular eyepieces standing upright on the tray!
    for ex in (20, 25):
        c.rect(ex, 32, ex + 1, 34, stl[1])
        c.px(ex, 32, yel[5])
        c.px(ex + 1, 32, yel[3])
        c.px(ex, 33, stl[4])

    # --- Front-Left & Front-Right Carved Mahogany Tripod Legs ---
    # Front-Left leg: (21, 25) -> (9, 44)
    steps = 20
    for s in range(steps):
        t = s / (steps - 1)
        lx = int(round(21.0 * (1 - t) + 9.5 * t))
        ly = int(round(25.0 * (1 - t) + 43.0 * t))
        c.px(lx - 1, ly, dkw[1])
        c.px(lx, ly, ced[4])      # sunlit top-left bevel
        c.px(lx + 1, ly, wod[3])  # rich mahogany core
        c.px(lx + 2, ly, dkw[2])  # inner shadow edge
        if s in (6, 13):          # brass leg clamping collars
            c.hline(lx - 1, lx + 2, ly, yel[4])
            c.px(lx + 2, ly, yel[1])
    # Pointed brass foot spike (left)
    c.rect(8, 43, 10, 44, yel[3])
    c.px(8, 43, yel[5])
    c.px(8, 45, yel[2])

    # Front-Right leg: (25, 25) -> (37, 44)
    for s in range(steps):
        t = s / (steps - 1)
        rx = int(round(25.0 * (1 - t) + 36.5 * t))
        ry = int(round(25.0 * (1 - t) + 43.0 * t))
        c.px(rx - 2, ry, dkw[1])
        c.px(rx - 1, ry, ced[3])  # lit left face
        c.px(rx, ry, wod[2])      # mid walnut
        c.px(rx + 1, ry, dkw[0])  # shaded right contour
        if s in (6, 13):
            c.hline(rx - 2, rx + 1, ry, yel[3])
            c.px(rx - 1, ry, yel[5])
    # Pointed brass foot spike (right)
    c.rect(36, 43, 38, 44, yel[2])
    c.px(36, 43, yel[4])
    c.px(38, 45, yel[1])

    # --- 3/4 Brass Azimuth Hub & Geared Equatorial Mount (x=18..33, y=17..28) ---
    # 3/4 Cylindrical tripod crown hub (visible flat elliptical top at y=22..25)
    c.ellipse(23.0, 25.2, 4.8, 2.2, yel[0])
    c.rect(19, 23, 27, 25, yel[2])
    c.vline(20, 23, 25, yel[4])
    c.vline(26, 23, 25, yel[1])
    c.ellipse(23.0, 23.0, 4.6, 2.0, yel[4])
    c.hline(21, 25, 22, yel[5])

    # Counterweight shaft & heavy cylindrical dark-steel/brass counterweight down-right (x=25..33, y=20..28)
    c.line(24, 19, 32, 27, stl[3])
    c.line(24, 20, 31, 27, stl[1])
    # Cylindrical counterweight disc centered at (29.5, 24.5)
    c.ellipse(29.5, 25.0, 3.2, 2.6, stl[1])
    c.ellipse(29.2, 24.4, 2.8, 2.2, stl[3])
    c.px(28, 23, stl[5])
    c.px(29, 23, stl[6])
    c.px(31, 25, yel[4])  # brass locking thumbscrew

    # Toothed Brass Equatorial Gear Wheel & Yoke (cx=23.5, cy=18.5, r=4.3)
    c.ellipse(23.5, 18.5, 4.4, 4.2, yel[0])
    c.ellipse(23.5, 18.5, 3.6, 3.4, yel[3])
    c.ellipse(23.5, 18.5, 2.0, 1.8, org[2])
    # Crisp cog teeth glints around gear wheel
    for gx, gy in [(20, 17), (21, 15), (23, 15), (25, 15), (26, 17), (26, 20), (22, 21)]:
        c.px(gx, gy, yel[5] if gy <= 17 else yel[4])
    # Fine slow-motion worm-gear adjustment knob on left-bottom of mount
    c.line(18, 21, 21, 20, yel[3])
    c.rect(16, 21, 17, 22, yel[4])
    c.px(16, 21, yel[5])

    # --- Main Gleaming Brass Refractor Optical Tube ((10, 23) -> (39, 6)) ---
    # Vector along barrel axis & unit normal (-ny, nx) pointing to sunlit upper-left!
    x0, y0 = 10.5, 22.8
    x1, y1 = 39.2, 6.2
    vx, vy = x1 - x0, y1 - y0
    vlen = math.hypot(vx, vy)
    ux, uy = vx / vlen, vy / vlen
    # Upper-left normal (since ux > 0, uy < 0 -> (uy, -ux) = (-, -)!)
    nx, ny = uy, -ux

    for py in range(1, 31):
        for px_i in range(4, 45):
            dx, dy = px_i - x0, py - y0
            along = dx * ux + dy * uy
            if along < -1.0 or along > vlen + 1.2:
                continue
            t = along / vlen
            perp = dx * nx + dy * ny  # >0 means upper-left sunlit side, <0 means lower-right shaded side

            # Tapered refractor profile + raised clamping rings + wide objective dew-shield
            if t < 0.13:
                rad = 2.0
                is_chrome = True
                is_ring = False
            elif t < 0.76:
                rad = 3.1 + 1.3 * ((t - 0.13) / 0.63)
                is_chrome = False
                is_ring = (0.13 <= t <= 0.17) or (0.37 <= t <= 0.42) or (0.55 <= t <= 0.60) or (0.72 <= t <= 0.76)
                if is_ring:
                    rad += 0.75
            else:
                rad = 5.1
                is_chrome = False
                is_ring = (0.95 <= t <= 1.02)
                if is_ring:
                    rad += 0.45

            if abs(perp) <= rad:
                frac = perp / max(rad, 0.5)  # +1 top-left, -1 bottom-right
                if abs(perp) >= rad - 0.9:
                    col = stl[1] if is_chrome else yel[0]
                elif is_chrome:
                    if frac > 0.3:
                        col = stl[6]
                    elif frac > -0.2:
                        col = stl[4]
                    else:
                        col = stl[2]
                else:
                    if frac > 0.55:
                        col = yel[4] if not is_ring else yel[5]
                    elif frac > 0.18:
                        col = cre[6] if is_ring else yel[5]  # gleaming brass specular stripe!
                    elif frac > -0.22:
                        col = yel[4] if is_ring else yel[3]
                    elif frac > -0.58:
                        col = org[3] if not is_ring else yel[2]
                    else:
                        col = yel[1]
                c.px(px_i, py, col)

    # --- 3/4 Foreshortened Sapphire/Cyan Objective Lens inside Upper-Right Dew-Shield ---
    # Tilted elliptical lens mouth centered at (39.5, 6.4) aligned with normal (nx, ny)
    lcx, lcy = 39.4, 6.3
    for py in range(2, 12):
        for px_i in range(36, 44):
            dx, dy = px_i - lcx, py - lcy
            u_c = (dx * ux + dy * uy) / 2.2
            n_c = (dx * nx + dy * ny) / 4.5
            d2 = u_c * u_c + n_c * n_c
            if d2 <= 1.0:
                if d2 >= 0.68:
                    c.px(px_i, py, yel[0] if n_c < 0 else yel[2])  # inner brass hood shadow bezel
                elif u_c < -0.1 and n_c > 0.15:
                    c.px(px_i, py, gls[6])  # bright multi-coated objective lens reflection!
                elif n_c > -0.1:
                    c.px(px_i, py, gls[4])
                elif u_c > 0.1:
                    c.px(px_i, py, blu[3])
                else:
                    c.px(px_i, py, gls[1])

    # --- Lower-Left Star-Diagonal Eyepiece & Knurled Brass Focusing Wheels ---
    # Knurled focusing knob pair below drawtube (x=11..13, y=24..26)
    c.rect(11, 24, 13, 26, yel[0])
    c.px(11, 24, yel[5])
    c.px(12, 25, yel[4])
    c.px(12, 26, yel[2])
    # 90-degree star diagonal housing & upright brass eyepiece ocular (x=6..10, y=18..25)
    c.rect(7, 21, 10, 24, dkw[1])
    c.rect(8, 22, 9, 23, stl[3])
    c.rect(6, 18, 9, 21, yel[0])
    c.rect(7, 19, 8, 20, yel[4])
    c.px(7, 18, yel[5])
    c.px(8, 18, gls[5])  # ocular eye-lens glint

    # --- Piggyback Brass Finder-Scope Mounted Above Main Barrel ---
    # Twin tiny brass mounting stalks rising perpendicular from clamping bands
    c.line(18, 14, 16, 11, yel[3])
    c.line(25, 10, 23, 7, yel[3])
    # Slim parallel brass finder-scope tube from (14, 13) to (26, 6)
    for s in range(15):
        t = s / 14.0
        fx = int(round(14.0 * (1 - t) + 26.0 * t))
        fy = int(round(13.0 * (1 - t) + 6.0 * t))
        c.px(fx, fy - 1, yel[0])
        c.px(fx, fy, yel[5] if 2 <= s <= 12 else yel[4])
        c.px(fx, fy + 1, yel[2])
        c.px(fx + 1, fy + 1, yel[0])
    c.px(26, 6, gls[5])  # tiny finder objective glint

    return c


# ---------------------------------------------------------------------------
# 2. wz-w01-ast-orrery (3x3 = 48x48, formClass A)
# Intricate brass clockwork solar system model with glowing miniature painted planets on circular stand.
# ---------------------------------------------------------------------------
def make_ast_orrery() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    stw = R["straw"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    blu = R["blue"]
    grn = R["green"]
    red = R["red"]
    tel = R["teal"]
    gls = R["glass"]
    pnk = R["pink"]
    nav = R["navy"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_ellipse(24.5, 42.2, 16.0, 4.6, asp[0])

    # --- 1) Circular Turned Mahogany Pedestal Base (cx=23.5, cy=39.5) ---
    # 4 Brass claw/bun feet peeking around circular plinth
    for fx, fy in [(9, 41), (17, 44), (30, 44), (38, 41)]:
        c.rect(fx, fy, fx + 2, fy + 1, yel[0])
        c.px(fx, fy, yel[5])
        c.px(fx + 1, fy, yel[3])

    # Stepped mahogany plinth rim & 3/4 top deck (rx=15.2, ry=5.0)
    c.ellipse(23.5, 40.2, 15.2, 4.8, dkw[0])
    c.ellipse(23.5, 39.5, 14.8, 4.5, wod[2])
    c.ellipse(23.5, 38.6, 14.2, 4.2, dkw[1])
    c.ellipse(23.5, 38.2, 13.6, 3.9, wod[4])
    # Top-left sunlit mahogany deck crescent + inlaid brass compass ring
    c.ellipse(22.2, 37.9, 10.5, 2.8, ced[3])
    c.ring(23.5, 38.2, 11.8, 3.3, 10.4, 2.7, yel[3])

    # --- 2) Central Brass Clockwork Gear Drum & Hand Crank (x=18..34, y=28..38) ---
    c.rect(18, 29, 29, 38, yel[0])
    c.rect(19, 30, 28, 37, dkw[0])  # recessed dark clockwork chamber
    # Visible stacked horizontal brass cogwheels & vertical steel spindle inside drum
    c.vline(23, 29, 37, stl[4])
    c.vline(24, 29, 37, stl[2])
    # Upper cogwheel inside drum (y=31..32)
    c.hline(20, 27, 31, yel[4])
    for gx in (20, 22, 24, 26):
        c.px(gx, 32, yel[5])
        c.px(gx + 1, 32, org[2])
    # Lower bevel gear inside drum (y=34..35)
    c.hline(20, 27, 35, org[3])
    for gx in (21, 23, 25, 27):
        c.px(gx, 34, yel[4])
    # Drum brass pillars (left sunlit, center-front open, right shaded) & 3/4 top drum plate
    c.vline(19, 29, 38, yel[5])
    c.vline(20, 29, 38, yel[3])
    c.vline(27, 29, 38, yel[3])
    c.vline(28, 29, 38, yel[1])
    c.ellipse(23.5, 29.0, 5.8, 2.1, yel[0])
    c.ellipse(23.5, 28.6, 5.2, 1.8, yel[4])

    # Ivory-handled brass winding crank protruding on front-right (x=29..34, y=33..36)
    c.hline(29, 32, 34, yel[4])
    c.hline(29, 32, 35, yel[1])
    c.vline(32, 33, 35, yel[4])
    c.rect(32, 32, 34, 33, cre[5])
    c.px(32, 32, cre[6])

    # 4 Curved Brass Scroll Arms rising from drum/base to support the grand ecliptic ring
    for sx0, sy0, sx1, sy1, col_hi in [
        (18, 34, 4, 21, yel[4]),
        (29, 34, 43, 21, yel[3]),
        (19, 30, 12, 12, yel[3]),
        (28, 30, 35, 12, yel[2]),
    ]:
        c.line(sx0, sy0, sx1, sy1, yel[0])
        c.line(sx0, sy0 - 1, sx1, sy1 - 1, col_hi)

    # --- 3) Grand 3/4 Horizontal Brass Zodiac Calendar Ring & Concentric Orbits (cx=23.5, cy=19.5) ---
    # 2px 3D cast-brass thickness under the outer ecliptic ring
    c.ring(23.5, 20.8, 21.2, 10.4, 17.6, 8.4, yel[0])
    c.ring(23.5, 20.2, 21.0, 10.2, 17.8, 8.5, org[2], y_min_clip=19)

    # Flat sunlit 3/4 top surface of the wide engraved brass zodiac calendar table ring
    x_min, x_max = 2, 45
    y_min, y_max = 8, 31
    for py in range(y_min, y_max + 1):
        for px_i in range(x_min, x_max + 1):
            dxo = (px_i - 23.5) / 21.0
            dyo = (py - 19.5) / 10.2
            dxi = (px_i - 23.5) / 17.8
            dyi = (py - 19.5) / 8.5
            ro2 = dxo * dxo + dyo * dyo
            ri2 = dxi * dxi + dyi * dyi
            if ro2 <= 1.0 and ri2 > 1.0:
                if ro2 >= 0.90 or ri2 <= 1.14:
                    c.px(px_i, py, yel[0] if py > 22 else yel[2])
                else:
                    ang = math.atan2(py - 19.5, px_i - 23.5)
                    deg = (math.degrees(ang) + 360.0) % 360.0
                    # 12 engraved zodiac sector ticks every 30 degrees
                    if min(deg % 30.0, 30.0 - (deg % 30.0)) < 3.2:
                        c.px(px_i, py, yel[1])
                    elif px_i + py < 41:
                        c.px(px_i, py, yel[5] if px_i < 16 and py < 19 else yel[4])
                    elif px_i < 28:
                        c.px(px_i, py, yel[3])
                    else:
                        c.px(px_i, py, stw[3])

    # 3 Concentric Elliptical Brass Wire Planetary Orbit Tracks
    for rx, ry in [(14.8, 7.1), (10.6, 5.0), (6.4, 3.0)]:
        c.ring(23.5, 19.5, rx + 0.5, ry + 0.4, rx - 0.5, ry - 0.4, yel[2], y_max_clip=19)
        c.ring(23.5, 19.5, rx + 0.5, ry + 0.4, rx - 0.5, ry - 0.4, yel[4], y_min_clip=20)

    # Central vertical brass drive column (x=23..24, y=17..28) & radial swing-arms to each planet
    c.vline(23, 17, 28, yel[4])
    c.vline(24, 17, 28, yel[1])

    planet_stalks = [
        (18, 13, 10),  # back violet planet
        (9, 17, 13),   # left azure ice giant
        (36, 17, 13),  # right ringed Saturn
        (18, 19, 17),  # inner Mercury
        (13, 24, 20),  # front-left crimson Mars
        (30, 24, 21),  # front-right Terra + Moon
    ]
    for px_s, py_arm, py_top in planet_stalks:
        c.line(23, 20, px_s, py_arm, yel[2] if py_arm < 20 else yel[3])

    # --- 4) Radiant Central Golden Sun & 6 Glowing Painted Planets ---
    # Back planet (Violet Mystic Planet at (18, 10))
    c.vline(18, 10, 13, yel[2])
    c.sphere(18.0, 9.5, 2.0, [nav[1], pnk[1], pnk[2], pnk[4]], nav[0], whi[6])

    # Outer-Left Planet (Luminous Teal/Azure Ice Giant at (9, 13))
    c.vline(9, 13, 17, yel[3])
    c.sphere(9.0, 12.5, 2.6, [tel[1], tel[2], tel[3], tel[4], gls[5]], tel[0], gls[6])

    # Outer-Right Planet (Banded Golden Ringed Saturn at (36, 13))
    c.vline(36, 13, 17, yel[3])
    # Back arc of Saturn's tilted ring
    c.line(32, 14, 40, 11, cre[4])
    c.sphere(36.0, 12.5, 2.7, [org[1], org[3], yel[3], yel[4], cre[5]], org[0], cre[6])
    # Front arc of Saturn's tilted ring crossing in front of globe!
    c.line(31, 14, 36, 14, cre[5])
    c.line(36, 13, 41, 12, cre[6])
    c.px(31, 15, yel[3])
    c.px(41, 11, yel[4])

    # Central Radiant Golden Sun (cx=23.5, cy=14.8, r=3.8)
    # Subtle golden corona rays
    for rx_ray, ry_ray in [(23, 10), (24, 10), (19, 14), (28, 14), (20, 11), (27, 11)]:
        c.px(rx_ray, ry_ray, yel[5])
    c.sphere(23.5, 14.8, 3.7, [org[2], org[3], org[4], yel[4], yel[5]], org[1], cre[6])
    c.rect(22, 13, 23, 14, cre[6])  # bright glowing solar core

    # Inner Mercury/Venus (warm ochre sphere at (18, 16.5))
    c.vline(18, 17, 19, yel[4])
    c.rect(17, 15, 19, 17, org[1])
    c.rect(17, 15, 18, 16, org[4])
    c.px(17, 15, cre[5])

    # Front-Left Crimson Mars (at (13, 20))
    c.vline(13, 20, 24, yel[4])
    c.sphere(13.0, 19.5, 2.3, [red[1], red[2], red[3], red[4], org[4]], red[0], org[5])

    # Front-Right Terra + Orbiting Silver Moon on Sub-Ring (at (30, 21))
    c.vline(30, 21, 24, yel[4])
    c.ring(30.5, 21.5, 4.6, 2.0, 3.6, 1.3, yel[3])  # miniature lunar sub-orbit ring
    c.sphere(30.0, 20.5, 2.6, [blu[1], blu[2], blu[3], blu[4], blu[5]], blu[0], whi[6])
    # Emerald green continents on Terra!
    c.px(29, 20, grn[4])
    c.px(30, 20, grn[3])
    c.px(30, 21, grn[2])
    # Tiny glowing Silver Moon at (35, 20)
    c.rect(34, 19, 35, 20, stl[2])
    c.px(34, 19, whi[6])
    c.px(35, 19, cwh[4])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w01-ast-star-globe (2x2 = 32x32, formClass A)
# Deep-indigo celestial globe etched with gold constellations set in a turned mahogany cradle.
# ---------------------------------------------------------------------------
def make_ast_star_globe() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    nav = R["navy"]
    blu = R["blue"]
    yel = R["yellow"]
    stw = R["straw"]
    cre = R["cream"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_ellipse(16.5, 28.5, 11.0, 2.6, asp[0])

    # --- 1) Turned Mahogany 4-Legged Cradle Base (y=17..29) ---
    # Rear turned legs (x=9..10, x=21..22, y=18..26)
    for lx in (9, 21):
        c.rect(lx, 18, lx + 1, 26, dkw[1])
        c.vline(lx, 19, 25, wod[2])
    # Cross-stretcher X-bars & central turned mahogany finial spire (y=22..28)
    c.line(7, 26, 24, 24, wod[2])
    c.line(7, 24, 24, 26, wod[3])
    c.rect(15, 22, 16, 28, dkw[1])
    c.vline(15, 23, 27, ced[3])
    c.px(15, 25, yel[3])  # brass center ring

    # Front turned mahogany legs (x=5..7 and x=24..26, y=18..29)
    for lx, is_left in ((5, True), (24, False)):
        c.rect(lx, 18, lx + 2, 28, dkw[0])
        c.vline(lx + 1, 19, 27, ced[4] if is_left else wod[3])
        c.px(lx + 1, 22, ced[5] if is_left else ced[3])  # turned bead highlight
        c.px(lx + 1, 25, ced[4] if is_left else wod[3])
        c.hline(lx, lx + 2, 28, yel[3] if is_left else yel[2])  # brass toe ferrule

    # Back arc of 3/4 Mahogany Horizon Cradle Ring (y <= 16)
    c.ring(15.5, 16.5, 13.4, 5.4, 10.0, 3.7, dkw[1], y_max_clip=16)
    c.ring(15.5, 16.2, 12.8, 5.0, 10.4, 3.9, wod[3], y_max_clip=16)

    # --- 2) Deep-Indigo 3D Celestial Sphere (cx=15.5, cy=13.2, r=9.2) ---
    c.sphere(
        15.5,
        13.2,
        9.2,
        [nav[1], nav[1], nav[2], nav[2], nav[3], blu[3]],
        nav[0],
        spec=None,
    )
    # Soft upper-left royal sapphire sheen (not glossy glass, rich lacquered celestial globe)
    c.rect(11, 8, 13, 10, blu[3])
    c.px(11, 8, blu[4])
    c.px(12, 8, nav[4])

    # Etched Golden Ecliptic Great Circle curving across the indigo globe
    for ex, ey in [(8, 14), (10, 13), (12, 12), (14, 12), (16, 11), (18, 11), (20, 10), (22, 10)]:
        c.px(ex, ey, stw[3] if ex % 4 == 0 else yel[2])

    # Delicate bronze constellation connecting lines & gleaming gold star points!
    c.line(11, 8, 14, 9, stw[2])
    c.line(14, 9, 15, 12, stw[2])
    c.line(17, 7, 20, 9, stw[2])
    c.line(18, 14, 21, 13, nav[4])
    for sx, sy, scol in [
        (11, 8, cre[6]),
        (14, 9, yel[5]),
        (15, 12, yel[4]),
        (10, 11, yel[4]),
        (17, 7, yel[5]),
        (20, 9, cre[6]),
        (19, 13, yel[5]),
        (21, 13, yel[4]),
        (13, 15, yel[4]),
        (17, 15, cre[5]),
    ]:
        c.px(sx, sy, scol)

    # --- 3) Engraved Brass Meridian Ring Arching Over Globe & North Pole Finial ---
    # Arching from North-West pole (12, 5) over top (16, 3) around East limb (24, 13) to South-front (17, 22)
    meridian_pts = [
        (12, 5), (13, 4), (14, 3), (15, 3), (16, 3), (17, 3), (18, 4), (19, 4),
        (20, 5), (21, 6), (22, 7), (23, 8), (23, 9), (24, 10), (24, 11), (24, 12),
        (24, 13), (24, 14), (23, 15), (23, 16),
    ]
    for mx, my in meridian_pts:
        c.px(mx, my, yel[5] if my <= 7 else (yel[4] if my <= 12 else yel[3]))
        c.px(mx + 1, my, yel[0])
    # Turned brass North-Pole axle finial visible inside upper-left 3/4 hemisphere!
    c.px(12, 6, yel[4])
    c.px(11, 4, yel[5])
    c.px(11, 3, cre[6])

    # --- 4) Front Half of 3/4 Mahogany & Parchment Horizon Cradle Ring (y >= 16) ---
    # 2px dark mahogany under-rim thickness
    c.ring(15.5, 17.8, 13.6, 5.5, 9.8, 3.6, dkw[0], y_min_clip=16)
    c.ring(15.5, 17.1, 13.4, 5.4, 10.0, 3.7, wod[2], y_min_clip=16)
    # Flat sunlit 3/4 mahogany & inlaid parchment zodiac degree ring
    for py in range(16, 23):
        for px_i in range(2, 30):
            dxo = (px_i - 15.5) / 13.2
            dyo = (py - 16.4) / 5.2
            dxi = (px_i - 15.5) / 9.8
            dyi = (py - 16.4) / 3.6
            ro2 = dxo * dxo + dyo * dyo
            ri2 = dxi * dxi + dyi * dyi
            if ro2 <= 1.0 and ri2 > 1.0:
                if ro2 >= 0.84:
                    c.px(px_i, py, ced[4] if px_i < 18 else wod[3])
                elif px_i % 3 == 0:
                    c.px(px_i, py, wod[3])  # degree tick mark
                else:
                    c.px(px_i, py, cre[4] if px_i < 20 else cre[3])  # inlaid parchment scale
    # Brass meridian notch clips at front & sides of cradle
    c.rect(3, 16, 4, 17, yel[4])
    c.rect(27, 16, 28, 17, yel[3])
    c.rect(18, 20, 19, 22, yel[4])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w01-ast-chart-table (3x2 = 48x32, formClass A)
# Wide drafting table spread with midnight-blue star charts, brass dividers, and lunar phase notes.
# ---------------------------------------------------------------------------
def make_ast_chart_table() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    nav = R["navy"]
    blu = R["blue"]
    yel = R["yellow"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(4, 45, 28, 30, asp[0])

    # --- 1) Lower Stretcher Chart-Tube Shelf & Turned Oak Legs (y=17..29) ---
    # Rear legs peeking behind
    c.rect(6, 21, 8, 27, dkw[1])
    c.rect(39, 21, 41, 27, dkw[0])

    # Lower slatted wooden storage shelf (x=6..41, y=23..26)
    c.rect(6, 23, 41, 26, dkw[1])
    c.hline(7, 40, 24, wod[3])
    c.hline(7, 40, 25, wod[2])

    # Rolled star-chart scroll tubes & leather folio stored on lower shelf!
    # Tube 1 (cream parchment scroll tied with crimson ribbon, x=9..17, y=22..24)
    c.rect(9, 22, 17, 24, cre[4])
    c.hline(9, 17, 22, cre[5])
    c.vline(13, 22, 24, red[3])
    c.px(9, 23, dkw[2])  # rolled tube hollow end
    # Tube 2 (midnight-blue chart roll, x=19..27, y=22..24)
    c.rect(19, 22, 27, 24, nav[2])
    c.hline(19, 27, 22, nav[3])
    c.vline(23, 22, 24, yel[3])
    # Leather astronomical atlas tome lying flat on right of shelf (x=30..38, y=22..24)
    c.rect(30, 22, 38, 24, R["maple"][2])
    c.hline(31, 37, 23, cre[5])  # page block edge

    # Front Turned Oak Corner Legs (x=3..6 and x=41..44, y=17..29)
    for lx, is_left in ((3, True), (41, False)):
        c.rect(lx, 17, lx + 3, 29, dkw[0])
        c.vline(lx + 1, 18, 27, ced[4] if is_left else wod[3])
        c.vline(lx + 2, 18, 27, wod[3] if is_left else wod[2])
        c.hline(lx + 1, lx + 2, 22, ced[5] if is_left else ced[3])  # turned ring
        c.hline(lx + 1, lx + 2, 28, yel[3] if is_left else yel[2])  # brass foot ferrule

    # --- 2) Carved Oak Front Drawer Apron (x=4..43, y=17..21) ---
    c.rect(4, 17, 43, 21, dkw[1])
    c.hline(4, 43, 17, dkw[0])  # 1px tabletop overhang shadow
    # Left & Right Wide Chart Drawers
    for dx0, dx1 in ((7, 22), (25, 40)):
        c.rect(dx0, 18, dx1, 20, wod[3])
        c.hline(dx0, dx1, 18, ced[3])
        # Twin gleaming brass drawer pulls
        for px_h in (dx0 + 4, dx1 - 5):
            c.hline(px_h, px_h + 1, 19, yel[5])
            c.px(px_h + 1, 19, yel[3])
    c.vline(23, 18, 20, wod[4])  # center stile

    # --- 3) Wide 3/4 Drafting Tabletop Plane (x=2..45, y=4..16 -> 13px visible top plane!) ---
    c.rect(2, 4, 45, 16, dkw[1])
    c.rect(3, 5, 44, 15, wod[4])
    c.hline(3, 44, 5, ced[4])    # sunlit rear oak rail
    c.vline(3, 5, 15, ced[4])    # sunlit left oak rail
    c.vline(44, 5, 15, wod[2])   # shaded right oak rail
    c.hline(3, 44, 16, ced[5])   # crisp sunlit 3/4 front beveled edge!
    # Smooth recessed walnut drafting surface
    c.rect(5, 6, 42, 14, wod[3])

    # --- 4) Midnight-Blue Star Chart, Brass Dividers, Quill & Lunar Phase Notes ---
    # A) Unrolled Midnight-Blue Celestial Star Chart (x=11..32, y=5..15)
    # Rolled scroll curls on left (x=11..12) and right (x=31..32)
    c.rect(11, 5, 32, 15, nav[0])
    c.rect(13, 6, 30, 14, nav[1])
    c.vline(11, 6, 14, nav[3])
    c.vline(12, 6, 14, cre[3])
    c.vline(31, 6, 14, nav[2])
    c.vline(32, 6, 14, nav[3])
    # Fine cream-gold border line & golden zodiac astrolabe wheel inside chart
    c.frame(14, 7, 29, 13, nav[3])
    c.ring(21.5, 10.0, 5.8, 2.8, 4.5, 1.9, yel[3])
    c.hline(16, 27, 10, nav[3])  # celestial equator axis
    c.vline(21, 8, 12, nav[3])
    # Glowing gold & white constellation stars plotted on chart!
    for sx, sy, sc in [
        (16, 8, yel[5]), (18, 9, whi[6]), (20, 8, yel[4]), (23, 9, cre[6]),
        (25, 8, yel[5]), (27, 11, whi[6]), (22, 11, yel[5]), (17, 12, cre[5]),
        (24, 12, yel[4]),
    ]:
        c.px(sx, sy, sc)
    c.line(16, 8, 18, 9, blu[4])
    c.line(23, 9, 25, 8, blu[4])
    # Miniature brass corner weights pinning the star chart down
    c.px(14, 7, yel[5])
    c.px(29, 13, yel[4])

    # B) Gleaming Brass Drafting Dividers / Compass & Scale Bar on Left (x=5..10, y=7..14)
    c.px(7, 7, yel[5])           # compass hinge head
    c.px(8, 7, yel[3])
    c.line(7, 8, 5, 12, yel[4])  # left brass compass leg
    c.line(8, 8, 9, 12, yel[3])  # right brass compass leg
    c.px(5, 13, stl[5])          # steel needle tip
    c.px(9, 13, stl[5])
    # Notched brass straightedge ruler at y=14, x=5..10
    c.hline(5, 10, 14, yel[4])
    c.px(6, 14, yel[2])
    c.px(8, 14, yel[2])

    # C) Cream Parchment Lunar Phase Notes on Right (x=34..42, y=8..14)
    c.rect(34, 8, 42, 14, cre[2])
    c.rect(34, 8, 41, 13, cre[5])
    c.hline(34, 41, 8, cre[6])
    # 4 miniature moon-phase diagrams across top of note sheet (y=9..10)
    c.px(35, 9, nav[1])   # new moon
    c.px(37, 9, yel[5])   # waxing crescent
    c.px(37, 10, nav[2])
    c.rect(39, 9, 39, 10, yel[5])  # full moon
    c.px(41, 10, yel[4])  # waning
    # Neat ink note lines below moon phases
    c.hline(35, 40, 11, wod[2])
    c.hline(35, 39, 12, nav[2])

    # D) Brass Inkwell & White Feather Quill at Rear-Right Corner (x=37..43, y=2..7)
    c.rect(37, 5, 39, 7, yel[0])
    c.rect(37, 5, 38, 6, yel[4])
    c.px(38, 5, nav[0])  # dark ink opening
    # Angled white feather quill rising from inkpot to (43, 2)
    c.line(39, 5, 43, 2, whi[6])
    c.line(40, 5, 43, 3, cwh[4])
    c.px(42, 2, whi[6])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w01-ast-crystal-tbl (2x2 = 32x32, formClass A)
# Round purple-draped parlor table crowned by a glowing crystal ball on a silver claw stand.
# ---------------------------------------------------------------------------
def make_ast_crystal_tbl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    pnk = R["pink"]
    rft = R["rooftile"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    yel = R["yellow"]
    org = R["orange"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.shadow_ellipse(16.5, 28.0, 11.5, 3.0, asp[0])

    # --- 1) Carved Dark-Wood Tripod Claw Feet Peeking Beneath Tablecloth (y=24..29) ---
    for fx0, fy0, is_center in [(6, 26, False), (15, 27, True), (23, 26, False)]:
        c.rect(fx0, fy0, fx0 + 2, fy0 + 2, dkw[0])
        c.px(fx0, fy0 + 1, ced[3] if not is_center else wod[4])
        c.px(fx0 + 1, fy0 + 1, wod[3])

    # --- 2) Draped Royal-Purple / Amethyst Velvet Tablecloth Skirt (x=3..28, y=15..26) ---
    for px_i in range(3, 29):
        dx = (px_i - 15.5) / 13.0
        if abs(dx) > 1.0:
            continue
        # Curved front hem + gentle 3-scallop drape wave
        base_hem = int(round(25.2 - 3.2 * (dx * dx) + 0.8 * math.cos(dx * math.pi * 3.0)))
        top_y = 15
        # Pleat fold shading (top-left lit amethyst folds vs deep royal-plum creases)
        fold = (px_i - 3) % 4
        if px_i == 3 or px_i == 28:
            col_body = ink[0]
        elif fold == 0:
            col_body = pnk[2] if px_i < 17 else pnk[1]  # sunlit amethyst ridge
        elif fold == 1:
            col_body = pnk[1] if px_i < 20 else rft[1]  # rich plum midtone
        elif fold == 2:
            col_body = rft[1] if px_i < 16 else ink[2]
        else:
            col_body = ink[1]  # deep velvet pleat shadow

        for py in range(top_y, base_hem + 1):
            if py == base_hem:
                c.px(px_i, py, ink[0])
            elif py == base_hem - 1:
                c.px(px_i, py, yel[4] if fold in (0, 1) else yel[2])  # golden embroidered border!
            else:
                c.px(px_i, py, col_body)

    # Dangling golden silk tassels along scalloped hem peaks
    for tx, ty in [(5, 23), (10, 26), (16, 26), (21, 26), (26, 23)]:
        c.px(tx, ty, yel[5])
        c.px(tx, ty + 1, org[3])

    # --- 3) 3/4 Elliptical Royal-Purple Velvet Tabletop (cx=15.5, cy=15.2, rx=12.6, ry=5.2) ---
    c.ellipse(15.5, 15.2, 12.6, 5.2, ink[0])
    c.ellipse(15.5, 15.2, 11.8, 4.6, rft[1])
    c.ellipse(14.5, 14.8, 9.5, 3.6, pnk[1])
    c.ellipse(13.2, 14.2, 5.8, 2.2, pnk[2])  # top-left plush velvet sheen
    # Golden embroidered arcane ring inlaid on velvet tabletop
    c.ring(15.5, 15.2, 10.6, 4.1, 9.4, 3.4, yel[3], y_max_clip=15)
    c.ring(15.5, 15.2, 10.6, 4.1, 9.4, 3.4, yel[4], y_min_clip=16)

    # Mystical lavender-azure glow cast onto the tabletop directly beneath the crystal ball!
    c.ellipse(15.5, 15.0, 5.8, 2.2, nav[3])
    c.ellipse(15.5, 14.8, 4.0, 1.5, nav[4])

    # --- 4) Ornate Silver Dragon-Claw Stand (x=10..21, y=11..16) ---
    c.ellipse(15.5, 15.0, 4.6, 1.8, stl[1])
    c.ring(15.5, 14.8, 4.2, 1.5, 2.6, 0.8, stl[5])

    # --- 5) Luminous Glowing Amethyst & Arcane Crystal Ball (cx=15.5, cy=8.5, r=5.8) ---
    cx, cy, r = 15.5, 8.4, 5.8
    for py in range(2, 15):
        for px_i in range(9, 23):
            dx = (px_i - cx) / r
            dy = (py - cy) / r
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                dist = math.sqrt(d2)
                if dist >= 0.84:
                    # Soft magical indigo-amethyst glass refraction rim (never pure black!)
                    c.px(px_i, py, nav[1] if (dx + dy) > 0 else nav[2])
                elif dist >= 0.65:
                    c.px(px_i, py, pnk[2] if (dx - dy) > 0.2 else blu[3])
                else:
                    # Swirling inner amethyst & cyan nebula mist + radiant arcane core
                    swirl = math.sin(dx * 3.4 + dy * 2.6)
                    if dist < 0.26:
                        c.px(px_i, py, whi[6])
                    elif dist < 0.44:
                        c.px(px_i, py, cwh[5] if swirl >= 0 else gls[6])
                    elif swirl > 0.25:
                        c.px(px_i, py, pnk[4])  # luminous orchid-amethyst wisp
                    elif swirl < -0.25:
                        c.px(px_i, py, gls[5])  # cyan ethereal mist
                    else:
                        c.px(px_i, py, nav[5])  # soft periwinkle aura

    # Crisp 2x2 top-left curved glass window highlight + bottom-right internal caustic glint
    c.rect(12, 5, 13, 6, whi[6])
    c.px(14, 5, cwh[5])
    c.px(18, 11, pnk[5])
    c.px(17, 12, gls[6])

    # 3 Curved gleaming silver claws embracing the lower hemisphere of the crystal orb
    for clx, dir_x in [(10, 1), (15, 0), (21, -1)]:
        c.px(clx, 14, stl[2])
        c.px(clx, 13, stl[5])
        c.px(clx + dir_x, 12, whi[6] if clx <= 15 else stl[4])
        if clx == 15:
            c.px(16, 14, stl[3])
            c.px(16, 13, stl[5])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w01-ast-tea-divine (2x2 = 32x32, formClass A)
# Low velvet-covered table with floral porcelain teapot, teacups, incense burner, and tarot deck.
# ---------------------------------------------------------------------------
def make_ast_tea_divine() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    mpl = R["maple"]
    red = R["red"]
    pnk = R["pink"]
    yel = R["yellow"]
    org = R["orange"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    whi = R["white"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    blu = R["blue"]
    nav = R["navy"]
    grn = R["green"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(4, 29, 28, 30, asp[0])

    # --- 1) Low Carved Cabriole Walnut Table Legs & Frame (x=2..29, y=9..29) ---
    # Rear legs peeking at y=24..27
    c.rect(6, 24, 7, 27, dkw[1])
    c.rect(24, 24, 25, 27, dkw[0])
    # Front carved cabriole legs (x=3..5 and x=26..28, y=21..29)
    for lx, is_left in ((3, True), (26, False)):
        c.rect(lx, 21, lx + 2, 28, dkw[0])
        c.vline(lx + 1, 22, 27, ced[4] if is_left else wod[3])
        c.px(lx + (0 if is_left else 2), 28, wod[3])  # curved foot pad
        c.px(lx + 1, 29, dkw[1])

    # Carved dark-wood lower apron bar (x=5..26, y=22..23)
    c.rect(5, 22, 26, 23, dkw[1])
    c.hline(6, 25, 22, wod[3])

    # --- 2) Plush Burgundy-Velvet Covered 3/4 Tabletop & Tassel Overhang (x=2..29, y=9..23) ---
    # 3/4 Velvet Tabletop (y=9..19 -> 11px deep visible top plane!)
    c.rect(2, 9, 29, 21, mpl[0])
    c.rect(3, 10, 28, 19, mpl[2])
    c.rect(3, 10, 22, 16, mpl[3])  # sunlit crimson-burgundy velvet
    c.hline(4, 20, 10, red[3])     # rear-left velvet sheen
    # Gold-embroidered inner border frame on tabletop
    c.frame(4, 11, 27, 18, yel[3])
    c.hline(4, 27, 19, red[4])     # crisp front table edge highlight

    # Scalloped burgundy velvet front skirt & diamond brocade point + gold tassels (y=20..24)
    c.hline(3, 28, 20, mpl[1])
    c.hline(4, 27, 21, yel[3])     # golden trim along front skirt
    # Center triangular velvet runner point dropping to y=24
    c.rect(13, 20, 18, 22, mpl[2])
    c.hline(14, 17, 23, yel[4])
    c.hline(15, 16, 24, org[4])    # central gold tassel
    # Corner gold tassels
    for tx in (3, 28):
        c.px(tx, 21, yel[5])
        c.px(tx, 22, org[3])

    # --- 3) Divination Props on 3/4 Tabletop ---
    # A) Floral Porcelain Teapot (x=4..14, y=5..14)
    # Curved pouring spout (left, x=4..6, y=9..11) & handle (right, x=13..14, y=8..12)
    c.px(4, 9, cwh[1])
    c.px(5, 9, whi[6])
    c.px(5, 10, cwh[4])
    c.px(6, 10, whi[5])
    c.vline(14, 9, 11, cwh[1])
    c.px(13, 8, whi[5])
    c.px(13, 11, cwh[3])
    # Plump rounded porcelain teapot belly (cx=9.5, cy=10.5, rx=3.8, ry=3.6)
    c.sphere(9.5, 10.5, 3.8, [cwh[2], cwh[3], cwh[4], whi[5], whi[6]], cwh[0], whi[6])
    # Hand-painted floral motif on porcelain belly (rose & cobalt leaf)
    c.px(9, 10, pnk[3])
    c.px(10, 10, pnk[4])
    c.px(8, 11, grn[3])
    c.px(11, 11, blu[4])
    # Domed lid & golden finial knob at top (y=5..7)
    c.hline(8, 11, 7, whi[6])
    c.hline(8, 11, 8, yel[3])  # gold rim band
    c.rect(9, 5, 10, 6, yel[5])
    c.px(10, 6, yel[3])

    # B) Two Tessomancy Teacups on Saucers showing Dark Tea-Leaf Omen Dregs inside!
    # Cup 1 (front-left: x=7..12, y=15..18) & Cup 2 (mid-center: x=14..18, y=12..15)
    for cx0, cy0 in ((7, 15), (14, 12)):
        # White saucer
        c.rect(cx0, cy0 + 1, cx0 + 4, cy0 + 2, cwh[1])
        c.hline(cx0 + 1, cx0 + 3, cy0 + 2, whi[5])
        # Open 3/4 porcelain cup rim
        c.rect(cx0 + 1, cy0, cx0 + 3, cy0 + 1, whi[6])
        # Tea-leaf omen dregs visible inside cup bowl!
        c.px(cx0 + 2, cy0, dkw[2])
        c.px(cx0 + 1, cy0 + 1, cre[5])
        c.px(cx0 + 3, cy0 + 1, cwh[3])

    # C) Small Brass Incense Burner (x=22..26, y=7..11) + Lavender Smoke Wisp (y=2..6)
    c.rect(22, 8, 26, 11, yel[0])
    c.rect(23, 9, 25, 10, yel[4])
    c.px(23, 8, yel[5])
    c.px(24, 8, org[4])  # glowing ember opening in pierced lid
    c.px(25, 8, yel[3])
    # Gentle curling pale lavender smoke wisp rising above burner (binary alpha!)
    for sx, sy, sc in [
        (24, 6, nav[5]), (23, 5, cwh[4]), (24, 5, whi[5]),
        (24, 4, pnk[5]), (25, 4, nav[5]),
        (23, 3, cwh[4]), (24, 3, whi[4]), (23, 2, nav[5]),
    ]:
        c.px(sx, sy, sc)

    # D) Gilded Tarot Deck & Laid-Out Divination Cards (x=18..26, y=13..17)
    # Stacked tarot deck on right (x=23..26, y=13..16)
    c.rect(23, 13, 26, 16, nav[0])
    c.rect(23, 13, 25, 15, nav[2])
    c.px(24, 14, yel[5])           # gold star emblem on tarot card back
    c.hline(23, 25, 16, yel[4])    # gilded card deck edge!
    c.vline(26, 13, 16, yel[3])
    # Two face-up miniature arcana cards spread at x=18..22, y=14..17
    c.rect(18, 14, 19, 17, cre[5])
    c.px(18, 14, cre[6])
    c.px(19, 15, red[4])           # The Sun card icon
    c.rect(20, 14, 21, 17, cre[5])
    c.px(20, 15, blu[4])           # The Star / Moon card icon
    c.px(21, 16, yel[4])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w01-ast-astrolabe (2x3 = 32x48, formClass A)
# Standing ornate brass astronomical disc engraved with zodiac rings on a stone plinth.
# ---------------------------------------------------------------------------
def make_ast_astrolabe() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    stw = R["straw"]
    nav = R["navy"]
    til = R["tile"]
    red = R["red"]
    pnk = R["pink"]
    stn = R["stone"]
    con = R["concrete"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(6, 28, 44, 46, asp[0])

    # --- 1) Carved Gothic Limestone Plinth (x=4..27, y=28..45) ---
    # Stepped wider stone footing (x=4..27, y=41..45)
    c.rect(4, 41, 27, 45, stn[0])
    c.rect(5, 41, 26, 42, stn[5])  # 2px 3/4 stone base bevel
    c.hline(5, 26, 42, stn[6])
    c.rect(5, 43, 26, 44, stn[3])
    c.vline(15, 42, 44, stn[1])    # block mortar joint

    # Carved vertical stone pedestal body (x=6..25, y=34..40)
    c.rect(6, 34, 25, 40, stn[0])
    c.rect(7, 35, 24, 40, stn[3])
    c.vline(7, 35, 40, stn[5])     # sunlit left corner pilaster
    c.vline(24, 35, 40, stn[2])    # shaded right corner pilaster
    # Twin recessed gothic arch panels carved into front of plinth
    for px0, px1 in ((9, 14), (17, 22)):
        c.rect(px0, 36, px1, 39, con[1])
        c.rect(px0 + 1, 36, px1 - 1, 38, con[2])
        c.hline(px0 + 1, px1 - 1, 39, stn[5])  # sunlit recessed stone sill

    # Deep 3/4 Flat Stone Plinth Top Cap (x=5..26, y=28..34 -> 7px visible 3/4 top surface!)
    c.rect(5, 28, 26, 34, stn[0])
    c.rect(6, 29, 25, 32, stn[5])
    c.hline(6, 25, 29, stn[4])
    c.px(9, 30, con[4])
    c.px(21, 31, con[4])
    c.hline(6, 25, 33, stn[6])     # crisp sunlit front top edge of stone plinth!
    c.hline(6, 25, 34, stn[1])     # 1px plinth cap overhang shadow

    # --- 2) Heavy Brass Cradle Yoke & Base Plate Mounted on Stone Top (x=8..23, y=24..31) ---
    c.ellipse(15.5, 30.5, 6.2, 2.0, yel[0])
    c.ellipse(15.5, 30.2, 5.4, 1.5, yel[4])
    # Scrolled brass side brackets gripping the bottom of the monumental disc
    for bx0, bx1, is_left in ((9, 12, True), (19, 22, False)):
        c.rect(bx0, 26, bx1, 30, yel[0])
        c.rect(bx0 + 1, 26, bx1 - 1, 29, yel[4] if is_left else yel[3])
        c.px(bx0 if is_left else bx1, 25, yel[5] if is_left else yel[3])

    # --- 3) Monumental Standing Brass Astronomical Astrolabe Disc (cx=15.5, cy=15.5, r=11.0) ---
    # Ornate top crown throne (kursi) & circular suspension ring (x=12..19, y=1..5)
    c.ring(15.5, 2.5, 2.2, 1.8, 0.9, 0.7, yel[4])
    c.px(14, 1, yel[5])
    c.rect(12, 4, 19, 5, yel[0])
    c.hline(13, 18, 4, yel[5])

    # 2px 3D cast-brass right/bottom rim depth so disc reads as heavy solid brass
    c.ellipse(16.8, 16.2, 11.0, 10.8, yel[0])
    c.ellipse(16.2, 15.8, 10.6, 10.4, org[2])

    # Main Front Face of Astrolabe: Outer Engraved Zodiac Ring + Recessed Indigo Tympan Plate
    cx, cy, r_out, r_in = 15.2, 15.4, 10.8, 7.8
    for py in range(4, 27):
        for px_i in range(4, 27):
            dx = (px_i - cx) / r_out
            dy = (py - cy) / r_out
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                ri2 = ((px_i - cx) / r_in) ** 2 + ((py - cy) / r_in) ** 2
                if d2 >= 0.87:
                    c.px(px_i, py, yel[0])
                elif ri2 > 1.0:
                    # Wide engraved brass zodiac ring with 12 radial degree divisions!
                    ang = (math.degrees(math.atan2(py - cy, px_i - cx)) + 360.0) % 360.0
                    if min(ang % 30.0, 30.0 - (ang % 30.0)) < 4.5:
                        c.px(px_i, py, yel[1])  # engraved radial zodiac division
                    elif min((ang - 15.0) % 30.0, 30.0 - ((ang - 15.0) % 30.0)) < 4.0 and 1.15 < ri2 < 1.55:
                        c.px(px_i, py, cre[6] if (px_i + py) < 30 else yel[5])  # bright zodiac glyph!
                    elif (px_i + py) < 28:
                        c.px(px_i, py, yel[5] if (px_i + py) < 23 else yel[4])
                    elif (px_i + py) < 34:
                        c.px(px_i, py, yel[3])
                    else:
                        c.px(px_i, py, stw[2])
                else:
                    # Recessed deep midnight-blue & teal engraved climate tympan plate
                    if ri2 >= 0.84:
                        c.px(px_i, py, yel[1])
                    elif (px_i + py) % 5 == 0 and ri2 < 0.72:
                        c.px(px_i, py, til[2])  # delicate engraved altitude/azimuth arcs
                    else:
                        c.px(px_i, py, nav[2] if (px_i + py) < 29 else nav[1])

    # Pierced Golden Brass Rete (off-center ecliptic ring & star-pointer hooks over the indigo plate!)
    c.ring(16.2, 13.8, 5.0, 4.8, 3.6, 3.4, yel[4])
    c.ring(16.2, 13.8, 5.0, 4.8, 3.6, 3.4, yel[5], y_max_clip=13)
    # Curved golden star-pointer hooks inside pierced rete
    for hx, hy, hc in [
        (11, 13, yel[5]), (12, 12, yel[4]), (12, 17, yel[4]), (13, 18, yel[3]),
        (18, 19, yel[4]), (17, 11, cre[6]), (15, 16, yel[4]),
    ]:
        c.px(hx, hy, hc)

    # Diagonal Rotating Brass Alidade (Sighting Rule Bar) & Central Ruby-Gold Pivot Pin
    c.line(8, 21, 22, 10, yel[4])
    c.line(9, 21, 22, 11, yel[1])
    c.px(9, 20, yel[5])
    c.px(21, 10, yel[5])
    # Central ruby & gold axle cabochon at (15, 15)
    c.rect(14, 15, 16, 16, yel[5])
    c.px(15, 15, red[4])
    c.px(14, 15, pnk[4])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w01-ast-incense-std (1x2 = 16x32, formClass A)
# Tall slender brass censer tripod gently puffing pale lavender aromatic incense smoke.
# ---------------------------------------------------------------------------
def make_ast_incense_std() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    cre = R["cream"]
    dkw = R["darkwood"]
    nav = R["navy"]
    whi = R["white"]
    cwh = R["coolwhite"]
    pnk = R["pink"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.shadow_ellipse(8.5, 29.0, 5.5, 1.8, asp[0])

    # --- 1) Graceful Splayed Brass Tripod Scroll Legs (x=2..13, y=23..29) ---
    # Rear foreshortened foot
    c.rect(7, 25, 8, 27, yel[1])
    # Stretcher ring at y=26
    c.hline(5, 10, 26, yel[2])
    # Left curved scroll leg ((6, 23) -> (2, 29))
    for lx, ly, lc in [
        (6, 24, yel[4]), (5, 25, yel[5]), (4, 26, yel[4]), (3, 27, yel[4]),
        (2, 28, yel[5]), (3, 29, yel[3]),
    ]:
        c.px(lx, ly, lc)
        c.px_under(lx + 1, ly, yel[0])
        c.px_under(lx, ly + 1, yel[0])
    # Right curved scroll leg ((9, 23) -> (13, 29))
    for rx, ry, rc in [
        (9, 24, yel[3]), (10, 25, yel[3]), (11, 26, yel[3]), (12, 27, yel[2]),
        (13, 28, yel[3]), (12, 29, yel[2]),
    ]:
        c.px(rx, ry, rc)
        c.px_under(rx - 1, ry, yel[0])
        c.px_under(rx, ry + 1, yel[0])

    # --- 2) Tall Slender Turned Brass Stem with Knop Collars (x=5..10, y=16..24) ---
    for py in range(16, 25):
        c.px(6, py, yel[1])
        c.px(7, py, yel[5])  # gleaming left-front vertical brass highlight
        c.px(8, py, yel[3])
        c.px(9, py, yel[0])
    # Two decorative turned brass knop rings at y=18 and y=22
    for ky in (18, 22):
        c.px(5, ky, yel[1])
        c.px(6, ky, yel[5])
        c.px(7, ky, cre[6])
        c.px(8, ky, yel[4])
        c.px(9, ky, yel[2])
        c.px(10, ky, yel[0])

    # --- 3) 3/4 Brass Ash-Catcher Petal Dish & Pierced Domed Censer Bowl (x=2..13, y=9..16) ---
    # 3/4 Wide brass saucer rim & bowl belly (y=13..16)
    c.rect(4, 15, 11, 16, yel[0])
    c.hline(5, 10, 15, org[3])
    c.px(5, 15, yel[4])
    # Sunlit 3/4 elliptical brass dish rim (x=2..13, y=13..14)
    c.hline(3, 12, 13, yel[4])
    c.hline(2, 13, 14, yel[0])
    c.hline(3, 12, 14, yel[3])
    c.px(3, 13, yel[5])
    c.px(4, 13, cre[6])
    c.px(2, 13, yel[4])   # tiny left hanging ring ear
    c.px(13, 13, yel[2])  # tiny right hanging ring ear

    # Pierced Domed Brass Censer Lid glowing with warm incense embers (x=4..11, y=9..12)
    c.rect(4, 11, 11, 12, yel[0])
    c.rect(5, 10, 10, 12, yel[3])
    c.px(5, 10, yel[5])
    c.px(6, 10, yel[5])
    c.px(5, 11, yel[4])
    # Pierced lattice slots revealing glowing embers inside censer
    c.px(6, 11, org[4])
    c.px(7, 12, dkw[1])
    c.px(8, 11, red[4])
    c.px(9, 12, org[3])
    # Top lotus finial tip at y=9
    c.px(7, 9, cre[6])
    c.px(8, 9, yel[4])

    # --- 4) Gently Puffing Pale Lavender Aromatic Incense Smoke (y=1..8, binary alpha!) ---
    # Lower wisp emerging from censer dome (y=7..8)
    c.rect(7, 7, 8, 8, nav[5])
    c.px(7, 7, whi[3])

    # Mid-left aromatic puff cluster (x=5..8, y=5..6)
    c.rect(5, 5, 8, 6, whi[2])
    c.px(5, 5, whi[4])
    c.px(6, 5, pnk[5])
    c.px(8, 6, nav[5])
    c.px(4, 6, nav[5])

    # Upper-right billowing lavender puff cluster (x=7..11, y=3..4)
    c.rect(7, 3, 10, 4, whi[2])
    c.px(8, 3, whi[5])
    c.px(9, 3, pnk[5])
    c.px(7, 4, cwh[4])
    c.px(11, 4, nav[5])
    c.px(10, 2, whi[3])

    # Delicate top-most dispersing wisp (x=6..9, y=1..2)
    c.px(7, 2, cwh[4])
    c.px(8, 2, whi[4])
    c.px(6, 1, nav[5])
    c.px(7, 1, whi[3])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w01-ast-zodiac-rug (3x3 = 48x48, formClass C, decal=True)
# Walkable midnight-blue circular rug woven with golden sun, moon, and zodiac ring.
# ---------------------------------------------------------------------------
def make_ast_zodiac_rug() -> Canvas:
    c = Canvas(3, 3)  # 48x48, flat ground decal (NO drop shadow!)
    nav = R["navy"]
    ink = R["ink"]
    mpl = R["maple"]
    yel = R["yellow"]
    stw = R["straw"]
    cre = R["cream"]
    org = R["orange"]

    cx, cy = 23.5, 23.5
    rx, ry = 21.0, 20.2  # flush circular walkable floor carpet

    # --- 1) Base Woven Circular Carpet Zones ---
    for py in range(1, 47):
        for px_i in range(1, 47):
            dx = (px_i - cx) / rx
            dy = (py - cy) / ry
            r_norm = math.hypot(dx, dy)
            if r_norm > 1.0:
                continue

            weave = (px_i + py * 2) % 3 == 0  # subtle woven wool weft texture (calm walkable contrast)

            if r_norm >= 0.95:
                # Dark midnight-blue bound wool outer selvage
                c.px(px_i, py, nav[0] if not weave else ink[1])
            elif r_norm >= 0.90:
                # Outer woven golden cord ring
                c.px(px_i, py, yel[3] if not weave else stw[3])
            elif r_norm >= 0.81:
                # Deep plum-burgundy astral border band
                c.px(px_i, py, mpl[1] if not weave else ink[2])
            elif r_norm >= 0.76:
                # Middle golden zodiac outer frame ring
                c.px(px_i, py, stw[4] if not weave else yel[3])
            elif r_norm >= 0.49:
                # Wide 12-sector midnight-blue Zodiac Wheel band
                ang = (math.degrees(math.atan2(dy, dx)) + 360.0) % 360.0
                if min(ang % 30.0, 30.0 - (ang % 30.0)) < 2.6:
                    c.px(px_i, py, stw[2])  # 12 radial golden divider threads
                else:
                    c.px(px_i, py, nav[1] if (py % 2 == 0 or not weave) else ink[1])
            elif r_norm >= 0.44:
                # Inner golden medallion ring
                c.px(px_i, py, yel[3] if not weave else stw[3])
            else:
                # Central royal-indigo celestial medallion field
                c.px(px_i, py, nav[2] if not weave else nav[1])

    # --- 2) Woven Golden Tassel Fringe Ticks Around Perimeter (28 tufts) ---
    for k in range(28):
        ang = k * (2.0 * math.pi / 28.0)
        fx = int(round(cx + (rx + 0.9) * math.cos(ang)))
        fy = int(round(cy + (ry + 0.9) * math.sin(ang)))
        c.px_under(fx, fy, stw[3] if k % 2 == 0 else stw[4])

    # --- 3) 8 Cardinal & Intercardinal Golden Star Diamonds in Outer Burgundy Band ---
    for k in range(8):
        ang = k * (math.pi / 4.0)
        bx = int(round(cx + rx * 0.855 * math.cos(ang)))
        by = int(round(cy + ry * 0.855 * math.sin(ang)))
        c.px(bx, by, yel[4])

    # --- 4) 12 Distinct Woven Golden Zodiac Glyphs in the 12 Sectors (r ~ 0.63) ---
    zodiac_patterns = [
        [(-1, -1), (1, -1), (0, 0), (0, 1)],            # Aries horns
        [(-1, -1), (1, -1), (-1, 0), (0, 1), (1, 0)],   # Taurus bull
        [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)],  # Gemini pillars
        [(-1, 0), (0, -1), (1, 0), (0, 1)],             # Cancer
        [(-1, 1), (-1, 0), (0, -1), (1, 0)],            # Leo arc
        [(-1, -1), (0, 0), (1, -1), (0, 1)],            # Virgo
        [(-1, 0), (0, -1), (1, 0), (-1, 1), (1, 1)],    # Libra scales
        [(-1, -1), (-1, 0), (0, 0), (1, 0), (1, 1)],    # Scorpio
        [(-1, 1), (0, 0), (1, -1), (0, -1), (1, 0)],    # Sagittarius arrow
        [(-1, -1), (0, 0), (1, 0), (0, 1)],             # Capricorn
        [(-1, 0), (0, -1), (1, 0), (0, 1), (-1, 1)],    # Aquarius waves
        [(-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1)],   # Pisces
    ]
    for s_idx in range(12):
        ang = math.radians(s_idx * 30.0 + 15.0)
        zx = int(round(cx + rx * 0.625 * math.cos(ang)))
        zy = int(round(cy + ry * 0.625 * math.sin(ang)))
        for idx_p, (ox, oy) in enumerate(zodiac_patterns[s_idx]):
            c.px(zx + ox, zy + oy, yel[4] if idx_p % 2 == 0 else cre[4])

    # --- 5) Central Medallion: Intertwined Radiant Golden Sun & Silver-Cream Crescent Moon ---
    # Radiant Golden Sun on left-center (cx=20.8, cy=23.5, r=3.8)
    sun_cx, sun_cy = 21.0, 23.5
    # 8 woven golden sun rays
    for rx_r, ry_r in [
        (21, 18), (21, 29), (16, 23), (16, 24),
        (17, 19), (17, 28), (24, 19), (24, 28),
    ]:
        c.px(rx_r, ry_r, yel[3])
    for py in range(19, 29):
        for px_i in range(17, 26):
            d2 = (px_i - sun_cx) ** 2 + (py - sun_cy) ** 2
            if d2 <= 13.5:
                if d2 <= 3.5:
                    c.px(px_i, py, yel[5])
                elif d2 <= 8.5:
                    c.px(px_i, py, yel[4])
                else:
                    c.px(px_i, py, org[3])

    # Graceful Overlapping Silver-Cream Crescent Moon on right-center (cx=26.2, cy=23.5)
    for py in range(18, 30):
        for px_i in range(22, 32):
            d_outer = (px_i - 25.8) ** 2 + (py - 23.5) ** 2
            d_cut = (px_i - 23.6) ** 2 + (py - 23.2) ** 2
            if d_outer <= 26.0 and d_cut > 15.5:
                c.px(px_i, py, cre[5] if (px_i + py) % 2 == 0 else cre[4])

    # Woven twinkling stars around sun & moon inside medallion
    for sx, sy in [(23, 16), (24, 31), (16, 21), (17, 26)]:
        c.px(sx, sy, cre[5])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w01-ast-moon-clock (2x3 = 32x48, formClass A)
# Tall dark-wood astronomical grandfather clock showing moon phases and golden pendulum.
# ---------------------------------------------------------------------------
def make_ast_moon_clock() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    whi = R["white"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(7, 28, 44, 46, asp[0])

    # --- 1) 3/4 Top Hood Roof Slab & 3 Turned Brass Spire Finials (y=1..10) ---
    # Deep 3/4 wooden hood top surface (x=6..25, y=4..9 -> 6px visible top roof plane!)
    c.rect(6, 4, 25, 10, dkw[0])
    c.rect(7, 5, 24, 8, wod[4])
    c.hline(7, 24, 5, ced[3])
    c.rect(7, 6, 17, 8, ced[4])   # sunlit top-left hood roof plane
    c.hline(6, 25, 9, ced[5])     # crisp sunlit front cornice molding edge!

    # Raised arched astronomical pediment crest at front of hood (x=11..20, y=5..8)
    c.rect(11, 6, 20, 8, dkw[1])
    c.rect(12, 7, 19, 8, wod[3])
    c.hline(13, 18, 6, ced[4])
    c.hline(14, 17, 7, yel[4])    # inlaid golden scroll crest

    # 3 Turned Brass Spire Finials crowning corners & center peak!
    for fx, fy_top in [(7, 2), (15, 1), (24, 2)]:
        c.vline(fx, fy_top, 4, yel[4] if fx <= 15 else yel[3])
        c.px(fx, fy_top, cre[6] if fx <= 15 else yel[5])
        if fx == 15:
            c.vline(16, 2, 4, yel[2])
            c.px(16, 1, yel[4])

    # --- 2) Upper Hood: Flanking Colonnettes, Lunar-Phase Arch & Brass Dial (x=6..25, y=10..23) ---
    c.rect(6, 10, 25, 23, dkw[0])
    c.rect(8, 11, 23, 22, dkw[2])
    # Flanking turned mahogany hood colonnettes with brass capitals & bases
    c.vline(7, 11, 22, ced[4])
    c.px(7, 11, yel[5])
    c.px(7, 22, yel[4])
    c.vline(24, 11, 22, wod[2])
    c.px(24, 11, yel[3])
    c.px(24, 22, yel[2])

    # A) Upper Arched Lunar Phase Aperture (x=10..21, y=11..14)
    c.rect(10, 11, 21, 14, yel[3])
    c.rect(11, 11, 20, 14, nav[1])
    c.hline(12, 19, 11, nav[2])
    # Glowing Golden Waxing Moon disc + twinkling tiny gold stars inside starry arch!
    c.rect(13, 12, 15, 13, yel[5])
    c.px(13, 12, cre[6])
    c.px(15, 13, org[4])
    # Companion waning hemisphere & stars
    c.px(18, 12, yel[4])
    c.px(12, 13, whi[6])
    c.px(19, 13, cre[5])

    # B) Square Brass Spandrel Plate & Circular Cream-Enamel Clock Dial (x=9..22, y=15..22)
    c.rect(9, 15, 22, 22, yel[2])
    # Corner golden filigree spandrels
    for sx, sy in [(9, 15), (22, 15), (9, 22), (22, 22)]:
        c.px(sx, sy, yel[4])
    # Circular cream enamel chapter ring (cx=15.5, cy=18.5, rx=5.2, ry=3.6)
    c.ellipse(15.5, 18.5, 5.2, 3.6, cre[5])
    c.ellipse(15.0, 18.2, 4.4, 3.0, cre[6])
    # Inner azure astrolabe center disc
    c.ellipse(15.5, 18.5, 2.5, 1.8, blu[3])
    # Cardinal Roman hour ticks
    for hx, hy in [(15, 15), (16, 15), (15, 22), (11, 18), (20, 18)]:
        c.px(hx, hy, dkw[2])
    # Clock hands (~10:10) + golden center boss
    c.line(15, 18, 13, 17, dkw[0])
    c.line(16, 18, 19, 17, dkw[0])
    c.px(15, 18, yel[5])

    # --- 3) 3/4 Stepped Waist Molding Ledge (x=5..26, y=24..25) ---
    c.rect(5, 24, 26, 25, dkw[0])
    c.hline(6, 25, 24, ced[4])
    c.hline(6, 25, 25, wod[3])

    # --- 4) Tall Mahogany Waist Case & Glass Pendulum Window (x=7..24, y=26..38) ---
    c.rect(7, 26, 24, 38, dkw[0])
    # Left sunlit & Right shaded mahogany stiles
    c.rect(8, 26, 9, 38, wod[4])
    c.vline(8, 26, 38, ced[4])
    c.rect(22, 26, 23, 38, wod[2])
    c.px(22, 32, yel[4])  # tiny brass waist-door keyhole plate!

    # Bevelled glass pendulum window & deep shadowed clock interior (x=10..21, y=26..37)
    c.frame(10, 26, 21, 37, yel[2])  # thin brass inner window bezel
    c.rect(11, 27, 20, 36, dkw[0])

    # Twin Hanging Cylindrical Brass Drive Weights on steel cables
    c.vline(12, 27, 28, stl[3])
    c.rect(12, 28, 13, 32, yel[4])
    c.vline(12, 28, 32, yel[5])
    c.vline(13, 28, 32, org[3])

    c.vline(19, 27, 27, stl[3])
    c.rect(18, 28, 19, 31, yel[3])
    c.vline(18, 28, 31, yel[4])
    c.vline(19, 28, 31, org[2])

    # Gleaming Golden Sunburst Pendulum Rod & Bob (cx=15.5, cy=34.0, r=2.3)
    c.vline(15, 27, 32, yel[4])
    c.vline(16, 27, 32, yel[2])
    c.sphere(15.5, 34.0, 2.3, [org[2], org[3], yel[4], yel[5]], org[1], cre[6])

    # Subtle diagonal bevelled glass reflection glints
    c.line(11, 29, 13, 27, gls[4])
    c.line(18, 36, 20, 34, gls[3])

    # --- 5) Stepped Plinth Base with Carved Rosette & Bracket Feet (x=5..26, y=39..45) ---
    # 2px 3/4 plinth top molding ledge (y=39..40)
    c.rect(5, 39, 26, 45, dkw[0])
    c.hline(6, 25, 39, ced[4])
    c.hline(6, 25, 40, ced[5])
    # Plinth front panel (y=41..43)
    c.rect(6, 41, 25, 43, wod[3])
    c.vline(6, 41, 44, ced[3])
    c.rect(9, 41, 22, 43, dkw[2])
    # Inlaid golden astronomical star-compass motif on plinth panel
    c.hline(14, 17, 42, yel[3])
    c.rect(15, 41, 16, 43, yel[4])
    c.px(15, 42, yel[5])
    # Bracket feet at left & right corners (y=44..45), recessed center kick
    c.rect(6, 44, 9, 44, wod[3])
    c.rect(22, 44, 25, 44, wod[2])
    c.rect(10, 44, 21, 45, None)  # clean carved cutout between bracket feet!
    c.shadow_under(10, 21, 44, 45, asp[0])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w01-ast-telescope", 3, 3, "Class A", make_ast_telescope),
    ("wz-w01-ast-orrery", 3, 3, "Class A", make_ast_orrery),
    ("wz-w01-ast-star-globe", 2, 2, "Class A", make_ast_star_globe),
    ("wz-w01-ast-chart-table", 3, 2, "Class A", make_ast_chart_table),
    ("wz-w01-ast-crystal-tbl", 2, 2, "Class A", make_ast_crystal_tbl),
    ("wz-w01-ast-tea-divine", 2, 2, "Class A", make_ast_tea_divine),
    ("wz-w01-ast-astrolabe", 2, 3, "Class A", make_ast_astrolabe),
    ("wz-w01-ast-incense-std", 1, 2, "Class A", make_ast_incense_std),
    ("wz-w01-ast-zodiac-rug", 3, 3, "Class C", make_ast_zodiac_rug),
    ("wz-w01-ast-moon-clock", 2, 3, "Class A", make_ast_moon_clock),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> dict[str, int]:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    av = len(alphas - {0, 255})
    assert av == 0, f"{name}: non-binary alpha {alphas}"

    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"

    pv = 0
    pure_black = 0
    unique_cols = np.unique(opaque, axis=0)
    for r, g, b in unique_cols:
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            pure_black += 1
        if rgb not in allowed_rgbs:
            pv += 1
    assert pure_black == 0, f"{name}: pure #000000 pixel!"
    assert pv == 0, f"{name}: {pv} off-palette RGBs!"
    return {
        "opaque_px": int(len(opaque)),
        "colors": int(len(unique_cols)),
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
    }


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 290
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W01 Wizarding Academy - Batch w01_b05 Astronomy Tower, Orrery, Globe & Divination (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = {it["id"]: it for it in cat["batches"]["w01_b05"]["items"]}
    assert len(ITEMS) == len(cat_items) == 10, "Catalog batch count mismatch"

    generated: list[tuple[str, int, int, str, Path]] = []
    for item_id, wt, ht, fcls, fn in ITEMS:
        assert item_id in cat_items, f"Unknown catalog id: {item_id}"
        ci = cat_items[item_id]
        assert (wt, ht) == (ci["w"], ci["h"]), f"{item_id}: tile size mismatch vs catalog"
        assert fcls == f"Class {ci['formClass']}", f"{item_id}: formClass mismatch vs catalog"

        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong pixel size"
        stats = verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"OK {out_path.name:28s} | {canvas.w:2d}x{canvas.h:<2d} | {fcls} | "
            f"opaque={stats['opaque_px']:4d} colors={stats['colors']:2d} "
            f"pv={stats['pv']} av={stats['av']} pure_black={stats['pure_black']}"
        )

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} ({PREVIEW_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
