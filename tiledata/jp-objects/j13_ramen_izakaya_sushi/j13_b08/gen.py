#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J13 Ramen, Izakaya, Sushi, Yakitori & Okonomiyaki — Batch j13_b08
(심야식당·업소용 주방·설비·식자재 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B/C physical depth rules)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def shadow_rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque rounded rectangular contact shadow on empty pixels."""
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                is_corner = (x in (x1, x2)) and (y in (y1, y2))
                if is_corner:
                    continue
                is_rim = x in (x1, x2) or y in (y1, y2)
                if is_rim and outer_col is not None:
                    self.set_if_empty(x, y, outer_col)
                else:
                    self.set_if_empty(x, y, inner_col)

    def shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque 1- or 2-tier stepped ground contact shadow on empty pixels."""
        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry + 2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 0.80:
                    self.set_if_empty(x, y, inner_col)
                elif d2 <= 1.04:
                    if outer_col is not None:
                        if (x + y) % 2 == 0 or d2 <= 0.92:
                            self.set_if_empty(x, y, outer_col)
                    elif (x + y) % 2 == 0:
                        self.set_if_empty(x, y, inner_col)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


def _draw_top_plane(
    c: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    out: RGBA,
    dk: RGBA,
    md: RGBA,
    lt: RGBA,
    hi: RGBA,
    eave: RGBA,
    grain: bool = False,
    sheen: bool = False,
) -> None:
    """
    Draws an orthographic 3/4 rectangular top plane (y1..y2-2),
    1px front bevel highlight at y2-1, and 1px overhang shadow at y2.
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.66) else md
                if sheen and ((x - x1) + (y - y1) * 2) % 13 in (3, 4):
                    col = hi if col == lt else lt
                elif grain and (y - y1) % 2 == 1 and ((x + y * 5) % 8 in (0, 1)):
                    col = dk if col == md else md
                c.set(x, y, col)
    if x2 - x1 >= 6 and ty2 - y1 >= 3:
        c.hline(x1 + 1, x2 - 2, y1 + 1, hi)
        c.vline(x1 + 1, y1 + 1, ty2, hi)
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


def _draw_steel_leg(c: Canvas, x: int, y1: int, y2: int, rear: bool = False) -> None:
    """Draws a 2px or 3px commercial tubular stainless-steel appliance leg with adjustable foot."""
    st = P["steel"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    if rear:
        c.vline(x, y1, y2, st[1])
        c.vline(x + 1, y1, y2, st[2])
    else:
        c.vline(x, y1, y2 - 1, st[0])
        c.vline(x + 1, y1, y2 - 1, cw[5])
        c.vline(x + 2, y1, y2 - 1, st[3])
        # Black/steel leveling foot flange
        c.hline(x, x + 2, y2, kr[0])
        c.set(x + 1, y2, st[4])


# ==============================================================================
# 1. jp-j13-comm-gas-range-6 (64x32, 4x2, Class B)
# Heavy stainless-steel Japanese restaurant commercial 6-burner gas stove
# holding a seasoned black iron wok, soup pot and glowing blue gas flames.
# ==============================================================================
def gen_comm_gas_range_6() -> None:
    c = Canvas(64, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    ib = P["ibushi"]
    gl = P["glass"]
    bl = P["blue"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    gr = P["green"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    pv = P["pavement"]

    # 1. Ground contact shadow under commercial 6-burner gas range
    c.shadow_rect(3, 26, 61, 30, pv[0], pv[1])

    # 2. Lower Open Stainless Undershelf & 4 Heavy Tubular Legs (y=22..29)
    for rlx in (7, 55):
        _draw_steel_leg(c, rlx, 23, 27, rear=True)

    # Slatted stainless lower pan storage rack (x=5..58, y=25..27)
    c.fill_rect(5, 25, 58, 26, st[3])
    c.hline(5, 58, 25, st[5])
    c.hline(5, 58, 27, st[0])
    # Stored cookware on lower rack: stacked stainless drip trays (left) & seasoned iron skillet (right)
    c.fill_rect(10, 23, 24, 25, st[4])
    c.hline(10, 24, 23, cw[4])
    c.hline(10, 24, 24, st[1])
    c.fill_rect(38, 23, 49, 25, kr[2])
    c.hline(39, 48, 23, kr[4])
    c.hline(49, 53, 24, cd[4])  # wooden skillet handle

    # 4 Front heavy-duty stainless legs (x=3, 22, 39, 58)
    for flx in (3, 22, 39, 58):
        _draw_steel_leg(c, flx, 23, 29, rear=False)

    # 3. Main Commercial Gas Range Body: Slim Rear Splashback + Deep 11px 3/4 Cooktop + Control Fascia
    # Slim Class B stainless rear splash riser / flue vent bar (x=2..61, y=3..5)
    c.fill_rect(2, 3, 61, 5, st[4])
    c.stroke_rect(2, 3, 61, 5, st[0])
    c.hline(3, 60, 4, cw[5])
    # Flue vent slots along splashback
    for vx in range(8, 56, 8):
        c.hline(vx, vx + 3, 5, st[1])

    # Deep 3/4 Brushed-Stainless Cooktop Frame (x=2..61, y=6..16 -> 11px deep!)
    _draw_top_plane(c, 2, 6, 61, 16, st[0], st[3], st[4], st[5], cw[5], st[1], sheen=True)

    # Recessed dark cast-iron 6-burner grate well divided into 3 heavy modular sections
    for wx1, wx2 in ((5, 21), (23, 40), (42, 58)):
        c.fill_rect(wx1, 7, wx2, 14, kr[1])
        c.stroke_rect(wx1, 7, wx2, 14, kr[0])
        c.hline(wx1 + 1, wx2 - 1, 10, kr[2])  # middle cast-iron grate cross-bar

    # Front Stainless Gas Manifold Pipe, Towel Grab Rail & 6-Valve Control Fascia (x=2..61, y=17..23)
    c.fill_rect(3, 17, 60, 23, st[4])
    c.stroke_rect(3, 17, 60, 23, st[0])
    c.hline(4, 59, 17, st[2])
    # Gleaming horizontal chrome gas manifold / chef towel rail protruding across front (y=18)
    c.hline(2, 61, 18, cw[5])
    c.hline(3, 60, 19, st[1])
    # 6 Industrial Gas Burner Knobs with red flame-index markers & tiny blue/orange pilot sight holes!
    knob_xs = (9, 17, 27, 36, 46, 54)
    for idx_k, kx in enumerate(knob_xs):
        c.fill_rect(kx - 1, 20, kx + 1, 22, kr[1])
        c.set(kx - 1, 20, kr[4])
        c.set(kx, 20, rd[4] if idx_k in (0, 1, 2, 3) else st[5])  # active burners turned ON!
        c.set(kx + 2, 21, gl[6] if idx_k in (0, 1, 2, 3) else kr[0])  # pilot light peep dot

    # 4. SIX BURNER STATIONS (2 Rows x 3 Columns) — Spider Grates, Glowing Blue Gas Flames, Wok & Soup Pot!
    def draw_burner_grate(cx_b: int, cy_b: int, flame_level: int = 1) -> None:
        """Draws a cast-iron spider grate centered at (cx_b, cy_b) with optional glowing blue gas flame ring."""
        # Outer cast-iron ring & spider arms
        c.hline(cx_b - 3, cx_b + 3, cy_b - 1, kr[3])
        c.hline(cx_b - 3, cx_b + 3, cy_b + 1, kr[2])
        c.vline(cx_b - 3, cy_b - 1, cy_b + 1, kr[2])
        c.vline(cx_b + 3, cy_b - 1, cy_b + 1, kr[2])
        c.set(cx_b, cy_b, kr[0])
        if flame_level == 2:
            # High vivid blue-cyan crown of commercial gas flames!
            for fx in (cx_b - 2, cx_b, cx_b + 2):
                c.set(fx, cy_b - 1, gl[6])
                c.set(fx, cy_b + 1, gl[6])
            c.set(cx_b - 1, cy_b, wh[6])
            c.set(cx_b + 1, cy_b, wh[6])
            c.set(cx_b - 2, cy_b, bl[4])
            c.set(cx_b + 2, cy_b, bl[4])
            c.set(cx_b, cy_b - 1, wh[6])
        elif flame_level == 1:
            # Simmer blue gas ring
            c.set(cx_b - 1, cy_b, gl[6])
            c.set(cx_b + 1, cy_b, gl[5])
            c.set(cx_b, cy_b - 1, bl[4])
            c.set(cx_b, cy_b + 1, bl[5])

    # Back-left burner (cx=13, cy=8): Open roaring blue gas flame ring!
    draw_burner_grate(13, 8, flame_level=2)
    # Front-center burner (cx=31, cy=12): Open roaring blue gas flame ring!
    draw_burner_grate(31, 12, flame_level=2)
    # Front-right burner (cx=50, cy=12): Cast-iron spider grate on low blue pilot simmer!
    draw_burner_grate(50, 12, flame_level=1)
    # Back-right burner (cx=50, cy=8): Hammered Brass/Aluminum Yukihira Tare Saucepan over blue flame!
    draw_burner_grate(50, 8, flame_level=1)
    c.fill_ellipse(50.0, 7.5, 3.8, 2.2, yl[2])
    c.fill_ellipse(50.0, 7.0, 3.3, 1.8, yl[5])
    c.hline(48, 52, 7, or_[3])  # simmering tare glaze inside yukihira pan
    c.set(49, 6, cr[6])         # hammered rim glint
    c.hline(54, 58, 7, cd[5])   # wooden side handle extending right
    c.hline(54, 58, 8, wd[3])

    # Front-Left Burner (cx=13, cy=12): Seasoned Black Carbon-Steel Chuka Wok Sizzling over High Blue Flame!
    # Blue gas tongues licking out around underside of rounded wok base (y=14..15)
    for fx in (9, 11, 13, 15, 17):
        c.set(fx, 14, gl[6] if fx in (11, 15) else bl[4])
    c.set(13, 15, gl[6])
    # Wide rounded seasoned black-iron wok bowl (cx=13.0, cy=11.5, rx=6.4, ry=3.1)
    c.fill_ellipse(13.0, 11.7, 6.4, 3.0, kr[0])
    c.fill_ellipse(13.0, 11.3, 5.7, 2.5, kr[1])
    c.fill_ellipse(13.0, 11.0, 4.7, 1.9, kr[2])
    # Seasoned dark carbon-steel metallic rim & inner oil sheen so black iron wok reads unmistakably!
    c.hline(9, 16, 9, kr[4])
    c.set(8, 10, cw[4])
    c.set(9, 11, kr[3])
    c.hline(10, 16, 13, kr[3])
    # Compact central toss of sizzling chahan / stir-fry inside the dark seasoned wok well
    c.hline(11, 14, 11, yl[4])
    c.set(12, 10, yl[5])
    c.set(13, 11, gr[4])
    c.set(14, 10, or_[4])
    # Wooden wok handle wrapped in chef cloth jutting front-left (x=4..7, y=12..14)
    c.line(7, 12, 4, 14, dw[0])
    c.line(7, 11, 4, 13, cd[5])
    c.set(8, 11, st[5])  # steel wok socket ferrule

    # Back-Center Burner (x=25..37, y=1..10): Towering Stainless-Steel Ramen Dashi / Soup Stockpot!
    # Blue flame peeking at pot base (y=10)
    c.set(27, 10, gl[6])
    c.set(31, 10, wh[6])
    c.set(35, 10, gl[6])
    # Cylindrical stainless stockpot body (x=26..36, y=3..9)
    c.fill_rect(26, 4, 36, 9, st[4])
    c.vline(26, 4, 9, st[0])
    c.vline(36, 4, 9, st[0])
    c.vline(27, 4, 9, cw[5])  # gleaming left cylinder specular bar
    c.vline(28, 4, 9, st[5])
    c.vline(35, 4, 9, st[2])
    c.hline(27, 35, 9, st[1])
    # Riveted side loop handles on stockpot
    c.set(25, 6, st[1])
    c.set(25, 7, cw[4])
    c.set(37, 6, st[1])
    c.set(37, 7, st[3])
    # >=4px 3/4 elliptical pot mouth & simmering golden chicken/pork broth (y=2..5)
    c.fill_ellipse(31.0, 3.5, 5.2, 1.8, st[0])
    c.fill_ellipse(31.0, 3.5, 4.4, 1.3, cw[5])
    c.hline(28, 34, 3, yl[4])
    c.hline(29, 33, 4, or_[4])
    c.set(30, 3, cr[6])  # bubbling broth foam
    c.set(32, 3, gr[4])  # floating scallion top in stockpot
    # Long stainless soup ladle handle resting out of stockpot + crisp steam wisps
    c.line(33, 3, 36, 1, cw[5])
    c.set(29, 1, wh[6])
    c.set(31, 0, cw[4])

    c.save("jp-j13-comm-gas-range-6")


# ==============================================================================
# 2. jp-j13-comm-exhaust-hood (64x32, 4x2, Class A)
# Brushed metallic commercial Japanese kitchen wall-mounted exhaust canopy hood
# with angled grease baffle filters and bright underside work lights.
# ==============================================================================
def gen_comm_exhaust_hood() -> None:
    c = Canvas(64, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    ib = P["ibushi"]
    yl = P["yellow"]
    cr = P["cream"]
    bl = P["blue"]
    rd = P["red"]
    pv = P["pavement"]

    # 1. Subtle wall-mount drop shadow beneath rear grease trough (x=3..60, y=28..30)
    c.shadow_rect(4, 28, 60, 30, pv[0], pv[1])

    # 2. Strict Class A Orthographic Rectangular Box-Canopy Exhaust Hood!
    # Vertical left & right outer walls at x=2 and x=61 (NO trapezoid narrowing!).
    # Deep 8px 3/4 Brushed-Stainless Canopy Roof Plane (x=2..61, y=4..11):
    _draw_top_plane(c, 2, 4, 61, 11, st[0], st[3], st[4], st[5], cw[5], st[2], sheen=True)
    # Welded roof seam lines dividing canopy into 3 modular industrial panels
    for sx in (21, 42):
        c.vline(sx, 5, 9, st[2])
        c.vline(sx + 1, 5, 9, cw[4])

    # Twin Top Cylindrical Exhaust Duct Collars Bolted onto Canopy Roof (cx=16.5 & cx=47.5, y=1..7)
    for dcx in (16, 47):
        # Bolted square mounting flange on roof (y=5..8)
        c.fill_rect(dcx - 5, 5, dcx + 6, 8, st[3])
        c.stroke_rect(dcx - 5, 5, dcx + 6, 8, st[1])
        c.set(dcx - 4, 6, cw[5])
        c.set(dcx + 5, 6, cw[5])
        # Short vertical exhaust duct riser cylinder (x=dcx-4..dcx+5, y=2..6)
        c.fill_rect(dcx - 4, 3, dcx + 5, 6, st[4])
        c.vline(dcx - 4, 3, 6, st[0])
        c.vline(dcx + 5, 3, 6, st[0])
        c.vline(dcx - 3, 3, 6, cw[5])
        c.vline(dcx + 4, 3, 6, st[2])
        # >=4px 3/4 elliptical duct collar cap & dark exhaust shaft interior (y=1..4)
        c.fill_ellipse(dcx + 0.5, 2.5, 4.8, 1.7, st[0])
        c.fill_ellipse(dcx + 0.5, 2.5, 4.0, 1.2, cw[5])
        c.hline(dcx - 2, dcx + 3, 2, kr[1])
        c.hline(dcx - 1, dcx + 2, 3, kr[0])

    # 3. Front Vertical Brushed-Stainless Canopy Skirt Fascia (x=2..61, y=11..16 -> 6px tall apron)
    c.fill_rect(2, 11, 61, 16, st[4])
    c.stroke_rect(2, 11, 61, 16, st[0])
    # Horizontal brushed-steel specular sheen band across front fascia
    c.hline(3, 60, 12, cw[4])
    c.hline(4, 38, 12, cw[5])
    c.hline(3, 60, 15, st[3])
    # Panel seam rivets & blue/red commercial safety inspection nameplate on left
    for sx in (21, 42):
        c.vline(sx, 11, 16, st[1])
        c.vline(sx + 1, 11, 15, cw[4])
    c.fill_rect(6, 13, 11, 14, bl[2])
    c.set(7, 13, wh[6])
    c.set(10, 14, rd[4])

    # 4. Recessed Underside Canopy Plenum, 3 Bright Work Lights & 4 Angled Grease Baffle Filters (y=17..28)
    # Outer stainless canopy side skirts & recessed dark inner plenum frame (x=2..61, y=17..28)
    c.fill_rect(2, 17, 61, 28, st[1])
    c.stroke_rect(2, 17, 61, 28, st[0])
    # Left & right vertical double-walled stainless hood side cheeks (2px thick each)
    c.fill_rect(3, 17, 4, 27, st[3])
    c.vline(3, 17, 27, st[5])
    c.fill_rect(59, 17, 60, 27, st[2])

    # Upper inner ceiling band holding 3 bright warm-white underside kitchen work lights! (y=17..19)
    c.fill_rect(5, 17, 58, 19, st[2])
    for lx1, lx2 in ((10, 16), (29, 35), (47, 53)):
        # Glass light fixture bezel + glowing halogen/LED warm-white core!
        c.fill_rect(lx1, 17, lx2, 19, st[0])
        c.fill_rect(lx1 + 1, 17, lx2 - 1, 18, wh[6])
        c.hline(lx1 + 1, lx2 - 1, 19, yl[5])
        c.set(lx1, 18, cr[6])
        c.set(lx2, 18, cr[6])

    # 4 Angled Brushed-Stainless V-Bank Grease Baffle Filter Cassettes (y=20..26)
    filter_spans = ((6, 17), (19, 30), (33, 44), (46, 57))
    for fx1, fx2 in filter_spans:
        c.fill_rect(fx1, 20, fx2, 26, st[3])
        c.stroke_rect(fx1, 20, fx2, 26, st[0])
        # Top filter frame catches warm light from underside lamps above!
        c.hline(fx1 + 1, fx2 - 1, 20, cw[5])
        # Crisp vertical stainless grease-baffle louver ribs inside each cassette
        for lx in range(fx1 + 2, fx2 - 1, 2):
            c.vline(lx, 21, 25, cw[4] if (lx % 4 == 0) else st[5])
            c.vline(lx + 1, 21, 25, st[1])
        # Warm light glint at top of central louvers
        c.set((fx1 + fx2) // 2, 21, cr[6])
        # Tiny stainless drop-in lift handles on left & right of baffle cassette
        c.set(fx1 + 1, 23, wh[6])
        c.set(fx2 - 1, 23, cw[4])

    # Bottom Stainless Grease Collection Trough & Right-End Removable Grease Drip Cup (y=27..29)
    c.hline(3, 60, 27, cw[4])
    c.hline(3, 60, 28, st[3])
    # Removable square stainless grease trap cup hanging on bottom-right rail (x=54..58, y=27..30)
    c.fill_rect(54, 27, 58, 30, st[4])
    c.stroke_rect(54, 27, 58, 30, st[0])
    c.set(55, 28, cw[5])
    c.set(56, 28, yl[3])  # tiny hint of amber grease level line

    c.save("jp-j13-comm-exhaust-hood")


# ==============================================================================
# 3. jp-j13-comm-double-sink (64x32, 4x2, Class B)
# Commercial restaurant stainless-steel double-basin scullery sink with high
# gooseneck faucet, green scrub sponge and wire dish drying rack.
# ==============================================================================
def gen_comm_double_sink() -> None:
    c = Canvas(64, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    bl = P["blue"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    fl = P["foliage"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow under double scullery sink & drainboard legs
    c.shadow_rect(3, 26, 61, 30, pv[0], pv[1])

    # 2. Tubular Stainless Legs, Cross-Bracing & Lower Dish-Chemical Rack (y=20..29)
    for rlx in (7, 41, 56):
        _draw_steel_leg(c, rlx, 21, 27, rear=True)

    # Lower stainless cross-bars & left under-sink slatted rack (x=5..43, y=25..27)
    c.fill_rect(5, 25, 43, 26, st[3])
    c.hline(5, 58, 25, st[5])
    c.hline(5, 58, 26, st[1])
    # Commercial blue dish-detergent gallon jug & white bleach sanitizer bottle underneath!
    c.fill_rect(10, 22, 15, 25, bl[4])
    c.vline(11, 22, 25, bl[5])
    c.set(12, 21, wh[6])  # white cap
    c.fill_rect(17, 22, 21, 25, wh[5])
    c.hline(18, 20, 23, gr[4])  # green label

    # 4 Front stainless tubular legs (x=3, 23, 42, 58)
    for flx in (3, 23, 42, 58):
        _draw_steel_leg(c, flx, 20, 29, rear=False)

    # 3. Sink Rear Splashback, Deep 11px 3/4 Top Rim & Deep Welded Double-Basin Apron
    # Slim stainless splashback guard (x=2..61, y=4..6)
    c.fill_rect(2, 4, 61, 6, st[4])
    c.stroke_rect(2, 4, 61, 6, st[0])
    c.hline(3, 60, 5, cw[5])

    # Deep 3/4 Stainless Sink Deck & Right Grooved Drainboard (x=2..61, y=7..17 -> 11px deep!)
    _draw_top_plane(c, 2, 7, 61, 17, st[0], st[3], st[4], st[5], cw[5], st[1], sheen=True)

    # Deep welded stainless double-basin front tub skirt on left/center (x=3..43, y=18..23)
    c.fill_rect(3, 18, 43, 23, st[4])
    c.stroke_rect(3, 18, 43, 23, st[0])
    c.vline(23, 18, 23, st[2])  # center weld seam between basin 1 & basin 2
    c.hline(4, 22, 19, cw[4])
    c.hline(24, 42, 19, st[5])
    c.hline(4, 42, 22, st[2])
    # Slimmer front skirt under right drainboard (x=43..60, y=18..20)
    c.fill_rect(43, 18, 60, 20, st[3])
    c.stroke_rect(43, 18, 60, 20, st[0])
    c.hline(44, 59, 19, st[5])

    # 4. TWO RECESSED COMMERCIAL SINK BASINS (Showing Crisp 3px 3/4 Inner North Wall Depth!)
    # Basin 1 (Left Wash Tub, x=5..21, y=8..14): Filled with Warm Soapy Cyan Wash Water & Foam Suds!
    c.stroke_rect(5, 8, 21, 14, st[0])
    c.fill_rect(6, 9, 20, 10, st[2])    # 3/4 inner north stainless basin wall above waterline
    c.vline(6, 9, 13, st[3])            # inner west wall
    # Soapy wash water surface (y=11..13) with white soap suds clusters & submerged plate rim!
    c.fill_rect(6, 11, 20, 13, gl[5])
    c.hline(7, 19, 11, gl[6])
    for fx, fy in ((7, 11), (8, 11), (9, 12), (15, 11), (16, 12), (17, 11), (12, 13)):
        c.set(fx, fy, wh[6])            # fluffy white dish-soap bubbles!
    c.hline(10, 13, 12, rd[4])          # edge of a red ramen bowl soaking in soapy water!

    # Basin 2 (Center Rinse Tub, x=25..41, y=8..14): Brushed-Steel Rinse Basin + Running Water Splash!
    c.stroke_rect(25, 8, 41, 14, st[0])
    c.fill_rect(26, 9, 40, 11, st[2])   # 3px 3/4 inner north stainless wall!
    c.hline(26, 40, 9, st[1])           # shadow directly under north basin lip
    c.fill_rect(26, 12, 40, 13, st[3])  # wet brushed-steel basin floor
    c.set(33, 12, kr[1])                # center stainless basket strainer drain
    c.set(34, 12, st[1])
    # Swirling rinse-water puddle & splash around drain!
    c.hline(29, 32, 12, gl[6])
    c.set(30, 13, wh[6])
    c.set(32, 13, gl[5])

    # 5. High Arched Chrome Gooseneck Pre-Rinse Faucet, Dish Soap & Green Scrub Sponge!
    # Chrome wall-mount mixing manifold on splashback between basins (x=21..25, y=4..7)
    c.fill_rect(21, 5, 25, 7, cw[5])
    c.set(20, 5, rd[4])                 # hot water red lever wing
    c.set(26, 5, bl[4])                 # cold water blue lever wing
    # Tall graceful gooseneck pipe rising to y=0..1 and curving right over Basin 2 (x=23..30, y=0..7)!
    c.vline(23, 1, 5, st[1])
    c.vline(24, 1, 5, cw[5])
    c.hline(24, 29, 0, st[1])
    c.hline(24, 29, 1, wh[6])
    c.vline(29, 1, 5, cw[5])
    c.vline(30, 1, 5, st[2])
    # Chrome spray nozzle head at (29..30, y=5..6) + sparkling stream of water falling into Basin 2!
    c.fill_rect(28, 5, 31, 6, st[4])
    c.hline(28, 31, 5, cw[5])
    c.vline(29, 7, 12, wh[6])           # bright running water jet!
    c.vline(30, 7, 11, gl[6])

    # Orange dish-soap pump bottle on rear ledge (x=17..18, y=2..6)
    c.fill_rect(17, 3, 18, 6, or_[4])
    c.set(17, 3, or_[5])
    c.hline(17, 19, 2, wh[6])           # white pump spout

    # Iconic Bright Green-and-Yellow Kitchen Scrub Sponge resting on center basin divider (x=22..24, y=13..15)!
    c.fill_rect(22, 13, 24, 14, gr[4])
    c.set(22, 13, gr[5])
    c.hline(22, 24, 15, yl[5])          # yellow foam layer under green abrasive pad!

    # 6. Right Drainboard (x=44..59, y=4..15): Sloped Drain Grooves + Stainless Wire Dish Drying Rack!
    # Grooved drainboard channels visible under wire rack
    for gy in (9, 11, 13):
        c.hline(45, 58, gy, st[3])
    # Wire dish drying basket frame (x=45..59, y=5..14)
    c.stroke_rect(45, 7, 59, 14, st[2])
    c.hline(45, 59, 14, cw[5])          # bright front stainless wire rail
    # Vertically slotted clean white ceramic plates (x=46..52, y=4..13)
    for px in (47, 49, 51):
        c.vline(px, 4, 12, wh[6])
        c.vline(px + 1, 5, 13, cw[3])
    # Vertically tilted clean red-trimmed ramen donburi bowls drying on right side of rack (x=54..58, y=5..13)
    for rx in (54, 57):
        c.vline(rx, 5, 12, rd[3])
        c.vline(rx + 1, 5, 12, wh[6])
        c.set(rx, 5, rd[4])

    c.save("jp-j13-comm-double-sink")


# ==============================================================================
# 4. jp-j13-comm-fridge-tall (48x48, 3x3, Class A)
# Tall gleaming industrial 4-door stainless-steel Japanese commercial kitchen
# upright refrigerator-freezer with digital temperature readout.
# ==============================================================================
def gen_comm_fridge_tall() -> None:
    c = Canvas(48, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    gl = P["glass"]
    gr = P["green"]
    bl = P["blue"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    pv = P["pavement"]

    # 1. Ground contact shadow & 4 short heavy-duty stainless leveling legs/casters
    c.shadow_rect(5, 43, 43, 47, pv[0], pv[1])
    for lx in (7, 18, 28, 38):
        _draw_steel_leg(c, lx, 42, 45, rear=False)

    # 2. Strict Class A Orthographic Upright Cabinet Roof (x=5..42, y=2..9 -> 8px deep 3/4 top!)
    _draw_top_plane(c, 5, 2, 42, 9, st[0], st[3], st[4], st[5], cw[5], st[1], sheen=True)
    # Rooftop commercial compressor heat-exhaust cowl / condenser shroud detail on 3/4 roof (x=10..27, y=3..6)
    c.fill_rect(10, 3, 27, 6, st[3])
    c.stroke_rect(10, 3, 27, 6, st[1])
    c.hline(11, 26, 4, cw[4])
    for vx in range(12, 26, 3):
        c.set(vx, 5, kr[1])

    # 3. Upper Compressor Fascia & Glowing Digital LED Temperature Readout (x=5..42, y=10..15)
    c.fill_rect(5, 10, 42, 15, st[4])
    c.stroke_rect(5, 10, 42, 15, st[0])
    c.hline(6, 41, 10, cw[4])
    # Horizontal brushed condenser louver vents on left (x=8..25, y=11..14)
    for ly in (11, 13, 14):
        c.hline(8, 25, ly, st[1])
    c.hline(8, 25, 12, cw[4])
    # Hoshizaki-style blue/white emblem badge (x=7..8, y=11..12)
    c.set(7, 12, bl[4])

    # Black Digital Temperature Controller Panel on Right (x=28..40, y=11..14)
    c.fill_rect(28, 11, 40, 14, kr[0])
    c.stroke_rect(28, 11, 40, 14, st[2])
    # Freezer temp readout `-18` in crisp glowing emerald green (left window)
    c.set(30, 12, gr[5])
    c.vline(31, 12, 13, gr[5])
    c.fill_rect(33, 12, 34, 13, gr[5])
    # Chiller temp readout `03` in bright cyan-blue (right window) + red defrost LED!
    c.fill_rect(36, 12, 37, 13, gl[6])
    c.set(39, 12, rd[4])
    c.set(39, 13, or_[4])

    # 4. Main 4-Door (2x2 Split) Gleaming Brushed-Stainless Cabinet Front (x=5..42, y=16..42)
    c.fill_rect(5, 16, 42, 42, st[2])
    c.stroke_rect(5, 16, 42, 42, st[0])
    # Center vertical & horizontal stainless mullions
    c.fill_rect(23, 16, 24, 41, st[3])
    c.hline(6, 41, 29, st[3])
    c.hline(6, 41, 28, st[0])

    def draw_fridge_door(dx1: int, dy1: int, dx2: int, dy2: int, side: str) -> None:
        # Dark magnetic rubber gasket seal frame
        c.stroke_rect(dx1, dy1, dx2, dy2, st[1])
        # Brushed-stainless door skin with diagonal metallic sheen bands!
        for y in range(dy1 + 1, dy2):
            for x in range(dx1 + 1, dx2):
                diag = (x - dx1) + (y - dy1)
                if diag in (5, 6, 7):
                    col = cw[5] if diag == 6 else cw[4]
                elif diag in (3, 4, 8, 9, 10):
                    col = st[5]
                elif diag > 17:
                    col = st[3]
                else:
                    col = st[4]
                c.set(x, y, col)
        # Crisp top & left bevel highlights on convex insulated stainless door
        c.hline(dx1 + 1, dx2 - 1, dy1 + 1, cw[5])
        c.vline(dx1 + 1, dy1 + 1, dy2 - 1, cw[4])
        c.hline(dx1 + 1, dx2 - 1, dy2 - 1, st[2])

        # Full-height recessed vertical pocket grab handle near center mullion
        hx = dx2 - 2 if side == "left" else dx1 + 1
        c.vline(hx, dy1 + 2, dy2 - 2, kr[0])
        c.vline(hx + (1 if side == "left" else -1), dy1 + 2, dy2 - 2, cw[5])

        # Heavy outer commercial pivot hinges
        hinge_x = dx1 - 1 if side == "left" else dx2 + 1
        for hy in (dy1 + 2, dy2 - 2):
            c.set(hinge_x, hy, cw[5])
            c.set(hinge_x, hy + 1, st[1])

    # Draw all 4 gleaming doors:
    draw_fridge_door(7, 17, 22, 27, "left")   # Upper-Left (Freezer Zone)
    draw_fridge_door(25, 17, 40, 27, "right")  # Upper-Right (Chiller Zone)
    draw_fridge_door(7, 30, 22, 40, "left")   # Lower-Left
    draw_fridge_door(25, 30, 40, 40, "right")  # Lower-Right

    # Authentic Japanese commercial kitchen door details:
    # 1) Blue "冷凍" (Freezer) magnetic zone sticker on Upper-Left door (x=10..14, y=19..20)
    c.fill_rect(10, 19, 14, 20, bl[3])
    c.hline(11, 13, 19, wh[6])
    # 2) Magnetic HACCP temperature/inventory clipboard hanging on Upper-Right door (x=31..36, y=19..24)
    c.fill_rect(31, 19, 36, 24, wh[6])
    c.hline(32, 35, 19, rd[4])  # red magnetic clip at top
    c.hline(32, 35, 21, st[3])  # Tiny ruled inventory lines
    c.hline(32, 34, 23, st[3])
    # 3) Yellow caution / allergen magnet dot on Lower-Left door
    c.fill_rect(10, 32, 12, 33, yl[5])
    c.set(11, 32, rd[3])

    c.save("jp-j13-comm-fridge-tall")


# ==============================================================================
# 5. jp-j13-comm-prep-table (64x32, 4x2, Class B)
# Commercial stainless kitchen worktable topped with white cutting board,
# chef knives, metal mixing bowls and stacked prep trays underneath.
# ==============================================================================
def gen_comm_prep_table() -> None:
    c = Canvas(64, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    gr = P["green"]
    fl = P["foliage"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    pv = P["pavement"]

    # 1. Ground contact shadow under 64px commercial stainless worktable
    c.shadow_rect(3, 26, 61, 30, pv[0], pv[1])

    # 2. Rear Legs, Lower Stainless Undershelf & Stacked Gastronorm Prep Trays Underneath! (y=18..29)
    for rlx in (7, 32, 55):
        _draw_steel_leg(c, rlx, 18, 27, rear=True)

    # Full-width lower stainless undershelf (x=5..58, y=24..26)
    c.fill_rect(5, 24, 58, 25, st[3])
    c.hline(5, 58, 24, st[5])
    c.hline(5, 58, 26, st[0])

    # Stacked Stainless Prep Batts / Gastronorm Trays on Lower Shelf (left & center, y=19..24)
    # Stack 1 (x=8..21): 3 stacked gleaming stainless hotel pans (`バット`)
    for py, hi_c in ((19, cw[5]), (21, st[5]), (23, cw[4])):
        c.fill_rect(8, py, 21, py + 1, st[3])
        c.hline(8, 21, py, hi_c)
        c.vline(8, py, py + 1, st[0])
        c.vline(21, py, py + 1, st[0])
    # Stack 2 (x=23..30): deeper stainless 1/3 gastronorm container
    c.fill_rect(23, 20, 30, 24, st[4])
    c.stroke_rect(23, 20, 30, 24, st[1])
    c.hline(23, 30, 20, cw[5])

    # Stack 3 & 4 (right half, x=35..55): White Polypropylene Ingredient Prep Boxes with Blue & Red Lids!
    c.fill_rect(35, 20, 45, 24, wh[5])
    c.stroke_rect(35, 20, 45, 24, cw[2])
    c.hline(35, 45, 20, bl[4])  # blue food-safety lid (seafood/fish)
    c.hline(35, 45, 22, rd[4])  # stacked 2nd lid seam (meat)

    c.fill_rect(47, 21, 55, 24, wh[6])
    c.hline(47, 55, 21, gr[4])  # green lid (vegetables)

    # 3 Front Tubular Stainless Legs (x=3, 30, 58)
    for flx in (3, 30, 58):
        _draw_steel_leg(c, flx, 18, 29, rear=False)

    # 3. Main Deep 11px 3/4 Brushed-Stainless Worktop & Slim Rear Backsplash + Knife Rack!
    # Slim rear stainless curb riser (x=2..61, y=4..6)
    c.fill_rect(2, 4, 61, 6, st[4])
    c.stroke_rect(2, 4, 61, 6, st[0])
    c.hline(3, 60, 5, cw[5])

    # Deep 3/4 Brushed-Stainless Prep Worktop (x=2..61, y=6..16 -> 11px deep!)
    _draw_top_plane(c, 2, 6, 61, 16, st[0], st[3], st[4], st[5], cw[5], st[1], sheen=True)
    # Under-top stainless box apron channel (x=3..60, y=17..18)
    c.fill_rect(3, 17, 60, 18, st[3])
    c.stroke_rect(3, 17, 60, 18, st[0])
    c.hline(4, 59, 17, st[4])

    # 4. Rear-Center Slotted Stainless & Wood Commercial Knife Rack Block (`包丁差し`, x=26..37, y=1..9)
    c.fill_rect(26, 4, 37, 9, st[2])
    c.stroke_rect(26, 4, 37, 9, st[0])
    c.hline(27, 36, 4, cw[5])  # top slotted stainless knife guard plate
    c.hline(27, 36, 5, cd[4])  # hygienic wooden/resin slot insert
    # 3 Upright Chef Knives slotted into the knife rack (handles + gleaming bolsters sticking up y=1..4, blades visible through open front frame y=6..8!):
    for kx, h_col in ((28, kr[1]), (31, dw[2]), (34, cd[5])):
        c.fill_rect(kx, 1, kx + 1, 3, h_col)     # knife handle above slot
        c.set(kx, 2, cw[5])                      # metallic handle rivet
        c.vline(kx, 6, 8, wh[6])                 # gleaming Japanese steel blade inside open-frame rack!
        c.vline(kx + 1, 6, 8, st[4])

    # 5. LEFT WORKTOP (x=6..24, y=8..14): Thick White Polyethylene Cutting Board, Chopped Scallions & Chef's Gyuto Knife!
    c.fill_rect(6, 8, 24, 13, wh[6])
    c.hline(6, 24, 14, cw[3])                    # thick 1px front bevel of commercial cutting board
    c.vline(6, 8, 14, cw[4])
    c.vline(24, 8, 14, cw[3])
    c.hline(7, 10, 8, gr[4])                     # green HACCP vegetable color-code corner strip on board!
    # Freshly sliced emerald-green scallions (negi) & julienned carrot pile on left half of board!
    c.fill_rect(8, 10, 13, 12, gr[4])
    c.set(9, 10, gr[5])
    c.set(11, 11, fl[6])
    c.set(12, 10, gr[3])
    c.set(13, 12, or_[4])                        # tiny carrot garnish julienne
    # Gleaming Japanese Gyuto Chef Knife resting horizontally/diagonally on right side of cutting board (x=15..23, y=10..12)
    c.fill_rect(15, 10, 19, 11, cw[5])           # wide tapered steel blade
    c.hline(15, 19, 10, wh[6])                   # razor edge highlight
    c.set(14, 11, wh[6])                         # sharp pointed tip
    c.hline(20, 23, 11, kr[0])                   # riveted black pakkawood handle
    c.set(21, 11, cw[4])

    # 6. RIGHT WORKTOP (x=39..59, y=5..13): Gleaming Stainless Mixing Bowls & Lidded Yakumi Pan Box!
    # Large stainless mixing bowl (cx=43.5, cy=10.0) filled with golden beaten tamago egg / batter + wire whisk!
    c.fill_ellipse(43.5, 10.5, 4.5, 2.6, st[0])
    c.fill_ellipse(43.5, 10.2, 3.9, 2.2, st[4])
    c.fill_ellipse(43.5, 9.6, 3.3, 1.6, cw[5])
    c.fill_ellipse(43.5, 9.7, 2.5, 1.1, yl[5])   # golden beaten egg mixture inside bowl
    c.set(43, 9, cr[6])
    c.set(44, 10, or_[4])
    c.line(45, 9, 48, 7, cw[5])                  # stainless balloon whisk handle resting on rim!

    # Smaller polished stainless mixing bowl beside it (cx=50.5, cy=11.2)
    c.fill_ellipse(50.5, 11.4, 2.8, 1.8, st[0])
    c.fill_ellipse(50.5, 11.0, 2.2, 1.3, cw[5])
    c.hline(50, 51, 11, fl[5])                   # prepped green cabbage/herbs inside

    # Rectangular 3-pan stainless yakumi (mise-en-place) condiment box at far right (x=54..59, y=6..13)
    c.fill_rect(54, 6, 59, 13, st[4])
    c.stroke_rect(54, 6, 59, 13, st[1])
    c.hline(55, 58, 7, cw[5])
    c.hline(55, 58, 9, st[2])                    # pan lid division seam
    c.hline(55, 58, 11, st[2])

    c.save("jp-j13-comm-prep-table")


# ==============================================================================
# 6. jp-j13-comm-rice-warmer (48x32, 3x2, Class B)
# Japanese diner stainless counter holding a huge commercial gas rice cooker
# beside a wood-grain electric rice warmer jar and wooden shamoji paddle.
# ==============================================================================
def gen_comm_rice_warmer() -> None:
    c = Canvas(48, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    gl = P["glass"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    pv = P["pavement"]

    # 1. Ground contact shadow under low commercial rice-station stainless stand
    c.shadow_rect(3, 26, 45, 30, pv[0], pv[1])

    # 2. Low Heavy-Duty Stainless Equipment Counter Stand (x=2..45, y=13..29)
    for rlx in (7, 39):
        _draw_steel_leg(c, rlx, 20, 27, rear=True)

    # Lower stainless shelf (x=5..42, y=25..27) holding a 30kg Kraft Paper Japanese Rice Sack & Colander!
    c.fill_rect(5, 25, 42, 26, st[3])
    c.hline(5, 42, 25, st[5])
    c.hline(5, 42, 27, st[0])
    # Plump 30kg Koshihikari kraft-paper rice bag stored on lower left (x=7..21, y=21..25)
    c.fill_rect(7, 21, 21, 25, cr[4])
    c.hline(8, 20, 21, cr[5])
    c.vline(7, 22, 25, cd[3])
    c.hline(10, 17, 23, rd[3])   # traditional red rice-brand band on kraft sack
    c.set(13, 22, gr[3])         # green rice-ear emblem
    # Nested aluminum rice-washing colander bowl on lower right (x=28..38, y=22..25)
    c.fill_rect(28, 22, 38, 25, st[4])
    c.hline(28, 38, 22, cw[5])
    c.hline(29, 37, 24, st[2])

    # Front stainless legs (x=3, 42)
    for flx in (3, 42):
        _draw_steel_leg(c, flx, 20, 29, rear=False)

    # Deep 8px 3/4 Brushed-Stainless Equipment Table Deck (x=2..45, y=13..20)
    _draw_top_plane(c, 2, 13, 45, 20, st[0], st[3], st[4], st[5], cw[5], st[1], sheen=True)

    # 3. LEFT (x=5..23, y=2..17): Huge Commercial Gas Rice Cooker (業務用ガス炊飯器 — Rinnai/Paloma 5-Sho!)
    # Dark cast-iron commercial gas burner shroud base sitting on counter (x=7..21, y=14..17)
    c.fill_rect(7, 14, 21, 17, kr[1])
    c.stroke_rect(7, 14, 21, 17, kr[0])
    c.hline(8, 20, 15, kr[3])
    # Front piezo gas ignition lever (red) & pilot flame peephole (glowing cyan-blue!)
    c.fill_rect(12, 15, 13, 17, rd[4])
    c.set(15, 16, gl[6])         # visible blue gas pilot flame!
    c.set(17, 16, cw[4])         # gas simmer dial

    # Wide white-enamel & brushed-silver cylindrical cooker pot drum (x=6..22, y=6..14)
    c.fill_rect(6, 7, 22, 14, wh[5])
    c.vline(6, 7, 14, st[1])
    c.vline(22, 7, 14, st[1])
    c.vline(7, 7, 14, wh[6])     # left cylinder highlight bar
    c.vline(8, 7, 14, wh[6])
    c.vline(20, 7, 14, cw[3])    # right cylinder shade
    c.vline(21, 7, 14, cw[2])
    c.hline(7, 21, 14, st[2])
    # Red/silver commercial manufacturer badge plaque on front of cooker drum
    c.fill_rect(12, 10, 16, 11, rd[3])
    c.set(13, 10, wh[6])
    # Heavy black heat-resistant side bail handles sticking out at x=4..5 and x=23..24 (y=9..11)
    c.fill_rect(4, 9, 5, 10, kr[0])
    c.set(4, 9, kr[3])
    c.fill_rect(23, 9, 24, 10, kr[0])

    # >=6px Deep 3/4 Domed Brushed-Aluminum Lid Cap (x=6..22, y=3..8) + Top Black Bridge Handle!
    c.fill_ellipse(14.0, 6.0, 8.2, 2.6, st[0])
    c.fill_ellipse(14.0, 5.7, 7.5, 2.2, st[4])
    c.fill_ellipse(14.0, 5.3, 6.2, 1.7, cw[5])
    c.hline(10, 16, 4, wh[6])    # gleaming aluminum dome specular
    # Black phenolic bridge handle across center of lid (x=11..17, y=2..4)
    c.hline(11, 17, 2, kr[2])
    c.hline(11, 17, 3, kr[0])
    c.set(11, 4, kr[0])
    c.set(17, 4, kr[0])
    # Tiny steam vent cap + 2 crisp white steam pixels
    c.set(19, 4, st[1])
    c.set(19, 2, wh[6])
    c.set(20, 1, cw[5])

    # 4. RIGHT (x=26..43, y=4..17): Retro Wood-Grain Electric Rice Warmer Jar (業務用木目調保温ジャー) & Shamoji!
    # Cylindrical warm faux-mahogany/teak wood-grain insulated body (x=27..41, y=7..17)
    c.fill_rect(27, 8, 41, 16, wd[4])
    c.vline(27, 8, 16, dw[0])
    c.vline(41, 8, 16, dw[0])
    # Rich curved vertical wood-grain shading across the drum
    c.vline(28, 8, 16, cd[5])
    c.vline(29, 8, 16, fw[4])
    c.vline(30, 8, 16, fw[5])    # warm glossy woodgrain highlight stripe!
    c.vline(33, 8, 16, wd[3])    # subtle dark wood grain streak
    c.vline(37, 8, 16, wd[3])
    c.vline(39, 8, 16, dw[3])
    c.vline(40, 8, 16, dw[2])
    # Brushed-stainless bottom base ring (y=16..17)
    c.hline(28, 40, 16, st[4])
    c.hline(27, 41, 17, st[0])
    c.set(29, 16, cw[5])
    # Front "Keep Warm" (保温) silver/orange indicator badge at bottom-center (x=33..35, y=13..15)
    c.fill_rect(33, 13, 35, 15, st[2])
    c.set(34, 14, or_[5])        # warm glowing amber keep-warm lamp!

    # >=6px Deep 3/4 Hinged Brushed-Stainless & Dark-Brown Rim Lid (x=27..41, y=4..9)
    c.fill_ellipse(34.0, 6.8, 7.2, 2.5, dw[0])
    c.fill_ellipse(34.0, 6.6, 6.5, 2.0, st[4])
    c.fill_ellipse(34.0, 6.3, 5.2, 1.5, cw[5])
    c.hline(31, 35, 5, wh[6])
    # Front white/silver push-button lid release latch (x=33..35, y=8..9)
    c.fill_rect(33, 8, 35, 9, cw[5])
    c.set(34, 8, wh[6])

    # Wooden Shamoji Rice Paddle (`しゃもじ`) Seated in Side Holder Cup on Right of Warmer (x=41..44, y=7..14)!
    c.fill_rect(41, 11, 43, 14, wh[5])  # white plastic side shamoji holder cup
    c.hline(41, 43, 11, cw[3])
    # Pale hinoki wooden shamoji paddle head sticking up (x=42..44, y=7..10) + handle in cup
    c.fill_rect(42, 7, 44, 9, cr[6])
    c.set(44, 7, cr[5])
    c.set(44, 9, cd[5])
    c.vline(43, 10, 11, cd[5])

    c.save("jp-j13-comm-rice-warmer")


# ==============================================================================
# 7. jp-j13-comm-dish-rack (48x48, 3x3, Class A)
# Open stainless wire kitchen storage shelving stacked neatly with red-trimmed
# ramen bowls, ceramic donburi, lacquer trays and sake carafes.
# ==============================================================================
def gen_comm_dish_rack() -> None:
    c = Canvas(48, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    bl = P["blue"]
    nv = P["navy"]
    md = P["midori"]
    ch = P["cha"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    sw = P["straw"]
    pv = P["pavement"]

    # 1. Ground contact shadow under open 4-tier commercial wire shelving unit
    c.shadow_rect(4, 43, 44, 47, pv[0], pv[1])

    # 2. Rear Vertical Stainless Chrome Posts Drawn First (x=7..8 and x=39..40, y=3..43)
    for rpx in (7, 39):
        c.vline(rpx, 3, 43, st[1])
        c.vline(rpx + 1, 3, 43, st[3])

    def draw_wire_shelf(y_back: int, y_front: int) -> None:
        """
        Draws an orthographic 3/4 commercial stainless Erecta wire-grid shelf deck
        from y_back..y_front (with visible open wire slats & double chrome front truss!).
        """
        # Back & side perimeter wire frame
        c.hline(5, 42, y_back, st[2])
        c.line(7, y_back, 4, y_front - 1, st[3])
        c.line(40, y_back, 43, y_front - 1, st[2])
        # Interior 3/4 wire-mesh deck lines
        for wy in range(y_back + 1, y_front - 1):
            c.hline(5, 42, wy, st[3] if (wy % 2 == 0) else st[2])
            for wx in range(8, 41, 3):
                c.set(wx, wy, cw[4] if wy == y_back + 1 else st[4])
        # Gleaming double-wire chrome front truss edge (y_front-1 .. y_front)
        c.hline(4, 43, y_front - 1, cw[5])
        c.hline(4, 43, y_front, st[1])
        for wx in range(7, 42, 4):
            c.set(wx, y_front, st[4])  # zig-zag wire truss glints

    # ==========================================================================
    # TIER 1 (Bottom Shelf: y=38..42, items y=32..40) — Sake Carafes (Tokkuri), Ochoko & Cedar Masu!
    # ==========================================================================
    draw_wire_shelf(38, 42)
    # Grey commercial dishwasher glass-rack tray holding 4 ceramic Sake Tokkuri Carafes (x=8..24, y=33..40)
    c.fill_rect(8, 38, 24, 40, st[2])
    for tx, band_col in ((10, bl[3]), (14, nv[3]), (18, bl[4]), (22, rd[3])):
        # Bulbous ceramic tokkuri body + narrow pouring neck + flared lip!
        c.fill_rect(tx - 1, 36, tx + 1, 39, wh[6])
        c.hline(tx - 1, tx + 1, 37, band_col)  # traditional cobalt/crimson band
        c.set(tx + 1, 38, cw[3])
        c.set(tx, 35, cw[4])                   # narrow neck
        c.hline(tx - 1, tx + 1, 34, wh[6])     # flared sake carafe mouth!

    # Neat little rows of stacked ceramic Ochoko sake cups (x=26..31, y=35..40)
    for ox in (26, 29):
        c.fill_rect(ox, 35, ox + 1, 39, wh[6])
        c.set(ox, 36, bl[4])
        c.set(ox + 1, 38, bl[3])

    # Stacked square Hinoki Cedar Masu sake boxes on bottom-right (x=33..40, y=34..40)
    for mx, my in ((33, 36), (37, 36), (35, 33)):
        c.fill_rect(mx, my, mx + 3, my + 3, cd[5])
        c.stroke_rect(mx, my, mx + 3, my + 3, dw[1])
        c.hline(mx + 1, mx + 2, my, cd[6])

    # ==========================================================================
    # TIER 2 (Lower-Mid Shelf: y=27..31, items y=21..29) — Ceramic Donburi Bowls & Izakaya Plates!
    # ==========================================================================
    draw_wire_shelf(27, 31)
    # Left (x=8..16, y=21..29): Stack of Indigo-and-White Porcelain Katsudon / Gyudon Donburi Bowls!
    for by in (26, 24, 22):
        c.fill_rect(9, by, 15, by + 2, wh[6])
        c.hline(9, by + 15 - 9, by + 1, nv[3])  # cobalt blue kimono pattern stripe
        c.set(8, by, wh[6])
        c.set(16, by, cw[4])
    c.hline(9, 15, 21, cw[4])                   # 3/4 elliptical top bowl opening

    # Center (x=18..29, y=22..29): Two crisp stacks of flat Celadon-Green & Cream Ceramic Plates!
    for py in range(28, 22, -2):
        c.hline(19, 23, py, md[6])
        c.hline(19, 23, py + 1, md[3])
    c.hline(20, 22, 22, wh[6])                  # celadon glaze highlight on top plate
    for py in range(28, 23, -2):
        c.hline(25, 29, py, cr[6])
        c.hline(25, 29, py + 1, cd[3])

    # Right (x=31..40, y=22..29): Nested Dark-Glazed Stoneware Miso / Nabeyaki Bowls!
    for by in (26, 24, 22):
        c.fill_rect(32, by, 39, by + 2, ch[2])
        c.hline(32, 39, by, ch[5])
        c.set(33, by, cr[5])                    # artisanal drip glaze accent

    # ==========================================================================
    # TIER 3 (Upper-Mid Shelf: y=15..19, items y=9..17) — Iconic Red-Trimmed Ramen Bowls!
    # ==========================================================================
    draw_wire_shelf(15, 19)
    # Stack 1 & Stack 2 (x=8..16 & x=18..26, y=9..17): Classic Crimson-Red & White Ramen Donburi Stacks!
    for bx in (8, 18):
        for by in (14, 12, 10):
            # Flared ramen bowl profile with crimson body, snowy white rim & gold thunder-scroll accent!
            c.hline(bx + 1, bx + 7, by + 2, rd[2])
            c.hline(bx, bx + 8, by + 1, rd[3])
            c.set(bx + 1, by + 1, rd[4])
            c.hline(bx, bx + 8, by, wh[6])      # crisp white ramen bowl rim
            c.set(bx + 4, by + 1, yl[5])        # tiny gold-yellow中華 motif glint!
        # 3/4 oval hollow inside topmost ramen bowl (by=9..10)
        c.hline(bx + 1, bx + 7, 9, rd[4])
        c.hline(bx + 2, bx + 6, 10, wh[5])

    # Stack 3 (x=28..35, y=10..17): White Porcelain Shio/Tonkotsu Ramen Bowls with Blue Rim Band!
    for by in (14, 12, 10):
        c.hline(29, 34, by + 2, cw[3])
        c.hline(28, 35, by + 1, wh[6])
        c.hline(28, 35, by, bl[3])
    c.hline(29, 34, 9, wh[6])

    # Small stainless caddy of white ceramic Renge ramen soup spoons on right (x=37..40, y=11..17)
    c.fill_rect(37, 13, 40, 17, st[3])
    c.stroke_rect(37, 13, 40, 17, st[1])
    for sx in (37, 39):
        c.vline(sx, 11, 13, wh[6])              # white ceramic spoon handles sticking up!

    # ==========================================================================
    # TIER 4 (Top Class A 3/4 Shelf Plane: y=3..9 — Full 7px 3/4 Top Deck Clearly Visible!)
    # ==========================================================================
    draw_wire_shelf(3, 9)
    # Neat low stacks sitting ON the top 3/4 wire deck while keeping front/side 3/4 shelf plane crisp:
    # Left (x=9..19, y=2..7): Stack of Black-and-Vermilion Lacquer Serving Trays (`お盆`)!
    c.fill_rect(9, 4, 19, 7, kr[0])
    c.fill_rect(10, 2, 18, 5, rd[3])            # vermilion-red lacquer top tray interior!
    c.stroke_rect(9, 2, 19, 5, kr[1])
    c.hline(10, 18, 3, rd[4])                   # glossy lacquer reflection

    # Center (x=22..30, y=2..7): Stacked Woven Bamboo Zaru Noodle Strainer Trays!
    c.fill_rect(22, 3, 30, 7, sw[2])
    c.fill_rect(22, 2, 30, 5, sw[4])
    c.stroke_rect(22, 2, 30, 5, wd[3])
    c.hline(23, 29, 3, sw[5])

    # Right (x=33..39, y=2..7): Folded Crisp White Kitchen Towels / Oshibori Stack!
    c.fill_rect(33, 3, 39, 7, cw[3])
    c.fill_rect(33, 2, 39, 5, wh[6])
    c.hline(33, 39, 5, bl[4])                   # classic blue border stripe on Japanese kitchen cloth

    # 3. Front Gleaming Stainless Vertical Corner Posts Drawn Over Shelf Corners (x=4..5 & x=42..43, y=7..45)
    for fpx in (4, 42):
        c.vline(fpx, 7, 44, st[0])
        c.vline(fpx + 1, 7, 44, cw[5])
        # Top chrome post cap at y=7 and black leveling foot at y=45
        c.hline(fpx, fpx + 1, 7, wh[6])
        c.hline(fpx, fpx + 1, 45, kr[0])
        # Horizontal shelf collar rings along post
        for ry in (9, 19, 31, 42):
            c.set(fpx + 1, ry, st[3])

    c.save("jp-j13-comm-dish-rack")


# ==============================================================================
# 8. jp-j13-comm-oil-soy-tins (48x32, 3x2, Class B)
# Restaurant pantry cluster of shiny square 18-liter Japanese ittokan tin cans
# of cooking oil and soy sauce beside a white plastic miso tub.
# ==============================================================================
def gen_comm_oil_soy_tins() -> None:
    c = Canvas(48, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    pv = P["pavement"]

    # 1. Ground contact shadow under pantry cluster & wooden floor duckboard
    c.shadow_rect(3, 25, 45, 30, pv[0], pv[1])

    # Low Cedar Kitchen Pantry Duckboard (`すのこ`, x=3..31, y=24..28) keeping metal tins off wet concrete!
    c.fill_rect(3, 25, 31, 27, cd[4])
    c.stroke_rect(3, 25, 31, 28, dw[0])
    for sx in range(6, 30, 4):
        c.vline(sx, 25, 27, dw[2])
        c.vline(sx + 1, 25, 27, cd[6])

    def draw_ittokan_tin(
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        body_mode: str,
        cap_col: RGBA,
    ) -> None:
        """
        Draws an authentic square 18-liter Japanese commercial metal tin (`一斗缶 / 18L缶`)
        with a crisp >=6px orthographic 3/4 stamped metal top lid, wire carry handle,
        corner screw-cap pouring spout, and ribbed vertical tin body.
        """
        # 6px 3/4 square stamped-steel top plane (y1 .. y1+5)
        _draw_top_plane(c, x1, y1, x2, y1 + 5, st[0], st[3], st[4], st[5], cw[5], st[1], sheen=True)
        # Recessed inner lid stamp ring & wire bail handle lying flat in center
        c.stroke_rect(x1 + 2, y1 + 1, x2 - 2, y1 + 3, st[3])
        cx_t = (x1 + x2) // 2
        c.hline(cx_t - 1, cx_t + 1, y1 + 2, wh[6])  # wire carry ring glint
        # Raised round colored pouring spout cap in front-right or back-right corner of lid!
        c.fill_rect(x2 - 3, y1 + 1, x2 - 2, y1 + 2, cap_col)
        c.set(x2 - 3, y1 + 1, wh[6] if cap_col == cw[5] else cap_col)

        # Vertical tin body (y1+6 .. y2)
        c.fill_rect(x1, y1 + 6, x2, y2, st[4])
        c.stroke_rect(x1, y1 + 6, x2, y2, st[0])
        # Metallic vertical left edge specular highlight & right shade
        c.vline(x1 + 1, y1 + 6, y2 - 1, cw[5])
        c.vline(x1 + 2, y1 + 6, y2 - 1, st[5])
        c.vline(x2 - 1, y1 + 6, y2 - 1, st[2])
        # Stamped horizontal stiffening corrugation ribs on metal can
        for ry in (y1 + 8, y2 - 2):
            c.hline(x1 + 1, x2 - 1, ry, st[2])
            c.hline(x1 + 1, x2 - 2, ry + 1, cw[4])

        if body_mode == "salad_oil":
            # Bright Yellow-and-Red Commercial Tempura/Salad Cooking Oil Wrap Label!
            ly1, ly2 = y1 + 9, y2 - 3
            c.fill_rect(x1 + 1, ly1, x2 - 1, ly2, yl[4])
            c.vline(x1 + 1, ly1, ly2, yl[5])
            c.hline(x1 + 1, x2 - 1, ly1, rd[3])
            c.hline(x1 + 1, x2 - 1, ly2, rd[3])
            # Bold crimson sun/droplet emblem & kanji strokes in center
            c.fill_rect(cx_t - 1, ly1 + 2, cx_t + 1, ly1 + 4, rd[4])
            c.set(cx_t, ly1 + 2, wh[6])
        elif body_mode == "soy_sauce":
            # Rich Crimson-Enamel Traditional Commercial Koikuchi Soy Sauce (`特選醤油`) Tin!
            ly1, ly2 = y1 + 7, y2 - 2
            c.fill_rect(x1 + 1, ly1, x2 - 1, ly2, rd[2])
            c.vline(x1 + 1, ly1, ly2, rd[4])
            c.vline(x1 + 2, ly1, ly2, rd[3])
            c.vline(x2 - 1, ly1, ly2, rd[1])
            # Crisp white diamond brewery crest (`亀甲` / `丸`) with black kanji mark inside!
            cy_l = (ly1 + ly2) // 2
            c.fill_rect(cx_t - 2, cy_l - 1, cx_t + 2, cy_l + 1, wh[6])
            c.hline(cx_t - 1, cx_t + 1, cy_l - 2, wh[6])
            c.hline(cx_t - 1, cx_t + 1, cy_l + 2, wh[6])
            c.vline(cx_t, cy_l - 1, cy_l + 1, kr[0])
            c.hline(cx_t - 1, cx_t + 1, cy_l, rd[3])
        elif body_mode == "sesame_oil":
            # Warm Amber-Gold Roasted Sesame Oil (`純正ごま油`) Commercial Tin in Rear-Right!
            ly1, ly2 = y1 + 8, y2 - 2
            c.fill_rect(x1 + 1, ly1, x2 - 1, ly2, or_[3])
            c.vline(x1 + 1, ly1, ly2, or_[5])
            c.hline(x1 + 2, x2 - 2, ly1 + 2, yl[5])
            c.hline(x1 + 2, x2 - 2, ly1 + 4, rd[2])

    # 2. Back-Right Tin (x=25..36, y=2..21): Roasted Sesame Oil 18L Tin (overlapping behind soy & miso!)
    draw_ittokan_tin(25, 2, 36, 21, body_mode="sesame_oil", cap_col=yl[5])

    # 3. Back-Left Tin (x=4..16, y=3..25): Shiny Brushed-Silver & Yellow Commercial Cooking Oil 18L Tin!
    draw_ittokan_tin(4, 3, 16, 25, body_mode="salad_oil", cap_col=yl[5])

    # 4. Front-Center Tin (x=15..28, y=5..27): Iconic Crimson & Brushed-Steel Soy Sauce 18L Ittokan!
    draw_ittokan_tin(15, 5, 28, 27, body_mode="soy_sauce", cap_col=rd[4])

    # 5. Front-Right (x=30..44, y=12..28): Round White Plastic Commercial Shinshu Miso Tub (業務用みそ樽)!
    # Tapered white polypropylene bucket drum (x=31..43, y=15..28)
    c.fill_rect(31, 16, 43, 27, wh[5])
    c.vline(31, 16, 27, cw[1])
    c.vline(43, 16, 27, cw[1])
    c.vline(32, 16, 27, wh[6])
    c.vline(33, 16, 27, wh[6])
    c.vline(41, 16, 27, cw[3])
    c.vline(42, 16, 27, cw[2])
    c.hline(32, 42, 28, cw[1])
    # Warm Cream, Gold & Red Traditional "信州みそ" Paper Label Band around Tub (y=20..25)
    c.fill_rect(32, 20, 42, 25, cr[5])
    c.hline(32, 42, 20, rd[3])
    c.hline(32, 42, 25, yl[4])
    # Brush calligraphy "みそ" mark & red hanko seal on tub label
    c.vline(35, 21, 24, dw[1])
    c.vline(37, 21, 24, dw[1])
    c.set(36, 22, dw[1])
    c.fill_rect(39, 22, 40, 23, rd[4])
    # Curved metal wire bail handle with white plastic handgrip resting across front (y=18..19)
    c.hline(31, 43, 18, st[3])
    c.hline(35, 39, 19, wh[6])
    c.hline(35, 39, 20, cw[2])

    # >=6px Tall 3/4 Elliptical Snap-On White Plastic Tub Lid (cx=37.0, cy=14.8, y=12..17)!
    c.fill_ellipse(37.0, 15.0, 7.0, 2.6, cw[1])
    c.fill_ellipse(37.0, 14.8, 6.4, 2.2, wh[6])
    c.fill_ellipse(37.0, 14.6, 4.8, 1.4, cw[4])  # recessed snap-lid center well
    c.hline(34, 39, 14, wh[6])

    c.save("jp-j13-comm-oil-soy-tins")


# ==============================================================================
# 9. jp-j13-comm-noodle-crate (48x32, 3x2, Class B)
# Authentic stacked shallow cedar Japanese noodle-factory delivery trays
# (menbako) stamped with crimson shop ink outside a ramen kitchen.
# ==============================================================================
def gen_comm_noodle_crate() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    pv = P["pavement"]

    # 1. Ground contact shadow under twin stacks of cedar menbako delivery crates
    c.shadow_rect(2, 25, 46, 30, pv[0], pv[1])

    def draw_menbako_front_tray(x1: int, x2: int, y_top: int, stamp_variant: int = 0) -> None:
        """Draws one 3px-tall shallow weathered cedar noodle-box front wall (`y_top .. y_top+2`)."""
        c.fill_rect(x1, y_top, x2, y_top + 2, cd[5])
        c.vline(x1, y_top, y_top + 2, dw[0])
        c.vline(x2, y_top, y_top + 2, dw[0])
        c.hline(x1 + 1, x2 - 1, y_top, cd[6])       # top edge highlight of cedar plank
        c.hline(x1 + 1, x2 - 1, y_top + 2, wd[3])   # bottom shadow seam between stacked trays
        # Authentic box-corner finger-joint (dovetail tenon) wood end-grain ticks at left & right corners!
        c.set(x1 + 1, y_top + 1, wd[3])
        c.set(x2 - 1, y_top + 1, wd[2])
        # Subtle cedar wood-grain variation
        c.set(x1 + 4, y_top + 1, cd[4])
        c.set(x2 - 4, y_top + 1, cd[4])

        # Crisp Crimson-Red Rubber-Stamped Noodle-Factory Branding (`〇〇製麺` / `特製中華麺`)!
        mid = (x1 + x2) // 2
        if stamp_variant == 0:
            # Square red hanko seal + 3 crimson kanji characters (`◯◯製麺`)
            c.fill_rect(mid - 5, y_top + 1, mid - 4, y_top + 2, rd[3])
            for sx in (mid - 2, mid + 1, mid + 4):
                c.set(sx, y_top + 1, rd[2])
                c.set(sx + 1, y_top + 1, mp[3])
        else:
            # Red vertical frame stamp + crimson shop ink marks
            c.hline(mid - 4, mid + 4, y_top + 1, rd[3])
            c.set(mid - 2, y_top + 1, cd[5])
            c.set(mid + 1, y_top + 1, cd[5])
            c.set(mid + 4, y_top + 2, rd[2])

    # 2. LEFT TALL STACK (x=3..24, y=3..27): 5 Stacked Shallow Cedar Menbako Trays + Nailed Wooden Lid!
    # 5 stacked shallow trays from bottom (y=24..26) up to top tray (y=12..14):
    for idx_t, ty in enumerate((24, 21, 18, 15, 12)):
        draw_menbako_front_tray(3, 24, ty, stamp_variant=(idx_t % 2))
    c.hline(3, 24, 27, dw[0])  # crisp bottom outline of stack

    # White paper noodle-order delivery slip (`伝票`) tucked between tray 3 & tray 4 (x=6..10, y=14..17)!
    c.fill_rect(6, 15, 9, 17, wh[6])
    c.set(7, 16, rd[4])        # tiny red hanko stamp on paper slip!

    # Top Nailed Weathered-Cedar Wooden Lid (`木蓋`, x=3..24, y=3..11 -> 9px deep orthographic 3/4 plane!)
    _draw_top_plane(c, 3, 3, 24, 11, dw[0], cd[3], cd[4], cd[5], cd[6], dw[1], grain=True)
    # Two raised transverse wooden reinforcing cleats/battens (`桟`) nailed front-to-back across the lid!
    for bx in (7, 19):
        c.fill_rect(bx, 4, bx + 1, 9, cd[6])
        c.vline(bx + 2, 4, 9, wd[3])
        c.set(bx, 5, st[2])    # tiny iron nail head top
        c.set(bx, 8, st[2])    # tiny iron nail head bottom
    # Large crimson ink noodle-factory crest stamped onto the center of the top wooden lid!
    c.stroke_rect(11, 5, 16, 8, rd[3])
    c.set(13, 6, rd[2])
    c.set(14, 7, rd[3])

    # 3. RIGHT SHORTER STACK (x=25..45, y=9..28): 3 Stacked Menbako Trays with Open Top Tray Showing Fresh Golden Ramen Noodle Balls (`麺玉`)!
    for idx_r, ty in enumerate((25, 22, 19)):
        draw_menbako_front_tray(25, 45, ty, stamp_variant=((idx_r + 1) % 2))
    c.hline(25, 45, 28, dw[0])

    # Open Shallow Cedar Top Tray in 3/4 Perspective (x=25..45, y=9..18 -> 10px deep 3/4 box top!)
    c.fill_rect(25, 9, 45, 18, dw[0])
    # Cedar box side & back rim thicknesses (1px bright cedar rim)
    c.hline(26, 44, 9, cd[6])   # rear rim top edge
    c.vline(25, 9, 18, dw[0])
    c.vline(26, 10, 17, cd[5])  # left rim top
    c.vline(44, 10, 17, cd[4])  # right rim top
    c.hline(26, 44, 18, cd[6])  # front cedar rim top bevel!

    # Interior north cedar wall (y=10..11) + crinkled white parchment liner (`麺紙`) inside tray (x=27..43, y=11..17)!
    c.hline(27, 43, 10, wd[3])
    c.fill_rect(27, 11, 43, 17, wh[5])
    c.hline(27, 43, 11, wh[6])
    c.vline(27, 11, 17, wh[6])
    # 6 Plump Flour-Dusted Golden Wavy Fresh Ramen Noodle Portions (`玉麺 / ちぢれ麺`) Nestled in 2x3 Grid!
    for ny in (12, 15):
        for nx in (29, 34, 39):
            c.fill_rect(nx, ny, nx + 3, ny + 1, yl[4])
            c.set(nx, ny, yl[5])
            c.set(nx + 2, ny, cr[6])     # white uchiko dusting flour highlight on wavy noodle nest!
            c.set(nx + 1, ny + 1, or_[4])
            c.set(nx + 3, ny + 1, yl[3])
    # Folded corner of white parchment sheet partially draping over right noodle column
    c.fill_rect(41, 11, 43, 13, wh[6])
    c.set(41, 13, cw[4])

    c.save("jp-j13-comm-noodle-crate")


# ==============================================================================
# 10. jp-j13-kitchen-drain-gr (64x16, 4x1, Class C)
# Walkable ground decal of a horizontal stainless-steel slatted commercial
# Japanese kitchen floor drainage trench grate.
# ==============================================================================
def gen_kitchen_drain_gr() -> None:
    c = Canvas(64, 16)
    st = P["steel"]
    cw = P["coolwhite"]
    pv = P["pavement"]
    ap = P["asphalt"]
    tl = P["tile"]
    kr = P["kuro"]

    # Walkable Class C flush floor drainage trench decal spanning x=1..62, y=2..13 (4x1 tile strip).
    # Lies completely flat on the commercial kitchen floor (no tall vertical extrusion or drop shadow).
    x1, y1, x2, y2 = 1, 2, 62, 13

    # 1. Flush Concrete / Mortar Kitchen Floor Curb Frame Around Recessed Trench (x=1..62, y=2..13)
    c.fill_rect(x1, y1, x2, y2, pv[2])
    # Soft chamfered outer corners so decal blends cleanly on any stone/tile/concrete kitchen floor
    for cx_c, cy_c in ((x1, y1), (x2, y1), (x1, y2), (x2, y2)):
        c.set(cx_c, cy_c, TRANSPARENT)
    # Recessed top-left bevel shadow (floor steps DOWN into stainless L-angle trench frame)
    c.hline(x1 + 1, x2 - 1, y1, pv[1])
    c.vline(x1, y1 + 1, y2 - 1, pv[1])
    # Bottom-right flush concrete curb catch-light
    c.hline(x1 + 1, x2 - 1, y2, pv[3])
    c.vline(x2, y1 + 1, y2 - 1, pv[3])

    # 2. Embedded Stainless L-Angle Trench Perimeter Frame & Dark Wet Drainage Channel (x=2..61, y=3..12)
    c.fill_rect(2, 3, 61, 12, ap[0])
    c.stroke_rect(2, 3, 61, 12, st[1])
    # Subtle dark water sheen & round central stainless floor-trap strainer visible deep below slats!
    for wx in (10, 11, 26, 27, 38, 39, 53):
        c.set(wx, 7, tl[1])
        c.set(wx + 1, 9, tl[2])
    # Round recessed drain trap ring under center-left section (x=30..33, y=6..9)
    c.stroke_rect(30, 6, 33, 9, st[2])
    c.fill_rect(31, 7, 32, 8, kr[0])

    # 3. Four Modular Removable Horizontal-Slatted Stainless-Steel Trench Grate Panels!
    # Panels: (3..16), (18..31), (33..46), (48..60) inside y=3..12
    panels = ((3, 16), (18, 31), (33, 46), (48, 60))
    for px1, px2 in panels:
        # Left & right vertical stainless end-plate bars of each removable grate section
        c.vline(px1, 3, 12, st[4])
        c.vline(px2, 3, 12, st[2])
        # Intermediate vertical stainless cross-tie support rod underneath horizontal slats
        mid_x = (px1 + px2) // 2
        for sy in (5, 7, 9, 11):
            c.set(mid_x, sy, st[1])

        # 5 Crisp Horizontal Brushed-Stainless Anti-Slip Grate Slats (y=4, 6, 8, 10, 12)
        # separated by 1px dark recessed drainage slots (y=5, 7, 9, 11)!
        for sy in (4, 6, 8, 10, 12):
            for sx in range(px1 + 1, px2):
                # Subtle brushed metallic sheen + embossed anti-slip micro-serrations without harsh strobing
                diag = (sx + sy * 2) % 11
                if sy == 4 and diag < 7:
                    col = st[5]
                elif diag in (2, 3):
                    col = cw[3] if sy in (6, 8) else st[5]
                elif (sx % 3 == 0) and sy in (6, 10):
                    col = st[3]  # subtle embossed non-slip dimple tick
                else:
                    col = st[4]
                c.set(sx, sy, col)

        # Finger-lift pull notch slots at left & right ends of middle slat (y=7..8) for kitchen cleaning removal
        c.set(px1 + 1, 8, kr[0])
        c.set(px2 - 1, 8, kr[0])

    # Dark 1px expansion/expansion-joint gap between the 4 modular grate sections (x=17, 32, 47)
    for gx in (17, 32, 47):
        c.vline(gx, 3, 12, kr[0])
        c.set(gx, 3, st[1])
        c.set(gx, 12, st[1])

    c.save("jp-j13-kitchen-drain-gr")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j13-comm-gas-range-6", 4, 2, "B"),
    ("jp-j13-comm-exhaust-hood", 4, 2, "A"),
    ("jp-j13-comm-double-sink", 4, 2, "B"),
    ("jp-j13-comm-fridge-tall", 3, 3, "A"),
    ("jp-j13-comm-prep-table", 4, 2, "B"),
    ("jp-j13-comm-rice-warmer", 3, 2, "B"),
    ("jp-j13-comm-dish-rack", 3, 3, "A"),
    ("jp-j13-comm-oil-soy-tins", 3, 2, "B"),
    ("jp-j13-comm-noodle-crate", 3, 2, "B"),
    ("jp-j13-kitchen-drain-gr", 4, 1, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 376
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J13 Commercial Japanese Kitchen, Appliances & Pantry - Batch j13_b08 (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (280 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j13-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_comm_gas_range_6()
    gen_comm_exhaust_hood()
    gen_comm_double_sink()
    gen_comm_fridge_tall()
    gen_comm_prep_table()
    gen_comm_rice_warmer()
    gen_comm_dish_rack()
    gen_comm_oil_soy_tins()
    gen_comm_noodle_crate()
    gen_kitchen_drain_gr()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
