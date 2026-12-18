#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE04 batch de04_b03.

Slug: de04_oasis_nomad_dunes / Batch: de04_b03
Title: 베두인 유목민 줄무늬 천막·모닥불·물가죽·사막 짐수레 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down view. Respects decal=true on
de-w04-nom-mat, and draws bright fire/lantern glints AFTER outlining.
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "de04_b03"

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
    """Crisp pixel-art canvas strictly locked to fable-city.json RGBA tuples."""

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

    def outline(self, col: RGBA) -> None:
        orig = self.buf[:, :, 3] == 255
        for y in range(self.h):
            for x in range(self.w):
                if orig[y, x]:
                    continue
                if (
                    (x > 0 and orig[y, x - 1])
                    or (x + 1 < self.w and orig[y, x + 1])
                    or (y > 0 and orig[y - 1, x])
                    or (y + 1 < self.h and orig[y + 1, x])
                ):
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_scalloped_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    asp = R["asphalt"]
    ink = R["ink"]
    x_min = max(0, int(cx - rx - 3))
    x_max = min(c.w - 1, int(cx + rx + 3))
    y_min = max(0, int(cy - ry - 2))
    y_max = min(c.h - 1, int(cy + ry + 2))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if c.buf[y, x, 3] != 0:
                continue
            ang = math.atan2((y - cy) / max(0.5, ry), (x - cx) / max(0.5, rx))
            jag = 0.07 * math.sin(ang * 12.0) + 0.04 * math.cos(ang * 7.0)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.78 + jag:
                c.px(x, y, ink[0])
            elif dist <= 1.0 + jag:
                c.px(x, y, asp[1])


# ---------------------------------------------------------------------------
# 10 Bedouin Nomad Tent, Campfire, Rug Decal & Desert Gear Objects (de04_b03)
# ---------------------------------------------------------------------------
def make_nom_tnt() -> Canvas:
    """de-w04-nom-tnt (5x3 = 80x48): Wide low-slung woven black, crimson, and cream striped Bedouin tent."""
    c = Canvas(5, 3)
    kur = R["kuro"]
    red = R["red"]
    crm = R["cream"]
    ced = R["cedar"]
    wod = R["wood"]
    strw = R["straw"]
    yel = R["yellow"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 40.0, 41.0, 34.0, 4.8)

    # Shaded dark interior under propped awning + glimpses of red carpet & brass bolster
    c.rect(16, 26, 63, 39, ink[0])
    c.polygon([(18, 36), (61, 36), (64, 40), (15, 40)], red[2])
    c.hline(22, 57, 38, yel[3])
    c.hline(25, 34, 37, crm[4])
    # Rolled crimson cushion visible inside tent shade
    c.rect(45, 34, 54, 36, red[3])
    c.hline(46, 53, 34, yel[4])

    # Left and right sloped side wing skirts of the goat-hair tent
    c.polygon([(9, 36), (17, 21), (18, 38), (11, 39)], kur[1])
    c.polygon([(70, 36), (62, 21), (61, 38), (68, 39)], kur[0])
    c.line(11, 35, 17, 24, red[2])
    c.line(68, 35, 62, 24, red[1])

    # Multi-peaked catenary roof plane (3 internal ridge poles at x=22, 40, 58)
    for x in range(13, 67):
        # Catenary sag between ridge poles x=22, 40, 58
        d_pole = min(abs(x - 22), abs(x - 40), abs(x - 58))
        y_ridge = 11 + int(round((d_pole / 9.0) ** 2 * 2.6))
        # Front awning lip drops slightly lower at center and edges
        y_eave = 26 + int(round(1.4 * math.sin((x - 13) / 53.0 * math.pi)))
        # Perspective taper: narrower at ridge, wider at front eave
        for y in range(y_ridge, y_eave + 1):
            v = (y - y_ridge) / max(1.0, y_eave - y_ridge)
            # Horizontal woven Bedouin stripes (dark goat-hair, crimson, warm cream)
            band = int(v * 7.2)
            weave = (x + y) % 2 == 0
            lit = x < 44
            if band in (0, 3, 6):
                col = (kur[2] if weave else kur[1]) if lit else kur[1]
            elif band in (1, 4):
                col = (red[3] if weave else red[2]) if lit else red[1]
            elif band == 2:
                col = crm[5] if lit else crm[3]
            else:
                col = (red[4] if weave else crm[4]) if lit else red[2]
            # Highlight over the 3 tent pole peaks
            if d_pole <= 1 and v < 0.65:
                col = crm[5] if band == 2 else (red[4] if band in (1, 4) else kur[3])
            c.px(x, y, col)

    # Decorative woven tassel valance along front awning edge (y=26..28)
    for x in range(13, 67):
        y_e = 26 + int(round(1.4 * math.sin((x - 13) / 53.0 * math.pi)))
        c.px(x, y_e + 1, red[3] if x % 2 == 0 else crm[4])
        if x % 3 == 0:
            c.px(x, y_e + 2, yel[4])

    # Three cedar wooden tent poles propping up the front awning + ridge tips peeking on top
    for px_pole, y_top_tip in [(22, 9), (40, 9), (58, 9)]:
        c.vline(px_pole, y_top_tip, y_top_tip + 2, ced[4])
    for px_front in (16, 40, 63):
        c.vline(px_front, 28, 41, ced[4])
        c.vline(px_front + 1, 28, 41, wod[2])

    # Tensioned guy-ropes & wooden sand stakes on left and right
    c.line(13, 25, 4, 38, strw[4])
    c.line(17, 19, 7, 35, strw[3])
    c.line(66, 25, 75, 38, strw[3])
    c.line(62, 19, 72, 35, strw[2])
    for sx, sy in [(4, 37), (7, 34), (75, 37), (72, 34)]:
        c.vline(sx, sy, sy + 3, ced[3])

    c.outline(ink[0])
    return c


def make_nom_sm1() -> Canvas:
    """de-w04-nom-sm1 (3x3 = 48x48): Bright saffron-and-teal pointed desert nomad pavilion with brass finial."""
    c = Canvas(3, 3)
    yel = R["yellow"]
    org = R["orange"]
    tel = R["teal"]
    red = R["red"]
    crm = R["cream"]
    strw = R["straw"]
    ced = R["cedar"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 24.0, 42.0, 18.5, 4.2)

    # Cylindrical/octagonal draped lower pavilion walls (y=26..41)
    for y in range(26, 42):
        hw = 14
        for dx in range(-hw, hw + 1):
            x = 24 + dx
            # Curve bottom hemline for 3/4 cylinder perspective
            y_bot = 39 + int(round(2.2 * math.cos((dx / hw) * (math.pi * 0.5))))
            if y > y_bot:
                continue
            gore = (dx + hw) // 5
            if gore % 2 == 0:
                col = crm[5] if dx < 0 else crm[3]
            else:
                col = tel[3] if dx < 0 else tel[1]
            if y == y_bot:
                col = red[3] if dx < 0 else red[1]
            c.px(x, y, col)

    # Dark parted front doorway opening + tied-back crimson drapes + interior rug peek
    c.polygon([(20, 28), (28, 28), (30, 41), (18, 41)], ink[0])
    c.hline(20, 28, 40, red[3])
    c.hline(21, 27, 39, yel[4])
    c.line(19, 28, 17, 40, red[4])
    c.line(20, 28, 18, 40, red[3])
    c.line(29, 28, 31, 40, red[2])
    c.line(28, 28, 30, 40, red[3])

    # Pointed conical roof canopy (apex at (24, 9) flaring to hw=16 at y=25)
    for y in range(9, 26):
        t = (y - 9) / 16.0
        # Slight concave bell flare characteristic of desert pavilions
        hw = max(1, int(round(1.0 + 15.5 * (t ** 0.88))))
        for dx in range(-hw, hw + 1):
            x = 24 + dx
            u = dx / max(1.0, hw)  # -1..+1
            # 5 radial gores alternating saffron-gold & oasis teal
            if u < -0.55:
                col = tel[4]
            elif u < -0.15:
                col = yel[4] if (x + y) % 5 != 0 else org[4]
            elif u < 0.22:
                col = tel[3]
            elif u < 0.62:
                col = org[3]
            else:
                col = tel[1]
            c.px(x, y, col)

    # Scalloped crimson & gold valance skirt at y=25..28
    for dx in range(-16, 17):
        x = 24 + dx
        drop = 2 if (dx + 16) % 4 in (1, 2) else 1
        c.px(x, 25, red[4] if dx < 0 else red[2])
        for s in range(1, drop + 1):
            c.px(x, 25 + s, yel[4] if dx < 2 else org[3])

    # Turned gleaming brass finial spire on apex (y=3..9)
    c.vline(24, 3, 9, yel[4])
    c.rect(23, 6, 25, 7, org[4])
    c.px(23, 6, yel[5])
    c.px(24, 4, yel[5])

    # Corner guy ropes & stakes
    c.line(8, 25, 4, 39, strw[4])
    c.line(40, 25, 44, 39, strw[3])
    c.vline(4, 38, 40, ced[3])
    c.vline(44, 38, 40, ced[3])

    c.outline(ink[0])
    # Brass finial glint AFTER outlining
    c.px(24, 4, crm[6])
    return c


def make_nom_fir() -> Canvas:
    """de-w04-nom-fir (3x2 = 48x32): Stone-ringed desert campfire glowing beneath hanging brass dallah pot."""
    c = Canvas(3, 2)
    stn = R["stone"]
    ced = R["cedar"]
    dwod = R["darkwood"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    asp = R["asphalt"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 24.0, 26.5, 16.5, 3.8)

    # Warm fire-lit hearth floor & charred crossed desert logs
    c.ellipse(24.0, 24.5, 11.5, 3.5, dwod[1])
    c.line(16, 23, 31, 26, dwod[4])
    c.line(16, 24, 31, 27, dwod[2])
    c.line(17, 26, 30, 22, dwod[3])

    # Ring of desert sandstone campfire cobbles (back stones first, front stones after fire base)
    back_stones = [(13, 23), (17, 21), (22, 20), (27, 20), (32, 21), (35, 23)]
    for sx, sy in back_stones:
        c.ellipse(sx, sy, 2.6, 1.8, stn[2])
        c.hline(sx - 1, sx + 1, sy + 1, org[3])  # warm firelight bounce on inner faces

    # Glowing ember bed & layered campfire flames (y=16..25)
    c.ellipse(24.0, 24.0, 6.5, 2.0, red[3])
    c.ellipse(24.0, 23.5, 5.0, 1.5, org[4])
    flame_pts = [
        (19, 23, org[3]), (20, 22, org[4]), (20, 20, org[4]), (21, 19, yel[4]),
        (22, 23, yel[4]), (22, 21, yel[5]), (22, 18, org[4]),
        (24, 23, yel[5]), (24, 21, yel[5]), (24, 19, yel[4]), (24, 17, org[4]),
        (26, 23, yel[4]), (26, 21, org[4]), (26, 19, org[3]),
        (28, 23, org[3]), (27, 22, org[4]), (23, 20, yel[5]), (25, 20, yel[4]),
    ]
    for fx, fy, col in flame_pts:
        c.px(fx, fy, col)

    # Foreground campfire ring cobbles
    front_stones = [(12, 25), (16, 27), (21, 28), (27, 28), (32, 27), (36, 25)]
    for sx, sy in front_stones:
        c.ellipse(sx, sy, 2.8, 1.9, ced[3])
        c.hline(sx - 1, sx + 1, sy - 1, org[4])

    # Wrought-iron / charred-wood tripod straddling campfire (apex at (24, 3))
    c.line(24, 3, 8, 27, asp[2])
    c.line(24, 3, 40, 27, asp[2])
    c.line(24, 3, 26, 20, asp[1])
    c.vline(24, 4, 8, asp[3])  # hanging iron chain

    # Iconic Bedouin blackened-brass dallah coffee pot suspended at y=8..16
    # Globular soot-blackened lower belly + gleaming brass neck & lid spire
    c.px(24, 8, yel[5])
    c.hline(23, 25, 9, org[4])
    c.hline(23, 25, 10, yel[3])
    c.hline(22, 26, 11, org[3])
    c.rect(21, 12, 27, 14, asp[2])
    c.hline(22, 25, 12, org[3])
    c.hline(22, 26, 15, asp[1])
    # Curved dallah pouring beak on left (x=19..20) & C-handle on right (x=28)
    c.px(20, 11, yel[4])
    c.px(19, 10, yel[5])
    c.px(20, 12, org[3])
    c.px(28, 10, org[3])
    c.px(28, 11, org[3])
    c.px(28, 12, asp[2])

    c.outline(ink[0])

    # Blazing white-yellow campfire core & brass pot specular glint drawn AFTER outlining
    c.px(24, 22, crm[6])
    c.px(23, 22, yel[5])
    c.px(25, 22, yel[5])
    c.px(24, 20, yel[5])
    c.px(22, 19, org[5])
    c.px(23, 10, crm[6])

    return c


def make_nom_mat() -> Canvas:
    """de-w04-nom-mat (4x2 = 64x32, decal=True): Flat red-and-ochre woven nomad carpet with rolled blankets."""
    c = Canvas(4, 2)
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    org = R["orange"]
    crm = R["cream"]
    tel = R["teal"]
    nav = R["navy"]
    ced = R["cedar"]
    ink = R["ink"]

    # Flat rectangular woven Bedouin kilim rug (x=7..56, y=9..27) — decal, no floating drop shadow
    c.rect(7, 9, 56, 27, mpl[0])
    c.rect(8, 10, 55, 26, red[2])
    # Ochre-gold & cream geometric Greek-key / border frame
    c.rect(10, 11, 53, 25, yel[3])
    c.rect(11, 12, 52, 24, red[3])
    for x in range(10, 54, 3):
        c.px(x, 11, crm[5])
        c.px(x, 25, crm[4])

    # Three woven tribal diamond medallions across center field (x=19, 32, 45)
    for mx, inner_col in [(19, tel[3]), (32, nav[2]), (45, tel[3])]:
        for dy in range(-4, 5):
            hw = 4 - abs(dy)
            c.hline(mx - hw, mx + hw, 18 + dy, crm[5] if abs(dy) == 4 else yel[4])
            if hw >= 2:
                c.hline(mx - hw + 1, mx + hw - 1, 18 + dy, inner_col)
        c.px(mx, 18, red[4])

    # Cream-white knotted fringes on left (x=4..6) and right (x=57..59) ends
    for y in range(10, 27, 2):
        c.hline(4, 6, y, crm[5])
        c.hline(4, 5, y + 1, mpl[1])
        c.hline(57, 59, y, crm[4])
        c.hline(58, 59, y + 1, mpl[1])

    # Two plump cylindrical rolled travel blankets / bolster pillows along upper border (y=5..11)
    # Left bolster: oasis teal & gold striped roll tied with leather straps
    c.rect(11, 5, 29, 10, ink[0])
    for x in range(12, 29):
        stripe = ((x - 12) // 3) % 2 == 0
        c.px(x, 6, tel[4] if stripe else yel[4])
        c.px(x, 7, tel[3] if stripe else org[3])
        c.px(x, 8, tel[2] if stripe else org[2])
        c.px(x, 9, tel[1])
    # Leather cinch straps + spiral roll end
    c.vline(15, 6, 9, ced[2])
    c.vline(25, 6, 9, ced[2])
    c.rect(27, 6, 28, 9, crm[4])
    c.px(28, 7, tel[2])

    # Right bolster: saffron-orange & cream travel blanket roll
    c.rect(34, 5, 51, 10, ink[0])
    for x in range(35, 51):
        stripe = ((x - 35) // 3) % 2 == 0
        c.px(x, 6, org[4] if stripe else crm[5])
        c.px(x, 7, org[3] if stripe else crm[4])
        c.px(x, 8, red[2] if stripe else crm[3])
        c.px(x, 9, mpl[1])
    c.vline(38, 6, 9, ced[2])
    c.vline(47, 6, 9, ced[2])
    c.rect(49, 6, 50, 9, crm[5])
    c.px(50, 7, red[2])

    return c


def make_nom_wat() -> Canvas:
    """de-w04-nom-wat (2x3 = 32x48): Lashed desert cedar tripod suspending goatskin water bags & clay cup."""
    c = Canvas(2, 3)
    ced = R["cedar"]
    wod = R["wood"]
    cha = R["cha"]
    strw = R["straw"]
    red = R["red"]
    tel = R["teal"]
    gls = R["glass"]
    brick = R["brick"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 16.0, 42.5, 12.0, 3.2)

    # Small terracotta catch-bowl on the sand beneath the dripping skins
    c.ellipse(16.0, 41.0, 4.2, 1.8, brick[3])
    c.hline(14, 18, 40, tel[3])

    # Back tripod leg
    c.line(16, 7, 18, 38, wod[3])

    # Two suspended bulging goatskin water bags (girba) hanging at y=14..33
    # Secondary smaller skin behind-right
    c.line(17, 10, 19, 16, strw[3])
    c.ellipse(19.5, 23.0, 3.6, 6.2, wod[3])
    c.ellipse(19.0, 22.0, 2.6, 4.8, cha[4])

    # Main plump front goatskin bag (cx=14.5, cy=24.5)
    c.line(15, 10, 14, 15, strw[4])
    for y in range(16, 33):
        t = (y - 16) / 16.0
        # Pear-shaped bulging water skin wider near bottom
        hw = 1.6 + 3.6 * math.sin(min(1.0, t * 0.92) * math.pi * 0.85)
        xa, xb = int(round(14.5 - hw)), int(round(14.5 + hw))
        for x in range(xa, xb + 1):
            u = (x - xa) / max(1, xb - xa)
            # Damp cool dark leather near bottom belly
            if t > 0.78:
                col = wod[2] if u < 0.5 else wod[1]
            elif u < 0.35:
                col = cha[6]
            elif u < 0.70:
                col = cha[4]
            else:
                col = wod[2]
            c.px(x, y, col)
    # Tied crimson neck cord & stitched seam + wooden plug nozzle
    c.hline(13, 16, 16, red[3])
    c.vline(15, 18, 30, wod[2])
    c.px(12, 31, ced[4])

    # Front left and front right cedar tripod poles meeting & crossing at (16, 8)
    c.line(18, 5, 5, 42, ced[4])
    c.line(19, 5, 6, 42, ced[3])
    c.line(14, 5, 26, 42, ced[5])
    c.line(15, 5, 27, 42, ced[3])

    # Straw rope lashing collar at apex (15..17, 8..10)
    c.rect(14, 8, 18, 10, strw[4])
    c.hline(14, 18, 9, strw[2])

    # Hanging terracotta clay drinking cup on right leg peg (x=22, y=21..25)
    c.px(21, 20, strw[4])
    c.rect(21, 21, 24, 24, brick[4])
    c.vline(24, 21, 24, brick[2])
    c.px(25, 22, brick[3])

    c.outline(ink[0])
    # Cool turquoise water droplet clinging under waterskin nozzle (AFTER outlining)
    c.px(13, 33, tel[4])
    c.px(13, 32, gls[6])
    return c


def make_nom_crt() -> Canvas:
    """de-w04-nom-crt (3x2 = 48x32): Sun-weathered wooden desert cart piled with carpets, jugs & tent poles."""
    c = Canvas(3, 2)
    ced = R["cedar"]
    wod = R["wood"]
    red = R["red"]
    yel = R["yellow"]
    tel = R["teal"]
    crm = R["cream"]
    strw = R["straw"]
    brick = R["brick"]
    stl = R["steel"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 25.0, 27.5, 18.5, 3.2)

    # Far-side spoked wheel peeking behind cart bed (cx=28, cy=20)
    c.ellipse(28.0, 20.5, 5.0, 4.5, wod[1])
    c.ellipse(28.0, 20.5, 3.4, 3.0, ink[0])

    # Cargo piled high on cart bed:
    # 1. Protruding long cedar tent poles sticking out the back-right (x=13..44)
    c.line(13, 15, 44, 10, ced[5])
    c.line(13, 16, 44, 11, ced[3])
    c.line(15, 17, 43, 14, ced[4])

    # 2. Oasis-teal canvas supply sack (x=15..25, y=9..17)
    c.ellipse(20.0, 13.0, 5.2, 4.2, tel[3])
    c.ellipse(19.0, 12.0, 3.6, 2.8, tel[4])

    # 3. Rolled crimson-and-gold striped Bedouin carpet on top (x=19..36, y=7..13)
    for x in range(19, 37):
        band = ((x - 19) // 3) % 3
        top_c = red[4] if band == 0 else (yel[4] if band == 1 else crm[5])
        mid_c = red[3] if band == 0 else (yel[3] if band == 1 else crm[3])
        c.px(x, 8, top_c)
        c.px(x, 9, top_c)
        c.px(x, 10, mid_c)
        c.px(x, 11, red[1])
    # Spiral carpet end at x=36..37
    c.rect(35, 8, 37, 11, crm[4])
    c.px(36, 9, red[2])

    # 4. Two terracotta amphora water jugs nestled at front of bed (x=13..22, y=10..18)
    for jx, jy in [(15, 14), (21, 15)]:
        c.ellipse(jx, jy, 2.6, 3.2, brick[4])
        c.ellipse(jx + 0.6, jy + 0.4, 1.8, 2.4, brick[2])
        c.hline(jx - 1, jx + 1, jy - 3, brick[5])
        c.px(jx, jy - 4, strw[4])  # cork stopper

    # Slatted 3/4 wooden cart bed & side rails (x=11..39, y=16..21) + pulling shafts on left (x=3..12)
    c.polygon([(11, 17), (39, 16), (38, 21), (12, 22)], ced[3])
    c.hline(11, 39, 17, ced[5])
    c.hline(12, 38, 19, wod[2])
    for sx in range(14, 38, 4):
        c.vline(sx, 17, 21, wod[3])
    # Front wooden pulling shafts resting forward-left
    c.line(12, 20, 3, 23, ced[4])
    c.line(12, 21, 3, 24, wod[2])
    c.line(13, 18, 5, 20, ced[3])

    # Lashed hemp cargo rope across the load
    c.line(17, 9, 20, 17, strw[4])
    c.line(29, 8, 31, 17, strw[4])

    # Prominent foreground spoked wooden wheel with iron tire rim (cx=25, cy=23, r=5.5)
    for y in range(17, 30):
        for x in range(19, 32):
            d = math.hypot((x - 25.0) / 5.8, (y - 23.0) / 5.5)
            if 0.72 <= d <= 1.0:
                c.px(x, y, stl[2] if d > 0.88 else ced[4])
    # Wheel spokes & iron hub
    for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3), (3, -3), (-3, 3), (3, 3)]:
        c.line(25, 23, 25 + dx, 23 + dy, ced[3])
    c.rect(24, 22, 26, 24, stl[3])
    c.px(25, 23, ced[5])

    c.outline(ink[0])
    return c


def make_nom_flc() -> Canvas:
    """de-w04-nom-flc (2x2 = 32x32): Sand-planted wooden falconry perch block with hood & leather gauntlet."""
    c = Canvas(2, 2)
    ced = R["cedar"]
    wod = R["wood"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    strw = R["straw"]
    crm = R["cream"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 16.0, 27.5, 11.0, 2.8)
    # Compact sand mound & stone anchor at base
    c.ellipse(15.0, 26.5, 7.5, 2.2, ced[4])
    c.hline(10, 19, 26, crm[4])

    # Turned cedar vertical wakr falconry post (cx=14..16, y=11..26)
    c.rect(14, 12, 16, 26, ced[3])
    c.vline(14, 12, 26, ced[5])
    c.vline(16, 12, 26, wod[2])
    # Turned decorative wooden ring collar & brass ring for leash
    c.hline(13, 17, 17, ced[4])
    c.hline(13, 17, 18, wod[2])
    c.px(12, 18, yel[4])

    # Circular padded crimson-and-gold velvet top perch block (cx=15, cy=10, rx=5.5, ry=2.6)
    c.ellipse(15.0, 11.2, 5.6, 2.4, yel[3])  # golden brass/fringe rim
    c.ellipse(15.0, 10.0, 5.4, 2.3, red[3])
    c.ellipse(14.5, 9.6, 3.8, 1.4, red[4])

    # Thick stitched buckskin falconer's gauntlet draped over right side (x=17..23, y=12..23)
    c.polygon([(17, 12), (22, 13), (24, 21), (19, 22), (17, 17)], cha[5])
    c.polygon([(20, 13), (22, 13), (24, 21), (21, 22)], cha[3])
    c.line(18, 13, 20, 21, strw[4])  # buckskin cuff stitching
    c.vline(21, 22, 24, red[3])  # crimson gauntlet tassel

    # Ornate plumed leather falconry hood (burqa) resting atop left of perch block (x=11..15, y=5..9)
    c.rect(11, 7, 14, 9, wod[3])
    c.px(12, 6, red[4])
    c.px(13, 6, red[3])
    c.px(12, 8, yel[4])  # golden eye-panel trim
    # Tiny cream & gold feather plume cresting the falcon hood
    c.px(13, 5, yel[5])
    c.px(14, 4, crm[6])
    # Braided leather jesses hanging down left side
    c.line(11, 11, 9, 19, strw[3])
    c.px(9, 20, red[3])

    c.outline(ink[0])
    return c


def make_nom_lnt() -> Canvas:
    """de-w04-nom-lnt (2x3 = 32x48): Driven iron desert camp staff flying crimson pennant above brass lantern."""
    c = Canvas(2, 3)
    stl = R["steel"]
    asp = R["asphalt"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    crm = R["cream"]
    ced = R["cedar"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 16.0, 43.0, 10.0, 2.8)
    # Sandstone base collar & warm sand mound
    c.ellipse(13.5, 42.5, 6.5, 2.2, ced[4])
    c.rect(11, 39, 15, 42, ced[2])
    c.hline(11, 14, 39, crm[4])

    # Driven wrought-iron vertical camp standard pole (x=12..13, y=4..41)
    c.vline(12, 5, 41, stl[3])
    c.vline(13, 5, 41, asp[1])
    # Brass pole collars & spear-tip finial
    c.hline(12, 13, 4, yel[5])
    c.px(12, 3, yel[4])
    c.hline(11, 14, 15, yel[3])
    c.hline(11, 14, 28, yel[3])

    # Fluttering crimson-and-gold swallowtail nomad clan pennant at top (y=5..13, x=14..26)
    for x in range(14, 27):
        t = (x - 14) / 12.0
        wave = int(round(math.sin(t * math.pi * 1.4) * 1.2))
        y_top = 5 + int(t * 1.6) + wave
        y_bot = 12 - int(t * 1.8) + wave
        # Swallowtail notch at tip
        for y in range(y_top, y_bot + 1):
            if x >= 24 and y == (y_top + y_bot) // 2:
                continue
            if y == y_top or y == y_bot:
                col = yel[4]
            elif x == 17 and (y_top + 1 <= y <= y_bot - 1):
                col = yel[5]  # golden clan stripe
            else:
                col = red[4] if t < 0.55 else red[3]
            c.px(x, y, col)

    # Curved wrought-iron lantern bracket extending right from y=16 to (22, 17)
    c.hline(14, 21, 15, stl[3])
    c.px(22, 16, stl[3])
    c.px(15, 16, stl[2])
    c.px(14, 17, stl[2])
    c.px(22, 17, yel[4])  # lantern ring

    # Ornate hexagonal pierced-brass desert lantern hanging at (19..25, 18..29)
    c.hline(21, 23, 18, org[4])
    c.hline(20, 24, 19, yel[4])
    c.hline(19, 25, 20, org[3])
    # Glowing amber glass body framed by brass ribs
    c.rect(20, 21, 24, 26, org[4])
    c.rect(21, 22, 23, 25, yel[5])
    c.vline(20, 21, 26, org[2])
    c.vline(24, 21, 26, org[2])
    # Pierced brass base cone
    c.hline(19, 25, 27, org[3])
    c.hline(21, 23, 28, yel[3])
    c.px(22, 29, org[4])

    c.outline(ink[0])

    # Brilliant lantern flame core & warm pole bounce highlight drawn AFTER outlining
    c.px(22, 23, crm[6])
    c.px(22, 24, yel[5])
    c.px(21, 23, yel[5])
    c.px(13, 23, org[4])
    c.px(13, 24, org[3])
    return c


def make_nom_bak() -> Canvas:
    """de-w04-nom-bak (2x2 = 32x32): Domed inverted iron saj griddle baking flatbread over glowing coals."""
    c = Canvas(2, 2)
    asp = R["asphalt"]
    stl = R["steel"]
    stn = R["stone"]
    ced = R["cedar"]
    crm = R["cream"]
    strw = R["straw"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 16.0, 26.5, 12.5, 3.2)

    # Circular desert stone hearth ring & glowing bed of red-orange coals (y=19..27)
    c.ellipse(15.5, 23.5, 9.8, 3.4, stn[1])
    c.ellipse(15.5, 23.0, 7.6, 2.3, red[3])
    c.ellipse(15.5, 22.8, 5.8, 1.6, org[4])

    # Back & side hearth stones supporting the saj rim
    for sx, sy in [(7, 22), (24, 22), (9, 25), (14, 26), (19, 26), (23, 25)]:
        c.ellipse(sx, sy, 2.3, 1.5, stn[3])
        c.px(sx, sy - 1, org[3])

    # Inverted domed dark cast-iron saj griddle (cx=15.5, y=12..21)
    for y in range(12, 22):
        t = (y - 12) / 9.0
        hw = 2.5 + 7.2 * math.sin(t * math.pi * 0.55)
        xa, xb = int(round(15.5 - hw)), int(round(15.5 + hw))
        for x in range(xa, xb + 1):
            u = (x - xa) / max(1, xb - xa)
            if y == 21:
                col = asp[1]
            elif u < 0.32:
                col = stl[3]
            elif u < 0.68:
                col = asp[3]
            else:
                col = asp[1]
            c.px(x, y, col)

    # Thin draped nomad flatbread (markook/khubz) baking atop the hot iron dome (x=10..21, y=12..18)
    for y in range(12, 19):
        t = (y - 12) / 6.0
        hw = 2.2 + 3.6 * math.sin(t * math.pi * 0.72)
        xa, xb = int(round(15.2 - hw)), int(round(15.2 + hw))
        for x in range(xa, xb + 1):
            # Toasted golden-brown char blisters on warm cream dough
            blister = (x * 5 + y * 7) % 6 == 0
            if blister:
                col = ced[3]
            elif (x - 15) + (y - 15) < -1:
                col = crm[6]
            elif (x - 15) + (y - 15) < 2:
                col = crm[5]
            else:
                col = strw[4]
            c.px(x, y, col)

    # Small wooden dough cushion/paddle leaning at right (x=24..28, y=17..23)
    c.line(25, 22, 28, 15, ced[4])
    c.ellipse(25.0, 22.0, 2.2, 1.6, strw[4])

    c.outline(ink[0])

    # Live glowing ember sparks beneath saj rim drawn AFTER outlining
    c.px(12, 23, yel[5])
    c.px(16, 23, crm[6])
    c.px(19, 23, yel[4])
    c.px(14, 24, org[5])
    return c


def make_nom_pck() -> Canvas:
    """de-w04-nom-pck (2x2 = 32x32): Striped woven saddlebags, brass lantern & coiled camel rope on sand."""
    c = Canvas(2, 2)
    red = R["red"]
    tel = R["teal"]
    yel = R["yellow"]
    org = R["orange"]
    crm = R["cream"]
    strw = R["straw"]
    ced = R["cedar"]
    wod = R["wood"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 16.0, 26.8, 12.2, 3.2)

    # Plump twin striped woven camel saddlebags (khurj) stacked at back-center (x=7..24, y=9..24)
    # Left saddlebag lobe + leather bridge + right saddlebag lobe
    for y in range(10, 24):
        v = (y - 10) / 13.0
        band = int(v * 5.0)
        for x in range(8, 24):
            # Notch at bottom center between twin saddle pouches
            if y >= 21 and 14 <= x <= 17:
                continue
            lit = x < 16
            if band == 0:
                col = red[4] if lit else red[2]
            elif band == 1:
                col = crm[5] if (x + y) % 2 == 0 else tel[3]
            elif band == 2:
                col = tel[4] if lit else tel[2]
            elif band == 3:
                col = yel[4] if (x % 2 == 0) else red[3]
            else:
                col = red[3] if lit else red[1]
            c.px(x, y, col)

    # Dark leather top flap, brass buckle straps & crimson tassels on saddlebags
    c.polygon([(9, 10), (22, 10), (23, 13), (8, 13)], wod[3])
    c.hline(9, 21, 10, ced[4])
    c.vline(12, 11, 17, ced[3])
    c.vline(19, 11, 17, ced[2])
    c.px(12, 15, yel[5])
    c.px(19, 15, yel[4])
    c.vline(8, 22, 24, red[4])
    c.vline(23, 22, 24, red[2])

    # Coiled hemp camel rope resting at front-left (cx=10.5, cy=23.5)
    c.ellipse(10.5, 24.0, 4.6, 2.5, strw[2])
    c.ellipse(10.5, 23.0, 4.2, 2.2, strw[4])
    c.ellipse(10.5, 22.8, 2.2, 1.0, wod[2])
    c.hline(8, 12, 22, strw[5])

    # Compact glowing brass camp lantern resting at front-right (x=19..25, y=17..26)
    c.hline(21, 23, 17, yel[4])
    c.hline(20, 24, 18, org[3])
    c.rect(20, 19, 24, 24, org[4])
    c.rect(21, 20, 23, 23, yel[5])
    c.hline(20, 24, 25, org[2])

    c.outline(ink[0])
    # Warm lantern flame glint drawn AFTER outlining
    c.px(22, 21, crm[6])
    c.px(22, 22, yel[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w04-nom-tnt", 5, 3, "Class A", make_nom_tnt),
    ("de-w04-nom-sm1", 3, 3, "Class A", make_nom_sm1),
    ("de-w04-nom-fir", 3, 2, "Class B", make_nom_fir),
    ("de-w04-nom-mat", 4, 2, "Class B (decal)", make_nom_mat),
    ("de-w04-nom-wat", 2, 3, "Class A", make_nom_wat),
    ("de-w04-nom-crt", 3, 2, "Class B", make_nom_crt),
    ("de-w04-nom-flc", 2, 2, "Class B", make_nom_flc),
    ("de-w04-nom-lnt", 2, 3, "Class A", make_nom_lnt),
    ("de-w04-nom-bak", 2, 2, "Class B", make_nom_bak),
    ("de-w04-nom-pck", 2, 2, "Class B", make_nom_pck),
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
    footer_h = max(64, max_sp_h + 20)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 22, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE04 Oasis & Nomad Dunes - Batch de04_b03 Bedouin Striped Tent, Pavilion, Campfire & Nomad Gear (4x QA)",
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
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 46, 56, 255),
            outline=(92, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w04-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 12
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
