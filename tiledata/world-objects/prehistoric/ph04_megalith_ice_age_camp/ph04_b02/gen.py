#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH04 batch ph04_b02.

Slug: ph04_megalith_ice_age_camp / Batch: ph04_b02
Title: 빙하기 매머드 뼈막·가죽 텐트·설원 썰매·빙하 저장고 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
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

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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

    def outline_opaque(
        self,
        col: tuple[int, int, int, int],
        x0: int = 0,
        y0: int = 0,
        x1: int | None = None,
        y1: int | None = None,
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                if snap[y, x] == 255:
                    touch_clear = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if not (0 <= nx < self.w and 0 <= ny < self.h) or snap[ny, nx] == 0:
                            touch_clear = True
                            break
                    if touch_clear:
                        self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_frost_cobble(c: Canvas, cx: int, cy: int, rx: int = 3, ry: int = 2, snow: bool = True) -> None:
    st = R["stone"]
    cw = R["coolwhite"]
    c.ellipse(cx, cy, rx, ry, st[1])
    c.ellipse(cx - 0.4, cy - 0.3, max(1.0, rx - 0.6), max(1.0, ry - 0.5), st[3])
    if snow:
        c.hline(cx - max(1, rx - 1), cx + max(0, rx - 2), cy - max(1, ry - 1), cw[5])
        c.px(cx, cy - max(0, ry - 1), cw[4])


# ---------------------------------------------------------------------------
# 1. ph-w04-ice-hut (4x4 = 64x64, Class A)
# Paleolithic dome dwelling ribbed with curved mammoth jaws and covered in stitched furs.
# ---------------------------------------------------------------------------
def make_ice_hut() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    cha = R["cha"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    cr = R["cream"]
    sw = R["straw"]
    cw = R["coolwhite"]
    ink = R["ink"]
    org = R["orange"]
    red = R["red"]

    # Ground contact shadow
    c.shadow_ellipse(32.5, 55.0, 27.5, 6.5, ink[0])

    # Main 3/4 fur-covered mammoth-bone dome body (cx=31.5, base y=53, apex y=8)
    for y in range(8, 55):
        if y < 38:
            t = (38.0 - y) / 30.0
            rx = 26.0 * math.sqrt(max(0.06, 1.0 - t * t * 0.92))
        else:
            # Grounded cylindrical lower wall skirt (y=38..54) curving cleanly in 3/4
            t_b = (y - 38.0) / 17.0
            rx = 26.0 * math.sqrt(max(0.2, 1.0 - t_b * t_b * 0.32))
        lx = int(round(31.5 - rx))
        rx_i = int(round(31.5 + rx))
        for x in range(lx, rx_i + 1):
            nx = (x - 31.5) / max(1.0, rx)
            ny = (y - 31.0) / 24.0
            # Patchwork hide panel index
            patch = ((x // 9) + (y // 8)) % 3
            fur_tex = (x * 17 + y * 29) % 11
            light = -nx * 0.62 - ny * 0.48
            if patch == 0:
                ramp = cha
                if light > 0.35:
                    col = ramp[6] if fur_tex < 6 else ramp[5]
                elif light > 0.0:
                    col = ramp[5] if fur_tex < 7 else ramp[4]
                elif light > -0.35:
                    col = ramp[4] if fur_tex < 7 else ramp[3]
                else:
                    col = ramp[2] if fur_tex < 7 else ramp[1]
            elif patch == 1:
                ramp = cd
                if light > 0.32:
                    col = ramp[5] if fur_tex < 7 else ramp[4]
                elif light > -0.05:
                    col = ramp[4] if fur_tex < 7 else ramp[3]
                elif light > -0.38:
                    col = ramp[3] if fur_tex < 7 else ramp[2]
                else:
                    col = ramp[1]
            else:
                ramp = wd
                if light > 0.32:
                    col = ramp[5] if fur_tex < 6 else cha[5]
                elif light > -0.05:
                    col = ramp[4] if fur_tex < 7 else ramp[3]
                elif light > -0.38:
                    col = ramp[3] if fur_tex < 7 else ramp[2]
                else:
                    col = ramp[1]
            c.px(x, y, col)

    # Stitched rawhide seams & cross-stitches across fur panels
    for sy in (20, 31, 41):
        for x in range(8, 56):
            y_curve = sy + int(round(((x - 31.5) ** 2) * -0.008 + 2.5))
            if c.get_alpha(x, y_curve) == 255:
                c.px(x, y_curve, dw[1])
                if x % 4 == 0 and c.get_alpha(x, y_curve - 1) == 255:
                    c.px(x, y_curve - 1, sw[4])
                    c.px(x, y_curve + 1, sw[3])

    # Frost & windblown snow patches clinging to top-left 3/4 crown
    for y in range(9, 20):
        for x in range(13, 33):
            if c.get_alpha(x, y) == 255 and ((x * 13 + y * 19) % 11 < 4) and (x + y < 43):
                c.px(x, y, cw[5] if y < 14 else cw[4])

    # Apex smoke-hole ring at 3/4 top of dome (cx=31.5, cy=12.5)
    c.ellipse(31.5, 12.5, 6.0, 2.8, dw[1])
    c.ellipse(31.5, 12.8, 4.5, 1.9, dw[0])
    c.hline(29, 34, 13, org[1])  # subtle warm hearth glow from smoke hole

    # Exterior curved mammoth ribs arching from apex ring down the dome flanks!
    rib_paths = [
        [(25, 12), (18, 16), (12, 23), (8, 32), (6, 43), (6, 51)],
        [(27, 14), (21, 19), (16, 27), (14, 37), (13, 49)],
        [(38, 12), (45, 16), (51, 23), (55, 32), (57, 43), (57, 51)],
        [(36, 14), (42, 19), (47, 27), (49, 37), (50, 49)],
    ]
    for idx_r, pts in enumerate(rib_paths):
        is_left = idx_r < 2
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            c.line(x0, y0, x1, y1, cr[5] if is_left else cr[3])
            c.line(x0 + 1, y0, x1 + 1, y1, cr[3] if is_left else sw[2])
            if is_left:
                c.line(x0 - 1, y0, x1 - 1, y1, cr[6])
        # Rawhide lashing bands tying ribs to dome
        for lx_b, ly_b in pts[2:4]:
            c.hline(lx_b - 1, lx_b + 2, ly_b, dw[2])

    # Base ring of heavy stacked mammoth jawbones & snow-dusted anchor boulders around skirt
    for bx in (8, 14, 49, 55):
        by = 51 if bx in (8, 55) else 54
        draw_frost_cobble(c, bx, by, 3, 2, snow=True)
    # Interlocking mammoth mandible chevrons flanking doorway (x=15..20 and x=43..48)
    c.line(14, 52, 19, 55, cr[4])
    c.line(14, 53, 19, 56, cr[2])
    c.line(49, 52, 44, 55, cr[3])
    c.line(49, 53, 44, 56, sw[2])

    # Front arched entrance tunnel & warm shadowy interior (x=21..42, y=32..57)
    for y in range(34, 58):
        dy = max(0.0, (44.0 - y) / 10.0) if y < 44 else 0.0
        hw = int(round(8.5 * math.sqrt(max(0.1, 1.0 - dy * dy))))
        for x in range(31 - hw, 32 + hw + 1):
            if y >= 54:
                # Warm fur threshold mat + hearth light reflection
                c.px(x, y, cha[4] if abs(x - 31.5) < 5 else cha[2])
            elif y >= 50 and abs(x - 31.5) < 4:
                c.px(x, y, org[2] if y == 53 else dw[1])
            else:
                c.px(x, y, dw[0])
    # Rolled-back fur door curtain tied on left side of doorway
    for y in range(38, 54):
        c.px(23, y, cha[5])
        c.px(24, y, cha[4])
        c.px(25, y, cha[2])

    # Dramatic crossed giant mammoth tusks framing the doorway arch!
    # Left tusk curving up and crossing right tip at apex (y=29..57)
    left_tusk = [(20, 57), (19, 50), (20, 42), (23, 35), (28, 31), (34, 29), (37, 30)]
    right_tusk = [(43, 57), (44, 50), (43, 42), (40, 35), (35, 31), (29, 29), (26, 30)]
    for i in range(len(left_tusk) - 1):
        x0, y0 = left_tusk[i]
        x1, y1 = left_tusk[i + 1]
        c.line(x0 - 1, y0, x1 - 1, y1, cr[6])
        c.line(x0, y0, x1, y1, cr[4])
        c.line(x0 + 1, y0, x1 + 1, y1, sw[2])
    for i in range(len(right_tusk) - 1):
        x0, y0 = right_tusk[i]
        x1, y1 = right_tusk[i + 1]
        c.line(x0 - 1, y0, x1 - 1, y1, cr[5])
        c.line(x0, y0, x1, y1, cr[3])
        c.line(x0 + 1, y0, x1 + 1, y1, sw[1])
    # Rawhide & red-ochre binding knot where the two tusks cross at top of arch (x=30..33, y=28..31)
    c.rect(30, 29, 33, 31, red[3])
    c.hline(30, 33, 29, red[4])

    c.outline_opaque(dw[0], 0, 0, 63, 58)

    # Warm hearth glow & bone charm hanging inside arch apex AFTER outlining
    c.hline(29, 34, 55, org[3])
    c.hline(30, 33, 54, org[4])
    c.px(31, 33, cr[6])
    c.px(32, 33, red[4])
    c.px(31, 34, cr[5])

    return c


# ---------------------------------------------------------------------------
# 2. ph-w04-ice-tnt (3x3 = 48x48, Class A)
# Conical hide shelter weighted around its base with river cobbles and topped by protruding poles.
# ---------------------------------------------------------------------------
def make_ice_tnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cd = R["cedar"]
    cha = R["cha"]
    wd = R["wood"]
    dw = R["darkwood"]
    cr = R["cream"]
    sw = R["straw"]
    cw = R["coolwhite"]
    ink = R["ink"]
    red = R["red"]

    # Ground contact shadow
    c.shadow_ellipse(24.5, 42.0, 19.5, 4.5, ink[0])

    # Protruding crossed spruce/birch lodgepoles fanning out above apex (y=3..12)
    poles = [
        (19, 3, 24, 11, cd[5]),
        (21, 2, 24, 11, cd[6]),
        (24, 2, 24, 11, cd[4]),
        (27, 2, 23, 11, cd[5]),
        (29, 3, 23, 11, cd[3]),
    ]
    for x0, y0, x1, y1, pcol in poles:
        c.line(x0, y0, x1, y1, pcol)

    # Conical reindeer-hide tent body (apex y=11, base y=41, x=6..41)
    for y in range(11, 42):
        prog = (y - 11.0) / 30.0
        rx = 2.5 + prog * 15.5
        # Slight 3/4 elliptical rounding along bottom skirt
        lx = int(round(23.5 - rx))
        rx_i = int(round(23.5 + rx))
        for x in range(lx, rx_i + 1):
            nx = (x - 23.5) / max(1.0, rx)
            g = (x * 19 + y * 23) % 13
            if y <= 14 and abs(x - 23.5) <= 2.2:
                # Dark 3/4 smoke-vent opening just under pole lashing
                col = dw[0] if y >= 13 else dw[2]
            elif nx < -0.35:
                col = cd[6] if g < 5 else (cd[5] if g < 10 else cr[4])
            elif nx < 0.12:
                col = cd[4] if g < 6 else (cha[5] if g < 10 else cr[3])
            elif nx < 0.55:
                col = cha[4] if g < 6 else (cd[3] if g < 10 else cha[3])
            else:
                col = wd[2] if g < 7 else cha[2]
            c.px(x, y, col)

    # Rawhide lashing collar around neck (y=10..11) & stitched hide seams
    c.hline(21, 26, 10, cha[4])
    c.hline(21, 26, 11, dw[1])
    c.line(21, 14, 11, 39, dw[2])
    c.line(26, 14, 36, 39, dw[1])
    for sy in (21, 30):
        hw = int(2.5 + ((sy - 11.0) / 30.0) * 15.0)
        for x in range(24 - hw + 1, 24 + hw):
            c.px(x, sy + (1 if abs(x - 24) < 7 else 0), dw[2])

    # Frost dust on upper-left hide slope
    for fx, fy in ((19, 17), (20, 17), (17, 22), (18, 22), (15, 27), (16, 27)):
        c.px(fx, fy, cw[5])

    # Triangular entrance flap opening at front (x=19..28, y=25..41)
    for y in range(25, 42):
        hw = (y - 24) // 3
        for x in range(24 - hw, 24 + hw + 1):
            c.px(x, y, cha[3] if y >= 40 else dw[0])
    # Rolled-back reindeer hide door flap pinned on left of opening + bone toggle pins above door
    c.line(23, 25, 18, 40, cr[4])
    c.line(22, 26, 17, 40, cha[5])

    # Ring of river cobbles weighting the hide skirt around the base (y=39..43)
    cobbles = [(8, 40), (13, 42), (18, 43), (30, 43), (35, 42), (39, 40)]
    for cx_b, cy_b in cobbles:
        draw_frost_cobble(c, cx_b, cy_b, 2, 2, snow=True)

    c.outline_opaque(dw[0], 0, 0, 47, 44)

    # Bone lacing toggles & red-ochre clan stripe above doorway AFTER outlining!
    for ty in (17, 20, 23):
        c.hline(23, 25, ty, cr[5])
    c.line(15, 33, 19, 34, red[4])
    c.line(32, 33, 28, 34, red[3])

    return c


# ---------------------------------------------------------------------------
# 3. ph-w04-ice-sld (3x2 = 48x32, Class B)
# Low Paleolithic sled built from curved bone runners and lashed timber slats carrying fur packs.
# ---------------------------------------------------------------------------
def make_ice_sld() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    sw = R["straw"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    cha = R["cha"]
    cw = R["coolwhite"]
    ink = R["ink"]
    red = R["red"]

    # Ground shadow under twin bone runners
    c.shadow_ellipse(26.0, 26.5, 19.0, 3.5, ink[0])

    # 1) Back mammoth-bone runner (depth-offset higher & slightly darker: y=20..21, curved prow x=5..11)
    c.hline(11, 42, 20, sw[3])
    c.hline(11, 42, 21, sw[2])
    c.line(11, 20, 7, 17, cr[4])
    c.line(7, 17, 6, 13, cr[5])

    # 2) 3/4 Lashed cedar slat platform deck (x=11..42, y=15..22, 7px deep visible top plane!)
    # Side rails
    c.hline(10, 42, 15, cd[4])
    c.hline(11, 43, 21, wd[3])
    c.hline(11, 43, 22, wd[1])
    # Cross-slats across 3/4 sled deck
    for sx in range(12, 42, 4):
        for dx in range(3):
            c.line(sx + dx, 15, sx + dx + 1, 21, cd[5] if dx == 0 else (cd[4] if dx == 1 else wd[3]))
        # Rawhide lashing knots along front & back rails
        c.px(sx + 1, 15, dw[2])
        c.px(sx + 2, 21, dw[1])

    # 3) Bulky fur & rawhide cargo bundle lashed atop sled deck (x=15..39, y=6..18)
    for y in range(6, 19):
        ins = 3 if y == 6 else (2 if y in (7, 18) else (1 if y in (8, 17) else 0))
        for x in range(15 + ins, 39 - ins + 1):
            g = (x * 17 + y * 23) % 9
            if y <= 10:
                # 3/4 Top surface of rolled fur packs
                col = cha[6] if (x < 28 and g < 5) else (cha[5] if x < 33 else cha[4])
            elif y == 11:
                col = cd[5] if x < 31 else cha[4]
            else:
                # Front rounded side of fur bundle
                col = cha[4] if (x < 27 and g < 6) else (cha[3] if x < 34 else cha[2])
            c.px(x, y, col)
    # Divide cargo into two distinct rolled packs (left spotted fur roll + right rawhide sack)
    c.vline(28, 7, 18, dw[1])
    c.vline(29, 7, 18, cd[4])
    for y in range(7, 18):
        for x in range(29, 38):
            if c.get_alpha(x, y) == 255:
                c.px(x, y, cd[5] if y <= 10 else (cd[4] if x < 35 else cd[2]))

    # 4) Front curved bleached mammoth-rib runner (y=25..26, sweeping upturned prow on left x=6..13)
    for sx_p in (14, 23, 32, 40):
        # Vertical bone stanchions supporting deck above front runner
        c.vline(sx_p, 22, 25, cr[3])
        c.vline(sx_p + 1, 22, 25, sw[2])
    c.hline(12, 43, 25, cr[5])
    c.hline(12, 43, 26, cr[3])
    # Sweeping curved ivory runner prow on front-left!
    prow_pts = [(12, 25), (10, 24), (8, 22), (7, 19), (7, 16), (8, 14)]
    for i in range(len(prow_pts) - 1):
        x0, y0 = prow_pts[i]
        x1, y1 = prow_pts[i + 1]
        c.line(x0, y0, x1, y1, cr[6])
        c.line(x0 + 1, y0 + 1, x1 + 1, y1 + 1, cr[3])
    # Rawhide brace cord from prow tip back to sled deck
    c.line(8, 15, 14, 18, sw[4])
    # Trailing rawhide pull-harness loop on front-left (x=2..7, y=21..24)
    c.line(7, 20, 3, 23, sw[4])
    c.line(3, 23, 6, 24, sw[3])

    c.outline_opaque(dw[0], 0, 0, 47, 29)

    # Crisscrossing sinew cargo ropes, strapped bone spear, & frost specks AFTER outlining!
    for rx_rope in (19, 24, 33):
        c.line(rx_rope, 7, rx_rope + 1, 17, sw[5])
        c.px(rx_rope, 12, red[4])
    # Bone-tipped hunting spear strapped horizontally across top of fur cargo (x=13..41, y=9)
    c.hline(16, 41, 9, wd[4])
    c.hline(12, 15, 9, cr[6])  # ivory spearhead pointing left
    c.px(13, 8, cr[5])
    c.px(21, 7, cw[5])
    c.px(22, 7, cw[4])

    return c


# ---------------------------------------------------------------------------
# 4. ph-w04-ice-cac (3x2 = 48x32, Class B)
# Frost-dusted dome of heavy stacked boulders protecting frozen meat caches from predators.
# ---------------------------------------------------------------------------
def make_ice_cac() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    cw = R["coolwhite"]
    wh = R["white"]
    gls = R["glass"]
    aka = R["aka"]
    sw = R["straw"]
    wd = R["wood"]
    ink = R["ink"]

    # Ground contact shadow
    c.shadow_ellipse(24.5, 26.5, 20.5, 4.0, ink[0])

    # Dark interior mortar matrix of boulder cairn dome (x=5..42, y=6..26)
    for y in range(7, 27):
        t = max(0.0, (23.0 - y) / 16.0) if y < 23 else 0.0
        hw = int(round(18.5 * math.sqrt(max(0.1, 1.0 - t * t * 0.88))))
        c.hline(24 - hw, 24 + hw, y, kr[1])

    # Individually sculpted heavy stacked boulders forming 3/4 dome cairn (back-to-front order!)
    boulders = [
        # Top crown row (3/4 top surface heavily snow/frost-capped)
        (19, 9, 4.5, 2.8, True), (27, 9, 5.0, 2.8, True), (23, 8, 4.2, 2.5, True),
        # Upper-mid ring
        (13, 13, 4.8, 3.0, True), (21, 13, 4.8, 3.0, True), (29, 13, 4.8, 3.0, True), (35, 13, 4.5, 2.8, True),
        # Mid ring flanking cache door
        (9, 18, 4.5, 3.2, True), (15, 18, 4.5, 3.2, True), (33, 18, 4.5, 3.2, True), (39, 18, 4.2, 3.0, True),
        # Heavy base boulders on left & right flanks
        (8, 23, 4.5, 3.0, True), (14, 24, 4.8, 3.0, True), (34, 24, 4.8, 3.0, True), (40, 23, 4.2, 2.8, True),
    ]
    for bx, by, rx, ry, frosted in boulders:
        c.ellipse(bx, by, rx, ry, kr[0])
        c.ellipse(bx, by, rx - 0.5, ry - 0.4, st[2] if bx > 26 else st[3])
        c.ellipse(bx - 0.7, by - 0.6, max(1.2, rx - 1.4), max(1.0, ry - 1.1), st[4] if bx < 30 else fl[3])
        if frosted:
            # Crisp permafrost & snow cap on top-left 3/4 facet of each boulder
            c.hline(int(bx - rx + 1.5), int(bx + rx - 2.0), int(by - ry + 1.0), wh[5] if by < 15 else cw[5])
            c.hline(int(bx - rx + 1.2), int(bx + rx - 2.5), int(by - ry + 2.0), cw[4] if by < 15 else gls[5])

    # Front-center frosty cache hatch opening (x=19..29, y=16..26)
    # Stone lintel boulder spanning hatch top
    c.rect(18, 15, 30, 17, st[4])
    c.hline(18, 30, 15, cw[5])
    c.hline(18, 30, 18, kr[0])
    # Cold icy interior chamber
    c.rect(20, 19, 28, 25, gls[1])
    c.hline(20, 28, 19, gls[3])
    # Frozen red-meat haunches wrapped in sinew visible inside permafrost chamber!
    c.ellipse(23, 23, 2.5, 1.8, aka[4])
    c.px(22, 22, aka[6])
    c.px(23, 23, sw[5])
    c.px(26, 23, gls[5])  # ice crystal inside
    # Heavy flat stone hatch slab propped slightly aside on right (x=27..32, y=19..26) + wood wedge
    c.rect(27, 19, 31, 26, st[3])
    c.vline(27, 19, 26, st[5])
    c.line(19, 25, 21, 20, wd[4])  # timber prop stick

    c.outline_opaque(kr[0], 0, 0, 47, 28)

    # Extra crisp snow drift highlights & icicles under cache lintel AFTER outlining!
    c.px(21, 19, gls[6])
    c.px(21, 20, gls[5])
    c.px(25, 19, gls[6])
    c.hline(21, 26, 7, wh[6])
    c.hline(13, 18, 26, cw[4])
    c.hline(31, 36, 26, cw[4])

    return c


# ---------------------------------------------------------------------------
# 5. ph-w04-ice-fir (3x2 = 48x32, Class B)
# Stone-lined winter hearth burning glowing charred mammoth bones inside a windbreak ring.
# ---------------------------------------------------------------------------
def make_ice_fir() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    kr = R["kuro"]
    aka = R["aka"]
    red = R["red"]
    org = R["orange"]
    rt = R["rooftile"]
    cr = R["cream"]
    sw = R["straw"]
    wd = R["wood"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Ground contact shadow
    c.shadow_ellipse(24.5, 23.5, 20.0, 6.5, ink[0])

    # Raised U-shaped stone windbreak wall along back & left/right sides (cx=24, cy=18, rx=18.5, ry=9)
    # Back outer stone wall (y=6..21)
    for y in range(6, 23):
        for x in range(5, 43):
            dx = (x - 24.0) / 18.5
            dy = (y - 17.5) / 9.5
            d = math.hypot(dx, dy)
            # U-shape higher at back (y < 18) and lower curb across front (y >= 18)
            if y < 18:
                dy_top = (y - 13.5) / 7.5
                d_top = math.hypot(dx, dy_top)
                if d_top <= 1.0 and not (abs(dx) < 0.68 and y > 12):
                    # 3/4 Top rim of stacked stone windbreak
                    g = (x * 13 + y * 19) % 7
                    if y <= 9:
                        col = cw[4] if g < 3 else st[5]  # frost on outer back rim
                    elif abs(dx) < 0.76 and y >= 10:
                        col = aka[5] if g < 4 else st[4]  # warm firelit inner stone rim!
                    else:
                        col = st[4] if dx < 0 else st[3]
                    c.px(x, y, col)
                elif d <= 1.0 and y >= 11:
                    c.px(x, y, st[2] if dx < 0 else st[1])

    # Ash & glowing coal bed inside the elliptical hearth basin (cx=24, cy=19, rx=13.5, ry=5.5)
    c.ellipse(24.0, 19.0, 14.5, 6.0, st[2])
    c.ellipse(24.0, 19.0, 12.8, 4.8, kr[1])
    c.ellipse(24.0, 19.5, 9.5, 3.4, red[1])
    c.ellipse(24.0, 19.5, 6.8, 2.3, red[3])

    # Front low hearth curb stones (3/4 foreground stones framing the pit at y=22..26)
    front_stones = [(11, 22, 3, 2), (16, 24, 3, 2), (22, 25, 3, 2), (28, 25, 3, 2), (33, 24, 3, 2), (37, 22, 3, 2)]
    for sx, sy, rx, ry in front_stones:
        c.ellipse(sx, sy, rx, ry, kr[0])
        c.ellipse(sx, sy - 0.3, rx - 0.5, ry - 0.4, st[3] if sx < 26 else st[2])
        c.hline(sx - 1, sx + 1, sy - 1, aka[5] if abs(sx - 24) < 10 else st[4])

    # Masonry joint lines on back windbreak wall
    for mx in (11, 17, 24, 31, 37):
        c.vline(mx, 8, 13, kr[1])

    c.outline_opaque(kr[0], 0, 0, 47, 28)

    # Crisscrossed mammoth bones burning as fuel + roaring winter flames & sparks AFTER outlining!
    # Left mammoth femur/rib sticking out bleached at tip, charred mid, glowing in center!
    c.line(13, 16, 18, 19, cr[5])
    c.line(13, 17, 18, 20, sw[3])
    c.px(12, 15, cr[6])  # bone joint knob
    c.px(12, 17, cr[4])
    c.line(18, 19, 22, 20, wd[1])  # charred black-brown bone zone

    # Right curved mammoth rib bone fuel
    c.line(35, 16, 29, 19, cr[5])
    c.line(35, 17, 29, 20, sw[3])
    c.px(36, 16, cr[4])
    c.line(29, 19, 26, 20, wd[1])

    # Front-center charred rib arc over coals
    c.line(19, 22, 28, 21, wd[1])
    c.px(22, 21, red[4])
    c.px(25, 21, org[3])

    # Glowing embers & multi-tongued orange-gold flame core (cx=24, y=9..20)
    c.ellipse(24.0, 19.0, 5.5, 1.8, red[4])
    c.ellipse(24.0, 18.5, 4.0, 1.3, org[4])
    flame_cols = [
        (20, 15, 18, red[4]), (21, 13, 18, org[3]), (22, 11, 18, org[4]),
        (23, 9, 18, org[5]), (24, 8, 18, rt[6]), (25, 10, 18, org[5]),
        (26, 12, 18, org[4]), (27, 14, 18, org[3]), (28, 16, 18, red[4]),
    ]
    for fx, fy0, fy1, fcol in flame_cols:
        c.vline(fx, fy0, fy1, fcol)
    # Bright white-gold inner core & rising ember sparks
    c.vline(23, 13, 17, rt[6])
    c.vline(24, 12, 17, cr[6])
    for spx, spy, scol in ((19, 11, org[4]), (22, 6, org[5]), (26, 7, rt[6]), (29, 11, red[4])):
        c.px(spx, spy, scol)

    return c


# ---------------------------------------------------------------------------
# 6. ph-w04-ice-shw (2x3 = 32x48, Class A)
# Crossed birch stakes holding woven rawhide snowshoes and ivory-tipped ice harpoons.
# ---------------------------------------------------------------------------
def make_ice_shw() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cha = R["cha"]
    cr = R["cream"]
    sw = R["straw"]
    cw = R["coolwhite"]
    ink = R["ink"]
    red = R["red"]

    # Ground contact shadow
    c.shadow_ellipse(16.5, 43.0, 11.5, 3.0, ink[0])

    # Frosted base stones bracing the driven stakes (y=39..44)
    draw_frost_cobble(c, 10, 42, 3, 2, snow=True)
    draw_frost_cobble(c, 16, 43, 3, 2, snow=True)
    draw_frost_cobble(c, 22, 42, 3, 2, snow=True)

    # Crossed white-birch rack stakes (x=7..24, y=9..42)
    c.line(8, 11, 22, 42, cd[5])
    c.line(9, 11, 23, 42, cd[6])
    c.line(23, 11, 9, 42, cd[4])
    c.line(24, 11, 10, 42, cd[5])
    # Center vertical support stake
    c.vline(15, 13, 42, cd[4])
    c.vline(16, 13, 42, cd[6])
    # Dark birch bark lenticel ticks
    for by in (15, 29, 36):
        c.px(16, by, dw[2])

    # Two woven rawhide teardrop snowshoes hung on the birch rack!
    # Left snowshoe (cx=10.5, cy=27, rx=4.5, ry=7.5, tail down to y=37)
    # Right snowshoe (cx=20.5, cy=28, rx=4.5, ry=7.5, tail down to y=38)
    for sx, sy in ((10.5, 26.5), (20.5, 27.5)):
        # Woven rawhide interior mesh
        for y in range(int(sy - 6), int(sy + 7)):
            for x in range(int(sx - 4), int(sx + 5)):
                dx = (x - sx) / 4.2
                dy = (y - sy) / 6.8
                if dx * dx + dy * dy <= 0.88:
                    # Checkerboard woven rawhide lattice
                    c.px(x, y, sw[4] if (x + y) % 2 == 0 else cha[4])
        # Bentwood outer frame & tapered snowshoe tail at bottom
        for i in range(44):
            ang = 2.0 * math.pi * i / 44.0
            fx = int(round(sx + 4.2 * math.cos(ang)))
            fy = int(round(sy + 6.8 * math.sin(ang)))
            c.px(fx, fy, fw[3] if math.cos(ang) < 0.2 else fw[1])
        # Crossbars & leather toe-binding strap inside snowshoe
        c.hline(int(sx - 3), int(sx + 3), int(sy - 2), fw[2])
        c.hline(int(sx - 3), int(sx + 3), int(sy + 2), fw[2])
        c.rect(int(sx - 1), int(sy - 1), int(sx + 1), int(sy + 1), cha[2])
        # Tapered wooden tail extending below oval
        ix = int(round(sx))
        iy_t = int(round(sy + 7))
        c.vline(ix, iy_t, iy_t + 3, fw[3])
        c.vline(ix + 1, iy_t, iy_t + 3, fw[1])

    # Two tall ivory-tipped Paleolithic ice harpoons lashed upright/diagonally!
    # Harpoon 1 (left-center upright, x=13, y=3..41) & Harpoon 2 (right-leaning, x=19->17, y=4..41)
    c.vline(13, 10, 41, wd[3])
    c.vline(14, 10, 41, wd[5])
    c.line(19, 11, 17, 41, wd[2])
    c.line(20, 11, 18, 41, wd[4])

    # Rawhide center lashing knot on birch frame (x=14..17, y=20..22)
    c.rect(14, 20, 17, 22, cha[3])
    c.hline(14, 17, 20, cha[5])

    c.outline_opaque(dw[0], 0, 0, 31, 44)

    # Gleaming barbed mammoth-ivory harpoon heads & sinew line wraps AFTER outlining!
    # Left harpoon barbed ivory tip (x=12..15, y=3..10)
    c.vline(13, 3, 9, cr[6])
    c.vline(14, 4, 9, cr[4])
    c.px(12, 6, cr[5])   # barb 1
    c.px(15, 7, cr[4])   # barb 2
    c.px(12, 8, cr[5])   # barb 3
    c.hline(13, 14, 10, red[4])  # red sinew socket binding

    # Right harpoon barbed ivory tip (x=19..21, y=4..11)
    c.vline(19, 4, 10, cr[6])
    c.vline(20, 5, 10, cr[4])
    c.px(18, 7, cr[5])   # barb 1
    c.px(21, 8, cr[4])   # barb 2
    c.hline(19, 20, 11, red[4])

    # Coiled rawhide harpoon retrieval line hanging from center peg
    c.px(15, 23, sw[5])
    c.px(16, 24, sw[4])
    c.px(15, 25, sw[4])

    return c


# ---------------------------------------------------------------------------
# 7. ph-w04-ice-rck (3x3 = 48x48, Class A)
# Tall stilt-legged wooden food cache platform keeping dried meat out of wolves' reach.
# ---------------------------------------------------------------------------
def make_ice_rck() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cha = R["cha"]
    cr = R["cream"]
    sw = R["straw"]
    aka = R["aka"]
    gls = R["glass"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Ground contact shadow under all 4 stilts & overhanging platform
    c.shadow_ellipse(24.5, 41.5, 18.5, 4.0, ink[0])

    # 1) Back two stilt legs (depth-offset higher & darker: y=19..39, x=11..13 & x=34..36)
    for bx in (11, 34):
        c.vline(bx, 19, 39, wd[3])
        c.vline(bx + 1, 19, 39, wd[2])
        c.vline(bx + 2, 19, 39, wd[1])
        # Predator baffle bone/stone disc on back legs
        c.hline(bx - 1, bx + 3, 29, sw[3])
        c.hline(bx - 1, bx + 3, 30, sw[1])

    # 2) Hanging cured red meat strips & silver-blue frozen fish under the platform (y=21..31)
    # Hung from an under-beam (y=21) between the legs!
    c.hline(10, 37, 21, wd[2])
    # Frozen silver-cyan Arctic char fish on left (x=15..16, x=19..20)
    for fx in (15, 19):
        c.px(fx, 22, sw[4])  # twine
        c.vline(fx, 23, 28, gls[5])
        c.vline(fx + 1, 23, 28, gls[3])
        c.px(fx - 1, 25, gls[4])
        c.px(fx, 29, gls[4])  # tail fin
        c.px(fx + 1, 30, gls[3])
    # Cured red-ochre bison meat strips on right (x=25..27, x=30..31)
    for mx in (25, 30):
        c.px(mx, 22, sw[4])
        for my in range(23, 30):
            c.px(mx, my, aka[5] if my < 27 else aka[4])
            c.px(mx + 1, my, aka[3])
        c.px(mx, 24, cw[5])  # frost rime on meat

    # 3) Front two stilt legs (depth-offset lower & brighter: y=21..43, x=7..9 & x=38..40)
    for fx_l in (7, 38):
        c.vline(fx_l, 21, 43, cd[5])
        c.vline(fx_l + 1, 21, 43, cd[3])
        c.vline(fx_l + 2, 21, 43, wd[2])
        draw_frost_cobble(c, fx_l + 1, 43, 2, 1, snow=True)
        # Inverted bone/stone predator-guard collar halfway up front stilts (y=32..33)
        c.hline(fx_l - 1, fx_l + 3, 32, cr[5])
        c.hline(fx_l - 1, fx_l + 3, 33, sw[2])

    # 4) Elevated 3/4 log-pole platform deck (x=5..42, y=12..21 -> 8px deep 3/4 top deck + 2px front beam!)
    # Cross-bearer beam along front (y=19..21)
    c.rect(5, 19, 42, 20, wd[3])
    c.hline(5, 42, 19, cd[4])
    c.hline(5, 42, 21, wd[1])
    # 3/4 top log deck poles (y=12..18)
    for y in range(12, 19):
        ins = (18 - y) // 3
        for x in range(5 + ins, 42 - ins + 1):
            pole_mod = (x - ins) % 3
            c.px(x, y, cd[5] if pole_mod == 0 else (cd[4] if pole_mod == 1 else wd[3]))
    # Log end-grain circles along front edge (y=19..20)
    for lx_e in range(7, 41, 3):
        c.px(lx_e, 19, cd[6])
        c.px(lx_e + 1, 19, cd[4])
        c.px(lx_e, 20, wd[4])

    # 5) Stacked winter pelts & frost-covered rawhide food bales ON TOP of platform (y=5..16)
    # Left stack: folded spotted furs (x=9..23, y=6..15)
    for y in range(6, 16):
        ins = 2 if y == 6 else (1 if y in (7, 15) else 0)
        for x in range(9 + ins, 23 - ins + 1):
            g = (x * 13 + y * 17) % 7
            if y <= 9:
                col = cha[6] if g < 4 else (cr[4] if g == 4 else cha[5])
            elif y in (11, 13):
                col = dw[2]  # folded pelt layers!
            else:
                col = cha[4] if x < 19 else cha[3]
            c.px(x, y, col)
    # Right bale: lashed rawhide meat cache bundle dusted with snow (x=25..38, y=7..16)
    for y in range(7, 17):
        ins = 2 if y == 7 else (1 if y in (8, 16) else 0)
        for x in range(25 + ins, 38 - ins + 1):
            if y <= 9:
                col = cw[5] if (x + y) % 3 != 0 else cd[5]
            elif y <= 11:
                col = cd[5] if x < 34 else cd[4]
            else:
                col = cd[4] if x < 33 else cd[2]
            c.px(x, y, col)

    c.outline_opaque(dw[0], 0, 0, 47, 44)

    # Sinew bindings on top bales & stilt lashings AFTER outlining!
    for rx_b in (13, 19):
        c.vline(rx_b, 7, 14, sw[5])
    c.vline(29, 8, 15, sw[4])
    c.vline(34, 8, 15, sw[4])
    c.hline(26, 37, 12, sw[4])
    # Rawhide corner lashings on front beam
    c.rect(7, 19, 9, 20, sw[4])
    c.rect(38, 19, 40, 20, sw[4])
    c.hline(27, 34, 8, cw[5])

    return c


# ---------------------------------------------------------------------------
# 8. ph-w04-ice-glc (3x3 = 48x48, Class A)
# Translucent cyan-blue glacial ice block preserving dark silhouette of a frozen tusk inside.
# ---------------------------------------------------------------------------
def make_ice_glc() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    gls = R["glass"]
    tl = R["teal"]
    cw = R["coolwhite"]
    wh = R["white"]
    ink = R["ink"]

    # Cold dark blue-ink ground shadow
    c.shadow_ellipse(25.0, 42.0, 19.5, 4.0, ink[0])

    # Towering faceted glacial ice monolith (x=5..42, y=5..42)
    # 1) 3/4 Crystalline top ice plane: y=5..15 (11px deep faceted glacial top!)
    top_spans = [
        (14, 34), (10, 38), (8, 40), (7, 41), (6, 42),
        (5, 42), (5, 42), (6, 41), (7, 41), (8, 40), (9, 39),
    ]
    for idx, (lx, rx) in enumerate(top_spans):
        y = 5 + idx
        for x in range(lx, rx + 1):
            facet = (x + y * 2) // 7
            if idx <= 1 or x <= lx + 2:
                col = wh[6] if x < 28 else gls[6]
            elif idx == len(top_spans) - 1:
                # Razor-crisp bright ice front ridge separating 3/4 top shelf from front wall
                col = wh[6] if x < 31 else gls[6]
            else:
                col = gls[6] if (facet % 2 == 0 and x < 30) else (gls[5] if x < 34 else cw[4])
            c.px(x, y, col)
    # Internal crystalline fracture lines on 3/4 top plane
    c.line(15, 8, 22, 13, wh[6])
    c.line(28, 7, 33, 12, gls[4])

    # 2) Vertical faceted translucent cyan-blue front glacial wall: y=16..42
    for y in range(16, 43):
        nl = 1 if y in (24, 25, 38, 41, 42) else (2 if y >= 43 else 0)
        nr = 1 if y in (20, 21, 35, 36, 42) else 0
        lx = 6 + nl
        rx = 41 - nr
        for x in range(lx, rx + 1):
            rel_x = (x - lx) / max(1, rx - lx)
            rel_y = (y - 16) / 26.0
            diag = ((x + y) // 5) % 3
            if rel_x < 0.16:
                col = gls[5] if rel_y < 0.6 else gls[4]
            elif rel_x > 0.84 or rel_y > 0.85:
                col = gls[2] if diag > 0 else tl[1]
            else:
                col = gls[4] if (diag == 0 and rel_y < 0.55) else (gls[3] if diag != 2 else tl[2])
            c.px(x, y, col)

    # 3) Deep entombed silhouette of frozen mammoth head/shoulder + sweeping curved tusk INSIDE the ice!
    # Muted dark glacial blue (`gls[0..1]`) so it reads behind the cyan ice rather than painted on top!
    # Frozen woolly mammoth head & hump silhouette on right-center interior (x=23..35, y=19..36)
    c.ellipse(30.0, 26.5, 5.2, 6.2, gls[1])
    c.ellipse(25.5, 24.5, 3.8, 4.8, gls[1])
    c.ellipse(27.5, 27.0, 4.2, 4.5, gls[0])
    # Frozen trunk hanging down at x=22..24, y=28..36
    c.vline(23, 27, 35, gls[1])
    c.vline(24, 27, 36, gls[0])
    # Sweeping curved mammoth tusk preserved inside the ice (curving from x=24,y=28 out to x=12,y=22!)
    tusk_arc = [(24, 29), (21, 30), (18, 30), (15, 29), (13, 27), (12, 24), (13, 21), (15, 19)]
    for i in range(len(tusk_arc) - 1):
        x0, y0 = tusk_arc[i]
        x1, y1 = tusk_arc[i + 1]
        # Muted icy-ivory tint (cw[3] + gls[5]) so it looks refracted under 2 feet of blue ice!
        c.line(x0, y0, x1, y1, cw[4])
        c.line(x0, y0 + 1, x1, y1 + 1, tl[3])

    # Jagged smaller ice chunks & snow drifts around base (y=37..43)
    # Left ice shard
    for y in range(35, 43):
        c.hline(4, 9 + (y - 35) // 2, y, gls[5] if y < 38 else gls[3])
    c.line(5, 35, 8, 41, wh[6])
    # Right snow & ice drift
    c.ellipse(39.0, 41.0, 4.5, 2.5, cw[4])
    c.hline(36, 41, 39, wh[5])
    c.ellipse(14.0, 42.5, 5.0, 2.0, cw[4])
    c.hline(11, 17, 41, wh[5])

    # Outline with deep glacial navy-teal (`gls[0]`) — zero black!
    c.outline_opaque(gls[0], 0, 0, 47, 44)

    # Diagonal translucent surface specular refraction streaks CROSSING OVER the entombed tusk AFTER outlining!
    # Crossing over the mammoth/tusk proves visually that the tusk lies deep INSIDE the ice block!
    c.line(11, 29, 22, 18, gls[6])
    c.line(12, 29, 23, 18, wh[6])
    c.line(21, 36, 34, 23, gls[5])
    c.line(26, 37, 36, 27, gls[6])
    # Vertical facet ridge highlight on left-front corner
    c.vline(9, 16, 34, gls[6])
    c.px(9, 16, wh[6])
    c.px(9, 17, wh[6])

    return c


# ---------------------------------------------------------------------------
# 9. ph-w04-ice-car (2x2 = 32x32, Class B)
# Flat hide-covered boulder with half-carved ivory mammoth figurine and flint burins.
# ---------------------------------------------------------------------------
def make_ice_car() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    cha = R["cha"]
    dw = R["darkwood"]
    cr = R["cream"]
    sw = R["straw"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Ground shadow
    c.shadow_ellipse(16.5, 26.5, 13.0, 3.5, ink[0])

    # Flat-topped artisan boulder workbench (x=3..28, y=6..26)
    # 1) 3/4 Flat boulder top plane: y=6..17 (12px deep top plane!)
    for y in range(6, 18):
        ins = 3 if y == 6 else (2 if y in (7, 17) else (1 if y in (8, 16) else 0))
        for x in range(3 + ins, 28 - ins + 1):
            if y in (6, 17) and x < 22:
                col = st[5]
            else:
                col = st[4] if x < 20 else fl[3]
            c.px(x, y, col)

    # 2) Front rough rock elevation: y=18..26
    for y in range(18, 27):
        ins = 2 if y == 26 else (1 if y in (24, 25) else 0)
        for x in range(3 + ins, 28 - ins + 1):
            g = (x * 17 + y * 23) % 9
            if x < 10:
                col = st[3] if g < 6 else st[4]
            elif x < 22:
                col = st[2] if g < 6 else fl[2]
            else:
                col = st[1]
            c.px(x, y, col)
    # Frost speck on boulder left shoulder
    c.hline(6, 8, 8, cw[5])

    # 3) Warm reindeer-suede hide work-mat draped over center of boulder top & front lip (x=8..24, y=7..22)
    for y in range(7, 18):
        ragged = 1 if (y % 3 == 0) else 0
        for x in range(8 + ragged, 24 - (1 if y % 4 == 1 else 0)):
            c.px(x, y, cha[5] if (x + y < 28) else cha[4])
    # Hide flap hanging 4px down over the front boulder edge (x=10..22, y=18..22)
    for y in range(18, 23):
        ins = y - 18
        c.hline(10 + ins // 2, 22 - ins // 2, y, cha[3] if y < 21 else cha[2])
    c.hline(10, 22, 17, cha[6])  # front fold highlight of leather mat

    c.outline_opaque(kr[0], 0, 0, 31, 28)

    # Half-carved ivory mammoth figurine, ivory shavings, & flint burins AFTER outlining!
    # 1) Half-carved pale ivory mammoth figurine on left of hide mat (x=10..16, y=9..15)
    # Shadow under figurine on hide
    c.hline(10, 16, 15, dw[1])
    # Mammoth domed back, high head crown, legs, and tiny curved ivory tusk!
    c.rect(12, 11, 15, 14, cr[5])
    c.hline(13, 15, 10, cr[6])  # high shoulder hump
    c.rect(10, 10, 11, 13, cr[6])  # mammoth head
    c.px(10, 14, cr[4])  # trunk
    c.px(9, 13, cr[6])   # tiny carved tusk!
    c.px(8, 12, cr[5])   # tusk tip!
    c.px(13, 13, sw[3])  # carved relief groove
    # Tiny white ivory shavings/chips scattered on hide mat
    c.px(11, 16, cr[6])
    c.px(15, 16, cr[5])
    c.px(17, 14, cr[6])

    # 2) Two dark flint/obsidian burin chisels with bone handles on right of mat (x=18..23, y=9..15)
    # Burin 1 (diagonal)
    c.line(20, 10, 22, 12, sw[5])  # bone handle
    c.px(19, 11, kr[2])            # dark flint blade
    c.px(18, 12, kr[4])            # chipped flint bevel glint
    # Burin 2 (vertical-ish)
    c.vline(21, 13, 15, sw[4])
    c.px(21, 12, kr[1])
    c.px(21, 11, kr[4])

    return c


# ---------------------------------------------------------------------------
# 10. ph-w04-ice-wnd (4x2 = 64x32, Class B)
# Curved shelter screen of lashed antler frames and thick shaggy hides blocking wind.
# ---------------------------------------------------------------------------
def make_ice_wnd() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cha = R["cha"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    sw = R["straw"]
    cw = R["coolwhite"]
    red = R["red"]
    ink = R["ink"]

    # Curved ground contact shadow across the 4-tile span
    for x in range(4, 60):
        arc = int(round(((x - 31.5) ** 2) * 0.005))
        c.hline(x, x, 24 + arc, ink[0])
        c.hline(x, x, 25 + arc, ink[0])
        c.hline(x, x, 26 + arc, ink[0])

    # 4 Antler & mammoth-bone structural upright posts + forked antler tines at top (y=3..27)
    post_xs = [8, 23, 40, 55]
    for idx_p, px_p in enumerate(post_xs):
        arc = int(round(((px_p - 31.5) ** 2) * 0.005))
        # Forked reindeer antler tines protruding above hide ridge
        c.vline(px_p, 4 + arc, 25 + arc, cr[5])
        c.vline(px_p + 1, 4 + arc, 25 + arc, sw[3])
        c.line(px_p, 6 + arc, px_p - 2, 3 + arc, cr[6])  # left tine
        c.line(px_p + 1, 7 + arc, px_p + 3, 4 + arc, cr[4])  # right tine
        # Diagonal bone brace strut behind/side at outer ends
        if idx_p == 0:
            c.line(8, 12 + arc, 4, 25 + arc, sw[3])
        elif idx_p == 3:
            c.line(56, 12 + arc, 59, 25 + arc, sw[2])

    # 3 Curved overlapping shaggy hide panels stretched between the 4 antler posts!
    for x in range(7, 57):
        arc = int(round(((x - 31.5) ** 2) * 0.005))
        panel = 0 if x < 23 else (1 if x < 40 else 2)
        y_top = 7 + arc
        # Shaggy ragged fur fringe along bottom edge
        fringe = (x * 7) % 3
        y_bot = 23 + arc + (1 if fringe == 0 else 0)
        for y in range(y_top, y_bot + 1):
            dy = y - y_top
            g = (x * 19 + y * 29) % 11
            if dy <= 3:
                # 3/4 Thick rolled shaggy fur top ridge (4px deep!) dusted with windblown snow
                if dy <= 1 and ((x + y) % 3 == 0) and x < 48:
                    col = cw[5] if dy == 0 else cw[4]
                elif dy == 3:
                    col = cha[6] if panel == 1 else cd[5]
                else:
                    col = cha[5] if panel != 2 else cd[4]
            else:
                # Shaggy vertical pelt curtain face with vertical fur tuft streaks
                streak = (x * 13 + (y // 2) * 7) % 7
                if panel == 0:
                    col = cha[5] if streak < 3 else (cha[4] if streak < 6 else cha[3])
                elif panel == 1:
                    col = cd[4] if streak < 3 else (cha[4] if streak < 6 else wd[3])
                else:
                    col = wd[4] if streak < 2 else (wd[3] if streak < 5 else wd[2])
                if y >= y_bot - 1:
                    col = wd[1] if panel == 2 else cha[2]
            c.px(x, y, col)

    # Panel overlap seams & anchor boulders with snow drifts along foot of screen
    for px_p in (23, 40):
        arc = int(round(((px_p - 31.5) ** 2) * 0.005))
        c.vline(px_p, 7 + arc, 24 + arc, cr[4])
        c.vline(px_p + 1, 7 + arc, 24 + arc, dw[1])

    for bx in (7, 16, 31, 47, 56):
        arc = int(round(((bx - 31.5) ** 2) * 0.005))
        draw_frost_cobble(c, bx, 24 + arc, 3, 2, snow=True)

    c.outline_opaque(dw[0], 0, 0, 63, 29)

    # Rawhide lashings on the 4 antler posts & painted red-ochre clan chevron stripe AFTER outlining!
    for px_p in post_xs:
        arc = int(round(((px_p - 31.5) ** 2) * 0.005))
        c.rect(px_p, 8 + arc, px_p + 1, 9 + arc, red[4])
        c.rect(px_p, 17 + arc, px_p + 1, 18 + arc, sw[4])

    # Bold red-ochre Ice-Age clan zigzag motif painted across center hide panel (x=27..36)
    for dx in range(10):
        px_x = 27 + dx
        py_y = 15 + (dx % 2)
        c.px(px_x, py_y, red[4])
        c.px(px_x, py_y + 1, red[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w04-ice-hut", 4, 4, "Class A", make_ice_hut),
    ("ph-w04-ice-tnt", 3, 3, "Class A", make_ice_tnt),
    ("ph-w04-ice-sld", 3, 2, "Class B", make_ice_sld),
    ("ph-w04-ice-cac", 3, 2, "Class B", make_ice_cac),
    ("ph-w04-ice-fir", 3, 2, "Class B", make_ice_fir),
    ("ph-w04-ice-shw", 2, 3, "Class A", make_ice_shw),
    ("ph-w04-ice-rck", 3, 3, "Class A", make_ice_rck),
    ("ph-w04-ice-glc", 3, 3, "Class A", make_ice_glc),
    ("ph-w04-ice-car", 2, 2, "Class B", make_ice_car),
    ("ph-w04-ice-wnd", 4, 2, "Class B", make_ice_wnd),
]


def verify_buffer_strict(
    name: str,
    buf: np.ndarray,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> tuple[int, int]:
    if buf.shape != (expected_h, expected_w, 4):
        raise ValueError(f"{name}: shape {buf.shape} != {(expected_h, expected_w, 4)}")
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha values {alphas}")
    opaque_mask = buf[:, :, 3] == 255
    opaque = buf[opaque_mask][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite (0 opaque pixels)")
    uniq = np.unique(opaque, axis=0)
    for r, g, b in uniq:
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel detected")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")
    return int(len(opaque)), int(len(uniq))


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet."""
    cols, rows = 5, 2
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)
    stage_box_h = max(260, max_sp4_h + 12)
    footer_h = max(78, max_sp_h + 24)
    cell_w = 324
    cell_h = 16 + stage_box_h + footer_h
    hdr_h = 36

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "PH04 Megalith & Ice-Age Camp - Batch ph04_b02 Ice-Age Mammoth Domes, Sleds & Glacial Props (4x QA | prehistoric.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 44, 255),
            outline=(58, 68, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (stage_box_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        stage_rect = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(stage_rect), outline=(84, 98, 122, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + 14 + stage_box_h + (footer_h - sh - 12) // 2
        inset_rect = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        if not (
            inset_rect[2] < stage_rect[0]
            or inset_rect[0] > stage_rect[2]
            or inset_rect[3] < stage_rect[1]
            or inset_rect[1] > stage_rect[3]
        ):
            raise ValueError(f"{item_id}: 1x inset {inset_rect} overlaps 4x stage {stage_rect}")

        draw.rectangle(list(inset_rect), fill=(40, 47, 60, 255), outline=(88, 102, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w04-", "")
        text_y = y0 + 16 + stage_box_h
        draw.text((x0 + 12, text_y), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, text_y + 18), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(152, 168, 192, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = {it["id"]: (it["w"], it["h"]) for it in cat["batches"]["ph04_b02"]["items"]}
    if len(ITEMS) != 10 or {it[0] for it in ITEMS} != set(cat_items.keys()):
        raise ValueError("ITEMS mismatch against catalog.json ph04_b02")

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        if (wt, ht) != cat_items[item_id]:
            raise ValueError(f"{item_id}: tile size {(wt, ht)} != catalog {cat_items[item_id]}")
        canvas = fn()
        opaque_cnt, uniq_cnt = verify_buffer_strict(item_id, canvas.buf, wt * 16, ht * 16, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name}: {canvas.w}x{canvas.h}px | opaque={opaque_cnt} colors={uniq_cnt} pv=0 av=0 blk=0")

    build_preview_4x(generated)
    if not PREVIEW_PATH.is_file():
        raise ValueError("preview_4x.png was not created")
    print(f"Wrote {PREVIEW_PATH} (10/10 PASS)")


if __name__ == "__main__":
    main()
