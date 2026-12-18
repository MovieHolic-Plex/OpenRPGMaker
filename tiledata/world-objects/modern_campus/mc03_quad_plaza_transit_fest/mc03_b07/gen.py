#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC03 batch mc03_b07.

Slug: mc03_quad_plaza_transit_fest / Batch: mc03_b07
Title: 야외 테라스 카페·연못·생태정원·야외 스터디 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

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
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mc-w03-ter-umb (3x3 = 48x48, Class B)
# Round wooden outdoor campus terrace table shaded by a wide cream canvas patio umbrella with coffee cups.
# ---------------------------------------------------------------------------
def make_ter_umb() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cd = R["cedar"]
    wd = R["wood"]
    fw = R["floorwood"]
    cr = R["cream"]
    wh = R["white"]
    kr = R["kuro"]
    bl = R["blue"]
    sh = R["asphalt"][0]

    # Heavy cast-iron circular umbrella base weight & wooden table legs (y=36..44)
    c.ellipse(23.5, 42.5, 6.5, 2.4, kr[2])
    c.ellipse(23.5, 42.0, 5.2, 1.8, kr[4])
    # Splayed wooden table support legs
    c.line(22, 35, 16, 43, wd[3])
    c.line(25, 35, 31, 43, wd[2])
    c.rect(23, 34, 24, 42, wd[2])

    # Pair of tucked-in cedar terrace cafe stools left & right (x=6..11, x=36..41, y=32..42)
    for sx in (6, 36):
        c.ellipse(sx + 2.5, 34.5, 3.2, 1.6, cd[4])
        c.hline(sx + 1, sx + 4, 34, cd[5])
        c.vline(sx + 1, 36, 42, wd[3])
        c.vline(sx + 4, 36, 42, wd[2])

    # Round 3/4 Cedar Outdoor Cafe Tabletop (cx=23.5, cy=31.0, rx=13.5, ry=5.2 -> 10px 3/4 ellipse!)
    c.ellipse(23.5, 32.2, 13.5, 5.2, wd[2])   # front rim thickness
    c.ellipse(23.5, 30.8, 13.5, 5.0, cd[4])   # warm cedar top surface
    c.ellipse(22.5, 30.2, 10.5, 3.6, cd[5])
    # Subtle horizontal wood plank grain across round tabletop
    for py in (29, 32):
        c.hline(13, 34, py, fw[3])

    # Coffee cups with latte foam & open campus study notebook on tabletop!
    # Left coffee cup & saucer (x=15..18, y=28..31)
    c.hline(15, 18, 31, wh[5])
    c.rect(16, 29, 17, 30, wh[6])
    c.px(16, 29, wd[4])  # espresso/latte top
    # Right iced/hot mug & saucer (x=29..32, y=29..32)
    c.hline(29, 32, 32, wh[5])
    c.rect(30, 30, 31, 31, wh[6])
    c.px(30, 30, fw[3])
    # Open study notebook in front (x=20..26, y=32..34)
    c.rect(20, 32, 26, 34, wh[6])
    c.vline(23, 32, 34, bl[3])

    # Central warm hardwood umbrella mast rising from table center (x=23..24, y=18..31)
    c.vline(23, 18, 31, cd[5])
    c.vline(24, 18, 31, wd[2])
    # Cast canopy shadow ring on upper center of tabletop
    c.hline(21, 26, 31, wd[3])

    # Wide 8-Gore Octagonal Cream Canvas Patio Umbrella Canopy (y=3..19, x=4..43 -> 16px 3/4 dome!)
    apex = (23.5, 3.5)
    rim_pts = [
        (4, 13),   # far-left
        (10, 17),  # front-left
        (23.5, 18.5),  # front-center
        (37, 17),  # front-right
        (43, 13),  # far-right
        (37, 8),   # back-right
        (23.5, 6), # back-center
        (10, 8),   # back-left
    ]
    gore_cols = [
        cr[5],  # front-left (bright)
        cr[4],  # front-mid-left
        cr[3],  # front-mid-right
        cr[2],  # far-right (shaded)
        cr[3],  # back-right
        cr[5],  # back-mid-right
        cr[6],  # back-mid-left (sunlit)
        cr[6],  # far-left (sunlit)
    ]
    for i in range(8):
        p1 = rim_pts[i]
        p2 = rim_pts[(i + 1) % 8]
        c.poly([apex, p1, p2], gore_cols[i])

    # Crisp rib seams radiating from wooden finial cap
    for rx_p, ry_p in rim_pts[:5]:
        c.line(23, 4, int(round(rx_p)), int(round(ry_p)), cr[3] if rx_p > 23 else cr[6])
    # Scalloped canvas valance flaps hanging along front umbrella rim (y=14..20)
    c.line(4, 14, 10, 18, cr[4])
    c.line(10, 18, 23, 19, cr[4])
    c.line(24, 19, 37, 18, cr[3])
    c.line(37, 18, 43, 14, cr[2])
    for vx, vy in ((7, 17), (14, 19), (20, 20), (27, 20), (33, 19), (40, 17)):
        c.hline(vx, vx + 1, vy, cr[3] if vx > 23 else cr[5])

    # Wooden finial cap at umbrella apex
    c.rect(23, 2, 24, 4, cd[5])
    c.px(23, 2, cd[6])

    c.outline_silhouette(wd[0], 2, 1, 45, 45)
    c.shadow_ellipse(24.5, 43.5, 14.0, 2.8, sh)
    return c


# ---------------------------------------------------------------------------
# 2. mc-w03-ter-dek (4x2 = 64x32, Class B)
# Two-tier stepped cedar-wood outdoor campus amphitheater seating deck with built-in cushions.
# ---------------------------------------------------------------------------
def make_ter_dek() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cd = R["cedar"]
    wd = R["wood"]
    fw = R["floorwood"]
    nv = R["navy"]
    tl = R["teal"]
    og = R["orange"]
    wh = R["white"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # TIER 2 (Upper Stepped Amphitheater Deck: x=4..59, y=4..15)
    # 3/4 Horizontal Cedar Plank Top Plane (6px deep: y=4..9)
    c.rect(4, 4, 59, 9, cd[5])
    c.hline(4, 59, 4, cd[6])
    c.hline(5, 58, 6, fw[3])
    c.hline(5, 58, 8, fw[3])
    c.hline(4, 59, 9, cd[6])  # bullnose step edge
    # Vertical cedar slat riser face under upper tier (y=10..15)
    c.rect(4, 10, 59, 15, cd[3])
    c.hline(4, 59, 10, wd[1])  # under-lip shadow
    for sx in range(6, 58, 3):
        c.vline(sx, 11, 15, wd[2])

    # Built-in weatherproof seat cushions on upper tier (navy & teal) + student backpack
    c.rect(8, 5, 18, 8, nv[3])
    c.hline(8, 18, 5, nv[4])
    c.rect(38, 5, 48, 8, tl[3])
    c.hline(38, 48, 5, tl[4])
    # Student orange canvas daypack & textbook left on upper tier (x=51..56, y=3..8)
    c.rect(51, 4, 55, 8, og[3])
    c.hline(52, 54, 3, og[4])
    c.px(53, 6, wh[6])

    # TIER 1 (Lower Wide Stepped Seating Deck: x=3..60, y=15..28)
    # 3/4 Horizontal Cedar Plank Top Plane (7px deep: y=15..21)
    c.rect(3, 15, 60, 21, cd[5])
    c.hline(3, 60, 15, cd[4])
    c.hline(4, 59, 17, fw[3])
    c.hline(4, 59, 19, fw[3])
    c.hline(3, 60, 21, cd[6])  # lower bullnose edge

    # Built-in weatherproof seat cushions on lower tier + open laptop/book
    c.rect(12, 16, 23, 20, tl[3])
    c.hline(12, 23, 16, tl[4])
    c.rect(42, 16, 53, 20, nv[3])
    c.hline(42, 53, 16, nv[4])

    # Lower vertical slatted cedar riser & dark-steel plinth frame (y=22..28)
    c.rect(3, 22, 60, 27, cd[3])
    c.hline(3, 60, 22, wd[1])
    for sx in range(5, 59, 3):
        c.vline(sx, 23, 27, wd[2])
    c.hline(3, 60, 28, kr[2])  # dark steel recessed base rail

    # Central Recessed Amphitheater Step-Stairway cutting cleanly down both tiers (x=27..36)
    # Mid step tread (y=11..14)
    c.rect(27, 11, 36, 14, cd[5])
    c.hline(27, 36, 11, cd[6])
    c.hline(27, 36, 14, wd[2])
    # Lower step tread (y=22..26)
    c.rect(27, 22, 36, 25, cd[5])
    c.hline(27, 36, 22, cd[6])
    c.rect(27, 26, 36, 28, wd[2])

    c.outline_silhouette(wd[0], 1, 2, 62, 29)
    c.shadow_under(4, 61, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 3. mc-w03-ter-brg (4x2 = 64x32, Class B)
# Gentle arched timber garden footbridge with slatted railings spanning a campus koi pond.
# ---------------------------------------------------------------------------
def make_ter_brg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cd = R["cedar"]
    wd = R["wood"]
    fw = R["floorwood"]
    dw = R["darkwood"]
    sn = R["stone"]
    yl = R["yellow"]
    sh = R["asphalt"][0]

    def arch_lift(x: int) -> int:
        u = (x - 31.5) / 28.5
        return max(0, int(round(5.0 * (1.0 - u * u))))

    # Carved gray-stone bridge abutment blocks at left (x=2..6) and right (x=57..61) banks
    for ax in (2, 57):
        c.rect(ax, 15, ax + 4, 28, sn[3])
        c.hline(ax, ax + 4, 15, sn[5])
        c.vline(ax, 15, 28, sn[4])

    # 1) Back Slatted Timber Railing (3/4 recessed behind walkway, y = 8-lift .. 14-lift)
    for x in range(5, 59):
        lf = arch_lift(x)
        yt = 8 - lf
        c.px(x, yt, cd[5])       # top back handrail
        c.px(x, yt + 3, wd[3])   # mid rail
        if (x - 5) % 4 == 0:
            c.vline(x, yt + 1, yt + 6, wd[2])  # vertical balusters

    # Back newel posts with brass caps
    for px_p in (5, 18, 31, 44, 58):
        lf = arch_lift(px_p)
        c.rect(px_p, 6 - lf, px_p + 1, 14 - lf, wd[3])
        c.hline(px_p, px_p + 1, 6 - lf, yl[4])

    # 2) Wide 3/4 Arched Transverse-Plank Timber Walkway Deck (9px visible width: y = 14-lift .. 22-lift)
    for x in range(4, 60):
        lf = arch_lift(x)
        yd0 = 14 - lf
        yd1 = 22 - lf
        is_seam = (x % 3 == 0)
        c.vline(x, yd0, yd1, wd[3] if is_seam else cd[5])
        if not is_seam:
            c.px(x, yd0, cd[4])
            c.px(x, yd0 + 2, cd[6])

    # 3) Arched Timber Stringer Girder Beam beneath front edge (y = 23-lift .. 26-lift)
    for x in range(5, 59):
        lf = arch_lift(x)
        yg = 23 - lf
        c.px(x, yg, fw[3])
        c.vline(x, yg + 1, yg + 3, wd[2])
        c.px(x, yg + 3, dw[1])

    # 4) Foreground Slatted Timber Railing & Newel Posts (y = 14-lift .. 23-lift)
    for x in range(5, 59):
        lf = arch_lift(x)
        yt = 15 - lf
        c.px(x, yt, cd[6])       # sunlit front handrail top
        c.px(x, yt + 1, cd[4])
        c.px(x, yt + 4, cd[4])   # mid rail
        if (x - 7) % 4 == 0:
            c.vline(x, yt + 2, yt + 7, cd[3])

    for px_p in (5, 18, 31, 44, 58):
        lf = arch_lift(px_p)
        c.rect(px_p, 13 - lf, px_p + 1, 24 - lf, cd[4])
        c.vline(px_p, 14 - lf, 23 - lf, cd[5])
        c.hline(px_p, px_p + 1, 13 - lf, yl[5])

    c.outline_silhouette(dw[0], 1, 0, 62, 29)
    c.shadow_under(3, 8, 28, 29, sh)
    c.shadow_under(56, 62, 28, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 4. mc-w03-ter-ltx (2x2 = 32x32, Class B, decal=True)
# Cluster of notched green lily pads floating beside blooming pink campus pond lotus flowers.
# ---------------------------------------------------------------------------
def make_ter_ltx() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fl = R["foliage"]
    gr = R["green"]
    pk = R["pink"]
    yl = R["yellow"]
    wh = R["white"]
    gl = R["glass"]

    # Helper to draw a flat floating 3/4 elliptical lily pad with a V-notch & subtle leaf veins (NO drop shadow!)
    def lily_pad(cx: float, cy: float, rx: float, ry: float, notch_dir: str) -> None:
        # Flush 1px dark-green water contact rim + lush pad interior
        c.ellipse(cx, cy, rx, ry, fl[2])
        c.ellipse(cx, cy - 0.3, rx - 0.8, ry - 0.6, fl[4])
        c.ellipse(cx - 0.6, cy - 0.5, rx * 0.55, ry * 0.55, fl[5])
        # Subtle radial veins
        c.px(int(cx - 2), int(cy), gr[3])
        c.px(int(cx + 2), int(cy), gr[3])
        c.px(int(cx), int(cy + 1), gr[3])
        # Carve out authentic pie-wedge V-notch back to transparent alpha (0,0,0,0)
        ix, iy = int(round(cx)), int(round(cy))
        if notch_dir == "right":
            for dx in range(1, int(rx) + 2):
                c.px(ix + dx, iy, None)
                if dx >= 2:
                    c.px(ix + dx, iy - 1, None)
        elif notch_dir == "left":
            for dx in range(1, int(rx) + 2):
                c.px(ix - dx, iy, None)
                if dx >= 2:
                    c.px(ix - dx, iy + 1, None)
        elif notch_dir == "down":
            for dy in range(1, int(ry) + 2):
                c.px(ix, iy + dy, None)
                if dy >= 2:
                    c.px(ix + 1, iy + dy, None)

    # Four organic notched green lily pads floating flat on water
    lily_pad(10.0, 10.5, 6.2, 4.0, "left")
    lily_pad(22.5, 10.0, 5.5, 3.6, "right")
    lily_pad(10.5, 22.0, 5.8, 3.8, "down")
    lily_pad(22.0, 21.5, 6.4, 4.2, "right")

    # Dewdrop water glints on lily pads
    c.px(8, 9, gl[6])
    c.px(21, 9, gl[6])

    # Blooming Multi-Petaled Pink Lotus Blossom #1 (center-left: cx=14, cy=14)
    c.ellipse(14.0, 14.5, 3.6, 2.5, pk[3])
    for px_l, py_l in ((11, 14), (17, 14), (12, 12), (16, 12), (14, 12), (13, 16), (15, 16)):
        c.px(px_l, py_l, pk[4])
    for px_h, py_h in ((12, 13), (14, 13), (16, 13), (13, 15), (15, 15)):
        c.px(px_h, py_h, pk[5])
    c.px(14, 11, wh[6])
    # Golden lotus receptacle heart
    c.rect(13, 14, 14, 14, yl[5])
    c.px(14, 14, yl[4])

    # Blooming Pink Lotus Blossom #2 (lower-right: cx=21, cy=19)
    c.ellipse(21.0, 19.5, 3.2, 2.2, pk[3])
    for px_l, py_l in ((19, 19), (23, 19), (20, 18), (22, 18), (21, 21)):
        c.px(px_l, py_l, pk[5])
    c.px(21, 17, wh[6])
    c.px(21, 19, yl[5])

    # Unopened Pink Lotus Bud (upper-right: x=24..25, y=6..8)
    c.rect(24, 7, 25, 8, pk[4])
    c.px(24, 6, pk[5])
    c.px(25, 8, fl[3])
    return c


# ---------------------------------------------------------------------------
# 5. mc-w03-ter-dck (2x2 = 32x32, Class B)
# Cute pair of sculpted bronze campus ducks perched beside a small wooden ecology info sign.
# ---------------------------------------------------------------------------
def make_ter_dck() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ch = R["cha"]
    sr = R["straw"]
    md = R["midori"]
    sn = R["stone"]
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    fl = R["foliage"]
    tl = R["teal"]
    sh = R["asphalt"][0]

    # RIGHT-BACK: Small Sloped Wooden Campus Ecology Info Lectern Sign (x=18..29, y=5..24)
    # Single sturdy cedar post anchored in small stone/turf collar (x=23..24, y=14..24)
    c.ellipse(23.5, 24.0, 3.2, 1.5, sn[3])
    c.rect(23, 14, 24, 23, wd[3])
    c.vline(23, 14, 23, cd[4])
    # Sloped 3/4 Wooden Lectern Plaque (x=18..29, y=6..14 -> tilted face readable in 3/4!)
    c.rect(18, 6, 29, 14, cd[4])
    c.hline(18, 29, 6, cd[6])
    c.hline(18, 29, 14, wd[2])
    # Illustrated cream ecology panel inside wooden bezel (x=19..28, y=7..12)
    c.rect(19, 7, 28, 12, cr[5])
    c.rect(20, 8, 23, 10, tl[4])   # tiny pond diagram
    c.px(21, 9, sr[5])             # tiny duck icon on sign
    c.hline(25, 27, 8, wd[3])      # info text lines
    c.hline(25, 27, 10, wd[3])
    c.hline(20, 27, 11, fl[4])

    # LEFT-FRONT: Sculpted Patina-Bronze Mother Campus Duck on Carved Stone Plinth (x=3..15, y=12..27)
    # Natural flat gray-stone plinth base (cx=9.5, cy=25.5, rx=6.0, ry=2.4)
    c.ellipse(9.5, 25.8, 6.0, 2.3, sn[2])
    c.ellipse(9.5, 25.0, 5.6, 2.0, sn[4])
    c.hline(6, 12, 24, sn[5])

    # Bronze webbed feet
    c.hline(8, 11, 24, ch[5])
    # Plump sculpted bronze duck body (cx=9.0, cy=20.5, rx=4.8, ry=3.0) with upturned tail feathers
    c.ellipse(9.0, 20.5, 4.6, 2.8, ch[4])
    c.ellipse(8.5, 19.8, 3.4, 2.0, ch[6])
    # Upturned bronze tail on left (x=4..5, y=18..20)
    c.px(4, 18, ch[5])
    c.px(5, 19, ch[6])
    # Sculpted folded wing highlight + subtle verdigris patina crease
    c.hline(7, 10, 20, sr[5])
    c.hline(7, 10, 21, md[4])
    # Graceful bronze neck & head facing right-front (x=11..14, y=14..19)
    c.rect(11, 15, 13, 19, ch[5])
    c.ellipse(12.2, 15.0, 2.0, 1.8, ch[6])
    c.px(11, 14, sr[5])         # polished golden-bronze crown sheen!
    c.px(12, 15, ch[1])         # sculpted eye
    c.hline(14, 15, 15, sr[4])  # polished bronze duck bill!

    # FOREGROUND-RIGHT: Cute Little Sculpted Bronze Duckling waddling beside parent (x=15..22, y=21..28)
    c.ellipse(18.5, 27.5, 3.5, 1.4, sn[4])
    c.ellipse(18.2, 25.2, 2.6, 1.8, ch[5])
    c.px(17, 24, sr[5])
    c.rect(19, 22, 20, 24, ch[6])
    c.px(19, 22, sr[5])         # polished duckling head
    c.px(21, 23, sr[4])         # tiny bill

    c.outline_silhouette(ch[0], 2, 4, 30, 29)
    c.shadow_under(5, 26, 28, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 6. mc-w03-ter-lnt (1x2 = 16x32, Class A)
# Low dark-bronze architectural campus garden path bollard light emitting a warm golden glow.
# ---------------------------------------------------------------------------
def make_ter_lnt() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ch = R["cha"]
    kr = R["kuro"]
    sn = R["stone"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Stone/cast-bronze mounting pad at base (x=4..11, y=26..29)
    c.ellipse(7.5, 28.0, 4.2, 1.8, sn[3])
    c.ellipse(7.5, 27.4, 3.5, 1.4, kr[3])

    # Lower architectural dark-bronze bollard shaft (x=5..10, y=16..27)
    c.rect(5, 16, 10, 27, ch[1])
    c.vline(5, 16, 27, ch[3])
    c.vline(6, 16, 27, ch[4])
    c.vline(10, 16, 27, kr[1])

    # Louvered lantern chamber housing (x=5..10, y=11..15)
    c.rect(5, 11, 10, 15, ch[2])

    # 3/4 Chamfered Dark-Bronze Cap Hood on top (x=4..11, y=8..10 -> clear 3px 3/4 cap!)
    c.rect(4, 8, 11, 10, ch[3])
    c.hline(5, 10, 8, ch[5])
    c.hline(4, 11, 9, ch[4])
    c.hline(4, 11, 10, ch[1])

    c.outline_silhouette(kr[0], 2, 7, 13, 30)
    c.shadow_ellipse(8.3, 29.2, 4.5, 1.5, sh)

    # Warm Golden Bollard Glow & Architectural Louver Fins drawn AFTER outline_silhouette!
    c.rect(6, 11, 9, 15, yl[5])
    c.vline(7, 11, 15, wh[6])
    c.vline(9, 11, 15, og[4])
    # Fine bronze louver rib line across glowing window
    c.hline(6, 9, 13, ch[3])
    # Warm golden rim reflection on upper & lower bevels
    c.hline(6, 9, 16, og[4])
    c.px(7, 16, yl[4])
    return c


# ---------------------------------------------------------------------------
# 7. mc-w03-ter-swg (3x3 = 48x48, Class B)
# Canopy-roofed cedar wooden garden porch swing bench suspended by steel chains.
# ---------------------------------------------------------------------------
def make_ter_swg() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cd = R["cedar"]
    wd = R["wood"]
    fw = R["floorwood"]
    st = R["steel"]
    cr = R["cream"]
    md = R["midori"]
    og = R["orange"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Rear splayed A-frame legs (3/4 depth offset: slightly inward & darker wood)
    c.line(9, 13, 7, 40, wd[2])
    c.line(10, 13, 8, 40, wd[3])
    c.line(38, 13, 40, 40, wd[2])
    c.line(37, 13, 39, 40, wd[1])
    # Rear top crossbar under canopy
    c.hline(8, 39, 14, wd[2])

    # Galvanized steel suspension chains hanging from top beam to swing bench (x=13, x=34, y=14..28)
    for cx_ch in (13, 34):
        for cy_ch in range(14, 28):
            c.px(cx_ch, cy_ch, st[6] if cy_ch % 2 == 0 else st[3])
        # Rear V-chain branch
        c.line(cx_ch, 15, cx_ch + (1 if cx_ch < 24 else -1), 23, st[4])

    # Suspended 2-Seater Slatted Cedar Porch Swing Bench (x=12..35, y=21..35)
    # Slatted wooden backrest (y=21..28)
    c.rect(13, 21, 34, 28, wd[2])
    c.hline(13, 34, 21, cd[6])
    for sy in (23, 25, 27):
        c.hline(14, 33, sy, cd[5])
    # Cozy terracotta-orange & cream throw cushion resting in left corner of swing
    c.rect(14, 24, 18, 28, og[3])
    c.hline(14, 17, 24, og[4])
    c.px(16, 26, cr[6])

    # 3/4 Horizontal Slatted Seat Pan (5px deep: y=29..33, x=12..35)
    c.rect(12, 29, 35, 33, cd[4])
    c.hline(13, 34, 29, cd[5])
    c.hline(13, 34, 31, cd[6])
    c.hline(12, 35, 33, fw[3])
    c.hline(12, 35, 34, wd[2])  # front apron beneath swing seat
    # Curved cedar armrests at left (x=12..13) & right (x=34..35)
    c.rect(12, 26, 13, 32, cd[5])
    c.px(12, 26, cd[6])
    c.rect(34, 26, 35, 32, cd[4])
    c.px(34, 26, cd[5])

    # Foreground Splayed A-Frame Cedar Timber Legs (left x=4..10, right x=37..43, y=13..43)
    c.line(8, 13, 4, 43, cd[5])
    c.line(9, 13, 5, 43, cd[4])
    c.line(9, 13, 11, 42, wd[3])
    c.hline(6, 10, 31, cd[4])  # A-frame cross brace left

    c.line(39, 13, 43, 43, cd[4])
    c.line(38, 13, 42, 43, wd[3])
    c.line(38, 13, 36, 42, wd[2])
    c.hline(37, 41, 31, cd[3])  # A-frame cross brace right

    # 3/4 Pitched Sage-and-Cream Striped Sun-Canopy Roof (x=3..44, y=3..14 -> 11px deep 3/4 canopy!)
    # Cedar ridge pole at top (y=3..4, x=5..42)
    for x in range(3, 45):
        stripe_sage = ((x - 3) // 3) % 2 == 0
        # Back slope hint (y=4..5) + broad front-facing 3/4 canopy slope (y=5..12)
        if 5 <= x <= 42:
            c.px(x, 4, md[5] if stripe_sage else wh[6])
        c.vline(x, 5, 12, md[4] if stripe_sage else cr[5])
        c.px(x, 5, md[5] if stripe_sage else cr[6])
        # Scalloped valance hem at y=13..14
        c.px(x, 13, md[3] if stripe_sage else cr[4])
        if (x % 3) != 2:
            c.px(x, 14, md[2] if stripe_sage else cr[3])
    # Cedar ridge beam cap & end finials
    c.hline(5, 42, 3, cd[6])
    c.px(4, 3, fw[4])
    c.px(43, 3, fw[3])

    c.outline_silhouette(wd[0], 2, 2, 45, 45)
    c.shadow_under(5, 13, 43, 45, sh)
    c.shadow_under(36, 44, 43, 45, sh)
    c.shadow_under(14, 34, 43, 44, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w03-ter-hmk (3x2 = 48x32, Class B)
# Curved laminated-wood freestanding hammock stand strung with a striped canvas sling.
# ---------------------------------------------------------------------------
def make_ter_hmk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    fw = R["floorwood"]
    cr = R["cream"]
    bl = R["blue"]
    og = R["orange"]
    st = R["steel"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Transverse 3/4 laminated cedar stabilizer feet at bottom (x=10..15 and x=32..37, y=24..28)
    for fx in (11, 33):
        c.line(fx + 2, 24, fx - 1, 28, cd[5])
        c.line(fx + 3, 24, fx, 28, wd[3])
        c.hline(fx - 1, fx + 1, 28, wd[2])

    # Sweeping Crescent Laminated-Cedar Arc Stand Beam (x=3..44, y=10..27)
    for x in range(3, 45):
        u = (x - 23.5) / 20.5  # -1..+1
        y_arc = int(round(26.5 - 16.0 * (u * u)))
        c.px(x, y_arc, cd[6] if x < 28 else cd[5])
        c.px(x, y_arc + 1, cd[4])
        c.px(x, y_arc + 2, wd[2])
    # Steel end-cap hooks at tips (3,10) and (44,10)
    c.rect(3, 9, 4, 11, st[5])
    c.rect(43, 9, 44, 11, st[4])

    # Braided white suspension ropes & hardwood spreader bars (x=5..11 and x=36..42)
    c.line(5, 10, 10, 12, cr[5])
    c.line(5, 11, 10, 15, cr[4])
    c.line(42, 10, 37, 12, cr[5])
    c.line(42, 11, 37, 15, cr[4])
    # 3/4 slanted cedar spreader bars
    c.line(11, 11, 10, 16, fw[4])
    c.line(36, 11, 37, 16, fw[3])

    # Gently Sagging 3/4 Striped Canvas Hammock Sling (x=11..36, y=11..21)
    for x in range(11, 37):
        u = (x - 23.5) / 12.5
        sag = int(round(4.5 * (1.0 - u * u)))
        yt = 11 + sag          # back edge of hammock bed
        yb = 16 + sag          # rolled front lip of hammock bed
        band = ((x - 11) // 3) % 3
        if band == 0:
            c_top, c_lip = cr[5], cr[3]
        elif band == 1:
            c_top, c_lip = bl[4], bl[2]
        else:
            c_top, c_lip = og[4], og[3]
        c.vline(x, yt, yb - 1, c_top)
        c.px(x, yt, wh[6] if band == 0 else c_top)
        c.px(x, yb, c_lip)  # 3/4 rolled front fabric hem

    # Soft cream canvas head pillow nestled on left end of hammock (x=12..15, y=11..14)
    c.rect(12, 12, 15, 14, cr[6])
    c.hline(12, 15, 12, wh[6])
    c.hline(12, 15, 14, cr[4])

    c.outline_silhouette(wd[0], 1, 7, 46, 29)
    c.shadow_under(9, 39, 28, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w03-ter-fnt (1x2 = 16x32, Class A)
# Carved gray-stone outdoor park drinking fountain with brass spout and low basin.
# ---------------------------------------------------------------------------
def make_ter_fnt() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    sn = R["stone"]
    pv = R["pavement"]
    yl = R["yellow"]
    ch = R["cha"]
    gl = R["glass"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Stepped carved stone base plinth (x=3..12, y=26..29)
    c.rect(3, 27, 10, 29, sn[3])
    c.hline(3, 9, 27, sn[5])

    # Fluted carved gray-stone pedestal column (x=4..9, y=12..27)
    c.rect(4, 12, 9, 27, sn[4])
    c.vline(4, 12, 27, sn[5])
    c.vline(5, 12, 27, sn[6])
    c.vline(7, 13, 26, pv[3])  # carved flute groove
    c.vline(9, 12, 27, sn[2])
    # Brass push-button valve on front-left of shaft
    c.px(5, 16, yl[5])
    c.px(5, 17, ch[5])

    # Low Pet Water-Bowl Basin projecting at bottom-right (cx=10.5, cy=26.5)
    c.ellipse(10.5, 27.2, 3.2, 1.8, sn[2])
    c.ellipse(10.5, 26.5, 3.2, 1.6, sn[5])
    c.ellipse(10.5, 26.5, 2.2, 1.0, gl[4])
    c.px(10, 26, gl[6])

    # Upper 3/4 Sculpted Elliptical Stone Drinking Basin (cx=6.5, cy=9.5, rx=4.5, ry=2.4)
    c.ellipse(6.5, 10.8, 4.2, 2.2, sn[3])
    c.ellipse(6.5, 9.5, 4.6, 2.3, sn[6])
    c.ellipse(6.5, 9.6, 3.4, 1.4, gl[3])  # stainless/wet basin interior
    c.px(6, 10, gl[5])

    # Brass bubbler spout guard on back-right rim of upper bowl (x=8..9, y=7..9)
    c.vline(8, 7, 9, yl[4])
    c.px(8, 7, yl[5])

    c.outline_silhouette(sn[0], 1, 5, 14, 30)
    c.shadow_under(4, 14, 29, 30, sh)

    # Tiny sparkling drinking-water arc drawn AFTER outline_silhouette
    c.px(7, 6, wh[6])
    c.px(6, 7, gl[6])
    c.px(5, 8, gl[5])
    return c


# ---------------------------------------------------------------------------
# 10. mc-w03-ter-stp (3x2 = 48x32, Class B, decal=True)
# Flat trio of natural irregular gray granite garden stepping stones laid across lawn.
# ---------------------------------------------------------------------------
def make_ter_stp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pv = R["pavement"]
    ln = R["lane"]

    # Flat walkable garden granite stepping stones (NO elevated walls, NO cast shadow, NO grass halo!)
    stones = [
        # Left-lower stepping stone
        (10.0, 19.0, [(4, 18), (6, 14), (13, 14), (16, 17), (15, 22), (11, 24), (5, 23)]),
        # Center-upper stepping stone
        (24.0, 12.0, [(18, 12), (20, 8), (27, 7), (30, 10), (30, 15), (25, 17), (19, 16)]),
        # Right-lower stepping stone
        (38.0, 18.0, [(32, 17), (35, 13), (41, 13), (44, 16), (43, 21), (39, 23), (33, 22)]),
    ]

    for cx_s, cy_s, pts in stones:
        # Flush 1px darker granite rim (pavement[2])
        c.poly(pts, pv[2])
        # Inset natural flat granite face using low-contrast lane/pavement tones
        inner_pts = [
            (cx_s + (px_i - cx_s) * 0.84, cy_s + (py_i - cy_s) * 0.80)
            for px_i, py_i in pts
        ]
        c.poly(inner_pts, ln[3])
        # Subtle top-left sunlit granite mineral face & low-contrast quartz speckles
        ix0, iy0 = int(cx_s - 5), int(cy_s - 4)
        for y in range(iy0, iy0 + 9):
            for x in range(ix0, ix0 + 11):
                if 0 <= x < c.w and 0 <= y < c.h and tuple(c.buf[y, x]) == ln[3]:
                    h = (x * 11 + y * 17) % 9
                    if x < cx_s and y < cy_s and h in (0, 1, 2):
                        c.px(x, y, ln[5])
                    elif h == 4:
                        c.px(x, y, ln[4])
                    elif h == 7:
                        c.px(x, y, ln[1])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w03-ter-umb", 3, 3, "Class B", make_ter_umb),
    ("mc-w03-ter-dek", 4, 2, "Class B", make_ter_dek),
    ("mc-w03-ter-brg", 4, 2, "Class B", make_ter_brg),
    ("mc-w03-ter-ltx", 2, 2, "Class B (decal)", make_ter_ltx),
    ("mc-w03-ter-dck", 2, 2, "Class B", make_ter_dck),
    ("mc-w03-ter-lnt", 1, 2, "Class A", make_ter_lnt),
    ("mc-w03-ter-swg", 3, 3, "Class B", make_ter_swg),
    ("mc-w03-ter-hmk", 3, 2, "Class B", make_ter_hmk),
    ("mc-w03-ter-fnt", 1, 2, "Class A", make_ter_fnt),
    ("mc-w03-ter-stp", 3, 2, "Class B (decal)", make_ter_stp),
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
    cell_w, cell_h = 360, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC03 Modern Campus - Batch mc03_b07 Terrace Cafe, Pond & Garden (4x QA | fable-city.json)",
        fill=(235, 232, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 30, 42, 255),
            outline=(70, 74, 94, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 47, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 79, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 79, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 110, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 41, 56, 255), outline=(112, 118, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 236, 246, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 174, 196, 255))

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
            raise ValueError(f"{item_id}: objectgen_v2 verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("mc03_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
