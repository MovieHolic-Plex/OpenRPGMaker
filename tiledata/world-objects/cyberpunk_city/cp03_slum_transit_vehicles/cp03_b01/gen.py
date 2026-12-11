#!/usr/bin/env python3
"""1-Pass Carbon Medium 3/4 pixel-art generator for cyberpunk_city / cp03_b01.

Batch: cp03_b01 — 사이버펑크 차량·스피너·네온 바이크 (10 items)
Locked palette: harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps(path: Path) -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in raw["ramps"].items():
        cols: list[RGBA] = []
        for hx in hex_list:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
            allowed.add(rgb)
        ramps[name] = cols
    return ramps, allowed


class SpriteCanvas:
    """Strict binary-alpha, palette-locked pixel-art canvas."""

    def __init__(self, w: int, h: int, ramps: dict[str, list[RGBA]], allowed: set[tuple[int, int, int]]) -> None:
        self.w = w
        self.h = h
        self.ramps = ramps
        self.allowed = allowed
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.im.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        return self.ramps[ramp][idx]

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None or col[3] == 0:
                self.pix[x, y] = (0, 0, 0, 0)
            else:
                rgb = (col[0], col[1], col[2])
                if rgb not in self.allowed or rgb == (0, 0, 0):
                    raise ValueError(f"Illegal color {rgb}")
                self.pix[x, y] = (col[0], col[1], col[2], 255)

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

    def box(self, x0: int, y0: int, x1: int, y1: int, fill: RGBA, border: RGBA) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def rrect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA, cut: int = 1) -> None:
        for y in range(y0, y1 + 1):
            dy = min(y - y0, y1 - y)
            inset = max(0, cut - dy)
            self.hline(x0 + inset, x1 - inset, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        """Scanline integer polygon fill without anti-aliasing."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    t = (yc - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[j] - 0.5))
                xb = int(math.floor(xs[j + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)
        for i in range(n):
            self.line(pts[i][0], pts[i][1], pts[(i + 1) % n][0], pts[(i + 1) % n][1], col)

    def ellipse(self, cx: int, cy: int, rx: int, ry: int, col: RGBA) -> None:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                nx = (x - cx) / max(0.5, rx + 0.35)
                ny = (y - cy) / max(0.5, ry + 0.35)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, col)

    def wheel(
        self,
        cx: int,
        cy: int,
        r: int,
        *,
        arch_col: RGBA | None = None,
        rim_outer: RGBA,
        rim_core: RGBA,
        hub_col: RGBA | None = None,
    ) -> None:
        if arch_col is not None:
            for y in range(cy - r - 1, cy + 1):
                for x in range(cx - r - 1, cx + r + 2):
                    if (x - cx) ** 2 + (y - cy) ** 2 <= (r + 1.4) ** 2:
                        self.px(x, y, arch_col)
        tire_dark = self.c("kuro", 0)
        tire_mid = self.c("kuro", 1)
        tire_hi = self.c("kuro", 2)
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if d2 <= (r + 0.35) ** 2:
                    if d2 >= (r - 1.3) ** 2:
                        self.px(x, y, tire_hi if (y < cy and x < cx + 1) else tire_dark)
                    elif d2 >= (r - 2.3) ** 2:
                        self.px(x, y, tire_mid)
                    elif d2 >= 1.5:
                        self.px(x, y, rim_outer)
                    else:
                        self.px(x, y, hub_col if hub_col is not None else rim_core)
        # Spoke / specular accents
        if r >= 5:
            self.px(cx - 1, cy - 2, rim_core)
            self.px(cx + 2, cy - 1, rim_core)
            self.px(cx - 2, cy + 1, rim_core)
            self.px(cx + 1, cy + 2, rim_outer)

    def windshield_34(self, pts: list[tuple[int, int]]) -> None:
        self.poly(pts, self.c("glass", 1))
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        x_min, x_max = min(xs), max(xs)
        y_min, y_max = min(ys), max(ys)
        for y in range(y_min + 1, y_max):
            for x in range(x_min + 1, x_max):
                if (0 <= x < self.w and 0 <= y < self.h) and self.pix[x, y] == self.c("glass", 1):
                    v = (x + y) - (x_min + y_min)
                    if v in (3, 4):
                        self.px(x, y, self.c("glass", 5))
                    elif v == 5:
                        self.px(x, y, self.c("glass", 3))
                    elif v in (8, 9):
                        self.px(x, y, self.c("glass", 4))
                    elif y >= y_max - 2:
                        self.px(x, y, self.c("glass", 0))

    def side_window(self, x0: int, y0: int, x1: int, y1: int, *, hud_cyan: bool = False) -> None:
        self.box(x0, y0, x1, y1, self.c("glass", 1), self.c("kuro", 0))
        self.hline(x0 + 1, x1 - 1, y1 - 1, self.c("glass", 0))
        # Diagonal sky glare slashes
        for d in range(y1 - y0 - 1):
            gx = x0 + 2 + d
            if gx < x1 - 1:
                self.px(gx, y1 - 1 - d, self.c("glass", 5))
            if gx + 1 < x1 - 1:
                self.px(gx + 1, y1 - 1 - d, self.c("glass", 3))
            gx2 = x0 + 6 + d
            if gx2 < x1 - 1:
                self.px(gx2, y1 - 1 - d, self.c("glass", 4))
        if hud_cyan and x1 - x0 >= 6:
            self.px(x1 - 3, y0 + 2, self.c("teal", 4))
            self.px(x1 - 2, y0 + 2, self.c("glass", 6))


# ---------------------------------------------------------------------------
# 1. cp-w03-veh-sport.png — 64x48 (4x3, Class A)
#    네온 언더글로우 사이버 스포츠카
# ---------------------------------------------------------------------------
def draw_sport(cv: SpriteCanvas) -> None:
    k = lambda i: cv.c("kuro", i)
    st = lambda i: cv.c("steel", i)
    gl = lambda i: cv.c("glass", i)
    tl = lambda i: cv.c("teal", i)
    wh = lambda i: cv.c("white", i)
    rd = lambda i: cv.c("red", i)

    # Grounded drop shadow + luminous cyan neon underglow
    cv.rrect(5, 38, 60, 44, cv.c("asphalt", 0), cut=2)
    cv.rrect(7, 39, 59, 43, k(0), cut=1)
    cv.hline(17, 46, 43, tl(1))
    cv.hline(19, 44, 42, tl(3))
    cv.hline(21, 42, 41, gl(5))
    cv.hline(24, 39, 41, gl(6))

    # Rear louvered engine deck & spoiler top face (9px deep 3/4 plane: y=13..21)
    cv.poly([(4, 15), (21, 12), (21, 21), (4, 23)], k(2))
    cv.hline(5, 20, 13, k(4))
    cv.hline(5, 20, 14, k(3))
    # Louver slats on top deck
    for lx in (9, 13, 17):
        cv.vline(lx, 14, 19, k(0))
        cv.vline(lx + 1, 14, 19, k(4))
    # Rear spoiler wing top & endplates
    cv.rect(3, 12, 7, 21, k(3))
    cv.hline(3, 7, 12, k(5))
    cv.hline(3, 7, 21, st(4))

    # Cabin roof top face (9px deep 3/4 horizontal plane: x=21..39, y=11..19)
    cv.rect(21, 11, 39, 19, k(3))
    cv.hline(21, 39, 11, k(5))  # far roof highlight
    cv.hline(22, 38, 12, k(4))
    cv.hline(21, 39, 19, k(6))  # crisp 1px front-edge specular separating top from side!
    cv.hline(21, 39, 20, k(0))  # 1px eave crease
    # Gullwing T-spine & roof hinge seams on top face
    cv.hline(24, 36, 15, k(1))
    cv.hline(24, 36, 14, k(4))
    cv.vline(24, 13, 19, k(1))
    cv.vline(36, 13, 19, k(1))
    cv.vline(25, 14, 18, k(5))
    cv.vline(35, 14, 18, k(5))

    # Swept 3/4 windshield connecting roof (x=39) to wedge hood (x=47)
    cv.windshield_34([(39, 11), (47, 17), (47, 25), (39, 20)])
    cv.line(39, 11, 47, 17, k(4))
    cv.line(39, 20, 47, 25, k(5))

    # Wedge front hood top face (8px deep 3/4 top surface: x=46..59, y=17..25)
    cv.poly([(46, 17), (58, 19), (60, 25), (46, 25)], k(3))
    cv.line(47, 17, 58, 19, k(5))
    cv.rect(48, 19, 55, 23, k(2))
    # Twin NACA hood intakes
    cv.hline(50, 53, 20, k(0))
    cv.hline(50, 53, 22, k(0))
    cv.hline(46, 59, 25, k(5))  # hood front-lip highlight
    cv.hline(46, 59, 26, k(0))

    # Near-side vertical coupe flank (y=21..38)
    cv.poly([(4, 23), (21, 21), (46, 26), (60, 26), (60, 36), (56, 38), (6, 38), (4, 35)], k(2))
    # Upper fender / beltline catch-light
    cv.hline(8, 21, 22, k(4))
    cv.hline(22, 46, 27, k(4))
    # Lower rocker shade + cyan neon side-skirt trim
    cv.rect(6, 34, 57, 38, k(1))
    cv.hline(6, 57, 38, k(0))
    cv.hline(21, 43, 36, tl(3))
    cv.hline(22, 42, 37, gl(5))

    # Side cockpit window + gullwing door cutlines
    cv.side_window(23, 21, 38, 26, hud_cyan=True)
    # Gullwing door seam lines angled down and across door panel
    cv.line(23, 21, 25, 34, k(0))
    cv.line(24, 27, 26, 34, k(4))
    cv.line(38, 21, 37, 34, k(0))
    cv.hline(25, 37, 34, k(0))
    # Flush cyan door handle LED
    cv.hline(27, 29, 29, gl(5))
    # Side mid-engine air scoop behind door
    cv.poly([(17, 27), (21, 27), (20, 33), (16, 33)], k(0))
    cv.vline(21, 27, 33, k(4))

    # Glowing Cyan Rear Lightbar (3/4 wrap-around rear deck + tail fascia)
    cv.rect(3, 22, 9, 29, tl(1))
    cv.rect(3, 23, 8, 27, gl(4))
    cv.hline(3, 8, 24, gl(6))
    cv.hline(4, 7, 25, wh(6))
    cv.vline(4, 16, 24, gl(5))
    cv.vline(5, 17, 24, gl(6))
    cv.px(6, 28, rd(4))  # brake indicator pip
    # Rear diffuser fins
    for dx in (4, 6, 8):
        cv.vline(dx, 33, 36, st(2))

    # Razor LED laser headlights & front aero splitter (x=55..60)
    cv.hline(55, 60, 28, gl(4))
    cv.hline(56, 60, 29, gl(6))
    cv.px(59, 29, wh(6))
    cv.hline(55, 60, 35, st(3))
    cv.hline(54, 60, 36, k(0))

    # Sport turbine wheels with cyan inner rim ring
    cv.wheel(14, 36, 6, arch_col=k(0), rim_outer=st(4), rim_core=gl(5), hub_col=st(6))
    cv.wheel(49, 36, 6, arch_col=k(0), rim_outer=st(4), rim_core=gl(5), hub_col=st(6))


# ---------------------------------------------------------------------------
# 2. cp-w03-veh-spin.png — 64x48 (4x3, Class A)
#    수직이착륙 경찰 플라잉 스피너
# ---------------------------------------------------------------------------
def draw_spin(cv: SpriteCanvas) -> None:
    k = lambda i: cv.c("kuro", i)
    nv = lambda i: cv.c("navy", i)
    kw = lambda i: cv.c("kawara", i)
    cw = lambda i: cv.c("coolwhite", i)
    st = lambda i: cv.c("steel", i)
    gl = lambda i: cv.c("glass", i)
    tl = lambda i: cv.c("teal", i)
    rd = lambda i: cv.c("red", i)
    bl = lambda i: cv.c("blue", i)
    yl = lambda i: cv.c("yellow", i)
    wh = lambda i: cv.c("white", i)

    # Hover ground shadow (detached 3px below hull!) + twin VTOL plasma ground rings
    cv.rrect(7, 41, 58, 45, cv.c("asphalt", 0), cut=2)
    cv.rrect(10, 42, 55, 44, k(0), cut=1)
    cv.ellipse(15, 43, 5, 1, tl(2))
    cv.hline(13, 17, 43, gl(4))
    cv.ellipse(48, 43, 5, 1, tl(2))
    cv.hline(46, 50, 43, gl(4))

    # Far-side VTOL thruster pods peeking along top silhouette (3/4 depth!)
    cv.rrect(8, 10, 18, 15, kw(2), cut=1)
    cv.hline(9, 17, 10, kw(4))
    cv.rrect(45, 12, 56, 17, kw(2), cut=1)
    cv.hline(46, 55, 12, kw(4))

    # Rear vector engine deck top face (8px deep: x=5..21, y=13..20)
    cv.poly([(5, 14), (21, 12), (21, 20), (5, 22)], nv(2))
    cv.hline(6, 20, 13, nv(4))
    # Twin stubby canted tail fins
    cv.poly([(5, 10), (10, 10), (12, 14), (5, 14)], nv(3))
    cv.hline(5, 10, 10, kw(5))
    cv.px(6, 11, rd(5))
    # Rear turbine vents on top deck
    cv.rect(11, 15, 18, 18, k(0))
    cv.hline(12, 17, 16, tl(4))

    # Armored white police cabin roof top face (9px deep: x=21..40, y=10..18)
    cv.rect(21, 10, 40, 18, cw(4))
    cv.hline(21, 40, 10, cw(5))
    cv.hline(21, 40, 18, wh(6))  # front roof edge highlight
    cv.hline(21, 40, 19, nv(0))
    # Police roof unit ID stripe
    cv.rect(23, 12, 26, 16, nv(2))

    # Red-Blue 3/4 Police Lightbar mounted atop roof (x=25..37, y=6..11)
    cv.rect(26, 9, 36, 11, st(2))
    # Red left strobe module
    cv.rect(25, 6, 30, 9, rd(3))
    cv.rect(26, 7, 29, 8, rd(5))
    cv.px(27, 7, wh(6))
    # Center siren speaker
    cv.rect(30, 6, 32, 9, st(4))
    cv.px(31, 7, st(6))
    # Blue right strobe module
    cv.rect(32, 6, 37, 9, bl(3))
    cv.rect(33, 7, 36, 8, bl(5))
    cv.px(35, 7, gl(6))

    # Multi-pane armored 3/4 spinner canopy (x=39..49, y=11..24)
    cv.windshield_34([(40, 10), (49, 16), (49, 24), (40, 19)])
    cv.line(40, 14, 49, 20, st(3))  # armored canopy rib

    # Bifurcated twin spinner forward prongs (7px deep top face: x=48..60, y=16..24)
    cv.poly([(48, 16), (59, 18), (60, 24), (48, 24)], nv(2))
    cv.line(49, 16, 59, 18, kw(5))
    # Central recessed sensor bay between prongs
    cv.rect(52, 19, 60, 22, k(0))
    cv.hline(54, 59, 20, gl(5))
    cv.px(59, 20, wh(6))
    cv.hline(48, 60, 24, kw(5))

    # Near-side armored fuselage & white police door (y=20..36)
    cv.poly([(5, 22), (21, 20), (48, 25), (60, 25), (59, 34), (53, 36), (8, 36), (5, 32)], nv(1))
    # White armored police door panel
    cv.rect(22, 26, 39, 35, cw(3))
    cv.hline(22, 39, 26, cw(5))
    cv.hline(22, 39, 35, cw(1))
    # Side cabin window
    cv.side_window(23, 20, 39, 25, hud_cyan=True)
    # Gold police shield badge on white door
    cv.rect(29, 28, 32, 32, yl(3))
    cv.px(30, 29, yl(5))
    cv.px(31, 29, wh(6))
    cv.px(30, 32, yl(4))
    # Nose beacon & rear strobe
    cv.rect(57, 26, 60, 28, cv.c("orange", 4))
    cv.px(59, 27, yl(5))
    cv.rect(4, 24, 7, 28, rd(4))
    cv.px(5, 25, rd(5))

    # Near-side Ducted VTOL Thruster Nacelles (3/4 cylindrical cowls + cyan plasma vents)
    for tx in (14, 48):
        # 5px-deep top cowling of nacelle
        cv.rrect(tx - 6, 25, tx + 6, 30, kw(4), cut=2)
        cv.hline(tx - 4, tx + 4, 25, kw(6))
        cv.hline(tx - 5, tx + 5, 30, kw(1))
        # Vertical armored shroud + intake louvers
        cv.rrect(tx - 6, 31, tx + 6, 37, kw(2), cut=1)
        for lx in range(tx - 4, tx + 5, 2):
            cv.vline(lx, 32, 34, k(0))
        # Glowing cyan VTOL downward thruster ring
        cv.hline(tx - 5, tx + 5, 37, tl(3))
        cv.hline(tx - 4, tx + 4, 38, gl(5))
        cv.hline(tx - 2, tx + 2, 38, gl(6))


# ---------------------------------------------------------------------------
# 3. cp-w03-veh-bike.png — 48x32 (3x2, Class A)
#    레드 네온 휠 사이버 슈퍼바이크
# ---------------------------------------------------------------------------
def draw_bike(cv: SpriteCanvas) -> None:
    k = lambda i: cv.c("kuro", i)
    rd = lambda i: cv.c("red", i)
    mp = lambda i: cv.c("maple", i)
    og = lambda i: cv.c("orange", i)
    st = lambda i: cv.c("steel", i)
    gl = lambda i: cv.c("glass", i)
    cw = lambda i: cv.c("coolwhite", i)
    wh = lambda i: cv.c("white", i)

    # Grounded drop shadow + crimson neon rim bounce
    cv.rrect(5, 26, 43, 30, cv.c("asphalt", 0), cut=2)
    cv.hline(7, 41, 28, k(0))
    cv.hline(7, 14, 29, rd(1))
    cv.hline(33, 40, 29, rd(1))

    # Glowing Hubless Wheels (rear cx=10, front cx=37, cy=20, r=7)
    for cx in (10, 37):
        for y in range(13, 28):
            for x in range(cx - 7, cx + 8):
                d2 = (x - cx) ** 2 + (y - 20) ** 2
                if 26 <= d2 <= 53:
                    # Outer slick tire
                    cv.px(x, y, k(2) if (y < 19 and x < cx + 2) else k(0))
                elif 15 <= d2 < 26:
                    # Glowing crimson-neon hubless ring!
                    cv.px(x, y, rd(5) if y < 20 else rd(4))
                elif 10 <= d2 < 15:
                    # Hot neon inner rim edge
                    cv.px(x, y, og(5) if (x + y) % 2 == 0 else rd(3))
                # d2 < 10 stays transparent (true hubless hollow center!)

    # Far handlebar grip peeking at top (3/4 depth offset!)
    cv.rect(29, 4, 32, 6, st(3))
    cv.px(30, 4, st(5))

    # Tail cowl 3/4 top face (6px deep: x=5..14, y=8..13)
    cv.poly([(4, 9), (14, 8), (14, 13), (5, 14)], rd(3))
    cv.hline(5, 13, 8, rd(5))
    cv.px(4, 10, rd(5))
    cv.px(4, 11, cv.c("yellow", 5))  # tail LED

    # Stepped racing seat 3/4 top bolster (5px deep: x=13..21, y=10..14)
    cv.rect(13, 10, 21, 14, k(2))
    cv.hline(14, 20, 10, k(4))
    cv.hline(13, 21, 14, k(0))

    # Sculpted crimson fuel/battery tank 3/4 top face (6px deep: x=20..31, y=7..12)
    cv.rrect(20, 7, 31, 12, rd(4), cut=1)
    cv.hline(21, 30, 7, rd(5))
    cv.hline(21, 30, 12, og(5))  # bright 1px front tank ridge
    # Recessed tank cyber HUD meter
    cv.rect(25, 8, 29, 10, k(1))
    cv.hline(26, 28, 9, gl(5))

    # Aerodynamic nose fairing & bubble windscreen (x=31..43, y=5..15)
    cv.poly([(31, 6), (38, 6), (43, 11), (43, 15), (32, 15)], rd(3))
    cv.poly([(32, 5), (37, 6), (39, 10), (33, 10)], gl(2))
    cv.line(33, 6, 37, 9, gl(5))
    cv.hline(34, 41, 11, rd(5))
    # Near handlebar & clip-on grip (lowered down-left for 3/4 perspective!)
    cv.rect(29, 12, 33, 14, st(4))
    cv.px(29, 13, k(1))
    # Twin cyan/white LED projector headlight at nose
    cv.rect(41, 12, 44, 14, gl(5))
    cv.px(43, 13, wh(6))

    # Muscular crimson lower belly fairing & magnetic hubless swingarms (y=13..24)
    cv.poly([(13, 15), (35, 13), (34, 22), (17, 23)], rd(2))
    cv.line(15, 16, 33, 15, rd(4))
    cv.rect(18, 20, 31, 23, mp(1))
    # White cyber racing decal ticks on side fairing
    cv.hline(22, 27, 17, cw(5))
    cv.px(28, 18, gl(5))
    # Rear & front hubless magnetic caliper arms gripping inner wheel ring
    cv.line(11, 18, 17, 19, st(4))
    cv.line(12, 19, 17, 20, k(1))
    cv.line(33, 15, 36, 18, st(5))
    cv.line(32, 16, 35, 19, st(2))


# ---------------------------------------------------------------------------
# 4. cp-w03-veh-taxi.png — 64x48 (4x3, Class A)
#    노란 체커 무인 자율주행 사이버 택시
# ---------------------------------------------------------------------------
def draw_taxi(cv: SpriteCanvas) -> None:
    k = lambda i: cv.c("kuro", i)
    yl = lambda i: cv.c("yellow", i)
    og = lambda i: cv.c("orange", i)
    st = lambda i: cv.c("steel", i)
    gl = lambda i: cv.c("glass", i)
    tl = lambda i: cv.c("teal", i)
    pk = lambda i: cv.c("pink", i)
    cw = lambda i: cv.c("coolwhite", i)
    wh = lambda i: cv.c("white", i)
    rd = lambda i: cv.c("red", i)

    # Grounded drop shadow
    cv.rrect(5, 39, 59, 44, cv.c("asphalt", 0), cut=2)
    cv.rrect(7, 40, 57, 43, k(0), cut=1)

    # Boxy cabin roof 3/4 top face (10px deep: x=13..44, y=10..19)
    cv.rect(13, 10, 44, 19, yl(3))
    cv.hline(13, 44, 10, yl(5))
    cv.hline(14, 43, 11, yl(4))
    cv.hline(13, 44, 19, yl(5))  # crisp 1px front roof lip highlight
    cv.hline(13, 44, 20, yl(0))  # 1px dark roof step
    # Autonomous 360-degree Lidar pucks on front & rear roof corners
    for lx in (16, 41):
        cv.rect(lx - 1, 12, lx + 2, 15, st(2))
        cv.hline(lx, lx + 1, 12, st(5))
        cv.hline(lx - 1, lx + 2, 14, tl(4))

    # Glowing Roof Holo-Sign emitter + floating neon billboard (x=23..38, y=3..13)
    cv.rect(24, 11, 37, 13, k(1))
    cv.hline(25, 36, 11, st(4))
    # Floating glowing cyan/magenta holo-sign
    cv.box(24, 3, 37, 10, gl(2), gl(5))
    cv.hline(25, 36, 3, gl(6))
    # Pixel glyph bars ("TAXI" holo readout)
    for gx in (26, 29, 32, 35):
        cv.vline(gx, 5, 8, wh(6))
    cv.hline(25, 27, 5, wh(6))
    cv.px(30, 6, pk(5))
    cv.px(33, 6, pk(4))

    # Rear trunk deck 3/4 top face (8px deep: x=5..13, y=17..24)
    cv.rect(5, 17, 13, 24, yl(3))
    cv.hline(5, 13, 17, yl(4))
    cv.hline(5, 13, 24, yl(5))

    # Steep 3/4 windshield & boxy front sensor hood (8px deep: x=44..58, y=18..25)
    cv.windshield_34([(44, 10), (50, 18), (50, 25), (44, 20)])
    cv.poly([(49, 18), (58, 19), (59, 25), (49, 25)], yl(3))
    cv.line(49, 18, 58, 19, yl(5))
    cv.rect(52, 20, 56, 23, k(1))  # hood lidar vent
    cv.px(54, 21, cv.c("green", 4))
    cv.hline(49, 59, 25, yl(5))

    # Boxy vertical near-side cab body (y=21..39)
    cv.rect(5, 25, 59, 38, yl(2))
    cv.rect(13, 21, 45, 27, k(1))
    # Panoramic autonomous passenger windows (2 bays)
    cv.side_window(15, 21, 28, 26, hud_cyan=False)
    cv.side_window(30, 21, 43, 26, hud_cyan=True)
    # Upper body highlight below windows
    cv.hline(6, 58, 27, yl(4))
    cv.hline(6, 58, 28, yl(3))

    # Iconic 2-row Yellow/White & Black Checkerboard stripe (y=30..31)
    for x in range(7, 56, 2):
        even = ((x // 2) % 2) == 0
        c_top = k(0) if even else wh(6)
        c_bot = wh(6) if even else k(0)
        cv.rect(x, 30, x + 1, 30, c_top)
        cv.rect(x, 31, x + 1, 31, c_bot)

    # Door seams, lower black armored bumpers & rocker skirt
    cv.vline(29, 21, 36, yl(0))
    cv.vline(15, 27, 36, yl(0))
    cv.vline(43, 27, 36, yl(0))
    cv.rect(4, 35, 60, 38, k(1))
    cv.hline(4, 60, 38, k(0))
    # Front amber matrix headlamps & rear red tail lamps
    cv.rect(57, 28, 60, 32, og(4))
    cv.rect(58, 29, 60, 31, yl(5))
    cv.px(59, 29, wh(6))
    cv.rect(4, 27, 6, 32, rd(4))
    cv.px(4, 28, rd(5))

    # Sturdy autonomous hubcap wheels
    cv.wheel(15, 37, 5, arch_col=k(0), rim_outer=st(4), rim_core=yl(4), hub_col=st(6))
    cv.wheel(48, 37, 5, arch_col=k(0), rim_outer=st(4), rim_core=yl(4), hub_col=st(6))


# ---------------------------------------------------------------------------
# 5. cp-w03-veh-van.png — 64x48 (4x3, Class A)
#    넷러너 감청·위성 안테나 검은 밴
# ---------------------------------------------------------------------------
def draw_van(cv: SpriteCanvas) -> None:
    k = lambda i: cv.c("kuro", i)
    asph = lambda i: cv.c("asphalt", i)
    st = lambda i: cv.c("steel", i)
    cw = lambda i: cv.c("coolwhite", i)
    gl = lambda i: cv.c("glass", i)
    tl = lambda i: cv.c("teal", i)
    gr = lambda i: cv.c("green", i)
    pk = lambda i: cv.c("pink", i)
    rd = lambda i: cv.c("red", i)
    og = lambda i: cv.c("orange", i)

    # Heavy grounded drop shadow
    cv.rrect(4, 39, 60, 44, asph(0), cut=2)
    cv.rrect(6, 40, 58, 43, k(0), cut=1)

    # Broad heavy armored roof 3/4 top face (10px deep: x=6..46, y=10..19)
    cv.rect(6, 10, 46, 19, k(2))
    cv.hline(6, 46, 10, k(4))
    cv.hline(7, 45, 11, k(3))
    # Roof structural ribs
    for rx in (11, 20, 38, 43):
        cv.vline(rx, 11, 18, k(1))
        cv.vline(rx + 1, 11, 18, k(3))
    # Roof server-cooling AC unit (x=12..19, y=11..16)
    cv.box(12, 11, 19, 16, st(2), k(0))
    cv.hline(13, 18, 11, st(4))
    cv.rect(14, 13, 17, 15, k(0))
    cv.hline(6, 46, 19, k(5))  # crisp 1px front roof edge highlight
    cv.hline(6, 46, 20, k(0))

    # Roof Parabolic Radar Dish & Signal Whip Antennas (x=23..37, y=2..15)
    # Whip antennas on rear left
    cv.vline(8, 4, 10, st(3))
    cv.px(8, 3, rd(5))
    cv.vline(10, 6, 10, st(4))
    # Rotating dish turret base
    cv.rect(25, 11, 32, 15, st(1))
    cv.hline(26, 31, 11, st(3))
    # Tilted 3/4 parabolic dish bowl facing upper-right
    cv.ellipse(29, 8, 5, 4, st(3))
    cv.ellipse(30, 8, 4, 3, cw(3))
    cv.ellipse(29, 9, 2, 2, st(2))
    cv.px(27, 6, cw(5))
    cv.px(28, 5, cw(5))
    # Feedhorn boom & glowing intercept transceiver tip
    cv.line(30, 8, 35, 4, st(5))
    cv.px(36, 3, gl(6))
    cv.px(35, 3, rd(5))

    # Sloped armored cab windshield & stub nose (7px deep hood: x=49..58, y=18..24)
    cv.windshield_34([(46, 10), (51, 18), (51, 25), (46, 20)])
    cv.poly([(50, 18), (58, 19), (59, 25), (50, 25)], k(3))
    cv.line(50, 18, 58, 19, k(5))
    cv.hline(50, 59, 25, k(4))

    # Heavy matte-charcoal vertical side armor (x=5..59, y=21..38)
    cv.rect(5, 21, 47, 38, k(1))
    cv.rect(47, 25, 59, 38, k(1))
    # Armored slab panels with subtle top-left bevels (no pillow shading)
    cv.box(7, 22, 24, 33, k(2), k(0))
    cv.hline(8, 23, 22, k(3))
    cv.box(26, 22, 36, 35, k(2), k(0))  # sliding armored side door
    cv.hline(27, 35, 22, k(3))

    # Tinted armored cab door window + narrow spy slit
    cv.side_window(38, 21, 46, 25, hud_cyan=True)
    cv.box(10, 24, 21, 27, gl(0), k(0))
    # Netrunner internal rack status LEDs glowing behind armored louvers
    cv.px(12, 25, tl(4))
    cv.px(14, 25, gr(4))
    cv.px(16, 25, pk(4))
    cv.px(19, 25, gl(6))
    # External shielded data conduit running from roof dish into side bay
    cv.vline(25, 15, 29, st(3))
    cv.hline(22, 25, 29, st(3))

    # Reinforced bull-bar front bumper, cyan/amber tactical lamps & rear hinges
    cv.rect(57, 26, 60, 37, st(1))
    cv.vline(60, 27, 36, st(3))
    cv.rect(57, 27, 59, 29, gl(5))
    cv.px(58, 31, og(4))
    cv.rect(4, 26, 6, 31, rd(3))
    cv.px(4, 27, rd(5))
    cv.hline(5, 59, 38, k(0))

    # Heavy tactical wheels
    cv.wheel(15, 37, 6, arch_col=k(0), rim_outer=st(3), rim_core=st(4), hub_col=k(2))
    cv.wheel(48, 37, 6, arch_col=k(0), rim_outer=st(3), rim_core=st(4), hub_col=k(2))


# ---------------------------------------------------------------------------
# 6. cp-w03-veh-truck.png — 80x48 (5x3, Class A)
#    네온 컨테이너 화물 운송 사이버 트럭
# ---------------------------------------------------------------------------
def draw_truck(cv: SpriteCanvas) -> None:
    k = lambda i: cv.c("kuro", i)
    kw = lambda i: cv.c("kawara", i)
    st = lambda i: cv.c("steel", i)
    gl = lambda i: cv.c("glass", i)
    tl = lambda i: cv.c("teal", i)
    og = lambda i: cv.c("orange", i)
    pk = lambda i: cv.c("pink", i)
    cw = lambda i: cv.c("coolwhite", i)
    wh = lambda i: cv.c("white", i)
    rd = lambda i: cv.c("red", i)

    # Full-rig grounded drop shadow
    cv.rrect(4, 40, 76, 44, cv.c("asphalt", 0), cut=2)
    cv.rrect(6, 41, 74, 43, k(0), cut=1)

    # --- Glowing-Trimmed Freight Container Pod (x=4..50, y=7..35) ---
    # 11px-deep 3/4 Container Roof Top Face (y=7..17)
    cv.rect(4, 7, 50, 17, kw(3))
    cv.hline(4, 50, 7, kw(5))
    # Transverse corrugated container roof ribs
    for rx in range(9, 48, 6):
        cv.vline(rx, 8, 16, kw(2))
        cv.vline(rx + 1, 8, 16, kw(4))
    # Corner twist-lock castings
    for cx0 in (4, 48):
        cv.rect(cx0, 7, cx0 + 2, 9, st(5))
        cv.rect(cx0, 15, cx0 + 2, 17, st(5))
    # Luminous Neon Cyan Top-Front & Top-Rear Container Trim Rails!
    cv.hline(6, 48, 8, tl(3))
    cv.hline(4, 50, 17, gl(5))
    cv.hline(7, 47, 17, gl(6))
    cv.hline(4, 50, 18, k(0))  # 1px cornice shadow step

    # Container Vertical Side Wall (y=19..34)
    cv.rect(4, 19, 50, 34, kw(1))
    for rx in range(9, 48, 6):
        cv.vline(rx, 20, 32, k(0))
        cv.vline(rx + 1, 20, 32, kw(2))
    # Glowing cyan vertical & lower neon frame rails on freight pod
    cv.vline(5, 19, 33, gl(5))
    cv.vline(49, 19, 33, gl(5))
    cv.hline(5, 49, 33, tl(3))
    cv.hline(6, 48, 34, gl(5))
    # Magenta/amber smart-seal corner nodes & cyber freight graphic panel
    cv.rect(7, 20, 9, 21, pk(5))
    cv.rect(45, 20, 47, 21, pk(5))
    cv.box(17, 23, 37, 29, k(1), st(3))
    cv.hline(19, 28, 25, og(4))
    cv.hline(19, 25, 27, og(5))
    for bx in (31, 33, 35):
        cv.vline(bx, 25, 27, cw(5))

    # Trailer flatbed chassis rail, tandem wheels & glowing battery fuel cell
    cv.rect(4, 35, 53, 37, k(1))
    cv.px(4, 35, rd(5))
    cv.px(4, 36, og(4))
    # Under-slung cyber battery module (x=34..47, y=35..39)
    cv.box(34, 35, 47, 39, st(2), k(0))
    cv.hline(36, 44, 37, tl(4))
    cv.px(45, 37, gl(6))

    # Coupling gap between container and tractor cab (x=51..52)
    cv.vline(51, 26, 36, st(3))
    cv.px(52, 30, og(4))

    # --- Angular Armored Cyber Tractor Cab (x=53..76, y=9..38) ---
    # 10px-deep Cab Roof & Aero Fairing Top Face (x=53..69, y=9..18)
    cv.poly([(53, 9), (68, 10), (70, 18), (53, 18)], kw(4))
    cv.hline(53, 68, 9, kw(6))
    cv.rect(55, 11, 64, 15, kw(3))
    # Amber roof clearance strobes
    for ax in (64, 67):
        cv.px(ax, 10, og(5))
    cv.hline(53, 70, 18, st(6))  # crisp front roof edge highlight
    cv.hline(53, 70, 19, k(0))

    # Panoramic 3/4 Armored Cab Windshield (x=68..75, y=11..24)
    cv.windshield_34([(68, 10), (75, 17), (75, 24), (69, 19)])

    # Chiseled Cab Nose Top Lip & Vertical Grille/Side Flank (x=53..76, y=20..38)
    cv.poly([(53, 20), (70, 20), (76, 24), (76, 37), (53, 37)], kw(2))
    cv.hline(53, 75, 25, kw(4))
    cv.side_window(56, 20, 67, 25, hud_cyan=True)
    # Door seam, step rungs & grab handle
    cv.vline(55, 20, 35, k(0))
    cv.vline(68, 25, 35, k(0))
    cv.hline(58, 61, 28, st(5))
    cv.hline(56, 60, 35, st(4))
    cv.hline(56, 60, 37, st(4))
    # Angular armored front radiator slats & vertical cyan LED headlamps
    for gy in (27, 29, 31, 33):
        cv.hline(73, 76, gy, k(0))
        cv.hline(73, 76, gy + 1, st(3))
    cv.vline(72, 26, 32, gl(5))
    cv.vline(73, 26, 29, wh(6))
    cv.rect(71, 35, 76, 38, k(1))

    # 3 Heavy-duty axle wheels (tandem rear cx=13, 26 + front steer cx=64)
    for wx in (13, 26, 64):
        cv.wheel(wx, 37, 6, arch_col=k(0), rim_outer=st(4), rim_core=st(5), hub_col=kw(6))


# ---------------------------------------------------------------------------
# 7. cp-w03-veh-scoot.png — 32x32 (2x2, Class A)
#    배달용 전기 네온 킥보드·스쿠터 2대
# ---------------------------------------------------------------------------
def draw_scoot(cv: SpriteCanvas) -> None:
    k = lambda i: cv.c("kuro", i)
    st = lambda i: cv.c("steel", i)
    gl = lambda i: cv.c("glass", i)
    tl = lambda i: cv.c("teal", i)
    gr = lambda i: cv.c("green", i)
    og = lambda i: cv.c("orange", i)
    yl = lambda i: cv.c("yellow", i)
    cw = lambda i: cv.c("coolwhite", i)
    wh = lambda i: cv.c("white", i)

    # 3/4 Smart Charging Dock Base Platform (5px top face y=21..25 + 2px front lip y=26..27)
    cv.rrect(2, 27, 30, 30, cv.c("asphalt", 0), cut=1)
    cv.poly([(3, 21), (28, 21), (29, 25), (2, 25)], st(2))
    cv.hline(3, 28, 21, st(4))
    cv.hline(2, 29, 25, st(5))
    cv.rect(2, 26, 29, 28, k(1))
    cv.hline(2, 29, 28, k(0))

    # Two upright dock charging bollards on right (back bollard y=11..21, front y=15..25)
    for bx, by in ((24, 11), (27, 15)):
        cv.rect(bx, by, bx + 2, by + 2, st(4))  # 3px top cap
        cv.rect(bx, by + 3, bx + 2, by + 9, k(2))
        cv.vline(bx + 1, by + 4, by + 7, gr(4))
        cv.px(bx + 1, by + 4, tl(5))

    def one_scooter(ox: int, oy: int, box_top: RGBA, box_front: RGBA, box_accent: RGBA) -> None:
        # Rear & front compact hub-motor wheels
        for wx in (ox + 3, ox + 17):
            cv.rect(wx - 2, oy + 12, wx + 2, oy + 16, k(0))
            cv.rect(wx - 1, oy + 13, wx + 1, oy + 15, k(2))
            cv.px(wx, oy + 14, gl(5))

        # 4px-deep 3/4 Footboard Deck (y = oy+11..oy+14) + neon cyan deck trim
        cv.rect(ox + 3, oy + 11, ox + 16, oy + 13, k(3))
        cv.hline(ox + 4, ox + 15, oy + 11, k(5))
        cv.hline(ox + 3, ox + 16, oy + 14, gl(5))
        cv.hline(ox + 4, ox + 15, oy + 15, k(1))

        # Class A Delivery Cargo Pod on rear rack (4px top lid + 4px front/side box!)
        cv.rect(ox + 1, oy + 4, ox + 7, oy + 7, box_top)
        cv.hline(ox + 1, ox + 7, oy + 4, wh(6))
        cv.rect(ox + 1, oy + 8, ox + 7, oy + 11, box_front)
        cv.hline(ox + 2, ox + 6, oy + 9, box_accent)
        cv.px(ox + 1, oy + 9, cv.c("red", 5))  # rear tail pip

        # Angled steering stem, 3/4 T-handlebars & Glowing Cyan Headlamp!
        cv.line(ox + 16, oy + 12, ox + 14, oy + 2, st(4))
        cv.line(ox + 17, oy + 12, ox + 15, oy + 2, st(2))
        # 3/4 T-handlebar grips (far grip up-left, near grip down-right)
        cv.hline(ox + 12, ox + 14, oy + 1, k(2))
        cv.hline(ox + 14, ox + 16, oy + 3, k(4))
        # Bright glowing cyan LED headlamp pod facing right
        cv.rect(ox + 15, oy + 4, ox + 18, oy + 6, gl(5))
        cv.px(ox + 17, oy + 5, gl(6))
        cv.px(ox + 18, oy + 5, wh(6))

    # Back docked scooter (amber thermal food pod)
    one_scooter(2, 3, og(4), og(2), yl(5))
    # Front docked scooter shifted +4px right, +5px down (white/cyan express pod)
    one_scooter(6, 8, cw(4), cw(2), tl(4))


# ---------------------------------------------------------------------------
# 8. cp-w03-veh-amb.png — 64x48 (4x3, Class A)
#    트라우마 대응 무장 구급 호버밴
# ---------------------------------------------------------------------------
def draw_amb(cv: SpriteCanvas) -> None:
    k = lambda i: cv.c("kuro", i)
    cw = lambda i: cv.c("coolwhite", i)
    wh = lambda i: cv.c("white", i)
    rd = lambda i: cv.c("red", i)
    mp = lambda i: cv.c("maple", i)
    st = lambda i: cv.c("steel", i)
    gl = lambda i: cv.c("glass", i)
    tl = lambda i: cv.c("teal", i)

    # Hover ground shadow + twin cyan VTOL hover cushion glow
    cv.rrect(5, 40, 59, 45, cv.c("asphalt", 0), cut=2)
    cv.rrect(8, 41, 56, 44, k(0), cut=1)
    cv.hline(12, 19, 43, tl(3))
    cv.hline(14, 17, 43, gl(5))
    cv.hline(44, 51, 43, tl(3))
    cv.hline(46, 49, 43, gl(5))

    # 11px-deep Ceramic-White Armored Roof Top Face (x=6..46, y=8..18)
    cv.rect(6, 8, 46, 18, cw(4))
    cv.hline(6, 46, 8, cw(5))
    cv.hline(7, 45, 9, wh(5))
    # High-visibility top-down red trauma roof cross & med-evac hatch
    cv.rect(17, 12, 25, 14, rd(3))
    cv.rect(20, 10, 22, 16, rd(3))
    cv.box(30, 11, 38, 16, st(3), st(1))
    cv.hline(31, 37, 11, st(5))
    cv.hline(6, 46, 18, wh(6))  # crisp 1px front roof edge highlight
    cv.hline(6, 46, 19, cw(0))

    # Emergency Red/White/Cyan Beacons (rear x=8..13, front lightbar x=40..47)
    cv.rect(8, 6, 13, 8, rd(4))
    cv.px(10, 6, wh(6))
    cv.rect(40, 5, 47, 8, rd(4))
    cv.rect(41, 6, 43, 7, wh(6))
    cv.rect(44, 6, 46, 7, gl(6))

    # Sloped Ballistic Windshield & Armored Trauma Nose (x=46..60, y=9..37)
    cv.windshield_34([(46, 9), (52, 17), (52, 24), (46, 19)])
    # 7px-deep white/crimson armored nose hood (x=51..59, y=17..24)
    cv.poly([(51, 17), (59, 19), (60, 24), (51, 24)], cw(4))
    cv.line(51, 17, 59, 19, wh(6))
    cv.rect(54, 19, 58, 22, rd(3))
    cv.hline(51, 60, 24, wh(6))

    # Side Trauma Bay Armor: Ceramic White upper + Crimson lower band (y=20..37)
    cv.rect(5, 20, 47, 30, cw(3))
    cv.rect(47, 25, 60, 30, cw(3))
    cv.hline(6, 46, 20, cw(5))
    # Lower crimson armored skirt band
    cv.rect(5, 31, 60, 37, rd(2))
    cv.hline(5, 60, 31, rd(4))
    cv.hline(5, 60, 37, mp(0))

    # Armored cab window & trauma bay vitals window
    cv.side_window(39, 20, 46, 25, hud_cyan=True)
    cv.box(9, 22, 16, 26, gl(1), cw(0))
    cv.hline(10, 15, 24, tl(4))  # glowing ECG vitals line inside bay!
    cv.px(13, 23, gl(6))

    # Glowing Medical Cross Emblem on Trauma Bay Side (x=21..31, y=21..31)
    # Outer crimson cross frame
    cv.rect(24, 21, 28, 31, rd(3))
    cv.rect(21, 24, 31, 28, rd(3))
    # Inner glowing cyan-white neon cross core!
    cv.rect(25, 22, 27, 30, gl(6))
    cv.rect(22, 25, 30, 27, gl(6))
    cv.rect(25, 23, 27, 29, wh(6))
    cv.rect(23, 25, 29, 27, wh(6))

    # Nose floodlights, armored ram bumper & rear beacon
    cv.rect(57, 26, 60, 29, gl(5))
    cv.rect(58, 27, 60, 28, wh(6))
    cv.rect(56, 32, 60, 37, k(1))
    cv.vline(60, 32, 36, st(4))
    cv.rect(4, 23, 5, 28, rd(5))

    # Heavy Skirted VTOL Hover Thruster Pods (cx=15 rear & cx=48 front, y=31..39)
    for tx in (15, 48):
        cv.rrect(tx - 6, 31, tx + 6, 35, st(4), cut=1)
        cv.hline(tx - 5, tx + 5, 31, st(6))
        cv.rrect(tx - 6, 35, tx + 6, 39, k(1), cut=1)
        cv.hline(tx - 4, tx + 4, 38, tl(4))
        cv.hline(tx - 2, tx + 2, 39, gl(6))


# ---------------------------------------------------------------------------
# 9. cp-w03-veh-fork.png — 48x32 (3x2, Class A)
#    물류창고 자동 주행 무인 지게차
# ---------------------------------------------------------------------------
def draw_fork(cv: SpriteCanvas) -> None:
    k = lambda i: cv.c("kuro", i)
    og = lambda i: cv.c("orange", i)
    yl = lambda i: cv.c("yellow", i)
    st = lambda i: cv.c("steel", i)
    kw = lambda i: cv.c("kawara", i)
    gl = lambda i: cv.c("glass", i)
    tl = lambda i: cv.c("teal", i)
    wh = lambda i: cv.c("white", i)

    # Grounded drop shadow under robotic chassis & lifted forks/crate
    cv.rrect(3, 27, 45, 30, cv.c("asphalt", 0), cut=1)
    cv.hline(5, 27, 28, k(0))
    cv.hline(30, 44, 29, k(0))

    # --- Compact Orange Robotic Forklift Chassis (x=3..25, y=5..27) ---
    # 7px-deep 3/4 Robotic Hood Top Deck (x=4..24, y=9..15)
    cv.rrect(4, 9, 24, 15, og(4), cut=1)
    cv.hline(5, 23, 9, yl(4))
    cv.hline(4, 24, 15, yl(5))  # 1px crisp front edge highlight
    cv.hline(4, 24, 16, og(0))
    # Recessed dark battery core on top deck
    cv.box(7, 10, 14, 13, k(1), k(0))
    cv.hline(8, 12, 11, tl(4))

    # Autonomous 360° Lidar Turret & Amber Strobe Beacon (x=15..20, y=5..10)
    cv.rect(15, 7, 20, 10, st(3))
    cv.hline(16, 19, 8, tl(5))
    cv.rect(16, 5, 19, 7, og(5))
    cv.px(17, 5, yl(5))
    cv.px(18, 5, wh(6))

    # Vertical Robotic Side Body, Hazard Counterweight & Optical Visor (y=17..26)
    cv.rect(3, 17, 25, 25, og(2))
    cv.hline(4, 24, 17, og(3))
    # Forward autonomous cyan optical lidar visor
    cv.box(19, 16, 25, 19, k(0), k(1))
    cv.hline(20, 24, 17, gl(5))
    cv.px(24, 17, wh(6))
    # Rear counterweight black/yellow hazard chevron band
    for hx in range(4, 13):
        cv.px(hx, 22, k(0) if (hx % 2 == 0) else yl(4))
        cv.px(hx, 23, yl(4) if (hx % 2 == 0) else k(0))
    cv.px(3, 18, cv.c("red", 5))

    # Heavy solid-rubber industrial wheels (cx=8, cx=20, cy=25, r=4)
    cv.wheel(8, 25, 4, arch_col=k(0), rim_outer=st(3), rim_core=og(4), hub_col=st(5))
    cv.wheel(20, 25, 4, arch_col=k(0), rim_outer=st(3), rim_core=og(4), hub_col=st(5))

    # --- Vertical Hydraulic Mast & Steel Forks (x=25..45, y=4..25) ---
    cv.rect(25, 4, 28, 26, k(1))
    cv.vline(26, 4, 25, st(4))
    cv.vline(28, 5, 25, st(2))
    cv.hline(25, 28, 4, st(5))
    # Horizontal fork tines holding crate
    cv.rect(28, 23, 45, 24, st(4))
    cv.hline(28, 45, 25, k(1))

    # --- Glowing Strapped Cyber Cargo Crate (x=30..45, y=8..22) ---
    # 6px-deep 3/4 Crate Lid Top Face (y=8..13)
    cv.rect(30, 8, 45, 13, kw(4))
    cv.hline(30, 45, 8, kw(6))
    cv.hline(30, 45, 13, st(6))  # crisp front lid lip
    cv.hline(30, 45, 14, k(0))
    # 8px-tall Crate Front/Side Wall (y=15..22)
    cv.rect(30, 15, 45, 22, kw(2))
    cv.box(31, 16, 44, 21, kw(1), k(0))
    # Glowing cyan smart tension straps wrapping over top AND down side!
    for sx in (34, 41):
        cv.vline(sx, 8, 22, tl(4))
        cv.vline(sx + 1, 8, 22, gl(6))
    # Amber smart-seal RFID lock node on crate side
    cv.rect(37, 18, 38, 19, og(5))
    cv.px(37, 18, yl(5))


# ---------------------------------------------------------------------------
# 10. cp-w03-veh-park.png — 64x32 (4x2, Class C, decal=true)
#     자율주행차 전용 LED 주차 구획선(바닥)
# ---------------------------------------------------------------------------
def draw_park(cv: SpriteCanvas) -> None:
    tm = lambda i: cv.c("tarmac", i)
    asph = lambda i: cv.c("asphalt", i)
    k = lambda i: cv.c("kuro", i)
    st = lambda i: cv.c("steel", i)
    gl = lambda i: cv.c("glass", i)
    tl = lambda i: cv.c("teal", i)
    yl = lambda i: cv.c("yellow", i)

    # Walkable calm dark asphalt pad with clean rounded corner cut (decal=true)
    cv.rrect(1, 2, 62, 29, asph(1), cut=2)
    cv.rrect(2, 3, 61, 28, tm(1), cut=1)
    # Subtle horizontal 3~4px calm asphalt aggregate clusters (low contrast, walkable)
    for ay in range(5, 27, 4):
        off = (ay * 7) % 9
        for ax in range(5 + off, 57, 11):
            cv.hline(ax, min(58, ax + 3), ay, tm(2))
            cv.hline(ax + 1, min(58, ax + 2), ay + 1, tm(0))

    # Recessed dark LED channel framing the smart-park bay (x=3..60, y=4..27)
    cv.hline(4, 59, 4, gl(0))
    cv.hline(4, 59, 5, gl(0))
    cv.hline(4, 59, 26, gl(0))
    cv.hline(4, 59, 27, gl(0))
    cv.vline(3, 5, 26, gl(0))
    cv.vline(4, 5, 26, gl(0))

    # Glowing Cyan Smart-Park Perimeter LED Lines & Corner Brackets
    # Corner L-brackets (bright cyan)
    for cx0, dx in ((4, 1), (59, -1)):
        for cy0, dy in ((4, 1), (27, -1)):
            cv.hline(cx0, cx0 + dx * 6, cy0, gl(6))
            cv.hline(cx0, cx0 + dx * 5, cy0 + dy, tl(4))
            cv.vline(cx0, cy0, cy0 + dy * 5, gl(6))
    # Segmented glowing cyan side guide bars along top & bottom bay lines
    for sx in (14, 24, 34, 44):
        cv.hline(sx, sx + 6, 4, gl(5))
        cv.hline(sx + 1, sx + 5, 5, tl(3))
        cv.hline(sx, sx + 6, 27, gl(5))
        cv.hline(sx + 1, sx + 5, 26, tl(3))
    # Left rear bay end-line & right entry guide chevrons
    cv.vline(4, 11, 20, gl(5))
    for cy_entry in (9, 15, 21):
        cv.px(58, cy_entry, tl(3))
        cv.px(59, cy_entry + 1, gl(5))
        cv.px(58, cy_entry + 2, tl(3))

    # Low 3/4 Wheel-Stop Chock Block on left (x=8..11, y=8..23)
    cv.rect(8, 8, 10, 23, st(3))  # 3px top bevel
    cv.vline(8, 8, 23, st(4))
    cv.vline(11, 8, 23, k(1))     # 1px shadow side
    for wy in (10, 15, 20):
        cv.rect(9, wy, 10, wy + 1, yl(4))

    # Flush Wireless Induction Charging Pad in center (x=17..33, y=9..22)
    cv.rrect(17, 9, 33, 22, asph(0), cut=1)
    cv.rrect(18, 10, 32, 21, st(1), cut=1)
    # Concentric glowing cyan induction coil rings
    cv.box(20, 12, 30, 19, st(1), tl(3))
    cv.box(23, 14, 27, 17, tl(1), gl(5))
    cv.hline(24, 26, 15, gl(6))

    # Crisp Autonomous Vehicle ("AV" + signal wave) floor stencil in cyan LED (x=38..53, y=12..19)
    # 'A'
    cv.vline(39, 13, 19, gl(4))
    cv.vline(43, 13, 19, gl(4))
    cv.hline(40, 42, 12, gl(5))
    cv.hline(40, 42, 16, gl(5))
    # 'V'
    cv.vline(46, 12, 16, gl(4))
    cv.vline(50, 12, 16, gl(4))
    cv.px(47, 17, gl(5))
    cv.px(49, 17, gl(5))
    cv.px(48, 18, gl(6))
    # Signal arc
    cv.vline(53, 14, 17, tl(4))
    cv.px(52, 13, tl(3))
    cv.px(52, 18, tl(3))


# ---------------------------------------------------------------------------
# Batch Manifest & 5x2 4x+1x Contact Sheet Builder
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, Callable[[SpriteCanvas], None]]] = [
    ("cp-w03-veh-sport.png", 64, 48, draw_sport),
    ("cp-w03-veh-spin.png", 64, 48, draw_spin),
    ("cp-w03-veh-bike.png", 48, 32, draw_bike),
    ("cp-w03-veh-taxi.png", 64, 48, draw_taxi),
    ("cp-w03-veh-van.png", 64, 48, draw_van),
    ("cp-w03-veh-truck.png", 80, 48, draw_truck),
    ("cp-w03-veh-scoot.png", 32, 32, draw_scoot),
    ("cp-w03-veh-amb.png", 64, 48, draw_amb),
    ("cp-w03-veh-fork.png", 48, 32, draw_fork),
    ("cp-w03-veh-park.png", 64, 32, draw_park),
]


def build_preview_4x(
    rendered: list[tuple[str, Image.Image]],
    ramps: dict[str, list[RGBA]],
    out_path: Path,
) -> None:
    """Build 5x2 QA preview sheet with 4x NEAREST main view + 1x native inset."""
    cols, rows = 5, 2
    cell_w, cell_h = 360, 260
    bg = ramps["kuro"][0]
    card_bg = ramps["asphalt"][0]
    check_a = ramps["asphalt"][1]
    check_b = ramps["asphalt"][2]
    border = ramps["steel"][2]
    accent = ramps["glass"][5]
    text_hi = ramps["coolwhite"][5]
    text_muted = ramps["steel"][5]

    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), bg)
    draw = ImageDraw.Draw(sheet)

    for idx, (fname, im) in enumerate(rendered):
        c_idx = idx % cols
        r_idx = idx // cols
        x0 = c_idx * cell_w
        y0 = r_idx * cell_h
        w, h = im.size

        # Outer cell frame
        draw.rectangle([x0 + 6, y0 + 6, x0 + cell_w - 7, y0 + cell_h - 7], fill=card_bg, outline=border)

        # Checkerboard 4x stage area
        sx0, sy0, sx1, sy1 = x0 + 12, y0 + 28, x0 + cell_w - 13, y0 + cell_h - 13
        for cy in range(sy0, sy1, 16):
            for cx in range(sx0, sx1, 16):
                ch_col = check_a if ((cx // 16 + cy // 16) % 2 == 0) else check_b
                draw.rectangle([cx, cy, min(sx1, cx + 15), min(sy1, cy + 15)], fill=ch_col)
        draw.rectangle([sx0, sy0, sx1, sy1], outline=border)

        # Header label
        stem = fname[:-4]
        label = f"{idx + 1}. {stem} ({w}x{h})"
        draw.text((x0 + 14, y0 + 11), label, fill=text_hi)

        # 4x NEAREST centered sprite
        im_4x = im.resize((w * 4, h * 4), Image.NEAREST)
        px_4x = sx0 + ((sx1 - sx0 + 1) - im_4x.width) // 2
        py_4x = sy0 + 16 + ((sy1 - sy0 - 16) - im_4x.height) // 2
        sheet.alpha_composite(im_4x, (px_4x, py_4x))

        # 1x native inset box in top-right of stage
        in_w = max(w + 12, 44)
        in_h = max(h + 12, 36)
        ix0 = sx1 - in_w - 6
        iy0 = sy0 + 6
        draw.rectangle([ix0, iy0, ix0 + in_w, iy0 + in_h], fill=card_bg, outline=accent)
        draw.text((ix0 + 4, iy0 + 2), "1x", fill=text_muted)
        ix_sp = ix0 + (in_w - w) // 2
        iy_sp = iy0 + (in_h - h) // 2 + 2
        sheet.alpha_composite(im, (ix_sp, iy_sp))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def main() -> None:
    ramps, allowed = load_ramps(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, Image.Image]] = []

    for fname, w, h, fn in ITEMS:
        cv = SpriteCanvas(w, h, ramps, allowed)
        fn(cv)
        out_file = PIECES_DIR / fname
        cv.im.save(out_file)
        rendered.append((fname, cv.im))
        print(f"Wrote {out_file.relative_to(REPO_ROOT)} ({w}x{h})")

    build_preview_4x(rendered, ramps, PREVIEW_PATH)
    print(f"Wrote {PREVIEW_PATH.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
