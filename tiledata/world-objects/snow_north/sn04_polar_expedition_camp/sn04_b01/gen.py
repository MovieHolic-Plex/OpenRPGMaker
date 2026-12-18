#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN04 batch sn04_b01.

Slug: sn04_polar_expedition_camp / Batch: sn04_b01
Title: 설원 이글루·가죽 유르트·방한 탐험 텐트·모피 침낭 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: float, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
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
        """1px outer contour on transparent neighbors within bounding box."""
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
# 1. sn-w04-cmp-igl (4x3 = 64x48, Class A)
# Classic domed polar igloo built from staggered white-and-ice-blue snow blocks with low tunnel entry.
# ---------------------------------------------------------------------------
def make_cmp_igl() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]
    og = R["orange"]
    yl = R["yellow"]
    ak = R["aka"]

    # Packed snow drift foundation skirt around dome & tunnel
    c.ellipse(31.5, 33.5, 27.0, 9.5, cw[2])
    c.ellipse(31.5, 32.5, 26.2, 8.8, wh[4])
    c.ellipse(31.5, 41.0, 14.5, 4.5, cw[2])
    c.ellipse(31.5, 40.2, 13.5, 3.8, wh[4])

    # Main hemispherical 3/4 igloo dome (cx=31.5, base_y=32, rx=24.5, h_dome=27)
    cx, base_y, rx, hd = 31.5, 32.5, 24.5, 27.0
    course_ys = [8, 12, 16, 21, 26, 31]

    for y in range(4, 36):
        for x in range(6, 58):
            nx = (x - cx) / rx
            # Dome silhouette: upper elliptical hemisphere + 3/4 curved base ellipse
            if y <= base_y:
                ny = (base_y - y) / hd
                inside = (nx * nx + ny * ny) <= 1.0
            else:
                ny_b = (y - base_y) / 6.8
                inside = (nx * nx + ny_b * ny_b) <= 1.0
                ny = 0.0
            if not inside:
                continue

            # Surface normal approximation for top-left sun lighting
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + (1.0 - ny) * 0.35)))
            light = -0.52 * nx + 0.48 * ny + 0.42 * nz

            # Curved horizontal mortar courses (drooping slightly forward in 3/4 view)
            curve_y = y - 3.2 * (1.0 - nx * nx)
            is_h_seam = False
            course_idx = 0
            for idx, cy_line in enumerate(course_ys):
                if abs(curve_y - cy_line) < 0.55:
                    is_h_seam = True
                if curve_y >= cy_line:
                    course_idx = idx + 1

            # Staggered vertical snow-block joints per course
            ang = math.atan2(max(0.1, base_y + 7.0 - y), x - cx)
            step = 0.42 if course_idx >= 3 else 0.56
            offset = (course_idx % 2) * (step * 0.5)
            v_mod = ((ang + offset) % step) / step
            is_v_seam = (v_mod < 0.11) and (y > 8)

            if is_h_seam or is_v_seam:
                col = cw[1] if light < 0.22 else (gl[4] if light < 0.5 else cw[3])
            else:
                # Top highlight rim just below horizontal seam
                sub_band = curve_y - int(math.floor(curve_y))
                if light > 0.62:
                    col = wh[6]
                elif light > 0.40:
                    col = wh[5] if sub_band < 0.5 else wh[4]
                elif light > 0.18:
                    col = cw[4] if ((x + course_idx) % 5 != 0) else gl[5]
                elif light > -0.05:
                    col = cw[3]
                else:
                    col = gl[4] if ((x + y) % 3 == 0) else cw[2]
            c.px(x, y, col)

    # Capstone crown ring & small air-vent hole near apex
    c.ellipse(31.5, 6.5, 5.5, 2.2, wh[6])
    c.ellipse_ring(31.5, 6.8, 5.8, 2.4, cw[3])
    c.px(34, 8, ik[2])
    c.px(35, 8, cw[1])

    # Protruding front barrel-vault entrance tunnel (x=20..43, y=23..43)
    for y in range(23, 44):
        for x in range(20, 44):
            nx = (x - 31.5) / 11.5
            if y < 33:
                ny = (33.0 - y) / 10.0
                if nx * nx + ny * ny > 1.0:
                    continue
            else:
                if abs(nx) > 1.0:
                    continue
            # Vaulted snow blocks on tunnel roof & sidewalls
            arch_r = math.sqrt(nx * nx + max(0.0, (33.5 - y) / 10.0) ** 2)
            seam_r = abs(arch_r - 0.86) < 0.08
            seam_y = y in (26, 30, 35, 39) and abs(nx) > 0.55
            if seam_r or seam_y:
                col = cw[2] if nx < 0 else cw[1]
            elif nx < -0.25:
                col = wh[6] if y < 31 else wh[5]
            elif nx < 0.30:
                col = wh[5] if y < 28 else cw[4]
            else:
                col = cw[3] if y < 32 else gl[4]
            c.px(x, y, col)

    # Radial voussoir block joints around the front tunnel arch face
    for ang_deg in (25, 55, 90, 125, 155):
        rad = math.radians(ang_deg)
        x0 = int(round(31.5 - 6.8 * math.cos(rad)))
        y0 = int(round(34.5 - 6.2 * math.sin(rad)))
        x1 = int(round(31.5 - 11.0 * math.cos(rad)))
        y1 = int(round(34.5 - 9.6 * math.sin(rad)))
        c.line(x0, y0, x1, y1, cw[2] if ang_deg < 100 else cw[1])

    # Dark sheltered tunnel opening (x=25..38, y=29..43)
    for y in range(29, 44):
        for x in range(25, 39):
            nx = (x - 31.5) / 6.4
            if y < 35:
                ny = (35.0 - y) / 5.8
                if nx * nx + ny * ny > 1.0:
                    continue
            c.px(x, y, ik[1] if y < 38 else ik[2])

    # Spare cut snow blocks stacked neatly at left flank (x=5..14, y=31..38)
    c.rect(5, 32, 13, 37, cw[3])
    c.rect(5, 31, 13, 34, wh[5])
    c.hline(6, 12, 31, wh[6])
    c.vline(9, 32, 37, cw[1])
    c.rect(7, 28, 14, 31, wh[5])
    c.hline(7, 13, 28, wh[6])

    c.outline_silhouette(ik[0], 2, 2, 61, 45)
    c.shadow_under(10, 53, 38, 39, cw[0])
    c.shadow_under(21, 42, 44, 45, ik[1])

    # AFTER outlining: warm oil-lamp hearth reflection spilling out onto tunnel floor snow
    c.ellipse(31.5, 41.0, 4.8, 1.8, ak[4])
    c.ellipse(31.5, 40.8, 3.4, 1.2, og[4])
    c.hline(30, 33, 40, og[5])
    c.px(31, 40, yl[5])
    c.hline(28, 35, 43, ak[6])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w04-cmp-yrt (4x4 = 64x64, Class A)
# Sturdy conical-roofed hide and felt tundra yurt crowned with venting wood smoke.
# ---------------------------------------------------------------------------
def make_cmp_yrt() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    rd = R["red"]
    mp = R["maple"]
    wd = R["wood"]
    dw = R["darkwood"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]
    og = R["orange"]

    cx = 31.5
    # Snow-banked circular base ring (y=50..59)
    c.ellipse(cx, 51.5, 26.5, 7.8, cw[2])
    c.ellipse(cx, 50.5, 25.8, 7.2, wh[5])

    # Cylindrical felt-and-hide lower yurt wall (y=32..54, rx=24.5)
    for y in range(32, 56):
        for x in range(7, 57):
            nx = (x - cx) / 24.5
            if abs(nx) > 1.0:
                continue
            curve_bot = 49.5 + 6.0 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if y > curve_bot:
                continue
            # Light gradient left-to-right across cylinder
            if nx < -0.45:
                base = sw[5]
                hide = ch[6]
            elif nx < 0.15:
                base = sw[4]
                hide = ch[5]
            elif nx < 0.60:
                base = sw[3]
                hide = ch[4]
            else:
                base = sw[2]
                hide = ch[2]

            # Braided crimson & leather girth bands wrapping cylinder
            cy_rel = y - int(round(3.5 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if cy_rel in (35, 36):
                col = rd[4] if nx < 0.1 else (rd[3] if nx < 0.55 else mp[2])
            elif cy_rel == 44:
                col = dw[2] if ((x + y) % 2 == 0) else ch[3]
            else:
                # Stitched hide vertical panel seams & subtle lattice impression
                ang_slot = int((nx + 1.0) * 6.0)
                if abs(((nx + 1.0) * 6.0) - ang_slot) < 0.08:
                    col = wd[2]
                elif ((x + y) % 6 == 0) and cy_rel > 37:
                    col = hide
                else:
                    col = base
            c.px(x, y, col)

    # Carved timber entrance door frame & fur-trimmed hide flap (x=24..39, y=37..56)
    c.rect(24, 37, 39, 55, wd[1])
    c.rect(25, 38, 38, 55, wd[3])
    c.hline(24, 39, 37, ch[5])
    # Crimson felt & reindeer fur door curtain
    c.rect(27, 40, 36, 54, mp[2])
    c.rect(28, 41, 35, 53, rd[3])
    c.frame(28, 41, 35, 53, yl[4])
    # Fur trim down center split + brass ring
    c.vline(31, 41, 53, wh[5])
    c.vline(32, 41, 53, cw[3])
    c.px(33, 47, og[4])
    c.px(33, 48, og[3])

    # Conical reindeer-hide roof (apex=(31.5, 13.5), eaves ellipse cy=32.5, rx=26.5, ry=8.5)
    apex_x, apex_y = 31.5, 13.5
    eave_cy, eave_rx, eave_ry = 32.5, 26.5, 8.2
    for y in range(13, 42):
        for x in range(4, 60):
            # Test cone inclusion: interpolate from apex to eave ellipse
            # For pixel (x,y), ray from apex through (x,y) hits eave ellipse
            dx = x - apex_x
            dy = y - apex_y
            if dy < 0:
                continue
            # Solve t >= 1 where (apex + t*(dx,dy)) lies on eave ellipse:
            # (t*dx / eave_rx)^2 + ((apex_y + t*dy - eave_cy) / eave_ry)^2 = 1
            a_coef = (dx / eave_rx) ** 2 + (dy / eave_ry) ** 2
            if a_coef < 1e-6:
                continue
            y_off = apex_y - eave_cy
            b_coef = 2.0 * y_off * dy / (eave_ry ** 2)
            c_coef = (y_off / eave_ry) ** 2 - 1.0
            disc = b_coef * b_coef - 4.0 * a_coef * c_coef
            if disc < 0:
                continue
            t_hit = (-b_coef + math.sqrt(disc)) / (2.0 * a_coef)
            if t_hit < 1.0:
                continue
            u = 1.0 / t_hit  # 0 at apex .. 1 at eave

            ang = math.atan2(dy, dx)  # 0 right, pi/2 front, pi left
            # Radial hide gore index
            gore = int(math.floor((ang + math.pi) / (math.pi / 6.0)))
            gore_frac = ((ang + math.pi) / (math.pi / 6.0)) - gore

            # Top-left sunlight across cone
            light = -0.55 * math.cos(ang) - 0.25 * math.sin(ang) + 0.35 * (1.0 - u)
            is_seam = gore_frac < 0.09
            is_ring_rope = abs(u - 0.52) < 0.045 or abs(u - 0.86) < 0.04

            # Snow patches resting near roof eaves
            snow_lim = 0.89 + 0.06 * math.sin(ang * 5.0)
            if u >= snow_lim:
                col = wh[6] if light > 0.1 else (wh[4] if light > -0.2 else cw[3])
            elif is_ring_rope:
                col = rd[4] if light > 0.05 else mp[2]
            elif is_seam:
                col = dw[2] if light < 0 else wd[3]
            else:
                alt = (gore % 2) == 0
                if light > 0.30:
                    col = ch[7] if alt else yl[5]
                elif light > 0.05:
                    col = ch[6] if alt else ch[5]
                elif light > -0.20:
                    col = ch[4] if alt else sw[3]
                else:
                    col = ch[3] if alt else wd[3]
            c.px(x, y, col)

    # Wooden crown compression wheel (tono) at apex (cx=31.5, cy=14.5, rx=6.5, ry=2.8)
    c.ellipse(31.5, 14.8, 6.8, 3.0, wd[1])
    c.ellipse(31.5, 14.3, 6.0, 2.5, ch[5])
    c.ellipse(31.5, 14.5, 4.2, 1.6, dw[1])
    c.hline(28, 35, 14, ch[4])
    c.vline(31, 13, 16, ch[4])

    # Rising wisps of warm wood smoke above crown (y=2..13)
    smoke_blobs = [
        (32.0, 11.0, 2.8, 1.8, cw[3]),
        (31.2, 10.5, 2.2, 1.4, wh[5]),
        (33.5, 8.0, 3.4, 2.1, cw[4]),
        (32.8, 7.5, 2.4, 1.5, wh[6]),
        (30.5, 5.2, 3.0, 1.8, cw[4]),
        (30.0, 4.8, 2.0, 1.2, wh[6]),
        (32.2, 2.8, 2.0, 1.1, wh[5]),
    ]
    for sx, sy, srx, sry, scol in smoke_blobs:
        c.ellipse(sx, sy, srx, sry, scol)

    # Snow drift banking at front corners of doorway
    c.ellipse(21.0, 54.0, 4.5, 2.0, wh[5])
    c.ellipse(42.0, 54.0, 4.5, 2.0, cw[4])

    c.outline_silhouette(ik[0], 2, 1, 61, 61)
    c.shadow_under(11, 52, 57, 58, cw[0])

    # AFTER outlining: warm hearth ember glow inside smoke wheel & under door threshold
    c.px(30, 15, og[4])
    c.px(32, 15, og[5])
    c.hline(29, 34, 54, og[4])
    c.hline(30, 33, 55, yl[4])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w04-cmp-tnt (4x3 = 64x48, Class A)
# Heavy red-and-cream insulated expedition canvas tent guyed to snow stakes with warm lantern glow.
# ---------------------------------------------------------------------------
def make_cmp_tnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    rd = R["red"]
    mp = R["maple"]
    yl = R["yellow"]
    cr = R["cream"]
    wh = R["white"]
    cw = R["coolwhite"]
    wd = R["wood"]
    ch = R["cha"]
    ik = R["ink"]
    og = R["orange"]
    ak = R["aka"]

    # Snow pad under tent
    c.poly([(7, 37), (35, 42), (57, 30), (31, 25)], cw[3])
    c.poly([(8, 36), (35, 41), (56, 29), (31, 25)], wh[5])

    # True 3/4 ridge tent geometry:
    # Front ridge peak: (22, 8), Back ridge peak: (44, 4)
    # Front-left base: (8, 36), Front-right base: (36, 40), Back-right base: (56, 28)

    # 1) Right-facing sloping roof plane: quad (22,8) -> (44,4) -> (56,28) -> (36,40)
    c.poly([(22, 8), (44, 4), (56, 28), (36, 40)], rd[3])
    # Insulated cream canvas stripe panels across sloping roof
    c.poly([(27, 7), (33, 6), (45, 34), (40, 37)], yl[4])
    c.poly([(36, 5.5), (40, 4.8), (52, 30), (48, 32.5)], yl[4])
    # Top-left ridge highlight & lower roof shade
    c.thick_line(22, 8, 44, 4, 1.0, rd[5])
    c.line(23, 9, 44, 5, yl[5])
    # Reinforced canvas seam ribs down the slope
    for t in (0.22, 0.50, 0.76):
        rx0 = int(round(22 + (44 - 22) * t))
        ry0 = int(round(8 + (4 - 8) * t))
        rx1 = int(round(36 + (56 - 36) * t))
        ry1 = int(round(40 + (28 - 40) * t))
        c.line(rx0, ry0, rx1, ry1, mp[2])
    # Snow valance skirt along right eave bottom
    c.thick_line(36, 39, 56, 28, 1.4, wh[5])
    c.line(36, 38, 55, 27, wh[6])

    # 2) Front gable triangle face: (22,8) -> (8,36) -> (36,40)
    c.poly([(22, 8), (8, 36), (36, 40)], rd[4])
    # Left sunlit cream-and-red reinforced gable trim
    c.poly([(22, 8), (8, 36), (15, 37), (22, 12)], rd[4])
    c.poly([(22, 11), (12, 36), (17, 37), (22, 15)], cr[5])
    c.poly([(22, 11), (32, 39), (27, 38), (22, 15)], yl[3])

    # Open tent entrance doorway (x=16..28, y=17..39)
    c.poly([(22, 16), (15, 37), (29, 39)], ik[1])
    # Warm insulated interior floor & inner wall visible inside doorway
    c.poly([(22, 20), (17, 37), (27, 39)], mp[2])
    c.poly([(17, 34), (27, 36), (28, 39), (16, 37)], ak[4])

    # Rolled-back cream canvas entrance flaps tied on left and right
    c.thick_line(21, 17, 15, 36, 1.3, cr[6])
    c.line(21, 18, 16, 36, yl[4])
    c.thick_line(23, 17, 29, 38, 1.3, yl[4])
    c.line(23, 18, 28, 38, ch[5])
    # Toggle ties on flaps
    c.px(17, 27, rd[3])
    c.px(27, 28, rd[2])

    # Ridge pole finial & snow stakes + taut hemp guy-lines
    c.vline(22, 6, 10, ch[6])
    c.px(22, 5, yl[5])

    # Guy lines & stakes (left stake at x=3,y=36; front-right stake at x=41,y=43; back-right at x=60,y=31)
    stakes = [
        (8, 33, 3, 37),
        (22, 9, 4, 29),
        (36, 37, 42, 43),
        (48, 21, 59, 31),
    ]
    for gx0, gy0, sx, sy in stakes:
        c.line(gx0, gy0, sx, sy, yl[4])
        c.vline(sx, sy - 2, sy + 1, wd[2])
        c.px(sx, sy - 3, rd[4])

    # Snow drift along front-left valance
    c.thick_line(8, 36, 15, 37, 1.2, wh[6])
    c.thick_line(29, 39, 36, 40, 1.2, wh[5])

    c.outline_silhouette(ik[0], 1, 2, 62, 45)
    c.shadow_under(10, 40, 41, 43, cw[0])

    # AFTER outlining: glowing brass expedition lantern hung inside ridge & warm light spill on snow
    c.vline(22, 16, 20, ch[4])
    c.rect(20, 21, 24, 26, og[4])
    c.rect(21, 22, 23, 25, yl[5])
    c.px(22, 20, og[3])
    c.px(22, 27, og[3])
    # Warm golden light pool across tent threshold & snow apron
    c.poly([(18, 35), (26, 36), (29, 41), (15, 39)], og[4])
    c.poly([(19, 36), (25, 37), (26, 40), (18, 39)], og[5])
    c.hline(20, 24, 38, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w04-cmp-bag (2x2 = 32x32, Class B)
# Thick rolled-out red-wool and white-fur polar sleeping bag resting on timber slats.
# ---------------------------------------------------------------------------
def make_cmp_bag() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    rd = R["red"]
    mp = R["maple"]
    wh = R["white"]
    cw = R["coolwhite"]
    cd = R["cedar"]
    wd = R["wood"]
    ch = R["cha"]
    ik = R["ink"]

    # Timber duckboard slats resting on snow (x=4..27, y=5..28)
    c.rect(5, 6, 26, 27, wd[1])
    for sy in (6, 11, 16, 21, 25):
        c.rect(4, sy, 27, sy + 2, cd[4])
        c.hline(4, 27, sy, cd[5])
        c.hline(4, 27, sy + 2, wd[2])
        # Nail dots on left/right runners
        c.px(6, sy + 1, wd[1])
        c.px(25, sy + 1, wd[1])

    # Fluffy white arctic-fur hood & pillow lining at top (x=7..24, y=4..12)
    c.chamfer_rect(7, 4, 24, 12, 2, cw[3])
    c.chamfer_rect(8, 4, 23, 11, 2, wh[5])
    c.hline(9, 21, 5, wh[6])
    # Inner fur recess for sleeper's head
    c.ellipse(15.5, 8.5, 5.2, 2.5, cw[2])
    c.ellipse(15.5, 8.2, 4.2, 1.8, wh[6])

    # Plump baffled crimson-wool polar sleeping bag body (x=7..24, y=11..26)
    c.chamfer_rect(7, 11, 24, 26, 2, mp[2])
    c.chamfer_rect(8, 11, 23, 25, 2, rd[3])
    # Thick turned-down white fur collar cuff at y=10..13
    c.chamfer_rect(6, 10, 25, 13, 1, cw[3])
    c.hline(7, 24, 10, wh[6])
    c.hline(7, 24, 11, wh[5])
    for fx in range(8, 24, 3):
        c.px(fx, 13, wh[5])

    # Quilted down-filled horizontal baffles with top-left warm highlight & right shade
    for by in (15, 19, 23):
        c.hline(8, 23, by - 1, rd[4])
        c.hline(9, 18, by - 1, rd[5])
        c.hline(8, 23, by + 1, mp[2])
        c.vline(22, by - 1, by + 1, mp[3])
        c.vline(23, by - 1, by + 1, mp[1])

    # Leather side cinch straps & brass buckles along right side
    for ty in (15, 20):
        c.hline(21, 24, ty, ch[4])
        c.px(22, ty, ch[7])

    # Fresh snow flecks on pallet corner
    c.hline(4, 6, 26, wh[5])
    c.hline(25, 27, 6, wh[6])

    c.outline_silhouette(ik[0], 2, 2, 29, 29)
    c.shadow_under(5, 26, 28, 29, cw[0])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w04-cmp-st1 (2x3 = 32x48, Class A)
# Compact cast-iron expedition woodstove glowing warm orange with tall vertical stovepipe.
# ---------------------------------------------------------------------------
def make_cmp_st1() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    st = R["steel"]
    sn = R["stone"]
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    ik = R["ink"]

    # Slate stone hearth pad resting on melted snow ring (y=36..44)
    c.chamfer_rect(4, 37, 27, 44, 2, cw[3])
    c.chamfer_rect(5, 36, 26, 43, 2, sn[2])
    c.chamfer_rect(6, 36, 25, 41, 2, sn[3])
    c.hline(7, 24, 36, sn[5])
    # Snow rim clinging to outer stone corners
    c.hline(4, 8, 43, wh[5])
    c.hline(23, 27, 43, cw[4])

    # Four cast-iron splayed stove legs (y=37..41)
    for lx in (8, 22):
        c.rect(lx, 37, lx + 1, 41, kr[1])
        c.px(lx, 38, st[3])
    c.vline(11, 36, 39, kr[0])
    c.vline(20, 36, 39, kr[0])

    # Cast-iron woodstove main body: 3/4 top cook-deck (y=23..28) + front/side walls (y=28..38)
    c.chamfer_rect(7, 24, 24, 38, 1, kr[1])
    c.rect(8, 28, 23, 37, kr[2])
    # Top cook-plate plane (y=23..28)
    c.chamfer_rect(7, 23, 24, 28, 1, st[3])
    c.hline(8, 23, 23, st[5])
    c.hline(8, 23, 28, kr[4])
    # Circular cast-iron burner lid + small enamel tin mug warming on left
    c.ellipse(19.5, 25.8, 2.5, 1.3, kr[2])
    c.px(19, 25, st[4])
    # Small blue-steel camp kettle/pot on left burner
    c.rect(9, 21, 13, 26, st[4])
    c.hline(9, 13, 21, st[6])
    c.vline(13, 22, 25, st[2])
    c.px(11, 20, kr[3])
    c.px(8, 23, kr[2])

    # Tall vertical sectioned stovepipe rising at back-center (x=14..18, y=3..24)
    c.rect(14, 4, 18, 24, kr[2])
    c.vline(14, 4, 24, kr[1])
    c.vline(15, 4, 24, st[4])
    c.vline(16, 4, 24, st[3])
    c.vline(18, 4, 24, kr[0])
    # Riveted collar joints along stovepipe
    for jy in (10, 17, 23):
        c.hline(13, 19, jy, st[3])
        c.px(14, jy, st[5])
        c.px(18, jy, kr[1])
    # Conical rain/spark-arrestor cap at top (y=2..4)
    c.hline(12, 20, 4, st[3])
    c.hline(13, 19, 3, st[5])
    c.hline(15, 17, 2, wh[5])

    # Front cast-iron firebox door frame & latch
    c.frame(9, 29, 22, 36, st[3])
    c.px(22, 32, og[4])

    c.outline_silhouette(ik[0], 2, 1, 29, 46)
    c.shadow_under(6, 25, 44, 45, cw[0])

    # AFTER outlining: glowing ember grate slots & warm orange hearth reflection!
    c.rect(10, 30, 21, 35, rd[2])
    for gx in (11, 14, 17, 20):
        c.vline(gx, 31, 34, og[4])
        c.px(gx, 32, og[5])
        c.px(gx, 33, yl[5])
    # Warm glow spilling onto stone hearth apron directly below door
    c.hline(11, 20, 39, og[3])
    c.hline(13, 18, 40, og[4])
    # Tiny glowing spark & smoke puff above chimney cap
    c.px(19, 2, cw[4])
    c.px(21, 1, wh[5])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w04-cmp-fir (3x2 = 48x32, Class B)
# Campfire blazing inside a semicircular snow-block windbreak ringed by log seats.
# ---------------------------------------------------------------------------
def make_cmp_fir() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    sn = R["stone"]
    wd = R["wood"]
    dw = R["darkwood"]
    ch = R["cha"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    ak = R["aka"]
    ik = R["ink"]

    # Packed snow ground ring
    c.ellipse(23.5, 17.5, 20.5, 10.5, cw[3])
    c.ellipse(23.5, 17.0, 19.5, 9.8, wh[4])

    # Semicircular C-shaped snow-block windbreak wall behind fire (cx=23.5, cy=15.5)
    for y in range(3, 21):
        for x in range(4, 44):
            dx = (x - 23.5) / 19.0
            dy = (y - 15.5) / 10.5
            r = math.sqrt(dx * dx + dy * dy)
            # Back C-arc only (exclude open front sector)
            if y > 17 and abs(x - 23.5) < 13.5:
                continue
            if 0.66 <= r <= 1.02 and y <= 20:
                # 2 courses of staggered snow blocks
                ang = math.atan2(y - 15.5, x - 23.5)
                is_course = (y in (8, 13))
                slot = ((ang + 3.5) % 0.45) < 0.08
                if is_course or slot:
                    col = cw[1] if x > 26 else cw[2]
                elif r < 0.78 and y > 9:
                    # Inner face facing campfire (warmed later)
                    col = cw[3]
                elif x < 24 and y < 12:
                    col = wh[6]
                elif x < 32:
                    col = wh[5]
                else:
                    col = gl[5] if ((x + y) % 3 == 0) else cw[3]
                c.px(x, y, col)

    # Top snow-block rim highlights along windbreak crest
    for bx in range(11, 37, 5):
        c.hline(bx, bx + 3, 4 if 16 <= bx <= 30 else 6, wh[6])

    # Ring of dark fjord stones framing firepit (cx=23.5, cy=18.5, rx=8.2, ry=4.6)
    c.ellipse(23.5, 19.0, 8.5, 4.8, dw[1])
    stone_pts = [
        (16, 18), (18, 15), (22, 14), (26, 14), (30, 15), (31, 18),
        (30, 21), (26, 22), (21, 22), (17, 21),
    ]
    for sx, sy in stone_pts:
        c.ellipse(sx, sy, 2.0, 1.4, sn[2])
        c.px(sx, sy - 1, sn[4])

    # Crossed split spruce firewood logs inside pit
    c.thick_line(18, 20, 29, 16, 1.1, dw[2])
    c.thick_line(18, 16, 29, 20, 1.1, wd[2])
    c.line(19, 16, 28, 19, ch[3])

    # Two frost-dusted spruce log seats at front-left & front-right
    # Left log seat (x=5..16, y=21..27)
    c.poly([(5, 22), (14, 25), (14, 28), (5, 25)], wd[2])
    c.poly([(6, 20), (15, 23), (14, 25), (5, 22)], wd[4])
    c.line(6, 20, 14, 23, wh[5])  # snow dust on outer edge
    c.ellipse(14.5, 25.5, 1.8, 2.2, ch[5])
    c.px(14, 25, ch[7])

    # Right log seat (x=31..42, y=21..27)
    c.poly([(33, 25), (42, 22), (42, 25), (33, 28)], wd[1])
    c.poly([(32, 23), (41, 20), (42, 22), (33, 25)], wd[3])
    c.line(33, 23, 41, 20, wh[5])
    c.ellipse(32.5, 25.5, 1.8, 2.2, ch[5])
    c.px(32, 25, ch[7])

    c.outline_silhouette(ik[0], 2, 2, 45, 29)
    c.shadow_under(6, 15, 28, 29, cw[0])
    c.shadow_under(32, 41, 28, 29, cw[0])

    # AFTER outlining: blazing layered campfire flames & warm reflection on inner snow wall!
    # Curved warm glow tint along inner snow-block concave arc behind fire
    for wx in range(16, 32):
        wy = int(round(10.5 + 1.8 * ((wx - 23.5) / 8.5) ** 2))
        c.px(wx, wy, ak[6])
        c.px(wx, wy + 1, ak[7])
    c.ellipse(23.5, 18.5, 5.5, 2.4, rd[3])
    # Outer crimson/orange flame tongues
    c.poly([(19, 18), (20, 12), (22, 15), (24, 7), (26, 14), (28, 11), (28, 18)], rd[4])
    c.poly([(20, 18), (21, 13), (24, 9), (26, 13), (27, 18)], og[4])
    c.poly([(21, 18), (23, 11), (25, 14), (26, 18)], og[5])
    # Bright incandescent yellow core & rising sparks
    c.ellipse(23.5, 17.0, 2.2, 1.6, yl[5])
    c.px(24, 14, yl[5])
    c.px(23, 13, yl[5])
    c.px(21, 9, og[5])
    c.px(26, 8, og[4])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w04-cmp-cot (3x2 = 48x32, Class B)
# Sturdy wood-and-canvas expedition folding cot draped with folded plaid wool blanket.
# ---------------------------------------------------------------------------
def make_cmp_cot() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    yl = R["yellow"]
    sw = R["straw"]
    ch = R["cha"]
    wd = R["wood"]
    st = R["steel"]
    nv = R["navy"]
    rd = R["red"]
    mp = R["maple"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Three pairs of folding scissor X-legs under cot (left x=8, mid x=23, right x=38)
    for lx in (8, 23, 38):
        # Back scissor leg (darker)
        c.line(lx - 2, 17, lx + 3, 25, wd[2])
        c.line(lx + 3, 17, lx - 2, 25, wd[2])
        # Front scissor leg (hardwood lit)
        c.line(lx - 3, 19, lx + 2, 27, ch[4])
        c.line(lx + 2, 19, lx - 3, 27, ch[5])
        c.px(lx - 1, 23, st[5])  # steel pivot rivet
        # Snow pads at leg feet
        c.hline(lx - 4, lx - 2, 27, wh[5])
        c.hline(lx + 1, lx + 3, 27, cw[4])

    # Hardwood cot side rails & end spreader bars (x=4..43, y=8..20)
    c.rect(5, 8, 42, 19, wd[2])
    # Taut khaki-tan expedition canvas sleeping deck (top plane y=9..18)
    c.rect(6, 9, 41, 18, yl[3])
    c.rect(7, 9, 40, 16, yl[4])
    c.hline(7, 40, 9, yl[5])
    # Canvas center tension seam & side grommet sleeve stitching
    c.hline(7, 40, 13, sw[3])
    for gx in range(8, 41, 4):
        c.px(gx, 9, sw[2])
        c.px(gx, 18, sw[2])

    # Front wooden side-rail bar (y=18..20) + protruding end handles (x=3..5, x=42..44)
    c.rect(3, 9, 5, 11, ch[5])
    c.rect(3, 18, 5, 20, ch[5])
    c.rect(42, 9, 44, 11, ch[4])
    c.rect(42, 18, 44, 20, ch[4])
    c.hline(5, 42, 19, ch[5])
    c.hline(5, 42, 20, wd[2])
    # Steel corner brackets
    for bx in (5, 23, 41):
        c.rect(bx, 18, bx + 1, 20, st[4])

    # Rolled fleece/canvas bolster pillow strapped at head (left side x=7..14, y=8..17)
    c.chamfer_rect(7, 8, 14, 17, 1, sw[4])
    c.chamfer_rect(8, 8, 13, 16, 1, wh[5])
    c.vline(8, 9, 15, wh[6])
    c.vline(11, 8, 17, ch[4])  # leather pillow strap

    # Folded navy-and-crimson tartan plaid wool blanket draped over right half (x=23..39, y=8..24)
    for y in range(8, 25):
        for x in range(23, 40):
            is_overhang = y >= 19
            gx = (x - 23) % 5
            gy = (y - 8) % 5
            if gx in (0, 1) and gy in (0, 1):
                col = rd[3] if not is_overhang else mp[2]
            elif gx in (0, 1) or gy in (0, 1):
                col = nv[3] if not is_overhang else nv[2]
            elif gx == 3 or gy == 3:
                col = yl[4] if not is_overhang else yl[2]
            else:
                col = rd[4] if not is_overhang else rd[2]
            c.px(x, y, col)
    # Blanket top fold highlight & bottom wool fringe tassels
    c.hline(23, 39, 8, rd[5])
    c.hline(23, 39, 18, mp[3])
    for fx in range(24, 40, 2):
        c.px(fx, 25, yl[4])

    c.outline_silhouette(ik[0], 1, 6, 46, 29)
    c.shadow_under(6, 41, 28, 29, cw[0])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w04-cmp-lnt (2x3 = 32x48, Class A)
# Lashed birch tripod suspending a bright brass storm lantern above snow.
# ---------------------------------------------------------------------------
def make_cmp_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cr = R["cream"]
    kn = R["kinari"]
    wd = R["wood"]
    ch = R["cha"]
    st = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    ak = R["aka"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow mounds anchoring the three tripod pole bases
    c.ellipse(15.5, 41.0, 11.5, 4.0, cw[3])
    c.ellipse(15.5, 40.2, 10.5, 3.4, wh[5])

    # Back-center birch tripod leg (drawn first so lantern hangs in front/between)
    c.line(16, 6, 17, 39, kn[2])
    c.line(15, 6, 16, 39, kn[3])

    # Left & right splayed white-birch poles meeting & crossing above apex (15.5, 8)
    # Left pole: top tip (18, 4) -> apex (15, 8) -> foot (5, 42)
    c.thick_line(18, 4, 5, 42, 0.9, cr[5])
    c.line(17, 4, 4, 42, wh[6])
    c.line(19, 5, 6, 42, kn[2])
    # Right pole: top tip (13, 4) -> apex (16, 8) -> foot (26, 42)
    c.thick_line(13, 4, 26, 42, 0.9, cr[4])
    c.line(13, 4, 25, 42, cr[5])
    c.line(14, 5, 27, 42, kn[1])

    # Characteristic dark birch-bark horizontal lenticel dashes along legs
    for t in (0.25, 0.45, 0.65, 0.82):
        lx = int(round(15 + (5 - 15) * t))
        ly = int(round(8 + (42 - 8) * t))
        rx = int(round(16 + (26 - 16) * t))
        ry = int(round(8 + (42 - 8) * t))
        c.px(lx, ly, wd[1])
        c.px(rx, ry, wd[1])

    # Tight rawhide/hemp lashing knot at apex (x=13..18, y=7..10)
    c.rect(13, 7, 18, 10, ch[3])
    c.hline(14, 17, 7, ch[6])
    c.hline(13, 18, 8, ch[5])
    c.hline(14, 17, 10, wd[2])

    # Iron suspension chain (x=15..16, y=11..17)
    for cy in range(11, 18):
        c.px(15 if (cy % 2 == 0) else 16, cy, st[3])
        c.px(15, cy, st[5] if (cy % 2 == 0) else st[2])

    # Brass hurricane storm lantern frame (x=11..20, y=17..31)
    # Bail handle & top chimney cap
    c.frame(12, 16, 19, 21, ch[4])
    c.rect(13, 17, 18, 19, og[3])
    c.hline(12, 19, 19, og[4])
    # Side air-tubes of hurricane lantern
    c.vline(11, 20, 28, ch[4])
    c.vline(20, 20, 28, ch[3])
    # Brass oil fount tank at bottom (y=28..31)
    c.chamfer_rect(12, 28, 19, 31, 1, ch[3])
    c.hline(13, 18, 28, og[4])
    c.hline(13, 17, 29, og[5])
    # Glass globe housing placeholder before outline
    c.rect(13, 20, 18, 27, og[2])

    # Fresh snow caps at pole bases
    c.ellipse(5.0, 42.5, 2.5, 1.2, wh[6])
    c.ellipse(26.0, 42.5, 2.5, 1.2, cw[4])

    c.outline_silhouette(ik[0], 1, 2, 30, 45)
    c.shadow_under(5, 26, 43, 44, cw[0])

    # AFTER outlining: brilliant warm storm-lantern glass flame & golden pool on snow beneath!
    c.rect(13, 20, 18, 27, og[4])
    c.rect(14, 21, 17, 26, og[5])
    c.rect(15, 22, 16, 25, yl[5])
    # Thin brass wire guard cross over glowing glass
    c.hline(13, 18, 24, og[3])
    # Warm golden light pool reflected on snow directly under lantern
    c.ellipse(15.5, 40.5, 6.2, 2.0, ak[6])
    c.ellipse(15.5, 40.3, 4.0, 1.3, yl[4])
    c.hline(14, 17, 40, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w04-cmp-dry (2x2 = 32x32, Class B)
# Low wooden camp rack drying thick wool mittens, fur hat, and heavy boots near fire.
# ---------------------------------------------------------------------------
def make_cmp_dry() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    dw = R["darkwood"]
    ch = R["cha"]
    rd = R["red"]
    mp = R["maple"]
    wh = R["white"]
    cw = R["coolwhite"]
    sw = R["straw"]
    st = R["steel"]
    ik = R["ink"]

    # Splayed wooden A-frame end trestles (left x=4..7, right x=24..27, y=6..27)
    # Back legs
    c.line(6, 7, 8, 25, wd[2])
    c.line(25, 7, 27, 25, wd[2])
    # Lower boot-drying slat rail (y=21..23)
    c.rect(5, 21, 26, 23, wd[3])
    c.hline(5, 26, 21, ch[5])
    # Upper drying pole crossbar (x=3..28, y=7..8)
    c.rect(3, 7, 28, 8, ch[5])
    c.hline(3, 28, 7, ch[6])
    # Front splayed A-legs
    c.line(5, 6, 3, 27, ch[5])
    c.line(6, 6, 4, 27, wd[3])
    c.line(25, 6, 23, 27, ch[4])
    c.line(26, 6, 24, 27, wd[2])

    # 1) Pair of crimson Nordic wool mittens hanging on left (x=7..15, y=8..16)
    # Left mitten
    c.rect(7, 8, 10, 15, rd[3])
    c.hline(7, 10, 8, wh[5])  # white knit cuff
    c.hline(7, 10, 9, cw[4])
    c.px(8, 11, wh[6])  # snowflake stitch
    c.px(9, 12, rd[5])
    c.px(11, 12, rd[4])  # thumb
    # Right mitten slightly lower
    c.rect(12, 9, 15, 16, rd[4])
    c.hline(12, 15, 9, wh[6])
    c.hline(12, 15, 10, cw[3])
    c.px(14, 13, wh[5])
    c.px(15, 14, mp[2])

    # 2) Thick grey-cream wool expedition sock hanging center-right (x=17..20, y=8..17)
    c.rect(17, 8, 19, 15, sw[4])
    c.hline(17, 19, 8, rd[4])  # red ribbed sock top
    c.rect(17, 14, 21, 16, sw[5])  # sock foot & heel
    c.px(17, 15, rd[3])  # red heel patch

    # 3) Fluffy fur ushanka trapper hat perched over right finial post (x=21..28, y=4..12)
    c.chamfer_rect(21, 4, 28, 10, 1, ch[4])
    c.hline(22, 27, 4, ch[6])
    # White arctic-fur front brow & hanging earflap
    c.rect(22, 6, 26, 9, wh[5])
    c.hline(22, 26, 6, wh[6])
    c.rect(25, 8, 27, 12, cw[4])

    # 4) Pair of heavy oiled-leather polar boots resting on lower rack (x=8..19, y=18..27)
    for bx in (9, 15):
        c.rect(bx, 18, bx + 3, 25, dw[3])
        c.vline(bx, 18, 24, ch[4])
        c.hline(bx, bx + 3, 18, wh[5])  # shearling boot cuff
        c.rect(bx - 1, 24, bx + 3, 26, dw[1])  # heavy sole
        c.hline(bx - 1, bx + 3, 26, st[4])  # steel crampon teeth

    c.outline_silhouette(ik[0], 1, 2, 30, 29)
    c.shadow_under(3, 27, 28, 29, cw[0])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w04-cmp-mat (3x2 = 48x32, Class B, decal: true)
# Flat heavy tan canvas expedition groundsheet weighted at corners by stones.
# ---------------------------------------------------------------------------
def make_cmp_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    yl = R["yellow"]
    sw = R["straw"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    sn = R["stone"]
    pv = R["pavement"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Flat walkable groundsheet (decal: true -> ground-hugging 1px edge, NO drop shadow!)
    # Slightly wavy organic tarpaulin silhouette (x=4..43, y=4..27)
    for y in range(4, 28):
        wave_l = int(round(0.7 * math.sin(y * 0.55)))
        wave_r = int(round(0.7 * math.cos(y * 0.50)))
        x0 = 4 + wave_l
        x1 = 43 + wave_r
        for x in range(x0, x1 + 1):
            is_border = (x <= x0 + 1 or x >= x1 - 1 or y <= 5 or y >= 26)
            is_hem = (x == x0 + 2 or x == x1 - 2 or y == 6 or y == 25)
            # Canvas weave texture + subtle diagonal fold creases
            weave = ((x + y) % 2 == 0)
            crease1 = abs((x - 14) + (y - 10) * 1.4) < 1.1
            crease2 = abs((x - 31) - (y - 14) * 1.3) < 1.0
            if x == x0 or x == x1 or y == 4 or y == 27:
                col = sw[1] if (x > 24 or y > 16) else sw[2]
            elif is_border:
                col = yl[2] if weave else sw[3]
            elif is_hem:
                col = ch[6] if (x % 2 == 0 and y % 2 == 0) else yl[3]
            elif x in (19, 28):
                # Double-stitched vertical panel seam across tarp
                col = sw[2] if (y % 2 == 0) else yl[4]
            elif crease1:
                col = yl[5] if x < 20 else sw[3]
            elif crease2:
                col = sw[3] if y > 15 else yl[4]
            else:
                col = yl[4] if weave else sw[4]
            c.px(x, y, col)

    # Reinforced leather triangular corner patches & brass grommets
    for cx_p, cy_p, sx, sy in ((5, 5, 1, 1), (42, 5, -1, 1), (5, 26, 1, -1), (42, 26, -1, -1)):
        for dx in range(4):
            for dy in range(4 - dx):
                c.px(cx_p + sx * dx, cy_p + sy * dy, ch[4])
        c.px(cx_p + sx * 1, cy_p + sy * 1, og[4])

    # Mid-edge brass grommets along top and bottom hems
    for gx in (16, 24, 32):
        c.px(gx, 5, og[4])
        c.px(gx, 26, og[3])

    # Faded crimson stenciled polar expedition emblem ("N" compass cross + crate mark) on canvas
    c.hline(11, 15, 15, rd[3])
    c.vline(13, 13, 17, rd[3])
    c.px(13, 12, rd[4])
    c.hline(11, 16, 20, sw[2])
    c.hline(11, 14, 22, sw[2])

    # Light frost & blown snow dusting along windward top-left & bottom-right tarp edges
    for fx, fy in ((8, 5), (9, 5), (10, 6), (35, 26), (36, 26), (37, 25), (38, 26)):
        c.px(fx, fy, wh[5])
    c.px(9, 4, wh[6])
    c.px(36, 27, cw[4])

    # Four low rounded fjord anchor stones weighting down the four corners
    corners = [(7.5, 7.5), (39.5, 7.5), (7.5, 23.5), (39.5, 23.5)]
    for scx, scy in corners:
        c.ellipse(scx + 0.4, scy + 0.6, 3.0, 2.2, sn[0])
        c.ellipse(scx, scy, 2.8, 2.0, pv[2])
        c.ellipse(scx - 0.4, scy - 0.4, 2.0, 1.3, sn[4])
        c.px(int(scx - 1), int(scy - 1), wh[5])  # tiny frost cap on stone

    return c


# ---------------------------------------------------------------------------
# Batch registry & strict QA verification
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w04-cmp-igl", 4, 3, "Class A", make_cmp_igl),
    ("sn-w04-cmp-yrt", 4, 4, "Class A", make_cmp_yrt),
    ("sn-w04-cmp-tnt", 4, 3, "Class A", make_cmp_tnt),
    ("sn-w04-cmp-bag", 2, 2, "Class B", make_cmp_bag),
    ("sn-w04-cmp-st1", 2, 3, "Class A", make_cmp_st1),
    ("sn-w04-cmp-fir", 3, 2, "Class B", make_cmp_fir),
    ("sn-w04-cmp-cot", 3, 2, "Class B", make_cmp_cot),
    ("sn-w04-cmp-lnt", 2, 3, "Class A", make_cmp_lnt),
    ("sn-w04-cmp-dry", 2, 2, "Class B", make_cmp_dry),
    ("sn-w04-cmp-mat", 3, 2, "Class B (decal)", make_cmp_mat),
]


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


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 336, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 24, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN04 Polar Expedition Camp - Batch sn04_b01 Igloo, Yurt & Camp Shelter (4x QA | snow-north.json)",
        fill=(231, 243, 255, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 36, 54, 255),
            outline=(68, 88, 114, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 276
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 52, 72, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 64, 88, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 92, 120, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 92, 120, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(106, 132, 162, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 48, 68, 255), outline=(112, 140, 172, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 244, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(163, 175, 194, 255))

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

    verify_against_catalog("sn04_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
