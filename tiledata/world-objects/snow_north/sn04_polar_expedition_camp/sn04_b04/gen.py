#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN04 batch sn04_b04.

Slug: sn04_polar_expedition_camp / Batch: sn04_b04
Title: 설원 보급품·빙상 화물 상자·등유 난로·비상 신호탄·보온 솥 (10)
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
# 1. sn-w04-sup-crt (3x2 = 48x32, Class B)
# Stacked snow-dusted wooden supply crates stenciled with dark bands and iron corners.
# ---------------------------------------------------------------------------
def make_sup_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ch = R["cha"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    kr = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Helper to draw a 3/4 plank crate with diagonal batten, dark stencil band & iron corners
    def draw_crate(x0: int, y0: int, x1: int, y1: int, top_h: int, warm: bool) -> None:
        top_c = ch[6] if warm else cd[5]
        hi_c = yl[5] if warm else cd[6]
        fr_c = ch[4] if warm else cd[3]
        sh_c = wd[2]
        # Top 3/4 plane
        c.rect(x0, y0, x1, y0 + top_h, top_c)
        c.hline(x0, x1, y0, hi_c)
        for py in range(y0 + 2, y0 + top_h, 2):
            c.hline(x0 + 1, x1 - 1, py, ch[5] if warm else cd[4])
        # Front elevation face
        fy0 = y0 + top_h
        c.rect(x0, fy0, x1, y1, fr_c)
        c.frame(x0, fy0, x1, y1, sh_c)
        c.hline(x0 + 1, x1 - 1, fy0, top_c)
        # Diagonal plank brace & horizontal plank joint
        c.hline(x0 + 1, x1 - 1, (fy0 + y1) // 2, sh_c)
        c.line(x0 + 1, y1 - 1, x1 - 1, fy0 + 1, ch[5] if warm else cd[4])
        # Dark stenciled shipping band & expedition red mark
        sy = fy0 + 2
        c.hline(x0 + 3, x0 + min(10, x1 - x0 - 3), sy, kr[1])
        c.px(x1 - 3, sy, rd[3])
        # Bolted dark-iron corner brackets
        for cx_c in (x0, x1 - 1):
            for cy_c in (y0, fy0, y1 - 1):
                c.rect(cx_c, cy_c, cx_c + 1, cy_c + 1, kr[2])
        c.px(x0, fy0, st[5])

    # Packed snow drift pad underneath crates
    c.ellipse(23.5, 25.5, 20.5, 3.8, cw[3])
    c.ellipse(23.5, 24.8, 19.5, 3.0, wh[5])

    # Bottom-left wide ration crate (x=5..25, y=13..26)
    draw_crate(5, 13, 25, 26, 4, True)
    # Bottom-right square provision crate (x=26..42, y=14..26)
    draw_crate(26, 14, 42, 26, 4, False)
    # Upper stacked expedition crate resting across both (x=14..33, y=4..16)
    draw_crate(14, 4, 33, 16, 4, True)

    # Fresh blown snow caps draped across windward top-left crate edges
    c.poly([(14, 4), (24, 4), (21, 7), (14, 6)], wh[6])
    c.hline(14, 21, 7, cw[4])
    c.poly([(5, 13), (12, 13), (10, 15), (5, 15)], wh[6])
    c.poly([(36, 14), (42, 14), (42, 16), (38, 16)], wh[5])

    c.outline_silhouette(ik[0], 2, 2, 45, 29)
    c.shadow_under(6, 42, 27, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w04-sup-oil (3x2 = 48x32, Class B)
# Trio of weathered navy-and-red expedition kerosene barrels capped with fresh snow.
# ---------------------------------------------------------------------------
def make_sup_oil() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    nv = R["navy"]
    rd = R["red"]
    mp = R["maple"]
    st = R["steel"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Timber dunnage skids resting in snow (x=5..42, y=24..27)
    c.ellipse(23.5, 26.0, 20.0, 3.5, cw[3])
    c.rect(6, 24, 41, 26, wd[3])
    c.hline(6, 41, 24, cd[4])

    def draw_drum(cx_d: int, y_top: int, y_bot: int, ramp: list[RGBA], band_col: RGBA) -> None:
        x0, x1 = cx_d - 6, cx_d + 6
        # Cylindrical steel body with left highlight & right shadow
        for x in range(x0, x1 + 1):
            off = x - cx_d
            if off <= -4:
                col = ramp[2]
            elif off <= -1:
                col = ramp[4]
            elif off <= 2:
                col = ramp[3]
            else:
                col = ramp[1]
            c.vline(x, y_top + 2, y_bot, col)
        # Center painted hazard/identification band & pressed steel rolling hoops
        mid_y = (y_top + y_bot) // 2
        c.rect(x0, mid_y - 1, x1, mid_y + 2, band_col)
        c.vline(cx_d - 2, mid_y - 1, mid_y + 2, wh[5] if band_col == wh[4] else rd[4])
        for hy in (y_top + 5, y_bot - 4):
            c.hline(x0, x1, hy, st[5])
            c.hline(x0, x1, hy + 1, ramp[1])
        # Rounded bottom rim & 3/4 elliptical top lid
        c.ellipse(float(cx_d), float(y_bot), 6.2, 1.8, ramp[1])
        c.ellipse(float(cx_d), float(y_top + 2), 6.2, 2.3, st[4])
        c.ellipse(float(cx_d), float(y_top + 2), 5.2, 1.7, ramp[3])
        c.px(cx_d + 3, y_top + 2, st[6])  # steel bung cap

    # 1) Back-center crimson kerosene drum (cx=23, y=4..22)
    draw_drum(23, 4, 22, rd, mp[2])
    # 2) Front-left deep expedition-navy kerosene drum (cx=14, y=8..25)
    draw_drum(14, 8, 25, nv, wh[4])
    # 3) Front-right brushed-steel & crimson-banded fuel drum (cx=33, y=8..25)
    draw_drum(33, 8, 25, st[1:], rd[3])

    # Fresh white snow caps accumulated atop each drum head
    c.ellipse(22.0, 5.5, 4.2, 1.3, wh[6])
    c.ellipse(13.0, 9.5, 4.5, 1.4, wh[6])
    c.hline(10, 16, 11, cw[4])
    c.ellipse(32.5, 9.5, 4.2, 1.3, wh[5])
    c.px(31, 9, wh[6])

    # Hemp lashing rope binding the trio of drums securely together against blizzards
    c.hline(8, 39, 17, yl[4])
    c.hline(8, 39, 18, R["cha"][4])

    c.outline_silhouette(ik[0], 3, 2, 44, 29)
    c.shadow_under(7, 40, 27, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w04-sup-stv (2x2 = 32x32, Class B)
# Compact brass expedition kerosene burner boiling a steaming steel coffee pot on crate.
# ---------------------------------------------------------------------------
def make_sup_stv() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ch = R["cha"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    st = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow ring & upended wooden ration crate serving as stove table (x=6..25, y=18..27)
    c.ellipse(15.5, 26.5, 11.5, 2.5, cw[3])
    c.rect(7, 18, 24, 27, ch[4])
    c.rect(7, 18, 24, 20, ch[6])
    c.hline(7, 24, 18, yl[5])
    c.frame(7, 20, 24, 27, wd[2])
    c.line(8, 26, 23, 21, wd[3])
    # Snow corner on crate
    c.hline(7, 10, 18, wh[6])

    # Polished brass Primus pressurized kerosene burner (x=10..21, y=13..19)
    c.ellipse(15.5, 17.5, 4.8, 2.0, og[3])
    c.ellipse(15.5, 16.8, 4.5, 1.8, og[4])
    c.hline(13, 17, 16, yl[5])
    # Side brass pressure-pump plunger sticking out right (x=20..22, y=17)
    c.hline(20, 22, 17, og[5])
    # Three wrought-iron pot-trivet legs holding coffee pot above burner cup (y=13..18)
    for lx in (11, 15, 19):
        c.vline(lx, 13, 17, kr[2])
    c.hline(11, 20, 13, kr[3])

    # Tall brushed-steel expedition coffee pot boiling atop burner (x=12..19, y=5..13)
    c.rect(12, 6, 19, 13, st[4])
    c.vline(12, 6, 13, st[3])
    c.vline(13, 6, 13, st[6])
    c.vline(14, 6, 13, st[5])
    c.vline(19, 6, 13, st[2])
    # Domed lid & dark insulated finial knob (y=4..6)
    c.hline(12, 19, 5, st[5])
    c.hline(14, 17, 4, st[6])
    c.px(15, 3, kr[2])
    # Coffee spout on left (x=9..11, y=7..10) & black iron D-handle on right (x=20..22, y=7..11)
    c.line(11, 10, 9, 7, st[5])
    c.px(9, 7, st[6])
    c.hline(20, 21, 7, kr[2])
    c.vline(22, 8, 10, kr[2])
    c.hline(20, 21, 11, kr[2])

    # Curling white steam puffs rising from the boiling coffee spout (x=6..10, y=1..5)
    c.px(8, 5, cw[4])
    c.rect(7, 3, 8, 4, wh[5])
    c.rect(8, 1, 10, 2, wh[6])

    c.outline_silhouette(ik[0], 4, 0, 27, 29)
    c.shadow_under(7, 24, 28, 28, cw[0])

    # AFTER outlining: roaring blue-and-gold pressurized kerosene burner flame crown under pot!
    c.hline(13, 18, 14, gl[5])
    c.px(14, 14, yl[5])
    c.px(16, 14, og[5])
    c.px(15, 15, og[4])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w04-sup-flr (2x2 = 32x32, Class B)
# Red-cross white expedition medical and flare crate open to show crimson signal flares.
# ---------------------------------------------------------------------------
def make_sup_flr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    mp = R["maple"]
    og = R["orange"]
    yl = R["yellow"]
    wd = R["wood"]
    gl = R["glass"]
    ik = R["ink"]

    # Snow pad beneath emergency medical/flare chest
    c.ellipse(15.5, 26.2, 12.8, 2.8, cw[3])
    c.ellipse(15.5, 25.5, 11.8, 2.2, wh[5])

    # Hinged white-painted wooden lid propped open at back (x=5..26, y=4..13)
    c.rect(5, 4, 26, 13, cw[3])
    c.rect(6, 5, 25, 12, wh[5])
    c.hline(5, 26, 4, wh[6])
    # Emergency flare instruction card & small red cross inside open lid
    c.rect(8, 6, 16, 11, yl[5])
    c.hline(9, 14, 7, rd[3])
    c.hline(9, 15, 9, ik[2])
    c.hline(19, 23, 8, rd[4])
    c.vline(21, 6, 10, rd[4])

    # White-painted lower crate body: 3/4 open rim (y=13..20) + front wall (y=20..26)
    c.poly([(5, 13), (26, 13), (27, 20), (4, 20)], wh[6])
    c.rect(4, 20, 27, 26, wh[5])
    c.hline(4, 27, 26, cw[2])
    c.vline(27, 20, 26, cw[3])
    # Bold Red Cross emblem centered on front white panel + brass corner clasps
    c.hline(13, 17, 23, rd[4])
    c.vline(15, 21, 25, rd[4])
    c.px(15, 23, rd[3])
    for bx in (7, 23):
        c.rect(bx, 20, bx + 1, 22, og[4])

    # Dark padded crate interior divided into Flare Bay (left) & First-Aid Bay (right)
    c.rect(6, 14, 25, 19, wd[1])
    c.vline(16, 14, 19, cw[4])

    # Left bay: row of 4 bright crimson pyrotechnic signal flares with brass ignition caps + flare pistol
    for fx in (7, 9, 11, 13):
        c.vline(fx, 15, 19, rd[4])
        c.px(fx, 14, og[5])  # brass striker cap
        c.px(fx + 1, 17, mp[2])
    # Brass flare pistol barrel resting across right of flare bay
    c.hline(12, 15, 18, og[4])
    c.px(12, 19, wd[3])

    # Right bay: sterile white gauze rolls, red tourniquet pack & cyan glass medicine vial
    c.rect(18, 15, 20, 18, wh[6])
    c.rect(21, 16, 22, 19, rd[4])
    c.rect(23, 15, 24, 18, gl[5])
    c.px(23, 14, yl[5])  # cork stopper

    c.outline_silhouette(ik[0], 2, 2, 29, 28)
    c.shadow_under(5, 26, 27, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w04-sup-cch (3x3 = 48x48, Class A)
# Tarpaulin-wrapped snow-covered supply cache marked by a tall bright orange locator flag.
# ---------------------------------------------------------------------------
def make_sup_cch() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    sw = R["straw"]
    ms = R["moss"]
    yl = R["yellow"]
    ch = R["cha"]
    wd = R["wood"]
    og = R["orange"]
    rd = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Broad snow drift mound anchoring the polar supply depot (cx=23.5, cy=38.5)
    c.ellipse(23.5, 39.5, 20.5, 6.2, cw[3])
    c.ellipse(23.5, 38.5, 19.5, 5.5, wh[5])

    # Bulky tarpaulin-wrapped stack of expedition boxes & casks (x=8..39, y=24..40)
    tarp_pts = [
        (8, 38), (10, 29), (16, 25), (27, 24), (35, 27), (39, 34), (38, 39), (11, 40),
    ]
    c.poly(tarp_pts, ms[2])
    # Sunlit upper-left canvas folds & box-corner ridges under the tarp
    c.poly([(10, 36), (11, 29), (17, 25), (27, 24), (29, 31), (18, 37)], ms[3])
    c.poly([(13, 29), (17, 25), (26, 25), (24, 30)], sw[4])
    c.line(16, 26, 25, 25, sw[5])
    # Wooden crate corner peeking out slightly beneath front tarp hem (x=24..31, y=36..39)
    c.rect(24, 36, 31, 39, ch[4])
    c.hline(24, 31, 36, ch[6])

    # Heavy criss-cross hemp cargo net ropes & snow stakes holding tarp against polar gales
    for rx0, ry0, rx1, ry1 in ((12, 28, 22, 40), (19, 25, 32, 39), (29, 25, 15, 39), (35, 28, 25, 40)):
        c.line(rx0, ry0, rx1, ry1, yl[4])
    # Driven corner snow stakes
    for sx, sy in ((6, 39), (41, 38)):
        c.vline(sx, sy - 2, sy + 1, wd[2])
        c.line(sx, sy - 1, 11 if sx < 24 else 37, 36, yl[3])

    # Blown snow drifts accumulated naturally over lower skirt & windward shoulder of tarp
    c.poly([(8, 36), (15, 33), (22, 38), (18, 41), (7, 39)], wh[6])
    c.poly([(13, 26), (20, 24), (22, 27), (15, 28)], wh[6])
    c.poly([(31, 36), (39, 34), (40, 39), (32, 40)], cw[4])

    # Tall bamboo/ash depot locator flagpole rising high above snowdrifts (x=21..22, y=3..26)
    c.vline(21, 3, 26, ch[6])
    c.vline(22, 3, 26, wd[3])
    c.line(21, 16, 14, 26, yl[3])  # guy cord
    c.line(22, 16, 31, 26, yl[3])
    c.rect(21, 2, 22, 3, og[5])

    # Large high-visibility blaze-orange polar depot locator flag (x=23..41, y=4..14)
    for dx in range(0, 18):
        x = 23 + dx
        wave = int(round(math.sin(dx * 0.55) * 1.0))
        y0 = 4 + wave
        y1 = 13 + wave - (dx // 8)
        fold_dark = math.cos(dx * 0.55) < -0.3
        for y in range(y0, y1 + 1):
            # High-contrast yellow-white reflective diagonal/cross stripe inside blaze-orange flag
            if abs((y - y0) - 4) <= 1 and 2 <= dx <= 13:
                col = yl[5] if not fold_dark else yl[4]
            elif dx in (5, 6) and (y0 + 1 <= y <= y1 - 1):
                col = yl[5]
            else:
                col = og[3] if fold_dark else (og[5] if y <= y0 + 2 else og[4])
            c.px(x, y, col)
    # Crimson tail trim on flag fly end
    c.vline(40, 5, 12, rd[4])

    c.outline_silhouette(ik[0], 2, 1, 45, 45)
    c.shadow_under(8, 40, 43, 44, cw[0])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w04-sup-pck (2x2 = 32x32, Class B)
# Canvas rucksacks strapped with bedrolls, tin cups, and coiled hemp climbing lines.
# ---------------------------------------------------------------------------
def make_sup_pck() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ms = R["moss"]
    sw = R["straw"]
    yl = R["yellow"]
    ch = R["cha"]
    wd = R["wood"]
    rd = R["red"]
    cr = R["cream"]
    st = R["steel"]
    og = R["orange"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow ground pad under resting rucksacks
    c.ellipse(15.5, 25.8, 12.5, 3.2, cw[3])
    c.ellipse(15.5, 25.0, 11.5, 2.5, wh[5])

    # Pack 2 (right): Compact crimson-and-tan expedition daypack leaning against main pack (x=16..26, y=11..25)
    c.chamfer_rect(16, 11, 26, 25, 2, rd[2])
    c.chamfer_rect(17, 11, 25, 24, 2, rd[3])
    c.chamfer_rect(17, 11, 25, 16, 1, rd[4])  # top flap
    c.vline(21, 12, 23, ch[5])  # leather buckle strap
    c.px(21, 17, og[5])

    # Coiled hemp climbing line strapped onto right side of packs (x=19..27, y=14..23)
    c.ellipse(23.2, 18.8, 3.5, 4.2, sw[3])
    c.ellipse(23.2, 18.5, 2.8, 3.5, yl[4])
    c.ellipse(23.2, 18.5, 1.2, 1.6, rd[2])
    c.hline(21, 25, 15, ch[4])

    # Pack 1 (left-front): Plump olive-canvas Bergans frame rucksack (x=6..19, y=9..26)
    c.chamfer_rect(6, 10, 19, 26, 2, ms[1])
    c.chamfer_rect(7, 10, 18, 25, 2, ms[3])
    # Top storm flap & front cargo pocket
    c.chamfer_rect(7, 10, 18, 16, 2, ms[4])
    c.hline(9, 16, 10, sw[4])
    c.rect(9, 18, 16, 24, ms[2])
    c.rect(9, 18, 16, 22, ms[3])
    # Twin vertical leather cinch straps & brass buckles
    for sx in (10, 15):
        c.vline(sx, 10, 24, ch[4])
        c.px(sx, 16, og[5])

    # Rolled cream wool/canvas bedroll strapped horizontally atop main pack (x=6..19, y=5..10)
    c.chamfer_rect(6, 5, 19, 10, 1, cr[4])
    c.chamfer_rect(7, 5, 18, 9, 1, cr[6])
    c.ellipse(18.5, 7.5, 1.5, 2.0, rd[3])  # spiral rolled blanket end!
    c.vline(9, 5, 10, ch[4])
    c.vline(16, 5, 10, ch[4])

    # Gleaming tin camp cup dangling from left side of rucksack (x=4..7, y=15..19)
    c.rect(4, 15, 7, 19, st[4])
    c.vline(4, 15, 19, st[6])
    c.hline(4, 7, 15, st[6])
    c.px(3, 17, st[3])  # cup handle

    c.outline_silhouette(ik[0], 1, 3, 29, 28)
    c.shadow_under(5, 26, 27, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w04-sup-wat (2x2 = 32x32, Class B)
# Wide copper snow-melting kettle perched over a sheltered camp fire ring.
# ---------------------------------------------------------------------------
def make_sup_wat() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ak = R["aka"]
    og = R["orange"]
    ch = R["cha"]
    yl = R["yellow"]
    rd = R["red"]
    sn = R["stone"]
    kr = R["kuro"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow apron & sheltered stone fire-ring base (cx=15.5, cy=23.0)
    c.ellipse(15.5, 24.0, 12.5, 4.2, cw[3])
    c.ellipse(15.5, 23.2, 11.5, 3.6, wh[4])
    c.ellipse(15.5, 22.8, 9.2, 3.2, kr[1])
    for sx, sy in ((7, 22), (9, 25), (13, 26), (18, 26), (22, 25), (24, 22), (22, 19), (9, 19)):
        c.rect(sx, sy, sx + 1, sy + 1, sn[2])
        c.px(sx, sy, sn[4])

    # Wrought-iron overarching bail handle above kettle (x=8..23, y=4..11)
    c.hline(11, 20, 4, kr[3])
    c.line(11, 4, 8, 10, kr[3])
    c.line(20, 4, 23, 10, kr[2])
    c.hline(14, 17, 4, ch[5])  # wooden grip sleeve at top center

    # Wide hammered-copper snow-melting cauldron/kettle (x=7..24, y=9..21)
    c.chamfer_rect(7, 10, 24, 21, 2, ak[3])
    c.chamfer_rect(8, 10, 22, 20, 2, ak[5])
    # Bright hammered-copper specular belly sheen on upper-left
    c.rect(9, 12, 14, 18, og[4])
    c.vline(10, 13, 17, og[5])
    c.px(10, 14, yl[5])
    # Riveted copper waist seam & stout pouring spout on left (x=4..7, y=12..15)
    c.hline(8, 23, 16, ak[2])
    for rx in range(9, 23, 3):
        c.px(rx, 15, og[5])
    c.poly([(7, 15), (4, 12), (6, 11), (8, 13)], og[4])
    c.px(4, 12, yl[5])

    # Wide open copper rim filled with heaped white snow chunks melting into clear blue water!
    c.ellipse(15.5, 10.0, 8.2, 2.8, og[4])
    c.ellipse(15.5, 10.0, 7.0, 2.1, gl[4])  # clear blue meltwater pool
    # Heaped chunks of clean glacier snow melting in center-right of pot
    c.ellipse(16.0, 9.2, 4.5, 1.8, cw[4])
    c.ellipse(15.2, 8.6, 3.5, 1.5, wh[6])
    c.px(12, 10, gl[6])

    c.outline_silhouette(ik[0], 2, 2, 29, 29)
    c.shadow_under(6, 25, 27, 28, cw[0])

    # AFTER outlining: glowing campfire flames & orange heat reflection under copper kettle!
    for fx, fy, fc in (
        (11, 22, rd[4]), (12, 21, og[4]), (13, 22, yl[5]),
        (15, 21, og[5]), (16, 22, yl[5]), (17, 21, og[4]),
        (19, 22, rd[4]), (20, 21, og[4]),
    ):
        c.px(fx, fy, fc)
    c.hline(12, 19, 23, og[4])
    c.hline(14, 17, 23, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w04-sup-fod (2x2 = 32x32, Class B)
# Banded oak provision cask overflowing with wrapped pemmican blocks and dried fish.
# ---------------------------------------------------------------------------
def make_sup_fod() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ch = R["cha"]
    wd = R["wood"]
    yl = R["yellow"]
    ak = R["aka"]
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow pad beneath oak barrel
    c.ellipse(15.5, 26.2, 12.0, 3.0, cw[3])
    c.ellipse(15.0, 25.5, 11.0, 2.4, wh[5])

    # Removed circular wooden barrel lid leaning against right flank (x=21..27, y=15..26)
    c.ellipse(24.0, 20.5, 3.0, 5.2, wd[2])
    c.ellipse(23.6, 20.5, 2.4, 4.6, ch[5])
    c.vline(23, 17, 24, ch[4])

    # Bulging oak stave provision cask (x=6..21, y=9..26)
    for y in range(10, 27):
        bulge = 1 if 14 <= y <= 22 else 0
        x0, x1 = 7 - bulge, 20 + bulge
        for x in range(x0, x1 + 1):
            if x <= x0 + 1:
                col = ch[4]
            elif x <= 12:
                col = ch[6]
            elif x <= 16:
                col = ch[5]
            else:
                col = wd[3]
            # Vertical oak stave joints
            if x in (9, 13, 17):
                col = wd[2]
            c.px(x, y, col)

    # Two riveted dark wrought-iron barrel hoops (y=14..15 and y=22..23)
    for hy in (14, 22):
        bx0 = 6 if hy == 14 else 6
        bx1 = 21
        c.hline(bx0, bx1, hy, kr[3])
        c.hline(bx0, bx1, hy + 1, kr[1])
        c.px(9, hy, st[5])
        c.px(15, hy, st[4])

    # Open cask mouth rim at top (cx=13.5, cy=9.5, rx=6.8, ry=2.6)
    c.ellipse(13.5, 9.8, 7.0, 2.7, wd[2])
    c.ellipse(13.5, 9.5, 6.2, 2.2, ch[6])
    c.ellipse(13.5, 9.8, 5.2, 1.7, wd[1])

    # Overflowing rations:
    # 1) Parchment-wrapped & unwrapped reddish-brown pemmican blocks (left & center, y=6..11)
    c.rect(8, 7, 12, 10, yl[4])
    c.hline(8, 12, 7, yl[5])
    c.vline(10, 7, 10, ak[3])  # twine tie
    c.rect(11, 8, 15, 11, ak[3])
    c.hline(11, 15, 8, ak[5])

    # 2) Silver-blue dried arctic stockfish / cod tails protruding up-right (x=14..21, y=4..10)
    c.poly([(14, 10), (17, 5), (19, 6), (17, 10)], st[5])
    c.px(17, 4, st[6])  # forked fish tail fin
    c.px(19, 5, st[6])
    c.poly([(16, 10), (20, 7), (21, 8), (18, 11)], cw[4])
    c.px(21, 6, wh[6])

    c.outline_silhouette(ik[0], 3, 2, 29, 28)
    c.shadow_under(6, 26, 27, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w04-sup-btr (2x2 = 32x32, Class B)
# Heavy brass-bound wooden expedition battery box with glowing indicator lamp.
# ---------------------------------------------------------------------------
def make_sup_btr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ch = R["cha"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    nv = R["navy"]
    kr = R["kuro"]
    st = R["steel"]
    gr = R["green"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow pad beneath insulated accumulator box
    c.ellipse(15.5, 26.2, 12.5, 2.8, cw[3])
    c.ellipse(15.5, 25.5, 11.5, 2.2, wh[5])

    # Heavy mahogany/oak battery trunk: 3/4 control-panel top (x=5..26, y=8..16) + front face (y=16..26)
    c.poly([(7, 8), (24, 8), (26, 16), (5, 16)], ch[5])
    c.rect(5, 16, 26, 26, ch[3])
    c.rect(6, 17, 25, 25, ch[4])
    c.hline(5, 26, 16, ch[6])
    c.hline(5, 26, 26, wd[1])

    # Heavy brass corner bindings, side rope-handles & front lightning hazard plate
    for bx in (5, 25):
        c.rect(bx, 16, bx + 1, 18, og[4])
        c.rect(bx, 24, bx + 1, 26, og[3])
    c.px(7, 8, og[5])
    c.px(24, 8, og[4])
    # Side iron/brass carrying handles (x=4, x=27)
    c.vline(4, 19, 22, og[3])
    c.vline(27, 19, 22, og[3])

    # Recessed dark ebonite instrument slate on top deck (x=8..23, y=9..15)
    c.rect(8, 9, 23, 15, kr[1])
    # Positive (red) & Negative (navy) brass binding terminals + charging cable loop
    c.rect(9, 10, 10, 12, rd[4])
    c.px(9, 9, og[5])
    c.rect(12, 10, 13, 12, nv[4])
    c.px(12, 9, og[5])
    # Analog white voltmeter gauge on front wall (x=9..13, y=19..23)
    c.rect(9, 19, 13, 23, og[3])
    c.rect(10, 20, 12, 22, wh[6])
    c.px(11, 21, rd[3])  # gauge needle
    # Docked brass hand-lantern charging on right side of top panel (x=18..22, y=5..13)
    c.rect(18, 7, 22, 13, og[3])
    c.hline(18, 22, 6, st[4])
    c.line(10, 12, 18, 12, kr[3])  # insulated charging lead

    # Domed brass bezel for indicator lamp on front-right (x=17..21, y=19..23)
    c.rect(17, 19, 21, 23, og[3])

    # Light frost dust on back-left corner
    c.hline(6, 9, 8, wh[6])

    c.outline_silhouette(ik[0], 2, 4, 29, 28)
    c.shadow_under(5, 26, 27, 28, cw[0])

    # AFTER outlining: glowing warm amber lantern filament & bright charge-indicator lamp!
    c.rect(19, 8, 21, 11, og[5])
    c.px(20, 9, yl[5])
    # Glowing indicator jewel on front face
    c.rect(18, 20, 20, 22, gr[4])
    c.px(19, 20, gr[5])
    c.px(18, 20, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w04-sup-sck (2x2 = 32x32, Class B)
# Plump stitched burlap grain sacks stacked on a low timber pallet out of snow.
# ---------------------------------------------------------------------------
def make_sup_sck() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    yl = R["yellow"]
    sw = R["straw"]
    ch = R["cha"]
    wd = R["wood"]
    cd = R["cedar"]
    rd = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow-edged low spruce timber pallet keeping grain sacks dry (x=3..28, y=21..27)
    c.ellipse(15.5, 26.2, 13.5, 2.8, cw[3])
    c.rect(4, 24, 27, 26, wd[2])
    for px_s in (4, 10, 16, 22):
        c.rect(px_s, 22, px_s + 4, 24, cd[4])
        c.hline(px_s, px_s + 4, 22, cd[5])
    c.hline(3, 7, 26, wh[6])
    c.hline(24, 28, 26, cw[4])

    def draw_sack(cx_s: float, cy_s: float, rx: float, ry: float, tie_x: int | None, tie_y: int | None) -> None:
        x_min, x_max = int(cx_s - rx - 1), int(cx_s + rx + 1)
        y_min, y_max = int(cy_s - ry - 1), int(cy_s + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx_s) / rx
                dy = (y - cy_s) / ry
                if dx * dx + dy * dy <= 1.0:
                    light = -0.5 * dx - 0.5 * dy
                    weave = ((x + y) % 2 == 0)
                    if light > 0.35:
                        col = yl[5] if weave else yl[4]
                    elif light > -0.05:
                        col = yl[4] if weave else sw[4]
                    elif light > -0.35:
                        col = sw[3] if weave else yl[2]
                    else:
                        col = sw[2]
                    c.px(x, y, col)
        # Stitched side seam & tied neck ears if specified
        c.hline(int(cx_s - rx + 2), int(cx_s + rx - 2), int(cy_s + 1), ch[5])
        if tie_x is not None and tie_y is not None:
            c.rect(tie_x - 1, tie_y - 2, tie_x + 1, tie_y, yl[4])
            c.px(tie_x - 2, tie_y - 3, yl[5])
            c.px(tie_x + 2, tie_y - 3, sw[4])
            c.hline(tie_x - 1, tie_x + 1, tie_y - 1, rd[3])  # red twine neck tie

    # Bottom-right burlap grain sack (cx=20.5, cy=18.5)
    draw_sack(20.5, 18.5, 6.2, 4.8, 24, 14)
    # Bottom-left burlap flour sack (cx=11.0, cy=18.0)
    draw_sack(11.0, 18.0, 6.4, 5.0, 7, 13)
    # Top-center oat sack stacked across the pair (cx=15.8, cy=11.0)
    draw_sack(15.8, 11.2, 6.6, 4.8, 16, 6)

    # Dark stenciled expedition ration stripes on front sacks + frost dust
    c.hline(9, 13, 18, wd[2])
    c.hline(14, 18, 11, rd[3])
    c.px(16, 10, rd[4])
    c.hline(10, 13, 7, wh[6])

    c.outline_silhouette(ik[0], 1, 1, 30, 28)
    c.shadow_under(4, 27, 27, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# Batch registry & strict QA verification
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w04-sup-crt", 3, 2, "Class B", make_sup_crt),
    ("sn-w04-sup-oil", 3, 2, "Class B", make_sup_oil),
    ("sn-w04-sup-stv", 2, 2, "Class B", make_sup_stv),
    ("sn-w04-sup-flr", 2, 2, "Class B", make_sup_flr),
    ("sn-w04-sup-cch", 3, 3, "Class A", make_sup_cch),
    ("sn-w04-sup-pck", 2, 2, "Class B", make_sup_pck),
    ("sn-w04-sup-wat", 2, 2, "Class B", make_sup_wat),
    ("sn-w04-sup-fod", 2, 2, "Class B", make_sup_fod),
    ("sn-w04-sup-btr", 2, 2, "Class B", make_sup_btr),
    ("sn-w04-sup-sck", 2, 2, "Class B", make_sup_sck),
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
    cell_w, cell_h = 336, 360
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 24, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN04 Polar Expedition Camp - Batch sn04_b04 Supply Crates, Stoves & Cache (4x QA | snow-north.json)",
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
        stage_zone_h = 252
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

    verify_against_catalog("sn04_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
