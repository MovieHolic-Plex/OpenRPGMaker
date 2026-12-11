#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI03 batch si03_b08.

Slug: si03_aether_flora_cloud_wild / Batch: si03_b08
Title: 하늘섬 통나무·로프 현수교·절벽 전망대·바람 쉼터 (10)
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: int, col: RGBA) -> None:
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
# 1. si-w03-brg-rop (5x2 = 80x32, Class B)
# Swaying cedar-plank sky-suspension bridge strung with cream hemp cables and blue pennants.
# ---------------------------------------------------------------------------
def make_brg_rop() -> Canvas:
    c = Canvas(5, 2)  # 80x32
    cd = R["cedar"]
    wd = R["wood"]
    st = R["straw"]
    kn = R["kinari"]
    cr = R["cream"]
    sn = R["stone"]
    bl = R["blue"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]

    def sag_at(x: float) -> int:
        t = (x - 39.5) / 30.0
        t = max(-1.0, min(1.0, t))
        return int(round(3.0 * (1.0 - t * t)))

    # Back cliff-edge limestone anchor pads & back timber posts (x=4..9 and x=70..75)
    for ax in (4, 70):
        c.rect(ax, 10, ax + 5, 16, sn[3])
        c.hline(ax, ax + 5, 10, cr[5])
        # Back cedar post (y=3..14)
        c.rect(ax + 1, 3, ax + 3, 14, wd[2])
        c.vline(ax + 1, 3, 13, cd[5])
        c.hline(ax + 1, ax + 3, 3, og[4])  # brass cap

    # Back handrail hemp cable + vertical dropper ropes (drawn behind deck planks)
    for x in range(8, 72):
        yc = 5 + sag_at(x)
        c.px(x, yc, kn[4])
        c.px(x, yc + 1, st[3])
        if x % 8 == 3:
            y_deck = 12 + sag_at(x)
            c.vline(x, yc + 2, y_deck, st[2])

    # Back & front lower deck stringer cables
    for x in range(8, 72):
        yd = 12 + sag_at(x)
        c.px(x, yd + 1, st[3])
        c.px(x, yd + 7, st[2])

    # 13 individual spaced 3/4 cedar planks across catenary span (x=10..69)
    for idx_p, px0 in enumerate(range(10, 68, 5)):
        px1 = px0 + 3
        yd = 11 + sag_at(px0 + 1.5)
        # 8px deep 3/4 top plank surface + 2px front thickness face
        c.rect(px0, yd, px1, yd + 7, cd[4] if idx_p % 2 == 0 else cd[3])
        c.vline(px0, yd, yd + 7, cd[5])
        c.hline(px0, px1, yd, cd[6])
        c.hline(px0, px1, yd + 7, cd[5])  # 1px front plank bevel
        c.rect(px0, yd + 8, px1, yd + 9, wd[2])  # 2px front plank thickness
        # Rope lashing knots along front & back of plank
        c.px(px0 + 1, yd + 1, st[5])
        c.px(px0 + 1, yd + 6, st[5])

    # Front cliff-edge limestone anchor blocks & front timber posts (x=3..8 and x=71..76)
    for ax in (3, 71):
        c.rect(ax, 18, ax + 5, 27, sn[2])
        c.rect(ax, 18, ax + 5, 21, cr[4])
        c.hline(ax, ax + 5, 18, cr[6])
        # Front cedar post (y=9..26)
        c.rect(ax + 1, 9, ax + 4, 26, wd[2])
        c.vline(ax + 1, 9, 25, cd[5])
        c.vline(ax + 2, 9, 25, cd[4])
        c.rect(ax + 1, 9, ax + 4, 10, og[4])
        c.px(ax + 1, 9, yl[5])

    # Front catenary cream-hemp handrail cable (y=12..16) + vertical droppers + fluttering sky-pennants!
    for x in range(8, 72):
        yf = 12 + sag_at(x)
        c.px(x, yf, wh[5])
        c.px(x, yf + 1, st[4])
        if x % 8 == 5:
            yd_front = 18 + sag_at(x)
            c.vline(x, yf + 2, yd_front, st[3])

    # Fluttering azure-blue & golden triangular pennants along front cable
    pennants = [
        (18, bl[5], bl[3]),
        (28, og[5], og[3]),
        (39, bl[5], wh[6]),
        (50, og[5], og[3]),
        (60, bl[5], bl[3]),
    ]
    for px_f, hi_c, lo_c in pennants:
        yp = 14 + sag_at(px_f)
        c.hline(px_f - 2, px_f + 2, yp, hi_c)
        c.hline(px_f - 1, px_f + 2, yp + 1, lo_c)
        c.hline(px_f, px_f + 1, yp + 2, hi_c)
        c.px(px_f + 1, yp + 3, lo_c)

    c.outline_silhouette(wd[0])
    c.shadow_under(3, 10, 28, 29, sn[1])
    c.shadow_under(69, 76, 28, 29, sn[1])
    return c


# ---------------------------------------------------------------------------
# 2. si-w03-brg-dkk (4x3 = 64x48, Class B)
# Cantilevered cedar observation balcony jutting over the clouds with brass rail and spyglass.
# ---------------------------------------------------------------------------
def make_brg_dkk() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    sn = R["stone"]
    cr = R["cream"]
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    wh = R["white"]

    # Cliff-edge dressed pale-limestone anchor wall at top/back (x=6..57, y=5..13)
    c.chamfer_rect(6, 5, 57, 13, 1, sn[3])
    c.rect(7, 5, 56, 9, cr[5])
    c.hline(7, 56, 5, cr[6])
    for jx in range(14, 55, 10):
        c.vline(jx, 5, 12, sn[2])

    # Under-deck cantilevered timber & brass diagonal support trusses jutting out over open sky (y=29..43)
    for bx in (13, 25, 38, 50):
        # Vertical wall bracket plate at back + angled cantilever strut
        c.rect(bx - 1, 31, bx + 2, 42, wd[1])
        c.vline(bx, 31, 41, wd[3])
        c.line(bx - 1, 39, bx + 2, 31, cd[4])
        # Brass bolt gusset
        c.rect(bx - 1, 31, bx + 1, 33, og[3])
        c.px(bx, 31, yl[5])

    # Wide cantilevered 3/4 cedar plank observation deck (x=8..55, y=10..31)
    c.rect(8, 10, 55, 31, wd[2])
    c.rect(9, 10, 54, 27, cd[4])  # 18px deep 3/4 deck top plane!
    # Crisp horizontal deck board seams & staggered plank joints
    for py in range(12, 27, 3):
        c.hline(9, 54, py, fw[2])
        c.hline(9, 54, py + 1, cd[5] if py < 20 else cd[4])
        for jx in range(13 + (py % 6), 52, 11):
            c.vline(jx, py - 1, py + 1, fw[2])
    # Thick front cedar fascia beam (y=28..31)
    c.hline(8, 55, 27, cd[6])  # front edge highlight
    c.rect(8, 28, 55, 31, fw[1])
    c.hline(9, 54, 29, fw[3])
    # Brass trim studs along front fascia
    for rx in range(12, 54, 8):
        c.px(rx, 29, og[5])

    # Ornate golden-brass balustrade railing around left, right, and front perimeter!
    # Left & right side railings (x=9..10 and x=53..54, y=7..27)
    for sx in (9, 54):
        c.vline(sx, 7, 27, og[4])
        for ry in range(10, 26, 4):
            c.hline(sx - 1, sx + 1, ry, yl[4])
    # Front brass railing posts & double handrail bars (y=19..27)
    c.hline(9, 54, 19, yl[5])
    c.hline(9, 54, 20, og[4])
    c.hline(9, 54, 23, og[3])
    for px_r in (9, 18, 27, 36, 45, 54):
        c.rect(px_r, 18, px_r + 1, 27, og[3])
        c.vline(px_r, 18, 27, yl[4])
        c.px(px_r, 17, yl[5])  # brass ball finial

    # Brass observation spyglass telescope on tripod at front-right (x=40..50, y=11..25)
    # Tripod legs on deck
    c.line(44, 16, 41, 23, wd[1])
    c.line(44, 16, 47, 23, wd[1])
    c.vline(44, 16, 24, cd[5])
    # Tilted gleaming brass spyglass barrel aimed toward bottom-right cloud vista
    c.thick_line(41, 13, 49, 17, 1, og[4])
    c.line(41, 12, 49, 16, yl[5])
    # Cyan crystal objective lens at front tip
    c.rect(49, 16, 50, 18, gl[5])

    c.outline_silhouette(wd[0])
    c.px(50, 16, wh[6])  # spyglass lens gleam after outline
    return c


# ---------------------------------------------------------------------------
# 3. si-w03-brg-pav (4x4 = 64x64, Class A)
# Breezy four-post wooden lookout gazebo topped with billowing white-and-blue canvas sail.
# ---------------------------------------------------------------------------
def make_brg_pav() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    sn = R["stone"]
    cr = R["cream"]
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    og = R["orange"]
    yl = R["yellow"]

    # 3/4 raised pale-marble & cedar gazebo platform base (x=7..56, y=41..56)
    c.chamfer_rect(7, 41, 56, 56, 2, sn[3])
    c.chamfer_rect(8, 41, 55, 51, 2, cd[4])  # 11px deep 3/4 planked floor top plane!
    for py in (43, 46, 49):
        c.hline(10, 53, py, fw[2])
        c.hline(10, 53, py + 1, cd[5])
    # White-marble fascia front elevation (y=52..56)
    c.hline(8, 55, 51, cr[6])
    c.rect(8, 52, 55, 55, cr[4])
    c.hline(8, 55, 55, sn[3])
    # Two projecting marble front steps at center (x=24..39, y=53..59)
    c.rect(24, 53, 39, 59, sn[2])
    c.rect(25, 53, 38, 55, wh[5])
    c.hline(25, 38, 53, wh[6])
    c.rect(25, 56, 38, 58, cr[4])
    c.hline(25, 38, 56, wh[5])

    # Back gazebo posts (x=13..15 and x=48..50, y=20..43) + back wooden rail
    for bx in (13, 48):
        c.rect(bx, 20, bx + 2, 43, wd[2])
        c.vline(bx, 20, 42, cd[4])
    c.rect(15, 37, 48, 39, wd[2])
    c.hline(15, 48, 37, cd[4])

    # Cozy cedar lookout bench inside gazebo (x=22..41, y=38..46)
    c.rect(22, 38, 41, 41, cd[3])
    c.hline(22, 41, 38, cd[5])
    c.rect(22, 42, 41, 44, cd[5])  # seat top plane
    c.rect(23, 44, 25, 47, wd[2])
    c.rect(38, 44, 40, 47, wd[2])

    # Front cedar balustrades flanking steps (x=12..23 and x=40..51, y=45..51)
    for rx0, rx1 in ((12, 23), (40, 51)):
        c.hline(rx0, rx1, 45, cd[6])
        c.hline(rx0, rx1, 46, cd[4])
        for px_b in range(rx0 + 2, rx1, 3):
            c.vline(px_b, 47, 51, cd[3])

    # Four front/outer corner posts (front-left x=9..11, front-right x=52..54, y=20..51)
    for fx in (9, 52):
        c.rect(fx, 20, fx + 2, 51, wd[2])
        c.vline(fx, 20, 50, cd[5])
        c.vline(fx + 1, 20, 50, cd[4])

    # Breezy tied-back sheer white wind-curtains draped on front posts (y=22..46)
    # Left curtain billowing slightly right
    c.poly([(9, 22), (16, 22), (13, 34), (14, 45), (9, 45)], cw[4])
    c.poly([(9, 22), (14, 22), (12, 34), (12, 44), (9, 44)], wh[5])
    c.vline(10, 23, 44, wh[6])
    c.hline(9, 13, 34, og[4])  # golden tieback sash
    # Right curtain billowing right in sky breeze
    c.poly([(48, 22), (55, 22), (57, 34), (55, 45), (51, 45)], cw[4])
    c.poly([(49, 22), (54, 22), (55, 34), (54, 44), (52, 44)], wh[5])
    c.hline(51, 56, 34, og[4])

    # Billowing 3/4 white-and-azure-striped canvas sail roof canopy (x=4..59, y=6..23)
    for ry in range(7, 22):
        t = (ry - 7) / 14.0
        half_w = int(round(12 + 16 * math.pow(t, 0.72)))
        rx0 = 31 - half_w
        rx1 = 32 + half_w
        for rx in range(rx0, rx1 + 1):
            # Alternating white & sky-blue radial sail panels
            band = ((rx - 31) // 5) % 2
            is_left_lit = rx <= 33
            if band == 0:
                col_s = wh[6] if (is_left_lit and ry < 17) else (wh[5] if is_left_lit else cw[4])
            else:
                col_s = bl[5] if (is_left_lit and ry < 16) else (bl[4] if is_left_lit else bl[3])
            c.px(rx, ry, col_s)

    # Scalloped canvas valance hem across front of sail roof (y=21..23)
    for sx in range(5, 59):
        scallop = 1 if ((sx // 4) % 2 == 0) else 0
        band = ((sx - 31) // 5) % 2
        hem_c = cw[4] if band == 0 else bl[3]
        c.px(sx, 21, wh[6] if band == 0 else bl[5])
        c.px(sx, 22, hem_c)
        if scallop:
            c.px(sx, 23, og[4])  # golden tassel trim along scallops!

    # Golden-brass spire mast finial & corner sail tension cleats
    c.rect(31, 4, 32, 7, og[4])
    c.px(31, 3, yl[5])
    c.px(4, 21, og[5])
    c.px(59, 21, og[5])

    c.outline_silhouette(wd[0])
    c.shadow_under(9, 56, 57, 58, sn[1])
    c.shadow_under(25, 40, 60, 61, sn[1])
    return c


# ---------------------------------------------------------------------------
# 4. si-w03-brg-swg (3x3 = 48x48, Class A)
# Charming timber swing frame hung with flower-twined ropes overlooking the sky.
# ---------------------------------------------------------------------------
def make_brg_swg() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cd = R["cedar"]
    wd = R["wood"]
    st = R["straw"]
    og = R["orange"]
    yl = R["yellow"]
    fl = R["foliage"]
    gn = R["green"]
    pk = R["pink"]
    bl = R["blue"]
    sn = R["stone"]

    # Mossy stone anchor pads for back legs (y=36..39) and front legs (y=40..44) — true 3/4 leg offset!
    for bx, by in ((11, 37), (36, 37), (6, 42), (41, 42)):
        c.ellipse(bx, by, 3.5, 1.8, sn[4])
        c.px(bx - 1, by, fl[4])

    # Back A-frame legs (darker/recessed for crisp 3/4 depth)
    c.thick_line(11, 9, 12, 37, 1, wd[2])
    c.thick_line(36, 9, 35, 37, 1, wd[2])
    # Side horizontal spreader braces connecting front and back legs
    c.line(8, 28, 12, 25, wd[3])
    c.line(39, 28, 35, 25, wd[2])

    # Front A-frame cedar legs (sunlit, stepping lower to y=42)
    c.thick_line(10, 9, 6, 42, 1, wd[3])
    c.line(9, 9, 5, 42, cd[5])
    c.thick_line(37, 9, 41, 42, 1, wd[2])
    c.line(36, 9, 40, 42, cd[4])

    # Sturdy 3/4 top cedar crossbeam (x=6..41, y=6..10)
    c.rect(6, 6, 41, 10, wd[2])
    c.rect(7, 6, 40, 8, cd[5])
    c.hline(7, 40, 6, cd[6])
    # Brass suspension collars & rings at x=18 and x=29
    for rx in (18, 29):
        c.rect(rx - 1, 6, rx + 1, 10, og[4])
        c.px(rx, 6, yl[5])
        c.px(rx, 11, og[5])

    # Twin hemp swing ropes twined with emerald vines & sky-blossoms (y=12..32)
    for rx in (18, 29):
        c.vline(rx, 12, 32, st[4])
        for vy in range(14, 30, 4):
            off = -1 if ((vy // 4) % 2 == 0) else 1
            c.px(rx + off, vy, fl[4])
            c.px(rx, vy + 1, gn[4])
            if vy in (14, 22):
                c.px(rx + off, vy - 1, pk[5] if rx == 18 else bl[5])
            elif vy == 26:
                c.px(rx + off, vy + 1, bl[5] if rx == 18 else pk[5])

    # Lush flowering vine garland draped on left & right corners of top beam
    for vx, vy in ((11, 10), (14, 9), (33, 9), (36, 10)):
        c.ellipse(vx, vy, 2.2, 1.8, fl[4])
        c.px(vx - 1, vy - 1, gn[5])
    c.px(12, 10, pk[5])
    c.px(35, 10, bl[5])

    # Suspended 3/4 cedar swing seat plank (x=15..32, y=31..35: 3px top + 2px front lip)
    c.rect(15, 31, 32, 35, wd[2])
    c.rect(16, 31, 31, 33, cd[5])
    c.hline(16, 31, 31, cd[6])
    c.hline(16, 31, 34, cd[3])
    # Rope knots through seat
    c.px(18, 32, st[5])
    c.px(29, 32, st[5])

    c.outline_silhouette(wd[0])
    # Ground cast shadow directly beneath suspended swing seat!
    c.shadow_ellipse(24, 42, 8, 2, sn[1])
    return c


# ---------------------------------------------------------------------------
# 5. si-w03-brg-pic (3x2 = 48x32, Class B)
# Sunlit cedar picnic table with attached benches, checkered blue cloth, and fruit basket.
# ---------------------------------------------------------------------------
def make_brg_pic() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    sn = R["stone"]

    # Back attached cedar bench peeking behind tabletop (x=8..39, y=8..11)
    c.rect(8, 8, 39, 11, wd[2])
    c.hline(9, 38, 8, cd[4])
    c.hline(9, 38, 9, cd[3])

    # Cross-frame timber legs & horizontal bench support stretcher (y=15..27)
    for lx in (12, 34):
        c.line(lx + 1, 16, lx - 2, 26, wd[2])
        c.line(lx, 16, lx - 3, 26, cd[4])
        c.line(lx, 16, lx + 3, 26, wd[2])
    c.rect(6, 21, 41, 22, wd[2])

    # Wide rectangular 3/4 cedar tabletop (x=7..40, y=9..18 — strict parallel edges, zero trapezoid!)
    c.rect(7, 9, 40, 18, wd[2])
    c.rect(8, 9, 39, 16, cd[5])  # 8px deep 3/4 tabletop plane
    c.hline(8, 39, 9, cd[6])
    c.hline(8, 39, 12, fw[3])  # plank seam
    c.hline(8, 39, 15, fw[3])
    c.hline(8, 39, 16, cd[6])  # crisp front edge highlight
    c.hline(8, 39, 17, fw[2])  # 2px front thickness

    # Sky-blue & white checkered picnic tablecloth draped across center of table (x=16..31, y=9..19)
    for ty in range(9, 20):
        for tx in range(16, 32):
            chk = ((tx // 2) + (ty // 2)) % 2 == 0
            if ty <= 16:
                col_t = wh[6] if chk else bl[4]
            else:
                # Draped front cloth overhang shaded 1 step darker
                col_t = cw[4] if chk else bl[2]
            c.px(tx, ty, col_t)

    # Small wicker picnic basket with golden peach + cyan sky-carafe on cloth
    c.rect(19, 8, 24, 12, ch[5])
    c.hline(19, 24, 8, ch[6])
    c.hline(20, 23, 7, og[5])  # golden fruit peeking out
    c.px(21, 7, yl[5])
    # Glowing cyan glass sky-tea carafe & cup on right of cloth
    c.rect(27, 8, 29, 12, gl[5])
    c.px(28, 7, wh[6])
    c.px(27, 9, gl[6])

    # Front attached 3/4 cedar bench plank (x=5..42, y=19..23: 3px top + 2px front edge)
    c.rect(5, 19, 42, 23, wd[2])
    c.rect(6, 19, 41, 21, cd[5])
    c.hline(6, 41, 19, cd[6])
    c.hline(6, 41, 22, fw[2])

    c.outline_silhouette(wd[0])
    c.shadow_under(7, 41, 27, 28, sn[1])
    return c


# ---------------------------------------------------------------------------
# 6. si-w03-brg-cmp (3x3 = 48x48, Class A)
# Bright sky-blue and cream traveler's A-frame tent beside a small stone lantern.
# ---------------------------------------------------------------------------
def make_brg_cmp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    sn = R["stone"]
    cr = R["cream"]
    gl = R["glass"]

    # Taut guy-ropes & brass ground stakes on left and right of tent
    c.line(9, 22, 3, 37, R["straw"][4])
    c.px(3, 37, og[5])
    c.line(33, 27, 36, 39, R["straw"][3])
    c.px(36, 39, og[4])

    # 3/4 A-frame traveler's tent: visible sunlit left/back roof slope (x=6..24, y=10..38)
    # Ridge runs horizontally in depth from back-left (14, 10) to front-center (24, 15)
    for i in range(11):
        rx = 14 + i
        ry = 10 + (i // 2)
        # Left canvas slope descending down-left by (-9, +21)
        for s in range(22):
            px_s = rx - (s * 9) // 21
            py_s = ry + s
            stripe = ((i // 3) % 2) == 0
            if stripe:
                col_c = bl[5] if s < 10 else bl[4]
            else:
                col_c = wh[6] if s < 10 else cw[4]
            c.hline(px_s, px_s + 1, py_s, col_c)

    # Front triangular gable face of tent centered at front ridge pole x=24 (x=14..34, y=15..40)
    for dy in range(0, 26):
        hw = (dy * 10) // 25
        gy = 15 + dy
        c.hline(24 - hw, 24, gy, cw[5])
        c.hline(24 + 1, 24 + hw, gy, bl[3])

    # Open front tent doorway revealing dark interior & cozy golden-tan bedroll (x=19..29, y=22..40)
    for dy in range(7, 26):
        hw_in = ((dy - 7) * 5) // 18
        c.hline(24 - hw_in, 24 + hw_in, 15 + dy, dw[1])
    # Rolled warm bedroll & pillow inside tent floor (x=20..28, y=35..39)
    c.rect(20, 36, 28, 39, ch[5])
    c.hline(21, 27, 36, yl[4])
    c.rect(21, 35, 23, 36, wh[5])
    # Rolled-back cream canvas door flaps tied open along doorway edges
    c.line(24, 21, 18, 39, wh[6])
    c.line(24, 22, 19, 39, cw[4])
    c.line(24, 21, 30, 39, cw[5])
    c.px(19, 31, og[5])  # brass tie toggle
    c.px(29, 31, og[4])

    # Cedar ridge pole & front vertical tent pole + fluttering gold pennant at peak
    c.line(13, 9, 24, 14, cd[5])
    c.vline(24, 14, 22, cd[4])
    c.hline(24, 28, 12, og[5])
    c.hline(24, 27, 13, yl[5])

    # Small carved pale-stone sky-lantern beside tent (x=37..44, y=26..41)
    # Stone pedestal base
    c.rect(38, 38, 43, 41, sn[3])
    c.hline(38, 43, 38, cr[5])
    c.rect(39, 34, 42, 38, cr[4])
    # Glowing cyan crystal lantern chamber (y=29..34)
    c.rect(38, 29, 43, 34, sn[3])
    c.rect(39, 30, 42, 33, gl[5])
    # Curved pagoda-style stone cap (x=37..44, y=26..29)
    c.hline(37, 44, 29, cr[4])
    c.hline(38, 43, 28, cr[5])
    c.hline(39, 42, 27, wh[6])
    c.px(40, 26, og[5])

    c.outline_silhouette(wd[0])
    c.shadow_under(6, 44, 41, 42, sn[1])
    # Bright cyan crystal glow inside stone lantern AFTER outline
    c.px(40, 31, wh[6])
    c.px(41, 31, gl[6])
    c.px(40, 32, gl[6])
    return c


# ---------------------------------------------------------------------------
# 7. si-w03-brg-fen (4x2 = 64x32, Class B)
# Clean whitewashed wooden sky-meadow fence trimmed with trailing sky-blossoms.
# ---------------------------------------------------------------------------
def make_brg_fen() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    sn = R["stone"]
    fl = R["foliage"]
    gn = R["green"]
    bl = R["blue"]
    pk = R["pink"]
    yl = R["yellow"]

    # Upper & lower horizontal whitewashed rails (x=5..58, y=11..14 and y=19..22)
    for ry in (11, 19):
        c.rect(5, ry, 58, ry + 3, cw[3])
        c.hline(5, 58, ry, wh[6])  # sunlit 3/4 rail top edge
        c.hline(5, 58, ry + 1, wh[5])

    # Neat vertical whitewashed intermediate pickets across the 3 bays
    for bay_x0, bay_x1 in ((10, 20), (27, 36), (43, 53)):
        for px_i in range(bay_x0, bay_x1 + 1, 4):
            c.rect(px_i, 8, px_i + 2, 25, cw[4])
            c.vline(px_i, 9, 24, wh[6])
            c.px(px_i + 1, 7, wh[6])  # pointed picket tip

    # Four stout square 3/4 whitewashed main fence posts with pyramid caps
    for mx in (5, 22, 38, 55):
        c.rect(mx, 7, mx + 3, 26, cw[3])
        c.rect(mx, 7, mx + 2, 26, wh[5])
        c.vline(mx, 7, 25, wh[6])
        # 3/4 pyramid cap on top of post (y=5..7)
        c.hline(mx, mx + 3, 6, wh[5])
        c.hline(mx + 1, mx + 2, 5, wh[6])
        c.hline(mx, mx + 3, 7, sn[4])  # cap neck groove

    # Emerald meadow grass tufts hugging post bases
    for gx in (6, 23, 39, 56):
        c.ellipse(gx + 1, 26, 3, 1.5, fl[4])
        c.px(gx, 25, gn[5])

    # Trailing emerald vines & sky-blue / pastel-pink blossoms draped over rails
    vine_nodes = [
        (13, 12, bl[5]), (16, 13, pk[5]), (19, 15, bl[4]),
        (29, 11, pk[5]), (32, 12, bl[5]), (35, 14, wh[6]),
        (46, 12, bl[5]), (49, 14, pk[5]), (52, 13, yl[5]),
    ]
    for vx, vy, bcol in vine_nodes:
        c.ellipse(vx, vy, 2, 1.5, fl[4])
        c.px(vx - 1, vy - 1, gn[5])
        c.px(vx, vy, bcol)
        c.px(vx + 1, vy + 1, fl[3])

    c.outline_silhouette(sn[1])
    c.shadow_under(6, 59, 27, 28, sn[1])
    return c


# ---------------------------------------------------------------------------
# 8. si-w03-brg-lad (2x4 = 32x64, Class A)
# Sturdy timber-and-hemp rope ladder anchored to a brass cliff cleat.
# ---------------------------------------------------------------------------
def make_brg_lad() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    sn = R["stone"]
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    st = R["straw"]
    kn = R["kinari"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    fl = R["foliage"]

    # 3/4 pale-limestone cliff-lip anchor block at top (x=5..26, y=3..14)
    c.chamfer_rect(5, 3, 26, 14, 1, sn[2])
    c.chamfer_rect(6, 3, 25, 9, 1, cr[5])  # 7px visible 3/4 stone top slab
    c.hline(7, 24, 3, cr[6])
    c.rect(6, 10, 25, 13, sn[3])
    c.hline(6, 25, 9, cr[6])  # crisp cliff lip edge
    # Moss accent on cliff stone
    c.ellipse(15, 5, 3, 1.2, fl[4])

    # Twin forged-brass cliff anchor cleats & heavy rings bolted to stone top (x=8..11 and x=20..23)
    for cx_a in (9, 21):
        c.rect(cx_a - 1, 5, cx_a + 1, 9, og[3])
        c.px(cx_a - 1, 5, yl[5])
        c.px(cx_a, 6, og[5])
        # Brass D-ring hanging over cliff front edge
        c.rect(cx_a - 1, 10, cx_a + 1, 12, og[4])
        c.px(cx_a, 11, yl[5])

    # Twin braided cream-hemp side ropes descending down cliff (y=12..60) with subtle breeze sway
    for ry in range(12, 61):
        sway = 1 if 28 <= ry <= 48 else 0
        for rx_base in (9, 21):
            rx = rx_base + sway
            c.px(rx, ry, kn[5] if ry % 2 == 0 else st[4])
            c.px(rx + 1, ry, st[3] if ry % 2 == 0 else st[2])

    # 7 sturdy 3/4 cylindrical cedar ladder rungs lashed with dark-hemp knots
    for rung_y in (17, 24, 31, 38, 45, 52, 58):
        sway = 1 if 28 <= rung_y <= 48 else 0
        x0 = 7 + sway
        x1 = 24 + sway
        c.hline(x0, x1, rung_y, cd[6])      # sunlit top of rung
        c.hline(x0, x1, rung_y + 1, cd[4])  # front of rung
        c.hline(x0, x1, rung_y + 2, wd[2])  # underside shadow
        # Tightly wound hemp lashing knots where ropes meet each rung
        for kx in (9 + sway, 21 + sway):
            c.rect(kx - 1, rung_y, kx + 1, rung_y + 2, ch[5])
            c.px(kx, rung_y, yl[4])

    # Tasselled rope tails hanging below bottom rung (y=60..61)
    c.px(9, 61, st[5])
    c.px(21, 61, st[5])

    c.outline_silhouette(wd[0])
    return c


# ---------------------------------------------------------------------------
# 9. si-w03-brg-bnc (3x2 = 48x32, Class B)
# Weathered pale-cedar scenic bench flanked by potted sky-lilies.
# ---------------------------------------------------------------------------
def make_brg_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    kn = R["kinari"]
    wd = R["wood"]
    cr = R["cream"]
    wh = R["white"]
    fl = R["foliage"]
    gn = R["green"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]
    sn = R["stone"]

    # Center weathered pale-cedar scenic bench (x=12..35, y=6..26)
    # Backrest posts & arched top rail + 2 horizontal slats (y=6..16)
    c.rect(13, 7, 15, 25, wd[2])
    c.vline(13, 7, 24, kn[4])
    c.rect(32, 7, 34, 25, wd[2])
    c.vline(32, 7, 24, cd[4])
    # Gently arched upper backrest rail
    c.hline(14, 33, 7, cd[5])
    c.hline(17, 30, 6, kn[5])
    c.hline(15, 32, 8, cd[3])
    # Second backrest slat with air gap showing sky/background
    c.hline(15, 32, 11, kn[4])
    c.hline(15, 32, 12, cd[3])
    # Brass wing medallion centered on top rail
    c.rect(23, 6, 24, 8, og[4])
    c.px(23, 6, yl[5])

    # 3/4 slatted bench seat (x=12..35, y=15..20 -> 5px deep top plane!)
    c.rect(12, 15, 35, 20, wd[2])
    c.hline(13, 34, 15, kn[5])
    c.hline(13, 34, 16, cd[5])
    c.hline(13, 34, 17, wd[3])  # seat slat groove
    c.hline(13, 34, 18, kn[4])
    c.hline(13, 34, 19, cd[3])
    # Carved armrests on left & right (y=13..18)
    for ax in (12, 33):
        c.rect(ax, 13, ax + 2, 15, kn[5])
        c.rect(ax, 19, ax + 2, 26, wd[2])
        c.vline(ax, 19, 25, cd[5])

    # Flanking white-marble flowerpots with blooming white-and-gold sky-lilies (x=3..10 and x=37..44)
    for px_c in (6, 40):
        # 3/4 marble pot (y=18..26)
        c.rect(px_c - 2, 20, px_c + 3, 26, cr[3])
        c.rect(px_c - 2, 20, px_c + 1, 26, wh[5])
        c.rect(px_c - 3, 18, px_c + 4, 20, wh[5])  # pot rim
        c.hline(px_c - 3, px_c + 3, 18, wh[6])
        # Slender emerald lily blades
        c.line(px_c, 18, px_c - 3, 12, fl[4])
        c.line(px_c + 1, 18, px_c + 3, 12, gn[4])
        c.vline(px_c, 10, 18, gn[4])
        # Two trumpet sky-lily blossoms (pure white petals + golden stamen + cyan glow)
        for lx, ly in ((px_c - 2, 11), (px_c + 2, 10)):
            c.rect(lx - 1, ly - 1, lx + 1, ly + 1, wh[6])
            c.px(lx, ly, yl[5])
            c.px(lx, ly + 1, gl[5])

    c.outline_silhouette(wd[0])
    c.shadow_under(4, 43, 27, 28, sn[1])
    return c


# ---------------------------------------------------------------------------
# 10. si-w03-brg-zip (2x4 = 32x64, Class A)
# Braced timber-and-brass aerial cable stanchion with pulley trolley ready to glide.
# ---------------------------------------------------------------------------
def make_brg_zip() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    sn = R["stone"]
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    sl = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    bl = R["blue"]
    wh = R["white"]

    # 3/4 heavy bolted limestone & steel counterweight anchor pad (x=5..25, y=49..60)
    c.chamfer_rect(5, 49, 25, 59, 2, sn[2])
    c.chamfer_rect(6, 49, 24, 54, 2, cr[5])  # 6px visible top slab
    c.hline(7, 23, 49, cr[6])
    c.rect(6, 55, 24, 58, sn[3])
    c.hline(6, 24, 54, cr[6])
    # Steel anchor baseplate & brass bolts around mast foot
    c.rect(9, 50, 18, 53, sl[3])
    c.px(10, 51, yl[5])
    c.px(17, 51, yl[5])

    # Diagonal timber knee-brace anchoring mast against cable tension (x=15..22, y=38..51)
    c.thick_line(15, 38, 21, 51, 1, wd[2])
    c.line(15, 37, 21, 50, cd[4])

    # Stout vertical cedar stanchion mast (x=11..15, y=8..52)
    c.rect(11, 8, 15, 52, wd[2])
    c.vline(11, 8, 51, cd[6])
    c.vline(12, 8, 51, cd[5])
    c.vline(13, 8, 51, cd[4])
    # Brass reinforcement collars along mast
    for by in (16, 28, 40):
        c.hline(11, 15, by, og[4])
        c.px(11, by, yl[5])

    # Cantilevered upper jib arm & diagonal brass tension tie-rod (x=8..27, y=9..14)
    c.rect(8, 10, 26, 13, wd[2])
    c.hline(8, 26, 10, cd[5])
    c.hline(8, 26, 11, cd[4])
    c.line(13, 5, 24, 10, og[4])  # upper brass stay rod
    c.rect(11, 4, 15, 7, og[4])   # masthead brass finial cap
    c.px(12, 4, yl[5])

    # Taut steel aerial zip-cable slanting across jib arm toward island horizon (x=2..29, y=12..19)
    c.line(2, 12, 29, 19, sl[5])
    c.line(2, 13, 29, 20, sl[3])

    # Twin-sheave brass pulley trolley docked on zip-cable ready to glide (x=19..26, y=14..32)
    c.rect(19, 15, 25, 19, og[3])
    c.hline(20, 24, 15, yl[5])
    c.px(20, 17, sl[6])  # pulley wheels
    c.px(24, 18, sl[6])
    # Vertical steel hanger strap + leather-wrapped T-handlebar grip (y=20..31)
    c.vline(22, 20, 27, sl[5])
    c.hline(18, 26, 27, ch[5])
    c.hline(18, 26, 28, ch[3])
    c.px(18, 27, og[5])
    c.px(26, 27, og[5])
    # Fluttering azure wind-check streamer tied to trolley
    c.line(25, 18, 29, 23, bl[5])
    c.line(25, 19, 28, 24, bl[4])

    c.outline_silhouette(wd[0])
    c.shadow_ellipse(16, 59, 10, 3, sn[1])
    c.px(20, 15, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w03-brg-rop", 5, 2, "B", make_brg_rop),
    ("si-w03-brg-dkk", 4, 3, "B", make_brg_dkk),
    ("si-w03-brg-pav", 4, 4, "A", make_brg_pav),
    ("si-w03-brg-swg", 3, 3, "A", make_brg_swg),
    ("si-w03-brg-pic", 3, 2, "B", make_brg_pic),
    ("si-w03-brg-cmp", 3, 3, "A", make_brg_cmp),
    ("si-w03-brg-fen", 4, 2, "B", make_brg_fen),
    ("si-w03-brg-lad", 2, 4, "A", make_brg_lad),
    ("si-w03-brg-bnc", 3, 2, "B", make_brg_bnc),
    ("si-w03-brg-zip", 2, 4, "A", make_brg_zip),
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
    cell_w, cell_h = 360, 376
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI03 Sky Island Aether Flora & Wild - Batch si03_b08 Bridges, Overlooks & Shelters (4x QA | sky-island.json)",
        fill=(232, 242, 254, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 35, 48, 255),
            outline=(64, 82, 104, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 54, 70, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 66, 84, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 90, 112, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 90, 112, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 128, 156, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 46, 62, 255), outline=(110, 136, 164, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 244, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 184, 206, 255))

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

    verify_against_catalog("si03_b08", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
