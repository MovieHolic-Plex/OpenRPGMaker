#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se02_b04.

World: sengoku_edo / Category: se02_jokamachi_inn_market / Batch: se02_b04
Title: 어시장·청과 시장·건어물·차 상인 노점 (10)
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


# ---------------------------------------------------------------------------
# 1. se-w02-mkt-fish (4x2 = 64x32, Class A)
# 도미·참치·문어 올린 목재 어물전 좌판
# Slanted wet cedar fishmonger stall displaying gleaming red snapper, tuna, and baskets.
# ---------------------------------------------------------------------------
def make_mkt_fish() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    pnk = R["pink"]
    brk = R["brick"]
    nav = R["navy"]
    til = R["tile"]
    gls = R["glass"]
    stl = R["steel"]
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    kin = R["kinari"]
    mid = R["midori"]
    fol = R["foliage"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow beneath trestle legs, water bucket, and fish basket
    c.rect(3, 28, 60, 29, asp[0])
    c.hline(6, 58, 30, asp[1])

    # --- 1) Under-Stall Trestle Frame, Water Bucket & Bamboo Catch Basket (y=21..29) ---
    # Dark under-counter recess
    c.rect(5, 22, 58, 27, asp[0])
    # Lower slatted cedar duckboard stretcher bar (x=7..56, y=25..26)
    c.hline(7, 56, 25, wod[3])
    c.hline(7, 56, 26, dwd[2])

    # Left wooden water rinse bucket under stall (x=10..18, y=22..28)
    c.rect(10, 22, 18, 28, dwd[1])
    c.rect(11, 23, 17, 27, ced[3])
    c.vline(11, 23, 27, ced[4])
    c.vline(13, 23, 27, wod[2])
    c.vline(15, 23, 27, wod[2])
    c.hline(11, 17, 25, cha[5])     # braided bamboo hoop
    c.hline(11, 17, 22, gls[4])     # brimming rinse water gleam
    c.px(12, 22, gls[6])

    # Right-center woven bamboo catch basket under stall (x=36..49, y=22..28)
    c.rect(36, 23, 49, 28, dwd[1])
    for by in range(23, 28):
        for bx in range(37, 49):
            c.px(bx, by, cha[5] if (bx + by) % 2 == 0 else cha[3])
    c.hline(37, 48, 23, cha[6])
    # Silver sardines/fish tails glinting inside lower basket
    for sx in (39, 41, 44, 46):
        c.px(sx, 22, til[5])
        c.px(sx + 1, 22, whi[5])

    # Three sturdy damp cedar trestle legs (left x=4..7, center x=30..33, right x=56..59)
    for lx0 in (4, 30, 56):
        c.rect(lx0, 21, lx0 + 3, 29, dwd[0])
        c.vline(lx0 + 1, 22, 28, ced[3])
        c.vline(lx0 + 2, 22, 28, wod[3])
        # Damp darkened wet wood foot at bottom of leg
        c.hline(lx0 + 1, lx0 + 2, 27, wod[2])
        c.hline(lx0 + 1, lx0 + 2, 28, dwd[2])

    # --- 2) Slanted 3/4 Wet Cedar Fishmonger Display Board (x=2..61, y=4..21) ---
    c.rect(2, 5, 61, 21, dwd[0])
    c.px(2, 5, None)
    c.px(61, 5, None)

    # Raised rear splash guard rail (y=5..6)
    c.hline(3, 60, 5, ced[5])
    c.hline(3, 60, 6, wod[3])

    # Slanted wet cypress plank deck (x=3..60, y=7..18)
    for y in range(7, 19):
        for x in range(3, 61):
            # Subtle horizontal plank seams & damp water-darkened patches
            if y in (10, 14):
                col = wod[3] if (x + y) % 7 != 0 else wod[2]
            elif (x + y * 2) % 13 == 0:
                col = gls[5] if x < 42 else ced[5]  # wet water sheen on cedar
            elif x < 24 and y < 14:
                col = ced[5] if (x + y) % 4 != 0 else ced[4]
            else:
                col = ced[4] if (x * 3 + y) % 5 != 0 else flw[3]
            c.px(x, y, col)

    # Left & right side board rims
    c.vline(3, 6, 19, ced[5])
    c.vline(60, 6, 19, wod[3])

    # Front drainage gutter & thick wet cedar front apron (y=19..21)
    c.hline(3, 60, 19, ced[6])      # sunlit front cedar lip
    c.hline(3, 60, 20, flw[2])
    c.hline(4, 59, 21, dwd[1])
    # Glistening water droplets along the front drainage lip
    for wx in (9, 17, 27, 45, 54):
        c.px(wx, 19, cwh[5])
        c.px(wx, 20, gls[5])
    c.px(17, 22, gls[6])            # falling water drop into rinse bucket!

    # Wooden vertical price fuda plaque standing at rear-left (x=5..8, y=2..7)
    c.rect(5, 2, 8, 7, dwd[1])
    c.rect(6, 3, 7, 6, kin[5])
    c.px(6, 4, ink[1])
    c.px(7, 5, ink[1])

    # --- 3) Left Display: Sasa Bamboo Leaves, Crushed Ice & Two Gleaming Red Sea Bream / Tai (x=5..22, y=7..18) ---
    # Fresh green sasa leaf bed & crushed salt/ice crystals
    for sy in range(8, 18):
        for sx in range(5, 22):
            if (sx + sy) % 3 == 0:
                c.px(sx, sy, mid[4] if sy < 13 else fol[3])
            elif (sx * 2 + sy) % 4 == 0:
                c.px(sx, sy, cwh[4] if (sx + sy) % 2 == 0 else whi[6])

    def draw_tai_snapper(x0: int, y0: int) -> None:
        # Plump prized Edo Madai (red sea bream) facing left with forked tail on right (13px wide x 5px tall)
        # Dorsal spiny fin & tail outline
        c.hline(x0 + 3, x0 + 8, y0 - 1, red[3])
        c.px(x0 + 5, y0 - 1, pnk[4])
        # Forked crimson tail fin at x0+11..x0+12
        c.px(x0 + 11, y0, red[3])
        c.px(x0 + 12, y0 - 1, red[4])
        c.px(x0 + 11, y0 + 1, red[2])
        c.px(x0 + 11, y0 + 2, red[3])
        c.px(x0 + 12, y0 + 3, red[2])
        # Upper crimson-pink back & gleaming scale rows
        c.hline(x0 + 2, x0 + 9, y0, red[4])
        c.px(x0 + 4, y0, pnk[5])
        c.px(x0 + 7, y0, pnk[4])
        c.hline(x0 + 1, x0 + 10, y0 + 1, pnk[4])
        c.px(x0 + 1, y0 + 1, red[3])
        c.px(x0 + 3, y0 + 1, whi[6])    # wet specular highlight
        c.px(x0 + 6, y0 + 1, red[4])
        c.px(x0 + 9, y0 + 1, red[3])
        # Silvery-pink belly & crisp dark eye
        c.hline(x0 + 1, x0 + 10, y0 + 2, pnk[5])
        c.hline(x0 + 3, x0 + 8, y0 + 2, whi[6])
        c.px(x0, y0 + 1, red[2])        # snout
        c.px(x0 + 2, y0 + 1, ink[0])    # dark fish eye
        c.hline(x0 + 2, x0 + 9, y0 + 3, crm[4])
        c.px(x0 + 5, y0 + 3, red[3])    # pectoral fin

    draw_tai_snapper(6, 8)
    draw_tai_snapper(8, 14)

    # --- 4) Center Display: Prized Bluefin Tuna (Maguro) Section, Toro Fillets & Deba Knife (x=23..43, y=6..18) ---
    # Thick cypress manaita chopping block (x=24..42, y=12..18)
    c.rect(24, 12, 42, 18, wod[2])
    c.rect(25, 12, 41, 16, ced[6])
    c.hline(25, 41, 17, ced[4])

    # Massive Bluefin Tuna half-body/loin at rear-center (x=23..39, y=6..12)
    c.rect(24, 6, 37, 11, nav[0])
    # Metallic indigo-steel tuna dorsal skin with top-left wet sheen
    c.hline(25, 36, 6, nav[3])
    c.hline(24, 37, 7, til[4])
    c.hline(26, 33, 7, til[6])          # bright wet silver-blue highlight along tuna back
    c.hline(24, 37, 8, nav[2])
    c.hline(25, 36, 9, til[3])
    # Crescent tuna tail fin on left (x=22..23, y=6..10)
    c.px(22, 6, nav[2])
    c.px(23, 7, til[4])
    c.px(23, 8, nav[1])
    c.px(22, 10, nav[2])
    c.px(23, 9, til[3])
    # Rich ruby-red Maguro cross-section cut face on right end of tuna loin (x=35..39, y=7..11)
    c.rect(35, 7, 38, 11, red[1])
    c.rect(36, 8, 38, 10, red[3])
    c.px(36, 8, pnk[4])                 # marbled pink o-toro rim
    c.px(37, 8, whi[5])                 # white fat marbling seam
    c.px(37, 9, red[4])

    # Two sliced ruby akami & pink toro fillets laid on cypress cutting board (x=26..34, y=13..16)
    c.rect(26, 13, 30, 15, red[3])
    c.hline(26, 30, 13, pnk[4])
    c.px(28, 14, whi[5])
    c.rect(31, 13, 35, 15, red[2])
    c.hline(31, 35, 13, red[4])
    c.px(33, 14, pnk[5])

    # Gleaming steel Deba fishmonger knife resting on right of cutting board (x=36..41, y=13..16)
    c.hline(36, 39, 14, stl[6])
    c.hline(36, 39, 15, stl[4])
    c.hline(40, 41, 15, cha[6])         # magnolia wood handle

    # --- 5) Right Display: Woven Bamboo Zaru Tray with Boiled Crimson Octopus / Tako (x=44..59, y=6..18) ---
    # Round/oval shallow woven bamboo basket tray
    c.ellipse(51.5, 12.5, 7.5, 5.5, dwd[1])
    c.ellipse(51.5, 12.5, 6.8, 4.8, cha[5])
    for ty in range(8, 17):
        for tx in range(45, 59):
            dx = (tx - 51.5) / 6.3
            dy = (ty - 12.5) / 4.3
            if dx * dx + dy * dy <= 1.0:
                c.px(tx, ty, cha[6] if (tx + ty) % 2 == 0 else yel[3])

    # Plump boiled crimson Edo Octopus (Madako) inside basket (cx=51, cy=11)
    # Round glossy crimson octopus head/mantle (x=49..53, y=7..11)
    c.ellipse(51.0, 9.0, 2.6, 2.3, red[1])
    c.ellipse(51.0, 8.8, 2.0, 1.7, red[3])
    c.px(50, 8, red[4])
    c.px(50, 7, pnk[5])                 # wet glossy highlight on octopus head
    # Curling crimson tentacles with cream-white suction cups radiating across tray
    tentacles = [
        (48, 11, red[2]), (47, 12, red[3]), (46, 13, brk[3]), (47, 14, crm[5]),
        (49, 12, red[3]), (48, 14, red[2]), (49, 15, crm[6]), (50, 15, red[3]),
        (51, 12, red[2]), (51, 13, crm[5]), (52, 14, red[3]), (52, 16, red[2]),
        (53, 11, red[3]), (54, 12, crm[6]), (55, 13, red[2]), (56, 14, crm[5]),
        (54, 10, red[2]), (56, 11, red[3]), (57, 12, pnk[5]),
    ]
    for ox, oy, oc in tentacles:
        c.px(ox, oy, oc)

    # Small wooden price tag on right basket rim (x=56..58, y=5..8)
    c.rect(56, 5, 58, 8, dwd[1])
    c.vline(57, 6, 7, kin[5])
    c.px(57, 6, ink[1])

    return c


# ---------------------------------------------------------------------------
# 2. se-w02-mkt-tub (3x2 = 48x32, Class A)
# 살아있는 잉어·조개 담긴 나무 수조 2개
# Twin wide bamboo-hooped wooden market tubs brimming with glistening fish and clams.
# ---------------------------------------------------------------------------
def make_mkt_tub() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    mid = R["midori"]
    gls = R["glass"]
    tel = R["teal"]
    til = R["tile"]
    stl = R["steel"]
    org = R["orange"]
    red = R["red"]
    whi = R["white"]
    crm = R["cream"]
    stn = R["stone"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow & damp market duckboard slats beneath twin tubs
    c.rect(2, 27, 45, 29, asp[0])
    c.hline(4, 43, 30, asp[1])

    # Wet wooden duckboard pallet slats under both tubs (x=2..45, y=24..28)
    c.hline(2, 45, 25, wod[3])
    c.hline(2, 45, 26, dwd[2])
    for sx in range(3, 45, 5):
        c.rect(sx, 24, min(44, sx + 3), 27, ced[3] if sx < 26 else wod[4])
        c.hline(sx, min(44, sx + 3), 27, dwd[1])

    def draw_cedar_tub(cx: float, cy_top: float, rx: float, ry: float, y_bot: int) -> None:
        x0 = int(round(cx - rx))
        x1 = int(round(cx + rx))
        # Front cylindrical stave wall dropping from cy_top to y_bot with curved bottom arc
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(rx, 0.1)
            if abs(nx) > 1.0:
                continue
            arc_drop = int(round(math.sqrt(max(0.0, 1.0 - nx * nx)) * (ry * 0.78)))
            y_start = int(round(cy_top))
            y_end = y_bot - int(round(ry * 0.78)) + arc_drop

            # Cylindrical top-left lighting across vertical cedar staves
            if x == x0 or x == x1:
                stave_c = dwd[0]
            elif (x - x0) % 3 == 0:
                stave_c = wod[2]        # vertical stave joint seam
            elif nx < -0.35:
                stave_c = ced[5]
            elif nx < 0.2:
                stave_c = ced[4]
            elif nx < 0.65:
                stave_c = flw[3]
            else:
                stave_c = wod[3]

            c.vline(x, y_start, y_end, stave_c)
            c.px(x, y_end, dwd[0])      # crisp bottom silhouette

            # Two braided bamboo barrel hoops following cylinder curvature
            for hoop_off, h_hi, h_mid, h_sh in (
                (3, cha[7], cha[5], mid[3]),
                (7, cha[6], cha[4], cha[2]),
            ):
                hy = y_start + hoop_off + int(round(arc_drop * 0.65))
                if y_start + 1 <= hy < y_end:
                    if x in (x0, x1):
                        c.px(x, hy, dwd[1])
                    else:
                        c.px(x, hy, h_hi if nx < -0.15 else (h_mid if nx < 0.45 else h_sh))

        # Top 3/4 oval cedar rim & recessed inner wall
        c.ellipse(cx, cy_top, rx, ry, dwd[0])
        c.ellipse(cx, cy_top, rx - 0.8, ry - 0.7, ced[5])
        # Shade bottom-right half of rim slightly for crisp 3/4 bevel
        for y in range(int(cy_top), int(cy_top + ry + 1)):
            for x in range(int(cx), x1 + 1):
                dx = (x - cx) / max(rx - 0.8, 0.1)
                dy = (y - cy_top) / max(ry - 0.7, 0.1)
                if 0.68 <= dx * dx + dy * dy <= 1.0:
                    c.px(x, y, ced[3])
        # Inner dark wet cedar wall visible at back of tub before water surface
        c.ellipse(cx, cy_top + 0.3, rx - 1.9, ry - 1.6, wod[1])

    # --- 1) Left Market Tub: Deep Clear Water & Swimming Live Carp (cx=13.0, cy=12.0) ---
    draw_cedar_tub(13.0, 12.0, 10.5, 6.2, 26)
    # Deep cool water surface inside left tub
    c.ellipse(13.0, 12.8, 8.4, 4.4, gls[2])
    c.ellipse(12.6, 12.6, 7.2, 3.6, tel[2])
    c.ellipse(13.0, 13.0, 5.8, 2.8, gls[3])

    # Live Carp 1: Vibrant Golden-Orange & White Koi/Higoi curving across upper water (x=7..17, y=10..13)
    koi_pts = [
        (7, 12, org[4]), (8, 11, whi[6]), (8, 12, org[5]),
        (9, 11, org[5]), (10, 11, red[3]), (11, 11, whi[6]), (12, 11, org[4]),
        (10, 12, org[4]), (11, 12, org[5]), (12, 12, red[3]), (13, 12, org[4]),
        (14, 12, whi[6]), (15, 11, org[5]), (15, 13, org[4]),  # fanned tail
        (8, 11, kur[0]),  # lively eye at head
    ]
    for kx, ky, kc in koi_pts:
        c.px(kx, ky, kc)

    # Live Carp 2: Sleek Silver-Blue River Carp (Magoi) swimming right below (x=10..19, y=13..16)
    magoi_pts = [
        (10, 14, til[5]), (11, 15, til[4]), (10, 15, whi[5]),   # tail fin
        (12, 14, til[4]), (13, 14, til[6]), (14, 14, stl[5]), (15, 14, til[4]),
        (13, 15, til[3]), (14, 15, til[5]), (15, 15, til[3]), (16, 15, til[4]),
        (17, 14, til[5]), (18, 14, kur[0]), (18, 15, til[3]),   # head & eye
    ]
    for mx, my, mc in magoi_pts:
        c.px(mx, my, mc)

    # Concentric water ripple arcs & bright surface glints in left tub
    for rx_p, ry_p, rc in ((6, 11, gls[5]), (7, 10, whi[6]), (16, 10, gls[5]), (17, 11, gls[6]), (11, 16, gls[5])):
        c.px(rx_p, ry_p, rc)

    # --- 2) Right Market Tub: Brimming with Glossy Clams / Hamaguri & Bamboo Scoop (cx=35.0, cy=13.0) ---
    draw_cedar_tub(35.0, 13.0, 10.0, 6.0, 27)
    # Shallow clear brine water base inside right tub
    c.ellipse(35.0, 13.7, 7.9, 4.1, gls[2])
    c.ellipse(35.0, 13.8, 6.8, 3.4, gls[3])

    # Heaped glistening Edo Clams (Hamaguri & Asari) mounded in shallow brine (x=28..42, y=10..17)
    clam_shells = [
        (29, 13, stn[4], crm[5]), (31, 11, cha[5], crm[6]), (34, 11, stn[5], whi[6]),
        (37, 11, cha[4], cha[6]), (39, 12, kur[3], stn[5]), (30, 14, cha[6], whi[6]),
        (33, 13, kur[2], stn[4]), (36, 13, crm[5], whi[6]), (38, 14, cha[5], crm[5]),
        (40, 14, stn[4], stn[6]), (31, 15, stn[4], crm[5]), (34, 15, cha[6], whi[6]),
        (37, 15, kur[3], stn[5]), (35, 16, crm[4], crm[6]), (32, 12, stn[3], stn[5]),
    ]
    for sx, sy, c_body, c_hi in clam_shells:
        c.px(sx, sy, c_body)
        c.px(sx + 1, sy, c_hi)
        c.px(sx, sy + 1, kur[1])        # crisp dark shell seam

    # Brine water glints around the clams
    for wx, wy in ((28, 13), (35, 10), (41, 13), (33, 17)):
        c.px(wx, wy, gls[6])

    # Small woven bamboo clam-scoop ladle resting across front-right rim of right tub (x=39..45, y=15..20)
    c.ellipse(40.5, 16.5, 2.2, 1.5, dwd[1])
    c.rect(40, 16, 41, 17, cha[6])
    c.px(40, 16, cha[7])
    c.line(42, 17, 45, 20, cha[6])
    c.line(42, 18, 45, 21, dwd[1])

    return c


# ---------------------------------------------------------------------------
# 3. se-w02-mkt-veg (3x2 = 48x32, Class A)
# 무·가지·호박·귤 담긴 대나무 바구니 좌판
# Colorful Edo produce stand heaped with white daikon radishes, purple eggplants, and oranges.
# ---------------------------------------------------------------------------
def make_mkt_veg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    grn = R["green"]
    fol = R["foliage"]
    mid = R["midori"]
    org = R["orange"]
    red = R["red"]
    brk = R["brick"]
    pnk = R["pink"]
    nav = R["navy"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow beneath stepped 2-tier wooden Yaoya produce stand
    c.rect(2, 28, 45, 29, asp[0])
    c.hline(5, 42, 30, asp[1])

    # --- 1) Stepped Two-Tier Cedar Produce Rack & Front Support Frame (x=2..45, y=4..29) ---
    c.rect(2, 5, 45, 27, dwd[0])
    # Under-rack shadow & three stout wooden legs (left x=3..6, center x=22..25, right x=41..44)
    c.rect(4, 25, 43, 28, asp[0])
    for lx0 in (3, 22, 41):
        c.rect(lx0, 23, lx0 + 3, 29, dwd[0])
        c.vline(lx0 + 1, 24, 28, ced[3])
        c.vline(lx0 + 2, 24, 28, wod[3])
    # Front cedar apron board & lower shelf crossbar (y=23..25)
    c.hline(3, 44, 23, ced[5])
    c.hline(3, 44, 24, wod[3])
    c.hline(3, 44, 25, dwd[1])
    # Side wooden frame stiles & center divider
    c.vline(2, 5, 24, dwd[0])
    c.vline(3, 5, 23, ced[4])
    c.vline(23, 5, 23, wod[2])
    c.vline(24, 5, 23, ced[3])
    c.vline(44, 5, 23, wod[3])
    c.vline(45, 5, 24, dwd[0])
    # Mid-step timber rail separating upper rear baskets and lower front baskets (y=13..14)
    c.hline(3, 44, 13, ced[4])
    c.hline(3, 44, 14, dwd[1])

    def draw_bamboo_basket_box(x0: int, y0: int, x1: int, y1: int) -> None:
        # 3/4 rectangular woven bamboo market tray with braided golden rim & front basket weave
        c.rect(x0, y0, x1, y1, dwd[1])
        c.hline(x0 + 1, x1 - 1, y0, cha[6])
        c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 3, cha[2])
        # Front woven bamboo basket lip (y1-2 .. y1-1)
        for wy in range(y1 - 2, y1):
            for wx in range(x0 + 1, x1):
                if wy == y1 - 2:
                    c.px(wx, wy, cha[7] if wx % 2 == 0 else yel[4])
                else:
                    c.px(wx, wy, cha[5] if (wx + wy) % 2 == 0 else cha[3])

    # --- 2) Upper-Left Basket (x=4..22, y=4..13): Fresh White Daikon Radishes with Lush Green Tops ---
    draw_bamboo_basket_box(4, 4, 22, 13)
    # Lush emerald leafy daikon greens spilling over left side (x=3..10, y=3..10)
    leaf_clusters = [
        (3, 5, grn[3]), (4, 4, grn[4]), (5, 3, grn[5]), (6, 4, fol[4]), (7, 4, grn[3]),
        (3, 7, fol[3]), (4, 6, grn[5]), (5, 5, grn[4]), (6, 6, fol[3]), (7, 6, grn[4]),
        (4, 8, grn[3]), (5, 7, fol[4]), (6, 8, grn[3]), (7, 8, fol[2]), (5, 9, grn[4]),
    ]
    for lx, ly, lc in leaf_clusters:
        c.px(lx, ly, lc)
    # Three plump snow-white Edo Daikon roots laid neatly in basket (x=7..21, y=5..10)
    for ry0, rx_end in ((5, 20), (7, 21), (9, 19)):
        c.hline(8, rx_end, ry0, whi[6])
        c.hline(8, rx_end - 1, ry0 + 1, crm[4] if ry0 < 9 else crm[3])
        c.px(7, ry0, grn[4])            # green root collar
        c.px(rx_end + 1, ry0, crm[5])   # tapered radish tip

    # --- 3) Upper-Right Basket (x=25..43, y=4..13): Ribbed Edo Kabocha Pumpkins ---
    draw_bamboo_basket_box(25, 4, 43, 13)
    # Three plump ribbed kabocha squash globes (deep forest-green & mottled amber-orange)
    kabocha_specs = [
        (29.0, 8.0, 3.4, 2.8, mid[2], mid[4], fol[4]),   # deep green kuri-kabocha left
        (35.0, 7.5, 3.6, 3.0, org[2], org[4], yel[4]),   # golden-orange Edo kabocha center
        (40.0, 8.3, 3.0, 2.6, mid[1], mid[3], mid[5]),   # dark mottled green kabocha right
    ]
    for kcx, kcy, krx, kry, c_sh, c_mid, c_hi in kabocha_specs:
        c.ellipse(kcx, kcy, krx, kry, dwd[1])
        c.ellipse(kcx, kcy, krx - 0.5, kry - 0.5, c_mid)
        # Vertical pumpkin ribs & top-left highlight
        icx, icy = int(round(kcx)), int(round(kcy))
        c.vline(icx - 1, icy - 1, icy + 1, c_hi)
        c.vline(icx, icy - 1, icy + 1, c_sh)
        c.vline(icx + 1, icy - 1, icy + 1, c_mid)
        # Woody pumpkin stem on top
        c.px(icx, icy - 2, cha[6])
        c.px(icx + 1, icy - 2, cha[4])

    # --- 4) Lower-Left Front Basket (x=4..22, y=14..23): Glossy Purple Edo Eggplants / Nasu ---
    draw_bamboo_basket_box(4, 14, 22, 23)
    # Heap of plump glossy dark aubergine-purple eggplants with green calyx caps & bright specular dots
    eggplants = [
        (6, 16, 10, True),
        (11, 15, 16, False),
        (16, 16, 20, True),
        (7, 18, 13, False),
        (13, 18, 19, True),
    ]
    for ex0, ey0, ex1, stem_left in eggplants:
        c.rect(ex0, ey0, ex1, ey0 + 2, brk[0])
        c.hline(ex0 + 1, ex1 - 1, ey0, red[0])
        c.hline(ex0 + 1, ex1 - 1, ey0 + 1, brk[1])
        # Glossy purple-pink top-left sheen
        c.px(ex0 + 2, ey0, pnk[3])
        c.px(ex0 + 3, ey0, pnk[5])
        # Green leafy calyx cap at stem end
        sx = ex0 if stem_left else ex1
        c.px(sx, ey0, grn[3])
        c.px(sx, ey0 + 1, fol[2])
        c.px(ex1 if stem_left else ex0, ey0 + 1, nav[0])

    # --- 5) Lower-Right Front Basket (x=25..43, y=14..23): Pyramid of Bright Mikan Oranges ---
    draw_bamboo_basket_box(25, 14, 43, 23)
    # Back row & front pyramid of glowing tangerine Mikan oranges (3x3px mini spheres)
    mikan_centers = [
        (28, 16), (31, 15), (34, 15), (37, 15), (40, 16),
        (27, 18), (30, 18), (33, 18), (36, 18), (39, 18), (41, 18),
        (32, 16), (35, 16), (38, 16),
    ]
    for mx, my in mikan_centers:
        c.rect(mx - 1, my - 1, mx + 1, my + 1, org[2])
        c.px(mx - 1, my - 1, org[4])
        c.px(mx, my - 1, yel[5])        # bright citrus highlight
        c.px(mx - 1, my, org[4])
        c.px(mx, my, org[3])
        if (mx + my) % 3 == 0:
            c.px(mx, my - 1, grn[4])    # tiny green mikan leaf!

    # Wooden vertical Yaoya price signboard at rear-center post (x=22..25, y=1..6)
    c.rect(22, 1, 25, 6, dwd[1])
    c.rect(23, 2, 24, 5, kin[5])
    c.px(23, 3, ink[1])
    c.px(24, 4, red[3])

    return c


# ---------------------------------------------------------------------------
# 4. se-w02-mkt-tea (3x3 = 48x48, Class A)
# 녹차 잎 보관 대형 도자기 찻독(차츠보) 선반
# Tea merchant wooden rack lined with large glazed ceramic tea-leaf jars and bamboo scoops.
# ---------------------------------------------------------------------------
def make_mkt_tea() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    sol = R["soil"]
    yel = R["yellow"]
    mid = R["midori"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    tel = R["teal"]
    red = R["red"]
    crm = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow beneath Uji-cha tea merchant rack & cabinet counter
    c.rect(3, 44, 44, 46, asp[0])
    c.hline(6, 41, 47, asp[1])

    # --- 1) Two-Tier Keyaki & Cedar Tea Merchant Display Cabinet (x=3..44, y=4..44) ---
    # Upper shelf back framing & rear timber rail (x=4..43, y=5..24)
    c.rect(4, 6, 43, 25, dwd[0])
    # Open dark wood back lattice / wainscot behind tea jars so glazed jars pop cleanly
    c.rect(5, 7, 42, 22, dwd[1])
    for gx in range(9, 42, 6):
        c.vline(gx, 7, 22, dwd[2])
    # Top cornice beam of tea rack (y=5..7)
    c.hline(3, 44, 5, dwd[0])
    c.hline(4, 43, 6, ced[4])
    c.hline(4, 43, 7, wod[3])

    # Upper shelf plank supporting the three large Chatsubo jars (y=19..22)
    c.rect(4, 19, 43, 22, wod[3])
    c.hline(4, 43, 19, ced[4])
    c.hline(4, 43, 21, ced[5])
    c.hline(4, 43, 22, dwd[0])

    # --- 2) Three Large Glazed Ceramic Uji Tea-Leaf Jars / Chatsubo on Upper Shelf (y=6..20) ---
    jar_specs = [
        (11, "amber"),   # Left Shigaraki amber-ash drip-glaze chatsubo
        (24, "celadon"), # Center Oribe emerald-celadon drip-glaze chatsubo
        (36, "seto"),    # Right dark Seto iron-brown & ochre drip-glaze chatsubo
    ]
    for jcx, style in jar_specs:
        # Contact shadow on upper shelf
        c.hline(jcx - 4, jcx + 4, 20, dwd[1])
        # Plump shouldered ceramic jar silhouette (width 9px: jcx-4..jcx+4, height y=8..20)
        for jy in range(8, 20):
            if jy == 8:
                hw = 2
            elif jy in (9, 19):
                hw = 3
            elif jy in (10, 11, 12, 13, 14, 15, 16):
                hw = 4
            else:
                hw = 3
            for dx in range(-hw, hw + 1):
                x = jcx + dx
                if dx == -hw or dx == hw or jy == 19:
                    c.px(x, jy, dwd[0])
                    continue
                # Upper shoulder natural kiln ash/celadon drip glaze (jy <= 12) vs lower stoneware body
                is_drip = (jy <= 11) or (jy == 12 and (dx + jcx) % 2 == 0)
                if style == "amber":
                    if is_drip:
                        col = cha[6] if dx < 0 else (cha[5] if dx <= 1 else cha[3])
                    else:
                        col = sol[4] if dx < 0 else (sol[3] if dx <= 1 else sol[1])
                elif style == "celadon":
                    if is_drip:
                        col = mid[6] if dx < 0 else (mid[4] if dx <= 1 else mid[2])
                    else:
                        col = cha[5] if dx < 0 else (cha[4] if dx <= 1 else cha[2])
                else:
                    if is_drip:
                        col = yel[4] if dx < 0 else (cha[5] if dx <= 1 else cha[3])
                    else:
                        col = wod[4] if dx < 0 else (wod[3] if dx <= 1 else dwd[2])
                c.px(x, jy, col)

        # Glossy top-left ceramic kiln specular highlight on shoulder
        c.px(jcx - 2, 10, whi[6] if style == "celadon" else yel[5])
        c.px(jcx - 2, 11, mid[7] if style == "celadon" else cha[7])

        # Ceramic lug ears on jar shoulders & tied crimson silk sealing cord
        c.px(jcx - 4, 10, cha[4])
        c.px(jcx + 4, 10, cha[3])
        c.hline(jcx - 2, jcx + 2, 9, red[3])
        c.px(jcx, 10, red[4])           # decorative kumihimo knot in front

        # Washi/brocade paper mouth cover tied over jar neck (y=6..8)
        c.rect(jcx - 2, 6, jcx + 2, 8, crm[5])
        c.hline(jcx - 2, jcx + 1, 6, whi[6])
        c.hline(jcx - 2, jcx + 2, 8, red[3])

        # White square calligraphy tea-grade label ("茶") pasted on jar belly (y=13..16)
        c.rect(jcx - 1, 13, jcx + 1, 16, kin[5])
        c.px(jcx, 14, ink[1])
        c.px(jcx, 15, ink[2])

    # --- 3) Lower Stepped Tasting & Weighing Counter Top Plane (x=3..44, y=23..33) ---
    c.rect(3, 23, 44, 33, dwd[0])
    c.rect(4, 23, 43, 31, flw[4])
    for ty in range(23, 32):
        for tx in range(4, 44):
            if ty == 23:
                c.px(tx, ty, ced[3])
            elif (tx + ty * 3) % 9 == 0:
                c.px(tx, ty, ced[5] if tx < 30 else flw[3])
    c.hline(4, 43, 31, ced[6])          # crisp sunlit front counter lip
    c.hline(3, 44, 32, wod[3])
    c.hline(3, 44, 33, dwd[0])

    # Items on Lower Counter Deck:
    # (A) Left Open Wooden Square Masu Box Brimming with Vibrant Loose Sencha Leaves & Bamboo Scoop (x=6..16, y=24..30)
    c.rect(6, 24, 15, 30, dwd[0])
    c.frame(6, 24, 15, 29, ced[5])
    c.hline(6, 15, 30, wod[3])
    # Mound of rich emerald-green sencha tea leaves
    for ly in range(25, 29):
        for lx in range(7, 15):
            c.px(lx, ly, grn[4] if (lx + ly) % 3 == 0 else (fol[4] if lx < 11 else fol[2]))
    c.px(9, 25, lwn[5])
    # Carved golden bamboo chami tea scoop resting diagonally on leaves (x=12..17, y=24..28)
    c.line(12, 26, 16, 24, cha[7])
    c.line(13, 27, 16, 25, cha[5])

    # (B) Center Open Round Lacquer Matcha/Gyokuro Caddy & Bamboo Scoop (x=19..28, y=24..30)
    c.ellipse(23.5, 27.0, 4.5, 3.0, kur[0])
    c.ellipse(23.5, 26.8, 3.8, 2.4, red[2])     # vermilion-rimmed lacquer tea bowl
    c.ellipse(23.5, 26.7, 3.0, 1.8, grn[3])
    c.px(22, 26, grn[5])                        # bright jade matcha powder highlight
    c.px(23, 26, lwn[5])
    c.px(24, 27, fol[3])
    # Second bamboo scoop beside center caddy (x=27..30, y=27..30)
    c.line(26, 27, 29, 29, yel[4])
    c.px(29, 30, cha[5])

    # (C) Right Tasting Set: Cast-Iron Tetsubin Kettle & Two Celadon Yunomi Teacups on Tray (x=31..42, y=24..30)
    c.rect(31, 25, 42, 30, dwd[1])
    c.rect(32, 26, 41, 29, wod[4])
    # Small dark iron tea kettle on left of tray (x=32..36, y=24..28)
    c.ellipse(34.0, 26.5, 2.2, 1.8, kur[1])
    c.px(33, 25, kur[4])
    c.hline(33, 35, 24, kur[2])                 # arched kettle handle
    c.px(34, 25, cha[6])                        # brass lid knob
    # Two celadon green teacups filled with warm green tea (x=37..41, y=26..29)
    for cx0 in (37, 40):
        c.rect(cx0, 26, cx0 + 1, 28, tel[5])
        c.px(cx0, 26, grn[4])
        c.px(cx0 + 1, 28, tel[3])

    # --- 4) Front Cabinet Base with Sliding Slatted Hikido Doors (x=4..43, y=34..44) ---
    c.rect(4, 34, 43, 44, dwd[0])
    # Left & right corner posts + center muntin + short feet cutouts
    c.vline(5, 34, 44, wod[3])
    c.vline(42, 34, 44, wod[2])
    c.rect(8, 43, 21, 44, asp[0])
    c.rect(26, 43, 39, 44, asp[0])
    # Twin sliding cedar lattice doors (left x=6..23, right x=24..41, y=34..42)
    for dx0, dx1 in ((6, 23), (24, 41)):
        c.rect(dx0, 34, dx1, 42, dwd[1])
        c.frame(dx0, 34, dx1, 42, ced[3])
        for sx in range(dx0 + 2, dx1 - 1, 2):
            c.vline(sx, 35, 41, flw[3] if dx0 == 6 else ced[3])
        # Recessed dark finger pull on each sliding door
        pull_x = dx1 - 2 if dx0 == 6 else dx0 + 2
        c.vline(pull_x, 37, 39, kur[0])

    return c


# ---------------------------------------------------------------------------
# 5. se-w02-mkt-dry (3x2 = 48x32, Class A)
# 다시마·가쓰오부시·김 건어물 진열 나무함
# Slanted wooden market trays packed with dried kelp bundles, bonito blocks, and seaweed.
# ---------------------------------------------------------------------------
def make_mkt_dry() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    brk = R["brick"]
    pnk = R["pink"]
    mos = R["moss"]
    mid = R["midori"]
    fol = R["foliage"]
    strw = R["straw"]
    kur = R["kuro"]
    red = R["red"]
    crm = R["cream"]
    kin = R["kinari"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow beneath Kanbutsu-ya (dried seafood) 3-bin wooden display counter
    c.rect(2, 28, 45, 29, asp[0])
    c.hline(5, 42, 30, asp[1])

    # --- 1) Slanted 3-Compartment Cedar Display Case & Under-Shelf (x=2..45, y=4..29) ---
    c.rect(2, 5, 45, 28, dwd[0])
    # Open lower storage bay with tied straw stock bundles (y=23..28)
    c.rect(5, 23, 42, 28, asp[0])
    # Three stout cedar legs (x=3..5, x=22..24, x=42..44)
    for lx0 in (3, 22, 42):
        c.rect(lx0, 22, lx0 + 2, 29, dwd[0])
        c.vline(lx0 + 1, 23, 28, ced[3])
    # Straw-wrapped reserve bundles tucked under left & right bays
    c.rect(8, 24, 18, 27, cha[4])
    c.hline(8, 18, 24, cha[6])
    c.vline(13, 24, 27, dwd[2])
    c.rect(28, 24, 38, 27, cha[3])
    c.hline(28, 38, 24, cha[5])
    c.vline(33, 24, 27, dwd[2])

    # Outer cedar box frame, internal bin dividers (x=16, x=31), and front wooden skirt (y=20..22)
    c.hline(3, 44, 5, ced[5])           # rear high rim
    c.hline(3, 44, 6, wod[3])
    c.vline(3, 5, 21, ced[5])           # left outer wall
    c.vline(44, 5, 21, wod[3])          # right outer wall
    # Twin interior cedar partition dividers separating the 3 bins
    for px0 in (16, 31):
        c.vline(px0, 5, 20, ced[5])
        c.vline(px0 + 1, 6, 20, dwd[1])
    # Sunlit front bin lip & front cedar apron board (y=20..22)
    c.hline(3, 44, 20, ced[6])
    c.hline(3, 44, 21, flw[3])
    c.hline(3, 44, 22, dwd[1])

    # Three small vertical white wooden fuda price tags along the rear rim
    for fx in (9, 23, 37):
        c.rect(fx, 2, fx + 3, 6, dwd[1])
        c.rect(fx + 1, 3, fx + 2, 5, kin[5])
        c.px(fx + 1, 3, ink[1])
        c.px(fx + 2, 5, ink[1])

    # --- 2) Left Bin (x=4..15, y=7..19): Folded Dried Kombu Kelp Bundles (다시마) ---
    c.rect(4, 7, 15, 19, dwd[1])
    # Three vertical/slanted bundles of dark olive-green Rishiri/Ma-kombu kelp with white umami frost & golden straw bands
    for bx0, bx1 in ((5, 7), (9, 11), (12, 14)):
        for ky in range(7, 20):
            for kx in range(bx0, bx1 + 1):
                if ky in (12, 13):
                    # Golden straw binding tie around middle of kelp bundle
                    c.px(kx, ky, cha[7] if kx == bx0 else cha[5])
                elif (kx + ky * 2) % 6 == 0:
                    # Subtle pale umami mannitol frost on dried kelp
                    c.px(kx, ky, strw[4])
                else:
                    c.px(kx, ky, mos[2] if kx == bx0 else (mid[1] if ky % 2 == 0 else mos[0]))

    # --- 3) Center Bin (x=18..30, y=7..19): Smoked Katsuobushi Bonito Blocks & Shavings (가쓰오부시) ---
    c.rect(18, 7, 30, 19, dwd[1])
    # Stacked boat-shaped hard smoked bonito blocks (honkarebushi) on left/top of center bin
    bonito_blocks = [
        (19, 8, 25),
        (19, 11, 26),
        (19, 14, 25),
        (20, 17, 26),
    ]
    for kx0, ky0, kx1 in bonito_blocks:
        c.hline(kx0, kx1, ky0, cha[4])
        c.hline(kx0, kx1 - 1, ky0 + 1, wod[3])
        # Glossy ruby-mahogany shaved inner core face at right end of each bonito block!
        c.px(kx1, ky0, brk[4])
        c.px(kx1 - 1, ky0, brk[3])
        c.px(kx0, ky0, cha[6])          # tapered bonito nose highlight

    # Small cedar katsuobushi-kezuri planer box + fluffy pale-pink bonito shavings on right (x=26..30, y=9..18)
    c.rect(26, 10, 30, 18, ced[4])
    c.frame(26, 10, 30, 18, wod[2])
    # Curly rose-amber katsuobushi flakes mounded atop the planer blade
    flakes = [
        (27, 9, pnk[5]), (28, 9, aka[6]), (29, 10, pnk[4]),
        (27, 11, aka[7]), (28, 11, pnk[5]), (28, 12, aka[5]),
        (27, 13, pnk[4]), (29, 12, crm[5]),
    ]
    for fx, fy, fc in flakes:
        c.px(fx, fy, fc)

    # --- 4) Right Bin (x=33..43, y=7..19): Edo Asakusa Nori Seaweed Sheets & Dried Squid (김·건어물) ---
    c.rect(33, 7, 43, 19, dwd[1])
    # Crisp dark-roasted green-black squared Asakusa Nori stacks bound with crimson & white paper obi bands (x=33..38, y=8..19)
    for ny0 in (8, 14):
        c.rect(33, ny0, 38, ny0 + 4, kur[0])
        for yy in range(ny0, ny0 + 4):
            for xx in range(34, 38):
                c.px(xx, yy, fol[1] if (xx + yy) % 2 == 0 else kur[1])
        c.hline(33, 38, ny0 + 2, crm[5])    # white paper band
        c.px(35, ny0 + 2, red[3])           # red merchant seal on band
        c.px(36, ny0 + 2, red[4])

    # Hanging/stacked golden-amber Surume dried squid on right side of bin (x=39..43, y=7..19)
    for sy0 in (7, 13):
        # Triangular squid mantle + body + trailing tentacles
        c.px(41, sy0, aka[6])
        c.hline(40, 42, sy0 + 1, cha[6])
        c.hline(40, 42, sy0 + 2, aka[5])
        c.hline(40, 42, sy0 + 3, cha[5])
        c.px(40, sy0 + 4, cha[6])
        c.px(41, sy0 + 5, aka[5])
        c.px(42, sy0 + 4, cha[4])

    return c


# ---------------------------------------------------------------------------
# 6. se-w02-mkt-salt (3x2 = 48x32, Class A)
# 소금·설탕 짚포대·나무 되박 계량대
# Merchant counter holding open woven salt sacks, wooden measuring scoops, and beam scale.
# ---------------------------------------------------------------------------
def make_mkt_salt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    aka = R["aka"]
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow beneath heavy merchant weighing counter
    c.rect(2, 28, 45, 29, asp[0])
    c.hline(5, 42, 30, asp[1])

    # --- 1) Low Heavy Timber Merchant Weighing Platform & Counter (x=2..45, y=13..29) ---
    c.rect(2, 13, 45, 28, dwd[0])
    c.rect(5, 24, 42, 28, asp[0])
    # Three stout darkwood pillar legs (x=3..6, x=22..25, x=41..44)
    for lx0 in (3, 22, 41):
        c.rect(lx0, 22, lx0 + 3, 29, dwd[0])
        c.vline(lx0 + 1, 23, 28, wod[4])
        c.vline(lx0 + 2, 23, 28, wod[2])
    # Lower storage stretcher rail
    c.hline(6, 41, 26, wod[3])
    c.hline(6, 41, 27, dwd[1])

    # 3/4 Top plank deck of counter (x=3..44, y=14..21) & front apron (y=22..23)
    for y in range(14, 22):
        for x in range(3, 45):
            if y == 14:
                col = ced[5]
            elif y == 18:
                col = wod[3]
            else:
                col = flw[4] if (x + y * 2) % 6 != 0 else ced[4]
            c.px(x, y, col)
    c.hline(3, 44, 21, ced[6])          # sunlit front arris
    c.hline(3, 44, 22, wod[3])
    c.hline(3, 44, 23, dwd[1])

    # --- 2) Left Open Woven Straw Sack Brimming with Gleaming White Sea Salt (x=4..15, y=6..21) ---
    # Contact shadow on counter
    c.hline(5, 15, 21, wod[2])
    # Plump rounded straw tawara/kamasu sack body
    c.ellipse(9.5, 15.0, 5.5, 5.8, dwd[0])
    for sy in range(10, 21):
        for sx in range(5, 15):
            dx = (sx - 9.5) / 5.0
            dy = (sy - 15.2) / 5.2
            if dx * dx + dy * dy <= 1.0:
                if sy == 16:
                    # Braided hemp waist rope binding the sack
                    c.px(sx, sy, cha[7] if sx < 10 else cha[4])
                else:
                    weave = cha[6] if (sx + sy) % 2 == 0 else (yel[3] if sx < 10 else cha[4])
                    if sx >= 12:
                        weave = cha[3]
                    c.px(sx, sy, weave)
    # Rolled-down straw collar (y=9..12) framing a gleaming cone of coarse white Ako sea salt (y=6..11)
    c.ellipse(9.5, 10.2, 4.8, 2.3, cha[3])
    c.ellipse(9.5, 9.5, 4.0, 2.0, cwh[4])
    # Conical mound of pure white sea salt crystals rising out of open sack
    salt_cone = [
        (8, 7, whi[6]), (9, 6, whi[6]), (10, 7, whi[6]),
        (7, 8, whi[6]), (8, 8, whi[6]), (9, 7, whi[6]), (10, 8, whi[5]), (11, 8, cwh[4]),
        (6, 9, whi[6]), (7, 9, whi[6]), (8, 9, whi[5]), (9, 8, whi[6]), (10, 9, cwh[5]), (11, 9, cwh[4]), (12, 9, cwh[3]),
        (7, 10, whi[5]), (8, 10, whi[6]), (9, 9, whi[6]), (10, 10, cwh[4]), (11, 10, cwh[3]),
    ]
    for sx, sy, sc in salt_cone:
        c.px(sx, sy, sc)
    # Wooden salt hand-scoop stuck into the top-left of the salt mound (x=5..7, y=5..7)
    c.line(5, 5, 7, 7, ced[5])
    c.px(5, 6, wod[3])

    # --- 3) Center-Left Open Woven Sack of Golden-Cream Unrefined Sugar / Wasanbon (x=15..24, y=9..21) ---
    c.ellipse(19.5, 16.0, 4.6, 4.8, dwd[0])
    for sy in range(12, 21):
        for sx in range(16, 24):
            dx = (sx - 19.5) / 4.1
            dy = (sy - 16.2) / 4.2
            if dx * dx + dy * dy <= 1.0:
                if sy == 17:
                    c.px(sx, sy, dwd[2] if sx > 20 else wod[3])
                else:
                    c.px(sx, sy, cha[5] if (sx + sy) % 2 == 0 else cha[3])
    # Warm cream & golden-amber sugar mound inside open sack mouth (y=9..13)
    c.ellipse(19.5, 11.8, 3.6, 1.8, cha[3])
    sugar_mound = [
        (19, 9, crm[6]), (18, 10, crm[6]), (19, 10, aka[7]), (20, 10, cha[7]),
        (17, 11, crm[5]), (18, 11, aka[7]), (19, 11, crm[6]), (20, 11, cha[6]), (21, 11, cha[5]),
        (18, 12, crm[5]), (19, 12, cha[7]), (20, 12, cha[6]),
    ]
    for gx, gy, gc in sugar_mound:
        c.px(gx, gy, gc)

    # --- 4) Center-Right Hinoki Cypress Masu Measuring Boxes & Kakibo Leveling Stick (x=25..32, y=12..20) ---
    # 1-sho large square cypress masu box filled flush with white salt
    c.rect(25, 13, 31, 20, dwd[0])
    c.rect(26, 16, 30, 19, ced[4])      # front cypress box face
    c.vline(26, 16, 19, ced[5])
    c.px(28, 18, dwd[2])                # branded official Edo measure seal ("焼印")
    # White salt top plane & wooden cylindrical leveling roller (kakibo) across top
    c.rect(26, 14, 30, 15, whi[6])
    c.hline(25, 31, 15, ced[6])
    c.hline(24, 31, 13, cha[7])         # kakibo wooden leveling stick

    # Smaller empty 1-go masu cup beside it (x=29..32, y=18..21)
    c.rect(30, 17, 33, 20, dwd[1])
    c.rect(31, 18, 32, 19, ced[5])

    # --- 5) Right Side: Tall Brass & Darkwood Balance Beam Scale / Tenbin (x=33..45, y=3..20) ---
    # Sturdy darkwood scale base block on counter (x=36..41, y=18..20)
    c.rect(36, 18, 41, 20, dwd[0])
    c.hline(37, 40, 18, wod[4])
    # Central vertical darkwood post (x=38..39, y=4..18)
    c.vline(38, 4, 18, wod[4])
    c.vline(39, 4, 18, dwd[1])
    c.rect(37, 4, 40, 6, cha[7])        # brass fulcrum bracket at top
    c.px(38, 3, yel[5])                 # brass top finial

    # Horizontal brass balance beam (x=34..43, y=5..6)
    c.hline(34, 43, 5, yel[5])
    c.hline(34, 43, 6, org[4])

    # Left suspended brass pan holding white salt sample (x=33..36, y=7..16)
    c.vline(34, 7, 14, cha[5])
    c.vline(36, 7, 14, cha[4])
    c.hline(34, 36, 14, whi[6])         # white salt heap on pan
    c.hline(33, 37, 15, cha[7])
    c.hline(34, 36, 16, org[4])

    # Right suspended brass pan holding dark iron fundō weights (x=41..44, y=7..16)
    c.vline(41, 7, 14, cha[5])
    c.vline(43, 7, 14, cha[4])
    c.rect(42, 13, 43, 14, stl[2])      # iron fundō weight
    c.px(42, 13, stl[4])
    c.hline(40, 44, 15, cha[7])
    c.hline(41, 43, 16, org[4])

    return c


# ---------------------------------------------------------------------------
# 7. se-w02-mkt-flow (2x3 = 32x48, Class A)
# 매화·국화·대나무 가지 파는 꽃장수 지게
# Pair of water-filled wooden flower buckets overflowing with vibrant seasonal blossoms.
# ---------------------------------------------------------------------------
def make_mkt_flow() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    aka = R["aka"]
    red = R["red"]
    pnk = R["pink"]
    whi = R["white"]
    grn = R["green"]
    fol = R["foliage"]
    mid = R["midori"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow beneath staggered twin flower buckets & resting A-frame legs
    c.rect(3, 42, 16, 44, asp[0])
    c.rect(15, 44, 29, 46, asp[0])
    c.hline(17, 27, 47, asp[1])

    # --- 1) Rustic Edo Hana-uri Carrying Yoke Pole (Tenbin-bo) & Rope Slings ---
    # Arched shoulder carrying pole spanning diagonally from upper-left bucket to lower-right bucket
    pole_pts = [
        (5, 19), (6, 19), (7, 18), (8, 18), (9, 18), (10, 17), (11, 17), (12, 17),
        (13, 17), (14, 17), (15, 18), (16, 18), (17, 18), (18, 19), (19, 19),
        (20, 20), (21, 20), (22, 21), (23, 21), (24, 22), (25, 22),
    ]
    for px_i, py_i in pole_pts:
        c.px(px_i, py_i, cha[6])
        c.px(px_i, py_i + 1, wod[3])
        c.px(px_i, py_i + 2, dwd[0])

    # Wooden resting A-frame prop stand at center behind/between buckets (x=13..18, y=19..41)
    c.line(15, 19, 13, 40, wod[3])
    c.line(16, 19, 14, 40, dwd[1])
    c.hline(13, 16, 33, wod[2])

    def draw_flower_bucket(cx: float, cy_top: int, rx: float, y_bot: int) -> None:
        x0 = int(round(cx - rx))
        x1 = int(round(cx + rx))
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(rx, 0.1)
            arc = int(round(math.sqrt(max(0.0, 1.0 - nx * nx)) * 2.2))
            ye = y_bot - 2 + arc
            if x in (x0, x1):
                col = dwd[0]
            elif (x - x0) % 3 == 0:
                col = wod[2]
            elif nx < -0.2:
                col = ced[5]
            elif nx < 0.35:
                col = ced[4]
            else:
                col = flw[3]
            c.vline(x, cy_top, ye, col)
            c.px(x, ye, dwd[0])
            # Twin braided bamboo hoops on flower bucket
            for hoff in (4, 10):
                hy = cy_top + hoff + int(round(arc * 0.5))
                if hy < ye:
                    c.px(x, hy, dwd[1] if x in (x0, x1) else (cha[7] if nx < 0 else cha[5]))
        # 3/4 Rim & brimming fresh water surface
        c.ellipse(cx, cy_top, rx, 2.6, dwd[0])
        c.ellipse(cx, cy_top, rx - 0.8, 1.9, ced[5])
        c.ellipse(cx, cy_top + 0.3, rx - 1.6, 1.3, gls[4])
        c.px(int(cx - 1), cy_top, gls[6])

    # --- 2) Left Rear Bucket (cx=9.5, cy_top=26..42): Tall Bamboo Branches & Crimson-Pink Plum Blossoms (매화·대나무) ---
    # Hemp rope sling connecting pole (x=9, y=18) to left bucket ears
    c.line(9, 19, 4, 26, cha[5])
    c.line(10, 19, 14, 26, cha[4])
    draw_flower_bucket(9.5, 26, 5.5, 42)

    # Tall jointed emerald Bamboo culms rising at rear-left (x=6..12, y=3..26)
    c.vline(7, 4, 25, grn[3])
    c.vline(8, 4, 25, mid[5])
    for node_y in (8, 13, 18, 23):
        c.hline(7, 8, node_y, fol[1])   # crisp bamboo culm nodes
    # Second slender angled bamboo stalk
    c.line(10, 25, 13, 6, grn[4])
    # Sharp lance-shaped green bamboo leaf sprays at top (y=2..12)
    bamboo_leaves = [
        (5, 5, grn[4]), (4, 6, fol[3]), (6, 4, grn[5]), (9, 3, grn[4]), (10, 2, grn[5]),
        (12, 5, grn[4]), (14, 4, grn[5]), (15, 5, fol[3]), (11, 8, fol[4]), (5, 10, grn[3]),
    ]
    for bx, by, bc in bamboo_leaves:
        c.px(bx, by, bc)

    # Gnarled dark plum-blossom (Ume) branchesarching outward (x=3..16, y=8..26)
    c.line(9, 26, 6, 15, dwd[1])
    c.line(6, 15, 3, 10, dwd[2])
    c.line(9, 22, 14, 12, dwd[1])
    c.line(14, 12, 16, 8, dwd[2])

    # Vibrant 5-petal style crimson & soft-pink Ume plum blossoms dotting the dark branches
    plum_blooms = [
        (3, 9, True), (5, 13, False), (8, 11, True), (6, 18, True),
        (12, 15, False), (14, 11, True), (16, 8, False), (10, 19, True), (4, 22, False),
    ]
    for ux, uy, is_crimson in plum_blooms:
        p_outer = red[4] if is_crimson else pnk[4]
        p_hi = pnk[5] if is_crimson else whi[6]
        c.px(ux, uy - 1, p_hi)
        c.px(ux - 1, uy, p_hi)
        c.px(ux + 1, uy, p_outer)
        c.px(ux, uy + 1, red[3] if is_crimson else pnk[3])
        c.px(ux, uy, yel[5])            # golden stamen center

    # --- 3) Right Front Bucket (cx=22.0, cy_top=28..45): Golden, White & Coral Chrysanthemums (국화) ---
    # Hemp rope sling from pole (x=22, y=21) to right bucket ears
    c.line(21, 22, 17, 28, cha[5])
    c.line(23, 22, 27, 28, cha[4])
    draw_flower_bucket(22.0, 28, 5.8, 45)

    # Dense emerald chrysanthemum foliage base mound rising above rim (x=16..28, y=15..28)
    for fy in range(16, 29):
        for fx in range(16, 29):
            dx = (fx - 22.0) / 6.2
            dy = (fy - 22.5) / 6.2
            if dx * dx + dy * dy <= 1.0:
                c.px(fx, fy, fol[3] if (fx + fy) % 3 == 0 else (grn[2] if fx < 22 else fol[1]))

    # Rich pom-pom Edo Kiku Chrysanthemum heads in golden-yellow, pure snow-white, and persimmon-coral!
    kiku_heads = [
        (19, 17, yel[5], org[4], org[3]),   # bright gold kiku
        (24, 16, whi[6], whi[5], yel[4]),   # pure white shiragiku
        (22, 20, org[5], aka[5], red[3]),   # coral-orange kiku
        (18, 22, whi[6], pnk[5], pnk[3]),   # blush-white kiku
        (26, 21, yel[5], yel[4], org[4]),   # golden kiku right
        (21, 25, yel[5], org[4], cha[6]),   # front rim gold kiku
        (25, 25, whi[6], whi[4], yel[5]),   # front-right white kiku
        (21, 14, org[5], yel[5], org[3]),   # top crown blossom
    ]
    for kx, ky, c_top, c_mid, c_core in kiku_heads:
        c.rect(kx - 1, ky - 1, kx + 1, ky + 1, c_mid)
        c.px(kx - 1, ky - 1, c_top)
        c.px(kx, ky - 1, c_top)
        c.px(kx - 1, ky, c_top)
        c.px(kx, ky, c_core)

    # Small coiled straw bouquet-tying cords hanging off front-right pole hook (x=26..28, y=22..26)
    c.vline(27, 22, 25, cha[6])
    c.px(28, 24, yel[4])

    return c


# ---------------------------------------------------------------------------
# 8. se-w02-mkt-bask (2x2 = 32x32, Class A)
# 장보러 나온 대나무 채반·광주리 더미
# Stacked assortment of hand-woven golden bamboo market baskets and sieves.
# ---------------------------------------------------------------------------
def make_mkt_bask() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    mid = R["midori"]
    nav = R["navy"]
    blu = R["blue"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath clustered bamboo baskets & zaru sieves
    c.rect(3, 27, 28, 29, asp[0])
    c.hline(6, 26, 30, asp[1])

    # --- 1) Rear-Left Tall Stack of 3 Nested Deep Woven Bamboo Market Baskets / Kago (x=3..18, y=2..26) ---
    # Arched split-bamboo carrying handle curving over top basket (x=7..14, y=2..7)
    handle_pts = [
        (7, 6), (7, 5), (8, 4), (9, 3), (10, 2), (11, 2), (12, 3), (13, 4), (14, 5), (14, 6),
    ]
    for hx, hy in handle_pts:
        c.px(hx, hy, yel[4] if hx <= 11 else cha[5])
        c.px(hx, hy + 1, dwd[1])

    # Cylindrical nested kagome-weave body (x=4..17, y=7..25)
    for y in range(7, 26):
        for x in range(4, 18):
            nx = (x - 10.5) / 6.8
            if x in (4, 17) or y == 25:
                c.px(x, y, dwd[0])
                continue
            # Nested rim collars at y=11..12 and y=16..17 showing 3 stacked baskets!
            if y in (11, 16):
                c.px(x, y, cha[7] if nx < 0.1 else cha[5])
            elif y in (12, 17):
                c.px(x, y, dwd[1])      # crisp shadow under each nested basket rim
            else:
                # Hexagonal kagome bamboo lattice weave shaded left-to-right
                is_rib = ((x + y) % 2 == 0)
                if nx < -0.25:
                    col = yel[4] if is_rib else cha[6]
                elif nx < 0.3:
                    col = cha[6] if is_rib else cha[4]
                else:
                    col = cha[4] if is_rib else cha[2]
                c.px(x, y, col)

    # Top open 3/4 oval mouth of uppermost deep basket (cx=10.5, cy=7.5)
    c.ellipse(10.5, 7.5, 6.8, 2.8, dwd[0])
    c.ellipse(10.5, 7.5, 6.0, 2.1, cha[7])
    c.ellipse(10.5, 7.7, 4.8, 1.4, cha[2])  # deep shaded interior hollow
    c.hline(7, 13, 7, cha[3])

    # --- 2) Bottom-Right Flat Stacked Wide Bamboo Zaru Trays (x=14..28, y=20..28) ---
    for ty_off, rim_c in ((24, cha[5]), (22, cha[6])):
        c.ellipse(21.0, ty_off, 7.2, 3.6, dwd[0])
        c.ellipse(21.0, ty_off, 6.4, 2.9, rim_c)
        c.ellipse(21.0, ty_off + 0.2, 5.2, 2.1, cha[4])

    # --- 3) Tilted Round Hand-Woven Bamboo Zaru Sieve Leaning in Front-Right (cx=22.0, cy=16.5) ---
    # Tilted 3/4 circular sieve showing radial bamboo cross-ribs & green bamboo binding knots!
    c.ellipse(22.0, 16.5, 6.8, 6.2, dwd[0])
    c.ellipse(22.0, 16.5, 6.0, 5.4, cha[7])     # thick bound bamboo rim
    for y in range(11, 23):
        for x in range(16, 29):
            dx = (x - 22.0) / 5.1
            dy = (y - 16.5) / 4.5
            if dx * dx + dy * dy <= 1.0:
                # Radial cross-weave pattern inside round zaru sieve
                if x == 22 or y == 16:
                    col = cha[6] if dx + dy < 0.2 else cha[4]
                elif (x + y) % 2 == 0:
                    col = yel[4] if dx < 0 else cha[5]
                else:
                    col = cha[4] if dx < 0 else cha[3]
                c.px(x, y, col)
    # Fresh green split-bamboo rim tie knots at 4 cardinal points on the zaru rim
    for gx, gy in ((22, 11), (16, 16), (28, 16), (22, 22)):
        c.px(gx, gy, mid[4])

    # --- 4) Front-Left Compact Smoked-Bamboo Shopper's Hand Basket with Indigo Tenugui Cloth (x=3..14, y=19..28) ---
    c.ellipse(8.5, 24.5, 5.5, 3.6, dwd[0])
    for y in range(21, 28):
        for x in range(4, 14):
            dx = (x - 8.5) / 5.0
            dy = (y - 24.5) / 3.2
            if dx * dx + dy * dy <= 1.0:
                c.px(x, y, wod[4] if (x + y) % 2 == 0 else cha[3])
    c.ellipse(8.5, 21.5, 4.8, 2.0, dwd[0])
    c.ellipse(8.5, 21.5, 4.0, 1.3, cha[5])
    # Small arched handle over shopper basket
    c.hline(7, 10, 18, cha[6])
    c.px(6, 19, cha[5])
    c.px(11, 19, cha[4])
    # Folded Edo indigo-and-white mameshibori tenugui towel draped over right side of front basket (x=10..13, y=21..25)
    c.rect(10, 21, 12, 25, nav[2])
    c.px(10, 21, blu[4])
    c.px(11, 22, whi[6])
    c.px(10, 23, whi[5])
    c.px(12, 24, nav[1])

    return c


# ---------------------------------------------------------------------------
# 9. se-w02-mkt-cart (3x2 = 48x32, Class A)
# 생선 상자 실은 나무 시장 손수레
# Weathered two-wheeled timber market barrow stacked with damp cedar fish boxes.
# ---------------------------------------------------------------------------
def make_mkt_cart() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    stl = R["steel"]
    til = R["tile"]
    red = R["red"]
    pnk = R["pink"]
    whi = R["white"]
    cwh = R["coolwhite"]
    mid = R["midori"]
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow beneath Edo Daihachi-guruma wooden market cart, prop stand & wheels
    c.rect(8, 27, 43, 29, asp[0])
    c.hline(11, 40, 30, asp[1])

    # --- 1) Far-Side Wooden Wheel Rim Glimpsed Behind Cart Bed (cx=27, cy=19, r=5) ---
    c.ellipse(27.0, 20.0, 5.0, 5.0, dwd[0])
    c.ellipse(27.0, 20.0, 4.0, 4.0, wod[2])
    c.ellipse(27.0, 20.0, 2.5, 2.5, asp[0])

    # --- 2) Left Pull-Shafts, Front Yoke Bar & Resting Prop Legs (x=2..14, y=16..28) ---
    # Rear pull-shaft (higher in 3/4 depth: y=15..17)
    c.line(4, 15, 14, 15, ced[4])
    c.line(4, 16, 14, 16, dwd[1])
    # Front pull-shaft (lower in 3/4 depth: y=19..21)
    c.line(2, 19, 14, 19, ced[5])
    c.line(2, 20, 14, 20, wod[3])
    c.line(2, 21, 14, 21, dwd[0])
    # Wooden pull-handle crossbar connecting front ends of shafts (x=2..5, y=15..20)
    c.line(4, 15, 2, 19, ced[6])
    c.line(5, 15, 3, 19, wod[3])
    # Vertical wooden resting prop strut under front of cart bed (x=11..13, y=20..28)
    c.rect(11, 21, 13, 28, dwd[0])
    c.vline(12, 21, 27, wod[4])

    # --- 3) Stacked Damp Cedar Fish Crates (Toro-bako) on Cart Bed (x=13..43, y=4..18) ---
    def draw_fish_crate(x0: int, y0: int, x1: int, y1: int) -> None:
        c.rect(x0, y0, x1, y1, dwd[0])
        # 3/4 top rim/lid plane (y0+1..y0+2)
        c.rect(x0 + 1, y0 + 1, x1 - 1, y0 + 2, ced[5])
        # Front cedar plank side with damp darkened lower wood grain
        for cy in range(y0 + 3, y1):
            col = ced[4] if cy < y1 - 2 else flw[2]
            c.hline(x0 + 1, x1 - 1, cy, col)
        c.hline(x0 + 1, x1 - 1, (y0 + y1) // 2 + 1, wod[2])  # horizontal crate plank seam
        # Corner battens
        c.vline(x0 + 1, y0 + 2, y1 - 1, ced[5])
        c.vline(x1 - 1, y0 + 2, y1 - 1, wod[3])

    # Bottom-Left Damp Cedar Fish Box (x=13..27, y=10..18)
    draw_fish_crate(13, 10, 27, 18)
    # Black sumi-ink fishmonger brand ("魚" impression) on crate front
    c.px(19, 14, ink[1])
    c.px(20, 15, ink[1])

    # Bottom-Right Damp Cedar Fish Box (x=28..43, y=10..18)
    draw_fish_crate(28, 10, 43, 18)
    c.px(35, 14, ink[1])
    c.px(36, 14, red[3])

    # Upper Open Fish Crate Stacked on Top (x=17..37, y=3..12) Brimming with Ice, Sasa & Fresh Catch!
    c.rect(17, 3, 37, 12, dwd[0])
    c.rect(18, 4, 36, 8, wod[2])
    # Crushed ice & green sasa bamboo leaves inside open top crate
    for iy in range(4, 8):
        for ix in range(19, 36):
            if (ix + iy) % 3 == 0:
                c.px(ix, iy, mid[4])
            else:
                c.px(ix, iy, whi[6] if (ix + iy) % 2 == 0 else cwh[4])
    # Two gleaming silver-blue Mackerel/Bonito & a Crimson Snapper peeking out of the ice!
    c.hline(20, 26, 5, til[4])
    c.hline(21, 25, 6, whi[6])
    c.px(20, 5, kur[0])                 # mackerel eye
    c.hline(28, 34, 5, red[4])
    c.hline(29, 33, 6, pnk[5])
    c.px(35, 4, red[3])                 # snapper tail sticking out over crate rim!
    c.px(35, 6, red[3])
    # Front face of upper cedar crate (y=8..11)
    c.hline(18, 36, 8, ced[6])
    c.hline(18, 36, 9, ced[4])
    c.hline(18, 36, 10, flw[3])
    c.hline(18, 36, 11, dwd[1])

    # Hemp lashing rope tying upper crate down to cart rails
    c.vline(24, 8, 18, cha[6])
    c.vline(32, 8, 18, cha[5])

    # --- 4) Slatted Weathered Timber Cart Bed & Side Stake Rail (x=11..45, y=16..22) ---
    c.rect(11, 18, 45, 22, dwd[0])
    c.hline(12, 44, 18, ced[5])
    c.hline(12, 44, 19, flw[3])
    c.hline(12, 44, 20, wod[3])
    c.hline(12, 44, 21, dwd[1])
    # Upright wooden side stakes holding fish boxes in place along front edge (y=14..20)
    for sx in (12, 20, 28, 36, 43):
        c.rect(sx, 14, sx + 1, 20, dwd[0])
        c.vline(sx, 15, 19, ced[4])

    # --- 5) Iconic Large Spoked Edo Wooden Cart Wheel in Foreground (cx=30, cy=23, r=6) ---
    wcx, wcy = 30, 23
    # Outer dark iron tire rim + wooden felloe ring
    for y in range(wcy - 6, wcy + 7):
        for x in range(wcx - 6, wcx + 7):
            dist = math.hypot(x - wcx, y - wcy)
            if 5.2 <= dist <= 6.4:
                c.px(x, y, stl[1] if x > wcx or y > wcy else stl[3])
            elif 4.1 <= dist < 5.2:
                c.px(x, y, ced[4] if (x <= wcx and y <= wcy) else wod[3])
            elif dist < 4.1:
                # Clear dark interior space between spokes so spokes read crisply!
                if y >= 22:
                    c.px(x, y, asp[0])
                else:
                    c.px(x, y, dwd[1])

    # 8 crisp wooden wheel spokes radiating from central hub
    for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3), (3, -3), (-3, 3), (3, 3)):
        c.line(wcx, wcy, wcx + dx, wcy + dy, ced[5] if dx <= 0 and dy <= 0 else wod[4])

    # Brass-banded wooden axle hub at center (wcx, wcy)
    c.rect(wcx - 1, wcy - 1, wcx + 1, wcy + 1, dwd[0])
    c.px(wcx, wcy, cha[7])
    c.px(wcx - 1, wcy, cha[5])

    return c


# ---------------------------------------------------------------------------
# 10. se-w02-mkt-wet (3x2 = 48x32, Class C, decal: true)
# 어시장 물기 젖은 판석·물웅덩이(바닥)
# Walkable wet grey fish-market flagstones glistening with shallow water puddles.
# ---------------------------------------------------------------------------
def make_mkt_wet() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    flg = R["flagstone"]
    stn = R["stone"]
    pav = R["pavement"]
    ibu = R["ibushi"]
    til = R["tile"]
    gls = R["glass"]

    # Class C flat walkable floor decal: NO external drop shadow, organic tapered flagstone outline,
    # calm low-contrast damp granite flagstones & shallow puddles for clean character figure-ground!

    # Define organic multi-slab paving footprint mask inside 48x32 (leaves natural irregular corners transparent)
    def in_footprint(x: int, y: int) -> bool:
        if x < 1 or x > 46 or y < 1 or y > 30:
            return False
        # Stepped natural granite slab corners
        if y == 1 and (x < 5 or x > 42):
            return False
        if y == 2 and (x < 3 or x > 44):
            return False
        if y == 30 and (x < 4 or x > 43):
            return False
        if y == 29 and (x < 2 or x > 45):
            return False
        if x == 1 and (y < 5 or y > 26):
            return False
        if x == 46 and (y < 4 or y > 27):
            return False
        return True

    # Damp cut-granite Edo market flagstone grid seams (staggered ashlar courses)
    def is_mortar_seam(x: int, y: int) -> bool:
        if y in (10, 20):
            return True
        if y < 10 and x in (15, 31):
            return True
        if 10 < y < 20 and x in (9, 24, 38):
            return True
        if y > 20 and x in (16, 33):
            return True
        return False

    # Two organic shallow water puddle regions pooling across flagstone joints
    def puddle_depth(x: int, y: int) -> int:
        # Puddle 1: Larger left-center shallow puddle (cx=16.5, cy=14.5)
        d1 = ((x - 16.5) / 8.2) ** 2 + ((y - 14.5) / 4.8) ** 2
        d1_lobe = ((x - 22.0) / 4.8) ** 2 + ((y - 16.5) / 3.2) ** 2
        p1 = min(d1, d1_lobe)
        # Puddle 2: Smaller right-lower shallow puddle (cx=36.0, cy=21.5)
        p2 = ((x - 36.0) / 6.2) ** 2 + ((y - 21.5) / 3.8) ** 2
        best = min(p1, p2)
        if best <= 0.45:
            return 2    # calm sky-reflecting puddle center
        if best <= 1.0:
            return 1    # wet dark puddle rim
        return 0

    for y in range(1, 31):
        for x in range(1, 47):
            if not in_footprint(x, y):
                continue

            # Outer 1px damp flagstone edge bevel (calm mid-dark grey, never harsh black)
            is_edge = (
                not in_footprint(x - 1, y)
                or not in_footprint(x + 1, y)
                or not in_footprint(x, y - 1)
                or not in_footprint(x, y + 1)
            )
            if is_edge:
                c.px(x, y, flg[2] if (x + y) < 38 else flg[1])
                continue

            pd = puddle_depth(x, y)
            seam = is_mortar_seam(x, y)

            if pd == 2:
                # Shallow glistening water interior (calm cool slate-blue reflection)
                if (x + y * 2) % 9 == 0:
                    col = gls[4]        # gentle water surface shimmer
                elif (x * 3 + y) % 5 == 0:
                    col = til[4]
                else:
                    col = til[3]
            elif pd == 1:
                # Wet darkened granite transition ring around puddle edge
                col = til[2] if not seam else pav[1]
            else:
                if seam:
                    # Damp recessed drainage joint between flagstones
                    col = flg[1] if (x + y) % 4 != 0 else pav[2]
                elif is_mortar_seam(x, y - 1) or is_mortar_seam(x - 1, y):
                    # Subtle top-left lit granite slab bevel right below/right of mortar joint
                    col = ibu[4] if (x + y) % 3 != 0 else stn[3]
                else:
                    # Damp speckled granite slab body (calm narrow lightness band)
                    h = (x * 7 + y * 13) % 11
                    if h == 0:
                        col = ibu[4]
                    elif h in (1, 2, 3):
                        col = flg[3]
                    elif h in (4, 5):
                        col = stn[2]
                    else:
                        col = pav[3]
            c.px(x, y, col)

    # Subtle calm horizontal sky-ripple glints inside the two puddles
    c.hline(14, 17, 13, gls[5])
    c.hline(18, 20, 16, ibu[5])
    c.hline(34, 37, 21, gls[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w02-mkt-fish", 4, 2, "Class A", make_mkt_fish),
    ("se-w02-mkt-tub", 3, 2, "Class A", make_mkt_tub),
    ("se-w02-mkt-veg", 3, 2, "Class A", make_mkt_veg),
    ("se-w02-mkt-tea", 3, 3, "Class A", make_mkt_tea),
    ("se-w02-mkt-dry", 3, 2, "Class A", make_mkt_dry),
    ("se-w02-mkt-salt", 3, 2, "Class A", make_mkt_salt),
    ("se-w02-mkt-flow", 2, 3, "Class A", make_mkt_flow),
    ("se-w02-mkt-bask", 2, 2, "Class A", make_mkt_bask),
    ("se-w02-mkt-cart", 3, 2, "Class A", make_mkt_cart),
    ("se-w02-mkt-wet", 3, 2, "Class C (decal)", make_mkt_wet),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se02_jokamachi_inn_market - Batch se02_b04 Fish, Produce, Dried Goods & Tea Market (4x QA + 1x | sengoku-edo.json)",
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
        stage_y = y0 + 14 + (200 - sp4.height) // 2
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
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 40, 54, 255),
            outline=(104, 94, 118, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w02-", "")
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
