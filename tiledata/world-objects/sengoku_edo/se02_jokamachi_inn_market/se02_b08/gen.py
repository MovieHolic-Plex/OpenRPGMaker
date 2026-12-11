#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se02_b08.

World: sengoku_edo / Category: se02_jokamachi_inn_market / Batch: se02_b08
Title: 에도 운하·목교·나룻배·부두 창고 (10)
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
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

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

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            r, g, b, a = self.buf[y, x]
            return (int(r), int(g), int(b), int(a))
        return (0, 0, 0, 0)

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


def draw_straw_bale_h(
    c: Canvas, x0: int, y0: int, w: int, h: int, flip_end: bool = False
) -> None:
    """Draw a 3/4 horizontal woven golden-straw Edo rice bale (komedawara)."""
    yel = R["yellow"]
    cha = R["cha"]
    soi = R["soil"]
    dwd = R["darkwood"]

    x1 = x0 + w - 1
    y1 = y0 + h - 1
    # Rounded straw cylinder silhouette
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x in (x0, x1)) and (y in (y0, y1)):
                continue
            rel_y = (y - y0) / max(1, h - 1)
            if y == y0 or y == y1 or x == x0 or x == x1:
                c.px(x, y, soi[0] if rel_y > 0.6 else soi[1])
            elif rel_y < 0.28:
                col = yel[4] if (x + y) % 2 == 0 else cha[6]
                if rel_y < 0.15 and x < x1 - 2:
                    col = yel[5] if x % 2 == 0 else yel[4]
                c.px(x, y, col)
            elif rel_y < 0.62:
                col = yel[3] if (x + y * 2) % 3 != 0 else cha[5]
                c.px(x, y, col)
            else:
                col = yel[2] if (x + y) % 2 == 0 else cha[4]
                if rel_y > 0.8:
                    col = soi[2]
                c.px(x, y, col)

    # Woven sanboshi circular straw end-cap on visible end
    ex = x1 - 2 if flip_end else x0 + 2
    for dy in range(1, h - 1):
        ey = y0 + dy
        c.px(ex, ey, cha[5] if dy % 2 == 0 else yel[3])
        if 2 <= dy <= h - 3:
            c.px(ex - 1 if flip_end else ex + 1, ey, soi[2])
    c.px(ex, (y0 + y1) // 2, dwd[2])  # knotted center rosette

    # Tight vertical straw rope bindings (3 bands)
    rope_xs = [x0 + max(3, w // 4), x0 + w // 2, x1 - max(3, w // 4)]
    for rx in rope_xs:
        if x0 + 2 <= rx <= x1 - 2:
            for ry in range(y0 + 1, y1):
                c.px(rx, ry, soi[1] if ry > (y0 + y1) // 2 else soi[2])
            c.px(rx, y0 + 2, cha[6])


def draw_chochin(c: Canvas, cx: int, top_y: int, small: bool = True) -> None:
    """Draw a warm glowing Edo crimson paper chochin lantern."""
    kur = R["kuro"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]

    c.px(cx, top_y, kur[1])  # hook cord
    if small:
        c.hline(cx - 1, cx + 1, top_y + 1, kur[0])
        # Lantern body (3px -> 5px -> 3px)
        c.hline(cx - 2, cx + 2, top_y + 2, red[3])
        c.px(cx - 1, top_y + 2, red[4])
        c.px(cx, top_y + 2, org[5])
        c.hline(cx - 2, cx + 2, top_y + 3, red[2])
        c.px(cx - 1, top_y + 3, org[5])
        c.px(cx, top_y + 3, yel[5])
        c.px(cx + 1, top_y + 3, org[4])
        c.hline(cx - 2, cx + 2, top_y + 4, red[2])
        c.px(cx, top_y + 4, org[4])
        c.px(cx - 1, top_y + 4, red[3])
        c.hline(cx - 1, cx + 1, top_y + 5, kur[0])
    else:
        c.hline(cx - 1, cx + 2, top_y + 1, kur[0])
        for dy, col_l, col_m, col_r in (
            (2, red[4], org[4], red[2]),
            (3, org[5], yel[5], red[3]),
            (4, org[4], yel[5], org[3]),
            (5, red[3], org[4], red[1]),
        ):
            c.px(cx - 2, top_y + dy, red[2] if dy in (2, 3) else red[1])
            c.px(cx - 1, top_y + dy, col_l)
            c.px(cx, top_y + dy, col_m)
            c.px(cx + 1, top_y + dy, col_m)
            c.px(cx + 2, top_y + dy, col_r)
            c.px(cx + 3, top_y + dy, red[0])
        c.hline(cx - 1, cx + 2, top_y + 6, kur[0])


def draw_giboshi(c: Canvas, cx: int, top_y: int) -> None:
    """Draw a gleaming brass onion-shaped Edo bridge finial (giboshi)."""
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    dwd = R["darkwood"]

    # Pointed lotus tip
    c.px(cx, top_y, yel[5])
    # Swollen onion jewel bulb
    c.px(cx - 1, top_y + 1, yel[5])
    c.px(cx, top_y + 1, org[5])
    c.px(cx + 1, top_y + 1, org[3])
    # Flared collar waist & cylindrical sleeve
    c.px(cx - 1, top_y + 2, org[4])
    c.px(cx, top_y + 2, cha[7])
    c.px(cx + 1, top_y + 2, org[2])
    c.hline(cx - 1, cx + 1, top_y + 3, dwd[1])
    c.px(cx - 1, top_y + 3, cha[6])
    c.px(cx, top_y + 3, org[4])


# ---------------------------------------------------------------------------
# 1. se-w02-riv-boat (5x3 = 80x48, Class A)
# 에도 운하 지붕 덮인 유람선(야카타부네)
# Graceful wooden Edo river pleasure-boat with slatted cabin roof and glowing red lanterns.
# ---------------------------------------------------------------------------
def make_riv_boat() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    mapl = R["maple"]
    gls = R["glass"]
    mid = R["midori"]
    crm = R["cream"]

    # --- 1) Hull Curve Profile & Subtle Canal Waterline Contact Shadow ---
    def hull_bot(x: int) -> int:
        if x < 16:
            t = (16 - x) / 14.0
            return int(round(41.0 - 11.5 * (t ** 1.65)))
        if x > 64:
            t = (x - 64) / 13.0
            return int(round(41.0 - 7.5 * (t ** 1.5)))
        return 41

    def hull_deck_top(x: int) -> int:
        if x < 18:
            t = (18 - x) / 16.0
            return int(round(28.0 - 7.0 * (t ** 1.4)))
        if x > 62:
            t = (x - 62) / 15.0
            return int(round(28.0 - 4.5 * (t ** 1.3)))
        return 28

    def hull_front_gunwale(x: int) -> int:
        if x < 18:
            t = (18 - x) / 16.0
            return int(round(34.0 - 11.0 * (t ** 1.45)))
        if x > 62:
            t = (x - 62) / 15.0
            return int(round(34.0 - 7.0 * (t ** 1.35)))
        return 34

    # Tight waterline shadow & crisp canal ripple glints hugging submerged keel
    for x in range(7, 74):
        hb = hull_bot(x)
        if hb >= 35:
            c.px(x, hb + 1, gls[0])
            if 12 <= x <= 69:
                c.px(x, hb + 2, gls[1] if (x % 5 != 0) else gls[4])
    # Bow & stern wake shimmer pixels
    for wx, wy, wc in ((8, 36, gls[5]), (9, 37, gls[4]), (10, 38, gls[5]), (70, 38, gls[4]), (71, 37, gls[5])):
        c.px(wx, wy, wc)

    # --- 2) 3/4 Open Foredeck, Aft Deck & Interior Tatami Cabin Floor ---
    for x in range(3, 77):
        yt = hull_deck_top(x)
        yg = hull_front_gunwale(x)
        hb = hull_bot(x)

        # 3/4 Top Deck Plane (yt..yg)
        for y in range(yt, yg + 1):
            if y == yt:
                c.px(x, y, dwd[1] if x > 40 else wod[3])  # rear gunwale rim
            elif 19 <= x <= 61:
                # Inside cabin floor: pale-green tatami & red mosen carpet border
                if y >= yg - 1:
                    c.px(x, y, red[2] if x % 2 == 0 else mapl[3])
                else:
                    c.px(x, y, mid[5] if (x + y) % 3 != 0 else mid[6])
            else:
                # Foredeck (bow) and aft-deck transverse hinoki planks
                if x % 3 == 0:
                    c.px(x, y, wod[3])
                else:
                    c.px(x, y, ced[5] if y < yt + 3 else flw[4])

        # Front Hull Planking Plane (yg..hb)
        for y in range(yg, hb + 1):
            if y == yg:
                # Sunlit front gunwale wale (funaberi)
                c.px(x, y, cha[6] if x < 54 else cha[5])
            elif y == yg + 1:
                # Glossy black-lacquered rub-strake with brass rivet studs
                c.px(x, y, cha[7] if x % 6 == 2 else kur[1])
            elif y == hb:
                c.px(x, y, dwd[0])
            elif y == hb - 1:
                c.px(x, y, dwd[2] if x < 50 else dwd[1])
            else:
                # Curved cypress hull strakes lit from top-left
                plank_band = (y - yg) % 3
                if x < 24:
                    c.px(x, y, flw[4] if plank_band != 2 else flw[3])
                elif x < 58:
                    c.px(x, y, flw[3] if plank_band != 2 else wod[3])
                else:
                    c.px(x, y, wod[3] if plank_band != 2 else wod[2])

    # Upturned Edo Miyoshi Prow Stempost with Black-Copper Kanagu Cap (x=2..6, y=19..29)
    prow_pts = [
        (2, 20, kur[1]), (3, 19, cha[7]), (3, 20, kur[2]), (3, 21, kur[0]),
        (4, 20, org[4]), (4, 21, kur[2]), (4, 22, kur[1]), (4, 23, dwd[1]),
        (5, 21, cha[6]), (5, 22, flw[4]), (5, 23, flw[3]),
    ]
    for px_x, px_y, pcol in prow_pts:
        c.px(px_x, px_y, pcol)

    # Coiled golden hemp mooring line on foredeck (x=9..14, y=26..29)
    c.ellipse(11.5, 27.5, 2.4, 1.4, yel[3])
    c.px(11, 27, yel[5])
    c.px(12, 28, cha[5])

    # Bow lantern post & warm glowing bow chochin (x=15..18, y=15..25)
    c.vline(15, 16, 26, dwd[2])
    c.hline(15, 17, 16, wod[4])
    draw_chochin(c, 17, 17, small=True)

    # Squared Stern Transom Beam & Long Wooden Sculling Oar (Ro) at Right (x=64..78)
    c.vline(76, 23, 30, dwd[1])
    c.vline(75, 23, 29, flw[3])
    c.px(75, 23, cha[6])  # brass oar-pivot pin (ro-gui)
    # Angled wooden sculling oar extending from stern deck into right water
    c.line(66, 27, 78, 38, cha[5])
    c.line(66, 28, 78, 39, wod[3])
    c.line(74, 35, 79, 40, cha[6])  # broadened oar blade tip

    # --- 3) Yakata Cabin Pillars, Warm Shoji/Sudare Windows & Red Railing (x=19..62, y=20..34) ---
    # Low crimson-lacquered deck handrail (rankan) along front cabin walkway (y=31..33)
    c.hline(19, 62, 31, red[3])
    c.hline(19, 46, 31, red[4])
    for rx in range(20, 63, 4):
        c.vline(rx, 31, 33, mapl[2])
    c.hline(19, 62, 33, dwd[1])

    # Five cabin bays between 6 dark cedar pillars (x=20, 28, 36, 44, 52, 60)
    pillars = [20, 28, 36, 44, 52, 60]
    for bi in range(5):
        bx0 = pillars[bi] + 1
        bx1 = pillars[bi + 1] - 1
        # Rolled bamboo sudare blind under eaves (y=20..21)
        c.hline(bx0, bx1, 20, dwd[1])
        c.hline(bx0, bx1, 21, yel[2] if bi > 2 else yel[3])
        # Glowing warm banquet shoji lattice window (y=22..30)
        for wy in range(22, 31):
            for wx in range(bx0, bx1 + 1):
                if wy == 22 or wy == 30:
                    c.px(wx, wy, wod[2])
                elif (wx - bx0) % 2 == 1:
                    # Fine vertical shoji wooden muntin bar backlit by lantern warmth
                    c.px(wx, wy, cha[5] if wy < 27 else cha[4])
                elif wy == 26:
                    c.px(wx, wy, cha[5])
                else:
                    # Warm glowing amber/cream shoji paper
                    c.px(wx, wy, yel[5] if wy < 26 else (org[5] if (wx + wy) % 2 == 0 else crm[5]))

    for px_p in pillars:
        c.vline(px_p, 20, 33, dwd[1])
        if px_p < 48:
            c.vline(px_p, 21, 30, wod[3])

    # --- 4) Crisp 3/4 Slatted Cypress Yakata Roof Top Plane (x=16..65, y=7..20) ---
    # Trapezoidal low-pitched boat roof: rear edge (y=7..8, x=20..61), ridge (y=11..12), front eaves (y=19..20, x=16..65)
    for y in range(7, 20):
        t = (y - 7) / 12.0
        rx0 = int(round(20 - 4 * t))
        rx1 = int(round(61 + 4 * t))
        for x in range(rx0, rx1 + 1):
            is_edge = x in (rx0, rx1) or x in (rx0 + 1, rx1 - 1)
            if y == 7:
                c.px(x, y, dwd[1])
            elif y < 11:
                # Rear upper roof slope (angled toward top-left sky)
                if is_edge:
                    c.px(x, y, wod[3])
                elif (x - 18) % 4 == 0:
                    c.px(x, y, ced[5])  # raised cypress batten strip
                else:
                    c.px(x, y, flw[4] if y == 8 else ced[4])
            elif y in (11, 12):
                # Central longitudinal ridge beam (munagi) with copper end fittings
                if x <= rx0 + 2 or x >= rx1 - 2:
                    c.px(x, y, org[4] if y == 11 else kur[2])
                else:
                    c.px(x, y, ced[6] if y == 11 else wod[3])
            else:
                # Broad 3/4 Front Roof Slope (y=13..19) showing crisp slatted rafters & horizontal purlins
                if is_edge:
                    c.px(x, y, dwd[2] if x > 40 else wod[4])
                elif y == 19:
                    c.px(x, y, ced[5] if x < 48 else ced[4])  # sunlit front eave board
                elif y == 16:
                    c.px(x, y, wod[3])  # horizontal roof purlin band
                elif (x - 16) % 4 == 0:
                    c.px(x, y, ced[5] if x < 46 else ced[4])  # raised vertical batten
                elif (x - 16) % 4 == 1:
                    c.px(x, y, wod[2])  # crisp batten shadow
                else:
                    c.px(x, y, flw[4] if (x < 44 and y < 16) else flw[3])

    # Dark under-eave shadow line at y=20
    c.hline(17, 64, 20, dwd[0])

    # --- 5) Four Glowing Red Chochin Lanterns Hanging Along Front Eaves ---
    for lx in (24, 34, 46, 56):
        draw_chochin(c, lx, 20, small=True)

    return c


# ---------------------------------------------------------------------------
# 2. se-w02-riv-barg (4x2 = 64x32, Class A)
# 쌀가마니·술통 실은 납작 화물 거룻배
# Low flat-bottomed timber canal cargo barge piled with straw rice bales and sake kegs.
# ---------------------------------------------------------------------------
def make_riv_barg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    nav = R["navy"]
    whi = R["white"]
    gls = R["glass"]
    soi = R["soil"]

    # Flat-bottomed Edo takasebune cargo barge geometry
    def b_bot(x: int) -> int:
        if x < 13:
            t = (13 - x) / 11.0
            return int(round(27.0 - 7.0 * (t ** 1.5)))
        if x > 52:
            t = (x - 52) / 9.0
            return int(round(27.0 - 5.0 * (t ** 1.4)))
        return 27

    def b_back(x: int) -> int:
        if x < 13:
            t = (13 - x) / 11.0
            return int(round(15.0 + 1.5 * t))
        if x > 52:
            t = (x - 52) / 9.0
            return int(round(15.0 + 1.5 * t))
        return 15

    def b_front(x: int) -> int:
        if x < 13:
            t = (13 - x) / 11.0
            return int(round(21.0 - 4.0 * (t ** 1.4)))
        if x > 52:
            t = (x - 52) / 9.0
            return int(round(21.0 - 2.5 * (t ** 1.4)))
        return 21

    # --- 1) Waterline Contact Shadow & Canal Shimmer ---
    for x in range(6, 59):
        hb = b_bot(x)
        if hb >= 23:
            c.px(x, hb + 1, gls[0])
            if 11 <= x <= 54:
                c.px(x, hb + 2, gls[1] if x % 7 != 0 else gls[4])
    c.px(7, 24, gls[5])
    c.px(56, 25, gls[4])

    # --- 2) 3/4 Open Hold Interior & Weathered Tarred Cedar Hull ---
    for x in range(2, 62):
        yt = b_back(x)
        yf = b_front(x)
        yb = b_bot(x)

        # Rear gunwale & open dark hold floor/ribs (yt..yf)
        for y in range(yt, yf + 1):
            if y == yt:
                c.px(x, y, wod[4] if x < 34 else wod[3])
            elif x < 12 or x > 53:
                # Fore & aft small planked standing decks
                c.px(x, y, ced[4] if (x + y) % 3 != 0 else wod[3])
            else:
                # Deep recessed cargo hold ribs
                c.px(x, y, dwd[2] if x % 5 == 0 else dwd[1])

    # --- 3) Cargo Load Inside Hold (Drawn Before Front Gunwale Overlaps Lower Pixels!) ---
    # (A) Stacked Straw Rice Bales (komedawara) on left-center (x=12..37)
    draw_straw_bale_h(c, 12, 11, 13, 8, flip_end=False)   # rear-left bale
    draw_straw_bale_h(c, 25, 11, 13, 8, flip_end=True)    # rear-mid bale
    draw_straw_bale_h(c, 13, 14, 13, 8, flip_end=False)   # front-left bale
    draw_straw_bale_h(c, 26, 14, 12, 8, flip_end=True)    # front-mid bale
    # Upper crown rice bales stacked atop lower layer!
    draw_straw_bale_h(c, 15, 5, 13, 8, flip_end=False)
    draw_straw_bale_h(c, 23, 7, 12, 8, flip_end=True)

    # (B) Twin Ceremonial Straw-Wrapped Sake Kegs (Komodaru) on right (x=38..53, y=6..21)
    for kx0, ky0 in ((38, 8), (46, 10)):
        kw, kh = 8, 11
        kx1, ky1 = kx0 + kw - 1, ky0 + kh - 1
        # Cylindrical straw-mat barrel body
        c.rect(kx0, ky0 + 2, kx1, ky1, soi[1])
        c.rect(kx0 + 1, ky0 + 2, kx1 - 1, ky1 - 1, yel[3])
        c.vline(kx0 + 1, ky0 + 2, ky1 - 1, yel[4])
        c.vline(kx1 - 1, ky0 + 2, ky1 - 1, cha[4])
        # 3/4 Circular cedar barrel top plane (ky0..ky0+3)
        c.hline(kx0 + 1, kx1 - 1, ky0, soi[1])
        c.hline(kx0 + 1, kx1 - 1, ky0 + 1, ced[5])
        c.hline(kx0 + 1, kx1 - 1, ky0 + 2, ced[4])
        c.px(kx0 + 2, ky0 + 1, ced[6])
        c.hline(kx0 + 1, kx1 - 1, ky0 + 3, yel[4])  # braided straw top rim
        # White square brewery label with indigo/crimson crest on front face
        c.rect(kx0 + 2, ky0 + 5, kx0 + 5, ky0 + 8, whi[6])
        c.px(kx0 + 3, ky0 + 6, red[3])
        c.px(kx0 + 4, ky0 + 7, nav[2])
        # Crisscross dark hemp binding cords around komodaru
        for rx in (kx0 + 1, kx0 + 6):
            c.vline(rx, ky0 + 4, ky1 - 1, kur[1])
        c.hline(kx0 + 1, kx1 - 1, ky0 + 4, kur[1])
        c.hline(kx0 + 1, kx1 - 1, ky1 - 1, kur[1])

    # --- 4) Front Hull Gunwale & Weathered Planking Overlapping Cargo Bottoms (y=yf..yb) ---
    for x in range(2, 62):
        yf = b_front(x)
        yb = b_bot(x)
        for y in range(yf, yb + 1):
            if y == yf:
                c.px(x, y, ced[4] if x < 44 else ced[3])  # sunlit front gunwale beam
            elif y == yf + 1:
                c.px(x, y, kur[1] if x % 5 != 0 else kur[3])  # tarred wale & iron bolt
            elif y == yb:
                c.px(x, y, dwd[0])
            elif y == yb - 1:
                c.px(x, y, dwd[1])
            else:
                # Vertical hull rib knees every 8px over weathered horizontal planking
                if x % 8 == 4 and 10 <= x <= 54:
                    c.px(x, y, dwd[2])
                else:
                    c.px(x, y, wod[3] if (y - yf) % 2 == 0 else flw[2])

    # Iron bow wear-plate & mooring ring at left shovel-prow (x=2..5)
    c.vline(2, 16, 19, kur[1])
    c.px(3, 16, kur[4])
    c.px(4, 18, cha[6])  # brass/iron mooring ring

    # Long golden bamboo punting pole (sao) resting along front gunwale (x=14..59, y=20..21)
    for px_x in range(16, 60):
        py = 20 if px_x < 40 else 21
        c.px(px_x, py, dwd[2] if px_x % 6 == 0 else (yel[5] if px_x < 36 else yel[4]))

    return c


# ---------------------------------------------------------------------------
# 3. se-w02-riv-brdg (4x2 = 64x32, Class A)
# 기보시(황동 장식) 아치형 에도 목교 구간
# Iconic arched Japanese timber canal bridge with brass giboshi post finials.
# ---------------------------------------------------------------------------
def make_riv_brdg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    kur = R["kuro"]
    mos = R["moss"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Smooth Edo taikobashi arch curve: 4px rise at center (x=31.5)
    def arch_dy(x: int) -> int:
        norm = (x - 31.5) / 31.5
        return int(round(4.0 * (norm * norm)))  # 0 at crown, +4 at ends

    post_xs = [6, 22, 41, 57]

    # --- 1) Canal Trestle Support Pilings & Under-Arch Shadow (y=21..30) ---
    # Deep shadow beneath bridge arch
    for x in range(2, 62):
        ay = arch_dy(x)
        c.px(x, 22 + ay, asp[0])

    # Four sturdy canal trestle pilings in two bents (left x=8..11, right x=52..55)
    for px0 in (8, 52):
        # Rear piling glimpsed in shadow behind front piling
        c.rect(px0 + 3, 21, px0 + 5, 28, dwd[0])
        c.vline(px0 + 4, 22, 27, dwd[1])
        # Front main round timber piling descending into canal
        c.rect(px0, 21, px0 + 3, 29, dwd[1])
        c.vline(px0, 21, 27, wod[2])
        c.vline(px0 + 1, 21, 26, wod[4])
        c.vline(px0 + 2, 21, 26, wod[3])
        # Damp green moss/algae tide belt & dark waterline ripple
        c.hline(px0, px0 + 3, 27, mos[2])
        c.hline(px0, px0 + 3, 28, mos[1])
        c.hline(px0 - 1, px0 + 4, 29, gls[0])
        c.hline(px0, px0 + 3, 30, gls[1])
        c.px(px0 - 1, 30, gls[4])
        # Diagonal timber knee-brace under arch girder
        if px0 < 32:
            c.line(px0 + 3, 25, px0 + 8, 20, wod[3])
            c.line(px0 + 3, 26, px0 + 8, 21, dwd[1])
        else:
            c.line(px0, 25, px0 - 5, 20, wod[2])
            c.line(px0, 26, px0 - 5, 21, dwd[0])

    # --- 2) Rear Parapet Railing & Rear Brass Giboshi Posts (back layer) ---
    # Vertical balusters along rear rail
    for bx in range(2, 62, 4):
        ay = arch_dy(bx)
        c.vline(bx, 5 + ay, 10 + ay, wod[2])
    # Rear top handrail (kasa-gi) & middle rail (hira-geta)
    for x in range(0, 64):
        ay = arch_dy(x)
        c.px(x, 4 + ay, dwd[1])
        c.px(x, 5 + ay, ced[5] if x < 44 else ced[4])
        c.px(x, 6 + ay, wod[3])
        c.px(x, 8 + ay, flw[3])
        c.px(x, 9 + ay, dwd[2])

    # Rear 4 main bridge posts (oya-bashira) with gleaming brass giboshi finials
    for px_p in post_xs:
        ay = arch_dy(px_p)
        c.rect(px_p - 1, 4 + ay, px_p + 1, 10 + ay, wod[2])
        c.vline(px_p - 1, 4 + ay, 10 + ay, ced[4])
        c.vline(px_p + 1, 4 + ay, 10 + ay, dwd[1])
        draw_giboshi(c, px_p, 0 + ay)

    # --- 3) 3/4 Arched Cypress Plank Roadway Deck (Top Plane) ---
    for x in range(0, 64):
        ay = arch_dy(x)
        y_top = 10 + ay
        y_bot = 18 + ay
        is_seam = (x % 3 == 0)
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                c.px(x, y, dwd[2])  # shadow cast by rear curb beam
            elif is_seam:
                c.px(x, y, wod[2])  # crisp transverse plank seam
            elif y in (y_top + 3, y_top + 5):
                # Sunlit worn foot-traffic center plank grain
                c.px(x, y, ced[5] if x < 46 else ced[4])
            else:
                c.px(x, y, flw[4] if (x + y) % 5 != 0 else ced[3])

    # --- 4) Curved Front Arch Stringer Beam (Keta) & Bronze Joint Plates ---
    for x in range(0, 64):
        ay = arch_dy(x)
        yb = 19 + ay
        c.px(x, yb, ced[4])         # projecting deck nosing
        c.px(x, yb + 1, wod[3])     # upper arch girder face
        c.px(x, yb + 2, wod[2])     # lower arch girder face
        c.px(x, yb + 3, dwd[1])     # bottom outline of arch beam
        if x in (14, 31, 32, 49):
            # Traditional black-iron / bronze girder strap plates
            c.px(x, yb + 1, kur[2])
            c.px(x, yb + 2, cha[6])

    # --- 5) Front Parapet Railing & Front Brass Giboshi Posts (foreground layer) ---
    # Open vertical balusters (deck planks remain visible between balusters!)
    for bx in range(3, 62, 4):
        ay = arch_dy(bx)
        c.vline(bx, 13 + ay, 18 + ay, wod[3])
        c.px(bx + 1, 15 + ay, dwd[1])

    # Front horizontal handrail & middle rail
    for x in range(0, 64):
        ay = arch_dy(x)
        c.px(x, 12 + ay, dwd[2])
        c.px(x, 13 + ay, ced[6] if x < 40 else ced[5])  # bright sunlit top of front handrail
        c.px(x, 14 + ay, flw[3])
        c.px(x, 16 + ay, ced[4])
        c.px(x, 17 + ay, dwd[2])

    # Front 4 main bridge posts with brass giboshi onion-finials & base collars
    for px_p in post_xs:
        ay = arch_dy(px_p)
        c.rect(px_p - 1, 12 + ay, px_p + 1, 20 + ay, wod[3])
        c.vline(px_p - 1, 12 + ay, 20 + ay, ced[5])
        c.vline(px_p + 1, 12 + ay, 20 + ay, dwd[1])
        c.hline(px_p - 1, px_p + 1, 19 + ay, kur[2])  # iron base collar
        draw_giboshi(c, px_p, 8 + ay)

    return c


# ---------------------------------------------------------------------------
# 4. se-w02-riv-pier (4x2 = 64x32, Class A)
# 운하 목재 선착장 잔교·계류 말뚝·밧줄
# Weathered cedar river pier supported on damp pilings with coiled hemp mooring rope.
# ---------------------------------------------------------------------------
def make_riv_pier() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    kur = R["kuro"]
    stl = R["steel"]
    mos = R["moss"]
    gls = R["glass"]
    soi = R["soil"]

    # --- 1) Damp River Pilings & Cross-Braces Below Pier Deck (y=19..30) ---
    piling_xs = [6, 20, 34, 48]
    # Dark under-deck water shadow
    c.rect(4, 21, 60, 23, dwd[0])

    # Diagonal timber sway braces between pilings
    c.line(9, 21, 20, 27, dwd[2])
    c.line(23, 27, 34, 21, dwd[2])
    c.line(37, 21, 48, 27, dwd[2])

    for px0 in piling_xs:
        # Rear shadow piling peek
        c.rect(px0 + 3, 21, px0 + 4, 27, dwd[0])
        # Front cylindrical cedar piling (4px wide)
        c.rect(px0, 20, px0 + 3, 28, dwd[1])
        c.vline(px0, 20, 25, wod[3])
        c.vline(px0 + 1, 20, 25, ced[3])
        c.vline(px0 + 2, 20, 25, wod[2])
        # Wet mossy waterline band & canal water contact ripple
        c.hline(px0, px0 + 3, 26, mos[2])
        c.hline(px0, px0 + 3, 27, mos[1])
        c.hline(px0 - 1, px0 + 4, 28, gls[0])
        c.hline(px0, px0 + 3, 29, gls[1])
        c.px(px0 + 1, 29, gls[4])

    # --- 2) Main 3/4 Weathered Cedar Plank Pier Deck (x=2..51, y=7..20) ---
    c.rect(2, 7, 51, 20, dwd[1])
    # Rear bull-rail curb timber (y=7..8)
    c.hline(3, 50, 7, ced[4])
    c.hline(3, 50, 8, wod[2])

    # Transverse 4px-wide weathered cedar deck planks (x=3..50, y=9..17)
    for x in range(3, 51):
        plank_idx = (x - 3) // 4
        in_plank = (x - 3) % 4
        for y in range(9, 18):
            if in_plank == 0:
                c.px(x, y, dwd[1])  # plank gap
            else:
                # Subtle board-to-board variation + wood grain + iron nail heads
                base = ced[4] if plank_idx % 2 == 0 else flw[4]
                if in_plank == 1 and y < 15:
                    col = ced[5] if plank_idx % 2 == 0 else ced[4]
                elif (x + y * 2) % 7 == 0:
                    col = wod[3]
                else:
                    col = base
                c.px(x, y, col)
        # Iron spike heads at top & bottom of each plank
        if in_plank == 2:
            c.px(x, 10, kur[2])
            c.px(x, 16, kur[2])

    # Front deck fascia stringer beam & iron tie-bolts (y=18..20)
    c.hline(2, 51, 18, ced[5])  # sunlit front deck arris
    c.hline(2, 51, 19, wod[3])
    c.hline(2, 51, 20, dwd[1])
    for bx in range(8, 50, 7):
        c.px(bx, 19, stl[3])

    # --- 3) Two Stepped Boat-Boarding Landing Treads on Right End (x=52..61, y=10..26) ---
    # Upper step (x=52..56, y=10..22)
    c.rect(52, 10, 56, 22, dwd[1])
    c.rect(52, 11, 55, 19, ced[3])
    c.hline(52, 55, 11, ced[4])
    c.hline(52, 56, 20, wod[3])
    # Lower water-level landing step (x=57..61, y=13..25) with wet mossy edge
    c.rect(57, 13, 61, 25, dwd[1])
    c.rect(57, 14, 60, 22, wod[4])
    c.hline(57, 60, 14, ced[3])
    c.hline(57, 60, 22, mos[2])
    c.hline(57, 61, 23, mos[1])
    c.hline(56, 62, 26, gls[0])
    c.px(60, 26, gls[4])

    # --- 4) Twin Stout Mooring Bollard Posts & Wrapped Hemp Lines ---
    for mx0, my0 in ((7, 2), (42, 3)):
        # Contact shadow on deck
        c.hline(mx0, mx0 + 4, my0 + 8, wod[2])
        # Post cylinder (4px wide, 8px tall)
        c.rect(mx0, my0, mx0 + 3, my0 + 7, dwd[1])
        c.vline(mx0, my0 + 1, my0 + 7, ced[4])
        c.vline(mx0 + 1, my0 + 1, my0 + 7, flw[4])
        c.vline(mx0 + 2, my0 + 1, my0 + 7, wod[3])
        # 3/4 Flat chamfered top cap & iron hoop band
        c.hline(mx0, mx0 + 3, my0, ced[5])
        c.hline(mx0, mx0 + 3, my0 + 2, stl[3])
        c.px(mx0, my0 + 2, stl[5])
        # Wrapped golden hemp mooring turns around post waist
        c.hline(mx0 - 1, mx0 + 4, my0 + 4, yel[4])
        c.hline(mx0 - 1, mx0 + 4, my0 + 5, cha[6])
        c.px(mx0 + 4, my0 + 5, soi[2])

    # --- 5) Coiled Hemp Mooring Rope & Wooden Dock Bucket on Pier Deck ---
    # Trailing rope line from left bollard (11,7) curving to coiled rope spiral (cx=23, cy=13)
    c.line(11, 7, 18, 13, cha[5])
    c.line(12, 7, 18, 12, yel[4])
    # Crisp 3/4 oval coiled hemp rope stack (x=18..29, y=10..16)
    c.ellipse(23.5, 13.5, 5.2, 3.0, soi[1])
    c.ellipse(23.5, 13.2, 4.5, 2.4, cha[5])
    # Concentric braided rope rings inside coil
    for rx in range(20, 28):
        c.px(rx, 11, yel[4] if rx % 2 == 0 else yel[5])
        c.px(rx, 15, cha[5] if rx % 2 == 0 else soi[2])
    c.hline(21, 26, 12, soi[2])
    c.hline(21, 26, 13, yel[5])
    c.hline(22, 25, 14, cha[6])
    c.px(23, 13, dwd[2])  # hollow center eye of coil

    # Small hooped cedar water bucket near right bollard (x=34..39, y=10..16)
    c.rect(34, 11, 39, 16, dwd[1])
    c.rect(35, 12, 38, 15, flw[4])
    c.vline(35, 12, 15, ced[5])
    c.hline(34, 39, 13, kur[2])      # bamboo/iron hoop
    c.hline(35, 38, 11, gls[4])      # glistening canal water inside bucket
    c.px(36, 11, gls[6])

    return c


# ---------------------------------------------------------------------------
# 5. se-w02-riv-will (4x4 = 64x64, Class B)
# 운하 물가 늘어진 수양버들 나무(클러스터)
# Graceful riverside weeping willow with cascading multi-lobed emerald frond clusters.
# STRICT ART DIRECTION: Organic irregular clustered multi-lobed foliage puffs + cascading
# weeping frond strands (NEVER smooth lollipop ovals).
# ---------------------------------------------------------------------------
def make_riv_will() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    lwn = R["lawn"]
    mos = R["moss"]
    stn = R["stone"]
    asp = R["asphalt"]

    # --- 1) Irregular Riverside Root Mound, Wet Bank Stones & Ground Shadow (y=52..62) ---
    for sx0, sx1, sy in ((15, 48, 58), (12, 51, 59), (14, 49, 60), (19, 44, 61)):
        c.hline(sx0, sx1, sy, asp[0] if sy < 60 else asp[1])
    # Mossy turf & riverside stones nestled beside roots
    for mx0, mx1, my in ((18, 42, 56), (16, 44, 57), (20, 40, 58)):
        for mx in range(mx0, mx1 + 1):
            c.px(mx, my, mos[1] if (mx + my) % 3 == 0 else fol[0])
    # Wet grey canal stone tucked at right root (x=39..46, y=55..59)
    c.rect(40, 56, 45, 58, stn[1])
    c.hline(40, 44, 55, stn[4])
    c.px(41, 55, stn[5])
    c.hline(41, 44, 57, stn[2])

    # --- 2) Gnarled Leaning Willow Trunk, Root Flare & Spreading Upper Boughs (y=20..58) ---
    # Classic Japanese canal willow leans gracefully left-to-center before arching wide
    trunk_rows = [
        (57, 22, 39), (56, 24, 37), (55, 26, 36), (54, 27, 35),
        (53, 28, 35), (52, 28, 34), (51, 28, 34), (50, 29, 34),
        (49, 29, 34), (48, 29, 34), (47, 29, 34), (46, 28, 34),
        (45, 28, 33), (44, 28, 33), (43, 28, 33), (42, 28, 33),
        (41, 27, 33), (40, 27, 33), (39, 27, 33), (38, 27, 33),
        (37, 26, 33), (36, 26, 34), (35, 26, 34), (34, 25, 35),
    ]
    for ty, tx0, tx1 in trunk_rows:
        for tx in range(tx0, tx1 + 1):
            if tx == tx0:
                c.px(tx, ty, dwd[1])
            elif tx == tx1:
                c.px(tx, ty, dwd[0])
            elif tx == tx0 + 1:
                c.px(tx, ty, ced[3] if ty % 4 != 0 else wod[4])  # sunlit left bark ridge
            elif tx == tx0 + 2:
                c.px(tx, ty, wod[4] if (tx + ty) % 3 != 0 else dwd[2])  # bark furrow
            elif tx == tx1 - 1 and ty > 50:
                c.px(tx, ty, mos[1])  # damp riverside moss on lower bark
            else:
                c.px(tx, ty, wod[2] if (tx + ty) % 2 == 0 else dwd[2])

    # Spreading gnarled primary boughs (partially visible through weeping curtains)
    boughs = [
        (27, 36, 17, 24), (27, 37, 17, 25),   # sweeping left bough
        (28, 35, 23, 18), (29, 35, 24, 18),   # upper-left crown limb
        (31, 35, 35, 17), (32, 35, 36, 17),   # upper-center crown limb
        (33, 36, 46, 24), (33, 37, 46, 25),   # sweeping right bough
    ]
    for x0, y0, x1, y1 in boughs:
        c.line(x0, y0, x1, y1, dwd[2])
        c.line(x0, y0 - 1, x1, y1 - 1, wod[3])

    # --- 3) Rear Shadow Canopy Cavity & Deep Background Weeping Curtains ---
    def draw_ragged_puff(
        cx: int,
        cy: int,
        rad: int,
        c_dark: tuple[int, int, int, int],
        c_mid: tuple[int, int, int, int],
        c_lit: tuple[int, int, int, int],
        c_tip: tuple[int, int, int, int] | None = None,
        seed: int = 0,
    ) -> None:
        """Stamp an irregular multi-lobed jagged leaf cluster (NEVER a smooth oval)."""
        for dy in range(-rad - 1, rad + 2):
            for dx in range(-rad - 2, rad + 3):
                ang = math.atan2(dy, dx)
                # 5-lobe + 3-lobe harmonic modulation creates ragged organic leaf tufts
                lobe = (
                    0.82
                    + 0.24 * math.sin(ang * 5.0 + seed * 1.7)
                    + 0.16 * math.cos(ang * 3.0 - seed * 0.9)
                )
                dist = math.hypot(dx * 0.88, dy * 1.04)
                if dist <= rad * lobe:
                    px_x, px_y = cx + dx, cy + dy
                    # Top-left directional leaf cluster lighting
                    lit_score = (-dx * 0.65 - dy * 0.95) / max(1.0, rad)
                    checker = ((px_x * 3 + px_y * 5 + seed) % 7)
                    if lit_score > 0.55 and c_tip is not None and checker in (0, 2, 5):
                        col = c_tip
                    elif lit_score > 0.15:
                        col = c_lit if checker != 1 else c_mid
                    elif lit_score > -0.35:
                        col = c_mid if checker != 0 else c_dark
                    else:
                        col = c_dark
                    c.px(px_x, px_y, col)

    def draw_weeping_strand(
        x_start: int,
        y_start: int,
        length: int,
        sway_dir: int,
        cols: tuple[tuple[int, int, int, int], tuple[int, int, int, int], tuple[int, int, int, int]],
    ) -> None:
        """Draw a slender cascading beaded weeping-willow frond streamer."""
        c_hi, c_md, c_dk = cols
        x = x_start
        for i in range(length):
            y = y_start + i
            if i > 0 and i % 5 == 3:
                x += sway_dir
            t = i / max(1, length - 1)
            # Alternating 1px and 2px willow leaf pairs along the hanging stem
            if t < 0.35:
                main_c = c_hi if i % 2 == 0 else c_md
            elif t < 0.75:
                main_c = c_md if i % 3 != 0 else c_hi
            else:
                main_c = c_md if i % 2 == 0 else c_dk
            c.px(x, y, main_c)
            # Small opposite willow leaflets every 2-3px (tapering to single-pixel tip at bottom)
            if i < length - 3:
                if i % 3 == 1:
                    c.px(x - 1, y, c_hi if t < 0.5 else c_md)
                elif i % 3 == 2:
                    c.px(x + 1, y, c_dk)

    # Layer A: Deep interior shadow puffs behind the trunk & boughs (leaves natural trunk visibility below y=37!)
    rear_puffs = [
        (16, 22, 6, 1), (24, 17, 7, 2), (34, 16, 7, 3), (44, 21, 6, 4),
        (11, 27, 5, 5), (50, 26, 5, 6), (29, 23, 6, 7), (39, 23, 6, 8),
    ]
    for px_c, py_c, rad, sd in rear_puffs:
        draw_ragged_puff(px_c, py_c, rad, fol[0], fol[1], mid[2], None, seed=sd)

    # Layer B: Rear dark weeping willow curtains hanging behind/beside trunk (staggered tips y=42..53)
    rear_strands = [
        (7, 27, 22, -1), (10, 26, 25, 0), (13, 25, 27, -1), (16, 24, 24, 0),
        (20, 25, 21, 0), (23, 26, 17, 0),  # leaves trunk (x=27..34) visible!
        (37, 25, 19, 0), (40, 24, 24, 1), (44, 24, 27, 0), (48, 25, 26, 1),
        (52, 26, 24, 1), (55, 28, 20, 1),
    ]
    for sx, sy, slen, sw in rear_strands:
        draw_weeping_strand(sx, sy, slen, sw, (fol[2], fol[1], fol[0]))

    # Layer C: Mid-canopy irregular multi-lobed dome clusters (asymmetric vaulted willow crown, y=6..28)
    mid_puffs = [
        (13, 19, 5, 11), (19, 13, 6, 12), (27, 10, 6, 13), (35, 11, 6, 14),
        (43, 14, 6, 15), (49, 20, 5, 16), (9, 24, 4, 17), (54, 24, 4, 18),
        (22, 20, 5, 19), (31, 18, 6, 20), (40, 20, 5, 21),
    ]
    for px_c, py_c, rad, sd in mid_puffs:
        draw_ragged_puff(px_c, py_c, rad, fol[1], fol[3], grn[3], grn[4], seed=sd)

    # Layer D: Foreground lush emerald cascading weeping frond curtains!
    # Notice center gap (x=27..34) stops higher (y~35..39) so the gnarled trunk clearly anchors the tree,
    # while left & right weeping curtains cascade gracefully down to y=49..55!
    front_strands = [
        # Left sweeping cascade (bright top-left daylight!)
        (6, 26, 21, -1, (grn[4], fol[4], fol[2])),
        (9, 23, 28, -1, (fol[5], grn[3], fol[2])),
        (12, 21, 32, 0, (grn[4], fol[4], fol[2])),
        (15, 19, 34, -1, (fol[5], grn[3], fol[2])),
        (18, 20, 31, 0, (grn[4], grn[3], fol[2])),
        (21, 19, 28, 0, (fol[5], fol[4], fol[2])),
        (24, 20, 22, 0, (grn[4], grn[3], fol[2])),
        # Center-high fringe arching in front of upper fork (y=18..36)
        (27, 19, 16, 0, (fol[5], grn[3], fol[1])),
        (30, 18, 15, 0, (grn[4], fol[3], fol[1])),
        (33, 19, 17, 0, (grn[3], fol[3], fol[1])),
        (36, 20, 20, 1, (grn[3], fol[3], fol[1])),
        # Right cascading emerald curtain (slightly cooler shaded side)
        (39, 19, 28, 0, (grn[3], fol[3], fol[1])),
        (42, 20, 32, 1, (fol[4], fol[3], fol[1])),
        (45, 21, 33, 0, (grn[3], mid[4], fol[1])),
        (48, 22, 30, 1, (fol[4], fol[3], fol[1])),
        (51, 23, 28, 1, (grn[3], fol[2], fol[1])),
        (54, 25, 23, 1, (mid[4], fol[2], fol[0])),
        (57, 27, 18, 1, (fol[3], fol[2], fol[0])),
    ]
    for sx, sy, slen, sw, col_set in front_strands:
        draw_weeping_strand(sx, sy, slen, sw, col_set)

    # Layer E: Sunlit Top-Left Multi-Lobed Crown Tufts (irregular scalloped sub-clusters at crown crest)
    top_crown_tufts = [
        (25, 8, 4, 31), (31, 7, 4, 32), (19, 11, 4, 33), (14, 16, 4, 34),
        (37, 9, 4, 35), (22, 15, 4, 36), (29, 13, 4, 37), (43, 13, 3, 38),
    ]
    for px_c, py_c, rad, sd in top_crown_tufts:
        draw_ragged_puff(px_c, py_c, rad, fol[2], grn[3], fol[5], grn[5], seed=sd)

    # Crisp individual sunlit willow leaf accents along upper-left crown lobes
    leaf_sparks = [
        (23, 5, grn[5]), (25, 4, mid[6]), (29, 4, grn[5]), (32, 5, fol[6]),
        (17, 8, grn[5]), (19, 9, fol[6]), (12, 13, grn[5]), (14, 14, lwn[5]),
        (8, 20, grn[4]), (10, 24, fol[5]), (14, 27, fol[5]), (20, 23, grn[5]),
    ]
    for lx, ly, lc in leaf_sparks:
        c.px(lx, ly, lc)

    return c


# ---------------------------------------------------------------------------
# 6. se-w02-riv-lnt (2x4 = 32x64, Class A)
# 선착장 야간 항로 안내 높은 등대(조야토)
# Tall carved stone-and-timber Edo harbor beacon lantern glowing warmly over the canal.
# ---------------------------------------------------------------------------
def make_riv_lnt() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    stn = R["stone"]
    kaw = R["kawara"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    mos = R["moss"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 59, 27, 61, asp[0])
    c.hline(6, 25, 62, asp[1])

    # --- 1) Stepped Battered Cut-Granite Ishigaki Harbor Plinth (x=4..27, y=40..60) ---
    # Bottom wide stone step (x=4..27, y=54..60)
    c.rect(4, 54, 27, 60, stn[0])
    c.hline(5, 26, 54, stn[5])      # 3/4 top granite ledge highlight
    c.hline(5, 26, 55, stn[4])
    c.rect(5, 56, 26, 59, stn[2])
    c.vline(5, 55, 59, stn[4])
    c.vline(26, 55, 59, stn[1])
    # Block joints & damp canal moss at base
    for jx in (11, 19):
        c.vline(jx, 56, 59, stn[0])
    for mx in (6, 7, 8, 22, 23, 24, 25):
        c.px(mx, 59, mos[2])
        c.px(mx, 58, mos[1] if mx % 2 == 0 else stn[2])

    # Battered coursed granite pedestal shaft (tapering from x=6..25 at y=53 to x=8..23 at y=41)
    for y in range(41, 54):
        t = (53 - y) / 12.0
        sx0 = int(round(6 + 2 * t))
        sx1 = int(round(25 - 2 * t))
        is_course = (y - 41) % 4 == 0
        for x in range(sx0, sx1 + 1):
            if x == sx0 or x == sx1:
                c.px(x, y, stn[0])
            elif is_course:
                c.px(x, y, stn[1])
            elif x == sx0 + 1:
                c.px(x, y, stn[5] if y < 48 else stn[4])
            elif x == sx1 - 1:
                c.px(x, y, stn[1])
            else:
                # Staggered vertical ashlar joints
                course_idx = (y - 41) // 4
                if (course_idx % 2 == 0 and x == 15) or (course_idx % 2 == 1 and x in (12, 19)):
                    c.px(x, y, stn[1])
                else:
                    c.px(x, y, stn[3] if x < 17 else stn[2])

    # Carved vertical stone harbor-guild plaque inset in granite shaft (x=13..18, y=44..51)
    c.rect(13, 44, 18, 51, stn[1])
    c.rect(14, 45, 17, 50, crm[4])
    for gy in (46, 48, 49):
        c.hline(15, 16, gy, stn[1])  # carved kanji strokes ("常夜燈")

    # Projecting Granite Cap Cornice (x=6..25, y=38..40)
    c.rect(6, 38, 25, 40, stn[0])
    c.hline(7, 24, 38, stn[6])      # crisp 3/4 top stone table
    c.hline(7, 24, 39, stn[4])
    c.hline(7, 24, 40, stn[2])

    # --- 2) Timber Beacon Housing Shaft & Masugumi Corbel Brackets (x=9..22, y=21..37) ---
    c.rect(9, 24, 22, 37, dwd[1])
    # Corner cedar posts (x=9..10, x=21..22) & horizontal tie beams
    c.vline(9, 24, 37, wod[4])
    c.vline(10, 24, 37, ced[4])
    c.vline(21, 24, 37, wod[2])
    c.vline(22, 24, 37, dwd[0])
    # White shikkui plaster waist panels with timber cross-rail (x=11..20, y=25..36)
    c.rect(11, 25, 20, 36, crm[5])
    c.vline(11, 25, 36, crm[6])
    c.vline(20, 25, 36, crm[3])
    c.hline(10, 21, 30, wod[3])     # middle nuki timber tie-beam
    c.hline(10, 21, 31, dwd[1])
    c.vline(15, 25, 36, wod[3])     # central vertical timber post
    c.vline(16, 25, 36, dwd[2])

    # Stepped wooden masugumi corbel brackets flaring out to support lantern gallery (y=21..24)
    c.rect(8, 23, 23, 24, dwd[1])
    c.hline(9, 22, 23, flw[4])
    c.rect(6, 20, 25, 22, dwd[1])
    c.hline(7, 24, 20, ced[5])      # sunlit 3/4 gallery deck ledge
    c.hline(7, 24, 21, wod[3])
    # Miniature wooden balustrade around lantern gallery (y=18..20)
    c.hline(6, 25, 18, ced[4])
    for bx in (7, 10, 13, 18, 21, 24):
        c.vline(bx, 18, 20, wod[3] if bx < 16 else dwd[2])

    # --- 3) Warm Glowing Firebox Lantern Chamber (x=8..23, y=11..18) ---
    c.rect(8, 11, 23, 18, dwd[0])
    # Warm golden oil-lamp glow filling chamber
    for ly in range(12, 18):
        for lx in range(9, 23):
            dist = math.hypot(lx - 15.5, ly - 15.0)
            if dist < 1.8:
                c.px(lx, ly, whi[6])    # brilliant oil-wick flame core
            elif dist < 3.4:
                c.px(lx, ly, yel[5])
            elif dist < 5.2:
                c.px(lx, ly, org[5])
            else:
                c.px(lx, ly, org[4] if lx < 16 else org[3])
    # Crisp dark cedar corner posts & delicate lattice bars across glowing window
    for px_l in (8, 9, 22, 23):
        c.vline(px_l, 11, 18, dwd[1] if px_l in (8, 22) else wod[3])
    c.vline(13, 12, 17, dwd[2])
    c.vline(18, 12, 17, dwd[2])
    c.hline(9, 22, 14, cha[5])      # backlit horizontal muntin bar

    # --- 4) Flared Curved Ibushi-Kawara Pagoda Roof & Brass Hoju Spire (x=3..28, y=1..11) ---
    # Under-eave warm reflected glow at y=11
    c.hline(5, 26, 11, cha[4])
    # Sweeping pagoda hip roof rows (y=5..10)
    roof_spans = [
        (5, 13, 18),
        (6, 11, 20),
        (7, 9, 22),
        (8, 7, 24),
        (9, 4, 27),
        (10, 3, 28),
    ]
    for ry, rx0, rx1 in roof_spans:
        for rx in range(rx0, rx1 + 1):
            if rx == rx0 or rx == rx1:
                # Upturned warabite eave tips at y=9..10
                c.px(rx, ry, kaw[5] if (ry == 9 and rx == rx0) else kaw[0])
            elif ry == 10:
                # Front kawara drip-tile eave rim (nokisaki)
                c.px(rx, ry, kaw[6] if (rx % 2 == 0 and rx < 20) else kaw[3])
            elif rx in (rx0 + 1, rx1 - 1):
                # White lime-mortared hip ridge lines
                c.px(rx, ry, crm[5] if rx < 16 else kaw[4])
            else:
                # Ribbed vertical kawara tile channels with top-left daylight
                rib = (rx % 2 == 0)
                if rx < 16:
                    c.px(rx, ry, kaw[5] if rib else kaw[3])
                else:
                    c.px(rx, ry, kaw[3] if rib else kaw[1])
    # Upturned eave horn pixels
    c.px(3, 9, kaw[5])
    c.px(28, 9, kaw[2])

    # Gleaming Brass Hoju / Giboshi Spire Finial at Roof Apex (x=14..17, y=1..5)
    c.hline(13, 18, 4, kur[1])
    c.hline(14, 17, 4, org[4])
    c.px(14, 3, yel[5])
    c.px(15, 3, org[5])
    c.px(16, 3, org[4])
    c.px(17, 3, cha[5])
    c.px(15, 2, yel[5])
    c.px(16, 2, org[5])
    c.px(15, 1, whi[6])

    return c


# ---------------------------------------------------------------------------
# 7. se-w02-riv-crgo (3x2 = 48x32, Class A)
# 부두 하역 나무 화물 상자·기름종이 덮개
# Stacked merchant shipping crates and tied straw bales resting on dockside duckboards.
# ---------------------------------------------------------------------------
def make_riv_crgo() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    whi = R["white"]
    kur = R["kuro"]
    soi = R["soil"]
    asp = R["asphalt"]

    # Ground contact shadow beneath duckboard pallet
    c.rect(2, 28, 45, 30, asp[0])
    c.hline(4, 43, 31, asp[1])

    # --- 1) 3/4 Slatted Cedar Dockside Duckboard Pallet (x=2..45, y=21..29) ---
    c.rect(2, 22, 45, 28, dwd[1])
    # Three heavy transverse skid runners beneath slats (x=5..8, 22..25, 39..42)
    for sx0 in (5, 22, 39):
        c.rect(sx0, 27, sx0 + 3, 29, wod[2])
        c.px(sx0, 27, wod[4])
    # Open gaps under pallet between runners at y=28
    c.rect(9, 28, 21, 28, asp[0])
    c.rect(26, 28, 38, 28, asp[0])
    # Horizontal duckboard top slats (y=22..26)
    for sy in (22, 24, 26):
        c.hline(3, 44, sy, ced[4] if sy < 26 else ced[5])
    for sy in (23, 25):
        c.hline(3, 44, sy, dwd[1])  # drainage gap between duckboard slats
    c.hline(2, 45, 27, wod[3])      # front slat edge thickness

    # --- 2) Large Left Merchant Shipping Crate with Waterproof Oiled-Paper Tarpaulin (x=4..25, y=4..25) ---
    # Exposed lower wooden crate structure (x=4..24, y=14..25)
    c.rect(4, 14, 24, 25, dwd[1])
    c.rect(5, 15, 23, 24, flw[4])
    # Horizontal plank seams & corner framing battens
    for py in (18, 21):
        c.hline(5, 23, py, wod[3])
    c.vline(5, 15, 24, ced[5])
    c.vline(6, 15, 24, ced[4])
    c.vline(22, 15, 24, flw[3])
    c.vline(23, 15, 24, wod[3])
    # Black brush-ink Edo merchant circle-crest (maru-ni-ichi yago) on exposed crate front
    c.frame(11, 18, 16, 23, kur[1])
    c.px(11, 18, flw[4])
    c.px(16, 18, flw[4])
    c.px(11, 23, flw[4])
    c.px(16, 23, flw[4])
    c.hline(12, 15, 20, kur[1])

    # Draped Amber Persimmon-Tannin Oiled-Paper Cover (Toiyu / Yuonshi, x=3..25, y=4..17)
    # 3/4 Top plane of draped oiled-paper cover (x=4..24, y=4..10)
    c.rect(4, 4, 24, 10, soi[1])
    for ty in range(5, 11):
        for tx in range(5, 24):
            # Waxy waterproof creases & top-left sunlit amber sheen
            if ty == 5 and tx < 20:
                c.px(tx, ty, yel[5])
            elif (tx + ty * 2) % 6 == 0:
                c.px(tx, ty, yel[4])
            elif tx > 20:
                c.px(tx, ty, cha[5])
            else:
                c.px(tx, ty, cha[7] if ty < 8 else cha[6])

    # Overlapping front & side skirt folds of oiled-paper tarpaulin (x=3..25, y=10..17)
    for fy in range(10, 17):
        for fx in range(3, 26):
            if fx in (3, 25):
                c.px(fx, fy, soi[1])
            elif fy == 10:
                c.px(fx, fy, yel[5] if fx < 19 else cha[6])  # crisp front top arris of cover
            elif (fx - 4) % 5 == 0:
                c.px(fx, fy, org[3])  # vertical pleat fold shadow
            elif (fx - 4) % 5 == 1:
                c.px(fx, fy, cha[7])  # pleat ridge highlight
            else:
                c.px(fx, fy, cha[6] if fy < 14 else org[3])
    # Scalloped jagged lower hem of oiled-paper skirt at y=16..17
    for fx in range(4, 25):
        hem_y = 17 if (fx % 4 in (1, 2)) else 16
        c.px(fx, hem_y, soi[1])
        if hem_y == 16:
            c.px(fx, 17, flw[3])  # shadow cast onto crate planks below hem

    # Tight dark hemp rope lashing cinching the oiled-paper cover around crate (y=13 & vertical cross-ropes)
    c.hline(3, 25, 13, soi[0])
    c.hline(4, 24, 12, cha[5])
    for rx in (9, 19):
        c.vline(rx, 4, 25, soi[1])
        c.vline(rx + 1, 5, 10, yel[4])

    # --- 3) Tied Golden Straw Rice/Goods Bale on Right Side of Pallet (x=28..44, y=10..24) ---
    draw_straw_bale_h(c, 29, 9, 15, 8, flip_end=True)
    draw_straw_bale_h(c, 30, 15, 15, 9, flip_end=True)

    # --- 4) Smaller Foreground Branded Cedar Tea/Lacquer Box Overlapping Front-Center (x=18..32, y=14..26) ---
    # Ambient shadow on pallet & adjacent bale
    c.hline(19, 33, 26, dwd[0])
    c.rect(18, 14, 32, 25, dwd[1])
    # 3/4 Top cedar lid (y=15..18)
    c.rect(19, 15, 31, 18, ced[5])
    c.hline(19, 29, 15, ced[6])
    c.hline(19, 31, 18, wod[3])
    # Front face of small crate (y=19..24) with black iron corner brackets & white/red shipping tag
    c.rect(19, 19, 31, 24, flw[3])
    c.hline(19, 31, 19, ced[4])
    for cx_b, cy_b in ((19, 19), (31, 19), (19, 24), (31, 24)):
        c.px(cx_b, cy_b, kur[1])
    # White paper shipping tag with red vermilion seal (x=23..27, y=20..23)
    c.rect(23, 20, 27, 23, whi[6])
    c.px(25, 21, kur[1])
    c.px(25, 22, red[3])
    # Crossed hemp twine tying small crate
    c.vline(21, 15, 24, yel[3])
    c.vline(29, 15, 24, yel[3])

    return c


# ---------------------------------------------------------------------------
# 8. se-w02-riv-net (3x2 = 48x32, Class A)
# 어부 투망·대나무 어망 통발 건조대
# Timber riverside drying rail draped with woven fishing nets and bamboo fish creels.
# ---------------------------------------------------------------------------
def make_riv_net() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    strw = R["straw"]
    tel = R["teal"]
    stl = R["steel"]
    soi = R["soil"]
    asp = R["asphalt"]

    # Ground contact shadow under A-frame trestle legs & resting bamboo trap
    c.hline(3, 12, 29, asp[0])
    c.hline(35, 45, 29, asp[0])
    c.hline(12, 34, 28, asp[1])
    c.rect(29, 28, 44, 30, asp[0])

    # --- 1) Rear Angled Trestle Brace Legs & Lower Horizontal Bamboo Stretcher ---
    c.line(7, 7, 11, 27, dwd[2])
    c.line(8, 7, 12, 27, wod[2])
    c.line(40, 7, 43, 27, dwd[1])
    # Lower horizontal bamboo stretcher rail (x=7..41, y=20..21)
    for x in range(7, 42):
        c.px(x, 20, dwd[2] if x % 6 == 0 else yel[3])
        c.px(x, 21, soi[1])

    # --- 2) Draped Woven Fishing Net & Cast-Net (Toami) Over Top Bar (x=10..32, y=6..27) ---
    # Two natural catenary net swags: broad left cast-net swag (x=10..23, down to y=26)
    # and gathered right net swag (x=23..32, down to y=22)
    for x in range(10, 33):
        if x <= 23:
            norm = (x - 16.5) / 7.0
            y_bot = int(round(26.0 - 4.0 * (norm * norm)))
        else:
            norm = (x - 27.5) / 5.0
            y_bot = int(round(22.0 - 3.5 * (norm * norm)))

        for y in range(7, y_bot + 1):
            if y <= 11:
                # Dense bundled net folds draped thickly over top drying pole
                if (x + y) % 3 == 0:
                    c.px(x, y, strw[4] if x < 24 else strw[3])
                elif (x - y) % 3 == 0:
                    c.px(x, y, tel[1])
                else:
                    c.px(x, y, strw[2])
            elif y == y_bot:
                # Lead sinker weights (iwa) strung every 2px along bottom hem of cast-net
                c.px(x, y, stl[4] if x % 2 == 0 else strw[1])
            else:
                # Open diamond-mesh twine pattern (leaves crisp transparent holes!)
                if (x + y) % 2 == 0:
                    # Subtle vertical fold pleat shading
                    fold_lit = ((x - 10) % 5 in (0, 1))
                    c.px(x, y, strw[3] if fold_lit else (tel[2] if y % 3 == 0 else strw[1]))
                elif y <= 14 and (x % 4 == 1):
                    # Overlapping back-layer mesh threads near upper fold
                    c.px(x, y, tel[1])

    # --- 3) Timber A-Frame Front Uprights & Heavy Top Bamboo/Cedar Drying Pole ---
    # Top horizontal drying beam extending across x=2..45, y=5..7
    for x in range(2, 46):
        c.px(x, 5, dwd[1])
        c.px(x, 6, ced[5] if x < 34 else ced[4])
        c.px(x, 7, wod[3])
        if x % 7 == 3:
            c.px(x, 6, wod[3])  # timber/bamboo node

    # Oval wooden/cork fishing-net floats (uki) strung along top net headline (x=11..31)
    for fx in (12, 16, 20, 25, 29):
        c.rect(fx, 6, fx + 1, 7, org[4])
        c.px(fx, 6, cha[7])

    # Front sturdy cedar posts on left (x=5..7, y=4..29) & right (x=38..40, y=4..28)
    for px0 in (5, 38):
        c.rect(px0, 4, px0 + 2, 28, dwd[1])
        c.vline(px0, 4, 28, ced[4])
        c.vline(px0 + 1, 4, 28, wod[3])
        c.hline(px0, px0 + 2, 4, ced[5])
        # Hemp rope X-lashing binding post & top pole (y=5..8)
        c.rect(px0, 5, px0 + 2, 7, yel[4])
        c.px(px0 + 1, 6, cha[6])
        c.px(px0 + 2, 7, soi[2])

    # Hanging conical woven bamboo fish creel (biku) suspended from right top bar (x=33..37, y=8..18)
    c.vline(35, 8, 9, soi[2])  # hanging cord
    for cy in range(10, 19):
        hw = 1 if cy < 12 else 2
        for cx in range(35 - hw, 35 + hw + 1):
            if cx == 35 - hw:
                c.px(cx, cy, yel[4])
            elif cx == 35 + hw:
                c.px(cx, cy, soi[2])
            elif cy % 2 == 0:
                c.px(cx, cy, cha[6])  # horizontal bamboo weave hoop
            else:
                c.px(cx, cy, yel[3])
    c.hline(34, 36, 10, dwd[1])  # dark open creel mouth

    # --- 4) Cylindrical Woven Bamboo Fish Trap (Uke / Do) Resting at Right Base (x=29..44, y=20..28) ---
    # 3/4 Tapered cylindrical bamboo eel/fish trap lying horizontally, dark inverted funnel mouth on left
    for tx in range(29, 44):
        t = (tx - 29) / 14.0
        # Slight taper toward tied tail on right (x=42..43)
        ry_top = 21 if t < 0.75 else 22
        ry_bot = 28 if t < 0.75 else 27
        is_hoop = (tx in (31, 35, 39, 42))
        for ty in range(ry_top, ry_bot + 1):
            if ty == ry_top:
                c.px(tx, ty, soi[2] if not is_hoop else cha[5])
            elif ty == ry_bot:
                c.px(tx, ty, dwd[1])
            elif is_hoop:
                c.px(tx, ty, yel[5] if ty < 25 else cha[5])  # raised rattan binding ring
            else:
                # Longitudinal bamboo splints lit from top
                if ty == ry_top + 1:
                    c.px(tx, ty, yel[4] if tx % 2 == 0 else cha[7])
                elif ty >= ry_bot - 1:
                    c.px(tx, ty, soi[2])
                else:
                    c.px(tx, ty, cha[6] if (tx + ty) % 2 == 0 else yel[3])

    # Dark recessed funnel entrance mouth on left end of bamboo trap (x=29..31, y=22..27)
    c.ellipse(30.0, 24.5, 1.3, 2.6, dwd[1])
    c.vline(30, 23, 26, dwd[0])
    c.px(29, 22, yel[4])
    # Tied straw/bamboo tail knot on right end (x=44, y=24..25)
    c.px(44, 24, yel[4])
    c.px(44, 25, soi[2])

    return c


# ---------------------------------------------------------------------------
# 9. se-w02-riv-wall (3x1 = 48x16, Class A)
# 운하 호안 석축 위 낡은 나무 난간
# Low weathered timber waterfront guard railing bolted along grey canal stone.
# ---------------------------------------------------------------------------
def make_riv_wall() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    stn = R["stone"]
    flg = R["flagstone"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    kur = R["kuro"]
    stl = R["steel"]
    mos = R["moss"]
    asp = R["asphalt"]

    # --- 1) Grey Canal Granite Coping Stone & Upper Seawall Course (x=0..47, y=9..15) ---
    # 3/4 Top cut-granite coping surface (y=9..11)
    c.hline(0, 47, 9, stn[2])       # rear edge of stone coping
    c.hline(0, 47, 10, stn[5])      # sunlit 3/4 stone top table
    c.hline(0, 47, 11, stn[6])      # bright front stone arris
    # Chiseled transverse block joints across coping stone
    for jx in (11, 24, 36):
        c.px(jx, 9, stn[0])
        c.px(jx, 10, stn[2])
        c.px(jx, 11, stn[3])

    # Front granite seawall upper ashlar face (y=12..14) + bottom shadow/waterline seam (y=15)
    for x in range(0, 48):
        if x in (11, 24, 36):
            c.vline(x, 12, 14, stn[0])
        else:
            c.px(x, 12, stn[3] if (x % 5 != 0) else flg[3])
            c.px(x, 13, stn[2] if ((x + 2) % 4 != 0) else flg[2])
            c.px(x, 14, flg[1])
        c.px(x, 15, asp[0])

    # Damp riverside moss patches clinging to granite seawall crevices
    for mx, my, mc in (
        (1, 13, mos[2]), (2, 14, mos[1]), (10, 13, mos[2]), (12, 14, mos[1]),
        (23, 14, mos[2]), (25, 13, mos[2]), (35, 14, mos[1]), (45, 13, mos[2]), (46, 14, mos[1]),
    ):
        c.px(mx, my, mc)

    # --- 2) Low Weathered Timber Guard Railing & Iron Anchor Brackets (x=0..47, y=1..11) ---
    # Upper horizontal timber rail (y=3..5) & lower horizontal rail (y=7..8)
    # Note y=6 remains transparent between rails so canal water/ground tiles show cleanly through!
    for x in range(0, 48):
        # Upper rail: 3/4 top plane (y=3), weathered front face (y=4), dark bottom edge (y=5)
        c.px(x, 3, ced[5] if (x % 7 != 0) else ced[4])
        c.px(x, 4, flw[3] if (x % 4 != 0) else wod[3])
        c.px(x, 5, dwd[1])
        # Lower rail (y=7..8)
        c.px(x, 7, ced[4] if (x % 6 != 0) else wod[4])
        c.px(x, 8, dwd[2])

    # Four sturdy square weathered cedar stanchion posts bolted onto stone coping
    post_xs = [3, 16, 29, 42]
    for px0 in post_xs:
        # Post shaft (4px wide: px0..px0+3, y=1..10)
        c.rect(px0, 1, px0 + 3, 10, dwd[1])
        # 3/4 Chamfered square post cap top (y=1..2)
        c.hline(px0, px0 + 3, 1, ced[6] if px0 < 32 else ced[5])
        c.hline(px0, px0 + 2, 2, ced[4])
        # Weathered vertical post grain (y=2..9)
        c.vline(px0, 2, 9, ced[4])
        c.vline(px0 + 1, 2, 9, flw[3])
        c.vline(px0 + 2, 2, 9, wod[3])
        c.vline(px0 + 3, 2, 9, dwd[1])
        # Through-bolt iron washer plates where upper & lower rails join post
        c.px(px0 + 1, 4, kur[1])
        c.px(px0 + 2, 4, stl[4])
        c.px(px0 + 1, 7, stl[3])
        # Heavy forged black-iron base shoe & anchor bolts into granite coping (y=9..11)
        c.hline(px0 - 1, px0 + 4, 10, kur[1])
        c.px(px0 - 1, 10, stl[4])
        c.px(px0 + 4, 10, kur[2])
        c.hline(px0, px0 + 3, 9, kur[2])
        c.px(px0 + 1, 9, stl[4])
        # Small cast shadow on stone coping to right of post
        if px0 + 5 < 48:
            c.px(px0 + 4, 11, stn[3])
            c.px(px0 + 5, 10, stn[3])

    return c


# ---------------------------------------------------------------------------
# 10. se-w02-riv-reed (3x2 = 48x32, Class B)
# 강변 물가 갈대·붓꽃·젖은 강돌 군락(바닥)
# Cluster of lush green riverbank reeds, purple iris blooms, and wet smooth stones.
# ---------------------------------------------------------------------------
def make_riv_reed() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    lwn = R["lawn"]
    mos = R["moss"]
    stn = R["stone"]
    kaw = R["kawara"]
    gls = R["glass"]
    nav = R["navy"]
    pnk = R["pink"]
    yel = R["yellow"]
    org = R["orange"]
    cha = R["cha"]
    soi = R["soil"]

    # --- 1) Organic Cluster of Damp Mossy Earth & Wet Waterline Shadow (y=20..30) ---
    base_blobs = [
        (13.0, 25.0, 9.5, 4.0),
        (25.0, 24.5, 9.0, 4.2),
        (36.5, 23.5, 8.0, 4.0),
    ]
    for cx_b, cy_b, rx_b, ry_b in base_blobs:
        c.ellipse(cx_b, cy_b + 1.0, rx_b, ry_b, gls[0])
        c.ellipse(cx_b, cy_b, rx_b - 0.8, ry_b - 0.6, fol[0])

    # Subtle glistening wet water-edge ripples around stone bases
    for wx, wy, wc in (
        (5, 27, gls[3]), (6, 27, gls[5]), (19, 29, gls[4]), (20, 29, gls[5]),
        (31, 29, gls[3]), (42, 26, gls[4]), (43, 26, gls[5]),
    ):
        c.px(wx, wy, wc)

    # --- 2) Lush Clustered Riverbank Reeds (Ashi) & Arching Iris Sword-Leaves (y=2..26) ---
    def draw_blade(pts: list[tuple[int, int]], cols: tuple[tuple[int, int, int, int], ...]) -> None:
        n = len(pts)
        for idx, (bx, by) in enumerate(pts):
            t = idx / max(1, n - 1)
            ci = min(len(cols) - 1, int(t * len(cols)))
            c.px(bx, by, cols[ci])

    # Deep background reed blades for dense multi-layered volume
    bg_blades = [
        [(8, 23), (8, 20), (7, 17), (7, 14), (6, 11), (5, 9)],
        [(11, 23), (11, 19), (10, 15), (10, 11), (9, 8)],
        [(15, 22), (15, 18), (15, 14), (15, 10), (15, 7)],
        [(18, 23), (18, 19), (19, 15), (20, 12), (21, 9)],
        [(23, 23), (23, 19), (22, 15), (22, 11), (21, 8)],
        [(27, 23), (27, 19), (28, 15), (29, 12), (30, 9)],
        [(31, 22), (31, 18), (31, 14), (30, 10), (29, 7)],
        [(35, 22), (36, 18), (36, 14), (37, 10), (38, 7)],
        [(39, 21), (39, 17), (40, 13), (40, 9)],
        [(41, 22), (42, 19), (43, 16), (44, 14)],
    ]
    for bpts in bg_blades:
        for i in range(len(bpts) - 1):
            c.line(bpts[i][0], bpts[i][1], bpts[i + 1][0], bpts[i + 1][1], fol[1] if i < 2 else fol[2])

    # Foreground crisp sunlit emerald & jade sword-leaves arching gracefully left & right
    fg_blades = [
        ([(7, 24), (6, 21), (5, 18), (4, 15), (3, 13)], (fol[1], fol[3], grn[3], grn[4])),
        ([(9, 24), (9, 20), (8, 16), (7, 12), (6, 8)], (fol[1], grn[2], grn[3], grn[5])),
        ([(12, 23), (13, 19), (13, 15), (14, 11), (14, 7)], (fol[1], fol[3], grn[3], lwn[5])),
        ([(16, 23), (17, 19), (18, 16), (19, 13)], (fol[1], grn[2], fol[4], grn[4])),
        ([(20, 24), (20, 20), (20, 16), (19, 11), (18, 7)], (fol[1], grn[2], grn[3], grn[5])),
        ([(22, 24), (23, 20), (24, 17), (26, 14)], (fol[1], fol[3], grn[3], fol[5])),
        ([(25, 24), (25, 20), (25, 16), (25, 12), (24, 8)], (fol[1], grn[2], grn[3], grn[4])),
        ([(29, 23), (30, 19), (31, 16), (33, 13)], (fol[1], fol[2], grn[3], grn[4])),
        ([(33, 23), (33, 19), (33, 15), (34, 11), (34, 7)], (fol[1], grn[2], fol[4], grn[5])),
        ([(37, 22), (38, 18), (39, 15), (41, 12), (43, 10)], (fol[1], fol[2], mid[4], grn[4])),
    ]
    for bpts, col_ramp in fg_blades:
        expanded: list[tuple[int, int]] = []
        for i in range(len(bpts) - 1):
            x0, y0 = bpts[i]
            x1, y1 = bpts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps):
                expanded.append((round(x0 + (x1 - x0) * s / steps), round(y0 + (y1 - y0) * s / steps)))
        expanded.append(bpts[-1])
        draw_blade(expanded, col_ramp)

    # Two Feathery Golden-Tan River Reed Plumes / Cattails (x=14..16, y=2..7 and x=39..41, y=3..8)
    for rx, ry in ((15, 2), (40, 3)):
        c.vline(rx, ry + 1, ry + 5, soi[2])
        c.px(rx, ry, yel[5])
        c.px(rx - 1, ry + 1, yel[4])
        c.px(rx, ry + 1, cha[7])
        c.px(rx - 1, ry + 2, cha[7])
        c.px(rx + 1, ry + 2, cha[5])
        c.px(rx - 1, ry + 3, yel[4])
        c.px(rx + 1, ry + 3, cha[6])
        c.px(rx, ry + 4, cha[5])

    # --- 3) Four Vibrant Edo Purple-Indigo Water Iris Blooms (Kakitsubata / Ayame) ---
    def draw_iris(cx: int, cy: int, bright: bool = True) -> None:
        # Upright inner standard petals
        c.px(cx, cy - 2, nav[5] if bright else nav[4])
        c.px(cx - 1, cy - 1, pnk[3] if bright else nav[4])
        c.px(cx, cy - 1, nav[4])
        c.px(cx + 1, cy - 1, nav[3])
        # Three drooping outer fall petals (left, center, right) + golden-yellow nectar signal heart!
        c.px(cx - 2, cy, nav[4] if bright else nav[3])
        c.px(cx - 2, cy + 1, nav[2])
        c.px(cx - 1, cy, nav[5])
        c.px(cx, cy, yel[5])        # iconic golden iris signal streak
        c.px(cx + 1, cy, nav[3])
        c.px(cx + 2, cy, nav[3])
        c.px(cx + 2, cy + 1, nav[1])
        c.px(cx, cy + 1, pnk[2] if bright else nav[3])
        c.px(cx, cy + 2, nav[2])

    draw_iris(10, 11, bright=True)
    draw_iris(20, 8, bright=True)
    draw_iris(26, 13, bright=False)
    draw_iris(34, 9, bright=True)
    # One unopened purple iris bud at (16, 13)
    c.px(16, 12, pnk[3])
    c.px(16, 13, nav[3])
    c.px(16, 14, grn[3])

    # --- 4) Wet Smooth Rounded River Stones & Mossy Cobbles Along Foreground Water's Edge ---
    def draw_wet_stone(cx: float, cy: float, rx: float, ry: float, mossy: bool = False) -> None:
        x_min, x_max = int(cx - rx - 1), int(cx + rx + 1)
        y_min, y_max = int(cy - ry - 1), int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if d2 > 0.76:
                        c.px(x, y, stn[0] if dy > 0 else stn[1])
                    elif dy < -0.35 and dx < 0.25:
                        # Glistening wet top-left specular highlight on smooth river cobble
                        c.px(x, y, stn[6] if (dx < -0.1 and dy < -0.5) else stn[5])
                    elif mossy and dx > -0.1 and -0.2 <= dy <= 0.35:
                        c.px(x, y, mos[3] if dy < 0.1 else mos[2])
                    elif dy < 0.2:
                        c.px(x, y, kaw[4] if (x + y) % 2 == 0 else stn[3])
                    else:
                        c.px(x, y, stn[1] if dy > 0.55 else kaw[2])

    # Asymmetric natural grouping of smooth wet river boulders & pebbles
    draw_wet_stone(12.5, 25.0, 5.2, 3.2, mossy=True)    # left medium river boulder
    draw_wet_stone(7.5, 26.2, 2.6, 1.8, mossy=False)    # far-left wet pebble
    draw_wet_stone(21.5, 26.5, 3.6, 2.3, mossy=False)   # center-left smooth cobble
    draw_wet_stone(31.5, 25.5, 5.6, 3.4, mossy=True)    # right-center larger wet boulder
    draw_wet_stone(39.5, 23.5, 4.0, 2.6, mossy=False)   # far-right upper river stone
    draw_wet_stone(36.5, 27.2, 2.5, 1.7, mossy=False)   # front-right wet pebble

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w02-riv-boat", 5, 3, "Class A", make_riv_boat),
    ("se-w02-riv-barg", 4, 2, "Class A", make_riv_barg),
    ("se-w02-riv-brdg", 4, 2, "Class A", make_riv_brdg),
    ("se-w02-riv-pier", 4, 2, "Class A", make_riv_pier),
    ("se-w02-riv-will", 4, 4, "Class B", make_riv_will),
    ("se-w02-riv-lnt", 2, 4, "Class A", make_riv_lnt),
    ("se-w02-riv-crgo", 3, 2, "Class A", make_riv_crgo),
    ("se-w02-riv-net", 3, 2, "Class A", make_riv_net),
    ("se-w02-riv-wall", 3, 1, "Class A", make_riv_wall),
    ("se-w02-riv-reed", 3, 2, "Class B", make_riv_reed),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 360, 348
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se02_jokamachi_inn_market - Batch se02_b08 Edo Canal, Bridge, Boats & Wharf (4x QA + 1x | sengoku-edo.json)",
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
        stage_y = y0 + 12 + (262 - sp4.height) // 2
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

        short_id = item_id.replace("se-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 42), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 24), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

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
