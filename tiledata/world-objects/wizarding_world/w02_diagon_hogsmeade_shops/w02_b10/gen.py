#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for W02 batch w02_b10.

Slug: w02_diagon_hogsmeade_shops / Batch: w02_b10
Title: 마법 거리 가로등·이정표·마차·노점 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane + front elevation, top-left light)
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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

    def poly(self, pts: list[tuple[float, float]], col: tuple[int, int, int, int]) -> None:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        x_min = max(0, int(math.floor(min(xs))))
        x_max = min(self.w - 1, int(math.ceil(max(xs))))
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.01
            for x in range(x_min, x_max + 1):
                px_v = x + 0.01
                inside = False
                j = n - 1
                for i in range(n):
                    xi, yi = pts[i]
                    xj, yj = pts[j]
                    if ((yi > py) != (yj > py)) and (px_v < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi):
                        inside = not inside
                    j = i
                if inside:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_spoked_wheel(
    c: Canvas,
    cx: int,
    cy: int,
    r: int,
    *,
    wood_rim: tuple[int, int, int, int],
    wood_dark: tuple[int, int, int, int],
    spoke_col: tuple[int, int, int, int],
    tire_lit: tuple[int, int, int, int],
    tire_dark: tuple[int, int, int, int],
    hub_lit: tuple[int, int, int, int],
    hub_dark: tuple[int, int, int, int],
) -> None:
    """Draw a crisp 3/4 RPG spoked wooden carriage/cart wheel with iron tire and brass hub."""
    # Spokes first (8-way star inside radius r-1)
    sr = max(2, r - 2)
    c.line(cx - sr, cy, cx + sr, cy, spoke_col)
    c.line(cx, cy - sr, cx, cy + sr, spoke_col)
    dr = max(1, int(round(sr * 0.7)))
    c.line(cx - dr, cy - dr, cx + dr, cy + dr, wood_dark)
    c.line(cx - dr, cy + dr, cx + dr, cy - dr, spoke_col)

    # Felloe & outer iron tire ring
    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            dist = math.hypot(x - cx, y - cy)
            if r - 0.55 <= dist <= r + 0.55:
                # Outer iron tire: top-left lit, bottom-right shaded
                is_tl = (x - cx) + (y - cy) <= 0
                c.px(x, y, tire_lit if is_tl else tire_dark)
            elif r - 1.55 <= dist < r - 0.55:
                # Wooden felloe inner ring
                is_tl = (x - cx) + (y - cy) <= 1
                c.px(x, y, wood_rim if is_tl else wood_dark)

    # Brass axle hub
    c.rect(cx - 1, cy - 1, cx + 1, cy + 1, hub_dark)
    c.px(cx - 1, cy - 1, hub_lit)
    c.px(cx, cy, hub_lit)


# ---------------------------------------------------------------------------
# 1. wz-w02-st-gas-lamp (1x3 = 16x48, Class A)
# Ornate black wrought-iron victorian street lamp glowing with warm amber lantern glass.
# ---------------------------------------------------------------------------
def make_gas_lamp() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    wod = R["wood"]
    asp = R["asphalt"]
    cwh = R["coolwhite"]

    # Soft bottom-right ground shadow
    c.ellipse(9.0, 44.5, 5.2, 2.0, asp[0])
    c.hline(6, 13, 46, asp[1])

    # Stepped octagonal cast-iron plinth base (y=36..45)
    # Bottom flange (x=4..11, y=43..45) with 3/4 top bevel at y=43
    c.hline(4, 11, 43, kur[4])
    c.px(5, 43, stl[4])
    c.px(10, 43, kur[2])
    c.px(11, 43, kur[1])
    c.rect(4, 44, 11, 45, kur[1])
    c.vline(4, 43, 45, kur[2])
    c.vline(5, 44, 45, kur[4])
    c.vline(6, 44, 45, kur[3])
    c.vline(11, 43, 45, kur[0])
    c.hline(5, 10, 45, kur[0])

    # Fluted pedestal body (x=5..10, y=38..42)
    c.hline(5, 10, 38, stl[4])  # 3/4 top collar bevel
    c.px(9, 38, kur[2])
    c.px(10, 38, kur[1])
    for y in range(39, 43):
        c.px(5, y, kur[1])
        c.px(6, y, kur[4])  # sunlit left flute
        c.px(7, y, kur[2])
        c.px(8, y, kur[3])
        c.px(9, y, kur[1])
        c.px(10, y, kur[0])
    c.px(7, 41, yel[3])  # tiny brassfoundry relief badge

    # Turned collar ring at y=36..37
    c.hline(5, 10, 36, kur[4])
    c.px(6, 36, stl[5])
    c.px(10, 36, kur[0])
    c.hline(6, 9, 37, kur[1])

    # Fluted iron column shaft (x=6..9, y=19..35)
    for y in range(19, 36):
        c.px(6, y, kur[1])
        c.px(7, y, stl[4] if y % 3 != 0 else kur[5])
        c.px(8, y, kur[2])
        c.px(9, y, kur[0])

    # Mid-shaft decorative brass & iron knop ring (y=27..28)
    c.hline(5, 10, 27, yel[3])
    c.px(6, 27, yel[4])
    c.px(10, 27, yel[1])
    c.hline(5, 10, 28, kur[2])
    c.px(6, 28, kur[4])
    c.px(10, 28, kur[0])

    # Victorian lamplighter ladder-rest cross-arm (x=1..14, y=18..19)
    c.hline(2, 13, 18, kur[4])
    c.hline(2, 13, 19, kur[1])
    c.px(3, 18, stl[4])
    # Gothic trefoil/brass tips on crossbar
    c.px(1, 18, yel[4])
    c.px(1, 19, kur[1])
    c.px(2, 17, kur[3])
    c.px(14, 18, yel[3])
    c.px(14, 19, kur[0])
    c.px(13, 17, kur[2])

    # Gothic C-scroll wrought-iron brackets cradling lantern (y=15..20)
    for bx, col_hi, col_lo in ((4, kur[4], kur[1]), (11, kur[2], kur[0])):
        c.px(bx, 15, col_hi)
        c.px(bx, 16, col_lo)
        c.px(bx + (1 if bx < 8 else -1), 16, col_hi)
        c.px(bx + (1 if bx < 8 else -1), 17, col_lo)
        c.px(bx + (1 if bx < 8 else -1), 20, col_lo)

    # Lantern lower brass & iron cup (x=5..10, y=15..17)
    c.hline(5, 10, 15, yel[3])
    c.px(6, 15, yel[4])
    c.px(10, 15, yel[1])
    c.hline(5, 10, 16, kur[3])
    c.px(6, 16, ora[3])  # warm reflected amber light on iron cup
    c.px(7, 16, yel[3])
    c.hline(6, 9, 17, kur[1])

    # Hexagonal/tapered glowing amber glass lantern cage (y=8..14)
    # Top width x=3..12 at y=8..10, tapering to x=4..11 at y=11..13, x=5..10 at y=14
    for y in range(8, 15):
        if y <= 10:
            lx, rx = 3, 12
        elif y <= 13:
            lx, rx = 4, 11
        else:
            lx, rx = 5, 10

        # Warm glowing glass interior gradient
        for x in range(lx + 1, rx):
            dist = math.hypot(x - 7.3, y - 11.0)
            if dist <= 1.5:
                c.px(x, y, cre[6])  # white-hot gas mantle core
            elif dist <= 2.6:
                c.px(x, y, yel[5])  # bright golden aura
            elif dist <= 3.7:
                c.px(x, y, yel[4] if y < 12 else ora[4])
            else:
                c.px(x, y, ora[3])

        # Outer wrought-iron lantern ribs & central backlit iron mullion
        c.px(lx, y, kur[2] if y <= 10 else kur[1])
        c.px(rx, y, kur[0])

    # Central vertical gothic iron mullion rib (warmly backlit)
    for y in range(8, 15):
        c.px(8, y, wod[1] if 10 <= y <= 12 else kur[1])
    # Glass specular highlight dot on upper-left pane
    c.px(5, 9, cre[6])

    # 3/4 Sloped Gothic Lantern Hood & Spire Finial (y=1..7)
    # Gothic spire finial (x=7..8, y=1..3)
    c.px(7, 1, yel[5])
    c.px(8, 1, yel[3])
    c.px(7, 2, kur[4])
    c.px(8, 2, kur[1])
    c.hline(6, 9, 3, kur[3])
    c.px(6, 3, stl[4])
    c.px(9, 3, kur[0])

    # 3/4 Sloped 4-sided hood roof (y=4..6) + scalloped eave cornice (y=7)
    c.hline(5, 10, 4, kur[4])
    c.px(5, 4, stl[5])
    c.px(6, 4, cwh[4])  # subtle winter frost/snow glint on upper-left slope
    c.px(9, 4, kur[2])
    c.px(10, 4, kur[0])

    c.hline(4, 11, 5, kur[3])
    c.px(4, 5, stl[4])
    c.px(5, 5, cwh[5])
    c.px(6, 5, kur[4])
    c.px(10, 5, kur[1])
    c.px(11, 5, kur[0])

    c.hline(3, 12, 6, kur[3])
    c.px(2, 6, yel[4])  # gothic left corner crocket
    c.px(3, 6, stl[4])
    c.px(4, 6, kur[5])
    c.px(11, 6, kur[1])
    c.px(12, 6, kur[0])
    c.px(13, 6, yel[2])  # gothic right corner crocket

    # Eave cornice & warm under-hood reflection at y=7
    c.hline(3, 12, 7, kur[1])
    c.px(3, 7, kur[3])
    c.px(5, 7, yel[3])
    c.px(6, 7, ora[4])
    c.px(7, 7, yel[4])
    c.px(9, 7, ora[3])
    c.px(12, 7, kur[0])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w02-st-carriage (4x3 = 64x48, Class A)
# Classic enclosed black-and-brass wooden four-wheeled stagecoach with glowing side lanterns.
# ---------------------------------------------------------------------------
def make_carriage() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    stl = R["steel"]
    nav = R["navy"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    red = R["red"]
    mapl = R["maple"]
    gls = R["glass"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    mid = R["midori"]
    asp = R["asphalt"]

    # Ground contact shadow underneath wheels & chassis
    c.ellipse(33.0, 43.0, 26.5, 3.0, asp[0])
    c.hline(10, 56, 46, asp[1])

    # Far-side wheels peeking behind chassis (depth offset up-right)
    draw_spoked_wheel(
        c, 18, 35, 5,
        wood_rim=dkw[3], wood_dark=dkw[1], spoke_col=dkw[2],
        tire_lit=kur[2], tire_dark=kur[0], hub_lit=yel[2], hub_dark=yel[1],
    )
    draw_spoked_wheel(
        c, 52, 34, 6,
        wood_rim=dkw[3], wood_dark=dkw[1], spoke_col=dkw[2],
        tire_lit=kur[2], tire_dark=kur[0], hub_lit=yel[2], hub_dark=yel[1],
    )

    # Front hitch shafts & doubletree bar extending left (x=1..12, y=30..34)
    c.line(4, 30, 12, 31, kur[2])  # far shaft
    c.line(2, 33, 12, 34, kur[4])  # near shaft top
    c.line(2, 34, 12, 35, kur[1])  # near shaft bottom
    c.rect(1, 32, 2, 34, yel[4])   # brass hitch ring tip
    c.vline(9, 29, 35, wod[3])     # wooden doubletree cross-bar
    c.px(9, 29, yel[4])
    c.px(9, 35, yel[3])

    # Wrought-iron swan-neck perch & C-spring suspension undercarriage (x=11..56, y=28..37)
    c.hline(13, 51, 34, kur[2])
    c.hline(13, 51, 35, kur[0])
    # Front leaf spring & C-scroll
    c.line(11, 29, 15, 34, kur[3])
    c.line(15, 34, 19, 32, stl[3])
    c.px(11, 28, yel[3])
    # Rear C-spring scroll
    c.line(48, 33, 54, 30, stl[3])
    c.line(54, 30, 56, 26, kur[4])
    c.line(55, 31, 57, 27, kur[1])
    c.px(56, 25, yel[4])

    # Folding iron boarding step below center door (x=31..35, y=35..39)
    c.vline(31, 34, 38, kur[2])
    c.vline(35, 34, 38, kur[1])
    c.hline(30, 35, 38, yel[4])  # brass step tread
    c.hline(30, 35, 39, kur[0])

    # Rear luggage boot platform & strapped emerald/leather wizard trunk (x=49..58, y=18..31)
    c.poly([(48, 28), (58, 27), (56, 31), (47, 32)], kur[1])
    c.line(49, 28, 58, 27, stl[3])
    # 3/4 Trunk on rear boot (x=50..57, y=18..27)
    c.rect(50, 18, 57, 27, dkw[0])
    c.rect(51, 19, 56, 21, mid[4])  # 3/4 trunk lid top plane
    c.hline(51, 56, 21, mid[5])
    c.rect(51, 22, 56, 26, mid[2])  # trunk front/side elevation
    c.vline(52, 19, 26, ced[4])     # leather strap 1
    c.vline(55, 19, 26, wod[3])     # leather strap 2
    c.px(52, 22, yel[4])            # brass buckle
    c.px(55, 22, yel[3])

    # Front Coachman Driver's Box & Curved Leather Dashboard (x=6..17, y=13..29)
    # Curved front leather splash-apron / dashboard (x=6..10, y=20..29)
    c.poly([(6, 21), (8, 20), (11, 27), (16, 27), (16, 29), (9, 29)], kur[1])
    c.line(6, 21, 9, 28, stl[4])
    c.px(6, 20, yel[4])  # brass dashboard rail tip
    # Driver's box wooden riser (x=10..17, y=17..28)
    c.rect(10, 17, 17, 28, kur[0])
    c.rect(11, 18, 16, 27, kur[2])
    c.frame(12, 19, 15, 25, yel[2])  # brass inlay trim on box side
    # 3/4 Quilted crimson leather driver's cushion (x=9..16, y=13..17)
    c.rect(9, 13, 16, 17, mapl[0])
    c.rect(10, 14, 15, 15, red[3])   # visible 3/4 seat top
    c.px(11, 14, red[4])
    c.px(13, 14, red[4])
    c.hline(10, 15, 16, mapl[2])     # front roll
    # Wrought-iron driver armrest rail
    c.hline(10, 15, 13, yel[4])
    c.vline(10, 13, 16, yel[3])

    # -----------------------------------------------------------------------
    # Enclosed Curved Coach Cabin Body + 3/4 Arched Roof (x=16..50, y=5..34)
    # -----------------------------------------------------------------------
    # 3/4 Arched Black Roof (y=6..15 -> 10px visible top surface!)
    c.poly([
        (19, 6), (46, 6),
        (49, 8), (50, 14),
        (16, 14), (17, 8),
    ], kur[2])
    # Top outline & top-left daylight crown sheen across arched roof
    c.hline(19, 46, 6, kur[1])
    c.hline(18, 47, 7, kur[4])
    c.hline(18, 45, 8, stl[4])   # bright top-left roof sheen
    c.hline(19, 42, 9, kur[5])
    c.rect(17, 10, 48, 12, kur[3])
    c.hline(17, 49, 13, kur[2])
    c.hline(16, 50, 14, kur[4])  # rolled roof eave highlight
    c.hline(16, 50, 15, yel[3])  # gleaming brass rain-drip cornice molding
    c.px(17, 15, yel[4])
    c.px(18, 15, yel[4])

    # Brass roof luggage rail & strapped brown leather trunk on roof (x=21..45, y=3..12)
    c.hline(21, 44, 5, yel[2])
    for rx in (21, 27, 33, 39, 44):
        c.px(rx, 6, yel[3])
    # Strapped leather travel trunk on roof (x=26..39, y=4..11)
    c.rect(26, 4, 39, 11, dkw[0])
    c.rect(27, 5, 38, 7, ced[4])    # 3/4 sunlit trunk top
    c.hline(27, 38, 5, ced[5])
    c.rect(27, 8, 38, 10, wod[3])   # trunk front face
    for sx in (29, 36):
        c.vline(sx, 5, 10, dkw[1])
        c.px(sx, 8, yel[4])         # gold trunk clasps
    # Brass front roof rail (in front of trunk)
    c.hline(21, 44, 12, yel[4])
    for rx in (21, 26, 32, 38, 44):
        c.px(rx, 13, yel[2])

    # Curved boat-bellied Victorian stagecoach cabin silhouette (y=16..34)
    for y in range(16, 35):
        if y <= 25:
            lx, rx = 16, 49
        elif y <= 28:
            lx, rx = 17, 48
        elif y <= 31:
            lx, rx = 19, 46
        elif y <= 33:
            lx, rx = 21, 44
        else:
            lx, rx = 24, 41

        for x in range(lx, rx + 1):
            if x == lx:
                c.px(x, y, kur[3] if y < 27 else kur[1])
            elif x == rx or y == 34:
                c.px(x, y, kur[0])
            else:
                # Subtle midnight-lacquer sheen
                c.px(x, y, nav[0] if 27 <= y <= 31 else kur[1])

    # Gold filigree waist beltline (y=26) & curved rocker pinstripe
    c.hline(17, 48, 26, yel[3])
    c.px(18, 26, yel[4])
    c.line(18, 28, 23, 33, yel[2])
    c.line(23, 33, 42, 33, yel[2])
    c.line(42, 33, 47, 28, yel[1])

    # Vertical door & quarter panel moldings
    c.vline(27, 16, 33, kur[0])
    c.vline(28, 16, 32, yel[2])
    c.vline(37, 16, 32, yel[2])
    c.vline(38, 16, 33, kur[0])

    # Three Arched Windows with Crimson Velvet Curtains & Glass Glints
    # 1) Front quarter window (x=19..25, y=18..24)
    # 2) Center door window (x=29..36, y=18..24)
    # 3) Rear quarter window (x=40..46, y=18..24)
    for wx0, wx1 in ((19, 25), (29, 36), (40, 46)):
        c.frame(wx0, 18, wx1, 24, kur[3])
        c.px(wx0, 18, kur[1])
        c.px(wx1, 18, kur[1])
        c.hline(wx0, wx1, 24, yel[2])  # brass window sill
        # Dark glass interior
        c.rect(wx0 + 1, 19, wx1 - 1, 23, gls[1])
        # Draped crimson velvet curtains at top corners
        c.px(wx0 + 1, 19, red[3])
        c.px(wx0 + 2, 19, red[4])
        c.px(wx0 + 1, 20, mapl[3])
        c.px(wx0 + 1, 21, mapl[2])
        c.px(wx1 - 1, 19, red[2])
        c.px(wx1 - 2, 19, mapl[3])
        c.px(wx1 - 1, 20, mapl[2])
        # Diagonal sky specular glint on glass
        c.line(wx0 + 2, 22, wx0 + 4, 20, gls[5])
        c.px(wx0 + 3, 21, gls[6])

    # Brass door handle & gilded school crest shield on center door (x=28..37, y=26..32)
    c.px(29, 27, yel[5])
    c.px(30, 27, yel[3])
    # Mini gilded Hogwarts/wizarding shield emblem at (32..34, 28..31)
    c.rect(32, 28, 34, 30, yel[3])
    c.px(32, 28, yel[5])
    c.px(33, 29, red[3])
    c.px(33, 31, yel[4])

    # -----------------------------------------------------------------------
    # Glowing Brass Side Carriage Lanterns (Front-left & Rear-right corners)
    # -----------------------------------------------------------------------
    for lx in (15, 49):
        # Brass chimney finial & hood
        c.px(lx + 1, 14, yel[5])
        c.hline(lx, lx + 2, 15, kur[3])
        c.px(lx, 15, yel[4])
        # Glowing warm amber lantern glass (y=16..18)
        c.rect(lx, 16, lx + 2, 18, ora[4])
        c.px(lx + 1, 16, yel[5])
        c.px(lx + 1, 17, cre[6])
        c.px(lx + 1, 18, yel[4])
        # Brass bottom cone & bracket
        c.hline(lx, lx + 2, 19, yel[3])
        c.px(lx + 1, 20, yel[2])

    # -----------------------------------------------------------------------
    # Foreground Spoked Carriage Wheels (smaller front r=6, larger rear r=7)
    # -----------------------------------------------------------------------
    draw_spoked_wheel(
        c, 14, 37, 6,
        wood_rim=ced[3], wood_dark=wod[1], spoke_col=wod[4],
        tire_lit=stl[4], tire_dark=kur[0], hub_lit=yel[5], hub_dark=yel[3],
    )
    draw_spoked_wheel(
        c, 48, 36, 7,
        wood_rim=ced[3], wood_dark=wod[1], spoke_col=wod[4],
        tire_lit=stl[4], tire_dark=kur[0], hub_lit=yel[5], hub_dark=yel[3],
    )

    return c


# ---------------------------------------------------------------------------
# 3. wz-w02-st-chestnut (3x2 = 48x32, Class A)
# Snow-dusted timber street vendor cart with smoking iron roaster and warm paper cones.
# ---------------------------------------------------------------------------
def make_chestnut() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    flw = R["floorwood"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]
    ora = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    cre = R["cream"]
    kin = R["kinari"]
    fol = R["foliage"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Soft bottom-right ground shadow & fallen snow flecks
    c.ellipse(23.0, 28.5, 18.0, 2.2, asp[0])
    c.hline(8, 38, 30, asp[1])
    c.px(10, 29, cwh[4])
    c.px(11, 29, whi[5])
    c.px(35, 29, whi[5])
    c.px(36, 29, cwh[3])

    # Far wheel peeking behind cart (cx=22, cy=23, r=4)
    draw_spoked_wheel(
        c, 22, 23, 4,
        wood_rim=dkw[3], wood_dark=dkw[1], spoke_col=dkw[2],
        tire_lit=kur[2], tire_dark=kur[0], hub_lit=yel[2], hub_dark=yel[1],
    )

    # Wooden push handles extending right (x=37..45, y=10..16)
    c.hline(37, 43, 10, wod[4])  # far handle
    c.hline(37, 43, 11, dkw[1])
    c.px(43, 10, whi[5])         # tiny snow fleck on far handle
    c.hline(38, 45, 14, ced[4])  # near handle
    c.hline(38, 45, 15, wod[2])
    c.vline(38, 13, 16, kur[2])  # iron handle socket
    c.px(44, 13, whi[6])
    c.px(45, 14, cwh[4])

    # Support prop legs (right leg x=33..35, y=24..29)
    c.rect(33, 24, 35, 29, dkw[0])
    c.vline(34, 24, 28, wod[4])
    c.hline(33, 35, 29, kur[2])

    # -----------------------------------------------------------------------
    # 3/4 Top Timber Counter Deck (x=4..38, y=8..15 -> 8px visible top surface!)
    # -----------------------------------------------------------------------
    c.rect(4, 8, 38, 15, dkw[1])
    c.rect(5, 9, 37, 14, flw[3])
    c.hline(5, 37, 9, ced[4])
    c.hline(5, 37, 11, wod[2])   # plank seam
    c.hline(5, 37, 12, flw[4])
    c.hline(4, 38, 15, ced[5])   # crisp sunlit 3/4 front counter lip

    # Crisp winter snow piled along back-left & front-right counter rims
    for sx, sy, sc in [
        (4, 7, whi[6]), (5, 7, whi[6]), (6, 7, whi[5]), (7, 7, cwh[4]),
        (4, 8, whi[5]), (5, 8, whi[6]), (6, 8, cwh[4]), (7, 8, cwh[2]), (8, 8, cwh[3]),
        (5, 9, cwh[3]),
        (20, 7, whi[6]), (21, 7, whi[5]), (22, 7, cwh[4]),
        (20, 8, cwh[4]), (21, 8, cwh[3]),
        (33, 14, whi[6]), (34, 14, whi[6]), (35, 14, whi[5]), (36, 14, whi[6]), (37, 14, cwh[4]),
        (34, 15, cwh[4]), (35, 15, whi[5]), (36, 15, cwh[3]), (37, 15, cwh[2]),
    ]:
        c.px(sx, sy, sc)

    # -----------------------------------------------------------------------
    # Front Timber Cart Body (x=5..37, y=16..25)
    # -----------------------------------------------------------------------
    c.rect(5, 16, 37, 25, dkw[0])
    for x in range(6, 37):
        if (x - 6) % 4 == 0:
            c.vline(x, 16, 24, dkw[1])  # vertical plank groove
        elif (x - 6) % 4 == 1:
            c.vline(x, 16, 24, ced[3])  # sunlit plank edge
        else:
            c.vline(x, 16, 24, wod[3])
    c.hline(6, 36, 16, wod[1])  # under-lip overhang shadow

    # Wrought-iron corner straps & bolts on cart body
    for ix in (5, 6, 36, 37):
        c.vline(ix, 16, 25, kur[1] if ix in (6, 37) else kur[3])
    c.px(6, 17, stl[4])
    c.px(6, 24, stl[4])
    c.px(36, 17, stl[3])
    c.px(36, 24, stl[3])

    # Glowing iron firebox vent grate under roaster (x=9..15, y=18..22)
    c.rect(9, 18, 15, 22, kur[1])
    c.frame(9, 18, 15, 22, kur[3])
    for gx in (10, 12, 14):
        c.px(gx, 19, ora[4])
        c.px(gx, 20, yel[5])
        c.px(gx, 21, red[3])

    # Hanging cream wooden menu board on right front (x=25..34, y=18..23)
    c.rect(25, 18, 34, 23, dkw[1])
    c.rect(26, 19, 33, 22, cre[5])
    c.px(27, 20, ora[4])  # tiny pumpkin glyph
    c.px(27, 21, ora[3])
    c.hline(29, 32, 20, wod[2])
    c.hline(29, 31, 21, red[2])

    # -----------------------------------------------------------------------
    # Smoking Cast-Iron Chestnut Roaster & Stovepipe (x=7..20, y=0..14)
    # -----------------------------------------------------------------------
    # Cylindrical riveted iron drum (x=8..19, y=7..14)
    c.rect(8, 8, 19, 13, kur[1])
    c.vline(8, 8, 13, kur[2])
    c.vline(9, 8, 13, stl[3])
    c.vline(10, 8, 13, kur[4])
    c.vline(18, 8, 13, kur[0])
    c.vline(19, 8, 13, kur[0])
    c.hline(9, 18, 14, kur[0])
    # Glowing coal damper slot on drum front (x=12..16, y=11..13)
    c.rect(12, 11, 16, 13, kur[0])
    c.px(13, 12, yel[5])
    c.px(14, 12, ora[5])
    c.px(15, 12, ora[3])
    c.px(10, 11, yel[3])  # brass rivet
    c.px(17, 11, yel[2])

    # 3/4 Open circular roasting pan on top (cx=13.5, cy=8.0, rx=5.8, ry=2.6)
    c.ellipse(13.5, 8.0, 5.8, 2.7, kur[3])
    c.ellipse(13.5, 8.0, 4.8, 2.0, ora[3])  # glowing hot coal bed
    # Glossy roasted chestnuts with scored cream cross-marks inside pan
    for cx_p, cy_p, cc in [
        (10, 8, cha[3]), (11, 7, cha[4]), (12, 8, dkw[3]), (13, 7, cha[3]),
        (14, 8, cha[4]), (15, 7, dkw[4]), (16, 8, cha[2]), (17, 8, cha[3]),
        (12, 9, ora[5]), (15, 9, yel[5]),  # live glowing embers peeking between nuts
    ]:
        c.px(cx_p, cy_p, cc)
    c.px(11, 8, cre[5])  # roasted chestnut split score
    c.px(14, 7, cre[5])
    c.px(16, 7, cre[4])
    # Top-left pan rim highlight
    c.hline(10, 15, 5, stl[4])
    c.px(9, 6, stl[4])

    # Stovepipe chimney & curling warm winter steam/smoke wisps (x=9..17, y=0..6)
    c.rect(9, 2, 11, 6, kur[1])
    c.vline(9, 2, 6, stl[4])
    c.vline(10, 2, 6, kur[3])
    c.hline(8, 12, 2, kur[4])  # conical rain cap
    c.px(10, 1, kur[5])
    # Whimsical smoke puffs drifting upper-right
    for sx, sy, sc in [
        (12, 2, cwh[4]), (13, 1, whi[5]), (14, 1, cwh[3]),
        (15, 0, whi[6]), (16, 0, cwh[4]), (17, 1, cwh[3]),
    ]:
        c.px(sx, sy, sc)

    # -----------------------------------------------------------------------
    # Roasted Pumpkins & Warm Paper Cones on Right Deck (x=21..36, y=5..13)
    # -----------------------------------------------------------------------
    # Brass warming tray (x=21..29, y=9..13)
    c.rect(21, 9, 29, 13, yel[2])
    c.hline(21, 29, 9, yel[4])
    # Whole ribbed mini-pumpkin (x=22..26, y=6..11)
    c.ellipse(24.0, 9.0, 2.4, 2.1, ora[3])
    c.vline(23, 7, 10, ora[5])  # sunlit left pumpkin rib
    c.vline(24, 7, 10, ora[3])
    c.vline(25, 7, 10, ora[4])
    c.vline(26, 8, 10, red[2])  # shaded right rib
    c.px(24, 6, fol[3])         # green pumpkin stem
    # Roasted golden pumpkin wedges next to it (x=27..29, y=10..12)
    c.px(27, 10, yel[5])
    c.px(28, 10, ora[5])
    c.px(27, 11, ora[4])
    c.px(28, 11, ora[3])
    c.px(29, 11, red[3])

    # Wooden rack holding 3 upright rolled warm paper cones of chestnuts (x=30..36, y=6..13)
    c.rect(30, 10, 36, 13, wod[2])
    c.hline(30, 36, 10, ced[4])
    for kx in (31, 33, 35):
        # Rolled paper cone tapering down
        c.px(kx, 7, cha[4])       # warm chestnut peeking out top!
        c.px(kx + 1, 7, ora[4])   # warm roast glow
        c.px(kx, 8, cre[6])       # sunlit paper cone rim
        c.px(kx + 1, 8, cre[4])
        c.px(kx, 9, cre[5])
        c.px(kx + 1, 9, kin[2])
        c.px(kx, 10, cre[4])
        c.px(kx, 11, kin[3])

    # Foreground spoked wooden vendor cart wheel (cx=19, cy=24, r=6)
    draw_spoked_wheel(
        c, 19, 24, 6,
        wood_rim=ced[4], wood_dark=wod[1], spoke_col=ced[3],
        tire_lit=stl[4], tire_dark=kur[0], hub_lit=yel[5], hub_dark=yel[3],
    )

    return c


# ---------------------------------------------------------------------------
# 4. wz-w02-st-kiosk (3x3 = 48x48, Class A)
# Green-painted Victorian octagonal street newsstand displaying magical broadsheets and posters.
# ---------------------------------------------------------------------------
def make_kiosk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    mid = R["midori"]
    grn = R["green"]
    kur = R["kuro"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    kin = R["kinari"]
    red = R["red"]
    aka = R["aka"]
    blu = R["blue"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    stn = R["stone"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.poly([(9, 42), (41, 41), (43, 45), (34, 46), (13, 46)], asp[0])
    c.hline(14, 36, 47, asp[1])

    # -----------------------------------------------------------------------
    # Octagonal Cut-Stone Plinth Base (y=39..45, 3 distinct facets!)
    # -----------------------------------------------------------------------
    # Left angled plinth facet (x=8..14, stepping y=40->43)
    c.poly([(8, 40), (15, 42), (15, 45), (8, 42)], stn[4])
    c.line(8, 40, 14, 42, stn[5])
    # Center front plinth facet (x=15..32, y=42..45)
    c.rect(15, 42, 32, 45, stn[3])
    c.hline(15, 32, 42, stn[4])
    c.hline(15, 32, 45, stn[1])
    c.vline(23, 42, 45, stn[2])  # stone joint
    # Right angled plinth facet (x=33..39, stepping y=43->40)
    c.poly([(32, 42), (39, 40), (39, 42), (32, 45)], stn[1])
    c.line(33, 42, 39, 40, stn[2])

    # -----------------------------------------------------------------------
    # Octagonal Kiosk Body (3 Visible Vertical Facets: Left, Front, Right)
    # -----------------------------------------------------------------------
    # 1) Left Angled Facet (x=8..14, y=17..41) - top-left lit heritage green
    c.poly([(8, 17), (15, 19), (15, 42), (8, 40)], mid[3])
    c.vline(8, 17, 40, mid[1])   # outer left dark green contour
    c.vline(9, 17, 40, mid[5])   # turned left corner pilaster highlight
    # Two magical posters on left facet (x=10..13)
    # Upper "WANTED" moving-portrait broadsheet (y=20..26)
    c.rect(10, 20, 13, 26, cre[5])
    c.hline(10, 13, 20, red[3])
    c.rect(11, 22, 12, 24, kur[2])  # moving wizard portrait box
    c.hline(10, 13, 25, kin[2])
    # Lower Quidditch match poster (y=28..34)
    c.rect(10, 28, 13, 34, yel[4])
    c.rect(11, 29, 12, 31, blu[3])
    c.hline(10, 13, 33, red[3])
    # Lower green wainscot panel on left facet (y=36..40)
    c.frame(10, 36, 13, 39, mid[2])
    c.px(11, 37, mid[4])

    # 2) Right Angled Facet (x=33..39, y=17..41) - shaded heritage green
    c.poly([(32, 19), (39, 17), (39, 40), (32, 42)], mid[1])
    c.vline(39, 17, 40, mid[0])  # outer right contour
    c.vline(38, 17, 40, mid[2])  # right corner pilaster
    # Overlapping magical playbills & proclamations on right facet (x=34..37)
    c.rect(34, 20, 37, 26, kin[4])
    c.hline(34, 37, 21, mid[2])
    c.rect(35, 23, 36, 24, aka[3])
    c.rect(34, 28, 37, 34, cre[4])
    c.hline(34, 37, 29, red[2])
    c.hline(35, 36, 31, kur[2])
    c.hline(34, 37, 33, blu[2])
    c.frame(34, 36, 37, 39, mid[0])

    # 3) Center Wide Serving Window & Newspaper Counter Facet (x=15..32, y=19..42)
    c.rect(15, 19, 32, 41, mid[2])
    # Fluted front corner pilasters with brass capitals (x=14..15 and x=32..33)
    c.vline(14, 19, 42, mid[4])
    c.vline(15, 19, 42, mid[3])
    c.hline(14, 15, 20, yel[4])
    c.vline(32, 19, 42, mid[2])
    c.vline(33, 19, 42, mid[0])
    c.hline(32, 33, 20, yel[3])

    # Illuminated interior kiosk window opening (x=16..31, y=21..31)
    c.rect(16, 21, 31, 31, wod[2])
    # Warm interior gas-lamp glow & back shelves
    c.rect(19, 22, 28, 30, ora[2])
    c.rect(20, 22, 27, 28, ora[3])
    c.ellipse(23.5, 24.0, 2.5, 2.0, yel[4])
    c.px(23, 22, yel[5])  # hanging brass lamp bulb inside booth
    c.px(24, 22, cre[6])
    c.hline(20, 27, 27, wod[3])  # interior magazine rack bar
    c.rect(21, 28, 23, 30, cre[4])
    c.rect(25, 28, 26, 30, yel[3])

    # Hanging broadsheet headline racks flanking window opening (x=16..19 & x=28..31)
    for hx0 in (16, 28):
        c.rect(hx0, 22, hx0 + 2, 29, cre[5])
        c.hline(hx0, hx0 + 2, 22, kur[2])   # newspaper masthead bar
        c.px(hx0 + 1, 24, aka[3])           # front-page photo
        c.px(hx0 + 1, 25, kur[2])
        c.hline(hx0, hx0 + 2, 27, kin[2])   # column text lines

    # Projecting 3/4 Counter Shelf Stacked with Daily Prophet Broadsheets (x=13..34, y=31..34)
    c.rect(13, 31, 34, 34, dkw[1])
    c.rect(14, 31, 33, 33, ced[4])   # 3/4 counter top surface
    c.hline(14, 33, 34, wod[2])      # counter front fascia
    # 3 Crisp Stacks of Folded Magical Newspapers on Counter!
    for nx in (15, 21, 27):
        c.rect(nx, 29, nx + 4, 32, cre[5])
        c.hline(nx, nx + 4, 29, cre[6])     # sunlit top page
        c.hline(nx + 1, nx + 3, 30, kur[2]) # bold headline print
        c.hline(nx, nx + 4, 32, kin[2])     # folded paper stack thickness
        c.vline(nx + 2, 29, 32, red[3])     # crimson paper bundle twine!

    # Lower Front Wainscot & Headline Poster Frame (x=16..31, y=35..41)
    c.rect(16, 35, 31, 41, mid[1])
    c.frame(17, 36, 30, 40, yel[2])  # brass poster frame
    c.rect(18, 37, 29, 39, cre[5])   # broadsheet billboard
    c.hline(19, 24, 37, kur[2])
    c.hline(19, 23, 39, aka[3])
    c.rect(26, 37, 28, 39, kur[2])   # moving portrait photo

    # -----------------------------------------------------------------------
    # 3/4 Tiered Octagonal Victorian Roof & Brass Finial (y=1..19)
    # -----------------------------------------------------------------------
    # Brass weathervane orb & spire finial (x=23..24, y=1..4)
    c.px(23, 1, yel[5])
    c.px(24, 1, yel[3])
    c.rect(23, 2, 24, 3, yel[4])
    c.px(24, 3, yel[2])
    c.hline(22, 25, 4, mid[3])

    # Upper octagonal cupola lantern tier (x=18..29, y=5..8)
    c.hline(19, 28, 5, mid[5])
    c.rect(18, 6, 29, 7, mid[2])
    c.vline(18, 6, 7, mid[4])
    c.vline(29, 6, 7, mid[0])
    # Tiny glowing transom vents in cupola
    for vx in (20, 23, 26):
        c.px(vx, 6, yel[4])
        c.px(vx + 1, 6, ora[3])
    c.hline(17, 30, 8, yel[3])  # brass cupola collar molding
    c.px(18, 8, yel[5])

    # Main 3/4 Sloped Octagonal Heritage-Green Roof (y=9..17, 3 distinct facets!)
    # Left sunlit facet: polygon from (17,9)-(20,9) down to (5,16)-(13,18)
    c.poly([(17, 9), (20, 9), (13, 18), (5, 16)], mid[4])
    c.line(17, 9, 5, 16, mid[5])
    # Center front facet: trapezoid (20,9)-(27,9) down to (34,18)-(13,18)
    c.poly([(20, 9), (27, 9), (34, 18), (13, 18)], mid[3])
    for ry in (11, 13, 16):
        c.hline(17, 30, ry, mid[2])  # subtle horizontal slate/copper seam
    # Right shaded facet: polygon (27,9)-(30,9) down to (42,16)-(34,18)
    c.poly([(27, 9), (30, 9), (42, 16), (34, 18)], mid[1])
    c.line(30, 9, 42, 16, mid[0])

    # Raised octagonal hip ribs separating the 3 roof facets
    c.line(20, 9, 13, 18, mid[5])
    c.line(27, 9, 34, 18, mid[0])

    # Crisp winter snow patch drifted onto upper-left roof facet!
    c.poly([(16, 10), (19, 10), (14, 15), (8, 15)], whi[5])
    c.line(16, 10, 9, 14, whi[6])
    c.line(8, 15, 14, 15, cwh[3])

    # Gilded roof signboard plaque on center roof facet (x=18..29, y=13..16)
    c.rect(18, 13, 29, 16, kur[1])
    c.frame(18, 13, 29, 16, yel[3])
    for gx in (20, 22, 24, 26, 27):
        c.px(gx, 14, yel[5])
        c.px(gx, 15, yel[4])

    # Scalloped Victorian Eave Valance following the 3-facet octagon!
    # Left angled eave (x=5..13, y=16..18)
    for x in range(5, 14):
        ey = 16 + (x - 5) // 4
        c.px(x, ey, yel[4] if x % 2 == 0 else mid[5])
        c.px(x, ey + 1, mid[1])
    # Center front eave (x=14..33, y=18..19)
    for x in range(14, 34):
        c.px(x, 18, yel[4] if x % 2 == 0 else grn[3])
        c.px(x, 19, mid[0] if x % 2 == 1 else yel[3])
    # Right angled eave (x=34..42, y=18..16)
    for x in range(34, 43):
        ey = 18 - (x - 34) // 4
        c.px(x, ey, yel[2] if x % 2 == 0 else mid[2])
        c.px(x, ey + 1, mid[0])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w02-st-signpost (2x3 = 32x48, Class A)
# Weathered timber signpost with crooked painted arrows pointing to pub, station, and castle.
# ---------------------------------------------------------------------------
def make_signpost() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    flw = R["floorwood"]
    mid = R["midori"]
    nav = R["navy"]
    brk = R["brick"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    red = R["red"]
    kur = R["kuro"]
    stl = R["steel"]
    stn = R["stone"]
    pav = R["pavement"]
    mos = R["moss"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(17.5, 44.0, 8.5, 2.2, asp[0])
    c.hline(11, 24, 46, asp[1])

    # Stacked cobblestone & snow cairn collar at base (x=9..23, y=38..44)
    c.ellipse(16.0, 41.5, 6.8, 3.0, stn[1])
    # Individual rounded stones
    c.rect(10, 41, 13, 43, stn[3])
    c.hline(10, 12, 41, stn[5])
    c.rect(14, 41, 18, 44, pav[3])
    c.hline(14, 17, 41, pav[5])
    c.rect(19, 41, 22, 43, stn[2])
    c.px(19, 41, stn[4])
    c.px(20, 43, mos[2])  # winter moss tuft
    c.px(21, 42, mos[3])
    # Fresh snow drift piled on upper-left base stones (x=9..15, y=38..41)
    c.poly([(9, 40), (12, 38), (15, 39), (14, 41), (10, 41)], whi[5])
    c.hline(10, 13, 39, whi[6])
    c.hline(10, 14, 41, cwh[3])

    # Central Heavy Weathered Oak Post (x=14..18, y=5..41)
    for y in range(6, 41):
        c.px(14, y, dkw[1])
        c.px(15, y, ced[4] if y % 7 != 0 else ced[5])  # sunlit left chamfer
        c.px(16, y, wod[4] if y % 5 != 0 else wod[3])  # wood grain
        c.px(17, y, wod[2])
        c.px(18, y, dkw[0])

    # Wrought-iron post straps
    for iy in (8, 21, 35):
        c.hline(14, 18, iy, kur[2])
        c.px(15, iy, stl[4])
        c.px(18, iy, kur[0])

    # 3/4 Pyramidal Post Cap Topped with Puffy Winter Snow (x=13..19, y=3..7)
    c.rect(13, 5, 19, 7, wod[2])
    c.hline(13, 19, 7, dkw[0])
    # Snow cap on post finial
    c.hline(14, 18, 3, whi[6])
    c.hline(13, 19, 4, whi[6])
    c.px(18, 4, whi[5])
    c.px(19, 4, cwh[4])
    c.hline(13, 19, 5, cwh[4])
    c.px(13, 5, whi[5])
    c.px(19, 5, cwh[2])

    # -----------------------------------------------------------------------
    # 4 Crooked Multi-Directional Painted Arrow Signboards!
    # -----------------------------------------------------------------------
    # 1) TOP SIGN: Castle Arrow pointing UPPER-RIGHT (x=13..29, y=9..14, tilted up-right)
    for x in range(13, 30):
        dy = -((x - 13) // 7)  # crooked upward tilt toward right!
        ty = 10 + dy
        by = 14 + dy
        if x >= 27:
            # Pointed arrow tip on right
            shrink = x - 26
            ty += shrink
            by -= shrink
        if ty <= by:
            for y in range(ty, by + 1):
                if y == ty:
                    c.px(x, y, ced[4])
                elif y == by or x == 13:
                    c.px(x, y, dkw[0])
                else:
                    c.px(x, y, nav[2] if x < 26 else ced[3])
    # Snow dusting along top edge of Castle sign
    for sx in range(14, 24):
        sy = 9 - ((sx - 13) // 7)
        c.px(sx, sy, whi[6] if sx < 20 else cwh[4])
    # Gold castle turret glyph & rune script on Castle board
    c.px(24, 10, yel[5])
    c.px(24, 11, yel[4])
    c.px(25, 11, yel[4])
    for tx in (16, 18, 19, 21, 22):
        c.px(tx, 11 - ((tx - 13) // 7), cre[5])

    # 2) SECOND SIGN: Hogsmeade Station Arrow pointing LEFT (x=2..18, y=15..20, crooked down-left)
    for x in range(2, 19):
        dy = (18 - x) // 8  # tilts slightly down toward left tip!
        ty = 15 + dy
        by = 19 + dy
        if x <= 4:
            shrink = 5 - x
            ty += shrink
            by -= shrink
        if ty <= by:
            for y in range(ty, by + 1):
                if y == ty:
                    c.px(x, y, mid[5])
                elif y == by or x == 18:
                    c.px(x, y, mid[0])
                else:
                    c.px(x, y, mid[3] if x > 5 else mid[4])
    # Snow fleck on left sign + cream text & red steam-wheel dot
    c.hline(6, 11, 15, whi[6])
    c.px(12, 15, cwh[4])
    c.px(6, 18, red[4])
    c.px(7, 18, yel[4])
    for tx in (9, 11, 12, 14, 15):
        c.px(tx, 17 + ((18 - tx) // 8), cre[6])

    # 3) THIRD SIGN: Three Broomsticks Pub Arrow pointing LOWER-RIGHT (x=13..30, y=22..27)
    for x in range(13, 31):
        dy = (x - 13) // 8  # crooked downward tilt toward right!
        ty = 22 + dy
        by = 26 + dy
        if x >= 28:
            shrink = x - 27
            ty += shrink
            by -= shrink
        if ty <= by:
            for y in range(ty, by + 1):
                if x == 13 and y == ty + 2:
                    continue  # notched swallowtail on left end!
                if y == ty:
                    c.px(x, y, flw[5])
                elif y == by:
                    c.px(x, y, dkw[0])
                else:
                    c.px(x, y, brk[3] if x < 27 else flw[4])
    # Foamy golden butterbeer mug glyph & text on pub sign
    c.px(25, 24, cre[6])  # foam head
    c.px(25, 25, yel[4])  # gold mug
    c.px(26, 25, yel[3])
    for tx in (16, 17, 19, 21, 22):
        c.px(tx, 24 + ((tx - 13) // 8), cre[5])

    # 4) FOURTH SIGN: Shops / Village Arrow pointing FRONT-LEFT (x=3..17, y=28..33)
    for x in range(3, 18):
        ty, by = 28, 32
        if x <= 5:
            shrink = 6 - x
            ty += shrink
            by -= shrink
        if ty <= by:
            for y in range(ty, by + 1):
                if y == ty:
                    c.px(x, y, ced[5])
                elif y == by or x == 17:
                    c.px(x, y, dkw[1])
                else:
                    c.px(x, y, ced[3])
    # Burned darkwood rune lettering on 4th plank
    for tx in (7, 9, 10, 12, 14):
        c.px(tx, 30, dkw[1])

    # Wrought-iron scroll bracket & tiny glowing wayfarer brass lantern (x=19..24, y=29..36)
    c.hline(19, 22, 30, kur[3])
    c.px(20, 29, stl[4])
    c.px(22, 31, yel[4])  # lantern ring
    c.hline(21, 23, 32, kur[3])
    c.rect(21, 33, 23, 34, ora[4])
    c.px(22, 33, cre[6])  # bright lantern flame
    c.px(22, 34, yel[5])
    c.hline(21, 23, 35, yel[3])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w02-st-snow-bench (3x2 = 48x32, Class A)
# Curved wrought-iron and oak street bench dusted with crisp white winter snow.
# ---------------------------------------------------------------------------
def make_snow_bench() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    flw = R["floorwood"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground drop shadow & snow tufts at iron feet
    c.ellipse(25.0, 28.5, 19.5, 2.0, asp[0])
    c.hline(8, 42, 30, asp[1])

    # Wrought-iron under-seat tie-rod stretcher & 3 sets of scrolled Victorian legs
    c.hline(7, 40, 26, kur[2])
    c.hline(8, 39, 25, stl[3])
    for lx in (6, 23, 40):
        # Rear leg (y=23..27)
        c.vline(lx + 1, 23, 27, kur[1])
        # Front cabriole scrolled leg (y=23..29)
        c.vline(lx, 23, 28, kur[3] if lx < 30 else kur[2])
        c.px(lx, 24, stl[4])
        c.px(lx - 1, 28, kur[4])  # curled Victorian foot pad
        c.px(lx, 29, kur[0])
        c.px(lx + 1, 29, cwh[4])  # snow speck at foot

    # -----------------------------------------------------------------------
    # Curved Wrought-Iron & Oak Slatted Backrest (x=5..42, y=4..15)
    # -----------------------------------------------------------------------
    # Arched wrought-iron top crest rail (higher in middle x=15..32)
    for x in range(6, 42):
        cy = 5 if 15 <= x <= 32 else (6 if 10 <= x <= 37 else 7)
        c.px(x, cy, stl[4] if x < 28 else kur[3])
        c.px(x, cy + 1, kur[1])
    # Decorative brass medallion in center of iron crest
    c.rect(23, 5, 24, 6, yel[4])
    c.px(23, 5, yel[5])

    # Vertical iron backrest stiles (left x=6..7, center x=23..24, right x=40..41)
    for sx in (6, 23, 40):
        c.vline(sx, 7, 15, kur[3])
        c.vline(sx + 1, 7, 15, kur[0])

    # Three warm horizontal oak backrest slats (y=8..9, y=11..12, y=14..15)
    for sy in (8, 11, 14):
        c.hline(7, 39, sy, ced[4])
        c.hline(7, 39, sy + 1, wod[3])
        # Subtle wood grain & center iron strap division
        c.px(13, sy, ced[5])
        c.px(31, sy, flw[4])
        c.px(23, sy, kur[3])
        c.px(24, sy, kur[1])
        c.px(23, sy + 1, kur[2])
        c.px(24, sy + 1, kur[0])

    # Crisp Fluffy Winter Snow Draped over Backrest Crest (left & right wings)
    for sx, sy, sc in [
        # Left backrest snow pillow (x=6..19, y=4..8)
        (9, 5, whi[6]), (10, 5, whi[6]), (11, 5, whi[6]), (12, 5, whi[5]),
        (15, 4, whi[6]), (16, 4, whi[6]), (17, 4, whi[5]), (18, 4, cwh[4]),
        (7, 6, whi[6]), (8, 6, whi[6]), (9, 6, whi[6]), (10, 6, whi[5]), (11, 6, whi[5]),
        (12, 6, cwh[4]), (13, 6, whi[6]), (14, 5, whi[6]), (15, 5, whi[5]), (16, 5, cwh[4]),
        (17, 5, cwh[3]), (18, 5, cwh[2]),
        (7, 7, cwh[4]), (8, 7, whi[5]), (9, 7, cwh[3]), (10, 7, cwh[2]), (11, 7, cwh[3]),
        (13, 7, cwh[3]), (14, 6, cwh[3]), (15, 6, cwh[2]),
        # Right backrest snow drift (x=29..41, y=4..8)
        (30, 4, whi[6]), (31, 4, whi[5]), (32, 5, whi[6]), (33, 5, whi[6]), (34, 5, whi[5]),
        (35, 5, cwh[4]), (36, 6, whi[6]), (37, 6, whi[5]), (38, 6, whi[5]), (39, 6, cwh[4]),
        (30, 5, cwh[4]), (31, 5, cwh[3]), (32, 6, whi[5]), (33, 6, cwh[4]), (34, 6, cwh[3]),
        (35, 6, cwh[2]), (36, 7, cwh[4]), (37, 7, cwh[3]), (38, 7, cwh[2]), (39, 7, cwh[2]),
        (40, 7, cwh[2]),
    ]:
        c.px(sx, sy, sc)

    # -----------------------------------------------------------------------
    # 3/4 Deep Horizontal Oak Seat Plane (x=5..42, y=16..23 -> 8px top plane!)
    # -----------------------------------------------------------------------
    c.rect(5, 16, 42, 23, dkw[0])
    # 4 front-to-back oak seat slats with dark gaps & bullnose front edge
    c.hline(6, 41, 16, wod[3])
    c.hline(6, 41, 17, ced[4])
    c.hline(6, 41, 18, dkw[1])  # slat gap 1
    c.hline(6, 41, 19, ced[4])
    c.hline(6, 41, 20, flw[4])
    c.hline(6, 41, 21, dkw[1])  # slat gap 2
    c.hline(6, 41, 22, ced[5])  # sunlit rolled front bullnose lip!
    c.hline(5, 42, 23, wod[1])  # front underside shadow
    # Center iron seat strap
    c.vline(23, 16, 23, kur[2])
    c.vline(24, 16, 23, kur[1])

    # Accumulated Winter Snow Blanket on Seat (left drift x=7..20 & right pillow x=32..40)
    # Left snow blanket on seat
    c.poly([(7, 16), (18, 16), (20, 19), (16, 22), (7, 21)], whi[5])
    c.hline(8, 16, 16, whi[6])
    c.hline(7, 18, 17, whi[6])
    c.hline(8, 15, 18, whi[6])
    c.line(18, 17, 20, 19, cwh[4])
    c.line(7, 21, 16, 22, cwh[3])
    c.hline(9, 16, 22, cwh[2])  # soft snow lip hanging slightly over front slat

    # Right snow pillow on seat
    c.poly([(32, 16), (40, 16), (40, 20), (34, 21), (31, 18)], whi[5])
    c.hline(33, 39, 16, whi[6])
    c.hline(32, 38, 17, whi[6])
    c.line(31, 18, 34, 21, cwh[3])
    c.hline(34, 39, 20, cwh[3])
    c.hline(35, 39, 21, cwh[2])

    # -----------------------------------------------------------------------
    # Foreground Scrolled Wrought-Iron Armrests (Left x=4..7, Right x=40..43)
    # -----------------------------------------------------------------------
    # Left armrest (sweeping from backrest y=12 forward to front scroll y=17..22)
    c.line(6, 12, 4, 17, stl[4])
    c.line(7, 13, 5, 17, kur[2])
    c.vline(4, 17, 21, stl[4])
    c.vline(5, 18, 22, kur[1])
    c.px(6, 20, kur[4])  # curled volute scroll
    c.px(6, 21, kur[0])
    c.px(5, 14, whi[6])  # tiny snow tuft on left armrest
    c.px(6, 14, cwh[3])

    # Right armrest
    c.line(40, 12, 42, 17, stl[3])
    c.line(41, 13, 43, 17, kur[0])
    c.vline(42, 17, 21, kur[3])
    c.vline(43, 18, 22, kur[0])
    c.px(41, 20, kur[3])
    c.px(41, 21, kur[0])
    c.px(42, 15, whi[5])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w02-st-bollard (3x1 = 48x16, Class A)
# Row of ornate black cast-iron street bollards linked by draped iron curb chains.
# ---------------------------------------------------------------------------
def make_bollard() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground shadow beneath bollards & chain sags
    for cx in (7, 24, 41):
        c.ellipse(cx + 1.0, 14.0, 4.2, 1.4, asp[0])
    for x in range(11, 21):
        c.px(x, 14, asp[1] if x in (11, 20) else asp[0])
    for x in range(28, 38):
        c.px(x, 14, asp[1] if x in (28, 37) else asp[0])

    # Draped Forged-Iron Curb Chains (catenary curve between bollards: 10..21 and 27..38)
    chain_y_offsets = [6, 7, 8, 9, 10, 10, 10, 10, 9, 8, 7, 6]
    for span_start in (10, 27):
        for i, cy in enumerate(chain_y_offsets):
            x = span_start + i
            # Interlocked oval chain links: alternate specular steel glint & dark iron hollow
            if i % 2 == 0:
                c.px(x, cy, stl[5])
                c.px(x, cy + 1, kur[1])
            else:
                c.px(x, cy, kur[3])
                c.px(x, cy + 1, kur[0])

    # Three Ornate Victorian Cast-Iron Bollards at cx = 7, 24, 41 (y=1..14)
    for cx in (7, 24, 41):
        # Stepped octagonal base flange (cx-3..cx+3, y=12..14)
        c.hline(cx - 3, cx + 3, 12, kur[4])
        c.px(cx - 2, 12, whi[5])  # dainty winter snow fleck on left flange
        c.px(cx - 1, 12, cwh[3])
        c.px(cx + 2, 12, kur[2])
        c.px(cx + 3, 12, kur[0])

        c.hline(cx - 3, cx + 3, 13, kur[2])
        c.px(cx - 3, 13, kur[3])
        c.px(cx - 2, 13, stl[4])
        c.px(cx + 2, 13, kur[1])
        c.px(cx + 3, 13, kur[0])
        c.hline(cx - 2, cx + 2, 14, kur[0])

        # Fluted cylindrical iron shaft (cx-2..cx+2, y=5..11)
        for y in range(5, 12):
            c.px(cx - 2, y, kur[1])
            c.px(cx - 1, y, stl[4])  # crisp sunlit left flute
            c.px(cx, y, kur[3])
            c.px(cx + 1, y, kur[1])
            c.px(cx + 2, y, kur[0])

        # Forged side eye-rings where chains attach at y=6
        if cx > 7:
            c.px(cx - 3, 6, stl[4])
            c.px(cx - 3, 7, kur[1])
        if cx < 41:
            c.px(cx + 3, 6, kur[3])
            c.px(cx + 3, 7, kur[0])

        # Gilded brass neck collar ring at y=5
        c.px(cx - 2, 5, yel[3])
        c.px(cx - 1, 5, yel[5])
        c.px(cx, 5, yel[4])
        c.px(cx + 1, 5, yel[2])
        c.px(cx + 2, 5, yel[1])

        # 3/4 Rounded Dome Cap (y=3..4) & Brass Acorn Finial (y=1..2)
        c.hline(cx - 2, cx + 2, 4, kur[3])
        c.px(cx - 1, 4, stl[5])
        c.px(cx + 2, 4, kur[0])

        c.hline(cx - 1, cx + 1, 3, kur[4])
        c.px(cx - 1, 3, whi[6])  # frost/snow highlight on dome crown
        c.px(cx + 1, 3, kur[1])

        c.px(cx - 1, 2, kur[3])
        c.px(cx, 2, yel[4])
        c.px(cx + 1, 2, kur[0])
        c.px(cx, 1, yel[5])      # bright brass acorn tip

    return c


# ---------------------------------------------------------------------------
# 8. wz-w02-st-snowman (2x2 = 32x32, Class A)
# Cheerful plump snowman wearing a crooked wizard hat, striped house scarf, and twig broom.
# ---------------------------------------------------------------------------
def make_snowman() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    whi = R["white"]
    cwh = R["coolwhite"]
    con = R["concrete"]
    pav = R["pavement"]
    nav = R["navy"]
    kur = R["kuro"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    mapl = R["maple"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    strw = R["straw"]
    asp = R["asphalt"]

    # Ground contact shadow & snow drift skirt (y=26..30)
    c.ellipse(17.0, 28.5, 9.5, 2.2, asp[0])
    c.ellipse(15.5, 27.5, 8.8, 2.4, cwh[2])
    c.hline(8, 20, 27, cwh[4])
    c.hline(9, 16, 26, whi[5])

    # Plump Lower Snowball Body (cx=15.0, cy=22.5, rx=7.2, ry=5.6)
    for y in range(16, 29):
        for x in range(7, 24):
            dx = (x - 15.0) / 7.2
            dy = (y - 22.5) / 5.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.77:
                    # Material-colored soft blue-slate snow contour (never harsh black!)
                    c.px(x, y, cwh[1] if (dx + dy) < 0 else pav[1])
                else:
                    light = -dx * 0.65 - dy * 0.55
                    if light > 0.25:
                        c.px(x, y, whi[6])
                    elif light > -0.10:
                        c.px(x, y, whi[5])
                    elif light > -0.40:
                        c.px(x, y, cwh[4])
                    else:
                        c.px(x, y, cwh[2])

    # Buttons down snowman belly (coal & middle brass coat button)
    c.px(14, 21, kur[1])
    c.px(14, 23, yel[4])  # whimsical brass wizard-coat button!
    c.px(15, 23, yel[2])
    c.px(14, 26, kur[1])

    # Gnarled Left Twig Arm (x=3..8, y=17..20)
    c.line(8, 20, 4, 18, wod[3])
    c.line(8, 21, 5, 19, dkw[1])
    c.px(3, 17, wod[4])  # branched twig fingers
    c.px(3, 19, wod[2])

    # Plump Upper Head Snowball (cx=15.0, cy=13.8, rx=5.0, ry=4.4)
    for y in range(9, 19):
        for x in range(9, 21):
            dx = (x - 15.0) / 5.0
            dy = (y - 13.8) / 4.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.72:
                    c.px(x, y, cwh[1] if (dx + dy) < 0.1 else con[1])
                else:
                    light = -dx * 0.65 - dy * 0.55
                    if light > 0.20:
                        c.px(x, y, whi[6])
                    elif light > -0.15:
                        c.px(x, y, whi[5])
                    else:
                        c.px(x, y, cwh[3])

    # Cheerful Face: twinkling coal eyes, carrot nose, pebble smile
    c.px(12, 13, kur[1])
    c.px(16, 13, kur[1])
    # Pointy orange carrot nose projecting front-left
    c.px(14, 14, ora[3])
    c.px(13, 14, ora[4])
    c.px(12, 15, ora[5])
    # Happy pebble smile
    c.px(12, 16, con[0])
    c.px(14, 16, kur[1])
    c.px(16, 16, kur[1])
    c.px(17, 15, con[0])

    # Cozy Crimson-and-Gold Striped House Scarf (x=10..21, y=17..25)
    for x in range(10, 21):
        is_gold = ((x - 10) // 2) % 2 == 1
        c.px(x, 17, yel[5] if is_gold else red[4])
        c.px(x, 18, yel[3] if is_gold else red[2])
    c.px(10, 18, mapl[1])
    c.px(20, 18, mapl[1])
    # Dangling striped scarf tail with gold fringe (x=17..20, y=19..25)
    for y in range(19, 25):
        is_gold = ((y - 19) // 2) % 2 == 0
        c.px(18, y, yel[4] if is_gold else red[3])
        c.px(19, y, yel[3] if is_gold else mapl[3])
        c.px(20, y, mapl[1])
    c.px(18, 25, yel[5])  # fringe tassels
    c.px(19, 25, red[3])

    # Crooked Pointed Wizard Hat with Gold Buckle (y=1..11)
    # Curved 3/4 wide hat brim tilted slightly down-right (x=7..23, y=8..11)
    c.poly([(7, 9), (14, 8), (23, 10), (22, 11), (14, 10), (8, 10)], nav[1])
    c.line(7, 9, 15, 8, nav[3])   # sunlit upper-left brim edge
    c.line(15, 8, 23, 10, nav[2])
    c.line(8, 10, 21, 11, kur[0]) # brim underside shadow over forehead
    # Fresh snow fleck on left hat brim
    c.px(8, 9, whi[6])
    c.px(9, 9, whi[5])
    c.px(10, 9, cwh[4])

    # Crimson hatband & gleaming brass buckle (x=11..19, y=7..9)
    c.hline(11, 19, 8, mapl[2])
    c.rect(14, 7, 16, 9, yel[4])
    c.px(14, 7, yel[5])
    c.px(15, 8, nav[1])  # center of square buckle

    # Crooked conical crown leaning & curling right at tip (y=1..7)
    c.poly([(11, 7), (19, 8), (18, 4), (14, 3)], nav[2])
    c.line(11, 7, 14, 3, nav[4])  # sunlit left cone slope
    c.line(12, 7, 15, 3, nav[3])
    c.line(19, 7, 18, 4, nav[0])  # shaded right slope
    # Bent wizard hat tip curling right (x=14..22, y=1..4)
    c.poly([(14, 3), (17, 1), (21, 2), (22, 4), (18, 4)], nav[2])
    c.line(14, 3, 17, 1, nav[4])
    c.line(17, 1, 21, 2, nav[3])
    c.px(22, 3, nav[1])
    c.px(22, 4, kur[0])

    # Right Twig Arm Holding Miniature Wizard Twig Broomstick (x=21..29, y=7..28)
    c.line(21, 19, 25, 18, wod[2])  # right stick arm
    # Diagonal polished ash broom handle ((28,7) -> (25,20))
    c.line(28, 7, 25, 20, ced[4])
    c.line(29, 8, 26, 20, wod[2])
    c.px(28, 7, yel[4])             # brass handle pommel
    # Gold broom bristle binding collar at (24..26, 20..21)
    c.hline(24, 26, 20, yel[4])
    c.hline(24, 26, 21, yel[2])
    # Flared birch/straw twig broom tail resting at bottom-right (x=22..27, y=22..28)
    c.poly([(24, 22), (26, 22), (27, 27), (22, 28)], wod[3])
    c.line(24, 22, 22, 28, strw[4])
    c.line(25, 22, 24, 28, strw[3])
    c.line(25, 23, 25, 28, dkw[1])  # twig bristle grooves
    c.line(26, 22, 27, 27, dkw[1])
    c.px(23, 27, strw[5])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w02-st-clock-post (2x3 = 32x48, Class A)
# Tall cast-iron Victorian street pillar topped with an illuminated gold-rimmed clock.
# ---------------------------------------------------------------------------
def make_clock_post() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    mid = R["midori"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    wod = R["wood"]
    stn = R["stone"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow & cut-stone curb pad (y=43..46)
    c.ellipse(17.5, 45.0, 8.5, 1.8, asp[0])
    c.hline(10, 24, 46, asp[1])
    # Stone curb plinth (x=9..22, y=43..45)
    c.hline(9, 22, 43, stn[5])
    c.px(21, 43, stn[3])
    c.px(22, 43, stn[2])
    c.rect(9, 44, 22, 45, stn[3])
    c.vline(9, 43, 45, stn[4])
    c.vline(21, 44, 45, stn[1])
    c.vline(22, 44, 45, stn[0])

    # Octagonal Cast-Iron Pedestal Base (x=10..21, y=35..42)
    c.hline(10, 21, 41, kur[4])
    c.px(11, 41, stl[4])
    c.px(21, 41, kur[0])
    c.rect(10, 42, 21, 42, kur[1])
    c.px(10, 42, kur[3])
    c.px(21, 42, kur[0])

    # Paneled pedestal body (x=11..20, y=36..40) with brass relief plaque
    c.rect(11, 36, 20, 40, kur[2])
    c.vline(11, 36, 40, kur[3])
    c.vline(12, 36, 40, stl[4])
    c.vline(19, 36, 40, kur[1])
    c.vline(20, 36, 40, kur[0])
    c.rect(14, 37, 17, 39, yel[3])  # gilded relief plaque
    c.px(14, 37, yel[5])
    c.px(17, 39, yel[1])

    # 3/4 Sloped pedestal cap with snow fleck at y=35
    c.hline(11, 20, 35, kur[4])
    c.px(11, 35, whi[6])
    c.px(12, 35, whi[5])
    c.px(13, 35, cwh[4])
    c.px(20, 35, kur[0])

    # Fluted Victorian Cast-Iron Column Shaft (x=13..18, y=23..34)
    for y in range(23, 35):
        c.px(13, y, kur[1])
        c.px(14, y, stl[4])  # sunlit flute 1
        c.px(15, y, kur[2])
        c.px(16, y, kur[4])  # flute 2
        c.px(17, y, kur[1])
        c.px(18, y, kur[0])

    # Gilded brass torus collar rings along shaft (y=24, y=29)
    for ry in (24, 29):
        c.hline(12, 19, ry, yel[3])
        c.px(13, ry, yel[5])
        c.px(14, ry, yel[4])
        c.px(18, ry, yel[2])
        c.px(19, ry, yel[1])

    # Ornate Wrought-Iron Capital & S-Scroll Support Brackets (x=7..24, y=19..23)
    c.hline(11, 20, 22, kur[3])
    c.px(12, 22, stl[4])
    c.hline(10, 21, 21, kur[4])
    c.hline(9, 22, 20, kur[2])
    # Left S-scroll bracket (x=7..11, y=19..23)
    c.px(7, 19, stl[4])
    c.px(7, 20, kur[3])
    c.px(8, 21, yel[4])  # brass scroll rosette
    c.px(9, 21, kur[3])
    c.px(10, 22, stl[4])
    c.px(11, 23, kur[2])
    # Right S-scroll bracket (x=20..24, y=19..23)
    c.px(24, 19, kur[2])
    c.px(24, 20, kur[1])
    c.px(23, 21, yel[3])  # brass scroll rosette
    c.px(22, 21, kur[1])
    c.px(21, 22, kur[2])
    c.px(20, 23, kur[0])

    # -----------------------------------------------------------------------
    # 3/4 Four-Face Turret Clock Housing (x=7..24, y=1..19)
    # -----------------------------------------------------------------------
    # Gilded spire finial (x=14..15, y=1..3)
    c.px(14, 1, yel[5])
    c.px(15, 1, yel[3])
    c.px(14, 2, yel[4])
    c.px(15, 2, yel[2])
    c.hline(13, 16, 3, kur[3])

    # 3/4 Sloped Copper-Verdigris & Cast-Iron Mansard Turret Roof (x=7..24, y=4..8)
    c.hline(10, 20, 4, mid[4])
    c.px(10, 4, whi[6])  # snow glint on roof crown
    c.px(11, 4, cwh[4])
    c.px(19, 4, mid[2])
    c.px(20, 4, mid[1])

    c.hline(9, 21, 5, mid[3])
    c.px(9, 5, whi[5])
    c.px(10, 5, mid[5])
    c.px(20, 5, mid[1])
    c.px(21, 5, mid[0])

    c.hline(8, 22, 6, mid[3])
    c.px(8, 6, mid[5])
    c.px(9, 6, mid[4])
    c.px(14, 6, yel[5])  # gilded pediment cresting peak
    c.px(15, 6, yel[4])
    c.px(21, 6, mid[1])
    c.px(22, 6, mid[0])

    c.hline(7, 24, 7, kur[4])
    c.px(7, 7, whi[6])   # snow on upper-left cornice corner
    c.px(8, 7, cwh[4])
    c.px(13, 7, yel[4])
    c.px(14, 7, yel[5])
    c.px(15, 7, yel[4])
    c.px(16, 7, yel[3])
    c.px(23, 7, kur[1])
    c.px(24, 7, kur[0])

    c.hline(7, 24, 8, kur[1])
    c.px(7, 8, kur[3])
    c.px(20, 8, yel[3])
    c.px(24, 8, kur[0])

    # Cubic 3/4 Turret Box: Front Face (x=8..19, y=9..19) + Foreshortened Right Face (x=20..23, y=9..19)
    c.rect(8, 9, 19, 19, kur[2])
    c.vline(8, 9, 19, kur[3])
    c.hline(8, 23, 19, kur[0])
    # Gold corner filigree spandrels on front clock box
    for sx, sy in ((9, 9), (18, 9), (9, 18), (18, 18)):
        c.px(sx, sy, yel[3])

    # Shaded right side of 4-face turret box (x=20..23, y=9..19)
    c.rect(20, 9, 23, 18, kur[1])
    c.vline(23, 9, 19, kur[0])
    # Foreshortened Illuminated Side Clock Face on Right Facet (x=21..22, y=11..17)
    c.rect(21, 10, 22, 17, yel[2])  # side gold bezel
    c.px(21, 10, yel[3])
    c.vline(21, 11, 16, cre[5])     # glowing side dial sliver
    c.vline(22, 11, 16, yel[4])
    c.px(21, 13, kur[1])            # side clock hand
    c.px(21, 14, kur[1])

    # Main Circular Gold-Rimmed Illuminated Front Clock Dial (cx=13.5, cy=14.0, r=4.8)
    for y in range(9, 19):
        for x in range(9, 19):
            dist = math.hypot(x - 13.5, y - 13.8)
            if 3.7 <= dist <= 4.95:
                # Gleaming gilded brass circular bezel
                is_tl = (x - 13.5) + (y - 13.8) <= 0
                c.px(x, y, yel[5] if is_tl else (yel[3] if y < 16 else ora[2]))
            elif dist < 3.7:
                # Warm illuminated ivory-amber glass dial
                c.px(x, y, cre[6] if dist < 2.2 else cre[5])

    # Warm amber rim glow inside dial + crisp cardinal ticks & clock hands (10:10)
    c.px(13, 10, wod[2])  # 12 o'clock tick
    c.px(14, 10, wod[2])
    c.px(17, 14, wod[2])  # 3 o'clock tick
    c.px(13, 17, wod[2])  # 6 o'clock tick
    c.px(10, 14, wod[2])  # 9 o'clock tick

    # Crisp clock hands: center pin at (13, 14), hour hand up-left, minute hand up-right
    c.px(13, 14, kur[0])
    c.px(14, 14, kur[1])
    c.px(12, 13, kur[1])  # hour hand (~10 o'clock)
    c.px(11, 12, kur[2])
    c.px(14, 13, kur[1])  # minute hand (~2 o'clock)
    c.px(15, 12, kur[1])
    c.px(16, 11, kur[2])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w02-st-cobble-dc (2x2 = 32x32, Class C, decal=True)
# Walkable cobblestone street decal with slushy puddle and fallen snow flecks.
# ---------------------------------------------------------------------------
def make_cobble_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    pav = R["pavement"]
    asp = R["asphalt"]
    gls = R["glass"]
    til = R["tile"]
    yel = R["yellow"]
    ora = R["orange"]
    whi = R["white"]
    cwh = R["coolwhite"]

    # Flat walkable Class C ground decal: NO hard border touching canvas edge, NO elevation drop shadow!
    # 1) Damp weathered cobblestone bed (irregular organic street patch inside x=3..28, y=4..27)
    cobbles = [
        # (x0, y0, x1, y1, base_col, hi_col)
        (8, 5, 12, 7, pav[2], pav[4]),
        (14, 4, 18, 6, stn[2], stn[4]),
        (20, 5, 24, 7, pav[3], stn[4]),
        (5, 8, 8, 10, stn[2], stn[4]),
        (24, 8, 27, 10, pav[2], pav[3]),
        (3, 12, 6, 14, pav[2], pav[4]),
        (25, 12, 28, 14, stn[2], stn[3]),
        (4, 16, 7, 18, stn[2], pav[4]),
        (25, 16, 28, 18, pav[1], pav[3]),
        (5, 20, 9, 22, pav[2], stn[4]),
        (23, 20, 27, 22, stn[2], stn[3]),
        (8, 23, 12, 25, stn[3], stn[4]),
        (14, 24, 18, 26, pav[2], pav[4]),
        (20, 23, 24, 25, pav[2], stn[3]),
    ]
    # Dark wet mortar bed connecting the cobble ring around the puddle
    c.ellipse(15.5, 15.5, 11.5, 9.8, asp[1])
    c.ellipse(11.0, 13.0, 7.5, 6.5, pav[0])
    c.ellipse(20.0, 17.5, 7.2, 6.0, asp[1])

    for x0, y0, x1, y1, bcol, hcol in cobbles:
        c.rect(x0, y0, x1, y1, bcol)
        c.hline(x0, x1 - 1, y0, hcol)       # wet stone top-left glint
        c.px(x0, y0 + 1, hcol)
        c.hline(x0 + 1, x1, y1, asp[0])     # wet crevice joint

    # 2) Organic Multi-Lobed Winter Meltwater Puddle (x=7..25, y=8..23)
    for y in range(7, 24):
        for x in range(6, 26):
            # Union of two overlapping organic ellipses for natural puddle contour
            d1 = ((x - 13.0) / 7.2) ** 2 + ((y - 14.5) / 5.6) ** 2
            d2 = ((x - 19.2) / 6.2) ** 2 + ((y - 16.8) / 4.8) ** 2
            d = min(d1, d2)
            if d <= 1.0:
                if d >= 0.76:
                    # Submerged wet stone & icy slush water rim
                    is_tl = (x - 15.5) + (y - 15.5) < -1.0
                    c.px(x, y, gls[1] if is_tl else cwh[2])
                elif d >= 0.48:
                    c.px(x, y, gls[2] if y < 15 else til[3])
                else:
                    c.px(x, y, gls[3] if (x + y) % 5 != 0 else gls[4])

    # Crisp diagonal winter-sky reflection streaks & warm shop-lantern shimmer on water!
    c.line(10, 14, 14, 11, gls[5])
    c.line(11, 14, 13, 12, gls[6])
    c.line(16, 19, 21, 15, gls[5])
    c.px(18, 17, gls[6])
    c.px(19, 16, gls[6])
    # Tiny golden-amber reflection of a nearby Hogsmeade street gas lamp in the puddle
    c.px(14, 16, ora[4])
    c.px(15, 16, yel[5])
    c.px(15, 17, ora[3])

    # Floating translucent slush/ice patches inside shallow puddle coves
    for sx, sy, sc in [
        (8, 12, cwh[4]), (9, 12, whi[5]), (9, 13, cwh[3]), (10, 12, cwh[3]),
        (21, 18, cwh[3]), (22, 18, whi[5]), (22, 19, cwh[4]), (23, 18, cwh[2]),
    ]:
        c.px(sx, sy, sc)

    # 3) Unmelted White Snow Pockets in Cobble Crevices & Scattered Fallen Snow Flecks
    snow_patches = [
        # Upper-left snow drift on cobbles
        (6, 6, whi[6]), (7, 6, whi[6]), (8, 6, whi[5]), (9, 6, cwh[4]),
        (5, 7, whi[6]), (6, 7, whi[5]), (7, 7, cwh[4]), (8, 7, cwh[3]),
        # Upper-right snow pocket
        (22, 6, whi[6]), (23, 6, whi[5]), (24, 6, cwh[4]),
        (23, 7, cwh[4]), (24, 7, cwh[3]), (25, 7, whi[5]),
        # Left edge snow pocket
        (4, 14, whi[6]), (5, 14, whi[5]), (5, 15, cwh[4]), (6, 15, cwh[3]),
        # Bottom-left snow clump
        (6, 22, whi[6]), (7, 22, whi[6]), (8, 22, whi[5]),
        (7, 23, cwh[4]), (8, 23, cwh[3]), (9, 23, cwh[3]),
        # Bottom-right snow pocket
        (18, 24, whi[6]), (19, 24, whi[5]), (20, 24, cwh[4]),
        (19, 25, cwh[4]), (20, 25, cwh[3]), (21, 25, whi[5]),
        # Dainty outlier snow flecks (walkable organic scatter)
        (11, 3, whi[5]), (12, 3, cwh[4]),
        (27, 9, whi[6]), (28, 10, cwh[4]),
        (2, 17, whi[5]), (3, 18, cwh[3]),
        (27, 21, whi[5]), (26, 22, cwh[3]),
        (13, 27, whi[6]), (14, 27, cwh[4]),
    ]
    for sx, sy, sc in snow_patches:
        c.px(sx, sy, sc)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w02-st-gas-lamp", 1, 3, "Class A", make_gas_lamp),
    ("wz-w02-st-carriage", 4, 3, "Class A", make_carriage),
    ("wz-w02-st-chestnut", 3, 2, "Class A", make_chestnut),
    ("wz-w02-st-kiosk", 3, 3, "Class A", make_kiosk),
    ("wz-w02-st-signpost", 2, 3, "Class A", make_signpost),
    ("wz-w02-st-snow-bench", 3, 2, "Class A", make_snow_bench),
    ("wz-w02-st-bollard", 3, 1, "Class A", make_bollard),
    ("wz-w02-st-snowman", 2, 2, "Class A", make_snowman),
    ("wz-w02-st-clock-post", 2, 3, "Class A", make_clock_post),
    ("wz-w02-st-cobble-dc", 2, 2, "Class C (decal)", make_cobble_dc),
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
        "W02 Diagon & Hogsmeade - Batch w02_b10 Street Lamps, Signpost, Carriage & Kiosk (4x QA + 1x | fable-city.json)",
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

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w02-", "")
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
