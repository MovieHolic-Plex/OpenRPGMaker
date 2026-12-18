#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel-art generator for:
Japanese Rural Objects — J01 (j01_inaka_farm), Batch j01_b02
(일본 농기계·트랙터·경운기·이앙기·콤바인 바리에이션 10종)

100% locked to harness/object-gen-v2/palettes/fable-city.json, binary alpha,
zero #000000, crisp Form-Class A/C 3/4 orthographic perspective.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def box(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
    ) -> None:
        self.rect(x1, y1, x2, y2, fill)
        self.hline(x1, x2, y1, border)
        self.hline(x1, x2, y2, border)
        self.vline(x1, y1, y2, border)
        self.vline(x2, y1, y2, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx if rx > 0 else 0
                ny = (y - cy) / ry if ry > 0 else 0
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def shadow_band(self, x1: int, x2: int, y1: int, y2: int) -> None:
        """Grounded opaque 2-tone drop shadow offset slightly right-down."""
        k0 = P["kuro"][0]
        a1 = P["asphalt"][1]
        for y in range(y1, y2 + 1):
            inset = 1 if (y == y1 or y == y2) else 0
            for x in range(x1 + inset, x2 - inset + 1):
                is_edge = (x == x1 + inset or x == x2 - inset or y == y2)
                self.set(x, y, a1 if is_edge else k0)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


def draw_lug_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    r: int,
    rim_hi: tuple[int, int, int, int],
    rim_mid: tuple[int, int, int, int],
    hub_col: tuple[int, int, int, int],
    muddy: bool = False,
) -> None:
    """Draw chunky agricultural lug tire with toothed perimeter & deep rim."""
    k = P["kuro"]
    s = P["soil"]
    # Outer rubber circle
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= r * r + 1:
                # Top-left rubber sheen vs lower-right deep rubber shadow
                if y < cy - r // 2 and x <= cx + 1:
                    col = k[2]
                elif x < cx and y <= cy:
                    col = k[1]
                else:
                    col = k[0]
                cv.set(x, y, col)

    # Chunky outer agricultural tread lugs (8 cardinal/diagonal teeth)
    lugs = [
        (cx - r, cy - 2), (cx - r, cy + 1),
        (cx + r, cy - 2), (cx + r, cy + 1),
        (cx - 2, cy - r), (cx + 1, cy - r),
        (cx - 2, cy + r), (cx + 1, cy + r),
    ]
    if r >= 5:
        d = r - 1
        lugs += [
            (cx - d, cy - d + 1), (cx + d, cy - d + 1),
            (cx - d, cy + d - 1), (cx + d, cy + d - 1),
        ]
    for lx, ly in lugs:
        cv.set(lx, ly, k[1] if ly < cy else k[0])

    # Inner tread shading ring
    if r >= 5:
        for angle_pt in [
            (cx - r + 1, cy - 1), (cx - r + 1, cy + 1),
            (cx, cy - r + 1), (cx - 2, cy - r + 2), (cx + 2, cy - r + 2),
        ]:
            cv.set(angle_pt[0], angle_pt[1], k[2])

    # Wheel rim disc (compact crisp circular rim so rubber tire wall stays thick & beefy)
    rr_f = 2.3 if r >= 6 else (1.8 if r >= 5 else 1.5)
    rr_i = int(rr_f + 1)
    for y in range(cy - rr_i, cy + rr_i + 1):
        for x in range(cx - rr_i, cx + rr_i + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= rr_f * rr_f:
                cv.set(x, y, rim_hi if (x + y <= cx + cy) else rim_mid)

    # Center axle hub
    cv.set(cx, cy, hub_col)
    if r >= 6:
        cv.set(cx - 1, cy - 1, rim_hi)
        cv.set(cx + 1, cy + 1, rim_mid)

    # Mud splatters on lower tire tread if paddy tractor
    if muddy:
        for mx, my, mc in [
            (cx - r + 1, cy + r - 1, s[2]),
            (cx - 1, cy + r, s[3]),
            (cx, cy + r, s[2]),
            (cx + 1, cy + r - 1, s[3]),
            (cx + r - 1, cy + r - 2, s[2]),
        ]:
            cv.set(mx, my, mc)


# ==============================================================================
# 1. jp-j01-tractor-red-s (3x2 = 48x32, Form-Class A)
# Kubota-style vermilion-red compact Japanese paddy tractor facing right with
# dark ROPS rollbar, rear rotary tiller attachment, steering wheel, muddy tires.
# ==============================================================================
def gen_tractor_red_s() -> None:
    cv = Canvas(48, 32)
    red = P["red"]
    org = P["orange"]
    k = P["kuro"]
    st = P["steel"]
    cr = P["cream"]
    so = P["soil"]
    yl = P["yellow"]

    # Grounded drop shadow
    cv.shadow_band(2, 46, 28, 30)

    # --- 3-point hitch & Rear Rotary Tiller (x=2..14, y=17..27) ---
    # Steel upper/lower linkage arms connecting tractor rear to rotary tiller
    cv.line(10, 18, 15, 19, st[3])
    cv.line(10, 23, 15, 23, st[2])
    cv.set(12, 18, st[5])

    # Rotary tiller 3/4 top shield plane (y=17..21 = 5px tall crisp Class-A top!)
    cv.rect(2, 17, 11, 21, red[4])
    cv.hline(2, 11, 17, red[1])       # far top outline
    cv.hline(3, 10, 18, org[3])       # sunlit top highlight band
    cv.hline(3, 11, 21, red[5])       # 1px front lip highlight
    cv.vline(2, 17, 25, red[1])       # left edge
    cv.vline(11, 17, 24, red[1])      # right edge
    # PTO central gearbox dome on top of tiller
    cv.rect(6, 16, 9, 18, st[3])
    cv.hline(6, 9, 16, st[1])
    cv.set(7, 17, st[5])

    # Rotary tiller vertical side skirt & rear flap (y=22..25)
    cv.rect(2, 22, 11, 24, red[2])
    cv.hline(3, 10, 22, red[1])       # eave shadow under top lip
    cv.hline(3, 10, 23, red[3])
    # Curved steel rotary tine blades & churned paddy mud underneath (y=25..28)
    cv.rect(3, 25, 10, 27, k[0])
    for tx in (4, 6, 8, 10):
        cv.set(tx, 25, st[5])
        cv.set(tx - 1, 26, st[4])
        cv.set(tx, 27, so[2])
    cv.set(5, 27, so[3])
    cv.set(9, 27, so[3])

    # --- Far-side tire hints for 3/4 depth ---
    cv.rect(17, 16, 23, 18, k[0])
    cv.rect(37, 20, 42, 22, k[0])

    # --- ROPS Dark Rollbar (3/4 two-post U-frame, x=15..19, y=2..16) ---
    # Far post (x=18, slightly higher/darker)
    cv.vline(18, 2, 14, k[1])
    cv.vline(19, 3, 14, k[0])
    # Top crossbar (3/4 thickness)
    cv.rect(15, 2, 18, 3, k[2])
    cv.hline(15, 18, 2, k[0])
    cv.set(16, 3, k[4])
    # Near post (x=15..16, brighter)
    cv.vline(15, 3, 15, k[1])
    cv.vline(16, 3, 15, k[3])
    cv.vline(16, 5, 10, st[4])        # vertical metallic sheen
    # Amber turn-signal lamp mounted on ROPS post
    cv.rect(14, 9, 15, 10, org[4])
    cv.set(14, 9, yl[5])

    # --- Driver Cockpit: Seat, Floorboard & Steering Wheel (x=17..28) ---
    # Dark operator seat (3/4 cushion + backrest)
    cv.rect(18, 11, 20, 14, k[1])     # backrest
    cv.set(19, 11, k[3])
    cv.rect(18, 14, 23, 15, k[2])     # 3/4 seat cushion top
    cv.hline(19, 22, 14, k[3])
    # Floorboard & foot pedals between fender and hood
    cv.rect(24, 19, 29, 23, k[1])
    cv.hline(25, 28, 20, k[2])
    cv.set(27, 18, k[2])              # brake pedal

    # Steering column & 3/4 angled elliptical steering wheel
    cv.line(25, 12, 27, 17, k[2])
    cv.line(23, 10, 27, 12, k[1])     # wheel rim top
    cv.line(23, 11, 26, 13, k[3])     # wheel rim highlight
    cv.set(25, 11, st[4])             # center steering nut

    # --- Rear Fender (x=14..25, y=15..20 — 5px 3/4 Fender Top Plane!) ---
    cv.rect(14, 15, 24, 19, red[3])
    cv.hline(15, 24, 15, red[1])      # far back border
    cv.rect(15, 16, 23, 18, red[4])   # bright 3/4 fender top plane
    cv.hline(16, 22, 16, org[3])      # sun sheen
    cv.hline(15, 24, 19, red[5])      # 1px crisp front edge
    cv.vline(14, 16, 21, red[1])
    cv.vline(24, 16, 20, red[1])
    # Taillight on rear left of fender
    cv.set(14, 17, yl[4])
    cv.set(14, 18, red[5])

    # --- Engine Hood & Chassis (x=27..45, y=11..24 — Crisp Class-A 3/4 Box!) ---
    # 3/4 Hood Top Plane (y=11..16 = 6px tall parallel orthographic top!)
    cv.rect(27, 11, 44, 16, red[4])
    cv.hline(27, 43, 11, red[1])      # top/back outline
    cv.rect(28, 12, 42, 14, org[3])   # warm vermilion top plane highlight
    cv.hline(28, 43, 15, red[4])
    cv.hline(27, 44, 16, red[5])      # crisp 1px front-side hood brow highlight!
    # Hood recessed dark air louver & silver radiator cap
    cv.hline(30, 35, 13, red[1])
    cv.hline(30, 35, 14, red[2])
    cv.set(40, 12, st[5])
    cv.set(41, 12, st[3])

    # Vertical black exhaust muffler pipe rising through hood (x=36..37, y=4..13)
    cv.rect(36, 6, 37, 12, k[1])
    cv.vline(37, 6, 12, k[3])
    cv.vline(36, 4, 5, k[2])
    cv.set(35, 4, k[1])               # curved exhaust rain-tip facing back
    cv.set(36, 12, red[1])            # hood grommet

    # Vertical Front-Side Hood Panel (y=17..21)
    cv.rect(27, 17, 43, 21, red[3])
    cv.hline(28, 43, 17, red[2])      # 1px shadow right under hood lip
    # Iconic Kubota cream-white side decal stripe + blue accent dot
    cv.hline(29, 41, 18, cr[6])
    cv.hline(29, 40, 19, cr[4])
    cv.set(31, 18, P["blue"][3])
    cv.set(33, 18, P["blue"][3])
    # Dark exposed lower engine chassis & oil pan (y=21..24)
    cv.rect(26, 21, 43, 24, k[1])
    cv.hline(28, 35, 22, st[2])
    cv.set(30, 22, st[4])
    cv.set(33, 22, st[3])

    # Right-end Front Grille, Headlights & Front Counterweight Bumper (x=43..46)
    # Bright glowing front headlight at nose corner
    cv.rect(43, 14, 45, 16, yl[5])
    cv.set(44, 15, P["white"][6])
    cv.set(45, 14, st[3])
    # Charcoal front radiator grille mesh
    cv.rect(43, 17, 45, 21, k[1])
    cv.hline(43, 45, 18, st[4])
    cv.hline(43, 45, 20, st[4])
    # Heavy front cast-iron counterweight bumper
    cv.rect(44, 22, 46, 24, k[2])
    cv.set(45, 22, st[4])
    cv.set(46, 24, k[0])

    # --- Chunky Muddy Agricultural Lug Tires ---
    # Wheel-well dark arch cutouts
    cv.ellipse_fill(19, 23, 6.5, 6.2, k[0])
    cv.ellipse_fill(38, 25, 4.8, 4.5, k[0])
    # Large rear paddy wheel (r=6) & smaller front steer wheel (r=4)
    draw_lug_wheel(cv, 19, 23, 6, cr[6], org[4], red[3], muddy=True)
    draw_lug_wheel(cv, 38, 25, 4, cr[6], org[4], red[3], muddy=True)

    cv.save("jp-j01-tractor-red-s")


# ==============================================================================
# 2. jp-j01-tractor-blue-s (3x2 = 48x32, Form-Class A)
# Iseki-style cobalt-blue compact Japanese farm tractor facing left with white
# sun-canopy roof, vertical exhaust pipe, and deep-tread agricultural wheels.
# ==============================================================================
def gen_tractor_blue_s() -> None:
    cv = Canvas(48, 32)
    bl = P["blue"]
    nv = P["navy"]
    cw = P["coolwhite"]
    wh = P["white"]
    k = P["kuro"]
    st = P["steel"]
    yl = P["yellow"]
    org = P["orange"]

    # Grounded drop shadow
    cv.shadow_band(2, 46, 28, 30)

    # --- Far-side tire hints (3/4 depth) ---
    cv.rect(6, 20, 11, 22, k[0])
    cv.rect(25, 16, 31, 18, k[0])

    # --- White Sun-Canopy Roof (x=19..36, y=2..8 — Crisp 6px Class-A 3/4 Roof!) ---
    # Far canopy support struts (darker, offset inward for 3/4 depth)
    cv.vline(22, 8, 13, st[2])
    cv.vline(32, 8, 15, st[2])

    # 3/4 Fiberglass Canopy Top Plane (y=2..7 = 6px tall!)
    cv.rect(19, 2, 36, 7, cw[4])
    cv.hline(20, 35, 2, cw[1])        # far top border
    cv.vline(19, 3, 7, cw[1])
    cv.vline(36, 3, 7, cw[1])
    cv.rect(20, 3, 35, 6, cw[5])      # bright sunlit top plane
    # Molded structural drainage ribs across canopy top
    cv.hline(22, 33, 4, cw[3])
    cv.hline(22, 33, 6, cw[4])
    cv.hline(19, 36, 7, wh[6])        # crisp 1px front lip highlight
    cv.hline(20, 35, 8, cw[1])        # 1px underside eave shadow

    # Near canopy support struts (brighter steel pipes)
    cv.vline(20, 8, 17, st[4])
    cv.vline(21, 8, 17, k[1])
    cv.vline(34, 8, 16, st[4])
    cv.vline(35, 8, 16, k[1])
    # Amber work beacon on rear canopy strut
    cv.rect(35, 10, 36, 11, org[4])

    # --- Rear 3-Point Hydraulic Hitch & Compact Plow Frame (x=36..45, y=17..26) ---
    # Hydraulic lift housing (3/4 top box, y=17..21 = 5px)
    cv.rect(35, 17, 41, 21, bl[3])
    cv.hline(35, 41, 17, nv[1])
    cv.rect(36, 18, 40, 20, bl[4])
    cv.hline(35, 41, 21, bl[5])
    # Steel 3-point A-frame & cultivator drawbar behind tractor
    cv.line(41, 19, 45, 21, st[4])
    cv.line(40, 24, 45, 24, st[3])
    cv.vline(45, 19, 26, st[4])
    cv.vline(44, 20, 26, st[2])
    cv.set(43, 26, st[5])

    # --- Cockpit: Seat, Steering Wheel & Cobalt Rear Fender (x=19..35) ---
    # Dark operator bucket seat
    cv.rect(27, 11, 29, 14, k[1])     # backrest
    cv.set(28, 11, k[3])
    cv.rect(24, 14, 29, 15, k[2])     # 3/4 seat pan
    cv.hline(25, 28, 14, k[3])
    # Steering wheel facing right-up toward driver
    cv.line(20, 17, 22, 12, k[2])     # steering column
    cv.line(20, 10, 24, 12, k[1])     # wheel rim
    cv.line(21, 11, 24, 13, k[3])
    cv.set(22, 11, st[5])
    # Floorboard
    cv.rect(18, 19, 24, 23, k[1])
    cv.hline(19, 23, 20, k[2])

    # Cobalt-Blue Rear Fender (x=23..35, y=15..19 = 5px 3/4 Top Plane!)
    cv.rect(23, 15, 35, 19, bl[3])
    cv.hline(24, 34, 15, nv[1])
    cv.rect(24, 16, 34, 18, bl[4])
    cv.hline(25, 32, 16, bl[5])       # sunlit top sheen
    cv.hline(23, 35, 19, bl[5])       # crisp 1px front fender edge
    cv.vline(23, 16, 20, nv[1])
    cv.vline(35, 16, 21, nv[1])
    cv.set(35, 17, P["red"][4])       # rear taillight

    # --- Cobalt-Blue Engine Hood (x=3..20, y=11..24 — Crisp Class-A 3/4 Box!) ---
    # 3/4 Hood Top Plane (y=11..16 = 6px tall parallel orthographic top!)
    cv.rect(4, 11, 20, 16, bl[3])
    cv.hline(5, 20, 11, nv[1])
    cv.rect(5, 12, 19, 14, bl[4])
    cv.hline(5, 17, 12, bl[5])        # top-left bright specular sheen
    cv.hline(4, 20, 16, bl[5])        # crisp 1px front-side hood brow!
    # Hood recessed dark vent grille
    cv.hline(13, 18, 13, nv[1])
    cv.hline(13, 18, 14, bl[2])
    cv.set(7, 12, st[5])              # radiator cap

    # Vertical Steel Exhaust Muffler Pipe (x=10..11, y=4..12)
    cv.rect(10, 6, 11, 12, k[1])
    cv.vline(10, 6, 11, st[3])        # perforated heat shield highlight
    cv.vline(11, 4, 5, k[2])
    cv.set(12, 4, k[1])               # curved rain tip facing right/rear

    # Hood Side Panel (y=17..21)
    cv.rect(4, 17, 20, 21, bl[2])
    cv.hline(5, 19, 17, bl[1])        # 1px shadow under brow
    # Crisp white Iseki side stripe
    cv.hline(6, 19, 18, wh[6])
    cv.hline(7, 19, 19, cw[4])
    cv.set(15, 18, P["red"][4])       # small red badge accent
    # Lower dark engine chassis (y=21..24)
    cv.rect(4, 21, 21, 24, k[1])
    cv.hline(12, 19, 22, st[3])
    cv.set(15, 22, st[5])

    # Left-facing Front Nose: Headlight, White-Framed Grille & Front Weight
    cv.rect(3, 14, 5, 16, yl[5])
    cv.set(3, 15, wh[6])
    cv.rect(3, 17, 5, 21, cw[5])      # white Iseki nose bezel
    cv.vline(4, 18, 20, k[1])         # dark grille slit
    cv.rect(2, 22, 4, 24, k[2])       # front bumper weight
    cv.set(2, 22, st[4])

    # --- Deep-Tread Agricultural Wheels (White Iseki Rims!) ---
    cv.ellipse_fill(29, 23, 6.5, 6.2, k[0])
    cv.ellipse_fill(9, 25, 4.8, 4.5, k[0])
    draw_lug_wheel(cv, 29, 23, 6, wh[6], cw[4], bl[3], muddy=False)
    draw_lug_wheel(cv, 9, 25, 4, wh[6], cw[4], bl[3], muddy=False)

    cv.save("jp-j01-tractor-blue-s")


# ==============================================================================
# 3. jp-j01-tractor-rusty-s (3x2 = 48x32, Form-Class A)
# Abandoned rusted vintage orange-brown Japanese tractor with flat deflated tire
# half-swallowed by creeping green ivy and tall wild paddy weeds.
# ==============================================================================
def gen_tractor_rusty_s() -> None:
    cv = Canvas(48, 32)
    rt = P["rooftile"]
    br = P["brick"]
    wd = P["wood"]
    org = P["orange"]
    st = P["steel"]
    k = P["kuro"]
    ap = P["asphalt"]
    fl = P["foliage"]
    ms = P["moss"]
    yl = P["yellow"]
    wh = P["white"]

    # Damp ground shadow + mossy weed bed
    cv.shadow_band(2, 46, 27, 30)
    for wx in range(3, 45, 2):
        cv.set(wx, 28, fl[1] if wx % 4 == 1 else ms[1])

    # Background tall paddy weeds behind tractor (y=15..27)
    for bx, bh in [(3, 21), (5, 18), (7, 20), (24, 16), (43, 19), (45, 17)]:
        cv.vline(bx, bh, 27, fl[2])
        cv.set(bx, bh, ms[3])

    # Abandoned rusted drawbar & broken wooden crate at rear (x=3..10, y=20..27)
    cv.rect(4, 21, 9, 26, wd[2])
    cv.hline(4, 9, 21, wd[4])         # crate top plank
    cv.hline(4, 9, 23, wd[1])
    cv.line(9, 24, 13, 24, wd[2])     # rusted hitch bar

    # --- Vintage 1970s Tractor Body (settled lower on flat front tire!) ---
    # Rusted metal pan seat (x=14..19, y=12..16)
    cv.rect(14, 12, 16, 15, wd[2])
    cv.rect(14, 14, 19, 16, rt[3])
    cv.hline(15, 18, 14, rt[4])
    # Tilted old steering wheel & column (x=20..25, y=10..17)
    cv.line(22, 12, 24, 18, wd[2])
    cv.line(20, 10, 24, 12, wd[1])
    cv.line(20, 11, 23, 13, br[3])

    # 3/4 Rusted Rear Fender Top Plane (x=10..21, y=15..19 = 5px tall!)
    cv.rect(10, 15, 21, 19, rt[3])
    cv.hline(11, 20, 15, wd[1])
    cv.rect(11, 16, 20, 18, rt[4])
    # Mottled rust pits & mossy patches on fender top
    cv.set(13, 16, wd[2])
    cv.set(14, 17, br[2])
    cv.set(17, 16, rt[5])
    cv.set(18, 17, ms[3])
    cv.hline(11, 20, 19, org[3])      # faded orange front lip

    # --- 3/4 Rusted Vintage Hood (x=24..42, y=12..23 — settled 1px lower at nose!) ---
    # 3/4 Hood Top Plane (y=12..17 = 6px tall parallel orthographic top!)
    cv.rect(24, 12, 41, 17, rt[3])
    cv.hline(24, 40, 12, wd[1])
    cv.rect(25, 13, 40, 15, rt[4])
    # Sun-bleached orange streaks + flaking dark rust spots
    cv.hline(26, 31, 13, rt[5])
    cv.hline(35, 39, 14, org[3])
    for rx, ry, rc in [
        (28, 14, wd[2]), (29, 15, br[2]), (33, 13, wd[1]),
        (34, 14, wd[2]), (37, 15, br[2]), (39, 13, wd[2]),
    ]:
        cv.set(rx, ry, rc)
    cv.hline(24, 41, 17, rt[5])       # 1px front hood edge
    cv.set(31, 17, wd[2])             # rust chip on brow

    # Crooked rusted exhaust stack (x=33..34, y=6..13)
    cv.vline(33, 7, 13, wd[2])
    cv.vline(34, 8, 13, br[3])
    cv.set(32, 6, wd[1])
    cv.set(33, 6, rt[3])

    # Open missing-cover Engine Bay (x=24..40, y=18..24)
    cv.rect(24, 18, 41, 23, wd[1])
    cv.hline(25, 40, 18, rt[2])       # rusted upper hood apron
    # Exposed corroded engine cylinders, pipes & faded cream stripe remnant
    cv.hline(25, 29, 19, P["straw"][4])
    cv.rect(30, 19, 36, 22, k[1])
    for cx_p in (31, 33, 35):
        cv.vline(cx_p, 19, 22, st[2])
        cv.set(cx_p, 20, wd[3])
    cv.rect(37, 19, 41, 22, rt[2])

    # Vintage bug-eye headlights at front nose (dull cracked glass)
    cv.rect(41, 14, 43, 16, wd[2])
    cv.set(42, 15, P["glass"][3])
    cv.set(43, 15, P["glass"][5])
    cv.rect(41, 18, 43, 22, wd[1])    # rusted front radiator grille
    cv.hline(41, 42, 19, rt[3])
    cv.hline(41, 42, 21, st[2])

    # --- Weathered Rear Tire (flattened bottom) & Deflated Front Tire ---
    # Rear tire (x=10..22, y=18..29): sun-faded asphalt rubber + squashed base
    cv.ellipse_fill(16, 23, 6.0, 5.5, ap[1])
    cv.ellipse_fill(16, 23, 5.0, 4.5, ap[2])
    cv.rect(10, 27, 22, 29, ap[1])    # flat deflated pancake bottom bulge!
    cv.hline(11, 21, 27, ap[2])
    cv.ellipse_fill(16, 24, 3.0, 2.8, wd[3])  # rusted rim
    cv.set(16, 24, wd[1])
    cv.set(15, 23, rt[4])

    # Deflated sunken front tire (x=33..43, y=23..29 — visibly collapsed flat rubber fold!)
    cv.rect(33, 27, 43, 29, ap[0])    # wide flattened pancake rubber fold on ground
    cv.hline(34, 42, 27, ap[2])
    cv.ellipse_fill(38, 25.5, 4.2, 2.6, ap[1])
    cv.hline(35, 41, 24, ap[2])
    cv.rect(36, 25, 40, 27, wd[3])    # sunken rusty steel wheel rim
    cv.hline(37, 39, 25, rt[4])
    cv.set(38, 26, wd[1])

    # --- Creeping Green Ivy Vines & Organic Curved Wild Paddy Weeds ---
    # Ivy leaf clusters creeping up over rear tire -> fender -> hood -> exhaust
    ivy_pixels = [
        (11, 28, fl[2]), (12, 27, fl[3]), (11, 26, fl[4]), (12, 25, fl[4]),
        (13, 24, fl[3]), (14, 22, fl[4]), (13, 21, fl[5]), (13, 20, fl[2]),
        (15, 19, fl[4]), (16, 18, fl[5]), (15, 18, fl[3]), (17, 17, fl[3]),
        (18, 17, fl[5]), (19, 18, fl[4]), (20, 19, fl[2]),
        # Second vine with 2-3px ivy leaves climbing engine bay onto hood top
        (26, 27, fl[2]), (27, 26, fl[3]), (28, 25, fl[4]), (27, 23, fl[4]),
        (28, 22, fl[5]), (29, 21, fl[3]), (29, 20, fl[4]), (30, 18, fl[5]),
        (31, 17, fl[3]), (31, 16, fl[4]), (32, 15, fl[5]), (33, 15, fl[6]),
        (33, 14, fl[3]), (34, 15, fl[4]), (35, 16, fl[3]), (32, 13, ms[4]),
    ]
    for ix, iy, ic in ivy_pixels:
        cv.set(ix, iy, ic)

    # Organic curved wild paddy grass tufts (leaning left/right, leaving flat tire visible!)
    curved_weeds = [
        [(6, 29, fl[1]), (6, 27, fl[3]), (5, 25, fl[4]), (4, 24, ms[4])],
        [(8, 29, fl[1]), (8, 27, ms[3]), (9, 25, ms[4]), (10, 24, yl[4])],
        [(22, 29, fl[1]), (22, 27, fl[3]), (21, 25, fl[4]), (20, 23, fl[5])],
        [(24, 29, fl[1]), (24, 26, fl[3]), (25, 23, fl[4]), (26, 21, fl[5]), (26, 20, yl[4])],
        [(31, 29, fl[1]), (31, 27, ms[3]), (32, 25, fl[4]), (33, 24, ms[4])],
        [(35, 29, fl[1]), (35, 28, fl[3]), (34, 26, fl[4])],
        [(41, 29, fl[1]), (42, 27, fl[3]), (43, 24, fl[4]), (44, 22, fl[5]), (44, 21, wh[5])],
        [(44, 29, fl[1]), (45, 27, ms[3]), (46, 25, ms[4])],
    ]
    for tuft in curved_weeds:
        for i in range(len(tuft) - 1):
            x0, y0, c0 = tuft[i]
            x1, y1, c1 = tuft[i + 1]
            cv.line(x0, y0, x1, y1, c0)
            cv.set(x1, y1, c1)

    cv.save("jp-j01-tractor-rusty-s")


# ==============================================================================
# 4. jp-j01-tractor-front-n (2x3 = 32x48, Form-Class A)
# Vermilion-red compact Japanese farm tractor parked facing down showing sloped
# 3/4 hood top, twin round headlights, grille, seat, steering wheel, rear tiller.
# ==============================================================================
def gen_tractor_front_n() -> None:
    cv = Canvas(32, 48)
    red = P["red"]
    org = P["orange"]
    k = P["kuro"]
    st = P["steel"]
    cr = P["cream"]
    yl = P["yellow"]
    wh = P["white"]
    so = P["soil"]
    gl = P["glass"]

    # Grounded drop shadow at bottom (y=43..46) & under rear tires (y=30..32)
    cv.shadow_band(4, 28, 43, 46)
    cv.shadow_band(4, 28, 30, 32)
    # Dark chassis under-shadow bridging rear and front axles
    cv.rect(8, 31, 23, 38, k[0])
    cv.vline(9, 31, 37, k[2])
    cv.vline(22, 31, 37, k[1])

    # --- 1. Rear Rotary Tiller Attachment peeking out behind (x=3..28, y=4..13) ---
    # Wide orange-red rotary tiller 3/4 top shield (visible on both left & right!)
    cv.rect(3, 5, 28, 10, red[3])
    cv.hline(4, 27, 5, red[1])
    cv.rect(4, 6, 27, 9, red[4])
    cv.hline(5, 26, 6, org[3])        # sunlit 3/4 top plane
    cv.hline(3, 28, 10, red[5])       # 1px front lip
    cv.rect(3, 11, 7, 14, red[2])     # left wing skirt
    cv.rect(24, 11, 28, 14, red[2])   # right wing skirt
    # Steel tines peeking under left/right tiller wings
    cv.set(4, 15, st[4])
    cv.set(6, 15, st[5])
    cv.set(25, 15, st[5])
    cv.set(27, 15, st[4])

    # --- 2. Tall Dark ROPS Safety Rollbar (x=7..24, y=2..19) ---
    # Top horizontal bar (y=2..4)
    cv.rect(8, 2, 23, 4, k[2])
    cv.hline(8, 23, 2, k[0])
    cv.hline(9, 22, 3, k[4])          # metallic top highlight
    # Left & Right vertical uprights
    cv.rect(7, 3, 9, 18, k[1])
    cv.vline(8, 4, 17, k[3])
    cv.rect(22, 3, 24, 18, k[1])
    cv.vline(23, 4, 17, k[2])
    # Amber turn-signal lamps on outer ROPS ears
    cv.rect(5, 11, 6, 12, org[4])
    cv.set(5, 11, yl[5])
    cv.rect(25, 11, 26, 12, org[4])
    cv.set(25, 11, yl[5])

    # --- 3. Driver Seat, Rear Fenders & Wide Rear Lug Tires (y=9..31) ---
    # Contoured dark operator seat in center (x=11..20, y=9..17)
    cv.rect(11, 9, 20, 14, k[1])      # seat backrest
    cv.rect(12, 10, 19, 13, k[2])
    cv.hline(13, 18, 10, k[3])
    cv.rect(11, 14, 20, 17, k[2])     # 3/4 seat cushion pan
    cv.hline(12, 19, 15, k[3])

    # Wide Chunky Rear Paddy Tires flanking fenders (left x=3..8, right x=23..28, y=18..31)
    for tx1, tx2 in [(3, 8), (23, 28)]:
        cv.rect(tx1, 19, tx2, 30, k[0])
        cv.rect(tx1 + 1, 18, tx2 - 1, 31, k[1])
        # Horizontal chevron tractor tread lugs across tire face!
        for ly in range(19, 31, 2):
            cv.hline(tx1, tx2, ly, k[2] if ly < 26 else k[1])
            cv.set(tx1, ly + 1, k[0])
            cv.set(tx2, ly + 1, k[0])
        # Mud flecks on lower rear treads
        cv.set(tx1 + 1, 29, so[2])
        cv.set(tx2 - 1, 30, so[3])

    # Left & Right Vermilion Rear Fenders (6px 3/4 top planes! y=14..21)
    for fx1, fx2 in [(5, 10), (21, 26)]:
        cv.rect(fx1, 14, fx2, 20, red[3])
        cv.hline(fx1, fx2, 14, red[1])
        cv.rect(fx1 + 1, 15, fx2 - 1, 19, red[4])
        cv.hline(fx1 + 1, fx2 - 1, 15, org[3])
        cv.hline(fx1, fx2, 20, red[5])  # crisp front fender brow
        cv.hline(fx1, fx2, 21, red[2])  # front fender thickness lip

    # --- 4. Steering Wheel & Dashboard Console (x=11..20, y=16..21) ---
    cv.rect(11, 18, 20, 21, k[1])     # dashboard cowling
    cv.set(13, 19, gl[5])             # gauge dial
    cv.set(18, 19, red[4])            # indicator lamp
    # Oval steering wheel viewed in 3/4
    cv.hline(13, 18, 16, k[3])
    cv.hline(12, 19, 17, k[2])
    cv.hline(13, 18, 18, k[3])
    cv.set(12, 17, k[4])
    cv.set(15, 17, st[4])             # wheel hub

    # Vertical Black Exhaust Pipe on left side of hood (x=8..9, y=13..25)
    cv.rect(8, 15, 9, 25, k[1])
    cv.vline(8, 16, 23, k[3])
    cv.vline(9, 13, 15, k[2])
    cv.set(8, 13, k[1])

    # --- 5. Sloped 3/4 Engine Hood Top (x=10..21, y=21..33 — 13px Deep Class-A Top!) ---
    # Strictly parallel vertical outer walls x=10 and x=21 (ZERO trapezoid!)
    cv.rect(10, 21, 21, 33, red[4])
    cv.vline(10, 21, 33, red[2])
    cv.vline(21, 21, 33, red[1])
    # Sculpted center hood ridge & warm left-top sun illumination
    cv.rect(11, 22, 16, 31, org[3])
    cv.vline(15, 22, 32, red[5])      # center raised hood crease highlight
    cv.vline(16, 22, 32, red[3])
    # Dark engine hood louver vents & silver radiator cap
    cv.hline(12, 14, 24, red[1])
    cv.hline(17, 19, 24, red[1])
    cv.hline(12, 14, 26, red[1])
    cv.hline(17, 19, 26, red[1])
    cv.rect(15, 29, 16, 30, st[5])    # radiator cap
    # Crisp 1px front hood brow at y=33
    cv.hline(10, 21, 33, red[5])
    cv.hline(11, 18, 32, org[4])

    # --- 6. Front Steer Tires, Axle, Nose Grille & Twin Round Headlights (y=32..44) ---
    # Front axle beam behind bumper
    cv.rect(8, 38, 23, 40, k[1])
    cv.hline(9, 22, 38, st[2])

    # Front Steer Lug Tires (left x=5..8, right x=23..26, y=32..43)
    for sx1, sx2 in [(5, 8), (23, 26)]:
        cv.rect(sx1, 33, sx2, 42, k[0])
        cv.rect(sx1 + 1, 32, sx2 - 1, 43, k[1])
        for ly in range(33, 43, 2):
            cv.hline(sx1, sx2, ly, k[2] if ly < 39 else k[1])
        cv.set(sx1 + 1, 42, so[2])

    # Front Vertical Nose Grille & Headlight Housing (x=10..21, y=34..41)
    cv.rect(10, 34, 21, 41, red[3])
    cv.hline(10, 21, 34, red[2])      # eave shadow below brow
    # Cream nose accent band
    cv.hline(10, 21, 35, cr[5])
    # Dark radiator grille mesh in center (x=12..19, y=36..40)
    cv.rect(12, 36, 19, 40, k[1])
    cv.hline(13, 18, 37, st[4])
    cv.hline(13, 18, 39, st[3])
    cv.rect(15, 36, 16, 37, wh[6])    # Kubota front emblem

    # Twin Round Glowing Headlights projecting slightly at hood corners!
    for hx in (9, 20):
        cv.rect(hx, 35, hx + 2, 37, st[3])
        cv.rect(hx, 35, hx + 1, 36, yl[5])
        cv.set(hx + 1, 36, wh[6])

    # Heavy Front Steel Bumper / Weight Block (x=9..22, y=41..43)
    cv.rect(9, 41, 22, 43, k[2])
    cv.hline(10, 21, 41, st[4])
    cv.hline(9, 22, 43, k[0])

    cv.save("jp-j01-tractor-front-n")


# ==============================================================================
# 5. jp-j01-tiller-walk-red (2x2 = 32x32, Form-Class C)
# Classic Japanese walk-behind vermilion hand-cultivator tiller (kouunki 耕運機)
# with twin long angled handlebars, boxy engine hood, and steel rotary blades.
# ==============================================================================
def gen_tiller_walk_red() -> None:
    cv = Canvas(32, 32)
    red = P["red"]
    org = P["orange"]
    cr = P["cream"]
    st = P["steel"]
    k = P["kuro"]
    so = P["soil"]
    yl = P["yellow"]
    wh = P["white"]

    # Grounded drop shadow (y=26..29)
    cv.shadow_band(4, 29, 26, 29)

    # --- Twin Long Angled Handlebars (Form-Class C 3/4 depth offset, x=2..16) ---
    # Far handlebar (higher & darker steel[2..3])
    cv.line(4, 5, 15, 13, st[2])
    cv.line(4, 6, 15, 14, st[1])
    cv.rect(2, 4, 4, 5, k[1])         # far rubber handgrip
    cv.set(3, 6, red[3])              # clutch squeeze lever

    # Near handlebar (lower & brighter steel[4..5])
    cv.line(3, 9, 15, 16, st[5])
    cv.line(3, 10, 15, 17, st[3])
    cv.rect(1, 8, 3, 9, k[2])         # near rubber handgrip
    cv.set(1, 8, k[3])
    cv.set(2, 10, red[4])             # red safety clutch lever

    # Handlebar crossbar & gear-shift lever console (x=8..13, y=9..15)
    cv.line(9, 9, 8, 12, st[3])       # crossbar between handles
    cv.rect(8, 10, 10, 12, red[3])    # red shift quadrant plate
    cv.line(11, 9, 13, 14, st[4])     # upright gear-shift stick
    cv.set(11, 8, k[1])               # black shift knob

    # --- Boxy Vermilion Engine Housing (x=14..27, y=9..21) ---
    # Silver cylindrical air-cleaner & black exhaust on top rear of engine
    cv.rect(15, 7, 17, 10, st[4])
    cv.hline(15, 17, 7, st[6])
    cv.vline(17, 7, 10, st[2])
    cv.rect(21, 7, 22, 9, k[2])       # compact muffler cap

    # 3/4 Engine Hood Top Plane (x=15..27, y=10..14 = 5px tall crisp top!)
    cv.rect(15, 10, 27, 14, red[4])
    cv.hline(15, 26, 10, red[1])
    cv.rect(16, 11, 26, 13, org[3])
    cv.hline(15, 27, 14, red[5])      # 1px front brow
    cv.set(19, 11, k[1])              # black fuel tank cap
    cv.set(20, 11, st[4])

    # Engine Side Cowling & Cream V-Belt Pulley Cover (y=15..20)
    cv.rect(14, 15, 27, 20, red[3])
    cv.hline(15, 26, 15, red[2])
    # Classic cream-white belt shield & horizontal stripe
    cv.rect(15, 16, 22, 19, cr[5])
    cv.hline(15, 22, 16, wh[6])
    cv.hline(16, 21, 19, cr[3])
    cv.set(17, 17, red[3])
    cv.set(20, 18, st[3])
    # Front headlight & tubular steel bumper hoop (x=27..29)
    cv.rect(27, 12, 28, 14, yl[5])
    cv.set(28, 13, wh[6])
    cv.vline(27, 15, 20, k[1])        # front grille
    cv.hline(27, 28, 17, st[4])
    cv.rect(28, 18, 30, 21, st[4])    # front guard loop
    cv.set(29, 19, k[0])

    # --- Rotary Tine Mudguard, Steel Blades & Drive Wheel (y=18..28) ---
    # Rear depth-control skid bar
    cv.line(9, 18, 7, 26, st[2])
    cv.hline(6, 8, 26, st[3])

    # Vermilion rotary-tine fender shield (x=9..18, y=18..20)
    cv.rect(9, 18, 18, 20, red[3])
    cv.hline(10, 17, 18, red[4])
    cv.hline(9, 17, 20, red[5])

    # Open Pinwheel of Curved Steel Rotary Tine Blades (x=9..17, y=20..27 — open frame, not a tire!)
    cv.rect(12, 23, 14, 24, st[2])    # central rotary shaft axle
    # 4 curved C-shaped cultivator blades with dark steel edge + gleaming silver bevel
    blade_curves = [
        # top-left curved blade
        [(12, 23, st[4]), (11, 21, st[5]), (13, 21, st[6]), (14, 21, st[2])],
        # top-right curved blade
        [(14, 23, st[4]), (16, 22, st[6]), (16, 24, st[5]), (15, 24, st[1])],
        # bottom-right curved blade
        [(14, 24, st[4]), (15, 26, st[5]), (13, 27, st[6]), (12, 27, st[1])],
        # bottom-left curved blade
        [(12, 24, st[4]), (10, 25, st[6]), (10, 23, st[5]), (10, 22, st[1])],
    ]
    for curve in blade_curves:
        for bx, by, bc in curve:
            cv.set(bx, by, bc)
    cv.set(13, 23, st[6])             # center hub glint
    # Churned soil clods under rotary tines
    cv.set(9, 26, so[2])
    cv.set(11, 27, so[3])
    cv.set(15, 27, so[2])

    # Compact Agricultural Lug Drive Wheel at front-center (cx=22, cy=23, r=4)
    draw_lug_wheel(cv, 22, 23, 4, cr[6], cr[4], red[3], muddy=True)

    cv.save("jp-j01-tiller-walk-red")


# ==============================================================================
# 6. jp-j01-tiller-trailer-s (4x2 = 64x32, Form-Class A)
# Nostalgic rural Japanese walk-behind cultivator hitched to a weathered wooden
# flatbed cargo cart piled high with brown woven rice sacks.
# ==============================================================================
def gen_tiller_trailer_s() -> None:
    cv = Canvas(64, 32)
    red = P["red"]
    org = P["orange"]
    cr = P["cream"]
    st = P["steel"]
    k = P["kuro"]
    wd = P["wood"]
    cd = P["cedar"]
    sw = P["straw"]
    bl = P["blue"]
    yl = P["yellow"]
    wh = P["white"]

    # Continuous grounded drop shadow across trailer + cultivator
    cv.shadow_band(3, 61, 28, 30)

    # ==========================================================================
    # LEFT HALF (x=3..33): Weathered Wooden Cargo Cart Piled with Woven Rice Sacks
    # ==========================================================================
    def draw_rice_sack(x1: int, y1: int, x2: int, y2: int, hi_tint: bool = True) -> None:
        """Plump 3/4 woven straw/burlap rice sack (俵/米袋) with 5px top & rope bands."""
        base = sw if hi_tint else cd
        cv.rect(x1, y1, x2, y2, base[3])
        # Rounded sack corners
        cv.hline(x1 + 1, x2 - 1, y1, wd[1])
        cv.hline(x1 + 1, x2 - 1, y2, wd[1])
        cv.vline(x1, y1 + 1, y2 - 1, wd[1])
        cv.vline(x2, y1 + 1, y2 - 1, wd[1])
        # Crisp 3/4 Top Plane of sack (4-5px tall!)
        cv.rect(x1 + 1, y1 + 1, x2 - 1, y1 + 3, base[4])
        cv.hline(x1 + 2, x2 - 2, y1 + 1, base[5])
        cv.hline(x1 + 1, x2 - 1, y1 + 3, base[5])  # front upper bulge highlight
        # Front vertical belly shading
        cv.rect(x1 + 1, y1 + 4, x2 - 1, y2 - 1, base[2])
        cv.hline(x1 + 1, x2 - 1, y1 + 4, base[3])
        # Woven straw/hemp binding bands (3 vertical rope ties around sack)
        for bx in (x1 + 3, (x1 + x2) // 2, x2 - 3):
            cv.vline(bx, y1 + 1, y2 - 1, wd[2])
            cv.set(bx, y1 + 2, wd[3])

    # Back/Lower layer of rice sacks sitting inside wooden cart bed
    draw_rice_sack(5, 9, 17, 16, hi_tint=False)
    draw_rice_sack(18, 9, 30, 16, hi_tint=True)
    # Upper stacked rice sacks (piled high with rich 3/4 silhouette!)
    draw_rice_sack(7, 4, 19, 11, hi_tint=True)
    draw_rice_sack(18, 5, 29, 12, hi_tint=False)

    # Taut vertical/saddle hemp & blue hold-down straps over the piled rice sacks
    for rx in (12, 23):
        cv.vline(rx, 5, 15, bl[3])
        cv.set(rx, 5, bl[5])
        cv.set(rx, 6, bl[4])

    # --- Weathered Wooden Cargo Trailer Box (x=3..32, y=15..24 — Form-Class A) ---
    # 3/4 Wooden Side-Rail Top Rim & Front/Rear End-Board Tops (y=15..17)
    cv.rect(3, 15, 32, 17, cd[4])
    cv.hline(3, 32, 15, wd[1])
    cv.hline(4, 31, 16, cd[5])        # sunlit wooden rail top
    cv.hline(3, 32, 17, cd[5])        # 1px crisp front edge
    # Slatted Weathered Cedar Side Planks (y=18..24)
    cv.rect(3, 18, 32, 24, wd[3])
    cv.hline(4, 31, 18, wd[2])        # shadow under rail lip
    cv.hline(4, 31, 19, cd[3])        # upper plank
    cv.hline(4, 31, 21, wd[1])        # dark plank seam gap!
    cv.hline(4, 31, 22, cd[2])        # lower plank
    cv.hline(3, 32, 24, wd[1])        # bottom bed frame
    cv.vline(3, 15, 24, wd[1])
    cv.vline(32, 15, 24, wd[1])
    # Vertical iron stake brackets & corner hardware + rear orange reflector
    for sx in (5, 17, 30):
        cv.vline(sx, 16, 24, st[2])
        cv.set(sx, 17, st[4])
        cv.set(sx, 22, st[4])
    cv.rect(3, 22, 4, 23, org[4])     # rear corner reflector

    # Trailer Under-Axle & Pneumatic Tire (cx=17, cy=25, r=4)
    cv.rect(11, 24, 24, 25, k[1])
    draw_lug_wheel(cv, 17, 25, 4, st[5], st[3], wd[3], muddy=False)

    # ==========================================================================
    # HITCH & DRIVER BENCH SEAT (x=32..46)
    # ==========================================================================
    # Heavy steel hitch tongue coupling trailer to walk-behind cultivator
    cv.rect(32, 21, 46, 23, st[2])
    cv.hline(32, 45, 21, st[4])
    cv.vline(39, 18, 23, st[3])       # seat support post

    # Farmer's Wooden Hitch Bench Seat (3/4 top cushion, x=34..40, y=14..18)
    cv.rect(34, 14, 40, 17, cd[4])    # 4px 3/4 wooden seat plank top!
    cv.hline(34, 40, 14, wd[1])
    cv.hline(35, 39, 15, cd[5])
    cv.hline(34, 40, 17, cd[5])
    cv.hline(34, 40, 18, wd[2])       # 1px front plank thickness

    # ==========================================================================
    # RIGHT HALF (x=36..61): Walk-Behind Vermilion Cultivator Unit
    # ==========================================================================
    # Twin long handlebars reaching back over the hitch seat
    cv.line(37, 7, 48, 14, st[2])     # far handlebar
    cv.rect(36, 6, 38, 7, k[1])
    cv.line(36, 10, 48, 17, st[5])    # near handlebar
    cv.line(36, 11, 48, 18, st[3])
    cv.rect(35, 9, 37, 10, k[2])
    cv.set(36, 11, red[4])            # red clutch lever
    cv.line(43, 9, 44, 15, st[4])     # gearshift stick
    cv.set(43, 8, k[1])

    # Engine Air Cleaner & Vertical Exhaust Pipe (y=7..11)
    cv.rect(48, 8, 50, 11, st[4])
    cv.hline(48, 50, 8, st[6])
    cv.rect(54, 6, 55, 11, k[1])
    cv.vline(55, 7, 10, k[3])
    cv.set(53, 6, k[2])

    # 3/4 Cultivator Engine Hood Top (x=47..59, y=11..15 = 5px tall Class-A top!)
    cv.rect(47, 11, 59, 15, red[4])
    cv.hline(47, 58, 11, red[1])
    cv.rect(48, 12, 58, 14, org[3])
    cv.hline(47, 59, 15, red[5])      # crisp 1px front brow
    cv.set(51, 12, k[1])              # fuel cap

    # Cultivator Engine Side, Cream Belt Cover & Headlight (y=16..22)
    cv.rect(46, 16, 59, 21, red[3])
    cv.hline(47, 58, 16, red[2])
    cv.rect(47, 17, 55, 19, cr[5])
    cv.hline(47, 55, 17, wh[6])
    cv.rect(59, 13, 60, 15, yl[5])    # front headlamp
    cv.set(60, 14, wh[6])
    cv.vline(59, 16, 21, k[1])
    cv.hline(59, 60, 18, st[4])
    cv.rect(60, 19, 61, 22, st[4])    # front bumper guard

    # Cultivator Mudguard & Chunky Drive Lug Tire (cx=52, cy=24, r=5)
    cv.hline(48, 56, 19, red[4])
    draw_lug_wheel(cv, 52, 24, 5, cr[6], cr[4], red[3], muddy=True)

    cv.save("jp-j01-tiller-trailer-s")


# ==============================================================================
# 7. jp-j01-rice-transplanter (3x2 = 48x32, Form-Class A)
# Crisp white-and-emerald Japanese 4-row riding paddy rice transplanter (taueki)
# loaded with slanted lush green seedling tray mats at the rear.
# ==============================================================================
def gen_rice_transplanter() -> None:
    cv = Canvas(48, 32)
    cw = P["coolwhite"]
    wh = P["white"]
    gr = P["green"]
    fl = P["foliage"]
    tl = P["teal"]
    st = P["steel"]
    k = P["kuro"]
    red = P["red"]
    org = P["orange"]
    yl = P["yellow"]
    so = P["soil"]

    # Grounded drop shadow
    cv.shadow_band(2, 46, 28, 30)

    # --- 1. Rear Paddy Floats (フロート) & Planting Claws (x=2..17, y=21..27) ---
    # Bright red/orange paddy leveling ski-floats gliding at ground level
    cv.rect(2, 25, 15, 27, red[3])
    cv.hline(3, 14, 25, org[4])       # 3/4 top of red leveling float
    cv.set(15, 24, org[4])            # upturned ski tip
    cv.hline(2, 14, 27, red[1])
    # Mechanical silver planting claw linkages (植付爪) behind tray rack
    for px in (4, 8, 12):
        cv.vline(px, 21, 25, st[4])
        cv.set(px - 1, 24, st[6])
        cv.set(px, 22, k[2])

    # --- 2. Slanted 4-Row Lush Green Seedling Mat Rack (苗載せ台, x=2..20, y=4..21) ---
    # Aluminum slanted rack frame with 3/4 depth (sloping from top-left y=4 to bottom-left/mid y=20)
    # Draw 4 stepped 3/4 rows of lush emerald rice-seedling mats (苗マット)!
    # Because we view from 3/4 side-right, the slanted rack tilts up-left (x=3..12, y=4)
    # down to the planting claws (x=5..17, y=20), showing wide lush green mat faces!
    cv.rect(3, 4, 15, 9, fl[4])       # upper mat section
    cv.rect(4, 10, 17, 15, fl[5])     # mid mat section
    cv.rect(5, 16, 18, 20, fl[4])     # lower mat feeding claws

    # Aluminum outer frame & 4 distinct row divider rails across the slanted rack
    cv.hline(3, 15, 4, st[5])         # top aluminum rail
    cv.vline(2, 5, 16, st[4])         # left rack edge
    cv.line(15, 4, 19, 19, st[5])     # right near aluminum edge rail
    cv.line(2, 16, 5, 21, st[3])
    cv.hline(5, 19, 20, st[5])        # bottom feeder tray lip
    cv.hline(5, 18, 21, so[2])        # dark root-mat soil edge

    # Horizontal row dividers separating the 4 seedling trays in 3/4 perspective
    for ry, x_s, x_e in [(8, 3, 16), (12, 4, 17), (16, 4, 18)]:
        cv.hline(x_s, x_e, ry, cw[4])
        cv.hline(x_s + 1, x_e - 1, ry + 1, so[2])  # thin soil bed under each seedling mat

    # Longitudinal 4-row aluminum channel guides on slanted seedling mat rack (4조 이앙기!)
    cv.line(6, 5, 9, 19, st[4])
    cv.line(10, 5, 13, 19, st[4])
    cv.line(13, 5, 16, 19, st[4])

    # Rich organic young paddy seedling texture (bright yellow-green tips & deep shoots)
    seedling_highlights = [
        (5, 5, fl[6]), (7, 6, gr[4]), (10, 5, fl[6]), (13, 6, fl[5]),
        (6, 10, fl[6]), (9, 11, fl[6]), (12, 10, gr[4]), (15, 11, fl[6]),
        (7, 14, fl[6]), (11, 14, gr[5]), (14, 15, fl[6]),
        (7, 18, fl[6]), (10, 17, fl[5]), (13, 18, fl[6]), (16, 18, gr[4]),
    ]
    for sx, sy, sc in seedling_highlights:
        cv.set(sx, sy, sc)

    # Steel support frame connecting rack to transplanter chassis
    cv.line(15, 20, 20, 22, st[3])
    cv.line(17, 14, 21, 18, st[4])

    # --- 3. Center Operator Cockpit & Emerald-White Deck (x=19..33) ---
    # Operator dark contoured seat (x=20..25, y=10..15)
    cv.rect(20, 10, 22, 14, k[1])
    cv.set(21, 10, k[3])
    cv.rect(20, 13, 25, 15, k[2])
    cv.hline(21, 24, 13, k[3])

    # White steering column & angled black steering wheel (x=27..31, y=9..15)
    cv.line(28, 11, 30, 16, cw[4])
    cv.line(26, 9, 30, 11, k[1])
    cv.line(27, 10, 30, 12, k[3])
    cv.set(28, 10, red[4])            # red center wheel emblem

    # 3/4 Flat Operator Deck & Rear Fender Top Plane (x=19..32, y=16..20 = 5px tall!)
    cv.rect(19, 16, 32, 20, gr[3])
    cv.hline(19, 31, 16, gr[1])
    cv.rect(20, 17, 31, 19, gr[4])    # bright emerald 3/4 step-deck top
    cv.hline(19, 32, 20, cw[5])       # crisp white trim edge
    cv.rect(19, 21, 32, 23, gr[2])    # lower emerald chassis skirt

    # --- 4. Front Crisp White & Emerald Hood + Spare Seedling Rack (x=31..45) ---
    # Side-mounted spare seedling tray rack above hood (x=33..41, y=7..10)
    cv.rect(33, 7, 41, 9, fl[5])      # spare green seedling mat!
    cv.hline(34, 40, 7, fl[6])
    cv.hline(33, 41, 9, so[2])
    cv.hline(32, 42, 10, st[5])       # aluminum spare tray bracket
    cv.vline(34, 10, 12, st[3])
    cv.vline(40, 10, 12, st[3])

    # 3/4 White Engine Hood Top Plane (x=31..44, y=11..16 = 6px tall Class-A top!)
    cv.rect(31, 11, 44, 16, cw[4])
    cv.hline(32, 43, 11, cw[2])
    cv.rect(32, 12, 43, 15, cw[5])
    # Emerald-teal center hood accent stripe on top plane
    cv.hline(34, 42, 13, gr[3])
    cv.hline(34, 42, 14, tl[3])
    cv.hline(31, 44, 16, wh[6])       # crisp 1px bright white front brow!

    # Front Side Cowling & Headlights (y=17..22)
    cv.rect(31, 17, 44, 21, cw[4])
    cv.hline(32, 43, 17, cw[3])
    cv.rect(32, 18, 43, 20, gr[3])    # emerald lower side cowling
    cv.hline(33, 42, 18, gr[4])
    # Front headlight & folded yellow row-marker pole at nose (x=44..46)
    cv.rect(43, 15, 45, 17, yl[5])
    cv.set(44, 16, wh[6])
    cv.vline(45, 11, 20, yl[4])       # upright folded yellow paddy row-marker!
    cv.set(45, 10, org[4])

    # --- 5. High-Clearance Narrow Paddy Wheels (Characteristic 田植機 white star wheels!) ---
    def draw_paddy_wheel(cx: int, cy: int, r: int) -> None:
        # Thin mud-cutting rubber rim with agricultural lugs
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if (r - 1.5) ** 2 <= d2 <= r * r + 1:
                    cv.set(x, y, k[1] if y < cy else k[0])
                elif d2 < (r - 1.5) ** 2:
                    cv.set(x, y, cw[3])
        # White star spokes & center hub
        cv.hline(cx - r + 2, cx + r - 2, cy, wh[6])
        cv.vline(cx, cy - r + 2, cy + r - 2, wh[6])
        cv.set(cx, cy, gr[3])
        # Outer lugs & mud flecks
        for lx, ly in [(cx - r, cy), (cx + r, cy), (cx, cy - r), (cx, cy + r)]:
            cv.set(lx, ly, k[0])
        cv.set(cx - 1, cy + r, so[2])
        cv.set(cx + 2, cy + r - 1, so[3])

    draw_paddy_wheel(23, 24, 5)
    draw_paddy_wheel(38, 24, 4)

    cv.save("jp-j01-rice-transplanter")


# ==============================================================================
# 8. jp-j01-combine-harvester (4x3 = 64x48, Form-Class A)
# Compact Japanese vermilion-and-cream rubber-tracked paddy combine harvester
# (konbain) with front harvest header, grain hopper top, cockpit, discharge auger.
# ==============================================================================
def gen_combine_harvester() -> None:
    cv = Canvas(64, 48)
    red = P["red"]
    org = P["orange"]
    cr = P["cream"]
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    k = P["kuro"]
    yl = P["yellow"]
    gl = P["glass"]
    tl = P["teal"]

    # Solid grounded drop shadow (y=43..46)
    cv.shadow_band(4, 61, 43, 46)

    # --- 1. Overhead Swivel Grain Discharge Auger (アンローダー, x=4..35, y=2..13) ---
    # Vertical swivel turret base rising out of rear grain tank (x=11..16, y=6..13)
    cv.rect(11, 7, 16, 13, cr[4])
    cv.hline(12, 15, 6, cr[6])        # cylindrical turret cap
    cv.vline(11, 7, 12, cr[2])
    cv.vline(16, 7, 12, cr[2])
    # Long cylindrical auger boom extending left/back & parked over top (x=5..34, y=3..7)
    cv.rect(6, 3, 34, 6, st[4])
    cv.hline(6, 34, 3, st[2])
    cv.hline(6, 34, 4, st[6])         # bright cylindrical top highlight
    cv.hline(6, 34, 6, st[2])         # lower cylinder shadow
    cv.rect(32, 3, 35, 7, red[3])     # auger end cap bracket
    cv.set(33, 4, red[4])
    # Vermilion downward discharge spout chute at left tip (x=3..7, y=3..9)
    cv.rect(4, 3, 7, 7, red[4])
    cv.hline(4, 7, 3, red[1])
    cv.set(5, 4, org[4])
    cv.rect(3, 7, 5, 9, k[2])         # flexible rubber discharge cuff

    # --- 2. Main Thresher & Grain Hopper Hull (x=7..38, y=11..34 — Huge Class-A 3/4 Box!) ---
    # Rear straw-chopper hood attachment (x=4..8, y=21..31)
    cv.rect(4, 21, 7, 30, cr[4])
    cv.hline(4, 7, 21, cr[6])         # 3/4 top lip
    cv.rect(5, 24, 7, 29, red[3])
    cv.vline(4, 22, 30, cr[2])

    # 3/4 Main Roof / Hopper Top Plane (x=8..38, y=11..19 = 9px Deep Orthographic Top!)
    # Left half: Vermilion Threshing Chamber Top Deck (x=8..22, y=11..19)
    cv.rect(8, 11, 22, 19, red[4])
    cv.hline(8, 22, 11, red[1])
    cv.vline(8, 11, 33, red[1])
    cv.rect(9, 12, 21, 17, org[3])
    # Recessed dark service hatches & vent ribs on thresher roof
    cv.rect(11, 13, 16, 15, red[2])
    cv.hline(12, 15, 14, red[1])
    cv.hline(18, 20, 13, red[2])
    cv.hline(18, 20, 15, red[2])
    cv.hline(8, 22, 19, red[5])       # crisp 1px front roof brow!

    # Right half: Cream-White Grain Hopper Tank Top (グレンタンク, x=23..38, y=11..19)
    cv.rect(23, 11, 38, 19, cr[5])
    cv.hline(23, 38, 11, cr[2])
    cv.vline(23, 11, 33, cr[2])
    cv.rect(24, 12, 37, 18, cr[6])
    # Hopper top grain inspection hatch + golden paddy grain visible through window!
    cv.rect(27, 13, 34, 16, gl[2])
    cv.rect(28, 14, 33, 15, yl[4])    # harvested golden rice inside hopper!
    cv.set(29, 14, yl[5])
    cv.set(27, 13, gl[5])             # glass reflection dot
    cv.hline(23, 38, 19, wh[6])       # crisp 1px front hopper brow!

    # Vertical Side Body Panels (x=8..38, y=20..34)
    # Left Vermilion Thresher Side (x=8..22, y=20..33)
    cv.rect(8, 20, 22, 33, red[3])
    cv.hline(9, 22, 20, red[2])       # 1px eave shadow under roof brow
    # Bold cream-white racing band with teal stripe across whole combine side
    cv.rect(9, 22, 37, 25, cr[5])
    cv.hline(9, 37, 22, wh[6])
    cv.hline(10, 36, 24, tl[3])
    # Radiator screen & service latches on thresher side
    cv.rect(11, 27, 18, 31, k[1])
    for ry in (28, 30):
        cv.hline(12, 17, ry, st[3])
    cv.set(20, 28, st[5])
    cv.set(20, 30, st[5])

    # Right Cream Grain Tank Vertical Side (x=23..38, y=20..33)
    cv.rect(23, 20, 38, 22, cr[4])
    cv.hline(24, 37, 20, cr[2])       # 1px eave shadow
    cv.rect(23, 26, 38, 33, cr[4])
    # Grain level sight-glass window & vermilion lower trim
    cv.rect(27, 27, 30, 30, gl[2])
    cv.hline(28, 29, 29, yl[4])
    cv.set(27, 27, gl[5])
    cv.rect(24, 31, 37, 33, red[3])
    cv.vline(38, 11, 33, cr[2])

    # Dark heavy steel lower chassis bed above tracks (x=9..47, y=33..35)
    cv.rect(9, 33, 47, 35, k[1])
    cv.hline(10, 46, 34, k[2])

    # --- 3. Operator Cockpit & Sun Canopy (x=38..49, y=7..33) ---
    # 3/4 White Sun-Visor Canopy Roof over driver (x=37..48, y=7..10 = 4px 3/4 top!)
    cv.rect(37, 7, 48, 10, cw[4])
    cv.hline(37, 48, 7, cw[2])
    cv.rect(38, 8, 47, 9, cw[5])
    cv.hline(37, 48, 10, wh[6])
    # Dark ROPS canopy posts (3/4 depth pair)
    cv.vline(39, 11, 21, k[2])
    cv.vline(40, 11, 21, k[3])
    cv.vline(46, 11, 19, k[1])        # far front post
    #Amber beacon on canopy corner
    cv.rect(47, 5, 48, 6, org[4])
    cv.set(47, 5, yl[5])

    # Driver bucket seat & twin control levers (HST / header joystick)
    cv.rect(39, 17, 41, 21, k[1])
    cv.rect(39, 20, 44, 22, k[2])
    cv.hline(40, 43, 20, k[3])
    cv.line(45, 17, 46, 22, k[2])     # main control column
    cv.set(45, 16, red[4])            # red HST grip
    cv.set(47, 17, yl[4])             # yellow auger button

    # Front Cockpit Cowling & Work Headlight (x=39..49, y=22..33)
    cv.rect(39, 22, 48, 33, red[3])
    cv.rect(40, 22, 48, 25, red[4])   # 4px 3/4 front console top!
    cv.hline(40, 48, 25, red[5])
    cv.hline(40, 47, 27, cr[5])
    cv.rect(47, 23, 49, 25, yl[5])    # bright work headlamp
    cv.set(48, 24, wh[6])

    # --- 4. Front Head-Feeding Paddy Harvest Header (刈取部, x=48..62, y=19..42) ---
    # Hydraulic lift boom connecting chassis to front harvest header
    cv.line(47, 29, 52, 26, st[4])
    cv.line(47, 32, 53, 33, k[2])

    # Inclined Crop-Lifting Star Chains & Feeder Towers (引起こしケース, x=49..58, y=18..36)
    # Far tower (higher/darker for crisp 3/4 depth!)
    cv.line(50, 18, 56, 31, red[2])
    cv.line(51, 18, 57, 31, red[3])
    # Middle tower
    cv.line(50, 20, 57, 34, st[4])
    cv.line(51, 20, 58, 34, st[5])
    # Near tower (brightest, showing 3/4 top edge of angled red rail)
    cv.line(49, 22, 56, 37, red[4])
    cv.line(50, 22, 57, 37, org[4])
    cv.line(49, 23, 55, 37, red[3])
    # Horizontal golden grain guide bars & white star-wheels
    cv.line(48, 26, 54, 24, yl[4])
    cv.line(49, 31, 56, 29, wh[5])
    cv.set(52, 21, wh[6])
    cv.set(54, 27, wh[6])

    # Three Staggered Pointed Crop-Divider Snouts (デバイダ, x=53..62, y=32..42)
    # Staggered vertically in 3/4 orthographic perspective:
    # 1) Far snout (y=32..35, x=56..61)
    cv.rect(56, 33, 60, 34, cr[4])
    cv.set(61, 34, red[3])
    # 2) Middle snout (y=35..38, x=55..62)
    cv.rect(55, 36, 60, 37, cr[5])
    cv.hline(56, 60, 36, wh[6])
    cv.set(61, 37, red[4])
    cv.set(62, 37, org[4])
    # 3) Near snout (y=38..42, x=53..61)
    cv.rect(53, 39, 59, 41, cr[5])
    cv.hline(54, 59, 39, wh[6])
    cv.hline(53, 59, 41, cr[3])
    cv.rect(60, 40, 61, 41, red[4])
    cv.set(61, 40, org[4])
    # Cutter sickle-bar teeth under header (x=52..57, y=38..41)
    for cx_t in (52, 54, 56):
        cv.set(cx_t, 41, st[5])

    # --- 5. Heavy Rubber Crawler Tracks (ゴムクローラ, x=11..46, y=35..43) ---
    # Outer dark rubber belt Stadium shape
    cv.rect(13, 35, 44, 43, k[0])
    cv.rect(12, 36, 45, 42, k[1])
    cv.rect(11, 37, 46, 41, k[1])
    # Top rubber belt sheen & toothed rubber track lugs along top and bottom
    cv.hline(14, 43, 36, k[2])
    for lx in range(13, 45, 3):
        cv.set(lx, 35, k[2])          # upper belt lug
        cv.set(lx, 43, k[0])          # lower ground-biting lug
        cv.set(lx + 1, 43, k[1])

    # Interior steel crawler frame, front drive sprocket, rear idler & 4 bogie rollers
    cv.rect(14, 37, 43, 41, k[0])
    cv.hline(17, 40, 38, st[3])       # track suspension beam
    cv.hline(17, 40, 39, st[2])
    # Rear idler wheel (left x=14..16, y=38..40)
    cv.rect(14, 38, 16, 40, cr[5])
    cv.set(15, 39, k[1])
    # Front drive sprocket (right x=41..43, y=38..40)
    cv.rect(41, 38, 43, 40, cr[5])
    cv.set(42, 39, red[3])
    # 4 Steel lower road bogie rollers
    for rx in (20, 25, 30, 35):
        cv.rect(rx, 40, rx + 1, 41, st[4])
        cv.set(rx, 40, st[5])

    cv.save("jp-j01-combine-harvester")


# ==============================================================================
# 9. jp-j01-grass-mower-trim (2x1 = 32x16, Form-Class C)
# Japanese paddy-ridge long-shaft brush cutter (kusakariki) resting beside a
# red fuel can, mesh-visor helmet, and coiled trimmer line.
# ==============================================================================
def gen_grass_mower_trim() -> None:
    cv = Canvas(32, 16)
    red = P["red"]
    org = P["orange"]
    yl = P["yellow"]
    st = P["steel"]
    k = P["kuro"]
    cw = P["coolwhite"]
    wh = P["white"]

    # Grounded opaque drop shadows under helmet, fuel can, cutter & coil
    cv.shadow_band(1, 8, 6, 8)        # under helmet
    cv.shadow_band(9, 15, 7, 9)       # under red fuel can
    cv.shadow_band(1, 30, 12, 14)     # under long brush cutter & trimmer coil

    # --- 1. Yellow Mesh-Visor Forestry Helmet (x=1..6, y=1..6) ---
    # Bright yellow dome (3/4 rounded helmet top, cleanly separated above blade)
    cv.rect(2, 2, 6, 4, yl[4])
    cv.hline(3, 5, 1, yl[5])          # helmet crown highlight
    cv.set(3, 2, wh[6])               # specular glint
    cv.set(1, 3, org[4])              # orange side ear-muff protector!
    cv.set(1, 4, org[3])
    # Dark wire-mesh face visor tilted forward-right (x=3..6, y=4..6)
    cv.rect(3, 4, 6, 6, k[1])
    cv.set(4, 5, k[3])                # mesh grid highlights
    cv.set(6, 5, k[3])
    cv.hline(3, 6, 6, k[0])

    # --- 2. Red 5L Mixed-Gasoline Jerry Can (x=9..13, y=1..7) ---
    # Yellow pouring spout nozzle
    cv.set(8, 1, yl[5])
    cv.set(9, 2, yl[4])
    # 3/4 Red Jerry Can Top Handle & Cap Plane (y=2..3)
    cv.rect(9, 2, 13, 3, red[4])
    cv.hline(10, 12, 2, red[5])
    cv.set(11, 3, k[0])               # handle cutout hole!
    cv.set(9, 2, k[2])                # screw cap
    # Ribbed Red Can Body (y=4..7, cleanly separated above silver shaft y=9)
    cv.rect(9, 4, 13, 7, red[3])
    cv.vline(9, 3, 7, red[2])
    cv.vline(13, 3, 7, red[1])
    cv.hline(9, 13, 7, red[0])
    cv.rect(10, 5, 12, 6, wh[5])      # white hazard/mix label

    # --- 3. Japanese Long-Shaft Brush Cutter (草刈り機, x=1..30, y=5..13) ---
    # Left end: Circular Silver Toothed Saw-Blade Disc (チップソー, 3/4 ellipse x=1..6, y=9..13)
    cv.ellipse_fill(3.5, 11.0, 2.8, 1.9, st[4])
    cv.hline(2, 5, 10, st[6])         # bright metallic disc sheen
    cv.hline(2, 5, 12, st[2])
    cv.set(1, 11, st[6])              # glinting carbide teeth
    cv.set(3, 9, st[6])
    cv.set(6, 11, st[5])
    cv.set(3, 13, st[3])
    cv.set(3, 11, red[4])             # red center blade nut
    # Vivid orange semicircular debris guard hood (x=5..8, y=8..12)
    cv.rect(6, 9, 7, 12, org[3])
    cv.set(5, 9, org[4])
    cv.set(6, 8, org[4])

    # Long gleaming aluminum drive shaft (x=7..24, y=9..10)
    cv.hline(7, 24, 9, st[5])
    cv.hline(7, 24, 10, st[2])
    cv.set(13, 9, st[6])
    cv.set(20, 9, st[6])
    # Black padded shoulder-harness strap resting over shaft (x=18..21, y=7..11)
    cv.line(19, 7, 22, 7, k[2])
    cv.set(19, 8, k[1])
    cv.set(22, 8, k[1])

    # Iconic Asymmetric U-Shaped Bike Handlebars (x=15..18, y=4..13)
    # Far handle arm reaching up-back
    cv.line(16, 9, 15, 5, st[4])
    cv.rect(14, 4, 15, 5, k[1])       # far black rubber grip
    # Near handle arm reaching down-front
    cv.line(16, 10, 17, 13, st[5])
    cv.rect(17, 12, 18, 13, k[2])     # near black rubber grip
    cv.set(18, 12, org[4])            # orange throttle safety trigger!

    # Right end: Compact 2-Stroke Vermilion Engine & White Fuel Tank (x=24..29, y=6..12)
    # 3/4 Engine Top Housing (y=6..8 = 3px crisp rounded top)
    cv.rect(24, 6, 29, 8, red[4])
    cv.hline(25, 28, 6, org[4])
    cv.hline(24, 29, 8, red[5])
    cv.rect(24, 9, 28, 10, red[3])
    cv.rect(28, 7, 29, 10, k[1])      # black recoil pull-starter cover
    cv.set(29, 8, k[3])
    # Translucent white lower 2-stroke fuel tank (y=10..12)
    cv.rect(24, 11, 28, 12, cw[5])
    cv.hline(25, 27, 12, org[3])      # pink/orange mixed fuel level visible!
    cv.set(24, 10, k[1])              # black tank cap

    # --- 4. Coiled Spare Yellow Nylon Trimmer Cord (x=19..23, y=11..14) ---
    cv.hline(20, 22, 11, yl[5])
    cv.hline(20, 22, 13, org[4])
    cv.set(19, 12, yl[4])
    cv.set(23, 12, yl[4])

    cv.save("jp-j01-grass-mower-trim")


# ==============================================================================
# 10. jp-j01-rice-huller-shed (3x2 = 48x32, Form-Class A)
# Galvanized-steel and teal rural Japanese farm rice-huller/threshing machine
# (momisuriki) with top grain funnel, chute, and stacked brown kraft rice sacks.
# ==============================================================================
def gen_rice_huller_shed() -> None:
    cv = Canvas(48, 32)
    st = P["steel"]
    tl = P["teal"]
    k = P["kuro"]
    cd = P["cedar"]
    sw = P["straw"]
    wd = P["wood"]
    yl = P["yellow"]
    org = P["orange"]
    red = P["red"]
    gr = P["green"]
    gl = P["glass"]
    wh = P["white"]

    # Grounded drop shadow across machine & rice sack pallet
    cv.shadow_band(2, 46, 28, 30)

    # --- 1. Left Chaff Blower Housing (x=2..5, y=17..25) ---
    cv.rect(2, 17, 5, 24, st[3])
    cv.hline(2, 5, 17, st[5])         # 3/4 top lip
    cv.rect(3, 19, 4, 23, st[4])
    cv.vline(2, 18, 24, st[1])

    # --- 2. Main Huller Cabinet Body (籾摺り機, x=5..22, y=10..28 — Form-Class A) ---
    # 3/4 Cabinet Top Deck Plane (x=5..22, y=10..14 = 5px tall crisp Class-A top!)
    cv.rect(5, 10, 22, 14, tl[3])
    cv.hline(5, 22, 10, tl[0])
    cv.vline(5, 10, 27, tl[0])
    cv.rect(6, 11, 21, 13, tl[4])
    cv.hline(5, 22, 14, tl[5])        # crisp 1px front brow highlight!

    # Vertical Front Service Face (x=5..22, y=15..27)
    # Upper vintage teal band (y=15..19) & lower galvanized steel sheet (y=20..26)
    cv.rect(6, 15, 21, 19, tl[2])
    cv.hline(6, 21, 15, tl[1])        # 1px eave shadow under top brow
    cv.rect(6, 20, 21, 26, st[4])
    cv.hline(6, 21, 20, st[5])        # crisp sheet-metal seam
    cv.vline(14, 15, 26, st[2])       # central cabinet door seam

    # Glass Husking-Roller Inspection Window (x=7..12, y=16..19)
    cv.box(7, 16, 12, 19, gl[2], st[1])
    cv.set(8, 17, org[3])             # left rubber husking roll
    cv.set(9, 18, org[4])
    cv.set(10, 17, k[2])              # right counter-roll
    cv.set(8, 16, gl[5])              # glass glint

    # Push-button control switch box & pressure dial (x=16..20, y=16..19)
    cv.rect(16, 16, 19, 19, st[5])
    cv.set(17, 17, gr[4])             # green start button
    cv.set(18, 17, red[4])            # red stop button
    cv.set(17, 18, k[2])              # dial

    # Lower galvanized sorting screen louvers & dark steel skid base
    for ly in (22, 24):
        cv.hline(7, 12, ly, st[2])
        cv.hline(16, 20, ly, st[2])
    cv.rect(5, 27, 27, 28, k[1])      # heavy base skid frame
    cv.set(7, 27, st[3])
    cv.set(20, 27, st[3])

    # --- 3. Overhead Galvanized Paddy Grain Funnel Hopper (x=7..19, y=2..11) ---
    # Crisp 5px 3/4 Open Rectangular Hopper Rim & Golden Grain Interior (y=2..6!)
    cv.rect(7, 2, 19, 6, st[2])
    cv.hline(7, 19, 2, st[5])         # far rim highlight
    cv.vline(7, 2, 6, st[4])
    cv.vline(19, 2, 6, st[3])
    # Brimming golden unhusked paddy rice mound inside top funnel!
    cv.rect(8, 3, 18, 5, yl[3])
    cv.hline(9, 17, 4, yl[4])
    cv.hline(11, 15, 3, yl[5])
    cv.set(10, 5, sw[4])
    cv.set(16, 4, sw[4])
    cv.hline(7, 19, 6, st[6])         # bright near top rim of funnel!
    # Tapered galvanized hopper throat down into machine deck (y=7..11)
    cv.rect(8, 7, 18, 8, st[4])
    cv.vline(8, 7, 8, st[5])
    cv.vline(18, 7, 8, st[2])
    cv.rect(9, 9, 17, 10, st[3])
    cv.rect(10, 11, 16, 11, st[2])

    # --- 4. Tall Bucket Grain-Elevator Column & Discharge Chute (昇降機, x=22..33) ---
    # 4px 3/4 Top Cap of elevator tower (x=22..27, y=2..5)
    cv.rect(22, 2, 27, 5, tl[3])
    cv.hline(22, 27, 2, tl[1])
    cv.rect(23, 3, 26, 4, tl[4])
    cv.hline(22, 27, 5, tl[5])
    # Vertical galvanized twin-leg elevator shaft (x=22..27, y=6..26)
    cv.rect(22, 6, 27, 26, st[4])
    cv.vline(22, 6, 26, st[2])
    cv.vline(23, 6, 26, st[5])        # sunlit left column highlight
    cv.vline(25, 7, 25, st[2])        # center twin-duct divider
    cv.vline(27, 6, 26, st[1])
    cv.rect(23, 8, 26, 10, tl[2])     # teal brand collar band

    # Angled Galvanized Grain Discharge Chute pouring into open sack (x=27..33, y=9..15)
    cv.line(27, 9, 32, 13, st[5])
    cv.line(27, 10, 32, 14, st[4])
    cv.line(27, 11, 31, 14, st[2])
    # Stream of hulled brown rice (玄米) pouring down into the open bag!
    cv.vline(31, 14, 16, yl[4])
    cv.vline(32, 14, 16, sw[4])

    # --- 5. Standing Open Kraft Sack + Stacked 30kg Kraft Rice Sacks on Pallet ---
    # Wooden slatted pallet under stacked rice sacks (x=33..46, y=26..28)
    cv.rect(33, 26, 46, 28, wd[3])
    cv.hline(34, 45, 26, cd[4])
    for px in (35, 39, 44):
        cv.set(px, 27, k[0])          # pallet fork openings

    # Standing Open 30kg Kraft Paper Rice Bag under chute (x=28..34, y=14..27)
    # 3/4 Open circular mouth brimming with grain (y=14..17)
    cv.rect(29, 14, 34, 17, wd[2])
    cv.rect(30, 15, 33, 16, sw[4])
    cv.set(31, 15, yl[5])
    cv.hline(29, 34, 17, cd[5])       # folded kraft rim
    # Plump vertical kraft paper bag body (y=18..27)
    cv.rect(28, 18, 34, 27, cd[3])
    cv.vline(28, 18, 26, wd[2])
    cv.vline(29, 18, 26, cd[4])
    cv.vline(34, 18, 26, wd[1])
    # Printed green rice-circle emblem on standing bag
    cv.rect(30, 21, 32, 23, gr[2])
    cv.set(31, 22, cd[4])

    # Stack of 3 Horizontal 30kg Brown Kraft Paper Rice Sacks (x=35..46, y=13..26)
    def draw_kraft_layer(y_top: int, y_bot: int, is_top_sack: bool) -> None:
        cv.rect(35, y_top, 46, y_bot, cd[3])
        cv.vline(35, y_top, y_bot, wd[2])
        cv.vline(46, y_top, y_bot, wd[1])
        cv.hline(35, 46, y_bot, wd[1])
        # Stitched white-tape crimped ends on left & right of kraft sack
        cv.vline(35, y_top + 1, y_bot - 1, wh[5])
        cv.vline(46, y_top + 1, y_bot - 1, sw[3])
        if is_top_sack:
            # 5px 3/4 Flat Pillowed Top Face of top 30kg kraft paper rice sack!
            cv.hline(36, 45, y_top, wd[2])
            cv.rect(36, y_top + 1, 45, y_top + 4, cd[5])
            cv.hline(37, 44, y_top + 1, sw[5])
            # Iconic Japanese 30kg 玄米 printed green ring & red stamp on top face!
            cv.rect(39, y_top + 2, 42, y_top + 3, gr[2])
            cv.rect(40, y_top + 2, 41, y_top + 3, cd[5])
            cv.set(37, y_top + 2, red[3])
            cv.hline(36, 45, y_top + 4, sw[5])  # front upper crease
            cv.hline(36, 45, y_top + 5, cd[4])
        else:
            cv.hline(36, 45, y_top, cd[4])
            cv.set(40, y_top + 1, gr[2])

    # Bottom sack (y=23..25), Middle sack (y=20..22), Top sack with 5px 3/4 top (y=13..19)
    draw_kraft_layer(23, 25, is_top_sack=False)
    draw_kraft_layer(20, 22, is_top_sack=False)
    draw_kraft_layer(13, 19, is_top_sack=True)

    cv.save("jp-j01-rice-huller-shed")


# ==============================================================================
# Build Labeled 4x Nearest-Neighbor QA Sheet (preview_4x.png)
# ==============================================================================
SPECS = [
    ("jp-j01-tractor-red-s", "3x2 (48x32) Class A"),
    ("jp-j01-tractor-blue-s", "3x2 (48x32) Class A"),
    ("jp-j01-tractor-rusty-s", "3x2 (48x32) Class A"),
    ("jp-j01-tractor-front-n", "2x3 (32x48) Class A"),
    ("jp-j01-tiller-walk-red", "2x2 (32x32) Class C"),
    ("jp-j01-tiller-trailer-s", "4x2 (64x32) Class A"),
    ("jp-j01-rice-transplanter", "3x2 (48x32) Class A"),
    ("jp-j01-combine-harvester", "4x3 (64x48) Class A"),
    ("jp-j01-grass-mower-trim", "2x1 (32x16) Class C"),
    ("jp-j01-rice-huller-shed", "3x2 (48x32) Class A"),
]


def build_preview_4x() -> None:
    scale = 4
    cols = 2
    rows = 5
    cell_w = 340
    cell_h = 250
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (38, 40, 52, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    dr.text(
        (pad, 14),
        "J01_B02 - Japanese Rural Farm Machinery (10 pieces, 4x Nearest-Neighbor QA, fable-city)",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (name, meta) in enumerate(SPECS):
        c = idx % cols
        r = idx // cols
        x0 = pad + c * cell_w
        y0 = header_h + pad + r * cell_h

        dr.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(54, 58, 72, 255),
            outline=(100, 106, 124, 255),
            width=1,
        )
        dr.text((x0 + 12, y0 + 10), f"{idx + 1}. {name}", fill=(252, 250, 244, 255), font=font)
        dr.text((x0 + 12, y0 + 24), meta, fill=(180, 192, 210, 255), font=font)

        spr = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        up = spr.resize((spr.width * scale, spr.height * scale), Image.Resampling.NEAREST)

        # Subtle 16px*4 tile grid backdrop inside stage
        gx0 = x0 + (cell_w - up.width) // 2
        gy0 = y0 + 44 + (cell_h - 54 - up.height) // 2
        for ty in range(0, up.height, 16 * scale):
            for tx in range(0, up.width, 16 * scale):
                chk = (72, 82, 74, 255) if ((tx // 64 + ty // 64) % 2 == 0) else (64, 74, 66, 255)
                dr.rectangle([gx0 + tx, gy0 + ty, gx0 + tx + 63, gy0 + ty + 63], fill=chk)
        dr.rectangle(
            [gx0 - 1, gy0 - 1, gx0 + up.width, gy0 + up.height],
            outline=(132, 142, 156, 255),
            width=1,
        )
        sheet.alpha_composite(up, (gx0, gy0))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_tractor_red_s()
    gen_tractor_blue_s()
    gen_tractor_rusty_s()
    gen_tractor_front_n()
    gen_tiller_walk_red()
    gen_tiller_trailer_s()
    gen_rice_transplanter()
    gen_combine_harvester()
    gen_grass_mower_trim()
    gen_rice_huller_shed()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and 4x sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
