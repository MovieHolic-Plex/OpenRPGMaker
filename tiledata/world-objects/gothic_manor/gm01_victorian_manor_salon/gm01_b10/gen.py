#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM01 batch gm01_b10.

Slug: gm01_victorian_manor_salon / Batch: gm01_b10
Title: 저택 창문·스테인드글라스·벽걸이 문장·초상화·커튼 장식 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG wall-mounted props (all 10 items hang=true, top-left light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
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
# 1. gm-w01-wll-stn (3x4 = 48x64, Class A, hang=true)
# Pointed-arch gothic stained-glass window glowing in deep crimson, cobalt blue, and amber.
# ---------------------------------------------------------------------------
def make_wll_stn() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    sn = R["stone"]
    pv = R["pavement"]
    kr = R["kuro"]
    rd = R["red"]
    mp = R["maple"]
    bl = R["blue"]
    nv = R["navy"]
    og = R["orange"]
    ch = R["cha"]
    tl = R["teal"]

    # Outer carved gothic pointed-arch stone window surround (x=5..42, y=2..57)
    def arch_half_w(y: int) -> int:
        if y >= 24:
            return 18
        # Pointed gothic ogival arch converging from y=24 (hw=18) up to apex y=2 (hw=1)
        t = (24 - y) / 22.0
        return max(1, int(round(18 * (1.0 - t ** 1.45))))

    for y in range(2, 57):
        hw = arch_half_w(y)
        lx = 23 - hw
        rx = 24 + hw
        c.hline(lx, rx, y, sn[2])
        c.px(lx, y, sn[4])
        if hw >= 3:
            c.px(lx + 1, y, sn[3])
            c.px(rx, y, pv[1])
        # Inner dark stained-glass aperture inside 3px stone molding
        if hw >= 5 and y <= 55:
            c.hline(lx + 3, rx - 3, y, nv[1])

    # Protruding 3/4 carved stone window sill & corbel apron at bottom (x=4..43, y=56..61)
    c.rect(4, 56, 43, 58, sn[4])
    c.hline(4, 43, 56, sn[5])  # visible 3/4 sill top plane
    # Subtle stained-glass colored light spill across stone sill!
    c.hline(9, 16, 56, rd[4])
    c.hline(20, 27, 56, og[4])
    c.hline(31, 38, 56, bl[4])
    c.rect(5, 59, 42, 60, pv[2])
    c.rect(8, 60, 12, 61, pv[1])
    c.rect(35, 60, 39, 61, pv[1])

    # Lower 3 pointed trefoil lancet stained-glass bays (y=30..55: left x=9..16, mid x=18..29, right x=31..38)
    bays = [(9, 16), (19, 28), (31, 38)]
    for b_idx, (bx0, bx1) in enumerate(bays):
        for y in range(30, 56):
            for x in range(bx0, bx1 + 1):
                # Diamond stained-glass quarry mosaic pattern
                d = ((x - bx0) + (y - 30)) % 6
                if b_idx == 0:
                    col = rd[3] if d < 2 else (bl[3] if d < 4 else mp[2])
                elif b_idx == 1:
                    col = bl[3] if d < 2 else (rd[3] if d < 4 else og[3])
                else:
                    col = bl[2] if d < 2 else (tl[3] if d < 4 else rd[2])
                # Lead came diagonal lattice lines every 5px
                if ((x + y) % 5 == 0) or ((x - y) % 5 == 0):
                    col = kr[1]
                c.px(x, y, col)
        # Glowing central heraldic lancet medallion in each bay (y=39..45)
        mcx = (bx0 + bx1) // 2
        c.rect(mcx - 1, 40, mcx + 1, 44, og[4] if b_idx == 1 else rd[4])
        c.frame(mcx - 2, 39, mcx + 2, 45, kr[1])

    # Stone vertical mullions & horizontal transom bar (y=29..30)
    c.rect(17, 29, 18, 55, pv[2])
    c.vline(17, 29, 55, sn[3])
    c.rect(29, 29, 30, 55, pv[2])
    c.vline(29, 29, 55, sn[3])
    c.hline(8, 39, 29, sn[3])
    c.hline(8, 39, 30, kr[1])

    # Upper Grand Gothic Rose Window (cx=23.5, cy=18.5, r=10.0)
    # Spandrel trefoils around rose
    c.px(11, 26, rd[3])
    c.px(12, 26, og[4])
    c.px(35, 26, rd[3])
    c.px(36, 26, og[4])
    c.px(23, 6, og[4])
    c.px(24, 6, rd[4])

    # Colored rose window radial petals inside stone ring
    for y in range(8, 29):
        for x in range(13, 35):
            dx = x - 23.5
            dy = y - 18.5
            dist = math.hypot(dx, dy)
            if dist <= 10.2:
                if dist >= 9.0:
                    c.px(x, y, pv[2])  # carved stone rose ring
                elif dist <= 2.4:
                    c.px(x, y, og[4])  # golden amber rose heart
                else:
                    ang = (math.degrees(math.atan2(dy, dx)) + 360) % 360
                    sec = int(ang // 30) % 4
                    if sec == 0:
                        c.px(x, y, rd[3] if dist < 6.5 else rd[2])
                    elif sec == 1:
                        c.px(x, y, bl[4] if dist < 6.5 else bl[2])
                    elif sec == 2:
                        c.px(x, y, og[4] if dist < 5.5 else rd[3])
                    else:
                        c.px(x, y, tl[4] if dist < 6.0 else nv[3])

    # Dark lead stone tracery spokes across rose window (8-spoke wheel + concentric inner ring)
    c.hline(15, 32, 18, kr[1])
    c.vline(23, 10, 27, kr[1])
    c.line(17, 12, 30, 25, kr[1])
    c.line(30, 12, 17, 25, kr[1])
    c.ellipse_ring(23.5, 18.5, 5.8, 5.8, kr[1], steps=36)

    # Wall-hung outline (NO floor shadow!)
    c.outline_silhouette(kr[0], 3, 1, 44, 62)

    # Luminous stained-glass jewel highlights touched up AFTER outlining!
    c.rect(23, 18, 24, 19, og[5])
    for gx, gy, gcol in (
        (21, 15, rd[5]), (26, 15, bl[5]), (21, 22, bl[5]), (26, 22, rd[5]),
        (19, 18, og[5]), (28, 18, og[5]), (23, 14, tl[5]), (24, 23, tl[5]),
        (12, 35, rd[4]), (23, 34, bl[5]), (34, 35, tl[5]),
        (23, 42, og[5]), (12, 42, og[4]), (34, 42, rd[4]),
    ):
        c.px(gx, gy, gcol)

    return c


# ---------------------------------------------------------------------------
# 2. gm-w01-wll-cur (3x4 = 48x64, Class A, hang=true)
# Tall dramatic draped burgundy velvet manor window curtains tied back with gold cords.
# ---------------------------------------------------------------------------
def make_wll_cur() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    og = R["orange"]
    nv = R["navy"]
    gl = R["glass"]
    kr = R["kuro"]
    dw = R["darkwood"]
    cr = R["cream"]

    # Tall dark moonlit mullioned window revealed between parted curtains (x=11..36, y=9..57)
    c.rect(11, 9, 36, 56, nv[0])
    c.rect(13, 10, 34, 55, gl[1])
    # Pale crescent moon & soft diagonal moonbeam glow in upper window pane
    c.ellipse(27.0, 17.0, 2.5, 2.5, cr[6])
    c.ellipse(28.2, 16.5, 2.0, 2.0, gl[1])
    c.line(15, 28, 24, 19, gl[3])
    c.line(16, 30, 25, 21, gl[4])
    c.line(16, 44, 29, 31, gl[2])
    # Dark ebony window mullions & lower sill
    c.vline(23, 10, 55, kr[1])
    c.vline(24, 10, 55, kr[0])
    for wy in (24, 39):
        c.hline(12, 35, wy, kr[1])
    c.rect(10, 56, 37, 57, dw[3])

    # Left & right heavy draped burgundy-crimson velvet curtain panels (y=9..60)
    # Cinched outward at tieback waist y=37 (left panel x=4..18 -> waist x=4..13 -> flare x=3..16)
    for y in range(9, 61):
        if y <= 37:
            t = (y - 9) / 28.0
            in_off = int(round(5 * (t ** 1.3)))  # sweeps gracefully open from x=19 to x=14
            lx0, lx1 = 4, 19 - in_off
            rx0, rx1 = 28 + in_off, 43
        else:
            t = (y - 37) / 23.0
            flare = int(round(3 * math.sin(t * math.pi * 0.65)))
            lx0, lx1 = 4 - (1 if y >= 48 else 0), 14 + flare
            rx0, rx1 = 33 - flare, 43 + (1 if y >= 48 else 0)

        # Left velvet panel vertical pleats
        w_l = max(1, lx1 - lx0)
        for x in range(lx0, lx1 + 1):
            rel = (x - lx0) / w_l
            fold = math.sin(rel * math.pi * 3.5)
            if fold > 0.45:
                col = rd[3] if x < 11 else rd[2]
            elif fold > -0.25:
                col = mp[2]
            else:
                col = mp[0]
            c.px(x, y, col)
        c.px(lx1, y, ch[5] if y % 2 == 0 else rd[3])  # gold-piped inner curtain trim

        # Right velvet panel vertical pleats
        w_r = max(1, rx1 - rx0)
        for x in range(rx0, rx1 + 1):
            rel = (x - rx0) / w_r
            fold = math.sin(rel * math.pi * 3.5)
            if fold > 0.45:
                col = rd[2]
            elif fold > -0.25:
                col = mp[2] if x < 39 else mp[1]
            else:
                col = mp[0]
            c.px(x, y, col)
        c.px(rx0, y, ch[5] if y % 2 == 0 else rd[2])  # gold-piped inner curtain trim

    # Gold brocade bottom curtain hems (y=59..60)
    c.hline(3, 16, 60, ch[6])
    c.hline(31, 44, 60, ch[5])

    # Braided gold-bullion tieback cords & dangling tassels cinching the curtains at y=36..45
    c.rect(4, 36, 14, 38, ch[6])
    c.hline(4, 14, 36, ch[7])
    c.vline(13, 39, 44, og[4])  # hanging left gold tassel
    c.px(13, 39, ch[7])
    c.px(14, 41, ch[5])

    c.rect(33, 36, 43, 38, ch[5])
    c.hline(33, 43, 36, ch[7])
    c.vline(34, 39, 44, og[4])  # hanging right gold tassel
    c.px(34, 39, ch[7])
    c.px(33, 41, ch[5])

    # Ornate 3/4 gilded cornice pelmet box & scalloped burgundy lambrequin valance at top (x=3..44, y=3..15)
    c.rect(3, 3, 44, 6, ch[5])
    c.hline(3, 44, 3, ch[7])   # 3/4 cornice top ledge
    c.hline(4, 43, 4, og[4])
    c.rect(2, 4, 3, 6, ch[7])  # gilded cornice end returns
    c.rect(44, 4, 45, 6, ch[5])
    # Center gilded manor crest medallion on pelmet
    c.rect(22, 2, 25, 6, og[4])
    c.hline(23, 24, 3, ch[7])

    # Triple scalloped velvet valance swags (y=7..13) trimmed with gold fringe
    for sx0, sx1 in ((4, 16), (17, 30), (31, 43)):
        smid = (sx0 + sx1) / 2.0
        shw = (sx1 - sx0) / 2.0
        for x in range(sx0, sx1 + 1):
            drop = int(round(11 + 2.5 * math.cos(((x - smid) / max(1.0, shw)) * (math.pi / 2))))
            c.vline(x, 7, drop, mp[2] if x > smid else rd[2])
            c.px(x, 8, rd[3])
            c.px(x, drop + 1, ch[6] if x % 2 == 0 else og[4])  # gold bullion fringe!

    c.outline_silhouette(kr[0], 1, 1, 46, 62)
    return c


# ---------------------------------------------------------------------------
# 3. gm-w01-wll-crs (3x3 = 48x48, Class A, hang=true)
# Carved wooden heraldic crest shield backed by crossed silver gothic longswords.
# ---------------------------------------------------------------------------
def make_wll_crs() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["steel"]
    wh = R["white"]
    kr = R["kuro"]
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    nv = R["navy"]

    # Two diagonally crossed silver gothic longswords behind the shield!
    # Sword 1: hilt top-left (6,6) -> blade tip bottom-right (41,41)
    for i in range(11, 41):
        c.px(i, i, st[6])
        c.px(i + 1, i, st[4])
        c.px(i, i + 1, st[3])
    c.px(41, 41, wh[6])
    # Sword 1 crimson grip, gilded wheel pommel & swept gothic crossguard (top-left)
    c.line(6, 6, 11, 11, rd[2])
    c.line(7, 6, 11, 10, mp[3])
    c.rect(5, 5, 7, 7, ch[6])      # gilded pommel
    c.px(5, 5, ch[7])
    c.line(8, 14, 14, 8, ch[6])    # crossguard
    c.line(9, 14, 14, 9, og[4])

    # Sword 2: hilt top-right (41,6) -> blade tip bottom-left (6,41)
    for i in range(11, 41):
        x = 47 - i
        y = i
        c.px(x, y, st[5])
        c.px(x - 1, y, wh[6])
        c.px(x, y + 1, st[3])
    c.px(6, 41, wh[6])
    # Sword 2 crimson grip, gilded wheel pommel & swept gothic crossguard (top-right)
    c.line(41, 6, 36, 11, rd[2])
    c.line(40, 6, 36, 10, mp[2])
    c.rect(40, 5, 42, 7, ch[6])
    c.px(41, 5, ch[7])
    c.line(33, 8, 39, 14, ch[6])
    c.line(33, 9, 38, 14, og[4])

    # Carved dark-oak & gilded heater heraldic shield centered over crossed blades (x=13..34, y=9..39)
    def shield_hw(y: int) -> int:
        if y <= 23:
            return 10
        t = (y - 23) / 16.0
        return max(0, int(round(10 * (1.0 - t ** 1.4))))

    # Carved dark-oak outer backing plaque (2px wider than gilded shield rim)
    for y in range(8, 41):
        hw = shield_hw(min(39, max(9, y))) + (1 if y <= 38 else 0)
        c.hline(23 - hw, 24 + hw, y, dw[2])
        c.px(23 - hw, y, wd[4])

    # Gilded shield rim & quartered crimson / midnight-navy heraldic field (y=10..38)
    for y in range(10, 39):
        hw = shield_hw(y)
        lx, rx = 23 - hw, 24 + hw
        c.hline(lx, rx, y, ch[5])
        c.px(lx, y, ch[7])
        if hw >= 2 and 11 <= y <= 36:
            for x in range(lx + 2, rx - 1):
                # Quartered heraldry: top-left & bottom-right blood crimson; top-right & bottom-left Prussian navy
                is_left = x <= 23
                is_top = y <= 23
                if (is_left and is_top) or ((not is_left) and (not is_top)):
                    col = rd[2] if (x + y) % 3 != 0 else mp[2]
                else:
                    col = nv[2] if (x + y) % 3 != 0 else nv[1]
                c.px(x, y, col)
    c.hline(14, 33, 10, ch[7])

    # Gilded dividing cross & central silver-and-gold manor crest charges inside shield!
    c.vline(23, 11, 36, ch[6])
    c.vline(24, 11, 36, og[4])
    c.hline(15, 32, 23, ch[6])
    # Top-left & bottom-right golden fleur/crown charges; top-right & bottom-left silver crescent/bat-wing charges
    c.rect(18, 15, 20, 18, ch[7])
    c.px(19, 14, og[5])
    c.rect(27, 15, 29, 17, st[6])
    c.px(28, 18, wh[6])
    c.rect(18, 27, 20, 29, st[5])
    c.rect(27, 27, 28, 29, ch[7])
    # Central ruby boss gem at intersection of cross
    c.rect(23, 22, 24, 24, rd[4])
    c.px(23, 22, rd[5])

    # Steel rivets around shield perimeter
    for rx, ry in ((14, 12), (33, 12), (14, 22), (33, 22), (17, 32), (30, 32), (23, 37)):
        c.px(rx, ry, st[6])

    c.outline_silhouette(kr[0], 3, 3, 44, 44)
    return c


# ---------------------------------------------------------------------------
# 4. gm-w01-wll-stg (3x2 = 48x32, Class B, hang=true)
# Dark-oak hunting trophy mount displaying sweeping antlers in gothic hall.
# ---------------------------------------------------------------------------
def make_wll_stg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    cr = R["cream"]
    ch = R["cha"]
    kr = R["kuro"]

    # Carved dark-oak heraldic trophy plaque mounted on wall (x=16..31, y=10..28)
    for y in range(10, 29):
        if y <= 19:
            hw = 7
        else:
            hw = max(1, int(round(7 * (1.0 - ((y - 19) / 10.0) ** 1.3))))
        c.hline(23 - hw, 24 + hw, y, dw[2])
        c.px(23 - hw, y, fw[3])
        if hw >= 3 and 11 <= y <= 26:
            c.hline(23 - hw + 2, 24 + hw - 2, y, wd[2])
    c.hline(17, 30, 10, fw[4])
    # Brass hunting date plaque at bottom of shield
    c.hline(22, 25, 25, ch[6])

    # Sculpted dark-stag head (or bleached bone-and-fur stag mount) projecting in 3/4 relief (x=19..28, y=12..24)
    # Ears sticking out left & right at y=13..15
    c.line(20, 15, 16, 13, wd[3])
    c.px(16, 14, cd[4])
    c.line(27, 15, 31, 13, wd[2])
    c.px(31, 14, cd[3])
    # Stag skull/head brow & tapering muzzle pointing forward-down (y=13..24)
    c.poly([(20, 13), (27, 13), (26, 20), (21, 20)], wd[3])
    c.poly([(21, 19), (26, 19), (25, 24), (22, 24)], wd[4])
    c.vline(23, 14, 22, cd[4])  # lit nasal bridge ridge
    # Dark glossy eyes & black velvet nose tip
    c.px(20, 16, kr[0])
    c.px(27, 16, kr[0])
    c.rect(23, 23, 24, 24, kr[1])

    # Magnificent sweeping 10-point royal stag antlers arching wide across wall (x=3..44, y=2..16)
    # Left sweeping main beam: brow (21,13) -> (12,13) -> (5,8) -> (4,3)
    left_beam = [(21, 13), (15, 13), (9, 10), (5, 6), (4, 3)]
    for i in range(len(left_beam) - 1):
        x0, y0 = left_beam[i]
        x1, y1 = left_beam[i + 1]
        c.line(x0, y0, x1, y1, cd[5])
        c.line(x0, y0 + 1, x1, y1 + 1, cd[3])
    # Left upward ivory tines (brow tine, bez tine, trez tine, royal crown fork)
    for tx0, ty0, tx1, ty1 in ((17, 13, 15, 8), (13, 12, 11, 5), (9, 10, 8, 3), (6, 7, 3, 5)):
        c.line(tx0, ty0, tx1, ty1, cd[5])
        c.px(tx1, ty1, cr[6])  # sharp ivory tine tip!
    c.px(4, 3, cr[6])

    # Right sweeping main beam: brow (26,13) -> (35,13) -> (42,8) -> (43,3)
    right_beam = [(26, 13), (32, 13), (38, 10), (42, 6), (43, 3)]
    for i in range(len(right_beam) - 1):
        x0, y0 = right_beam[i]
        x1, y1 = right_beam[i + 1]
        c.line(x0, y0, x1, y1, cd[4])
        c.line(x0, y0 + 1, x1, y1 + 1, cd[2])
    for tx0, ty0, tx1, ty1 in ((30, 13, 32, 8), (34, 12, 36, 5), (38, 10, 39, 3), (41, 7, 44, 5)):
        c.line(tx0, ty0, tx1, ty1, cd[5])
        c.px(tx1, ty1, cr[6])
    c.px(43, 3, cr[6])

    c.outline_silhouette(dw[0], 2, 1, 45, 30)
    return c


# ---------------------------------------------------------------------------
# 5. gm-w01-wll-tap (4x3 = 64x48, Class A, hang=true)
# Antique woven gothic wall tapestry portraying a silver knight beneath a blood moon.
# ---------------------------------------------------------------------------
def make_wll_tap() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kr = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    ch = R["cha"]
    og = R["orange"]
    mp = R["maple"]
    rd = R["red"]
    nv = R["navy"]
    tl = R["tile"]
    fl = R["foliage"]

    # Heavy wrought-iron & gilded spear-rod across top (x=2..61, y=4..5)
    c.rect(5, 4, 58, 5, kr[3])
    c.hline(5, 58, 4, st[4])
    # Brass fleur-de-lis finials at rod ends & wall brackets
    c.rect(2, 4, 4, 5, ch[6])
    c.px(3, 3, ch[7])
    c.px(3, 6, ch[5])
    c.rect(59, 4, 61, 5, ch[6])
    c.px(60, 3, ch[7])
    c.px(60, 6, ch[5])
    c.rect(14, 2, 15, 4, ch[5])
    c.rect(48, 2, 49, 4, ch[5])

    # Woven fabric hanging loops along rod (y=4..7)
    for lx in range(8, 57, 6):
        c.rect(lx, 4, lx + 1, 7, mp[2])

    # Tapestry outer woven crimson-and-gold gothic border (x=6..57, y=7..42)
    c.rect(6, 7, 57, 42, mp[1])
    c.frame(7, 8, 56, 41, ch[5])
    c.frame(9, 10, 54, 39, ch[4])
    # Woven mille-fleurs gold & crimson border stitches
    for bx in range(9, 55, 3):
        c.px(bx, 9, ch[7] if bx % 2 == 0 else rd[3])
        c.px(bx, 40, ch[6] if bx % 2 == 0 else rd[3])
    for by in range(10, 40, 3):
        c.px(8, by, ch[7] if by % 2 == 0 else rd[3])
        c.px(55, by, ch[6] if by % 2 == 0 else rd[2])

    # Antique gold fringe tassels along bottom hem (x=6..57, y=43..44)
    for fx in range(6, 58):
        c.vline(fx, 43, 44, ch[6] if fx % 2 == 0 else og[3])

    # --- Narrative Woven Gothic Scene (x=10..53, y=11..38) ---
    # Deep Prussian-indigo night sky with subtle woven horizontal warp-weft texture
    for y in range(11, 39):
        for x in range(10, 54):
            sky = nv[1] if (x + y) % 2 == 0 else nv[0]
            if y >= 25:
                sky = tl[1] if (x + y) % 2 == 0 else nv[1]
            c.px(x, y, sky)

    # Glowing Blood-Crimson Full Moon in upper-right sky (cx=44.0, cy=16.5, r=4.4)
    c.ellipse(44.0, 16.5, 5.4, 5.2, mp[1])  # outer crimson aura woven into sky
    c.ellipse(44.0, 16.5, 4.2, 4.0, rd[3])
    c.ellipse(43.5, 16.0, 2.8, 2.6, rd[4])
    c.px(43, 15, rd[5])
    c.px(45, 17, og[4])

    # Distant jagged mountain crags & moonlit Gothic Castle spires on left (x=10..27, y=14..34)
    c.poly([(10, 34), (16, 22), (25, 34)], kr[1])
    c.poly([(38, 35), (47, 26), (53, 35)], kr[1])
    # Gothic mountain castle silhouette (x=13..22, y=13..26)
    c.rect(14, 18, 21, 26, kr[2])
    c.vline(15, 14, 18, kr[2])   # left spire
    c.px(15, 13, st[4])
    c.rect(18, 15, 20, 18, kr[2])  # main keep tower
    c.px(19, 13, kr[3])
    c.px(19, 14, kr[2])
    c.px(19, 19, og[4])  # tiny glowing amber castle window!
    c.px(16, 21, og[4])

    # Dark evergreen forest ridge & misty foreground moor (y=32..38)
    for tx in (11, 14, 24, 41, 45, 50):
        c.poly([(tx, 29), (tx + 2, 35), (tx - 2, 35)], fl[0])
        c.px(tx, 30, fl[2])
    c.rect(10, 35, 53, 38, fl[0])
    c.hline(12, 51, 35, tl[2])  # moonlit mist ribbon across moor

    # Heroic Silver-Armored Gothic Knight standing in center-right foreground facing the blood moon (x=27..38, y=18..38)
    # Flowing blood-crimson knight's cloak billowing left (x=24..31, y=22..36)
    c.poly([(30, 22), (32, 24), (28, 36), (24, 34)], rd[2])
    c.line(30, 22, 25, 33, rd[4])
    # Armored legs & torso
    c.vline(30, 31, 37, st[4])
    c.vline(33, 31, 37, st[3])
    c.rect(30, 22, 34, 30, st[4])
    c.vline(31, 22, 30, st[6])  # moonlit silver breastplate gleam
    c.rect(31, 18, 33, 21, st[5])  # knight's great-helm
    c.px(33, 19, kr[0])            # helm visor facing right toward blood moon
    c.px(30, 18, rd[4])            # crimson helm plume
    # Raised silver broadsword held upright before knight (x=36..38, y=15..29)
    c.vline(37, 15, 27, wh[6])
    c.hline(35, 39, 25, ch[6])     # golden crossguard
    c.hline(34, 36, 26, st[5])     # gauntleted arm holding hilt

    c.outline_silhouette(kr[0], 1, 1, 62, 46)
    return c


# ---------------------------------------------------------------------------
# 6. gm-w01-wll-win (2x3 = 32x48, Class A, hang=true)
# Tall diamond-leaded lancet gothic window softly illuminated by pale blue moonlight.
# ---------------------------------------------------------------------------
def make_wll_win() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    sn = R["stone"]
    pv = R["pavement"]
    gl = R["glass"]
    tl = R["tile"]
    wh = R["white"]
    kr = R["kuro"]
    ik = R["ink"]

    # Pointed-arch carved gothic stone lancet frame (x=5..26, y=3..41)
    def lancet_hw(y: int) -> int:
        if y >= 18:
            return 10
        t = (18 - y) / 15.0
        return max(1, int(round(10 * (1.0 - t ** 1.4))))

    for y in range(3, 41):
        hw = lancet_hw(y)
        lx, rx = 15 - hw, 16 + hw
        c.hline(lx, rx, y, sn[2])
        c.px(lx, y, sn[4])
        if hw >= 2:
            c.px(lx + 1, y, sn[3])
            c.px(rx, y, pv[1])
        # Recessed moonlit night glass inside 3px stone jambs
        if hw >= 4 and y <= 39:
            for x in range(lx + 3, rx - 2):
                # Diagonal cool-blue moonbeam gradient from upper-left to lower-right
                beam = (x - 10) - (y - 12) * 0.45
                if -3.5 <= beam <= 2.5:
                    gcol = gl[4] if -1.5 <= beam <= 0.8 else gl[3]
                else:
                    gcol = gl[1] if y < 26 else gl[0]
                # Diamond lead cames every 4px
                if ((x + y) % 4 == 0) or ((x - y) % 4 == 0):
                    gcol = ik[1]
                c.px(x, y, gcol)

    # Iron horizontal saddle bars across leaded glass
    for sy in (18, 28):
        c.hline(8, 23, sy, kr[1])

    # Protruding 3/4 carved stone window sill at bottom bathed in pale-blue moonlight (x=4..27, y=40..44)
    c.rect(4, 40, 27, 42, sn[4])
    c.hline(4, 27, 40, sn[6])
    c.hline(9, 22, 40, gl[6])  # cool pale-blue moonlight pool on top of sill!
    c.rect(6, 43, 25, 44, pv[2])

    c.outline_silhouette(kr[0], 3, 2, 28, 46)

    # Luminous pale moon & moonlit diamond pane glints drawn AFTER outlining!
    c.rect(13, 11, 15, 13, gl[6])
    c.px(14, 12, wh[6])
    for gx, gy in ((15, 16), (17, 21), (18, 25), (19, 31)):
        c.px(gx, gy, gl[5])
        c.px(gx + 1, gy, tl[5])

    return c


# ---------------------------------------------------------------------------
# 7. gm-w01-wll-clk (2x3 = 32x48, Class A, hang=true)
# Carved dark-oak ornate wall regulator clock with hanging brass weights.
# ---------------------------------------------------------------------------
def make_wll_clk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    cr = R["cream"]
    gl = R["glass"]
    kr = R["kuro"]

    # Carved gothic gabled dark-oak roof crown & spire finial (x=5..26, y=2..11)
    c.poly([(15, 4), (16, 4), (26, 10), (5, 10)], fw[2])
    c.line(15, 4, 5, 10, fw[4])
    c.line(16, 4, 26, 10, wd[3])
    # Top spire & corner turned oak finials
    c.vline(15, 2, 4, ch[7])
    c.px(6, 8, fw[4])
    c.px(25, 8, wd[3])
    # Tiny gothic cuckoo bird door under gable peak (y=7..9)
    c.rect(14, 7, 17, 9, dw[1])
    c.px(15, 8, ch[6])

    # Main carved dark-oak regulator wall case (x=7..24, y=10..32)
    c.rect(7, 10, 24, 32, wd[2])
    c.vline(7, 10, 32, fw[3])
    c.vline(8, 11, 31, ch[5])   # brass-inlaid turned pilaster left
    c.vline(23, 11, 31, ch[4])  # brass-inlaid turned pilaster right
    c.vline(24, 10, 32, dw[1])

    # Brass bezel & cream Roman clock dial (cx=15.5, cy=16.5)
    c.ellipse(15.5, 16.5, 5.2, 5.0, ch[6])
    c.ellipse(15.5, 16.5, 4.0, 3.8, cr[5])
    c.px(15, 13, kr[1])
    c.px(15, 19, kr[1])
    c.px(12, 16, kr[1])
    c.px(19, 16, kr[1])
    c.line(15, 16, 14, 14, kr[0])
    c.line(15, 16, 18, 16, kr[0])

    # Lower glazed glass pendulum window inside case (x=11..20, y=23..30)
    c.frame(10, 22, 21, 30, dw[1])
    c.rect(11, 23, 20, 29, gl[1])
    c.vline(15, 23, 27, ch[6])
    c.ellipse(15.5, 27.5, 1.8, 1.8, og[4])
    c.px(15, 27, ch[7])
    c.line(11, 26, 13, 24, gl[5])

    # Carved gothic bottom bracket apron of clock case (y=32..35)
    c.poly([(8, 32), (23, 32), (17, 35), (14, 35)], dw[2])
    c.hline(7, 24, 32, fw[3])

    # Twin brass chains & gleaming pinecone brass weights hanging openly below case (y=34..44)
    for wx, wtop in ((12, 38), (19, 36)):
        c.vline(wx, 34, wtop, ch[4])         # brass chain
        c.rect(wx - 1, wtop, wx + 1, wtop + 5, ch[5])
        c.vline(wx - 1, wtop, wtop + 4, ch[7])
        c.vline(wx, wtop, wtop + 5, og[4])
        c.px(wx, wtop + 6, ch[6])            # pointed pinecone weight tip

    c.outline_silhouette(dw[0], 4, 1, 27, 46)
    return c


# ---------------------------------------------------------------------------
# 8. gm-w01-wll-shf (3x2 = 48x32, Class B, hang=true)
# Narrow carved dark-wood wall shelf holding dripping candles, small skull, and leather books.
# ---------------------------------------------------------------------------
def make_wll_shf() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cr = R["cream"]
    wh = R["white"]
    rd = R["red"]
    mp = R["maple"]
    nv = R["navy"]
    tl = R["teal"]
    ch = R["cha"]
    og = R["orange"]

    # Carved gothic trefoil corbel brackets beneath shelf (left x=7..12, right x=35..40, y=20..28)
    for bx in (7, 35):
        c.poly([(bx, 20), (bx + 5, 20), (bx + 3, 28), (bx + 1, 28)], dw[2])
        c.vline(bx, 20, 27, wd[4])
        c.px(bx + 2, 23, ch[5])  # brass trefoil stud
    # Connecting gothic carved frieze apron between brackets (x=12..35, y=20..22)
    c.rect(12, 20, 35, 22, dw[1])
    c.hline(13, 34, 21, wd[3])

    # Low carved back rail along wall (x=4..43, y=13..15)
    c.rect(4, 13, 43, 15, dw[2])
    c.hline(4, 43, 13, wd[3])

    # 5px deep 3/4 dark-mahogany wall shelf plank (x=3..44, y=15..19)
    c.rect(3, 15, 44, 19, fw[2])
    c.hline(3, 44, 15, fw[4])
    c.hline(3, 44, 19, fw[3])  # crisp front shelf edge

    # --- Gothic Curiosities on Shelf ---
    # 1) Upright leather-bound occult grimoires on left (x=6..14, y=7..17)
    books = [
        (6, 8, 8, mp[2], rd[3]),
        (9, 7, 11, nv[2], ch[6]),
        (12, 9, 14, wd[3], ch[5]),
    ]
    for bx0, by0, bx1, bcol, trim in books:
        c.rect(bx0, by0, bx1, 17, bcol)
        c.hline(bx0, bx1, by0, cr[4])     # parchment page top edges (3/4!)
        c.hline(bx0, bx1, by0 + 2, trim)  # gold/crimson spine rib
        c.hline(bx0, bx1, 15, trim)

    # 2) Pale weathered bone memento-mori skull in left-center (x=17..23, y=10..17)
    c.ellipse(20.0, 13.0, 3.2, 2.8, cr[5])
    c.ellipse(19.5, 12.2, 2.0, 1.6, wh[6])  # lit cranium dome
    c.rect(18, 15, 21, 17, cr[4])           # maxilla & teeth
    c.px(18, 14, dw[0])                     # left eye socket
    c.px(21, 14, dw[0])                     # right eye socket
    c.px(20, 15, dw[1])                     # nasal cavity

    # 3) Glass apothecary potion bottles in right-center (emerald poison & ruby elixir, x=25..32, y=9..17)
    # Emerald bottle
    c.rect(25, 12, 28, 17, tl[3])
    c.vline(25, 12, 17, tl[5])
    c.rect(26, 10, 27, 11, tl[4])
    c.hline(26, 27, 9, ch[5])  # cork
    # Round ruby flask
    c.ellipse(31.0, 15.0, 2.2, 2.2, rd[3])
    c.px(30, 14, rd[5])
    c.vline(31, 11, 13, wh[5])
    c.px(31, 10, ch[6])

    # 4) Cluster of melting wax candles on right with long wax drips cascading over shelf edge! (x=35..41)
    c.rect(35, 10, 37, 17, cr[5])
    c.vline(35, 10, 17, wh[6])
    c.rect(38, 12, 40, 17, cr[4])
    c.vline(38, 12, 17, cr[6])
    # Solidified pale wax drips hanging over front mahogany lip (y=18..24)
    c.vline(36, 18, 24, cr[5])
    c.px(36, 19, wh[6])
    c.vline(38, 18, 22, cr[4])
    c.vline(40, 18, 20, cr[5])

    c.outline_silhouette(dw[0], 2, 4, 45, 29)

    # Warm flickering candle flames added AFTER outlining!
    for fx, fy in ((36, 7), (39, 9)):
        c.px(fx, fy, og[3])
        c.px(fx, fy + 1, og[5])
        c.px(fx, fy + 2, wh[6])

    return c


# ---------------------------------------------------------------------------
# 9. gm-w01-wll-key (2x2 = 32x32, Class B, hang=true)
# Velvet-backed mahogany wall cabinet displaying rows of ornate antique iron manor keys.
# ---------------------------------------------------------------------------
def make_wll_key() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    mp = R["maple"]
    rd = R["red"]
    st = R["steel"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]

    # 4px deep 3/4 mahogany top cornice ledge (x=3..28, y=3..6)
    c.rect(3, 3, 28, 6, fw[2])
    c.hline(3, 28, 3, fw[4])
    c.hline(3, 28, 6, fw[3])

    # Molded mahogany wall cabinet frame (x=4..27, y=7..28)
    c.rect(4, 7, 27, 28, wd[2])
    c.hline(4, 27, 7, dw[0])  # cornice eave shadow
    c.vline(4, 7, 28, fw[3])
    c.vline(27, 7, 28, dw[1])
    # Brass hinges on left & brass keyhole escutcheon on right door stile
    c.px(5, 11, ch[6])
    c.px(5, 23, ch[6])
    c.rect(25, 16, 26, 18, ch[7])

    # Recessed crimson-velvet shadowbox interior (x=7..24, y=9..25)
    c.frame(6, 8, 25, 26, dw[1])
    c.rect(7, 9, 24, 25, mp[1])
    c.hline(7, 24, 9, mp[0])

    # Two neat rows of ornate antique iron & gilded skeleton master keys!
    # Row 1 (y=10..16): 4 varied manor keys
    row1_keys = [
        (9, st[5], st[6]),
        (13, ch[6], ch[7]),   # golden master key!
        (17, st[4], st[6]),
        (21, st[5], st[6]),
    ]
    for kx, kcol, khi in row1_keys:
        c.px(kx, 10, ch[5])          # brass hook
        c.rect(kx - 1, 11, kx + 1, 12, kcol)  # ornate trefoil key bow
        c.px(kx, 11, mp[1])          # key bow hole
        c.px(kx - 1, 11, khi)
        c.vline(kx, 13, 16, kcol)    # key shank
        c.px(kx + 1, 15, khi)        # warded key bit
        c.px(kx + 1, 16, kcol)

    # Row 2 (y=18..24): 4 varied cellar/crypt keys
    row2_keys = [
        (9, st[4], st[6]),
        (13, st[5], st[6]),
        (17, og[4], ch[7]),          # bronze conservatory key
        (21, st[4], st[5]),
    ]
    for kx, kcol, khi in row2_keys:
        c.px(kx, 18, ch[5])
        c.rect(kx - 1, 19, kx + 1, 20, kcol)
        c.px(kx, 19, mp[1])
        c.px(kx - 1, 19, khi)
        c.vline(kx, 21, 24, kcol)
        c.px(kx - 1, 24, khi)

    # Subtle diagonal crystal glass door sheen across velvet & keys
    c.line(8, 15, 14, 9, gl[5])
    c.line(17, 25, 23, 19, gl[4])

    c.outline_silhouette(dw[0], 2, 2, 29, 29)
    return c


# ---------------------------------------------------------------------------
# 10. gm-w01-wll-drp (3x2 = 48x32, Class B, hang=true)
# Swagged crimson velvet door valance trimmed with gold fringe for gothic archways.
# ---------------------------------------------------------------------------
def make_wll_drp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    og = R["orange"]
    kr = R["kuro"]

    # Carved mahogany & gilded archway pelmet rod across top (x=2..45, y=4..6)
    c.rect(3, 4, 44, 6, dw[2])
    c.hline(3, 44, 4, ch[6])  # 3/4 gilded cornice top edge
    c.hline(3, 44, 5, og[4])

    # Left & right cascading pleated jabot side-tails framing gothic doorway (x=3..10 and x=37..44, y=7..28)
    for y in range(7, 29):
        # Taper outward toward outer wall edges so inner archway stays open!
        lw = max(2, 8 - max(0, (y - 16) // 2))
        for dx in range(lw):
            x = 3 + dx
            col = rd[3] if dx in (1, 4) else (mp[2] if dx % 2 == 0 else mp[0])
            c.px(x, y, col)
        c.px(3 + lw, y, ch[6] if y % 2 == 0 else og[4])  # diagonal gold trim along inner cascade

        for dx in range(lw):
            x = 44 - dx
            col = rd[2] if dx in (1, 4) else (mp[2] if dx % 2 == 0 else mp[0])
            c.px(x, y, col)
        c.px(44 - lw, y, ch[5] if y % 2 == 0 else og[4])

    # Gold bullion tassels hanging from bottom tips of side cascades (y=28..29)
    c.rect(4, 28, 5, 29, ch[7])
    c.rect(42, 28, 43, 29, ch[6])

    # Twin lush swagged blood-crimson velvet festoons across top of archway (left x=8..23, right x=24..39, y=7..19)
    for sx0, sx1 in ((8, 23), (24, 39)):
        smid = (sx0 + sx1) / 2.0
        shw = (sx1 - sx0) / 2.0
        for x in range(sx0, sx1 + 1):
            u = (x - smid) / max(1.0, shw)  # -1..1
            bot_y = int(round(11 + 6.5 * math.cos(u * math.pi * 0.5)))
            for y in range(7, bot_y + 1):
                # Curved concentric festoon fold shading!
                curve_d = (bot_y - y)
                if curve_d % 3 == 0:
                    col = mp[0]
                elif curve_d % 3 == 1:
                    col = rd[3] if x < smid + 2 else rd[2]
                else:
                    col = mp[2]
                c.px(x, y, col)
            # Dangling antique-gold bullion fringe along bottom of swag!
            c.vline(x, bot_y + 1, bot_y + 2, ch[7] if x % 2 == 0 else og[4])

    # Three ornate gilded rosette bosses pinning the velvet swags (left x=5..7, center x=22..25, right x=40..42)
    for rx0, rx1 in ((4, 7), (22, 25), (40, 43)):
        c.rect(rx0, 4, rx1, 8, og[4])
        c.rect(rx0 + 1, 5, rx1 - 1, 7, ch[7])
    # Central hanging gold teardrop tassel between twin swags (x=23..24, y=9..17)
    c.vline(23, 9, 16, ch[7])
    c.vline(24, 9, 16, og[4])
    c.hline(23, 24, 17, ch[6])

    c.outline_silhouette(kr[0], 1, 2, 46, 30)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w01-wll-stn", 3, 4, "Class A (hang)", make_wll_stn),
    ("gm-w01-wll-cur", 3, 4, "Class A (hang)", make_wll_cur),
    ("gm-w01-wll-crs", 3, 3, "Class A (hang)", make_wll_crs),
    ("gm-w01-wll-stg", 3, 2, "Class B (hang)", make_wll_stg),
    ("gm-w01-wll-tap", 4, 3, "Class A (hang)", make_wll_tap),
    ("gm-w01-wll-win", 2, 3, "Class A (hang)", make_wll_win),
    ("gm-w01-wll-clk", 2, 3, "Class A (hang)", make_wll_clk),
    ("gm-w01-wll-shf", 3, 2, "Class B (hang)", make_wll_shf),
    ("gm-w01-wll-key", 2, 2, "Class B (hang)", make_wll_key),
    ("gm-w01-wll-drp", 3, 2, "Class B (hang)", make_wll_drp),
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
    cell_w, cell_h = 328, 376
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 16, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM01 Gothic Manor Salon - Batch gm01_b10 Stained Glass, Crest & Velvet Drapes (4x QA | gothic-manor.json)",
        fill=(232, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 25, 38, 255),
            outline=(70, 66, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 40, 56, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 50, 68, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 70, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 70, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(108, 102, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(40, 36, 52, 255), outline=(114, 108, 136, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 240, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 168, 192, 255))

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

    verify_against_catalog("gm01_b10", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
