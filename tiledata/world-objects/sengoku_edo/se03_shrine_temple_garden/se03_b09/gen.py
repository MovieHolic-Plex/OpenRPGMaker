#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se03_b09.

World: sengoku_edo / Category: se03_shrine_temple_garden / Batch: se03_b09
Title: 다원·서예 공방·기모노 염색장·종이 공방 (10)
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
for _p in (OBJGEN_ROOT, OBJGEN_ROOT / "src"):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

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
# 1. se-w03-crf-dye (3x2 = 48x32, Class A)
# 쪽빛(아이조메) 염색 대형 옹기 염색통 2구
# Deep sunken indigo-dyeing vats brimming with rich dark-blue dye beside bamboo dip poles.
# ---------------------------------------------------------------------------
def make_crf_dye() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flr = R["floorwood"]
    cha = R["cha"]
    stn = R["stone"]
    flg = R["flagstone"]
    nav = R["navy"]
    blu = R["blue"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    mid = R["midori"]
    asp = R["asphalt"]

    # Ground contact shadow beneath sunken dye-hearth surround
    c.rect(3, 28, 44, 29, asp[0])
    c.hline(5, 42, 30, asp[1])

    # --- 1) Sunken Aizome Hearth Timber Deck & Cut-Stone Plinth (x=2..45, y=4..28) ---
    c.rect(2, 4, 45, 28, dwd[0])
    c.px(2, 4, None)
    c.px(45, 4, None)
    c.px(2, 28, None)
    c.px(45, 28, None)

    # 3/4 Top damp hinoki plank surround (x=3..44, y=5..22)
    for y in range(5, 23):
        if y in (9, 14, 19):
            c.hline(3, 44, y, wod[1])
        else:
            for x in range(3, 45):
                base = ced[3] if (x + y * 3) % 7 != 0 else flr[3]
                if y == 5 or x == 3:
                    base = ced[4]
                elif x > 39 or y == 22:
                    base = wod[3]
                c.px(x, y, base)

    # Authentic soaked indigo dye splashes & drips on the wooden deck
    indigo_stains = [
        (5, 16, nav[2]), (6, 16, blu[1]), (6, 17, nav[1]), (19, 20, nav[2]),
        (20, 20, blu[2]), (21, 21, nav[1]), (23, 8, nav[2]), (24, 9, nav[1]),
        (27, 20, blu[2]), (28, 20, nav[1]), (28, 21, nav[2]), (41, 18, nav[2]),
        (42, 19, nav[1]), (39, 21, blu[1]), (11, 21, nav[1]),
    ]
    for sx, sy, sc in indigo_stains:
        c.px(sx, sy, sc)

    # Front 3/4 timber sill & cut-granite masonry kerb (y=23..27)
    c.hline(3, 44, 23, ced[4])
    c.hline(3, 44, 24, wod[2])
    c.rect(3, 25, 44, 27, flg[1])
    for bx0, bx1 in ((4, 13), (15, 23), (25, 33), (35, 43)):
        c.rect(bx0, 25, bx1, 27, stn[2])
        c.hline(bx0, bx1 - 1, 25, stn[4])
        c.vline(bx0, 25, 26, stn[3])
        c.px(bx1, 27, flg[0])
    # Damp indigo stains trickling down front stone seam
    c.vline(31, 23, 26, nav[1])
    c.px(32, 24, nav[2])

    # --- 2) Twin Sunken Earthenware Aigame Indigo Dye Vats (cx=14.5 & cx=33.5, cy=13.8) ---
    def draw_aigame(cx: float, cy: float) -> None:
        # Contact groove in timber deck
        c.ellipse(cx, cy + 0.8, 9.0, 7.2, dwd[0])
        # Front projecting glazed earthenware collar thickness (3/4 rim relief)
        c.ellipse(cx, cy + 0.5, 8.4, 6.6, cha[1])
        # Rolled dark iron-brown ceramic lip
        for y in range(int(cy - 7), int(cy + 8)):
            for x in range(int(cx - 9), int(cx + 10)):
                dx = (x - cx) / 8.3
                dy = (y - cy) / 6.4
                d2 = dx * dx + dy * dy
                if 0.62 <= d2 <= 1.0:
                    ang = dx + dy
                    if ang < -0.55:
                        col = cha[5] if d2 < 0.85 else cha[4]
                    elif ang < 0.15:
                        col = cha[3]
                    elif ang < 0.75:
                        col = cha[2]
                    else:
                        col = dwd[1]
                    c.px(x, y, col)

        # Inner earthen wall visible along north inside lip (3/4 depth down into vat)
        for y in range(int(cy - 5), int(cy + 5)):
            for x in range(int(cx - 7), int(cx + 8)):
                dx = (x - cx) / 6.6
                dy = (y - cy) / 5.0
                if dx * dx + dy * dy <= 1.0:
                    # Deep sukumo indigo bath shifted slightly south of rim top
                    ldy = (y - (cy + 0.9)) / 4.3
                    if dx * dx + ldy * ldy > 1.0:
                        # Exposed north inner ceramic wall of sunken jar
                        c.px(x, y, dwd[1] if dx > 0 else cha[2])
                    else:
                        # Rich fermented midnight-indigo liquid
                        r2 = dx * dx + ldy * ldy
                        if r2 > 0.72:
                            c.px(x, y, nav[0])
                        elif r2 > 0.35:
                            c.px(x, y, nav[1] if (x + y) % 3 != 0 else blu[1])
                        else:
                            c.px(x, y, nav[2] if dx < 0.2 else nav[1])

    draw_aigame(14.5, 13.5)
    draw_aigame(33.5, 13.5)

    # --- 3) Left Vat Details: Fermented "Ai-no-hana" Foam Cluster & Stirring Paddle ---
    # Organic multi-lobed ai-no-hana (indigo flower) froth floating in center of Vat 1
    foam_pts = [
        (13, 13, blu[3]), (14, 13, cwh[4]), (15, 13, blu[5]), (16, 13, blu[3]),
        (12, 14, blu[2]), (13, 14, blu[5]), (14, 14, cwh[5]), (15, 14, cwh[4]), (16, 14, blu[4]),
        (13, 15, blu[3]), (14, 15, blu[4]), (15, 15, blu[3]), (17, 15, blu[2]),
        (11, 15, blu[2]), (16, 16, nav[3]),
    ]
    for fx, fy, fc in foam_pts:
        c.px(fx, fy, fc)

    # Wooden stirring paddle (kaki-bou) emerging from Vat 1 toward upper-left (x=5..12, y=2..13)
    c.line(5, 2, 11, 12, dwd[1])
    c.line(6, 2, 12, 12, ced[5])
    c.px(5, 2, ced[6])
    # Submerged blue-stained tip inside vat
    c.px(11, 12, blu[3])
    c.px(12, 13, nav[3])

    # --- 4) Right Vat Details: Seasoned Bamboo Dip Pole & Dripping Dyed Silk Skein ---
    # Bamboo dip pole resting horizontally across Vat 2 rim (x=23..45, y=10..11)
    c.hline(23, 45, 10, yel[4])
    c.hline(23, 45, 11, mid[3])
    c.px(23, 10, yel[5])
    c.px(45, 11, mid[1])
    for nx in (26, 32, 39, 44):
        c.px(nx, 10, cha[4])
        c.px(nx, 11, dwd[2])

    # Folded skein of freshly dipped indigo cloth draped over the bamboo pole (x=31..37, y=9..17)
    for sx in range(31, 38):
        fold = (sx - 31) % 2 == 0
        c.px(sx, 9, blu[4] if fold else blu[3])     # sunlit wet crest over pole
        c.px(sx, 10, blu[5] if sx in (32, 35) else blu[3])
        for sy in range(11, 17):
            if sy == 16 and sx in (31, 37):
                continue
            shade = blu[3] if (fold and sy < 14) else (nav[3] if fold else nav[1])
            if sy >= 15:
                shade = nav[2] if fold else nav[0]
            c.px(sx, sy, shade)
    # Glistening dye droplets & concentric surface ripple in Vat 2
    c.px(33, 17, blu[4])
    c.px(35, 17, blu[5])
    for rx, ry in ((30, 16), (38, 16), (32, 18), (36, 18)):
        c.px(rx, ry, blu[2])

    # Second spare bamboo dip-pole resting along rear deck edge (x=17..42, y=5..6)
    c.hline(17, 42, 5, yel[4])
    c.hline(17, 42, 6, mid[2])
    for nx in (21, 28, 35, 41):
        c.px(nx, 5, cha[4])

    # Small wooden dye ladle (hishaku) resting on front-left corner of deck (x=4..10, y=19..22)
    c.rect(4, 19, 6, 21, ced[4])
    c.px(5, 20, nav[2])  # indigo residue inside cup
    c.line(7, 20, 10, 22, ced[5])

    return c


# ---------------------------------------------------------------------------
# 2. se-w03-crf-hang (4x3 = 64x48, Class A)
# 염색한 남색·주홍 기모노 천 높은 건조 틀
# Tall timber dye-yard rack draped with long flowing bolts of freshly dyed indigo and red silk.
# ---------------------------------------------------------------------------
def make_crf_hang() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stn = R["stone"]
    flg = R["flagstone"]
    stl = R["steel"]
    gls = R["glass"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    tel = R["teal"]
    mid = R["midori"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow & damp yard drip-stones
    c.rect(4, 44, 59, 45, asp[0])
    c.hline(7, 56, 46, asp[1])

    # Flagstone drip-slabs under hanging fabrics (x=10..53, y=41..44)
    for fx0, fx1 in ((11, 23), (25, 38), (40, 52)):
        c.rect(fx0, 41, fx1, 44, flg[1])
        c.rect(fx0 + 1, 41, fx1 - 1, 43, flg[3])
        c.hline(fx0 + 1, fx1 - 2, 41, stn[4])
    # Fresh indigo & vermilion dye drips on flagstones
    for dx, dy, dc in (
        (14, 42, nav[1]), (15, 43, nav[2]), (17, 42, blu[1]),
        (27, 42, red[1]), (28, 42, mapl[1]), (35, 42, nav[1]),
        (36, 43, blu[2]), (47, 42, tel[1]),
    ):
        c.px(dx, dy, dc)

    # --- 1) Rear Timber Uprights & Rear Upper Drying Beam (y=3..41) ---
    for rx0 in (4, 55):
        # Granite base stone
        c.rect(rx0 - 1, 39, rx0 + 3, 42, stn[1])
        c.hline(rx0, rx0 + 2, 39, stn[4])
        # Rear timber post
        c.rect(rx0, 3, rx0 + 2, 39, dwd[1])
        c.vline(rx0, 3, 39, wod[4])
        c.vline(rx0 + 1, 3, 39, wod[3])

    # Rear upper cedar drying crossbar (x=2..61, y=4..6)
    c.hline(2, 61, 4, ced[5])
    c.hline(2, 61, 5, ced[3])
    c.hline(2, 61, 6, dwd[1])

    # --- 2) Rear-Rail Draped Silk Bolts (Bolt 2: Vermilion Yuzen, Bolt 4: Jade Edo-komon) ---
    def draw_bolt(
        x0: int,
        w: int,
        y_bar: int,
        y_hem: int,
        kind: str,
    ) -> None:
        # Rear backing flap peeking 2px to the right/bottom for 3D loop volume
        for y in range(y_bar + 3, y_hem - 2):
            sway = 1 if (y - y_bar) > 16 and ((y - y_bar) // 7) % 2 == 1 else 0
            bx = x0 + w + sway
            if kind == "indigo":
                c.px(bx, y, nav[0])
            elif kind == "red":
                c.px(bx, y, mapl[0])
            elif kind == "ombre":
                c.px(bx, y, nav[0] if y > 24 else blu[1])
            else:
                c.px(bx, y, tel[0])

        # Main front flowing bolt of tanmono kimono silk
        for y in range(y_bar, y_hem + 1):
            rel = y - y_bar
            sway = 1 if (rel >= 15 and ((rel - 15) // 8) % 2 == 0) else 0
            for dx in range(w):
                x = x0 + dx + sway
                # Vertical pleat fold lighting: crests at dx in (1, 4, 7), troughs at dx in (3, 6)
                is_edge = (dx == 0 or dx == w - 1)
                is_crest = dx in (1, 4, 7)
                is_trough = dx in (3, 6)

                if kind == "red":
                    if rel == 0:
                        col = aka[6] if not is_edge else red[3]
                    elif rel == 1:
                        col = red[4] if is_crest else red[3]
                    elif is_edge:
                        col = mapl[0] if dx == w - 1 else red[1]
                    else:
                        col = red[4] if is_crest else (mapl[1] if is_trough else red[2])
                        # Golden wave & cream sakura yuzen border on lower half (rel >= 18)
                        if rel >= 20 and ((dx + rel) % 5 == 0):
                            col = cha[7] if is_crest else org[4]
                        elif rel in (17, 25, 29) and dx in (2, 5):
                            col = crm[6]
                        elif rel in (18, 26) and dx in (3, 5):
                            col = aka[6]

                elif kind == "teal":
                    if rel == 0:
                        col = tel[5] if not is_edge else tel[3]
                    elif rel == 1:
                        col = tel[4] if is_crest else tel[3]
                    elif is_edge:
                        col = tel[0] if dx == w - 1 else tel[1]
                    else:
                        col = tel[4] if is_crest else (tel[1] if is_trough else tel[2])
                        # Fine Edo-komon stencil dots & woven golden band near hem
                        if y_hem - 6 <= y <= y_hem - 4:
                            col = cha[7] if (dx + y) % 2 == 0 else org[4]
                        elif (dx * 2 + rel) % 6 == 0 and not is_trough:
                            col = tel[5]

                elif kind == "indigo":
                    if rel == 0:
                        col = blu[4] if not is_edge else blu[2]
                    elif rel == 1:
                        col = blu[3] if is_crest else nav[3]
                    elif is_edge:
                        col = nav[0] if dx == w - 1 else nav[1]
                    else:
                        col = nav[3] if is_crest else (nav[0] if is_trough else nav[1])
                        if is_crest and rel < 10:
                            col = blu[2]
                        # Crisp white kanoko-shibori tie-dye diamond stars
                        if (rel % 7 == 3 and dx in (2, 6)) or (rel % 7 == 0 and dx == 4):
                            col = whi[6]
                        elif (rel % 7 in (2, 4) and dx in (2, 6)) or (rel % 7 == 3 and dx in (1, 3, 5, 7)):
                            col = blu[4] if not is_trough else blu[3]

                else:  # "ombre" bokashi sky-to-midnight indigo
                    t = rel / max(1, y_hem - y_bar)
                    if is_edge:
                        col = blu[2] if t < 0.35 else (nav[2] if t < 0.7 else nav[0])
                    elif t < 0.18:
                        col = whi[6] if is_crest else (cwh[4] if not is_trough else blu[4])
                    elif t < 0.42:
                        col = blu[5] if is_crest else (blu[3] if not is_trough else blu[2])
                    elif t < 0.68:
                        col = blu[3] if is_crest else (nav[3] if not is_trough else nav[2])
                    else:
                        col = nav[2] if is_crest else (nav[1] if not is_trough else nav[0])
                    # Delicate white chidori / dewdrop resist flecks
                    if rel in (14, 21, 27) and dx in (2, 5):
                        col = whi[6]

                c.px(x, y, col)

        # Weighted bamboo shinshi stretcher rod clipped to bottom hem
        hem_sway = 1 if ((y_hem - y_bar) >= 15 and (((y_hem - y_bar) - 15) // 8) % 2 == 0) else 0
        c.hline(x0 + hem_sway, x0 + w - 1 + hem_sway, y_hem, yel[4])
        c.px(x0 - 1 + hem_sway, y_hem, cha[5])
        c.px(x0 + w + hem_sway, y_hem, cha[4])

    # Rear-pole bolts (hung from y=4)
    draw_bolt(22, 9, 4, 37, "red")
    draw_bolt(43, 9, 4, 37, "teal")

    # --- 3) 3/4 Side Tie-Beams, Front Uprights & Front Lower Bamboo Pole (y=7..45) ---
    # 3/4 diagonal side cross-arms connecting rear post (y=5) to front post (y=9)
    c.line(5, 5, 8, 9, ced[5])
    c.line(6, 6, 8, 10, wod[2])
    c.line(56, 5, 58, 9, ced[4])
    c.line(57, 6, 58, 10, dwd[1])

    # Front lower bamboo drying pole (x=3..60, y=8..10) — sits IN FRONT of rear bolts!
    c.hline(3, 60, 8, yel[5])
    c.hline(3, 60, 9, mid[4])
    c.hline(3, 60, 10, mid[1])
    for nx in range(10, 58, 8):
        c.vline(nx, 8, 10, cha[4])

    # Front-pole bolts draped over front bar (hung from y=8, overlapping in front!)
    draw_bolt(11, 9, 8, 40, "indigo")
    draw_bolt(32, 9, 8, 40, "ombre")

    # Front left & right sturdy timber posts (x=7..9 and x=57..59, y=7..44)
    for side, fx0 in (("L", 7), ("R", 57)):
        # Carved granite foundation block (tsuka-ishi)
        c.rect(fx0 - 1, 41, fx0 + 3, 45, stn[1])
        c.rect(fx0, 41, fx0 + 2, 43, stn[3])
        c.hline(fx0 - 1, fx0 + 2, 41, stn[5])
        # Front vertical cedar post
        c.rect(fx0, 7, fx0 + 2, 41, dwd[1])
        c.vline(fx0, 7, 41, ced[5] if side == "L" else ced[4])
        c.vline(fx0 + 1, 7, 41, ced[3] if side == "L" else wod[3])
        c.hline(fx0, fx0 + 2, 7, ced[6])  # 3/4 post cap top plane
        # Hemp rope lashing at front crossbar intersection (y=8..10)
        c.rect(fx0, 8, fx0 + 2, 10, yel[3])
        c.hline(fx0, fx0 + 2, 8, yel[5])
        c.px(fx0 + 1, 9, cha[4])

    # Lower 3/4 side diagonal knee braces connecting rear & front posts
    c.line(5, 36, 7, 39, wod[3])
    c.line(56, 36, 57, 39, wod[2])

    # --- 4) Coopered Cedar Rinse Tub (Oke) at Front-Right Foot (x=47..55, y=37..45) ---
    c.ellipse(51.0, 44.0, 4.2, 1.8, dwd[0])
    c.rect(47, 39, 55, 44, dwd[1])
    for tx in range(48, 55):
        sh = ced[5] if tx <= 50 else (ced[3] if tx <= 52 else wod[2])
        c.vline(tx, 39, 44, sh)
    # Braided iron/bamboo hoops
    c.hline(47, 55, 41, stl[2])
    c.hline(48, 54, 43, stl[2])
    # Top 3/4 rim & indigo-tinted rinse water
    c.ellipse(51.0, 38.5, 4.2, 2.0, ced[5])
    c.ellipse(51.0, 38.7, 3.1, 1.3, gls[3])
    c.px(50, 38, gls[5])

    return c


# ---------------------------------------------------------------------------
# 3. se-w03-crf-loom (4x3 = 64x48, Class A)
# 비단 직조 전통 목재 베틀(하타오리기)
# Intricate wooden Edo silk-weaving handloom strung with crimson and gold warp threads.
# ---------------------------------------------------------------------------
def make_crf_loom() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flr = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    strw = R["straw"]
    stl = R["steel"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    nav = R["navy"]
    blu = R["blue"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath loom frame & weaver's bench
    c.rect(6, 42, 57, 44, asp[0])
    c.rect(16, 45, 48, 46, asp[1])

    # --- 1) Rear Base Timber Frame, Rear Posts & Massive Warp Beam (Chikiri) ---
    # Side floor runner beams receding in 3/4 (left x=8..13, right x=50..55, y=31..42)
    c.line(8, 32, 12, 42, dwd[1])
    c.line(9, 32, 13, 42, ced[4])
    c.line(50, 32, 54, 42, dwd[1])
    c.line(51, 32, 55, 42, wod[3])
    # Rear lower cross-stretcher (x=9..51, y=31..32)
    c.hline(9, 51, 31, wod[3])
    c.hline(9, 51, 32, dwd[1])

    # Rear corner posts (left x=8..10, right x=49..51, y=4..33)
    for rx0 in (8, 49):
        c.rect(rx0, 4, rx0 + 2, 33, dwd[1])
        c.vline(rx0, 4, 33, wod[4])
        c.vline(rx0 + 1, 4, 33, wod[3])
        c.hline(rx0, rx0 + 2, 4, ced[5])

    # Rear cylindrical Chikiri warp roller wound with crimson & gold silk (x=10..49, y=15..20)
    c.rect(10, 15, 49, 20, dwd[0])
    # Wooden end-flange wheels on warp beam
    for wx in (11, 12, 47, 48):
        c.vline(wx, 14, 21, ced[4] if wx in (11, 47) else dwd[2])
    for wy in range(16, 20):
        for wx in range(13, 47):
            band = (wx // 4) % 3
            if band == 0:
                col = red[4] if wy == 16 else (red[3] if wy == 17 else mapl[1])
            elif band == 1:
                col = yel[5] if wy == 16 else (cha[7] if wy == 17 else org[3])
            else:
                col = aka[5] if wy == 16 else (red[2] if wy == 17 else red[0])
            c.px(wx, wy, col)

    # --- 2) Foot Treadles (Fumigi) Under the Loom (x=24..39, y=35..42) ---
    for tx0 in (25, 30, 35):
        c.rect(tx0, 35, tx0 + 2, 41, dwd[1])
        c.vline(tx0, 35, 40, yel[4])
        c.vline(tx0 + 1, 35, 40, cha[5])
        c.hline(tx0, tx0 + 2, 41, dwd[0])
        # Hemp tie-down cords going up to harnesses
        c.vline(tx0 + 1, 29, 34, strw[3])

    # --- 3) 3/4 Sloping Taut Silk Warp Sheet & Newly Woven Kinran Brocade (x=14..49, y=18..34) ---
    # Upper-rear taut individual warp threads (y=18..24) converging slightly from warp beam to reed
    for y in range(18, 25):
        for x in range(14, 50):
            if x == 14 or x == 49:
                c.px(x, y, mapl[0])
                continue
            grp = (x - 14) % 6
            if grp in (0, 1):
                col = red[4] if (x + y) % 2 == 0 else red[2]
            elif grp == 2:
                col = cha[7] if y % 2 == 0 else org[4]
            elif grp in (3, 4):
                col = red[3] if (x + y) % 2 == 0 else mapl[2]
            else:
                col = yel[5] if y % 2 == 1 else cha[6]
            c.px(x, y, col)

    # --- 4) Overhead Castle Frame, Pulley Rollers & Twin Heddle Harnesses (Soukou) ---
    # Rear overhead beam (x=8..51, y=4..6)
    c.hline(8, 51, 4, ced[5])
    c.hline(8, 51, 5, wod[3])
    c.hline(8, 51, 6, dwd[1])
    # Side castle rails stepping forward in 3/4 (y=4..10)
    for dy, sx in enumerate(range(9, 13)):
        c.hline(sx, sx + 2, 5 + dy, ced[5])
        c.hline(49 + (sx - 9), 51 + (sx - 9), 5 + dy, ced[4])

    # Bamboo pulley levers & hemp cords suspending heddles (y=6..15)
    for px0 in (20, 41):
        c.rect(px0, 7, px0 + 3, 9, yel[4])
        c.px(px0 + 1, 8, dwd[2])
        c.vline(px0, 9, 15, strw[4])
        c.vline(px0 + 3, 9, 17, strw[3])

    # Rear & front heddle frames (soukou, y=14..22)
    c.hline(14, 49, 14, ced[4])
    c.hline(14, 49, 15, wod[2])
    for hx in range(15, 49, 2):
        c.vline(hx, 16, 20, strw[4] if hx % 4 == 1 else strw[2])
    c.hline(14, 49, 17, yel[4])  # front heddle shaft bar

    # Swinging Wooden Reed Beater (Osa, x=13..50, y=23..26) suspended from side swords
    c.vline(13, 11, 25, wod[3])
    c.vline(50, 11, 25, wod[2])
    c.hline(13, 50, 23, ced[6])   # sunlit top cap of reed batten
    c.hline(13, 50, 24, ced[3])
    for rx in range(14, 50):
        c.px(rx, 25, stl[4] if rx % 2 == 0 else dwd[2])  # fine bamboo/metal reed teeth
    c.hline(13, 50, 26, wod[2])

    # --- 5) Newly Woven Crimson-and-Gold Nishiki Brocade Cloth & Boat Shuttle (y=27..35) ---
    for y in range(27, 33):
        for x in range(14, 50):
            if x in (14, 49):
                c.px(x, y, red[0])
                continue
            # Woven gold hanabishi diamond brocade over rich crimson satin
            dx = (x - 15) % 8
            dy = (y - 27) % 4
            if (dx == 3 and dy in (1, 2)) or (dx in (2, 4) and dy == 1):
                col = yel[5] if x < 34 else cha[7]
            elif (dx in (1, 5) and dy == 2) or (dx == 3 and dy in (0, 3)):
                col = org[4]
            elif dx == 7 and dy == 3:
                col = nav[2]
            else:
                col = red[3] if (x + y) % 3 != 0 else red[2]
                if y == 32:
                    col = red[4]  # sunlit roll crest over front breast beam!
            c.px(x, y, col)

    # Polished dark-wood boat shuttle (hi) resting on cloth edge (x=27..35, y=28..29)
    c.hline(28, 34, 28, dwd[3])
    c.hline(27, 35, 29, dwd[1])
    c.px(27, 28, cha[5])
    c.px(35, 28, cha[5])
    c.hline(30, 32, 28, whi[6])   # white silk quill bobbin inside shuttle
    c.hline(20, 26, 28, cha[7])   # trailing golden weft thread!

    # Front Breast Beam (Mune-gi, y=33..34) & Lower Cloth Roller (Chimaki, y=35..37)
    c.hline(12, 53, 33, ced[5])
    c.hline(12, 53, 34, wod[2])
    # Rolled crimson brocade cylinder under breast beam
    c.hline(15, 49, 35, red[2])
    c.hline(15, 49, 36, mapl[1])
    c.hline(15, 49, 37, dwd[0])

    # --- 6) Front Castle Uprights, Front Crown Beam & Weaver's Bench ---
    for side, fx0 in (("L", 11), ("R", 52)):
        c.rect(fx0, 9, fx0 + 2, 42, dwd[1])
        c.vline(fx0, 9, 42, ced[5] if side == "L" else ced[4])
        c.vline(fx0 + 1, 9, 42, ced[3] if side == "L" else wod[3])
    # Front overhead castle beam (x=10..55, y=9..11)
    c.hline(10, 55, 9, ced[6])
    c.hline(10, 55, 10, ced[4])
    c.hline(10, 55, 11, dwd[1])

    # Integrated weaver's wooden bench plank (koshikake, x=17..48, y=38..45)
    c.rect(17, 38, 48, 42, dwd[1])
    c.rect(18, 38, 47, 40, flr[4])
    c.hline(18, 46, 38, ced[6])   # sunlit bench top bevel
    c.hline(18, 47, 41, wod[2])   # front bench edge thickness
    # Bench legs
    for lx in (19, 45):
        c.rect(lx, 42, lx + 2, 45, dwd[1])
        c.vline(lx, 42, 45, wod[3])

    # Small woven bamboo thread-bobbin basket at left foot (x=2..8, y=36..43)
    c.rect(2, 38, 8, 43, dwd[1])
    for by in range(39, 43):
        for bx in range(3, 8):
            c.px(bx, by, cha[5] if (bx + by) % 2 == 0 else cha[3])
    # Colorful silk spools poking out of basket top
    c.rect(3, 36, 4, 38, red[4])
    c.rect(5, 36, 6, 38, yel[5])
    c.px(7, 37, blu[4])

    return c


# ---------------------------------------------------------------------------
# 4. se-w03-crf-papr (3x2 = 48x32, Class A)
# 화지(와시) 종이 뜨는 나무 수조·건조판
# Paper-maker's cedar pulp vat beside tilted timber boards drying fresh sheets of white washi.
# ---------------------------------------------------------------------------
def make_crf_papr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flr = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    mid = R["midori"]
    whi = R["white"]
    crm = R["cream"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadows for vat & drying boards
    c.rect(2, 28, 27, 29, asp[0])
    c.hline(4, 25, 30, asp[1])
    c.rect(29, 28, 45, 29, asp[0])
    c.hline(31, 44, 30, asp[1])

    # --- 1) Left: 3/4 Hinoki Cedar Sukibune Washi Pulp Vat (x=2..27, y=8..28) ---
    # Sturdy recessed timber trestle feet under vat (y=26..28)
    for lx0 in (4, 22):
        c.rect(lx0, 26, lx0 + 3, 28, dwd[1])
        c.vline(lx0, 26, 28, wod[3])
    c.hline(7, 21, 26, dwd[0])

    # Vat outer box contour & front vertical plank wall (x=2..27, y=8..26)
    c.rect(2, 8, 27, 26, dwd[1])
    # Front cedar plank face (y=19..25) with horizontal plank seam & mortised tenons
    for y in range(19, 26):
        for x in range(3, 27):
            if y == 22:
                col = wod[1]
            elif x <= 6:
                col = ced[4]
            elif x >= 23:
                col = wod[2]
            else:
                col = ced[3] if (x + y) % 5 != 0 else flr[3]
            c.px(x, y, col)
    # Corner finger-joint tenons
    for ty in (20, 24):
        c.hline(3, 4, ty, wod[2])
        c.hline(25, 26, ty, dwd[2])

    # Thick 3/4 top hinoki rim frame (x=2..27, y=8..19)
    c.rect(3, 9, 26, 18, ced[4])
    c.hline(3, 25, 8, ced[6])    # sunlit rear-top outer bevel
    c.vline(3, 9, 18, ced[5])    # sunlit left rim top
    c.hline(3, 26, 18, ced[5])   # crisp front rim arris

    # Inner vat throat & milky-white kozo mulberry fiber pulp bath (x=5..24, y=10..17)
    c.hline(5, 24, 10, wod[2])   # inner north cedar lip visible above pulp level
    c.vline(5, 10, 17, wod[3])
    for y in range(11, 18):
        for x in range(6, 25):
            # Soft milky suspension with subtle fibrous eddies
            if y == 11 or x == 6:
                col = crm[4]
            elif (x + y * 2) % 6 == 0:
                col = cwh[4]
            elif (x - y) % 5 == 0:
                col = whi[6]
            else:
                col = crm[6] if y < 15 else crm[5]
            c.px(x, y, col)

    # Bamboo pulp agitator comb (mazegaki) leaning in rear-left corner of vat (x=4..7, y=3..11)
    c.line(4, 3, 7, 11, yel[4])
    c.line(3, 3, 6, 11, dwd[2])
    c.hline(3, 5, 3, yel[5])

    # Twin bamboo bridge sticks (watashi) spanning front-to-back across vat (x=9 & x=20)
    for bx in (9, 20):
        c.vline(bx, 8, 19, yel[4])
        c.vline(bx + 1, 8, 19, mid[2])

    # Hinged Wooden Sugeta Deckle Mold Resting on Bridge Sticks with Wet Washi Sheet (x=8..22, y=10..17)
    c.rect(8, 10, 22, 17, dwd[2])
    c.frame(8, 10, 22, 17, wod[4])
    c.hline(8, 21, 10, ced[5])
    # Brass corner latches & side handles on sugeta
    for hx, hy in ((8, 10), (22, 10), (8, 17), (22, 17)):
        c.px(hx, hy, cha[6])
    c.px(7, 13, wod[3])
    c.px(23, 13, wod[2])
    # Freshly couched glistening white washi sheet inside the sugeta frame (x=10..20, y=11..16)
    c.rect(10, 11, 20, 16, whi[6])
    for sx in range(10, 21, 2):
        c.px(sx, 16, crm[5])  # subtle bamboo screen rib impression

    # --- 2) Right: Pair of Tilted Wooden Hoshi-ita Washi Drying Boards (x=29..45, y=2..28) ---
    # Rear A-frame prop strut peeking behind right edge
    c.line(43, 6, 46, 27, dwd[1])
    c.line(42, 8, 45, 27, wod[2])

    def draw_drying_board(x0: int, x1: int, y_top: int, y_bot: int) -> None:
        # 3/4 left plank thickness & top end-grain bevel
        c.rect(x0, y_top, x1, y_bot, dwd[1])
        c.hline(x0 + 1, x1 - 1, y_top, ced[6])
        c.vline(x0, y_top + 1, y_bot - 1, ced[5])
        # Warm ginkgo/pine vertical wood grain face
        for y in range(y_top + 1, y_bot):
            for x in range(x0 + 1, x1):
                g = flr[4] if (x * 3 + y) % 7 != 0 else ced[4]
                if x == x1 - 1 or y == y_bot - 1:
                    g = flr[2]
                c.px(x, y, g)

        # Two crisp snow-white rectangular washi sheets brushed flat onto each board
        s1_y0, s1_y1 = y_top + 3, y_top + 12
        s2_y0, s2_y1 = y_top + 14, y_bot - 3
        for sy0, sy1 in ((s1_y0, s1_y1), (s2_y0, s2_y1)):
            c.rect(x0 + 2, sy0, x1 - 2, sy1, whi[6])
            # Soft paper thickness shadow on right/bottom & slightly lifted dry corner
            c.vline(x1 - 2, sy0 + 1, sy1, crm[4])
            c.hline(x0 + 2, x1 - 2, sy1, crm[4])
            c.px(x0 + 2, sy0, whi[5])
            c.px(x1 - 2, sy0, crm[6])  # crisp top-right corner lift

    # Board 2 (slightly further right/rear: x=37..45, y=3..27)
    draw_drying_board(37, 45, 3, 27)
    # Board 1 (foreground left drying board: x=29..38, y=2..28)
    draw_drying_board(29, 38, 2, 28)

    # Horsehair paper-brushing broom (hake) leaning at front foot of Board 1 (x=27..31, y=23..29)
    c.rect(28, 23, 30, 25, ced[4])
    c.px(29, 22, wod[3])
    c.rect(27, 26, 30, 28, whi[5])
    c.hline(27, 30, 28, crm[4])

    return c


# ---------------------------------------------------------------------------
# 5. se-w03-crf-kiln (4x3 = 64x48, Class A)
# 도자기 굽는 오름가마(노보리가마) 입구·그릇
# Brick-and-clay Edo pottery kiln mouth stacked with raw unfired bowls and glazing buckets.
# ---------------------------------------------------------------------------
def make_crf_kiln() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    brk = R["brick"]
    sol = R["soil"]
    cha = R["cha"]
    stn = R["stone"]
    flg = R["flagstone"]
    kin = R["kinari"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    whi = R["white"]
    blu = R["blue"]
    mid = R["midori"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow & fire-ash flagstone hearth apron
    c.rect(2, 43, 60, 45, asp[0])
    c.hline(5, 58, 46, asp[1])

    # Flagstone stoking apron in front of kiln arch (x=11..36, y=39..45)
    c.rect(11, 40, 36, 44, flg[1])
    for sx0, sx1 in ((12, 19), (20, 27), (28, 35)):
        c.rect(sx0, 40, sx1, 43, flg[2])
        c.hline(sx0, sx1 - 1, 40, stn[3])
    # Warm golden firelight cast onto the hearth stones outside the mouth!
    c.rect(19, 40, 28, 42, cha[4])
    c.hline(21, 26, 40, org[3])
    c.hline(22, 25, 41, org[4])

    # --- 1) Stepped Upper-Rear Second Chamber of Climbing Kiln (Noborigama, x=21..45, y=2..20) ---
    # Small brick chimney flue & faint heat smoke puff at upper right (x=37..41, y=1..7)
    c.rect(37, 4, 41, 8, brk[1])
    c.rect(38, 4, 40, 7, brk[3])
    c.hline(37, 41, 4, kur[1])
    for wx, wy, wc in ((39, 1, kin[4]), (38, 2, kin[5]), (39, 2, kin[3]), (40, 3, kin[4])):
        c.px(wx, wy, wc)

    # Rear elevated vaulted kiln chamber dome (cx=33, cy=15, rx=12, ry=11)
    for y in range(4, 21):
        for x in range(21, 46):
            dx = (x - 33.0) / 12.0
            dy = (y - 16.0) / 11.5
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.86:
                    col = brk[0]
                elif dy < -0.35 and dx < 0.25:
                    col = cha[6] if (x + y) % 3 != 0 else sol[5]
                elif dy < 0.0:
                    col = sol[4] if dx < 0.3 else sol[3]
                else:
                    col = brk[3] if (x // 4 + y // 2) % 2 == 0 else sol[2]
                c.px(x, y, col)
    # Side stoking port peeking on right flank of rear chamber (x=41..43, y=13..16)
    c.rect(41, 13, 43, 16, kur[1])
    c.px(42, 14, org[4])
    c.px(42, 15, red[3])

    # --- 2) Main Foreground Dome-Vaulted Brick & Clay Kiln Chamber (x=6..42, y=8..41) ---
    for y in range(8, 42):
        for x in range(6, 43):
            dx = (x - 24.0) / 18.2
            dy = (y - 26.0) / 17.5 if y < 26 else (y - 26.0) / 24.0
            d2 = dx * dx + (dy * dy if y < 26 else (dx * dx * 0.15 + 0.05))
            # Barrel-vault cross-section: domed top (y=8..25) + battered side brick buttresses (y=25..41)
            in_body = (dx * dx + dy * dy <= 1.0) if y < 26 else (abs(x - 24.0) <= 17.5 + (y - 26) * 0.05)
            if not in_body:
                continue

            # Outer contour
            if (y < 26 and dx * dx + dy * dy > 0.89) or x in (6, 42) or y == 41:
                c.px(x, y, brk[0] if y > 14 else sol[1])
                continue

            # Top-left sunlit baked ochre-clay plaster vault (y=9..21) transitioning to brick masonry
            if y < 20 and (dx * 0.6 + dy) < -0.25:
                if (dx + dy) < -0.75:
                    col = cha[6] if (x + y) % 4 != 0 else cha[7]
                else:
                    col = sol[4] if (x + y) % 3 != 0 else cha[5]
            else:
                # Coursed refractory kiln bricks (3px course height, running bond)
                row = (y - 16) // 3
                mortar = ((y - 16) % 3 == 0) or ((x + (row % 2) * 3) % 6 == 0)
                if mortar:
                    col = sol[1] if x > 24 else sol[2]
                else:
                    bvar = (x // 6 + row) % 3
                    if x < 16:
                        col = brk[5] if bvar == 0 else (brk[4] if bvar == 1 else sol[4])
                    elif x < 31:
                        col = brk[4] if bvar == 0 else brk[3]
                    else:
                        col = brk[2] if bvar == 0 else brk[1]
            c.px(x, y, col)

    # Soot-blackened smoke stain above the arched stoking mouth (x=19..29, y=18..23)
    for y in range(18, 24):
        for x in range(19, 30):
            if abs(x - 24) + abs(y - 22) <= 6:
                c.px(x, y, kur[1] if y >= 21 else kur[2])

    # Upper spy-hole (iro-mi-ana) glowing bright golden-orange (x=23..25, y=16..18)
    c.rect(22, 16, 26, 18, kur[0])
    c.px(23, 17, org[4])
    c.px(24, 17, yel[5])
    c.px(25, 17, org[3])

    # --- 3) Arched Voussoir Brick Stoking Mouth (Takiguchi, cx=24, y=23..40) ---
    for y in range(23, 41):
        for x in range(15, 34):
            dx = x - 24.0
            dy = (y - 31.0) if y < 31 else 0.0
            r = math.hypot(dx, dy * 1.05)
            if 5.4 < r <= 8.6:
                # Radial brick arch ring
                ang_step = int((math.atan2(y - 31.0, dx) + 3.5) * 4.2)
                if r > 7.8 or ang_step % 2 == 0:
                    col = brk[4] if dx < 0 else brk[2]
                else:
                    col = kur[1] if y < 27 else brk[1]
                c.px(x, y, col)
            elif r <= 5.4:
                # Blazing incandescent kiln firebox interior!
                core = math.hypot(dx, (y - 35.0) * 0.85)
                if core < 2.2:
                    col = crm[6] if (x + y) % 2 == 0 else yel[5]
                elif core < 3.8:
                    col = org[5] if y > 31 else org[4]
                elif core < 5.0:
                    col = org[3] if (x + y) % 2 == 0 else red[3]
                else:
                    col = red[1]
                c.px(x, y, col)
    # Silhouette of two glowing firing jars glimpsed inside the white-hot firebox (y=34..39)
    c.rect(21, 35, 22, 38, red[2])
    c.rect(26, 36, 27, 38, red[2])
    # Iron damper sill bar at base of arch
    c.hline(18, 30, 40, kur[1])

    # --- 4) Left: Stacked Split Red-Pine Kiln Firewood & Iron Poker (x=2..13, y=29..44) ---
    c.rect(2, 33, 12, 43, dwd[1])
    # Longitudinal bark logs receding in 3/4 + bright cut pine end-grain circles facing front
    log_ends = [
        (4, 41), (7, 41), (10, 41),
        (5, 38), (8, 38), (11, 38),
        (6, 35), (9, 35),
    ]
    for lx, ly in log_ends:
        # 3/4 bark cylinder going up-left
        c.line(lx - 2, ly - 2, lx, ly, wod[3])
        c.line(lx - 2, ly - 1, lx, ly + 1, dwd[2])
        # Split pine end-grain triangle/circle
        c.rect(lx, ly, lx + 1, ly + 1, cha[6])
        c.px(lx, ly, cha[7])
        c.px(lx + 1, ly + 1, cha[4])
    # Long iron stoking poker leaning against left brick buttress (x=12..15, y=24..43)
    c.line(15, 24, 12, 43, stl[2])
    c.px(15, 24, stl[4])

    # --- 5) Right: Two-Tier Wooden Pottery Drying Rack & Celadon Glazing Tub (x=43..61, y=18..44) ---
    # Rear & front rack posts (x=43..60, y=19..41)
    for px in (44, 59):
        c.vline(px, 19, 41, wod[3])
        c.vline(px + 1, 19, 41, dwd[1])
    # Upper shelf plank (y=22..24) & lower shelf plank (y=30..32)
    for sy in (22, 30):
        c.rect(43, sy, 60, sy + 2, dwd[1])
        c.hline(43, 59, sy, ced[5])
        c.hline(44, 59, sy + 1, ced[3])

    # Upper shelf: 3 raw buff-clay unfired bowls & jars (y=17..22)
    # Jar 1 (x=45..48)
    c.rect(45, 18, 48, 21, sol[4])
    c.hline(46, 47, 17, cha[6])
    c.vline(45, 18, 21, cha[6])
    # Stacked bowls 2 (x=50..53)
    c.rect(50, 19, 53, 21, cha[5])
    c.hline(50, 53, 18, cha[7])
    c.hline(50, 53, 20, sol[3])
    # Tall unglazed tokkuri flask 3 (x=55..58)
    c.rect(55, 19, 58, 21, sol[4])
    c.rect(56, 17, 57, 18, cha[6])

    # Lower shelf: Finished blue-and-white sometsuke & celadon bowls (y=26..30)
    for bx, col_hi, col_bd in ((46, whi[6], blu[3]), (51, mid[6], mid[4]), (55, whi[6], blu[2])):
        c.rect(bx, 27, bx + 3, 29, col_bd)
        c.hline(bx, bx + 3, 27, col_hi)
        c.px(bx + 1, 28, col_hi)

    # Front-right coopered wooden glazing bucket brimming with pale celadon glaze (x=48..59, y=34..44)
    c.ellipse(53.5, 43.5, 5.2, 2.0, dwd[0])
    c.rect(48, 36, 59, 43, dwd[1])
    for gx in range(49, 59):
        sh = ced[5] if gx <= 52 else (ced[3] if gx <= 55 else wod[2])
        c.vline(gx, 36, 43, sh)
    # Bamboo hoops around glaze tub
    c.hline(48, 59, 39, yel[4])
    c.hline(49, 58, 42, yel[3])
    # 3/4 rim & creamy green-white ash glaze pool
    c.ellipse(53.5, 36.0, 5.3, 2.3, ced[5])
    c.ellipse(53.5, 36.2, 4.1, 1.5, mid[6])
    c.hline(51, 55, 36, mid[7])
    # Half-dipped bowl resting on glaze stick
    c.hline(47, 60, 35, ced[4])
    c.rect(52, 33, 55, 35, whi[6])
    c.hline(52, 55, 35, mid[5])

    return c


# ---------------------------------------------------------------------------
# 6. se-w03-crf-whll (3x2 = 48x32, Class A)
# 도공 물레·진흙 덩어리·미완성 도자기 탁자
# Wooden potter's kick-wheel station with wet clay vase, water bowl, and finished cups.
# ---------------------------------------------------------------------------
def make_crf_whll() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flr = R["floorwood"]
    sol = R["soil"]
    cha = R["cha"]
    stn = R["stone"]
    kin = R["kinari"]
    gls = R["glass"]
    yel = R["yellow"]
    crm = R["cream"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadows for wheel frame, potter seat & workbench
    c.rect(2, 27, 24, 29, asp[0])
    c.hline(4, 22, 30, asp[1])
    c.rect(25, 27, 45, 29, asp[0])
    c.hline(27, 43, 30, asp[1])

    # --- 1) Left: Potter's Low Wooden Seat & Kick-Wheel Pit Frame (x=2..24, y=12..28) ---
    # Attached potter's low wooden seat stool on far left (x=2..8, y=17..27)
    c.rect(2, 17, 8, 27, dwd[1])
    c.rect(3, 17, 7, 20, flr[4])
    c.hline(3, 7, 17, ced[6])
    c.rect(3, 22, 7, 27, asp[0])  # leg cutout under stool

    # Main mortised timber kerokuro wheel frame (x=6..24, y=12..28)
    c.rect(6, 12, 24, 28, dwd[1])
    # Open lower bay (x=8..22, y=21..27) showing vertical iron/wood spindle & heavy kick-flywheel!
    c.rect(8, 21, 22, 27, asp[0])
    c.ellipse(15.0, 24.5, 6.2, 2.2, wod[2])
    c.ellipse(15.0, 24.2, 5.6, 1.8, ced[3])
    c.vline(15, 19, 26, dwd[2])   # central wheel axle shaft
    c.vline(14, 19, 25, wod[4])
    # Timber corner legs & top deck rails of wheel box
    for lx in (6, 23):
        c.vline(lx, 13, 28, ced[4] if lx == 6 else wod[2])
    c.rect(7, 13, 23, 19, wod[2])
    c.hline(7, 22, 12, ced[5])
    c.hline(7, 23, 20, wod[3])

    # Circular top wooden rokuro wheel-head dusted with concentric wet clay slip (cx=15, cy=15.2)
    c.ellipse(15.0, 15.8, 7.2, 4.1, dwd[0])
    c.ellipse(15.0, 15.2, 7.0, 3.8, wod[3])
    for y in range(11, 20):
        for x in range(8, 23):
            dx = (x - 15.0) / 6.7
            dy = (y - 15.0) / 3.5
            r = math.hypot(dx, dy)
            if r <= 1.0:
                if 0.62 <= r <= 0.78 or 0.32 <= r <= 0.46:
                    col = kin[3] if dx < 0.2 else kin[2]
                else:
                    col = ced[4] if (dx + dy) < 0 else ced[2]
                c.px(x, y, col)

    # --- 2) Freshly Thrown Wet Clay Vase Centered on Wheel-Head (cx=15, y=5..15) ---
    vase_profile = [
        # (y, half_w)
        (6, 2), (7, 2), (8, 1), (9, 2), (10, 4), (11, 4), (12, 4), (13, 3), (14, 3), (15, 2),
    ]
    for vy, hw in vase_profile:
        for vx in range(15 - hw, 15 + hw + 1):
            rel = vx - 15
            if rel == -hw or rel == hw:
                col = sol[1] if rel > 0 else sol[2]
            elif rel < 0:
                col = crm[5] if (rel == -hw + 1 and vy in (6, 10, 11)) else cha[6]
            elif rel == 0:
                col = sol[4] if vy != 8 else sol[3]
            else:
                col = sol[2]
            c.px(vx, vy, col)
    # 3/4 open hollow mouth at top of wet clay vase (y=5..6)
    c.hline(13, 17, 5, cha[6])
    c.hline(14, 16, 6, dwd[1])  # dark hollow throat inside mouth!

    # --- 3) Right: Potter's Clay-Wedging & Ware Workbench (x=25..45, y=9..28) ---
    # 3/4 wooden tabletop (x=25..45, y=12..21) + front apron & legs (y=22..28)
    c.rect(25, 12, 45, 22, dwd[1])
    for y in range(13, 21):
        for x in range(26, 45):
            col = flr[4] if (x + y * 2) % 6 != 0 else ced[4]
            if y == 13 or x == 26:
                col = ced[5]
            c.px(x, y, col)
    c.hline(26, 44, 21, wod[3])
    # Four sturdy bench legs with open floor between
    for lx0 in (26, 42):
        c.rect(lx0, 22, lx0 + 2, 28, dwd[1])
        c.vline(lx0, 22, 28, wod[3])
    c.hline(29, 41, 23, wod[2])

    # Rear narrow ware-plank (ita, x=26..44, y=10..14) holding 3 finished/drying chawan tea cups
    c.rect(26, 11, 44, 13, ced[5])
    c.hline(26, 44, 14, wod[2])
    for cx0, rim_c, body_c in ((27, cha[7], sol[4]), (32, whi[6], kin[3]), (37, kur[4], kur[1])):
        c.rect(cx0, 9, cx0 + 3, 12, body_c)
        c.hline(cx0, cx0 + 3, 9, rim_c)
        c.hline(cx0 + 1, cx0 + 2, 10, dwd[1])  # 3/4 cup interior shadow

    # Front-left of bench: Ceramic throwing-water bowl (x=27..33, y=15..19) & bamboo rib scraper
    c.ellipse(30.0, 17.5, 3.1, 2.1, cha[2])
    c.ellipse(30.0, 17.3, 2.2, 1.3, gls[4])
    c.px(29, 17, gls[5])
    # Bamboo hera shaping rib & taut cutting wire
    c.hline(27, 32, 20, yel[5])
    c.px(33, 20, cha[5])

    # Front-right of bench: Two plump spiral-wedged mounds of raw grey-brown clay (x=35..44, y=14..20)
    c.ellipse(38.0, 17.5, 3.2, 2.3, stn[1])
    c.ellipse(37.8, 17.2, 2.6, 1.8, stn[3])
    c.px(37, 16, kin[4])
    c.px(38, 16, stn[4])
    # Second terracotta clay lump beside it
    c.ellipse(42.0, 18.0, 2.3, 1.8, sol[2])
    c.ellipse(41.8, 17.7, 1.7, 1.3, sol[4])
    c.px(41, 17, cha[6])

    return c


# ---------------------------------------------------------------------------
# 7. se-w03-crf-carp (3x2 = 48x32, Class A)
# 목수 대패·끌·먹통 놓인 사찰 목공 작업대
# Long carpenter's planing bench covered in curled cedar shavings, chisels, and ink line.
# ---------------------------------------------------------------------------
def make_crf_carp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flr = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    crm = R["cream"]
    whi = R["white"]
    stl = R["steel"]
    stn = R["stone"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow & scattered golden curled cedar shavings on workshop floor
    c.rect(4, 27, 43, 29, asp[0])
    c.hline(6, 41, 30, asp[1])

    floor_shavings = [
        (13, 28, cha[7]), (14, 28, yel[5]), (15, 29, cha[6]),
        (18, 27, crm[5]), (19, 28, cha[7]), (20, 28, yel[4]),
        (24, 28, yel[5]), (25, 29, cha[6]), (31, 28, cha[7]),
    ]
    for sx, sy, sc in floor_shavings:
        c.px(sx, sy, sc)

    # --- 1) Splayed Trestle Legs & Lower Tool Shelf with Water Whetstone (x=6..41, y=18..28) ---
    # Lower horizontal tool-shelf stretcher (x=9..38, y=23..25)
    c.rect(9, 23, 38, 25, dwd[1])
    c.hline(9, 38, 23, ced[3])
    c.hline(9, 38, 24, wod[2])
    # Japanese water-whetstone (toishi) on wooden block resting on lower shelf (x=21..28, y=21..23)
    c.rect(21, 22, 28, 23, wod[3])
    c.rect(22, 21, 27, 22, stn[4])
    c.hline(22, 26, 21, stn[5])

    # Four sturdy splayed mortise-and-tenon legs (front & rear pairs in 3/4)
    for lx0 in (6, 38):
        # Rear leg peeking behind
        c.rect(lx0 + 2, 18, lx0 + 3, 26, dwd[1])
        # Front leg
        c.rect(lx0, 18, lx0 + 2, 28, dwd[1])
        c.vline(lx0, 18, 28, ced[4] if lx0 == 6 else wod[3])
        c.vline(lx0 + 1, 18, 28, wod[3] if lx0 == 6 else wod[2])

    # --- 2) Massive Solid Hinoki Timber Planing Beam Top (x=3..44, y=9..18) ---
    c.rect(3, 9, 44, 18, dwd[1])
    # 3/4 broad top planing surface (x=4..42, y=10..15)
    for y in range(10, 16):
        for x in range(4, 43):
            col = ced[5] if (x + y * 4) % 9 != 0 else flr[4]
            if y == 10 or x == 4:
                col = ced[6]
            elif y == 15:
                col = ced[5]
            c.px(x, y, col)
    # Thick 3px front beam face (y=16..17) & concentric right end-grain rings (x=42..43)
    for x in range(4, 42):
        c.px(x, 16, ced[3] if x % 6 != 0 else flr[3])
        c.px(x, 17, wod[3])
    c.rect(42, 10, 43, 17, cha[5])
    c.px(43, 13, cha[4])
    c.px(42, 14, cha[6])

    # Mortised dark-wood planing stop-peg (koma) on left end of bench (x=5..6, y=8..11)
    c.rect(5, 8, 6, 11, dwd[2])
    c.px(5, 8, wod[4])

    # --- 3) Temple Cedar Workpiece Beam, Snap-Line, Kanna Plane & Curled Shavings ---
    # Freshly dressed golden temple bracket timber resting against stop-peg (x=7..28, y=8..12)
    c.rect(7, 8, 28, 12, dwd[2])
    c.rect(7, 8, 27, 10, cha[7])
    c.hline(7, 27, 8, yel[5])     # crisp sunlit top-left arris
    c.hline(7, 27, 11, cha[5])    # front vertical face of workpiece
    # Razor-crisp black sumitsubo ink snap-line down center of timber!
    c.hline(7, 27, 9, kur[0])

    # Japanese wooden block pull-plane (kanna) mid-stroke atop the timber (x=16..22, y=6..10)
    c.rect(16, 7, 22, 10, dwd[1])
    c.rect(17, 7, 21, 9, flr[3])
    c.hline(17, 21, 7, ced[5])
    # Angled laminated steel kanna blade & cross-pin (x=18..20, y=5..8)
    c.rect(18, 5, 20, 7, stl[5])
    c.px(18, 5, stl[6])
    c.px(20, 6, stl[2])

    # Fluffy golden-cream curled kanna-kuzu wood shavings billowing out of plane & onto bench!
    shavings = [
        (17, 5, whi[6]), (16, 5, crm[6]), (15, 6, yel[5]), (16, 6, cha[7]),
        (14, 7, crm[6]), (15, 7, yel[5]), (13, 11, yel[5]), (14, 11, crm[6]),
        (12, 12, cha[7]), (13, 12, whi[5]), (14, 12, cha[6]), (15, 13, yel[5]),
        (11, 13, cha[7]), (12, 13, crm[5]),
    ]
    for sx, sy, sc in shavings:
        c.px(sx, sy, sc)

    # --- 4) Carved Dark-Wood Sumitsubo Inkpot, Temple Chisels (Nomi) & Steel Square ---
    # Sumitsubo carpenter's inkpot & thread wheel (x=29..35, y=8..11)
    c.rect(30, 8, 35, 11, kur[1])
    c.px(31, 9, kur[0])           # wet black sumi ink well
    c.px(32, 9, whi[5])           # ink-soaked silk wad highlight
    c.rect(33, 8, 34, 10, cha[6]) # brass/boxwood thread reel wheel
    c.px(28, 9, red[3])           # karuko awl pin anchoring snap-line

    # Three parallel temple chisels (nomi) laid neatly on right of bench (x=36..41, y=10..15)
    for idx, cy in enumerate((11, 13, 15)):
        # Steel hoop + red-oak handle + gleaming beveled steel blade pointing left
        c.px(41, cy, stl[5])
        c.hline(39, 40, cy, wod[3] if idx != 1 else flr[3])
        c.hline(36, 38, cy, stl[5] if idx == 0 else stl[4])
        c.px(36, cy, stl[6])

    # L-shaped steel carpenter's square (sashigane) resting at front-left of bench (x=6..12, y=13..15)
    c.hline(6, 11, 14, stl[5])
    c.vline(6, 12, 14, stl[6])

    return c


# ---------------------------------------------------------------------------
# 8. se-w03-crf-umbr (3x2 = 48x32, Class A)
# 기름종이 우산(와가사) 대나무 살 조립대
# Craftsman stand displaying half-finished oiled-paper umbrellas with fine bamboo ribs.
# ---------------------------------------------------------------------------
def make_crf_umbr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    nav = R["navy"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    mid = R["midori"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath umbrella stand & oiling pot
    c.rect(4, 28, 44, 29, asp[0])
    c.hline(6, 42, 30, asp[1])

    # --- 1) Cedar Wagasa Assembly & Drying Rack Stand (x=4..43, y=19..28) ---
    # Three trestle uprights (x=5..7, x=24..26, x=41..43)
    for px0 in (5, 24, 41):
        c.rect(px0, 19, px0 + 2, 28, dwd[1])
        c.vline(px0, 19, 28, ced[4])
        c.vline(px0 + 1, 19, 28, wod[3])
    # Upper slotted display crossbar (y=20..21) & lower base rail (y=26..27)
    c.hline(5, 43, 20, ced[5])
    c.hline(5, 43, 21, wod[2])
    c.hline(5, 43, 26, ced[4])
    c.hline(5, 43, 27, dwd[1])

    # Bamboo handle shaft of Left Umbrella extending down into stand slot (x=13..14, y=21..28)
    c.vline(13, 21, 28, kur[2])
    c.vline(14, 21, 28, kur[0])
    c.px(13, 24, yel[4])

    # --- 2) Left: Open Oiled-Paper Vermilion & White "Janome-gasa" Umbrella (cx=13.0, cy=12.5) ---
    cx1, cy1 = 13.0, 12.5
    rx1, ry1 = 10.5, 8.8
    # Central finial hub shifted slightly toward top-left (12.0, 11.2) for authentic 3/4 tilt!
    hx1, hy1 = 12.0, 11.2

    for y in range(3, 23):
        for x in range(2, 25):
            dx = (x - cx1) / rx1
            dy = (y - cy1) / ry1
            r = math.hypot(dx, dy)
            if r > 1.02:
                continue

            # Subtle 12-gore scalloped rim & radial rib angle around tilted hub
            ang = math.atan2(y - hy1, x - hx1)
            gore_phase = abs(math.sin(ang * 6.0))
            scallop_lim = 0.96 + 0.05 * gore_phase
            if r > scallop_lim:
                continue

            # Radial rib line check (thin crisp bamboo ribs under oiled paper)
            is_rib = gore_phase < 0.14 and r > 0.20
            lit_factor = -(dx * 0.65 + dy * 0.75)  # + top-left sunlit, - bottom-right shaded

            # Outer scalloped contour pixel
            if r > scallop_lim - 0.09:
                col = red[2] if lit_factor > 0.1 else mapl[0]
            # Dark indigo oiled-paper center cap (roba) around hub
            elif math.hypot((x - hx1) / 2.2, (y - hy1) / 1.9) <= 1.0:
                col = nav[3] if lit_factor > 0 else nav[1]
            # Iconic concentric white "snake-eye" (janome) ring!
            elif 0.44 <= r <= 0.68:
                if is_rib:
                    col = crm[4] if lit_factor > 0 else crm[3]
                elif lit_factor > 0.25:
                    col = whi[6]
                elif lit_factor > -0.15:
                    col = crm[6]
                else:
                    col = crm[4]
            # Translucent oiled vermilion-crimson inner & outer rings
            else:
                if is_rib:
                    col = red[2] if lit_factor > 0 else mapl[1]
                elif lit_factor > 0.42:
                    col = aka[6] if r < 0.44 else red[4]
                elif lit_factor > 0.0:
                    col = red[3]
                elif lit_factor > -0.35:
                    col = red[2]
                else:
                    col = mapl[1]
            c.px(x, y, col)

    # Turned bamboo roba finial peg at hub center (12, 11)
    c.px(12, 11, yel[5])
    c.px(12, 10, cha[6])

    # --- 3) Right-Center: Half-Assembled Wagasa Split-Bamboo Rib Skeleton (cx=33, y=4..27) ---
    # Upright green-gold bamboo umbrella pole clamped into rack (x=33, y=4..27)
    c.vline(33, 4, 27, yel[4])
    c.vline(34, 5, 27, mid[2])
    c.px(33, 4, yel[5])

    # Upper-left sector already pasted with fresh white washi gores (3/4 partial covering!)
    hx2, hy2 = 33.0, 7.0
    for y in range(6, 17):
        for x in range(25, 34):
            # Conical umbrella gore sector between top hub (33,7) and outer left arc
            t = (y - 6) / 10.0
            left_lim = 33.0 - 8.2 * math.sin(min(1.0, t) * 1.35)
            if left_lim <= x <= 32:
                c.px(x, y, whi[6] if (x + y) % 4 != 0 else crm[5])

    # Radiating fine split-bamboo ribs (hone) fanning out in 3/4 umbrella cone from hub (33, 7)
    rib_tips = [
        (25, 14, yel[5]), (26, 16, yel[5]), (28, 17, yel[4]), (30, 18, cha[6]),
        (33, 18, yel[5]), (36, 18, cha[6]), (38, 17, yel[4]), (40, 16, cha[5]), (41, 14, cha[5]),
    ]
    for tx, ty, rcol in rib_tips:
        c.line(33, 7, tx, ty, rcol)

    # Decorative red-and-indigo silk threading ring (kagari-ito) binding inner stretcher struts (y=11..13)
    for kx, ky, kc in (
        (30, 11, red[3]), (31, 12, nav[3]), (32, 12, red[4]), (33, 12, yel[5]),
        (34, 12, red[3]), (35, 12, nav[3]), (36, 11, red[3]),
    ):
        c.px(kx, ky, kc)
    # Wooden runner ring on shaft
    c.rect(32, 13, 34, 14, dwd[2])

    # --- 4) Front-Right: Ceramic Pot of Golden Egoma Perilla Drying Oil & Brush (x=36..44, y=21..28) ---
    c.ellipse(39.5, 27.5, 3.2, 1.5, dwd[0])
    c.rect(37, 23, 42, 27, cha[2])
    c.vline(37, 23, 27, cha[4])
    c.vline(38, 23, 27, cha[5])
    # Golden glowing perilla oil inside wide jar mouth
    c.ellipse(39.5, 23.0, 2.8, 1.3, cha[5])
    c.hline(38, 41, 23, org[4])
    c.px(39, 23, yel[5])
    # Oiling brush handle resting across pot rim
    c.line(36, 21, 42, 24, ced[5])

    return c


# ---------------------------------------------------------------------------
# 9. se-w03-crf-ink (3x2 = 48x32, Class A)
# 서예·목판화 조각 칼·판목 작업 서안
# Woodblock engraver's low desk with carved cherry-wood printing block, baren pad, and inks.
# ---------------------------------------------------------------------------
def make_crf_ink() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ibu = R["ibushi"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flr = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    aka = R["aka"]
    red = R["red"]
    nav = R["navy"]
    blu = R["blue"]
    stl = R["steel"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath low studio desk & floor cushion
    c.rect(4, 27, 43, 29, asp[0])
    c.hline(6, 41, 30, asp[1])

    # --- 1) Rear Master Engraver's Indigo Brocade Zabuton Floor Cushion (x=16..31, y=3..9) ---
    c.rect(16, 3, 31, 8, nav[0])
    c.rect(17, 4, 30, 7, nav[2])
    c.hline(17, 29, 4, blu[3])    # sunlit cushion top edge
    # Golden corner tassels & center silk tuft
    c.px(16, 3, cha[7])
    c.px(31, 3, cha[6])
    c.px(23, 5, cha[7])
    c.px(24, 5, org[4])

    # --- 2) Low Sculpted Keyaki-Wood Engraver & Calligrapher's Desk (Fuzukue, x=4..43, y=8..28) ---
    c.rect(4, 8, 43, 25, dwd[0])
    # Four bracketed cabriole desk legs (x=5..7 and x=40..42, y=22..28) with open floor arch between
    for lx0 in (5, 40):
        c.rect(lx0, 22, lx0 + 2, 28, dwd[1])
        c.vline(lx0, 22, 28, wod[3] if lx0 == 5 else dwd[2])
        c.px(lx0 + 1, 28, cha[5])  # brass foot shoe
    # Open space under central drawer apron (y=26..27)
    c.rect(8, 26, 39, 27, asp[0])

    # Front face: Twin wide shallow tool & washi drawers (y=21..25)
    c.hline(5, 42, 21, ced[5])     # crisp front tabletop lip
    for dx0, dx1 in ((8, 23), (24, 39)):
        c.rect(dx0, 22, dx1, 24, dwd[2])
        c.hline(dx0 + 1, dx1 - 1, 22, wod[3])
        # Brass ring pull (warabite-kanagu)
        mx = (dx0 + dx1) // 2
        c.hline(mx, mx + 1, 23, cha[7])
        c.px(mx, 24, org[4])

    # 3/4 Wide Satin Keyaki-Wood Tabletop (x=5..42, y=9..20)
    c.frame(5, 9, 42, 20, wod[4])
    c.hline(5, 41, 9, ced[5])
    c.vline(5, 9, 20, ced[4])
    for y in range(10, 20):
        for x in range(6, 42):
            col = flr[3] if (x + y * 3) % 8 != 0 else wod[3]
            if x < 14 and y < 14:
                col = flr[4]
            c.px(x, y, col)

    # --- 3) Left Studio Station: Dark Slate Suzuri Inkstone, Brushes & Pigment Dishes ---
    # Rectangular carved dark-slate suzuri inkstone (x=7..11, y=13..19)
    c.rect(7, 13, 11, 19, kur[1])
    c.frame(7, 13, 11, 19, ibu[3])
    c.hline(7, 10, 13, ibu[4])
    # Deep glistening sumi ink pool (umi) at upper half of inkstone
    c.rect(8, 14, 10, 16, kur[0])
    c.px(8, 14, ibu[6])            # wet ink specular glint
    # Slanted solid sumi inkstick resting across lower grinding slope
    c.px(9, 17, kur[2])
    c.px(10, 18, kur[1])

    # Two porcelain ukiyo-e pigment saucers at rear-left (x=7..12, y=10..12)
    c.rect(7, 10, 9, 11, whi[6])
    c.px(8, 10, red[3])            # vermilion beni pigment
    c.rect(10, 10, 12, 11, whi[6])
    c.px(11, 10, blu[3])           # Prussian-blue bero-ai pigment

    # Two bamboo calligraphy brushes resting on ceramic brush-rest (x=12..13, y=13..19)
    c.hline(12, 13, 15, ibu[5])    # tiny brush rest
    c.vline(12, 13, 18, yel[4])
    c.px(12, 12, kur[0])           # sumi-dipped brush tip
    c.vline(13, 14, 19, cha[5])
    c.px(13, 13, red[3])           # vermilion-dipped brush tip

    # --- 4) Center: Carved Mountain-Cherry Woodblock (Hangi) Inked in Indigo ---
    # Raised 3/4 yamazakura cherry-wood block (x=15..26, y=10..17)
    c.rect(15, 10, 26, 17, dwd[2])
    c.rect(15, 10, 26, 16, aka[5])
    c.hline(15, 25, 10, aka[6])    # sunlit pinkish-cherry wood bevel
    c.hline(15, 26, 17, aka[3])    # 1px 3/4 block front thickness

    # Carved & indigo-inked relief on block face (Mt. Fuji peak & crashing Edo wave!)
    c.rect(16, 11, 25, 15, aka[4])
    # Indigo sky band & Mt. Fuji snow cone in relief
    c.hline(17, 24, 11, nav[2])
    c.hline(20, 23, 12, blu[3])
    c.px(21, 12, aka[6])           # carved snow-cap negative space
    c.px(22, 12, aka[5])
    # Crashing indigo wave arcs on left-bottom of cherry block
    for wx, wy, wc in (
        (16, 13, blu[3]), (17, 13, nav[2]), (18, 14, nav[1]), (19, 14, blu[2]),
        (17, 15, nav[1]), (18, 15, nav[2]), (20, 15, nav[2]), (22, 15, nav[1]), (24, 15, blu[2]),
    ):
        c.px(wx, wy, wc)
    # Kento L-shaped registration notch carved at bottom-right of block
    c.px(25, 16, cha[7])

    # Fine steel woodblock carving gouges (hangito) lying in front of cherry block (x=15..23, y=18..19)
    c.hline(15, 17, 19, cha[6])
    c.hline(18, 19, 19, stl[6])
    c.hline(21, 23, 18, cha[5])
    c.px(20, 18, stl[5])

    # Circular braided-bamboo Baren rubbing pad at front-center (x=25..28, y=17..19)
    c.rect(25, 17, 28, 19, yel[4])
    c.px(26, 17, yel[5])
    c.hline(26, 27, 18, cha[4])    # twisted bamboo-husk handle strap

    # --- 5) Right: Freshly Pulled Washi Print & Calligraphy Sheet with Brass Weight ---
    c.rect(29, 10, 40, 18, whi[6])
    c.vline(40, 11, 18, crm[4])
    c.hline(29, 40, 18, crm[4])
    # Brass bar paperweight (bunchin) across top edge of washi
    c.hline(31, 38, 10, cha[7])
    c.px(31, 10, yel[5])
    # Printed indigo Fuji/wave miniature + bold vertical sumi calligraphy & red artist hanko seal!
    c.hline(31, 35, 12, blu[4])
    c.px(33, 13, nav[2])
    c.hline(31, 35, 14, blu[3])
    c.hline(30, 34, 15, nav[2])
    # Vertical sumi calligraphy column on right side of sheet (x=37..38)
    for cy in (12, 13, 15):
        c.px(38, cy, kur[0])
    c.px(37, 14, kur[1])
    # Bright vermilion hanko artist seal stamp at lower-right corner!
    c.rect(37, 16, 38, 17, red[3])

    return c


# ---------------------------------------------------------------------------
# 10. se-w03-crf-mat (3x2 = 48x32, Class C, decal: true)
# 공방 바닥 염료 자국·대나무 깔개(바닥)
# Walkable weathered workshop timber planks dusted with indigo dye drops and shavings.
# ---------------------------------------------------------------------------
def make_crf_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    flr = R["floorwood"]
    mid = R["midori"]
    strw = R["straw"]
    yel = R["yellow"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    cha = R["cha"]
    crm = R["cream"]

    # --- 1) Walkable Low-Contrast Weathered Workshop Cedar Planks (x=1..46, y=2..29) ---
    # Gentle beveled wooden platform border (no vertical walls, calm ΔL span so characters pop!)
    plank_seams = {8, 14, 20, 26}
    for y in range(2, 30):
        # Slightly staggered organic plank ends on left (x0) & right (x1)
        band = (y - 2) // 6
        x0 = 1 if band in (1, 3) else 2
        x1 = 46 if band in (0, 2, 4) else 45

        for x in range(x0, x1 + 1):
            if y == 2 or y == 29 or x == x0 or x == x1:
                col = flr[1] if (y == 29 or x == x1) else flr[2]
            elif y in plank_seams:
                col = flr[1]
            else:
                # Subtle 2-4px horizontal wood-grain runs within calm neighbor tones
                run = ((x // 3) + y * 2) % 5
                if run == 0:
                    col = ced[3]
                elif run in (1, 2):
                    col = flr[3]
                elif run == 3:
                    col = flr[2]
                else:
                    col = ced[2]
                # Sunlit top edge of each plank by 1 calm step
                if (y - 1) in plank_seams or y == 3:
                    col = flr[3] if col == flr[2] else ced[3]
            c.px(x, y, col)

    # Tiny wooden peg dowels near left & right plank ends
    for py in (5, 11, 17, 23):
        c.px(4, py, wod[2])
        c.px(43, py, wod[2])

    # --- 2) Overlaid Woven Split-Bamboo Artisan Mat (Take-mushiro, x=18..43, y=5..26) ---
    # Soft contact edge shadow on planks to bottom & right of flat bamboo mat
    c.hline(19, 44, 27, flr[1])
    c.vline(44, 6, 27, flr[1])

    # Indigo cotton cloth binding strips along top (y=5..6) & bottom (y=25..26) of bamboo mat
    for by in (5, 6, 25, 26):
        for bx in range(18, 44):
            if bx in (18, 43):
                col = nav[1]
            elif by in (5, 25) and bx % 3 == 0:
                col = strw[3]  # hemp binding stitch dot
            else:
                col = nav[2] if by in (5, 25) else nav[1]
            c.px(bx, by, col)

    # Woven horizontal split-bamboo slats with vertical hemp warp lines (x=18..43, y=7..24)
    warp_xs = {22, 28, 34, 40}
    for y in range(7, 25):
        slat_even = ((y - 7) % 2 == 0)
        for x in range(18, 44):
            if x in (18, 43):
                col = mid[3]
            elif x in warp_xs:
                col = strw[3] if (y % 2 == 0) else yel[2]
            else:
                if slat_even:
                    col = mid[5] if ((x // 4 + y) % 3 != 0) else mid[4]
                else:
                    col = mid[4] if ((x // 4 + y) % 2 == 0) else strw[3]
            c.px(x, y, col)

    # --- 3) Flat Walkable Workshop Traces: Dried Indigo Dye Splashes & Curled Shavings ---
    # Soaked aizome indigo dye splatters on left floorboards & edge of mat
    dye_drops = [
        (6, 6, nav[1]), (7, 6, nav[2]), (8, 6, blu[2]),
        (6, 7, nav[2]), (7, 7, nav[1]), (9, 7, nav[2]),
        (10, 8, blu[2]), (5, 9, nav[2]),
        (12, 16, nav[2]), (13, 16, blu[2]), (13, 17, nav[1]), (14, 17, nav[2]),
        (11, 18, nav[2]), (16, 12, nav[2]), (19, 11, nav[2]), (20, 12, blu[2]),
        # Tiny vermilion pigment speck near studio side
        (9, 22, red[2]), (10, 22, red[3]),
    ]
    for dx, dy, dc in dye_drops:
        c.px(dx, dy, dc)

    # Scattered flat curls of pale cedar wood shavings & washi flecks on lower-right
    debris = [
        (31, 21, cha[6]), (32, 21, crm[4]), (36, 18, cha[6]),
        (38, 22, cha[6]), (39, 23, cha[5]), (26, 28, cha[6]),
        (27, 28, crm[4]), (35, 28, cha[5]), (41, 14, crm[5]),
    ]
    for sx, sy, sc in debris:
        c.px(sx, sy, sc)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w03-crf-dye", 3, 2, "Class A", make_crf_dye),
    ("se-w03-crf-hang", 4, 3, "Class A", make_crf_hang),
    ("se-w03-crf-loom", 4, 3, "Class A", make_crf_loom),
    ("se-w03-crf-papr", 3, 2, "Class A", make_crf_papr),
    ("se-w03-crf-kiln", 4, 3, "Class A", make_crf_kiln),
    ("se-w03-crf-whll", 3, 2, "Class A", make_crf_whll),
    ("se-w03-crf-carp", 3, 2, "Class A", make_crf_carp),
    ("se-w03-crf-umbr", 3, 2, "Class A", make_crf_umbr),
    ("se-w03-crf-ink", 3, 2, "Class A", make_crf_ink),
    ("se-w03-crf-mat", 3, 2, "Class C (decal)", make_crf_mat),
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
        "Sengoku/Edo se03_shrine_temple_garden - Batch se03_b09 Dyeing, Washi, Pottery & Calligraphy Workshops (4x QA + 1x | sengoku-edo.json)",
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
