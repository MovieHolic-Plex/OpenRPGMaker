#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for W03 batch w03_b10.

Slug: w03_herbology_forest_grounds / Batch: w03_b10
Title: 야외 캠핑·마법천막·모닥불·바닥데칼 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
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


def _find_repo_root(start: Path) -> Path:
    for p in (start, *start.parents):
        if (p / "harness" / "object-gen-v2" / "palettes" / "fable-city.json").exists():
            return p
    raise FileNotFoundError("Could not locate repo root containing fable-city.json")


REPO_ROOT = _find_repo_root(BATCH_DIR)
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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

    def get_a(self, x: int, y: int) -> int:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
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
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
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
                        self.buf[y, x] = col

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w03-cmp-wiz-tent (4x3 = 64x48, Class A)
# Conical crimson-and-gold striped medieval canvas wizard tent with fluttering pennant.
# ---------------------------------------------------------------------------
def make_wiz_tent() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    red = R["red"]
    mpl = R["maple"]
    aka = R["aka"]
    yel = R["yellow"]
    cre = R["cream"]
    strw = R["straw"]
    wod = R["wood"]
    ced = R["cedar"]
    nav = R["navy"]
    org = R["orange"]
    asp = R["asphalt"]

    cx = 31

    # Soft bottom-right elliptical ground contact shadow
    c.ellipse(33.5, 41.0, 23.0, 5.2, asp[0])
    c.ellipse(34.0, 41.5, 24.0, 5.6, asp[1])
    # Re-darken inner core of contact shadow
    c.ellipse(33.0, 41.0, 22.0, 4.8, asp[0])

    # Guy ropes (back pair) & stakes
    # Left-rear & left-front stakes
    c.line(9, 21, 3, 36, strw[3])
    c.line(11, 24, 5, 42, strw[4])
    # Right-rear & right-front stakes
    c.line(53, 21, 59, 36, strw[2])
    c.line(51, 24, 57, 42, strw[2])

    for sx, sy, hi in [(3, 36, True), (5, 42, True), (59, 36, False), (57, 42, False)]:
        c.shadow_under(sx - 1, sx + 2, sy + 1, sy + 2, asp[0])
        c.vline(sx, sy - 2, sy + 1, wod[4] if hi else wod[2])
        c.vline(sx + 1, sy - 1, sy + 1, wod[1])
        c.px(sx, sy - 2, ced[5] if hi else ced[3])

    # Lower cylindrical tent wall (x=10..52) with curved 3/4 base hem
    wall_x0, wall_x1 = 10, 52
    for x in range(wall_x0, wall_x1 + 1):
        u = (x - cx) / 21.0
        y_top = 22
        y_bot = int(round(39.0 + 4.2 * math.sqrt(max(0.0, 1.0 - u * u))))
        theta = math.asin(max(-1.0, min(1.0, u)))
        gore = min(6, max(0, int((theta + math.pi / 2) / math.pi * 7.0)))
        is_crimson = (gore % 2 == 0)

        # Material-colored soft outer side outlines
        if x == wall_x0:
            c.vline(x, y_top, y_bot, mpl[1])
            continue
        if x == wall_x1:
            c.vline(x, y_top, y_bot, mpl[0])
            continue

        # Choose top-left lit to bottom-right shaded ramp color per vertical panel
        if is_crimson:
            if gore == 0:
                body_c, hi_c, lo_c = red[3], red[4], mpl[2]
            elif gore == 2:
                body_c, hi_c, lo_c = red[3], red[4], red[2]
            elif gore == 4:
                body_c, hi_c, lo_c = red[2], red[3], mpl[2]
            else:
                body_c, hi_c, lo_c = mpl[2], red[2], mpl[1]
        else:
            if gore == 1:
                body_c, hi_c, lo_c = cre[4], cre[5], yel[3]
            elif gore == 3:
                body_c, hi_c, lo_c = yel[3], cre[4], yel[2]
            else:
                body_c, hi_c, lo_c = strw[3], cre[3], strw[2]

        for y in range(y_top, y_bot + 1):
            if y == y_bot:
                c.px(x, y, mpl[0] if u >= 0 else mpl[1])
            elif y == y_bot - 1:
                # Golden brocade hem trim around base of tent
                c.px(x, y, yel[4] if u < -0.1 else (yel[3] if u < 0.4 else yel[1]))
            elif y == y_bot - 2:
                c.px(x, y, lo_c)
            elif y <= y_top + 4:
                c.px(x, y, lo_c)
            elif (x + y) % 11 == 0 and u < 0.2:
                c.px(x, y, hi_c)
            else:
                c.px(x, y, body_c)

    # Vertical stitched panel seams on wall
    for gore_i in range(1, 7):
        th = -math.pi / 2 + (gore_i / 7.0) * math.pi
        sx = int(round(cx + 21.0 * math.sin(th)))
        u = (sx - cx) / 21.0
        yb = int(round(39.0 + 4.2 * math.sqrt(max(0.0, 1.0 - u * u))))
        if sx < 23 or sx > 39:
            c.vline(sx, 25, yb - 2, mpl[1] if u < 0 else mpl[0])

    # Parted front entrance doorway & warm wizard interior (x=23..39, y=26..43)
    for y in range(27, 43):
        for x in range(25, 38):
            if y >= 39:
                # Ornate patterned crimson-navy-gold Persian carpet at threshold
                if y == 42:
                    c.px(x, y, mpl[0])
                elif (x + y) % 3 == 0:
                    c.px(x, y, yel[3])
                elif (x - y) % 4 == 0:
                    c.px(x, y, nav[2])
                else:
                    c.px(x, y, red[2])
            else:
                # Warm lantern-lit interior depth
                dist = math.hypot(x - 29.0, y - 31.0)
                if dist < 3.2:
                    c.px(x, y, yel[4])
                elif dist < 6.0:
                    c.px(x, y, org[3])
                elif dist < 9.0:
                    c.px(x, y, mpl[2])
                else:
                    c.px(x, y, mpl[1])

    # Interior carved wooden center pole + hanging brass fairy lantern + cushioned chest
    c.vline(31, 27, 39, wod[3])
    c.vline(32, 27, 39, wod[1])
    c.hline(31, 32, 32, yel[4])  # brass pole ring
    # Hanging brass lantern inside left of pole
    c.px(29, 28, wod[1])
    c.rect(28, 29, 30, 31, yel[5])
    c.px(29, 30, cre[6])
    c.hline(28, 30, 29, yel[3])
    # Small travel trunk inside right
    c.rect(33, 35, 36, 38, wod[2])
    c.hline(33, 36, 35, ced[4])
    c.px(35, 36, yel[4])

    # Draped tied-back crimson & gold entrance curtains (left x=22..26, right x=36..40)
    for y in range(26, 43):
        t = (y - 26) / 16.0
        # Curtain cinches inward toward outer posts at waist y=34, then flares slightly
        pinch = int(round(2.2 * math.sin(t * math.pi)))
        lx_in = 27 - pinch
        rx_in = 35 + pinch
        # Left drape
        c.hline(22, lx_in, y, red[3])
        c.px(22, y, mpl[1])
        c.px(23, y, red[4])
        c.px(lx_in, y, yel[4])  # gold brocade inner trim
        if lx_in - 1 >= 23:
            c.px(lx_in - 1, y, red[2])
        # Right drape
        c.hline(rx_in, 40, y, mpl[2])
        c.px(rx_in, y, yel[3])  # gold brocade inner trim
        if rx_in + 1 <= 39:
            c.px(rx_in + 1, y, red[2])
        c.px(40, y, mpl[0])

    # Golden cord tie-backs & hanging tassels at waist y=34..37
    c.hline(22, 25, 34, yel[4])
    c.px(23, 35, yel[5])
    c.px(23, 36, org[3])
    c.hline(37, 40, 34, yel[3])
    c.px(39, 35, yel[4])
    c.px(39, 36, org[2])

    # Conical 3/4 bell-pavilion striped canopy roof (y=6..25, 20px tall top plane!)
    def roof_half_w(y_val: float) -> float:
        t = max(0.0, (y_val - 6.0) / 16.0)
        # Gentle medieval bell flare
        return 1.4 + 21.8 * (t ** 0.86)

    def eave_y(x_val: int) -> int:
        u = (x_val - cx) / 23.2
        return int(round(21.0 + 4.2 * math.sqrt(max(0.0, 1.0 - u * u))))

    for x in range(8, 55):
        ey = eave_y(x)
        for y in range(6, ey + 1):
            hw = roof_half_w(y)
            if abs(x - cx) > hw + 0.45:
                continue
            u = (x - cx) / max(hw, 0.8)
            u_clamped = max(-1.0, min(1.0, u))

            # Soft material-colored cone slope outlines
            if abs(x - cx) >= hw - 0.55:
                c.px(x, y, mpl[1] if u < 0 else mpl[0])
                continue

            theta = math.asin(u_clamped)
            gore_f = (theta + math.pi / 2) / math.pi * 7.0
            gore = min(6, max(0, int(gore_f)))
            seam_dist = abs(gore_f - round(gore_f))
            is_crimson = (gore % 2 == 0)

            # Seam line between gores (below tiny apex pinch)
            if y >= 10 and seam_dist < 0.085 and 0 < round(gore_f) < 7:
                c.px(x, y, mpl[1] if u < 0.1 else mpl[0])
                continue

            if is_crimson:
                if gore == 0:
                    col = red[4] if y < 14 else red[3]
                elif gore == 2:
                    col = red[5] if (y < 12 and u < -0.2) else red[4]
                elif gore == 4:
                    col = red[3] if y < 16 else red[2]
                else:
                    col = mpl[2] if y < 15 else mpl[1]
            else:
                if gore == 1:
                    col = cre[6] if y < 12 else (cre[5] if y < 19 else yel[4])
                elif gore == 3:
                    col = yel[5] if y < 12 else (yel[4] if y < 19 else yel[3])
                else:
                    col = cre[3] if y < 13 else (yel[2] if y < 19 else strw[2])

            c.px(x, y, col)

    # Scalloped medieval dagged eave valance & cast shadow on wall below
    for x in range(8, 55):
        ey = eave_y(x)
        u = (x - cx) / 23.2
        tab_idx = (x - 8) // 4
        tab_pos = (x - 8) % 4
        tab_drop = 2 if tab_pos in (1, 2) else 1
        is_red_tab = (tab_idx % 2 == 0)

        # Continuous gold cord piping at eave seam
        cord_c = yel[5] if u < -0.2 else (yel[4] if u < 0.3 else yel[2])
        c.px(x, ey, cord_c)

        # Valance tab body
        if is_red_tab:
            tc = red[4] if u < -0.15 else (red[3] if u < 0.35 else mpl[2])
            bot_c = mpl[2] if u < 0.2 else mpl[0]
        else:
            tc = cre[5] if u < -0.15 else (yel[4] if u < 0.35 else yel[2])
            bot_c = yel[2] if u < 0.2 else strw[1]

        for dy in range(1, tab_drop + 1):
            c.px(x, ey + dy, tc)
        c.px(x, ey + tab_drop + 1, bot_c)

        # Cast eave shadow onto tent wall
        if 11 <= x <= 51:
            c.px(x, ey + tab_drop + 2, mpl[0])

    # Brass apex cap, spire finial & fluttering forked crimson-gold pennant (y=1..6)
    c.hline(30, 32, 6, yel[3])
    c.hline(30, 32, 5, yel[4])
    c.px(31, 5, cre[6])
    c.vline(31, 1, 4, yel[4])
    c.px(31, 1, cre[6])

    # Waving swallowtail pennant streaming to the right (x=32..46, y=1..5)
    for dx in range(1, 15):
        px_x = 31 + dx
        wave = int(round(0.7 * math.sin(dx * 0.6)))
        py_top = 2 + wave
        if dx <= 10:
            c.px(px_x, py_top, yel[4])
            c.px(px_x, py_top + 1, red[4] if dx < 6 else red[3])
            c.px(px_x, py_top + 2, mpl[2] if dx > 5 else red[2])
        else:
            # Forked swallowtail tips
            c.px(px_x, py_top, red[4] if dx < 13 else yel[4])
            c.px(px_x, py_top + 2, red[3] if dx < 13 else yel[3])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w03-cmp-grn-tent (3x3 = 48x48, Class A)
# Pointed dark-emerald canvas pavilion tent with guy ropes and glowing lantern inside.
# ---------------------------------------------------------------------------
def make_grn_tent() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    grn = R["green"]
    mid = R["midori"]
    tel = R["teal"]
    fol = R["foliage"]
    cha = R["cha"]
    wod = R["wood"]
    ced = R["cedar"]
    stl = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    strw = R["straw"]
    asp = R["asphalt"]

    cx = 23.5

    # Soft bottom-right ground contact shadow
    c.ellipse(25.0, 41.0, 17.5, 4.8, asp[0])
    c.ellipse(25.5, 41.5, 18.2, 5.2, asp[1])
    c.ellipse(25.0, 41.0, 16.8, 4.4, asp[0])

    # Guy ropes & wooden stakes at 4 pavilion corners
    ropes = [
        (8, 22, 2, 37, True),
        (15, 25, 6, 43, True),
        (39, 22, 45, 37, False),
        (32, 25, 41, 43, False),
    ]
    for x0, y0, x1, y1, is_left in ropes:
        c.line(x0, y0, x1, y1, strw[4] if is_left else strw[2])
        c.shadow_under(x1 - 1, x1 + 1, y1 + 1, y1 + 2, asp[0])
        c.vline(x1, y1 - 2, y1 + 1, wod[4] if is_left else wod[2])
        c.px(x1, y1 - 2, ced[5] if is_left else ced[3])
        c.px(x1 + (1 if is_left else -1), y1, wod[1])

    # Hexagonal 3-panel lower expedition tent walls (x=9..38, y=23..42)
    # Left angled wall (x=9..16), Center front wall (x=17..30), Right angled wall (x=31..38)
    for x in range(9, 39):
        if x <= 16:
            yb = 38 + (x - 9) // 2
            col = grn[2] if (x + yb) % 5 != 0 else mid[3]
            if x == 9:
                c.vline(x, 23, yb, grn[0])
            else:
                c.vline(x, 23, yb - 1, col)
                c.px(x, yb - 1, cha[3])  # leather mud-skirt reinforcement
                c.px(x, yb, grn[0])
        elif x <= 30:
            yb = 42
            c.vline(x, 25, yb - 1, mid[2] if x < 24 else grn[1])
            c.px(x, yb - 1, cha[2])
            c.px(x, yb, grn[0])
        else:
            yb = 41 - (x - 31) // 2
            if x == 38:
                c.vline(x, 23, yb, mid[0])
            else:
                c.vline(x, 23, yb - 1, grn[1] if x < 35 else mid[1])
                c.px(x, yb - 1, cha[1])
                c.px(x, yb, mid[0])

    # Vertical corner seams & leather corner patches on wall
    c.vline(16, 25, 41, grn[0])
    c.vline(31, 25, 41, mid[0])
    c.rect(35, 37, 37, 39, cha[2])

    # Warm lantern-lit side camp window on left wall (x=11..14, y=29..33)
    c.frame(11, 29, 14, 33, cha[2])
    c.rect(12, 30, 13, 32, yel[4])
    c.px(12, 30, yel[5])
    c.px(13, 32, org[4])

    # Triangular A-frame open front doorway & glowing lantern interior (x=17..30, y=27..42)
    for y in range(28, 43):
        half_open = min(5, 1 + (y - 28) // 2)
        xl = 23 - half_open
        xr = 24 + half_open
        for x in range(xl, xr + 1):
            if y == 42:
                # Warm illuminated threshold groundspill & wooden floor mat
                c.px(x, y, ced[3] if abs(x - 23.5) > 2.5 else yel[3])
            elif y >= 39:
                c.px(x, y, ced[4] if abs(x - 23.5) < 3.0 else wod[3])
            else:
                dist = math.hypot(x - 23.5, y - 32.0)
                if dist < 2.6:
                    c.px(x, y, cre[6])
                elif dist < 4.5:
                    c.px(x, y, yel[4])
                elif dist < 6.8:
                    c.px(x, y, org[3])
                else:
                    c.px(x, y, cha[2])

        # Rolled-back emerald canvas entrance flaps catching warm rim light inside
        c.px(xl - 1, y, fol[5] if y < 38 else grn[3])
        c.px(xl - 2, y, grn[3])
        c.px(xl - 3, y, grn[1])
        c.px(xr + 1, y, fol[4] if y < 38 else grn[2])
        c.px(xr + 2, y, grn[1])
        c.px(xr + 3, y, mid[0])

    # Hanging brass expedition lantern silhouette & bright core inside doorway
    c.vline(23, 28, 29, stl[2])
    c.hline(22, 25, 30, stl[2])
    c.rect(23, 31, 24, 33, cre[6])
    c.px(22, 32, yel[5])
    c.px(25, 32, yel[5])
    c.hline(22, 25, 34, cha[2])
    # Warm golden light spill just outside doorway on ground
    c.hline(21, 26, 43, strw[2])
    c.hline(22, 25, 43, yel[2])

    # Steep pointed 4-faceted dark-emerald pavilion canopy roof (y=5..25, 21px tall!)
    for y in range(5, 26):
        t = (y - 5.0) / 18.0
        hw = 1.0 + 15.8 * (t ** 0.90)
        x_min = int(math.ceil(cx - hw))
        x_max = int(math.floor(cx + hw))
        for x in range(x_min, x_max + 1):
            u = (x - cx) / max(hw, 0.8)
            # Hexagonal roof bottom eave line: side facets end at y=22..24, center facet at y=25
            facet_ey = 25 if abs(u) <= 0.44 else int(round(25 - (abs(u) - 0.44) * 5.4))
            if y > facet_ey:
                continue

            # Soft dark emerald outline on outer slopes
            if x == x_min:
                c.px(x, y, grn[1])
                continue
            if x == x_max:
                c.px(x, y, mid[0])
                continue

            # Tan leather peak reinforcement cap (y=5..8)
            if y <= 8:
                c.px(x, y, cha[5] if u < -0.1 else (cha[4] if u < 0.3 else cha[2]))
                if y == 8:
                    c.px(x, y, cha[1])
                continue

            # 4 faceted hexagonal roof slopes + ridge ribs at u = -0.44, 0.0, +0.44
            if abs(u + 0.44) < 0.06:
                c.px(x, y, grn[4])  # sunlit left ridge rib
            elif abs(u) < 0.045:
                c.px(x, y, mid[4] if y < 16 else grn[2])  # center stitched ridge
            elif abs(u - 0.44) < 0.06:
                c.px(x, y, mid[1])  # shaded right ridge rib
            elif u < -0.44:
                # Direct top-left sunlit emerald facet
                c.px(x, y, grn[4] if (x + y) % 7 == 0 else grn[3])
            elif u < 0.0:
                # Front-left emerald facet
                c.px(x, y, grn[3] if y < 15 else mid[3])
            elif u < 0.44:
                # Front-right shaded emerald facet
                c.px(x, y, tel[2] if y < 14 else grn[1])
            else:
                # Far-right deep shadow facet
                c.px(x, y, mid[1] if y < 14 else grn[0])

    # Tailored hexagonal eave skirt, silver-sage trim piping & brass grommets
    for x in range(8, 40):
        u = (x - cx) / 16.5
        ey = 25 if abs(u) <= 0.44 else int(round(25 - (abs(u) - 0.44) * 5.4))
        pip_c = mid[6] if u < -0.2 else (mid[5] if u < 0.25 else mid[3])
        skirt_c = grn[3] if u < -0.2 else (grn[2] if u < 0.25 else grn[0])
        c.px(x, ey, pip_c)
        c.px(x, ey + 1, skirt_c)
        c.px(x, ey + 2, grn[0] if u < 0.2 else mid[0])

    for gx, gy in [(9, 22), (16, 25), (23, 25), (31, 25), (38, 22)]:
        c.px(gx, gy, yel[4] if gx < 25 else yel[2])

    # Pewter-and-iron spire finial & small teal expedition wind ribbon (y=1..5)
    c.hline(23, 24, 5, stl[3])
    c.vline(23, 1, 4, stl[5])
    c.vline(24, 2, 4, stl[2])
    c.px(23, 1, stl[6])
    # Tiny emerald-teal pennant ribbon
    c.hline(25, 29, 2, tel[4])
    c.hline(25, 31, 3, grn[3])
    c.px(30, 2, tel[3])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w03-cmp-campfire (2x2 = 32x32, Class A)
# Ring of river stones encircling a warm crackling campfire with copper kettle.
# ---------------------------------------------------------------------------
def make_campfire() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    flg = R["flagstone"]
    pav = R["pavement"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    cre = R["cream"]
    brk = R["brick"]
    rft = R["rooftile"]
    stl = R["steel"]
    kur = R["kuro"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow beneath stone ring & iron tripod legs
    c.ellipse(16.0, 23.5, 13.0, 6.2, asp[0])
    c.ellipse(16.5, 24.0, 13.5, 6.4, asp[1])
    c.ellipse(15.5, 23.2, 12.2, 5.6, asp[0])

    # Helper to draw an individual sculpted 3/4 river cobble
    def draw_cobble(cx_s: int, cy_s: int, rx_s: float, ry_s: float, fire_dir: tuple[int, int]) -> None:
        c.ellipse(cx_s, cy_s, rx_s + 0.6, ry_s + 0.6, stn[0])
        c.ellipse(cx_s, cy_s, rx_s, ry_s, stn[3])
        # Top-left daylight highlight
        c.ellipse(cx_s - 0.6, cy_s - 0.7, max(0.8, rx_s * 0.6), max(0.7, ry_s * 0.55), stn[5])
        # Warm firelight rim reflection on inner edge facing fire
        fx = cx_s + fire_dir[0]
        fy = cy_s + fire_dir[1]
        c.px(fx, fy, org[3])
        if rx_s >= 2.2:
            c.px(fx + (1 if fire_dir[0] == 0 else 0), fy, rft[5])

    # Back half of river-stone ring (5 stones along y=16..20)
    back_stones = [
        (6, 20, 2.2, 1.7, (1, 1)),
        (10, 17, 2.4, 1.7, (1, 1)),
        (15, 16, 2.6, 1.7, (0, 1)),
        (20, 17, 2.4, 1.7, (-1, 1)),
        (25, 20, 2.2, 1.7, (-1, 1)),
    ]
    for sx, sy, rx, ry, fdir in back_stones:
        draw_cobble(sx, sy, rx, ry, fdir)

    # Dark ash & glowing charcoal ember pit inside stone ring
    c.ellipse(15.5, 22.0, 9.2, 4.0, dkw[0])
    c.ellipse(15.0, 22.0, 7.6, 3.2, red[1])
    for ex, ey, ec in [
        (10, 22, red[3]), (12, 23, org[4]), (14, 22, yel[4]), (16, 23, org[4]),
        (18, 22, red[3]), (13, 21, org[3]), (17, 21, red[4]), (15, 24, org[3]),
        (11, 23, red[2]), (19, 23, red[2]),
    ]:
        c.px(ex, ey, ec)

    # Crossed split oak firewood logs in fire pit (x=8..21, y=19..24)
    c.line(8, 23, 19, 19, dkw[2])
    c.line(8, 22, 19, 18, wod[3])
    c.line(9, 19, 20, 23, dkw[1])
    c.line(9, 18, 20, 22, wod[4])
    # Pale cut timber end-grains at log tips
    for lx, ly in [(8, 22), (9, 18), (19, 18), (20, 22)]:
        c.px(lx, ly, ced[4])
    # Glowing ember cracks across burning center logs
    for gx, gy, gc in [(13, 20, org[4]), (14, 21, yel[4]), (15, 20, yel[5]), (16, 21, red[4])]:
        c.px(gx, gy, gc)

    # Wrought-iron spit frame / crane straddling the campfire (x=3..28, y=5..26)
    # Left A-frame iron post
    c.line(3, 25, 6, 6, kur[1])
    c.line(4, 25, 6, 7, stl[3])
    c.line(8, 23, 6, 7, kur[2])
    # Right A-frame iron post (set slightly back/right of kettle)
    c.line(28, 24, 25, 6, kur[1])
    c.line(27, 24, 25, 7, stl[2])
    # Horizontal notched iron crossbar (y=5..6, x=5..26)
    c.hline(5, 26, 6, kur[1])
    c.hline(5, 26, 5, stl[4])
    c.px(6, 5, stl[5])
    c.px(25, 5, stl[4])
    # Hanging iron S-hook chain at x=21
    c.vline(21, 7, 9, stl[3])
    c.px(21, 8, stl[5])

    # Crackling multi-tongue campfire flames (centered x=13..14, y=9..22, left of kettle!)
    flame_rows = [
        (21, 10, 18, red[3], 11, 17, org[4], 12, 16, yel[5]),
        (20, 9, 18, red[3], 10, 17, org[4], 12, 15, cre[6]),
        (19, 9, 18, red[4], 10, 16, org[5], 12, 15, cre[6]),
        (18, 10, 17, red[3], 11, 16, yel[4], 12, 15, yel[5]),
        (17, 10, 17, org[3], 11, 16, yel[4], 13, 14, yel[5]),
        (16, 10, 16, red[3], 11, 15, org[5], 13, 14, yel[5]),
        (15, 11, 16, red[4], 12, 15, org[4], 13, 14, yel[4]),
        (14, 11, 15, org[3], 12, 14, org[5], 13, 13, yel[5]),
        (13, 12, 15, red[3], 13, 14, org[4], 13, 13, yel[4]),
        (12, 12, 14, red[4], 13, 13, org[4], 13, 13, org[5]),
        (11, 13, 14, red[3], 13, 13, red[4], 13, 13, org[4]),
        (10, 13, 13, red[3], 13, 13, red[3], 13, 13, red[3]),
    ]
    for y, x0, x1, c_out, m0, m1, c_mid, i0, i1, c_in in flame_rows:
        c.hline(x0, x1, y, c_out)
        c.hline(m0, m1, y, c_mid)
        c.hline(i0, i1, y, c_in)
    # Secondary dancing side lick of flame on left (x=10..11, y=13..15) & right (x=16..17, y=14..16)
    c.px(10, 15, red[4])
    c.px(10, 14, org[4])
    c.px(17, 16, org[4])
    c.px(17, 15, red[3])
    # Rising ember sparks
    c.px(11, 8, org[4])
    c.px(15, 8, yel[5])
    c.px(13, 6, org[3])

    # Suspended burnished copper camp kettle (x=18..26, y=9..18)
    # Iron bail handle (x=19..24, y=9..11)
    c.hline(20, 23, 9, kur[2])
    c.px(19, 10, kur[2])
    c.px(24, 10, kur[1])
    c.px(19, 11, kur[1])
    c.px(24, 11, kur[1])
    # Kettle body outline & plump rounded copper belly (x=18..25, y=12..18)
    c.ellipse(21.5, 15.2, 3.8, 3.2, brk[1])
    c.ellipse(21.5, 15.2, 3.0, 2.5, org[3])
    # Fitted copper lid & brass knob on top (y=11..13)
    c.hline(20, 23, 12, org[4])
    c.hline(20, 23, 13, brk[2])
    c.px(21, 11, yel[4])
    c.px(22, 11, org[3])
    # Specular top-left sun glint + warm bottom-left firelight belly reflection!
    c.px(19, 14, org[5])
    c.px(20, 14, cre[6])
    c.px(20, 15, org[5])
    c.px(19, 16, yel[4])
    c.px(20, 17, org[4])
    c.px(23, 16, brk[3])
    c.px(24, 15, brk[2])
    # Curved copper gooseneck spout on right (x=25..27, y=13..15) + steam wisps
    c.px(25, 15, brk[2])
    c.px(26, 14, org[4])
    c.px(26, 13, org[5])
    c.px(27, 13, brk[3])
    # Delicate steam puffs rising from spout
    c.px(28, 11, cwh[5])
    c.px(29, 10, cwh[4])
    c.px(28, 8, cwh[4])

    # Foreground half of river-stone ring (5 larger stones overlapping pit front, y=22..28)
    front_stones = [
        (5, 23, 2.5, 1.9, (1, -1)),
        (9, 25, 2.7, 2.0, (1, -1)),
        (15, 26, 3.0, 2.0, (0, -1)),
        (21, 25, 2.7, 2.0, (-1, -1)),
        (26, 23, 2.5, 1.9, (-1, -1)),
    ]
    for sx, sy, rx, ry, fdir in front_stones:
        draw_cobble(sx, sy, rx, ry, fdir)
        # Extra foreground stone underside depth
        c.px(sx, int(round(sy + ry - 0.5)), flg[1])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w03-cmp-log-seat (3x1 = 48x16, Class A)
# Rough-hewn timber log bench sitting beside a folded tartan wool camp blanket.
# ---------------------------------------------------------------------------
def make_log_seat() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    cre = R["cream"]
    mos = R["moss"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    nav = R["navy"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(4, 13, 45, 14, asp[0])
    c.hline(6, 44, 15, asp[1])

    # Notched cross-log support chocks underneath at x=8..13 and x=34..39
    for cx0 in (8, 34):
        c.rect(cx0, 11, cx0 + 5, 14, dkw[1])
        c.rect(cx0 + 1, 11, cx0 + 4, 13, wod[2])
        c.px(cx0 + 1, 12, wod[4])
        c.px(cx0, 13, mos[2])
        c.px(cx0 + 5, 13, mos[3])

    # Main rough-hewn timber log cylinder (x=2..44, y=2..12)
    for x in range(6, 44):
        # Slight organic hand-hewn contour at back bark line
        y_back = 2 if (x % 13 != 0) else 3
        c.px(x, y_back, dkw[2])
        # 3/4 Debarked adze-planed upper seating plane (y=3..7 -> 5px deep flat-ish top!)
        c.px(x, 3, ced[6] if x < 36 else ced[5])  # sunlit rear-top chamfer
        c.px(x, 4, ced[5])
        c.px(x, 5, ced[4] if (x % 7 != 0) else ced[5])
        c.px(x, 6, ced[5] if x < 30 else ced[4])
        c.px(x, 7, cre[4] if x < 28 else ced[5])  # crisp front top edge catching light
        # Peeled inner cambium transition strip (y=8)
        c.px(x, 8, ced[3])
        # Rough bark front elevation (y=9..11) + bottom shadow outline (y=12)
        c.px(x, 9, wod[3] if (x % 5 != 0) else wod[4])
        c.px(x, 10, wod[2] if ((x + 2) % 6 != 0) else dkw[3])
        c.px(x, 11, dkw[2])
        c.px(x, 12, dkw[0])

    # Woodgrain streaks & oval heartwood knots on sunlit top seat
    c.hline(10, 16, 5, ced[3])
    c.hline(19, 24, 4, ced[4])
    c.px(13, 5, wod[4])
    c.px(22, 6, wod[4])
    # Tiny moss flecks along lower bark near chocks
    for mx, my, mc in [(9, 11, mos[3]), (10, 10, mos[2]), (38, 11, mos[2]), (39, 11, mos[3])]:
        c.px(mx, my, mc)

    # Right tapered log butt end (x=43..45, y=3..11)
    c.vline(43, 3, 11, wod[2])
    c.vline(44, 4, 10, dkw[2])
    c.vline(45, 5, 9, dkw[1])
    c.px(43, 4, ced[3])

    # Left visible cut end-grain ellipse (x=2..6, y=3..12) with concentric annual rings!
    c.ellipse(4.0, 7.5, 2.3, 4.6, dkw[1])
    c.ellipse(4.0, 7.5, 1.7, 3.7, ced[5])
    c.vline(3, 5, 10, ced[6])
    c.vline(5, 5, 10, ced[4])
    c.vline(4, 6, 9, ced[3])
    c.px(4, 7, wod[3])  # heartwood pith
    c.px(4, 8, wod[2])  # tiny radial pith check

    # Folded crimson-gold-navy tartan wool camp blanket draped over right-center (x=25..37, y=2..13)
    # Left 2px shows thick folded wool profile edge
    for y in range(2, 13):
        is_top = (y <= 7)
        for x in range(25, 38):
            if x == 25 or x == 37:
                c.px(x, y, mpl[1] if is_top else mpl[0])
                continue
            # Tartan weave pattern (foreshortened on top plane y=2..7, vertical drape on y=8..12)
            xm = (x - 26) % 4
            ym = (y - 2) % 3 if is_top else (y - 7) % 4
            if xm == 1 and ym == 1:
                col = cre[5] if is_top else cre[3]
            elif xm == 1:
                col = yel[4] if is_top else yel[2]
            elif ym == 1:
                col = yel[4] if is_top else yel[3]
            elif xm == 3 and ym == 2:
                col = nav[2] if is_top else nav[1]
            else:
                col = (red[4] if x < 31 else red[3]) if is_top else (red[2] if x < 31 else mpl[2])
            c.px(x, y, col)

        # Highlight the 90-degree front fold crest at y=7
        if y == 7:
            c.hline(26, 36, 7, red[4])
            c.px(27, 7, cre[5])
            c.px(31, 7, cre[5])
            c.px(35, 7, yel[4])

    # Folded double-layer crease detail on left edge (x=26) + cream fringe tassels along bottom y=13
    c.hline(26, 36, 2, mpl[2])
    c.px(26, 5, mpl[1])
    for fx in range(26, 37, 2):
        c.px(fx, 13, cre[5] if fx < 32 else cre[3])
        if fx + 1 <= 36:
            c.px(fx + 1, 13, mpl[0])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w03-cmp-supply (2x2 = 32x32, Class A)
# Travelers camp stack of strapped leather rucksack, rolled bedroll, and wooden crate.
# ---------------------------------------------------------------------------
def make_supply() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    stl = R["steel"]
    cha = R["cha"]
    flw = R["floorwood"]
    grn = R["green"]
    mid = R["midori"]
    cre = R["cream"]
    kin = R["kinari"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    strw = R["straw"]
    asp = R["asphalt"]

    # Ground contact shadow under crate & rucksack
    c.rect(4, 25, 19, 27, asp[0])
    c.ellipse(22.0, 27.5, 8.2, 2.8, asp[0])
    c.ellipse(22.5, 28.0, 8.5, 2.8, asp[1])
    c.ellipse(22.0, 27.5, 7.6, 2.3, asp[0])

    # 1. Left-rear slatted wooden supply crate (x=2..18, y=7..25)
    c.rect(2, 7, 18, 25, dkw[1])
    # 3/4 Top plank lid (y=7..13 -> 7px deep top plane)
    c.rect(3, 8, 17, 12, ced[5])
    c.hline(3, 17, 8, ced[4])
    c.hline(3, 17, 10, ced[3])  # plank seam
    c.hline(3, 17, 11, ced[5])
    c.hline(3, 17, 13, ced[6])  # crisp sunlit front lip
    # Iron corner L-brackets on crate lid
    for bx, by in [(2, 7), (17, 7), (2, 13), (17, 13)]:
        c.px(bx, by, stl[2])
        c.px(bx + (1 if bx == 2 else -1), by, stl[4])

    # Front crate elevation (y=14..24): frame stiles, recessed slats, diagonal timber brace
    c.hline(3, 17, 14, dkw[2])  # eave shadow under lid lip
    c.rect(3, 15, 17, 24, wod[2])
    # Recessed slat gaps
    for sy in (17, 20, 22):
        c.hline(5, 15, sy, dkw[1])
    # Outer timber frame posts & bottom rail
    c.vline(3, 15, 24, ced[4])
    c.vline(4, 15, 24, ced[3])
    c.vline(16, 15, 24, wod[3])
    c.hline(3, 17, 15, ced[4])
    c.hline(3, 17, 24, wod[3])
    # Diagonal brace across crate face
    c.line(5, 23, 15, 16, ced[4])
    c.line(5, 24, 16, 16, ced[3])
    # Iron nail studs
    for nx, ny in [(4, 16), (4, 23), (16, 16)]:
        c.px(nx, ny, stl[5])

    # Small tied canvas grain/herb sack perched on top-left of crate (x=4..10, y=3..10)
    c.ellipse(7.0, 7.5, 3.2, 2.6, kin[0])
    c.ellipse(7.0, 7.4, 2.5, 2.0, cre[4])
    c.px(6, 6, cre[5])
    c.px(7, 6, cre[6])
    # Cinched neck & red twine tie at y=4..5
    c.hline(6, 8, 5, red[3])
    c.hline(6, 8, 4, cre[4])
    c.px(7, 3, cre[5])

    # 2. Plump strapped brown-leather traveler's rucksack (x=13..28, y=12..28)
    # Main leather sack body
    c.ellipse(20.5, 21.0, 7.6, 7.5, cha[0])
    c.ellipse(20.5, 21.0, 6.8, 6.7, cha[3])
    # Flatten bottom slightly so it sits grounded
    c.rect(15, 24, 26, 27, cha[2])
    c.hline(15, 26, 28, cha[0])
    # Left sunlit leather shoulder highlight & right deep leather shade
    for y in range(15, 26):
        c.px(15, y, cha[4])
        c.px(16, y, cha[5] if y < 21 else cha[4])
        c.px(25, y, cha[2])
        c.px(26, y, cha[1])

    # Bulging right-side canteen pocket + coiled hemp rope loop (x=26..30, y=15..25)
    c.rect(27, 19, 29, 24, cha[0])
    c.rect(27, 20, 28, 23, cha[3])
    c.px(27, 20, cha[4])
    # Coiled rope hung on side hook (x=26..29, y=14..18)
    c.frame(27, 14, 29, 18, strw[1])
    c.vline(27, 15, 17, strw[4])
    c.vline(28, 14, 18, strw[3])

    # Bulging lower front pouch (x=16..24, y=21..26)
    c.frame(16, 22, 24, 26, cha[1])
    c.rect(17, 22, 23, 25, cha[4])
    c.hline(17, 23, 22, cha[5])

    # Domed 3/4 top leather weather-flap covering upper rucksack (x=14..26, y=12..19)
    c.ellipse(20.2, 16.0, 6.4, 3.8, cha[1])
    c.ellipse(20.2, 15.8, 5.6, 3.1, flw[3])
    c.ellipse(19.5, 15.0, 4.0, 2.0, flw[4])
    c.hline(17, 21, 14, cha[6])  # bright top-left leather sheen
    c.hline(15, 25, 19, cha[1])  # scalloped flap lip
    c.hline(16, 24, 20, cha[0])  # cast shadow under flap

    # Twin vertical tan-leather buckle straps & gleaming brass buckles
    for sx in (17, 23):
        c.vline(sx, 13, 26, strw[3] if sx == 17 else ced[3])
        c.vline(sx + 1, 13, 26, ced[2])
        # Brass buckle at y=19..20
        c.rect(sx, 19, sx + 1, 20, yel[4])
        c.px(sx, 19, cre[6])

    # 3. Rolled emerald-wool bedroll strapped horizontally atop rucksack (x=13..28, y=6..12)
    c.rect(14, 6, 27, 12, grn[0])
    c.hline(15, 26, 7, mid[5])  # top-left sunlit wool highlight
    c.hline(15, 26, 8, grn[3])
    c.hline(15, 26, 9, grn[2])
    c.hline(15, 26, 10, grn[1])
    c.hline(15, 26, 11, mid[1])
    # Rounded right end of bedroll
    c.vline(28, 7, 11, grn[0])
    c.vline(27, 7, 11, grn[1])
    # Left visible spiral cross-section end of rolled blanket (x=13..16, y=7..11)
    c.ellipse(14.5, 9.0, 2.0, 2.6, grn[0])
    c.ellipse(14.5, 9.0, 1.4, 1.9, cre[4])
    c.px(14, 8, cre[5])
    c.px(15, 9, grn[2])  # spiral swirl center
    c.px(14, 9, grn[3])
    # Twin leather cinch straps wrapping the bedroll at x=18 and x=24
    for bx in (18, 24):
        c.vline(bx, 6, 12, cha[4])
        c.px(bx, 6, cha[5])
        c.px(bx, 9, yel[4])  # tiny brass cinch buckle

    return c


# ---------------------------------------------------------------------------
# 6. wz-w03-cmp-post-sgn (1x2 = 16x32, Class A)
# Carved rune-topped wooden camp perimeter stake emitting a faint protective spark.
# ---------------------------------------------------------------------------
def make_post_sgn() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    stn = R["stone"]
    mos = R["moss"]
    fol = R["foliage"]
    gls = R["glass"]
    tel = R["teal"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(8.5, 28.5, 5.2, 2.0, asp[0])
    c.hline(5, 13, 30, asp[1])

    # Earthen mossy stone base footing (x=3..12, y=24..29)
    c.ellipse(7.5, 27.2, 4.5, 2.0, mos[1])
    # Left & right wedging stones
    c.rect(3, 25, 6, 28, stn[1])
    c.rect(4, 25, 5, 27, stn[4])
    c.px(4, 25, stn[5])
    c.rect(9, 26, 12, 29, stn[0])
    c.rect(10, 26, 11, 28, stn[3])
    c.px(10, 26, stn[4])

    # Tapered carved dark-oak ward stake shaft (x=5..10, y=5..27)
    for y in range(9, 28):
        c.px(5, y, dkw[1])
        c.px(6, y, wod[4] if y < 22 else wod[3])  # sunlit left bevel
        c.px(7, y, wod[3] if y < 24 else wod[2])  # front rune face
        c.px(8, y, wod[2])
        c.px(9, y, wod[1])  # shaded right bevel
        c.px(10, y, dkw[0])

    # Foreground moss tufts lapping against base of post
    for mx, my, mc in [(5, 27, mos[3]), (6, 28, mos[4]), (7, 28, fol[3]), (8, 28, mos[2]), (9, 27, mos[3])]:
        c.px(mx, my, mc)

    # 3/4 Chamfered obelisk-crown rune head (x=4..11, y=3..9)
    c.hline(7, 8, 3, dkw[2])
    c.hline(6, 9, 4, dkw[1])
    c.hline(6, 7, 4, ced[6])  # top-left sunlit facet
    c.px(8, 4, ced[4])
    for y, x0, x1 in [(5, 5, 10), (6, 4, 11), (7, 4, 11), (8, 5, 10)]:
        c.px(x0, y, dkw[1])
        c.px(x1, y, dkw[0])
        for x in range(x0 + 1, x1):
            if x <= 6:
                c.px(x, y, ced[5] if y <= 6 else ced[4])
            elif x <= 8:
                c.px(x, y, wod[4] if y == 5 else wod[3])
            else:
                c.px(x, y, wod[2] if y <= 6 else wod[1])
    # Embedded glowing ward crystal facet in the carved head (x=7..8, y=6..7)
    c.px(7, 6, gls[6])
    c.px(8, 6, gls[5])
    c.px(7, 7, gls[5])
    c.px(8, 7, tel[3])

    # Hammered copper-brass binding collar at y=10..11 + fluttering ward talisman ribbon
    c.hline(5, 10, 10, yel[2])
    c.px(6, 10, cre[6])
    c.px(7, 10, yel[5])
    c.px(8, 10, yel[4])
    c.hline(5, 10, 11, org[2])
    c.px(6, 11, yel[4])
    c.px(7, 11, org[4])
    # Small crimson-and-gold cloth ward ribbon hanging on left (x=3..4, y=11..16)
    c.px(4, 11, red[4])
    c.px(3, 12, red[4])
    c.px(4, 12, red[2])
    c.px(3, 13, yel[4])
    c.px(4, 13, red[3])
    c.px(3, 14, red[3])
    c.px(2, 15, red[2])
    c.px(3, 15, yel[3])

    # Carved glowing arcane rune sigil down the oak shaft (x=6..9, y=13..21)
    # Soft cyan inner wood aura around rune grooves
    for rx, ry in [(6, 14), (9, 15), (6, 18), (9, 19), (7, 22)]:
        c.px(rx, ry, gls[3])
    # Crisp glowing rune stave & branches (Algiz/Fehu inspired protective ward glyph)
    for ry in range(13, 22):
        c.px(7, ry, gls[6] if ry in (14, 15, 17, 18) else gls[5])
    c.px(6, 13, gls[5])
    c.px(8, 14, gls[6])
    c.px(9, 13, tel[4])
    c.px(8, 17, gls[6])
    c.px(9, 16, tel[5])
    c.px(6, 17, tel[4])
    c.px(8, 20, gls[4])

    # Faint protective arcane sparks hovering around the ward stake
    # Spark 1: top-left cross twinkle
    c.px(2, 6, gls[6])
    c.px(1, 6, gls[4])
    c.px(3, 6, tel[4])
    c.px(2, 5, gls[4])
    c.px(2, 7, tel[3])
    # Spark 2: upper-right warm-cyan spark
    c.px(13, 4, cre[6])
    c.px(12, 4, gls[5])
    c.px(13, 3, gls[4])
    c.px(13, 5, tel[4])
    # Spark 3: lower-right mote
    c.px(13, 13, gls[5])
    c.px(12, 14, tel[3])
    # Spark 4: crown mote
    c.px(7, 1, gls[5])
    c.px(8, 1, tel[3])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w03-cmp-picnic (3x2 = 48x32, Class C, decal=True)
# Walkable red-and-cream tartan picnic blanket laid with wicker basket and apple pie.
# ---------------------------------------------------------------------------
def make_picnic() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    red = R["red"]
    mpl = R["maple"]
    cre = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]
    org = R["orange"]
    nav = R["navy"]
    strw = R["straw"]
    ced = R["cedar"]
    wod = R["wood"]
    whi = R["white"]
    cwh = R["coolwhite"]
    brk = R["brick"]
    grn = R["green"]
    fol = R["foliage"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Organic slightly wavy cloth bounds (x=4..43, y=5..27) so it reads as soft fabric on grass
    def top_edge(x: int) -> int:
        return 5 + (1 if x in (13, 14, 29, 30, 31) else 0)

    def bot_edge(x: int) -> int:
        return 27 - (1 if x in (10, 11, 24, 25, 39, 40) else 0)

    # Woven red-and-cream Scottish tartan blanket surface
    for x in range(4, 44):
        yt = top_edge(x)
        yb = bot_edge(x)
        for y in range(yt, yb + 1):
            # Cut bottom-right corner slightly for a folded-over dog-ear flap!
            if (x - 39) + (y - 23) >= 6:
                continue

            # Soft dark-crimson fabric border outline
            if y == yt or x == 4:
                c.px(x, y, mpl[1])
                continue
            if y == yb or x == 43:
                c.px(x, y, mpl[0])
                continue

            # Foreshortened 3/4 tartan weave (8px horizontal x 6px vertical repeat)
            xm = (x - 4) % 8
            ym = (y - 5) % 6
            # Subtle diagonal cloth ripple shading across grass undulations
            ripple = 1 if ((x + y * 2) % 17 < 5) else 0

            if xm in (2, 3) and ym in (2, 3):
                col = cre[6] if ripple else cre[5]
            elif xm in (2, 3):
                col = cre[4] if (ym != 5) else kin[3]
            elif ym in (2, 3):
                col = cre[4] if (xm != 7) else kin[3]
            elif xm == 6 and ym == 5:
                col = yel[4]
            elif xm == 6 or ym == 5:
                col = nav[2] if ripple else mpl[1]
            elif xm == 0 or ym == 0:
                col = red[4] if ripple else red[3]
            else:
                col = red[3] if ripple else mpl[3]

            c.px(x, y, col)

    # Folded-up dog-ear corner at bottom-right (x=39..43, y=23..26) showing cream underside lining
    dog_ear = [(39, 26), (40, 25), (41, 24), (42, 23), (40, 26), (41, 25), (42, 24)]
    for dx, dy in dog_ear:
        c.px(dx, dy, cre[4] if (dx + dy) % 2 == 0 else cre[5])
    c.line(39, 26, 42, 23, kin[2])
    c.line(40, 26, 43, 23, mpl[0])

    # Soft 1px ground contact shadow under bottom & right cloth edge
    for x in range(5, 41):
        c.shadow_under(x, x, bot_edge(x) + 1, bot_edge(x) + 1, asp[0])

    # Delicate knotted cream-wool fringe tassels along left (x=2..3) & right (x=44..45) ends
    for y in range(7, 26, 2):
        c.px(2, y, cre[5])
        c.px(3, y, cre[4])
        c.px(3, y + 1, strw[2])
        if y <= 22:
            c.px(44, y, cre[4])
            c.px(45, y, cre[3])
            c.px(44, y + 1, strw[1])

    # --- Prop 1: Woven Wicker Picnic Hamper (upper-left x=7..19, y=3..14) ---
    # Soft cast shadow of basket onto tartan blanket
    for y in range(13, 16):
        for x in range(8, 21):
            c.px(x, y, mpl[0] if y == 14 else mpl[1])

    # Front wicker basket body (x=8..18, y=8..13)
    c.rect(8, 8, 18, 13, wod[1])
    for y in range(9, 13):
        for x in range(9, 18):
            weave = (x + y) % 2 == 0
            if x < 13:
                c.px(x, y, strw[4] if weave else ced[3])
            else:
                c.px(x, y, ced[3] if weave else strw[2])

    # 3/4 Double-hinged wicker top lid (x=7..19, y=4..8)
    c.rect(7, 4, 19, 8, wod[2])
    for y in range(5, 8):
        for x in range(8, 19):
            weave = (x + y) % 2 == 0
            c.px(x, y, strw[5] if weave else ced[4])
    c.hline(8, 18, 8, strw[5])  # sunlit front lid rim

    # Peeking red-and-white gingham cloth corner under right lid (x=17..20, y=8..10)
    c.px(18, 8, whi[6])
    c.px(19, 8, red[4])
    c.px(19, 9, whi[5])
    c.px(20, 9, red[3])

    # Twin brown leather clasp straps & brass buckles + arched wicker handle
    for sx in (10, 16):
        c.vline(sx, 7, 11, wod[1])
        c.px(sx, 10, yel[4])
    # Center handle arch across top lid
    c.vline(13, 3, 8, wod[2])
    c.vline(12, 3, 7, ced[5])
    c.hline(12, 14, 2, ced[5])

    # Corked amber glass pumpkin-juice / cider bottle beside basket (x=21..23, y=7..14)
    c.px(22, 7, ced[4])  # cork
    c.px(22, 8, gls[5])  # glass neck
    c.rect(21, 9, 23, 13, org[2])
    c.vline(21, 9, 13, gls[5])  # glass highlight
    c.px(22, 10, org[4])
    c.px(22, 11, yel[4])
    c.hline(21, 23, 14, mpl[0])

    # --- Prop 2: Golden Lattice-Crust Apple Pie on Porcelain Dish (x=26..38, y=11..20) ---
    # Soft shadow on blanket under pie dish
    c.ellipse(32.5, 16.5, 6.2, 3.8, mpl[0])
    # White ceramic pie dish rim
    c.ellipse(32.0, 15.5, 6.0, 3.8, cwh[1])
    c.ellipse(32.0, 15.4, 5.4, 3.3, whi[6])
    # Fluted golden-baked outer pie crust
    c.ellipse(32.0, 15.2, 4.5, 2.7, org[3])
    c.ellipse(32.0, 15.1, 3.9, 2.2, yel[4])
    # Spiced crimson-apple filling & crisscross lattice pastry strips
    for py in range(13, 18):
        for px_i in range(28, 36):
            dx = (px_i - 32.0) / 3.7
            dy = (py - 15.1) / 2.0
            if dx * dx + dy * dy <= 1.0:
                if (px_i + py) % 2 == 0:
                    c.px(px_i, py, yel[5] if px_i < 32 else org[4])
                else:
                    c.px(px_i, py, red[3] if py < 16 else brk[3])
    # Cut missing slice wedge at lower-right of pie showing porcelain plate
    c.px(34, 16, whi[4])
    c.px(35, 16, whi[5])
    c.px(34, 17, cwh[2])

    # Small served saucer with slice of apple pie (x=21..25, y=17..20)
    c.ellipse(23.0, 19.0, 2.4, 1.5, cwh[1])
    c.ellipse(23.0, 18.8, 1.9, 1.1, whi[6])
    c.px(22, 18, org[4])
    c.px(23, 18, yel[5])
    c.px(23, 19, red[3])

    # --- Prop 3: Glossy Red & Green Apples on Lower-Left Blanket (x=11..19, y=18..23) ---
    # Red apple (x=11..14, y=18..21)
    c.hline(12, 14, 22, mpl[0])
    c.ellipse(12.5, 19.8, 1.8, 1.6, red[1])
    c.ellipse(12.4, 19.6, 1.3, 1.2, red[4])
    c.px(12, 19, cre[6])  # glossy dot
    c.px(13, 18, fol[4])  # tiny leaf

    # Green apple (x=15..18, y=19..22)
    c.hline(16, 18, 23, mpl[0])
    c.ellipse(16.5, 20.8, 1.8, 1.6, grn[1])
    c.ellipse(16.4, 20.6, 1.3, 1.2, fol[5])
    c.px(16, 20, cre[6])
    c.px(17, 19, wod[3])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w03-cmp-leaves (2x2 = 32x32, Class C, decal=True)
# Walkable ground decal of crisp scattered amber and russet autumn oak leaves.
# ---------------------------------------------------------------------------
def make_leaves() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    mpl = R["maple"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    strw = R["straw"]
    ced = R["cedar"]
    wod = R["wood"]
    cha = R["cha"]

    # Helper to stamp crisp lobed 3/4 autumn oak/maple leaves in 4 orientations
    def draw_leaf(lx: int, ly: int, style: int, hi: RGBA, mid: RGBA, lo: RGBA, edge: RGBA) -> None:
        if style == 0:
            # Horizontal-right lobed oak leaf (6x4)
            for dx, dy, col in [
                (-3, 0, wod[2]),  # petiole stem
                (-2, 0, hi), (-2, 1, edge),
                (-1, -1, hi), (-1, 0, hi), (-1, 1, mid), (-1, 2, edge),
                (0, -1, hi), (0, 0, yel[5] if hi == yel[4] else hi), (0, 1, mid), (0, 2, edge),
                (1, -1, mid), (1, 0, mid), (1, 1, lo), (1, 2, edge),
                (2, 0, mid), (2, 1, lo), (3, 0, edge),
            ]:
                c.px(lx + dx, ly + dy, col)
        elif style == 1:
            # Diagonal down-right broad maple/oak leaf (5x5)
            for dx, dy, col in [
                (-2, -2, wod[2]),
                (-1, -1, hi), (0, -2, hi), (0, -1, hi), (1, -1, mid),
                (-2, 0, hi), (-1, 0, hi), (0, 0, mid), (1, 0, lo), (2, 0, edge),
                (-1, 1, mid), (0, 1, lo), (1, 1, lo), (2, 1, edge),
                (0, 2, edge), (1, 2, edge),
            ]:
                c.px(lx + dx, ly + dy, col)
        elif style == 2:
            # Horizontal-left curled autumn leaf (6x4)
            for dx, dy, col in [
                (3, 0, wod[2]),
                (-2, 0, hi), (-1, -1, hi), (-1, 0, hi), (-1, 1, lo),
                (0, -1, hi), (0, 0, mid), (0, 1, lo), (0, 2, edge),
                (1, -1, mid), (1, 0, mid), (1, 1, lo), (1, 2, edge),
                (2, 0, lo), (2, 1, edge),
            ]:
                c.px(lx + dx, ly + dy, col)
        else:
            # Compact 4x3 stray fluttered leaf
            for dx, dy, col in [
                (-1, 0, hi), (0, -1, hi), (0, 0, mid), (1, 0, lo),
                (-1, 1, mid), (0, 1, lo), (1, 1, edge), (2, 0, edge),
            ]:
                c.px(lx + dx, ly + dy, col)

    # Small fallen mossy oak twig underneath center drift
    c.line(10, 21, 18, 24, wod[1])
    c.line(11, 21, 17, 23, wod[3])
    c.line(15, 22, 17, 20, wod[2])

    # Palette themes: russet-crimson, bright amber-orange, golden-yellow, dry ochre-brown
    RUSSET = (mpl[5], mpl[4], mpl[2], mpl[0])
    SCARLET = (red[5], red[4], red[2], mpl[1])
    AMBER = (org[5], org[4], org[2], org[0])
    GOLD = (yel[5], yel[4], org[3], yel[1])
    OCHRE = (strw[4], ced[4], ced[2], cha[1])

    # Organic wind-swept crescent drift + natural stray outlier leaves (transparent grass gaps!)
    leaves_spec = [
        # Outlier leaves
        (5, 6, 3, AMBER),
        (24, 5, 2, RUSSET),
        (27, 11, 0, GOLD),
        (4, 16, 1, SCARLET),
        (6, 25, 0, OCHRE),
        (26, 26, 3, AMBER),
        (14, 27, 2, RUSSET),
        # Main sweeping drift (upper-left -> center -> lower-right)
        (9, 9, 0, RUSSET),
        (13, 8, 1, GOLD),
        (11, 12, 2, AMBER),
        (16, 11, 0, SCARLET),
        (14, 15, 1, OCHRE),
        (19, 14, 2, GOLD),
        (10, 17, 3, AMBER),
        (16, 18, 0, RUSSET),
        (22, 17, 1, AMBER),
        (19, 20, 2, SCARLET),
        (24, 21, 0, GOLD),
        (21, 23, 3, OCHRE),
    ]
    for lx, ly, st, theme in leaves_spec:
        draw_leaf(lx, ly, st, *theme)

    # Two tiny fallen oak acorns nestled near the drift
    # Acorn 1 at (19, 9)
    c.px(19, 9, wod[1])
    c.px(20, 9, wod[2])
    c.px(19, 10, ced[5])
    c.px(20, 10, ced[3])
    # Acorn 2 at (9, 21)
    c.px(8, 21, wod[1])
    c.px(9, 21, ced[5])
    c.px(9, 22, ced[3])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w03-cmp-snow-pt (2x2 = 32x32, Class C, decal=True)
# Walkable ground decal of light snowdrifts and boot tracks.
# ---------------------------------------------------------------------------
def make_snow_pt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    whi = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]

    # Sculpt organic irregular wind-blown snowdrift patches via overlapping metaball lobes
    lobes = [
        (8.0, 23.0, 6.2, 4.5),
        (14.0, 20.0, 7.2, 5.2),
        (19.0, 15.0, 7.5, 5.4),
        (24.0, 10.5, 5.8, 4.4),
        (12.0, 13.5, 5.2, 3.8),
        (21.5, 20.5, 4.8, 3.5),
        # Satellite snow patches
        (6.5, 7.0, 3.6, 2.5),
        (25.5, 25.5, 3.8, 2.6),
    ]

    def snow_field(x: float, y: float) -> float:
        val = 0.0
        for cx_l, cy_l, rx_l, ry_l in lobes:
            dx = (x - cx_l) / rx_l
            dy = (y - cy_l) / ry_l
            d2 = dx * dx + dy * dy
            if d2 < 2.2:
                val += max(0.0, 1.0 - d2) ** 1.6
        return val

    for y in range(32):
        for x in range(32):
            v = snow_field(x, y)
            if v < 0.24:
                continue
            # Directional derivative along top-left light vector (-1, -1)
            v_tl = snow_field(x - 1.0, y - 1.0)
            slope = v - v_tl  # >0 means facing top-left sun; <0 means facing bottom-right shade

            if v < 0.34:
                # Soft cool-slate melt edge outline
                c.px(x, y, cwh[1] if slope >= 0 else til[2])
            elif slope < -0.10:
                c.px(x, y, til[5])
            elif slope < 0.0:
                c.px(x, y, cwh[3])
            elif v > 0.72 and slope > 0.04:
                c.px(x, y, whi[6])  # sparkling sunlit drift crest
            elif slope > 0.07:
                c.px(x, y, whi[6])
            else:
                c.px(x, y, cwh[5] if (x + y) % 3 != 0 else whi[5])

    # Tiny stray snow clumps on grass
    for sx, sy in [(15, 5), (16, 5), (4, 15), (27, 18), (18, 27), (19, 27)]:
        c.px(sx, sy, cwh[4])
    c.px(15, 5, whi[6])
    c.px(18, 27, whi[5])

    # Stamp 4 crisp wizard boot tracks walking diagonally from bottom-left to upper-right!
    # Because each print is a sunken depression under top-left light:
    # - top-left inner wall casts cool slate shadow (til[2..3])
    # - pressed sole floor is cool mid blue-grey (til[4], cwh[2]) with raised arch gap
    # - bottom-right kicked-up snow rim catches bright sun (whi[6])
    def stamp_boot_track(bx: int, by: int, right_foot: bool) -> None:
        dy_off = 1 if right_foot else 0
        # Heel pit (2x2) at (bx, by) + Fore-sole pit (3x2) at (bx+3, by-2)
        # Top-left recessed shadow wall
        c.px(bx, by - 1 + dy_off, til[2])
        c.px(bx - 1, by + dy_off, til[2])
        # Heel depression
        c.px(bx, by + dy_off, til[3])
        c.px(bx + 1, by + dy_off, til[4])
        c.px(bx, by + 1 + dy_off, til[4])
        # Raised snow arch bridge at bx+2
        c.px(bx + 2, by - 1 + dy_off, cwh[4])
        # Fore-sole depression (angled NE)
        c.px(bx + 2, by - 2 + dy_off, til[2])
        c.px(bx + 3, by - 3 + dy_off, til[2])
        c.px(bx + 3, by - 2 + dy_off, til[3])
        c.px(bx + 4, by - 2 + dy_off, til[4])
        c.px(bx + 4, by - 3 + dy_off, til[3])
        c.px(bx + 3, by - 1 + dy_off, cwh[2])
        # Bright sunlit kicked-up snow rim along bottom-right edge of footprint
        for rx, ry in [(bx + 1, by + 1 + dy_off), (bx + 2, by + dy_off), (bx + 4, by - 1 + dy_off), (bx + 5, by - 2 + dy_off)]:
            c.px(rx, ry, whi[6])

    stamp_boot_track(6, 24, False)
    stamp_boot_track(12, 20, True)
    stamp_boot_track(16, 14, False)
    stamp_boot_track(22, 10, True)

    return c


# ---------------------------------------------------------------------------
# 10. wz-w03-cmp-flower-p (2x2 = 32x32, Class C, decal=True)
# Walkable ground decal of dainty yellow, white, and blue wildflower blossoms.
# ---------------------------------------------------------------------------
def make_flower_p() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    yel = R["yellow"]
    org = R["orange"]
    whi = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    gls = R["glass"]
    cre = R["cream"]

    # Organic leafy rosette & clover tufts on transparent background
    def draw_rosette(rx: int, ry: int, rad: int) -> None:
        # Low toothed dandelion/meadow leaves radiating flat on ground
        for dy in range(-rad, rad + 1):
            for dx in range(-rad - 1, rad + 2):
                dist = math.hypot(dx * 0.85, dy * 1.1)
                if dist <= rad + 0.3:
                    # Lobed leaf silhouette cutouts so it's serrated, not a round blob
                    if abs(dx) == abs(dy) and abs(dx) == rad:
                        continue
                    if dist >= rad - 0.5:
                        c.px(rx + dx, ry + dy, fol[1] if (dx + dy > 0) else fol[2])
                    elif dx + dy < -1:
                        c.px(rx + dx, ry + dy, fol[5])
                    elif (dx * 3 + dy) % 4 == 0:
                        c.px(rx + dx, ry + dy, grn[3])
                    else:
                        c.px(rx + dx, ry + dy, fol[3] if dx + dy <= 1 else fol[2])

    # Three organic meadow clumps + dainty outlier sprigs
    draw_rosette(10, 11, 4)
    draw_rosette(21, 14, 4)
    draw_rosette(14, 22, 4)
    draw_rosette(24, 23, 2)
    draw_rosette(6, 21, 2)
    draw_rosette(24, 7, 2)

    # Extra pointed dandelion leaf blades reaching outward
    leaf_tips = [
        (5, 10, fol[4]), (4, 10, fol[2]),
        (15, 9, fol[4]), (16, 8, fol[3]),
        (26, 13, fol[3]), (27, 14, fol[1]),
        (9, 23, fol[4]), (8, 24, fol[2]),
        (19, 25, fol[3]), (20, 26, fol[1]),
    ]
    for lx, ly, lc in leaf_tips:
        c.px(lx, ly, lc)

    # Blossom helper 1: Golden dandelion head (3x3 plump sunny bloom)
    def draw_dandelion(bx: int, by: int) -> None:
        c.px(bx, by + 2, fol[1])  # tiny contact shadow under bloom
        c.px(bx - 1, by, yel[5])
        c.px(bx, by - 1, yel[5])
        c.px(bx - 1, by - 1, cre[6])
        c.px(bx, by, org[4])  # rich golden-amber floret heart
        c.px(bx + 1, by, yel[4])
        c.px(bx, by + 1, yel[3])
        c.px(bx + 1, by - 1, yel[4])
        c.px(bx - 1, by + 1, yel[4])

    # Blossom helper 2: Crisp white chamomile/daisy (cross petals + sunny eye)
    def draw_daisy(bx: int, by: int) -> None:
        c.px(bx, by, yel[4])
        c.px(bx - 1, by, whi[6])
        c.px(bx, by - 1, whi[6])
        c.px(bx + 1, by, whi[5])
        c.px(bx, by + 1, cwh[3])
        c.px(bx - 1, by - 1, whi[5])

    # Blossom helper 3: Sky-blue forget-me-not / speedwell
    def draw_bluebell(bx: int, by: int) -> None:
        c.px(bx, by, cre[6])
        c.px(bx - 1, by, blu[5])
        c.px(bx, by - 1, gls[5])
        c.px(bx + 1, by, blu[4])
        c.px(bx, by + 1, blu[3])

    # Blossom helper 4: Fluffy white dandelion clock (seed puffball)
    def draw_puffball(bx: int, by: int) -> None:
        c.px(bx, by + 2, fol[4])  # slender stem
        c.px(bx, by, cwh[4])
        c.px(bx - 1, by, whi[6])
        c.px(bx, by - 1, whi[6])
        c.px(bx + 1, by, cwh[5])
        c.px(bx, by + 1, cwh[3])

    # Place balanced constellation of yellow, white, and blue blossoms
    for dx, dy in [(9, 10), (16, 15), (13, 21), (22, 16)]:
        draw_dandelion(dx, dy)

    for wx, wy in [(20, 11), (6, 20), (16, 24)]:
        draw_daisy(wx, wy)

    for bx, by in [(13, 12), (24, 13), (10, 14), (24, 23), (24, 7)]:
        draw_bluebell(bx, by)

    for px_i, py_i in [(12, 7), (19, 21)]:
        draw_puffball(px_i, py_i)

    # Tiny unopened yellow/white flower buds
    c.px(8, 13, yel[4])
    c.px(22, 18, whi[5])
    c.px(11, 24, blu[4])
    c.px(17, 19, mos[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w03-cmp-wiz-tent", 4, 3, "Class A", make_wiz_tent),
    ("wz-w03-cmp-grn-tent", 3, 3, "Class A", make_grn_tent),
    ("wz-w03-cmp-campfire", 2, 2, "Class A", make_campfire),
    ("wz-w03-cmp-log-seat", 3, 1, "Class A", make_log_seat),
    ("wz-w03-cmp-supply", 2, 2, "Class A", make_supply),
    ("wz-w03-cmp-post-sgn", 1, 2, "Class A", make_post_sgn),
    ("wz-w03-cmp-picnic", 3, 2, "Class C (decal)", make_picnic),
    ("wz-w03-cmp-leaves", 2, 2, "Class C (decal)", make_leaves),
    ("wz-w03-cmp-snow-pt", 2, 2, "Class C (decal)", make_snow_pt),
    ("wz-w03-cmp-flower-p", 2, 2, "Class C (decal)", make_flower_p),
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
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W03 Herbology, Forest & Grounds - Batch w03_b10 Wizard Camping, Tents, Campfire & Ground Decals (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        # Checkerboard stage sized to 4x sprite (clear of bottom footer & 1x inset)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        # 16px tile grid lines (at 4x = 64px)
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        short_id = item_id.replace("wz-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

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
