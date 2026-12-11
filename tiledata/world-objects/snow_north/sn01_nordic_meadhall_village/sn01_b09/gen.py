#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN01 batch sn01_b09.

Slug: sn01_nordic_meadhall_village / Batch: sn01_b09
Title: 북방 성채·요새 목책·화살통·봉화대·성문 소품 (10)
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

BATCH_NAME = "sn01_b09"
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

    def snow_pillow(self, x0: int, x1: int, y_top: int, thickness: int = 3) -> None:
        wh = R["white"]
        cw = R["coolwhite"]
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            edge = 1 if (x == x0 or x == x1) else 0
            wave = 1 if ((x * 7 + y_top * 3) % 5 == 0) else 0
            yt = y_top + edge
            yb = y_top + thickness - 1 + wave - edge
            if yb < yt:
                yb = yt
            for y in range(yt, yb + 1):
                if y == yt:
                    self.px(x, y, wh[6] if x < (x0 + x1) // 2 + 4 else wh[5])
                elif y == yb:
                    self.px(x, y, cw[3])
                else:
                    self.px(x, y, wh[5] if (x + y) % 3 != 0 else wh[4])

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
# 1. sn-w01-frt-bcn (3x4 = 48x64, Class A)
# Stone-and-timber signal watch tower basket roaring with bright orange-gold warning fire.
# ---------------------------------------------------------------------------
def make_frt_bcn() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    st_rock, fg, st, ku = R["stone"], R["flagstone"], R["steel"], R["kuro"]
    rd, og, yl = R["red"], R["orange"], R["yellow"]

    # Heavy stacked fjord-granite pedestal base (straight vertical walls x=8..39, y=45..59)
    # 3/4 Granite top slab (y=45..50)
    c.chamfer_rect(8, 45, 39, 50, 1, st_rock[3])
    c.chamfer_rect(9, 45, 38, 49, 1, st_rock[4])
    c.hline(10, 37, 45, st_rock[5])
    # Granite block courses (y=51..59)
    c.rect(8, 51, 39, 59, st_rock[2])
    c.hline(8, 39, 51, st_rock[1])
    c.hline(8, 39, 55, st_rock[1])
    for jx in (15, 24, 32):
        c.vline(jx, 51, 55, st_rock[1])
        c.px(jx + 1, 52, st_rock[4])
    for jx in (12, 20, 29, 35):
        c.vline(jx, 55, 59, fg[0])

    # Sturdy timber tower scaffold & X-bracing rising from stone plinth (x=12..35, y=27..47)
    # Rear recessed posts for 3/4 depth
    for rx in (16, 30):
        c.rect(rx, 27, rx + 1, 45, wd[1])
    # X-bracing beams
    c.thick_line(14, 29, 33, 45, 1, wd[2])
    c.thick_line(33, 29, 14, 45, 1, wd[2])
    c.line(14, 28, 33, 44, cd[3])
    # Front upright heavy spruce posts (straight vertical x=12..14, x=33..35)
    for px0 in (12, 33):
        c.rect(px0, 27, px0 + 2, 47, wd[1])
        c.vline(px0 + 1, 27, 46, cd[4])
        # Forged iron collar bands
        for iy in (30, 44):
            c.hline(px0, px0 + 2, iy, st[3])
            c.px(px0 + 1, iy, st[5])
    # Horizontal mid-tie timber beam (y=36..38) + snow flecks
    c.rect(11, 36, 36, 38, wd[2])
    c.hline(11, 36, 36, cd[4])

    # Forged-iron slotted signal fire basket (x=9..38, y=15..27)
    c.rect(10, 25, 37, 27, ku[2])  # heavy iron bottom plate
    c.hline(10, 37, 25, st[3])
    # Glowing coal bed inside basket visible between vertical cage ribs!
    c.poly([(10, 17), (37, 17), (35, 25), (12, 25)], rd[2])
    # Wrought-iron vertical ribs & top rim hoop
    for bx in (10, 14, 18, 22, 25, 29, 33, 37):
        top_x = bx - 1 if bx < 24 else (bx + 1 if bx > 24 else bx)
        c.thick_line(top_x, 16, bx, 25, 0, ku[2])
        c.line(top_x, 16, bx, 25, st[3] if bx < 28 else ku[3])
    c.ellipse_ring(23.5, 16.0, 14.5, 3.2, st[4], 56)
    # Pitch-soaked logs stacked in basket
    c.thick_line(14, 17, 31, 14, 1, dw[1])
    c.thick_line(16, 14, 33, 17, 1, wd[2])

    # Snow pillows clinging to cool stone plinth corners & lower cross-beam
    c.snow_pillow(8, 15, 44, 2)
    c.snow_pillow(32, 39, 44, 2)
    c.snow_pillow(7, 15, 58, 2)
    c.snow_pillow(32, 40, 58, 2)

    # Outer dark-red flame body before silhouette outline
    flames_outer = [
        [(13, 16), (16, 8), (20, 16)],
        [(18, 17), (23, 2), (29, 17)],
        [(27, 16), (31, 7), (34, 16)],
        [(11, 16), (13, 11), (15, 16)],
        [(32, 16), (35, 11), (36, 16)],
    ]
    for pts in flames_outer:
        c.poly(pts, rd[3])

    c.outline_silhouette(ku[0], 5, 1, 42, 61)
    c.shadow_under(8, 40, 61, 62, R["ink"][0])

    # Roaring bright orange-gold warning fire & glowing cage embers drawn AFTER outlining!
    for ex in (12, 16, 20, 24, 27, 31):
        c.vline(ex, 20, 24, og[4] if ex % 3 != 0 else yl[4])
        c.px(ex + 1, 22, rd[4])
    c.ellipse(23.5, 16.0, 9.5, 2.2, og[4])
    flames_inner = [
        ([(14, 16), (16, 9), (19, 16)], og[4], (16, 11, 16)),
        ([(19, 16), (23, 3), (28, 16)], og[5], (23, 6, 16)),
        ([(28, 16), (31, 8), (33, 16)], og[4], (31, 11, 16)),
    ]
    for pts, ocol, (yx, yy0, yy1) in flames_inner:
        c.poly(pts, ocol)
        c.vline(yx, yy0, yy1, yl[5])
    c.vline(24, 8, 16, yl[5])
    c.vline(22, 9, 16, yl[4])
    # Soaring warning sparks
    for sx, sy, scol in ((18, 4, og[5]), (26, 2, yl[5]), (30, 5, og[4]), (14, 6, rd[4])):
        c.px(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 2. sn-w01-frt-cat (4x3 = 64x48, Class A)
# Heavy spruce torsion catapult loaded with frosted boulders and iron-bound throwing arm.
# ---------------------------------------------------------------------------
def make_frt_cat() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    st, ku, ch, sw = R["steel"], R["kuro"], R["cha"], R["straw"]
    st_rock = R["stone"]

    # Rear recessed siege wheels for 3/4 depth (cx=17, cx=47, cy=36)
    for wx in (17, 47):
        c.ellipse(wx, 36.0, 5.0, 4.5, dw[1])

    # Massive 3/4 rectangular spruce siege chassis (x=7..56, top deck y=27..33, side beam y=34..38)
    c.rect(7, 27, 56, 33, fw[3])
    c.rect(8, 27, 55, 32, fw[4])
    c.hline(8, 55, 27, cd[5])
    c.rect(7, 34, 56, 38, wd[2])
    c.hline(7, 56, 34, wd[1])
    # Iron corner plates & rivets on frame
    for ix in (7, 24, 39, 54):
        c.rect(ix, 33, ix + 2, 38, st[2])
        c.px(ix + 1, 35, st[5])

    # Twisted rope torsion skein & iron winch ratchet on right half (x=41..52, y=26..34)
    c.ellipse(44.0, 30.0, 3.5, 3.5, sw[4])
    c.ellipse(44.0, 30.0, 2.3, 2.3, ch[6])
    c.rect(49, 25, 53, 31, st[2])
    c.line(51, 25, 55, 21, cd[5])  # winch crank lever

    # Iron-bound spruce throwing arm angled back-left from torsion skein (43, 30) to spoon (11, 11)!
    c.thick_line(43, 30, 13, 13, 2, wd[3])
    c.thick_line(43, 29, 13, 12, 1, ch[6])
    # Forged iron reinforcing bands along throwing arm
    for bx, by in ((34, 24), (26, 20), (19, 16)):
        c.rect(bx, by - 1, bx + 1, by + 2, st[3])
        c.px(bx, by, st[5])
    # Iron-rimmed spoon bucket at (11, 11) loaded with a frosted granite boulder!
    c.ellipse(11.5, 12.5, 5.2, 3.5, wd[2])
    c.ellipse_ring(11.5, 12.5, 5.2, 3.5, st[3], 32)
    # Frosted granite siege boulder seated in spoon (cx=11.5, cy=9.5)
    c.ellipse(11.5, 9.5, 4.2, 3.8, st_rock[2])
    c.ellipse(11.0, 9.0, 3.3, 3.0, st_rock[4])
    c.snow_pillow(9, 14, 6, 2)

    # Tall upright crossbar gallows frame straddling the arm (x=34..40, y=12..34)
    # Rear upright post (x=38..40, y=12..30)
    c.rect(38, 12, 40, 30, wd[2])
    # Horizontal top crossbar & leather strike pad (x=32..41, y=12..16)
    c.rect(32, 12, 41, 16, wd[2])
    c.hline(32, 41, 12, cd[4])
    c.rect(34, 15, 38, 17, ch[4])  # leather impact cushion
    # Diagonal timber brace & front upright post (x=34..36, y=14..34)
    c.thick_line(36, 18, 46, 32, 1, wd[2])
    c.thick_line(34, 18, 24, 32, 1, wd[3])
    c.rect(34, 13, 36, 34, wd[2])
    c.vline(34, 13, 33, cd[5])
    c.snow_pillow(32, 41, 10, 3)

    # Heavy iron-shod front siege wheels (cx=15, cx=45, cy=38) + spare frosted boulders
    for wx in (15, 45):
        c.ellipse(wx, 38.0, 5.5, 5.0, ku[2])  # iron tire
        c.ellipse(wx, 38.0, 4.3, 3.8, wd[3])
        c.ellipse(wx, 38.0, 1.8, 1.8, st[4])  # iron hub
        c.hline(wx - 4, wx + 4, 38, wd[1])
        c.vline(wx, 34, 42, wd[1])
        c.snow_pillow(wx - 4, wx + 4, 42, 2)

    # Two spare frosted ammunition boulders stacked on ground front-left (x=24..34, y=38..43)
    for rx, ry in ((27, 40), (32, 41)):
        c.ellipse(rx, ry, 3.0, 2.5, st_rock[3])
        c.px(rx - 1, ry - 1, R["white"][6])

    c.outline_silhouette(dw[0], 3, 4, 59, 45)
    c.shadow_under(6, 56, 45, 46, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w01-frt-bal (3x2 = 48x32, Class B)
# Swivel-mounted fortified iron-and-timber ballista armed with a thick steel bolt.
# ---------------------------------------------------------------------------
def make_frt_bal() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    st, ku, ch, sw = R["steel"], R["kuro"], R["cha"], R["straw"]

    # Heavy 3/4 cruciform timber & iron swivel pedestal base (x=11..35, y=21..28)
    c.rect(11, 25, 35, 28, wd[2])
    c.hline(12, 34, 25, cd[4])
    c.rect(18, 22, 27, 27, wd[1])
    # Iron swivel turntable collar (x=19..26, y=19..22)
    c.rect(19, 19, 26, 22, st[2])
    c.hline(19, 26, 19, st[5])

    # Rear/Upper recurved composite bow arm & iron torsion cage (3/4 perspective depth!)
    c.thick_line(26, 10, 18, 5, 1, wd[2])
    c.line(18, 5, 14, 6, ku[3])
    c.rect(24, 8, 28, 12, st[2])  # upper torsion spring drum
    c.px(26, 9, ch[6])

    # Taut braided bowstring drawn back from upper tip (14, 6) -> trigger (8, 14) -> lower tip (15, 23)
    c.line(14, 6, 8, 14, sw[5])
    c.line(8, 14, 15, 23, sw[4])

    # Wide 3/4 fortified ballista stock & iron slider trough (x=6..38, y=12..18, pointing right!)
    c.rect(6, 12, 38, 18, wd[2])
    c.rect(7, 12, 37, 15, fw[4])
    c.hline(7, 37, 12, cd[5])
    # Iron bolt guide channel & rear ratchet trigger handle
    c.hline(8, 38, 14, st[2])
    c.rect(6, 13, 9, 19, st[3])
    c.px(7, 14, st[5])

    # Thick forged-steel glacier-piercing bolt seated in channel pointing right (x=10..44, y=13..15)!
    c.hline(10, 39, 14, ch[6])  # heavy ash bolt shaft
    c.hline(10, 13, 13, st[5])  # iron tail vanes
    c.hline(10, 13, 15, st[4])
    # Barbed gleaming steel broadhead protruding right (x=38..44, y=12..16)
    c.poly([(38, 12), (44, 14), (38, 16)], st[4])
    c.hline(38, 43, 13, st[6])
    c.px(44, 14, R["white"][6])

    # Front/Lower torsion drum & recurved bow arm overlapping stock front (y=15..24)
    c.rect(24, 15, 28, 20, st[2])
    c.frame(24, 15, 28, 20, st[4])
    c.rect(25, 16, 27, 19, ch[5])  # twisted sinew coil
    c.thick_line(25, 19, 18, 23, 1, wd[3])
    c.line(25, 18, 15, 23, cd[5])

    # Snow flecks on pedestal base
    c.snow_pillow(11, 17, 24, 2)
    c.snow_pillow(29, 35, 24, 2)

    c.outline_silhouette(ku[0], 2, 3, 46, 29)
    c.shadow_under(10, 36, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w01-frt-spk (3x2 = 48x32, Class B)
# Crossed sharpened spruce stakes bound with iron chains and encrusted with icicles.
# ---------------------------------------------------------------------------
def make_frt_spk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    ch, cr, st, ku, gl, wh = R["cha"], R["cream"], R["steel"], R["kuro"], R["glass"], R["white"]

    # Rear-angled sharpened spruce stakes (pointing up-left, darker for 3/4 depth)
    rear_stakes = [9, 18, 27, 36]
    for sx in rear_stakes:
        c.thick_line(sx + 5, 26, sx - 3, 6, 1, wd[2])
        c.line(sx + 4, 25, sx - 3, 6, wd[3])
        # Sharpened pale whittled point
        c.line(sx - 2, 9, sx - 4, 5, ch[6])
        c.px(sx - 4, 5, cr[6])

    # Heavy horizontal octagonal central log spine (x=5..42, y=16..20)
    c.rect(5, 16, 42, 20, wd[2])
    c.hline(5, 42, 16, cd[4])
    c.hline(5, 42, 17, wd[3])
    c.hline(5, 42, 20, dw[1])

    # Front-angled sharpened spruce stakes (pointing up-right, brighter top-left light!)
    front_stakes = [11, 20, 29, 38]
    for sx in front_stakes:
        c.thick_line(sx - 5, 27, sx + 3, 6, 1, wd[3])
        c.line(sx - 5, 26, sx + 3, 5, cd[4])
        # Whittled golden-cream spear tips
        c.thick_line(sx + 1, 9, sx + 4, 5, 0, ch[6])
        c.px(sx + 3, 5, cr[6])
        c.px(sx + 4, 4, wh[6])

    # Heavy forged-iron chains binding each crossed stake joint & draping between them!
    for idx, jx in enumerate((10, 19, 28, 37)):
        c.rect(jx - 1, 16, jx + 2, 20, ku[2])
        c.px(jx, 17, st[5])
        c.px(jx + 1, 19, st[4])
        if idx < 3:
            # Hanging iron chain catenary loop
            c.line(jx + 2, 19, jx + 5, 22, ku[2])
            c.line(jx + 5, 22, jx + 8, 19, st[4])
            c.px(jx + 5, 22, st[5])

    # Crisp winter snowdrifts banked at base + gleaming cyan icicles hanging under spine!
    c.snow_pillow(5, 16, 26, 2)
    c.snow_pillow(21, 31, 26, 2)
    c.snow_pillow(34, 43, 26, 2)
    c.snow_pillow(12, 17, 15, 2)
    c.snow_pillow(30, 35, 15, 2)
    for ix, ilen in ((8, 3), (15, 4), (24, 3), (33, 4), (40, 3)):
        for dy in range(ilen):
            c.px(ix, 21 + dy, wh[6] if dy == 0 else gl[6 - min(dy, 2)])

    c.outline_silhouette(dw[0], 2, 2, 45, 29)
    c.shadow_under(5, 43, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w01-frt-bnr (2x4 = 32x64, Class A)
# Tall snow-dusted ash spear pole flying a crimson-and-navy Nordic raven war banner.
# ---------------------------------------------------------------------------
def make_frt_bnr() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    rd, mp, nv, yl = R["red"], R["maple"], R["navy"], R["yellow"]
    st, ku, st_rock = R["steel"], R["kuro"], R["stone"]

    # Weighted stone & crossed-timber snow socket base (x=5..20, y=53..59)
    c.chamfer_rect(5, 53, 20, 59, 1, st_rock[2])
    c.chamfer_rect(6, 53, 19, 57, 1, st_rock[4])
    c.rect(7, 51, 13, 56, wd[2])
    c.snow_pillow(5, 19, 57, 2)

    # Tall ash spear pole (x=8..10, y=7..55) + winged steel war-spearhead at peak (y=2..8)
    c.rect(8, 7, 10, 55, wd[2])
    c.vline(8, 7, 55, cd[5])
    c.vline(9, 7, 55, R["cha"][6])
    # Gleaming forged-steel Norse spearhead
    c.poly([(9, 2), (12, 7), (9, 9), (6, 7)], st[4])
    c.vline(9, 2, 8, st[6])
    c.hline(6, 12, 8, st[3])  # winged lugs

    # Horizontal iron-bound banner crossbar arm (x=8..27, y=10..12) + snow cap!
    c.rect(8, 10, 27, 12, wd[2])
    c.hline(8, 27, 10, cd[4])
    c.px(27, 11, yl[4])  # brass end finial
    c.snow_pillow(11, 26, 9, 2)

    # Hanging Crimson-and-Navy Split-Swallowtail Nordic Raven War Banner (x=11..26, y=12..50)
    for y in range(12, 51):
        # Swallowtail V-cutout at bottom (y=43..50)
        for x in range(11, 27):
            if y >= 43:
                dist_mid = abs(x - 18.5)
                if dist_mid < (y - 42) * 0.85:
                    continue
            # Slight wind ripple shading
            ripple = 1 if (24 <= y <= 31 or y >= 44) else 0
            # Golden rune border on left, right, top
            if x in (11, 26) or y == 13:
                col = yl[4] if (x + y) % 2 == 0 else R["cha"][6]
            # Upper & lower navy bands, central rich crimson field (y=17..39)
            elif y < 17 or y > 39:
                col = nv[3 - ripple] if x < 21 else nv[2]
            else:
                col = rd[3 - ripple] if x < 22 else mp[2]
            c.px(x, y, col)

    # Golden Sun-Ring & Bold Spread-Winged Dark Norse Raven Emblem (center cx=18.5, cy=27)
    c.ellipse(18.5, 27.5, 5.5, 5.5, yl[4])
    c.ellipse(18.5, 27.5, 4.2, 4.2, rd[3])
    # Spread-winged Nordic raven silhouette in deep midnight kuro/navy!
    # Body & tail
    c.vline(18, 23, 32, ku[0])
    c.vline(19, 24, 32, ku[1])
    c.hline(17, 20, 32, ku[0])  # fanned tail feathers
    # Head & beak turned left
    c.rect(16, 23, 18, 24, ku[0])
    c.px(15, 24, ku[1])
    # Sweeping spread wings left & right with feathered tips
    c.poly([(13, 25), (17, 26), (17, 29), (14, 29)], ku[0])
    c.poly([(24, 25), (20, 26), (20, 29), (23, 29)], ku[0])
    c.px(13, 27, ku[1])
    c.px(24, 27, ku[1])

    c.outline_silhouette(ku[0], 3, 1, 29, 61)
    c.shadow_under(5, 22, 61, 62, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w01-frt-qvr (2x2 = 32x32, Class B)
# Iron-bound pine barrel bristling with pitch-tipped fire arrows and iron spears.
# ---------------------------------------------------------------------------
def make_frt_qvr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    ch, st, ku, rd, og, yl = R["cha"], R["steel"], R["kuro"], R["red"], R["orange"], R["yellow"]

    # Three tall iron-headed guard spears rising on left-back of barrel (y=3..16)
    for sx, sy_tip in ((10, 3), (13, 5), (16, 4)):
        c.vline(sx, sy_tip + 4, 16, ch[5])
        # Gleaming leaf-shaped steel spearhead
        c.poly([(sx, sy_tip), (sx + 1, sy_tip + 3), (sx, sy_tip + 4), (sx - 1, sy_tip + 3)], st[4])
        c.vline(sx, sy_tip, sy_tip + 3, st[6])
        c.px(sx, sy_tip + 5, rd[4])  # crimson wool tassel

    # Four pitch-wrapped fire arrows bristling on right side of barrel (y=5..16)
    arrows = [(18, 6, True), (21, 5, True), (23, 8, False), (15, 8, False)]
    for ax, ay_tip, _lit in arrows:
        c.vline(ax, ay_tip + 2, 16, cd[5])
        # Blackened tar-soaked cloth bulb head
        c.rect(ax - 1, ay_tip, ax + 1, ay_tip + 2, ku[1])
        c.px(ax, ay_tip + 3, rd[3])  # red binding cord

    # Stout iron-bound pine munitions barrel (cx=15.5, y=13..28)
    c.ellipse(15.5, 14.0, 7.2, 2.6, dw[0])  # dark open barrel mouth behind shafts
    for y in range(15, 28):
        bulge = 1 if (18 <= y <= 24) else 0
        x0, x1 = 9 - bulge, 22 + bulge
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            col = ch[5] if rel < 0.35 else (ch[4] if rel < 0.7 else wd[2])
            if x in (11, 15, 19):
                col = wd[1] if rel > 0.5 else ch[3]
            c.px(x, y, col)
    # Front elliptical barrel rim & twin riveted iron hoops
    c.hline(9, 22, 15, cd[5])
    for hy in (18, 25):
        b = 1 if (18 <= hy <= 24) else 0
        c.hline(9 - b, 22 + b, hy, st[1])
        c.hline(9 - b, 22 + b, hy - 1, st[3])
        c.px(12, hy - 1, st[5])
        c.px(19, hy - 1, st[5])

    c.snow_pillow(8, 13, 26, 2)
    c.snow_pillow(19, 23, 26, 2)

    c.outline_silhouette(dw[0], 6, 1, 26, 29)
    c.shadow_under(8, 23, 29, 30, R["ink"][0])

    # Smoldering bright ember/flame tips on the two lit pitch arrows drawn AFTER outlining!
    for ax, ay_tip in ((18, 6), (21, 5)):
        c.px(ax, ay_tip, og[4])
        c.px(ax, ay_tip - 1, yl[5])
        c.px(ax - 1, ay_tip, rd[4])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w01-frt-hrn (2x2 = 32x32, Class B)
# Timber parapet mount cradling an enormous iron-banded war horn.
# ---------------------------------------------------------------------------
def make_frt_hrn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    cr, ch, yl, st, rd = R["cream"], R["cha"], R["yellow"], R["steel"], R["red"]

    # Heavy 3/4 timber parapet trestle mount (x=5..26, y=15..27)
    # Base sill platform
    c.rect(5, 24, 26, 27, wd[2])
    c.hline(5, 26, 24, cd[4])
    # Twin Y-notched upright timber cradles (x=8..11, x=20..23)
    for ux in (8, 20):
        c.rect(ux, 15, ux + 3, 25, wd[2])
        c.vline(ux + 1, 15, 24, cd[4])
        c.px(ux + 1, 20, st[5])  # iron bolt

    # Enormous curved Nordic ivory-and-horn war horn resting across cradles (x=3..28, y=5..19)!
    # Sweeping horn curve from narrow mouthpiece on left (4, 9) -> belly (15, 16) -> wide bell on right (26, 9)
    horn_spine = [(4, 10), (7, 13), (11, 15), (16, 16), (21, 14), (25, 10)]
    radii = [1, 1, 2, 3, 3, 4]
    for i in range(len(horn_spine) - 1):
        c.thick_line(
            horn_spine[i][0], horn_spine[i][1],
            horn_spine[i + 1][0], horn_spine[i + 1][1],
            radii[i], ch[5],
        )
    for i in range(len(horn_spine) - 1):
        c.thick_line(
            horn_spine[i][0], horn_spine[i][1] - 1,
            horn_spine[i + 1][0], horn_spine[i + 1][1] - 1,
            max(1, radii[i] - 1), cr[5],
        )
    # Mouthpiece ferrule on top-left
    c.rect(3, 9, 5, 11, yl[4])
    c.px(3, 9, cr[6])

    # Riveted forged-iron & brass bands around horn + red leather carry sling
    for bx, by, bh in ((11, 13, 4), (17, 13, 5)):
        c.rect(bx, by, bx + 1, by + bh, st[3])
        c.px(bx, by + 1, yl[5])
    # Hanging crimson braided sling loop under horn
    c.line(11, 18, 14, 21, rd[3])
    c.line(14, 21, 17, 18, rd[4])

    # Flared bronze-rimmed bell opening on right (cx=26, cy=9.5, rx=2.5, ry=4.8)
    c.ellipse(26.0, 9.5, 2.6, 4.8, ch[6])
    c.ellipse(26.0, 9.5, 2.2, 4.0, yl[4])
    c.ellipse(26.3, 9.5, 1.4, 2.8, dw[0])  # deep hollow horn interior

    # Snow flecks at base corners
    c.snow_pillow(5, 10, 26, 2)
    c.snow_pillow(21, 26, 26, 2)

    c.outline_silhouette(dw[0], 1, 3, 29, 29)
    c.shadow_under(5, 26, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w01-frt-box (2x3 = 32x48, Class A)
# Narrow steep-roofed Nordic timber sentry box dusted with snow and lit by a hanging lantern.
# ---------------------------------------------------------------------------
def make_frt_box() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    rd, cr, st, og, yl, gl, wh = R["red"], R["cream"], R["steel"], R["orange"], R["yellow"], R["glass"], R["white"]

    # Raised 3/4 timber sentry floor platform (x=5..26, y=40..43)
    c.rect(5, 40, 26, 43, wd[2])
    c.hline(5, 26, 40, fw[4])

    # Straight vertical Nordic timber booth walls (x=6..25, y=14..40)
    c.rect(6, 14, 25, 40, wd[2])
    for vx in (8, 23):
        c.vline(vx, 14, 40, cd[3])

    # Sheltered arched sentry doorway opening (x=10..21, y=18..39)
    c.rect(10, 20, 21, 39, dw[0])
    c.ellipse(15.5, 20.0, 5.5, 3.0, dw[0])
    # Warm lantern-lit back plank glimpse inside booth
    c.rect(12, 21, 19, 32, dw[2])
    c.vline(15, 21, 32, dw[1])

    # Lower front waist barrier / shield apron painted in Nordic crimson & cream chevrons (y=31..39)!
    c.rect(9, 31, 22, 39, rd[2])
    c.hline(9, 22, 31, cd[4])  # waist rail
    for y in range(32, 39):
        for x in range(10, 22):
            d = abs(x - 15.5) + (y - 32)
            if int(d) % 4 in (0, 1):
                c.px(x, y, cr[5] if x < 18 else cr[4])
            else:
                c.px(x, y, rd[3] if x < 18 else rd[2])
    c.hline(9, 22, 39, st[3])  # bottom iron band

    # Steep-eaved 3/4 Nordic Gable Roof (x=3..28, y=3..16) + carved finial!
    c.vline(15, 1, 3, cd[4])
    c.poly([(15, 3), (28, 15), (3, 15)], wd[2])
    c.poly([(15, 4), (26, 14), (5, 14)], cd[3])
    # Thick fluffy winter snow blanket draped down steep gable slopes + icicles
    for dx in range(13):
        y_s = 3 + (dx * 11) // 12
        c.snow_pillow(15 - dx, 16 + dx, max(2, y_s - 1), 3)
    for ix in (5, 25):
        c.px(ix, 16, wh[6])
        c.px(ix, 17, gl[5])

    # Hanging wrought-iron bracket & storm lantern on right post (x=24..28, y=18..25)
    c.hline(23, 27, 18, st[3])
    c.rect(25, 19, 28, 24, st[1])
    c.hline(25, 28, 19, st[4])

    c.snow_pillow(4, 9, 42, 2)
    c.snow_pillow(22, 27, 42, 2)

    c.outline_silhouette(dw[0], 1, 0, 30, 45)
    c.shadow_under(5, 27, 45, 46, R["ink"][0])

    # Warm amber lantern glow drawn AFTER outlining!
    c.rect(26, 20, 27, 23, og[4])
    c.px(26, 21, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w01-frt-brz (2x3 = 32x48, Class A)
# Carved granite pillar topped with wrought-iron dragon fire bowl ablaze against the frost.
# ---------------------------------------------------------------------------
def make_frt_brz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st_rock, fg, ku, st = R["stone"], R["flagstone"], R["kuro"], R["steel"]
    rd, og, yl = R["red"], R["orange"], R["yellow"]

    # Stepped fjord-granite plinth base (x=6..25, y=38..43)
    c.chamfer_rect(6, 38, 25, 43, 1, st_rock[2])
    c.chamfer_rect(7, 38, 24, 41, 1, st_rock[4])
    c.hline(8, 23, 38, st_rock[5])

    # Carved octagonal granite pillar shaft (straight vertical x=9..22, y=19..38)
    c.rect(9, 19, 22, 38, st_rock[2])
    c.rect(10, 19, 19, 37, st_rock[3])
    c.vline(10, 19, 37, st_rock[5])
    # Carved Nordic knotwork channel down front face (x=14..17, y=22..35)
    c.rect(14, 22, 17, 35, fg[1])
    for ky in range(23, 35, 3):
        c.px(15, ky, st_rock[4])
        c.px(16, ky + 1, st_rock[4])
    # Flared granite capital collar (x=7..24, y=17..20)
    c.rect(7, 17, 24, 20, st_rock[3])
    c.hline(7, 24, 17, st_rock[5])

    # Wrought-iron dragon-prow fire cauldron atop pillar (x=4..27, y=11..17)
    c.poly([(8, 12), (23, 12), (21, 17), (10, 17)], ku[2])
    c.hline(8, 23, 12, st[4])
    # Twin forged-iron dragon heads jutting outward left (x=4..8) & right (x=23..27)!
    c.poly([(8, 13), (5, 11), (4, 13), (7, 15)], ku[2])
    c.px(5, 11, st[5])
    c.poly([(23, 13), (26, 11), (27, 13), (24, 15)], ku[2])
    c.px(26, 11, st[4])

    # Unmelted snow patches on cool lower stone plinth
    c.snow_pillow(6, 11, 37, 2)
    c.snow_pillow(20, 25, 42, 2)

    # Flame silhouette body before outline
    c.poly([(10, 12), (13, 5), (16, 12)], rd[3])
    c.poly([(13, 12), (16, 2), (20, 12)], rd[3])
    c.poly([(17, 12), (20, 6), (22, 12)], rd[3])

    c.outline_silhouette(ku[0], 2, 0, 29, 45)
    c.shadow_under(6, 25, 45, 46, R["ink"][0])

    # Blazing golden-orange frost-defying flame core drawn AFTER outlining!
    c.hline(10, 21, 12, og[4])
    c.poly([(11, 12), (13, 6), (15, 12)], og[4])
    c.poly([(14, 12), (16, 3), (19, 12)], og[5])
    c.poly([(18, 12), (20, 7), (21, 12)], og[4])
    c.vline(16, 5, 12, yl[5])
    c.vline(15, 7, 12, yl[4])
    c.px(13, 9, yl[5])
    c.px(19, 3, yl[5])  # spark
    c.px(12, 3, og[4])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w01-frt-chd (3x2 = 48x32, Class B)
# Heavy wooden parapet rack holding stacked drop-stones and iron pitch cauldron.
# ---------------------------------------------------------------------------
def make_frt_chd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    st_rock, st, ku, og, yl = R["stone"], R["steel"], R["kuro"], R["orange"], R["yellow"]

    # Heavy 3/4 fortified parapet timber platform skid (x=4..43, y=23..28)
    c.rect(4, 23, 43, 28, wd[2])
    c.rect(5, 23, 42, 25, fw[3])
    c.hline(5, 42, 23, cd[4])

    # Left bay (x=5..24, y=11..25): sturdy timber ammunition crib stacked with frosted drop-stones!
    c.rect(5, 15, 24, 24, wd[1])
    # Pyramid of 6 heavy round granite drop-stones inside crib
    boulders = [(9, 18), (15, 18), (20, 18), (12, 14), (17, 14), (14, 11)]
    for bx, by in boulders:
        c.ellipse(bx, by, 3.0, 2.6, st_rock[2])
        c.ellipse(bx - 0.4, by - 0.4, 2.2, 1.8, st_rock[4])
        c.px(bx - 1, by - 1, R["white"][6])  # frost cap
    # Front retaining slats of stone crib
    c.rect(5, 15, 6, 25, wd[2])
    c.rect(23, 15, 24, 25, wd[2])
    c.hline(5, 24, 17, cd[4])
    c.hline(5, 24, 21, wd[3])

    # Right bay (x=27..42, y=4..25): parapet pulley davit crane & suspended boiling-pitch cauldron!
    # Vertical crane post (x=27..29, y=4..25) + horizontal overhang boom (x=27..41, y=5..7)
    c.rect(27, 5, 29, 25, wd[2])
    c.vline(27, 5, 24, cd[5])
    c.rect(27, 5, 41, 7, wd[2])
    c.hline(27, 41, 5, cd[4])
    c.line(29, 11, 34, 7, wd[3])  # knee brace
    c.snow_pillow(27, 41, 3, 3)

    # Forged iron pulley wheel & vertical suspension chain at x=36
    c.ellipse(36.0, 8.0, 2.0, 2.0, st[4])
    c.vline(36, 9, 13, st[5])

    # Suspended cast-iron tipping pitch cauldron (cx=36, y=13..22) over ember pan
    c.ellipse_ring(36.0, 14.0, 4.5, 2.8, st[3], 24)  # iron bail arch
    c.ellipse(36.0, 18.0, 5.2, 4.0, ku[2])
    c.ellipse(35.5, 17.5, 4.2, 3.2, ku[3])
    c.ellipse(36.0, 15.0, 4.8, 1.8, st[3])
    c.ellipse(36.0, 15.0, 3.8, 1.2, dw[0])  # dark boiling pitch inside
    # Small iron ember pan on deck beneath cauldron (x=32..40, y=23..25)
    c.rect(32, 23, 40, 25, ku[1])

    c.snow_pillow(4, 10, 26, 2)

    c.outline_silhouette(dw[0], 2, 1, 45, 29)
    c.shadow_under(5, 43, 29, 30, R["ink"][0])

    # Glowing warming coals under pitch kettle drawn AFTER outlining!
    c.hline(33, 39, 23, og[4])
    c.px(35, 23, yl[5])
    c.px(37, 23, og[5])
    return c


# ---------------------------------------------------------------------------
# Registry, strict verification & 4x QA sheet builder
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w01-frt-bcn", 3, 4, "Class A", make_frt_bcn),
    ("sn-w01-frt-cat", 4, 3, "Class A", make_frt_cat),
    ("sn-w01-frt-bal", 3, 2, "Class B", make_frt_bal),
    ("sn-w01-frt-spk", 3, 2, "Class B", make_frt_spk),
    ("sn-w01-frt-bnr", 2, 4, "Class A", make_frt_bnr),
    ("sn-w01-frt-qvr", 2, 2, "Class B", make_frt_qvr),
    ("sn-w01-frt-hrn", 2, 2, "Class B", make_frt_hrn),
    ("sn-w01-frt-box", 2, 3, "Class A", make_frt_box),
    ("sn-w01-frt-brz", 2, 3, "Class A", make_frt_brz),
    ("sn-w01-frt-chd", 3, 2, "Class B", make_frt_chd),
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
    cols, rows = 5, 2
    cell_w, cell_h = 320, 368
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN01 Snow North Village - Batch sn01_b09 Northern Fortress, Beacons & Siege Defense (4x QA | snow-north.json)",
        fill=(232, 242, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 33, 46, 255),
            outline=(62, 80, 104, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 61, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 86, 108, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 86, 108, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 118, 144, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 44, 58, 255), outline=(98, 120, 146, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(235, 244, 254, 255))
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

    verify_against_catalog(BATCH_NAME, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
