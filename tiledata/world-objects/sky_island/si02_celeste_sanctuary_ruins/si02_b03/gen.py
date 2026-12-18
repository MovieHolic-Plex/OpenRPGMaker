#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI02 batch si02_b03.

Slug: si02_celeste_sanctuary_ruins / Batch: si02_b03
Title: 태양석 아스트롤라베·천체 혼천의·성좌 망원경·천문대 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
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

INK_DARK = R["ink"][0]
INK_MID = R["ink"][1]
SHADOW_COL = R["stone"][1]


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

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def thick_line(self, x0: float, y0: float, x1: float, y1: float, r: float, col: RGBA) -> None:
        steps = max(int(abs(x1 - x0)), int(abs(y1 - y0)), 1) * 2
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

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

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: RGBA,
        tilt_deg: float = 0.0,
        arc_start: float = 0.0,
        arc_end: float = 360.0,
        thickness: float = 0.0,
    ) -> None:
        rad = math.radians(tilt_deg)
        ct, st = math.cos(rad), math.sin(rad)
        steps = 160
        for i in range(steps + 1):
            deg = arc_start + (arc_end - arc_start) * i / steps
            a = math.radians(deg)
            ex = rx * math.cos(a)
            ey = ry * math.sin(a)
            x = cx + ex * ct - ey * st
            y = cy + ex * st + ey * ct
            if thickness > 0.1:
                self.ellipse(x, y, thickness, thickness, col)
            else:
                self.px(int(round(x)), int(round(y)), col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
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

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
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

    def sparkle(self, cx: int, cy: int, core: RGBA, ray: RGBA) -> None:
        self.px(cx, cy, core)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            self.px(cx + dx, cy + dy, ray)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_marble_pedestal_34(c: Canvas, x0: int, y0: int, x1: int, y1: int, top_h: int = 3) -> None:
    W, CW, G, Y = R["white"], R["coolwhite"], R["orange"], R["yellow"]
    c.chamfer_rect(x0 - 2, y1 - 3, x1 + 2, y1, 1, CW[2])
    c.chamfer_rect(x0 - 2, y1 - 3, x1 + 2, y1 - 2, 1, W[5])
    ys = min(y1 - 3, y0 + top_h)
    c.chamfer_rect(x0, y0, x1, ys, 2, W[6])
    width = max(1, x1 - x0)
    for y in range(ys + 1, y1 - 2):
        for x in range(x0, x1 + 1):
            t = (x - x0) / width
            c.px(x, y, W[5] if t < 0.25 else (W[4] if t < 0.65 else (CW[3] if t < 0.85 else CW[2])))
    c.hline(x0 + 1, x1 - 1, ys + 1, G[4])
    c.px(x0 + 2, ys + 1, Y[5])


# ---------------------------------------------------------------------------
# 10 Astronomical Sanctuary Instruments for Batch si02_b03
# ---------------------------------------------------------------------------

def make_ast_tel() -> Canvas:
    """si-w02-ast-tel (4x4 = 64x64): Grand brass astronomical refractor on geared white-marble observatory pedestal."""
    c = Canvas(4, 4)
    W, CW, G, Y, GL, TL, CH = (
        R["white"], R["coolwhite"], R["orange"], R["yellow"], R["glass"], R["teal"], R["cha"]
    )

    # Geared white-marble observatory pedestal (x=17..46, y=42..61)
    draw_marble_pedestal_34(c, 18, 43, 45, 61, top_h=4)
    # Fluted front relief on pedestal
    for fx in range(21, 43, 3):
        c.vline(fx, 49, 57, CW[3] if fx < 33 else CW[2])
    # Brass azimuth gear ring sitting on pedestal 3/4 top (cy=44)
    c.ellipse(31.5, 44.0, 12.0, 3.2, G[3])
    c.ellipse(31.5, 43.3, 11.0, 2.5, Y[4])
    for gx in range(21, 43, 2):
        c.px(gx, 46, Y[5] if gx % 4 == 1 else G[2])

    # Brass equatorial yoke & counterweight arm (y=26..44)
    c.thick_line(31.5, 43.0, 31.5, 29.0, 2.8, G[3])
    c.vline(30, 30, 42, Y[5])
    # Counterweight rod extending down-left/front-right (31, 31) -> (20, 40)
    c.line(31, 31, 20, 40, CH[5])
    c.ellipse(22.0, 38.5, 2.8, 2.2, G[4])
    c.px(21, 37, Y[5])
    # Notched brass declination gear wheel
    c.ellipse(31.5, 29.5, 5.5, 5.5, G[3])
    c.ellipse(31.5, 29.5, 4.0, 4.0, Y[4])
    c.ellipse(31.5, 29.5, 1.8, 1.8, CH[3])

    # Grand tapered brass & cream-marble refractor barrel aiming up-left: (50, 36) eyepiece -> (13, 10) objective!
    steps = 60
    for i in range(steps + 1):
        u = i / steps
        bx = 50.0 + (13.0 - 50.0) * u
        by = 36.0 + (10.0 - 36.0) * u
        rad = 2.6 + 2.8 * u
        # Alternate cream-marble optical sleeve in middle, gleaming brass at hood & tail, plus brass bands
        is_band = abs(u - 0.25) < 0.035 or abs(u - 0.52) < 0.035 or abs(u - 0.78) < 0.04
        if u > 0.80 or u < 0.23 or is_band:
            col_main, col_hi, col_lo = G[4], Y[5], G[2]
        else:
            col_main, col_hi, col_lo = W[5], W[6], CW[3]
        c.ellipse(bx, by, rad, rad, col_lo)
        c.ellipse(bx - 0.4, by - 0.5, max(1.0, rad - 0.7), max(1.0, rad - 0.7), col_main)
        c.ellipse(bx - 0.9, by - 1.1, max(0.6, rad * 0.45), max(0.6, rad * 0.45), col_hi)

    # Eyepiece brass focuser knob & star diagonal at bottom-right (x=50..56, y=35..40)
    c.thick_line(50.0, 36.0, 55.0, 39.0, 1.5, G[3])
    c.px(55, 37, Y[5])
    c.ellipse(48.0, 39.0, 1.6, 1.6, Y[4])

    # Parallel brass finder-scope mounted above main tube: (39, 21) -> (24, 10)
    c.line(37, 25, 37, 21, G[3])
    c.line(27, 18, 27, 13, G[3])
    c.thick_line(39.0, 21.5, 24.0, 11.0, 1.3, G[4])
    c.line(38, 20, 24, 10, Y[5])
    c.px(23, 10, GL[6])

    # Gleaming tilted cyan optical objective lens inside brass dew-hood at (12.5, 10.0)
    c.ellipse(12.5, 10.0, 4.2, 5.2, G[2])
    c.ellipse(12.0, 9.8, 3.2, 4.2, TL[3])
    c.ellipse(11.6, 9.5, 2.3, 3.2, GL[5])
    c.line(10, 8, 12, 11, W[6])
    c.px(11, 7, GL[6])

    c.outline_silhouette(INK_DARK, 1, 1, 62, 62)
    c.shadow_ellipse(31.5, 62.0, 17.5, 1.4, SHADOW_COL)
    c.sparkle(10, 8, W[6], GL[6])
    return c


def make_ast_orr() -> Canvas:
    """si-w02-ast-orr (3x3 = 48x48): Ornate gilded brass planetary orrery orbiting glowing cyan and gold spheres."""
    c = Canvas(3, 3)
    W, CW, G, Y, B, TL, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"], R["teal"], R["glass"]

    # Geared 3/4 marble & brass drum pedestal (y=32..45)
    draw_marble_pedestal_34(c, 12, 33, 35, 45, top_h=4)
    # Circular engraved brass zodiac plate on top plane (cy=34)
    c.ellipse(23.5, 34.0, 12.5, 3.8, G[3])
    c.ellipse(23.5, 33.6, 10.8, 3.0, Y[4])
    c.ellipse(23.5, 33.6, 6.0, 1.6, G[2])

    # Central vertical brass drive column (x=23..24, y=20..34)
    c.vline(23, 20, 34, Y[5])
    c.vline(24, 20, 34, G[3])

    # Three concentric 3/4 elliptical gilded-brass orbital tracks around sun (cx=23.5, cy=19.5)
    c.ellipse_ring(23.5, 21.0, 19.0, 7.5, G[3], tilt_deg=-8.0)
    c.ellipse_ring(23.5, 20.5, 19.0, 7.5, Y[4], tilt_deg=-8.0, arc_start=15.0, arc_end=195.0)
    c.ellipse_ring(23.5, 20.0, 13.5, 5.2, G[4], tilt_deg=10.0)
    c.ellipse_ring(23.5, 19.5, 8.5, 3.2, Y[4], tilt_deg=-4.0)

    # Brass support arms connecting central gear hub to planets
    c.line(23, 27, 7, 23, G[3])
    c.line(24, 26, 39, 16, G[3])
    c.line(23, 24, 15, 16, Y[4])

    # Radiant golden central sun sphere (cx=23.5, cy=18.5, r=4.6)
    c.ellipse(23.5, 18.5, 4.6, 4.6, G[4])
    c.ellipse(23.0, 18.0, 3.5, 3.5, G[5])
    c.ellipse(22.4, 17.4, 2.2, 2.2, Y[5])
    c.rect(21, 16, 22, 17, W[6])

    # Orbiting planet 1 (outer left: ringed cyan aether giant at cx=7.5, cy=22.0)
    c.ellipse_ring(7.5, 22.0, 4.5, 1.6, Y[5], tilt_deg=-15.0)
    c.ellipse(7.5, 22.0, 2.6, 2.6, TL[4])
    c.ellipse(7.0, 21.5, 1.6, 1.6, GL[6])
    c.px(6, 21, W[6])

    # Orbiting planet 2 (outer upper-right: azure world + tiny silver moon at cx=39.5, cy=15.5)
    c.ellipse(39.5, 15.5, 2.5, 2.5, B[3])
    c.ellipse(39.0, 15.0, 1.6, 1.6, B[5])
    c.px(38, 14, W[6])
    c.rect(43, 12, 44, 13, GL[6])  # tiny moon

    # Orbiting planet 3 (inner upper-left: warm golden mercury/venus sphere at cx=15.0, cy=15.0)
    c.ellipse(15.0, 15.0, 1.8, 1.8, G[5])
    c.px(14, 14, Y[5])

    c.outline_silhouette(INK_DARK, 1, 1, 46, 46)
    c.shadow_ellipse(23.5, 46.0, 15.5, 1.3, SHADOW_COL)
    c.sparkle(23, 11, W[6], Y[5])
    c.px(7, 17, GL[6])
    return c


def make_ast_ast() -> Canvas:
    """si-w02-ast-ast (3x4 = 48x64): Interlocking golden astronomical rings hovering around a luminous sunstone core."""
    c = Canvas(3, 4)
    W, CW, G, Y, TL, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["teal"], R["glass"]

    # Carved 3/4 white-marble sanctuary base (y=48..61) with glowing levitation focal basin
    draw_marble_pedestal_34(c, 10, 48, 37, 61, top_h=4)
    c.ellipse(23.5, 50.0, 9.5, 2.2, G[4])
    c.ellipse(23.5, 50.0, 7.2, 1.5, TL[4])
    c.hline(19, 28, 50, GL[6])

    # Intentional clean 5px air gap (y=42..47) so the giant astrolabe visibly hovers in mid-air!
    cx, cy = 23.5, 22.5

    # Outer graduated golden meridian ring (r=16.5) with astrolabe suspension throne crown at top (y=2..6)
    c.ellipse_ring(cx, cy, 16.5, 16.5, G[3], thickness=1.1)
    c.ellipse_ring(cx, cy, 16.5, 16.5, Y[4], arc_start=180.0, arc_end=330.0, thickness=0.8)
    # Degree ticks around outer ring
    for deg in range(0, 360, 30):
        a = math.radians(deg)
        tx = int(round(cx + 16.5 * math.cos(a)))
        ty = int(round(cy + 16.5 * math.sin(a)))
        c.px(tx, ty, Y[5])
    # Astrolabe crown finial at top
    c.poly([(20, 6), (27, 6), (23.5, 2.0)], Y[5])
    c.px(23, 4, GL[6])

    # Two interlocking diagonal golden armillary rings (+38 deg and -38 deg)
    c.ellipse_ring(cx, cy, 13.5, 6.2, G[4], tilt_deg=38.0, thickness=0.9)
    c.ellipse_ring(cx, cy, 13.5, 6.2, Y[5], tilt_deg=38.0, arc_start=170.0, arc_end=340.0)

    c.ellipse_ring(cx, cy, 13.5, 6.2, G[3], tilt_deg=-38.0, thickness=0.9)
    c.ellipse_ring(cx, cy, 13.5, 6.2, Y[5], tilt_deg=-38.0, arc_start=190.0, arc_end=360.0)

    # Inner horizontal 3/4 equatorial ring
    c.ellipse_ring(cx, cy, 10.5, 3.5, Y[4])

    # Luminous faceted sunstone core hovering at center (cx=23.5, cy=22.5)
    # 8-point radiant sunstone gem
    for dx, dy in ((-7, 0), (7, 0), (0, -7), (0, 7)):
        c.line(23, 22, 23 + dx, 22 + dy, Y[5])
    c.ellipse(cx, cy, 5.2, 5.2, G[4])
    c.ellipse(cx - 0.3, cy - 0.3, 4.0, 4.0, G[5])
    c.ellipse(cx - 0.6, cy - 0.6, 2.6, 2.6, Y[5])
    c.rect(22, 21, 24, 23, W[6])

    c.outline_silhouette(INK_DARK, 1, 0, 46, 62)
    c.shadow_ellipse(23.5, 62.2, 16.5, 1.3, SHADOW_COL)
    # Floating levitation motes in the air gap & around rings AFTER outline
    c.sparkle(16, 44, W[6], TL[5])
    c.sparkle(31, 43, GL[6], Y[5])
    c.px(23, 45, W[6])
    return c


def make_ast_sun() -> Canvas:
    """si-w02-ast-sun (3x3 = 48x48): Wide circular white-marble plaza sundial inlaid with gold Roman rays & pierced brass gnomon."""
    c = Canvas(3, 3)
    W, CW, G, Y, B = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"]

    # Circular/octagonal 3/4 plaza sundial base cylinder (y=24..43)
    cx = 23.5
    # Lower plaza step ring
    c.ellipse(cx, 37.5, 20.5, 6.8, CW[2])
    c.ellipse(cx, 36.0, 20.5, 6.5, W[5])
    # Cylinder front drum wall (y=24..36)
    for y in range(24, 37):
        for x in range(5, 43):
            dx = (x - cx) / 18.5
            if abs(dx) <= 1.0:
                col = W[5] if dx < -0.35 else (W[4] if dx < 0.25 else (CW[3] if dx < 0.68 else CW[2]))
                c.px(x, y, col)
    c.ellipse(cx, 35.0, 18.5, 5.8, CW[3])
    # Carved golden frieze band around drum front
    c.ellipse_ring(cx, 30.5, 18.5, 5.5, G[4], arc_start=15.0, arc_end=165.0)

    # Wide sunlit 3/4 elliptical white-marble sundial face (cy=23.5, rx=18.5, ry=9.5)
    c.ellipse(cx, 23.5, 18.5, 9.5, G[4])      # outer gilded rim
    c.ellipse(cx, 23.5, 17.2, 8.6, B[3])      # azure lapis chapter ring
    c.ellipse(cx, 23.5, 14.8, 7.2, W[6])      # pure white marble dial plate

    # Subtle cast shadow wedge on dial plate from gnomon toward right-back (3 o'clock)
    c.poly([(24, 23), (37, 20), (38, 24), (24, 25)], CW[3])

    # Inlaid golden Roman hour rays fanning radially across the marble dial face
    for deg in range(190, 365, 25):
        a = math.radians(deg)
        x_end = int(round(cx + 14.2 * math.cos(a)))
        y_end = int(round(23.5 + 6.8 * math.sin(a)))
        c.line(23, 23, x_end, y_end, Y[4] if deg < 280 else G[4])
        # Golden Roman numeral dot on azure chapter ring
        xm = int(round(cx + 16.0 * math.cos(a)))
        ym = int(round(23.5 + 7.9 * math.sin(a)))
        c.px(xm, ym, Y[5])
    for deg in (25, 60, 90, 120, 155):
        a = math.radians(deg)
        xm = int(round(cx + 16.0 * math.cos(a)))
        ym = int(round(23.5 + 7.9 * math.sin(a)))
        c.px(xm, ym, Y[4])

    # Ornate pierced triangular gilded-brass gnomon rising vertically from dial center (y=6..24)
    gnomon_pts = [(19, 24), (28, 24), (25, 6)]
    c.poly(gnomon_pts, G[4])
    c.line(19, 24, 25, 6, Y[5])
    c.line(20, 24, 25, 8, Y[5])
    # Pierced circular solar pinhole inside brass gnomon blade (show sunlit sky/marble behind)
    c.ellipse(24.2, 17.5, 2.0, 2.0, W[6])
    c.px(24, 17, R["glass"][6])

    c.outline_silhouette(INK_DARK, 1, 1, 46, 46)
    c.shadow_ellipse(23.5, 44.8, 20.5, 1.4, SHADOW_COL)
    c.sparkle(25, 6, W[6], Y[5])
    return c


def make_ast_chr() -> Canvas:
    """si-w02-ast-chr (3x2 = 48x32): Curved mahogany observatory desk cluttered with star charts, brass sextant, and lens."""
    c = Canvas(3, 2)
    CH, WD, G, Y, NV, CR, GL, W = (
        R["cha"], R["wood"], R["orange"], R["yellow"], R["navy"], R["cream"], R["glass"], R["white"]
    )

    # Rich mahogany observatory desk front elevation & side pedestals (x=4..43, y=15..28)
    c.chamfer_rect(4, 15, 43, 28, 2, CH[3])
    # Knee-hole recessed arch in center-front (x=18..29, y=20..28)
    c.rect(18, 20, 29, 28, CH[1])
    c.hline(18, 29, 20, G[3])
    # Left & right drawer banks with brass pulls
    for dx0, dx1 in ((6, 16), (31, 41)):
        c.rect(dx0, 17, dx1, 21, CH[4])
        c.rect(dx0, 23, dx1, 26, CH[4])
        mx = (dx0 + dx1) // 2
        c.hline(mx - 1, mx + 1, 19, Y[5])
        c.hline(mx - 1, mx + 1, 24, G[4])
    # Gilded corner pilasters
    c.vline(5, 15, 27, G[4])
    c.vline(42, 15, 27, G[3])

    # Broad curved 3/4 mahogany desktop (x=3..44, y=6..16)
    c.chamfer_rect(3, 6, 44, 16, 3, CH[5])
    c.chamfer_rect(4, 7, 42, 15, 2, CH[6])
    c.hline(6, 41, 16, G[4])  # gilded desktop bevel trim
    # Brass back gallery rail along top edge (y=4..6)
    c.hline(7, 40, 4, Y[4])
    for post_x in range(8, 41, 6):
        c.vline(post_x, 4, 6, G[4])

    # Unrolled deep-navy celestial star chart across center of desk (x=15..32, y=7..14)
    c.rect(15, 7, 32, 14, CR[5])          # ivory parchment border
    c.vline(15, 7, 14, CR[6])             # rolled scroll curl left
    c.vline(32, 7, 14, CR[4])             # rolled scroll curl right
    c.rect(17, 8, 30, 13, NV[2])          # deep-navy star map field
    # Engraved constellation lines & stars on chart
    c.line(19, 12, 23, 9, GL[5])
    c.line(23, 9, 28, 11, GL[5])
    for sx, sy, col in ((19, 12, W[6]), (23, 9, Y[5]), (28, 11, W[6]), (25, 12, GL[6])):
        c.px(sx, sy, col)

    # Gleaming triangular brass sextant on left of desktop (x=7..13, y=9..14)
    c.poly([(10, 9), (13, 14), (7, 14)], G[4])
    c.line(10, 9, 7, 14, Y[5])
    c.hline(7, 13, 14, Y[5])
    c.px(10, 12, CH[5])  # pierced frame interior

    # Brass-rimmed cyan magnifying lens & inkwell on right of desktop (x=34..41, y=8..14)
    c.ellipse(37.5, 11.5, 2.6, 2.2, G[4])
    c.ellipse(37.5, 11.5, 1.7, 1.3, GL[5])
    c.px(37, 11, W[6])
    c.line(39, 13, 41, 14, Y[5])  # handle

    c.outline_silhouette(INK_DARK, 1, 1, 46, 30)
    c.shadow_ellipse(23.5, 29.5, 20.5, 1.2, SHADOW_COL)
    return c


def make_ast_dom() -> Canvas:
    """si-w02-ast-dom (4x4 = 64x64): Slotted azure-and-brass miniature celestial observatory dome perched on marble base."""
    c = Canvas(4, 4)
    W, CW, G, Y, B, NV, GL, TL = (
        R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"], R["navy"], R["glass"], R["teal"]
    )

    # 1. Stepped octagonal 3/4 white-marble observatory base terrace (x=6..57, y=47..61)
    c.chamfer_rect(6, 47, 57, 61, 4, CW[2])
    c.chamfer_rect(6, 47, 57, 52, 4, W[6])
    c.hline(10, 53, 53, G[4])

    # 2. Cylindrical white-marble & brass observatory drum wall (x=11..52, y=31..56)
    for y in range(32, 56):
        for x in range(11, 53):
            t = (x - 11) / 41.0
            col = W[6] if t < 0.22 else (W[5] if t < 0.55 else (W[4] if t < 0.78 else CW[2]))
            c.px(x, y, col)
    # Curved drum bottom skirt & brass pilasters
    c.hline(14, 49, 56, CW[3])
    for px_pil in (15, 24, 39, 48):
        c.vline(px_pil, 34, 55, CW[3] if px_pil < 32 else CW[1])
    # Circular brass porthole windows left & right
    for wx in (19, 44):
        c.ellipse(wx, 43.0, 2.8, 2.8, G[4])
        c.ellipse(wx, 43.0, 1.7, 1.7, GL[5])
        c.px(wx - 1, 42, W[6])

    # Arched gilded-brass observatory entry door at center-front (x=28..35, y=42..58)
    c.rect(27, 44, 36, 58, G[3])
    c.ellipse(31.5, 44.0, 4.5, 3.5, G[4])
    c.rect(28, 45, 35, 58, R["cha"][5])
    c.ellipse(31.5, 44.5, 3.5, 2.5, R["cha"][6])
    c.vline(31, 43, 58, G[2])
    c.px(33, 51, Y[5])

    # Geared brass rotation ring between drum and dome (y=30..33)
    c.chamfer_rect(9, 30, 54, 33, 2, G[4])
    c.hline(11, 52, 30, Y[5])
    for gx in range(12, 52, 3):
        c.px(gx, 32, G[1])

    # 3. Azure-and-brass celestial dome hemisphere (cx=31.5, cy=30.0, rx=21.5, ry=23.5)
    cx_d, cy_d, rx_d, ry_d = 31.5, 30.0, 21.5, 23.0
    for y in range(7, 30):
        dy = (y - cy_d) / ry_d
        span = rx_d * math.sqrt(max(0.0, 1.0 - dy * dy))
        xa, xb = int(round(cx_d - span)), int(round(cx_d + span))
        for x in range(xa, xb + 1):
            t = (x - xa) / max(1, xb - xa)
            col = B[5] if t < 0.22 else (B[4] if t < 0.52 else (B[3] if t < 0.78 else B[2]))
            if t < 0.34 and y <= 17:
                col = GL[5]
            c.px(x, y, col)

    # Brass meridian ribs on dome
    for rib_x, col_r in ((12, Y[4]), (43, G[4]), (50, G[3])):
        for i in range(20):
            u = i / 19.0
            ry = int(round(7 + u * 22))
            rx = int(round(31.5 + (rib_x - 31.5) * math.sin(u * math.pi * 0.5)))
            c.px(rx, ry, col_r)

    # 4. Open brass-framed observing shutter slot (x=21..32, y=8..29) with refractor telescope peeking out!
    c.poly([(26, 8), (32, 8), (33, 29), (21, 29)], G[4])
    c.poly([(27, 9), (31, 9), (31, 29), (23, 29)], NV[1])
    c.line(26, 8, 21, 29, Y[5])
    # Brass telescope muzzle & glowing cyan lens emerging through the dome slot!
    c.thick_line(29.0, 26.0, 23.0, 16.0, 2.8, G[4])
    c.line(28, 24, 22, 15, Y[5])
    c.ellipse(22.5, 15.8, 2.5, 2.8, TL[4])
    c.ellipse(22.2, 15.5, 1.6, 1.9, GL[6])
    c.px(21, 15, W[6])

    # Brass apex weather-star finial (y=3..7)
    c.hline(28, 35, 7, Y[5])
    c.vline(31, 3, 7, Y[5])
    c.px(31, 3, W[6])

    c.outline_silhouette(INK_DARK, 1, 1, 62, 62)
    c.shadow_ellipse(31.5, 62.0, 25.5, 1.4, SHADOW_COL)
    c.sparkle(20, 14, W[6], GL[6])
    return c


def make_ast_prs() -> Canvas:
    """si-w02-ast-prs (3x2 = 48x32): Marble optical bench aligning faceted crystal prism refracting cyan & gold beams."""
    c = Canvas(3, 2)
    W, CW, G, Y, GL, TL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["glass"], R["teal"]

    # Twin 3/4 marble trestle legs under bench (x=7..14 and x=33..40, y=19..28)
    for lx0, lx1 in ((7, 13), (34, 40)):
        draw_marble_pedestal_34(c, lx0, 20, lx1, 28, top_h=1)
    # Cross stretcher bar
    c.rect(14, 23, 33, 25, CW[3])
    c.hline(14, 33, 23, G[4])

    # Long sunlit 3/4 white-marble optical bench slab (x=4..43, y=13..20)
    c.chamfer_rect(4, 13, 43, 20, 2, CW[3])
    c.chamfer_rect(4, 13, 43, 17, 2, W[6])
    c.hline(6, 41, 18, G[4])
    # Graduated brass optical guide track inlaid along bench center (y=15..16)
    c.rect(7, 15, 40, 16, G[3])
    for tx in range(8, 40, 3):
        c.px(tx, 15, Y[5])

    # Left brass collimator emitter lamp (x=8..13, y=7..15)
    c.rect(9, 12, 12, 15, G[3])
    c.rect(8, 8, 13, 12, G[4])
    c.hline(8, 13, 8, Y[5])
    c.vline(13, 9, 11, W[6])  # bright aperture slit

    # Center faceted triangular crystal prism on brass pedestal (x=20..27, y=4..15)
    c.rect(22, 13, 25, 15, G[4])
    prism_pts = [(23.5, 4.0), (28.0, 13.0), (19.0, 13.0)]
    c.poly(prism_pts, GL[5])
    c.poly([(23.5, 4.0), (23.5, 13.0), (19.0, 13.0)], GL[6])
    c.vline(23, 5, 12, W[6])

    # Right brass spectrum receiver screen (x=38..41, y=6..15)
    c.rect(39, 6, 41, 15, G[4])
    c.vline(38, 6, 14, W[6])

    # Outline physical bench & prism first, THEN overlay crisp luminous optical light beams!
    c.outline_silhouette(INK_DARK, 1, 1, 46, 30)
    c.shadow_ellipse(23.5, 29.5, 19.5, 1.2, SHADOW_COL)

    # Pure white input beam from emitter (13, 10) into prism left facet (21, 10)
    c.hline(14, 20, 10, W[6])
    c.hline(14, 20, 9, GL[6])
    # Dispersed refracting cyan, teal, gold, and amber beams exiting right facet (26..38)!
    c.line(26, 8, 38, 6, GL[6])
    c.line(26, 9, 38, 8, TL[5])
    c.line(27, 10, 38, 11, Y[5])
    c.line(27, 11, 38, 13, G[5])
    c.sparkle(23, 5, W[6], GL[6])
    return c


def make_ast_glb() -> Canvas:
    """si-w02-ast-glb (3x3 = 48x48): Engraved deep-navy celestial star globe ringed by graduated brass meridian circles."""
    c = Canvas(3, 3)
    W, CW, G, Y, NV, B, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["navy"], R["blue"], R["glass"]

    # Ornate white-marble & brass cradle base (y=34..45)
    draw_marble_pedestal_34(c, 12, 36, 35, 45, top_h=3)
    # Four curved gilded-brass cradle struts rising from base to horizon ring (y=25..37)
    for sx_top, sx_bot, col_s in ((10, 15, Y[5]), (18, 20, Y[4]), (29, 27, G[4]), (37, 32, G[3])):
        c.thick_line(sx_top, 25, sx_bot, 37, 1.0, col_s)

    cx, cy = 23.5, 20.5

    # Back half of horizontal brass horizon ring
    c.ellipse_ring(cx, 23.5, 16.5, 5.2, G[3], arc_start=180.0, arc_end=360.0, thickness=0.9)

    # Vertical graduated brass meridian circle framing the globe (r=13.5)
    c.ellipse_ring(cx, cy, 13.5, 13.5, G[4], thickness=1.0)
    c.ellipse_ring(cx, cy, 13.5, 13.5, Y[5], arc_start=175.0, arc_end=320.0)
    # Brass polar axis finial at top-left tilt
    c.line(18, 7, 17, 5, Y[5])
    c.px(17, 5, W[6])

    # Engraved deep-navy celestial star globe (r=10.8)
    for y in range(10, 32):
        for x in range(12, 36):
            dx = (x - cx) / 10.8
            dy = (y - cy) / 10.8
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                # Top-left spherical lighting in deep celestial navy/indigo
                d_light = math.hypot(dx + 0.38, dy + 0.38)
                if d_light < 0.45:
                    col = B[3]
                elif d_light < 0.85:
                    col = NV[3]
                elif d_light < 1.25:
                    col = NV[2]
                else:
                    col = NV[0]
                c.px(x, y, col)

    # Diagonal golden ecliptic belt & engraved cyan constellation lines across the globe!
    c.line(14, 24, 33, 17, G[4])
    c.line(18, 15, 22, 13, GL[5])
    c.line(22, 13, 26, 16, GL[5])
    c.line(21, 25, 26, 27, GL[5])
    for sx, sy, col in (
        (18, 15, W[6]), (22, 13, Y[5]), (26, 16, GL[6]),
        (29, 14, W[6]), (21, 25, Y[5]), (26, 27, W[6]), (16, 20, GL[6]),
    ):
        c.px(sx, sy, col)

    # Front half of wide horizontal graduated brass horizon ring overlapping the globe equator!
    c.ellipse_ring(cx, 23.5, 16.5, 5.2, G[4], arc_start=0.0, arc_end=180.0, thickness=1.0)
    c.ellipse_ring(cx, 23.0, 16.5, 5.2, Y[5], arc_start=20.0, arc_end=160.0)
    for deg in range(20, 170, 25):
        a = math.radians(deg)
        c.px(int(round(cx + 16.5 * math.cos(a))), int(round(23.5 + 5.2 * math.sin(a))), G[2])

    c.outline_silhouette(INK_DARK, 1, 1, 46, 46)
    c.shadow_ellipse(23.5, 46.0, 15.5, 1.3, SHADOW_COL)
    return c


def make_ast_clk() -> Canvas:
    """si-w02-ast-clk (2x4 = 32x64): Tall ornate astronomical clock pillar showing golden sun and silver moon phases."""
    c = Canvas(2, 4)
    W, CW, G, Y, B, NV, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"], R["navy"], R["glass"]

    # Stepped 3/4 marble clock tower base (y=52..61)
    draw_marble_pedestal_34(c, 5, 52, 26, 61, top_h=3)

    # Tall marble & gilded-brass clock case body (x=6..25, y=14..52)
    c.rect(6, 14, 25, 52, W[4])
    c.vline(7, 15, 51, W[6])
    c.vline(24, 15, 51, CW[2])
    # Corner gilded colonnettes
    c.vline(6, 15, 51, Y[4])
    c.vline(25, 15, 51, G[3])

    # Lower glass pendulum window (x=10..21, y=36..49) showing golden sunburst pendulum
    c.frame(9, 35, 22, 50, G[4])
    c.rect(10, 36, 21, 49, NV[1])
    c.vline(11, 37, 48, GL[4])  # glass sheen
    c.vline(15, 36, 44, Y[4])   # pendulum rod
    c.ellipse(15.5, 45.0, 2.4, 2.4, Y[5])
    c.px(15, 45, G[5])

    # Grand circular astronomical phase dial (cx=15.5, cy=24.0, r=9.0)
    c.ellipse(15.5, 24.0, 9.2, 9.2, G[4])
    c.ellipse(15.5, 24.0, 8.0, 8.0, W[6])   # silver-white chapter ring
    c.ellipse(15.5, 24.0, 6.2, 6.2, NV[2])  # deep starry phase plate
    # Hour ticks around white chapter ring
    for dx, dy in ((0, -7), (0, 7), (-7, 0), (7, 0), (-5, -5), (5, -5), (-5, 5), (5, 5)):
        c.px(15 + dx, 24 + dy, G[3])
    # Golden Sun emblem on upper-left of inner phase disc + Silver-Cyan Crescent Moon on lower-right!
    c.ellipse(13.2, 22.0, 1.8, 1.8, Y[5])
    c.px(13, 22, G[5])
    c.ellipse(18.0, 26.0, 2.0, 2.0, GL[6])
    c.px(17, 25, NV[2])  # crescent cutout
    # Golden clock hands from center pin
    c.line(15, 24, 15, 18, Y[5])
    c.line(15, 24, 20, 24, G[4])
    c.px(15, 24, W[6])

    # 3/4 marble cornice roof & mini azure observatory dome finial (y=2..15)
    c.chamfer_rect(5, 11, 26, 15, 1, W[6])
    c.hline(5, 26, 14, G[4])
    c.ellipse(15.5, 11.0, 7.5, 5.5, B[4])
    c.ellipse(14.5, 10.0, 4.5, 3.5, B[5])
    c.rect(5, 11, 26, 13, W[6])
    c.hline(6, 25, 13, Y[4])
    c.vline(15, 2, 6, Y[5])
    c.px(15, 2, W[6])

    c.outline_silhouette(INK_DARK, 1, 0, 30, 62)
    c.shadow_ellipse(15.5, 62.0, 12.5, 1.3, SHADOW_COL)
    return c


def make_ast_lns() -> Canvas:
    """si-w02-ast-lns (2x2 = 32x32): Padded wooden observatory stand holding gleaming circular cyan-tinted optical lenses."""
    c = Canvas(2, 2)
    CH, G, Y, B, GL, TL, W = R["cha"], R["orange"], R["yellow"], R["blue"], R["glass"], R["teal"], R["white"]

    # 3/4 polished cedar/mahogany base tray (x=4..27, y=19..28) lined with azure velvet padding
    c.chamfer_rect(4, 19, 27, 28, 2, CH[3])
    c.chamfer_rect(4, 19, 27, 24, 2, CH[5])
    # Azure velvet padded cradle bed inside tray top plane
    c.chamfer_rect(7, 20, 24, 23, 1, B[3])
    c.hline(8, 22, 21, B[4])
    # Brass corner brackets on wooden base
    for bx in (5, 26):
        c.vline(bx, 24, 27, G[4])
        c.px(bx, 24, Y[5])

    # Sculpted wooden side uprights with brass finials (left x=5..7, right x=24..26, y=11..23)
    for ux0, ux1 in ((5, 7), (24, 26)):
        c.rect(ux0, 12, ux1, 23, CH[4])
        c.vline(ux0, 12, 22, CH[6])
        c.rect(ux0, 10, ux1, 11, Y[5] if ux0 < 16 else G[4])

    # Rear secondary brass-rimmed cyan optical lens (cx=19.5, cy=13.5, r=5.2)
    c.ellipse(19.5, 13.5, 5.4, 5.4, G[3])
    c.ellipse(19.5, 13.5, 4.2, 4.2, TL[3])
    c.ellipse(19.2, 13.2, 3.2, 3.2, GL[5])
    c.line(17, 11, 20, 14, W[6])

    # Foreground primary brass-rimmed cyan optical objective lens (cx=13.0, cy=15.5, r=6.4)
    c.ellipse(13.0, 15.5, 6.5, 6.5, G[4])
    c.ellipse_ring(13.0, 15.5, 6.2, 6.2, Y[5], arc_start=170.0, arc_end=320.0)
    c.ellipse(13.0, 15.5, 5.0, 5.0, TL[4])
    c.ellipse(12.6, 15.1, 4.0, 4.0, GL[5])
    c.ellipse(12.0, 14.5, 2.5, 2.5, GL[6])
    # Crisp diagonal optical glass specular glint!
    c.line(10, 13, 13, 16, W[6])
    c.line(11, 12, 14, 15, W[6])
    c.px(15, 18, GL[6])

    c.outline_silhouette(INK_DARK, 1, 1, 30, 30)
    c.shadow_ellipse(15.5, 29.5, 12.5, 1.2, SHADOW_COL)
    c.sparkle(11, 12, W[6], GL[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w02-ast-tel", 4, 4, "A", make_ast_tel),
    ("si-w02-ast-orr", 3, 3, "A", make_ast_orr),
    ("si-w02-ast-ast", 3, 4, "A", make_ast_ast),
    ("si-w02-ast-sun", 3, 3, "B", make_ast_sun),
    ("si-w02-ast-chr", 3, 2, "B", make_ast_chr),
    ("si-w02-ast-dom", 4, 4, "A", make_ast_dom),
    ("si-w02-ast-prs", 3, 2, "B", make_ast_prs),
    ("si-w02-ast-glb", 3, 3, "A", make_ast_glb),
    ("si-w02-ast-clk", 2, 4, "A", make_ast_clk),
    ("si-w02-ast-lns", 2, 2, "B", make_ast_lns),
]


# ---------------------------------------------------------------------------
# Strict Validation & 4x QA Preview Sheet
# ---------------------------------------------------------------------------

def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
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


def build_preview_4x(batch_title: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 340, 448
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((14, 10), batch_title, fill=(235, 244, 255, 255))

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 34, 50, 255),
            outline=(62, 82, 110, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 50, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 62, 82, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 90, 116, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 90, 116, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 122, 154, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 62, 255), outline=(104, 132, 166, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(236, 244, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 188, 216, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("si02_b03", generated)
    build_preview_4x(
        "SI02 Celeste Sanctuary Ruins - Batch si02_b03 Sunstone Astrolabe, Orrery, Refractor & Observatory (4x QA)",
        generated,
    )
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
