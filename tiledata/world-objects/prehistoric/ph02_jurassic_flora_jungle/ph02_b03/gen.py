#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH02 batch ph02_b03.

Slug: ph02_jurassic_flora_jungle / Batch: ph02_b03
Title: 원시 식충식물·거대 라플레시아·포자 버섯 군락 (10)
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
                raise ValueError(f"Pure black forbidden in palette ramp {name}")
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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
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
                xa = int(math.ceil(xs[j] - 0.5))
                xb = int(math.floor(xs[j + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def outline(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
        """Add 1px exterior outline around currently opaque pixels."""
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        orig = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if orig[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and orig[ny, nx] == 255:
                            self.px(x, y, col)
                            break

    def shadow_under(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.px(x, y, col)

    def foliage_lobe(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        ramp: list[RGBA],
        seed: float = 0.0,
    ) -> None:
        """Clustered jagged botanical leaf lobe with crevices and serrated leaf tips."""
        x_min = max(0, int(cx - rx - 3))
        x_max = min(self.w - 1, int(cx + rx + 3))
        y_min = max(0, int(cy - ry - 3))
        y_max = min(self.h - 1, int(cy + ry + 3))
        n = len(ramp)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                ang = math.atan2(dy, dx)
                rad = math.hypot(dx, dy)
                jag = (
                    1.0
                    + 0.16 * math.sin(5.0 * ang + seed)
                    + 0.12 * math.cos(8.0 * ang - seed * 1.4)
                    + 0.08 * math.sin(13.0 * ang + seed * 2.1)
                )
                if rad <= jag:
                    if rad > jag - 0.18 and dy > 0.15:
                        idx = 0
                    else:
                        lit = -0.55 * dx - 0.65 * dy + 0.12 * math.sin(x * 1.7 + y * 1.3 + seed)
                        if lit < -0.35:
                            idx = 1
                        elif lit < -0.05:
                            idx = min(2, n - 1)
                        elif lit < 0.25:
                            idx = min(3, n - 1)
                        elif lit < 0.52:
                            idx = min(4, n - 1)
                        else:
                            idx = min(5, n - 1)
                    self.px(x, y, ramp[idx])

    def fern_sprig(
        self,
        x0: float,
        y0: float,
        ang_deg: float,
        length: int,
        arch: float,
        ramp: list[RGBA],
    ) -> None:
        """Draw a serrated prehistoric fern frond radiating from (x0, y0)."""
        rad = math.radians(ang_deg)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        for i in range(length + 1):
            t = i / max(1, length)
            px_f = x0 + cos_a * i
            py_f = y0 + sin_a * i + arch * (t * t) * length * 0.25
            ix, iy = int(round(px_f)), int(round(py_f))
            c_stem = ramp[min(4, len(ramp) - 1)] if t < 0.7 else ramp[min(5, len(ramp) - 1)]
            self.px(ix, iy, c_stem)
            if 1 <= i < length and i % 2 == 1:
                wing = max(1, int(round((1.0 - t * 0.7) * 2.4)))
                nx = -sin_a
                ny = cos_a
                for w in range(1, wing + 1):
                    lx = int(round(px_f + nx * w))
                    ly = int(round(py_f + ny * w))
                    rx_p = int(round(px_f - nx * w))
                    ry_p = int(round(py_f - ny * w))
                    self.px(lx, ly, ramp[min(3 + (w == 1), len(ramp) - 1)])
                    self.px(rx_p, ry_p, ramp[min(1 + (w == 1), len(ramp) - 1)])

    def pointed_leaf(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        half_w: float,
        col_dark: RGBA,
        col_mid: RGBA,
        col_hi: RGBA,
    ) -> None:
        """Draw a broad pointed prehistoric leaf blade with central midrib."""
        dx = x1 - x0
        dy = y1 - y0
        dist = max(1.0, math.hypot(dx, dy))
        nx = -dy / dist
        ny = dx / dist
        p_left = (x0 + dx * 0.45 + nx * half_w, y0 + dy * 0.45 + ny * half_w)
        p_right = (x0 + dx * 0.45 - nx * half_w, y0 + dy * 0.45 - ny * half_w)
        self.polygon([(x0, y0), p_left, (x1, y1), p_right], col_mid)
        self.polygon([(x0, y0), p_left, (x1, y1)], col_hi if ny + nx < 0 else col_dark)
        self.line(int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1)), col_dark)
        self.px(int(round(x0 + dx * 0.35)), int(round(y0 + dy * 0.35)), col_hi)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w02-msh-raf (3x2 = 48x32, Class B)
# 거대 진홍 라플레시아 꽃 — Massive five-petaled crimson spotted prehistoric corpse-flower.
# ---------------------------------------------------------------------------
def make_msh_raf() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    dwd = R["darkwood"]
    red = R["red"]
    mpl = R["maple"]
    brk = R["brick"]
    crm = R["cream"]
    org = R["orange"]
    yel = R["yellow"]

    # Damp jungle root & fern bed underneath
    for ang, ln in ((195, 9), (165, 10), (-15, 10), (15, 9), (225, 7), (-40, 7)):
        c.fern_sprig(24, 18, ang, ln, 0.5, fol)
    c.line(4, 24, 15, 20, dwd[2])
    c.line(5, 25, 15, 21, dwd[1])
    c.line(33, 22, 43, 26, dwd[2])
    c.line(33, 23, 42, 27, dwd[0])

    # Five massive fleshy Rafflesia petals in 3/4 view:
    # 1) Upper-left petal
    c.ellipse(15.0, 10.0, 9.2, 5.8, mpl[1])
    c.ellipse(14.8, 9.6, 8.2, 4.8, red[2])
    c.ellipse(14.3, 9.0, 6.6, 3.6, red[3])
    c.ellipse(13.5, 8.2, 4.2, 2.2, red[4])

    # 2) Upper-right petal
    c.ellipse(32.5, 10.2, 9.2, 5.8, mpl[1])
    c.ellipse(32.2, 9.8, 8.2, 4.8, mpl[3])
    c.ellipse(31.6, 9.3, 6.5, 3.6, red[2])
    c.ellipse(30.8, 8.6, 3.8, 2.0, red[3])

    # 3) Left sweeping lateral petal (with thick front thickness)
    c.ellipse(10.5, 18.8, 9.5, 5.6, mpl[0])
    c.ellipse(10.5, 17.8, 9.0, 5.0, red[2])
    c.ellipse(10.2, 17.2, 7.3, 3.8, red[3])
    c.ellipse(9.5, 16.5, 4.8, 2.3, red[4])

    # 4) Right sweeping lateral petal (shaded side)
    c.ellipse(37.2, 19.0, 9.5, 5.6, mpl[0])
    c.ellipse(37.0, 18.0, 8.8, 4.9, mpl[2])
    c.ellipse(36.6, 17.4, 7.2, 3.7, red[2])
    c.ellipse(36.0, 16.8, 4.5, 2.2, red[3])

    # 5) Front-center broad curled petal (3/4 front elevation thickness)
    c.ellipse(23.8, 24.5, 10.8, 5.4, mpl[0])
    c.ellipse(23.8, 23.6, 10.2, 4.8, mpl[2])
    c.ellipse(23.6, 22.8, 8.8, 3.8, red[2])
    c.ellipse(23.2, 22.2, 6.8, 2.7, red[3])
    c.hline(17, 29, 26, brk[4])  # curled fleshy front lip highlight

    # Central raised diaphragm bowl & cavernous chamber
    c.ellipse(23.8, 16.2, 10.4, 6.8, mpl[0])
    c.ellipse(23.8, 15.6, 9.6, 6.0, mpl[2])
    c.ellipse(23.6, 15.2, 8.6, 5.2, red[3])
    c.ellipse(23.5, 14.8, 7.6, 4.4, red[4])
    # Diaphragm inner lip + dark central cavity
    c.ellipse(23.8, 15.4, 6.0, 3.5, mpl[0])
    c.ellipse(23.8, 15.6, 5.2, 2.9, dwd[0])
    # Spiked central reproductive disk inside cavity
    c.ellipse(23.8, 16.0, 3.6, 1.9, mpl[2])
    c.ellipse(23.6, 15.8, 2.8, 1.4, org[2])
    for sx, sy in ((22, 15), (24, 15), (26, 16), (23, 16), (25, 15)):
        c.px(sx, sy, yel[4])

    # Inter-petal deep creases
    c.line(15, 13, 18, 14, mpl[0])
    c.line(32, 13, 29, 14, mpl[0])
    c.line(15, 21, 18, 18, mpl[0])
    c.line(32, 21, 29, 18, mpl[0])

    # Crisp dark outline before warts & highlights
    c.outline(dwd[0])
    c.shadow_under(24.5, 27.5, 19.5, 3.5, fol[0])

    # Raised cream/pink Rafflesia warts across all 5 petals & diaphragm rim
    warts_big = [
        (11, 8), (15, 7), (17, 10),
        (30, 8), (34, 9), (32, 11),
        (6, 17), (10, 16), (12, 19), (8, 20),
        (35, 17), (39, 16), (41, 19), (37, 20),
        (19, 23), (23, 22), (27, 23), (22, 25), (26, 25),
    ]
    for wx, wy in warts_big:
        c.px(wx, wy, crm[5])
        c.px(wx + 1, wy, brk[5])
    warts_small = [
        (13, 10), (18, 8), (28, 9), (36, 11),
        (5, 19), (13, 17), (34, 19), (42, 17),
        (17, 24), (30, 24), (24, 24),
        (18, 13), (21, 12), (26, 12), (29, 13), (17, 16), (30, 16), (20, 19), (27, 19),
    ]
    for wx, wy in warts_small:
        c.px(wx, wy, crm[4])

    # Subtle moss tufts tucked around base edge
    for mx, my in ((13, 26), (14, 27), (33, 26), (34, 25), (6, 23), (41, 24)):
        c.px(mx, my, mos[3])
    c.px(13, 25, grn[4])
    c.px(34, 24, grn[3])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w02-msh-ptc (2x3 = 32x48, Class A)
# 거대 벌레잡이통풀 군락 — Cluster of hanging crimson-rimmed giant pitcher traps.
# ---------------------------------------------------------------------------
def make_msh_ptc() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    fol = R["foliage"]
    grn = R["green"]
    yel = R["yellow"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    tel = R["teal"]
    dwd = R["darkwood"]
    crm = R["cream"]

    # Tangled basal jungle foliage & broad leaves (y=30..45)
    c.foliage_lobe(16.0, 39.0, 11.5, 5.5, fol, seed=1.1)
    c.foliage_lobe(10.5, 37.5, 7.0, 4.5, grn, seed=2.4)
    c.foliage_lobe(22.0, 38.5, 7.0, 4.5, fol, seed=3.7)
    c.pointed_leaf(15, 36, 3, 31, 3.0, fol[1], grn[3], grn[5])
    c.pointed_leaf(17, 36, 29, 32, 3.0, fol[1], fol[3], grn[4])
    c.pointed_leaf(14, 40, 4, 43, 2.5, fol[0], fol[2], fol[4])
    c.pointed_leaf(18, 40, 28, 43, 2.5, fol[0], fol[2], grn[3])

    # Supporting woody vine & curling tendrils
    c.line(15, 37, 15, 11, fol[1])
    c.line(16, 37, 16, 12, grn[2])
    c.line(15, 14, 10, 16, grn[3])
    c.line(16, 18, 22, 20, grn[2])
    c.line(7, 31, 9, 34, grn[3])  # curled lower pitcher tendril
    c.line(24, 34, 22, 37, fol[2])

    def draw_pitcher(cx: int, top_y: int, h_body: int, rx: float) -> None:
        # Lower swollen digestive sac
        bot_y = top_y + h_body
        for y in range(top_y + 2, bot_y + 1):
            t = (y - (top_y + 2)) / max(1, h_body - 2)
            # Hourglass-bellied Nepenthes silhouette
            waist = 0.82 if t < 0.35 else (1.05 - 0.35 * ((t - 0.65) ** 2) * 3.0)
            hw = max(1, int(round(rx * waist)))
            for x in range(cx - hw, cx + hw + 1):
                nx = (x - cx) / max(1.0, float(hw))
                # Mottled yellow-green bottom blending to spotted crimson upper neck
                if t < 0.45:
                    base_c = red[3] if nx < -0.15 else (red[2] if nx < 0.4 else mpl[2])
                else:
                    base_c = grn[4] if nx < -0.2 else (grn[3] if nx < 0.35 else fol[2])
                    if (x + y * 2) % 5 == 0:
                        base_c = mpl[3] if nx < 0 else mpl[2]
                c.px(x, y, base_c)
            # Winged toothed front keels down the belly
            if 0.2 < t < 0.88 and y % 2 == 0:
                c.px(cx - hw, y, red[3])
                c.px(cx + hw, y, mpl[1])

        # Ribbed crimson peristome mouth (3/4 tilted rim)
        c.ellipse(cx, top_y + 2.0, rx + 1.0, 2.4, mpl[1])
        c.ellipse(cx, top_y + 1.8, rx + 0.4, 1.9, red[3])
        # Striped peristome ribs
        for rx_i in range(int(cx - rx), int(cx + rx) + 1, 2):
            c.px(rx_i, top_y + 3, red[4])
            c.px(rx_i + 1, top_y + 3, mpl[1])
        # Dark nectar/fluid pool inside mouth
        c.ellipse(cx, top_y + 1.8, max(1.4, rx - 1.2), 1.1, dwd[0])
        c.hline(int(cx - rx + 2), int(cx + rx - 2), top_y + 2, tel[3])

        # Overhanging spotted hood lid above mouth
        c.vline(int(cx + rx - 1), top_y - 3, top_y + 1, grn[2])
        c.ellipse(cx - 0.3, top_y - 3.2, rx * 0.92, 1.8, red[2])
        c.ellipse(cx - 0.6, top_y - 3.5, rx * 0.72, 1.2, red[4])
        c.px(cx - 1, top_y - 4, yel[4])

    # Back-upper smaller pitcher (cx=17, top_y=9)
    draw_pitcher(17, 9, 12, 3.2)
    # Left primary giant pitcher (cx=10, top_y=16)
    draw_pitcher(10, 16, 16, 4.6)
    # Right secondary giant pitcher (cx=22, top_y=20)
    draw_pitcher(22, 20, 14, 4.0)

    c.outline(fol[0])
    c.shadow_under(16.5, 44.5, 12.5, 2.5, fol[0])

    # Overflowing glistening sweet golden nectar drops AFTER outline
    for nx, ny in ((7, 19), (7, 20), (12, 19), (20, 23), (24, 23), (16, 12)):
        c.px(nx, ny, org[4])
    for nx, ny in ((7, 21), (12, 20), (20, 24), (10, 18), (22, 22)):
        c.px(nx, ny, yel[5])
    c.px(8, 22, crm[6])  # falling nectar bead
    return c


# ---------------------------------------------------------------------------
# 3. ph-w02-msh-fly (3x2 = 48x32, Class B)
# 거대 톱니 파리지옥 덤불 — Menacing cluster of oversized snap-jaw flytrap heads.
# ---------------------------------------------------------------------------
def make_msh_fly() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    yel = R["yellow"]
    crm = R["cream"]

    # Broad winged basal petiole rosette on mossy jungle soil
    c.foliage_lobe(24.0, 23.0, 15.0, 5.5, fol, seed=0.8)
    for x1, y1, hw in ((5, 22, 3.2), (10, 27, 3.0), (24, 28, 3.5), (38, 27, 3.0), (43, 21, 3.2), (16, 13, 2.5), (32, 13, 2.5)):
        c.pointed_leaf(24, 21, x1, y1, hw, fol[0], grn[2], grn[4])

    # Arching thick stems lifting the snap-traps
    c.line(22, 21, 11, 14, grn[3])
    c.line(23, 21, 12, 15, fol[2])
    c.line(24, 21, 24, 15, grn[3])
    c.line(26, 21, 36, 13, grn[2])
    c.line(24, 19, 22, 9, fol[2])

    # 1) Back-upper half-shut pod (cx=22, cy=8)
    c.ellipse(22.0, 8.0, 6.2, 3.4, grn[3])
    c.ellipse(21.6, 7.6, 5.2, 2.4, grn[4])
    c.hline(17, 27, 8, mpl[2])
    for tx in range(17, 28, 2):
        c.px(tx, 6, yel[4])
        c.px(tx + 1, 7, crm[5])

    # 2) Left menacing jaws tilted right-upward (cx=11, cy=14)
    c.ellipse(11.0, 14.0, 7.5, 5.2, grn[3])
    c.ellipse(11.2, 13.8, 5.8, 3.8, mpl[2])
    c.ellipse(11.5, 13.8, 4.4, 2.6, red[3])
    c.hline(5, 16, 17, grn[2])
    c.hline(6, 15, 18, fol[2])

    # 3) Right gaping snap-jaw tilted left-upward (cx=36, cy=13)
    c.ellipse(36.5, 13.5, 7.5, 5.2, fol[3])
    c.ellipse(36.0, 13.2, 5.8, 3.8, mpl[2])
    c.ellipse(35.6, 13.2, 4.4, 2.6, red[3])
    c.hline(31, 42, 17, fol[2])

    # 4) Huge hero center-front gaping jaws (cx=24, cy=18)
    # Upper valve (inner crimson lining)
    c.ellipse(24.0, 16.5, 9.5, 4.8, grn[4])
    c.ellipse(24.0, 17.2, 8.2, 3.8, mpl[2])
    c.ellipse(24.0, 17.5, 6.8, 2.8, red[3])
    c.ellipse(24.0, 17.8, 4.8, 1.8, pnk[3])
    # Deep jaw hinge crease
    c.hline(16, 32, 19, mpl[0])
    # Lower valve (3/4 front green shell curving under + crimson lip)
    c.ellipse(24.0, 21.2, 9.2, 4.2, fol[2])
    c.ellipse(24.0, 20.6, 8.5, 3.4, grn[3])
    c.hline(17, 31, 19, red[2])
    c.hline(18, 30, 20, red[3])
    c.hline(17, 30, 22, grn[4])

    c.outline(fol[0])
    c.shadow_under(24.5, 28.0, 19.0, 3.0, fol[0])

    # Razor-sharp pale interlocking marginal teeth & trigger hairs AFTER outline
    # Center giant trap upper teeth (pointing down-out) & lower teeth (pointing up)
    for tx in range(16, 33, 3):
        c.px(tx, 12, crm[5])
        c.px(tx, 13, yel[4])
    for tx in range(17, 32, 3):
        c.px(tx, 19, crm[6])
        c.px(tx, 20, yel[4])
    # Trigger hairs inside center crimson maw
    for hx, hy in ((21, 17), (24, 16), (27, 17)):
        c.px(hx, hy, pnk[5])

    # Left trap teeth
    for tx in range(6, 17, 2):
        c.px(tx, 9, crm[5])
        c.px(tx + 1, 15, yel[4])
    # Right trap teeth
    for tx in range(31, 43, 2):
        c.px(tx, 8, crm[5])
        c.px(tx, 15, yel[4])

    # Moss highlights at base
    for mx, my in ((13, 26), (34, 26), (20, 27), (28, 27)):
        c.px(mx, my, mos[4])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w02-msh-sun (2x2 = 32x32, Class B)
# 이슬 맺힌 거대 끈끈이주걱 — Rosette of red-tipped sticky tentacles with amber dewdrop beads.
# ---------------------------------------------------------------------------
def make_msh_sun() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    sol = R["soil"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]

    # Damp peat & emerald sphagnum cushion base
    c.ellipse(16.0, 21.0, 12.5, 7.2, sol[1])
    c.foliage_lobe(16.0, 20.5, 11.5, 6.5, mos, seed=1.9)
    c.foliage_lobe(15.5, 20.0, 9.5, 5.2, fol, seed=3.2)

    # Radiating spoon-shaped Drosera paddles (10 paddles in 2 tiers)
    dew_tips: list[tuple[int, int, bool]] = []
    outer_angles = [0, 36, 72, 108, 144, 180, 216, 252, 288, 324]
    for idx, deg in enumerate(outer_angles):
        rad = math.radians(deg)
        r_len = 10.5 if idx % 2 == 0 else 8.8
        px_end = 16.0 + math.cos(rad) * r_len
        py_end = 18.5 + math.sin(rad) * (r_len * 0.65)
        # Green petiole stalk
        c.line(16, 18, int(round(px_end * 0.7 + 16 * 0.3)), int(round(py_end * 0.7 + 18.5 * 0.3)), grn[3])
        # Crimson glandular spoon head
        c.ellipse(px_end, py_end, 2.6, 1.9, mpl[2])
        c.ellipse(px_end - 0.2, py_end - 0.2, 1.9, 1.3, red[3])
        # Radiating sticky red hair tentacles around spoon head
        for h_off in (-35, 0, 35):
            hrad = math.radians(deg + h_off)
            tx = int(round(px_end + math.cos(hrad) * 3.0))
            ty = int(round(py_end + math.sin(hrad) * 2.1))
            c.line(int(round(px_end)), int(round(py_end)), tx, ty, red[3])
            dew_tips.append((tx, ty, h_off == 0))

    # Central coiled young circinate shoots & budding flower stalk
    c.ellipse(16.0, 17.5, 3.2, 2.2, grn[3])
    c.ellipse(15.8, 17.2, 2.0, 1.3, red[3])
    # Coiled fiddlehead scape rising up-left
    c.vline(15, 7, 16, grn[3])
    c.vline(16, 8, 16, fol[2])
    c.ellipse(13.8, 7.2, 2.2, 1.8, grn[4])
    c.px(13, 7, red[4])

    c.outline(fol[0])
    c.shadow_under(16.5, 27.5, 12.0, 2.5, fol[0])

    # Translucent glistening amber & pearl dewdrop beads AFTER outline
    for tx, ty, is_prime in dew_tips:
        if 1 <= tx < 31 and 1 <= ty < 30:
            c.px(tx, ty, yel[5] if is_prime else org[4])
            if is_prime and tx - 1 >= 1:
                c.px(tx, max(1, ty - 1), whi[6])
    for cx_d, cy_d in ((15, 16), (17, 17), (14, 18), (18, 19)):
        c.px(cx_d, cy_d, org[5])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w02-msh-gnt (3x4 = 48x64, Class A)
# 거대 태고 포자 우산버섯 — Towering giant mushroom with pale stalk & spotted teal-emerald cap.
# ---------------------------------------------------------------------------
def make_msh_gnt() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    fol = R["foliage"]
    tel = R["teal"]
    mos = R["moss"]
    grn = R["green"]
    crm = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]
    gls = R["glass"]

    # Mossy mycelium mound & fern tufts at base (y=47..60)
    c.foliage_lobe(24.0, 55.0, 15.5, 5.2, fol, seed=0.6)
    c.foliage_lobe(15.0, 54.5, 8.5, 4.0, mos, seed=2.0)
    c.foliage_lobe(33.0, 55.0, 8.5, 4.0, grn, seed=3.1)
    c.fern_sprig(12, 54, 195, 8, 0.5, fol)
    c.fern_sprig(36, 54, -15, 8, 0.5, fol)

    # Thick sculpted fluted cream stalk (y=24..55) curving gently
    for y in range(24, 56):
        t = (y - 24) / 31.0
        cx_s = 23.5 + 1.4 * math.sin(t * math.pi)
        hw = 4.6 + 3.4 * (t ** 1.6)
        x0 = int(round(cx_s - hw))
        x1 = int(round(cx_s + hw))
        for x in range(x0, x1 + 1):
            nx = (x - cx_s) / max(1.0, hw)
            if nx < -0.55:
                col = crm[4]
            elif nx < -0.1:
                col = crm[5]
            elif nx < 0.3:
                col = crm[3]
            elif nx < 0.68:
                col = kin[2]
            else:
                col = crm[1]
            # Vertical fibrous fluting ribs
            if (x - x0) % 3 == 0 and -0.4 < nx < 0.5:
                col = crm[2] if nx > 0 else crm[6]
            c.px(x, y, col)

    # Tattered hanging skirt / annulus ring around upper stalk (y=30..35)
    for dx in range(-7, 8):
        drop = 2 + int(abs(math.sin(dx * 1.3)) * 2.5)
        sx = 24 + dx
        c.vline(sx, 30, 30 + drop, crm[4] if dx < 0 else (crm[3] if dx < 3 else crm[1]))
        c.px(sx, 30 + drop, kin[1])

    # Companion baby teal toadstools at base (left & right)
    # Left mini mushroom
    c.rect(12, 49, 14, 54, crm[4])
    c.vline(14, 49, 54, crm[2])
    c.ellipse(13.0, 47.5, 4.8, 2.8, fol[3])
    c.ellipse(12.6, 46.8, 3.6, 1.9, tel[4])
    # Right mini mushroom
    c.rect(33, 50, 35, 55, crm[3])
    c.ellipse(34.2, 48.8, 4.2, 2.5, fol[2])
    c.ellipse(33.8, 48.2, 3.0, 1.7, tel[3])

    # Underside gill chamber beneath giant cap (y=21..28, x=6..41)
    c.ellipse(24.0, 24.5, 17.8, 5.2, fol[0])
    c.ellipse(24.0, 24.5, 16.5, 4.4, crm[1])
    for gx in range(9, 40, 2):
        c.line(24, 24, gx, 27 if 14 <= gx <= 34 else 25, crm[3] if gx < 25 else kin[1])

    # Massive undulating teal-emerald dome cap (y=4..26, x=4..43)
    for y in range(4, 26):
        ty = (y - 16.0) / 11.5
        if ty < -1.05:
            continue
        # Dome profile: rounder crown, flared wavy skirt rim
        if y <= 17:
            span = math.sqrt(max(0.0, 1.0 - ((y - 17.5) / 13.5) ** 2)) * 18.8
        else:
            span = 18.8 + (y - 17) * 0.45 - ((y - 21) ** 2) * 0.22
        x0 = int(round(24.0 - span))
        x1 = int(round(24.0 + span))
        for x in range(x0, x1 + 1):
            # Scalloped wavy front margin along bottom of cap
            wave = int(round(1.3 * math.sin(x * 0.48) + 0.7 * math.cos(x * 0.85)))
            if y > 23 + wave:
                continue
            nx = (x - 24.0) / max(1.0, span)
            ny = (y - 14.5) / 11.0
            lit = -0.52 * nx - 0.62 * ny
            if lit > 0.42:
                col = tel[4]
            elif lit > 0.16:
                col = fol[4]
            elif lit > -0.10:
                col = tel[2]
            elif lit > -0.36:
                col = fol[2]
            else:
                col = fol[1]
            # Subtle radial striation near scalloped cap margin
            if y >= 20 + wave and x % 3 == 0:
                col = fol[1] if lit < 0 else tel[3]
            c.px(x, y, col)

    c.outline(fol[0])
    c.shadow_under(25.0, 59.0, 18.0, 3.2, fol[0])

    # Raised spotted warts on giant cap + baby caps + drifting glowing spore motes AFTER outline
    cap_spots = [
        (17, 8, 2), (23, 7, 2), (12, 12, 2), (20, 13, 3), (29, 11, 2),
        (34, 15, 2), (9, 17, 2), (16, 19, 2), (26, 18, 2), (37, 19, 1), (24, 11, 1),
    ]
    for sx, sy, sr in cap_spots:
        if sr >= 2:
            c.rect(sx, sy, sx + sr - 1, sy + 1, tel[5])
            c.px(sx, sy, crm[6])
            c.px(sx + sr - 1, sy + 1, gls[5])
        else:
            c.px(sx, sy, crm[5])
    # Baby cap spots
    for bx, by in ((11, 47), (14, 47), (33, 48), (35, 49)):
        c.px(bx, by, crm[5])
    # Drifting luminescent spore motes beneath gills
    for mx, my, mc in ((8, 31, tel[5]), (12, 36, yel[5]), (36, 32, tel[5]), (39, 38, gls[6]), (16, 41, tel[4])):
        c.px(mx, my, mc)
    return c


# ---------------------------------------------------------------------------
# 6. ph-w02-msh-clt (2x2 = 32x32, Class B)
# 발광 청록 버섯 군락 — Tight cluster of bioluminescent cyan-teal mushrooms on dark bark.
# ---------------------------------------------------------------------------
def make_msh_clt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    mos = R["moss"]
    fol = R["foliage"]
    tel = R["teal"]
    gls = R["glass"]
    cwh = R["coolwhite"]

    # Chunk of gnarled dark prehistoric bark & moss bed (y=18..28, x=4..27)
    c.polygon([(4, 24), (8, 19), (23, 18), (28, 23), (26, 28), (6, 28)], dwd[2])
    c.polygon([(5, 24), (9, 20), (22, 19), (25, 23), (7, 26)], wod[2])
    for bx in range(7, 25, 3):
        c.line(bx, 21, bx - 1, 26, dwd[1])
    c.foliage_lobe(9.0, 25.0, 4.5, 2.5, mos, seed=1.0)
    c.foliage_lobe(23.0, 25.5, 4.5, 2.5, fol, seed=2.2)

    # Slender curving fungal stems rising from bark (drawn before outline)
    stems = [
        ((15, 22), (14, 10)),
        ((16, 22), (15, 10)),
        ((13, 23), (8, 15)),
        ((18, 22), (22, 13)),
        ((17, 24), (17, 17)),
        ((11, 24), (11, 19)),
    ]
    for (x0, y0), (x1, y1) in stems:
        c.line(x0, y0, x1, y1, tel[2])

    # Bell-cap mushroom silhouettes + bark shelf brackets
    caps = [
        (14.5, 8.5, 5.4, 3.6),   # tall center hero bell cap
        (8.0, 14.0, 4.4, 3.0),   # left leaning cap
        (22.5, 12.2, 4.6, 3.1),  # right leaning cap
        (17.2, 16.5, 3.6, 2.4),  # mid-front cap
        (11.0, 18.8, 3.0, 2.0),  # lower-left bud
    ]
    for cx_m, cy_m, rx_m, ry_m in caps:
        c.ellipse(cx_m, cy_m, rx_m, ry_m, tel[2])
    # Side shelf brackets on right bark face
    c.ellipse(24.5, 21.0, 3.5, 1.6, tel[2])
    c.ellipse(23.5, 23.2, 2.8, 1.3, tel[1])

    # Outline silhouette first!
    c.outline(dwd[0])
    c.shadow_under(16.5, 28.5, 12.5, 2.2, fol[0])

    # NOW paint vibrant glowing bioluminescent cyan-teal cores, gill rims & spore pips AFTER outlining!
    for cx_m, cy_m, rx_m, ry_m in caps:
        c.ellipse(cx_m - 0.2, cy_m - 0.3, rx_m * 0.80, ry_m * 0.72, tel[4])
        c.ellipse(cx_m - 0.4, cy_m - 0.6, rx_m * 0.55, ry_m * 0.48, gls[5])
        c.ellipse(cx_m - 0.6, cy_m - 0.8, max(1.1, rx_m * 0.30), max(0.9, ry_m * 0.28), gls[6])
        c.px(int(round(cx_m - rx_m * 0.25)), int(round(cy_m - ry_m * 0.35)), cwh[5])
        # Glowing underside gill rim
        gx0 = int(round(cx_m - rx_m + 1))
        gx1 = int(round(cx_m + rx_m - 1))
        gy = int(round(cy_m + ry_m - 1))
        for gx in range(gx0, gx1 + 1, 2):
            c.px(gx, gy, gls[6])

    # Shelf bracket glow rims
    c.hline(22, 27, 21, tel[5])
    c.hline(23, 26, 20, gls[6])
    c.hline(21, 25, 23, tel[4])

    # Stem inner glow veins & floating bioluminescent spore sparks
    c.line(15, 21, 14, 12, tel[5])
    c.line(12, 22, 9, 16, tel[4])
    c.line(18, 21, 22, 15, tel[4])
    for sx, sy, sc in ((5, 10, gls[6]), (19, 6, gls[6]), (27, 9, tel[5]), (26, 16, gls[5]), (6, 19, tel[5])):
        c.px(sx, sy, sc)
    return c


# ---------------------------------------------------------------------------
# 7. ph-w02-msh-puf (2x2 = 32x32, Class B)
# 거대 황금 포자 주머니버섯 — Bulbous cracked ochre puffball fungi venting pale spore puffs.
# ---------------------------------------------------------------------------
def make_msh_puf() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    mos = R["moss"]
    sol = R["soil"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    rft = R["rooftile"]
    crm = R["cream"]
    dwd = R["darkwood"]

    # Mossy forest soil & earthstar basal rays
    c.foliage_lobe(16.0, 23.5, 12.5, 5.0, fol, seed=1.5)
    c.foliage_lobe(9.5, 24.0, 6.5, 3.2, mos, seed=2.8)
    c.foliage_lobe(22.5, 24.0, 6.5, 3.2, mos, seed=0.4)
    # Curled leathery earthstar exoperidium rays around base
    for px_r, py_r in ((5, 23), (11, 27), (19, 27), (26, 24)):
        c.polygon([(16, 22), (px_r, py_r), (px_r + 3, py_r - 1)], cha[3])

    def draw_puffball(cx: float, cy: float, rx: float, ry: float) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    lit = -0.55 * dx - 0.60 * dy
                    if lit > 0.38:
                        col = rft[6]
                    elif lit > 0.12:
                        col = org[4]
                    elif lit > -0.15:
                        col = rft[4]
                    elif lit > -0.40:
                        col = cha[3]
                    else:
                        col = cha[2]
                    # Polygonal cracked warty crust network
                    if (x * 3 + y * 5) % 7 == 0 and dx * dx + dy * dy < 0.78:
                        col = cha[1] if lit < 0.1 else yel[5]
                    c.px(x, y, col)
        # Ragged apical spore crater (ostiole)
        c.ellipse(cx, cy - ry * 0.45, max(1.6, rx * 0.36), max(1.1, ry * 0.24), cha[1])
        c.ellipse(cx, cy - ry * 0.45, max(1.0, rx * 0.22), max(0.8, ry * 0.15), dwd[0])

    # Back-right medium puffball
    draw_puffball(21.5, 17.5, 5.8, 5.0)
    # Main front-left bulbous hero puffball
    draw_puffball(12.5, 19.0, 7.2, 6.2)
    # Small front-right young puffball
    draw_puffball(21.0, 23.0, 4.0, 3.2)

    c.outline(sol[0])
    c.shadow_under(16.5, 28.5, 12.5, 2.4, fol[0])

    # Soft golden-cream spore puffs venting upward from craters AFTER outline
    spore_dots = [
        (12, 12, org[5]), (13, 11, yel[5]), (11, 10, yel[5]), (13, 9, crm[6]),
        (10, 8, yel[4]), (14, 7, crm[5]), (12, 6, yel[5]),
        (21, 12, org[5]), (22, 10, yel[5]), (20, 9, crm[5]), (23, 8, yel[4]),
        (21, 20, org[5]), (22, 19, yel[5]),
    ]
    for sx, sy, sc in spore_dots:
        c.px(sx, sy, sc)
    return c


# ---------------------------------------------------------------------------
# 8. ph-w02-msh-red (2x2 = 32x32, Class B)
# 진홍 반점 맹독 버섯 무리 — Bright red-and-cream spotted giant toadstools amid dark moss.
# ---------------------------------------------------------------------------
def make_msh_red() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    red = R["red"]
    mpl = R["maple"]
    crm = R["cream"]
    kin = R["kinari"]

    # Rich multi-lobed dark emerald moss & fern bed
    c.foliage_lobe(16.0, 25.0, 12.5, 4.5, fol, seed=0.3)
    c.foliage_lobe(9.0, 25.5, 6.5, 3.2, grn, seed=1.8)
    c.foliage_lobe(23.0, 25.5, 6.5, 3.2, mos, seed=2.9)
    c.fern_sprig(7, 25, 200, 5, 0.4, fol)
    c.fern_sprig(25, 25, -20, 5, 0.4, fol)

    def draw_toadstool(cx: int, stem_top: int, stem_bot: int, sw: int, cap_rx: float, cap_ry: float) -> None:
        # Bulbous volva base + pale stalk
        c.ellipse(cx, stem_bot - 1.0, sw + 1.2, 2.0, crm[3])
        for y in range(stem_top, stem_bot + 1):
            for x in range(cx - sw, cx + sw + 1):
                col = crm[5] if x < cx else (crm[3] if x == cx else kin[2])
                c.px(x, y, col)
        # Shaded gill underside
        c.ellipse(cx, stem_top + 0.5, cap_rx - 0.5, 1.8, kin[1])
        # Scarlet-crimson cap dome
        cy = stem_top - cap_ry * 0.45
        for y in range(int(cy - cap_ry - 1), int(stem_top + 2)):
            for x in range(int(cx - cap_rx - 1), int(cx + cap_rx + 2)):
                dx = (x - cx) / cap_rx
                dy = (y - cy) / cap_ry
                if dx * dx + dy * dy <= 1.0 and y <= stem_top + 1:
                    lit = -0.55 * dx - 0.62 * dy
                    if lit > 0.36:
                        col = red[4]
                    elif lit > 0.08:
                        col = red[3]
                    elif lit > -0.22:
                        col = red[2]
                    else:
                        col = mpl[2]
                    c.px(x, y, col)

    # 1) Tall hero crimson toadstool center-left
    draw_toadstool(12, 13, 25, 2, 7.6, 5.2)
    # 2) Medium toadstool right
    draw_toadstool(22, 17, 26, 2, 5.6, 4.0)
    # 3) Young button toadstool front-center
    draw_toadstool(17, 22, 27, 1, 3.6, 2.8)
    # 4) Tiny sprout lower-left
    draw_toadstool(6, 23, 26, 1, 2.4, 1.8)

    c.outline(fol[0])
    c.shadow_under(16.5, 28.8, 12.5, 2.2, fol[0])

    # Crisp cream-ivory Amanita warts AFTER outline
    spots_2px = [(9, 9), (13, 8), (11, 11), (15, 11), (20, 14), (24, 15)]
    for sx, sy in spots_2px:
        c.px(sx, sy, crm[6])
        c.px(sx + 1, sy, crm[4])
    spots_1px = [(7, 11), (17, 10), (9, 13), (14, 13), (19, 16), (23, 17), (26, 16), (16, 20), (18, 21), (6, 22)]
    for sx, sy in spots_1px:
        c.px(sx, sy, crm[5])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w02-msh-shf (2x3 = 32x48, Class A)
# 고목 선반버섯 기둥 — Mossy stump layered with overlapping orange-and-cream bracket fungi.
# ---------------------------------------------------------------------------
def make_msh_shf() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fol = R["foliage"]
    mos = R["moss"]
    grn = R["green"]
    org = R["orange"]
    rft = R["rooftile"]
    crm = R["cream"]
    yel = R["yellow"]

    # Flared mossy stump roots & jungle floor ferns (y=36..45)
    c.foliage_lobe(16.0, 42.0, 12.0, 4.0, fol, seed=0.9)
    c.polygon([(5, 44), (9, 36), (23, 36), (27, 44)], dwd[2])

    # Tall fissured ancient wood column (x=9..23, y=7..42)
    for y in range(8, 43):
         flare = max(0, (y - 33) // 2)
         x0 = 9 - flare
         x1 = 22 + flare
         for x in range(x0, x1 + 1):
             nx = (x - 15.5) / 7.5
             if nx < -0.45:
                 col = wod[4]
             elif nx < 0.05:
                 col = wod[3]
             elif nx < 0.45:
                 col = wod[2]
             else:
                 col = dwd[2]
             # Vertical bark crevices
             if (x * 7 + y // 3) % 5 == 0:
                 col = dwd[1] if nx > -0.2 else wod[2]
             c.px(x, y, col)

    # Top cut cross-section in 3/4 view showing concentric heartwood rings & hollow split
    c.ellipse(15.5, 8.0, 6.8, 3.0, wod[2])
    c.ellipse(15.5, 7.8, 5.8, 2.4, ced[4])
    c.ellipse(15.5, 7.8, 4.0, 1.6, wod[3])
    c.ellipse(15.5, 7.8, 2.2, 0.9, dwd[1])

    # Emerald moss cushions draped down upper-left & base of stump
    c.foliage_lobe(10.5, 10.5, 3.5, 2.8, mos, seed=1.4)
    c.foliage_lobe(20.5, 39.5, 4.8, 2.8, grn, seed=2.6)
    c.foliage_lobe(10.0, 41.0, 4.5, 2.5, mos, seed=3.5)

    def draw_bracket(cx: float, cy: float, rx: float, ry: float) -> None:
        # Dark pore underside shelf shadow
        c.ellipse(cx, cy + 1.1, rx, ry, dwd[1])
        # Pale cream outer growth margin
        c.ellipse(cx, cy, rx, ry, crm[5])
        # Banded golden-orange & terracotta polypore zones
        c.ellipse(cx, cy - 0.2, rx * 0.84, ry * 0.80, yel[4])
        c.ellipse(cx, cy - 0.3, rx * 0.68, ry * 0.66, org[4])
        c.ellipse(cx, cy - 0.4, rx * 0.46, ry * 0.48, rft[3])

    # Spiral cascade of 8 overlapping fan-shaped polypore shelf brackets!
    brackets = [
        (21.5, 13.0, 5.5, 2.3),  # top-right fan
        (10.0, 16.5, 5.8, 2.4),  # upper-left fan
        (17.5, 19.5, 5.2, 2.2),  # upper-center fan
        (22.5, 23.5, 6.0, 2.5),  # mid-right wide fan
        (9.5, 26.5, 6.2, 2.5),   # mid-left wide fan
        (16.5, 29.5, 5.6, 2.3),  # mid-front fan
        (21.5, 33.5, 5.4, 2.2),  # lower-right fan
        (11.0, 35.5, 5.0, 2.1),  # lower-left fan
    ]
    for bx, by, brx, bry in brackets:
        draw_bracket(bx, by, brx, bry)

    c.outline(dwd[0])
    c.shadow_under(16.5, 45.0, 12.5, 2.2, fol[0])

    # Crisp cream scalloped rim accents on hero brackets AFTER outline
    for hx0, hx1, hy in ((5, 13, 27), (18, 26, 24), (12, 20, 30), (6, 13, 17)):
        c.hline(hx0, hx1, hy, crm[5])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w02-msh-flw (3x2 = 48x32, Class B)
# 거대 태고 목련 원시꽃 덤불 — Early Cretaceous magnolia shrub with creamy-pink cup blossoms.
# ---------------------------------------------------------------------------
def make_msh_flw() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    wod = R["wood"]
    dwd = R["darkwood"]
    pnk = R["pink"]
    kin = R["kinari"]
    crm = R["cream"]
    org = R["orange"]
    yel = R["yellow"]

    # Gnarled woody lower twigs peeking beneath shrub
    c.line(18, 27, 22, 21, wod[2])
    c.line(29, 27, 25, 21, dwd[2])

    # Multi-lobed clustered glossy foliage (7 overlapping irregular lobes + individual pointed leaves!)
    c.foliage_lobe(14.0, 20.5, 9.5, 6.5, fol, seed=0.5)
    c.foliage_lobe(34.0, 20.5, 9.5, 6.5, fol, seed=1.7)
    c.foliage_lobe(24.0, 14.5, 11.0, 7.0, fol, seed=2.9)
    c.foliage_lobe(11.0, 15.5, 7.5, 5.5, grn, seed=3.8)
    c.foliage_lobe(36.0, 15.5, 7.5, 5.5, mid, seed=4.6)
    c.foliage_lobe(20.5, 21.5, 8.5, 5.8, grn, seed=5.2)
    c.foliage_lobe(28.5, 21.5, 8.5, 5.8, fol, seed=6.1)

    # Individual protruding leathery magnolia leaves breaking up silhouette
    leaves = [
        (9, 19, 2, 17, 2.2), (10, 23, 4, 26, 2.2),
        (39, 19, 45, 17, 2.2), (38, 23, 43, 26, 2.2),
        (19, 10, 14, 5, 2.2), (29, 10, 34, 5, 2.2),
        (23, 24, 19, 28, 2.0), (26, 24, 30, 28, 2.0),
    ]
    for x0, y0, x1, y1, hw in leaves:
        c.pointed_leaf(x0, y0, x1, y1, hw, fol[0], fol[3], grn[5])

    # Deep inter-lobe botanical crevices
    c.line(16, 17, 20, 20, fol[0])
    c.line(31, 17, 27, 20, fol[0])
    c.line(23, 14, 24, 18, fol[1])

    def draw_magnolia(cx: int, cy: int, scale: float) -> None:
        rx = int(round(4.5 * scale))
        ry = int(round(3.2 * scale))
        # Outer tepals (rosy pink base cupping upward)
        c.ellipse(cx - rx * 0.45, cy, rx * 0.65, ry * 0.85, pnk[3])
        c.ellipse(cx + rx * 0.45, cy, rx * 0.65, ry * 0.85, pnk[2])
        c.ellipse(cx, cy - ry * 0.45, rx * 0.75, ry * 0.70, kin[4])
        # Inner creamy-ivory cup petals
        c.ellipse(cx - rx * 0.25, cy - 0.3, rx * 0.55, ry * 0.65, crm[5])
        c.ellipse(cx + rx * 0.25, cy - 0.2, rx * 0.55, ry * 0.65, kin[4])
        c.ellipse(cx, cy + ry * 0.35, rx * 0.72, ry * 0.55, pnk[4])
        c.hline(cx - int(rx * 0.5), cx + int(rx * 0.5), cy + int(ry * 0.55), crm[6])
        # Prehistoric spiral golden-orange stamen/carpel cone in center
        c.ellipse(cx, cy - 0.3, max(1.2, rx * 0.32), max(1.1, ry * 0.40), org[3])
        c.px(cx, cy - 1, yel[5])
        c.px(cx, cy, org[5])

    # 4 oversized Early Cretaceous magnolia blossoms + 1 unopened pink bud
    draw_magnolia(23, 12, 1.15)  # upper-center crown flower
    draw_magnolia(12, 16, 0.95)  # left blossom
    draw_magnolia(35, 16, 0.95)  # right blossom
    draw_magnolia(25, 21, 0.88)  # lower-front blossom
    # Unopened pink magnolia bud upper-right
    c.ellipse(29.5, 8.5, 1.8, 2.6, pnk[3])
    c.px(29, 7, crm[5])

    c.outline(fol[0])
    c.shadow_under(24.5, 28.2, 19.5, 2.8, fol[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w02-msh-raf", 3, 2, "Class B", make_msh_raf),
    ("ph-w02-msh-ptc", 2, 3, "Class A", make_msh_ptc),
    ("ph-w02-msh-fly", 3, 2, "Class B", make_msh_fly),
    ("ph-w02-msh-sun", 2, 2, "Class B", make_msh_sun),
    ("ph-w02-msh-gnt", 3, 4, "Class A", make_msh_gnt),
    ("ph-w02-msh-clt", 2, 2, "Class B", make_msh_clt),
    ("ph-w02-msh-puf", 2, 2, "Class B", make_msh_puf),
    ("ph-w02-msh-red", 2, 2, "Class B", make_msh_red),
    ("ph-w02-msh-shf", 2, 3, "Class A", make_msh_shf),
    ("ph-w02-msh-flw", 3, 2, "Class B", make_msh_flw),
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
            raise ValueError(f"{name}: pure #000000 pixel!")
        if rgb in allowed_rgbs:
            continue
        raise ValueError(f"{name}: off-palette RGB {rgb}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly separated 1x inset QA sheet."""
    cols, rows = 5, 2
    cell_w, cell_h = 340, 380
    stage_area_h = 280
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 24, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH02 Jurassic Flora & Jungle - Batch ph02_b03 Carnivorous Plants, Rafflesia & Giant Fungi (4x QA | prehistoric.json)",
        fill=(228, 238, 234, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(26, 34, 38, 255), outline=(54, 72, 76, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (stage_area_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 48, 52, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(46, 58, 62, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(62, 78, 84, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(62, 78, 84, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(82, 106, 112, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap = not (box1[2] < box4[0] or box4[2] < box1[0] or box1[3] < box4[1] or box4[3] < box1[1])
        if overlap:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x sprite box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 46, 50, 255), outline=(88, 112, 118, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 42), f"{idx + 1}. {short_id}", fill=(235, 244, 240, 255))
        draw.text((x0 + 12, y0 + cell_h - 24), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(152, 176, 172, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
