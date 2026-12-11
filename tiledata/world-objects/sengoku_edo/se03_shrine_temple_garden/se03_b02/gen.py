#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se03_b02.

World: sengoku_edo / Category: se03_shrine_temple_garden / Batch: se03_b02
Title: 고찰 불당·석탑·범종·지장보살·향로 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Strict 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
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
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _cand in (OBJGEN_ROOT / "src", OBJGEN_ROOT):
    if _cand.exists() and str(_cand) not in sys.path:
        sys.path.insert(0, str(_cand))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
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
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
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

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def paint_moss_cluster(
    c: Canvas,
    cx: int,
    cy: int,
    lobes: list[tuple[int, int, int]],
    seed: int = 0,
) -> None:
    """Paint irregular multi-lobed velvet moss puffs (never smooth ovals)."""
    mos = R["moss"]
    mid = R["midori"]
    pts: set[tuple[int, int]] = set()
    for lx, ly, r in lobes:
        for dy in range(-r - 1, r + 2):
            for dx in range(-r - 1, r + 2):
                px_x = cx + lx + dx
                px_y = cy + ly + dy
                h = ((px_x * 37 + px_y * 17 + seed * 13) & 7)
                dist = abs(dx) * 0.9 + abs(dy) * 1.15
                limit = r + (0.45 if h in (1, 4, 6) else (-0.25 if h == 0 else 0.1))
                if dist <= limit:
                    pts.add((px_x, px_y))

    for x, y in pts:
        has_top = (x, y - 1) in pts
        has_left = (x - 1, y) in pts
        has_bot = (x, y + 1) in pts
        h = ((x * 23 + y * 41 + seed * 7) & 7)
        if not has_top and not has_left:
            col = mos[4] if h < 5 else mid[5]
        elif not has_bot:
            col = mos[1] if h < 4 else mid[1]
        elif not has_top:
            col = mos[3] if h < 5 else mos[4]
        else:
            col = mos[2] if h < 4 else (mid[3] if h < 7 else mos[3])
        c.px(x, y, col)


# ---------------------------------------------------------------------------
# 1. se-w03-tmp-bud (3x4 = 48x64, Class A)
# 연화좌 위 황금 불상·광배 장엄 제단
# Serene gilded wooden temple statue seated atop a carved lotus pedestal with golden halo.
# ---------------------------------------------------------------------------
def make_tmp_bud() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kur = R["kuro"]
    dwd = R["darkwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    mapl = R["maple"]
    nav = R["navy"]
    mid = R["midori"]
    fol = R["foliage"]
    pnk = R["pink"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath Shumidan altar dais
    c.rect(4, 61, 43, 62, asp[0])
    c.hline(6, 41, 63, asp[1])

    # --- 1) Shumidan Buddhist Sanctuary Altar Dais (x=4..43, y=46..61) ---
    c.rect(4, 46, 43, 61, kur[0])
    c.px(4, 46, None)
    c.px(43, 46, None)

    # 3/4 Top altar deck (y=46..51) with black-urushi frame & crimson brocade sanctuary mat
    c.hline(5, 42, 46, kur[3])
    c.rect(5, 47, 42, 51, kur[2])
    c.hline(5, 38, 47, kur[4])
    c.rect(7, 48, 40, 50, mapl[2])
    c.hline(7, 36, 48, red[3])
    c.frame(7, 48, 40, 50, cha[5])

    # Overhanging front cornice & gilded molding (y=52..53)
    c.hline(4, 43, 52, kur[5])
    c.hline(4, 43, 53, cha[6])
    for gx in (4, 5, 42, 43):
        c.px(gx, 52, org[5])
        c.px(gx, 53, cha[7])

    # Carved front waist with 3 recessed gilded lotus-scroll panels (y=54..59)
    c.rect(5, 54, 42, 59, kur[1])
    for px0, px1 in ((7, 16), (19, 28), (31, 40)):
        c.rect(px0, 55, px1, 58, mapl[1])
        c.frame(px0, 55, px1, 58, kur[2])
        cx_p = (px0 + px1) // 2
        c.hline(px0 + 2, px1 - 2, 56, cha[5])
        c.px(cx_p, 56, yel[5])
        c.px(cx_p + 1, 56, cha[7])
        c.px(cx_p - 1, 57, org[4])
        c.px(cx_p + 2, 57, cha[6])

    # Carved bracket feet & floor cutouts (y=60..61)
    c.hline(4, 43, 60, kur[2])
    for bx in (5, 6, 23, 24, 41, 42):
        c.px(bx, 60, cha[6])
    c.rect(10, 60, 19, 61, asp[0])
    c.rect(28, 60, 37, 61, asp[0])

    # --- 2) Multi-Tiered Octagonal Golden Lotus Pedestal (Renge-za, x=11..36, y=34..49) ---
    # Octagonal stepped lower bronze-gold base (y=44..49)
    c.rect(12, 46, 35, 49, dwd[1])
    c.rect(13, 46, 34, 48, cha[4])
    c.hline(13, 29, 46, cha[7])
    c.hline(13, 34, 47, org[4])
    c.hline(14, 33, 49, cha[2])

    # Constricted jewel-beaded waist (Shikishi, y=42..45)
    c.rect(15, 42, 32, 45, cha[2])
    c.rect(16, 43, 31, 44, cha[5])
    for jx in range(17, 31, 3):
        c.px(jx, 43, yel[5] if jx < 25 else cha[7])
        c.px(jx + 1, 44, red[3])

    # Sculpted upturned Golden Lotus Petals (Renben, y=34..42, x=11..36)
    c.ellipse(23.5, 38.0, 12.5, 4.5, cha[2])
    # Top 3/4 flat lotus seed-pod seat rim (Ukena) visible around knees
    c.ellipse(23.5, 36.2, 11.2, 2.8, mid[3])
    c.ellipse(23.5, 36.0, 10.2, 2.2, cha[6])
    # Individual carved lotus petals fanning across front & sides
    petal_specs = [
        (13, 36, 3, True),
        (16, 37, 3, True),
        (20, 38, 3, True),
        (24, 38, 3, False),
        (28, 38, 3, False),
        (32, 37, 3, False),
        (35, 36, 2, False),
    ]
    for pcx, pcy, pw, is_left in petal_specs:
        for dy in range(-2, 4):
            w_row = max(0, pw - abs(dy))
            for dx in range(-w_row, w_row + 1):
                px_x = pcx + dx
                px_y = pcy + dy
                if abs(dx) == w_row or dy == 3:
                    pcol = cha[2]
                elif dy <= -1:
                    pcol = yel[5] if is_left else cha[7]
                elif dx <= 0 and is_left:
                    pcol = org[5]
                else:
                    pcol = org[4] if dy <= 1 else cha[5]
                c.px(px_x, px_y, pcol)

    # --- 3) Openwork Flaming Golden Mandorla Halo (Funagata-kohai, x=8..39, y=2..35) ---
    # Boat-shaped pointed arch aureole silhouette
    for y in range(2, 36):
        if y < 18:
            t = (y - 2) / 16.0
            half_w = int(round(1.2 + 13.3 * math.sin(t * math.pi * 0.5)))
        else:
            t = (y - 18) / 18.0
            half_w = int(round(14.5 - 3.5 * (t * t)))
        xl = 24 - half_w
        xr = 23 + half_w
        for x in range(xl, xr + 1):
            dist_edge = min(x - xl, xr - x)
            if dist_edge == 0:
                c.px(x, y, cha[2])
            elif dist_edge == 1:
                c.px(x, y, yel[5] if (x < 24 and y < 22) else org[4])
            elif dist_edge == 2:
                c.px(x, y, cha[7] if x < 24 else cha[5])
            else:
                # Recessed openwork bronze sanctuary lattice inside mandorla
                c.px(x, y, dwd[1] if (x + y) % 2 == 0 else cha[2])

    # Ascending sculpted outer flame tongues (Kaen) flickering along left & right halo edges
    flame_tips = [
        (23, 1, yel[5]), (24, 1, org[5]),
        (17, 5, yel[5]), (16, 6, org[5]), (30, 5, org[5]), (31, 6, cha[6]),
        (12, 10, yel[5]), (11, 11, org[5]), (35, 10, org[5]), (36, 11, cha[6]),
        (9, 15, yel[5]), (8, 16, org[5]), (9, 16, cha[7]), (38, 15, org[4]), (39, 16, cha[5]),
        (8, 21, org[5]), (8, 20, yel[5]), (39, 21, cha[6]), (39, 20, org[4]),
        (9, 26, org[5]), (8, 25, cha[7]), (38, 26, cha[5]), (39, 25, org[3]),
        (10, 31, cha[6]), (37, 31, cha[4]),
    ]
    for fx, fy, fc in flame_tips:
        c.px(fx, fy, fc)

    # Inner circular Head Nimbus (Zu-ko) & Body Nimbus (Shin-ko) with radiating lotus spokes
    for deg in range(0, 360, 6):
        rad = math.radians(deg)
        # Body halo ring around (23.5, 25.0)
        bx = int(round(23.5 + 9.5 * math.cos(rad)))
        by = int(round(25.0 + 8.0 * math.sin(rad)))
        if 10 <= by <= 34:
            c.px(bx, by, cha[6] if bx < 24 else cha[5])
        # Head halo ring around (23.5, 14.5)
        hx = int(round(23.5 + 7.2 * math.cos(rad)))
        hy = int(round(14.5 + 6.8 * math.sin(rad)))
        c.px(hx, hy, yel[5] if hx < 24 else org[4])

    for spoke_deg in range(0, 360, 45):
        srad = math.radians(spoke_deg)
        for r_step in (4.5, 5.8):
            sx = int(round(23.5 + r_step * math.cos(srad)))
            sy = int(round(14.5 + r_step * math.sin(srad)))
            c.px(sx, sy, cha[7])

    # --- 4) Serene Gilded Seated Buddha Statue (Nyorai, x=14..33, y=9..36) ---
    # Crossed lotus-posture legs (Kekka-fuza, y=29..36, x=14..33)
    c.ellipse(23.5, 33.0, 9.5, 3.3, dwd[1])
    c.ellipse(23.5, 32.8, 8.6, 2.5, org[4])
    # Sunlit left knee & draped golden kesa pleats
    c.ellipse(18.5, 32.5, 3.6, 1.8, cha[7])
    c.hline(16, 20, 32, yel[5])
    c.ellipse(28.5, 32.8, 3.5, 1.7, cha[5])
    c.hline(20, 27, 34, cha[3])
    c.hline(21, 26, 33, org[5])

    # Torso, shoulders & flowing gilded monastic robe (y=19..30, x=16..31)
    for y in range(19, 31):
        hw = 6 + (y - 19) // 3
        xl, xr = 24 - hw, 23 + hw
        c.px(xl, y, dwd[1])
        c.px(xr, y, dwd[1])
        for x in range(xl + 1, xr):
            if x < 21:
                col = yel[5] if (x == xl + 1 and y < 25) else cha[7]
            elif x > 26:
                col = cha[5] if y > 23 else org[4]
            else:
                # Exposed golden chest & diagonal monastic robe collar
                if y <= 23 and abs(x - 23.5) <= 2.0:
                    col = yel[4]
                elif (x + y) % 3 == 0:
                    col = cha[5]
                else:
                    col = org[5] if x <= 24 else org[4]
            c.px(x, y, col)

    # Diagonal kesa sash fold & Zenjo-in meditation mudra hands resting in lap (y=28..31)
    c.line(19, 20, 24, 26, cha[4])
    c.line(28, 20, 24, 25, cha[4])
    c.rect(21, 28, 26, 30, cha[2])
    c.hline(21, 26, 29, yel[5])
    c.hline(22, 25, 30, org[5])

    # Serene Gilded Head, Elongated Earlobes & Blue-Black Rahotsu Curls (y=9..19, x=19..28)
    # Neck
    c.rect(22, 18, 25, 19, org[4])
    c.hline(22, 24, 18, cha[7])
    # Compassionate elongated earlobes
    c.vline(19, 14, 17, cha[6])
    c.px(19, 18, org[4])
    c.vline(28, 14, 17, cha[5])
    c.px(28, 18, cha[4])

    # Golden face (x=20..27, y=12..18)
    c.rect(20, 12, 27, 17, cha[7])
    c.hline(21, 26, 18, org[4])
    c.rect(20, 13, 23, 16, yel[5])   # soft top-left golden radiance
    # Closed serene downcast eyes, white-gold Byakugo urna jewel & gentle mouth
    c.hline(21, 22, 15, cha[3])
    c.hline(25, 26, 15, cha[3])
    c.px(23, 13, whi[6])             # sacred urna forehead jewel
    c.hline(23, 24, 17, org[3])

    # Snail-shell dark hair curls (Rahotsu) & domed Ushnisha crown (y=8..13)
    c.rect(19, 11, 28, 12, kur[1])
    c.rect(20, 10, 27, 11, kur[1])
    c.rect(21, 8, 26, 9, kur[1])
    c.hline(22, 25, 8, kur[2])
    for hy in range(8, 13):
        for hx in range(19, 29):
            if c.buf[hy, hx, 3] == 255 and tuple(c.buf[hy, hx]) in (kur[1], kur[2]):
                if (hx + hy) % 2 == 0 and hx < 27:
                    c.px(hx, hy, kur[3])
    c.px(23, 10, yel[5])             # sacred hair-crown jewel (nikkei-shu)
    c.px(24, 10, org[5])

    # --- 5) Sanctuary Altar Offerings Flanking Lotus Pedestal (y=41..49) ---
    # Left: Brass flower vase (Hanatate) with sacred pink lotus bud & emerald leaf
    c.rect(7, 45, 9, 49, cha[2])
    c.vline(7, 45, 48, cha[7])
    c.vline(8, 45, 48, org[4])
    c.px(6, 43, fol[4])
    c.px(7, 44, fol[3])
    c.px(9, 44, mid[3])
    c.px(8, 42, pnk[5])
    c.px(8, 43, pnk[3])
    c.px(9, 42, pnk[4])

    # Right: Golden brass candlestick (Shokudai) with white wax candle & amber flame
    c.hline(38, 40, 49, cha[6])
    c.vline(39, 46, 48, org[4])
    c.hline(38, 40, 46, cha[7])
    c.vline(39, 43, 45, whi[6])
    c.px(39, 41, yel[5])
    c.px(39, 42, org[5])

    return c


# ---------------------------------------------------------------------------
# 2. se-w03-tmp-inc (3x3 = 48x48, Class A)
# 경내 연기 피어오르는 대형 청동 조코로 향로
# Monumental patinated bronze temple courtyard incense cauldron brimming with glowing sticks.
# ---------------------------------------------------------------------------
def make_tmp_inc() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stn = R["stone"]
    flg = R["flagstone"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    mid = R["midori"]
    tel = R["teal"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    mapl = R["maple"]
    fol = R["foliage"]
    kin = R["kinari"]
    crm = R["cream"]
    cwh = R["coolwhite"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 45, 42, 46, asp[0])
    c.hline(8, 39, 47, asp[1])

    # --- 1) Carved Mossy Granite Courtyard Plinth (x=6..41, y=36..45) ---
    c.rect(6, 36, 41, 45, stn[0])
    c.px(6, 36, None)
    c.px(41, 36, None)
    # 3/4 Top stone slab (y=36..40)
    c.rect(7, 37, 40, 40, stn[4])
    c.hline(7, 37, 37, stn[6])
    c.vline(7, 37, 40, stn[5])
    c.hline(7, 40, 40, stn[5])
    # Ambient shadow cast by cauldron belly onto granite slab
    c.ellipse(23.5, 38.8, 12.0, 1.8, flg[1])
    # Chiseled vertical granite front riser (y=41..44)
    c.rect(7, 41, 40, 44, stn[2])
    for jx in (15, 24, 32):
        c.vline(jx, 41, 44, stn[1])
        c.vline(jx + 1, 41, 43, stn[3])
    c.hline(8, 22, 41, stn[3])

    # Irregular multi-lobed moss tufts clinging to stone corners
    paint_moss_cluster(c, 9, 42, [(0, 0, 2), (3, 1, 1), (-2, -1, 1)], seed=3)
    paint_moss_cluster(c, 37, 42, [(0, 0, 2), (-2, 1, 1), (2, 0, 1)], seed=9)

    # --- 2) Cast Bronze Lion-Mask Tripod Legs (Shishi-ashi, y=32..40) ---
    for lx0, lit_leg in ((11, True), (32, False)):
        c.rect(lx0, 32, lx0 + 4, 39, kur[0])
        c.rect(lx0 + 1, 33, lx0 + 3, 38, mid[3] if lit_leg else mid[2])
        c.vline(lx0 + 1, 33, 38, mid[5] if lit_leg else mid[3])
        # Paw resting on granite
        c.hline(lx0, lx0 + 4, 39, cha[5] if lit_leg else cha[3])
        c.px(lx0 + 1, 39, cha[6] if lit_leg else cha[4])
    # Rear/center third tripod leg glimpsed in deep shadow
    c.rect(22, 34, 25, 38, kur[1])
    c.vline(23, 35, 37, mid[1])

    # --- 3) Monumental Patinated Green-Bronze Jokoro Cauldron Body (x=9..38, y=16..35) ---
    for y in range(18, 36):
        t = (y - 18) / 17.0
        # Rounded cauldron profile widest at waist y=26
        bulge = math.sin(t * math.pi)
        hw = int(round(12.2 + 2.8 * bulge))
        if y >= 34:
            hw = 11 - (y - 34) * 2
        xl, xr = 24 - hw, 23 + hw
        c.px(xl, y, kur[0])
        c.px(xr, y, kur[0])
        for x in range(xl + 1, xr):
            nx = (x - 23.5) / max(1.0, hw)
            if y == 35:
                col = kur[0]
            elif nx < -0.45 and y < 31:
                col = mid[6] if (x + y) % 3 != 0 else tel[4]
            elif nx < 0.05:
                col = mid[4] if (x * 3 + y) % 5 != 0 else tel[3]
            elif nx < 0.55:
                col = mid[2] if (x + y) % 4 != 0 else cha[3]
            else:
                col = mid[1] if y < 30 else kur[1]
            c.px(x, y, col)

    # Raised antique bronze relief waist band (y=25..29) & Golden Temple Dharma Crest
    c.hline(11, 36, 25, cha[6])
    c.hline(11, 36, 29, kur[1])
    for sx in range(13, 35, 3):
        if not (20 <= sx <= 27):
            c.px(sx, 27, cha[6] if sx < 24 else cha[4])
            c.px(sx, 28, cha[3])

    # Embossed golden lotus / Dharma-wheel crest medallion on front belly (x=20..27, y=24..30)
    c.ellipse(23.5, 27.0, 3.6, 3.0, cha[2])
    c.ellipse(23.5, 27.0, 2.7, 2.2, org[4])
    c.px(23, 25, yel[5])
    c.px(22, 27, yel[5])
    c.px(25, 27, cha[7])
    c.px(24, 29, cha[6])
    c.rect(23, 26, 24, 28, cha[7])

    # Twin Sculpted Dragon-Ear Bronze Side Handles (x=4..9 and x=38..43, y=19..29)
    left_ear = [
        (8, 20, kur[0]), (7, 19, cha[6]), (6, 19, yel[4]), (5, 20, cha[6]),
        (4, 21, mid[5]), (4, 22, mid[4]), (4, 23, cha[5]), (5, 24, mid[3]),
        (6, 24, kur[0]), (7, 23, kur[0]), (8, 25, cha[5]), (7, 26, mid[4]),
        (6, 27, cha[6]), (7, 28, cha[3]), (8, 27, kur[0]),
    ]
    right_ear = [
        (39, 20, kur[0]), (40, 19, cha[5]), (41, 19, cha[6]), (42, 20, cha[4]),
        (43, 21, mid[3]), (43, 22, mid[2]), (43, 23, cha[3]), (42, 24, mid[1]),
        (41, 24, kur[0]), (40, 23, kur[0]), (39, 25, cha[4]), (40, 26, mid[2]),
        (41, 27, cha[4]), (40, 28, cha[2]), (39, 27, kur[0]),
    ]
    for ex, ey, ec in left_ear + right_ear:
        c.px(ex, ey, ec)

    # --- 4) Wide 3/4 Elliptical Cauldron Rim & Packed Incense Ash Bed (y=15..23) ---
    c.ellipse(23.5, 19.0, 15.0, 4.4, kur[0])
    c.ellipse(23.5, 19.0, 14.0, 3.6, mid[5])
    # Sunlit top-left bronze lip & bright front rim bevel
    for x in range(11, 37):
        c.px(x, 16 if 16 <= x <= 31 else 17, cha[6] if x < 26 else mid[4])
    # Deep inner cauldron wall shadow + warm grey packed ash bed
    c.ellipse(23.5, 19.3, 12.2, 2.7, kin[1])
    c.ellipse(23.5, 19.6, 11.2, 2.2, kin[4])
    for ay in range(18, 22):
        for ax in range(13, 35):
            if tuple(c.buf[ay, ax]) == kin[4]:
                if (ax * 5 + ay * 3) % 7 == 0:
                    c.px(ax, ay, crm[5])
                elif (ax + ay) % 4 == 0:
                    c.px(ax, ay, kin[3])

    # Front rim highlight wrapping cleanly in front of the ash bed
    for x in range(12, 36):
        ry = 22 if 17 <= x <= 30 else 21
        c.px(x, ry, cha[7] if x < 24 else mid[4])
        c.px(x, ry + 1, kur[0])

    # --- 5) Clustered Glowing Incense Sticks (Senko) & Drifting Fragrant Smoke (y=1..20) ---
    sticks = [
        (16, 19, 15, red[3]),
        (18, 20, 14, fol[3]),
        (20, 19, 13, red[4]),
        (22, 20, 13, mapl[3]),
        (23, 19, 12, red[3]),
        (25, 20, 13, fol[2]),
        (26, 19, 14, red[3]),
        (28, 20, 14, mapl[3]),
        (30, 19, 15, red[2]),
        (32, 19, 16, fol[3]),
    ]
    for sx, y_bot, y_top, scol in sticks:
        c.vline(sx, y_top + 1, y_bot, scol)
        # Glowing ember tip!
        c.px(sx, y_top, yel[5] if sx % 2 == 0 else org[5])
        if sx in (20, 23, 26):
            c.px(sx, y_top + 1, org[4])

    # Organic airy multi-wisped smoke curls drifting upward in courtyard breeze (y=1..13)
    smoke_pts = [
        # Lower rising wisps directly above embers (y=10..13)
        (16, 13, cwh[3]), (18, 12, cwh[4]), (20, 11, whi[5]), (21, 11, cwh[4]),
        (23, 10, whi[6]), (24, 11, cwh[4]), (26, 12, cwh[3]), (29, 12, cwh[3]),
        (19, 10, cwh[3]), (22, 9, whi[6]), (23, 9, cwh[5]), (25, 10, cwh[4]),
        (27, 11, cwh[3]),
        # Mid curling ribbon puffing slightly right then left (y=5..9)
        (24, 8, whi[6]), (25, 8, cwh[5]), (26, 9, cwh[3]), (21, 8, cwh[3]),
        (25, 7, whi[6]), (26, 7, cwh[4]), (27, 8, cwh[2]),
        (24, 6, cwh[5]), (25, 6, whi[6]), (23, 6, cwh[3]),
        (21, 7, cwh[4]), (20, 6, cwh[3]),
        (22, 5, whi[6]), (23, 5, cwh[5]), (24, 5, cwh[3]),
        # Upper delicate dissipating curls (y=1..4)
        (21, 4, whi[5]), (22, 4, cwh[4]), (19, 4, cwh[3]),
        (20, 3, cwh[5]), (21, 3, cwh[3]), (24, 3, cwh[3]),
        (22, 2, cwh[4]), (23, 2, cwh[3]),
        (24, 1, cwh[3]), (19, 2, cwh[2]),
    ]
    for wx, wy, wc in smoke_pts:
        c.px(wx, wy, wc)

    return c


# ---------------------------------------------------------------------------
# 3. se-w03-tmp-bell (3x4 = 48x64, Class A)
# 종각 지붕 아래 청동 대형 범종(본쇼)·당목
# Heavy engraved green-bronze temple bell suspended under tiled eaves with swinging log.
# ---------------------------------------------------------------------------
def make_tmp_bell() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kaw = R["kawara"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    mid = R["midori"]
    tel = R["teal"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    stl = R["steel"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath stone belfry foundation
    c.rect(2, 61, 45, 62, asp[0])
    c.hline(5, 42, 63, asp[1])

    # --- 1) Granite Belfry Platform (Kidan, x=3..44, y=50..61) ---
    c.rect(3, 50, 44, 61, stn[0])
    c.px(3, 50, None)
    c.px(44, 50, None)
    # 3/4 Top stone deck (y=50..55)
    c.rect(4, 51, 43, 55, stn[4])
    c.hline(4, 39, 51, stn[6])
    for gx in range(10, 40, 7):
        c.vline(gx, 51, 55, stn[3])
    c.hline(4, 43, 53, stn[3])
    # Ambient shadow directly beneath the great bronze bell (cx=22)
    c.ellipse(22.0, 53.2, 6.5, 1.6, flg[1])

    # Front ashlar granite wall & 2-step central stone stair (y=56..60)
    c.rect(4, 56, 43, 60, stn[2])
    c.hline(4, 43, 56, stn[5])
    for ax in (11, 34):
        c.vline(ax, 57, 60, stn[1])
    # Central stone steps (x=18..27, y=55..61)
    c.rect(17, 55, 28, 61, stn[0])
    c.rect(18, 56, 27, 57, stn[5])
    c.hline(18, 27, 58, stn[2])
    c.rect(18, 59, 27, 60, stn[5])

    # Multi-lobed moss tufts along belfry foundation corners
    paint_moss_cluster(c, 6, 58, [(0, 0, 2), (3, 1, 1)], seed=5)
    paint_moss_cluster(c, 41, 58, [(0, 0, 2), (-2, 1, 1)], seed=11)

    # --- 2) Rear Belfry Pillars & Heavy Timber Tie-Beams (y=19..52) ---
    for rpx in (9, 36):
        c.rect(rpx, 20, rpx + 2, 51, dwd[1])
        c.vline(rpx + 1, 21, 50, wod[2])
        c.rect(rpx - 1, 51, rpx + 3, 52, stn[2])

    # Heavy horizontal tie-beam & iron suspension shackle under eaves (y=19..22)
    c.rect(7, 19, 40, 21, dwd[1])
    c.hline(8, 39, 20, wod[3])
    c.rect(20, 19, 24, 21, stl[2])
    c.px(21, 20, stl[4])

    # --- 3) Monumental Engraved Green-Bronze Bonsho Bell (x=14..30, y=21..46, cx=22) ---
    # Cast Dragon-Head Suspension Crown (Ryuzu, x=20..24, y=21..24)
    c.rect(20, 21, 24, 24, kur[0])
    c.vline(21, 21, 23, cha[6])
    c.vline(23, 21, 23, mid[4])
    c.px(22, 22, yel[4])

    # Bell dome shoulder (Kasagata, y=24..26) & flared bronze body (y=27..46)
    for y in range(24, 46):
        if y == 24:
            xl, xr = 17, 27
        elif y == 25:
            xl, xr = 16, 28
        elif y <= 41:
            xl, xr = 15, 29
        elif y <= 43:
            xl, xr = 14, 30
        else:
            xl, xr = 13, 31

        c.px(xl, y, kur[0])
        c.px(xr, y, kur[0])
        for x in range(xl + 1, xr):
            nx = (x - 22.0) / max(1.0, (xr - xl) * 0.5)
            if nx < -0.45:
                col = mid[6] if y < 38 else mid[5]
            elif nx < 0.05:
                col = mid[4] if (x + y) % 4 != 0 else tel[3]
            elif nx < 0.5:
                col = mid[2] if (x + y) % 3 != 0 else cha[3]
            else:
                col = mid[1]
            c.px(x, y, col)

    # Raised Kesadasuki geometric bronze bands & acoustic Chi nipple bosses
    for by in (27, 34, 41, 43):
        c.hline(16 if by < 42 else 15, 28 if by < 42 else 29, by, cha[5])
    c.vline(22, 27, 43, cha[5])
    c.vline(23, 27, 43, mid[1])

    # Rows of raised bronze bosses (Chi) inside upper left & right recessed panels (y=29..32)
    for cy_b in (29, 31):
        for cx_b in (17, 19, 20):
            c.px(cx_b, cy_b, yel[4] if cx_b == 17 else mid[6])
        for cx_b in (25, 27):
            c.px(cx_b, cy_b, cha[6])

    # Carved golden Lotus Striking Boss (Tsuki-za) on right striking face (x=25..28, y=36..39)
    c.rect(25, 36, 28, 39, cha[3])
    c.rect(26, 37, 27, 38, yel[5])
    c.px(25, 37, org[5])
    c.px(26, 36, cha[7])

    # 3/4 Hollow lower bell mouth & thick cast bronze lip (y=44..46)
    c.hline(14, 30, 44, cha[6])
    c.hline(14, 30, 45, kur[0])
    c.hline(16, 28, 46, kur[0])
    c.hline(17, 27, 45, dwd[0])

    # --- 4) Front Belfry Timber Pillars (x=5..8 and x=39..42, y=19..55) ---
    for fpx, is_left in ((5, True), (39, False)):
        c.rect(fpx, 19, fpx + 3, 54, dwd[0])
        c.vline(fpx + 1, 20, 53, wod[5] if is_left else wod[3])
        c.vline(fpx + 2, 20, 53, wod[3] if is_left else wod[2])
        # Brass pillar base collar & carved stone pad (soseki)
        c.hline(fpx + 1, fpx + 2, 52, cha[6] if is_left else cha[5])
        c.rect(fpx - 1, 54, fpx + 4, 55, stn[3] if is_left else stn[2])
        c.px(fpx, 54, stn[5])

    # --- 5) Suspended Horizontal Cedar Striking Log (Shumoku, x=30..45, y=20..48) ---
    # Twin suspension ropes descending from right roof beam (drawn cleanly around pillar)
    c.vline(34, 20, 35, yel[3])
    c.vline(43, 20, 35, cha[5])

    # Heavy cylindrical cedar ramming log aimed at Tsuki-za (x=30..45, y=35..38)
    c.rect(30, 35, 45, 38, dwd[1])
    c.hline(31, 44, 36, ced[5])
    c.hline(31, 44, 37, wod[4])
    # Flat brass-bound striking head at x=30..31 & iron binding straps
    c.vline(30, 35, 38, org[5])
    c.vline(31, 35, 38, cha[7])
    c.vline(34, 35, 38, stl[4])
    c.vline(43, 35, 38, stl[3])

    # Braided red-and-white ringer's pull rope hanging beneath striking log (x=36..37, y=39..48)
    for ry in range(39, 48):
        rc = whi[6] if ry % 2 == 0 else red[3]
        c.px(36, ry, rc)
        if ry >= 45:
            c.px(37, ry, red[4] if ry % 2 == 0 else whi[5])

    # --- 6) Sweeping 3/4 Tiled Shoro Belfry Roof Eaves (x=1..46, y=1..19) ---
    # Sloped kawara tile roof widening from main ridge (y=4, x=11..36) to flying eaves (y=16, x=1..46)
    for y in range(4, 17):
        t = (y - 4) / 12.0
        pad = int(round(10.0 - 9.0 * (t ** 0.85)))
        xl, xr = pad, 47 - pad
        c.px(xl, y, kur[0])
        c.px(xr, y, kur[0])
        for x in range(xl + 1, xr):
            # Ribbed vertical hongawara tile courses
            rib = (x % 3 == 0)
            if x < 24:
                col = kaw[5] if rib else (kaw[4] if y < 11 else kaw[3])
            else:
                col = kaw[4] if rib else (kaw[2] if x > 33 else kaw[3])
            c.px(x, y, col)
        # Diagonal hip ridges (Kudarimune)
        c.px(xl + 1, y, ibu[6])
        c.px(xr - 1, y, ibu[4])

    # Upturned flying corner eaves (y=14..16 at extreme corners)
    for ux, uy, uc in ((1, 15, ibu[6]), (2, 15, ibu[5]), (46, 15, ibu[4]), (45, 15, ibu[3])):
        c.px(ux, uy, uc)

    # Stacked main ridge beam (Omune, y=2..4, x=11..36) & twin Onigawara demon-tile ends
    c.rect(11, 2, 36, 4, ibu[1])
    c.hline(12, 35, 2, ibu[6])
    c.hline(12, 35, 3, ibu[4])
    for ox in (10, 11, 36, 37):
        c.vline(ox, 1, 4, ibu[2] if ox > 24 else ibu[5])
    c.px(11, 2, cha[7])
    c.px(36, 2, cha[6])

    # Central front decorative gable peak (Chidori-hafu, cx=23.5, y=6..14)
    for gy in range(6, 15):
        ghw = gy - 5
        c.px(23 - ghw, gy, ibu[6])
        c.px(24 + ghw, gy, ibu[4])
        if gy >= 8:
            c.hline(24 - ghw, 23 + ghw, gy, dwd[2] if gy > 10 else ibu[1])
    # Golden temple crest under gable peak
    c.rect(23, 9, 24, 10, yel[5])
    c.px(22, 10, org[5])
    c.px(25, 10, cha[6])

    # Eave tile drip lip (Nokigawara, y=17) & white-tipped temple rafter tails (Taruki, y=18..19)
    c.hline(1, 46, 17, ibu[5])
    c.hline(2, 45, 18, kur[0])
    for rx in range(4, 44, 3):
        c.px(rx, 18, whi[5] if rx < 26 else ibu[6])
        c.px(rx, 19, dwd[1])

    return c


# ---------------------------------------------------------------------------
# 4. se-w03-tmp-pag (3x4 = 48x64, Class A)
# 이끼 낀 화강암 5층 석탑(고주노토 조형)
# Weathered five-tiered carved grey granite temple stone pagoda with mossy eaves.
# ---------------------------------------------------------------------------
def make_tmp_pag() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    stn = R["stone"]
    crm = R["cream"]
    mos = R["moss"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadow beneath stone pagoda foundation
    c.rect(7, 61, 40, 62, asp[0])
    c.hline(10, 37, 63, asp[1])

    # --- 1) Broad Granite Foundation Platform (Kidan, x=8..39, y=55..61) & Pedestal (Kiso, y=49..55) ---
    c.rect(8, 55, 39, 61, stn[0])
    c.rect(9, 55, 38, 57, stn[5])
    c.hline(9, 34, 55, stn[6])
    c.rect(9, 58, 38, 60, stn[2])
    for jx in (16, 24, 31):
        c.vline(jx, 58, 60, stn[1])

    # Carved square Kiso pedestal block (x=13..34, y=49..55)
    c.rect(13, 49, 34, 55, stn[0])
    c.hline(14, 33, 49, stn[6])
    c.hline(14, 33, 50, stn[4])
    c.rect(14, 51, 33, 54, stn[3])
    # Recessed carved Kozama cartouches on pedestal front
    for kx0, kx1 in ((16, 22), (25, 31)):
        c.rect(kx0, 52, kx1, 53, stn[1])
        c.hline(kx0 + 1, kx1 - 1, 52, stn[2])

    # --- 2) Helper to Build One 3/4 Carved Granite Story Core + Sloped Eave Roof ---
    def draw_pagoda_tier(
        j_x0: int,
        j_x1: int,
        j_y0: int,
        j_y1: int,
        r_x0: int,
        r_x1: int,
        r_y0: int,
        r_y1: int,
        moss_side: str,
        seed: int,
    ) -> None:
        # Recessed square granite story core (Jiku)
        c.rect(j_x0, j_y0, j_x1, j_y1, stn[0])
        split_x = j_x1 - max(2, (j_x1 - j_x0) // 4)
        # Sunlit front face + darker 3/4 right side thickness
        c.rect(j_x0 + 1, j_y0 + 1, split_x, j_y1, stn[4])
        c.vline(j_x0 + 1, j_y0 + 1, j_y1, stn[5])
        c.rect(split_x + 1, j_y0 + 1, j_x1 - 1, j_y1, stn[2])
        # Deep under-eave shadow band at top of shaft
        c.hline(j_x0 + 1, j_x1 - 1, j_y0, stn[0])
        c.hline(j_x0 + 1, j_x1 - 1, j_y0 + 1, stn[1])
        # Tiny carved seated-Buddha / Sanskrit relief niche in center of front shaft
        ncx = (j_x0 + 1 + split_x) // 2
        if j_y1 - j_y0 >= 3:
            c.rect(ncx - 1, j_y0 + 2, ncx, j_y1 - 1, stn[1])
            c.px(ncx, j_y1 - 1, stn[5])

        # Overhanging 3/4 Sloped Granite Roof (Kasa)
        top_half = max(3, (j_x1 - j_x0) // 2)
        cx_r = 23.5
        rows = max(1, r_y1 - r_y0)
        for ry in range(r_y0, r_y1 + 1):
            t = (ry - r_y0) / rows
            hw = int(round(top_half + (r_x1 - cx_r - top_half) * (t ** 0.85)))
            xl = int(round(cx_r - hw))
            xr = int(round(cx_r + hw))
            c.px(xl, ry, stn[0])
            c.px(xr, ry, stn[0])
            for rx in range(xl + 1, xr):
                if ry == r_y1:
                    # Crisp chiseled eave fascia lip
                    col = stn[5] if rx < 26 else stn[3]
                elif rx < 22:
                    col = stn[6] if (rx + ry) % 4 == 0 else stn[5]
                elif rx < 27:
                    col = stn[4]
                else:
                    col = stn[3] if ry < r_y1 - 1 else stn[2]
                c.px(rx, ry, col)
            # Diagonal hip-ridge highlight on left & shaded hip on right
            if xl + 1 < xr:
                c.px(xl + 1, ry, crm[5] if ry < r_y1 else stn[6])
                c.px(xr - 1, ry, stn[2])

        # Upturned Warabite stone corner curls at extreme eaves
        c.px(r_x0, r_y1 - 1, stn[6])
        c.px(r_x0, r_y1, stn[2])
        c.px(r_x1, r_y1 - 1, stn[4])
        c.px(r_x1, r_y1, stn[0])
        # Under-eave corbel step beneath roof
        c.hline(j_x0 - 1, j_x1 + 1, r_y1 + 1, stn[1])

        # Organic multi-lobed velvet moss clinging asymmetrically to weathered eaves
        if moss_side == "L":
            paint_moss_cluster(c, r_x0 + 3, r_y1 - 1, [(0, 0, 1), (2, 0, 1)], seed=seed)
        elif moss_side == "R":
            paint_moss_cluster(c, r_x1 - 4, r_y1 - 1, [(0, 0, 1), (-2, 0, 1)], seed=seed)
        else:
            paint_moss_cluster(c, r_x0 + 4, r_y1 - 1, [(0, 0, 1), (2, -1, 1)], seed=seed)
            paint_moss_cluster(c, r_x1 - 3, r_y1 - 1, [(0, 0, 1)], seed=seed + 3)

    # Stack all 5 diminishing granite pagoda stories (bottom Tier 1 -> top Tier 5)
    draw_pagoda_tier(15, 32, 45, 48, 8, 39, 40, 44, "LR", 11)
    draw_pagoda_tier(16, 31, 36, 39, 10, 37, 32, 35, "L", 23)
    draw_pagoda_tier(17, 30, 28, 31, 11, 36, 24, 27, "R", 37)
    draw_pagoda_tier(18, 29, 21, 23, 13, 34, 17, 20, "L", 51)
    draw_pagoda_tier(19, 28, 15, 16, 14, 33, 11, 14, "R", 67)

    # Extra lush moss patches on lowest foundation corners
    paint_moss_cluster(c, 11, 56, [(0, 0, 2), (3, 1, 1), (-1, 2, 1)], seed=71)
    paint_moss_cluster(c, 36, 58, [(0, 0, 2), (-2, 1, 1)], seed=83)

    # --- 3) Carved Stone & Weathered Bronze Sorin Spire Finial (x=20..27, y=1..11) ---
    # Square Roban base box & inverted Fukubachi lotus bowl (y=9..11)
    c.rect(20, 10, 27, 11, stn[1])
    c.hline(21, 26, 10, stn[5])
    c.hline(21, 26, 9, stn[6])
    # Nine stacked Kurin rings (y=4..8, x=22..25)
    for sy in range(4, 9):
        if sy % 2 == 0:
            c.hline(21, 26, sy, stn[5])
            c.px(22, sy, crm[5])
            c.px(26, sy, mos[2])
        else:
            c.hline(22, 25, sy, stn[1])
            c.px(23, sy, cha[4])
    # Sacred Hoju jewel finial at very peak (y=1..3)
    c.rect(23, 2, 24, 3, stn[5])
    c.px(23, 1, crm[6])
    c.px(24, 1, stn[4])
    c.px(23, 2, crm[5])

    return c


# ---------------------------------------------------------------------------
# 5. se-w03-tmp-jizo (3x2 = 48x32, Class A)
# 붉은 모자·턱받이 쓴 길가 육지장 석상
# Row of three gentle mossy stone Jizo statues dressed in bright vermilion cloth bibs.
# ---------------------------------------------------------------------------
def make_tmp_jizo() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    crm = R["cream"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    wod = R["wood"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow beneath shared stone roadside plinth
    c.rect(3, 29, 44, 30, asp[0])
    c.hline(6, 41, 31, asp[1])

    # --- 1) Shared Weathered Mossy Roadside Granite Plinth (x=3..44, y=21..29) ---
    c.rect(3, 21, 44, 29, stn[0])
    c.px(3, 21, None)
    c.px(44, 21, None)
    # 3/4 Top stone slab (y=21..24)
    c.rect(4, 22, 43, 24, stn[4])
    c.hline(4, 39, 22, stn[6])
    c.hline(4, 43, 24, stn[5])
    # Front chiseled granite face (y=25..28)
    c.rect(4, 25, 43, 28, stn[2])
    for jx in (16, 30):
        c.vline(jx, 25, 28, stn[1])
        c.vline(jx + 1, 25, 27, stn[3])

    # Multi-lobed organic velvet moss cushions along plinth edges & crevices
    paint_moss_cluster(c, 5, 25, [(0, 0, 2), (2, 1, 1)], seed=17)
    paint_moss_cluster(c, 18, 26, [(0, 0, 1), (1, 1, 1)], seed=29)
    paint_moss_cluster(c, 41, 25, [(0, 0, 2), (-2, 1, 1)], seed=43)

    # --- 2) Helper to Paint Each Gentle Stone Jizo Statue with Knitted Cap & Vermilion Bib ---
    def draw_jizo(cx: int, head_y: int, has_staff: bool, moss_seed: int) -> None:
        # Ambient shadow on plinth
        c.hline(cx - 4, cx + 4, 23, stn[2])

        # Draped carved stone monk body & lotus base pad (y=head_y+8 .. 22)
        body_top = head_y + 8
        for y in range(body_top, 23):
            hw = 4 if y < 20 else 5
            c.px(cx - hw, y, stn[0])
            c.px(cx + hw, y, stn[0])
            for x in range(cx - hw + 1, cx + hw):
                if y == 22:
                    col = stn[2]
                elif x < cx - 1:
                    col = stn[5]
                elif x > cx + 1:
                    col = stn[2]
                else:
                    col = stn[4]
                c.px(x, y, col)

        # Tiny moss specks at hem of stone robe
        c.px(cx - 3, 21, R["moss"][3])
        c.px(cx + 3, 22, R["moss"][2])

        # Bright Vermilion Cloth Bib (Yodarekake) tied around neck & draping over chest
        bib_top = head_y + 7
        for dy, bw in ((0, 4), (1, 4), (2, 3), (3, 3), (4, 2), (5, 1)):
            by = bib_top + dy
            if by >= 21:
                break
            for dx in range(-bw, bw + 1):
                bx = cx + dx
                if abs(dx) == bw and dy > 0:
                    bcol = mapl[1]
                elif dy == 0:
                    bcol = red[4] if dx <= 0 else red[3]
                elif dx < 0:
                    bcol = red[4] if (dx + dy) % 2 == 0 else aka[5]
                elif dx == 0 and dy == 2:
                    bcol = whi[5]  # tiny stitched white prayer knot/cross
                else:
                    bcol = red[3] if dy < 3 else mapl[3]
                c.px(bx, by, bcol)

        # Clasped praying stone hands (Gassho) peeking just below/against lower bib
        hy_p = min(20, bib_top + 5)
        c.rect(cx - 1, hy_p, cx + 1, hy_p + 1, stn[5])
        c.px(cx, hy_p, crm[5])

        # Round carved pale-granite monk head (y=head_y+1 .. head_y+7)
        c.ellipse(float(cx), head_y + 4.2, 4.2, 3.6, stn[0])
        c.ellipse(float(cx), head_y + 4.3, 3.3, 2.8, stn[5])
        # Sunlit left cheek & shaded right temple
        c.px(cx - 2, head_y + 4, crm[5])
        c.vline(cx + 3, head_y + 3, head_y + 5, stn[3])
        # Serene closed-eye smiling Jizo expression
        c.hline(cx - 2, cx - 1, head_y + 4, stn[1])
        c.hline(cx + 1, cx + 2, head_y + 4, stn[1])
        c.px(cx, head_y + 6, stn[2])

        # Snug 3/4 Knitted Bright Vermilion Red Cap (Zukin) crowning head (y=head_y-1 .. head_y+2)
        c.hline(cx - 1, cx + 1, head_y - 1, red[5])  # cute top knit gather
        c.hline(cx - 3, cx + 3, head_y, mapl[1])
        c.hline(cx - 2, cx + 2, head_y, red[4])
        c.px(cx - 2, head_y, red[5])
        c.hline(cx - 4, cx + 4, head_y + 1, mapl[1])
        for dx in range(-3, 4):
            # Ribbed knit cap brim
            c.px(cx + dx, head_y + 1, red[4] if dx % 2 == 0 else red[2])
        c.hline(cx - 3, cx + 3, head_y + 2, red[3])
        c.px(cx - 3, head_y + 2, red[4])
        c.px(cx + 3, head_y + 2, mapl[2])

        # Optional bronze-ringed monk's Shakujo staff held on right
        if has_staff:
            sx = cx + 5
            c.vline(sx, head_y + 3, 22, wod[3])
            c.rect(sx - 1, head_y + 1, sx + 1, head_y + 3, cha[6])
            c.px(sx, head_y, yel[5])
            c.px(sx, head_y + 2, yel[4])

    # Three gentle Jizo statues with organic varied heights
    draw_jizo(11, 6, has_staff=False, moss_seed=1)
    draw_jizo(23, 4, has_staff=True, moss_seed=2)
    draw_jizo(36, 6, has_staff=False, moss_seed=3)

    # --- 3) Roadside Offerings: Stacked Prayer Pebbles, Water Cup & Pinwheel ---
    # Stacked Sai-no-kawara pebble cairn at left (x=4..6, y=19..22)
    c.hline(4, 6, 22, stn[3])
    c.hline(4, 5, 21, stn[5])
    c.px(5, 20, crm[5])

    # Small white porcelain offering cup (x=16..17, y=21..23)
    c.rect(16, 21, 17, 22, whi[6])
    c.px(17, 21, gls[4])

    # Cheerful roadside red-and-gold paper pinwheel (Kazaguruma) on bamboo stick at right (x=42..45, y=12..23)
    c.vline(43, 15, 22, yel[3])
    c.px(43, 14, whi[6])
    c.px(42, 13, red[4])
    c.px(44, 13, yel[5])
    c.px(44, 15, red[3])
    c.px(42, 15, yel[4])

    return c


# ---------------------------------------------------------------------------
# 6. se-w03-tmp-drum (3x2 = 48x32, Class A)
# 불당 목어(모쿠교)·경전·황동 싱잉볼 탁자
# Lacquered temple chanting table holding a carved wooden fish drum, sutras, and brass bowl.
# ---------------------------------------------------------------------------
def make_tmp_drum() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    nav = R["navy"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    whi = R["white"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow beneath low chanting desk
    c.rect(4, 29, 43, 30, asp[0])
    c.hline(7, 40, 31, asp[1])

    # --- 1) Low Lacquered Temple Chanting Table (Kyozukue, x=3..44, y=12..29) ---
    # 3/4 Tabletop (y=12..19)
    c.rect(4, 12, 43, 20, kur[0])
    c.px(4, 12, None)
    c.px(43, 12, None)
    c.hline(5, 42, 12, kur[3])
    c.rect(5, 13, 42, 18, mapl[1])
    c.hline(5, 38, 13, mapl[3])
    c.vline(5, 13, 18, mapl[2])
    # Glossy black urushi front table edge & engraved brass corner fittings (y=19..20)
    c.hline(4, 43, 19, kur[4])
    c.hline(4, 43, 20, cha[5])
    for gx in (4, 5, 42, 43):
        c.px(gx, 19, org[5])
        c.px(gx, 20, cha[7])

    # Carved cabriole legs, scroll feet & open arched under-frame (y=21..29)
    c.rect(5, 21, 42, 22, kur[1])
    for lx0, is_l in ((5, True), (39, False)):
        c.rect(lx0, 21, lx0 + 3, 28, kur[0])
        c.vline(lx0 + 1, 21, 27, kur[3] if is_l else kur[2])
        c.hline(lx0 - 1, lx0 + 3, 28, kur[2])
        c.px(lx0, 28, cha[6])

    # Draped triangular gold-and-indigo silk brocade altar cloth (Uchishiki, x=18..29, y=19..26)
    for dy in range(0, 7):
        hw = 6 - dy
        y = 19 + dy
        for dx in range(-hw, hw + 1):
            x = 24 + dx
            if abs(dx) == hw or dy == 6:
                col = cha[6]
            elif (dx + dy) % 2 == 0:
                col = nav[2]
            else:
                col = org[4] if abs(dx) <= 1 else nav[1]
            c.px(x, y, col)
    c.px(24, 26, yel[5])
    c.px(24, 27, org[5])  # golden silk tassel

    # --- 2) Left: Carved Camphor/Vermilion Wooden Fish Drum (Mokugyo, x=6..18, y=5..18) ---
    # Crimson-and-gold brocade ring cushion under Mokugyo (y=14..17)
    c.ellipse(11.5, 15.5, 5.2, 2.0, kur[0])
    c.ellipse(11.5, 15.3, 4.4, 1.4, red[3])
    c.hline(9, 14, 16, cha[6])

    # Bulbous 3/4 carved wooden fish drum body (x=7..16, y=5..15)
    c.ellipse(11.5, 10.2, 5.2, 4.8, dwd[1])
    c.ellipse(11.5, 10.0, 4.3, 4.0, aka[4])
    c.ellipse(10.5, 8.6, 2.6, 2.2, aka[6])
    c.px(10, 7, aka[7])
    # Carved fish-scale texture, round stylized eye & hollow acoustic resonance slit
    for sx, sy in ((11, 8), (13, 8), (12, 9), (14, 9)):
        c.px(sx, sy, aka[3])
    c.px(9, 10, kur[0])
    c.px(9, 9, yel[5])               # carved fish eye rim
    c.hline(8, 13, 12, dwd[0])       # deep hollow acoustic slit
    c.px(14, 12, dwd[0])
    # Twin-tail scroll handle on left (x=6..7, y=9..12)
    c.vline(6, 9, 11, aka[5])
    c.px(7, 8, cha[6])

    # White-leather padded wooden striker (Bachi) resting beside Mokugyo (x=15..18, y=15..18)
    c.line(15, 17, 17, 15, ced[4])
    c.rect(16, 14, 17, 15, whi[6])
    c.px(17, 15, crm[4])

    # --- 3) Center: Open Accordion-Folded Buddhist Sutra Book (Orihon, x=19..29, y=11..18) ---
    c.rect(19, 11, 29, 17, nav[1])
    c.rect(20, 11, 28, 16, yel[5])
    # Accordion vertical page folds & fine vertical kanji scripture columns
    c.vline(24, 11, 16, yel[2])
    c.vline(22, 11, 16, crm[5])
    c.vline(26, 11, 16, crm[5])
    for ky in (12, 14, 15):
        for kx in (21, 23, 25, 27):
            c.px(kx, ky, ink[2])
    # Front accordion page thickness edge (y=17)
    c.hline(20, 28, 17, yel[3])
    c.px(24, 17, yel[1])

    # --- 4) Right: Gleaming Hammered Golden-Brass Rin Singing Bowl (x=31..42, y=6..18) ---
    # Hexagonal brocade silk ring cushion (Rin-futon, x=31..40, y=13..17)
    c.ellipse(35.5, 15.3, 4.8, 2.1, kur[0])
    for rx in range(32, 40):
        c.px(rx, 15, red[3] if rx % 2 == 0 else nav[2])
        c.px(rx, 16, cha[6] if rx % 2 == 0 else red[2])

    # Gleaming bulbous hammered brass Rin bowl (x=32..39, y=7..14)
    c.ellipse(35.5, 11.2, 4.3, 3.5, cha[2])
    c.ellipse(35.5, 11.0, 3.5, 2.8, org[4])
    c.rect(33, 10, 35, 12, org[5])
    c.px(33, 10, whi[6])             # crisp metallic specular gleam
    c.px(34, 10, yel[5])
    # 3/4 Open elliptical top rim revealing shaded bronze interior
    c.ellipse(35.5, 8.2, 3.8, 1.5, cha[7])
    c.ellipse(35.5, 8.3, 2.7, 0.9, cha[3])
    c.hline(33, 37, 7, yel[5])

    # Slender lacquered striker rod (Rin-bo) resting diagonally at right (x=39..42, y=12..17)
    c.line(39, 17, 42, 13, red[3])
    c.px(42, 13, cha[7])
    c.px(39, 17, kur[2])

    return c


# ---------------------------------------------------------------------------
# 7. se-w03-tmp-scr (3x3 = 48x48, Class A)
# 불경·족자 보관 흑칠 4단 경장 서가
# Dark lacquered temple scripture cabinet filled with yellow-wrapped rolled sutras.
# ---------------------------------------------------------------------------
def make_tmp_scr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    mapl = R["maple"]
    nav = R["navy"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath tall scripture cabinet
    c.rect(4, 45, 43, 46, asp[0])
    c.hline(7, 40, 47, asp[1])

    # --- 1) Monumental 3/4 Glossy Black-Lacquered Kyozo Cabinet Body (x=4..43, y=5..45) ---
    c.rect(4, 5, 43, 45, kur[0])
    c.px(4, 5, None)
    c.px(43, 5, None)

    # Unmistakable 3/4 Top Urushi Roof Deck (y=5..10, x=5..42)
    c.hline(5, 42, 5, kur[3])
    c.rect(5, 6, 42, 9, kur[2])
    c.hline(5, 38, 6, kur[4])
    c.vline(5, 6, 9, kur[4])
    # Front cornice edge with fine gold lacquer fillet & brass corner fittings (y=10)
    c.hline(4, 43, 10, kur[5])
    c.hline(6, 41, 11, cha[5])
    for gx, gy in ((5, 6), (41, 6), (5, 10), (41, 10)):
        c.rect(gx, gy, gx + 1, gy, cha[7] if gx < 24 else cha[6])

    # Tied wooden Sutra Storage Box (Kyobako) & Rolled Scroll resting on top 3/4 deck (y=2..8)
    c.rect(9, 3, 18, 8, dwd[0])
    c.rect(10, 3, 17, 5, wod[4])
    c.hline(10, 16, 3, wod[5])
    c.rect(10, 6, 17, 7, wod[2])
    c.vline(13, 3, 7, cha[6])        # golden silk tying cord
    c.vline(14, 3, 7, org[4])
    # Pair of spare yellow-wrapped sutra scrolls resting on right top deck (x=29..38, y=5..8)
    c.rect(29, 5, 38, 7, cha[2])
    c.hline(30, 37, 5, yel[5])
    c.hline(30, 37, 6, org[4])
    c.px(29, 6, whi[6])              # ivory scroll roller end

    # --- 2) Vertical Cabinet Stiles & 3 Open Pigeonhole Sutra Tiers (y=12..32) ---
    c.rect(5, 12, 42, 42, kur[1])
    # Outer vertical stiles & central pillar
    c.vline(5, 12, 42, kur[3])
    c.vline(6, 12, 42, kur[2])
    c.vline(23, 12, 32, kur[2])
    c.vline(24, 12, 32, kur[1])
    c.vline(41, 12, 42, kur[2])
    c.vline(42, 12, 42, kur[0])

    # Three open compartmentalized sutra shelves: Tier 1 (y=12..17), Tier 2 (y=19..24), Tier 3 (y=26..31)
    bays_x = [(7, 14), (15, 22), (25, 32), (33, 40)]
    tier_ys = [12, 19, 26]

    for t_idx, ty0 in enumerate(tier_ys):
        # Horizontal shelf plank below this tier
        sy_plank = ty0 + 6
        c.hline(6, 41, sy_plank, kur[4])
        # Thin vertical pigeonhole divider slats
        c.vline(14, ty0, ty0 + 5, dwd[2])
        c.vline(15, ty0, ty0 + 5, kur[0])
        c.vline(32, ty0, ty0 + 5, dwd[2])
        c.vline(33, ty0, ty0 + 5, kur[0])

        for b_idx, (bx0, bx1) in enumerate(bays_x):
            # Dark recessed cabinet interior
            c.rect(bx0, ty0, bx1, ty0 + 5, dwd[0])
            # Pack 2 stacked rows x 3 rolled sutra cylinders (2x2 end-on scroll faces!)
            for s_row, ry in enumerate((ty0 + 1, ty0 + 3)):
                for s_col, rx in enumerate((bx0 + 1, bx0 + 3, bx0 + 5)):
                    seed = t_idx * 17 + b_idx * 7 + s_row * 3 + s_col
                    # Occasional crimson or indigo chief-sutra wrapper among saffron-yellow sutras
                    if seed % 11 == 3:
                        w_hi, w_sh = red[4], mapl[2]
                    elif seed % 13 == 5:
                        w_hi, w_sh = nav[4], nav[2]
                    elif seed % 3 == 0:
                        w_hi, w_sh = yel[5], cha[6]
                    else:
                        w_hi, w_sh = cha[7], org[4]
                    c.px(rx, ry, w_hi)
                    c.px(rx + 1, ry, w_sh)
                    c.px(rx, ry + 1, w_sh)
                    # Crisp ivory/wood scroll spindle dot at cylinder center
                    c.px(rx + 1, ry + 1, whi[6] if (seed % 2 == 0) else dwd[1])

            # Tiny white paper title slip tag (Gedai) dangling over shelf lip
            tag_x = bx0 + 2 + ((t_idx + b_idx) % 4)
            c.px(tag_x, ty0 + 5, whi[6])
            c.px(tag_x, sy_plank, crm[4])

    # --- 3) Tier 4: Closed Double Urushi Doors with Golden Lotus Maki-e & Lock Plate (y=33..42) ---
    for dx0, dx1 in ((7, 22), (25, 40)):
        c.rect(dx0, 33, dx1, 41, kur[1])
        c.frame(dx0, 33, dx1, 41, dwd[3])
        # Painted golden lotus maki-e motif on each cabinet door
        mcx = (dx0 + dx1) // 2
        c.px(mcx, 36, yel[5])
        c.hline(mcx - 2, mcx + 2, 37, cha[7])
        c.hline(mcx - 1, mcx + 1, 38, org[4])
        c.px(mcx - 3, 38, cha[5])
        c.px(mcx + 3, 38, cha[5])

    # Central engraved golden Kanagu lock-plate bridging double doors (x=22..25, y=36..38)
    c.rect(22, 36, 25, 38, org[4])
    c.px(23, 36, yel[5])
    c.px(24, 37, cha[7])

    # --- 4) Heavy Base Molding, Brass Corner Shoes & Bracket Feet (y=42..45) ---
    c.hline(5, 42, 42, kur[3])
    c.hline(5, 42, 43, cha[5])
    for fx in (5, 6, 41, 42):
        c.px(fx, 43, org[5])
        c.px(fx, 44, cha[6])
    # Floor arch cutouts under base
    c.rect(10, 44, 20, 45, asp[0])
    c.rect(27, 44, 37, 45, asp[0])

    return c


# ---------------------------------------------------------------------------
# 8. se-w03-tmp-gink (4x4 = 64x64, Class B)
# 고찰 마당 천년 황금빛 은행나무(클러스터)
# Ancient temple ginkgo tree crowned with luminous layered multi-lobed golden leaf clusters.
# ---------------------------------------------------------------------------
def make_tmp_gink() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    soi = R["soil"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # --- 1) Irregular Courtyard Root Apron, Moss & Fallen Golden Ginkgo Leaf Carpet (y=51..62) ---
    c.ellipse(31.5, 57.5, 22.0, 4.5, asp[0])
    c.ellipse(31.5, 57.0, 19.0, 3.6, soi[1])
    # Scattered golden fallen fan-leaves drifting across mossy ground around roots
    for fy in range(53, 62):
        for fx in range(10, 54):
            dx = (fx - 31.5) / 21.5
            dy = (fy - 57.2) / 4.3
            h = ((fx * 31 + fy * 53) & 15)
            if dx * dx + dy * dy <= 1.0 + (0.14 if h < 5 else -0.08):
                if h in (0, 5, 11):
                    c.px(fx, fy, org[5] if fx < 34 else org[4])
                elif h in (2, 7):
                    c.px(fx, fy, yel[4] if fx < 30 else cha[6])
                elif h in (3, 9):
                    c.px(fx, fy, cha[3])

    paint_moss_cluster(c, 16, 56, [(0, 0, 2), (3, 1, 1)], seed=19)
    paint_moss_cluster(c, 45, 57, [(0, 0, 2), (-3, 0, 1)], seed=31)

    # --- 2) Gnarled Millennial Trunk, Buttress Roots & Forking Boughs (x=15..48, y=20..59) ---
    # Spreading gnarled buttress roots gripping temple earth (y=49..59)
    root_lines = [
        (26, 50, 16, 57, wod[4], dwd[1]),
        (28, 51, 21, 59, wod[4], wod[2]),
        (31, 51, 30, 59, wod[3], dwd[2]),
        (34, 51, 37, 59, wod[3], dwd[1]),
        (37, 50, 46, 57, wod[2], dwd[1]),
    ]
    for x0, y0, x1, y1, rc_hi, rc_sh in root_lines:
        c.line(x0, y0, x1, y1, rc_hi)
        c.line(x0 + 1, y0, x1 + 1, y1, rc_sh)
        c.line(x0, y0 + 1, x1, y1 + 1, dwd[0])

    # Thick deeply-fissured ancient Ginkgo trunk (y=32..53, x=24..39)
    for y in range(32, 54):
        flare = max(0, (y - 45) // 2)
        xl = 25 - flare
        xr = 38 + flare
        c.px(xl, y, dwd[0])
        c.px(xr, y, dwd[0])
        for x in range(xl + 1, xr):
            groove = ((x * 3 + y // 2) % 4 == 0)
            if x < 29:
                col = wod[3] if groove else ced[4]
            elif x < 34:
                col = dwd[2] if groove else wod[3]
            else:
                col = dwd[1] if groove else wod[2]
            c.px(x, y, col)

    # Sacred Braided Shimenawa Straw Rope & 4 Hanging White Shide Paper Streamers (y=43..49)
    for x in range(24, 40):
        ry = 44 if 27 <= x <= 36 else 43
        twist = (x % 2 == 0)
        c.px(x, ry, yel[4] if (twist and x < 33) else cha[6])
        c.px(x, ry + 1, cha[5] if twist else cha[3])
    # Zig-zag white Shide paper lightning streamers
    for sx in (26, 30, 34, 38):
        c.px(sx, 45, whi[6])
        c.px(sx - 1, 46, whi[6])
        c.px(sx, 47, crm[5])
        c.px(sx - 1, 48, whi[5])

    # Ascending gnarled structural limbs peeking through deep canopy openings (y=20..36)
    limbs = [
        (27, 35, 14, 27), (28, 35, 15, 27),
        (30, 33, 24, 19), (31, 33, 25, 19),
        (34, 33, 40, 19), (35, 33, 41, 19),
        (36, 35, 49, 28), (35, 36, 48, 28),
    ]
    for lx0, ly0, lx1, ly1 in limbs:
        c.line(lx0, ly0, lx1, ly1, dwd[1] if lx1 > 32 else wod[3])
        c.line(lx0, ly0 + 1, lx1, ly1 + 1, dwd[0])

    # --- 3) Luminous Multi-Lobed Golden Ginkgo Canopy (NEVER a smooth oval!) ---
    def paint_ginkgo_puff(
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        tier: int,
        seed: int,
    ) -> None:
        """Paint one scalloped, fan-leaf-jagged golden ginkgo bough puff.

        tier=0: deep back/under-bough shadow mass
        tier=1: mid-canopy distinct golden bough pad
        tier=2: sunlit upper/front luminous golden-yellow crown cluster
        """
        pts: set[tuple[int, int]] = set()
        x0 = max(1, int(cx - rx - 3))
        x1 = min(62, int(cx + rx + 3))
        y0 = max(1, int(cy - ry - 3))
        y1 = min(56, int(cy + ry + 3))

        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                ang = math.atan2(dy, dx)
                # Multi-frequency scalloped perturbation + ragged fan-leaf tufts -> zero smooth curves
                wave = (
                    0.16 * math.sin(ang * 5.0 + seed * 1.1)
                    + 0.11 * math.cos(ang * 8.0 - seed * 0.7)
                    + 0.07 * math.sin(ang * 13.0 + seed * 2.3)
                )
                tuft = 0.09 if ((x * 29 + y * 47 + seed * 11) & 7) in (1, 5) else -0.04
                if math.hypot(dx, dy) <= 1.0 + wave + tuft:
                    pts.add((x, y))

        for x, y in pts:
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            h = ((x * 19 + y * 37 + seed * 13) & 15)
            top_open = (x, y - 1) not in pts
            left_open = (x - 1, y) not in pts
            bot_open = (x, y + 1) not in pts
            right_open = (x + 1, y) not in pts

            if tier == 0:
                if bot_open or right_open:
                    col = cha[1]
                elif top_open and left_open:
                    col = org[3]
                else:
                    col = org[1] if h < 8 else cha[2]
            elif tier == 1:
                if bot_open:
                    col = cha[1] if ny > 0.4 else org[1]
                elif right_open and nx > 0.3:
                    col = cha[2]
                elif (top_open and ny < 0.1) or (left_open and ny < 0.2):
                    col = yel[4] if (nx < -0.1 and h < 9) else org[5]
                elif ny < -0.25 and nx < 0.25:
                    col = org[5] if h < 10 else yel[4]
                elif ny < 0.28 and nx < 0.45:
                    col = org[4] if h < 9 else (cha[6] if h < 13 else org[3])
                else:
                    col = org[2] if h < 9 else cha[3]
            else:
                # Tier 2: Radiant sunlit top-left golden crown puffs
                if bot_open and ny > 0.25:
                    col = org[2] if h < 10 else cha[2]
                elif right_open and nx > 0.35:
                    col = org[3]
                elif (top_open or left_open) and ny < 0.15:
                    col = yel[5] if (nx < 0.2 and h < 11) else org[5]
                elif ny < -0.15 and nx < 0.3:
                    col = yel[5] if h < 7 else (org[5] if h < 13 else cha[7])
                elif ny < 0.3:
                    col = org[4] if h < 9 else (cha[7] if h < 13 else yel[4])
                else:
                    col = org[3] if h < 10 else cha[4]
            c.px(x, y, col)

    # Layer 0: Deep back/underside shadow boughs creating hollow depth around limbs
    back_puffs = [
        (14.0, 31.0, 8.5, 5.5, 1),
        (50.0, 32.0, 8.5, 5.5, 2),
        (23.0, 27.0, 9.0, 6.5, 3),
        (40.0, 27.5, 9.5, 6.5, 4),
        (31.5, 18.0, 13.0, 8.5, 5),
    ]
    for px_c, py_c, prx, pry, sd in back_puffs:
        paint_ginkgo_puff(px_c, py_c, prx, pry, tier=0, seed=sd)

    # Re-expose key dark fork crotches so branch structure reads inside the deep crown
    c.line(29, 34, 24, 25, dwd[1])
    c.line(34, 34, 39, 25, dwd[1])
    c.line(26, 35, 17, 30, dwd[1])
    c.line(37, 35, 46, 31, dwd[0])

    # Layer 1: Distinct asymmetric mid-canopy golden bough pads (drooping lower wings & lateral tiers)
    mid_puffs = [
        (11.0, 30.0, 7.2, 5.0, 11),   # far-left drooping golden fan-bough
        (19.5, 33.5, 6.5, 4.5, 12),   # lower-left foreground pad
        (44.5, 34.0, 6.8, 4.5, 13),   # lower-right foreground pad
        (52.5, 30.5, 7.5, 5.0, 14),   # far-right sweeping golden bough
        (14.5, 21.0, 8.0, 5.5, 15),   # mid-left shoulder bough
        (48.5, 21.5, 8.2, 5.5, 16),   # mid-right shoulder bough
        (31.5, 29.0, 7.8, 5.0, 17),   # central heart bough above trunk fork
        (24.0, 12.5, 8.0, 5.5, 18),   # upper-left mid lobe
        (39.5, 13.0, 8.2, 5.5, 19),   # upper-right mid lobe
    ]
    for px_c, py_c, prx, pry, sd in mid_puffs:
        paint_ginkgo_puff(px_c, py_c, prx, pry, tier=1, seed=sd)

    # Layer 2: Sunlit upper & front crown puffs with soaring irregular apex spire
    crown_puffs = [
        (30.5, 8.0, 7.8, 5.2, 21),    # soaring top golden crown spire
        (21.5, 15.5, 7.0, 4.8, 22),   # sunlit upper-left crown cloud
        (38.0, 16.5, 6.8, 4.6, 23),   # upper-right golden lobe
        (25.0, 23.5, 6.8, 4.5, 24),   # front-left luminous bough
        (37.5, 24.5, 6.4, 4.3, 25),   # front-right golden bough
        (11.5, 25.5, 5.2, 3.6, 26),   # sunlit left winglet puff
    ]
    for px_c, py_c, prx, pry, sd in crown_puffs:
        paint_ginkgo_puff(px_c, py_c, prx, pry, tier=2, seed=sd)

    # Individual crisp jutting golden fan-leaf sprigs breaking the outer silhouette organically
    leaf_sprigs = [
        (28, 2, yel[5]), (31, 2, org[5]), (24, 4, yel[5]), (36, 4, org[5]),
        (14, 14, yel[5]), (8, 19, yel[4]), (4, 25, org[5]), (3, 29, org[4]),
        (56, 20, org[4]), (59, 28, org[3]), (60, 31, cha[4]),
        (17, 38, org[3]), (46, 39, cha[3]),
    ]
    for lx, ly, lc in leaf_sprigs:
        c.px(lx, ly, lc)

    return c


# ---------------------------------------------------------------------------
# 9. se-w03-tmp-grav (2x3 = 32x48, Class A)
# 고찰 묘역 이끼 낀 화강암 묘비·소토바 목패
# Traditional tiered granite Japanese family gravestone backed by tall wooden sotoba slats.
# ---------------------------------------------------------------------------
def make_tmp_grav() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    crm = R["cream"]
    ced = R["cedar"]
    wod = R["wood"]
    dwd = R["darkwood"]
    ink = R["ink"]
    fol = R["foliage"]
    whi = R["white"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow beneath gravestone & sotoba rack
    c.rect(3, 45, 28, 46, asp[0])
    c.hline(6, 25, 47, asp[1])

    # --- 1) Tall Notched Wooden Sotoba Memorial Slats & Rack Behind Headstone (x=15..28, y=2..43) ---
    # Dark cedar holding rack behind gravestone
    c.vline(16, 18, 39, dwd[1])
    c.vline(28, 18, 43, dwd[1])
    c.hline(16, 28, 21, wod[2])
    c.hline(16, 28, 32, wod[2])

    # Three pale-cypress Sotoba slats with 5-element Gorinto notched tops & sumi-ink calligraphy
    sotoba_specs = [
        (17, 4, 37, True),
        (21, 2, 39, True),
        (25, 5, 41, False),
    ]
    for sx0, y_top, y_bot, bright in sotoba_specs:
        w_body = ced[6] if bright else ced[5]
        w_edge = ced[4] if bright else ced[3]
        for y in range(y_top, y_bot + 1):
            dy = y - y_top
            if dy == 0:
                # Pointed Hoju jewel tip
                c.px(sx0 + 1, y, crm[6] if bright else ced[6])
            elif dy in (2, 5, 8):
                # Pinched stupa notches along slat edges
                c.px(sx0 + 1, y, w_body)
                c.px(sx0, y, wod[2])
            else:
                c.px(sx0, y, w_body)
                c.px(sx0 + 1, y, w_body)
                c.px(sx0 + 2, y, w_edge)
                # Fine vertical black ink Sanskrit / kanji strokes down center
                if dy >= 10 and dy % 3 != 1 and y < y_bot - 3:
                    c.px(sx0 + 1, y, ink[1] if dy % 2 == 0 else wod[2])

    # --- 2) Tiered Japanese Granite Family Gravestone (Wahaka, x=3..24, y=11..45) ---
    # Bottom broad granite base (Gedai / Shiba-ishi, x=3..24, y=37..45)
    c.rect(3, 37, 24, 45, stn[0])
    c.rect(4, 38, 21, 39, stn[5])
    c.hline(4, 18, 38, stn[6])
    c.rect(4, 40, 20, 44, stn[3])
    c.rect(21, 38, 23, 44, stn[1])  # 3/4 shaded right stone thickness

    # Multi-lobed velvet moss cushions creeping up lower granite corners
    paint_moss_cluster(c, 5, 42, [(0, 0, 2), (2, 1, 1)], seed=13)
    paint_moss_cluster(c, 21, 43, [(0, 0, 1), (-2, 0, 1)], seed=27)

    # Middle granite pedestal block (Nakadai, x=6..21, y=29..37)
    c.rect(6, 29, 21, 37, stn[0])
    c.rect(7, 30, 18, 31, stn[5])
    c.hline(7, 16, 30, stn[6])
    c.rect(7, 32, 18, 36, stn[3])
    c.rect(19, 30, 20, 36, stn[2])  # 3/4 right side plane

    # Tall vertical rectangular Headstone Pillar (Sao-ishi, x=9..18, y=11..29)
    c.rect(9, 11, 18, 29, stn[0])
    # Crisp 3/4 flat square granite top plane (y=11..14)
    c.rect(10, 12, 17, 13, stn[5])
    c.hline(10, 15, 12, crm[5])
    c.hline(10, 16, 14, stn[6])
    # Front polished granite face (x=10..15, y=15..28) & 3/4 shaded right face (x=16..17)
    c.rect(10, 15, 15, 28, stn[4])
    c.vline(10, 15, 28, stn[5])
    c.rect(16, 13, 17, 28, stn[2])

    # Chiseled vertical family epitaph characters down front center of Sao-ishi (x=12..13, y=16..26)
    for ey in (16, 17, 19, 20, 22, 23, 25, 26):
        c.px(12, ey, stn[1])
        if ey % 2 == 0:
            c.px(13, ey, stn[1])
            c.px(13, ey + 1, stn[5])

    # Delicate weathered moss tuft on upper-left shoulder of middle pedestal
    paint_moss_cluster(c, 8, 30, [(0, 0, 1)], seed=59)

    # --- 3) Carved Front Water Basin, Incense Burner & Fresh Temple Flower Vases (y=25..38) ---
    # Front Mizubachi water block & glowing incense stick (x=10..16, y=34..38)
    c.rect(10, 34, 16, 38, stn[0])
    c.rect(11, 35, 15, 37, stn[4])
    c.hline(12, 14, 35, gls[3])      # clear offering water hollow
    c.px(13, 33, org[5])             # glowing red-orange incense tip
    c.px(13, 34, red[3])
    c.px(13, 31, cwh[4])             # delicate incense smoke wisp
    c.px(14, 30, cwh[3])

    # Twin granite flower tubes (Hanatate) with white & golden temple chrysanthemums
    for vx, is_l in ((6, True), (18, False)):
        c.rect(vx, 31, vx + 2, 37, stn[0])
        c.vline(vx + 1, 32, 36, stn[5] if is_l else stn[3])
        # Multi-lobed green leaves + bright white & yellow chrysanthemum blooms
        c.px(vx, 29, fol[4])
        c.px(vx + 2, 30, fol[2])
        c.px(vx + 1, 30, fol[3])
        c.px(vx + 1, 28, whi[6] if is_l else yel[5])
        c.px(vx + (0 if is_l else 2), 28, yel[5] if is_l else whi[6])
        c.px(vx + 1, 29, org[4])

    return c


# ---------------------------------------------------------------------------
# 10. se-w03-tmp-flr (3x2 = 48x32, Class C, decal=True)
# 고찰 회랑 붉은 옻칠 마루·연꽃 문양(바닥)
# Walkable dark polished temple veranda floorboards accented with a subtle gold crest.
# ---------------------------------------------------------------------------
def make_tmp_flr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    flw = R["floorwood"]
    brk = R["brick"]
    wod = R["wood"]
    cha = R["cha"]
    yel = R["yellow"]

    # Class C flat walkable floor decal: NO external drop shadow, calm low-contrast figure-ground!
    # Outer dark urushi temple corridor frame (x=1..46, y=1..30)
    c.rect(1, 1, 46, 30, flw[0])

    # Top & bottom veranda sill trim rails (Kamachi, y=1..2 and y=29..30)
    for y_rail in (1, 2, 29, 30):
        for x in range(1, 47):
            if y_rail in (1, 30):
                c.px(x, y_rail, flw[0])
            else:
                c.px(x, y_rail, cha[2] if (x % 6 != 0) else brk[2])

    # Muted brass nail-head corner accents on veranda sills
    for cx0, cy0 in ((2, 2), (45, 2), (2, 29), (45, 29), (23, 2), (24, 29)):
        c.px(cx0, cy0, yel[1])

    # Six horizontal dark red-lacquered (Shu-urushi / Benigara) temple veranda planks (y=3..28)
    plank_joints = [
        (3, 6, [16]),
        (7, 10, [34]),
        (11, 14, [11, 38]),
        (15, 18, [36]),
        (19, 22, [13, 39]),
        (23, 28, [18, 33]),
    ]
    for p_idx, (py0, py1, joints) in enumerate(plank_joints):
        for y in range(py0, py1 + 1):
            for x in range(2, 46):
                if y == py1 and py1 < 28:
                    # Calm 1-step horizontal plank seam
                    c.px(x, y, flw[0])
                    continue
                # Subtle diagonal urushi floor sheen & fine woodgrain
                sheen = abs((x - 18) + (y - 12)) < 9
                grain = ((x * 3 + y * 7 + p_idx * 5) % 9)
                if y == py0:
                    col = cha[3] if (sheen and grain < 5) else brk[2]
                elif grain == 0:
                    col = brk[1]
                elif grain in (3, 7) and sheen:
                    col = cha[3]
                else:
                    col = cha[2] if (x + p_idx) % 3 == 0 else brk[2]
                c.px(x, y, col)

        # Staggered vertical plank butt-joints & subtle wood pegs
        for jx in joints:
            for jy in range(py0, min(py1, 28)):
                c.px(jx, jy, flw[0])
            if py0 + 1 < 28:
                c.px(jx - 1, py0 + 1, cha[3])
                c.px(jx + 1, py0 + 1, cha[3])

    # Vertical end-grain trim strips at left (x=1) and right (x=46)
    c.vline(1, 2, 29, flw[0])
    c.vline(2, 3, 28, wod[2])
    c.vline(45, 3, 28, brk[1])
    c.vline(46, 2, 29, flw[0])

    # --- Subtle Flush Inlaid Muted-Gold 8-Petal Buddhist Lotus Crest (cx=23.5, cy=15.5) ---
    cx_m, cy_m = 23.5, 15.5
    for y in range(7, 25):
        for x in range(15, 33):
            dx = x - cx_m
            dy = y - cy_m
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Outer double lacquer medallion ring (r ~ 7.5..8.4)
            if 7.4 <= r <= 8.3:
                c.px(x, y, yel[1] if (dx + dy < 0) else cha[3])
            elif 6.5 <= r < 7.4:
                c.px(x, y, brk[1])
            elif 2.3 <= r < 6.5:
                # 8 symmetric pointed lotus petals around central seed pod
                petal_wave = abs(math.cos(ang * 4.0))
                petal_reach = 2.8 + 3.4 * petal_wave
                if r <= petal_reach:
                    if r >= petal_reach - 0.95:
                        c.px(x, y, yel[1] if (dx <= 0 and dy <= 1) else cha[4])
                    else:
                        c.px(x, y, cha[3])
            elif r < 2.3:
                # Central lotus seed-pod ring
                c.px(x, y, yel[1] if r >= 1.2 else brk[1])

    # Crisp central golden lotus seed dot
    c.rect(23, 15, 24, 16, cha[4])
    c.px(23, 15, yel[1])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w03-tmp-bud", 3, 4, "Class A", make_tmp_bud),
    ("se-w03-tmp-inc", 3, 3, "Class A", make_tmp_inc),
    ("se-w03-tmp-bell", 3, 4, "Class A", make_tmp_bell),
    ("se-w03-tmp-pag", 3, 4, "Class A", make_tmp_pag),
    ("se-w03-tmp-jizo", 3, 2, "Class A", make_tmp_jizo),
    ("se-w03-tmp-drum", 3, 2, "Class A", make_tmp_drum),
    ("se-w03-tmp-scr", 3, 3, "Class A", make_tmp_scr),
    ("se-w03-tmp-gink", 4, 4, "Class B", make_tmp_gink),
    ("se-w03-tmp-grav", 2, 3, "Class A", make_tmp_grav),
    ("se-w03-tmp-flr", 3, 2, "Class C (decal)", make_tmp_flr),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 344
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se03_shrine_temple_garden - Batch se03_b02 Ancient Buddhist Temple (4x QA + 1x | sengoku-edo.json)",
        fill=(238, 234, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 28, 38, 255),
            outline=(76, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 54, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(108, 96, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 40, 54, 255),
            outline=(104, 94, 118, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
