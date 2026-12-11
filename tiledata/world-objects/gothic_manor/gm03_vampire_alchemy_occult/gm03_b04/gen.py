#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM03 batch gm03_b04.

Slug: gm03_vampire_alchemy_occult / Batch: gm03_b04
Title: 고딕 시계탑 거대 황동 톱니바퀴·진자·천문 시계·기어 장치 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (respects hang=true on clk-fac)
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

    def cylinder(
        self,
        cx: float,
        y_top: int,
        y_bot: int,
        rx: float,
        ry: float,
        cols_body: list[RGBA],
        col_top: RGBA,
        col_rim: RGBA | None = None,
    ) -> None:
        x0 = int(round(cx - rx))
        x1 = int(round(cx + rx))
        width = max(1, x1 - x0)
        n = len(cols_body)
        for x in range(x0, x1 + 1):
            t = (x - x0) / width
            idx = n - 1 if 0.15 <= t < 0.45 else (max(0, n - 2) if t < 0.72 else 0)
            self.vline(x, y_top, y_bot, cols_body[idx])
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        for y in range(y_bot, int(y_bot + ry + 2)):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - y_bot) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    t = (x - x0) / width
                    idx = max(0, n - 2) if 0.15 <= t < 0.55 else (max(0, n - 3) if t < 0.78 else 0)
                    self.px(x, y, cols_body[idx])
        if col_rim is not None:
            self.ellipse(cx, y_top, rx, ry, col_rim)
            self.ellipse(cx, y_top, max(1.0, rx - 1.0), max(0.8, ry - 0.8), col_top)
        else:
            self.ellipse(cx, y_top, rx, ry, col_top)

    def draw_gear(
        self,
        cx: float,
        cy: float,
        r_outer: float,
        r_rim: float,
        r_inner: float,
        r_hub: float,
        n_teeth: int,
        n_spokes: int,
        col_dark: RGBA,
        col_mid: RGBA,
        col_hi: RGBA,
        col_spec: RGBA,
    ) -> None:
        """Draw a spoked clockwork gear with radial teeth and directional top-left lighting."""
        # Teeth
        for i in range(n_teeth):
            ang = 2.0 * math.pi * i / n_teeth
            tx = cx + (r_rim + (r_outer - r_rim) * 0.55) * math.cos(ang)
            ty = cy + (r_rim + (r_outer - r_rim) * 0.55) * math.sin(ang)
            tcol = col_spec if (math.cos(ang) + math.sin(ang) < -0.3) else (col_hi if math.sin(ang) < 0.3 else col_dark)
            self.ellipse(tx, ty, max(1.1, (r_outer - r_rim) * 0.65), max(1.1, (r_outer - r_rim) * 0.65), tcol)
        # Outer rim annulus
        x_min = max(0, int(cx - r_rim - 1))
        x_max = min(self.w - 1, int(cx + r_rim + 1))
        y_min = max(0, int(cy - r_rim - 1))
        y_max = min(self.h - 1, int(cy + r_rim + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dist = math.hypot(x - cx, y - cy)
                if r_inner <= dist <= r_rim:
                    lit = (x - cx) + (y - cy)
                    if lit < -r_rim * 0.45:
                        self.px(x, y, col_spec)
                    elif lit < r_rim * 0.25:
                        self.px(x, y, col_hi)
                    elif lit < r_rim * 0.75:
                        self.px(x, y, col_mid)
                    else:
                        self.px(x, y, col_dark)
        # Spokes
        for i in range(n_spokes):
            ang = 2.0 * math.pi * i / n_spokes + math.pi / (2 * max(1, n_spokes))
            sx = int(round(cx + r_inner * math.cos(ang)))
            sy = int(round(cy + r_inner * math.sin(ang)))
            self.thick_line(int(round(cx)), int(round(cy)), sx, sy, 1.3 if r_rim >= 14 else 0.9, col_mid)
            self.line(int(round(cx)), int(round(cy)), sx, sy, col_hi)
        # Hub
        self.ellipse(cx, cy, r_hub, r_hub, col_dark)
        self.ellipse(cx - 0.3, cy - 0.3, max(1.0, r_hub - 0.9), max(1.0, r_hub - 0.9), col_hi)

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
        self,
        col: RGBA,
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
# 1. gm-w03-clk-ger (4x4 = 64x64, Class A)
# Monumental spoked antique brass clockwork gear leaning against riveted iron axle frame.
# ---------------------------------------------------------------------------
def make_clk_ger() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]

    # Heavy 3/4 riveted cast-iron machine bedplate (x=5..58, y=47..59 -> 6px 3/4 top y=47..52)
    c.rect(5, 47, 58, 52, kr[3])
    c.hline(5, 58, 47, kr[4])
    c.hline(5, 58, 52, st[4])
    c.rect(5, 53, 58, 59, kr[2])
    c.hline(5, 58, 53, kr[1])
    for rx in range(9, 56, 7):
        c.px(rx, 56, st[5])

    # Rear A-frame iron pillow-block axle stanchions (left & right, x=6..12, x=51..57, y=26..51)
    for ax0, ax1, hi in ((6, 12, kr[4]), (51, 57, kr[3])):
        c.rect(ax0, 26, ax1, 50, kr[2])
        c.hline(ax0, ax1, 26, hi)
        c.vline(ax0, 26, 50, hi)
        c.rect(ax0 - 1, 48, ax1 + 1, 51, kr[3])

    # Horizontal steel axle shaft behind & through the giant gear (x=4..59, y=27..32)
    c.rect(4, 27, 59, 32, st[2])
    c.hline(4, 59, 28, st[5])
    c.hline(4, 59, 29, ib[7])

    # --- Monumental Spoked Antique-Brass Clockwork Gear (cx=31.5, cy=29.5) ---
    # 3px 3/4 back-plane thickness offset at cy=26.5 so the giant gear has unmistakable 3D depth!
    c.draw_gear(31.5, 26.8, 23.5, 20.0, 15.2, 6.2, 16, 6, ch[2], ch[3], ch[5], ch[6])
    # Foreground machined brass gear face at cy=29.5
    c.draw_gear(31.5, 29.5, 23.5, 20.0, 15.2, 6.5, 16, 6, ch[3], ch[5], ch[6], og[5])

    # Secondary smaller steel-and-brass pinion meshing at bottom-right (cx=48, cy=43)
    c.draw_gear(48.0, 41.5, 8.2, 6.4, 3.8, 2.2, 10, 4, kr[2], st[3], st[5], ib[7])

    # Central heavy octagonal steel axle journal cap & brass bolts on front of main gear
    c.ellipse(31.5, 29.5, 4.2, 4.2, st[3])
    c.ellipse(31.2, 29.2, 2.6, 2.6, ib[6])
    for i in range(6):
        ang = 2.0 * math.pi * i / 6
        bx = int(round(31.5 + 17.5 * math.cos(ang)))
        by = int(round(29.5 + 17.5 * math.sin(ang)))
        c.px(bx, by, og[5])

    c.outline_silhouette(kr[0], 2, 1, 61, 61)
    c.shadow_under(6, 59, 60, 61, kr[0])

    # Post-outline metallic specular glints on brass rim & steel axle
    c.px(19, 14, wh[6])
    c.px(20, 14, wh[6])
    c.px(30, 28, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w03-clk-pnd (2x5 = 32x80, Class A)
# Tall open dark-iron clocktower frame suspending a gleaming heavy sun-disk brass pendulum.
# ---------------------------------------------------------------------------
def make_clk_pnd() -> Canvas:
    c = Canvas(2, 5)  # 32x80
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]

    # Bottom 3/4 riveted cast-iron & stone floor frame (x=4..27, y=67..76 -> 5px 3/4 top y=67..71)
    c.rect(4, 67, 27, 71, kr[3])
    c.hline(4, 27, 67, kr[4])
    c.hline(4, 27, 71, st[4])
    c.rect(4, 72, 27, 76, kr[2])
    c.hline(4, 27, 72, kr[1])
    for rx in (7, 13, 18, 24):
        c.px(rx, 74, st[5])
    # Engraved curved brass degree calibration scale on base deck (y=68..70)
    c.hline(9, 22, 69, ch[6])
    for tx in range(10, 22, 3):
        c.px(tx, 68, og[4])

    # Tall open dark-iron clocktower truss columns on left & right (x=4..7, x=24..27, y=12..70)
    for px0, hi in ((4, kr[4]), (24, kr[3])):
        c.rect(px0, 12, px0 + 3, 70, kr[2])
        c.vline(px0, 12, 70, hi)
        # Truss rivets & horizontal tie collars
        for ry in range(16, 68, 10):
            c.hline(px0, px0 + 3, ry, kr[4])
            c.px(px0 + 1, ry + 4, st[5])
    # Rear dark cross-braces behind pendulum rod for open-frame clockwork look
    c.line(8, 22, 23, 34, kr[1])
    c.line(23, 22, 8, 34, kr[1])
    c.hline(8, 23, 35, kr[2])

    # Top 3/4 escapement crown housing (x=3..28, y=3..14 -> 5px 3/4 top cap y=3..7)
    c.rect(3, 3, 28, 7, kr[3])
    c.hline(3, 28, 3, kr[5])
    c.hline(3, 28, 7, st[4])
    c.rect(3, 8, 28, 13, kr[2])
    # Brass anchor escapement gear peeking inside upper arch (cx=15.5, cy=12)
    c.draw_gear(15.5, 12.5, 5.2, 4.0, 2.0, 1.5, 8, 3, ch[3], ch[5], ch[6], og[5])

    # Gridiron compensation brass & steel pendulum suspension rods (x=14..17, y=15..49)
    c.vline(14, 16, 49, ch[5])
    c.vline(15, 15, 49, og[5])
    c.vline(16, 15, 49, ib[6])
    c.vline(17, 16, 49, ch[4])
    for cy_bar in (23, 33, 43):
        c.hline(13, 18, cy_bar, ch[6])

    # --- Gleaming Heavy Sun-Disk Brass Pendulum Bob (cx=15.5, cy=56.5, R=7.8) ---
    # 3D rim thickness offset
    c.ellipse(15.5, 55.5, 7.6, 7.2, ch[4])
    # Radial solar ray spikes around sun-disk
    for i in range(12):
        ang = 2.0 * math.pi * i / 12
        sx = int(round(15.5 + 8.8 * math.cos(ang)))
        sy = int(round(56.5 + 8.8 * math.sin(ang)))
        c.line(15, 56, sx, sy, og[4] if math.sin(ang) < 0.2 else ch[5])
    # Domed polished golden-brass bob disk
    c.ellipse(15.5, 56.5, 7.2, 7.2, ch[5])
    c.ellipse(15.0, 56.0, 5.8, 5.8, ch[6])
    c.ellipse(14.5, 55.5, 4.2, 4.2, og[4])
    c.ellipse(14.0, 55.0, 2.4, 2.4, og[5])
    # Bottom calibration rating nut & pointer spike (y=64..67)
    c.rect(14, 64, 17, 65, ch[6])
    c.vline(15, 65, 67, og[5])

    c.outline_silhouette(kr[0], 2, 2, 29, 77)
    c.shadow_under(5, 28, 77, 78, kr[0])

    # Post-outline brilliant sun-disk specular gleam
    c.px(13, 54, wh[6])
    c.px(14, 54, wh[6])
    c.px(13, 55, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w03-clk-fac (4x4 = 64x64, Class A, hang=true)
# Massive ornate gothic tower clock dial with wrought-iron Roman numerals and filigree hands.
# ---------------------------------------------------------------------------
def make_clk_fac() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    kr = R["kuro"]
    st = R["stone"]
    ib = R["ibushi"]
    ch = R["cha"]
    og = R["orange"]
    cr = R["cream"]
    kn = R["kinari"]
    rd = R["red"]
    wh = R["white"]

    # Wall-mounted monumental clocktower dial (hang=true)
    # Ornate wrought-iron & brass Gothic corner spandrel scroll frames (square housing corners)
    c.chamfer_rect(4, 4, 59, 59, 6, kr[2])
    c.hline(10, 53, 4, kr[4])  # 3/4 top ledge of outer square iron frame
    c.hline(9, 54, 5, kr[3])
    # Brass corner rosettes in the four Gothic spandrels
    for sx, sy in ((10, 10), (53, 10), (10, 53), (53, 53)):
        c.ellipse(sx, sy, 3.2, 3.2, ch[5])
        c.px(sx, sy, og[5])

    # 3/4 upper thickness bevel of circular stone-and-brass dial ring (cy=30.0)
    c.ellipse(31.5, 30.0, 26.5, 26.0, ch[6])
    # Main circular antique-brass & dark-iron outer bezel (cx=31.5, cy=32.0, R=26.5)
    c.ellipse(31.5, 32.0, 26.5, 26.5, ch[4])
    c.ellipse(31.5, 32.0, 25.0, 25.0, kr[2])
    c.ellipse(31.5, 32.0, 23.2, 23.2, ch[6])

    # Moonlit aged ivory / stained-glass illuminated clock face (R=21.8)
    for y in range(10, 55):
        for x in range(10, 55):
            dist = math.hypot(x - 31.5, y - 32.0)
            if dist <= 21.8:
                if dist > 19.5:
                    c.px(x, y, kn[2])
                elif dist > 13.5:
                    c.px(x, y, cr[4] if (x + y) < 64 else kn[3])
                elif dist > 12.2:
                    c.px(x, y, ch[5])  # inner brass chapter ring
                else:
                    c.px(x, y, cr[5] if dist > 5.0 else cr[6])

    # Delicate Gothic leaded-glass radial mullions across inner face
    for i in range(12):
        ang = 2.0 * math.pi * i / 12
        x1 = int(round(31.5 + 12.0 * math.cos(ang)))
        y1 = int(round(32.0 + 12.0 * math.sin(ang)))
        c.line(31, 32, x1, y1, kn[2])

    # Wrought-iron Roman numeral hour markers around chapter track (R=17.2)
    # XII (top: x=29..34, y=13..17)
    c.line(29, 13, 31, 17, kr[0])
    c.line(31, 13, 29, 17, kr[0])
    c.vline(33, 13, 17, kr[0])
    c.vline(35, 13, 17, kr[0])
    # III (right: x=46..50, y=30..34)
    c.hline(46, 50, 30, kr[0])
    c.hline(46, 50, 32, kr[0])
    c.hline(46, 50, 34, kr[0])
    # VI (bottom: x=30..34, y=47..51)
    c.line(29, 47, 30, 51, kr[0])
    c.line(32, 47, 31, 51, kr[0])
    c.vline(34, 47, 51, kr[0])
    # IX (left: x=13..17, y=30..34)
    c.vline(13, 30, 34, kr[0])
    c.line(15, 30, 17, 34, kr[0])
    c.line(17, 30, 15, 34, kr[0])
    # Crisp iron markers for the other 8 hours
    for hr in (1, 2, 4, 5, 7, 8, 10, 11):
        ang = -math.pi / 2 + 2.0 * math.pi * hr / 12
        mx0 = int(round(31.5 + 15.5 * math.cos(ang)))
        my0 = int(round(32.0 + 15.5 * math.sin(ang)))
        mx1 = int(round(31.5 + 19.0 * math.cos(ang)))
        my1 = int(round(32.0 + 19.0 * math.sin(ang)))
        c.thick_line(mx0, my0, mx1, my1, 0.7, kr[0])

    # --- Ornate Filigree Gothic Clock Hands (10:08 classic watchmaker angle!) ---
    # Long minute hand pointing to ~1:30 / 8 min (31,32 -> 43,18)
    c.thick_line(31, 32, 43, 18, 0.9, kr[0])
    c.line(31, 32, 43, 18, og[4])
    c.ellipse(40, 21, 1.8, 1.8, og[5])  # filigree spade loop
    # Shorter ornate hour hand pointing to ~10 o'clock (31,32 -> 20,24)
    c.thick_line(31, 32, 20, 24, 1.1, kr[0])
    c.line(31, 32, 20, 24, og[5])
    c.ellipse(23, 26, 2.0, 2.0, og[4])

    # Central gilded sun-boss hub
    c.ellipse(31.5, 32.0, 3.2, 3.2, ch[6])
    c.ellipse(31.5, 32.0, 2.0, 2.0, og[5])

    c.outline_silhouette(kr[0], 3, 3, 60, 60)
    # 1px wall drop-shadow immediately under lower frame edge
    c.shadow_under(10, 54, 60, 61, kr[0])

    # Post-outline ruby hub pin & upper brass bezel highlight
    c.px(31, 32, rd[5])
    c.px(32, 32, rd[4])
    c.px(24, 6, wh[6])
    c.px(25, 6, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w03-clk-mec (3x3 = 48x48, Class A)
# Complex interlocking assembly of brass cogwheels, bevel gears, and oiled steel shafts.
# ---------------------------------------------------------------------------
def make_clk_mec() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]

    # Heavy 3/4 cast-iron gearbox bedplate (x=4..43, y=35..44 -> 5px 3/4 top y=35..39)
    c.rect(4, 35, 43, 39, kr[3])
    c.hline(4, 43, 35, kr[4])
    c.hline(4, 43, 39, st[4])
    c.rect(4, 40, 43, 44, kr[2])
    c.hline(4, 43, 40, kr[1])
    for rx in (8, 16, 24, 32, 40):
        c.px(rx, 42, st[5])

    # Side iron frame pillars (x=5..8, x=39..42, y=10..38)
    c.rect(5, 10, 8, 38, kr[2])
    c.vline(5, 10, 38, kr[4])
    c.rect(39, 10, 42, 38, kr[2])
    c.vline(39, 10, 38, kr[3])

    # Vertical oiled steel governor spindle on right (x=32..34, y=10..37)
    c.rect(32, 10, 34, 37, st[3])
    c.vline(33, 10, 37, ib[7])
    # Horizontal 3/4 elliptical brass bevel gear on vertical spindle (cx=33, cy=21)
    c.ellipse(33, 21.5, 5.8, 2.2, ch[4])
    c.ellipse(33, 20.8, 5.5, 2.0, og[4])

    # Rear-left large antique copper/bronze master wheel (cx=17, cy=21, R=10.8)
    c.draw_gear(17.0, 21.0, 10.8, 8.8, 5.8, 3.0, 12, 4, ch[2], ch[4], ch[5], ch[6])

    # Horizontal main steel drive shaft running left-to-right (x=7..40, y=24..26)
    c.rect(7, 24, 40, 26, st[3])
    c.hline(7, 40, 24, ib[6])

    # Upper-right high-speed polished steel pinion gear (cx=33, cy=14, R=5.2)
    c.draw_gear(33.0, 14.0, 5.2, 4.0, 2.2, 1.6, 8, 4, kr[2], st[4], ib[6], ib[7])

    # Foreground bright-brass spur wheel interlocking at center-front (cx=24.5, cy=28.5, R=8.2)
    c.draw_gear(24.5, 27.2, 8.2, 6.5, 4.2, 2.5, 10, 4, ch[3], ch[4], ch[5], ch[6])
    c.draw_gear(24.5, 28.5, 8.2, 6.5, 4.2, 2.5, 10, 4, ch[4], ch[6], og[4], og[5])
    c.ellipse(24.5, 28.5, 1.6, 1.6, ib[7])

    # Top 3/4 cast-iron bridge beam capping the frame (x=4..43, y=5..10 -> 4px 3/4 top y=5..8)
    c.rect(4, 5, 43, 8, kr[3])
    c.hline(4, 43, 5, kr[5])
    c.hline(4, 43, 8, st[4])
    c.rect(4, 9, 43, 10, kr[1])
    # Brass oil-cup lubricators mounted atop upper iron bridge!
    for ox in (17, 33):
        c.rect(ox - 1, 3, ox + 1, 5, og[4])

    c.outline_silhouette(kr[0], 3, 2, 44, 45)
    c.shadow_under(5, 44, 45, 46, kr[0])

    # Post-outline metallic specular glints
    c.px(21, 23, wh[6])
    c.px(12, 14, wh[5])
    c.px(31, 11, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w03-clk-ast (3x4 = 48x64, Class A)
# Elaborate medieval astronomical clock cabinet showing zodiac ring and lunar orb.
# ---------------------------------------------------------------------------
def make_clk_ast() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    ib = R["ibushi"]
    ch = R["cha"]
    og = R["orange"]
    nv = R["navy"]
    bl = R["blue"]
    gl = R["glass"]
    rd = R["red"]
    wh = R["white"]

    # Stepped carved dark-walnut plinth & lower pendulum cabinet (x=8..39, y=41..60)
    c.rect(7, 56, 40, 60, dw[1])
    c.hline(7, 40, 56, wd[3])
    c.rect(9, 41, 38, 56, dw[2])
    c.vline(9, 41, 56, wd[3])
    c.vline(38, 41, 56, dw[1])
    # Arched leaded-glass pendulum inspection window in lower cabinet (x=18..29, y=44..54)
    c.frame(17, 43, 30, 54, ch[6])
    c.rect(18, 44, 29, 53, gl[1])
    c.vline(23, 44, 50, ch[6])
    c.ellipse(23.5, 50.5, 2.2, 2.2, og[5])  # glowing brass pendulum inside glass

    # Main astronomical dial cabinet housing (x=7..40, y=10..41)
    # Class A 6px parallel rectangular 3/4 walnut cornice top (y=10..15)
    c.rect(6, 10, 41, 15, wd[3])
    c.hline(6, 41, 10, wd[4])
    c.vline(6, 10, 15, wd[4])
    c.hline(6, 41, 15, fw[3])
    # Golden celestial armillary finial & belfry crest atop roof (y=2..10)
    c.rect(18, 8, 29, 10, dw[2])
    c.ellipse(23.5, 5.5, 4.2, 3.5, ch[6])
    c.ellipse(23.5, 5.5, 2.8, 2.2, dw[0])
    c.vline(23, 2, 9, og[5])
    c.hline(19, 28, 5, og[4])

    # Upper dial cabinet front body & brass corner pilasters (y=16..41)
    c.rect(7, 16, 40, 41, dw[2])
    c.hline(7, 40, 16, dw[0])
    c.vline(8, 17, 40, ch[6])
    c.vline(39, 17, 40, ch[5])
    c.hline(7, 40, 41, ch[6])

    # --- Prague-Style Astronomical Zodiac & Lunar Dial (cx=23.5, cy=28.5, R=11.5) ---
    c.ellipse(23.5, 28.5, 11.8, 11.8, ch[6])
    c.ellipse(23.5, 28.5, 10.6, 10.6, nv[1])  # deep nocturnal sky enamel
    c.ellipse(23.5, 28.5, 8.2, 8.2, bl[2])    # twilight horizon ring
    c.ellipse(23.5, 28.5, 6.2, 6.2, nv[0])    # deep cosmos center
    # Eccentric golden zodiac ecliptic ring (offset slightly top-left like Prague Orloj!)
    for i in range(40):
        ang = 2.0 * math.pi * i / 40
        zx = int(round(22.5 + 6.8 * math.cos(ang)))
        zy = int(round(27.5 + 6.8 * math.sin(ang)))
        c.px(zx, zy, og[4])
    # 12 golden hour ticks around outer ring
    for hr in range(12):
        ang = 2.0 * math.pi * hr / 12
        hx = int(round(23.5 + 10.8 * math.cos(ang)))
        hy = int(round(28.5 + 10.8 * math.sin(ang)))
        c.px(hx, hy, og[5])

    # Golden sun pointer & rotating half-silver / half-shadow Moon Phase sphere!
    c.line(23, 28, 30, 23, og[5])
    c.rect(29, 22, 30, 23, og[5])  # golden sun emblem
    # Central 3D lunar phase orb (cx=23.5, cy=28.5, R=2.6): left half bright moon, right half shadow
    c.ellipse(23.5, 28.5, 2.6, 2.6, kr[1])
    for ly in range(26, 32):
        for lx in range(21, 24):
            if math.hypot(lx - 23.5, ly - 28.5) <= 2.6:
                c.px(lx, ly, ib[7])

    c.outline_silhouette(dw[0], 5, 1, 42, 61)
    c.shadow_under(8, 41, 61, 62, kr[0])

    # Post-outline starlight glints, crimson planetary marker & moon crescent gleam
    c.px(22, 28, wh[6])
    c.px(22, 27, wh[6])
    c.px(18, 31, rd[5])  # crimson blood-mars indicator
    c.px(23, 2, wh[6])
    c.line(19, 47, 21, 45, gl[5])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w03-clk-wgt (2x4 = 32x64, Class A)
# Pair of heavy cast-iron cylindrical clocktower counterweights suspended on taut chains.
# ---------------------------------------------------------------------------
def make_clk_wgt() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]

    # Bottom 3/4 stone & iron safety bumper plinth (x=4..27, y=52..60 -> 5px 3/4 top y=52..56)
    c.rect(4, 52, 27, 56, kr[3])
    c.hline(4, 27, 52, kr[4])
    c.hline(4, 27, 56, st[4])
    c.rect(4, 57, 27, 60, kr[2])
    c.hline(4, 27, 57, kr[1])
    # Coiled slack steel chain resting on top of base deck (x=7..16, y=53..55)
    c.hline(7, 15, 54, ib[5])
    c.hline(8, 14, 55, kr[2])

    # Top 3/4 wrought-iron pulley hoist beam (x=3..28, y=3..12 -> 5px 3/4 top y=3..7)
    c.rect(3, 3, 28, 7, kr[3])
    c.hline(3, 28, 3, kr[5])
    c.hline(3, 28, 7, st[4])
    c.rect(4, 8, 27, 11, kr[2])
    # Twin grooved brass pulley wheels mounted in hoist brackets (x=10, x=21, y=8..13)
    for px0 in (10, 21):
        c.ellipse(px0, 11, 2.8, 2.8, ch[5])
        c.ellipse(px0, 11, 1.5, 1.5, og[4])
        c.px(px0, 11, st[6])

    # Taut vertical steel chains descending from pulleys!
    for cy_link in range(13, 53):
        # Left main chain down to y=19 + slack tail from pulley to floor coil
        if cy_link <= 19:
            c.px(10, cy_link, ib[6] if cy_link % 2 == 0 else kr[3])
            c.px(11, cy_link, kr[2] if cy_link % 2 == 0 else ib[4])
        else:
            c.px(7, cy_link, kr[3] if cy_link % 2 == 0 else ib[4])  # return chain strand
        # Right main chain down to y=28
        if cy_link <= 28:
            c.px(21, cy_link, ib[6] if cy_link % 2 == 0 else kr[3])
            c.px(22, cy_link, kr[2] if cy_link % 2 == 0 else ib[4])

    # --- Weight 1 (Left, Higher: cx=10.5, y=20..39, rx=4.5) ---
    c.cylinder(10.5, 20, 38, 4.5, 1.8, [kr[1], kr[2], kr[4], st[4]], kr[4], ib[5])
    c.rect(9, 18, 12, 20, ch[6])  # brass suspension ring collar
    c.hline(6, 15, 25, ch[5])
    c.hline(6, 15, 34, ch[5])
    c.px(9, 25, og[4])
    c.px(9, 34, og[4])

    # --- Weight 2 (Right, Lower: cx=21.0, y=29..49, rx=4.5) ---
    c.cylinder(21.0, 29, 48, 4.5, 1.8, [kr[1], kr[2], kr[4], st[4]], kr[4], ib[5])
    c.rect(20, 27, 22, 29, ch[6])
    c.hline(17, 25, 34, ch[5])
    c.hline(17, 25, 44, ch[5])
    # Brass weight plaque stamped on front
    c.rect(19, 38, 22, 40, og[4])

    c.outline_silhouette(kr[0], 2, 2, 29, 61)
    c.shadow_under(5, 28, 61, 62, kr[0])

    # Post-outline steel chain & cylinder highlights
    c.vline(8, 22, 36, ib[6])
    c.vline(19, 31, 46, ib[6])
    c.px(10, 15, wh[6])
    c.px(21, 20, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w03-clk-bnk (3x2 = 48x32, Class B)
# Cluttered mahogany horologist workbench covered in tiny brass springs, loupes, and pocket watches.
# ---------------------------------------------------------------------------
def make_clk_bnk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ms = R["moss"]
    gr = R["green"]
    ch = R["cha"]
    og = R["orange"]
    cr = R["cream"]
    gl = R["glass"]
    st = R["steel"]
    ib = R["ibushi"]
    wh = R["white"]
    kr = R["kuro"]

    # Rear recessed legs & sturdy front mahogany legs
    for lx in (7, 38):
        c.rect(lx, 21, lx + 2, 26, dw[1])
    for lx in (4, 22, 41):
        c.rect(lx, 22, lx + 2, 29, dw[2])
        c.vline(lx, 22, 28, fw[2])

    # Watchmaker multi-drawer front apron (x=4..43, y=19..24)
    c.rect(4, 19, 43, 23, dw[2])
    c.hline(4, 43, 19, dw[0])
    for dx0, dx1 in ((8, 20), (26, 39)):
        c.rect(dx0, 20, dx1, 22, fw[1])
        c.px((dx0 + dx1) // 2, 21, og[4])

    # 3/4 parallel rectangular mahogany workbench top (x=3..44, y=10..18 -> 8px top + 1px lip)
    c.rect(3, 10, 44, 17, fw[2])
    c.hline(3, 44, 10, fw[3])
    c.vline(3, 10, 17, fw[3])
    c.hline(3, 44, 17, fw[4])
    c.hline(3, 44, 18, dw[1])
    # Raised rear mahogany tool-ledge gallery (x=4..43, y=7..10)
    c.rect(4, 7, 43, 9, dw[3])
    c.hline(4, 43, 7, fw[3])
    # Green baize watchmaker precision mat in center of tabletop (x=14..33, y=11..16)
    c.rect(14, 11, 33, 16, ms[2])
    c.hline(14, 33, 11, ms[3])

    # --- Horologist Clutter & Instruments ---
    # 1) Left: Brass articulated green-glass banker/watchmaker lamp (x=6..12, y=4..14)
    c.rect(6, 13, 9, 15, ch[6])
    c.vline(7, 6, 13, og[4])
    c.hline(7, 11, 5, og[4])
    c.rect(9, 5, 13, 8, gr[2])  # emerald glass lampshade
    c.hline(9, 13, 6, gr[4])

    # 2) Center on green mat: Open Golden Pocket Watch + Coiled Brass Mainspring + Loupe
    # Golden pocket watch (x=16..20, y=12..15)
    c.ellipse(18, 13.5, 2.4, 2.0, og[4])
    c.ellipse(18, 13.5, 1.5, 1.2, cr[5])
    c.px(18, 11, og[5])  # watch bow ring
    # Coiled brass hairspring & tiny cogwheels (x=23..28, y=12..15)
    c.rect(23, 12, 26, 14, ch[6])
    c.px(24, 13, ms[2])
    c.px(28, 14, og[5])
    c.px(26, 15, ib[6])
    # Brass & cyan-lens jeweler's eye loupe (x=30..32, y=13..15)
    c.rect(30, 13, 32, 15, ch[5])
    c.px(31, 13, gl[5])

    # 3) Rear rack: miniature precision screwdrivers & hanging brass gear (x=18..34, y=5..9)
    for sx in (17, 20, 23):
        c.vline(sx, 5, 8, ib[6])
        c.px(sx, 5, R["red"][3])
    c.ellipse(30, 7, 2.0, 2.0, og[4])
    c.px(30, 7, dw[2])

    # 4) Right: Miniature steel & brass bench vise clamping a cogwheel (x=36..41, y=10..15)
    c.rect(36, 11, 40, 15, st[3])
    c.hline(36, 40, 11, ib[6])
    c.ellipse(38, 10, 2.0, 1.5, og[5])  # clamped brass gear

    c.outline_silhouette(dw[0], 2, 3, 45, 30)
    c.shadow_under(4, 44, 29, 30, kr[0])

    # Post-outline warm lamp bulb glow, watch face glint & loupe reflection
    c.px(11, 9, og[5])
    c.px(10, 8, wh[6])
    c.px(18, 13, wh[6])
    c.px(31, 13, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w03-clk-bel (3x3 = 48x48, Class A)
# Massive verdigris-rimmed bronze clocktower striker bell mounted in heavy oak yoke.
# ---------------------------------------------------------------------------
def make_clk_bel() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    ib = R["ibushi"]
    ch = R["cha"]
    og = R["orange"]
    tl = R["teal"]
    ms = R["moss"]
    wh = R["white"]

    # Heavy 3/4 dark-oak & bolted-iron belfry sill beams (x=4..43, y=38..44)
    c.rect(4, 38, 43, 41, wd[3])
    c.hline(4, 43, 38, wd[4])
    c.rect(4, 42, 43, 44, dw[2])
    c.hline(4, 43, 42, dw[1])

    # Twin massive vertical oak A-frame timber posts + iron diagonal braces (x=5..9, x=38..42, y=8..42)
    for px0, hi in ((5, wd[4]), (38, wd[3])):
        c.rect(px0, 8, px0 + 4, 42, dw[3])
        c.vline(px0, 8, 42, hi)
        c.rect(px0 - 1, 39, px0 + 5, 43, kr[3])  # iron base shoe
        c.px(px0 + 2, 41, ib[6])
    # Side spoked iron ringing wheel mounted outside right post (cx=41, cy=14, R=5)
    c.ellipse(41, 14, 4.5, 5.5, kr[3])
    c.ellipse(41, 14, 3.0, 4.0, dw[0])
    c.hline(37, 45, 14, kr[4])
    c.vline(41, 9, 37, ch[5])  # pull rope/chain

    # Top carved oak & iron bell-headstock yoke beam (x=8..39, y=5..12 -> 5px 3/4 top y=5..9)
    c.rect(8, 5, 39, 9, wd[3])
    c.hline(8, 39, 5, fw[3])
    c.rect(8, 10, 39, 12, dw[2])
    # Heavy forged iron straps bolting bell crown to oak yoke
    for sx in (18, 22, 25, 29):
        c.vline(sx, 5, 14, kr[4] if sx < 24 else kr[2])
        c.px(sx, 7, ib[6])

    # --- Monumental Verdigris-Rimmed Bronze Clocktower Bell (cx=23.5, y=13..36) ---
    profile = [
        (13, 5.2), (14, 6.2), (15, 6.8), (16, 7.2), (17, 7.5), (18, 7.7),
        (19, 7.9), (20, 8.1), (21, 8.3), (22, 8.5), (23, 8.7), (24, 9.0),
        (25, 9.3), (26, 9.6), (27, 10.0), (28, 10.5), (29, 11.2), (30, 12.0),
        (31, 12.8), (32, 13.5),
    ]
    for by, rx in profile:
        x0 = int(round(23.5 - rx))
        x1 = int(round(23.5 + rx))
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            # Verdigris oxidation bands near crown (y=14..15) and flared sound-bow rim (y=29..32)
            is_patina = (by in (14, 30, 31, 32)) or (by == 29 and (x % 3 == 0))
            if is_patina:
                col = tl[4] if 0.15 <= t < 0.44 else (ms[3] if t < 0.72 else tl[1])
            else:
                col = og[4] if 0.16 <= t < 0.36 else (ch[6] if t < 0.56 else (ch[4] if t < 0.78 else ch[2]))
            c.px(x, by, col)

    # Engraved bronze inscription band at bell waist (y=20..21)
    c.hline(16, 31, 20, ch[7])
    c.hline(16, 31, 21, ch[3])

    # 3/4 elliptical bronze & verdigris bell mouth + heavy iron clapper ball (cy=33..37)
    c.ellipse(23.5, 33.0, 13.5, 3.5, tl[3])
    c.ellipse(23.5, 33.5, 11.8, 2.6, ch[1])  # dark hollow bell interior
    # Heavy forged iron clapper sphere hanging in center of mouth
    c.ellipse(23.5, 35.5, 2.6, 2.4, kr[3])
    c.ellipse(23.0, 35.0, 1.5, 1.5, ib[6])

    # External clockwork striker hammer poised on left post (x=9..14, y=26..31)
    c.line(9, 32, 12, 27, kr[4])
    c.rect(11, 26, 14, 28, ib[5])

    c.outline_silhouette(kr[0], 3, 3, 46, 45)
    c.shadow_under(5, 44, 45, 46, kr[0])

    # Post-outline polished bronze specular streak & clapper glint
    c.vline(19, 16, 27, og[5])
    c.px(19, 17, wh[6])
    c.px(23, 35, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w03-clk-lvr (2x2 = 32x32, Class B)
# Heavy notched cast-iron floor brake lever controlling clocktower gear engagement.
# ---------------------------------------------------------------------------
def make_clk_lvr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    wh = R["white"]

    # Riveted 3/4 cast-iron floor mechanism plate (x=4..27, y=19..28 -> 5px 3/4 top y=19..23)
    c.rect(4, 19, 27, 23, kr[3])
    c.hline(4, 27, 19, kr[4])
    c.hline(4, 27, 23, st[4])
    c.rect(4, 24, 27, 28, kr[2])
    c.hline(4, 27, 24, kr[1])
    for rx in (6, 25):
        c.px(rx, 20, ib[6])
        c.px(rx, 26, ib[5])

    # Open mechanism slot in top plate revealing engaged brass gear teeth underneath (x=9..22, y=20..22)
    c.rect(9, 20, 22, 22, kr[0])
    for gx in range(10, 22, 3):
        c.rect(gx, 21, gx + 1, 22, ch[6])

    # Arched notched steel ratchet quadrant standing out of the slot (x=8..22, y=13..21)
    for i in range(28):
        ang = math.pi * (0.15 + 0.70 * i / 27.0)
        qx = int(round(15.0 - 7.5 * math.cos(ang)))
        qy = int(round(21.0 - 7.5 * math.sin(ang)))
        c.rect(qx, qy, qx + 1, qy + 1, st[4])
        if i % 4 == 0:
            c.px(qx, qy - 1, ib[7])  # crisp ratchet teeth!

    # Heavy forged steel & brass brake lever arm angled forward-right ((14,21) -> (21,6))
    c.thick_line(14, 21, 21, 7, 1.3, kr[3])
    c.line(14, 21, 21, 7, ib[6])
    c.line(15, 21, 22, 7, ch[6])  # parallel brass release latch rod!
    # Brass pivot boss at base of lever
    c.ellipse(14.5, 20.5, 2.4, 2.0, ch[6])
    c.px(14, 20, og[5])

    # Crimson-lacquered & polished brass T-grip handle at top (x=18..24, y=4..7)
    c.rect(18, 4, 24, 6, rd[2])
    c.hline(19, 23, 4, rd[4])
    c.rect(18, 4, 19, 6, og[4])
    c.rect(24, 4, 24, 6, ch[6])

    c.outline_silhouette(kr[0], 3, 2, 28, 29)
    c.shadow_under(5, 28, 29, 30, kr[0])

    # Post-outline handle & steel ratchet gleam
    c.px(20, 4, rd[5])
    c.px(18, 4, wh[6])
    c.px(15, 13, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w03-clk-oil (2x2 = 32x32, Class B)
# Riveted iron stand holding long-spout brass oil cans and oversized clockwork wrenches.
# ---------------------------------------------------------------------------
def make_clk_oil() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    wh = R["white"]

    # Riveted 3/4 cast-iron tool caddy tray & rear hanger rack (x=4..27, y=10..28)
    # Rear upright tool-bar frame (x=5..26, y=10..20)
    c.vline(5, 10, 20, kr[4])
    c.vline(26, 10, 20, kr[2])
    c.hline(5, 26, 11, kr[4])
    c.hline(5, 26, 12, kr[2])

    # 6px deep 3/4 iron base tray (y=19..24) + front riveted skirt (y=25..28)
    c.rect(4, 19, 27, 24, kr[3])
    c.hline(4, 27, 19, kr[4])
    c.rect(6, 20, 25, 23, kr[1])  # recessed oil-drip pan interior
    c.hline(4, 27, 24, st[4])
    c.rect(4, 25, 27, 28, kr[2])
    for rx in (6, 15, 25):
        c.px(rx, 26, ch[6])

    # Crimson mechanic's wiping rag draped over front-left corner of tray (x=5..9, y=23..27)
    c.poly([(5, 23), (9, 23), (8, 27), (6, 26)], rd[2])
    c.line(6, 23, 8, 23, rd[3])

    # --- Left: Long-Spout Victorian Brass Clockmaker Oil Can + Copper Grease Pot ---
    # Bellied brass oil can body (cx=10, y=15..22)
    c.cylinder(10.0, 17, 22, 3.2, 1.2, [ch[3], ch[5], ch[6], og[4]], og[4])
    c.ellipse(10.0, 16.5, 2.4, 1.5, og[5])
    # Curved brass thumb-handle on left & tall needle spout reaching y=5!
    c.line(7, 17, 6, 19, ch[6])
    c.line(10, 15, 11, 5, og[5])
    c.vline(10, 8, 15, ch[6])
    # Smaller copper grease pot next to oil can (cx=15, y=18..22)
    c.cylinder(15.0, 18, 22, 2.0, 0.8, [ch[2], ch[4], ch[6]], og[4])

    # --- Right: Two Oversized Forged-Steel Open-End Clockwork Wrenches (x=18..25, y=5..22) ---
    for wx, hi in ((19, ib[7]), (23, ib[6])):
        c.vline(wx, 9, 22, hi)
        c.vline(wx + 1, 9, 22, st[3])
        # Oversized C-shaped spanner jaw head at top (y=5..9)
        c.rect(wx - 1, 6, wx + 2, 9, st[4])
        c.px(wx - 1, 5, hi)
        c.px(wx + 2, 5, st[5])
        c.rect(wx, 5, wx + 1, 6, kr[1])  # open wrench jaw notch!

    c.outline_silhouette(kr[0], 3, 3, 28, 29)
    c.shadow_under(5, 28, 29, 30, kr[0])

    # Post-outline glistening golden oil drop at tip of spout & steel wrench glints
    c.px(11, 4, og[5])
    c.px(10, 17, wh[6])
    c.px(19, 7, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w03-clk-ger", 4, 4, "Class A", make_clk_ger),
    ("gm-w03-clk-pnd", 2, 5, "Class A", make_clk_pnd),
    ("gm-w03-clk-fac", 4, 4, "Class A (hang)", make_clk_fac),
    ("gm-w03-clk-mec", 3, 3, "Class A", make_clk_mec),
    ("gm-w03-clk-ast", 3, 4, "Class A", make_clk_ast),
    ("gm-w03-clk-wgt", 2, 4, "Class A", make_clk_wgt),
    ("gm-w03-clk-bnk", 3, 2, "Class B", make_clk_bnk),
    ("gm-w03-clk-bel", 3, 3, "Class A", make_clk_bel),
    ("gm-w03-clk-lvr", 2, 2, "Class B", make_clk_lvr),
    ("gm-w03-clk-oil", 2, 2, "Class B", make_clk_oil),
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
    cell_w, cell_h = 336, 416
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM03 Gothic Manor - Batch gm03_b04 Clocktower Gears, Pendulum & Horology (4x QA | gothic-manor.json)",
        fill=(228, 234, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 30, 44, 255),
            outline=(62, 74, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 10
        stage_zone_h = 324
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 45, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 56, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 82, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 82, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(102, 116, 142, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 40, 56, 255), outline=(108, 122, 148, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(232, 238, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 196, 255))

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

    verify_against_catalog("gm03_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
