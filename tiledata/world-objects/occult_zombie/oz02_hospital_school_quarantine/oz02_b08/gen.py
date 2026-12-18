#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz02_b08.

World: occult_zombie / Wave: oz02_hospital_school_quarantine / Batch: oz02_b08
Title: 산속 폐사찰·신당·안개 낀 숲길 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult mountain folk-horror RPG top-down
             (distinct top plane + front vertical face, misty moonlight top-left lighting)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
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
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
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

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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
        self, cx: float, cy: float, rx_out: float, ry_out: float, rx_in: float, ry_in: float, col: RGBA
    ) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dxo = (x - cx) / max(rx_out, 0.1)
                dyo = (y - cy) / max(ry_out, 0.1)
                dxi = (x - cx) / max(rx_in, 0.1)
                dyi = (y - cy) / max(ry_in, 0.1)
                if dxo * dxo + dyo * dyo <= 1.0 and dxi * dxi + dyi * dyi >= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def polygon(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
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
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. oz-w02-mtn-tot — 32x48px (2x3, Class A)
# 한국 전통 천하대장군·지하여장군 장승 한 쌍 — Weathered hand-carved wooden
# Korean village guardian jangseung totem poles.
# ---------------------------------------------------------------------------
def make_mtn_tot() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stn = R["stone"]
    mos = R["moss"]
    red = R["red"]
    mapl = R["maple"]
    stw = R["straw"]
    yel = R["yellow"]
    cwh = R["coolwhite"]
    kin = R["kinari"]

    # Grounded contact shadows beneath both guardian poles & base rocks
    c.ellipse(15.5, 43.5, 13.5, 3.2, ink[0])
    c.ellipse(9.5, 43.0, 7.0, 2.5, dwd[0])
    c.ellipse(22.5, 43.5, 6.8, 2.5, dwd[0])

    # --- Left Pole: 천하대장군 (Cheonha Daejanggun, x=4..14, y=2..43) ---
    # Carved traditional winged official crown (사모 Samo, y=2..9)
    # 3/4 Top crown cap (x=6..12, y=2..5)
    c.rect(6, 2, 12, 6, dwd[0])
    c.hline(7, 11, 3, ced[4])   # moonlit 3/4 top rim
    c.hline(7, 10, 4, wod[4])
    c.hline(7, 11, 5, dwd[2])
    # Side Samo wings (사모 뿔 sticking out left & right at y=5..7)
    c.rect(2, 5, 5, 7, dwd[0])
    c.hline(3, 5, 6, wod[3])
    c.rect(13, 5, 15, 7, dwd[0])
    c.hline(13, 14, 6, wod[2])
    # Crown headband brim (x=5..13, y=7..9)
    c.rect(5, 7, 13, 9, dwd[0])
    c.hline(6, 12, 8, wod[3])
    c.px(7, 8, ced[4])
    c.px(9, 8, red[2])  # faded vermilion crown stud

    # Main hewn timber trunk of left pole (x=5..13, y=9..43)
    c.rect(5, 9, 13, 43, dwd[0])
    for y in range(10, 43):
        c.px(6, y, ced[3])
        c.px(7, y, ced[4])  # top-left misty moonlight catch
        c.px(8, y, wod[5])
        c.px(9, y, wod[4])
        c.px(10, y, wod[3])
        c.px(11, y, wod[2])
        c.px(12, y, dwd[2])

    # Fierce carved guardian face (y=10..23)
    # Furrowed angry brow ridge
    c.hline(6, 12, 10, dwd[1])
    c.px(7, 10, ced[5])
    c.px(11, 10, ced[4])
    # Bulging round wooden eyeballs (x=6..8, x=10..12, y=11..13)
    c.rect(6, 11, 8, 13, kin[4])
    c.px(7, 12, ink[0])  # glaring pupil
    c.rect(10, 11, 12, 13, kin[3])
    c.px(11, 12, ink[0])
    # Prominent triangular carved wooden nose (x=8..10, y=12..16)
    c.vline(9, 12, 15, ced[5])
    c.px(8, 15, ced[4])
    c.px(10, 15, wod[2])
    c.hline(8, 10, 16, dwd[1])  # nostrils shadow
    # Faded ritual red paint slashes on cheeks
    c.px(6, 15, red[2])
    c.px(12, 15, red[1])
    # Bared carved fangs / grinning teeth (y=17..20)
    c.rect(6, 17, 12, 20, dwd[0])
    for tx in (7, 9, 11):
        c.px(tx, 18, ced[5])
        c.px(tx, 19, kin[3])
    c.px(6, 17, red[2])
    c.px(12, 17, red[1])
    # Jagged carved beard V-grooves (y=21..24)
    c.hline(7, 11, 21, ced[3])
    c.line(6, 21, 9, 24, dwd[1])
    c.line(12, 21, 9, 24, dwd[1])
    c.px(9, 22, dwd[1])

    # Scraped flat front calligraphy plaque & vertical ink Hanja (천하대장군, y=25..38)
    c.rect(7, 25, 11, 39, ced[3])
    c.vline(7, 25, 39, ced[4])
    for cy_char in (26, 29, 32, 35, 38):
        c.hline(8, 10, cy_char, ink[0])
        c.px(9, cy_char + 1, ink[0])
    # Deep weather split & creeping base moss (y=36..42)
    c.vline(11, 28, 37, dwd[1])
    for mx, my, mc in ((6, 39, mos[3]), (7, 40, mos[4]), (6, 41, mos[2]), (8, 41, mos[2]), (11, 40, mos[1]), (12, 41, mos[1])):
        c.px(mx, my, mc)

    # --- Right Pole: 지하여장군 (Jiha Yeojanggun, x=18..27, y=6..43, slightly shorter & weathered) ---
    # Carved topknot / Jokduri coronet cap in 3/4 view (x=19..26, y=6..11)
    c.rect(19, 6, 26, 11, dwd[0])
    c.hline(20, 25, 7, ced[4])   # 3/4 top plane
    c.hline(20, 24, 8, red[3])   # ritual red painted coronet band
    c.px(25, 8, red[2])
    c.hline(19, 26, 9, dwd[2])
    c.hline(20, 25, 10, ced[3])

    # Main trunk of right pole (x=18..27, y=11..43)
    c.rect(18, 11, 27, 43, dwd[0])
    for y in range(11, 43):
        c.px(19, y, ced[3])
        c.px(20, y, ced[4])
        c.px(21, y, ced[3])
        c.px(22, y, wod[4])
        c.px(23, y, wod[3])
        c.px(24, y, wod[2])
        c.px(25, y, dwd[2])
        c.px(26, y, dwd[1])

    # Eerie carved female guardian face with vermilion rouge dots (연지곤지, y=11..23)
    c.px(22, 11, red[3])  # forehead red 곤지 dot
    # Slanted eerie carved eyes (y=13..15)
    c.hline(19, 21, 13, dwd[1])
    c.hline(24, 26, 13, dwd[1])
    c.px(20, 14, kin[4])
    c.px(21, 14, ink[0])
    c.px(24, 14, ink[0])
    c.px(25, 14, kin[3])
    # Carved nose (y=14..18)
    c.vline(22, 14, 17, ced[5])
    c.vline(23, 15, 17, wod[3])
    c.hline(21, 23, 18, dwd[1])
    # Vermilion cheek dots (연지)
    c.rect(19, 16, 20, 17, red[3])
    c.rect(25, 16, 26, 17, red[2])
    # Eerie crooked carved smile / teeth (y=19..22)
    c.hline(20, 25, 20, dwd[0])
    c.px(21, 20, kin[4])
    c.px(23, 20, kin[3])
    c.hline(21, 24, 21, red[2])
    c.hline(20, 25, 22, dwd[1])

    # Vertical ink calligraphy down trunk (지하여장군, y=26..38)
    c.rect(20, 25, 24, 39, ced[2])
    c.vline(20, 25, 39, ced[3])
    for cy_char in (26, 29, 32, 35, 38):
        c.hline(21, 23, cy_char, ink[0])
        c.px(22, cy_char + 1, ink[0])

    # Lichen & moss creeping up right base
    c.px(24, 34, stn[4])
    c.px(25, 35, stn[3])
    for mx, my, mc in ((19, 40, mos[3]), (20, 41, mos[4]), (24, 40, mos[2]), (25, 41, mos[1])):
        c.px(mx, my, mc)

    # --- Sacred Straw Geumjul Rope (금줄) Linking Both Poles + Hanji Strips & Chili (y=23..29) ---
    # Braided straw wraps around both poles at y=24..25
    c.hline(5, 13, 24, stw[4])
    c.hline(5, 13, 25, yel[2])
    c.hline(18, 27, 24, stw[4])
    c.hline(18, 27, 25, yel[2])
    # Sagging rope bridge between poles (x=13..18, y=25..27)
    c.px(13, 25, stw[3])
    c.px(14, 26, stw[4])
    c.px(15, 27, yel[3])
    c.px(16, 27, stw[4])
    c.px(17, 26, stw[3])
    c.px(18, 25, yel[2])
    # Hanging white Hanji paper talisman strip (한지 고지) & dried red chili
    c.vline(15, 28, 31, cwh[5])
    c.px(14, 30, cwh[3])
    c.vline(17, 27, 29, mapl[4])
    c.px(17, 29, red[3])

    # --- Mossy Anchor Stones & Small Ritual Stone Slab at Base (y=40..45) ---
    for sx, sy, rx, ry, hi, mid in (
        (6.0, 43.0, 3.2, 1.8, stn[4], stn[2]),
        (15.5, 43.5, 3.8, 2.0, stn[5], stn[3]),
        (25.5, 43.2, 3.2, 1.8, stn[3], stn[1]),
    ):
        c.ellipse(sx, sy, rx + 0.8, ry + 0.7, ink[0])
        c.ellipse(sx, sy, rx, ry, mid)
        c.hline(int(sx - rx + 1), int(sx), int(sy - 1), hi)
    c.px(7, 42, mos[3])
    c.px(14, 43, mos[4])
    c.px(16, 42, cwh[5])  # tiny burnt candle wax stub on center offering stone

    return c


# ---------------------------------------------------------------------------
# 2. oz-w02-mtn-cairn — 32x48px (2x3, Class B)
# 부적·붉은 실 묶인 산길 서낭당 돌탑 — Stacked mossy river-stone spirit cairn
# tied with tattered red cloth strips.
# ---------------------------------------------------------------------------
def make_mtn_cairn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    ibu = R["ibushi"]
    mos = R["moss"]
    mid = R["midori"]
    red = R["red"]
    mapl = R["maple"]
    yel = R["yellow"]
    cha = R["cha"]
    cwh = R["coolwhite"]
    tel = R["teal"]

    # Grounded elliptical shadow beneath wide stone cairn base
    c.ellipse(15.5, 42.5, 13.5, 4.0, ink[0])
    c.ellipse(15.5, 43.0, 11.0, 2.8, kur[0])

    def draw_cobble(cx_s: float, cy_s: float, rx: float, ry: float, ramp: list[RGBA], mossy: bool = False) -> None:
        c.ellipse(cx_s, cy_s, rx + 0.9, ry + 0.9, ink[0])
        c.ellipse(cx_s, cy_s, rx, ry, ramp[2])
        # 3/4 Top-left moonlit stone facet
        c.ellipse(cx_s - rx * 0.22, cy_s - ry * 0.28, max(1.0, rx * 0.68), max(0.8, ry * 0.55), ramp[4])
        c.hline(int(cx_s - rx * 0.5), int(cx_s + rx * 0.1), int(cy_s - ry * 0.45), ramp[5])
        # Bottom-right core shade
        for x in range(int(cx_s - rx), int(cx_s + rx) + 1):
            yb = int(cy_s + ry * 0.55)
            if c.get_alpha(x, yb) == 255 and tuple(c.buf[yb, x]) != ink[0]:
                c.px(x, yb, ramp[1])
        if mossy:
            mx0 = int(cx_s - rx * 0.35)
            my0 = int(cy_s - ry * 0.15)
            c.px(mx0, my0, mos[3])
            c.px(mx0 + 1, my0, mos[4])
            c.px(mx0, my0 + 1, mos[2])

    # Layer 1 (Bottom foundation ring, y=37..43, wide)
    for spec in (
        (6.5, 40.5, 3.5, 2.2, stn, True),
        (24.5, 40.5, 3.5, 2.2, flg, True),
        (11.5, 41.5, 3.8, 2.3, ibu, False),
        (19.5, 41.5, 3.8, 2.3, stn, True),
        (15.5, 42.0, 4.0, 2.3, flg, True),
    ):
        draw_cobble(*spec)

    # Layer 2 (y=33..38)
    for spec in (
        (8.0, 36.5, 3.3, 2.1, flg, True),
        (23.0, 36.5, 3.3, 2.1, stn, False),
        (12.5, 37.2, 3.5, 2.2, stn, True),
        (18.5, 37.2, 3.5, 2.2, ibu, True),
        (15.5, 37.5, 3.4, 2.1, stn, False),
    ):
        draw_cobble(*spec)

    # Layer 3 (y=28..34)
    for spec in (
        (9.5, 32.2, 3.1, 2.0, ibu, True),
        (21.5, 32.2, 3.1, 2.0, flg, True),
        (13.5, 33.0, 3.3, 2.1, stn, False),
        (17.8, 33.0, 3.2, 2.1, ibu, True),
    ):
        draw_cobble(*spec)

    # Layer 4 (y=24..29)
    for spec in (
        (10.8, 28.0, 3.0, 1.9, stn, True),
        (20.2, 28.0, 3.0, 1.9, stn, False),
        (15.5, 28.6, 3.5, 2.1, flg, True),
    ):
        draw_cobble(*spec)

    # Layer 5 (y=19..25)
    for spec in (
        (11.8, 23.8, 2.8, 1.8, flg, False),
        (19.2, 23.8, 2.8, 1.8, ibu, True),
        (15.5, 24.4, 3.1, 1.9, stn, True),
    ):
        draw_cobble(*spec)

    # Layer 6 (y=15..20)
    for spec in (
        (13.0, 19.5, 2.6, 1.7, stn, True),
        (18.2, 19.5, 2.6, 1.7, flg, False),
        (15.5, 20.0, 2.8, 1.8, ibu, True),
    ):
        draw_cobble(*spec)

    # Layer 7 (y=11..16)
    draw_cobble(14.2, 15.6, 2.5, 1.6, stn, True)
    draw_cobble(17.2, 15.8, 2.4, 1.6, ibu, False)
    draw_cobble(15.5, 16.0, 2.5, 1.6, flg, False)

    # Layer 8 (Upper neck & balanced flat slab + vertical finial stone, y=4..13)
    draw_cobble(15.5, 12.2, 2.7, 1.5, stn, True)
    draw_cobble(15.5, 9.5, 2.1, 1.4, ibu, False)
    # Upright pointed spirit finial stone at peak (x=14..17, y=4..8)
    c.rect(14, 4, 17, 8, ink[0])
    c.vline(15, 5, 8, stn[5])
    c.vline(16, 5, 8, stn[3])
    c.px(15, 4, stn[6])

    # --- Sacred Red Thread & Tattered Seonangdang Cloth Ribbons Wrapped Around Cairn ---
    # Upper red cord & cloth band tied tightly around y=17..19
    c.hline(12, 19, 17, red[3])
    c.hline(12, 19, 18, red[2])
    c.px(14, 17, red[4])
    # Fluttering tattered red cloth strip dangling off left side (x=6..12, y=18..27)
    c.line(12, 18, 8, 22, red[3])
    c.line(11, 19, 7, 24, red[2])
    c.px(7, 22, red[4])
    c.px(6, 25, ink[0])
    c.px(7, 25, red[3])
    c.px(6, 26, red[2])
    # Faded white & teal shamanic silk strips hanging off right side (x=19..26, y=18..29)
    c.line(19, 18, 23, 23, cwh[4])
    c.line(20, 19, 24, 25, cwh[2])
    c.px(24, 26, cwh[3])
    c.line(19, 20, 22, 26, tel[3])
    c.px(22, 27, tel[2])

    # Mid-lower red thread binding winding diagonally across stones (y=25..31)
    c.line(10, 26, 21, 28, red[3])
    c.line(10, 27, 20, 29, red[1])
    c.px(13, 26, red[4])
    c.px(17, 27, red[4])
    # Right dangling red tassel knot (x=21..24, y=28..34)
    c.rect(21, 28, 22, 30, red[4])
    c.vline(22, 30, 33, red[3])
    c.vline(23, 31, 34, red[1])

    # --- Yellow Shamanic Paper Talismans (부적) Pinned Under Stones ---
    # Talisman 1: center-left (x=11..14, y=20..25)
    c.rect(11, 20, 14, 25, ink[0])
    c.rect(12, 20, 13, 24, cha[7])
    c.px(12, 21, red[3])  # cinnabar rune strokes
    c.px(13, 22, mapl[4])
    c.px(12, 23, red[2])

    # Talisman 2: lower-right (x=17..20, y=31..36)
    c.rect(17, 31, 20, 36, ink[0])
    c.rect(18, 31, 19, 35, yel[4])
    c.px(18, 32, red[3])
    c.px(19, 33, red[2])
    c.px(18, 34, mapl[3])

    # --- Front Ritual Offering Bowl & Melted Candle at Foot of Cairn (x=12..19, y=41..45) ---
    c.ellipse(15.5, 43.8, 3.6, 1.8, ink[0])
    c.ellipse(15.5, 43.5, 2.7, 1.2, cwh[3])
    c.hline(14, 17, 43, cwh[5])  # white ceramic ritual water bowl rim
    # Small melted white candle stub on left rock (x=9..10, y=39..42)
    c.rect(9, 39, 10, 42, cwh[4])
    c.px(9, 39, cwh[5])
    c.px(9, 38, cha[6])  # tiny dying wick ember

    # Extra creeping moss tufts bridging stone crevices
    for mx, my in ((11, 35), (15, 31), (18, 26), (13, 14), (21, 39)):
        c.px(mx, my, mid[3])
        c.px(mx + 1, my, mos[4])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w02-mtn-shrn — 48x48px (3x3, Class A)
# 낡은 기와 산신각 작은 돌사당·촛불 — Weathered tile-roofed mountain spirit
# shrine with dark wooden doors slightly ajar.
# ---------------------------------------------------------------------------
def make_mtn_shrn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    rft = R["rooftile"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    brk = R["brick"]
    mid = R["midori"]
    mos = R["moss"]
    yel = R["yellow"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    stw = R["straw"]
    cwh = R["coolwhite"]

    # Grounded contact shadow beneath stone plinth & steps
    c.ellipse(23.5, 43.5, 21.0, 3.6, ink[0])
    c.rect(6, 42, 41, 45, ink[0])

    # --- Mossy Cut-Granite Stone Foundation Plinth (석축 기단, x=6..41, y=34..44) ---
    c.rect(6, 34, 41, 43, ink[0])
    # 3/4 Top stone deck surface around shrine walls (y=34..36)
    c.rect(7, 34, 40, 36, stn[4])
    c.hline(7, 40, 34, stn[5])
    # Front stone masonry blocks (y=37..42)
    c.rect(7, 37, 40, 42, stn[2])
    c.hline(7, 40, 37, stn[4])
    c.hline(7, 40, 40, ink[0])  # horizontal mortar joint
    for bx in (13, 20, 27, 34):
        c.vline(bx, 37, 39, ink[0])
        c.vline(bx + 2, 41, 42, ink[0])
    # Stone highlights & creeping damp moss on plinth
    for mx in (8, 9, 10, 36, 37, 38, 39):
        c.px(mx, 38, stn[3] if mx < 20 else stn[1])
        c.px(mx, 42, mos[2])
    c.rect(8, 41, 11, 42, mos[3])
    c.px(9, 41, mos[4])
    c.rect(36, 41, 39, 42, mos[2])

    # Front Stone Steps jutting forward (x=17..30, y=38..45)
    c.rect(17, 38, 30, 45, ink[0])
    # Upper step
    c.hline(18, 29, 39, stn[5])  # top tread
    c.hline(18, 29, 40, stn[3])  # riser
    # Lower step
    c.hline(18, 29, 41, stn[4])
    c.hline(18, 29, 42, stn[5])  # top tread
    c.rect(18, 43, 29, 44, stn[2])  # front riser
    c.px(19, 44, mos[3])
    c.px(28, 44, mos[2])

    # --- Shrine Walls, Timber Pillars & Weathered Dancheong Eaves (x=9..38, y=20..35) ---
    c.rect(9, 20, 38, 35, dwd[0])
    # Weathered plaster & stone side walls (x=12..15, x=32..35, y=22..34)
    c.rect(12, 22, 15, 34, stn[3])
    c.vline(12, 22, 34, stn[4])
    c.px(13, 32, mos[2])
    c.px(14, 33, mos[3])
    c.rect(32, 22, 35, 34, stn[2])
    c.vline(35, 22, 34, stn[1])
    c.px(33, 33, mos[2])

    # Corner & door-frame red-brown weathered wooden pillars
    for px0 in (10, 15, 32, 36):
        c.vline(px0, 21, 35, wod[2] if px0 < 30 else wod[1])
        c.vline(px0 + 1, 21, 35, brk[2] if px0 < 30 else dwd[2])

    # Faded Korean Dancheong (단청) lintel beam & rafters under eaves (x=10..37, y=20..22)
    c.hline(10, 37, 20, ink[0])
    for x in range(11, 37):
        col = mid[3] if (x // 2) % 2 == 0 else brk[3]
        c.px(x, 21, col)
    c.hline(11, 36, 22, dwd[2])

    # --- Double Lattice Wooden Doors (격자 창호문, x=16..31, y=23..35) ---
    # Left door leaf: CLOSED (x=16..22, y=23..35) with torn yellowed hanji behind lattice
    c.rect(16, 23, 22, 35, dwd[1])
    c.rect(17, 24, 21, 34, yel[2])  # aged hanji backing
    for ly in (26, 29, 32):
        c.hline(17, 21, ly, dwd[2])
    c.vline(19, 24, 34, dwd[2])
    # Torn black hole in left hanji paper
    c.rect(18, 27, 18, 28, ink[0])
    c.px(21, 29, cha[5])  # brass ring pull

    # Center-right pitch-dark shrine interior gap (문틈 어둠, x=23..26, y=23..35)
    c.rect(23, 23, 26, 35, ink[0])
    c.vline(23, 24, 34, kur[0])
    # Eerie mountain-spirit painting red hint + flickering warm candle inside dark interior!
    c.rect(24, 25, 25, 28, red[1])
    c.px(24, 26, red[3])
    c.px(24, 32, cwh[4])  # inner candle wax
    c.px(24, 33, cwh[3])
    c.px(24, 30, org[4])  # outer flame halo
    c.px(24, 31, cha[7])  # bright flickering candle flame core
    c.px(25, 31, org[3])
    c.hline(23, 26, 35, cha[3])  # warm candlelight spill across wooden threshold

    # Right door leaf: SLIGHTLY AJAR / swung outward in 3/4 foreshortening (x=27..32, y=23..36)
    c.rect(27, 23, 32, 36, dwd[0])
    c.vline(27, 23, 36, ced[3])  # illuminated door thickness edge!
    c.rect(28, 24, 31, 35, yel[1])
    for ly in (26, 29, 32):
        c.hline(28, 31, ly, dwd[1])
    c.vline(29, 24, 35, dwd[1])
    c.px(28, 30, cha[4])

    # Sacred straw Geumjul rope & paper talismans hung under shrine eaves (x=11..36, y=22..25)
    c.line(11, 22, 23, 24, stw[3])
    c.line(24, 24, 36, 22, stw[2])
    for gx in (14, 19, 29, 34):
        c.vline(gx, 23, 25, cwh[4] if gx != 29 else yel[4])
        if gx == 29:
            c.px(gx, 24, red[3])

    # --- Traditional Weathered Korean Giwa Tile Roof (맞배·팔작 기와지붕, x=3..44, y=3..20) ---
    # Flared roof silhouette polygon (narrow ridge x=9..38 at y=5 -> wide upturned eaves x=3..44 at y=18..19)
    for y in range(6, 20):
        t = (y - 6) / 13.0
        half_w = int(round(14.5 + t * 6.5 + (1.2 if y >= 17 else 0.0)))
        x0 = 24 - half_w
        x1 = 23 + half_w
        c.hline(x0 - 1, x1 + 1, y, ink[0])
        for x in range(x0, x1 + 1):
            # Vertical sutgiwa (숫기와 ridge) every 4px + concave amgiwa (암기와 valley)
            rib = (x - x0) % 4
            if rib == 0:
                col = rft[5] if x < 24 else rft[4]  # rounded tile rib catching moonlight
                if y <= 9 and x < 22:
                    col = rft[6]
            elif rib == 1:
                col = ibu[3] if x < 26 else ibu[2]
            elif rib == 2:
                col = rft[1] if y % 3 != 0 else ink[1]  # dark concave tile channel + horizontal lap line
            else:
                col = ibu[2] if x < 26 else rft[1]
            c.px(x, y, col)

    # Upturned Korean eave corners (처마 귀솟음, y=16..19 at x=2..5 and x=42..45)
    c.rect(2, 16, 4, 18, ink[0])
    c.px(3, 17, rft[5])
    c.px(4, 17, rft[4])
    c.rect(43, 16, 45, 18, ink[0])
    c.px(43, 17, rft[3])
    c.px(44, 17, rft[4])

    # Front row of round eave-end tiles (수막새滴水, y=19..20)
    c.hline(3, 44, 20, ink[0])
    for x in range(4, 44, 4):
        c.px(x, 19, rft[5] if x < 26 else rft[4])
        c.px(x + 1, 19, ibu[3])

    # Top Horizontal Ridge Beam (용마루, x=8..39, y=3..6)
    c.rect(8, 3, 39, 6, ink[0])
    c.hline(9, 38, 4, rft[5])   # 3/4 top plane of ridge tiles
    c.hline(9, 25, 4, rft[6])   # moonlight top-left crest
    c.hline(9, 38, 5, ibu[2])   # front stacked ridge courses
    for rx in range(10, 38, 3):
        c.px(rx, 5, rft[4])
    # End ridge ornaments (망와, x=8..9 and x=38..39, y=2..6)
    c.rect(8, 2, 10, 6, ink[0])
    c.vline(9, 3, 5, rft[5])
    c.rect(37, 2, 39, 6, ink[0])
    c.vline(38, 3, 5, rft[4])

    # Weathered moss patches & fallen autumn leaves nestled on old giwa roof
    for mx, my in ((13, 11), (14, 11), (14, 12), (15, 12), (31, 14), (32, 14), (32, 15), (33, 15), (29, 8)):
        c.px(mx, my, mos[3] if (mx + my) % 2 == 0 else mos[2])
    c.px(14, 11, mos[4])
    c.px(21, 13, cha[5])  # dead leaf on roof
    c.px(22, 13, cha[4])
    c.px(35, 11, kaw[5])

    # --- Exterior Melted Ritual Candles & Brass Incense Dish on Stone Plinth (y=32..40) ---
    # Left lit candle cluster on stone deck (x=12..15, y=32..36)
    c.vline(13, 34, 36, cwh[5])
    c.px(14, 35, cwh[3])
    c.px(13, 32, org[3])
    c.px(13, 33, cha[7])  # tiny lit candle flame!
    # Right unlit/melted wax stubs & small offering dish (x=33..37, y=34..36)
    c.vline(34, 34, 36, cwh[4])
    c.px(35, 35, cwh[3])
    c.hline(19, 21, 41, cwh[4])  # spilled white wax drips on front stone step

    return c


# ---------------------------------------------------------------------------
# 4. oz-w02-mtn-tree — 64x64px (4x4, Class B)
# 안개 낀 어두운 소나무 고목(클러스터) — Gnarled dark-barked Korean red pine
# with moody layered evergreen needle clusters.
# CRITICAL: tiered horizontal multi-lobed pine needle pads + gnarled dark
# branches & bark, NEVER a smooth oval.
# ---------------------------------------------------------------------------
def make_mtn_tree() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    brk = R["brick"]
    cha = R["cha"]
    stn = R["stone"]
    fol = R["foliage"]
    mid = R["midori"]
    tel = R["teal"]
    mos = R["moss"]
    red = R["red"]

    # Grounded shadow + mossy rock & root mound at base (y=53..62)
    c.ellipse(32.0, 58.0, 18.0, 4.2, ink[0])
    c.ellipse(27.0, 58.5, 12.0, 3.0, kur[0])

    # Mossy mountain rock wedged under twisted roots (x=35..47, y=52..60)
    c.ellipse(41.0, 56.0, 6.2, 3.6, ink[0])
    c.ellipse(41.0, 56.0, 5.2, 2.7, stn[2])
    c.ellipse(39.8, 55.0, 3.4, 1.6, stn[4])
    c.hline(38, 41, 54, mos[3])
    c.px(39, 55, mos[4])

    def draw_thick_branch(pts: list[tuple[int, int]], radii: list[float], reddish: bool = False) -> None:
        # Pass 1: dark outline
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            r0, r1 = radii[i], radii[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
            for s in range(steps + 1):
                t = s / steps
                cx_p = x0 + (x1 - x0) * t
                cy_p = y0 + (y1 - y0) * t
                rr = r0 + (r1 - r0) * t
                c.ellipse(cx_p, cy_p, rr + 1.0, rr + 0.9, dwd[0])
        # Pass 2: scaly dark Korean red-pine bark fill
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            r0, r1 = radii[i], radii[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
            for s in range(steps + 1):
                t = s / steps
                cx_p = x0 + (x1 - x0) * t
                cy_p = y0 + (y1 - y0) * t
                rr = r0 + (r1 - r0) * t
                ir = max(1, int(round(rr)))
                for dy in range(-ir, ir + 1):
                    for dx in range(-ir, ir + 1):
                        if (dx * dx) / max(0.5, rr * rr) + (dy * dy) / max(0.5, rr * rr) <= 1.0:
                            px_x = int(round(cx_p)) + dx
                            px_y = int(round(cy_p)) + dy
                            # Scaly tortoise-shell pine bark plates + top-left moonlight rim
                            plate = ((px_x // 2) + (px_y // 3)) % 3
                            if dx <= -ir + 1:
                                col = ced[3] if not reddish else brk[3]
                            elif dx < 0:
                                col = wod[3] if plate != 0 else (brk[2] if reddish else dwd[3])
                            elif plate == 0:
                                col = dwd[1]
                            else:
                                col = dwd[2] if not reddish else brk[1]
                            c.px(px_x, px_y, col)

    def draw_pine_pad(
        lobes: list[tuple[float, float, float, float]],
        bright_top: bool = True,
    ) -> None:
        """Render a horizontal multi-lobed pine-needle cloud shelf (솔잎 층 패드).
        Never an oval: overlapping flat horizontal sub-tufts + serrated radial pine needles!
        """
        # 1) Serrated dark silhouette base + needle spikes protruding from perimeter
        for lx, ly, rx, ry in lobes:
            c.ellipse(lx, ly + 0.6, rx + 1.2, ry + 1.0, ink[0])
            # Serrated pine needle clusters jutting out horizontally & upward
            for ang_deg in range(0, 360, 22):
                rad = math.radians(ang_deg)
                nx = int(round(lx + math.cos(rad) * (rx + 1.3)))
                ny = int(round(ly + math.sin(rad) * (ry + 0.8)))
                c.px(nx, ny, fol[0] if ny < ly else ink[0])
                if ang_deg in (160, 180, 200, 340, 0, 20):  # horizontal pine shelf tips!
                    nx2 = nx + (-1 if math.cos(rad) < 0 else 1)
                    c.px(nx2, ny, fol[1] if ny <= ly else ink[0])

        # 2) Deep midnight evergreen under-shadow belly
        for lx, ly, rx, ry in lobes:
            c.ellipse(lx, ly + 0.3, rx + 0.2, ry + 0.2, fol[0])
            c.ellipse(lx, ly - 0.2, rx * 0.92, ry * 0.84, mid[1])

        # 3) Mid-tone needle clusters (2-3px upward-fanning needle strokes, not flat fill)
        for lx, ly, rx, ry in lobes:
            c.ellipse(lx - 0.4, ly - 0.6, rx * 0.80, ry * 0.68, fol[2])
            for sx in range(int(lx - rx * 0.78), int(lx + rx * 0.72), 3):
                sy = int(ly - ry * 0.35 + ((sx * 7) % 3) - 1)
                c.px(sx, sy, tel[1])
                c.px(sx, sy - 1, fol[3])
                c.px(sx + 1, sy - 1, mid[2])

        # 4) Dappled misty moonlight top-left needle tuft highlights
        if bright_top:
            for idx_l, (lx, ly, rx, ry) in enumerate(lobes):
                hx0 = int(lx - rx * 0.58)
                hx1 = int(lx + rx * 0.28)
                hy_top = int(ly - ry * 0.62)
                for hx in range(hx0, hx1 + 1, 2):
                    jit = (hx + idx_l) % 2
                    c.px(hx, hy_top + jit, fol[4])
                    c.px(hx + 1, hy_top + jit + 1, mid[4])
                    if (hx - hx0) % 4 == 0:
                        c.px(hx, hy_top + jit - 1, tel[3])  # cold moonlight tip
                        c.px(hx - 1, hy_top + jit, mos[4])

    # --- Back-Deep Shadow Pine Bough Tier (behind upper trunk, y=10..23) ---
    draw_pine_pad(
        [
            (22.0, 16.5, 7.5, 3.8),
            (31.0, 15.0, 8.0, 4.0),
            (41.0, 17.0, 7.5, 3.6),
        ],
        bright_top=False,
    )

    # --- Gnarled S-Curved Korean Red-Pine Trunk & Major Crooked Boughs ---
    # Spreading gnarled surface roots (y=52..60)
    draw_thick_branch([(29, 52), (22, 57), (16, 59)], [2.8, 1.8, 1.0], reddish=False)
    draw_thick_branch([(32, 52), (31, 58), (28, 60)], [2.6, 1.7, 1.0], reddish=False)
    draw_thick_branch([(34, 52), (39, 56), (44, 58)], [2.5, 1.6, 1.0], reddish=False)

    # Main crooked S-trunk: base (32,54) -> sweeps left (26,41) -> twists right (31,27) -> crown fork (29,15)
    draw_thick_branch(
        [(32, 54), (29, 47), (26, 40), (28, 32), (31, 24), (29, 15)],
        [4.6, 4.0, 3.6, 3.2, 2.7, 2.0],
        reddish=True,
    )

    # Sweeping crooked LEFT boughs (visible in open gaps between foliage pads!)
    draw_thick_branch([(26, 39), (19, 36), (14, 37)], [2.2, 1.6, 1.1], reddish=True)
    draw_thick_branch([(28, 30), (19, 26), (11, 24)], [2.4, 1.8, 1.2], reddish=True)

    # Sweeping crooked RIGHT bough + dead jagged broken snag (고사목 가지)
    draw_thick_branch([(31, 25), (40, 22), (49, 21)], [2.3, 1.7, 1.2], reddish=True)
    # Dead bleached/weathered jagged snag on lower right (x=31..46, y=38..43)
    draw_thick_branch([(28, 42), (37, 40), (43, 41)], [1.9, 1.3, 0.8], reddish=False)
    c.line(42, 41, 46, 38, ced[4])
    c.line(43, 41, 46, 43, ced[3])
    c.px(46, 38, ced[5])

    # Eerie tattered red shamanic ribbon tied to the dead lower-right pine bough! (x=38..40, y=41..48)
    c.rect(38, 40, 39, 42, red[3])
    c.vline(38, 42, 47, red[3])
    c.vline(39, 43, 48, red[1])
    c.px(38, 41, red[4])

    # Moss patches & bark fissures on lower trunk
    for mx, my in ((29, 51), (30, 52), (28, 53), (33, 54), (25, 43)):
        c.px(mx, my, mos[3])
        c.px(mx + 1, my + 1, mos[2])
    c.vline(30, 44, 50, dwd[0])  # deep dark bark hollow fissure

    # --- 5 Distinct Tiered Horizontal Multi-Lobed Pine Needle Pads (with clear open branch gaps!) ---
    # Tier 1: High Upper Crown Shelf (x=15..49, y=3..15)
    draw_pine_pad(
        [
            (21.5, 10.5, 6.5, 3.2),
            (29.5, 8.2, 7.8, 3.6),
            (38.5, 9.5, 7.2, 3.4),
            (44.5, 11.5, 5.2, 2.7),
        ],
        bright_top=True,
    )

    # Tier 2: Dramatic Far-Left Sweeping Pine Shelf (x=3..26, y=17..27) — leaves trunk at x=27..33 exposed!
    draw_pine_pad(
        [
            (8.5, 23.0, 5.5, 2.8),
            (14.5, 21.0, 6.8, 3.4),
            (21.0, 22.5, 5.8, 3.0),
        ],
        bright_top=True,
    )

    # Tier 3: Dramatic Far-Right Sweeping Pine Shelf (x=36..60, y=14..24) — open sky gap above right snag!
    draw_pine_pad(
        [
            (41.5, 19.5, 6.0, 3.0),
            (48.5, 17.8, 7.0, 3.4),
            (55.0, 19.8, 5.2, 2.7),
        ],
        bright_top=True,
    )

    # Tier 4: Center-Front Overlapping Mid Pine Pad (x=21..41, y=23..32) — crosses upper trunk, lower trunk open!
    draw_pine_pad(
        [
            (25.5, 28.0, 5.2, 2.7),
            (31.5, 26.8, 6.0, 3.0),
            (36.8, 28.5, 4.8, 2.5),
        ],
        bright_top=True,
    )

    # Tier 5: Lower-Left Drooping Pine Bough Pad (x=5..22, y=32..40)
    draw_pine_pad(
        [
            (10.0, 36.8, 5.0, 2.5),
            (15.8, 35.5, 5.6, 2.8),
        ],
        bright_top=True,
    )

    # Fallen pine needles & tiny cone on ground left of roots
    c.px(19, 58, cha[4])
    c.px(20, 58, cha[3])
    c.rect(23, 59, 24, 60, wod[2])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w02-mtn-sign — 32x48px (2x3, Class A)
# 등산로 낡은 나무 이정표·실종 전단지 — Weathered mountain trail wooden signpost
# plastered with faded missing-person flyers.
# ---------------------------------------------------------------------------
def make_mtn_sign() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    stn = R["stone"]
    stl = R["steel"]
    mos = R["moss"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    cha = R["cha"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]

    # Grounded shadow + mossy rock cairn collar anchoring post base
    c.ellipse(15.5, 43.5, 10.5, 2.8, ink[0])
    for sx, sy, rx, ry, col_hi, col_mid in (
        (11.5, 42.5, 3.2, 1.9, stn[4], stn[2]),
        (19.5, 42.5, 3.2, 1.9, stn[3], stn[1]),
        (15.5, 43.2, 3.6, 2.0, stn[5], stn[3]),
    ):
        c.ellipse(sx, sy, rx + 0.8, ry + 0.8, ink[0])
        c.ellipse(sx, sy, rx, ry, col_mid)
        c.hline(int(sx - 1), int(sx + 1), int(sy - 1), col_hi)
    c.px(11, 42, mos[3])
    c.px(12, 43, mos[4])
    c.px(19, 43, mos[2])

    # Fallen wet missing-person flyer lying in the mud at left foot (x=3..8, y=42..45)
    c.rect(3, 42, 8, 45, ink[0])
    c.rect(4, 42, 7, 44, cwh[3])
    c.px(5, 43, red[2])
    c.px(6, 43, ink[1])

    # --- Square Weathered Timber Post (x=13..18, y=4..42) ---
    c.rect(13, 4, 18, 42, dwd[0])
    for y in range(7, 42):
        c.px(14, y, ced[4])  # 3/4 left moonlit chamfer
        c.px(15, y, wod[4])
        c.px(16, y, wod[3])
        c.px(17, y, dwd[2])
    # 3/4 Pyramidal wooden post top cap (x=12..19, y=4..7)
    c.rect(12, 4, 19, 7, dwd[0])
    c.hline(14, 17, 4, ced[5])
    c.hline(13, 18, 5, ced[4])
    c.hline(13, 18, 6, wod[2])
    c.px(17, 5, mos[3])  # moss tuft on cap

    # --- Upper Directional Trail Arrow Plank Pointing LEFT (◀ 폐사찰, x=2..21, y=9..15) ---
    c.polygon([(2, 12.5), (6, 9), (21, 9), (21, 15.5), (6, 15.5)], dwd[0])
    # 3/4 Top plank thickness (y=10)
    c.hline(6, 20, 10, ced[4])
    c.px(10, 10, mos[3])
    c.px(11, 10, mos[2])
    # Front plank face (y=11..14)
    for y in range(11, 15):
        x_start = 6 - (2 - abs(y - 12))
        c.hline(max(3, x_start), 20, y, wod[3] if y < 14 else wod[2])
    # Red Korean mountain-trail arrow tip stripe + faded white lettering
    c.vline(4, 12, 13, red[3])
    c.vline(5, 11, 13, red[4])
    for lx in (8, 10, 12, 14, 17, 19):
        c.px(lx, 12, cwh[4])
        if lx in (8, 12, 17):
            c.px(lx, 13, cwh[3])
    c.px(15, 12, aka[3])  # rusted bolt head

    # --- Second Loose Tilted Arrow Plank Pointing RIGHT (등산로 입구 ▶, x=11..29, y=16..23) ---
    # Slightly sagging down on the right by +2px (rusted loose bolt!)
    c.polygon([(11, 16), (25, 17.5), (29, 20.5), (25, 23.5), (11, 22)], dwd[0])
    for x in range(12, 26):
        dy = (x - 12) // 6
        c.px(x, 17 + dy, ced[3])  # 3/4 top edge
        c.px(x, 18 + dy, flw[3])
        c.px(x, 19 + dy, flw[2])
        c.px(x, 20 + dy, wod[2])
    # Right arrow tip with faded yellow/red trail blaze
    c.vline(26, 19, 21, cha[6])
    c.vline(27, 20, 21, red[3])
    for lx in (13, 15, 18, 20, 22):
        dy = (lx - 12) // 6
        c.px(lx, 19 + dy, cwh[4])
    c.px(16, 19, stl[2])

    # Fluttering yellow & red Korean hikers' trail ribbon tied around post (x=13..22, y=22..25)
    c.hline(13, 18, 23, red[3])
    c.line(18, 23, 22, 25, cha[6])
    c.line(18, 24, 21, 26, red[3])

    # --- Lower Notice Board Plastered with Missing-Person Flyers (실종 전단지, x=6..25, y=25..38) ---
    c.rect(6, 25, 25, 38, dwd[0])
    c.hline(7, 24, 26, ced[3])  # 3/4 top wood bevel of backing board
    c.rect(7, 27, 24, 37, dwd[2])

    # Flyer 1 (Left, fresh damp white "실종 / MISSING" poster with dark mugshot, x=8..15, y=27..36)
    c.rect(8, 27, 15, 36, cwh[4])
    c.hline(8, 15, 27, cwh[5])
    c.hline(9, 14, 28, red[3])  # bold red "실종" header banner
    # Eerie dark portrait photo box
    c.rect(10, 30, 13, 33, ink[0])
    c.rect(11, 30, 12, 31, cwh[2])  # pale blurred face inside photo
    c.hline(9, 14, 35, ink[2])  # phone number tabs at bottom
    c.px(15, 36, dwd[2])  # torn bottom-right corner

    # Flyer 2 (Right, older yellowed missing poster overlapping slightly, x=16..23, y=28..36)
    c.rect(16, 28, 23, 36, yel[4])
    c.hline(17, 22, 29, mapl[4])  # faded red header
    c.rect(18, 31, 21, 33, ink[1])  # dark photo box
    c.px(19, 31, yel[3])
    c.hline(17, 22, 35, ink[2])
    # Silver duct-tape strips holding peeling flyers onto wet wood
    c.hline(7, 9, 27, stl[4])
    c.hline(22, 24, 28, stl[4])
    c.hline(14, 17, 32, stl[5])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w02-mtn-bell — 32x48px (2x3, Class A)
# 이끼 낀 폐사찰 깨진 청동 범종 — Cracked green-patinated ancient bronze
# temple bell resting askew on mossy stones.
# ---------------------------------------------------------------------------
def make_mtn_bell() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    tel = R["teal"]
    mid = R["midori"]
    mos = R["moss"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]

    # Grounded contact shadow + collapsed temple stone & splintered beam base (y=34..46)
    c.ellipse(16.0, 42.5, 13.5, 4.0, ink[0])

    # Splintered fallen dark wood temple beam wedged under left side of bell (x=2..14, y=36..42)
    c.polygon([(2, 38), (13, 35), (14, 39), (3, 42)], dwd[0])
    c.line(3, 38, 12, 36, ced[3])  # 3/4 top beam edge
    c.line(3, 39, 13, 37, wod[3])
    c.line(3, 40, 13, 38, dwd[2])
    c.px(2, 39, ced[4])  # jagged splinter tip

    # Broken mossy granite blocks supporting & surrounding bell base (y=36..45)
    for sx, sy, rx, ry, ramp in (
        (8.5, 42.5, 4.5, 2.4, stn),
        (23.5, 41.5, 4.8, 2.5, flg),
        (15.5, 43.5, 4.8, 2.3, stn),
    ):
        c.ellipse(sx, sy, rx + 0.9, ry + 0.8, ink[0])
        c.ellipse(sx, sy, rx, ry, ramp[2])
        c.hline(int(sx - rx * 0.6), int(sx + rx * 0.2), int(sy - 1), ramp[4])
    c.rect(6, 41, 9, 42, mos[3])
    c.px(7, 41, mos[4])
    c.rect(24, 40, 27, 41, mos[2])

    # --- Ancient Korean Bronze Temple Bell (범종, resting askew ~10 deg tilt right, y=5..40) ---
    # Bell center axis tilts slightly right as y descends: cx(y) = 14.5 + (y - 12) * 0.10
    # 1) Top Dragon Loop & Cylindrical Sound Pipe (용뉴와 음통, x=11..21, y=4..12)
    # Sound tube (음통) sticking up at x=17..19, y=4..11
    c.rect(17, 4, 20, 11, ink[0])
    c.vline(18, 5, 10, tel[4])
    c.vline(19, 5, 10, mid[2])
    c.px(18, 4, mos[5])  # 3/4 top lip of sound pipe
    # Carved bronze dragon arch (용뉴, x=11..17, y=5..12)
    c.rect(11, 6, 17, 12, ink[0])
    c.hline(12, 16, 6, tel[4])
    c.hline(12, 16, 7, cha[4])  # tarnished bronze glint on dragon spine
    c.px(11, 8, tel[3])
    c.px(12, 9, cha[3])
    c.rect(13, 8, 15, 10, ink[0])  # hollow arch loop under dragon belly
    c.px(16, 8, cha[3])

    # 2) Bell Body (종신, y=11..39): domed shoulder -> barrel body -> flared mouth rim (종구)
    for y in range(11, 40):
        t = (y - 11) / 28.0
        cx_b = 14.8 + t * 2.2  # tilted askew!
        if t < 0.14:
            half_w = 5.5 + (t / 0.14) * 2.8  # domed shoulder (천판)
        elif t < 0.82:
            half_w = 8.3 + math.sin((t - 0.14) / 0.68 * math.pi * 0.75) * 1.3
        else:
            half_w = 9.4 + ((t - 0.82) / 0.18) * 1.2  # flared lower mouth lip (종구)

        x0 = int(round(cx_b - half_w))
        x1 = int(round(cx_b + half_w))
        c.px(x0 - 1, y, ink[0])
        c.px(x1 + 1, y, ink[0])

        for x in range(x0, x1 + 1):
            rel = (x - cx_b) / max(half_w, 1.0)  # -1.0 (left) .. +1.0 (right)
            # Mix green verdigris patina (teal/moss/midori) with aged dark bronze (cha/yellow)
            if y <= 14:  # 3/4 top shoulder catching misty moonlight
                col = mos[4] if rel < -0.2 else (tel[3] if rel < 0.4 else mid[2])
            elif rel < -0.68:
                col = tel[2]
            elif rel < -0.25:
                col = tel[3] if (x + y) % 3 != 0 else mos[4]  # verdigris patina highlight
            elif rel < 0.22:
                col = mid[2] if (x + y) % 2 == 0 else cha[3]   # oxidized bronze core
            elif rel < 0.65:
                col = cha[2] if y % 2 == 0 else mid[1]
            else:
                col = tel[0]  # deep bronze shadow

            # Horizontal decorative bands: 상대 (y=15..16) and 하대 (y=36..37)
            if y in (15, 36):
                col = cha[4] if rel < 0.1 else cha[2]
            elif y in (16, 37):
                col = ink[1] if (x % 2 == 0) else tel[2]
            c.px(x, y, col)

    # 3/4 Elliptical Top Dome Rim & Flared Bottom Rim Outline
    c.hline(10, 19, 11, ink[0])
    c.hline(11, 17, 12, mos[5])  # bright 3/4 shoulder highlight
    # Tilted bottom rim of bell resting on stones (y=38..41)
    for x in range(6, 28):
        ry_bot = 38 + (x - 6) // 7
        c.px(x, ry_bot, cha[3] if x < 16 else cha[1])
        c.px(x, ry_bot + 1, ink[0])

    # 3) Nine-Lotus Nipple Panel (유곽 & 유두) on left-front upper belly (x=9..15, y=18..24)
    c.frame(9, 18, 15, 24, mid[1])
    for ny in (19, 21, 23):
        for nx in (10, 12, 14):
            c.px(nx, ny, cha[5] if nx <= 12 else tel[3])

    # 4) Circular Lotus Striking Medallion (당좌, cx=14.0, cy=29.5)
    c.ellipse(14.0, 29.5, 2.6, 2.6, mid[1])
    c.ellipse(14.0, 29.5, 1.8, 1.8, cha[4])
    c.px(14, 29, yel[4])

    # 5) Dramatic Jagged Fracture Crack & Missing Rim Chunk (깨진 균열, y=22..40)
    crack_path = [(17, 22), (18, 24), (17, 26), (18, 28), (19, 30), (18, 32), (19, 34), (19, 36), (18, 38), (19, 39)]
    for cx_k, cy_k in crack_path:
        c.px(cx_k, cy_k, ink[0])
        if cy_k >= 28:
            c.px(cx_k + 1, cy_k, kur[0])  # widening split toward mouth
        if cy_k >= 34:
            c.px(cx_k - 1, cy_k, ink[0])  # missing triangular chunk at bell mouth!
            c.px(cx_k + 2, cy_k, tel[3])  # fractured bronze edge highlight
        else:
            c.px(cx_k + 1, cy_k, tel[4])

    # Broken bronze bell shard lying on mossy rock at bottom-right (x=21..25, y=42..44)
    c.polygon([(21, 43), (24, 41), (26, 43), (22, 44)], ink[0])
    c.px(23, 42, tel[3])
    c.px(24, 42, cha[4])
    c.px(22, 43, mid[2])

    # Faded yellow shamanic sealing talisman pasted across upper crack + creeping moss
    c.rect(19, 23, 21, 27, yel[3])
    c.px(20, 24, red[3])
    c.px(20, 26, red[2])
    for mx, my in ((9, 34), (10, 35), (11, 36), (8, 36), (22, 35), (23, 36)):
        c.px(mx, my, mos[3])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w02-mtn-tent — 48x32px (3x2, Class A)
# 산속 찢어진 주황색 조난 캠핑 텐트 — Collapsed weathered orange dome tent
# beside a spilled backpack and dead lantern.
# ---------------------------------------------------------------------------
def make_mtn_tent() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    soi = R["soil"]
    aka = R["aka"]
    org = R["orange"]
    cha = R["cha"]
    red = R["red"]
    nav = R["navy"]
    stl = R["steel"]
    mid = R["midori"]
    mos = R["moss"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    gls = R["glass"]
    kin = R["kinari"]

    # Grounded muddy contact shadow beneath collapsed tent & spilled gear
    c.ellipse(19.0, 24.5, 16.5, 4.8, ink[0])
    c.ellipse(38.5, 23.5, 8.0, 4.2, ink[0])
    c.ellipse(22.0, 26.0, 13.0, 3.0, soi[0])

    # --- Collapsed / Half-Caved Weathered Orange Dome Tent (x=3..34, y=5..27) ---
    # Dark waterproof navy/charcoal groundsheet tub base (x=4..33, y=21..27)
    c.polygon([(4, 23), (12, 20), (33, 22), (31, 27), (7, 27)], ink[0])
    c.polygon([(5, 23), (12, 21), (32, 23), (30, 26), (8, 26)], nav[0])
    c.hline(8, 28, 25, kur[1])

    # Asymmetric collapsed orange canopy silhouette:
    # Left dome half still hunched up (peak around x=13, y=6), right side caved & slumped low (x=25..33, y=14..24)
    canopy_pts = [
        (4, 22),
        (6, 13),
        (10, 7),
        (15, 6),
        (20, 9),
        (24, 13),  # caved-in saddle dip!
        (29, 13),
        (33, 19),
        (32, 24),
        (22, 26),
        (8, 25),
    ]
    c.polygon(canopy_pts, ink[0])

    # Inner canopy fill with 3/4 top plane vs slumped front folds
    inner_pts = [
        (5, 22),
        (7, 13),
        (10, 8),
        (15, 7),
        (19, 10),
        (24, 14),
        (28, 14),
        (32, 19),
        (31, 23),
        (22, 25),
        (8, 24),
    ]
    c.polygon(inner_pts, aka[4])

    # Shade 3/4 top left dome plane brightly in cold moonlight + muddy lower folds
    for y in range(7, 26):
        for x in range(5, 33):
            if c.get_alpha(x, y) == 255 and tuple(c.buf[y, x]) == aka[4]:
                if y <= 12 and x <= 18:
                    c.px(x, y, aka[6] if x <= 14 else aka[5])  # 3/4 top dome highlight
                elif y <= 16 and x <= 14:
                    c.px(x, y, aka[5])
                elif x >= 23 and y >= 15:
                    # Slumped caved-in right fabric trough
                    c.px(x, y, aka[2] if (x + y) % 5 != 0 else aka[3])
                elif y >= 22:
                    c.px(x, y, cha[2] if (x + y) % 3 == 0 else aka[2])  # mud-splattered skirt

    # Diagonal fabric sag creases from caved pole
    c.line(16, 10, 23, 18, aka[2])
    c.line(17, 10, 24, 18, org[3])
    c.line(24, 14, 29, 22, aka[1])
    c.line(9, 14, 7, 22, aka[3])

    # Torn dark tent entrance vestibule (half-unzipped triangular opening at front, x=14..22, y=15..25)
    c.polygon([(17, 15), (22, 24), (14, 24)], ink[0])
    c.polygon([(17, 16), (21, 24), (15, 24)], kur[0])
    # Crumpled orange door flap spilled outward onto mud (x=19..25, y=22..26)
    c.polygon([(20, 21), (25, 24), (22, 26), (19, 24)], aka[3])
    c.px(22, 24, org[3])
    # Dark dried blood / mud drag smear at tent threshold
    c.hline(16, 19, 24, red[0])
    c.px(17, 25, red[1])
    c.px(15, 23, red[1])

    # --- Jagged Claw-Like Rips Across Top-Left Canopy + Snapped Fiberglass Pole ---
    # 2 parallel slash tears on orange fabric (x=10..15, y=11..17) revealing pitch-dark interior
    c.line(10, 12, 13, 16, ink[0])
    c.line(11, 13, 13, 15, kur[0])
    c.px(10, 13, aka[6])  # curled torn fabric lip
    c.line(13, 11, 15, 14, ink[0])
    c.px(13, 12, org[4])

    # Black pole sleeve & snapped fiberglass pole splintering out at x=19..26, y=6..14
    c.line(8, 19, 14, 7, kur[1])   # intact left fiberglass pole arc
    c.line(14, 7, 21, 9, kur[1])
    # Snapped broken fiberglass rod poking sharply up into air at (21,9)->(25,6)!
    c.line(21, 9, 25, 6, ink[0])
    c.line(21, 10, 25, 7, stl[4])
    c.px(25, 6, stl[6])  # splintered fiberglass tip
    # Collapsed second pole segment lying across slumped right side
    c.line(23, 13, 31, 17, kur[1])
    c.px(27, 15, stl[4])

    # Loose guy-line cord & bent metal stake on far left (x=1..5, y=22..26)
    c.line(5, 22, 2, 25, kin[2])
    c.vline(2, 24, 26, stl[4])

    # --- Right Side: Spilled Olive Hiking Backpack (x=34..45, y=13..23) ---
    c.rect(34, 13, 45, 23, ink[0])
    # 3/4 top rounded pack body lying on its side
    c.rect(35, 14, 44, 18, mid[3])
    c.hline(36, 42, 14, mid[4])
    # Front/side pockets & black webbing straps
    c.rect(35, 19, 44, 22, mid[2])
    c.vline(38, 14, 22, kur[1])
    c.vline(42, 14, 22, kur[1])
    c.px(38, 17, stl[5])  # buckle glint
    c.px(42, 17, stl[4])
    # Open left pack mouth spilling crumpled blue jacket & white gauze onto dirt (x=32..36, y=18..23)
    c.rect(33, 18, 35, 21, blu[3])
    c.px(34, 18, blu[4])
    c.rect(32, 21, 34, 22, cwh[4])
    c.px(33, 22, red[2])  # stained bandage corner

    # --- Right Foreground: Toppled Dead Camping Lantern (x=32..39, y=24..29) ---
    c.rect(32, 24, 39, 29, ink[0])
    c.rect(33, 25, 34, 28, kur[2])   # lantern cap lying left
    c.rect(35, 25, 37, 28, gls[1])   # unlit cold dark glass globe
    c.px(35, 25, gls[4])             # cold moonlight glass reflection (dead, zero warm light!)
    c.px(36, 26, cwh[2])
    c.vline(38, 25, 28, kur[2])      # lantern base
    c.px(40, 26, stl[3])             # wire bail handle lying flat

    # Damp moss & mud flecks around abandoned camp
    c.px(9, 26, mos[2])
    c.px(27, 25, mos[3])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w02-mtn-brdg — 64x32px (4x2, Class A)
# 계곡 위 낡고 썩은 목재 구름다리 — Swaying weathered timber creek footbridge
# missing two planks over dark rocks.
# ---------------------------------------------------------------------------
def make_mtn_brdg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    stw = R["straw"]
    cha = R["cha"]
    mos = R["moss"]
    gls = R["glass"]
    nav = R["navy"]
    red = R["red"]

    # --- Dark Rocky Creek Gorge & Cold Stream Water Beneath Span (x=2..61, y=15..30) ---
    c.rect(10, 17, 53, 29, ink[0])
    c.rect(13, 19, 50, 28, nav[0])
    # Cold dark mountain stream water & misty foam glints in chasm (x=16..47, y=21..29)
    for wy in range(21, 29):
        for wx in range(16, 48):
            if (wx + wy * 3) % 7 == 0:
                c.px(wx, wy, gls[1])
            elif (wx * 2 + wy) % 13 == 0:
                c.px(wx, wy, gls[2])
    c.hline(22, 25, 24, gls[4])  # eerie moonlight ripple under missing plank 1
    c.hline(37, 40, 26, gls[3])  # ripple under missing plank 2
    c.px(30, 27, gls[4])

    # Jagged wet creek boulders jutting out in gorge & at both banks
    for bx, by, rx, ry, ramp, mossy in (
        (5.5, 22.5, 4.8, 4.5, stn, True),
        (9.5, 25.5, 4.5, 3.5, flg, True),
        (19.0, 27.0, 3.8, 2.4, stn, False),
        (32.5, 27.5, 4.2, 2.2, flg, True),
        (45.0, 26.8, 3.6, 2.4, stn, False),
        (54.5, 25.5, 4.5, 3.5, flg, True),
        (58.5, 22.5, 4.8, 4.5, stn, True),
    ):
        c.ellipse(bx, by, rx + 0.9, ry + 0.8, ink[0])
        c.ellipse(bx, by, rx, ry, ramp[1])
        c.ellipse(bx - 0.7, by - 0.8, rx * 0.65, ry * 0.55, ramp[3])
        if mossy:
            c.px(int(bx - 1), int(by - 1), mos[3])
            c.px(int(bx), int(by - 1), mos[2])

    def sag_y(x: int) -> int:
        """Catenary suspension sag across x=6..57 (0px at ends -> +3px at center x=31.5)."""
        norm = (x - 31.5) / 25.5
        return int(round(3.0 * max(0.0, 1.0 - norm * norm)))

    # --- Back Suspension Rope Handrail & Back Stanchion Posts (drawn before deck!) ---
    back_posts = [7, 20, 32, 44, 56]
    for px_p in back_posts:
        sy = sag_y(px_p)
        top_y = 3 + sy
        bot_y = 13 + sy
        c.rect(px_p - 1, top_y, px_p + 1, bot_y, dwd[0])
        c.vline(px_p, top_y + 1, bot_y, wod[3])
        c.px(px_p, top_y, ced[5])  # 3/4 post top plane

    # Back top handrail rope & mid safety rope
    for x in range(7, 57):
        ry_top = 4 + sag_y(x) + (1 if 12 < x < 51 and x % 12 in (5, 6, 7) else 0)
        c.px(x, ry_top, stw[3])
        c.px(x, ry_top + 1, dwd[0])
        ry_mid = 8 + sag_y(x)
        if not (35 <= x <= 41):  # snapped mid-rope section on back right!
            c.px(x, ry_mid, cha[4])

    # Longitudinal support timber/cable stringers running under plank deck
    for x in range(5, 59):
        sy = sag_y(x)
        c.px(x, 12 + sy, dwd[1])
        c.px(x, 20 + sy, dwd[0])
        c.px(x, 19 + sy, cha[3])

    # --- 3/4 Weathered Timber Plank Deck (x=6..57, 13 plank slots; slots 4 and 9 MISSING!) ---
    # Each plank slot is 4px pitch (3px plank + 1px dark gap)
    slot_xs = list(range(6, 56, 4))  # 13 slots: indices 0..12
    for idx, px0 in enumerate(slot_xs):
        sy = sag_y(px0 + 1)
        y_top = 11 + sy
        y_bot = 19 + sy

        if idx == 4:
            # MISSING PLANK #1 (x=22..24): completely gone, jagged splinter stubs at top/bottom!
            c.rect(px0, y_top, px0 + 2, y_top + 1, dwd[0])
            c.px(px0 + 1, y_top, ced[4])
            c.rect(px0, y_bot - 1, px0 + 2, y_bot, dwd[0])
            c.px(px0, y_bot - 1, wod[3])
            continue

        if idx == 8:
            # MISSING / SHATTERED PLANK #2 (x=38..40): broken half-plank hanging over abyss!
            c.rect(px0, y_top, px0 + 2, y_top + 3, dwd[0])
            c.px(px0, y_top + 1, ced[3])
            c.px(px0 + 1, y_top + 1, wod[3])
            c.px(px0 + 1, y_top + 2, ced[4])  # jagged splintered break
            continue

        # Intact weathered 3/4 deck plank (x=px0..px0+2, top plane y_top..y_bot, front thickness y_bot+1)
        tilt_jit = (1 if idx in (3, 7) else 0)  # loose uneven planks
        yt = y_top + tilt_jit
        yb = y_bot + tilt_jit
        c.rect(px0 - 1, yt, px0 + 3, yb + 2, dwd[0])

        ramp = ced if idx % 3 == 0 else (flw if idx % 2 == 0 else wod)
        for y in range(yt + 1, yb + 1):
            c.px(px0, y, ramp[4])      # left highlight edge of plank
            c.px(px0 + 1, y, ramp[3])  # plank top center
            c.px(px0 + 2, y, ramp[2])  # right plank grain
        # 1px front plank thickness face at bottom
        c.hline(px0, px0 + 2, yb + 1, dwd[2])
        # Rusted nail dots & damp moss spots on old planks
        c.px(px0 + 1, yt + 1, ink[1])
        c.px(px0 + 1, yb - 1, ink[1])
        if idx in (0, 1, 6, 11, 12):
            c.px(px0 + 2, yb, mos[3])

    # Stone & Earth Bridge Abutment Approaches on Far Left (x=1..6) & Far Right (x=57..62)
    for ax0, ax1 in ((1, 6), (57, 62)):
        c.rect(ax0, 11, ax1, 21, ink[0])
        c.rect(ax0 + 1, 12, ax1 - 1, 18, stn[3])
        c.hline(ax0 + 1, ax1 - 1, 12, stn[5])
        c.hline(ax0 + 1, ax1 - 1, 19, stn[2])
        c.px(ax0 + 2, 17, mos[3])

    # --- Front Suspension Rope Handrail & Front Stanchion Posts (overlapping deck front!) ---
    front_posts = [7, 20, 32, 44, 56]
    for px_p in front_posts:
        sy = sag_y(px_p)
        top_y = 8 + sy
        bot_y = 21 + sy
        c.rect(px_p - 1, top_y, px_p + 1, bot_y, dwd[0])
        c.vline(px_p, top_y + 1, bot_y - 1, ced[3] if px_p < 35 else wod[3])
        c.px(px_p, top_y, ced[5])  # 3/4 post top

    # Front braided hemp handrail rope + frayed broken rope tail near missing plank #2
    for x in range(7, 57):
        ry = 10 + sag_y(x) + (1 if x % 13 in (6, 7) else 0)
        c.px(x, ry, stw[4])
        c.px(x, ry + 1, cha[3])
    # Snapped dangling rope end hanging down at x=39, y=14..21
    c.vline(39, 14, 20, stw[3])
    c.px(40, 20, stw[4])
    c.px(38, 19, cha[4])

    # Tattered red warning/talisman cloth tied to left front bridge post (x=6..8, y=11..17)
    c.rect(5, 11, 6, 13, red[3])
    c.vline(5, 13, 16, red[4])
    c.px(4, 16, red[2])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w02-mtn-lnt — 32x32px (2x2, Class A)
# 폐사찰 쓰러진 이끼 낀 화강암 석등 — Toppled mossy granite temple lantern
# half-buried in forest ferns.
# ---------------------------------------------------------------------------
def make_mtn_lnt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    soi = R["soil"]
    mos = R["moss"]
    fol = R["foliage"]
    mid = R["midori"]
    yel = R["yellow"]

    # Grounded forest floor shadow & half-buried earth cradle
    c.ellipse(16.5, 25.0, 13.5, 4.5, ink[0])
    c.ellipse(19.0, 25.5, 10.5, 3.2, soi[0])

    def draw_fern_clump(cx_f: int, cy_f: int, fronds: list[tuple[int, int, RGBA, RGBA]]) -> None:
        """Draw crisp serrated forest fern fronds (고사리/양치식물)."""
        c.px(cx_f, cy_f, fol[0])
        for dx, dy, col_main, col_tip in fronds:
            steps = max(abs(dx), abs(dy), 1)
            for s in range(1, steps + 1):
                fx = cx_f + int(round(dx * s / steps))
                fy = cy_f + int(round(dy * s / steps))
                c.px(fx, fy, col_tip if s == steps else col_main)
                # Tiny serrated pinnae leaflets along frond stem
                if s % 2 == 1 and s < steps:
                    if abs(dx) >= abs(dy):
                        c.px(fx, fy - 1, col_tip)
                        c.px(fx, fy + 1, fol[1])
                    else:
                        c.px(fx - 1, fy, col_tip)
                        c.px(fx + 1, fy, fol[1])

    # Back-layer forest ferns behind fallen lantern (y=5..14)
    draw_fern_clump(
        22,
        11,
        [
            (-4, -4, mid[3], mid[5]),
            (0, -5, fol[3], mos[4]),
            (5, -4, mid[2], mid[4]),
            (6, -1, fol[2], mid[3]),
        ],
    )
    draw_fern_clump(
        10,
        13,
        [
            (-5, -3, fol[2], mid[4]),
            (-2, -5, mid[3], mos[4]),
            (2, -4, fol[2], fol[4]),
        ],
    )

    # --- Left: Broken Upright Granite Pedestal Stub (하대석·간주석 그루터기, x=3..11, y=13..26) ---
    # Carved lotus granite base slab (하대석, x=2..12, y=21..26)
    c.rect(2, 21, 12, 26, ink[0])
    c.hline(3, 11, 22, stn[5])  # 3/4 top lotus rim
    c.rect(3, 23, 11, 25, stn[3])
    for lx in (4, 7, 10):
        c.px(lx, 23, stn[4])  # carved lotus petal bumps
        c.px(lx, 25, stn[1])
    c.px(3, 25, mos[3])
    c.px(4, 25, mos[4])

    # Snapped octagonal column shaft stub (간주석, x=4..10, y=13..22)
    c.rect(4, 13, 10, 22, ink[0])
    for y in range(15, 22):
        c.px(5, y, stn[4])
        c.px(6, y, con[5] if y % 2 == 0 else stn[5])  # speckled Korean granite
        c.px(7, y, stn[3])
        c.px(8, y, pav[2])
        c.px(9, y, stn[1])
    # Jagged diagonal fractured granite top plane (y=13..15)
    c.hline(5, 8, 14, con[6])
    c.px(9, 15, stn[5])
    c.px(6, 15, stn[4])
    c.px(8, 16, mos[3])

    # --- Right: Toppled Stone Lantern Head Lying on Its Side (화사석 + 옥개석 + 보주, x=11..29, y=9..26) ---
    # 1) Fallen hollow octagonal fire-chamber block (화사석, x=11..19, y=14..25)
    c.polygon([(11, 16), (17, 14), (20, 17), (19, 25), (12, 25)], ink[0])
    c.polygon([(12, 16), (17, 15), (19, 17), (18, 24), (12, 24)], stn[3])
    # Moonlit top-left granite bevel + speckled grain
    c.line(12, 16, 17, 15, con[5])
    c.line(12, 17, 17, 16, stn[5])
    c.px(13, 18, pav[2])
    c.px(17, 22, stn[1])
    # Pitch-dark rectangular lantern light window (화창) choked with dirt & unlit wax stub
    c.rect(13, 18, 16, 22, ink[0])
    c.rect(14, 19, 15, 21, kur[0])
    c.px(14, 21, yel[3])  # cold dead wax stub inside

    # 2) Heavy Carved Four-Eave Granite Roof (옥개석) tilted sideways on right (x=17..26, y=9..26)
    c.polygon([(18, 10), (22, 9), (26, 14), (25, 24), (20, 26), (17, 22), (17, 14)], ink[0])
    c.polygon([(19, 11), (22, 10), (25, 14), (24, 23), (20, 25), (18, 21), (18, 14)], stn[3])
    # Upturned carved granite corner eaves (귀꽃) & ridged roof planes catching moonlight
    c.px(18, 9, ink[0])
    c.px(19, 10, con[6])  # upturned top-left eave tip!
    c.line(19, 11, 22, 10, con[5])
    c.line(19, 12, 24, 14, stn[5])
    c.line(18, 16, 24, 17, stn[4])  # tilted granite roof hip ridge
    c.line(18, 17, 24, 18, pav[2])
    for sy in range(19, 25):
        for sx in range(19, 25):
            if c.get_alpha(sx, sy) == 255 and tuple(c.buf[sy, sx]) != ink[0]:
                c.px(sx, sy, stn[2] if (sx + sy) % 2 == 0 else pav[1])

    # 3) Carved Lotus Jewel Finial (보주) pointing right-downward in the dirt (x=25..29, y=15..20)
    c.ellipse(27.2, 17.5, 2.3, 2.3, ink[0])
    c.ellipse(27.0, 17.5, 1.5, 1.5, stn[4])
    c.px(27, 16, con[6])

    # Thick velvety forest moss blanketing upper surface of toppled stone lantern
    for mx, my, mc in (
        (14, 15, mos[3]),
        (15, 15, mos[4]),
        (16, 16, mos[3]),
        (20, 11, mos[4]),
        (21, 11, mos[5]),
        (21, 12, mos[3]),
        (22, 12, mos[4]),
        (22, 13, mos[2]),
        (23, 13, mos[3]),
    ):
        c.px(mx, my, mc)

    # --- Foreground Forest Ferns Half-Burying Fallen Base (y=22..30) ---
    draw_fern_clump(
        7,
        27,
        [
            (-4, -3, fol[2], mid[4]),
            (0, -4, mid[3], mos[4]),
            (4, -2, fol[2], mid[3]),
        ],
    )
    draw_fern_clump(
        18,
        27,
        [
            (-5, -3, mid[3], mos[5]),
            (-1, -4, fol[3], mid[4]),
            (4, -3, mid[2], mid[4]),
            (7, -1, fol[2], mos[3]),
        ],
    )
    # Dirt clods lapping over lower edge of half-buried lantern roof
    c.hline(19, 24, 25, soi[1])
    c.hline(20, 23, 26, soi[2])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w02-mtn-mud — 48x32px (3x2, Class C, decal)
# 안개 숲 진흙길 발자국·낙엽(바닥) — Walkable damp dark forest mud trail
# marked with boot prints and dead leaves.
# ---------------------------------------------------------------------------
def make_mtn_mud() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    soi = R["soil"]
    ear = R["earth"]
    wod = R["wood"]
    stn = R["stone"]
    gls = R["glass"]
    asp = R["asphalt"]
    cha = R["cha"]
    mapl = R["maple"]
    org = R["orange"]
    yel = R["yellow"]
    mos = R["moss"]

    # Class C walkable floor decal: flat organic mud trail patch, NO vertical drop-shadow wall!
    # Build irregular organic mountain mud patch from overlapping horizontal mud lobes
    mud_lobes = [
        (10.5, 17.5, 8.2, 6.2),
        (19.0, 15.5, 10.5, 7.8),
        (28.5, 16.5, 10.8, 7.6),
        (37.5, 14.8, 8.0, 6.0),
        (14.5, 12.0, 6.5, 4.2),
        (33.0, 20.5, 7.2, 4.5),
    ]
    for lx, ly, rx, ry in mud_lobes:
        c.ellipse(lx, ly, rx, ry, soi[1])

    # Feathered irregular mud spatters & edge notches so silhouette looks natural on any ground tile
    spatters = [
        (3, 18, soi[1]), (4, 15, soi[2]), (6, 11, ear[1]), (8, 24, soi[1]),
        (15, 25, soi[2]), (22, 7, ear[1]), (25, 25, soi[1]), (31, 8, soi[2]),
        (40, 21, soi[1]), (44, 13, ear[0]), (45, 15, soi[1]), (39, 9, soi[2]),
    ]
    for sx, sy, scol in spatters:
        c.px(sx, sy, scol)
        c.px(sx + 1, sy, scol)

    # Organic damp mud surface texture (rich wet dark center + slightly drier earth edge)
    for y in range(4, 28):
        for x in range(2, 46):
            if c.get_alpha(x, y) != 255:
                continue
            # Check if near outer decal border (1-2px inward)
            edge = (
                c.get_alpha(x - 1, y) == 0
                or c.get_alpha(x + 1, y) == 0
                or c.get_alpha(x, y - 1) == 0
                or c.get_alpha(x, y + 1) == 0
            )
            hval = (x * 17 + y * 31 + (x * y)) % 11
            if edge:
                c.px(x, y, ear[1] if hval < 5 else soi[2])
            else:
                if hval in (0, 1):
                    c.px(x, y, soi[0])  # deep wet mud hollow
                elif hval in (2, 3, 4):
                    c.px(x, y, wod[1])
                elif hval in (5, 6, 7):
                    c.px(x, y, soi[1])
                elif hval in (8, 9):
                    c.px(x, y, soi[2])
                else:
                    c.px(x, y, ear[1])

    # Shallow cold rainwater film collecting in central mud rut (x=17..29, y=14..19)
    c.ellipse(23.0, 16.5, 5.2, 2.2, asp[0])
    c.ellipse(23.0, 16.5, 3.8, 1.4, gls[0])
    c.hline(21, 23, 16, gls[2])
    c.px(22, 16, gls[4])  # tiny cold moonlight water glint

    # --- 6 Sunken Boot Prints Marching Diagonally Across the Mud Trail (진흙 발자국) ---
    def stamp_boot_print(bx: int, by: int, wet: bool = False) -> None:
        # Raised squelched mud rim on top-left of sunken print
        c.hline(bx, bx + 4, by - 1, soi[3])
        c.px(bx - 1, by, ear[2])
        # Sunken sole (3px) + 1px arch bridge + heel (2px)
        c.rect(bx, by, bx + 1, by + 1, wod[0])      # heel depression
        c.px(bx + 2, by, soi[1])                    # arch rib
        c.rect(bx + 3, by, bx + 5, by + 1, ink[0])  # deep forefoot tread depression
        c.hline(bx, bx + 4, by + 2, soi[0])
        if wet:
            c.px(bx + 4, by, gls[2])  # rainwater seeping into fresh footprint!
            c.px(bx + 1, by, gls[1])

    # Alternating left/right stride tracks walking left -> right
    stamp_boot_print(6, 18, wet=False)
    stamp_boot_print(13, 14, wet=True)
    stamp_boot_print(19, 19, wet=True)
    stamp_boot_print(26, 13, wet=False)
    stamp_boot_print(32, 18, wet=True)
    stamp_boot_print(38, 13, wet=False)

    # --- Scattered Wet Dead Autumn Leaves, Pine Twigs & Small Pebbles Pressed Flat ---
    def draw_dead_leaf(lx: int, ly: int, hi: RGBA, mid_c: RGBA, stem: RGBA) -> None:
        c.px(lx, ly, hi)
        c.px(lx + 1, ly, mid_c)
        c.px(lx, ly + 1, mid_c)
        c.px(lx - 1, ly + 1, stem)

    draw_dead_leaf(9, 12, cha[6], cha[4], wod[1])
    draw_dead_leaf(16, 22, mapl[4], mapl[2], wod[0])
    draw_dead_leaf(23, 10, org[3], cha[3], soi[0])
    draw_dead_leaf(29, 22, cha[5], cha[3], wod[1])
    draw_dead_leaf(35, 10, mapl[3], red_leaf := mapl[1], wod[0])
    draw_dead_leaf(41, 17, yel[3], cha[4], soi[1])

    # Fallen wet pine twig (x=15..19, y=10..12)
    c.line(15, 10, 19, 12, wod[0])
    c.px(16, 10, cha[4])
    c.px(18, 11, mos[2])

    # Embedded small grey forest pebbles & damp edge moss specks
    for px_s, py_s in ((11, 21), (24, 21), (34, 15)):
        c.px(px_s, py_s, stn[4])
        c.px(px_s + 1, py_s, stn[2])
    for mx, my in ((7, 14), (18, 9), (28, 24), (37, 21)):
        c.px(mx, my, mos[2])
        c.px(mx + 1, my, mos[3])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w02-mtn-tot", 2, 3, "Class A", make_mtn_tot),
    ("oz-w02-mtn-cairn", 2, 3, "Class B", make_mtn_cairn),
    ("oz-w02-mtn-shrn", 3, 3, "Class A", make_mtn_shrn),
    ("oz-w02-mtn-tree", 4, 4, "Class B", make_mtn_tree),
    ("oz-w02-mtn-sign", 2, 3, "Class A", make_mtn_sign),
    ("oz-w02-mtn-bell", 2, 3, "Class A", make_mtn_bell),
    ("oz-w02-mtn-tent", 3, 2, "Class A", make_mtn_tent),
    ("oz-w02-mtn-brdg", 4, 2, "Class A", make_mtn_brdg),
    ("oz-w02-mtn-lnt", 2, 2, "Class A", make_mtn_lnt),
    ("oz-w02-mtn-mud", 3, 2, "Class C (decal)", make_mtn_mud),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 312, 360
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz02_hospital_school_quarantine - Batch oz02_b08 Abandoned Mountain Temple & Misty Trail (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(27, 32, 43, 255), outline=(62, 72, 92, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 59, 74, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(92, 104, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 45, 58, 255), outline=(94, 106, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
