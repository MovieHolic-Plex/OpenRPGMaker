#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz03_b03.

World: occult_zombie / Wave: oz03_barricade_shelter_vehicles / Batch: oz03_b03
Title: 한국 도로 버려진 차량·경찰차·구급차·버스 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult urban RPG top-down (visible roof + hood + front/side body + grounded tire shadows)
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

    def poly(self, pts: list[tuple[int, int]], col: RGBA | None, border: RGBA | None = None) -> None:
        """Scanline fill polygon with crisp integer pixel coordinates + optional 1px border."""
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
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.floor(xs[k] + 0.5))
                xb = int(math.ceil(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            self.line(x0, y0, x1, y1, border if border is not None else col)  # type: ignore[arg-type]

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_wheel(
    c: Canvas,
    cx: float,
    cy: float,
    r: float = 5.0,
    rim_cols: tuple[RGBA, RGBA, RGBA] | None = None,
    knobby: bool = False,
) -> None:
    """Draw a grounded 3/4 RPG vehicle tire + wheel well arch + metallic rim."""
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    r0, r1, r2 = rim_cols if rim_cols is not None else (stl[2], stl[4], stl[6])

    # Dark wheel-well cutout arch
    c.ellipse(cx, cy - 0.5, r + 1.3, r + 1.3, ink[0])
    # Tire rubber
    c.ellipse(cx, cy, r, r, kur[0])
    c.ellipse(cx, cy, r - 0.9, r - 0.9, kur[2])
    c.px(int(cx) - 2, int(cy - r + 1), kur[3])
    c.px(int(cx) - 1, int(cy - r + 1), kur[3])
    if knobby:
        for ang_deg in range(0, 360, 45):
            rad = math.radians(ang_deg)
            tx = int(round(cx + (r - 0.2) * math.cos(rad)))
            ty = int(round(cy + (r - 0.2) * math.sin(rad)))
            c.px(tx, ty, kur[0])
    # Hubcap / alloy rim
    c.ellipse(cx, cy, max(1.8, r - 2.1), max(1.8, r - 2.1), r0)
    c.ellipse(cx - 0.3, cy - 0.3, max(1.2, r - 2.8), max(1.2, r - 2.8), r1)
    c.px(int(round(cx)), int(round(cy)), ink[0])
    c.px(int(round(cx)) - 1, int(round(cy)) - 1, r2)


def draw_ground_shadow(c: Canvas, x0: int, x1: int, y_mid: int, half_h: int = 5) -> None:
    """Grounded dark contact shadow beneath tires & chassis."""
    ink = R["ink"]
    asp = R["asphalt"]
    cx = (x0 + x1) * 0.5
    rx = (x1 - x0) * 0.5
    c.ellipse(cx, float(y_mid), rx + 1.5, float(half_h), asp[0])
    c.ellipse(cx, float(y_mid), rx - 1.0, float(max(2.0, half_h - 1.2)), ink[0])


def shade_windshield(c: Canvas, pts: list[tuple[int, int]], cracked: bool = False) -> None:
    """Fill 3/4 angled front windshield with overcast sky reflection & optional spiderweb cracks."""
    ink = R["ink"]
    gls = R["glass"]
    wht = R["white"]
    kur = R["kuro"]

    c.poly(pts, gls[1], border=ink[0])
    # Subtle sky reflection diagonal band inside glass
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    xm = (min(xs) + max(xs)) // 2
    ym = (min(ys) + max(ys)) // 2
    for dy in range(-4, 5):
        for dx in range(-5, 6):
            px_x = xm + dx
            px_y = ym + dy
            if c.get_alpha(px_x, px_y) == 255 and tuple(c.buf[px_y, px_x]) == gls[1]:
                val = dx + dy
                if -2 <= val <= 0:
                    c.px(px_x, px_y, gls[4])
                elif val == -1:
                    c.px(px_x, px_y, gls[5])
                elif 1 <= val <= 3:
                    c.px(px_x, px_y, gls[2])
    # Top glass edge glint
    c.line(pts[1][0] + 1, pts[1][1] + 1, pts[2][0] - 1, pts[2][1], gls[3])
    # Wiper blades along lower windshield edge
    c.line(pts[0][0] + 2, pts[0][1], pts[0][0] + 6, pts[0][1] + 1, kur[1])
    c.line(pts[3][0] - 5, pts[3][1] - 2, pts[3][0] - 1, pts[3][1] - 1, kur[1])

    if cracked:
        cx, cy = xm, ym + 1
        c.px(cx, cy, ink[0])
        c.line(cx - 3, cy - 2, cx + 3, cy + 2, gls[6])
        c.line(cx - 2, cy + 3, cx + 3, cy - 3, wht[5])
        c.line(cx, cy - 3, cx + 1, cy + 3, gls[5])
        c.px(cx - 1, cy, wht[6])
        c.px(cx + 1, cy - 1, wht[6])


# ---------------------------------------------------------------------------
# 1. oz-w03-veh-pol — 64x48px (4x3, Class A)
# 문 열린 한국 경찰 순찰차(경광등 점멸) — White-and-blue Korean police patrol
# sedan with flashing red-blue roof bar and dented hood.
# ---------------------------------------------------------------------------
def make_veh_pol() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    gls = R["glass"]
    red = R["red"]
    pnk = R["pink"]
    cha = R["cha"]
    mapl = R["maple"]

    # Grounded shadow + extra shadow under swung-open front door
    draw_ground_shadow(c, 5, 59, 39, half_h=5)
    c.ellipse(29.0, 42.5, 6.5, 2.5, ink[0])

    # Far-side front tire corner peeking under front-left bumper
    c.ellipse(8.0, 35.0, 3.0, 2.6, kur[0])
    c.px(7, 35, kur[2])

    # --- 3/4 Front Fascia & Bumper (x=4..14, y=24..37) ---
    c.poly([(4, 26), (7, 23), (14, 29), (14, 37), (5, 34)], blu[2], border=ink[0])
    # Dark radiator grille
    c.rect(6, 28, 9, 32, kur[0])
    c.hline(7, 9, 29, stl[3])
    c.hline(7, 9, 31, stl[2])
    # Far headlight & near projector headlight
    c.rect(5, 26, 6, 28, cwh[5])
    c.px(5, 27, cha[7])
    c.rect(10, 29, 13, 31, wht[6])
    c.px(13, 30, cha[7])
    # Korean white front license plate
    c.rect(6, 33, 9, 34, wht[5])
    c.px(7, 33, ink[1])
    # Blue lower police bumper lip
    c.line(5, 34, 13, 37, ink[0])
    c.line(5, 33, 13, 36, blu[1])

    # --- 3/4 Hood Top Plane (with crumpled collision dent!) ---
    hood_pts = [(6, 24), (18, 18), (24, 24), (13, 29)]
    c.poly(hood_pts, wht[5], border=ink[0])
    c.line(7, 24, 18, 19, wht[6])
    # Korean Police hood emblem decal (blue/gold eagle shield)
    c.rect(12, 23, 15, 25, blu[3])
    c.px(13, 24, cha[7])
    # Crumpled hood dent + exposed dark steel crease & blood splatter
    c.poly([(9, 25), (14, 21), (17, 23), (12, 27)], cwh[1])
    c.line(10, 25, 15, 22, ink[0])
    c.line(11, 26, 16, 23, stl[2])
    c.px(13, 23, ink[0])
    c.px(15, 25, mapl[2])
    c.px(16, 26, mapl[1])

    # --- 3/4 Angled Front Windshield ---
    ws_pts = [(18, 18), (25, 10), (31, 15), (24, 24)]
    shade_windshield(c, ws_pts, cracked=True)

    # --- 3/4 Cabin Roof Top Plane ---
    roof_pts = [(25, 10), (46, 9), (51, 15), (31, 15)]
    c.poly(roof_pts, wht[5], border=ink[0])
    c.hline(27, 45, 11, wht[6])
    c.hline(31, 49, 14, cwh[3])
    # Roof glow cast from flashing red/blue emergency lightbar
    c.rect(28, 10, 33, 12, pnk[4])
    c.rect(36, 12, 42, 14, blu[5])

    # --- Rear Window & 3/4 Trunk Top Deck ---
    c.poly([(46, 9), (53, 14), (56, 20), (51, 15)], gls[1], border=ink[0])
    c.line(48, 11, 52, 15, gls[4])
    trunk_pts = [(53, 14), (59, 17), (60, 22), (55, 21)]
    c.poly(trunk_pts, wht[4], border=ink[0])
    c.line(54, 15, 58, 17, wht[5])

    # --- Near-Side Sedan Body & Livery (x=13..60, y=15..38) ---
    side_pts = [(13, 29), (24, 24), (31, 15), (51, 15), (56, 21), (60, 22), (60, 34), (55, 37), (14, 37)]
    c.poly(side_pts, wht[4], border=ink[0])
    # Upper white shoulder highlight
    c.hline(39, 55, 25, wht[5])
    c.hline(14, 24, 27, wht[5])
    # Iconic Korean Police Royal-Blue & Reflective Yellow Livery Stripe
    c.rect(14, 30, 59, 36, blu[2])
    c.hline(14, 59, 30, cha[7])  # bright yellow reflective police stripe
    c.hline(14, 59, 31, blu[3])
    c.hline(15, 58, 36, blu[1])
    # Pixel '경찰' white stencil marks on rear door
    for px_x in (41, 43, 45, 47):
        c.px(px_x, 32, wht[6])
        c.px(px_x, 33, cwh[4])
    # Wrap-around red rear taillight & blue rear bumper
    c.rect(57, 23, 59, 27, red[3])
    c.px(58, 24, red[5])
    c.px(58, 26, cha[7])

    # Rear Passenger Side Window (closed, tinted)
    c.poly([(40, 24), (40, 17), (49, 17), (53, 22), (53, 24)], gls[1], border=ink[0])
    c.line(42, 18, 47, 18, gls[4])
    c.px(42, 27, kur[2])  # rear door handle

    # --- Open Front Driver/Patrol Door Cavity (x=25..38, y=17..35) ---
    # Dark interior cabin exposed because front door is swung wide open!
    c.poly([(25, 24), (31, 17), (38, 17), (38, 35), (25, 35)], kur[0], border=ink[0])
    # Interior charcoal patrol seat + headrest + steering column glimpse
    c.rect(32, 19, 36, 29, kur[2])
    c.hline(33, 35, 19, kur[3])
    c.rect(30, 28, 36, 32, kur[1])
    c.line(26, 23, 29, 26, kur[3])  # steering wheel rim
    c.hline(26, 37, 34, blu[1])     # door sill

    # --- Grounded Near-Side Wheels ---
    draw_wheel(c, 18.0, 37.0, r=5.0)
    draw_wheel(c, 49.0, 36.5, r=5.0)

    # --- Swung-Out Open Front Police Door (overlapping foreground in 3/4 depth!) ---
    # Open window frame angled down-right from A-pillar hinge (x=23..34, y=18..31)
    c.poly([(23, 25), (27, 18), (34, 22), (34, 30)], gls[2], border=ink[0])
    c.line(27, 19, 33, 22, wht[5])
    c.line(25, 24, 32, 28, gls[5])
    # Open lower door body leaf (x=23..34, y=25..42)
    c.poly([(23, 25), (34, 30), (34, 42), (23, 36)], wht[5], border=ink[0])
    # Korean police yellow + blue stripe continuing onto swung-open door face!
    c.line(24, 31, 33, 35, cha[7])
    c.poly([(24, 32), (33, 36), (33, 41), (24, 35)], blu[3])
    c.line(24, 36, 33, 41, blu[1])
    c.rect(24, 26, 25, 28, wht[6])  # white side mirror on open door corner
    c.px(31, 33, wht[6])            # police shield decal on open door

    # --- Flashing Red-Blue Korean Police Roof Lightbar (x=29..41, y=5..12) ---
    # Mounting feet
    c.rect(30, 9, 32, 11, kur[1])
    c.rect(38, 11, 40, 13, kur[1])
    # Bar frame angled across 3/4 roof
    c.poly([(29, 7), (35, 6), (41, 10), (35, 12)], ink[0], border=ink[0])
    # Left flashing RED strobe dome
    c.rect(30, 7, 33, 9, red[3])
    c.rect(31, 7, 32, 8, red[5])
    c.px(31, 7, wht[6])  # hot flash core
    c.px(28, 7, red[4])  # flash glint ray
    c.px(31, 5, red[4])
    # Center silver siren speaker block
    c.rect(34, 8, 36, 10, stl[5])
    c.px(35, 9, stl[2])
    # Right flashing BLUE strobe dome
    c.rect(37, 9, 40, 11, blu[4])
    c.rect(38, 9, 39, 10, gls[6])
    c.px(38, 9, wht[6])  # hot flash core
    c.px(42, 10, blu[5])  # flash glint ray
    c.px(39, 7, gls[5])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w03-veh-amb — 64x48px (4x3, Class A)
# 뒷문 열린 119 구급차·들것 — White-and-red Korean 119 ambulance van with
# glowing emergency beacons and open rear.
# ---------------------------------------------------------------------------
def make_veh_amb() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    cha = R["cha"]
    gls = R["glass"]
    grn = R["green"]
    blu = R["blue"]

    # Grounded shadows beneath ambulance & rolled-out rear gurney stretcher
    draw_ground_shadow(c, 4, 51, 39, half_h=5)
    c.ellipse(54.0, 42.5, 8.0, 3.0, ink[0])

    # Far-side front tire corner peek
    c.ellipse(7.0, 35.0, 2.8, 2.4, kur[0])

    # Far rear ambulance door swung open behind right corner (x=47..55, y=10..27)
    c.poly([(47, 11), (54, 14), (54, 28), (47, 25)], cwh[3], border=ink[0])
    c.poly([(49, 14), (52, 15), (52, 20), (49, 19)], gls[2], border=ink[0])
    c.hline(48, 53, 23, red[3])

    # --- 3/4 Cab Front Nose & Windshield (x=3..20, y=11..37) ---
    c.poly([(3, 25), (7, 21), (14, 26), (14, 36), (4, 33)], wht[4], border=ink[0])
    c.rect(5, 27, 7, 30, kur[0])  # front grille
    c.rect(4, 25, 5, 27, wht[6])  # far headlight
    c.rect(9, 28, 12, 30, wht[6])  # near headlight
    c.line(4, 31, 13, 34, red[3])  # front red 119 bumper stripe

    # Short sloped 3/4 van hood
    c.poly([(5, 22), (12, 18), (18, 23), (12, 27)], wht[5], border=ink[0])
    c.line(8, 22, 13, 20, red[3])  # red hood emblem bar

    # Steep 3/4 van windshield
    shade_windshield(c, [(12, 18), (17, 10), (23, 15), (18, 23)], cracked=False)

    # --- High-Roof 119 Ambulance Top Plane (x=17..48, y=7..16) ---
    roof_pts = [(17, 10), (43, 8), (48, 14), (23, 15)]
    c.poly(roof_pts, wht[5], border=ink[0])
    c.hline(19, 42, 10, wht[6])
    # Red medical cross painted on 3/4 ambulance roof!
    c.rect(30, 11, 36, 12, red[3])
    c.rect(32, 10, 34, 13, red[3])
    # Square rooftop ventilator hatch
    c.rect(38, 10, 41, 12, stl[4])
    c.px(39, 11, stl[6])

    # Glowing Emergency Roof Beacons (front lightbar + rear corner beacons)
    # Front wide red-white ambulance beacon bar
    c.poly([(16, 7), (22, 6), (25, 9), (19, 10)], red[3], border=ink[0])
    c.hline(17, 20, 8, red[5])
    c.px(18, 8, wht[6])
    c.px(21, 7, wht[6])
    c.px(23, 8, red[5])
    # Rear twin glowing red emergency beacons
    for bx, by in ((42, 6), (46, 11)):
        c.rect(bx, by, bx + 3, by + 3, ink[0])
        c.rect(bx + 1, by + 1, bx + 2, by + 2, red[4])
        c.px(bx + 1, by + 1, wht[6])
        c.px(bx + 2, by, red[5])

    # --- Near-Side White & Red 119 Van Body (x=12..45, y=15..38) ---
    c.poly([(12, 27), (18, 23), (23, 15), (45, 14), (45, 37), (13, 37)], wht[4], border=ink[0])
    c.hline(24, 44, 16, wht[5])
    # Cab side window
    c.poly([(18, 23), (22, 17), (26, 17), (26, 23)], gls[1], border=ink[0])
    c.line(21, 18, 24, 18, gls[4])
    # Frosted medical bay window with white cross/translucent band
    c.rect(29, 17, 41, 22, ink[0])
    c.rect(30, 18, 40, 19, gls[2])
    c.rect(30, 20, 40, 21, cwh[5])  # frosted lower privacy film
    c.px(35, 20, blu[3])            # Star-of-Life blue emblem

    # Bold Crimson-Red Korean 119 Side Livery Band & '119' Stencil
    c.rect(13, 25, 44, 29, red[3])
    c.hline(13, 44, 25, red[4])
    c.hline(13, 44, 29, mapl[2])
    # Crisp white '1 1 9' pixel digits on red band (x=30..38, y=26..28)
    c.vline(30, 26, 28, wht[6])
    c.vline(33, 26, 28, wht[6])
    c.rect(36, 26, 38, 28, wht[6])
    c.px(37, 27, red[3])
    # ECG heartbeat white zig-zag line on left side of red band
    c.px(21, 27, wht[5])
    c.px(22, 26, wht[6])
    c.px(23, 28, wht[6])
    c.px(24, 27, wht[5])
    # Lower grey/red skirt & grime
    c.hline(14, 44, 35, cwh[2])
    c.px(27, 33, mapl[2])
    c.px(28, 34, mapl[1])

    # --- Open Rear Medical Compartment Cavity (x=44..49, y=13..35) ---
    c.poly([(44, 14), (48, 12), (48, 34), (44, 36)], ink[0], border=ink[0])
    c.rect(45, 15, 47, 22, cwh[2])  # interior medical supply cabinet
    c.vline(47, 17, 23, grn[3])     # green oxygen tank
    c.rect(45, 24, 47, 26, red[3])  # trauma kit bag
    c.hline(44, 48, 33, stl[3])     # steel loading ramp bumper

    # Near-side rear door swung open toward viewer (x=40..46, y=16..39)
    c.poly([(42, 16), (46, 19), (46, 39), (42, 36)], wht[5], border=ink[0])
    c.rect(43, 19, 45, 24, gls[2])
    c.rect(43, 27, 45, 31, red[3])
    c.px(44, 29, cha[7])  # reflective chevron

    # Grounded ambulance tires
    draw_wheel(c, 16.0, 37.0, r=4.8)
    draw_wheel(c, 36.0, 37.0, r=4.8)

    # --- Wheeled 119 Emergency Stretcher / Gurney (들것, x=47..62, y=26..44) ---
    # Aluminum folding X-legs & lower frame
    c.line(49, 32, 58, 41, stl[4])
    c.line(49, 41, 58, 32, stl[5])
    c.hline(48, 60, 41, stl[3])
    # 4 small dark caster wheels
    for wx, wy in ((49, 42), (53, 40), (57, 43), (60, 41)):
        c.rect(wx, wy, wx + 1, wy + 1, kur[0])
        c.px(wx, wy, stl[5])
    # 3/4 Orange Padded Gurney Mattress + Silver Side Rails + White Pillow
    mat_pts = [(47, 29), (51, 26), (62, 30), (58, 34)]
    c.poly(mat_pts, aka[5], border=ink[0])
    c.line(48, 29, 51, 27, aka[6])
    # White pillow at head end & dark bloodstain + black buckle straps
    c.poly([(48, 29), (51, 27), (53, 28), (50, 30)], wht[6])
    c.line(53, 28, 50, 31, kur[0])  # restraint strap 1
    c.line(57, 29, 54, 32, kur[0])  # restraint strap 2
    c.rect(54, 29, 55, 30, red[1])  # dark blood stain on stretcher
    # Tubular aluminum push handle loop
    c.line(46, 28, 48, 26, stl[5])
    c.line(59, 33, 62, 31, stl[6])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w03-veh-taxi — 64x48px (4x3, Class A)
# 버려진 주황·은색 한국 시내 택시 — Abandoned orange-trimmed Korean city taxi
# with cracked windshield and lit roof lamp.
# ---------------------------------------------------------------------------
def make_veh_taxi() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    wht = R["white"]
    gls = R["glass"]
    red = R["red"]
    mapl = R["maple"]
    soi = R["soil"]

    draw_ground_shadow(c, 5, 59, 39, half_h=5)
    c.ellipse(8.0, 35.0, 3.0, 2.5, kur[0])

    # --- 3/4 Front Bumper & Grille (Silver lower bumper + Seoul orange nose) ---
    c.poly([(4, 26), (7, 23), (14, 29), (14, 37), (5, 34)], ibu[4], border=ink[0])
    c.rect(6, 28, 9, 31, kur[1])
    c.hline(7, 9, 29, stl[5])
    c.rect(5, 26, 6, 27, wht[5])
    c.rect(10, 29, 13, 31, yel[5])
    # Korean commercial YELLOW taxi license plate (영업용 노란 번호판!)
    c.rect(6, 32, 9, 34, cha[7])
    c.px(7, 33, ink[0])

    # --- 3/4 Hood Top Plane (Seoul Haechi Taxi Orange center + Silver edges) ---
    hood_pts = [(6, 24), (18, 18), (24, 24), (13, 29)]
    c.poly(hood_pts, aka[5], border=ink[0])
    c.line(7, 24, 18, 19, aka[6])
    c.line(12, 28, 23, 23, ibu[5])  # silver fender top bevel
    # Dirt & dark splatter on abandoned taxi hood
    c.px(13, 23, soi[2])
    c.px(14, 24, mapl[2])
    c.px(15, 24, soi[1])

    # --- Cracked 3/4 Front Windshield ---
    ws_pts = [(18, 18), (25, 10), (31, 15), (24, 24)]
    shade_windshield(c, ws_pts, cracked=True)
    # Second smaller crack upper-left
    c.px(23, 14, wht[6])
    c.px(24, 15, gls[6])

    # --- 3/4 Cabin Roof Top Plane (Seoul Taxi Orange Roof) ---
    roof_pts = [(25, 10), (46, 9), (51, 15), (31, 15)]
    c.poly(roof_pts, aka[5], border=ink[0])
    c.hline(27, 45, 11, aka[6])
    # Warm amber glow around lit taxi cap
    c.rect(32, 10, 39, 13, aka[7])

    # --- Rear Window & Silver/Orange Trunk Top ---
    c.poly([(46, 9), (53, 14), (56, 20), (51, 15)], gls[1], border=ink[0])
    c.line(48, 11, 52, 15, gls[4])
    c.poly([(53, 14), (59, 17), (60, 22), (55, 21)], aka[4], border=ink[0])
    c.line(54, 15, 58, 17, aka[5])

    # --- Two-Tone Silver & Seoul-Orange Near-Side Body (x=13..60, y=15..38) ---
    side_pts = [(13, 29), (24, 24), (31, 15), (51, 15), (56, 21), (60, 22), (60, 34), (55, 37), (14, 37)]
    c.poly(side_pts, ibu[5], border=ink[0])
    # Upper orange beltline trim panel (y=25..29) + lower metallic silver doors/rockers (y=30..36)
    c.rect(14, 25, 59, 29, aka[5])
    c.hline(14, 58, 25, aka[6])
    c.hline(14, 59, 30, ibu[6])  # bright metallic silver crease
    c.rect(14, 31, 59, 35, ibu[4])
    c.hline(15, 58, 36, ibu[2])
    # Checkered taxi side badge & fare decal on doors
    for cx_chk in range(28, 38, 2):
        c.px(cx_chk, 28, cha[7])
        c.px(cx_chk + 1, 28, kur[1])
    c.rect(42, 27, 46, 28, wht[5])  # Seoul taxi door emblem

    # Side Cabin Windows (front & rear doors + B-pillar + door seam)
    c.poly([(25, 24), (31, 17), (38, 17), (38, 24)], gls[1], border=ink[0])
    c.line(31, 18, 36, 18, gls[4])
    c.px(26, 23, red[4])  # glowing red '빈차' (vacant) LED sign inside right windshield/window!
    c.px(27, 23, red[5])
    c.poly([(40, 24), (40, 17), (49, 17), (53, 22), (53, 24)], gls[1], border=ink[0])
    c.line(42, 18, 47, 18, gls[3])

    # Door vertical panel seams, handles, side mirror & abandoned grime
    c.vline(25, 25, 35, ink[1])
    c.vline(39, 17, 35, ink[0])
    c.vline(51, 24, 34, ink[1])
    c.px(35, 27, ibu[6])
    c.px(48, 27, ibu[6])
    c.rect(23, 23, 25, 25, aka[5])  # orange side mirror
    # Taillight
    c.rect(57, 23, 59, 27, red[3])
    c.px(58, 24, red[5])
    # Mud & dark stains along lower silver skirt
    for gx in (24, 25, 39, 40, 41, 53):
        c.px(gx, 35, soi[2])
        c.px(gx, 36, soi[1])

    # Wheels
    draw_wheel(c, 18.0, 37.0, r=5.0)
    draw_wheel(c, 49.0, 36.5, r=5.0)

    # --- Iconic Lit Korean Taxi Roof Cap Lamp (택시 갓등, x=31..40, y=5..11) ---
    c.poly([(31, 9), (33, 5), (39, 6), (40, 10), (34, 11)], cha[7], border=ink[0])
    c.hline(34, 38, 6, yel[5])   # bright lit top dome
    c.hline(33, 38, 7, aka[7])   # glowing warm core
    c.hline(33, 38, 9, aka[5])
    # Tiny dark blue/red 'TAXI' mark on glowing lamp front
    c.px(34, 8, red[2])
    c.px(36, 8, ink[0])
    c.px(38, 8, red[2])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w03-veh-truck — 64x48px (4x3, Class A)
# 생존 물자 실은 파란 1톤 화물트럭(포터풍) — Iconic compact blue Korean 1-ton
# flatbed truck loaded with strapped water and boxes.
# ---------------------------------------------------------------------------
def make_veh_truck() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    blu = R["blue"]
    gls = R["glass"]
    wht = R["white"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    wod = R["wood"]
    aka = R["aka"]
    mapl = R["maple"]
    pnk = R["pink"]
    mid = R["midori"]
    red = R["red"]

    draw_ground_shadow(c, 4, 60, 39, half_h=5)
    c.ellipse(8.0, 35.5, 2.8, 2.4, kur[0])

    # --- Iconic Hyundai Porter II Snub-Nose Blue Cab (x=4..25, y=8..38) ---
    # 3/4 Flat rounded cab roof (x=10..23, y=8..14)
    c.poly([(11, 9), (22, 8), (25, 13), (14, 14)], blu[4], border=ink[0])
    c.hline(13, 21, 10, blu[5])

    # Tall curved 3/4 cab-over windshield (x=6..15, y=10..23)
    shade_windshield(c, [(6, 20), (11, 9), (15, 14), (11, 24)], cracked=False)

    # Snub-nose Porter Blue Front Fascia (x=4..12, y=20..36)
    c.poly([(4, 21), (6, 20), (12, 24), (12, 36), (4, 33)], blu[3], border=ink[0])
    # Tall vertical stacked clear/amber Porter headlights
    c.rect(9, 25, 11, 29, wht[6])
    c.px(10, 25, cha[7])  # upper amber turn signal
    c.rect(4, 23, 5, 26, cwh[5])
    # Black lower grille & commercial yellow license plate
    c.rect(5, 27, 8, 30, kur[0])
    c.hline(6, 8, 28, stl[3])
    c.rect(5, 31, 8, 33, cha[7])
    c.px(6, 32, ink[0])

    # Near-side Porter Cab Door (signature stepped front window sill!)
    c.poly([(12, 24), (15, 14), (25, 13), (25, 36), (12, 36)], blu[3], border=ink[0])
    c.hline(13, 24, 26, blu[4])
    c.rect(13, 33, 24, 35, blu[1])
    # Stepped Porter cab door window
    c.poly([(14, 24), (16, 16), (23, 16), (23, 22), (18, 22), (16, 24)], gls[1], border=ink[0])
    c.line(17, 17, 21, 17, gls[4])
    c.rect(12, 22, 13, 25, kur[1])  # tall black truck side mirror
    c.px(22, 26, stl[5])            # cab door handle

    # Black Steel Headache Rack / Cab Guard Frame behind cab (x=25..28, y=9..26)
    c.rect(25, 10, 27, 26, ink[0])
    c.vline(26, 11, 25, stl[3])
    c.hline(25, 28, 13, stl[4])
    c.hline(25, 28, 18, stl[3])

    # --- Survival Cargo Loaded on Flatbed (x=27..59, y=11..28) ---
    # 1) Stacked Corrugated Cardboard Supply/Ration Boxes (front of bed, x=28..40, y=12..27)
    # 3/4 box top plane
    c.poly([(28, 15), (32, 11), (41, 12), (38, 16)], cha[6], border=wod[0])
    c.hline(32, 39, 13, cha[7])
    c.line(31, 13, 39, 14, wht[5])  # packing tape seam
    # Box front/side faces
    c.rect(28, 16, 40, 27, wod[0])
    c.rect(29, 17, 37, 26, cha[5])
    c.rect(38, 16, 39, 26, cha[3])
    c.hline(30, 36, 21, wod[1])     # stacked upper/lower box seam
    c.rect(31, 18, 35, 19, mapl[4]) # red emergency ration / ramyeon box band
    c.rect(31, 23, 34, 24, wht[5])  # white shipping label

    # 2) Strapped Shrink-Wrapped 2L Bottled Water Packs (생수 묶음, x=40..53, y=13..27)
    c.rect(40, 14, 53, 27, ink[0])
    # Top row of 2L water bottle packs (3/4 top caps + translucent blue bottles)
    c.poly([(40, 16), (43, 13), (53, 13), (51, 16)], gls[5], border=ink[0])
    for bx in range(42, 52, 2):
        c.px(bx, 14, pnk[4] if bx % 4 == 2 else blu[4])  # pink/blue Korean 생수 bottle caps!
        c.vline(bx, 17, 25, gls[5])
        c.vline(bx + 1, 17, 25, gls[3])
    # White plastic shrink-wrap band & label across bottled water packs
    c.hline(41, 52, 20, wht[6])
    c.hline(41, 52, 21, gls[6])
    c.hline(41, 52, 22, ink[0])  # stacked pack divider

    # 3) Rear Olive Survival Tarp Roll & Red Steel Fuel Jerrycan (x=52..59, y=16..27)
    c.rect(53, 17, 58, 26, ink[0])
    c.rect(54, 18, 57, 25, mapl[4])  # red jerrycan
    c.px(55, 17, cha[7])             # yellow spout cap
    c.line(54, 20, 57, 24, mapl[2])  # stamped X rib on jerrycan
    c.rect(47, 11, 55, 14, mid[3])   # olive supply roll on top
    c.hline(48, 54, 12, mid[4])

    # Crisscrossing Orange Ratchet Tie-Down Straps securing the survival cargo!
    c.line(32, 12, 34, 27, aka[6])
    c.line(45, 13, 46, 27, aka[6])
    c.line(29, 19, 57, 21, kur[1])
    c.line(29, 20, 57, 22, aka[5])

    # --- Iconic Ribbed Blue Drop-Side Flatbed Cargo Deck (x=25..60, y=26..36) ---
    # Rear dark chassis frame & mudflap
    c.rect(25, 34, 58, 37, kur[0])
    c.rect(55, 34, 58, 38, kur[1])
    c.rect(58, 33, 60, 35, red[4])  # rear truck taillight
    # Blue steel drop-side cargo gate with horizontal Porter corrugations
    c.rect(25, 26, 60, 34, ink[0])
    c.hline(26, 59, 27, blu[4])  # top gate rail highlight
    c.hline(26, 59, 28, blu[3])
    c.hline(26, 59, 29, blu[1])  # stamped groove 1
    c.hline(26, 59, 30, blu[4])
    c.hline(26, 59, 31, blu[2])  # stamped groove 2
    c.hline(26, 59, 32, blu[3])
    c.hline(26, 59, 33, blu[1])
    # Vertical gate latches & tie-down hooks
    for hx in (28, 37, 46, 55):
        c.vline(hx, 27, 33, stl[5])
        c.px(hx, 34, stl[3])

    # --- Porter Wheels (Larger front wheel + compact heavy-duty dual rear wheel) ---
    draw_wheel(c, 18.0, 37.5, r=5.0)
    draw_wheel(c, 48.0, 38.0, r=4.4)

    return c


# ---------------------------------------------------------------------------
# 5. oz-w03-veh-bus — 80x48px (5x3, Class A)
# 창문 깨진 파란 한국 시내버스 차체 — Weathered blue Korean city transit bus
# with shattered windows and dark grime.
# ---------------------------------------------------------------------------
def make_veh_bus() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    blu = R["blue"]
    gls = R["glass"]
    aka = R["aka"]
    cha = R["cha"]
    red = R["red"]
    mapl = R["maple"]
    soi = R["soil"]
    grn = R["green"]

    # Long grounded contact shadow under 80px city bus
    draw_ground_shadow(c, 4, 76, 40, half_h=5)
    c.ellipse(9.0, 36.5, 3.0, 2.5, kur[0])  # far front tire peek

    # --- Broad 3/4 Transit Bus Roof Plane (x=8..75, y=5..15) ---
    roof_pts = [(9, 9), (71, 7), (76, 14), (15, 15)]
    c.poly(roof_pts, cwh[4], border=ink[0])
    c.hline(11, 70, 9, cwh[5])
    c.hline(15, 75, 14, blu[4])  # blue roof cant-rail
    # Two large molded 3/4 rooftop HVAC air-conditioner pods (x=24..40 & x=53..66)
    for ax0, ax1 in ((24, 40), (53, 66)):
        c.poly([(ax0, 9), (ax0 + 2, 5), (ax1 - 1, 5), (ax1, 9), (ax1 - 2, 11), (ax0 + 1, 11)], wht[4], border=ink[0])
        c.hline(ax0 + 2, ax1 - 2, 6, wht[5])
        # Twin dark condenser fan grilles on top of AC pod
        c.ellipse(ax0 + 5.0, 8.0, 2.2, 1.3, kur[1])
        c.ellipse(ax1 - 5.0, 8.0, 2.2, 1.3, kur[1])
    # Square rooftop emergency escape hatch & dark soot grime streaks
    c.rect(44, 8, 49, 12, ink[0])
    c.rect(45, 9, 48, 11, cwh[5])
    for sx in (21, 34, 42, 60, 69):
        c.px(sx, 12, asp[2])
        c.px(sx + 1, 13, asp[1])

    # --- 3/4 Bus Front Fascia, LED Route Header & Cracked Panoramic Windshield (x=3..15) ---
    c.poly([(3, 22), (9, 9), (15, 15), (15, 39), (4, 35)], blu[2], border=ink[0])
    # Black destination LED display box at top of front windshield ('370' orange LED!)
    c.poly([(8, 11), (13, 14), (13, 17), (7, 14)], kur[0], border=ink[0])
    c.px(9, 13, aka[6])
    c.px(10, 14, cha[7])
    c.px(12, 15, aka[6])
    # Tall panoramic 3/4 front windshield
    ws_pts = [(4, 23), (7, 14), (14, 18), (14, 29)]
    shade_windshield(c, ws_pts, cracked=True)
    # Front headlights, grille & yellow bus commercial license plate
    c.rect(4, 29, 5, 31, wht[6])
    c.rect(10, 32, 13, 34, wht[6])
    c.px(13, 33, cha[7])
    c.rect(6, 30, 9, 32, kur[0])
    c.rect(6, 33, 9, 34, cha[7])  # yellow commercial plate
    # Front bus antenna-arm mirror sticking out at top-left
    c.line(7, 13, 2, 15, kur[1])
    c.rect(2, 15, 3, 18, kur[0])

    # --- Long Near-Side Seoul Trunk-Bus Blue Body (x=15..77, y=14..40) ---
    c.rect(15, 15, 76, 39, ink[0])
    c.rect(16, 15, 75, 16, blu[4])  # upper blue cant rail
    # Lower blue transit body panels (y=27..38)
    c.rect(16, 27, 75, 38, blu[2])
    c.hline(16, 75, 27, blu[4])
    c.hline(16, 75, 28, blu[3])
    c.hline(16, 75, 36, blu[1])
    c.hline(16, 75, 38, kur[1])

    # Front Bi-Fold Boarding Door (x=17..23, y=17..37)
    c.rect(17, 17, 23, 37, ink[0])
    c.rect(18, 18, 19, 35, gls[2])
    c.vline(20, 17, 37, kur[0])  # center rubber door seal
    c.rect(21, 18, 22, 35, gls[1])
    c.px(18, 23, gls[5])         # cracked door glass shard
    c.px(21, 28, gls[5])

    # Middle Sliding Exit Door — jammed half-open! (x=44..51, y=17..37)
    c.rect(44, 17, 51, 37, ink[0])
    c.rect(45, 18, 47, 36, kur[0])  # dark open stairwell gap!
    c.rect(48, 18, 50, 36, blu[2])  # slid-back door leaf
    c.rect(48, 19, 50, 26, gls[2])
    c.px(49, 28, cha[7])            # yellow card reader / caution sticker

    # --- Shattered Panoramic Passenger Windows (x=25..42 & x=53..74, y=17..26) ---
    window_bays = [(25, 33), (35, 42), (53, 62), (64, 74)]
    for wx0, wx1 in window_bays:
        # Pitch-dark gutted bus interior
        c.rect(wx0, 17, wx1, 26, ink[0])
        c.rect(wx0 + 1, 18, wx1 - 1, 25, kur[0])
        # Interior bus seat headrests & hanging yellow grab-handles faintly visible inside
        for sx in range(wx0 + 2, wx1 - 1, 4):
            c.rect(sx, 22, sx + 1, 25, blu[1])
            c.px(sx + 1, 19, cha[6])
        # Jagged shattered glass shards clinging to top, bottom & corners of window frames!
        for gx in range(wx0 + 1, wx1):
            if (gx * 3) % 4 == 0:
                c.px(gx, 18, gls[5])
                c.px(gx, 19, gls[4])
            if (gx * 5) % 3 == 0:
                c.px(gx, 25, gls[5])
                if gx % 2 == 0:
                    c.px(gx, 24, wht[5])
        c.px(wx0 + 1, 20, gls[6])
        c.px(wx1 - 1, 21, gls[4])

    # Window mullions / pillars
    for px_p in (34, 63):
        c.vline(px_p, 17, 26, kur[1])

    # Authentic Seoul Blue Bus Markings, Green/White Decal, Side LED & Rear Engine Louvers
    c.rect(25, 29, 31, 31, kur[0])   # side LED route board
    c.hline(26, 29, 30, aka[6])
    c.rect(34, 30, 41, 32, wht[5])   # white '간선 / B' transit logo strip
    c.rect(34, 30, 35, 32, grn[3])   # Seoul transit accent square
    c.rect(54, 30, 62, 32, cwh[4])   # faded transit ad panel
    c.hline(55, 60, 31, red[3])
    # Rear engine air-intake louvers & taillight stack (x=70..75, y=28..37)
    for ly in (30, 32, 34):
        c.hline(70, 73, ly, kur[0])
    c.vline(75, 27, 33, red[4])
    c.px(75, 28, red[5])
    c.px(75, 31, cha[7])

    # Heavy Apocalypse Grime, Rust, Oil & Dried Blood Streaks along bus sides
    for gx, gy_top in ((26, 33), (27, 32), (39, 27), (40, 29), (58, 27), (66, 32), (67, 31)):
        c.vline(gx, gy_top, 37, asp[1])
        c.px(gx, 37, soi[1])
    c.line(37, 29, 39, 34, mapl[2])  # dark blood smear below shattered window
    c.px(38, 30, mapl[1])

    # Heavy Transit Bus Wheels
    draw_wheel(c, 28.0, 39.0, r=5.3)
    draw_wheel(c, 62.0, 39.0, r=5.3)

    # Tiny shattered window glass sparkles on pavement below windows
    for sx, sy in ((30, 42), (38, 43), (56, 42), (68, 43)):
        c.px(sx, sy, gls[6])
        c.px(sx + 1, sy, gls[4])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w03-veh-suv — 64x48px (4x3, Class A)
# 전면 철제 범퍼 개조 생존자 SUV — Armored matte-black survivor SUV fitted
# with welded steel ram bar and roof rack.
# ---------------------------------------------------------------------------
def make_veh_suv() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    cha = R["cha"]
    aka = R["aka"]
    mapl = R["maple"]
    mid = R["midori"]
    soi = R["soil"]
    wht = R["white"]
    red = R["red"]

    draw_ground_shadow(c, 3, 60, 40, half_h=5)
    c.ellipse(9.0, 36.0, 3.2, 2.8, kur[0])

    # --- Boxy Matte-Black 4x4 SUV Body ---
    # 3/4 Hood Top Plane with raised turbo scoop & welded steel armor patch (x=8..24, y=18..28)
    hood_pts = [(8, 23), (19, 18), (25, 23), (14, 28)]
    c.poly(hood_pts, kur[3], border=ink[0])
    c.line(9, 23, 19, 19, kur[4])
    # Hood scoop & riveted steel repair plate
    c.poly([(13, 22), (17, 20), (19, 22), (15, 24)], kur[1], border=ink[0])
    c.rect(16, 23, 20, 25, stl[3])
    c.px(16, 23, stl[5])
    c.px(20, 25, cha[3])

    # 3/4 Windshield with Welded Horizontal Armor Slats!
    ws_pts = [(19, 18), (24, 10), (30, 15), (25, 23)]
    c.poly(ws_pts, gls[1], border=ink[0])
    # Steel armor visor & horizontal vision louver bars bolted over windshield
    for wy in (13, 16, 19, 21):
        c.hline(21, 28, wy, stl[3])
        c.px(22, wy, stl[5])
    c.vline(21, 13, 21, stl[2])
    c.vline(28, 14, 22, stl[2])

    # Broad Boxy SUV Roof Top Plane (x=24..55, y=9..16)
    roof_pts = [(24, 10), (52, 9), (57, 15), (30, 15)]
    c.poly(roof_pts, kur[3], border=ink[0])
    c.hline(26, 51, 10, kur[4])

    # Near-Side Matte-Black Armored SUV Body (x=13..59, y=15..38)
    side_pts = [(13, 28), (25, 23), (30, 15), (57, 15), (59, 22), (59, 36), (13, 37)]
    c.poly(side_pts, kur[2], border=ink[0])
    c.hline(14, 58, 25, kur[3])  # muscular 4x4 shoulder line
    c.rect(14, 26, 58, 34, kur[1])
    c.hline(25, 42, 36, stl[2])  # heavy steel rock-slider side step bar

    # Side Windows Plated with Riveted Scrap-Steel Armor Sheets + Narrow Gun Slits!
    for wx0, wx1 in ((26, 36), (38, 47), (49, 56)):
        c.rect(wx0, 17, wx1, 23, ink[0])
        c.rect(wx0 + 1, 18, wx1 - 1, 22, stl[2])
        c.hline(wx0 + 1, wx1 - 1, 18, stl[4])
        c.hline(wx0 + 2, wx1 - 2, 20, ink[0])  # dark horizontal vision/firing slit!
        c.px(wx0 + 1, 22, stl[5])              # corner rivet
        c.px(wx1 - 1, 22, cha[4])              # weld rust spot

    # Welded steel side door patch, mud splashes & rear taillight cage
    c.rect(31, 28, 37, 32, stl[2])
    c.frame(31, 28, 37, 32, stl[1])
    c.px(32, 29, stl[5])
    c.px(36, 31, cha[3])
    c.rect(57, 24, 58, 28, red[3])
    c.hline(57, 58, 26, kur[0])  # taillight wire guard
    # Dried mud splatter around high-clearance fender flares
    for mx, my in ((13, 34), (14, 32), (24, 34), (25, 35), (42, 35), (43, 33), (54, 34), (55, 35)):
        c.px(mx, my, soi[2])

    # --- Heavy Welded Steel Front Ram Bar / Wedge Cattle-Plow (x=2..14, y=21..39) ---
    # Angled steel wedge plow face
    plow_pts = [(2, 31), (6, 22), (13, 27), (13, 39), (4, 36)]
    c.poly(plow_pts, stl[2], border=ink[0])
    # Thick tubular bull-bar rails & vertical push uprights
    c.line(5, 23, 12, 28, stl[5])
    c.line(3, 28, 12, 33, stl[4])
    c.vline(6, 23, 36, ibu[5])
    c.vline(10, 26, 38, ibu[4])
    # Jagged steel ram spikes/teeth protruding forward + dark dried zombie blood!
    for sy in (29, 32, 35):
        c.hline(1, 3, sy, stl[5])
        c.px(1, sy, stl[6])
        c.px(3, sy + 1, mapl[2])
    c.px(5, 34, mapl[3])
    c.px(8, 35, mapl[2])
    c.px(9, 36, aka[3])
    # Twin caged amber off-road fog lamps on bull-bar
    c.rect(7, 25, 8, 26, cha[7])
    c.rect(11, 28, 12, 29, cha[7])

    # --- Loaded Tubular Steel Roof Rack (x=24..55, y=3..15) ---
    # Front off-road LED floodlight bar on rack
    c.poly([(23, 8), (28, 5), (30, 7), (25, 10)], kur[1], border=ink[0])
    c.line(24, 8, 28, 6, wht[6])
    # Spare off-road tire strapped flat on roof rack (cx=36, cy=9)
    c.ellipse(36.0, 9.0, 5.5, 3.2, kur[0])
    c.ellipse(36.0, 8.8, 4.4, 2.3, kur[2])
    c.ellipse(36.0, 8.8, 2.2, 1.2, stl[4])
    # Red steel fuel jerrycan + olive survival crate at rear of rack
    c.rect(43, 5, 47, 11, ink[0])
    c.rect(44, 6, 46, 10, mapl[4])
    c.px(45, 5, cha[7])
    c.rect(48, 6, 53, 11, ink[0])
    c.rect(49, 7, 52, 10, mid[3])
    c.hline(49, 52, 7, mid[4])
    # Outer tubular steel roof-rack cage rail
    c.hline(26, 54, 12, stl[4])
    c.hline(26, 54, 13, ink[0])
    for rx in (27, 34, 41, 48, 54):
        c.vline(rx, 10, 14, stl[3])

    # --- Chunky Knobby Off-Road 4x4 Tires ---
    draw_wheel(c, 19.0, 38.0, r=5.5, rim_cols=(kur[2], stl[2], stl[4]), knobby=True)
    draw_wheel(c, 48.0, 37.5, r=5.5, rim_cols=(kur[2], stl[2], stl[4]), knobby=True)

    return c


# ---------------------------------------------------------------------------
# 7. oz-w03-veh-burn — 64x32px (4x2, Class A)
# 불에 그을려 전소된 승용차 잔해 — Charred blackened sedan wreck with blown
# tires and curling dark smoke.
# ---------------------------------------------------------------------------
def make_veh_burn() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    con = R["concrete"]
    cha = R["cha"]
    aka = R["aka"]
    brk = R["brick"]
    soi = R["soil"]

    # Scorched soot & white-grey ash ring on pavement (y=23..30)
    c.ellipse(31.5, 26.5, 28.5, 3.8, asp[0])
    c.ellipse(31.5, 26.5, 25.0, 2.8, ink[0])
    for ax, ay in ((8, 28), (15, 29), (27, 29), (38, 28), (52, 29)):
        c.px(ax, ay, con[2])  # scattered pale ash flecks

    # --- Gutted, Collapsed 3/4 Charred Sedan Shell (x=4..59, y=8..27) ---
    # Warped buckled open front hood + exposed blackened engine bay (x=4..22, y=13..25)
    c.poly([(4, 19), (8, 15), (21, 13), (23, 18), (13, 22)], kur[0], border=ink[0])
    # Charred engine block, rusted manifold pipes & faint smoldering ember inside bay
    c.rect(9, 16, 17, 20, kur[2])
    c.line(10, 17, 16, 17, cha[3])
    c.px(12, 18, aka[4])
    c.px(13, 18, aka[6])  # faint glowing ember deep in engine bay!
    c.px(15, 19, brk[2])
    # Crumpled, heat-oxidized hood sheet bent upward at angle
    c.poly([(6, 16), (17, 11), (22, 15), (12, 18)], kur[2], border=ink[0])
    c.line(8, 15, 17, 12, cha[3])  # orange-brown fire-oxidized rust streak
    c.px(14, 14, con[2])           # grey ash on buckled hood

    # Melted front fascia with hollow dark headlight sockets
    c.poly([(4, 19), (12, 21), (12, 26), (4, 24)], kur[1], border=ink[0])
    c.rect(5, 20, 6, 21, ink[0])   # hollow headlight socket L
    c.rect(9, 21, 11, 22, ink[0])  # hollow headlight socket R
    c.hline(5, 11, 25, cha[2])     # rusted bumper bar

    # Buckled, Sunken 3/4 Roof Plane (x=22..47, y=8..14)
    roof_pts = [(24, 9), (44, 8), (48, 13), (29, 14)]
    c.poly(roof_pts, kur[2], border=ink[0])
    # Sunken heat-warped center depression on roof + fire rust & ash
    c.poly([(28, 10), (41, 10), (44, 12), (31, 12)], cha[2])
    c.hline(30, 38, 11, brk[2])
    c.px(35, 10, con[2])
    c.px(42, 11, kur[3])

    # Glassless Burned-Out Cabin Pillars & Gutted Black Interior (y=9..19)
    # Open windshield void
    c.poly([(19, 15), (24, 9), (29, 14), (24, 18)], ink[0], border=kur[2])
    # Gutted side windows showing burned seat skeletons inside
    c.poly([(25, 18), (29, 14), (48, 13), (52, 17), (52, 19), (25, 19)], ink[0], border=kur[2])
    c.vline(37, 13, 19, kur[2])    # scorched B-pillar
    c.rect(31, 16, 33, 18, kur[1]) # burned front seat frame
    c.rect(42, 16, 44, 18, cha[1]) # rusted rear seat springs

    # Scorched Trunk Deck & Soot-Blackened Side Body (x=12..59, y=17..26)
    c.poly([(48, 13), (56, 15), (59, 18), (52, 18)], kur[2], border=ink[0])
    c.poly([(12, 21), (24, 18), (59, 18), (59, 25), (12, 26)], kur[1], border=ink[0])
    # Heat-blistered rust patches, soot streaks & ash along doors
    c.hline(25, 51, 19, kur[2])
    c.rect(27, 20, 34, 23, cha[2])
    c.hline(28, 33, 21, aka[2])
    c.rect(40, 21, 45, 24, soi[1])
    c.px(31, 22, con[1])
    c.px(57, 19, ink[0])  # burned-out taillight hole
    c.hline(13, 58, 25, ink[0])

    # --- Blown-Out Shredded Tires & Bare Rusted Steel Rims Sitting Low on Ground ---
    for wx in (17.0, 48.0):
        c.ellipse(wx, 24.5, 5.2, 4.2, ink[0])
        # Bare fire-rusted steel wheel hub sitting directly on shredded flat rubber!
        c.ellipse(wx, 24.0, 3.4, 3.2, stl[1])
        c.ellipse(wx, 24.0, 2.3, 2.1, cha[2])
        c.px(int(wx), 24, ink[0])
        c.px(int(wx) - 1, 23, stl[3])
        # Shredded flat tire rubber splayed on pavement at base
        c.hline(int(wx) - 5, int(wx) + 5, 27, kur[0])
        c.px(int(wx) - 4, 26, kur[1])
        c.px(int(wx) + 4, 26, kur[1])

    # --- Curling Dark Smoke Plumes (100% binary alpha opaque pixel clusters, y=1..14) ---
    # Main curling dark soot plume rising from charred engine bay (x=11..22, y=1..14)
    smoke_puffs_1 = [
        (13.0, 12.5, 2.2, 1.8, kur[1]),
        (12.5, 9.5, 2.6, 2.0, kur[2]),
        (14.5, 6.5, 3.0, 2.2, asp[2]),
        (17.5, 4.0, 3.2, 2.0, asp[3]),
        (20.5, 2.2, 2.2, 1.3, kur[4]),
    ]
    for sx, sy, rx, ry, col in smoke_puffs_1:
        c.ellipse(sx, sy, rx + 0.6, ry + 0.6, kur[0])
    for sx, sy, rx, ry, col in smoke_puffs_1:
        c.ellipse(sx, sy, rx, ry, col)
    c.px(16, 3, asp[4])
    c.px(19, 2, kur[5])

    # Secondary thin smoke wisp curling from gutted cabin roof (x=34..42, y=2..8)
    smoke_puffs_2 = [
        (35.0, 7.5, 1.6, 1.3, kur[1]),
        (36.5, 5.2, 2.0, 1.4, asp[2]),
        (39.0, 3.2, 2.2, 1.3, asp[3]),
    ]
    for sx, sy, rx, ry, col in smoke_puffs_2:
        c.ellipse(sx, sy, rx + 0.5, ry + 0.5, kur[0])
    for sx, sy, rx, ry, col in smoke_puffs_2:
        c.ellipse(sx, sy, rx, ry, col)
    c.px(39, 3, kur[4])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w03-veh-mil — 80x48px (5x3, Class A)
# 군용 6륜 작전 수송 트럭(두돈반풍) — Olive-drab canvas-topped military cargo
# truck parked as a street roadblock.
# ---------------------------------------------------------------------------
def make_veh_mil() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    mid = R["midori"]
    mos = R["moss"]
    fol = R["foliage"]
    strw = R["straw"]
    soi = R["soil"]
    gls = R["glass"]
    wht = R["white"]
    yel = R["yellow"]
    cha = R["cha"]
    red = R["red"]

    # Heavy grounded roadblock shadow under 6x6 military truck
    draw_ground_shadow(c, 4, 76, 40, half_h=5)
    c.ellipse(9.0, 36.5, 3.4, 3.0, kur[0])  # far front off-road tire peek

    # Dark high-clearance 6x6 undercarriage, chassis frame & saddle fuel tank
    c.rect(12, 34, 73, 38, kur[0])
    c.rect(32, 34, 41, 38, mid[1])  # cylindrical olive diesel tank under bed
    c.hline(33, 40, 35, mid[2])
    c.vline(35, 34, 38, kur[0])
    c.vline(38, 34, 38, kur[0])

    # --- Angular ROK Army K511 '두돈반' Olive-Drab Cab & Long Hood (x=3..31, y=9..37) ---
    # Vertical Slatted Brush-Guard Radiator Grille & Heavy Steel Bumper
    c.poly([(4, 24), (7, 21), (13, 25), (13, 35), (4, 32)], mid[1], border=ink[0])
    for gx in (6, 8, 10):
        c.vline(gx, 24, 31, kur[0])
    c.px(5, 25, yel[4])   # inset round military headlight L
    c.rect(10, 27, 11, 28, yel[5])  # inset round headlight R
    # Heavy flat olive steel front bumper with white ROK tactical stencil
    c.poly([(3, 31), (13, 35), (13, 37), (3, 33)], kur[1], border=ink[0])
    c.px(5, 33, wht[5])
    c.px(10, 35, wht[5])

    # Squared Long 3/4 Military Hood Top Plane with Woodland Camo Blotches
    hood_pts = [(5, 22), (16, 17), (22, 22), (12, 26)]
    c.poly(hood_pts, mid[3], border=ink[0])
    c.line(6, 22, 16, 18, mid[4])
    # Disruptive ROK woodland camo patches (black + brown + deep green)
    c.poly([(9, 21), (13, 19), (15, 21), (11, 23)], kur[1])
    c.poly([(14, 22), (18, 20), (20, 22), (16, 24)], soi[1])
    # Snorkel air intake cylinder on hood corner
    c.rect(19, 15, 20, 21, kur[1])
    c.px(19, 15, kur[3])

    # Flat Split 2-Pane Military Windshield
    ws_pts = [(16, 17), (19, 10), (25, 14), (22, 22)]
    shade_windshield(c, ws_pts, cracked=False)
    c.line(19, 19, 22, 12, mid[1])  # center split windshield frame bar!

    # Boxy Olive Steel Cab Roof + Round Roof Hatch
    c.poly([(19, 10), (29, 9), (32, 14), (25, 14)], mid[4], border=ink[0])
    c.ellipse(26.0, 11.5, 2.5, 1.3, mid[2])
    c.px(25, 11, mid[5])

    # Near-Side Cab Fender & Squared Military Door (x=12..31, y=14..35)
    c.poly([(12, 26), (22, 22), (25, 14), (31, 14), (31, 35), (12, 35)], mid[2], border=ink[0])
    # Camo blotches on fender & cab door
    c.rect(14, 27, 18, 30, fol[1])
    c.rect(24, 26, 28, 31, kur[1])
    c.rect(22, 30, 25, 33, soi[1])
    # Squared cab door window
    c.rect(23, 16, 29, 22, ink[0])
    c.rect(24, 17, 28, 21, gls[1])
    c.line(25, 18, 27, 18, gls[4])
    # White ROK military stencil emblem on cab door
    c.px(26, 25, wht[5])
    c.px(27, 25, wht[4])
    c.px(26, 26, cha[7])

    # --- High Arched Olive-Drab Canvas Troop Cargo Canopy (x=31..76, y=5..28) ---
    # 3/4 Arched Canvas Roof Top Plane (x=31..75, y=5..16)
    tarp_top = [(31, 10), (35, 6), (71, 5), (76, 11), (76, 16), (32, 16)]
    c.poly(tarp_top, mos[3], border=ink[0])
    c.hline(36, 70, 7, mos[4])
    c.hline(35, 72, 9, mid[4])

    # Near-Side Vertical Canvas Tarp Curtain (x=31..76, y=16..28)
    c.rect(31, 16, 76, 28, ink[0])
    c.rect(32, 16, 75, 27, mos[2])
    c.hline(32, 75, 16, mos[4])  # arched canvas shoulder highlight

    # 5 Structural Canvas Hoop Ribs casting 3/4 ridges across top & side!
    for hx in (39, 48, 57, 66):
        # Top arch rib line
        c.line(hx - 3, 6, hx, 16, mos[4])
        c.line(hx - 2, 6, hx + 1, 16, mid[1])
        # Vertical side rib & canvas sag shadow
        c.vline(hx, 16, 27, mos[3])
        c.vline(hx + 1, 17, 27, mid[1])
    # Khaki rope tie-down grommets & lashing cord along bottom edge of canvas (y=26..27)
    for gx in range(33, 75, 3):
        c.px(gx, 26, strw[4])
        c.px(gx + 1, 27, mid[0])

    # --- Ribbed Olive Steel Troop Cargo Bed Side Wall (x=31..76, y=28..35) ---
    c.rect(31, 28, 76, 35, ink[0])
    c.rect(32, 29, 75, 34, mid[2])
    c.hline(32, 75, 29, mid[3])
    c.hline(32, 75, 31, mid[1])
    # Camo patches & vertical wooden/steel troop bed stakes
    c.rect(42, 29, 47, 33, kur[1])
    c.rect(59, 30, 64, 34, soi[1])
    for sx in (36, 44, 52, 60, 68):
        c.vline(sx, 29, 34, mid[3])
    # White quarantine / operational roadblock banner tied to cargo side (x=47..58, y=20..24)
    c.rect(47, 20, 58, 24, wht[4])
    c.hline(48, 57, 21, red[3])  # red operational warning text line
    c.hline(49, 55, 23, ink[1])
    # Rear convoy taillight & olive mudflap
    c.rect(74, 32, 76, 34, red[3])
    c.rect(72, 35, 75, 39, kur[1])

    # --- 3-Axle 6-Wheel Heavy Military Off-Road Tires (Front + Tandem Dual Rear!) ---
    mil_rim = (mid[1], mid[2], mid[4])
    draw_wheel(c, 18.0, 38.5, r=5.6, rim_cols=mil_rim, knobby=True)
    draw_wheel(c, 51.0, 38.5, r=5.6, rim_cols=mil_rim, knobby=True)
    draw_wheel(c, 65.0, 38.5, r=5.6, rim_cols=mil_rim, knobby=True)

    return c


# ---------------------------------------------------------------------------
# 9. oz-w03-veh-van — 64x48px (4x3, Class A)
# 특수방역·방송 중계 흰색 승합차 — Weathered white utility van marked with
# biohazard hazard stripe and roof antenna.
# ---------------------------------------------------------------------------
def make_veh_van() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    cha = R["cha"]
    aka = R["aka"]
    blu = R["blue"]
    red = R["red"]
    soi = R["soil"]

    draw_ground_shadow(c, 5, 59, 39, half_h=5)
    c.ellipse(8.0, 35.5, 2.8, 2.4, kur[0])

    # --- 3/4 White Utility Van Front Nose & Windshield (x=4..24, y=10..37) ---
    c.poly([(4, 25), (8, 21), (15, 26), (15, 37), (4, 34)], wht[4], border=ink[0])
    c.rect(5, 27, 8, 30, kur[1])  # front grille
    c.hline(6, 8, 28, stl[4])
    c.rect(4, 25, 5, 27, wht[6])  # far headlight
    c.rect(10, 28, 13, 30, wht[6])  # near headlight
    c.px(13, 29, cha[7])
    c.rect(6, 32, 9, 33, wht[5])  # front plate

    # Short sloped 3/4 white van hood
    c.poly([(6, 22), (14, 18), (20, 23), (13, 27)], wht[5], border=ink[0])
    c.line(7, 22, 14, 19, wht[6])
    c.px(12, 23, cha[3])  # rust speck

    # 3/4 Windshield
    shade_windshield(c, [(14, 18), (19, 10), (25, 15), (20, 23)], cracked=False)

    # --- Broad 3/4 Van Roof Top Plane (x=19..56, y=9..16) ---
    roof_pts = [(19, 10), (51, 9), (57, 15), (25, 15)]
    c.poly(roof_pts, wht[5], border=ink[0])
    c.hline(21, 50, 10, wht[6])
    c.hline(26, 55, 14, cwh[3])

    # --- Near-Side Weathered White Panel Van Body (x=13..59, y=15..38) ---
    side_pts = [(13, 27), (20, 23), (25, 15), (57, 15), (59, 20), (59, 36), (14, 37)]
    c.poly(side_pts, wht[4], border=ink[0])
    c.hline(26, 56, 16, wht[5])
    c.hline(14, 58, 25, wht[5])
    c.hline(15, 58, 35, cwh[2])

    # Cab door side window (panel cargo rear is solid white steel!)
    c.poly([(20, 23), (24, 17), (30, 17), (30, 24)], gls[1], border=ink[0])
    c.line(24, 18, 28, 18, gls[4])
    c.rect(19, 22, 20, 24, kur[1])  # side mirror

    # Sliding panel van door seams & recessed track rail
    c.vline(31, 16, 35, cwh[1])
    c.vline(46, 16, 35, cwh[1])
    c.hline(46, 57, 24, kur[2])  # sliding door track

    # --- Diagonal Yellow-and-Black Biohazard Quarantine Hazard Stripe (y=28..31) ---
    for y in range(28, 32):
        for x in range(15, 58):
            is_yel = ((x + y) // 2) % 2 == 0
            c.px(x, y, cha[7] if is_yel else kur[1])
    c.hline(15, 57, 27, ink[0])
    c.hline(15, 57, 32, ink[0])

    # Orange/Black Biohazard Trefoil Placard on White Panel Side (x=34..42, y=18..25)
    c.rect(34, 18, 42, 25, aka[6])
    c.frame(34, 18, 42, 25, kur[1])
    # Pixel biohazard trefoil icon (3 dark rings around center)
    c.px(38, 20, kur[0])
    c.px(37, 20, kur[1])
    c.px(39, 20, kur[1])
    c.px(36, 22, kur[0])
    c.px(36, 23, kur[1])
    c.px(40, 22, kur[0])
    c.px(40, 23, kur[1])
    c.px(38, 22, aka[7])  # bright center core
    c.px(38, 23, kur[0])

    # Korean Emergency Broadcast / KDCA Quarantine Sign Panel (x=47..55, y=18..23)
    c.rect(47, 18, 55, 23, blu[3])
    c.hline(48, 54, 19, wht[6])
    c.hline(48, 52, 21, cha[7])
    c.px(54, 21, red[4])

    # Rear taillight & weathered road mud/rust streaks
    c.rect(57, 22, 58, 27, red[3])
    c.px(58, 23, red[5])
    for mx in (24, 31, 32, 42, 53, 54):
        c.px(mx, 34, soi[2])
        c.px(mx, 35, soi[1])
    c.vline(31, 33, 35, cha[3])

    # Grounded van wheels
    draw_wheel(c, 18.0, 37.5, r=5.0)
    draw_wheel(c, 48.0, 37.0, r=5.0)

    # --- Roof Broadcast Dish, PA Megaphone Horns, Amber Strobe & Tall Whip Antenna ---
    # Steel roof rack crossbars
    c.hline(23, 52, 12, stl[3])
    c.rect(24, 7, 29, 11, ink[0])
    # Twin PA Emergency Broadcast Megaphone Horns facing forward-left + Amber Beacon!
    c.rect(22, 7, 25, 10, stl[5])
    c.vline(22, 7, 10, kur[1])  # dark horn mouth
    c.rect(26, 5, 29, 8, cha[7])  # amber quarantine strobe beacon
    c.px(27, 6, aka[7])
    c.frame(26, 5, 29, 8, ink[0])

    # Tilted 3/4 Oval Broadcast Satellite Dish on Roof (cx=40, cy=7)
    c.rect(39, 9, 42, 12, stl[2])  # dish pedestal base
    c.ellipse(40.5, 6.8, 5.5, 3.5, ink[0])
    c.ellipse(40.5, 6.8, 4.5, 2.6, cwh[4])
    c.ellipse(39.8, 6.4, 3.0, 1.7, wht[6])
    # LNB feed-horn arm extending forward-left from dish center
    c.line(40, 7, 35, 4, stl[2])
    c.rect(34, 3, 35, 4, kur[1])

    # Tall Flexible Roof Radio Whip Antenna Mast (x=49..52, y=1..12)
    c.rect(49, 10, 51, 12, kur[1])  # antenna spring mount
    c.line(50, 10, 52, 2, stl[4])
    c.line(50, 9, 51, 3, ink[0])
    c.px(52, 1, red[4])             # red antenna tip cap

    return c


# ---------------------------------------------------------------------------
# 10. oz-w03-veh-skid — 64x32px (4x2, C, decal)
# 아스팔트 급정거 타이어 스키드마크(바닥) — Walkable dark asphalt streaked
# with curved black brake skid marks and shattered headlight.
# ---------------------------------------------------------------------------
def make_veh_skid() -> Canvas:
    c = Canvas(4, 2)  # 64x32, Class C walkable decal (flat, zero elevation shadow)
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    tar = R["tarmac"]
    lan = R["lane"]
    con = R["concrete"]
    gls = R["glass"]
    wht = R["white"]
    cha = R["cha"]
    aka = R["aka"]
    stl = R["steel"]
    mapl = R["maple"]

    # --- Organic Feathered Walkable Dark Asphalt Ground Patch (x=2..61, y=3..29) ---
    c.ellipse(21.0, 16.0, 19.0, 11.5, tar[1])
    c.ellipse(38.0, 16.5, 22.0, 12.0, tar[1])
    c.ellipse(31.0, 16.0, 25.0, 10.5, asp[2])
    c.ellipse(28.0, 15.5, 19.0, 8.0, tar[2])

    # Subtle asphalt aggregate pebble grit texture (strictly flat pavement tones)
    for y in range(5, 28):
        for x in range(4, 60):
            if c.get_alpha(x, y) == 255:
                h = (x * 17 + y * 31) % 29
                if h == 0:
                    c.px(x, y, asp[3])
                elif h == 7:
                    c.px(x, y, tar[0])
                elif h == 13:
                    c.px(x, y, asp[1])

    # Faded Painted White/Grey Korean Road Lane Dash on upper-left asphalt (x=7..23, y=6..8)
    c.rect(7, 6, 22, 8, lan[3])
    c.hline(8, 20, 7, con[4])
    for wx in (10, 14, 15, 19):
        c.px(wx, 6, asp[2])  # worn paint chips

    # Hairline branching asphalt crack
    c.line(25, 6, 30, 11, asp[0])
    c.line(30, 11, 35, 12, asp[0])

    # --- Twin Curved Panic-Brake Tire Skid Marks (fishtail S-arc across x=4..51) ---
    # Upper tire track & lower parallel tire track (~10px apart, converging slightly in slide)
    for step in range(0, 96):
        t = step / 95.0
        x_f = 4.0 + t * 45.0
        # Dramatic curved panic-swerve profile
        curve = 3.6 * math.sin(t * math.pi * 1.35) - 1.5 * t
        y1_f = 10.5 + curve
        y2_f = 20.8 + curve * 0.92

        xi = int(round(x_f))
        y1 = int(round(y1_f))
        y2 = int(round(y2_f))

        # ABS brake stutter near entry (t < 0.18), locking into heavy dark rubber smear toward stop
        if t < 0.16 and (step // 4) % 2 == 1:
            continue

        core_col = ink[0] if t > 0.28 else kur[1]
        edge_col = kur[0] if t > 0.45 else asp[0]

        # Track 1 (3px wide rubber tread with faint center groove)
        c.px(xi, y1 - 1, edge_col)
        c.px(xi, y1, asp[1] if (step % 3 == 0 and t < 0.7) else core_col)
        c.px(xi, y1 + 1, core_col)
        if t > 0.72:  # heavy sideways tire scrub broadening at violent stop!
            c.px(xi, y1 + 2, kur[0])

        # Track 2 (3px wide rubber tread)
        c.px(xi, y2 - 1, core_col)
        c.px(xi, y2, asp[1] if (step % 3 == 1 and t < 0.7) else core_col)
        c.px(xi, y2 + 1, edge_col)
        if t > 0.72:
            c.px(xi, y2 + 2, ink[0])

    # Dark oil/coolant & blood leak pool at impact stop (x=45..54, y=14..21)
    c.ellipse(49.0, 17.5, 4.2, 2.6, kur[0])
    c.ellipse(48.5, 17.5, 2.6, 1.5, ink[0])
    c.px(45, 15, mapl[2])
    c.px(46, 15, mapl[1])
    c.px(52, 20, mapl[2])

    # --- Shattered Headlight Assembly, Amber Lens & Sparkling Glass Shards (x=44..59, y=8..25) ---
    # Crushed chrome/silver headlight reflector bezel fragment (x=48..53, y=10..13)
    c.poly([(48, 11), (52, 10), (53, 12), (49, 13)], stl[3], border=ink[0])
    c.px(50, 11, stl[6])
    c.px(51, 11, wht[6])

    # Broken clear/cyan headlight glass shards scattered across impact zone
    glass_shards = [
        (46, 9, gls[5]),
        (47, 9, wht[6]),
        (54, 9, gls[6]),
        (55, 10, gls[4]),
        (52, 14, wht[6]),
        (53, 14, gls[5]),
        (56, 13, gls[6]),
        (57, 14, gls[4]),
        (50, 16, gls[5]),
        (54, 17, wht[6]),
        (55, 18, gls[5]),
        (47, 22, gls[6]),
        (48, 22, gls[4]),
        (53, 22, wht[5]),
        (57, 20, gls[5]),
    ]
    for gx, gy, gcol in glass_shards:
        c.px(gx, gy, gcol)

    # Cracked amber/orange turn-signal plastic chunks
    for ax, ay, acol in ((45, 12, cha[7]), (46, 12, aka[5]), (55, 15, cha[7]), (56, 16, aka[6]), (51, 21, cha[6])):
        c.px(ax, ay, acol)

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w03-veh-pol", 4, 3, "Class A", make_veh_pol),
    ("oz-w03-veh-amb", 4, 3, "Class A", make_veh_amb),
    ("oz-w03-veh-taxi", 4, 3, "Class A", make_veh_taxi),
    ("oz-w03-veh-truck", 4, 3, "Class A", make_veh_truck),
    ("oz-w03-veh-bus", 5, 3, "Class A", make_veh_bus),
    ("oz-w03-veh-suv", 4, 3, "Class A", make_veh_suv),
    ("oz-w03-veh-burn", 4, 2, "Class A", make_veh_burn),
    ("oz-w03-veh-mil", 5, 3, "Class A", make_veh_mil),
    ("oz-w03-veh-van", 4, 3, "Class A", make_veh_van),
    ("oz-w03-veh-skid", 4, 2, "Class C (decal)", make_veh_skid),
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
    cell_w, cell_h = 360, 290
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz03_barricade_shelter_vehicles - Batch oz03_b03 Korean Abandoned Vehicles (4x QA + 1x | occult-zombie.json)",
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
        stage_y = y0 + 12 + (212 - sp4.height) // 2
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

        short_id = item_id.replace("oz-w03-", "")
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
