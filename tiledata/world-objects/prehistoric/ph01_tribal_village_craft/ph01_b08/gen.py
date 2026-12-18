#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH01 batch ph01_b08.

Slug: ph01_tribal_village_craft / Batch: ph01_b08
Title: 강가 원시 어로·작살·어망·통나무배 부두 소품 (10)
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
BATCH_KEY = "ph01_b08"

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
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to prehistoric.json RGBA tuples."""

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
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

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

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: RGBA,
        steps: int = 96,
    ) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if self.buf[y, x, 3] == 0:
                    dx = (x - cx) / max(rx, 0.1)
                    dy = (y - cy) / max(ry, 0.1)
                    if dx * dx + dy * dy <= 1.0:
                        self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w01-fsh-trp (2x2 = 32x32, Class B)
# Woven conical bamboo fish trap lashed with vine rings resting on damp pebbles.
# ---------------------------------------------------------------------------
def make_fsh_trp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wod = R["wood"]
    strw = R["straw"]
    yel = R["yellow"]
    stn = R["stone"]
    mos = R["moss"]
    asp = R["asphalt"]
    til = R["tile"]

    # Ground shadow & damp river pebbles bed
    c.shadow_ellipse(16.5, 24.5, 13.5, 5.2, asp[0])
    for sx, sy, rx, ry, sc in (
        (6, 25, 3.0, 1.8, stn[2]),
        (12, 27, 3.2, 1.8, stn[3]),
        (19, 26, 3.5, 1.9, stn[2]),
        (25, 23, 2.8, 1.6, stn[3]),
    ):
        c.ellipse(sx, sy, rx + 0.6, ry + 0.5, R["kuro"][0])
        c.ellipse(sx, sy - 0.2, rx, ry, sc)
        c.px(int(sx - 1), int(sy - 1), stn[4])
    # Wet riverside moss tufts
    c.ellipse(15.5, 26.5, 2.2, 1.1, mos[2])
    c.px(15, 26, mos[4])

    # Conical Woven Bamboo Fish Trap tapering from front-left mouth (9,18) to back-right tail (27,12)
    cone_out = [(8, 11), (26, 9), (29, 13), (12, 25)]
    c.polygon(cone_out, dw[0])
    cone_mid = [(9, 12), (26, 10), (28, 13), (12, 24)]
    c.polygon(cone_mid, strw[2])
    # Sunlit upper bamboo splint slats
    cone_top = [(9, 12), (26, 10), (27, 11), (10, 17)]
    c.polygon(cone_top, yel[3])
    # Longitudinal bamboo rib lines converging to bound tail tip
    for wy in (13, 15, 18, 21, 23):
        col_r = yel[4] if wy <= 16 else strw[3]
        c.line(10, wy, 27, 12, col_r)
    # Cross-weave bamboo checker dots
    for cx_w in range(13, 25, 3):
        for cy_w in range(11, 22, 2):
            if c.buf[cy_w, cx_w, 3] == 255 and tuple(c.buf[cy_w, cx_w]) != dw[0]:
                c.px(cx_w, cy_w, strw[1] if (cx_w + cy_w) % 2 == 0 else yel[4])

    # Three lashed dark-vine hoop rings binding the conical trap
    for hx, hy, rx_h, ry_h in ((15.5, 16.5, 2.6, 5.2), (21.0, 14.2, 2.0, 3.8), (26.5, 11.8, 1.5, 2.2)):
        c.ellipse_ring(hx, hy, rx_h, ry_h, wod[1], steps=36)
        c.ellipse_ring(hx - 0.5, hy, rx_h, ry_h, strw[4], steps=28)
    # Tied vine tail knot at x=28..29, y=11..13
    c.rect(27, 11, 29, 13, wod[1])
    c.px(28, 11, strw[4])

    # Wide Front-Left Funnel Entrance Mouth (cx=9.0, cy=18.2, rx=4.6, ry=6.5)
    c.ellipse(9.0, 18.2, 4.8, 6.6, dw[0])
    c.ellipse(9.0, 18.2, 3.9, 5.6, strw[4])
    c.ellipse(9.4, 18.2, 3.0, 4.5, dw[1])  # recessed dark funnel throat
    # Inward-pointing bamboo funnel spikes (preventing fish from escaping)
    for ay in (15, 17, 19, 21):
        c.line(6, ay, 10, 18, strw[3])
    # Glimpse of silver-blue caught fish inside trap throat!
    c.hline(9, 11, 18, til[5])
    c.px(10, 17, R["white"][5])

    return c


# ---------------------------------------------------------------------------
# 2. ph-w01-fsh-rck (3x3 = 48x48, Class A)
# Slanted cedar poles draped with wide knotted fiber fishing nets and gourd floats.
# ---------------------------------------------------------------------------
def make_fsh_rck() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    org = R["orange"]
    rof = R["rooftile"]
    stn = R["stone"]
    asp = R["asphalt"]
    crm = R["cream"]

    # Ground contact shadows for A-frame legs & draped net skirt
    c.shadow_ellipse(24.0, 42.0, 20.0, 3.8, asp[0])
    c.shadow_ellipse(13.0, 36.0, 4.0, 1.8, asp[0])
    c.shadow_ellipse(35.0, 36.0, 4.0, 1.8, asp[0])

    # Back slanted A-frame cedar legs (receding up-back for 3/4 depth)
    c.line(13, 36, 9, 8, dw[1])
    c.line(14, 36, 10, 8, wod[3])
    c.line(35, 36, 39, 8, dw[1])
    c.line(34, 36, 38, 8, wod[3])
    # Back net fold hanging behind ridge pole (x=12..36, y=12..34)
    for y in range(13, 34):
        for x in range(13, 36):
            if (x + y) % 3 == 0:
                c.px(x, y, strw[1])

    # Front slanted A-frame cedar poles (left x=5..10, right x=38..42, y=7..43)
    for lx_bot, lx_top in ((6, 9), (41, 38)):
        c.line(lx_bot - 1, 43, lx_top - 1, 7, dw[0])
        c.line(lx_bot, 43, lx_top, 7, ced[4])
        c.line(lx_bot + 1, 43, lx_top + 1, 7, wod[3])
    # Lower horizontal stretcher pole (x=8..40, y=31..32)
    c.hline(8, 40, 31, dw[0])
    c.hline(8, 40, 32, ced[3])

    # Heavy Top Horizontal Ridge Pole (x=5..42, y=9..12)
    c.rect(5, 9, 42, 12, dw[0])
    c.hline(6, 41, 10, ced[5])
    c.hline(6, 41, 11, ced[3])
    # Corner vine lashings
    for kx in (8, 37):
        c.rect(kx, 9, kx + 3, 12, strw[4])
        c.px(kx + 1, 10, strw[5])

    # --- Wide Knotted Fiber Fishing Net Draped Over Ridge Pole (x=12..35, y=10..39) ---
    # Scalloped bottom hem curve
    for x in range(12, 36):
        sag = int(round(2.0 * math.sin((x - 12) * math.pi / 12.0)))
        y_bot = 37 + max(0, sag)
        # Draw top cap over pole
        c.vline(x, 10, 12, strw[4] if x % 2 == 0 else strw[3])
        # Crisscross diamond fiber mesh lines + knot highlights
        for y in range(13, y_bot + 1):
            d1 = (x + y) % 4 == 0
            d2 = (x - y) % 4 == 0
            if d1 and d2:
                c.px(x, y, crm[5])  # bright fiber knot
            elif d1 or d2:
                c.px(x, y, strw[3] if y < 28 else strw[2])
        # Braided bottom lead-line rope
        c.px(x, y_bot, dw[0])
        c.px(x, y_bot - 1, strw[4])

    # Row of 5 Golden Dried Gourd Floats tied along top ridge of net (y=9..13)
    for gx in (14, 19, 24, 29, 34):
        c.ellipse(gx, 11.5, 2.2, 2.5, dw[0])
        c.ellipse(gx, 11.5, 1.5, 1.8, rof[4])
        c.px(gx - 1, 11, org[5])
        c.px(gx, 9, wod[2])  # gourd stem

    # Bored grey river-stone sinker weights along bottom hem of net
    for sx in (13, 18, 24, 30, 35):
        c.rect(sx - 1, 38, sx + 1, 40, R["kuro"][0])
        c.px(sx, 39, stn[4])

    # Spare coiled net twine & spare gourd float at left base (x=9..15, y=39..43)
    c.ellipse(12.5, 41.5, 3.5, 1.8, dw[0])
    c.ellipse(12.5, 41.2, 2.6, 1.2, strw[4])
    c.ellipse(16.5, 42.0, 1.8, 1.5, org[4])
    c.px(16, 41, org[5])

    return c


# ---------------------------------------------------------------------------
# 3. ph-w01-fsh-hrp (2x3 = 32x48, Class A)
# Crossed riverside stakes holding barbed bone harpoons and carved wooden canoe paddles.
# ---------------------------------------------------------------------------
def make_fsh_hrp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    crm = R["cream"]
    red = R["red"]
    tel = R["teal"]
    stn = R["stone"]
    strw = R["straw"]
    asp = R["asphalt"]

    # Ground contact shadow & river-cobble anchor ring
    c.shadow_ellipse(16.5, 43.0, 13.0, 3.8, asp[0])
    for sx, sy in ((7, 42), (12, 44), (20, 44), (25, 42)):
        c.ellipse(sx, sy, 3.2, 2.0, R["kuro"][0])
        c.ellipse(sx, sy - 0.3, 2.4, 1.3, stn[3])
        c.px(sx - 1, sy - 1, stn[5])

    # Driven Riverside Stake Frame (X-crossed stakes + notched horizontal crossbar y=21..24)
    c.line(5, 41, 14, 15, dw[0])
    c.line(6, 41, 15, 15, wod[3])
    c.line(26, 41, 17, 15, dw[0])
    c.line(25, 41, 16, 15, wod[3])
    # Horizontal notched rest rail (x=4..27, y=22..25)
    c.rect(4, 22, 27, 25, dw[0])
    c.hline(5, 26, 23, ced[4])
    c.hline(5, 26, 24, wod[3])
    c.rect(14, 21, 17, 25, strw[4])  # central vine X-lashing

    # --- Two Carved Wooden Canoe Paddles (Right side: x=18..25, y=6..42) ---
    # Back paddle (x=22..26, slightly tilted)
    c.vline(23, 8, 28, dw[0])
    c.vline(24, 8, 28, wod[4])
    c.hline(22, 25, 8, wod[5])  # T-grip handle
    c.polygon([(22, 28), (26, 29), (26, 39), (24, 42), (22, 39)], dw[0])
    c.polygon([(23, 29), (25, 30), (25, 39), (24, 41), (23, 39)], flw[3])

    # Front featured canoe paddle with clan wave paint (x=17..22, y=5..43)
    c.hline(18, 21, 5, dw[0])
    c.hline(18, 21, 6, flw[5])  # sunlit T-grip top
    c.vline(19, 7, 27, dw[0])
    c.vline(20, 7, 27, flw[4])
    # Broad leaf-shaped paddle blade (x=17..23, y=27..43)
    blade_out = [(19, 27), (21, 27), (23, 31), (23, 39), (20, 43), (17, 39), (17, 31)]
    c.polygon(blade_out, dw[0])
    blade_in = [(19, 28), (21, 28), (22, 31), (22, 39), (20, 42), (18, 39), (18, 31)]
    c.polygon(blade_in, flw[4])
    c.vline(19, 29, 40, flw[5])  # blade ridge highlight
    # Painted red-ochre & river-teal chevron bands on paddle blade
    c.hline(18, 22, 33, red[3])
    c.hline(18, 22, 34, red[4])
    c.hline(18, 22, 36, tel[3])
    c.hline(18, 22, 37, tel[4])

    # --- Two Multi-Barbed Bone Harpoons (Left side: x=7..15, y=3..42) ---
    # Harpoon 1 (x=9..10, y=3..42): Tall twin-barbed ivory harpoon with retrieval line
    c.vline(9, 14, 42, dw[0])
    c.vline(10, 14, 42, ced[4])
    # Red sinew socket binding
    c.rect(9, 13, 10, 15, red[3])
    # Carved bleached bone barbed head (y=3..13)
    c.vline(9, 3, 12, crm[2])
    c.vline(10, 4, 12, crm[6])
    # Asymmetrical bone barbs
    for by in (6, 9, 11):
        c.px(8, by, crm[5])
        c.px(7, by + 1, crm[4])
        c.px(11, by + 1, crm[5])
    # Coiled retrieval cord wrapped mid-shaft
    for ry in range(26, 31):
        c.hline(9, 11, ry, strw[4] if ry % 2 == 0 else strw[2])

    # Harpoon 2 (x=13..14, y=6..41): Three-prong bone leister fish-spear!
    c.vline(13, 15, 41, dw[0])
    c.vline(14, 15, 41, ced[5])
    c.rect(13, 14, 14, 16, red[4])
    # Central bone spike + two curved outer barbed bone prongs
    c.vline(13, 6, 13, crm[5])
    c.line(13, 14, 11, 8, crm[4])
    c.px(12, 9, crm[6])
    c.line(14, 14, 16, 8, crm[4])
    c.px(15, 9, crm[6])

    return c


# ---------------------------------------------------------------------------
# 4. ph-w01-fsh-bsk (2x2 = 32x32, Class B)
# Damp woven willow creel brimming with silver-blue prehistoric river fish.
# ---------------------------------------------------------------------------
def make_fsh_bsk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    til = R["tile"]
    gls = R["glass"]
    whi = R["white"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # Ground contact shadow + wet puddle sheen
    c.shadow_ellipse(16.0, 27.0, 13.0, 4.0, asp[0])

    # Plump Woven Willow Creel Basket Body (cx=15.0, y=11..28)
    c.ellipse(15.0, 21.0, 10.2, 7.2, dw[0])
    c.ellipse(15.0, 20.8, 9.2, 6.3, ced[2])
    c.ellipse(13.8, 20.5, 7.2, 5.4, ced[3])
    # Horizontal & vertical willow wickerwork texture across front elevation
    for wy in range(16, 26, 2):
        for wx in range(7, 24):
            if c.buf[wy, wx, 3] == 255 and tuple(c.buf[wy, wx]) != dw[0]:
                if (wx + wy // 2) % 3 == 0:
                    c.px(wx, wy, strw[3] if wx < 17 else ced[1])
                elif (wx + wy) % 2 == 0:
                    c.px(wx, wy, wod[2])
    # Side braided vine carry ears
    c.ellipse_ring(5.5, 17.5, 1.8, 2.2, strw[3], steps=20)
    c.ellipse_ring(24.5, 17.5, 1.8, 2.2, strw[2], steps=20)

    # Wide 3/4 Braided Willow Rim Collar (cy=12.8, rx=9.8, ry=4.0)
    c.ellipse(15.0, 12.8, 9.8, 4.0, dw[0])
    c.ellipse(15.0, 12.8, 8.8, 3.1, strw[4])
    c.hline(9, 21, 15, strw[5])  # crisp sunlit front basket lip
    c.ellipse(15.0, 12.6, 7.5, 2.3, fol[1])  # damp river-fern bedding inside

    # Damp green river-weed tufts around rim
    for fx, fy in ((8, 12), (21, 13), (12, 14)):
        c.px(fx, fy, fol[4])
        c.px(fx + 1, fy, fol[3])

    # --- Brimming Catch of Gleaming Silver-Blue Prehistoric River Fish ---
    # Fish 1 (Left, nose up-left, tail inside)
    c.polygon([(7, 9), (11, 7), (15, 11), (11, 13)], R["kuro"][0])
    c.polygon([(8, 9), (11, 8), (14, 11), (11, 12)], til[4])
    c.line(8, 9, 11, 8, gls[6])
    c.hline(9, 12, 11, whi[5])
    c.px(9, 9, R["ink"][0])  # fish eye

    # Fish 2 (Center-right, thick curved fish with fanned tail sticking up at x=21..24, y=6..9!)
    c.polygon([(12, 13), (16, 9), (21, 9), (24, 6), (24, 11), (20, 13)], R["kuro"][0])
    c.polygon([(13, 12), (16, 10), (20, 10), (23, 7), (23, 10), (19, 12)], til[5])
    c.hline(15, 19, 10, whi[6])  # bright silver scale gleam
    c.px(23, 8, gls[5])          # tail fin ray

    # Fish 3 (Center-back head peeking up at x=13..17, y=6..11)
    c.ellipse(15.0, 9.0, 2.5, 2.8, R["kuro"][0])
    c.ellipse(15.0, 9.0, 1.8, 2.0, gls[4])
    c.px(14, 8, whi[6])
    c.px(15, 8, R["ink"][0])

    # Extra spilled silver fish lying on damp ground at front-right (x=21..29, y=24..28)
    c.polygon([(21, 26), (25, 24), (29, 25), (30, 24), (30, 27), (25, 28)], R["kuro"][0])
    c.polygon([(22, 26), (25, 25), (28, 26), (25, 27)], til[4])
    c.hline(23, 26, 26, whi[5])
    c.px(23, 25, R["ink"][0])

    return c


# ---------------------------------------------------------------------------
# 5. ph-w01-fsh-dkk (4x2 = 64x32, Class B)
# Short primitive jetty of lashed cedar logs lashed to driven river pilings.
# ---------------------------------------------------------------------------
def make_fsh_dkk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    mos = R["moss"]
    tel = R["teal"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Waterline shadow & subtle river ripple base beneath pilings
    c.shadow_ellipse(32.0, 27.0, 29.5, 4.0, asp[0])

    # Back Corner Driven River Pilings (x=6..10, x=53..57, y=3..22)
    for px0 in (6, 53):
        c.rect(px0, 4, px0 + 4, 22, dw[0])
        c.rect(px0 + 1, 5, px0 + 3, 21, wod[3])
        c.ellipse(px0 + 2.0, 4.5, 2.4, 1.4, dw[0])
        c.ellipse(px0 + 2.0, 4.5, 1.7, 0.9, ced[5])  # 3/4 cut top of piling

    # Horizontal Longitudinal Stringer Beams underneath log deck (x=6..57, y=21..24)
    c.rect(6, 21, 57, 25, dw[0])
    c.hline(7, 56, 22, wod[2])
    c.hline(7, 56, 23, dw[2])
    # Damp green river-moss & water stain along lower beam
    for mx in range(9, 55, 3):
        c.px(mx, 24, mos[2])

    # --- 3/4 Log Deck of 9 Side-by-Side Lashed Cedar Logs (x=8..55, y=7..23) ---
    # Each log is 5px wide (with 1px dark gap), spanning y=7..20 (14px deep 3/4 top plane!)
    # and showing a rounded circular cut log-end cross-section at the front face (y=20..23)!
    log_xs = list(range(9, 53, 5))  # 9 logs: 9,14,19,24,29,34,39,44,49
    for idx_l, lx in enumerate(log_xs):
        # Outer dark bark outline
        c.rect(lx, 7, lx + 4, 22, dw[0])
        # Rounded back end
        c.hline(lx + 1, lx + 3, 6, dw[0])
        c.hline(lx + 1, lx + 3, 7, ced[4])
        # 13px 3/4 cylindrical log top surface (sunlit left crown, mid center, shaded right)
        tone_hi = ced[5] if idx_l % 2 == 0 else ced[4]
        tone_md = ced[3] if idx_l % 2 == 0 else wod[5]
        c.vline(lx + 1, 8, 19, tone_hi)
        c.vline(lx + 2, 8, 19, tone_md)
        c.vline(lx + 3, 8, 19, wod[3])
        # Bark knot detail
        ky = 11 + (idx_l * 3) % 6
        c.px(lx + 2, ky, wod[2])

        # Front cut circular log cross-section face (y=20..23)
        c.ellipse(lx + 2.0, 21.5, 2.4, 2.0, dw[0])
        c.ellipse(lx + 2.0, 21.5, 1.6, 1.3, ced[5])
        c.px(lx + 2, 21, wod[3])  # heartwood center pith dot

    # Twin Braided Vine Binder Rails lashing all deck logs together across 3/4 top plane (y=9..10 & y=17..18)
    for by in (9, 17):
        c.hline(8, 54, by, dw[1])
        for bx in range(9, 54):
            c.px(bx, by + 1, strw[4] if bx % 2 == 0 else strw[2])

    # Front Corner Driven River Pilings / Mooring Bollards (x=3..8, x=55..60, y=6..29)
    for px0 in (3, 55):
        c.rect(px0, 8, px0 + 5, 29, dw[0])
        c.vline(px0 + 1, 9, 25, ced[4])
        c.vline(px0 + 2, 9, 25, ced[3])
        c.vline(px0 + 3, 9, 25, wod[3])
        c.vline(px0 + 4, 9, 25, wod[2])
        # Wet mossy waterline base (y=25..28)
        c.rect(px0 + 1, 25, px0 + 4, 27, mos[2])
        c.hline(px0 + 1, px0 + 3, 26, mos[3])
        c.hline(px0, px0 + 5, 29, gls[4])  # crisp water ripple line at piling foot
        c.px(px0 + 1, 29, tel[5])
        # 3/4 Elliptical Cut Log Cap on Bollard Top (cy=8.0)
        c.ellipse(px0 + 2.5, 8.0, 3.0, 1.8, dw[0])
        c.ellipse(px0 + 2.5, 8.0, 2.2, 1.1, ced[6])
        c.px(px0 + 2, 8, ced[3])
        # Coiled braided vine mooring rope wrapped around front bollard (y=12..16)
        for ry in range(12, 17):
            c.hline(px0, px0 + 5, ry, dw[0] if ry in (12, 16) else (strw[4] if ry % 2 == 0 else strw[3]))

    return c


# ---------------------------------------------------------------------------
# 6. ph-w01-fsh-kan (4x2 = 64x32, Class B)
# Half-hollowed giant cedar trunk charred inside with stone adzes resting on rails.
# ---------------------------------------------------------------------------
def make_fsh_kan() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    strw = R["straw"]
    org = R["orange"]

    # Ground shadow + scattered pale wood chips from adzing
    c.shadow_ellipse(32.0, 27.0, 29.0, 4.0, asp[0])
    for cx_chip, cy_chip in ((21, 27), (25, 28), (33, 27), (38, 28), (42, 26)):
        c.hline(cx_chip, cx_chip + 1, cy_chip, flw[5])

    # Two Heavy Notched Cross-Log Cradle Skids under the canoe (x=12..17, x=46..51, y=21..29)
    for sx in (12, 46):
        c.chamfer_rect(sx, 21, sx + 5, 29, 1, dw[0])
        c.rect(sx + 1, 22, sx + 4, 26, wod[3])
        c.ellipse(sx + 2.5, 27.5, 2.5, 1.8, dw[0])
        c.ellipse(sx + 2.5, 27.5, 1.7, 1.1, ced[5])

    # --- Giant Tapered Dugout Cedar Canoe Hull (x=2..61, y=7..25) ---
    # Tapered bow (left x=2) and stern (right x=61), wide 3/4 beam in middle
    for x in range(2, 62):
        # Normalized -1..+1 along hull length
        u = (x - 31.5) / 29.5
        half_t = max(0.8, 5.2 * (1.0 - u * u * 0.85))
        y_top = int(round(12.5 - half_t))
        y_rim_f = int(round(12.5 + half_t))
        hull_h = int(round(7.0 - 3.0 * (u * u)))
        y_keel = y_rim_f + max(3, hull_h)

        # Outer darkwood bark contour
        c.vline(x, y_top, y_keel, dw[0])
        # 3/4 Gunwale / Deck Solid Wood Top Plane
        if y_rim_f - y_top >= 2:
            c.vline(x, y_top + 1, y_rim_f - 1, ced[5] if x < 45 else ced[4])
        # Crisp 1px sunlit front gunwale lip
        c.px(x, y_rim_f, flw[5] if abs(u) < 0.75 else ced[4])
        # Front Bark-Clad Cedar Trunk Elevation (y_rim_f+1 .. y_keel-1)
        if y_keel - y_rim_f >= 2:
            for y in range(y_rim_f + 1, y_keel):
                rel = (y - y_rim_f) / max(1, y_keel - y_rim_f)
                if rel < 0.45:
                    col_h = wod[4] if (x + y) % 5 != 0 else wod[3]
                elif rel < 0.8:
                    col_h = wod[3] if (x * 3 + y) % 4 != 0 else wod[2]
                else:
                    col_h = dw[2]
                c.px(x, y, col_h)

    # --- Half-Hollowed Fire-Charred & Adze-Scraped Dugout Cavity (x=11..52, y=9..16) ---
    for x in range(11, 53):
        u = (x - 31.5) / 21.5
        if abs(u) >= 1.0:
            continue
        half_in = max(1.0, 3.4 * math.sqrt(max(0.0, 1.0 - u * u)))
        yt = int(round(12.5 - half_in))
        yb = int(round(12.5 + half_in))
        # Dark charred interior rim (traditional controlled fire-hollowing!)
        c.vline(x, yt, yb, kur[0])
        if yb - yt >= 2:
            # Left half already scraped down to fresh golden cedar heartwood, right half still charred with glowing coal!
            if x < 29:
                c.vline(x, yt + 1, yb - 1, flw[4] if (x % 3 != 0) else flw[3])
            elif x in (29, 30):
                # Wooden thwart rib left intact in middle of canoe
                c.vline(x, yt, yb, ced[5])
            else:
                c.vline(x, yt + 1, yb - 1, kur[1] if (x + yt) % 2 == 0 else asp[1])

    # Faint glowing fire-hollowing ember speck inside charred stern cavity
    c.px(40, 12, org[4])
    c.px(41, 13, R["red"][4])

    # --- Two Hafted Stone Adzes (석부/자귀) ---
    # Adze 1 embedded/resting on the top gunwale near center (x=23..28, y=4..10)
    c.line(23, 5, 28, 9, dw[0])
    c.line(23, 4, 28, 8, ced[5])  # wooden L-haft handle
    c.rect(22, 6, 24, 9, kur[0])
    c.vline(23, 7, 9, stn[4])     # chiseled grey stone adze blade
    c.px(24, 5, strw[4])          # sinew binding

    # Adze 2 leaning against front-left cradle skid (x=15..20, y=22..29)
    c.line(16, 28, 20, 22, dw[0])
    c.line(15, 28, 19, 22, ced[4])
    c.rect(18, 21, 21, 23, kur[0])
    c.hline(19, 20, 22, stn[5])
    c.px(19, 23, strw[4])

    return c


# ---------------------------------------------------------------------------
# 7. ph-w01-fsh-weir (3x2 = 48x32, Class B)
# Curved wickerwork and cobble fish-weir barrier designed for shallow stream crossings.
# ---------------------------------------------------------------------------
def make_fsh_weir() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    stn = R["stone"]
    mos = R["moss"]
    gls = R["glass"]
    tel = R["teal"]
    asp = R["asphalt"]
    kur = R["kuro"]

    # Shallow stream ripple & shadow base
    c.shadow_ellipse(24.0, 25.5, 22.0, 5.0, asp[0])

    # Curved V-Arc Wickerwork Wattles spanning left wing (x=4..21) and right wing (x=26..43)
    # with a narrow central fish-trap throat gap (x=22..25)!
    def weir_y(x: int) -> int:
        # Gentle downstream curve peaking forward near center throat
        dist = abs(x - 23.5) / 20.0
        return int(round(14.5 - 4.5 * (dist * dist)))

    # 1) Woven Split-Willow Wicker Barrier Wall (8px tall vertical elevation following curve)
    for wing_x0, wing_x1 in ((4, 21), (26, 43)):
        for x in range(wing_x0, wing_x1 + 1):
            yt = weir_y(x)
            yb = yt + 9
            c.vline(x, yt, yb, dw[0])
            # Braided top wattle crest (2px 3/4 rim)
            c.px(x, yt + 1, strw[4] if x % 2 == 0 else ced[4])
            # Horizontal woven willow bands
            for row_idx, y in enumerate(range(yt + 2, yb)):
                if (x // 2 + row_idx) % 2 == 0:
                    c.px(x, y, ced[3] if row_idx < 4 else wod[3])
                else:
                    c.px(x, y, strw[2] if row_idx < 3 else wod[2])

    # Central narrow funnel throat water rush (x=22..25, y=17..26)
    c.rect(22, 18, 25, 25, tel[2])
    c.hline(22, 25, 20, tel[4])
    c.hline(23, 24, 22, gls[6])
    c.hline(22, 24, 24, R["white"][6])

    # 2) Upright Driven Alder Stakes anchoring the wicker weir (protruding 4px above weave)
    stake_xs = [5, 10, 15, 20, 27, 32, 37, 42]
    for sx in stake_xs:
        yt = weir_y(sx) - 4
        yb = weir_y(sx) + 10
        c.rect(sx - 1, yt, sx + 1, yb, dw[0])
        c.vline(sx, yt + 1, yb - 1, ced[4])
        # 3/4 cut top of driven stake
        c.hline(sx - 1, sx + 1, yt, dw[0])
        c.px(sx, yt + 1, ced[6])

    # 3) Piled Wet River-Cobble & Mossy Boulder Foundation along front base of weir
    cobbles = [
        (6, 22, 3.2, 2.0), (11, 24, 3.5, 2.1), (16, 25, 3.2, 2.0), (20, 26, 2.6, 1.8),
        (27, 26, 2.6, 1.8), (31, 25, 3.4, 2.0), (36, 24, 3.5, 2.1), (41, 22, 3.2, 2.0),
    ]
    for cx_s, cy_s, rx_s, ry_s in cobbles:
        c.ellipse(cx_s, cy_s, rx_s + 0.7, ry_s + 0.6, kur[0])
        c.ellipse(cx_s, cy_s - 0.2, rx_s, ry_s, stn[3])
        c.px(int(cx_s - 1), int(cy_s - 1), stn[5])
        if int(cx_s) % 2 == 0:
            c.hline(int(cx_s - 1), int(cx_s + 1), int(cy_s), mos[3])
        # Foamy water ripple line hugging base of cobbles
        c.hline(int(cx_s - 1), int(cx_s + 1), int(cy_s + ry_s + 1), gls[5])

    return c


# ---------------------------------------------------------------------------
# 8. ph-w01-fsh-shl (2x2 = 32x32, Class B)
# Shallow reed trays stacked with freshwater mussels, spiral shells, and turtle carapaces.
# ---------------------------------------------------------------------------
def make_fsh_shl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    strw = R["straw"]
    ced = R["cedar"]
    til = R["tile"]
    kaw = R["kawara"]
    kin = R["kinari"]
    pnk = R["pink"]
    mos = R["moss"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground shadow
    c.shadow_ellipse(16.5, 25.0, 14.0, 5.5, asp[0])

    # --- Two Domed Prehistoric River-Turtle Carapaces leaning at Back-Right (x=16..29, y=5..22) ---
    # Back carapace
    c.ellipse(20.5, 11.5, 5.2, 5.8, dw[0])
    c.ellipse(20.5, 11.5, 4.3, 4.9, mos[2])
    c.ellipse(19.8, 10.8, 2.6, 3.0, mos[3])
    # Foreground olive-amber hexagonal scute carapace (cx=24.0, cy=15.0)
    c.ellipse(24.0, 15.0, 5.5, 6.5, dw[0])
    c.ellipse(24.0, 15.0, 4.6, 5.6, cha[3])
    c.ellipse(23.5, 14.5, 3.2, 4.0, mos[2])
    # Scute plate pattern & rim notches
    for sy in (11, 14, 17):
        c.hline(22, 25, sy, cha[5])
        c.px(23, sy + 1, mos[4])
    c.vline(21, 12, 18, cha[5])

    # --- Broad Shallow Woven-Reed Gathering Tray at Front-Left (x=2..23, y=12..28) ---
    c.ellipse(12.5, 21.5, 10.5, 6.5, dw[0])
    c.ellipse(12.5, 21.0, 9.6, 5.6, strw[1])   # front woven rim elevation
    c.ellipse(12.5, 19.5, 10.2, 6.0, dw[0])
    c.ellipse(12.5, 19.5, 9.2, 5.0, strw[3])   # 3/4 woven tray bed
    c.ellipse_ring(12.5, 19.5, 8.8, 4.7, strw[4], steps=48)
    c.ellipse(12.5, 19.5, 7.6, 3.9, ced[2])

    # Dark Blue-Slate Freshwater Mussel Shells piled on left half of tray
    mussels = [(8, 18), (11, 17), (7, 20), (10, 21), (13, 20)]
    for mx, my in mussels:
        c.ellipse(mx, my, 2.4, 1.5, R["kuro"][0])
        c.ellipse(mx, my, 1.7, 1.0, til[2])
        c.px(mx - 1, my, kaw[5])  # pearlescent shell ridge

    # Pale Cream-Pink Spiral River-Snail Shells on right half of tray
    snails = [(15, 18), (18, 19), (15, 21), (17, 22)]
    for sx, sy in snails:
        c.ellipse(sx, sy, 2.0, 1.6, dw[0])
        c.ellipse(sx, sy, 1.3, 1.0, kin[4])
        c.px(sx, sy, pnk[3])      # spiral whorl center
        c.px(sx - 1, sy - 1, kin[5])

    return c


# ---------------------------------------------------------------------------
# 9. ph-w01-fsh-pol (2x3 = 32x48, Class A)
# Cluster of pitch-soaked resin fishing torches leaned against a riverside mooring post.
# ---------------------------------------------------------------------------
def make_fsh_pol() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    yel = R["yellow"]
    stn = R["stone"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground shadow & mossy river cobbles around post base
    c.shadow_ellipse(16.5, 43.0, 12.5, 3.8, asp[0])

    # Thick Weathered Cedar Mooring Post (x=13..19, y=13..43)
    c.rect(13, 14, 19, 43, dw[0])
    c.vline(14, 15, 42, ced[4])
    c.vline(15, 15, 42, ced[3])
    c.vline(16, 15, 42, wod[4])
    c.vline(17, 15, 42, wod[3])
    c.vline(18, 15, 42, wod[2])
    # Mossy damp foot of post
    c.rect(14, 38, 18, 42, mos[2])
    c.hline(14, 16, 39, mos[3])
    # 3/4 Elliptical Wood-Grain Top Cap of Mooring Post (cy=14.0)
    c.ellipse(16.0, 14.0, 3.6, 2.0, dw[0])
    c.ellipse(16.0, 14.0, 2.7, 1.3, ced[6])
    c.px(16, 14, wod[3])
    # Braided Vine Mooring Rope Coil wrapped mid-post (y=24..29)
    for ry in range(24, 30):
        c.hline(12, 20, ry, dw[0] if ry in (24, 29) else (strw[4] if ry % 2 == 0 else strw[3]))

    # --- Three Spare Unlit Pitch-Soaked Night-Fishing Torches Leaning Against Post ---
    # Torch A (Left-leaning: foot x=6,y=43 -> head x=11,y=11)
    c.line(6, 43, 11, 13, dw[0])
    c.line(7, 43, 12, 13, ced[4])
    # Pitch-soaked resin head wrapped in split-reed basket
    c.ellipse(11.5, 11.5, 2.4, 3.2, dw[0])
    c.ellipse(11.5, 11.5, 1.6, 2.4, cha[2])
    c.px(11, 10, cha[5])  # glistening amber pitch lump
    c.hline(10, 13, 13, strw[4])

    # Torch B (Right-back: foot x=24,y=42 -> head x=21,y=14)
    c.line(24, 42, 21, 16, dw[0])
    c.line(23, 42, 20, 16, wod[4])
    c.ellipse(20.5, 14.5, 2.3, 3.0, dw[0])
    c.ellipse(20.5, 14.5, 1.5, 2.2, cha[3])
    c.px(20, 13, org[4])
    c.hline(19, 22, 16, strw[3])

    # --- Torch C (Featured Lit Night-Fishing Resin Torch, foot x=21,y=44 -> blazing head x=15,y=9) ---
    c.line(21, 44, 15, 12, dw[0])
    c.line(22, 44, 16, 12, ced[5])
    # Flared split-pine pitch basket head (cx=15.5, cy=10.5)
    c.polygon([(13, 8), (18, 8), (17, 13), (14, 13)], dw[0])
    c.polygon([(14, 9), (17, 9), (16, 12), (15, 12)], cha[3])
    c.hline(14, 17, 12, strw[5])

    # River cobbles wedging torch bases at bottom (y=41..45)
    for sx, sy in ((9, 43), (15, 44), (24, 43)):
        c.ellipse(sx, sy, 2.8, 1.7, R["kuro"][0])
        c.ellipse(sx, sy - 0.3, 2.0, 1.1, stn[3])
        c.px(sx - 1, sy - 1, stn[5])

    # Blazing Warm Pitch Flame drawn AFTER outlines (x=13..18, y=2..9)
    c.polygon([(13, 8), (14, 4), (16, 2), (18, 5), (17, 8)], red[3])
    c.polygon([(14, 8), (15, 4), (16, 3), (17, 6), (16, 8)], org[4])
    c.vline(15, 5, 8, org[5])
    c.vline(15, 6, 7, yel[5])
    c.px(16, 2, org[5])
    c.px(13, 3, org[4])  # rising spark

    return c


# ---------------------------------------------------------------------------
# 10. ph-w01-fsh-anc (2x2 = 32x32, Class B)
# Heavy bored river boulder tied to a neat coil of thick braided vine anchor rope.
# ---------------------------------------------------------------------------
def make_fsh_anc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stn = R["stone"]
    asp = R["asphalt"]
    dw = R["darkwood"]
    strw = R["straw"]
    mos = R["moss"]

    # Ground contact shadow under boulder anchor & rope coil
    c.shadow_ellipse(16.0, 25.5, 13.8, 4.8, asp[0])

    # --- Neat 3-Tier Stacked Coil of Braided Vine Anchor Rope on Right (cx=22.0, y=15..27) ---
    for tier_y, rx_c, ry_c, hi_col in (
        (22.5, 7.2, 4.2, strw[2]),
        (20.5, 6.6, 3.8, strw[3]),
        (18.5, 5.8, 3.3, strw[4]),
    ):
        c.ellipse(22.0, tier_y, rx_c, ry_c, dw[0])
        c.ellipse(22.0, tier_y, rx_c - 0.9, ry_c - 0.8, hi_col)
    # Concentric rope strand rings on 3/4 top face of coil
    c.ellipse_ring(22.0, 18.5, 3.8, 2.1, dw[1], steps=32)
    c.ellipse_ring(22.0, 18.5, 3.0, 1.6, strw[5], steps=24)
    c.ellipse(22.0, 18.5, 2.0, 1.1, asp[1])  # dark hollow center of coil

    # --- Heavy Chiseled Bored Granite River-Stone Anchor on Left (x=3..18, y=6..27) ---
    # Rounded triangular stone block with visible 3/4 top bevel + thick front face
    anc_pts = [(8, 6), (14, 6), (18, 13), (18, 23), (15, 27), (6, 27), (3, 22), (4, 12)]
    c.polygon(anc_pts, kur[0])
    # 3/4 Sunlit Top & Left Stone Bevel Planes
    top_pts = [(8, 7), (14, 7), (17, 13), (14, 14), (7, 14), (5, 12)]
    c.polygon(top_pts, stn[5])
    # Chiseled Front Elevation of Anchor Stone (y=13..26)
    front_pts = [(5, 13), (17, 13), (17, 23), (14, 26), (7, 26), (4, 22)]
    c.polygon(front_pts, stn[3])
    c.vline(5, 13, 22, stn[4])
    c.vline(16, 14, 23, stn[2])
    c.hline(7, 14, 25, stn[1])
    # Wet river moss clinging to lower anchor base
    c.ellipse(8.5, 24.5, 2.6, 1.4, mos[2])
    c.px(8, 24, mos[4])
    c.ellipse(14.0, 25.0, 2.0, 1.1, mos[2])

    # Bored Circular Anchor Socket Hole (cx=11.0, cy=14.0)
    c.ellipse(11.0, 14.0, 3.2, 2.8, stn[1])
    c.ellipse(11.0, 14.2, 2.2, 1.9, kur[0])
    c.hline(9, 13, 17, stn[5])  # sunlit bottom lip of bored hole

    # Thick Braided Vine Hawser knotted through bored hole & sweeping onto rope coil!
    # Loop over top of stone from hole
    c.line(11, 13, 12, 7, dw[0])
    c.line(10, 13, 11, 7, strw[4])
    c.px(11, 6, strw[5])
    # Heavy knot below hole + thick braided hawser trailing to right coil
    c.ellipse(12.5, 16.0, 2.2, 1.8, dw[0])
    c.ellipse(12.5, 16.0, 1.4, 1.1, strw[5])
    c.line(13, 17, 19, 21, dw[0])
    c.line(13, 16, 19, 20, strw[4])
    c.line(14, 16, 19, 19, strw[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w01-fsh-trp", 2, 2, "Class B", make_fsh_trp),
    ("ph-w01-fsh-rck", 3, 3, "Class A", make_fsh_rck),
    ("ph-w01-fsh-hrp", 2, 3, "Class A", make_fsh_hrp),
    ("ph-w01-fsh-bsk", 2, 2, "Class B", make_fsh_bsk),
    ("ph-w01-fsh-dkk", 4, 2, "Class B", make_fsh_dkk),
    ("ph-w01-fsh-kan", 4, 2, "Class B", make_fsh_kan),
    ("ph-w01-fsh-weir", 3, 2, "Class B", make_fsh_weir),
    ("ph-w01-fsh-shl", 2, 2, "Class B", make_fsh_shl),
    ("ph-w01-fsh-pol", 2, 3, "Class A", make_fsh_pol),
    ("ph-w01-fsh-anc", 2, 2, "Class B", make_fsh_anc),
]


def verify_buffer_strict(
    name: str,
    buf: np.ndarray,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> None:
    if buf.shape != (expected_h, expected_w, 4):
        raise ValueError(f"{name}: wrong buffer shape {buf.shape}, expected {(expected_h, expected_w, 4)}")
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha values {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite (0 opaque pixels)")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel found")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_spec = cat["batches"][BATCH_KEY]["items"]
    if len(generated) != len(batch_spec):
        raise ValueError(f"Item count mismatch: generated {len(generated)} vs catalog {len(batch_spec)}")
    spec_map = {it["id"]: it for it in batch_spec}
    for item_id, wt, ht, _fcls, png_path in generated:
        if item_id not in spec_map:
            raise ValueError(f"{item_id} missing from catalog {BATCH_KEY}")
        it = spec_map[item_id]
        if wt != it["w"] or ht != it["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {it['w']}x{it['h']}")
        with Image.open(png_path) as im:
            if im.size != (wt * 16, ht * 16):
                raise ValueError(f"{item_id}: PNG size {im.size} != {(wt * 16, ht * 16)}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    max_sp4_w = max(wt * 64 for _, wt, _, _, _ in generated)
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)

    stage_top_pad = 14
    stage_h = max(200, max_sp4_h + 16)
    footer_h = max(62, max_sp_h + 18)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 22, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH01 Tribal Village & Craft - Batch ph01_b08 River Fishing, Harpoons, Nets & Dugout Canoe (4x QA | prehistoric.json)",
        fill=(235, 238, 230, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 33, 41, 255),
            outline=(62, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(53, 58, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 74, 90, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 74, 90, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(90, 98, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2 - 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 46, 56, 255),
            outline=(92, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w01-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 8
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(238, 242, 246, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        verify_buffer_strict(item_id, canvas.buf, wt * 16, ht * 16, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        disk_buf = np.array(Image.open(out_path).convert("RGBA"), dtype=np.uint8)
        verify_buffer_strict(item_id, disk_buf, wt * 16, ht * 16, allowed_rgbs)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    verify_against_catalog(generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} (10/10 PASS)")


if __name__ == "__main__":
    main()
