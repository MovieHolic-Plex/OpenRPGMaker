#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu03_b08.

World: murim_wuxia / Wave: mu03_cliff_pavilion_alchemy_tomb / Batch: mu03_b08
Title: 새외 사막·서역 오아시스·낙타 상단 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic East Asian wuxia / Silk Road RPG top-down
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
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

    def outline_opaque(self, outline_col: RGBA) -> None:
        """Add 4-connected dark non-black outline around currently opaque pixels."""
        mask = self.buf[:, :, 3] == 255
        coords: list[tuple[int, int]] = []
        for y in range(self.h):
            for x in range(self.w):
                if not mask[y, x]:
                    if (
                        (x > 0 and mask[y, x - 1])
                        or (x + 1 < self.w and mask[y, x + 1])
                        or (y > 0 and mask[y - 1, x])
                        or (y + 1 < self.h and mask[y + 1, x])
                    ):
                        coords.append((x, y))
        for x, y in coords:
            self.px(x, y, outline_col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mu-w03-des-tent — 64x48px (4x3, Class A)
# 화려한 줄무늬 서역 상단 비단 천막 — Crimson-and-gold striped Silk Road merchant
# pavilion with tasseled awning.
# ---------------------------------------------------------------------------
def make_des_tent() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    red = R["red"]
    mpl = R["maple"]
    nav = R["navy"]
    tel = R["teal"]
    flw = R["floorwood"]

    # Ground contact shadow under pavilion & guy-rope pegs
    c.ellipse(31.5, 43.0, 27.5, 3.6, kur[0])
    c.rect(7, 42, 56, 45, kur[0])
    c.hline(10, 53, 46, kur[1])

    # Threshold Persian carpet peeking out of tent floor (x=13..50, y=36..44)
    c.rect(13, 36, 50, 44, mpl[0])
    c.rect(14, 37, 49, 43, mpl[2])
    c.frame(15, 38, 48, 42, org[4])
    for rx in range(17, 47, 4):
        c.rect(rx, 39, rx + 1, 41, nav[2])
        c.px(rx, 40, tel[4])
    # Carpet fringe along bottom edge y=44
    for fx in range(15, 49, 2):
        c.px(fx, 44, cha[7])

    # Shadowed deep interior of the merchant pavilion (x=10..53, y=24..39)
    c.rect(10, 24, 53, 38, dwd[0])
    c.rect(12, 25, 51, 36, mpl[0])
    # Back silk backdrop tapestries in deep shadow
    for bx in range(14, 50, 6):
        c.rect(bx, 25, bx + 3, 34, nav[0] if (bx // 6) % 2 == 0 else mpl[1])
        c.vline(bx + 1, 26, 33, org[2])

    # Interior low merchant display table (x=21..42, y=31..39)
    c.rect(21, 31, 42, 39, dwd[0])
    # Indigo table runner & 3/4 table top
    c.rect(22, 32, 41, 35, cha[4])
    c.hline(22, 41, 32, cha[6])
    c.rect(28, 32, 35, 38, nav[2])
    c.hline(28, 35, 32, nav[4])
    c.vline(28, 32, 38, org[4])
    c.vline(35, 32, 38, org[3])
    # Gleaming brass ewer, bolt of crimson silk, and jade/turquoise box on counter
    # Left crimson silk bolt
    c.rect(23, 30, 27, 33, red[3])
    c.hline(23, 27, 30, red[4])
    c.px(25, 31, org[4])
    # Center brass ewer
    c.rect(30, 28, 33, 33, org[3])
    c.px(31, 27, org[5])
    c.px(31, 29, cha[7])
    c.px(29, 29, org[4])  # spout
    c.px(34, 29, org[2])  # handle
    # Right turquoise spice/jewel chest
    c.rect(36, 30, 40, 33, tel[2])
    c.hline(36, 40, 30, tel[4])
    c.px(38, 31, org[5])

    # Tied-back draped silk side curtains (left x=8..19, right x=44..55, y=24..43)
    for is_left in (True, False):
        if is_left:
            x_outer, x_inner = 8, 19
        else:
            x_outer, x_inner = 44, 55
        for y in range(24, 43):
            t = (y - 24) / 18.0
            # Cinched waist at y=34
            waist = abs(y - 34) / 9.0
            width = int(round(5.0 + 4.5 * waist))
            if is_left:
                x0, x1 = x_outer, min(x_inner, x_outer + width)
            else:
                x0, x1 = max(x_outer, x_inner - width), x_inner
            c.hline(x0, x1, y, dwd[0])
            for x in range(x0 + 1, x1):
                pleat = (x - x0) % 3
                if pleat == 0:
                    col = red[3] if is_left else red[2]
                elif pleat == 1:
                    col = red[4] if is_left else red[3]
                else:
                    col = mpl[2] if is_left else mpl[1]
                # Gold brocade hem near inner edge
                if (is_left and x == x1 - 1) or (not is_left and x == x0 + 1):
                    col = org[4] if is_left else org[3]
                c.px(x, y, col)
        # Golden braided tie-back cord & tassel at y=34
        cx_tie = 9 if is_left else 50
        c.rect(cx_tie, 33, cx_tie + 4, 35, org[3])
        c.hline(cx_tie, cx_tie + 4, 33, org[5])
        c.vline(cx_tie + 2, 36, 39, org[4])
        c.px(cx_tie + 2, 39, cha[7])

    # Carved wooden corner & entrance poles (x=7..8, x=19..20, x=43..44, x=55..56)
    for px0, lit in ((7, True), (55, False)):
        c.rect(px0, 22, px0 + 2, 44, dwd[0])
        c.vline(px0 + 1, 23, 43, flw[4] if lit else flw[2])
        c.px(px0 + 1, 33, org[4])

    # Guy ropes and wooden tent stakes anchoring left (x=1..7) and right (x=56..62)
    c.line(7, 22, 2, 41, cha[4])
    c.line(7, 23, 2, 42, dwd[1])
    c.rect(1, 40, 3, 44, dwd[0])
    c.px(2, 40, cha[6])
    c.px(2, 41, flw[3])

    c.line(56, 22, 61, 41, cha[3])
    c.line(56, 23, 61, 42, dwd[0])
    c.rect(60, 40, 62, 44, dwd[0])
    c.px(61, 40, cha[5])
    c.px(61, 41, flw[2])

    # --- 3/4 Pitched Striped Silk Canopy Roof (y=5..22, x=4..59) ---
    # Ridge runs horizontally from x=19 to x=44 at y=5..6; hips flare out to x=4..59 at y=21
    for y in range(6, 22):
        t = (y - 6) / 15.0  # 0 at ridge, 1 at eaves
        # Slight silk sag curve
        x_left = int(round(18 - 14 * (t ** 0.92)))
        x_right = int(round(45 + 14 * (t ** 0.92)))
        c.px(x_left - 1, y, dwd[0])
        c.px(x_right + 1, y, dwd[0])
        for x in range(x_left, x_right + 1):
            # Radial stripe index anchored from ridge outward
            rel = (x - 31.5) / max(0.55, 0.45 + 0.55 * t)
            stripe_idx = int(math.floor((rel + 40.0) / 4.2))
            in_band = ((rel + 40.0) % 4.2)
            # Top-left directional lighting across 3/4 canopy
            is_left_hip = x < (18 - 10 * t)
            is_right_hip = x > (45 + 10 * t)
            top_glow = y <= 9

            if stripe_idx % 2 == 0:
                # Crimson silk stripe
                if is_left_hip or (top_glow and x < 36):
                    col = red[4] if in_band < 1.3 else red[3]
                elif is_right_hip:
                    col = mpl[1] if in_band > 2.8 else mpl[2]
                else:
                    col = red[3] if y < 14 else red[2]
            else:
                # Golden-cream silk stripe with thin royal indigo pin-stripe
                if 1.7 <= in_band <= 2.4:
                    col = nav[3] if (is_left_hip or y < 12) else (nav[1] if is_right_hip else nav[2])
                else:
                    if is_left_hip or (top_glow and x < 36):
                        col = aka[7] if y < 12 else cha[7]
                    elif is_right_hip:
                        col = cha[4] if in_band > 3.0 else cha[5]
                    else:
                        col = cha[7] if y < 13 else cha[6]
            c.px(x, y, col)

    # Ridge beam outline & gilded brocade spine (x=18..45, y=5..6)
    c.hline(18, 45, 5, dwd[0])
    c.hline(19, 44, 6, org[4])
    for rx in range(20, 44, 2):
        c.px(rx, 6, org[5] if rx < 36 else org[3])

    # Twin gilded brass spire finials on ridge ends (x=18 and x=45, y=1..6)
    for fx, bright in ((19, True), (44, False)):
        c.vline(fx, 1, 5, dwd[0])
        c.rect(fx - 1, 3, fx + 1, 5, dwd[0])
        c.px(fx, 2, org[5] if bright else org[4])
        c.px(fx, 3, cha[7] if bright else org[4])
        c.px(fx, 4, org[4] if bright else org[3])
        # Fluttering small crimson silk pennant right of spire
        c.hline(fx + 1, fx + 3, 2, red[3])
        c.px(fx + 4, 3, red[4])

    # Central ornamental brass crest medallion on front canopy slope (cx=31.5, cy=14)
    c.ellipse(31.5, 14.0, 4.2, 2.8, nav[0])
    c.ellipse(31.5, 14.0, 3.2, 2.0, org[4])
    c.px(30, 13, org[5])
    c.px(31, 13, cha[7])
    c.px(31, 14, tel[4])
    c.px(32, 14, tel[3])

    # --- Scalloped Tasseled Awning Valance (x=3..60, y=21..27) ---
    c.hline(4, 59, 21, org[4])
    c.hline(5, 38, 21, org[5])  # top-left bright gold trim bar
    for x in range(4, 60):
        # 4px scalloped brocade tabs
        tab = (x - 4) % 4
        tab_len = 4 if tab in (1, 2) else 3
        is_crimson_tab = ((x - 4) // 4) % 2 == 0
        shade_dark = x > 46
        for dy in range(tab_len):
            yy = 22 + dy
            if dy == tab_len - 1:
                c.px(x, yy, dwd[0])
            else:
                if is_crimson_tab:
                    c.px(x, yy, mpl[2] if shade_dark else (red[4] if dy == 0 else red[2]))
                else:
                    c.px(x, yy, nav[1] if shade_dark else (nav[3] if dy == 0 else nav[2]))
        # Golden hanging tassel at the tip of every scallop (tab == 1)
        if tab == 1:
            ty = 22 + tab_len
            c.px(x, ty, org[5] if not shade_dark else org[3])
            c.px(x, ty + 1, org[3] if not shade_dark else org[2])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w03-des-rug — 48x32px (3x2, Class A)
# 양탄자·향신료 포대 쌓인 서역 좌판 — Caravan market display piled with rolled
# Persian carpets and colorful spice bowls.
# ---------------------------------------------------------------------------
def make_des_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    red = R["red"]
    mpl = R["maple"]
    nav = R["navy"]
    tel = R["teal"]
    fol = R["foliage"]
    sol = R["soil"]
    flw = R["floorwood"]

    # Ground contact shadow
    c.ellipse(23.5, 27.5, 21.5, 3.2, kur[0])
    c.rect(4, 27, 43, 29, kur[0])

    # Low wooden market pallet & draped woven kilim cloth base (x=3..44, y=17..28)
    c.rect(3, 18, 44, 28, dwd[0])
    # Top 3/4 pallet surface (y=19..24)
    c.rect(4, 19, 43, 24, flw[3])
    c.hline(4, 30, 19, flw[4])
    # Front timber plank & short skid feet (y=25..28)
    c.rect(4, 25, 43, 27, flw[1])
    c.hline(4, 34, 25, flw[2])
    for gx in (10, 23, 36):
        c.rect(gx, 27, gx + 2, 28, kur[0])
    # Draped indigo-and-crimson runner cloth hanging over front-left pallet edge
    c.rect(5, 19, 25, 27, mpl[1])
    c.rect(6, 19, 24, 24, mpl[2])
    c.hline(6, 24, 24, org[4])
    for fx in range(6, 25, 2):
        c.px(fx, 27, cha[7])

    # --- Left Pile of Rolled Persian Carpets (3 horizontal/angled rolls + 1 tall leaning roll) ---
    def draw_carpet_roll(x0: int, y0: int, length: int, r_h: int, main_ramp: list[RGBA], acc_col: RGBA, trim_col: RGBA) -> None:
        # Outer dark outline
        c.rect(x0, y0, x0 + length, y0 + r_h, dwd[0])
        # Cylindrical body with woven geometric bands
        for x in range(x0 + 1, x0 + length - 3):
            band = (x - x0) % 5
            for dy in range(1, r_h):
                yy = y0 + dy
                if band == 0:
                    col = trim_col if dy <= r_h // 2 else org[2]
                elif band == 2 and dy in (2, r_h - 2):
                    col = acc_col
                else:
                    if dy == 1:
                        col = main_ramp[4]
                    elif dy <= r_h // 2:
                        col = main_ramp[3]
                    elif dy == r_h - 1:
                        col = main_ramp[1]
                    else:
                        col = main_ramp[2]
                c.px(x, yy, col)
        # White/gold fringe along left end
        for dy in range(1, r_h, 2):
            c.px(x0 - 1, y0 + dy, cha[7])
        # 3/4 Spiral cut cross-section on right end of roll!
        cx_s = x0 + length - 2
        cy_s = y0 + r_h // 2
        c.ellipse(cx_s, cy_s, 2.4, r_h * 0.48, dwd[0])
        c.ellipse(cx_s, cy_s, 1.6, max(1.2, r_h * 0.34), trim_col)
        c.px(int(cx_s), int(cy_s), main_ramp[2])
        c.px(int(cx_s) - 1, int(cy_s), cha[7])

    # Back leaning upright carpet roll at far back-left (x=5..10, y=3..19)
    c.rect(5, 4, 11, 19, dwd[0])
    for y in range(5, 19):
        c.px(6, y, tel[4] if y % 4 != 0 else org[4])
        c.px(7, y, tel[3] if y % 4 != 0 else red[3])
        c.px(8, y, tel[2] if y % 4 != 0 else org[3])
        c.px(9, y, tel[1])
        c.px(10, y, tel[0])
    # Top spiral cross-section of upright roll
    c.ellipse(8.0, 4.5, 3.0, 1.8, dwd[0])
    c.ellipse(8.0, 4.5, 2.1, 1.1, cha[7])
    c.px(8, 4, tel[2])
    c.px(6, 2, cha[7])
    c.px(8, 2, cha[6])
    c.px(10, 2, cha[7])

    # Bottom-left navy/lapis carpet roll
    draw_carpet_roll(5, 16, 18, 6, nav, org[5], cha[6])
    # Bottom-mid terracotta-gold carpet roll
    draw_carpet_roll(11, 15, 16, 6, aka, tel[4], org[4])
    # Top pyramid crimson-gold royal Persian carpet roll
    draw_carpet_roll(7, 10, 17, 6, red, nav[3], org[5])

    # --- Right Cluster of Burlap Spice Sacks & Brass Spice Bowls (x=23..44, y=8..26) ---
    def draw_spice_sack(cx: int, cy_base: int, rx: int, h_sack: int, spice_cols: list[RGBA], has_scoop: bool = False) -> None:
        # Plump burlap sack body
        y_top = cy_base - h_sack
        c.ellipse(cx, cy_base - 2, rx + 1, 3.2, dwd[0])
        c.rect(cx - rx, y_top + 2, cx + rx, cy_base - 2, dwd[0])
        for y in range(y_top + 3, cy_base):
            for x in range(cx - rx + 1, cx + rx):
                rel_x = (x - cx) / max(1.0, float(rx))
                if rel_x < -0.35:
                    col = cha[6] if (x + y) % 3 != 0 else cha[5]
                elif rel_x < 0.25:
                    col = cha[5] if (x + y) % 2 == 0 else sol[4]
                else:
                    col = sol[3] if rel_x < 0.65 else sol[2]
                c.px(x, y, col)
        # Rolled burlap cuff rim around open mouth
        c.ellipse(cx, y_top + 2, rx + 0.6, 2.6, dwd[0])
        c.ellipse(cx, y_top + 2, rx - 0.3, 1.8, cha[6])
        # Conical fragrant spice mound rising above cuff!
        for dy in range(-3, 2):
            yy = y_top + 1 + dy
            half_w = max(1, rx - 1 - max(0, -dy))
            for x in range(cx - half_w, cx + half_w + 1):
                if dy <= -2:
                    sc = spice_cols[3] if x <= cx else spice_cols[2]
                elif x < cx:
                    sc = spice_cols[3]
                elif x == cx:
                    sc = spice_cols[2]
                else:
                    sc = spice_cols[1]
                # Granular spice speckle
                if (x * 3 + yy * 5) % 4 == 0 and dy >= -1:
                    sc = spice_cols[3] if x <= cx else spice_cols[0]
                c.px(x, yy, sc)
        # Outline top peak of spice cone
        for x in range(cx - rx + 1, cx + rx):
            for y in range(y_top - 3, y_top + 1):
                if c.get_alpha(x, y) == 0 and c.get_alpha(x, y + 1) == 255:
                    c.px(x, y, dwd[0])
        if has_scoop:
            # Tiny brass merchant scoop handle sticking out top-right
            c.line(cx + 1, y_top - 1, cx + 4, y_top - 4, dwd[0])
            c.line(cx + 1, y_top, cx + 4, y_top - 3, org[5])

    # Back-center sack: Crimson sumac / chili spice
    draw_spice_sack(29, 20, 5, 8, [mpl[1], red[2], red[3], red[4]])
    # Back-right sack: Emerald green pistachio / crushed cardamom
    draw_spice_sack(38, 21, 5, 8, [fol[2], fol[3], fol[4], fol[5]])
    # Front-center-right sack: Bright golden saffron / turmeric with brass scoop
    draw_spice_sack(33, 25, 5, 8, [org[2], org[3], org[4], org[5]], has_scoop=True)

    # Front-left small hammered brass bowl of lapis/indigo dye & front-right bowl of white salt/cloves
    for bx, by, sc_hi, sc_lo in (
        (24, 24, nav[4], nav[2]),
        (41, 24, aka[7], cha[6]),
    ):
        c.ellipse(bx, by, 3.4, 2.2, dwd[0])
        c.hline(bx - 2, bx + 2, by + 1, org[3])
        c.px(bx - 2, by, org[5])
        c.px(bx - 1, by - 1, sc_hi)
        c.px(bx, by - 1, sc_hi)
        c.px(bx + 1, by - 1, sc_lo)
        c.px(bx, by - 2, sc_hi)
        c.px(bx, by - 3, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w03-des-palm — 48x64px (3x4, Class B)
# 오아시스 대추야자 나무(클러스터 잎) — Curved desert date palm crowned with rich
# clustered emerald fronds and golden fruit.
# CRITICAL: Distinct arching feather-like palm frond clusters + ringed curved
# trunk + hanging golden date clusters — NEVER a round blob!
# ---------------------------------------------------------------------------
def make_des_palm() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dwd = R["darkwood"]
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    sol = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]

    # Ground contact shadow & oasis sandy root mound (y=54..62, x=12..36)
    c.ellipse(24.0, 58.5, 11.5, 3.6, kur[0])
    c.ellipse(24.0, 57.5, 9.5, 2.8, sol[1])
    c.ellipse(23.5, 57.0, 7.8, 2.1, cha[4])
    c.hline(18, 26, 56, cha[6])
    # Small oasis desert stones & grass tufts beside root flare
    c.rect(14, 56, 17, 58, dwd[0])
    c.px(15, 57, cha[5])
    c.px(16, 57, cha[4])
    for gx, gy in ((17, 56), (18, 55), (30, 56), (31, 55)):
        c.vline(gx, gy - 2, gy, grn[3] if gx < 24 else fol[3])
        c.px(gx, gy - 3, grn[5] if gx < 24 else fol[4])

    # --- Helper for Arching Feathery Pinnate Date-Palm Frond ---
    def draw_palm_frond(
        p0: tuple[float, float],
        p1: tuple[float, float],
        p2: tuple[float, float],
        *,
        leaf_len: float,
        droop: float,
        is_bright: bool,
        is_back: bool,
    ) -> None:
        """Plot curved central rachis + individual separated pinnate feather leaflets."""
        # Choose emerald palette ramp tier by depth & top-left sun
        if is_back:
            c_out = fol[0]
            c_dark = fol[1]
            c_mid = fol[2]
            c_hi = fol[3]
            c_spine = fol[4]
        elif is_bright:
            c_out = fol[0]
            c_dark = fol[3]
            c_mid = grn[3]
            c_hi = fol[5]
            c_spine = fol[6]
        else:
            c_out = fol[0]
            c_dark = fol[2]
            c_mid = fol[3]
            c_hi = fol[4]
            c_spine = fol[5]

        # Sample Bezier spine
        spine_pts: list[tuple[float, float]] = []
        steps = 36
        for i in range(steps + 1):
            t = i / steps
            mt = 1.0 - t
            bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            spine_pts.append((bx, by))

        # Draw separated pinnate feather leaflets along the spine (leaving clear air gaps!)
        pinna_ts = [0.16, 0.27, 0.38, 0.49, 0.60, 0.71, 0.82, 0.92]
        for idx_p, t in enumerate(pinna_ts):
            mt = 1.0 - t
            bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            # Tangent vector
            tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
            ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
            tlen = max(0.001, math.hypot(tx, ty))
            ux, uy = tx / tlen, ty / tlen
            # Two perpendicular pinnae swept slightly forward toward tip + gravity droop
            taper = math.sin(math.pi * (0.15 + 0.78 * t))
            plen = max(2.2, leaf_len * taper)
            for side in (-1.0, 1.0):
                nx = -uy * side * 0.82 + ux * 0.48
                ny = ux * side * 0.82 + uy * 0.48 + droop
                nlen = max(0.001, math.hypot(nx, ny))
                nx, ny = nx / nlen, ny / nlen
                steps_l = max(2, int(round(plen)))
                for s in range(1, steps_l + 1):
                    lx = int(round(bx + nx * s))
                    ly = int(round(by + ny * s))
                    if s == steps_l:
                        col = c_out if is_back else c_dark
                    elif s == 1:
                        col = c_hi if (ny < 0 or lx < 24) else c_mid
                    else:
                        col = c_mid if (idx_p % 2 == 0 or ny < 0) else c_dark
                    # Outline dark backing 1px below leaflet for crisp separation
                    if c.get_alpha(lx, ly + 1) == 0:
                        c.px(lx, ly + 1, c_out)
                    c.px(lx, ly, col)

        # Draw crisp central rachis/midrib on top of leaflets
        for i, (bx, by) in enumerate(spine_pts):
            ix, iy = int(round(bx)), int(round(by))
            if c.get_alpha(ix, iy + 1) == 0:
                c.px(ix, iy + 1, c_out)
            c.px(ix, iy, c_spine if i < 26 else c_hi)

    # --- 1) Back-layer Fronds (behind trunk crown & fruit) ---
    crown = (24.0, 19.0)
    # Top-left ascending frond
    draw_palm_frond(crown, (16.0, 7.0), (6.0, 5.0), leaf_len=4.6, droop=0.25, is_bright=False, is_back=True)
    # Top-center-up crown frond
    draw_palm_frond(crown, (22.0, 6.0), (25.0, 2.0), leaf_len=4.2, droop=0.15, is_bright=False, is_back=True)
    # Top-right ascending frond
    draw_palm_frond(crown, (32.0, 7.0), (42.0, 6.0), leaf_len=4.6, droop=0.30, is_bright=False, is_back=True)

    # --- 2) Curved Segmented Ringed Date-Palm Trunk (y=20..57) ---
    for y in range(20, 58):
        t = (y - 20) / 37.0  # 0 at crown, 1 at root base
        # Graceful S/C desert lean: swings left around mid-trunk, flares back to center at roots
        cx_t = 24.0 - 3.3 * math.sin(math.pi * (t ** 0.85))
        half_w = 2.1 + 1.8 * (t ** 1.25) + (0.8 if t > 0.88 else 0.0)
        x0 = int(round(cx_t - half_w))
        x1 = int(round(cx_t + half_w))
        ring_mod = (y - 20) % 3  # Distinct horizontal/chevron leaf-scar rings every 3px!

        c.px(x0, y, dwd[0])
        c.px(x1, y, dwd[0])
        for x in range(x0 + 1, x1):
            rel = (x - cx_t) / max(1.0, half_w)
            # Chevron diamond bark scar pattern
            is_scar_groove = (ring_mod == 0) or (ring_mod == 1 and abs(x - int(round(cx_t))) <= 1)
            if is_scar_groove:
                col = sol[2] if rel < -0.1 else (sol[1] if rel < 0.4 else dwd[1])
            else:
                if rel < -0.35:
                    col = cha[6]  # Sun-baked top-left bark highlight
                elif rel < 0.15:
                    col = cha[5]
                elif rel < 0.55:
                    col = sol[3]
                else:
                    col = sol[1]
            c.px(x, y, col)

    # Fibrous woven leaf-base husk collar right under frond heart (y=19..23)
    for dy, hw in enumerate((4, 3, 3, 2)):
        yy = 19 + dy
        c.hline(24 - hw, 24 + hw, yy, dwd[0])
        for x in range(25 - hw, 24 + hw):
            c.px(x, yy, cha[5] if (x + yy) % 2 == 0 else sol[2])

    # --- 3) Lower Weeping Outer Fronds ---
    # Lower-left drooping frond sweeping out to (3, 28)
    draw_palm_frond(crown, (11.0, 16.0), (3.0, 28.0), leaf_len=5.0, droop=0.55, is_bright=True, is_back=False)
    # Lower-right drooping frond sweeping out to (44, 29)
    draw_palm_frond(crown, (37.0, 17.0), (44.0, 29.0), leaf_len=5.0, droop=0.55, is_bright=False, is_back=False)

    # --- 4) Hanging Golden Date Fruit Clusters (left x=16..21, right x=26..31, y=20..31) ---
    for side, bx_c in ((-1, 18), (1, 29)):
        # Arching golden-orange fruit stalk emerging from crown
        c.line(24 + side * 2, 20, bx_c, 23, org[3])
        c.px(bx_c, 22, org[5])
        # Cluster of individual plump golden dates (berries with crisp outline & highlight)
        date_offsets = [
            (0, 0), (-2, 1), (1, 1), (-1, 3), (2, 3), (-2, 5), (0, 5), (1, 6), (-1, 7)
        ]
        for dx, dy in date_offsets:
            qx, qy = bx_c + dx, 23 + dy
            c.rect(qx - 1, qy, qx + 1, qy + 2, dwd[0])
        for idx_d, (dx, dy) in enumerate(date_offsets):
            qx, qy = bx_c + dx, 23 + dy
            c.px(qx, qy, cha[7] if (side < 0 or idx_d % 2 == 0) else org[5])
            c.px(qx, qy + 1, org[4] if side < 0 else org[3])

    # --- 5) Sunlit Foreground Sweeping Palm Fronds ---
    # Sweeping upper-left hero frond -> (2, 15)
    draw_palm_frond(crown, (12.0, 10.0), (2.0, 15.0), leaf_len=5.4, droop=0.42, is_bright=True, is_back=False)
    # Sweeping upper-right hero frond -> (45, 16)
    draw_palm_frond(crown, (36.0, 11.0), (45.0, 16.0), leaf_len=5.2, droop=0.45, is_bright=False, is_back=False)
    # Front-left forward-arching frond -> (11, 32)
    draw_palm_frond((23.0, 19.0), (16.0, 21.0), (11.0, 32.0), leaf_len=4.2, droop=0.50, is_bright=True, is_back=False)
    # Front-right forward-arching frond -> (36, 32)
    draw_palm_frond((25.0, 19.0), (32.0, 21.0), (36.0, 32.0), leaf_len=4.2, droop=0.50, is_bright=False, is_back=False)

    # Crown center bright emerald sprout highlight
    c.px(23, 17, grn[5])
    c.px(24, 18, fol[6])
    c.px(24, 19, fol[5])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w03-des-well — 48x48px (3x3, Class A)
# 사막 돌 아치 오아시스 우물·물통 — Sun-baked sandstone desert well with timber
# pulley and leather waterskins.
# ---------------------------------------------------------------------------
def make_des_well() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    sol = R["soil"]
    brk = R["brick"]
    flw = R["floorwood"]
    ced = R["cedar"]
    gls = R["glass"]
    tel = R["teal"]
    stl = R["steel"]

    # Ground contact shadow & wet dark-sand splash beside well base
    c.ellipse(23.5, 39.5, 19.5, 5.8, kur[0])
    c.ellipse(32.0, 42.5, 7.5, 2.5, sol[1])
    c.ellipse(32.0, 42.5, 5.0, 1.5, tel[1])  # spilled oasis water sheen

    # --- Circular 3/4 Sun-Baked Sandstone Well Curb (cx=23.5, top cy=29.0, bottom cy=38.5) ---
    cx, cy_top, cy_bot = 23.5, 29.0, 37.5
    rx_out, ry_out = 15.5, 6.8
    # Vertical cylindrical sandstone masonry wall
    for y in range(int(cy_top), int(cy_bot + ry_out) + 2):
        for x in range(int(cx - rx_out) - 1, int(cx + rx_out) + 2):
            dx = (x - cx) / rx_out
            if abs(dx) > 1.0:
                continue
            y_rim_front = cy_top + ry_out * math.sqrt(max(0.0, 1.0 - dx * dx))
            y_base_front = cy_bot + ry_out * math.sqrt(max(0.0, 1.0 - dx * dx))
            if y_rim_front - 0.5 <= y <= y_base_front + 0.5:
                if abs(dx) > 0.93 or y >= y_base_front - 0.4:
                    c.px(x, y, dwd[0])
                else:
                    # Courser ashlar sandstone blocks with staggered mortar joints
                    course = int((y - y_rim_front) // 4)
                    mortar_h = int(y - y_rim_front) % 4 == 0
                    ang_slot = int((dx + 1.0) * 6.0 + (0.5 if course % 2 else 0.0))
                    mortar_v = abs(((dx + 1.0) * 6.0 + (0.5 if course % 2 else 0.0)) - ang_slot) < 0.11
                    if mortar_h or mortar_v:
                        col = cha[2] if dx < 0.2 else cha[1]
                    else:
                        if dx < -0.45:
                            col = cha[7] if course % 2 == 0 else aka[6]
                        elif dx < 0.15:
                            col = cha[6] if course % 2 == 0 else cha[5]
                        elif dx < 0.60:
                            col = cha[4]
                        else:
                            col = cha[3]
                    c.px(x, y, col)

    # 3/4 Top Elliptical Sandstone Rim & Coping Stones
    c.ellipse(cx, cy_top, rx_out + 0.6, ry_out + 0.6, dwd[0])
    for y in range(int(cy_top - ry_out) - 1, int(cy_top + ry_out) + 2):
        for x in range(int(cx - rx_out) - 1, int(cx + rx_out) + 2):
            dx = (x - cx) / rx_out
            dy = (y - cy_top) / ry_out
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                ang = math.atan2(dy, dx)
                joint = any(abs(ang - j) < 0.07 for j in (-2.6, -1.8, -1.0, -0.2, 0.5, 1.3, 2.1, 2.8))
                if r2 > 0.88:
                    col = dwd[0]
                elif joint:
                    col = cha[3]
                elif dx + dy < -0.25:
                    col = aka[7]
                elif dx + dy < 0.35:
                    col = cha[7]
                else:
                    col = cha[5]
                c.px(x, y, col)

    # --- Inner Well Shaft & Shimmering Turquoise Oasis Water ---
    rx_in, ry_in = 10.5, 4.4
    c.ellipse(cx, cy_top, rx_in + 0.6, ry_in + 0.5, dwd[0])
    for y in range(int(cy_top - ry_in), int(cy_top + ry_in) + 1):
        for x in range(int(cx - rx_in), int(cx + rx_in) + 1):
            dx = (x - cx) / rx_in
            dy = (y - cy_top) / ry_in
            if dx * dx + dy * dy <= 1.0:
                # Upper crescent is shadowed inner sandstone wall; lower crescent is oasis water!
                if dy < -0.15:
                    col = cha[1] if ((x + y) % 3 != 0) else cha[2]
                else:
                    col = gls[3] if dx < 0.2 else tel[2]
                    if abs(dy - 0.25) < 0.18 and -0.5 < dx < 0.3:
                        col = gls[5]  # water ripple highlight
                c.px(x, y, col)

    # --- Timber & Sandstone Pulley Arch Frame ---
    # Left & Right stout timber uprights socketed into well curb (x=10..13 and x=34..37, y=7..30)
    for px0, is_left in ((10, True), (34, False)):
        c.rect(px0, 7, px0 + 3, 30, dwd[0])
        c.vline(px0 + 1, 8, 29, flw[4] if is_left else flw[3])
        c.vline(px0 + 2, 8, 29, flw[2] if is_left else flw[1])
        # Sandstone socket collar at curb
        c.rect(px0 - 1, 27, px0 + 4, 30, dwd[0])
        c.hline(px0, px0 + 3, 28, cha[6] if is_left else cha[5])
        c.hline(px0, px0 + 3, 29, cha[4] if is_left else cha[3])

    # Horizontal windlass roller axle & iron crank handle (y=16..18)
    c.rect(13, 16, 34, 18, dwd[0])
    c.hline(14, 33, 16, cha[6])
    c.hline(14, 33, 17, flw[2])
    # Coiled hemp rope wound around central drum (x=20..27, y=15..19)
    c.rect(20, 15, 27, 19, dwd[0])
    for rx in range(21, 27):
        c.px(rx, 16, cha[7] if rx % 2 == 0 else cha[5])
        c.px(rx, 17, cha[5] if rx % 2 == 0 else cha[4])
        c.px(rx, 18, sol[2])
    # Forged iron hand-crank on right upright (x=37..42, y=16..22)
    c.hline(37, 40, 17, kur[0])
    c.vline(40, 17, 21, kur[0])
    c.hline(40, 42, 21, dwd[0])
    c.px(38, 17, stl[4])
    c.px(40, 19, stl[3])
    c.px(41, 21, flw[4])

    # Sun-bleached sandstone & timber desert arch canopy at top (x=6..41, y=2..10)
    c.rect(7, 5, 40, 9, dwd[0])
    c.rect(9, 3, 38, 5, dwd[0])
    # Terracotta/sandstone sun-roof tiles in 3/4 view
    c.hline(10, 37, 4, aka[7])
    for rx in range(8, 40):
        rib = (rx - 8) % 3 == 0
        c.px(rx, 5, cha[7] if not rib else aka[5])
        c.px(rx, 6, aka[6] if not rib else aka[4])
        c.px(rx, 7, aka[5] if not rib else aka[3])
    # Timber crossbeam soffit (y=8)
    c.hline(8, 39, 8, flw[3])
    # Carved wooden pulley wheel hanging under center beam (x=22..25, y=9..13)
    c.rect(22, 9, 25, 13, dwd[0])
    c.rect(23, 10, 24, 12, org[4])
    # Hemp rope descending into wooden water bucket suspended over well opening
    c.vline(23, 13, 22, dwd[0])
    c.vline(24, 13, 22, cha[6])

    # Suspended wooden water bucket brimful of sparkling oasis water (x=20..27, y=21..28)
    c.rect(20, 22, 27, 28, dwd[0])
    c.line(20, 22, 23, 19, kur[1])
    c.line(27, 22, 24, 19, kur[1])
    for y in range(23, 28):
        c.px(21, y, flw[4])
        c.px(22, y, flw[3])
        c.px(23, y, flw[3])
        c.px(24, y, flw[2])
        c.px(25, y, flw[1])
        c.px(26, y, flw[1])
    c.hline(21, 26, 25, stl[3])  # iron hoop
    # Turquoise water surface inside suspended bucket
    c.hline(21, 26, 22, gls[5])
    c.px(22, 22, gls[6])
    c.px(25, 22, tel[3])

    # --- Foreground Props: Plump Stitched Leather Waterskins (left) & Clay Pitcher (right) ---
    # Two leather camel-travel waterskins leaning at front-left (x=4..15, y=33..44)
    # Larger back waterskin
    c.ellipse(9.0, 39.5, 4.5, 4.2, dwd[0])
    c.ellipse(9.0, 39.5, 3.5, 3.2, sol[3])
    c.ellipse(8.2, 38.8, 2.0, 1.8, sol[4])
    c.px(8, 38, cha[6])
    # Brass neck nozzle & crimson cord tie on top of waterskin
    c.rect(7, 33, 10, 36, dwd[0])
    c.px(8, 34, org[5])
    c.px(9, 34, org[3])
    c.hline(8, 9, 35, brk[3])
    # Stitched leather seam + shoulder strap loop
    c.line(6, 40, 11, 41, sol[1])
    c.line(5, 37, 4, 41, cha[5])

    # Smaller front leather pouch/waterskin tucked beside it (x=11..16, y=38..44)
    c.ellipse(13.5, 41.5, 3.0, 2.6, dwd[0])
    c.ellipse(13.5, 41.5, 2.0, 1.7, brk[4])
    c.px(13, 41, brk[5])
    c.px(13, 39, org[4])

    # Right foreground terracotta water pitcher sitting beside spilled water (x=35..42, y=34..43)
    c.ellipse(38.5, 39.5, 3.6, 3.8, dwd[0])
    c.ellipse(38.5, 39.5, 2.6, 2.8, aka[4])
    c.px(37, 38, aka[6])
    c.px(38, 38, aka[5])
    c.rect(37, 34, 40, 36, dwd[0])
    c.hline(38, 39, 35, aka[6])
    c.px(38, 34, gls[4])
    # Small ear handle
    c.px(42, 37, dwd[0])
    c.px(42, 38, aka[3])
    c.px(42, 39, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w03-des-cart — 64x48px (4x3, Class A)
# 비단·향료 실은 사막 상단 천막 수레 — Canvas-hooped desert caravan supply cart
# tied with water jugs and rugs.
# ---------------------------------------------------------------------------
def make_des_cart() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    red = R["red"]
    mpl = R["maple"]
    nav = R["navy"]
    tel = R["teal"]
    sol = R["soil"]
    flw = R["floorwood"]
    ced = R["cedar"]
    stl = R["steel"]

    # Ground contact shadow beneath cart bed, wheels, and front prop post
    c.ellipse(35.0, 42.5, 24.5, 3.5, kur[0])
    c.ellipse(12.0, 41.5, 7.0, 2.0, kur[0])

    # Far-side wooden spoked wheel peeking behind front-left of cart bed (cx=23, cy=35, r=6.5)
    c.ellipse(23.0, 35.0, 6.8, 6.8, dwd[0])
    c.ellipse(23.0, 35.0, 5.6, 5.6, flw[1])
    c.ellipse(23.0, 35.0, 4.2, 4.2, kur[0])
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        c.line(23, 35, int(round(23 + 5 * math.cos(rad))), int(round(35 + 5 * math.sin(rad))), flw[2])
    c.ellipse(23.0, 35.0, 1.8, 1.8, org[2])

    # --- Forward Hitch Shafts & Rest Prop Post (left front, x=2..18, y=30..42) ---
    # Back hitch shaft
    c.line(16, 30, 5, 34, dwd[0])
    c.line(16, 31, 5, 35, flw[2])
    # Front hitch shaft (3/4 closer to viewer)
    c.line(17, 33, 3, 38, dwd[0])
    c.line(17, 34, 3, 39, flw[4])
    c.line(17, 35, 4, 39, dwd[0])
    # Crossbar yoke connecting shafts
    c.line(5, 34, 4, 38, dwd[0])
    c.line(6, 34, 5, 38, cha[6])
    # Vertical wooden rest prop leg holding parked cart level (x=11..13, y=35..42)
    c.rect(11, 35, 13, 42, dwd[0])
    c.vline(12, 36, 41, flw[3])

    # --- Heavy Timber Cart Bed & Side Slatted Frame (x=14..58, y=24..35) ---
    c.rect(14, 25, 58, 35, dwd[0])
    # Top edge of side rail
    c.hline(15, 57, 26, flw[4])
    # Planked side body with vertical iron-bolted stakes
    for y in range(27, 34):
        col = flw[3] if y in (27, 30) else (dwd[2] if y == 29 else flw[2])
        c.hline(15, 57, y, col)
    for sx in (17, 25, 33, 41, 49, 56):
        c.vline(sx, 26, 34, dwd[0])
        c.vline(sx + 1, 26, 34, cha[5])
        c.px(sx + 1, 28, stl[4])
        c.px(sx + 1, 32, stl[3])

    # --- Canvas-Hooped Arched Caravan Canopy (x=16..58, y=5..26) ---
    # Front 3/4 arched opening on left (cx_open=21, y=7..25) + long arched roof body extending right to x=57
    # First fill main canvas barrel vault (x=20..57, y=5..25)
    for x in range(20, 58):
        # Perspective drop slightly from front-left to rear-right
        arch_top = 5 + int(round((x - 20) * 0.04))
        # Hoop rib positions every 9px create subtle scalloped taut canvas ridges!
        hoop_dist = min(abs(x - hx) for hx in (21, 30, 39, 48, 56))
        is_rib = hoop_dist == 0
        is_valley = hoop_dist >= 3
        c.px(x, arch_top, dwd[0])
        for y in range(arch_top + 1, 26):
            ty = (y - arch_top) / max(1.0, float(25 - arch_top))
            if y >= 22:
                # Crimson-and-gold woven Silk Road border trim along bottom skirt of canvas!
                if y == 22:
                    col = org[5] if x < 42 else org[4]
                elif y == 25:
                    col = dwd[0]
                else:
                    col = red[3] if ((x + y) % 3 != 0) else org[4]
                    if x > 48:
                        col = mpl[2] if ((x + y) % 3 != 0) else org[3]
            else:
                # Sun-bleached desert cream-ochre canvas shaded from bright top-left to warm mid-shadow bottom-right
                if is_rib:
                    col = aka[7] if ty < 0.45 else (cha[7] if ty < 0.78 else cha[5])
                elif is_valley:
                    col = cha[6] if ty < 0.35 else (cha[5] if ty < 0.72 else cha[4])
                else:
                    col = aka[7] if (ty < 0.30 and x < 45) else (cha[7] if ty < 0.62 else cha[5])
                if x >= 55:
                    col = cha[4] if ty > 0.4 else cha[5]
            c.px(x, y, col)
    # Right rear curved boundary outline of canvas canopy
    for y in range(7, 26):
        rx_end = 57 if 10 <= y <= 24 else (56 if y in (8, 9, 25) else 55)
        c.px(rx_end, y, dwd[0])
        if rx_end < 57:
            c.hline(rx_end + 1, 57, y, None)

    # --- 3/4 Front Arched Canopy Mouth & Visible Silk/Spice Cargo Inside (x=15..25, y=6..25) ---
    # Outer bent timber front hoop arch
    for y in range(6, 26):
        dy = (y - 16.0) / 10.0
        span = int(round(5.2 * math.sqrt(max(0.0, 1.0 - max(0.0, -dy) ** 2)))) if y < 16 else 5
        x_l = 20 - span
        x_r = 20 + min(4, span)
        c.px(x_l, y, dwd[0])
        c.px(x_l + 1, y, cha[6] if y < 18 else flw[3])
        c.px(x_r, y, dwd[0])
        for x in range(x_l + 2, x_r):
            # Dark shaded interior behind hoop
            c.px(x, y, dwd[0] if y < 12 else mpl[0])

    # Stacked colorful Silk Road cargo visible inside open front mouth (x=16..23, y=13..25)
    # Burlap spice sack at bottom-left
    c.rect(16, 19, 20, 24, sol[3])
    c.hline(16, 19, 19, cha[6])
    # Bolts of royal indigo, turquoise, and crimson silk stacked neatly
    c.rect(19, 20, 23, 24, nav[2])
    c.hline(19, 22, 20, nav[4])
    c.rect(17, 16, 22, 19, red[3])
    c.hline(17, 21, 16, red[4])
    c.px(19, 17, org[5])
    c.rect(18, 13, 22, 15, tel[3])
    c.hline(18, 21, 13, tel[5])

    # --- Lashed External Caravan Gear on Side of Cart ---
    # 1) Rolled patterned Persian rug tied horizontally along side rail (x=25..47, y=23..28)
    c.rect(25, 23, 47, 28, dwd[0])
    for x in range(26, 45):
        pat = (x - 26) % 4
        c.px(x, 24, red[4] if pat != 0 else org[5])
        c.px(x, 25, red[3] if pat != 2 else nav[3])
        c.px(x, 26, mpl[2] if pat != 0 else org[3])
        c.px(x, 27, mpl[1])
    # Spiral rug end on right (x=45..46) + ropes lashing it at x=30 and x=41
    c.px(45, 25, cha[7])
    c.px(46, 25, red[3])
    c.px(45, 26, org[4])
    for lx in (30, 41):
        c.vline(lx, 23, 28, cha[7])
        c.vline(lx + 1, 23, 28, sol[2])
    # Fringe on left end of rolled rug
    c.px(24, 24, cha[7])
    c.px(24, 26, cha[7])

    # 2) Hanging terracotta water jugs in rope nets (front corner x=14..20, rear corner x=50..56)
    for jx, jy in ((17, 30), (53, 29)):
        c.line(jx, jy - 5, jx, jy - 2, cha[6])  # hanging rope
        c.ellipse(jx, jy + 1, 3.2, 3.5, dwd[0])
        c.ellipse(jx, jy + 1, 2.2, 2.5, aka[4])
        c.px(jx - 1, jy, aka[6])
        c.px(jx, jy, aka[5])
        # Rope net crisscross
        c.px(jx - 1, jy + 2, cha[6])
        c.px(jx + 1, jy + 1, cha[5])
        # Neck & cork
        c.rect(jx - 1, jy - 3, jx + 1, jy - 1, dwd[0])
        c.px(jx, jy - 2, cha[7])

    # --- Large Foreground 8-Spoked Wooden Caravan Wheel (cx=36, cy=36, r=8.5) ---
    wx, wy = 36, 36
    # Outer forged-iron tire & heavy timber felloe rim
    for y in range(wy - 9, wy + 10):
        for x in range(wx - 9, wx + 10):
            dist = math.hypot(x - wx, y - wy)
            if 6.3 <= dist <= 8.8:
                if dist >= 8.0 or dist <= 6.8:
                    c.px(x, y, dwd[0])
                elif dist >= 7.5:
                    c.px(x, y, stl[3] if (x + y < wx + wy) else kur[2])
                else:
                    c.px(x, y, flw[4] if (x + y < wx + wy) else flw[2])

    # 8 Crisp wooden spokes radiating from central hub
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        x_end = int(round(wx + 6.4 * math.cos(rad)))
        y_end = int(round(wy + 6.4 * math.sin(rad)))
        c.line(wx, wy, x_end, y_end, flw[3] if ang_deg in (135, 180, 225, 270) else flw[2])
    # Brass-banded wooden axle hub
    c.ellipse(wx, wy, 2.8, 2.8, dwd[0])
    c.ellipse(wx, wy, 1.8, 1.8, org[4])
    c.px(wx - 1, wy - 1, org[5])
    c.px(wx, wy, dwd[1])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w03-des-hook — 48x32px (3x2, Class A)
# 서역 찻집 쿠션·황동 주전자 좌석 — Plush patterned desert floor cushions
# surrounding a hammered brass tea tray.
# ---------------------------------------------------------------------------
def make_des_hook() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    red = R["red"]
    mpl = R["maple"]
    nav = R["navy"]
    tel = R["teal"]
    gls = R["glass"]

    # Ground contact shadow
    c.ellipse(23.5, 21.5, 20.5, 8.5, kur[0])

    # Woven octagonal desert floor mat beneath tea seating cluster (x=6..41, y=12..29)
    c.ellipse(23.5, 20.5, 17.5, 7.8, mpl[0])
    c.ellipse(23.5, 20.5, 16.2, 6.8, nav[1])
    c.ellipse(23.5, 20.5, 14.5, 5.8, org[3])
    c.ellipse(23.5, 20.5, 13.2, 5.0, mpl[2])

    # --- Helper for Plush Tufted Silk Floor Cushion in 3/4 Perspective ---
    def draw_cushion(x0: int, y0: int, x1: int, y1: int, ramp: list[RGBA], acc: RGBA, pip: RGBA) -> None:
        # Rounded plump cushion silhouette
        c.rect(x0 + 1, y0, x1 - 1, y1, dwd[0])
        c.rect(x0, y0 + 1, x1, y1 - 1, dwd[0])
        y_split = y1 - 3  # 3/4 top cushion face vs plump front side bolster
        # Top cushion face
        for y in range(y0 + 1, y_split):
            for x in range(x0 + 1, x1):
                if (x in (x0 + 1, x1 - 1)) and (y in (y0 + 1, y_split - 1)):
                    continue
                is_border = (x == x0 + 2 or x == x1 - 2 or y == y0 + 1)
                if is_border and (x + y) % 2 == 0:
                    col = pip
                elif (x + y) < (x0 + x1 + y0 + y_split) // 2 - 1:
                    col = ramp[4]
                else:
                    col = ramp[3]
                c.px(x, y, col)
        # Gold piping seam between top face and front bolster side
        c.hline(x0 + 1, x1 - 1, y_split, pip)
        # Front vertical plump bolster face
        for y in range(y_split + 1, y1):
            for x in range(x0 + 1, x1):
                c.px(x, y, ramp[2] if x < (x0 + x1) // 2 else ramp[1])
        # Central tufted button & brocade diamond
        mx, my = (x0 + x1) // 2, (y0 + 1 + y_split) // 2
        c.px(mx, my, pip)
        c.px(mx - 1, my, acc)
        c.px(mx + 1, my, acc)
        c.px(mx, my - 1, acc)
        c.px(mx, my + 1, ramp[1])
        # Golden corner tassels!
        for tx, ty in ((x0, y0 + 1), (x1, y0 + 1), (x0, y1 - 1), (x1, y1 - 1)):
            c.px(tx, ty, org[5] if tx < 24 else org[4])

    # 1) Back-center Royal Crimson & Gold Bolster Cushion (x=15..32, y=3..13)
    draw_cushion(15, 3, 32, 13, red, nav[3], org[5])

    # 2) Left Lapis-Indigo & Turquoise Floor Cushion (x=3..16, y=13..25)
    draw_cushion(3, 13, 16, 25, nav, tel[4], org[4])

    # 3) Right Saffron-Terracotta & Ruby Floor Cushion (x=31..44, y=13..25)
    draw_cushion(31, 13, 44, 25, aka, red[3], org[5])

    # 4) Front-left & front-right small round pouf pillows for extra richness (optional or keep open front welcoming!)
    # Keeping front center open makes the hammered brass tea tray & tall ewer pop with crystal clarity!

    # --- Central Carved Darkwood Stand & Hammered Brass Tea Tray (cx=23.5, cy=19.5) ---
    # Short carved stand feet under tray
    c.rect(18, 22, 29, 25, dwd[0])
    c.px(19, 24, dwd[3])
    c.px(28, 24, dwd[2])
    # Wide round hammered brass tray in 3/4 ellipse (rx=7.5, ry=4.4)
    c.ellipse(23.5, 19.5, 7.6, 4.5, dwd[0])
    c.ellipse(23.5, 19.5, 6.7, 3.7, org[4])
    c.ellipse(23.5, 19.8, 5.5, 2.8, org[3])
    # Scalloped bright rim & hammered specular glints
    for rx in range(18, 28, 2):
        c.px(rx, 16, org[5])
        c.px(rx + 1, 22, cha[7])
    c.px(20, 18, cha[7])
    c.px(26, 20, org[2])

    # --- Tall Slender Silk Road Brass Ewer / Teapot (x=20..27, y=9..20) ---
    # Pear-shaped brass body + flared pedestal foot
    c.rect(22, 18, 25, 20, dwd[0])
    c.hline(22, 25, 19, org[4])
    c.ellipse(23.5, 16.0, 2.8, 3.0, dwd[0])
    c.ellipse(23.5, 16.0, 1.9, 2.2, org[4])
    c.px(22, 15, cha[7])  # gleaming specular highlight
    c.px(23, 15, org[5])
    c.px(24, 16, org[3])
    c.px(23, 16, tel[4])  # inlaid turquoise gem on brass belly!
    # Slender neck & domed finial lid (y=9..13)
    c.rect(22, 10, 25, 13, dwd[0])
    c.vline(23, 10, 13, org[5])
    c.vline(24, 11, 13, org[3])
    c.px(23, 9, dwd[0])
    c.px(23, 10, cha[7])
    # Graceful curved S-spout on left (x=19..21, y=12..16)
    c.line(21, 16, 19, 13, dwd[0])
    c.line(21, 15, 20, 12, org[5])
    c.px(19, 12, cha[7])
    # Looped handle on right (x=26..27, y=12..17)
    c.vline(27, 13, 16, dwd[0])
    c.px(26, 12, org[4])
    c.px(26, 14, dwd[0])
    c.px(26, 16, org[3])

    # Three delicate turquoise-and-gold tea cups arranged on tray
    for cx_cup, cy_cup in ((19, 19), (28, 19), (24, 21)):
        c.rect(cx_cup - 1, cy_cup, cx_cup + 1, cy_cup + 1, dwd[0])
        c.px(cx_cup - 1, cy_cup, gls[6])
        c.px(cx_cup, cy_cup, tel[4])
        c.px(cx_cup, cy_cup + 1, org[4])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w03-des-ruin — 48x48px (3x3, Class A)
# 모래 반쯤 파묻힌 고대 누란 석주 잔해 — Half-buried weathered sandstone ruin
# arch and broken carved column in sand.
# ---------------------------------------------------------------------------
def make_des_ruin() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    sol = R["soil"]
    mid = R["midori"]

    # --- Wind-Sculpted Desert Sand Drift Mound at Base (x=2..45, y=28..45) ---
    c.ellipse(24.0, 38.5, 21.5, 6.8, dwd[0])
    c.ellipse(17.0, 36.5, 14.5, 6.2, dwd[0])
    c.ellipse(31.0, 39.0, 14.0, 5.8, dwd[0])

    for y in range(30, 45):
        for x in range(3, 45):
            d1 = ((x - 24.0) / 20.5) ** 2 + ((y - 38.5) / 5.8) ** 2
            d2 = ((x - 17.0) / 13.5) ** 2 + ((y - 36.5) / 5.2) ** 2
            d3 = ((x - 31.0) / 13.0) ** 2 + ((y - 39.0) / 4.8) ** 2
            if min(d1, d2, d3) <= 1.0:
                # Wind-blown sand dune crest line running diagonally
                crest_y = 35.5 + 0.16 * (x - 15) + 1.2 * math.sin(x * 0.25)
                if y < crest_y - 1.5:
                    col = aka[7] if (x + y) % 5 != 0 else cha[7]
                elif y < crest_y + 0.8:
                    col = cha[7]
                elif y < crest_y + 3.2:
                    # Subtle wind ripple ridges on lee slope
                    col = cha[6] if (y + x // 4) % 2 == 0 else cha[5]
                else:
                    col = cha[4] if y < 42 else sol[3]
                c.px(x, y, col)

    # --- Standing Half-Buried Loulan Sandstone Pillar & Broken Arch (x=7..33, y=3..38) ---
    # 1) Standing Square Carved Pillar Shaft (x=8..19, y=15..37, angled bottom buried in dune!)
    for y in range(15, 38):
        sand_cut = 35 + int(round(0.25 * (19 - 8))) if y > 35 else 99
        if y > 36:
            continue
        c.px(8, y, dwd[0])
        c.px(19, y, dwd[0])
        for x in range(9, 19):
            # 3/4 left/front sunlit face (x=9..15) + shaded right side plane (x=16..18)
            if x == 15:
                col = cha[5]
            elif x > 15:
                col = cha[3] if (y % 6 != 0) else cha[2]
            else:
                col = cha[6] if x <= 11 else cha[5]
                # Carved sunken Loulan scroll/lotus relief panel (x=10..13, y=19..31)
                if 10 <= x <= 13 and 19 <= y <= 31:
                    if x == 10 or y == 19:
                        col = cha[3]
                    elif (x in (11, 12)) and (y in (21, 24, 27, 29)):
                        col = cha[7]
                    else:
                        col = cha[4]
            # Weathering horizontal block joint & diagonal erosion crack
            if y in (23, 30):
                col = cha[2] if x >= 15 else cha[3]
            if (x - 9) == (y - 25) and 9 <= x <= 13:
                col = cha[2]
            c.px(x, y, col)

    # Soft sand drift lapping up over pillar base (y=35..38)
    for x in range(8, 20):
        sy = 36 + (1 if 11 <= x <= 16 else 0)
        c.px(x, sy, cha[7] if x < 15 else cha[6])
        c.px(x, sy + 1, cha[5])

    # 2) Carved Lotus/Stepped Capital atop Pillar (x=6..21, y=11..15)
    c.rect(6, 11, 21, 15, dwd[0])
    c.hline(7, 17, 12, aka[7])  # 3/4 top ledge of capital
    c.hline(18, 20, 12, cha[5])
    # Carved lotus-petal moldings along front of capital
    for x in range(7, 18):
        c.px(x, 13, cha[7] if x % 2 == 1 else cha[4])
        c.px(x, 14, cha[5] if x % 2 == 1 else cha[3])
    for x in range(18, 21):
        c.px(x, 13, cha[3])
        c.px(x, 14, cha[2])

    # 3) Broken Sandstone Arch Voussoirs Springing Right & Ending in Jagged Fracture (x=8..33, y=3..16)
    for y in range(3, 16):
        for x in range(8, 34):
            # Outer arch curve & inner intrados arch curve
            dx = x - 24.0
            dy_top = y - 16.0
            r_out = math.hypot(dx * 0.92, dy_top * 1.15)
            r_in = math.hypot((x - 25.0) * 0.95, (y - 18.0) * 1.15)
            # Fracture cut line on right around x=29..32 (jagged step break!)
            max_x = 32 - ((y * 3) % 3) - (2 if y > 11 else 0)
            if x <= max_x and 9.2 <= r_in and r_out <= 15.6 and y <= 14:
                # 3/4 top plane of arch blocks (near outer top curve) vs front vertical arch face
                is_top_plane = r_out >= 13.4 and y <= 9
                ang = math.atan2(dy_top, dx)
                is_voussoir_joint = any(abs(ang - j) < 0.06 for j in (-2.5, -2.1, -1.75, -1.4, -1.05))
                if r_out >= 14.9 or r_in <= 10.0 or x == max_x or (x == 8 and y <= 11):
                    col = dwd[0]
                elif x >= max_x - 2:
                    # Rough fractured right break face (darker shaded endplane)
                    col = cha[3] if (x + y) % 2 == 0 else cha[2]
                elif is_voussoir_joint:
                    col = cha[3] if is_top_plane else cha[2]
                elif is_top_plane:
                    col = aka[7] if x < 24 else cha[7]
                else:
                    col = cha[6] if x < 20 else cha[5]
                c.px(x, y, col)

    # --- Fallen Broken Fluted Column Drum Half-Buried in Foreground Right (x=23..42, y=27..40) ---
    # Lying angled slightly down-right, lower half submerged in golden sand!
    for idx_s in range(13):
        cx_d = 27.0 + idx_s * 1.05
        cy_d = 32.5 + idx_s * 0.22
        c.ellipse(cx_d, cy_d, 3.6, 4.4, dwd[0] if idx_s in (0, 12) else cha[5])
    # Shade flutes along cylindrical drum body
    for idx_s in range(1, 12):
        cx_d = int(round(27.0 + idx_s * 1.05))
        cy_d = int(round(32.5 + idx_s * 0.22))
        c.px(cx_d, cy_d - 4, dwd[0])
        c.px(cx_d, cy_d - 3, aka[7])  # top sun highlight flute
        c.px(cx_d, cy_d - 2, cha[6])
        c.px(cx_d, cy_d - 1, cha[4])  # flute groove
        c.px(cx_d, cy_d, cha[6])
        c.px(cx_d, cy_d + 1, cha[4])
        c.px(cx_d, cy_d + 2, cha[3])
    # Fractured 3/4 elliptical cross-section on front-left end of fallen column (cx=27, cy=32.5)
    c.ellipse(27.0, 32.5, 3.5, 4.3, dwd[0])
    c.ellipse(27.0, 32.5, 2.5, 3.3, cha[5])
    c.px(26, 31, cha[7])
    c.px(27, 32, cha[3])  # carved center dowel hole in broken column drum!
    c.px(28, 33, cha[4])

    # Re-lap drifting desert sand naturally over bottom edge of fallen column drum (x=25..42, y=35..40)
    for x in range(25, 42):
        sy = 35 + int((x - 25) * 0.22) + (1 if x % 4 == 0 else 0)
        c.px(x, sy, cha[7])
        c.px(x, sy + 1, cha[6])
        c.px(x, sy + 2, cha[5])

    # Dry desert scrub tuft & fallen carved stone fragment at left/center
    c.rect(4, 34, 8, 37, dwd[0])
    c.hline(5, 7, 35, cha[6])
    c.hline(5, 7, 36, cha[4])
    for gx, gy in ((20, 35), (21, 34), (22, 35), (41, 35), (42, 34)):
        c.vline(gx, gy - 2, gy, mid[3])
        c.px(gx, gy - 3, mid[5])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w03-des-sign — 32x32px (2x2, Class A)
# 사막 오아시스 이정표·낙타 해골 — Sun-bleached wooden desert trail marker
# beside dry desert scrub and stones.
# ---------------------------------------------------------------------------
def make_des_sign() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    mpl = R["maple"]
    sol = R["soil"]
    ced = R["cedar"]
    flw = R["floorwood"]
    kin = R["kinari"]
    crm = R["cream"]
    mid = R["midori"]

    # Ground contact shadow & sandy stone mound
    c.ellipse(15.5, 26.5, 13.5, 3.8, kur[0])
    c.ellipse(15.0, 25.5, 11.5, 2.8, sol[2])
    c.hline(8, 22, 25, cha[5])

    # Dry thorny desert scrub bush behind signpost & skull (x=2..9, y=19..26 & x=24..29, y=17..23)
    for bx, by in ((4, 24), (6, 23), (7, 24), (26, 21), (28, 22)):
        c.line(bx, by, bx - 2, by - 4, dwd[0])
        c.line(bx, by, bx + 2, by - 4, mid[2])
        c.px(bx - 1, by - 3, mid[4])
        c.px(bx + 1, by - 3, mid[5])
        c.px(bx, by - 2, cha[5])

    # --- Sun-Bleached Wooden Desert Trail Signpost (x=3..22, y=2..27) ---
    # Vertical notched timber post (x=9..13, y=3..27)
    c.rect(9, 3, 13, 27, dwd[0])
    # 3/4 weathered post top cap
    c.hline(10, 12, 4, ced[6])
    for y in range(5, 26):
        c.px(10, y, ced[5] if y % 4 != 0 else ced[4])
        c.px(11, y, ced[4] if y % 3 != 0 else flw[3])
        c.px(12, y, flw[2])

    # Lower angled directional slat pointing left (x=3..15, y=14..18)
    c.rect(4, 14, 15, 18, dwd[0])
    c.px(3, 16, dwd[0])
    c.px(4, 14, None)
    c.px(4, 18, None)
    c.hline(5, 14, 15, ced[6])  # 3/4 top bevel highlight
    c.hline(4, 14, 16, flw[4])
    c.hline(5, 14, 17, flw[2])
    c.px(7, 16, dwd[1])
    c.px(9, 16, dwd[1])

    # Upper main arrow board pointing right toward oasis (x=4..22, y=7..12)
    c.rect(4, 7, 20, 12, dwd[0])
    # Pointed arrow tip on right (x=20..22, y=8..11)
    c.vline(21, 8, 11, dwd[0])
    c.vline(22, 9, 10, dwd[0])
    c.hline(5, 19, 8, ced[6])  # crisp 1px 3/4 top plank thickness
    for x in range(5, 21):
        c.px(x, 9, cha[7] if x < 15 else ced[5])
        c.px(x, 10, ced[5] if x < 15 else ced[4])
        c.px(x, 11, flw[3])
    c.px(21, 9, ced[5])
    c.px(21, 10, flw[3])
    # Painted crimson/charcoal oasis wave & glyph markings on arrow board
    for gx in (7, 9, 14, 16, 18):
        c.px(gx, 9, red[2] if gx > 12 else dwd[1])
        c.px(gx, 10, mpl[1] if gx > 12 else dwd[1])

    # Braided hemp rope lashing & fluttering torn crimson caravan ribbon (x=9..17, y=11..17)
    c.rect(9, 12, 13, 13, cha[6])
    c.px(11, 12, cha[7])
    # Fluttering crimson silk ribbon tail blown right
    c.line(13, 12, 17, 14, red[3])
    c.line(13, 13, 16, 15, mpl[2])
    c.px(15, 13, red[4])
    c.px(18, 15, red[4])

    # Desert stones braced around base of post (x=6..14, y=23..27)
    c.rect(6, 24, 10, 27, dwd[0])
    c.hline(7, 9, 25, cha[6])
    c.hline(7, 9, 26, cha[4])

    # --- Sun-Bleached Camel Skull Half-Buried in Foreground Right (x=14..28, y=19..29) ---
    # Rounded back cranium & brow ridge (x=20..28, y=19..25)
    c.ellipse(24.0, 22.5, 4.2, 3.2, dwd[0])
    c.ellipse(24.0, 22.2, 3.2, 2.2, kin[4])
    c.hline(22, 25, 20, crm[6])  # bright sun-bleached bone crown!
    c.hline(22, 26, 21, kin[5])
    # Elongated tapering camel snout / nasal bone extending forward-left (x=14..22, y=23..28)
    for step in range(8):
        sx = 21 - step
        sy = 22 + step // 2
        h_snout = 3 if step < 5 else 2
        c.vline(sx, sy - 1, sy + h_snout, dwd[0])
        c.px(sx, sy, crm[6] if step < 5 else kin[5])
        c.px(sx, sy + 1, kin[4] if step < 6 else kin[3])
        if h_snout == 3:
            # Serrated upper molar tooth row along jawbone!
            c.px(sx, sy + 2, cha[6] if step % 2 == 0 else dwd[2])
    # Hollow dark eye orbit socket & dark nasal cavity!
    c.rect(22, 22, 23, 23, dwd[0])
    c.px(21, 22, ced[5])  # zygomatic brow arch highlight
    c.px(16, 25, dwd[0])  # nasal slit
    # Sand lapping around jaw base
    c.hline(16, 25, 28, cha[6])
    c.px(19, 28, cha[7])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w03-des-jar — 32x32px (2x2, Class A)
# 서역 포도주·향유 대형 토기 암포라 — Cluster of tall painted terracotta
# desert amphora jars tied with braided rope.
# ---------------------------------------------------------------------------
def make_des_jar() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    brk = R["brick"]
    org = R["orange"]
    red = R["red"]
    nav = R["navy"]
    tel = R["teal"]
    sol = R["soil"]

    # Ground contact shadow & woven straw amphora cushion rings
    c.ellipse(15.5, 27.5, 13.0, 3.2, kur[0])
    c.ellipse(10.5, 26.5, 5.5, 2.0, cha[4])
    c.ellipse(21.5, 26.5, 5.2, 2.0, cha[3])

    # --- 1) Tall Painted Terracotta Wine Amphora (Left-Back Hero, cx=10.5, y=2..27) ---
    # Twin curved terracotta loop handles (x=3..6 and x=15..18, y=6..13)
    for hx0, hx1, bright in ((3, 6, True), (15, 18, False)):
        c.rect(hx0, 6, hx1, 13, dwd[0])
        c.rect(hx0 + 1, 7, hx1 - 1, 12, aka[5] if bright else aka[3])
        c.rect(hx0 + 1 if not bright else hx0 + 2, 8, hx1 - 2 if not bright else hx1 - 1, 11, None)
        c.px(hx0 + 1, 7, aka[6] if bright else aka[4])

    # Amphora vessel profile from neck (y=4) to tapered base nestled in straw ring (y=26)
    profile_left = [
        (4, 3), (5, 2), (6, 2), (7, 2), (8, 3), (9, 4),
        (10, 5), (11, 6), (12, 6), (13, 6), (14, 6), (15, 6),
        (16, 6), (17, 5), (18, 5), (19, 5), (20, 4), (21, 4),
        (22, 4), (23, 3), (24, 3), (25, 2), (26, 2),
    ]
    cx1 = 10
    for y, hw in profile_left:
        c.px(cx1 - hw - 1, y, dwd[0])
        c.px(cx1 + hw + 1, y, dwd[0])
        for x in range(cx1 - hw, cx1 + hw + 1):
            rel = (x - cx1) / max(1.0, float(hw))
            # Painted Silk Road cobalt-indigo & cream geometric shoulder band (y=11..15)
            if 11 <= y <= 15:
                if y in (11, 15):
                    col = aka[7] if rel < 0.2 else cha[6]
                else:
                    zig = ((x + y) % 3 == 0)
                    if zig:
                        col = org[5] if rel < 0.1 else org[3]
                    else:
                        col = nav[3] if rel < -0.1 else (nav[2] if rel < 0.4 else nav[1])
            elif y == 4:
                # Flared terracotta lip
                col = aka[7] if rel < 0.2 else aka[5]
            else:
                if rel < -0.35:
                    col = aka[6]
                elif rel < 0.15:
                    col = aka[5]
                elif rel < 0.55:
                    col = brk[4]
                else:
                    col = brk[2]
            c.px(x, y, col)
    c.hline(cx1 - 2, cx1 + 2, 27, dwd[0])
    # Crimson-waxed cork stopper crowning the tall amphora (y=2..4)
    c.rect(cx1 - 2, 2, cx1 + 2, 3, dwd[0])
    c.hline(cx1 - 1, cx1 + 1, 2, red[4])
    c.hline(cx1 - 2, cx1 + 2, 3, red[3])
    c.px(cx1 - 1, 3, red[4])

    # --- 2) Medium Turquoise-Collar Scented-Oil Amphora (Right, cx=22, y=7..27) ---
    # Right ear handle
    c.rect(27, 10, 29, 15, dwd[0])
    c.vline(28, 11, 14, brk[4])
    profile_right = [
        (8, 3), (9, 2), (10, 2), (11, 3), (12, 4), (13, 5),
        (14, 5), (15, 6), (16, 6), (17, 6), (18, 5), (19, 5),
        (20, 5), (21, 4), (22, 4), (23, 3), (24, 3), (25, 2), (26, 2),
    ]
    cx2 = 22
    for y, hw in profile_right:
        c.px(cx2 - hw - 1, y, dwd[0])
        c.px(cx2 + hw + 1, y, dwd[0])
        for x in range(cx2 - hw, cx2 + hw + 1):
            rel = (x - cx2) / max(1.0, float(hw))
            if 11 <= y <= 14:
                # Glazed Persian turquoise shoulder collar
                col = tel[4] if rel < -0.1 else (tel[3] if rel < 0.4 else tel[2])
                if y == 14:
                    col = org[4] if rel < 0.2 else org[3]
            elif y == 8:
                col = aka[6] if rel < 0.2 else aka[4]
            else:
                col = brk[5] if rel < -0.25 else (brk[4] if rel < 0.25 else (brk[3] if rel < 0.6 else brk[1]))
            c.px(x, y, col)
    c.hline(cx2 - 2, cx2 + 2, 27, dwd[0])
    # Cork stopper on right amphora (y=6..7)
    c.rect(cx2 - 2, 6, cx2 + 2, 7, dwd[0])
    c.hline(cx2 - 1, cx2 + 1, 7, cha[7])

    # --- 3) Small Front Ochre Perfume Gourd / Flask & Braided Caravan Rope Lashing ---
    # Braided hemp rope wrapping horizontally around both tall jars at y=17..18!
    c.rect(5, 17, 27, 18, dwd[0])
    for rx in range(5, 28):
        c.px(rx, 17, cha[7] if rx % 2 == 0 else cha[5])
        c.px(rx, 18, cha[5] if rx % 2 == 0 else sol[3])

    # Small rounded ochre-glazed flask nestled front-and-center (cx=16, y=15..29)
    c.ellipse(16.0, 23.5, 5.2, 5.2, dwd[0])
    for y in range(19, 29):
        for x in range(11, 22):
            dx = (x - 16.0) / 4.3
            dy = (y - 23.5) / 4.3
            if dx * dx + dy * dy <= 1.0:
                if y == 23:
                    col = red[3] if dx < 0.2 else red[1]
                elif dx + dy < -0.3:
                    col = cha[7]
                elif dx < 0.25:
                    col = cha[6]
                elif dx < 0.65:
                    col = cha[4]
                else:
                    col = cha[3]
                c.px(x, y, col)
    # Narrow flask neck & crimson cloth tie (x=14..18, y=15..19)
    c.rect(14, 15, 18, 19, dwd[0])
    c.hline(15, 17, 16, cha[7])
    c.hline(15, 17, 17, red[4])
    c.hline(15, 17, 18, cha[5])
    # Central rope knot tying the 3-jar cluster together
    c.rect(15, 20, 17, 21, org[4])
    c.px(16, 20, cha[7])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w03-des-mat — 48x32px (3x2, Class C, decal)
# 화려한 서역 기하학 양탄자(바닥) — Walkable ornate crimson, indigo, and gold
# woven Silk Road floor carpet. (Flat Class C decal — zero cast ground shadow)
# ---------------------------------------------------------------------------
def make_des_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    mpl = R["maple"]
    red = R["red"]
    org = R["orange"]
    cha = R["cha"]
    aka = R["aka"]
    nav = R["navy"]
    tel = R["teal"]

    # Knotted woven golden-cream fringes on left (x=1..3) and right (x=44..46) ends
    for y in range(3, 29):
        if y % 2 == 1:
            # Individual knotted carpet tassel strand
            c.px(1, y, cha[7])
            c.px(2, y, aka[7])
            c.px(3, y, cha[5])
            c.px(44, y, cha[5])
            c.px(45, y, aka[7])
            c.px(46, y, cha[6])
        else:
            # Tiny knot head right against carpet selvedge
            c.px(3, y, mpl[0])
            c.px(44, y, mpl[0])

    # Main flat carpet rectangle (x=4..43, y=2..29 -> 40x28px)
    # 1) Outer dark crimson-plum selvedge binding
    c.rect(4, 2, 43, 29, mpl[0])
    c.frame(5, 3, 42, 28, red[2])

    # 2) Outer Guard Border (x=6..41, y=4..27): Golden-ochre & navy stepped geometric band
    c.frame(6, 4, 41, 27, org[4])
    for x in range(6, 42):
        if (x % 2) == 0:
            c.px(x, 4, cha[7])
            c.px(x, 27, org[3])
        else:
            c.px(x, 4, nav[2])
            c.px(x, 27, nav[1])
    for y in range(5, 27):
        c.px(6, y, cha[7] if y % 2 == 0 else nav[2])
        c.px(41, y, org[4] if y % 2 == 0 else nav[1])

    # 3) Wide Royal Lapis-Indigo Floral/Star Main Border (x=7..40, y=5..26, thickness 3px)
    c.rect(7, 5, 40, 26, nav[1])
    # Top & bottom main border rosettes (y=5..7 and y=24..26)
    for rx in range(9, 40, 4):
        for by in (6, 25):
            is_ruby = ((rx // 4) % 2 == 0)
            center_col = org[5] if is_ruby else cha[7]
            petal_col = red[3] if is_ruby else tel[4]
            c.px(rx, by, center_col)
            c.px(rx - 1, by, petal_col)
            c.px(rx + 1, by, petal_col)
            c.px(rx, by - 1, petal_col)
            c.px(rx, by + 1, petal_col)
    # Left & right vertical main border rosettes (x=7..9 and x=38..40)
    for ry in range(9, 24, 4):
        for bx in (8, 39):
            is_ruby = ((ry // 4) % 2 == 1)
            center_col = org[5]
            petal_col = tel[4] if is_ruby else red[3]
            c.px(bx, ry, center_col)
            c.px(bx - 1, ry, petal_col)
            c.px(bx + 1, ry, petal_col)
            c.px(bx, ry - 1, petal_col)
            c.px(bx, ry + 1, petal_col)

    # 4) Inner Gold-and-Turquoise Guard Frame (x=10..37, y=8..23)
    c.frame(10, 8, 37, 23, org[4])
    for x in range(11, 37, 3):
        c.px(x, 8, tel[4])
        c.px(x, 23, tel[3])

    # 5) Deep Persian Crimson Woven Wool Field (x=11..36, y=9..22)
    for y in range(9, 23):
        for x in range(11, 37):
            # Subtle pile-weave checkerboard texture
            col = red[2] if (x + y) % 2 == 0 else mpl[2]
            if (x * 5 + y * 3) % 11 == 0:
                col = red[3]
            c.px(x, y, col)

    # 6) Four Corner Indigo-and-Gold Spandrel Motifs inside Field
    for sx, sy, dx_s, dy_s in ((11, 9, 1, 1), (36, 9, -1, 1), (11, 22, 1, -1), (36, 22, -1, -1)):
        for i in range(5):
            for j in range(5 - i):
                px_x = sx + dx_s * i
                px_y = sy + dy_s * j
                if i + j == 4:
                    c.px(px_x, px_y, org[4])
                elif i == 1 and j == 1:
                    c.px(px_x, px_y, tel[4])
                else:
                    c.px(px_x, px_y, nav[2])

    # 7) Central Stepped Silk Road Diamond Medallion (cx=23.5, cy=15.5)
    for y in range(9, 23):
        for x in range(15, 33):
            # Stepped Manhattan-metric Persian medallion
            md = abs(x - 23.5) * 0.75 + abs(y - 15.5) * 1.15
            if md <= 6.8:
                if md >= 5.9:
                    col = org[5] if (x + y) % 2 == 0 else org[4]
                elif md >= 4.4:
                    col = nav[2] if (x + y) % 2 == 0 else nav[1]
                elif md >= 3.4:
                    col = tel[4]
                elif md >= 2.0:
                    col = red[3] if (x + y) % 2 == 0 else org[4]
                else:
                    col = cha[7] if abs(x - 23.5) < 0.8 and abs(y - 15.5) < 0.8 else org[5]
                c.px(x, y, col)

    # Left & right pendant finials extending horizontally from central medallion (x=14..16 and x=31..33, y=15..16)
    for px_p in (14, 15, 32, 33):
        c.px(px_p, 15, org[5])
        c.px(px_p, 16, org[4])
    c.px(13, 15, tel[4])
    c.px(13, 16, tel[4])
    c.px(34, 15, tel[4])
    c.px(34, 16, tel[4])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet (5x2 grid)
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w03-des-tent", 4, 3, "Class A", make_des_tent),
    ("mu-w03-des-rug", 3, 2, "Class A", make_des_rug),
    ("mu-w03-des-palm", 3, 4, "Class B", make_des_palm),
    ("mu-w03-des-well", 3, 3, "Class A", make_des_well),
    ("mu-w03-des-cart", 4, 3, "Class A", make_des_cart),
    ("mu-w03-des-hook", 3, 2, "Class A", make_des_hook),
    ("mu-w03-des-ruin", 3, 3, "Class A", make_des_ruin),
    ("mu-w03-des-sign", 2, 2, "Class A", make_des_sign),
    ("mu-w03-des-jar", 2, 2, "Class A", make_des_jar),
    ("mu-w03-des-mat", 3, 2, "Class C (decal)", make_des_mat),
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
    cell_w, cell_h = 312, 344
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu03_cliff_pavilion_alchemy_tomb - Batch mu03_b08 Desert Oasis & Silk Road Caravan (4x QA + 1x | murim-wuxia.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 34, 46, 255), outline=(66, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (262 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 24), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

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
